# Roadmap — `agi-research` (Hyper-Cortex v6.0)

> Visão única de prioridade. Máximo de **1–2 itens em "Agora"** para evitar *scope creep*. Estado instantâneo fica em [`STATUS.md`](STATUS.md); decisões registradas em [`DECISIONS.md`](DECISIONS.md).

## Agora (em foco)
- [x] Consolidar e commitar as mudanças v6.0 (matriz 2 eixos `Neon Medium` + `Helium Low/Medium/XHigh` com pool único, `AGENTS.md` unificado, `agents/`, `hooks.json`, `references/`, planejamento enxuto).

## Próximo
- [ ] Atualizar `.planning/project_neural_map.json` e `PROJECT_NEURAL_MAP.md` para refletir `agents/`, `hooks.json`, `references/` e os novos artefatos de planejamento.
- [ ] Validar na prática o carregamento automático do `hooks.json` e das skills enxutas em uma tarefa real em outro repositório.

## Estacionamento (ideias para depois)
- Revisar e, se útil, enxugar mais 2 skills longas (`universal_prompt_refiner`, `adaptive_token_governance`) movendo exemplos JSON para `references/`.
- Avaliar se vale manter `inv_001..inv_023` em `investigations/` ou mover versões v5 antigas para `archive/investigations_v5/`.

## Concluído / Descartado
- [x] Matriz de modelos em 2 eixos + pool único (`Neon Medium` ~1% cota para pensar; `Helium Low/Medium/XHigh` ~31%+ mais econômico para executar; `Carbon`, `Helium High`, `Neon High` e `Neon XHigh` excluídos da rota automática).
- [x] Consolidação sempre ativa em `rules/AGENTS.md` + correção de nomes de ferramentas (`image-generator`, `read_file`, enums `invoke_subagent.Model`).
- [x] Remoção do `browser-mcp` duplicado em `mcp_config.json`.
- [x] Arquivo de legado v5.0, criação de `STATUS.md`, `agents/`, `hooks.json` e split `references/` nas 3 skills maiores.
- [x] Sensor RSI Camada 0 (`scripts/rsi_collector.py` + `friction_log.jsonl` + `.planning/rsi/candidates/`).
- [x] Template de `/swarm` por raias em 2–3 camadas ([`templates/swarm_org_template.md`](templates/swarm_org_template.md)).
- [~] *Descartado:* manter Carbon como reserva extrema ou usar tier `high` (ver [`DECISIONS.md`](DECISIONS.md)).
