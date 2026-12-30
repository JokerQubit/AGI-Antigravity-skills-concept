# Registro de Decisões (`.planning/DECISIONS.md`)

> Log curto de decisões de arquitetura e workflow (evita rediscutir escolhas já feitas). Formato: **Contexto → Decisão → Motivo → Descartado**.

## 2026-12-30 — Rotação Automática de Chat (`rotate_chat.py` + `context_guard.py` Dual-Metric)
- **Contexto:** O dono pediu que o plugin abra automaticamente um novo chat quando a conversa ficar muito longa.
- **Decisão:** Implementar rotação em 2 camadas cooperativas sem criar 17ª skill nem novo hook em `hooks.json`: (1) atualizar `scripts/context_guard.py` (`PreInvocation`, zero HTTP, `python -S`) para monitorar passos **e** tamanho do `transcript.jsonl` (`120/500KB`, `200/900KB`, `280/1400KB`, `360/2000KB`), ignorar subagentes, suprimir avisos leves em maratona e injetar bootstrap único no chat novo via `.agi_chat_rotations.json` (escrita atômica, TTL 30d, cap 100 entradas); (2) criar CLI stdlib-only `scripts/rotate_chat.py` (`GetConversation` → `CreateConversation` → `UpdateConversation` best-effort) com padrão `--idle` (`--auto-start`/`--marathon` explícito), fallback HTTP 400 de modelo, idempotência, cooldown 120s, trava anti-subagente e fallback gracioso para handoff manual; (3) alinhar `rules/AGENTS.md` §6.5, `skills/autonomous_marathon_loop/SKILL.md` §4 e `handoff_template.md` exigindo `rotate_chat.py` como **última chamada de ferramenta do turno** (aval `owner-proxy` `235f0f67-f943-4f61-b2aa-7ec6075e0b20`).
- **Motivo:** Evita perda de precisão em chats longos e corrida entre chat antigo/novo, preservando projeto, título sequencial, grupo e modelo com zero HTTP no `PreInvocation`.
- **Descartado:** Criar chat dentro do hook `PreInvocation` (latência e risco de corrida no meio de mutações) ou usar `--auto-start` como padrão em toda conversa.

## 2026-12-30 — Rule Universal Layer 0 (§5.10) de Loop Pós-Onda & Remoção de `MACRO_DRAWDOWN_FROZEN`
- **Contexto:** O dono pediu rule explícita para que, após concluir todas as ondas, o agente replaneje a rota e continue em loop procurando novas estratégias até resolver o enigma (proibido parar o ciclo, desistir ou marcar como inválido/impossível). A auditoria detectou que a política estava restrita a `/goal` + `/swarm` em `AGENTS.md` (§6.2/§6.7), ausente de `rule1.md`/`rule2.md`, e contradita por `MACRO_DRAWDOWN_FROZEN` (`> 3 ondas sem entrega -> congela workers`) em `skills/adaptive_token_governance/SKILL.md` §5.
- **Decisão:** Instituir **Invariante 10 em `rules/AGENTS.md` §5** como SSOT sempre ativo (mantendo `AGENTS.md` abaixo de 23 KB, dentro do teto de 24 KB), enxugar §6.2/§6.7 para referenciá-lo, propagar para `rules/rule1.md` §2.8, `rules/rule2.md` §1 e `skills/swarm_orchestration/SKILL.md` §1.2.6, substituir `MACRO_DRAWDOWN_FROZEN` por `[ROUTE_REPLAN_REQUIRED]` em `skills/adaptive_token_governance/SKILL.md` §5, e ampliar o regex de `autonomous_marathon_loop` em `scripts/skill_router.py` (aval `owner-proxy` `9be9551e`).
- **Motivo:** Torna o replanejamento em loop uma regra universal de Layer 0 em toda missão multi-onda e elimina a contradição que congelava e parava o ciclo após 3 ondas sem entrega.
- **Descartado:** Criar um `rule5.md` isolado (o loader do plugin injeta apenas `rules/AGENTS.md`) ou manter a regra restrita a `/goal`.

## 2026-12-27 — Continuidade Pós-Onda & Política de Zero Desistência em `/goal` e `/swarm`
- **Contexto:** O dono determinou que, mesmo após concluir todas as ondas planejadas, se a meta/enigma não foi atingida, a máquina deve replanejar a rota automaticamente e continuar em loop procurando novas estratégias — sendo proibido desistir ou declarar o objetivo inválido/inviável/impossível.
- **Decisão:** Remover `INVIÁVEL / ESCALAR` e os tetos de desistência (`máx. 2 ciclos` em `goal-judge`, `teto de 2 pivôs` em `autonomous_marathon_loop`, `Parar se atingir <N ondas / X horas>` em `marathon_goal_template.md`), instituir `RETOMAR / REPLANEJAR` com registro verificável (*família esgotada × nova variável estrutural* em `DECISIONS.md` + `devils-advocate` + `owner-proxy` + refresh de `STATUS.md`/`HANDOFF.md`), formalizar `PAUSADO_POR_FRONTEIRA_OU_COTA` (pausa distinta de desistência para reset de cota via `schedule` ou aval de fronteira/insumo externo), alinhar `rules/AGENTS.md` §6.2/§6.3/§6.7, `owner-proxy.md`, `swarm_orchestration/SKILL.md`, `dynamic_thought_router/SKILL.md`, e adicionar gatilhos em `scripts/skill_router.py` (aval `owner-proxy` `5d5fa74c`).
- **Motivo:** Elimina encerramento prematuro sem sacrificar honestidade epistêmica, zero overfitting ou travas de segurança/fronteira.
- **Descartado:** Permitir micro-ajustes repetidos na mesma família de estratégia ou confundir falta física de cota/insumo externo com desistência da meta.

## 2026-12-27 — Limpeza Cognitiva & Eliminação de Contradições (3 Frentes)
- **Contexto:** Auditoria cognitiva (`5783c64e` + `128e300b`) mostrou `AGENTS.md` com ~5.310 tokens fixos, bloco `<skills>` YAML com ~1.451 tokens, paradoxo `owner-proxy 100%` vs. Freio `<=10%`/Modo Direto, métricas sem calculadora (`ε_t`, `P_risk`, `f(n)<0.75`, `Q>=0.95`) e 13 skills sem `references/`.
- **Decisão:** Executar cirurgia em 3 frentes (`fb3e1f9d`, `62fdae8e`, `1a3a34f2`, aprovado pelo `owner-proxy` `f243b3d3`): harmonizar `owner-proxy` (dispensado em micro-ajustes e `<=10%`), unificar ordem de saída (`Resumo mastigado -> Bloco técnico -> Fechamento RSI`), trocar métricas contínuas inventadas por critérios binários, mover templates/JSONs das skills pesadas para `references/`, cortar `description` YAML em 50% (mantendo PT/EN), e calibrar `skill_router.py` para não disparar `rigorous_analysis_protocol` em bugfixes banais.
- **Motivo:** Reduz desperdício fixo de tokens e risco de alucinação numérica sem remover nenhum veto ou invariante da Layer 0.
- **Descartado:** Apagar regras/skills ou manter `Q>=0.95` / `ε_t` contínuos sem runtime.

## 2026-12-27 — Orquestração Completa de Rules, Skills, Agentes & Hooks
- **Contexto:** Auditoria (`e41c702b` + `c381a443`) revelou 3 agentes e 4 templates órfãos, 10/16 skills sem sinal `PostToolUse`, `rule4.md` duplicando 12 KB, listas defasadas (14–15 skills) e hooks ignorando sinais pendentes em respostas curtas ou loops longos.
- **Decisão:** Executar pacote em 2 frentes disjuntas (`bf106cfa` + `e3354d2c`, aprovado pelo `owner-proxy` `b6553ce5`): conectar `code-verifier.md`/`refiner.md`/templates, atualizar `rule3.md` e `universal_prompt_refiner` para 16 skills, enxugar `rule4.md` para ponteiro SSOT, adicionar handoffs nas skills finais e desentupir `skill_router.py`, `rsi_collector.py`, `context_guard.py` e `ssot_write_gate.py` (ampliando extensões e mantendo `<111ms` no Windows).
- **Motivo:** Faz todas as peças do plugin se chamarem em cadeia sem aumentar latência nem duplicar regras.
- **Descartado:** Manter `rule4.md` duplicada ou disparar avisos sem debounce por conversa/faixa.

## 2026-12-27 — Deep Think Orquestrado & Auto-Diagnóstico em Loop (`dynamic_thought_router` + `devils-advocate`)
- **Contexto:** Faltava um mecanismo espontâneo de auto-diagnóstico pós-entrega e um protocolo prático de *Deep Think* antes da execução, fundamentado na literatura (*Self-Refine* arXiv:2303.17651, *Reflexion* arXiv:2303.11366, *Compute-Optimal Test-Time Scaling* e separação Actor–Critic).
- **Decisão:** Evoluir `skills/dynamic_thought_router/SKILL.md` *in-place* (Seção 6: Pré-Ação com refinamento socrático + $\ge 2$ hipóteses com critério de falsificação; Pós-Entrega com auto-diagnóstico + crítica limpa via `agents/devils-advocate.md` + teto $K \le 2$ + memória episódica RSI/SSOT), atualizar `agents/devils-advocate.md`, conectar gatilhos em `scripts/skill_router.py` e ajustar 1 linha em `rules/AGENTS.md` §6.3 (contribuição do `owner-proxy` `339f7724`).
- **Motivo:** Aumenta profundidade de raciocínio e autocorreção de trajetória sem criar 17ª skill redundante nem gastar cota em tarefas triviais.
- **Descartado:** Criar um novo agente/skill concorrente ou rodar crítica pesada em tarefas simples.

## 2026-12-26 — Resumo Mastigado + Analogia Cotidiana em Toda Entrega (`AGENTS.md` §6.7)
- **Contexto:** O dono pediu respostas mais fáceis e rápidas de entender, com exemplos do dia a dia e linguagem simples.
- **Decisão:** Atualizar a regra de Boletim de Estrada em `rules/AGENTS.md` §6.7 para abrir **toda entrega** com um resumo em português simples e analogia cotidiana (1 frase em tarefas simples; 2–4 linhas em entregas maiores), mantendo paths, comandos e exit codes reais em bloco técnico separado (contribuição do `owner-proxy` `e7f7307b`).
- **Motivo:** Deixa a leitura imediata para o CEO sem sacrificar a precisão técnica nem criar textos longos em perguntas triviais.
- **Descartado:** Forçar analogias longas em perguntas triviais ou misturar o resumo informal com os dados técnicos verificados.

## 2026-12-26 — Arquitetura Anti-Amnésia de Contexto Serial (Catálogo SSOT + Gates `<90ms`)
- **Contexto:** Entre sessões/semanas, agentes recriavam scripts de teste, filtros e auditorias do zero (`*_v2`), esquecendo módulos e descobertas já validados anteriormente.
- **Decisão:** Implementar catálogo dual-format (`.planning/ssot_registry.json` + `PROJECT_SSOT_CATALOG.md` via `scripts/ssot_catalog.py`), `scripts/ssot_write_gate.py` (`PreToolUse` em `write_file`), proteção anti-bypass via shell em `scripts/hook_guard.py`, Pre-Bootstrap SSOT + Drift Tracker em `scripts/skill_router.py`, `scripts/search_memory.py --root <cwd> --summary`, `python -S` padronizado em `hooks.json`, e integração nos templates, `refiner.md`, `autonomous_marathon_loop` e `goal-judge.md` (respaldado por `73c16344` e `c1dbc3b1`).
- **Motivo:** Torna o reuso e a composição em Harness Único mecanicamente verificáveis entre sessões, sem deadlock em Modo Maratona overnight e mantendo `<85ms` de latência média no Windows.
- **Descartado:** Jaccard por similaridade de nome no `PreToolUse` (gerava falso positivo em `test_auth_integration.py`) e `"ask"` bloqueante durante Modo Maratona.

## 2026-12-26 — Protocolo de Auditoria Reversa & Anti-Hipnose de Overfit ($X \to \Delta \to Y$)
- **Contexto:** Faltava um método operacional passo-a-passo para materializar a Regra 8 de `AGENTS.md` (assumir autoria na divergência $X \ne Y$ e construir adaptação duradoura em vez de remendo pontual/overfit).
- **Decisão:** Reforçar a Regra 8 em `rules/AGENTS.md` (usando *Mudança de Cenário/Ambiente*), concentrar o protocolo `<reverse_divergence_audit>` (4 passos cobrindo todo o espectro de falhas — lógica, concorrência, dados, runtime e cenário — + travas de *Preservação de Sinal Bom* e *Teste em Condições Distintas com escape epistêmico*) em `skills/rigorous_analysis_protocol/SKILL.md` como SSOT, e adicionar gancho enxuto em `skills/autonomous_marathon_loop/SKILL.md` §3 (contribuições do `owner-proxy` `6e0f5882` e `da7cb9f9`).
- **Motivo:** Fecha o ciclo entre persistência autônoma e evolução adaptativa duradoura em qualquer domínio sem vocabulário nichado, sem duplicar regras e sem criar 17ª skill redundante.
- **Descartado:** Duplicar o protocolo inteiro em duas skills, limitar o diagnóstico apenas a "regimes", ou exigir $\ge 2$ condições históricas sem escape `unknown` em domínios de amostra única.

## 2026-12-26 — Skill Universal `autonomous_marathon_loop` + Auto-Roteamento
- **Contexto:** Missões longas em loop contínuo (overnight/maratona) dependiam de prompts extensos e nichados repetidos manualmente a cada sessão.
- **Decisão:** Criar `skills/autonomous_marathon_loop/SKILL.md` (100% agnóstica de domínio, com bootstrap silencioso, ciclo fechado `Diretor -> owner-proxy -> execução adaptativa -> @verifier -> checkpoint`, separação tese vs. defeito de implementação, diagnóstico granular caso-a-caso, reabertura evoluída, Modo Overdrive com piso de emergência `<= 2%`, Anti-Loop Burro com teto de 2 pivôs e saída exclusiva via `goal-judge`), conectar gatilhos compostos em `scripts/skill_router.py` e atualizar `rules/AGENTS.md` §6.3 para 16 skills (ressalvas/contribuições do `owner-proxy` `1b6285b2`).
- **Motivo:** Torna o fluxo de maratona reutilizável em qualquer projeto/domínio sem poluir `rules/AGENTS.md` nem disparar falso positivo em prompts comuns.
- **Descartado:** Colocar regras de loop infinito ou termos de nicho (trading) em `rules/AGENTS.md`, ou usar `"loop"` isolado como gatilho no `skill_router.py`.

## 2026-12-24 — Calibração do `owner-proxy` para Sócio Construtivo (Fim do Viés Pessimista)
- **Contexto:** O prompt anterior de `agents/owner-proxy.md` continha apenas perguntas defensivas e tratava falhas passadas como veto perpétuo, fazendo o agente bloquear ideias criativas do dono e reaberturas com estrutura evoluída em vez de co-criar caminhos com o Diretor.
- **Decisão:** Reformular `agents/owner-proxy.md` (e adicionar ajuste de 1 frase em `rules/AGENTS.md` §6.7) para: (1) exigir *steelmanning* e co-criação ("como fazer dar certo?" dentro da proposta do dono), (2) diferenciar repetição cega de reabertura evoluída com mudança estrutural nomeada, (3) equilibrar Risco × Upside e incluir o veredito `APROVADO_COM_CONTRIBUICAO`, e (4) manter `BLOQUEIA` para risco destrutivo, desvio da meta, desperdício grave de tempo/cota ou repetição idêntica sem mudança estrutural (ressalvas do `owner-proxy` `3f9855e3`).
- **Motivo:** Elimina pessimismo automático e trava anti-criatividade sem cair em carimbo otimista (*rubber-stamp*) nem inflar `rules/AGENTS.md`.
- **Descartado:** Remover desperdício grave de cota dos critérios de `BLOQUEIA` ou expandir o detalhamento dentro de `rules/AGENTS.md`.

## 2026-12-23 — Roteamento Autônomo de Skills (`skill-auto-router` + Frontmatter Bilíngue PT/EN)
- **Contexto:** Skills dependiam da memória passiva do modelo e tinham `description` apenas em inglês com jargão interno, reduzindo a frequência de ativação em tarefas reais.
- **Decisão:** Criar `scripts/skill_router.py` (`PreInvocation` + `PostToolUse` em `edit_file|write_file|invoke_subagent|swarm`, executado via `python -S`, ~119ms no Windows), integrar sinal de erros de porta/lock no `scripts/rsi_collector.py` (sem processo extra em `run_command`), usar limiar `score >= 2` com verbos imperativos PT/EN e texto obrigatório no `PreInvocation`, manter teto de **1–2 skills** com debounce por `(conversationId, skill)`, excluir agentes de governança (`owner-proxy`, `devils-advocate`, `goal-judge`) e arquivos de teste/config do `PostToolUse`, descobrir skills locais do Polo de Projeto (`.agents/skills/*/SKILL.md` por nome exato ou `>= 2` tokens) e atualizar as 15 `description` YAML com gatilhos proativos bilíngues PT/EN.
- **Motivo:** Eleva a autonomia e frequência de uso das skills sem inflar contexto nem queimar cota em prompts triviais (ressalvas do `owner-proxy`).
- **Descartado:** Registrar evento `SessionStart` não testado (substituído por check de onboarding no `PreInvocation` quando `initialNumSteps <= 2`) e injetar 3+ skills ou repetir lembretes no mesmo chat.

## 2026-12-22 — Pool Único de Cota & Dois Eixos (`Neon Medium` vs. `Helium`)
- **Contexto:** Benchmarks empíricos de assinatura e latência mostraram que: (a) cálculo de cota ≠ preço bruto de token; (b) `Helium` consome ~31%+ menos cota que `Neon Medium` no trabalho árduo (e `Helium` > `Hydrogen`); (c) `Helium High` (~11m16s) é zona morta perto de `Helium XHigh` (~13m22s) com qualidade bem inferior; (d) `Neon Medium` (~1% cota / 15m) é o *sweet spot* da família Neon, enquanto `Neon High` (~3% cota / 24m) e `Neon XHigh` (~5% cota / 34m) custam 3×–5× mais cota; (e) todos os modelos Gemini (**Neon + Helium**) compartilham o mesmo pool único de cota.
- **Decisão:** Roteamento em **2 eixos**: **`Gemini Neon (Medium)` para pensar/orquestrar/auditar arquitetura**; **`Gemini Helium` para trabalho árduo** (`Low` ~58s mecânica/monitor, `Medium` ~3m43s padrão geral incluindo pesquisa e `@verifier`, `XHigh` ~13m22s último recurso de execução pesada). Em 10–20% de cota, deslocar tarefas não críticas para `Helium Medium`/`Low`.
- **Descartado:** **`Gemini 4 Carbon`**, **`Helium High`** (zona morta), **`Neon High`** e **`Neon XHigh`** (fora da rota automática; `Neon XHigh` só por pedido explícito do usuário), e qualquer instrução de "trocar de família" para contornar cota esgotada.

## 2026-12-19 — Hierarquia de Modelos v6.0
- **Decisão:** `Gemini Neon (Medium)` como orquestrador/raciocínio; `Gemini Helium (Low / Medium / XHigh)` como executores (`Medium` padrão geral para pesquisa, análise, execução e `@verifier`; `Low` simples/monitor; `XHigh` último recurso para codificação ou análise extremamente complexa).
- **Motivo:** separação clara sem zonas cinzentas e melhor custo-benefício no uso real.
- **Descartado:** **Gemini 4 Carbon** (fora de uso) e tier **`high`** (fora da rota padrão).

## 2026-12-19 — Regra Única Sempre Ativa (`rules/AGENTS.md`)
- **Decisão:** concentrar todos os invariantes ativos em `rules/AGENTS.md`, mantendo `rule1..3.md` apenas como referências expandidas.
- **Motivo:** o loader de plugins do Antigravity injeta exclusivamente `rules/AGENTS.md` em todo turno.
- **Descartado:** depender de `rule1..3.md` para carregamento automático (não acontece).

## 2026-12-19 — `mcp_config.json` Vazio no Plugin
- **Decisão:** deixar `"mcpServers": {}` em `mcp_config.json`.
- **Motivo:** `browser-mcp` já está instalado globalmente; mantê-lo no plugin montava duas cópias idênticas das mesmas ferramentas.

## 2026-12-19 — `SKILL.md` Enxuto + `references/`
- **Decisão:** mover blocos longos de código de `hardened_clean_architecture`, `modern_ui_craft` e `tactile_audio_sfx` para `references/`.
- **Motivo:** reduziu 76%–82% do tamanho carregado por ativação sem perder nenhum exemplo.

## 2026-12-19 — `/swarm` por Raias (2–3 Camadas) + Limites Externos
- **Decisão:** organizar enxames com **Diretor (`Gemini Neon (Medium)`) → [Lead opcional em 8+ workers] → Raias de Especialistas (`Helium`) + `@verifier` (`Medium` padrão; `XHigh` só alto risco)**, usando [`templates/swarm_org_template.md`](templates/swarm_org_template.md).
- **Motivo:** entrega especialização real sem *telefone sem fio*; travas externas (`hooks.json` + aprovação humana no Polo Global do RSI) evitam atalhos fora do escopo.
- **Descartado:** hierarquia rígida de 5 camadas (`diretor → gerente → coordenador → gestor → especialista`).

## 2026-12-19 — Rotação Autônoma de Chat & Advogado do Diabo
- **Decisão:** hook `context-health-guard` (`PreInvocation`, debounce em 120/200/280 passos) + `.planning/templates/handoff_template.md` + `agents/devils-advocate.md` (contexto limpo após 2 falhas seguidas ou expansão de escopo).
- **Motivo:** previne perda de precisão em chats longos e quebra viés de confirmação sem teatro de "auto-debate" no mesmo contexto.

---

## Gotchas (Armadilhas Já Resolvidas)

> Formato curto: **Sintoma → Causa raiz → Fix → Como evitar**.

### `rule1..3.md` não aplicavam automaticamente fora do plugin
- **Sintoma:** regras de modelo, quota e `/swarm` não apareciam em `<user_rules>` em novos turnos.
- **Causa raiz:** o loader de plugins do Antigravity injeta exclusivamente `rules/AGENTS.md`.
- **Fix:** núcleo sempre ativo consolidado em `rules/AGENTS.md`; `rule1..3.md` ficaram como referência expandida.
- **Como evitar:** toda regra que precisar valer em todo turno deve entrar em `rules/AGENTS.md`.

### `browser-mcp` aparecia duplicado
- **Sintoma:** duas cópias das mesmas 40+ ferramentas do `browser-mcp` montadas simultaneamente.
- **Causa raiz:** servidor declarado em `mcp_config.json` do plugin além do `browser-mcp` global.
- **Fix:** `mcp_config.json` limpo (`"mcpServers": {}`).
- **Como evitar:** antes de adicionar um MCP ao plugin, conferir se ele já existe globalmente.

### Rajada de `image-generator` gerou `HTTP 429` / `503`
- **Sintoma:** 4 chamadas paralelas (ou 2 seguidas) de geração de imagem falharam por limite/capacidade.
- **Causa raiz:** concorrência alta no endpoint de imagem.
- **Fix:** disparar 1 imagem por vez; se retornar `503`/`429`, parar e não entrar em retry loop.
- **Como evitar:** em geração de mídia, preferir lotes sequenciais curtos.
