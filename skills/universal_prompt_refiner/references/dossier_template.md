# Templates: Dossiê de Missão & Selo do Refiner (Época 0)

Arquivos de referência estendida para [`universal_prompt_refiner`](../SKILL.md).

## 1. Template do Dossiê (`.planning/mission_dossier.md`)

1. **Classificação de Modo & Desconstrução Forense em 4 Camadas:**
   - `mission_type`: `"ARCHITECTURAL"` (`nodes_floor: 3`, teto `7`) ou `"DIRECT_OPERATIONAL"` (`nodes_floor: 0`).
   - **Camada 1 — Contratos Explícitos (CE):** Entradas, saídas e restrições literais do usuário.
   - **Camada 2 — Contratos Implícitos (CI):** Invariantes obrigatórios (idempotência, `Result<T,E>`, `AbortController`, ARIA, 60fps/120Hz, atomic swap, segurança).
   - **Camada 3 — Pre-Mortem Forense T+12 Meses:** *"Assumindo falha catastrófica em produção, quais causas raízes microscópicas ocorreram?"*
   - **Camada 4 — Two-Man Rule Sign-Off:** Checklist de dupla checagem construtiva vs. Red Team.
2. **Critérios Observáveis & Skills Ativadas:** Tabela das skills ativadas (conforme `AGENTS.md` §6.3) e justificativa objetiva.
3. **Roadmap Determinístico Arquivo-a-Arquivo:** Sequência exata de dependências, sets disjuntos de arquivos e barreiras `HOLD/GO`.
4. **Matriz de Regras/Spokes Aplicáveis:** Leis aplicáveis e regras locais de `.agents/rules/`.
5. **Bespoke Dynamic Squad Blueprint & Topologia Cognitiva:**
   - Ordem executiva de despacho (ignorá-la dispara `[HARD HALT: SQUAD_DISPATCH_BYPASSED]`).
   - Parametrização de cada worker/subagente: `Role` sob medida para a física do problema, `FileSet` disjunto, Topologia (`LCS` | `ToT` | `GoT` | `DAS`), Modelo da Hierarquia v6.0 (`gemini-helium-low` | `gemini-helium-medium` | `gemini-helium-xhigh` | `gemini-4-neon-medium`) e modo de execução (`TypeName: "self"` para artífice motor fim-a-fim ou `/swarm` worker com `workspace:"share"`).
   - Encadeamento recomendado quando aplicável a UI/Áudio/Web: `dynamic_thought_router` → `modern_ui_craft` → `tactile_audio_sfx` → `forensic_adversarial_auditor` + `browser_visual_reasoning`.
6. **Matriz de Modos de Quebra & Mitigações:** Race conditions, locks Win32 `EBUSY`, memory leaks, quota <= 10%.
7. **Checklists Forenses Binários `[PASS | FAIL]` & Critérios de Aceite:** Verificáveis fisicamente no disco/console pelo Red Team na Época IV (`$LASTEXITCODE === 0`, zero stubs, zero erros no console; mentira aciona `[HARD REJECT: FRAUDULENT_CHECKLIST_SIGNOFF]`).

## 2. Invocação do Subagente Prompt Refiner (Época 0)

```json
{
  "Subagents": [
    {
      "TypeName": "self",
      "Role": "Universal Prompt Refiner & Epistemic Compiler",
      "Model": "Gemini Helium (Medium)",
      "Prompt": "Execute o Portão de Ingestão Mandatória v6.0 para a demanda: [DEMANDA_CRUA]. 1. Consulte .planning/project_neural_map.json (se existir) e verifique .agents/rules/ + spoke_manifest.json. 2. Selecione as skills aplicáveis dentre as listadas em AGENTS.md §6.3, avalie a zona epistêmica (GREEN/AMBER/RED) e a topologia inicial (LCS/ToT/GoT/DAS). 3. Classifique mission_type em 'ARCHITECTURAL' (Lean Modular Graph: 3-7 nós ricos, padrão 5) ou 'DIRECT_OPERATIONAL' (nodes_floor: 0). 4. Grave .planning/mission_dossier.md com os 7 entregáveis obrigatórios e .planning/refiner_seal.json com status SEALED_VALID. Aplique Null-Vocabulary estrito e retorne apenas o recibo."
    }
  ]
}
```

## 3. Schema Canônico do Selo (`.planning/refiner_seal.json`)

```json
{
  "seal_version": "6.0.0",
  "turn_index": 1,
  "timestamp": "2026-11-19T13:40:00Z",
  "user_raw_prompt_hash": "<sha256>",
  "mission_dossier_path": ".planning/mission_dossier.md",
  "mission_type": "DIRECT_OPERATIONAL",
  "nodes_target": 0,
  "epistemic_zone": "ZONE_GREEN",
  "active_thought_topology": "LINEAR_CAUSAL_STREAM",
  "recommended_model": "gemini-helium-medium",
  "active_skills_chain": [
    "universal_prompt_refiner",
    "hardened_clean_architecture",
    "forensic_adversarial_auditor",
    "github_sovereign_workflow"
  ],
  "seal_status": "SEALED_VALID",
  "authorized_operations": ["DISPATCH_SQUAD", "ATOMIC_CODE", "RUN_TESTS"]
}
```
