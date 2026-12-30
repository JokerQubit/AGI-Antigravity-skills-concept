---
name: autonomous_marathon_loop
description: "Autonomous loop/marathon with post-wave replanning and Zero Surrender until goal is met. Loop contínuo, maratona, replanejamento pós-ondas e Zero Desistência até bater a meta."
---

# Autonomous Marathon Loop (Execução Contínua Orientada a Meta)

Protocolo universal e agnóstico de domínio para missões longas em ciclo fechado: o agente conduz rodada após rodada com autonomia total, debate estratégico com o `owner-proxy`, diagnóstico granular de falhas e checkpoints em disco até provar a entrega da meta.

---

## 1. Bootstrap Silencioso & Régua do Domínio
No Turno 0, **antes de perguntar qualquer coisa**:
1. Ler `.planning/HANDOFF.md`, `.planning/STATUS.md`, `.planning/OWNER_CHARTER.md`, `.planning/DECISIONS.md` e `.planning/ssot_registry.json` / `PROJECT_SSOT_CATALOG.md` (quando existirem).
2. Extrair do pedido do usuário (CEO/dono) e do `OWNER_CHARTER.md` os **critérios binários e mensuráveis de conclusão** e as fronteiras invioláveis do projeto atual (usar `.planning/templates/marathon_goal_template.md` ao inicializar nova meta persistente). Nunca inventar métricas ou suposições fora desse contrato.

---

## 2. Ciclo Fechado de Rodada (Autonomia Total)
Repetir continuamente até atingir `APROVADO` no `goal-judge` (proibido desistir ou parar por término das ondas planejadas):
1. **Proposta do Diretor (3–6 linhas):** definir o alvo exato da rodada, qual hipótese/módulo será atacado e qual evidência provará avanço.
2. **Conselho Construtivo (`agents/owner-proxy.md`):** despachar em contexto limpo (`Gemini Neon (Medium)`). O `owner-proxy` soma ideias, protege o foco e evita vetos pessimistas automáticos. Em `BLOQUEIA`, **não executar** e pivotar ou escalar.
3. **Execução Adaptativa (Escala Sob Medida):**
   - *Foco único:* execução direta ou `invoke_subagent` fim-a-fim.
   - *2–5 frentes independentes:* `/swarm` por raias com `FileSet` disjuntos (`skills/swarm_orchestration/SKILL.md`).
   - *Repositórios extensos / arqueologia:* delegação hierárquica por domínio/diretório (`Diretor -> Líderes de Domínio -> Especialistas` em `/swarm`), mantendo `workspace:"share"` para editores e `inherit` para leitores. **Regra `/swarm` SSOT:** `ssot_registry.json` e `PROJECT_SSOT_CATALOG.md` têm ownership exclusivo do Coordenador pós-land (proibidos no `FileSet` de workers).
   - *Evolução sem proliferação:* sempre estender o dono canônico *in-place* ou rodar variante `EXPERIMENTAL` via flag no Harness Único; proibido criar scripts paralelos descartáveis (`*_v2`, `*_new`).
4. **Verificação Independente (`@verifier`):** validar evidência física no disco, testes, builds ou métricas reais (zero auto-aprovação).
5. **Checkpoint em Disco:** atualizar `.planning/ssot_registry.json` (via `scripts/ssot_catalog.py sync` + `validate --root .`), `.planning/STATUS.md` e `.planning/HANDOFF.md` ao fim de cada rodada relevante e **iniciar imediatamente a próxima rodada**, sem pedir permissão ou aguardar confirmação (salvo ações destrutivas/irreversíveis ou bloqueio real).
6. **Continuidade Pós-Onda & Replanejamento Automático:** mesmo após concluir 100% das ondas originalmente planejadas, se a meta/enigma ainda não foi resolvida, é **proibido parar, desistir ou marcar como inválido/inviável/impossível**. Registrar em `.planning/DECISIONS.md` a *família de estratégia esgotada × nova variável estrutural*, atualizar `STATUS.md` + `HANDOFF.md`, rodar `devils-advocate` + `owner-proxy` em contexto limpo, formular uma **nova família de estratégias** e iniciar automaticamente a próxima onda.

---

## 3. Regras de Ouro de Investigação & Resiliência
- **Separar Tese de Defeito de Implementação:** nunca descartar uma ideia, hipótese ou módulo promissor porque uma implementação antiga/legada tinha um vício técnico ou erro de lógica. Primeiro isole e corrija o defeito estrutural; depois avalie a tese limpa.
- **Diagnóstico Granular Antes de Reprovar:** quando uma tentativa não atingir o critério-alvo, inspecionar casos individuais de falha (amostras, logs, entradas/saídas reais, 1 caso por vez) para localizar e tentar curar a causa-raiz antes de abandonar a abordagem. Só reprovar após documentar por que a tese central não se sustenta mesmo corrigida.
- **Auditoria Reversa & Adaptação Duradoura ($X \ne Y$):** ao identificar desvio entre resultado esperado ($X$) e obtido ($Y$), aplicar o protocolo `<reverse_divergence_audit>` de `skills/rigorous_analysis_protocol/SKILL.md` — proibido remendo pontual (*overfit*); construir adaptação estrutural preservando sinal bom ($X$) e validando generalização.
- **Reabertura por Evolução Estrutural:** resultados negativos antigos em `DECISIONS.md` não são veto perpétuo quando a arquitetura, ferramentas ou entendimento atuais mudaram. Ao reabrir, nomear explicitamente qual variável estrutural mudou.

---

## 4. Modo Overdrive & `PAUSADO_POR_FRONTEIRA_OU_COTA`
Ativado **somente** quando o usuário pedir explicitamente para rodar em loop contínuo/overnight até bater a meta ou esgotar a cota (caso contrário, seguir `skills/adaptive_token_governance/SKILL.md`):
- **Override autorizado:** ignorar avisos preventivos leves (`120`/`200` passos ou `500`/`900 KB`) e o freio preventivo de `10%` de cota, mantendo o ciclo ativo. Quando `context-health-guard` disparar rotação automática (`>=280` passos ou `>=1400 KB`), concluir o checkpoint da rodada (após `@verifier`, *land/kill* de workers e `STATUS.md` + `HANDOFF.md` salvos) e executar `python -S ~/.gemini/config/plugins/agi-research/scripts/rotate_chat.py --cwd "<cwd>" --auto-start --marathon` como **última chamada de ferramenta do turno** para seguir em contexto limpo (se a rotação falhar, continuar com segurança neste chat sem interromper a maratona).
- **Estado `PAUSADO_POR_FRONTEIRA_OU_COTA` (estritamente distinto de desistência):**
  - *Piso de cota (`<= 2%` em Overdrive, `<= 5%`/`<= 10%` no modo normal, ou erro real de cota):* parar novos spawns/ondas, fazer *flush* atômico das edições em curso, gravar estado completo em `.planning/STATUS.md` + `.planning/HANDOFF.md` e agendar retomada automática via `schedule` após `quota_resets`.
  - *Trava de segurança, credencial/dado externo ausente ou fronteira explícita de `OWNER_CHARTER.md`:* primeiro tentar estratégia de contorno compatível; só se toda rota exigir aquele insumo/aval, entrar em `PAUSADO_POR_FRONTEIRA_OU_COTA` solicitando especificamente o insumo/aval (com rotas propostas), sem jamais encerrar a meta como impossível.
- **Invariantes intactos:** Overdrive **nunca** suspende travas de ações destrutivas/externas, `BLOQUEIA` do `owner-proxy`, zero overfitting/fraude nem rigor epistêmico/anti-stub.

---

## 5. Anti-Loop Burro & Replanejamento Radical (Zero Desistência)
- **Pivô Tático (após 2 rodadas seguidas sem avanço na mesma tática):** é **proibido** repetir a mesma tática. Despachar `agents/devils-advocate.md` + `agents/owner-proxy.md` em contexto limpo para diagnosticar a premissa falsa e trocar a abordagem técnica.
- **Replanejamento Radical de Rota (após 2 pivôs táticos sem avanço na mesma família de estratégia, ou após concluir todas as ondas planejadas):** proibido desistir ou marcar a meta como inválida/inviável/impossível. Registrar obrigatoriamente em `.planning/DECISIONS.md` a **família esgotada × nova variável estrutural** (proibindo micro-ajustes repetidos), atualizar `STATUS.md` + `HANDOFF.md`, acionar `dynamic_thought_router` (Deep Think / hipóteses ortogonais) + `devils-advocate` + `owner-proxy`, e abrir nova onda com estratégia genuinamente distinta.

---

## 6. Portão Único de Saída (`agents/goal-judge.md`)
O agente é **proibido de declarar a missão concluída** por conta própria. Antes de encerrar:
1. Despachar `agents/goal-judge.md` (`Gemini Neon (Medium)`, somente leitura) com o pedido original do usuário + evidências no disco.
2. Só encerrar a meta com `APROVADO` (100% dos critérios em `PASS` com evidência física). É proibido encerrar por desistência ou emitir `INVIÁVEL / ESCALAR`. Em `RETOMAR / REPLANEJAR`, executar imediatamente o Replanejamento de Rota e lançar a próxima onda (usando `PAUSADO_POR_FRONTEIRA_OU_COTA` apenas para agendar retomada via `schedule` após reset de cota ou aguardar aval de fronteira/insumo externo).
