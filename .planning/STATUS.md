# Project Status — `agi-research` (Hyper-Cortex v6.0)

> Painel único de retomada rápida. Mantenha enxuto (20–30 linhas). Artefatos de missões encerradas vão para `.planning/archive/YYYY-MM-DD_<slug>/`.

- **Modo atual:** `DIRECT_OPERATIONAL` (manutenção e governança do plugin)
- **Última atualização:** 2026-12-22
- **Branch / Base:** `main` sincronizada com `origin/main`

## Em andamento / Próximo passo
- [ ] Atualizar `.planning/project_neural_map.json` + `PROJECT_NEURAL_MAP.md` quando entrar nova mudança estrutural
- [ ] Validar em uma tarefa real em outro repositório o fluxo `/goal` + `hooks.json` + `agents/`

## Concluído nesta rodada
- [x] Matriz de modelos atualizada em 2 eixos + pool único: `Gemini Neon (Medium)` (~1% cota) para pensar/orquestrar; `Gemini Helium (Low / Medium / XHigh)` (~31%+ economia de cota) para executar (`Medium` padrão geral; `XHigh` último recurso; `Carbon`, `Helium High`, `Neon High` e `Neon XHigh` excluídos)
- [x] Núcleo sempre ativo consolidado em `rules/AGENTS.md` (único arquivo de regra injetado pelo loader de plugins)
- [x] Ferramentas e caminhos corrigidos (`image-generator`, `read_file`, caminho absoluto de `sfx_tool.py`, enums de `invoke_subagent.Model`)
- [x] `browser-mcp` duplicado removido de `mcp_config.json`
- [x] Artefatos legados v5.0 arquivados em `.planning/archive/2026-10-12_v5_legacy/`
- [x] Planejamento e research estruturados: `investigations/INDEX.md`, `ROADMAP.md`, `DECISIONS.md`, `templates/` e gate `Research first / Plan first / Execute now` em `agents/refiner.md`
- [x] Sensor RSI Camada 0 ligado: `scripts/rsi_collector.py` (`PostToolUse` em `hooks.json`) + `.planning/rsi/candidates/README.md`
- [x] Template `/swarm` por raias (2–3 camadas) adicionado em `.planning/templates/swarm_org_template.md` e registrado em `DECISIONS.md`
- [x] `README.md` totalmente atualizado com as 4 imagens ambientais sem texto (`hc_v6_env_hero.jpg`, `hc_v6_env_planning.jpeg`, `hc_v6_env_swarm.jpeg`, `hc_v6_env_rsi.jpeg`)
- [x] Memória e research evoluídos: `Válido até` + `Destino` em `investigations/INDEX.md` e `research_template.md`, `Gotchas` em `DECISIONS.md` e busca local `scripts/search_memory.py`
- [x] Rotação autônoma de contexto e anti-hipnose ativos: `scripts/context_guard.py` (`PreInvocation` em `hooks.json`), `.planning/templates/handoff_template.md`, `agents/devils-advocate.md` e `AGENTS.md` §6.5

## Bloqueios / Decisões pendentes
- Nenhum. Repositório limpo e pronto para a próxima sessão.
