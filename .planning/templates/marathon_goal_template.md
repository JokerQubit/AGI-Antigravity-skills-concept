# Template de Meta de Maratona (`/goal` Multi-Onda)

> Template 100% agnóstico de domínio para rodar missões autônomas em ondas longas com segurança, evidência real e parada objetiva.

```text
/goal Execute em ondas autônomas até cumprir a meta abaixo (ou parar pelos freios objetivos).

- Meta mínima obrigatória: <critério binário e verificável de pronto>
- O que conta como "melhor" (opcional): <métrica objetiva; proibido maquiar ou overfitar>
- Freio de parada:
  - Parar se cumprir a meta E fizer 2 ciclos seguidos sem melhora mensurável sobre o melhor resultado salvo.
  - Parar se atingir <N ondas / X horas>.
  - Freio de cota Gemini: em <= 10% parar novos spawns; em <= 5% salvar checkpoint em `.planning/STATUS.md` e agendar retomada via `schedule` após o reset (nunca ignorar o freio).
- Orquestração:
  - Manter o chat principal leve (só orquestrador + `STATUS.md`). Delegar leitura, código e testes para subagentes / `/swarm` em contexto limpo.
  - Consultar `agents/owner-proxy.md` em contexto limpo (`Gemini Neon (Medium)`) antes de cada onda; em `BLOQUEIA` ou empate, parar e escalar.
  - Acionar `agents/devils-advocate.md` se o mesmo erro ocorrer 2 vezes seguidas.
  - Antes de declarar o `/goal` concluído, rodar `agents/goal-judge.md` em contexto limpo (`Gemini Neon (Medium)`). Aceitar apenas `APROVADO`; se `RETOMAR` (máx. 2 ciclos), executar exatamente as pendências; se `INVIÁVEL / ESCALAR`, parar e reportar no Boletim de Estrada.
- Fronteiras: respeitar integralmente `.planning/OWNER_CHARTER.md` e `.planning/DECISIONS.md`.
- Fechamento por onda: atualizar `.planning/STATUS.md` (Boletim de Estrada), `.planning/DECISIONS.md` e lições técnicas em `.agents/skills/`.
```
