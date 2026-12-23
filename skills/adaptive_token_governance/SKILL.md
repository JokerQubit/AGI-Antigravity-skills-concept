---
name: adaptive_token_governance
description: "Hyper-Cortex v6.0 Token Economics, Model Hierarchy Routing & Single-Pool Gemini Quota Brake. Use when assessing cost-complexity (ACC), selecting models on the 2-axis route (Neon Medium ~1% quota sweet spot to think/orchestrate; Helium Low/Medium/XHigh ~31%+ quota savings to execute with Medium default and XHigh last resort; Carbon/Helium High/Neon High/Neon XHigh excluded), enforcing drawdown breakers, or halting and scheduling resumption via schedule when shared Gemini quota drops to <= 10%."
---

# Adaptive Token Governance & Model Routing Playbook — v6.0

Playbook soberano de economia computacional, roteamento de modelos e blindagem contra exaustão de quota do **Hyper-Cortex v6.0**.

> **SSOT & Cross-References:** Ingestão Época 0 e selo `refiner_seal.json` residem em [`universal_prompt_refiner`](../universal_prompt_refiner/SKILL.md). Fórmulas e execução das topologias residem em [`dynamic_thought_router`](../dynamic_thought_router/SKILL.md). Substrato `.planning/` e *Project Neural Map* residem em [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md). Orquestração `/swarm`, ondas e `synaptic_bus.json` residem em [`swarm_orchestration`](../swarm_orchestration/SKILL.md).

---

## 1. Hierarquia Oficial de Modelos v6.0 (Proibido Usar Tiers Legados ou `inherit`)

O roteamento cognitivo é decidido autonomamente (zero solicitação manual ao usuário para trocar modo de thinking) em **dois eixos** — **`Neon Medium` para pensar** (~1% cota / 15m) vs. **`Helium` para o trabalho árduo** (~31%+ mais econômico em cota) — dentro do **mesmo pool único de cota de assinatura**. SSOT em [`AGENTS.md`](../../rules/AGENTS.md) §6.1 e [`rule2.md`](../../rules/rule2.md) §3.1:

| Papel | ID Canônico do Modelo | Quando Usar |
|---|---|---|
| **Orquestrador / Raciocínio Profundo (Eixo Pensar)** | `gemini-4-neon-medium` (`Gemini Neon (Medium)`) | *Sweet spot* (~1% cota / 15m): coordenador `/swarm` e, **fora do `/swarm`** (`invoke_subagent`), planejamento, arquitetura (**GoT**/**DAS**), causa-raiz sistêmica, decisões críticas e Juiz Gauntlet (mais inteligente e rápido que `Helium XHigh`). **Proibido** como worker do `/swarm`. |
| **Executores (Eixo Trabalho Árduo — Helium)** | `gemini-helium-low` / `-medium` / `-xhigh` | ~31%+ menos consumo de cota que `Neon Medium`. Todo worker do `/swarm` e subagente executor; menor tier que satisfaça os sinais da tarefa (**Medium = padrão geral**, incluindo pesquisa, análise e `@verifier` padrão; `low` = mecânica/monitor; `xhigh` = **último recurso** de execução pesada). |

> **Exclusões & Invariante do `/swarm`:** **Gemini 4 Carbon**, **`Helium High`** (~11m16s — zona morta de latência/qualidade), **`Neon High`** (~3% cota — 3× o Medium) e **`Neon XHigh`** (~5% cota — 5× o Medium; só se pedido explicitamente pelo usuário) ficam fora da rota automática. Workers usam exclusivamente `gemini-helium-{low,medium,xhigh}`, sempre com `model` explícito no `add`. Dentro do enxame, usar `gemini-helium-medium` por padrão e `gemini-helium-xhigh` apenas em último caso.

> **Regra de Troca Limpa:** Para trocar o modelo de um worker ou de si mesmo após aviso de quota/capacidade ou escalonamento de complexidade, use `swarm{action:"model", name, model}` mantendo a conversa — nunca mate e recrie um worker apenas para trocar de modelo.

---

## 2. Gemini Quota $\le 10\%$ Circuit Breaker & Protocolo `schedule` Auto-Resumption

Para evitar travamento permanente de modelos em meio a mutações ou ondas ativas, o sistema impõe o **Freio Constitucional de Quota $\le 10\%$**:

```text
[Antes de spawnar worker / subagente / nova onda]
          │
          ▼
  Checar quota Gemini via swarm{action:"models"} ou aviso [quota]
          │
          ├── Quota > 10%  ──▶ Prosseguir normalmente (respeitando ACC)
          │
          ├── Quota <= 10% ──▶ [QUOTA_BRAKE_TRIPPED]
          │                    1. HALT PREVENTIVO: Proibido spawnar novos processos/ondas.
          │                    2. CHECKPOINT: Gravar estado exato em .planning/expediente_state.json,
          │                       .planning/ledger/txn_XXXX.json e synaptic_bus.json.
          └── Quota <= 5%  ──▶ [QUOTA_HARD_SUSPEND]
                               1. SUSPENSÃO TOTAL: Executar `manage_subagents{action:"kill_all"}`
                                  e, em `/swarm`, encerrar workers com `swarm{action:"kill"}` após landar.
                               2. AUTO-RESUME (QUOTA CHEIA): Ler `quota_resets` (ISO-8601) e invocar
                                  `schedule` (`DurationSeconds` até `quota_resets` + margem de 30s)
                                  com Prompt apontando para o checkpoint para retomar com 100% de quota.
```

### Procedimento Exato de Checkpoint & Retomada:
1. **Monitoramento Proativo:** Antes de qualquer onda `/swarm` ou `invoke_subagent` pesado, execute `swarm{action:"models"}` e inspecione `quotas.<model_id>.quota_remaining` e `quota_resets`.
2. **Ação no Limite ($\le 10\%$):**
   - Não inicie novos workers nem novas ondas. Workers já em execução terminam apenas a escrita atômica corrente.
   - Grave em `.planning/expediente_state.json` (`status: "PAUSED_QUOTA_BRAKE"`, `resume_at: "<quota_resets>"`, `next_action: "..."`) e registre a transação em `.planning/ledger/txn_XXXX.json`.
   - **Todos os modelos Gemini (Neon e Helium) compartilham o mesmo pool único de cota de assinatura:** trocar de tier ou de família **não** contorna o limite. Quando a cota Gemini atingir $\le 10\%$, acione o freio preventivo e `schedule` obrigatoriamente. (Entre 10–20%, deslocar tarefas não críticas de `Neon Medium` → `Helium Medium`/`Low` para reduzir o ritmo de consumo em ~31%+.)
3. **Chamada `schedule`:** Calcule `DurationSeconds = ceil(quota_resets - now) + 30` e agende com `Prompt` contendo: *"Gemini quota reset reached. Read .planning/expediente_state.json and .planning/ledger/txn_XXXX.json, verify swarm{action:'models'} > 10%, and resume [próxima ação exata]."*

---

## 3. Análise de Custo-Complexidade (ACC) & Vetor de Atributos $\mathbf{x} \in [0, 1]^7$

Executada pelo Prompt Refiner na Época 0 (após ler `.planning/project_neural_map.json`):

$$\mathbf{x} = \langle D_{\text{ont}}, U_{\text{unc}}, B_{\text{bif}}, C_{\text{conc}}, S_{\text{sens}}, P_{\text{risk}}, H_{\text{host}} \rangle \in [0, 1]^7$$

| Dimensão | Significado Operacional | Limiar de Escalonamento |
|---|---|---|
| **$D_{\text{ont}}$** | Subsistemas ortogonais impactados | $\ge 0.60 \implies$ Modo Arquitetural (3–7 nós) + GoT. |
| **$U_{\text{unc}}$** | Incerteza epistêmica / APIs opacas | $> 0.15 \implies$ Probe empírica em `gemini-helium-medium`; se o gargalo for raciocínio/causa-raiz fora do `/swarm`, escalar direto para `Gemini Neon (Medium)` (mais inteligente e rápido); `gemini-helium-xhigh` apenas último caso de execução pesada/concorrência no `/swarm`. |
| **$B_{\text{bif}}$** | Abordagens arquiteturais concorrentes | $\ge 0.40 \implies$ ToT com poda $A^*$. |
| **$C_{\text{conc}}$** | Concorrência, locks Win32/NTFS, estado partilhado | $\ge 0.50 \implies$ `FsLockEngine` + `DeterministicAtomicSwap`. |
| **$S_{\text{sens}}$** | Cinemática 120Hz, GPU, mídia/áudio real | $\ge 0.40 \implies$ `modern_ui_craft` + `tactile_audio_sfx` + `browser_visual_reasoning`. |
| **$P_{\text{risk}}$** | Criticidade de produção / integridade de dados | $\ge 0.85 \implies$ DAS obrigatório + `github_sovereign_workflow` backup. |
| **$H_{\text{host}}$** | Grounding de host (CPU, RAM, portas ativas, locks) | Obrigatório antes de servidores/builds (`[HARD REJECT: HOST_BLINDNESS]`). |

### Orçamentos Especializados (Spoke Rule Factory & RSI)
- **Spoke Rule Factory:** Roda em **Modo Direto (0 nós em `.planning/nodes/`)** ao ancorar em repositório sem `.agents/rules/`. Extrai $\vec{\Sigma}_R$ e compila os 4 módulos locais em `.agents/rules/` + `.agents/spoke_manifest.json`.
- **RSI (Auto-Melhoria Recursiva):** Teto $\le 15\%$ do orçamento da sessão, máximo **1 patch por expediente**, acionado apenas após entregas homologadas na Época IV sob o *Invariante Anti-Dumbing Down* ($\text{Severidade}(R_{t+1}) \ge \text{Severidade}(R_t)$).

---

## 4. Os Cinco Expedientes Cognitivos (Work Shifts v6.0)

Toda missão complexa é rastreada em `.planning/expediente_state.json` e auditada via State Ledger append-only (`.planning/ledger/txn_XXXX.json`), **sem pedir ao usuário que troque manualmente de modelo**:

| Expediente / Época | Operação Primária | Topologia | Modelo v6.0 | Entregável Físico |
|---|---|---|---|---|
| **Exp 0 (Época 0)** | Prompt Refiner & ACC | LCS / DAS | `gemini-helium-medium` | `mission_dossier.md`, `refiner_seal.json`. |
| **Exp 1 (Época I-A)** | Chief Ontologist (Arq.) ou Artífice (Dir.) | GoT / ToT | `Gemini Neon (Medium)` (Arq.) / `gemini-helium-medium` (Dir.) | `node_000_root.md` + `hypergraph_seed.json` ou correção direta. |
| **Exp 2 (Época I-B)** | Saturação de Grafo Modular Denso (3–7 nós) | GoT / ToT | `gemini-helium-medium` | 3–7 nós em `.planning/nodes/` + `synaptic_bus.json`. |
| **Exp 3 (Época II)** | Matriz Neural de Despacho | LCS | `gemini-helium-medium` | `implementation_plan.md` + pausa única para `"Proceed"` (só se Arquitetural/irreversível). |
| **Exp 4 (Época III)** | Execução Concorrente 1:1 / Artífice Fim-a-Fim | LCS / GoT | `gemini-helium-medium` (padrão; `gemini-helium-xhigh` apenas em último caso) | Código no disco, `Result<T,E>`, `$LASTEXITCODE = 0`. |
| **Exp 5 (Época IV)** | Juiz Red Team Independente (Gauntlet) | DAS | `Gemini Neon (Medium)` | Passadas 0–4 + `browser-mcp` + `pm_<session>.json`. |

> **Unificação no Modo Direto (Lei 42):** Em bugfixes e ajustes diretos, os Expedientes 1 e 4 colapsam em um único **Artífice Autônomo Fim-a-Fim** (`TypeName: "self"`), que lê 100% do arquivo, diagnostica, mutaciona no disco e valida no mesmo ciclo (`[HARD REJECT: FRAGMENTED_SUBAGENT_PIPELINE]`).

---

## 5. Multi-Horizon Circuit Breakers (Drawdown Micro vs. Macro)

| Horizonte | Gatilho Mecânico | Trava Disparada & Ação Corretiva |
|---|---|---|
| **Micro-Drawdown** | **2 falhas consecutivas** de auto-cura/build no mesmo alvo | `[EPISTEMIC_HALT: CONSECUTIVE_REPAIR_COLLAPSE]` — 3ª tentativa cega banida; escalar para `Gemini Neon (Medium)` ou `agents/devils-advocate.md`. |
| **Micro-Drawdown** | **> 2 leituras ociosas** consecutivas em turno motor sem escrita | *Idle Read Tripwire* — força mutação física imediata ou parada. |
| **Micro-Drawdown** | Ignorar checagem de portas/processos antes de subir servidor | `[HARD REJECT: HOST_BLINDNESS]` — executar Playbooks A–E de `autonomous_computer_use`. |
| **Macro-Drawdown** | $\varepsilon_t > 0.40$ por > 2 turnos, $\Delta_{\text{drift}} > 0.35$, DAS sem síntese em $K=3$, ou > 3 ondas sem entrega | `MACRO_DRAWDOWN_FROZEN` — congela workers, grava `.planning/ledger/txn_XXXX.json` e escala ao usuário. |
| **Amnésia de Projeto** | Editar código sem ler ou atualizar `project_neural_map.json` | `[HARD REJECT: PROJECT_AMNESIA_DRIFT]` — ler/atualizar Mapa Neural antes de concluir. |
| **Quota Gemini** | `quota_remaining <= 10%` em modelo Gemini ativo/alvo | **Quota Brake** — HALT novos spawns, checkpoint no ledger e `schedule` até `quota_resets`. |

---

## 6. Invariantes Constitucionais de Execução (Leis 51 a 53)

1. **Lei 51 — Anti-Degradação de Pilha (`[HARD REJECT: DEGRADED_STACK_EXECUTION]`):** Proibido desabilitar middlewares, checagem estrita de tipos, locks (`FsLockEngine`), transações ou testes para "simplificar". Validações rodam contra a pilha completa.
2. **Lei 52 — Digital Twin Isomorphism (`[HARD REJECT: DIGITAL_TWIN_DIVERGENCE]`):** Sandboxes e mocks devem preservar isomorfismo de contratos `Result<T,E>`, latência e falhas reais de SO (ex: Win32 `EBUSY`) — proibidos mocks tautológicos.
3. **Lei 53 — Causalidade Temporal Estrita (`[HARD REJECT: CAUSAL_LEAKAGE_DETECTED]`):** Em benchmarks, pipelines ou testes temporais, o estado acessível no passo $t$ restringe-se a $\tau \le t$ ($\mathcal{I}_t$). Zero *lookahead bias* ou vazamento de respostas futuras.
