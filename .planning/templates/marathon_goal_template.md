# Template de Meta de Maratona (`/goal` Multi-Onda)

> Template 100% agnóstico de domínio para rodar missões autônomas em ondas longas com segurança, evidência real e parada objetiva.

```text
/goal Execute em ondas autônomas em loop até cumprir integralmente a meta abaixo (Zero Desistência).

- Meta mínima obrigatória: <critério binário e verificável de pronto>
- O que conta como "melhor" (opcional): <métrica objetiva; proibido maquiar ou overfitar>
- Continuidade Pós-Onda & Zero Desistência:
  - Mesmo após concluir todas as ondas originalmente planejadas, se a meta/enigma não foi atingida, é proibido parar, desistir ou marcar como inválido/inviável/impossível.
  - Replanejar a rota automaticamente com nova família de estratégias (registrando *família esgotada × nova variável estrutural* em `.planning/DECISIONS.md`, atualizando `STATUS.md`/`HANDOFF.md` e rodando `devils-advocate` + `owner-proxy` em contexto limpo) e continuar em loop até resolver.
- Pausa vs. Desistência (`PAUSADO_POR_FRONTEIRA_OU_COTA`):
  - Limite físico de cota Gemini: em <= 10% parar novos spawns; em <= 5% (ou <= 2% em Overdrive) salvar checkpoint em `.planning/STATUS.md` + `.planning/HANDOFF.md` e agendar retomada automática via `schedule` após o reset (pausar por cota não é desistir).
  - Fronteira de `OWNER_CHARTER.md` ou insumo externo ausente: tentar rota de contorno compatível; pausar apenas para pedir aval/insumo daquela fronteira.
- Orquestração:
  - Manter o chat principal leve (só orquestrador + `STATUS.md`). Delegar leitura, código e testes para subagentes / `/swarm` em contexto limpo.
  - Consultar `agents/owner-proxy.md` em contexto limpo (`Gemini Neon (Medium)`) antes de cada onda; se `BLOQUEIA` uma tática, usar rota alternativa.
  - Acionar `agents/devils-advocate.md` se o mesmo erro ocorrer 2 vezes seguidas.
  - Antes de declarar o `/goal` concluído, rodar `agents/goal-judge.md` em contexto limpo (`Gemini Neon (Medium)`). Encerrar apenas com `APROVADO`; em `RETOMAR / REPLANEJAR`, executar imediatamente o próximo ciclo com nova família de estratégias.
- Fronteiras: respeitar integralmente `.planning/OWNER_CHARTER.md` e `.planning/DECISIONS.md`.
- Fechamento por onda: atualizar `.planning/STATUS.md` (Boletim de Estrada), `.planning/DECISIONS.md` e lições técnicas em `.agents/skills/`.
```
