---
name: dynamic_thought_router
description: "Ambiguous trade-offs, multi-branch design, deep-think, Reflexion loops, topology routing (LCS/ToT/GoT/DAS). Decisões complexas, deep think, autocrítica ou troca de topologia."
---

# Dynamic Thought Router Operations Playbook — v6.0

Motor de roteamento cognitivo dinâmico em tempo de execução. Seleciona a topologia de raciocínio ótima para a natureza real do problema — eliminando tanto a linearização cega de problemas combinatórios quanto a prolixidade artificial (*cosplay acadêmico*) em alterações determinísticas.

> **SSOT & Cross-References:** Hierarquia de modelos em 2 eixos (`gemini-4-neon-medium` para pensar; `gemini-helium-low`/`medium`/`xhigh` para executar) e Quota Brake `<= 10%` residem em [`AGENTS.md`](../../rules/AGENTS.md) §6.1 e [`adaptive_token_governance`](../adaptive_token_governance/SKILL.md). Persistência de nós modulares (3–7 nós) e *Project Neural Map* residem em [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md). Contratos em `synaptic_bus.json` residem em [`swarm_orchestration`](../swarm_orchestration/SKILL.md).

---

## 1. As Quatro Topologias Cognitivas & Roteamento de Modelo

| Topologia | Estrutura & Limite | Modelo Recomendado | Caso de Uso Primário |
|---|---|---|---|
| **LCS (Linear Causal Stream)** | Cadeia linear sem ramificação (`b = 1`) | `gemini-helium-medium` (`low` p/ trivial/monitor) | Micro-mutações determinísticas, builds, testes e checklists com causa-raiz comprovada. |
| **ToT (Tree of Thoughts)** | Árvore `b ∈ [2, 5]`, `d <= 4` com poda | `gemini-helium-medium` (`xhigh` só em último caso) | Otimização algorítmica, isolamento de bug multi-hipótese e design de schemas. |
| **GoT (Graph of Thoughts)** | Grafo geral com fusão de restrições e quebra de ciclos | `gemini-4-neon-medium` | Sistemas em malha, Clean Architecture cross-domain e contratos concorrentes. |
| **DAS (Dialectical Synthesis)** | Tríade Tese / Antítese / Síntese, **`K <= 3`** | `gemini-4-neon-medium` | Trade-offs críticos de alto risco e Red Team Gauntlet (Época IV). |

---

## 2. Especificação Operacional das Quatro Topologias

### 2.1. Linear Causal Stream (LCS)
- **Mecânica:** Cadeia dedutiva direta sem ramificações especulativas.
- **Tripwire de Comutação (`[TOPOLOGY_SWITCH: LCS -> ToT/DAS]`):** Se durante o fluxo LCS surgir ambiguidade real ou `>= 2` hipóteses causais concorrentes, abortar LCS imediatamente e promover para ToT ou DAS.

### 2.2. Tree of Thoughts (ToT com Poda Objetiva)
- **Limites:** Fator de ramificação `b ∈ [2, 5]`, profundidade máxima `d <= 4`.
- **Critérios de Poda (Hard Pruning):** Descartar imediatamente qualquer ramo que:
  1. Viole invariantes constitucionais (`any`, stub, áudio sintético, degradação de pilha);
  2. Não tenha tipagem/erros explícitos (`Result<T,E>` ou equivalente);
  3. Introduza risco de deadlock, regressão de performance ou quebra de fronteira arquitetural.

### 2.3. Graph of Thoughts (GoT — Fusão & Relaxamento)
- **Fusão de Restrições:** Sintetizar requisitos conflitantes de domínios ortogonais (ex.: latência GPU + persistência WAL + locks Win32) em um contrato unificado que satisfaça todas as restrições de borda.
- **Ordenação Sináptica:** Resolver dependências cruzadas no `synaptic_bus.json` por ordenação topológica.
- **Quebra de Ciclos:** Eliminar dependências circulares (`A -> B -> A`) introduzindo portas abstratas e fluxo orientado a eventos.

### 2.4. Dialectical Adversarial Synthesis (DAS — Tripwire `K <= 3`)
- **Tríade por Iteração (`k = 1..3`):**
  1. **Tese:** Melhor proposta construtiva de performance e viabilidade.
  2. **Antítese Red Team:** Caça implacável a race conditions, leaks, saturação de I/O, falhas de segurança e regressões.
  3. **Síntese:** Contrato que neutraliza os vetores da Antítese preservando a utilidade da Tese.
- **Tripwire Anti-Looping:** Se na iteração `k = 3` persistir divergência, encerrar o debate e adotar a arquitetura mais defensiva e robusta, colapsando imediatamente para mutação física.

---

## 3. Tabela de Decisão por Critérios Observáveis

Avalie apenas o que é visível no escopo atual (sem pontuação artificial):

| Bifurcação | Incerteza | Concorrência | Risco | Topologia | Modelo |
|---|---|---|---|---|---|
| Única (`1` caminho claro) | Baixa (contratos lidos) | Baixa | Baixo/Médio | **LCS** | `gemini-helium-medium` (`low` se trivial) |
| Múltipla (`>= 2` abordagens) | Moderada | Baixa | Baixo/Médio | **ToT** | `gemini-helium-medium` (`xhigh` último caso) |
| Múltipla ou cruzada | Moderada/Alta | Alta (multi-domínio / locks / workers) | Médio/Alto | **GoT** | `gemini-4-neon-medium` |
| Qualquer com trade-off real | Moderada/Alta | Qualquer | Crítico (perda de dados / segurança / Época IV) | **DAS** | `gemini-4-neon-medium` |

### Precedência Obrigatória:
1. **Risco Crítico + Bifurcação:** Se houver risco irreversível/produção crítica com `>= 2` caminhos → **DAS** obrigatório (`gemini-4-neon-medium`).
2. **Malha Concorrente:** Se houver múltiplos domínios ou locks/writers concorrentes → **GoT** obrigatório (`gemini-4-neon-medium`).
3. **Tração Mecânica:** Se caminho único, contratos claros e baixo risco → **LCS** obrigatório (`gemini-helium-medium`; `low` se trivial). Usar ToT/DAS aqui é *Cosplay Acadêmico* e é podado.

---

## 4. Persistência Estigmérgica (`.planning/thought_graph.json`)

Quando a topologia for **ToT**, **GoT** ou **DAS** (em LCS trivial não é obrigatório criar arquivo), persistir a síntese em `.planning/thought_graph.json` seguindo o exemplo de referência em [`references/thought_graph_example.json`](references/thought_graph_example.json).

---

## 5. Exemplares Contrastivos & Checklist Binário

- **Anti-Pattern 1 (Flattening Cego):** Forçar LCS em problema com 10 writers concorrentes e implementar mutex simples na main thread → starvation e estouro de SLA.
- **Anti-Pattern 2 (Cosplay Acadêmico):** Instanciar ToT/DAS com 5 ramos para trocar padding de `12px` para `16px` → desperdício de tokens em tarefa determinística.
- **Padrão Titã v6.0:** Alto risco + alta concorrência + bifurcação → DAS em `gemini-4-neon-medium`, converge na iteração 1 via `FsLockEngine` + `AtomicSwap` e emite `CONTRACT_STABLE` em `synaptic_bus.json`.

### Checklist Forense (Época IV):
- [ ] Topologia escolhida pelos critérios observáveis da Seção 3 (sem *Cosplay Acadêmico*).
- [ ] Modelo alinhado à topologia (`helium-low`/`medium`/`xhigh` ou `neon-medium`).
- [ ] Se **ToT**: ramos que violam invariantes ou introduzem stub/deadlock foram podados.
- [ ] Se **GoT**: acoplamentos circulares quebrados e contratos emitidos no `synaptic_bus.json`.
- [ ] Se **DAS**: convergência em `K <= 3` iterações (ou desempate defensivo automático) e colapso imediato em ação física.

---

## 6. Protocolo Deep Think Orquestrado (Test-Time Compute + Actor-Critic + Reflexion)

Fundamentado em *Self-Refine* (arXiv:2303.17651), *Reflexion* (arXiv:2303.11366) e *Compute-Optimal Test-Time Scaling* (separação Actor–Critic). **Regra de eficiência:** nunca gastar ciclos de Deep Think em tarefas triviais/determinísticas (usar LCS); reservar exclusivamente para problemas abertos, incertos ou de alto impacto.

### Fase 1 — Pré-Ação: Refinamento Socrático & Hipóteses Concorrentes
Antes de escrever código ou disparar mutações:
1. **Refinar o Prompt / Objetivo:** transformar o pedido bruto do usuário em: (a) objetivo real mensurável, (b) restrições invioláveis e (c) incógnitas que precisam de evidência antes de decidir.
2. **Gerar >= 2 Hipóteses Concorrentes:** não travar na primeira ideia plausível. Para cada hipótese, definir um **critério explícito de falsificação** (*"o que provaria que este caminho está errado?"*).
3. **Alocar Profundidade:** escolher LCS (`b = 1`), ToT (`b ∈ [2, 5]`) ou DAS/GoT conforme a incerteza real (Seção 3).

### Fase 2 — Pós-Entrega: Loop Reflexivo & Correção de Rota (`K <= 2`)
**Não esperar o usuário pedir diagnóstico.** Ao concluir uma entrega ou marco relevante, executar o ciclo curto:
1. **Auto-Diagnóstico Espontâneo:** responder objetivamente: *(a) o que entreguei ataca a causa-raiz ou só mascara sintoma? (b) minha trajetória atual ainda está alinhada com a meta real do dono? (c) há desvio de escopo, suposição não testada ou redundância com o `ssot_registry.json`?*
2. **Separação Actor–Critic (em marcos relevantes ou suspeita de desvio):** despachar `agents/devils-advocate.md` em **contexto limpo** para evitar viés de confirmação (*confirmation bias*).
3. **Refinar ou Redirecionar (teto duro `K <= 2` ciclos):** corrigir a rota com base na crítica (ou acionar `<reverse_divergence_audit>` em `rigorous_analysis_protocol` se `X != Y`). Se após `K = 2` ciclos a hipótese atual não destravar, encerrar apenas aquela hipótese (nunca a meta), registrar *família esgotada × nova variável estrutural* em `.planning/DECISIONS.md` e executar Replanejamento Radical de Rota com nova família de estratégias — proibido desistir ou declarar o objetivo inválido/impossível.
4. **Memória Episódica (Reflexion → RSI / SSOT):** gravar a lição verbal em `.agents/skills/` (se erro de processo/stack), `.planning/DECISIONS.md` (se decisão) ou `ssot_registry.json` (se componente validado) para que a próxima sessão não repita o desvio.
