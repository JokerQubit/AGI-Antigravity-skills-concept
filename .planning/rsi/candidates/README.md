# RSI Candidates (`.planning/rsi/candidates/`)

Este diretório recebe **rascunhos automáticos** gerados por `scripts/rsi_collector.py` sempre que a mesma assinatura de erro aparece `>= 2` vezes em `.planning/post_mortem/friction_log.jsonl`.

## Política de Autonomia em 3 Camadas
1. **Camada 0 — Sensor (100% autônoma):** registra apenas falhas reais em `friction_log.jsonl` (zero ruído em execuções bem-sucedidas, saída `{}` sempre).
2. **Camada 1 — Polo de Projeto (autônoma com verificação):** erros específicos de um repositório podem atualizar `<repo>/.agents/rules/` ou `.agents/skills/` (máx. 1 patch por sessão, sem tocar na Layer 0, validado por `code-verifier`).
3. **Camada 2 — Polo Global (proposta → aprovação humana):** alterações em `skills/*/SKILL.md`, `rules/AGENTS.md` ou `hooks.json` exigem revisão e aprovação explícita do usuário.

## Ciclo de vida do candidato
`pending_review` → `approved` (aplicado + registrado em `DECISIONS.md`) · `rejected` (ruído/caso isolado) · `ineffective` (erro reincidiu → reverter patch).
