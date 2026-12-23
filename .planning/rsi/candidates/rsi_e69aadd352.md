# RSI Candidate — `rsi_e69aadd352`

- **Status:** `pending_review`
- **Criado em:** 2026-12-22T18:20:25Z
- **Ocorrências:** 2
- **Ferramenta:** `run_command`
- **Repo / CWD exemplo:** `d:\trading`
- **Comando exemplo:** `python -c "
import json, pathlib
import numpy as np, pandas as pd
import pyarrow.parquet as pq

print('=== 1. GEN-2 STAGE A EXACT KEYS & BREAKDOWN ===')
d = json.loads(pathlib.Path('d:/trading/.planni`
- **Erro exemplo:** `Command exited with code 1: +                                                               ~~~~~~~~~~~ |     + CategoryInfo          : InvalidArgument: (:) [], ParameterBindingException |     + FullyQualifiedErrorId : IncorrectValueForCommandParameter`

## Triagem antes de aplicar
- [ ] Polo correto: **Projeto** (`.agents/rules/` ou `.agents/skills/`) vs. **Global** (`skills/*/SKILL.md` / proposta para `rules/AGENTS.md`)
- [ ] Já existe skill/regra que cobre isso? Preferir ajustar `description` YAML ou trecho existente (zero duplicação)
- [ ] Severidade monótona: não relaxa testes, tipos, locks ou travas de segurança
- [ ] Critério de rollback: se `rsi_e69aadd352` reaparecer nas próximas 2 sessões após o patch, marcar como `ineffective` e reverter
