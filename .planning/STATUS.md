# Project Status — `agi-research` (Hyper-Cortex v6.0)

> Painel único de retomada rápida. Mantenha enxuto (20–30 linhas). Artefatos de missões encerradas vão para `.planning/archive/YYYY-MM-DD_<slug>/`.

- **Modo atual:** `DIRECT_OPERATIONAL` (manutenção e governança do plugin)
- **Última atualização:** 2026-12-30
- **Branch / Base:** `main` (local à frente de `origin/main` após validação)

## Boletim de Estrada
- **Norte:** Manter o plugin ágil, rigoroso e alinhado à visão criativa do dono — com skills ativando sozinhas, loop contínuo de replanejamento pós-ondas sem desistência, rotação automática de chats longos e `owner-proxy` construtivo.
- **Onde estamos:** Implementamos a **Rotação Automática de Chat** (`scripts/rotate_chat.py` + `scripts/context_guard.py` dual-metric por passos e tamanho do `transcript.jsonl`, com bootstrap único no chat novo, fallback manual e padrão `--idle` / `--auto-start --marathon` explícito), alinhada a `AGENTS.md` §6.5, `autonomous_marathon_loop` §4 e `handoff_template.md`.
- **Resultado do `owner-proxy` (`235f0f67`):** `APROVADO_COM_CONTRIBUICAO` — padrão `--idle`, última chamada de ferramenta do turno, escrita atômica com TTL/cap (100 entradas) em `.agi_chat_rotations.json` e fallback gracioso se a API local falhar.
- **Falta:** Validar em tarefa real em outro repositório e atualizar `hub_sha256` em `D:\trading\.agents\spoke_manifest.json` na próxima sessão lá.

## Em andamento / Próximo passo
- [ ] Validar em uma tarefa real em outro repositório o fluxo `/goal` + `hooks.json` (`skill-auto-router` + `context-health-guard`) + `rotate_chat.py`

## Concluído nesta rodada
- [x] `scripts/rotate_chat.py` (CLI stdlib-only para `ConversationService`: `--idle`/`--auto-start`/`--marathon`, título sequencial, preservação de projeto/grupo/modelo, idempotência, cooldown e fallback manual)
- [x] `scripts/context_guard.py` atualizado (métrica dupla passos + `transcript.jsonl`, filtro de subagentes, supressão leve em maratona e bootstrap único no chat novo)
- [x] `rules/AGENTS.md` §6.5, `skills/autonomous_marathon_loop/SKILL.md` §4, `.planning/templates/handoff_template.md`, `DECISIONS.md` e Mapa Neural atualizados
- [x] `rules/AGENTS.md` (§5.10 + §6.2/§6.7, 22.769 bytes < 24 KB), `rules/rule1.md` (§2.8) e `rules/rule2.md` (§1) atualizados com Continuidade Pós-Onda & Loop de Replanejamento universal
- [x] Contradição `MACRO_DRAWDOWN_FROZEN` removida de `skills/adaptive_token_governance/SKILL.md` §5 (`[ROUTE_REPLAN_REQUIRED]`) e `skills/swarm_orchestration/SKILL.md` §1.2.6 generalizado
- [x] `scripts/skill_router.py` atualizado e validado (`pos_exact`, `pos_var`, `neg_bug`, `neg_stop`)

## Bloqueios / Decisões pendentes
- Nenhum. Repositório pronto para validação final.
