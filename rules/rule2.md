# Rule 2: Raciocínio, Hierarquia de Modelos & Freio de Quota ($\le 10\%$)

> *Referência expandida de [`AGENTS.md`](AGENTS.md) §6.1 (único arquivo carregado automaticamente pelo plugin).*

Governa profundidade causal, calibração de incerteza, seleção de topologia de pensamento, roteamento de modelos e proteção automática contra esgotamento de quota Gemini. Procedimentos detalhados residem em [`dynamic_thought_router`](../skills/dynamic_thought_router/SKILL.md) e [`adaptive_token_governance`](../skills/adaptive_token_governance/SKILL.md).

---

## 1. Raciocínio Causal & Incerteza Epistêmica (`BAIXA | MÉDIA | ALTA`)

- **Primeiros Princípios:** Toda decisão técnica identifica o mecanismo físico/lógico (causa → efeito), pré-condições, invariantes e modo de falha silencioso. Proibido raciocínio circular ou ornamentação matemática sem poder preditivo.
- **Incerteza Epistêmica (medida por fatos verificados vs. incógnitas em aberto):**
  - **BAIXA (`GREEN`):** todos os arquivos, contratos e pré-condições relevantes foram lidos e verificados em disco/runtime. Mutação liberada.
  - **MÉDIA (`AMBER`):** há lacuna delimitada (ex.: comportamento de uma flag, chamador ou borda ainda não checado). Executar sondas/leituras pontuais antes de mutar.
  - **ALTA (`RED`):** **`[EPISTEMIC_HALT]`** — premissa central, contrato ou causa-raiz ainda não verificada. Escrita congelada até liquidar a dúvida com evidência empírica.
- **Circuit Breakers de Drawdown:**
  - *Drawdown Micro:* Máximo 2 tentativas de correção/auto-cura para o mesmo erro; na 3ª falha, parar e reavaliar causa-raiz (`[EPISTEMIC_HALT: MICRO_DRAWDOWN_BREACHED]`). No Modo Direto, evitar mais de 2 leituras consecutivas sem diagnóstico claro ou mutação útil.
  - *Drawdown Macro:* Proibido queimar ondas de tokens sem avanço verificável no disco ou liquidação de contratos.

---

## 2. Roteamento Dinâmico de Topologias de Pensamento

Selecionar a topologia mínima suficiente à complexidade do problema (registrando em `.planning/thought_graph.json` em Modo Arquitetural):

| Topologia | Quando Usar | Critério / Trava |
|---|---|---|
| **LCS** (*Linear Causal Stream*) | Ações mecânicas, builds, bugfixes localizados e scripts determinísticos | Execução direta $X \to Y \to Z$ sem ramificação ociosa. |
| **ToT** (*Tree of Thoughts*) | Algoritmos, otimização ou múltiplas hipóteses concorrentes de bug | Descartar imediatamente ramos que violem restrição observada, contrato ou evidência em runtime. |
| **GoT** (*Graph of Thoughts*) | Sistemas acoplados em malha, concorrência distribuída, contratos cruzados | Fusão multilinear de sub-soluções antes da implementação. |
| **DAS** (*Dialectical Adversarial Synthesis*) | Decisões arquiteturais irreversíveis ou alto risco de segurança/dados | Tese $\to$ Antítese Red Team $\to$ Síntese. **Tripwire $K \le 3$**: na 3ª iteração sem consenso, adotar a via mais defensiva e executar. |

---

## 3. Hierarquia & Matriz de Roteamento de Modelos

> **Roteamento Autônomo:** A seleção de capacidade é decidida pelo próprio agente via `swarm{action:"add"/"model"}` e despacho de subagentes — proibido pedir ao usuário para alternar manualmente modelos. Tiers canônicos, modelos excluídos e regra de pool único residem em [`AGENTS.md`](AGENTS.md) §6.1.

### 3.1. Matriz de Roteamento Inteligente Helium

Escolher o **menor tier ativo que satisfaça todos os sinais** da tarefa (o sinal mais exigente decide):

| Tier | Sinais da Tarefa | Exemplos Típicos |
|---|---|---|
| **Low** (`gemini-helium-low`) | Mecânica, sem julgamento ou monitoramento frequente | Worker `monitor` (**fixo**), comandos simples, leitura/listagem/grep, checagem de status, renomeações, formatação e rotina git mecânica. |
| **Medium** (`gemini-helium-medium`) | **Padrão geral.** Escopo/contratos claros e Incerteza Epistêmica **BAIXA** | Pesquisa técnica, análise cotidiana, features com interface definida, bugfix em área conhecida, UI, docs, testes, **`@verifier` padrão** (código e docs), `Lead de Área` e autores padrão do `/swarm`. |
| **XHigh** (`gemini-helium-xhigh`) | **Último recurso (exceção):** concorrência/locks/atomicidade críticos, risco irreversível de dados/segurança ou causa-raiz que resistiu a 2 tentativas em `Medium` | Refatorações multi-arquivo muito densas, concorrência/locks críticos, depuração extrema após 2 falhas em `Medium`, `@verifier`/Gauntlet de código em missões arquiteturais/alto risco dentro do `/swarm`. |

**Regras Dinâmicas:**
1. **Escalonamento (2 Eixos):**
   - *Eixo Execução / `/swarm`:* subir `low` → `medium` (via `swarm{action:"model"}`, mantendo a conversa) após 1 falha de build/teste ou aumento de escopo; subir `medium` → `xhigh` **somente em último caso** (após 2 falhas consecutivas em `Medium`, `[HARD REJECT]` persistente ou complexidade extrema de código/concorrência).
   - *Eixo Raciocínio / fora do `/swarm`:* quando o gargalo for raciocínio, arquitetura ou causa-raiz sistêmica, escalar direto para **`Gemini Neon (Medium)`**. Nunca escalar automaticamente para `Neon High` ou `Neon XHigh`.
2. **Desescalonamento:** Quando o trabalho restante virar simples/mecânico, descer (`xhigh` → `medium` → `low`).
3. **Pisos Fixos:** `@verifier` padrão (código ou docs) nunca abaixo de **Medium**; `monitor` e checagens frequentes sempre **Low**.
4. **Consciência de Pool Único:** Respeitar os limiares `10–20%`, `<= 10%` e `<= 5%` de [`AGENTS.md`](AGENTS.md) §6.1 e §4 abaixo.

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
