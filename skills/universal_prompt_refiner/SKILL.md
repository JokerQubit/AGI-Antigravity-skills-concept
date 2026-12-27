---
name: universal_prompt_refiner
description: "Complex/ambiguous mission intake: classify Direct vs Architectural, select skills, emit mission_dossier.md & refiner_seal.json. Planejar missão complexa ou refatoração."
---

# Universal Prompt Refiner Gate Playbook (Época 0 — Hyper-Cortex v6.0)

Playbook operacional do **Portão de Ingestão Mandatória Ubíqua (Época 0)**. Rege três travas mecânicas antes de qualquer mutação física no repositório:
1. **Trava de Refinamento:** Em missões complexas/arquiteturais, proibido editar arquivos ou rodar comandos modificadores sem o selo ativo `.planning/refiner_seal.json` (`[HARD HALT: PROMPT_REFINER_GATE_BYPASSED]`).
2. **Trava de Ativação do Esquadrão:** Proibido mutacionar código antes de despachar o esquadrão mapeado no Dossiê (`[HARD HALT: SQUAD_DISPATCH_BYPASSED]`).
3. **Trava de Incerteza Epistêmica:** Incerteza crítica (`ZONE_RED`) congela imediatamente a esteira (`[EPISTEMIC_HALT]`).

> **SSOT & Cross-References:** Orçamento, Work Shifts, Hierarquia de Modelos e Quota Brake `<= 10%` residem em [`AGENTS.md`](../../rules/AGENTS.md) §6.1 e [`adaptive_token_governance`](../adaptive_token_governance/SKILL.md). Tabela canônica das 16 skills reside em [`AGENTS.md`](../../rules/AGENTS.md) §6.3. Topologias residem em [`dynamic_thought_router`](../dynamic_thought_router/SKILL.md). Layout de `.planning/` e *Project Neural Map* residem em [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md). Protocolo `/swarm` reside em [`swarm_orchestration`](../swarm_orchestration/SKILL.md).

---

## 1. Portão Ubíquo & Bifurcação de Modo

Agir diretamente sobre um prompt cru gera suposições cegas sobre o codebase, acoplamentos ocultos e regressões. Na Época 0, classifique a demanda em um de dois modos mutuamente exclusivos:

1. **MODO ARQUITETURAL (`mission_type: "ARCHITECTURAL"`):**
   - Para novas plataformas, sistemas multi-módulo ou refatorações estruturais transversais.
   - Dispara o **Grafo Modular Denso**: **3 a 7 nós ricos e substanciais** em `.planning/nodes/` (padrão áureo de **5 nós**, `nodes_floor: 3`, teto `7` — banida inflação de nós vazios).
2. **MODO DIRETO / OPERACIONAL (`mission_type: "DIRECT_OPERATIONAL"`):**
   - Para correções de bugs, ajustes cirúrgicos, scripts pontuais ou *Spoke Rule Factory* isolada.
   - **Zero nós em disco (`nodes_floor: 0`)**. Proibido criar arquivos em `.planning/nodes/`. O plano vai direto para `implementation_plan.md` e o orçamento vai para execução via Artífice Autônomo Fim-a-Fim.

---

## 2. Seleção de Skills (SSOT) & Zonas Epistêmicas

### 2.1. Seleção de Skills
Consulte a tabela canônica das 16 skills em [`AGENTS.md`](../../rules/AGENTS.md) §6.3 e ative somente as exigidas pelo escopo real da tarefa (sem duplicar a tabela aqui).

### 2.2. Zonas Epistêmicas (Critérios Binários)
Classifique o estado de conhecimento antes de editar código:

- **`ZONE_GREEN` (Execução Liberada):** Arquivos-alvo lidos, contratos/APIs confirmados e nenhuma ambiguidade bloqueante no escopo. Executar com `gemini-helium-medium` (`low` para comandos triviais/monitor).
- **`ZONE_AMBER` (Atrito / Probe Necessária):** Há `>= 1` incógnita relevante, API opaca ou risco de regressão moderado. Escalar raciocínio para **`gemini-4-neon-medium`** e rodar probe empírica antes de editar.
- **`ZONE_RED` (`[EPISTEMIC_HALT]`):** Congelamento imediato de escritas até re-ancoragem empírica se ocorrer qualquer um dos seguintes:
  - Requisitos contraditórios ou bloqueadores não resolvidos;
  - 2 turnos consecutivos sem probe em hipótese incerta;
  - Desvio claro do objetivo original do dono;
  - 2 falhas consecutivas de auto-cura no mesmo alvo.

---

## 3. Sondas Estruturais Automáticas (Época 0)

Execute estas quatro verificações e registre o resultado no Dossiê:
1. **Project Neural Map:** Verifica `.planning/project_neural_map.json` e `PROJECT_NEURAL_MAP.md`. Se ausentes ou desatualizados, agenda leitura/criação conforme [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md).
2. **Spoke Rule Factory:** Verifica `<repo_root>/.agents/rules/` e `.agents/spoke_manifest.json`. Se ausentes, ativa [`spoke_rule_factory`](../spoke_rule_factory/SKILL.md) (sem contaminar o Polo Global).
3. **GitHub Sovereign Backup:** Se a missão envolver refatoração ampla, exclusão ou risco estrutural, ativa [`github_sovereign_workflow`](../github_sovereign_workflow/SKILL.md) para checkpoint commit antes das mutações e entrega segura ao concluir.
4. **Pós-Missão RSI:** Prescreve registro de aprendizados / pós-mortem após homologação na Época IV via [`autonomous_rsi_engine`](../autonomous_rsi_engine/SKILL.md) respeitando isolamento **Dual-Pole** (Global vs. Projeto).

---

## 4. Dossiê, Invocação & Selo Estigmérgico

Os templates completos — **7 entregáveis obrigatórios de `.planning/mission_dossier.md`**, **payload JSON de invocação do subagente Refiner** e **schema canônico de `.planning/refiner_seal.json`** — residem em [`references/dossier_template.md`](references/dossier_template.md).

> **Teardown Transacional:** Ao final do turno (TaaS), o Agente Principal atualiza `"seal_status": "TURN_CONSUMED"` em `.planning/refiner_seal.json` para que o próximo turno revalide o contexto sem estado obsoleto.

---

## 5. Exemplar Contrastivo: Impulso Estocástico vs. Portão Titã v6.0

- **Anti-Pattern (Sem Portão):** IA abre `TransactionTable.tsx` diretamente, usa `transactions: any`, `new Audio('/beep.mp3')` (404 no console), `transition-all duration-300`, emoji genérico, zero `AbortController` e responde *"Espero que ajude!"*. Resultado: memory leak em unmount, jank visual, erro 404 e vazamento de tipos.
- **Padrão Titã v6.0 (Com Portão):** Refiner compila `.planning/mission_dossier.md` (`DIRECT_OPERATIONAL`, `nodes_target: 0`), ativa `modern_ui_craft` + `tactile_audio_sfx` + `hardened_clean_architecture` + `browser_visual_reasoning`, despacha artífice fim-a-fim (`TypeName: "self"`, `gemini-helium-medium`) que isola `useExportController` com `AbortController` e `Result<Blob, ExportError>`, aplica `framer-motion` spring (`stiffness: 420, damping: 28`), gera foley CC0 via `scripts/sfx_tool.py` e submete ao Juiz Red Team (`gemini-4-neon-medium`) no Chrome real com zero erros de console.
