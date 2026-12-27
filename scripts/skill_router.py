"""Autonomous Skill Auto-Router hook for Antigravity (PreInvocation + PostToolUse).

Routes user intents (PT/EN), repository grounding state, local Project-Pole skills
(`<cwd>/.agents/skills/*/SKILL.md`), and runtime tool signals to at most 1-2
high-confidence skills without spamming or inflating context.

Strict Antigravity contracts:
- PreInvocation: emits `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}], "terminationBehavior": ""}` or `{}`.
- PostToolUse: records lightweight category signals in `artifactDirectoryPath/scratch/.skill_signals.json` and always emits `{}`.
Always exits 0 so it never disrupts execution.
"""

from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from pathlib import Path

# Trivial / acknowledgement prompts that should never trigger skill injection.
TRIVIAL_PROMPTS = frozenset(
    {
        "ok",
        "sim",
        "nao",
        "yes",
        "no",
        "oi",
        "ola",
        "hi",
        "hello",
        "valeu",
        "obrigado",
        "obrigada",
        "thanks",
        "thank you",
        "beleza",
        "blz",
        "show",
        "perfeito",
        "pode fazer",
        "pode ir",
        "vai",
        "continua",
        "continue",
        "prossiga",
        "go ahead",
        "proceed",
        "done",
        "feito",
        "certo",
        "entendi",
        "got it",
    }
)

STOPWORDS = frozenset(
    {
        "para", "com", "sem", "uma", "uns", "umas", "que", "como", "isso", "este",
        "esta", "esse", "essa", "aqui", "mais", "muito", "sobre", "fazer", "quero",
        "preciso", "pode", "usar", "pelo", "pela", "nosso", "nossa", "nossos",
        "nossas", "meu", "minha", "seu", "sua", "with", "from", "that", "this",
        "have", "will", "your", "when", "what", "into", "only", "make", "need",
        "should", "would", "could", "about", "there", "their", "them", "then",
        "also", "just", "more", "some", "skill", "skills", "agent", "agents",
    }
)

UI_EXTENSIONS = frozenset({".tsx", ".jsx", ".vue", ".svelte", ".css", ".scss", ".html"})
CODE_EXTENSIONS = frozenset(
    {
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        ".go",
        ".rs",
        ".cs",
        ".lua",
        ".cpp",
        ".c",
        ".h",
        ".sql",
        ".ps1",
        ".sh",
    }
)
GOVERNANCE_SUBAGENTS = frozenset({"owner-proxy", "devils-advocate", "goal-judge"})
TEST_OR_CONFIG_RE = re.compile(
    r"(^|/)(test_[^/]+|[^/]+_test\.[^/]+|[^/]+\.(test|spec|config)\.[^/]+)$"
)

# Each rule: (skill_name, strong_patterns [weight=3], medium_patterns [weight=1])
SKILL_RULES: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "modern_ui_craft",
        (
            r"\b(framer[- ]?motion|120hz|promotion|spring physics|micro[- ]?interac\w*|glassmorph\w*)\b",
            r"\b(cria[r]?|construir|refina[r]?|melhora[r]?|estiliza[r]?|redesenh\w+|deixa[r]?|design)\s+(uma?\s+|o\s+|a\s+|esse\s+|essa\s+)?(tela|pagina|page|dashboard|interface|ui|ux|layout|componente|landing|botao|modal|menu|hud|visual)\b",
            r"\b(build|create|design|style|redesign|polish|improve)\s+(a\s+|an\s+|the\s+)?(ui|ux|page|layout|dashboard|component|landing|animation|interface|visual)\b",
            r"\b(css|tailwind|animac\w*|estiliz\w*|mockup|hero section|image[- ]?generator)\b",
        ),
        (
            r"\b(frontend|front[- ]?end|react|next\.?js|svelte|vue|responsiv\w*|dark mode|tema|theme)\b",
            r"\b(tela|layout|componente|interface|botao|card|modal|visual|pagina)\b",
        ),
    ),
    (
        "browser_visual_reasoning",
        (
            r"\b(browser[- ]?mcp|chrome devtools|cls\s*=|inp\s*<=|perceptual_audit|console errors?)\b",
            r"\b(testar|verificar|inspecionar|abrir|validar|debugar|checar|ver)\s+(no\s+|na\s+|o\s+|a\s+)?(navegador|browser|chrome|localhost|pagina|site|app web|frontend|ui)\b",
            r"\b(verify|inspect|test|debug|check|open)\s+(in\s+|the\s+)?(browser|chrome|localhost|live page|rendered|viewport|dom)\b",
            r"\b(screenshot|print da tela|erro no console|404|quebrado no mobile|responsividade no navegador)\b",
        ),
        (
            r"\b(localhost:\d+|127\.0\.0\.1:\d+|navegador|browser|viewport|e2e)\b",
            r"\b(render\w*|hidrat\w*|hydrat\w*|visual bug)\b",
        ),
    ),
    (
        "tactile_audio_sfx",
        (
            r"\b(sfx_tool|foley|hrtf|pannernode|web audio|lufs|efeito[s]?\s+sonoro[s]?|sound\s+effect[s]?)\b",
            r"\b(adicionar|criar|colocar|implementar|add|create|put)\s+(um\s+|uma\s+|some\s+|a\s+)?(som|sons|audio|sfx|som de clique|som de hover|feedback sonoro|click sound|hover sound|ui sound)\b",
            r"\b(audio\s+espacial|spatial\s+audio|feedback\s+sonoro|sonorizacao|tactile\s+audio|som\s+ao\s+clicar|play\s+sound)\b",
        ),
        (
            r"\b(audio|som|sons|sfx|clique|hover sound|spatial audio|trilha|sound)\b",
        ),
    ),
    (
        "github_sovereign_workflow",
        (
            r"\b(git\s+(push|commit|add|rebase|reset|merge|stash|checkout)|pull request|abrir pr|subir (pro|no|para o)\s+github)\b",
            r"\b(backup\s+(no\s+)?git|snapshot\s+git|commitar|fazer\s+commit|dar\s+push|publicar\s+no\s+github)\b",
            r"\b(verificar\s+secrets|\.gitignore|vazar\s+chave|conflito\s+de\s+merge|recuperar\s+branch)\b",
        ),
        (
            r"\b(github|git|branch|remote|upstream|commit|push|stash)\b",
            r"\b(subir|publicar|repositorio)\b",
        ),
    ),
    (
        "autonomous_computer_use",
        (
            r"\b(eaddrinuse|ebusy|eperm|index\.lock|porta\s+(presa|ocupada|em uso)|port\s+already\s+in\s+use)\b",
            r"\b(processo[s]?\s+zumbi|zombie\s+process|matar\s+processo|kill\s+process|file\s+lock|arquivo\s+travado)\b",
            r"\b(cache\s+corrompido|corrupted\s+cache|limpar\s+cache\s+de\s+build|dev\s+server\s+nao\s+sobe|powershell\s+travado)\b",
        ),
        (
            r"\b(servidor\s+local|dev\s+server|build\s+quebr\w*|porta\s+\d+|windows\s+lock|powershell)\b",
            r"\b(subir\s+servidor|porta|travado|zumbi)\b",
        ),
    ),
    (
        "hardened_clean_architecture",
        (
            r"\b(clean\s+architecture|arquitetura\s+limpa|ports?\s+(and|e)\s+adapters?|fslockengine|atomicswap|result<t)\b",
            r"\b(refatora[r]?|cria[r]?|construir|arquitetar|implementa[r]?|refactor|build|create)\s+(o\s+|a\s+|um\s+|uma\s+)?(backend|api|endpoint|servico|service|modulo|dominio|persistencia|concorrencia|lock)\b",
            r"\b(race\s+condition|condicao\s+de\s+corrida|escrita\s+atomica|atomic\s+write|zero[- ]?stub)\b",
        ),
        (
            r"\b(backend|api|endpoint|service|servico|use_case|adapter|repository|schema|typescript|node|python)\b",
            r"\b(refator\w*|refactor\w*|arquitetura|concorrencia|persistencia|implementar)\b",
        ),
    ),
    (
        "forensic_adversarial_auditor",
        (
            r"\b(gauntlet|red\s+team|auditoria\s+(forense|adversarial|independente)|audita[r]?\s+(o\s+|a\s+|isso|tudo)?)\b",
            r"\b(audit\s+(the\s+)?(code|work|changes|pr|delivery|this)|adversarial\s+review|revisao\s+rigorosa|verificar\s+stubs)\b",
        ),
        (
            r"\b(auditar|auditoria|audit|revisar|validar\s+entrega|checklist)\b",
            r"\b(entrega|pr|mudancas|alteracoes|tudo)\b",
        ),
    ),
    (
        "swarm_orchestration",
        (
            r"(/swarm\b|\bsynaptic_bus\b|\bworkspace\s*:\s*[\"']?share\b|\benxame\s+de\s+agentes\b)",
            r"\b(multi[- ]?agente|multi[- ]?agent|workers?\s+paralelos?|paralelizar\s+(em|com)\s+agentes|subagentes?\s+em\s+paralelo)\b",
        ),
        (
            r"\b(swarm|subagent\w*|coordenar\s+agentes|orquestrar\s+agentes|equipes)\b",
        ),
    ),
    (
        "spoke_rule_factory",
        (
            r"\b(spoke_manifest|onboarding\s+d[eo]\s+repo|configurar\s+\.agents|gerar\s+regras\s+locais|criar\s+regras\s+do\s+projeto)\b",
            r"\b(repo(sitorio)?\s+novo|novo\s+(projeto|repositorio)|unfamiliar\s+repo|new\s+repo(sitory)?|mapear\s+convencoes\s+do\s+repo|onboard\s+(this\s+)?repo)\b",
            r"\b(sem\s+\.agents|missing\s+\.agents|regras\s+especificas\s+do\s+repo|project[- ]level\s+rules)\b",
        ),
        (
            r"\b(\.agents/rules|\.agents/skills|grounding|spoke|onboarding|convencoes)\b",
        ),
    ),
    (
        "fractal_thought_graph",
        (
            r"\b(project_neural_map|mapa\s+neural|neural\s+map|grafo\s+modular|lean\s+modular\s+graph|\.planning/nodes)\b",
            r"\b(decompor\s+(a\s+|essa\s+)?(arquitetura|missao)|mapear\s+(o\s+|a\s+)?(repositorio|arquitetura|codebase|dependencias)|arquitetural\s+completo)\b",
            r"\b(map\s+(the\s+|out\s+the\s+)?(codebase|architecture|dependencies)|decompose\s+(the\s+)?architecture|atualizar\s+mapa\s+do\s+projeto)\b",
        ),
        (
            r"\b(topologia|contratos?\s+de\s+api|grafo\s+de\s+dependencias|adr|arquitetura|dependencias)\b",
        ),
    ),
    (
        "autonomous_rsi_engine",
        (
            r"\b(auto[- ]?evolu\w*|post[- ]?mortem|friction_log|rsi/candidates|melhorar\s+(as\s+|nossas\s+)?skills|criar\s+(uma\s+)?skill)\b",
            r"\b(registrar\s+aprendizado|nao\s+repetir\s+esse\s+erro|aprender\s+com\s+esse\s+erro|self[- ]?improvement)\b",
            r"\b((nao|não)\s+usa\s+skills?|skills?\s+(autonomas?|frequentes?|nao\s+ativam?)|ativar\s+skills?)\b",
        ),
        (
            r"\b(skills?|regras?\s+do\s+plugin|atrito\s+recorrente|rsi)\b",
            r"\b(autonom\w*|frequen\w*|ativar|usar|melhorar)\b",
        ),
    ),
    (
        "rigorous_analysis_protocol",
        (
            r"\b(engenharia\s+reversa|reverse\s+engineer\w*|primeiros\s+principios|first[- ]?principles|analise\s+(profunda|forense|rigorosa|tecnica))\b",
            r"\b(pesquisa\s+profunda|deep\s+research|investigar\s+(a\s+)?causa[- ]?raiz|root\s+cause\s+analysis|relatorio\s+em\s+4\s+partes)\b",
        ),
        (
            r"\b(investigar|diagnosticar|causa[- ]?raiz|benchmark|trade[- ]?off|epistemic\w*|debugar)\b",
            r"\b(bug|erro|falha|problema)\b",
        ),
    ),
    (
        "adaptive_token_governance",
        (
            r"\b(cota\s+(baixa|esgotando|acabando|<=?\s*10%)|quota\s+(brake|low|running\s+out|<=?\s*10%)|economizar\s+(cota|tokens)|save\s+(tokens|quota)|qual\s+modelo\s+usar|which\s+model\s+to\s+use)\b",
            r"\b(hierarquia\s+de\s+modelos|neon\s+vs\s+helium|drawdown\s+cognitivo|orcamento\s+de\s+tokens|token\s+budget|pausar\s+por\s+cota)\b",
            r"\b(gastar\s+menos\s+(cota|tokens)|pouca\s+cota|freio\s+de\s+quota|model\s+selection)\b",
        ),
        (
            r"\b(cota|quota|tokens?|modelo\s+ideal|economizar|budget)\b",
        ),
    ),
    (
        "dynamic_thought_router",
        (
            r"\b(tree\s+of\s+thoughts|graph\s+of\s+thoughts|thought_graph\.json|topologia\s+de\s+raciocinio|dialectical\s+adversarial)\b",
            r"\b(deep\s+think|pensar\s+(mais\s+|com\s+)?(fundo|calma|cuidado)|auto[- ]?(critica|diagnostico)|reflexion|self[- ]?refine|corrigir\s+(a\s+)?rota|refinar\s+(o\s+)?prompt)\b",
            r"\b(think\s+(deeply|harder)|rethink\s+(the\s+)?approach|trade[- ]?offs?\s+arquiteturais|decisao\s+arquitetural\s+(dificil|complexa)|analisar\s+alternativas)\b",
        ),
        (
            r"\b(trade[- ]?offs?\s+complexos|decisao\s+arquitetural|autocritica|revisar\s+direcao|alternativas|pros\s+e\s+contras)\b",
        ),
    ),
    (
        "universal_prompt_refiner",
        (
            r"\b(refiner_seal|mission_dossier|classificar\s+(direto|arquitetural)|planejar\s+missao\s+complexa|complex\s+mission)\b",
            r"\b(planejar\s+(do\s+zero|essa\s+missao|esse\s+projeto)|requisitos?\s+ambiguos|escopo\s+aberto|grande\s+refatoracao|big\s+refactor|open[- ]ended\s+scope)\b",
            r"\b(plan\s+(from\s+scratch|this\s+mission|the\s+refactor)|estruturar\s+(o\s+plano|essa\s+entrega)|escopo\s+indefinido)\b",
        ),
        (
            r"\b(planejar\s+etapas|plano\s+de\s+implementacao|nova\s+missao|ambiguo|escopo)\b",
        ),
    ),
    (
        "autonomous_marathon_loop",
        (
            r"\b(modo\s+maratona|maratona\s+autonoma|loop\s+(autonomo|infinito|continuo)|rod(e|ar?)\s+em\s+loop|modo\s+overdrive|autonomous\s+loop)\b",
            r"\b(overnight|vou\s+dormir|deixar\s+(no\s+comando|rodando)|rode\s+ate\s+(bater|entregar|concluir|encontrar|terminar)|run\s+until\s+(done|complete|goal\s+is\s+met))\b",
            r"\b(nao\s+pare\s+ate|so\s+parar?\s+quando|ignore\s+avisos\s+de\s+(passos|quota|cota)|keep\s+going\s+until)\b",
            r"\b(proibido\s+desistir|nao\s+desist\w*|never\s+give\s+up|replanej\w+\s+(a\s+)?rota|novas?\s+estrategias?\s+ate\s+(resolver|bater|entregar)|apos\s+(concluir|terminar)\s+(todas\s+as\s+)?ondas)\b",
        ),
        (
            r"\b(goal-judge|autopsia\s+1:1|sem\s+pedir\s+permissao|ate\s+a\s+cota\s+acabar|maratona|overdrive)\b",
        ),
    ),
)


def _plugin_root() -> Path:
    env_root = os.environ.get("PLUGIN_ROOT")
    if env_root:
        return Path(env_root)
    return Path(__file__).resolve().parent.parent


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", ascii_text).strip().lower()


def _load_json(path: Path | None) -> dict[str, object]:
    if not path or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_json(path: Path | None, data: dict[str, object]) -> None:
    if not path:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _score_plugin_skills(norm_text: str) -> list[tuple[int, str]]:
    scored: list[tuple[int, str]] = []
    for name, strong_pats, med_pats in SKILL_RULES:
        score = 0
        for pat in strong_pats:
            if re.search(pat, norm_text):
                score += 3
        for pat in med_pats:
            if re.search(pat, norm_text):
                score += 1
        if score >= 2:
            scored.append((score, name))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored


def _extract_frontmatter_meta(skill_md: Path) -> tuple[str, str]:
    try:
        with skill_md.open("r", encoding="utf-8", errors="ignore") as fh:
            head = fh.read(1600)
    except Exception:
        return skill_md.parent.name, ""
    m_name = re.search(r"^name:\s*['\"]?([^\r\n'\"]+)", head, flags=re.MULTILINE)
    name = m_name.group(1).strip() if m_name else skill_md.parent.name
    m_desc = re.search(
        r"^description:\s*(?:>-?\s*\n((?:\s+.*\n)+)|['\"]?([^\r\n]+))",
        head,
        flags=re.MULTILINE,
    )
    desc = ""
    if m_desc:
        desc = (m_desc.group(1) or m_desc.group(2) or "").strip().strip("'\"")
    return name, desc


def _score_project_skills(cwd: str, norm_text: str) -> list[tuple[int, str, Path]]:
    if not cwd:
        return []
    skills_dir = Path(cwd) / ".agents" / "skills"
    if not skills_dir.is_dir():
        return []

    prompt_tokens = {
        tok for tok in re.findall(r"[a-z0-9_-]{4,}", norm_text) if tok not in STOPWORDS
    }
    if not prompt_tokens:
        return []

    matches: list[tuple[int, str, Path]] = []
    try:
        entries = list(skills_dir.iterdir())[:24]
    except Exception:
        return []

    for sub in entries:
        if not sub.is_dir():
            continue
        skill_md = sub / "SKILL.md"
        if not skill_md.is_file():
            continue
        name, desc = _extract_frontmatter_meta(skill_md)
        meta_norm = _normalize(f"{name.replace('-', ' ').replace('_', ' ')} {desc}")
        meta_tokens = {
            tok for tok in re.findall(r"[a-z0-9_-]{4,}", meta_norm) if tok not in STOPWORDS
        }
        overlap = len(prompt_tokens & meta_tokens)
        exact_name = _normalize(name) in norm_text
        if exact_name or overlap >= 2:
            score = overlap * 2 + (4 if exact_name else 0)
            matches.append((score, name, skill_md))
    matches.sort(key=lambda item: (-item[0], item[1]))
    return matches


def _needs_repo_grounding(cwd: str, plugin_root: Path) -> str | None:
    if not cwd:
        return None
    repo = Path(cwd)
    try:
        if repo.resolve() == plugin_root.resolve():
            return None
    except Exception:
        pass
    if not (repo / ".git").exists():
        return None
    if not (repo / ".agents" / "rules").is_dir():
        return "spoke_rule_factory"
    if not (repo / ".planning" / "project_neural_map.json").is_file():
        return "fractal_thought_graph"
    return None


def _handle_post_tool_use(payload: dict[str, object]) -> int:
    art_dir = str(payload.get("artifactDirectoryPath") or "")
    if not art_dir:
        print("{}")
        return 0

    tool_call = payload.get("toolCall") or {}
    if not isinstance(tool_call, dict):
        print("{}")
        return 0
    tool_name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}
    if not isinstance(args, dict):
        print("{}")
        return 0

    signals_to_add: list[tuple[str, str]] = []
    if tool_name == "swarm":
        signals_to_add.append(("swarm_orchestration", "orquestração /swarm ativa"))
    elif tool_name == "invoke_subagent":
        sub_type = str(args.get("TypeName") or "").strip().lower()
        if sub_type and sub_type not in GOVERNANCE_SUBAGENTS and not sub_type.startswith("owner-proxy"):
            signals_to_add.append(("swarm_orchestration", f"subagente worker ({sub_type})"))
    else:
        raw_path = str(args.get("Path") or args.get("path") or args.get("TargetFile") or "")
        if raw_path:
            lower_path = raw_path.replace("\\", "/").lower()
            ext = Path(lower_path).suffix
            if ext in UI_EXTENSIONS:
                signals_to_add.append(("modern_ui_craft", f"edição de UI ({ext})"))
                signals_to_add.append(("browser_visual_reasoning", f"validar UI ({ext}) no browser"))
            elif ext in CODE_EXTENSIONS and (tool_name == "write_file" or not TEST_OR_CONFIG_RE.search(lower_path)):
                signals_to_add.append(("hardened_clean_architecture", f"revisão arquitetural leve ({ext})"))
            if any(tok in lower_path for tok in ("audio", "sfx", "sound")):
                signals_to_add.append(("tactile_audio_sfx", "arquivo de áudio/SFX editado"))

        # Track SSOT drift when writing new code/test files in repos with ssot_registry.json
        if raw_path and art_dir:
            _track_ssot_drift(payload, tool_name, raw_path, art_dir)

    if not signals_to_add:
        print("{}")
        return 0

    conv_id = str(payload.get("conversationId") or "default")
    sig_file = Path(art_dir) / "scratch" / ".skill_signals.json"
    data = _load_json(sig_file)
    c_sig = data.get(conv_id)
    if not isinstance(c_sig, dict):
        c_sig = {}
    pending = c_sig.get("pending")
    if not isinstance(pending, dict):
        pending = {}
    seen = c_sig.get("seen")
    if not isinstance(seen, list):
        seen = []

    changed = False
    for skill_name, reason in signals_to_add:
        if skill_name in seen or skill_name in pending:
            continue
        pending[skill_name] = reason
        changed = True

    if changed:
        c_sig["pending"] = pending
        c_sig["seen"] = seen
        data[conv_id] = c_sig
        _save_json(sig_file, data)

    print("{}")
    return 0


def _track_ssot_drift(payload: dict[str, object], tool_name: str, raw_path: str, art_dir: str) -> None:
    cwd = str(payload.get("cwd") or "")
    if not cwd:
        wps = payload.get("workspacePaths") or []
        if isinstance(wps, list) and wps:
            cwd = str(wps[0])
    if not cwd:
        return
    reg_file = Path(cwd) / ".planning" / "ssot_registry.json"
    if not reg_file.is_file():
        return

    norm = raw_path.replace("\\", "/")
    cwd_norm = cwd.replace("\\", "/").rstrip("/")
    rel = norm[len(cwd_norm) + 1 :] if norm.lower().startswith(cwd_norm.lower() + "/") else norm
    low_rel = rel.lower()

    conv_id = str(payload.get("conversationId") or "default")
    dirty_file = Path(art_dir) / "scratch" / ".ssot_dirty.json"
    data = _load_json(dirty_file)
    entry = data.get(conv_id)
    if not isinstance(entry, dict):
        entry = {"unregistered": [], "violations": []}

    if low_rel.endswith(".planning/ssot_registry.json") or low_rel == "ssot_registry.json":
        try:
            reg = json.loads(reg_file.read_text(encoding="utf-8"))
            known = {
                str(e.get("canonical_path") or "").replace("\\", "/").lower()
                for e in (reg.get("entries") or [])
                if isinstance(e, dict)
            }
            entry["unregistered"] = [p for p in entry.get("unregistered", []) if p.lower() not in known]
            entry["violations"] = []
            data[conv_id] = entry
            _save_json(dirty_file, data)
        except Exception:
            pass
        return

    if tool_name != "write_file":
        return
    ext = Path(low_rel).suffix
    if ext not in CODE_EXTENSIONS:
        return
    if any(seg in low_rel for seg in (".planning/", ".agents/", "docs/", "scratch/")):
        return
    try:
        reg = json.loads(reg_file.read_text(encoding="utf-8"))
        known = {
            str(e.get("canonical_path") or "").replace("\\", "/").lower()
            for e in (reg.get("entries") or [])
            if isinstance(e, dict)
        }
        known.update(
            str(h.get("path") or "").replace("\\", "/").lower()
            for h in (reg.get("harnesses") or [])
            if isinstance(h, dict)
        )
        if low_rel in known:
            return
    except Exception:
        return

    unreg = entry.setdefault("unregistered", [])
    if rel not in unreg:
        unreg.append(rel)
        data[conv_id] = entry
        _save_json(dirty_file, data)


def _consume_ssot_dirty(art_dir: str, conv_id: str) -> str:
    if not art_dir:
        return ""
    dirty_file = Path(art_dir) / "scratch" / ".ssot_dirty.json"
    if not dirty_file.is_file():
        return ""
    data = _load_json(dirty_file)
    entry = data.get(conv_id)
    if not isinstance(entry, dict):
        return ""
    violations = entry.get("violations") or []
    unreg = entry.get("unregistered") or []
    if not violations and not unreg:
        return ""
    parts: list[str] = []
    if violations:
        parts.append("[SSOT VIOLATION — CORRIGIR] " + "; ".join(str(v) for v in violations[:3]))
    if unreg:
        parts.append(
            "[SSOT Drift] Novo(s) arquivo(s) fora do catálogo: "
            + ", ".join(str(p) for p in unreg[:4])
            + ". Registre em .planning/ssot_registry.json (ACTIVE/EXPERIMENTAL) ou remova se descartável."
        )
    entry["violations"] = []
    entry["unregistered"] = []
    data[conv_id] = entry
    _save_json(dirty_file, data)
    return " ".join(parts)


def _build_ssot_bootstrap(cwd: str, art_dir: str, conv_id: str) -> str:
    if not cwd:
        return ""
    planning = Path(cwd) / ".planning"
    if not planning.is_dir():
        return ""
    reg_file = planning / "ssot_registry.json"
    cat_file = planning / "PROJECT_SSOT_CATALOG.md"
    if not reg_file.is_file():
        if cat_file.is_file():
            return "[SSOT] Leia .planning/PROJECT_SSOT_CATALOG.md antes de criar novos módulos ou testes."
        return ""

    try:
        mtime = int(reg_file.stat().st_mtime)
    except OSError:
        return ""

    ssot_state_file = (Path(art_dir) / "scratch" / ".ssot_state.json") if art_dir else None
    ssot_state = _load_json(ssot_state_file) if ssot_state_file else {}
    if ssot_state.get(conv_id) == mtime:
        return ""

    try:
        reg = json.loads(reg_file.read_text(encoding="utf-8"))
    except Exception:
        return ""

    harnesses = [h for h in (reg.get("harnesses") or []) if isinstance(h, dict)]
    entries = [
        e
        for e in (reg.get("entries") or [])
        if isinstance(e, dict) and str(e.get("status") or "ACTIVE") in ("ACTIVE", "EXPERIMENTAL")
    ]
    lines: list[str] = ["[SSOT Canônico — Reusar/Evoluir in-place, NÃO recriar]"]
    if harnesses:
        h_str = "; ".join(f"{h.get('id')}: `{h.get('path')}` ({h.get('command')})" for h in harnesses[:2])
        lines.append(f"Harnesses: {h_str}")
    if entries:
        shown = entries[:15]
        e_str = ", ".join(f"{e.get('id')}=`{e.get('canonical_path')}`" for e in shown)
        extra = f" (+{len(entries) - len(shown)} no catálogo)" if len(entries) > len(shown) else ""
        lines.append(f"Ativos: {e_str}{extra}")
    msg = " | ".join(lines)
    if len(msg) > 950:
        msg = msg[:947] + "..."

    if ssot_state_file:
        ssot_state[conv_id] = mtime
        _save_json(ssot_state_file, ssot_state)
    return msg


def _emit_injection(items: list[tuple[str, str, str]], mandatory: bool = True, extra_prefix: str = "") -> None:
    parts = [f"`{name}` ({reason}) -> `{path}`" for name, path, reason in items]
    header = (
        "[Skill Auto-Router — Ação Obrigatória] Carregue via `read_file` antes de continuar: "
        if mandatory
        else "[Skill Auto-Router — Revisão] Considere carregar via `read_file`: "
    )
    msg = (header + "; ".join(parts) + ".") if items else ""
    if extra_prefix:
        msg = f"{extra_prefix}\n{msg}".strip()
    print(
        json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": msg,
                        }
                    }
                ],
                "terminationBehavior": "",
            },
            ensure_ascii=False,
        )
    )


def _pop_pending_signals(
    sig_file: Path | None,
    conv_id: str,
    plugin_root: Path,
    injected: set[str],
    limit: int,
) -> list[tuple[str, str, str]]:
    if limit <= 0 or not sig_file or not sig_file.is_file():
        return []
    sig_data = _load_json(sig_file)
    c_sig = sig_data.get(conv_id)
    if not isinstance(c_sig, dict):
        return []
    pending = c_sig.get("pending")
    if not isinstance(pending, dict) or not pending:
        return []
    seen = c_sig.get("seen") if isinstance(c_sig.get("seen"), list) else []

    chosen: list[tuple[str, str, str]] = []
    changed = False
    for skill_name in list(pending.keys()):
        if skill_name in seen or skill_name in injected:
            pending.pop(skill_name, None)
            changed = True
            if skill_name not in seen:
                seen.append(skill_name)
            continue
        if len(chosen) >= limit:
            break
        reason = str(pending.pop(skill_name))
        changed = True
        seen.append(skill_name)
        skill_md = plugin_root / "skills" / skill_name / "SKILL.md"
        if skill_md.is_file():
            chosen.append((skill_name, str(skill_md), reason))
            injected.add(skill_name)

    if changed:
        c_sig["pending"] = pending
        c_sig["seen"] = seen
        sig_data[conv_id] = c_sig
        _save_json(sig_file, sig_data)
    return chosen


def _handle_pre_invocation(payload: dict[str, object]) -> int:
    inv_num = int(payload.get("invocationNum") or 0)
    conv_id = str(payload.get("conversationId") or "default")
    art_dir = str(payload.get("artifactDirectoryPath") or "")
    plugin_root = _plugin_root()

    state_file = (Path(art_dir) / "scratch" / ".skill_router_state.json") if art_dir else None
    sig_file = (Path(art_dir) / "scratch" / ".skill_signals.json") if art_dir else None

    # Fast path on follow-up model calls inside a turn: only inject if a new runtime signal exists.
    if inv_num > 0:
        dirty_msg = _consume_ssot_dirty(art_dir, conv_id)
        state = _load_json(state_file)
        injected = set(state.get(conv_id) or []) if isinstance(state.get(conv_id), list) else set()
        chosen = _pop_pending_signals(sig_file, conv_id, plugin_root, injected, limit=2)

        if not chosen and not dirty_msg:
            print("{}")
            return 0

        if chosen:
            state[conv_id] = sorted(injected)
            _save_json(state_file, state)
        _emit_injection(chosen, mandatory=False, extra_prefix=dirty_msg)
        return 0

    # Turn start (`invocationNum == 0`): analyze `lastUserInput` + repo grounding + SSOT bootstrap.
    cwd = str(payload.get("cwd") or "")
    if not cwd:
        wps = payload.get("workspacePaths") or []
        if isinstance(wps, list) and wps:
            cwd = str(wps[0])

    ssot_msg = _build_ssot_bootstrap(cwd, art_dir, conv_id)
    dirty_msg = _consume_ssot_dirty(art_dir, conv_id)
    extra_prefix = " ".join(p for p in (ssot_msg, dirty_msg) if p)
    if len(extra_prefix) > 950:
        extra_prefix = extra_prefix[:947] + "..."

    state = _load_json(state_file)
    injected = set(state.get(conv_id) or []) if isinstance(state.get(conv_id), list) else set()

    user_input = str(payload.get("lastUserInput") or "")
    norm = _normalize(user_input)
    if len(norm) < 8 or norm in TRIVIAL_PROMPTS:
        pending_chosen = _pop_pending_signals(sig_file, conv_id, plugin_root, injected, limit=2)
        if not pending_chosen and not extra_prefix:
            print("{}")
            return 0
        if pending_chosen:
            state[conv_id] = sorted(injected)
            _save_json(state_file, state)
        _emit_injection(pending_chosen, mandatory=False, extra_prefix=extra_prefix)
        return 0

    word_count = len(norm.split())
    max_skills = 1 if word_count <= 6 else 2

    candidates: list[tuple[int, str, str, str]] = []
    for score, name in _score_plugin_skills(norm):
        if name in injected:
            continue
        skill_md = plugin_root / "skills" / name / "SKILL.md"
        if skill_md.is_file():
            candidates.append((score, name, str(skill_md), "intent match"))

    for score, name, skill_md in _score_project_skills(cwd, norm):
        if name in injected:
            continue
        candidates.append((score + 1, name, str(skill_md), "project skill"))

    candidates.sort(key=lambda item: (-item[0], item[1]))
    selected: list[tuple[str, str, str]] = []
    for _, name, path_str, reason in candidates:
        if len(selected) >= max_skills:
            break
        selected.append((name, path_str, reason))
        injected.add(name)

    # Flush queued runtime signals if room remains.
    if len(selected) < max_skills:
        selected.extend(
            _pop_pending_signals(
                sig_file, conv_id, plugin_root, injected, limit=max_skills - len(selected)
            )
        )

    # Repo onboarding check: suggest `spoke_rule_factory` once per conversation whenever `.agents/`
    # is missing; keep `fractal_thought_graph` gated on conversation start (`initialNumSteps <= 2`).
    init_steps = int(payload.get("initialNumSteps") or 0)
    if len(selected) < max_skills:
        grounding_skill = _needs_repo_grounding(cwd, plugin_root)
        if grounding_skill and grounding_skill not in injected:
            if grounding_skill == "spoke_rule_factory" or init_steps <= 2:
                skill_md = plugin_root / "skills" / grounding_skill / "SKILL.md"
                if skill_md.is_file():
                    selected.append((grounding_skill, str(skill_md), "repo sem grounding local"))
                    injected.add(grounding_skill)

    if not selected and not extra_prefix:
        print("{}")
        return 0

    if selected:
        state[conv_id] = sorted(injected)
        _save_json(state_file, state)
    _emit_injection(selected, extra_prefix=extra_prefix)
    return 0


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    if not isinstance(payload, dict):
        print("{}")
        return 0

    event = str(payload.get("hookEventName") or "")
    if event == "PostToolUse":
        return _handle_post_tool_use(payload)
    return _handle_pre_invocation(payload)


if __name__ == "__main__":
    raise SystemExit(main())
