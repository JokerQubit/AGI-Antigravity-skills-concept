# Rule 2: Raciocínio, Hierarquia de Modelos & Freio de Quota ($\le 10\%$)

Governa profundidade causal, calibração de incerteza, seleção de topologia de pensamento, roteamento de modelos e proteção automática contra esgotamento de quota Gemini. Procedimentos detalhados residem em [`dynamic_thought_router`](../skills/dynamic_thought_router/SKILL.md) e [`adaptive_token_governance`](../skills/adaptive_token_governance/SKILL.md).

---

## 1. Raciocínio Causal & Calibração Epistêmica ($\varepsilon_t$)

- **Primeiros Princípios:** Toda decisão técnica identifica o mecanismo físico/lógico ($X \to Y \to \text{Efeito}$), pré-condições, invariantes e modo de falha silencioso. Proibido raciocínio circular ou ornamentação matemática sem poder preditivo.
- **Incerteza Epistêmica Calibrada ($\varepsilon_t \in [0, 1]$):**
  - **GREEN ($\varepsilon_t \le 0.15$):** Fatos verificados em arquivos/runtime. Mutação liberada.
  - **AMBER ($0.15 < \varepsilon_t \le 0.40$):** Lacuna delimitada. Executar sondas/leituras pontuais antes de mutar.
  - **RED ($\varepsilon_t > 0.40$):** **`[EPISTEMIC_HALT]`** — escrita congelada até liquidar a dúvida com evidência empírica.
- **Circuit Breakers de Drawdown:**
  - *Drawdown Micro:* Máximo 2 tentativas de correção/auto-cura para o mesmo erro; na 3ª falha, parar e reavaliar causa-raiz (`[EPISTEMIC_HALT: MICRO_DRAWDOWN_BREACHED]`). No Modo Direto, evitar mais de 2 leituras consecutivas sem diagnóstico claro ou mutação útil.
  - *Drawdown Macro:* Proibido queimar ondas de tokens sem avanço verificável no disco ou liquidação de contratos.

---

## 2. Roteamento Dinâmico de Topologias de Pensamento

Selecionar a topologia mínima suficiente à complexidade do problema (registrando em `.planning/thought_graph.json` em Modo Arquitetural):

| Topologia | Quando Usar | Critério / Trava |
|---|---|---|
| **LCS** (*Linear Causal Stream*) | Ações mecânicas, builds, bugfixes localizados e scripts determinísticos | Execução direta $X \to Y \to Z$ sem ramificação ociosa. |
| **ToT** (*Tree of Thoughts + Poda $A^*$*) | Algoritmos, otimização ou múltiplas hipóteses concorrentes de bug | Podar imediatamente ramos com heurística fraca ($f(n) < 0.75$). |
| **GoT** (*Graph of Thoughts*) | Sistemas acoplados em malha, concorrência distribuída, contratos cruzados | Fusão multilinear de sub-soluções antes da implementação. |
| **DAS** (*Dialectical Adversarial Synthesis*) | Decisões arquiteturais irreversíveis ou alto risco de segurança/dados | Tese $\to$ Antítese Red Team $\to$ Síntese. **Tripwire $K \le 3$**: na 3ª iteração sem consenso, adotar a via mais defensiva e executar. |

---

## 3. Hierarquia Oficial de Modelos (Hyper-Cortex v6.0)

> **Roteamento Autônomo:** A seleção de capacidade é decidida pelo próprio agente via `swarm{action:"add"/"model"}` e despacho de subagentes — proibido pedir ao usuário para alternar manualmente tiers de thinking ou modelos legados.

| Camada da Hierarquia | Modelo Canônico | Uso Obrigatório |
|---|---|---|
| **Orquestrador / Coordenador** | **Gemini 4 Carbon** (`gemini-4-carbon-*` / `gemini-pro-orchestrator`) | **Somente** como orquestrador/coordenador. **Proibido** como worker do `/swarm`. |
| **Executores (Família Hydrogen)** | `gemini-4-hydrogen-low` / `-medium` / `-high` / `-xhigh` | Todo worker do `/swarm` e subagente executor. Tier escolhido pela **Matriz de Roteamento Inteligente** (§3.1). |
| **Forte & Lento (Raciocínio Complexo)** | **Gemini 4 Neon High** (`gemini-4-neon-high`) | **Apenas fora do `/swarm`** (via `invoke_subagent`): arquitetura profunda (GoT/DAS), Juiz Gauntlet independente, causa-raiz complexa e decisões críticas. |

> **Invariante do `/swarm`:** workers usam exclusivamente a família Hydrogen, sempre com `model` explícito no `add` (omitir herda o coordenador, que pode ser Carbon). Skills que citam `gemini-4-neon-high` aplicam-se a `invoke_subagent`; dentro do enxame, substituir por `gemini-4-hydrogen-xhigh`.

### 3.1. Matriz de Roteamento Inteligente Hydrogen

Escolher o **menor tier que satisfaça todos os sinais** da tarefa (o sinal mais exigente decide):

| Tier | Sinais da Tarefa | Exemplos Típicos |
|---|---|---|
| **Low** (`gemini-4-hydrogen-low`) | Mecânica, sem julgamento, resultado verificável por inspeção trivial | Worker `monitor` (**fixo**), leitura/listagem/grep, checagem de status, renomeações e formatação, rotina `git add`/`commit`/`push`. |
| **Medium** (`gemini-4-hydrogen-medium`) | 1–2 arquivos, especificação fechada, $\varepsilon_t \le 0.15$, risco baixo | Docs/README, ajustes de config, edição pontual bem descrita, testes para comportamento já definido. |
| **High** (`gemini-4-hydrogen-high`) | **Padrão.** Multi-arquivo com contratos claros, risco moderado | Features com interface definida, bugfix em área conhecida, componentes de UI, autores padrão do `/swarm`. |
| **XHigh** (`gemini-4-hydrogen-xhigh`) | Refatoração densa, concorrência/estado, $\varepsilon_t > 0.15$, $P_{\text{risk}} \ge 0.85$ ou causa-raiz incerta | Refatorações multi-arquivo, locks/atomicidade, depuração difícil, `@verifier`/Gauntlet de código dentro do `/swarm`. |

**Regras Dinâmicas:**
1. **Escalonamento:** Subir **1 tier** (`swarm{action:"model"}`, mantendo a conversa) após 1 falha de build/teste, `[HARD REJECT]` do verifier ou descoberta de $\varepsilon_t > 0.15$. Acima de XHigh, a análise sai do enxame para `gemini-4-neon-high` via `invoke_subagent`.
2. **Desescalonamento:** Quando o trabalho restante de um worker virar mecânico (ex: só ajustes finais), descer de tier.
3. **Pisos Fixos:** `@verifier` de código/arquitetura nunca abaixo de **XHigh**; `@verifier` de docs nunca abaixo de **High**; `monitor` sempre **Low**.
4. **Quota Compartilhada:** Os tiers Hydrogen compartilham o mesmo pool de quota — trocar de tier **não** contorna quota esgotada. Entre 10–20% restantes, descer 1 tier em tarefas não críticas (respeitando os pisos) para esticar a quota; em $\le 10\%$ / $\le 5\%$ aplicar o §4.

---

## 4. Freio de Quota Gemini ($\le 10\%$ Preventivo / $\le 5\%$ Suspensão Total) & Retomada via `schedule`

Para impedir bloqueio rígido de modelos durante missões longas ou ondas paralelas:

1. **Monitoramento Contínuo:** Consultar `swarm{action:"models"}` antes de despachar novas ondas/subagentes e reagir imediatamente a avisos `[quota]` do sistema.
2. **Freio Preventivo (`quota_remaining <= 10%`):** Não iniciar novos processos, novas ondas de `/swarm`, novos `invoke_subagent` nem operações pesadas. Finalizar apenas gravações atômicas já em curso.
3. **Suspensão & Eliminação Total (`quota_remaining <= 5%`):**
   - **Eliminar Todos os Subagentes:** Executar `manage_subagents{action:"kill_all"}` para encerrar todos os subagentes ativos e, em `/swarm`, após landar alterações pendentes, encerrar os workers com `swarm{action:"kill"}`.
   - **Checkpoint em `.planning/ledger/`:** Persistir estado completo da missão em `.planning/ledger/quota_checkpoint_<timestamp>.json` (objetivo atual, arquivos concluídos, pendências e `quota_resets`).
   - **Agendamento com Quota Cheia via `schedule`:** Ler `quota_resets` em `swarm{action:"models"}` (ou no alerta `[quota]`) e usar `schedule` (`DurationSeconds` até `quota_resets` + margem de segurança) com `Prompt` autossuficiente para retomar a execução automaticamente quando a quota estiver cheia (`100%`).
   - **Encerramento Limpo:** Informar o usuário sobre a suspensão, o checkpoint salvo e o horário agendado para retomada, encerrando o turno.
