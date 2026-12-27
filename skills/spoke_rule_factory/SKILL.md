---
name: spoke_rule_factory
version: 6.0.0
description: "New/unfamiliar repo missing .agents/rules/ or spoke_manifest.json; isolate stack rules in Project Pole. Onboarding/grounding local sem poluir o Polo Global."
---

# Spoke Rule Factory & Project Grounding Engine — v6.0

Playbook operacional para ancoragem determinística de repositórios heterogêneos sob a arquitetura **Hub-and-Spoke** do Hyper-Cortex v6.0. Garante que sintaxe, física de runtime, limites de hardware e toolchains nativas de qualquer projeto sejam codificados localmente com precisão forense, mantendo isolamento absoluto entre projetos e a Constituição Global.

---

## 1. Arquitetura Hub-and-Spoke & Teorema da Não-Contaminação

A governança cognitiva é estritamente particionada em duas camadas não-contaminantes:

```text
LAYER 0: SOVEREIGN HUB (Global/Plugin — Imutável por Spokes)
  • rules/AGENTS.md, rule1..4.md (Constituição, Swarm, Hierarquia de Modelos, Rota de Skills)
  • skills/ globais (craft cross-project, auditoria, computação autônoma, RSI Global)
        │
        ▼ (Compila & Projeta Invariantes sem Afrouxamento)
LAYER 1: PROJECT SPOKE (<repo_root>/.agents/ + .planning/project_neural_map.*)
  ├── .agents/rules/
  │   ├── 00_PROJECT_GROUNDING.md          (Identidade, topologia, metas, anti-goals)
  │   ├── 01_DOMAIN_CONSTITUTION.md        (Dialeto estrito, orçamentos, segurança, contratos)
  │   ├── 02_DOMAIN_SWARM_COGNITION.md     (Papéis bespoke do stack, disjunção, peer veto)
  │   └── 03_SOVEREIGN_EXECUTION_DEFAULTS.md (Comandos nativos verificados, auto-cura local)
  ├── .agents/skills/                      (Skills exclusivas do nicho/repositório — Project Pole)
  └── .agents/spoke_manifest.json          (Âncora criptográfica SHA-256 + link Neural Map)
```

### Invariantes de Isolamento (Zero Abstraction Leakage)
1. **Monotonicidade de Severidade:** Um Spoke pode **endurecer** restrições do ambiente (ex.: proibir `{}` em `onClientRender`, exigir `Result<T,E>`, impor `cargo clippy -- -D warnings`), mas **jamais pode afrouxar ou revogar** regras da Layer 0 (`[HARD REJECT: CONSTITUTIONAL_CONTAMINATION]`).
2. **Cerca de Vocabulário e Stack:** Conceitos de um ecossistema nunca vazam para outro nem para o Hub Global. Em um repositório Lua/C++, são proibidas suposições de DOM/Node/`npm`; regras privadas de negócio nunca sobem para skills globais.
3. **Autossuficiência Local:** Toda regra e skill específica reside em `<repo_root>/.agents/`, versionada com o projeto (respeitando `.gitignore` para artefatos efêmeros), permitindo cold-start imediato a qualquer agente futuro.

---

## 2. Integração Bidirecional com o Mapa Neural do Projeto

O **Spoke** (regras de execução) e o **Project Neural Map** (memória estrutural viva) operam acoplados para eliminar amnésia entre sessões:

- **SSOT Estrutural:** `.planning/project_neural_map.json` (máquina) + `PROJECT_NEURAL_MAP.md` (leitura rápida humana/agente).
- **Leitura no Step 0:** Antes de planejar ou editar código, leia `PROJECT_NEURAL_MAP.md` (ou `.planning/project_neural_map.json`) e `.agents/spoke_manifest.json`.
- **Conteúdo Mínimo do Mapa Neural:**
  1. `project_identity`: nome, stack primária/secundária, runtime exato.
  2. `module_topology`: diretórios-chave, fronteiras de domínio, arquivos críticos (*hotspots*).
  3. `stack_contracts`: dialeto obrigatório, padrões de erro, restrições de concorrência/memória.
  4. `verified_commands`: build, typecheck, lint, test (com status de disponibilidade real no host).
  5. `active_lessons_and_traps`: erros já ocorridos, armadilhas do repo e decisões arquiteturais (alimentado também pelo Project Pole do `autonomous_rsi_engine`).
  6. `spoke_sync`: `manifest_version`, SHA-256 dos arquivos de `.agents/rules/`, timestamp da última sincronização.

---

## 3. Checklist de Reconhecimento Forense (7 Dimensões Empíricas)

Antes de gerar ou atualizar um Spoke, meça empiricamente as 7 dimensões do repositório alvo (sem adivinhação):

- [ ] **Manifestos:** Ler `Cargo.toml`, `package.json`, `pyproject.toml`, `CMakeLists.txt`, `meta.xml`, `build.gradle.kts`, etc.
- [ ] **Lockfiles & Versão Exata:** Confirmar dialeto preciso (Lua 5.1 vs LuaJIT vs 5.4; Python 3.11 vs 3.8; React 19 vs 18; Rust edition 2021/2024).
- [ ] **Idiomas de AST & Erro:** Observar padrões reais do código (alocações em hot paths, `Result<T,E>` vs exceptions, tipagem estrita vs dinâmica).
- [ ] **Paradigma Temporal:** Identificar se é Soft Real-Time (`<= 16.66ms` 60fps / `8.33ms` 120fps), Async Event Loop ou Batch/Compute.
- [ ] **Concorrência & Locks:** Verificar single-thread tick, threads/actors e riscos de lock NTFS/Win32 (`EBUSY`/`EPERM`).
- [ ] **Hardware & Memória:** Mapear limites gráficos (DX9 HLSL SM 2.0/3.0 vs WebGL), comportamento de GC e orçamentos de RAM/GPU.
- [ ] **Toolchain Real no Host:** Confirmar quais executáveis (`luac`, `tsc`, `cargo`, `ruff`, `mypy`, `pytest`) existem de fato na máquina; nunca inventar comandos inexistentes.

---

## 4. Gatilhos de Auto-Sincronização (Auto-Sync Triggers)

Crie ou ressincronize `.agents/rules/`, `.agents/spoke_manifest.json` e o Project Neural Map automaticamente sempre que ocorrer um destes 4 eventos:

| Gatilho | Condição Detectada | Ação Executada |
|---|---|---|
| **1. Cold Onboarding** | Ausência de `.agents/rules/` ou `.agents/spoke_manifest.json` em repo ativo | Executa checklist das 7 dimensões → gera 4 regras canônicas + manifesto + Neural Map |
| **2. Stack / Dependency Drift** | Alteração em manifestos (`package.json`, `Cargo.toml`, `meta.xml`, etc.) ou novo framework | Reamostra dimensões afetadas → atualiza `01`/`03` + Neural Map + recalcula SHA-256 |
| **3. Topology Shift** | Criação/remoção de módulos principais ou mudança de arquitetura | Atualiza `00_PROJECT_GROUNDING.md`, `02_DOMAIN_SWARM_COGNITION.md` e `module_topology` |
| **4. Project-Pole RSI / Stale Hash** | Nova lição crítica registrada ou divergência de SHA-256 no `spoke_manifest.json` | Sincroniza regras/skills locais, `active_lessons_and_traps` e sela manifesto |

---

## 5. Pipeline de Compilação & Anatomia das 4 Regras Canônicas

### Pipeline Determinístico em 5 Fases
1. **Reconhecimento:** Leitura dos manifestos, lockfiles, amostra de código e checagem de binários no host (Seção 3).
2. **Mapeamento & Prova de Não-Contaminação:** Garantir zero relaxamento da Layer 0 e zero vazamento de stack alheia.
3. **Síntese Física:** Gravar os 4 arquivos em `.agents/rules/` (frontmatter `trigger: always_on` + `description` objetiva) e, se houver workflows recorrentes exclusivos do projeto, skills locais em `.agents/skills/<skill_name>/SKILL.md`.
4. **Validação Executável:** Testar os comandos catalogados em `03_SOVEREIGN_EXECUTION_DEFAULTS.md` com saída real (`$LASTEXITCODE === 0`).
5. **Selamento Dual:** Gerar `.agents/spoke_manifest.json` (hashes SHA-256) baseado em [`references/spoke_manifest_template.json`](references/spoke_manifest_template.json), inicializar catálogo SSOT se ausente (`.planning/templates/ssot_registry_template.json` e `.planning/templates/ssot_catalog_template.md`) e atualizar `.planning/project_neural_map.json` + `PROJECT_NEURAL_MAP.md` (handoff para [`fractal_thought_graph`](../fractal_thought_graph/SKILL.md)).

### Contrato de Cada Arquivo Canônico (`.agents/rules/`)
- **`00_PROJECT_GROUNDING.md`:** Missão real do software, personas técnicas de referência do domínio, topologia exata de diretórios, metas e *Anti-Goals* explícitos, ponteiro para `PROJECT_NEURAL_MAP.md`.
- **`01_DOMAIN_CONSTITUTION.md`:** Versão/dialeto exato da linguagem (permitido vs banido), orçamentos de CPU/frame/memória, padrão obrigatório de tipagem e tratamento de erros (`Result<T,E>` / checagem estrita), modelo de confiança e segurança.
- **`02_DOMAIN_SWARM_COGNITION.md`:** Papéis de enxame especializados na física do projeto (nunca papéis genéricos), fronteiras de propriedade disjunta de arquivos por módulo e critérios concretos de *Peer Veto*.
- **`03_SOVEREIGN_EXECUTION_DEFAULTS.md`:** Comandos exatos de compilação, typecheck, lint e teste verificados no host (`$LASTEXITCODE === 0`), mais receitas locais de limpeza de cache/build sem scripts descartáveis.

---

## 6. Contratos Contrastivos por Stack (Referência Rápida)

| Dimensão do Spoke | MTA:SA Real-Time Server (`Lua 5.1 / DX9`) | Simulador Científico (`Python 3.11 / Qiskit / C++`) | Web Fullstack (`Next.js / React 19 / TS`) |
|---|---|---|---|
| **Dialeto & Restrições (`01`)** | Lua 5.1 estrito: proibido `? :`, `${}`, `& \| ~`; usar `..`, `string.format`, `bit32.*`. Zero `{}` ou closures em `onClientRender`. | Python 3.11 estrito: tipagem explícita (`np.ndarray[..., np.complex128]`), proibido `Any`; unitariedade `<= 1e-12`, norma `1 ± 1e-9`. | TypeScript `"strict": true` (zero `any` / casts cegos); fronteira estrita Server vs `'use client'`. |
| **Física / Hardware (`01`)** | Tick `<= 16.66ms` (60fps); DX9 HLSL SM 2.0/3.0; pooling de fontes/shaders + `destroyElement()`. | Statevector limitado a `N <= 28` qubits em RAM padrão; acima disso exigir MPS/tensor network esparso. | Molas 2ª ordem (zero `transition-all`), GPU (`transform`/`opacity`), CLS `0.000`, INP `<= 16ms`. |
| **Segurança (`01`)** | Zero Client Trust: validar `client == source` no servidor para economia/estado. | Reprodutibilidade determinística de seeds e separação de fixtures vs parâmetros. | Sanitização de input em Server Actions/APIs, zero segredos em bundle client. |
| **Esquadrão Bespoke (`02`)** | `Lua Frame Optimizer`, `DX9 HLSL Craftsman`, `RPC State Sync Architect`. | `Hamiltonian Decomposer`, `Tensor Contraction Architect`, `Numerical Stability Auditor`. | `GPU Spring Craftsman`, `RSC Boundary Architect`, `Chrome Perceptual Inspector`. |
| **Toolchain (`03`)** | `luac -p <file>` + validação de tags em `meta.xml`. | `ruff check`, `mypy --strict`, `pytest`. | `tsc --noEmit`, `eslint`, `build` + `browser-mcp`. |

---

## 7. Checklist Forense Binário de Aceitação (10 Itens `[PASS | FAIL]`)

Qualquer item com `FAIL` aciona `[HARD REJECT]`:

1. [ ] **Não-Contaminação da Layer 0:** Nenhuma regra universal foi enfraquecida ou ignorada.
2. [ ] **Reconhecimento Empírico:** Todas as 7 dimensões foram medidas em arquivos reais do repo.
3. [ ] **Completude Canônica:** Os 4 arquivos `00`..`03` existem em `<repo_root>/.agents/rules/`.
4. [ ] **Dialeto & Versão Estritos:** Restrições sintáticas e versões exatas de runtime declaradas.
5. [ ] **Orçamentos Quantificados:** Limites de tempo/frame, memória e concorrência definidos.
6. [ ] **Esquadrão Bespoke:** Papéis de `02_DOMAIN_SWARM_COGNITION.md` derivam da física real do projeto.
7. [ ] **Toolchain Verificada no Host:** Comandos de `03` existem e passaram no ambiente real.
8. [ ] **Manifesto & Neural Map Sincronizados:** `.agents/spoke_manifest.json` e `.planning/project_neural_map.json` + `PROJECT_NEURAL_MAP.md` consistentes e com hashes válidos.
9. [ ] **Isolamento de Stack (Zero Leakage):** Zero termos/regras de stacks alheias ao projeto.
10. [ ] **Zero Stubs:** Zero `TODO`, placeholders ou seções vazias nas regras geradas.
