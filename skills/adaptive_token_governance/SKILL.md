---
name: adaptive_token_governance
description: "Model routing (Neon Medium vs Helium), token/quota budgets, <=10% quota brake, drawdown & resumption. Escolha de modelo, economia de cota/tokens, drawdown ou pausa <=10%."
---

# Adaptive Token Governance & Model Routing Playbook — v6.0

Playbook soberano de economia computacional, roteamento de modelos e blindagem contra exaustão de quota do **Hyper-Cortex v6.0**.

> **SSOT & Cross-References:** A **Hierarquia Oficial de Modelos v6.0**, exclusões (`Carbon`, `Helium High`, `Neon High`, `Neon XHigh`), regra de pool único (Neon + Helium) e uso explícito de `model` no `/swarm` residem exclusivamente em [`AGENTS.md`](../../rules/AGENTS.md) §6.1 e [`rule2.md`](../../rules/rule2.md) §3.1. Ingestão Época 0 reside em [`universal_prompt_refiner`](../universal_prompt_refiner/SKILL.md). Topologias residem em [`dynamic_thought_router`](../dynamic_thought_router/SKILL.md). Orquestração `/swarm` reside em [`swarm_orchestration`](../swarm_orchestration/SKILL.md).

---

## 1. Princípio de Roteamento & Troca Limpa

- Decida o modelo autonomamente sem pedir troca manual ao usuário, seguindo a matriz canônica de [`AGENTS.md`](../../rules/AGENTS.md) §6.1 (**`Neon Medium` para pensar**, **`Helium Low/Medium/XHigh` para executar**, sempre com `model` explícito no `/swarm`).
- Para trocar o modelo de um worker ou de si mesmo após aviso de quota/capacidade ou escalonamento de complexidade, use `swarm{action:"model", name, model}` mantendo a conversa — nunca mate e recrie um worker apenas para trocar de modelo.
- Entre **10–20% de cota restante**, desloque tarefas não críticas de `Neon Medium` → `Helium Medium`/`Low` para reduzir o ritmo de consumo.

---

## 2. Gemini Quota `<= 10%` Circuit Breaker & Protocolo `schedule` Auto-Resumption

Para evitar travamento permanente de modelos em meio a mutações ou ondas ativas, aplica-se o **Freio Constitucional de Quota `<= 10%`**:

```text
[Antes de spawnar worker / subagente / nova onda]
          │
          ▼
  Checar quota Gemini via swarm{action:"models"} ou aviso [quota]
          │
          ├── Quota > 10%  ──▶ Prosseguir normalmente
          │
          ├── Quota <= 10% ──▶ [QUOTA_BRAKE_TRIPPED]
          │                    1. HALT PREVENTIVO: Proibido spawnar novos processos/ondas.
          │                    2. CHECKPOINT: Gravar estado exato em .planning/expediente_state.json,
          │                       .planning/ledger/txn_XXXX.json e synaptic_bus.json.
          └── Quota <= 5%  ──▶ [QUOTA_HARD_SUSPEND]
                               1. SUSPENSÃO TOTAL: Executar `manage_subagents{action:"kill_all"}`
                                  e, em `/swarm`, encerrar workers com `swarm{action:"kill"}` após landar.
                               2. AUTO-RESUME: Ler `quota_resets` (ISO-8601) e invocar `schedule`
                                  (`DurationSeconds` até `quota_resets` + margem de 30s) com Prompt
                                  apontando para o checkpoint para retomar com cota cheia.
```

### Procedimento Exato de Checkpoint & Retomada:
1. **Monitoramento Proativo:** Antes de qualquer onda `/swarm` ou `invoke_subagent` pesado, execute `swarm{action:"models"}` e inspecione `quotas.<model_id>.quota_remaining` e `quota_resets`.
2. **Ação no Limite (`<= 10%`):**
   - Não inicie novos workers nem novas ondas. Workers já em execução terminam apenas a escrita atômica corrente.
   - Grave em `.planning/expediente_state.json` (`status: "PAUSED_QUOTA_BRAKE"`, `resume_at: "<quota_resets>"`, `next_action: "..."`) e registre a transação em `.planning/ledger/txn_XXXX.json`.
   - **Neon e Helium compartilham o mesmo pool único de cota de assinatura:** trocar de tier ou de família **não** contorna o limite.
3. **Chamada `schedule`:** Calcule `DurationSeconds = ceil(quota_resets - now) + 30` e agende com `Prompt`: *"Gemini quota reset reached. Read .planning/expediente_state.json and .planning/ledger/txn_XXXX.json, verify swarm{action:'models'} > 10%, and resume [próxima ação exata]."*

---

## 3. Orçamentos Especializados (Spoke Rule Factory & RSI)

- **Spoke Rule Factory:** Roda em **Modo Direto (0 nós em `.planning/nodes/`)** ao ancorar em repositório sem `.agents/rules/`. Extrai os dados reais do repo e compila os 4 módulos locais em `.agents/rules/` + `.agents/spoke_manifest.json`.
- **RSI (Auto-Melhoria Recursiva):** Teto `<= 15%` do orçamento da sessão, máximo **1 patch por expediente**, acionado apenas após entregas homologadas na Época IV sem afrouxar invariantes da Layer 0.

---

## 4. Os Cinco Expedientes Cognitivos (Work Shifts v6.0)

Toda missão complexa é rastreada em `.planning/expediente_state.json` e auditada via State Ledger append-only (`.planning/ledger/txn_XXXX.json`):

| Expediente / Época | Operação Primária | Topologia | Modelo v6.0 | Entregável Físico |
|---|---|---|---|---|
| **Exp 0 (Época 0)** | Prompt Refiner & Triagem | LCS / DAS | `gemini-helium-medium` | `mission_dossier.md`, `refiner_seal.json`. |
| **Exp 1 (Época I-A)** | Chief Ontologist (Arq.) ou Artífice (Dir.) | GoT / ToT | `Gemini Neon (Medium)` (Arq.) / `gemini-helium-medium` (Dir.) | `node_000_root.md` + `hypergraph_seed.json` ou correção direta. |
| **Exp 2 (Época I-B)** | Saturação de Grafo Modular Denso (3–7 nós) | GoT / ToT | `gemini-helium-medium` | 3–7 nós em `.planning/nodes/` + `synaptic_bus.json`. |
| **Exp 3 (Época II)** | Matriz Neural de Despacho | LCS | `gemini-helium-medium` | `implementation_plan.md` + pausa única para `"Proceed"` (só se Arquitetural/irreversível). |
| **Exp 4 (Época III)** | Execução Concorrente 1:1 / Artífice Fim-a-Fim | LCS / GoT | `gemini-helium-medium` (padrão; `xhigh` último caso) | Código no disco, `Result<T,E>`, `$LASTEXITCODE = 0`. |
| **Exp 5 (Época IV)** | Juiz Red Team Independente (Gauntlet) | DAS | `Gemini Neon (Medium)` | Auditoria independente + `browser-mcp` (se UI) + `pm_<session>.json`. |

> **Unificação no Modo Direto:** Em bugfixes e ajustes diretos, os Expedientes 1 e 4 colapsam em um único **Artífice Autônomo Fim-a-Fim** (`TypeName: "self"`), que lê 100% do arquivo, diagnostica, muta no disco e valida no mesmo ciclo (`[HARD REJECT: FRAGMENTED_SUBAGENT_PIPELINE]`).

---

## 5. Multi-Horizon Circuit Breakers (Drawdown Micro vs. Macro)

| Horizonte | Gatilho Mecânico | Trava Disparada & Ação Corretiva |
|---|---|---|
| **Micro-Drawdown** | **2 falhas consecutivas** de auto-cura/build no mesmo alvo | `[EPISTEMIC_HALT: CONSECUTIVE_REPAIR_COLLAPSE]` — 3ª tentativa cega banida; escalar para `Gemini Neon (Medium)` ou `agents/devils-advocate.md`. |
| **Micro-Drawdown** | **> 2 leituras ociosas** consecutivas em turno motor sem escrita | *Idle Read Tripwire* — força mutação física imediata ou parada. |
| **Micro-Drawdown** | Ignorar checagem de portas/processos antes de subir servidor | `[HARD REJECT: HOST_BLINDNESS]` — executar Playbooks A–E de `autonomous_computer_use`. |
| **Macro-Drawdown** | Incerteza crítica persistente por > 2 turnos, desvio de escopo, DAS sem síntese em `K = 3`, ou > 3 ondas sem entrega | `MACRO_DRAWDOWN_FROZEN` — congela workers, grava `.planning/ledger/txn_XXXX.json` e escala ao usuário. |
| **Amnésia de Projeto** | Editar código sem ler ou atualizar `project_neural_map.json` | `[HARD REJECT: PROJECT_AMNESIA_DRIFT]` — ler/atualizar Mapa Neural antes de concluir. |
| **Quota Gemini** | `quota_remaining <= 10%` em modelo Gemini ativo/alvo | **Quota Brake** — HALT novos spawns, checkpoint no ledger e `schedule` até `quota_resets`. |

---

## 6. Invariantes Constitucionais de Execução

1. **Anti-Degradação de Pilha (`[HARD REJECT: DEGRADED_STACK_EXECUTION]`):** Proibido desabilitar middlewares, checagem estrita de tipos, locks (`FsLockEngine`), transações ou testes para "simplificar". Validações rodam contra a pilha completa.
2. **Digital Twin Isomorphism (`[HARD REJECT: DIGITAL_TWIN_DIVERGENCE]`):** Sandboxes e mocks devem preservar isomorfismo de contratos `Result<T,E>`, latência e falhas reais de SO (ex.: Win32 `EBUSY`) — proibidos mocks tautológicos.
3. **Causalidade Temporal Estrita (`[HARD REJECT: CAUSAL_LEAKAGE_DETECTED]`):** Em benchmarks, pipelines ou testes temporais, o estado acessível no passo `t` restringe-se ao passado/presente. Zero *lookahead bias* ou vazamento de respostas futuras.
