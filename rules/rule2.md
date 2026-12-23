# Rule 2: Raciocínio, Hierarquia de Modelos & Freio de Quota ($\le 10\%$)

> *Referência expandida de [`AGENTS.md`](AGENTS.md) §6.1 (único arquivo carregado automaticamente pelo plugin).*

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
| **Orquestrador / Raciocínio Profundo (Eixo Pensar)** | **Gemini 4 Neon Medium** (`gemini-4-neon-medium`, ~1% cota / 15m) | *Sweet spot* da família Neon: coordenador `/swarm` e, **fora do `/swarm`** (`invoke_subagent`), planejamento, arquitetura (GoT/DAS), Juiz Gauntlet independente, causa-raiz sistêmica e decisões críticas. Mais inteligente e rápido que forçar `Helium XHigh`. **Proibido** como worker do `/swarm`. |
| **Executores (Eixo Trabalho Árduo — Família Helium)** | `gemini-helium-low` / `-medium` / `-xhigh` | ~31%+ menos consumo de cota que `Neon Medium`. Todo worker do `/swarm` e subagente executor. Tier escolhido pela **Matriz de Roteamento Inteligente** (§3.1). |

> **Exclusões da Rota Automática:** **Gemini 4 Carbon** (`gemini-4-carbon-*` / `gemini-pro-orchestrator`), **`Helium High`** (`gemini-helium-high`, ~11m16s — zona morta de latência/qualidade), **`Neon High`** (`gemini-4-neon-high`, ~3% cota — 3× o Medium) e **`Neon XHigh`** (`gemini-4-neon-xhigh`, ~5% cota — 5× o Medium; só se solicitado explicitamente pelo usuário). A escada Helium ativa é `low` → `medium` → `xhigh`.
>
> **Invariante do `/swarm`:** workers usam exclusivamente a família Helium (`low` / `medium` / `xhigh`), sempre com `model` explícito no `add` (omitir herda o coordenador, `gemini-4-neon-medium`). Skills que citam `gemini-4-neon-medium` aplicam-se a `invoke_subagent` ou ao coordenador; dentro do enxame, usar `gemini-helium-medium` por padrão e `gemini-helium-xhigh` apenas em último caso.

### 3.1. Matriz de Roteamento Inteligente Helium

Escolher o **menor tier ativo que satisfaça todos os sinais** da tarefa (o sinal mais exigente decide; tier `high` fora da rota):

| Tier | Sinais da Tarefa | Exemplos Típicos |
|---|---|---|
| **Low** (`gemini-helium-low`) | Bem simples, mecânica, sem julgamento ou monitoramento frequente | Worker `monitor` (**fixo**), comandos simples, leitura/listagem/grep, checagem de status, renomeações e formatação, rotina `git add`/`commit`/`push`. |
| **Medium** (`gemini-helium-medium`) | **Padrão geral.** Pesquisa, análise cotidiana e maioria das tarefas com escopo/contratos claros, $\varepsilon_t \le 0.15$ | Pesquisa técnica, análise cotidiana, features com interface definida, bugfix em área conhecida, componentes de UI, docs/README, ajustes de config, testes, **`@verifier` padrão** (código e docs), `Lead de Área` padrão e autores padrão do `/swarm`. |
| **XHigh** (`gemini-helium-xhigh`) | **Último recurso (exceção):** apenas quando o `Medium` não for suficiente — codificação ou análise/depuração extremamente complexa, concorrência/locks críticos, $P_{\text{risk}} \ge 0.85$ ou causa-raiz que resistiu a 2 tentativas em `Medium` | Refatorações multi-arquivo muito densas, concorrência/locks/atomicidade críticos, depuração extrema após 2 falhas em `Medium`, `@verifier`/Gauntlet de código **apenas** em missões arquiteturais ou de alto risco dentro do `/swarm`. |

**Regras Dinâmicas:**
1. **Escalonamento (2 Eixos):**
   - *Eixo Execução / dentro do `/swarm`:* subir `low` → `medium` (via `swarm{action:"model"}`, mantendo a conversa) após 1 falha de build/teste ou aumento de escopo; subir `medium` → `xhigh` **somente em último caso** (após 2 falhas consecutivas em `Medium`, `[HARD REJECT]` persistente ou complexidade extrema de código/concorrência).
   - *Eixo Raciocínio / fora do `/swarm`:* quando o gargalo for raciocínio, arquitetura ou causa-raiz sistêmica, escalar direto para **`Gemini Neon (Medium)`** (mais inteligente e rápido que forçar `Helium XHigh`). **Nunca** escalar automaticamente para `Neon High` ou `Neon XHigh`.
2. **Desescalonamento:** Quando o trabalho restante de um worker virar simples/mecânico (ex: só ajustes finais ou monitoramento), descer de degrau (`xhigh` → `medium` → `low`).
3. **Pisos Fixos:** `@verifier` padrão (código ou docs) nunca abaixo de **Medium** (escalar para **XHigh** apenas em missões arquiteturais/alto risco ou falha persistente); `monitor` e checagens frequentes sempre **Low**.
4. **Pool Único de Cota (Neon + Helium):** **Todos os modelos Gemini (Neon e Helium) compartilham o mesmo pool único de cota de assinatura** — trocar de tier ou de família **não** contorna cota esgotada (cálculo de cota ≠ preço bruto de token). Entre 10–20% restantes, deslocar tarefas não críticas de `Neon Medium` → `Helium Medium` (~31%+ de economia) e de `XHigh` → `Medium` → `Low` (respeitando pisos); em $\le 10\%$ / $\le 5\%$ aplicar o §4.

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
