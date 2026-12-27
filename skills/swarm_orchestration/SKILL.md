---
name: swarm_orchestration
description: "Parallel workers via /swarm or invoke_subagent: disjoint FileSets, workspace:'share', 1:2-4 @verifier, peer @mentions, synaptic_bus.json, <=10% halt. Agentes em paralelo."
---

# Swarm Orchestration & Cybernetic Neural Mesh Playbook — v6.0

Playbook operacional para coordenação de múltiplos agentes em **Antigravity Native `/swarm`**, **`invoke_subagent`** e **Barramento Sináptico (`synaptic_bus.json` v6.0)**.

> **SSOT & Cross-References:** Hierarquia de modelos, pool único de cota (Neon + Helium), Work Shifts e Quota Brake `<= 10%` detalham-se em [`AGENTS.md`](../../rules/AGENTS.md) §6.1 e [`adaptive_token_governance`](../adaptive_token_governance/SKILL.md). Portão Época 0 reside em [`universal_prompt_refiner`](../universal_prompt_refiner/SKILL.md). *Project Neural Map* e Grafo Modular (3–7 nós) residem em [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md). Topologias residem em [`dynamic_thought_router`](../dynamic_thought_router/SKILL.md).

---

## 1. Padrões Nativos Antigravity `/swarm` & `invoke_subagent` (v6.0)

### 1.1. Quando Usar `/swarm` vs. `invoke_subagent`
| Mecanismo | Quando Usar | Modelo Padrão |
|---|---|---|
| **Native `/swarm`** (`swarm`; dentro do `/swarm` ativo também `post_message`, `read_board`, `swarm_wait`) | Missões paralelas multi-frente, pipelines autor ↔ verificador com feedback iterativo, ou tarefas longas com comunicação ponto-a-ponto no board. | **Coordenador:** `gemini-4-neon-medium`. **Workers:** somente família Helium (`low` / `medium` / `xhigh`), sempre com `model` explícito no `add` (nunca omitir). |
| **`invoke_subagent`** | Delegação pontual e isolada (Época 0 Prompt Refiner, Artífice Autônomo Fim-a-Fim no Modo Direto, geração de imagem, consulta focada). | `gemini-helium-low` / `medium` (padrão) / `xhigh` / `gemini-4-neon-medium` conforme criticidade. |

> **Briefing com Tier:** Atribua o menor tier Helium que satisfaça a tarefa (`low` = monitor/comandos simples; `medium` = pesquisa, maioria das features, docs e `@verifier` padrão; `xhigh` = último recurso para codificação ou análise extremamente complexa). Escalone/desescalone com `swarm{action:"model"}` sem matar o worker.

### 1.2. Regras de Ouro de Topologia e Comunicação no `/swarm`
1. **Lean Sizing & Canais (> 8 Workers):** Mantenha o enxame enxuto (3–6 workers para a maioria das missões; teto de **15 por onda**). Acima de 8 workers simultâneos, organize por subgrupos/canais temáticos e ondas sincronizadas no `synaptic_bus.json`.
2. **Ortogonalidade Estrita de Arquivos (`FileSet` Disjunto):** Dois workers **NUNCA** editam o mesmo arquivo simultaneamente. Se múltiplos workers editam ou compilam em paralelo no mesmo repositório, use **`workspace: "share"`** (cópia de trabalho própria; integre/merge antes de `kill`, e só faça push quando autorizado) ou **`workspace: "branch"`** (clone isolado). Leitores e verificadores usam **`inherit`**.
3. **Contexto Aquecido via `fork`:** Passe `fork: "<member>"` (ou `"coordinator"`) quando o novo worker precisar da história de contexto já carregada. Caso contrário, comece limpo com `brief` auto-suficiente declarando: o que ele possui, o que **não** pode tocar e a definição exata de pronto.
4. **Proporção de Verificação (1 Verificador para 2–4 Autores):** Escale verificadores dedicados na razão **1:2–4 autores** (mínimo 1 verificador independente em todo swarm de código). O verificador **nunca** edita arquivos de produção — apenas audita e reporta falhas exatas ao autor dono do arquivo.
5. **Comunicação Ponto-a-Ponto (Zero CC Desnecessário):**
   - `@name` é campainha de despertar (custa 1 turno ao destinatário). Em handoffs intermediários (`autor -> @verifier`, `verifier -> @autor`), marque **apenas** o par que deve agir a seguir. **Nunca** dê CC em `@coordinator` ou `@all` em updates intermediários.
   - Marque `@coordinator` somente ao concluir a entrega final, ao atingir um bloqueio que só o coordenador resolve, ou se não existir próximo par.
   - Use prefixo **`[done]`** após a menção final (ex.: `@verifier [done] <resumo objetivo dos arquivos e checks>` ou `@coordinator [done] ...`).
   - Quando não houver trabalho pendente, use `swarm_wait(since=<último_seq_lido>)` no mesmo turno do último `post_message` — **nunca** faça polling em loop.
6. **Continuidade Pós-Onda em `/goal` + `/swarm` (Zero Desistência):** ao integrar (`land`) e finalizar (`kill`) os workers de uma onda, checar se o enigma/meta do usuário foi atingido. Se todas as ondas planejadas terminarem sem resolver o objetivo, **é proibido parar, desistir ou declarar inviável/impossível**: registrar *família esgotada × nova variável estrutural* em `.planning/DECISIONS.md`, atualizar `STATUS.md`/`HANDOFF.md`, rodar `devils-advocate` + `owner-proxy`, replanejar a rota com nova família de estratégias e novos papéis especialistas, e iniciar a próxima onda em loop (pausando em `PAUSADO_POR_FRONTEIRA_OU_COTA` com `schedule` apenas em limite físico de cota ou fronteira/insumo externo).

---

## 2. Gemini Quota `<= 10%` Swarm Brake & Retomada com `schedule`

Antes de adicionar workers (`swarm{action:"add"}`), disparar ondas ou invocar subagentes pesados:
1. Verifique `swarm{action:"models"}` (`quotas`) ou alertas `[quota]` recebidos no sistema.
2. **Se `quota_remaining <= 10%` no modelo Gemini alvo/ativo:**
   - **PARE imediatamente** de spawnar novos workers/ondas (`[QUOTA_BRAKE_TRIPPED]`).
   - Tiers Helium e Neon compartilham o mesmo pool: trocar de tier **não** resolve quota esgotada. Entre 10–20%, desça tarefas não críticas de `Neon Medium` → `Helium Medium`/`Low`.
   - Em `<= 10%`, persista o checkpoint em `.planning/expediente_state.json`, `.planning/synaptic_bus.json` e `.planning/ledger/txn_XXXX.json`, leia `quota_resets` e agende retomada automática via **`schedule`** (`DurationSeconds` até `quota_resets + 30s`) antes de estacionar em `swarm_wait`.

---

## 3. Barramento Sináptico (`synaptic_bus.json`), Contratos & Locks

Substrato estigmérgico que conecta workers e preserva contratos e memória entre ondas e turnos.

- **Schema completo de `synaptic_bus.json`**, **ciclo de contratos em 5 fases** (`CONTRACT_HOLD` → `CONTRACT_DRAFT` → `CONTRACT_VERIFYING` → `CONTRACT_STABLE` → `CONTRACT_DEPRECATED`), **resolução SCDA**, **exclusão mútua em disco (`FsLockEngine` & `DeterministicAtomicSwap`)** e **Supervisory Rejection Dossier** residem em [`references/synaptic_bus_protocol.md`](references/synaptic_bus_protocol.md).
- **Invariante:** Todos os contratos base DEVEM atingir `CONTRACT_STABLE` antes da Época III; escritas concorrentes em arquivos compartilhados usam lockfile atômico (`O_CREAT | O_EXCL`) e atomic swap.

---

## 4. Esquadrões Sob Medida, Context Firewall & Mandato do Artífice Fim-a-Fim

1. **Esquadrões Sob Medida (Zero Templates Estáticos):** Gere papéis a partir da física do problema (`SQLite WAL & Lock Engineer`, `Spring Kinematics Specialist`, etc.), estruturando com `.planning/templates/swarm_org_template.md` quando houver múltiplas raias, e encerre workers via `swarm{action:"kill"}` após integrar seu trabalho.
2. **Clean-Context & Context Firewall:** O coordenador/Agente Principal não lê dezenas de arquivos nem faz investigação solitária na thread principal (*context rot*). Delegue em payloads limpos com: `[ACTION_MODE]`, `[BOUNDED_OBJECTIVE]`, `[TARGET_FILES]`, `[SYNAPTIC_CONTRACTS]`, `[FORENSIC_CRITERIA]` e `[OUTPUT_FORMAT: MOTOR_EXECUTION_RECEIPT]`.
3. **Artífice Autônomo Fim-a-Fim:**
   - Workers de código usam `TypeName: "self"` (ou worker `/swarm` com ferramentas de escrita).
   - No Modo Direto, **o mesmo agente lê 100% do arquivo, diagnostica, muta no disco e valida (`$LASTEXITCODE === 0`)** — proibida a cisão investigador → codificador (`[HARD REJECT: FRAGMENTED_SUBAGENT_PIPELINE]`).
   - Proibido devolver código no chat sem gravar no disco (`[HARD REJECT: ADVISORY_CODE_DUMP]`) e proibido ao coordenador digitar código pelo worker (`[HARD HALT: PARENT_DIRECT_MUTATION_BREACH]`).
4. **Handoff de Alta Fidelidade na Época I Arquitetural:** Quando pesquisas extensas gravam laudos em `.planning/investigations/inv_<id>.md`, o worker downstream recebe o caminho físico e lê 100% via `read_file` — proibido resumo com perda.

---

## 5. Checklist Forense de Orquestração de Enxame `[PASS | FAIL]`

- [ ] **Ortogonalidade & `workspace`:** `FileSet` disjuntos; `workspace:"share"` usado para editores paralelos e mergeado antes do `kill`.
- [ ] **Proporção de Verificação:** 1 verificador independente para cada 2–4 autores; verificador auditou sem editar produção.
- [ ] **Handoffs Limpos:** Menções `@peer` ponto-a-ponto; `[done]` nos encerramentos finais; zero CC indevido em `@coordinator`.
- [ ] **Quota `<= 10%` Respeitada:** Checagem em `swarm{action:"models"}`; checkpoint + `schedule` acionados se quota `<= 10%`.
- [ ] **Contratos & Disco:** Contratos base em `CONTRACT_STABLE`; `FsLockEngine`/`DeterministicAtomicSwap` preservados em arquivos compartilhados.
- [ ] **Artífice Fim-a-Fim & Zero Dump:** Mutações gravadas diretamente no disco com `$LASTEXITCODE === 0`; zero `MOTOR_TASK_ABANDONMENT` ou `ADVISORY_CODE_DUMP`.
- [ ] **Workers Encerrados:** Helpers adicionados foram devidamente finalizados com `swarm{action:"kill"}` após integração.
