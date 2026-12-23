# Hyper-Cortex v6.0 (`agi-research`)

<div align="center">

![Hyper-Cortex v6.0 Studio](assets/images/hc_v6_env_hero.jpg)

**A lean, self-improving engineering plugin for Google Antigravity — pairing a single always-on constitution, lane-based `/swarm` orchestration, real lifecycle safety hooks, structured research & planning, and 14 on-demand playbooks.**

[![Antigravity](https://img.shields.io/badge/Google%20Antigravity-2.0%2B-1F2937?style=for-the-badge&logo=google&logoColor=white)](https://github.com/JokerQubit/AGI-Antigravity-skills-concept)
[![Version](https://img.shields.io/badge/Version-6.0.0-0F766E?style=for-the-badge)](./plugin.json)
[![Skills](https://img.shields.io/badge/Skills-14%20Playbooks-334155?style=for-the-badge)](#-the-14-skill-mesh)
[![Agents](https://img.shields.io/badge/Agents-3%20Reusable%20Roles-475569?style=for-the-badge)](#-reusable-agents-agents)
[![Hooks](https://img.shields.io/badge/Hooks-Safety%20%2B%20RSI%20Sensor-92400E?style=for-the-badge)](#-lifecycle-hooks--autonomous-rsi)

[Model Routing](#-model-routing--the-10-quota-brake) • [Planning & Research](#-planning-research--project-memory) • [Swarm Lanes](#-lane-based-swarm-orchestration) • [Hooks & RSI](#-lifecycle-hooks--autonomous-rsi) • [14 Skills](#-the-14-skill-mesh) • [Quick Start](#-quick-start)

</div>

---

## Why Hyper-Cortex v6.0

Generic agent setups break down on real repositories: rules bloat context, parallel agents overwrite each other's files, old planning docs turn into stale noise, and "self-improvement" stays a wish written in markdown instead of an actual feedback loop.

**Hyper-Cortex v6.0** keeps the runtime surface small, explicit, and mechanically guarded:

| Common Failure Mode | Hyper-Cortex v6.0 Solution |
| :--- | :--- |
| Rules spread across files that never load | **Single always-on [`rules/AGENTS.md`](./rules/AGENTS.md)** (the only rule file injected by Antigravity plugins on every turn); `rule1..3.md` serve as expanded references. |
| Bloated skills flooding context | **Lean `SKILL.md` + `references/`**: heavy code snippets live in `references/` and load only when implementing (76%–82% smaller on the 3 largest skills). |
| Colliding parallel edits & noisy chats | **Lane-based `/swarm`**: disjoint file ownership, `workspace:"share"` for parallel editors, `1 @verifier` per 2–4 authors, silent `@peer` handoffs. |
| Unbounded quota burn mid-refactor | **$\le 10\%$ Quota Brake**: halts new waves, checkpoints to `.planning/ledger/`, and schedules auto-resume after `quota_resets`. |
| Lost research & stale session state | **`.planning/` hygiene**: `STATUS.md`, `ROADMAP.md`, `DECISIONS.md`, `investigations/INDEX.md`, reusable `templates/`, and `archive/`. |
| Unsafe git shortcuts & unlogged failures | **Real `hooks.json`**: prompts before `git push --force` / `git commit --no-verify`, and logs recurring command errors to feed RSI candidates. |

---

## ⚡ Model Routing & The ≤10% Quota Brake

Routing optimizes two separate axes inside a **single shared Gemini quota pool** — **`Gemini Neon (Medium)` to think** (~1% quota sweet spot, faster and smarter than forcing Helium to max) and **`Gemini Helium` to build** (~31%+ less subscription quota than `Neon Medium`). **`Carbon`, `Helium High` (dead zone: ~11m16s vs ~13m22s for xHigh), `Neon High` (~3% quota), and `Neon XHigh` (~5% quota) are excluded from automatic routing**:

| Role | Model ID (`invoke_subagent.Model`) | When It Runs |
| :--- | :--- | :--- |
| **Orchestrator & Deep Reasoning (Think Axis)** | `gemini-4-neon-medium` (`Gemini Neon (Medium)`) | `/swarm` coordinator, GoT/DAS architecture, planning, systemic root-cause analysis, independent Red Team audits (~1% quota sweet spot). Never spawned as a `/swarm` worker. |
| **Simple & Monitoring (Build Axis)** | `gemini-helium-low` (`Gemini Helium (Low)`) | Trivial commands, frequent task `monitor` workers, read/grep/status checks, routine git steps (~58s). |
| **Standard Default (Build Axis)** | `gemini-helium-medium` (`Gemini Helium (Medium)`) | Default for most work: research, everyday analysis, well-specified features, Direct Mode tasks, docs, tests, default code/doc `@verifier` workers (~3m43s, ~31%+ quota savings vs `Neon Medium`). |
| **Last-Resort Complex (Build Axis)** | `gemini-helium-xhigh` (`Gemini Helium (XHigh)`) | **Last resort only:** extremely complex coding/concurrency beyond `Medium`, root causes persisting after 2 `Medium` failures, or architectural/high-risk code `@verifier` workers inside `/swarm` (~13m22s). |

**Dynamic Rules:**
- **2-Axis Escalation:** For **execution / inside `/swarm`**, step `low` → `medium` after a build/test failure or scope growth, and `medium` → `xhigh` **only as a last resort** (after 2 consecutive `Medium` failures or extreme complexity). For **reasoning / architecture / systemic root-cause outside `/swarm`**, escalate straight to `Gemini Neon (Medium)` (never automatically to `Neon High`/`Neon XHigh`).
- **Single-Pool Quota Brake ($\le 10\%$ / $\le 5\%$):** **All Gemini models (Neon + Helium) share one subscription quota pool** — switching tiers or families does **not** bypass exhaustion. At **10–20%**, shift non-critical work from `Neon Medium` → `Helium Medium`/`Low`. At **$\le 10\%$**, stop spawning new waves and finish only in-flight atomic writes. At **$\le 5\%$**, land work, shut down active subagents/workers, save a checkpoint in `.planning/ledger/`, and schedule resumption with `schedule` after `quota_resets`.

---

## 🧭 Planning, Research & Project Memory

<div align="center">

![Minimalist architectural planning room](assets/images/hc_v6_env_planning.jpeg)

</div>

A lightweight `.planning/` layout separates **live state**, **roadmap**, **decisions**, **research**, and **history** so every session resumes cleanly without stale state:

| Path | Purpose |
| :--- | :--- |
| [`.planning/STATUS.md`](./.planning/STATUS.md) | 20–30 line live snapshot: current mode, next step, completed items, and blockers. |
| [`.planning/ROADMAP.md`](./.planning/ROADMAP.md) | Priority queue with 4 blocks: *Now (max 1–2)*, *Next*, *Parking Lot*, *Done / Discarded*. |
| [`.planning/DECISIONS.md`](./.planning/DECISIONS.md) | Short decision log (*Context → Decision → Reason → Discarded*) to avoid relitigating choices. |
| [`.planning/project_neural_map.json`](./.planning/project_neural_map.json) & [`PROJECT_NEURAL_MAP.md`](./.planning/PROJECT_NEURAL_MAP.md) | Machine + human architecture map (topology, public contracts, dependency graph, ADRs, traps). |
| [`.planning/investigations/INDEX.md`](./.planning/investigations/INDEX.md) | Catalog of all `inv_*.md` reports (1-line summary + status) to reuse prior research first. |
| [`.planning/templates/`](./.planning/templates/) | Ready-to-use templates: [`research_template.md`](./.planning/templates/research_template.md), [`spec_template.md`](./.planning/templates/spec_template.md), [`swarm_org_template.md`](./.planning/templates/swarm_org_template.md). |
| `.planning/archive/YYYY-MM-DD_<slug>/` | Closed mission artifacts archived out of the active workspace. |

### Definition of Done by Scale
- **Quick (bugfix / doc / config):** file updated + check/lint passes + clean diff.
- **Feature:** code + test + `PROJECT_NEURAL_MAP.md` refreshed + `@verifier` (`Gemini Helium (Medium)`).
- **Architectural:** `CONTRACT_STABLE` interfaces + `workspace:"share"` + Gauntlet (`Gemini Neon (Medium)`) + git backup before and after.

---

## 🕸️ Lane-Based `/swarm` Orchestration

<div align="center">

![Symmetrical studio hall with parallel workstation lanes](assets/images/hc_v6_env_swarm.jpeg)

</div>

Instead of deep 5-layer corporate trees that lose context in repeated summaries, Hyper-Cortex uses **flat lane-based specialization** (full template in [`swarm_org_template.md`](./.planning/templates/swarm_org_template.md)):

- **1-Layer (single file / quick fix):** one end-to-end agent reads, edits, and validates — zero `/swarm` overhead.
- **2-Layer Default (2–6 workers):** **Director** (`Gemini Neon (Medium)`) → parallel **Specialist Lanes** (`Helium`, disjoint `FileSet`, `workspace:"share"`) + **`@verifier`** (`Gemini Helium (Medium)` default; `XHigh` only for architectural/high-risk code, read-only, 1 per 2–4 authors) + optional **`monitor`** (`Gemini Helium (Low)`).
- **3-Layer Large Systems (8–15 workers):** adds an **Area Lead** (`Gemini Helium (Medium)` default; `XHigh` only for extreme technical coordination) per channel (`[channel:backend]`, `[channel:ui]`, `[channel:qa]`) only when a domain has 3+ specialists.
- **Board Hygiene:** `@mentions` wake only the next peer (`author → @verifier`); `@coordinator` is pinged only on `[done]` or real blockers.

---

## 🔄 Lifecycle Hooks & Autonomous RSI

<div align="center">

![Quiet timber and concrete craft workshop overlooking a reflection garden](assets/images/hc_v6_env_rsi.jpeg)

</div>

Hyper-Cortex enforces key guardrails outside the model via [`hooks.json`](./hooks.json) and feeds real friction back into a **3-layer autonomous improvement loop**:

### Installed Lifecycle Hooks (`hooks.json`)
| Hook | Event | Script | Behavior |
| :--- | :--- | :--- | :--- |
| **`git-safety-gate`** | `PreToolUse` (`run_command`) | [`scripts/hook_guard.py`](./scripts/hook_guard.py) | Prompts confirmation (`"decision": "ask"`) before `git push --force`/`-f` (allows `--force-with-lease`) or `git commit --no-verify`. |
| **`rsi-friction-collector`** | `PostToolUse` (`run_command`) | [`scripts/rsi_collector.py`](./scripts/rsi_collector.py) | Silently ignores successful commands; logs failed commands to `.planning/post_mortem/friction_log.jsonl` with normalized error signatures. |

### 3-Layer RSI Autonomy
1. **Layer 0 — Sensor (100% autonomous):** `rsi_collector.py` records real failures and opens a draft in [`.planning/rsi/candidates/`](./.planning/rsi/candidates/README.md) once the same normalized signature recurs **`>= 2` times**.
2. **Layer 1 — Project Pole (autonomous with verification):** repo-specific patterns update `<repo>/.agents/rules/` or `.agents/skills/` (max 1 patch/session, validated by `code-verifier`, never weakening Layer 0).
3. **Layer 2 — Global Pole (propose → human approve):** changes to `rules/AGENTS.md`, `skills/*/SKILL.md`, or `hooks.json` wait for explicit user approval — preventing silent rule drift or reward-hacking shortcuts.

---

## 👥 Reusable Agents (`agents/`)

Ready-to-reference role specs stored in [`agents/`](./agents/) keep delegation crisp and consistent:

| Agent | Recommended Model | Responsibility |
| :--- | :--- | :--- |
| [`agents/refiner.md`](./agents/refiner.md) | `Gemini Helium (Medium)` / `Neon (Medium)` | Reads `STATUS.md`, `ROADMAP.md`, `DECISIONS.md`, and `investigations/INDEX.md`; routes **`Research first` / `Plan first` / `Execute now`**. |
| [`agents/code-verifier.md`](./agents/code-verifier.md) | `Gemini Helium (Medium)` (default) | Independent read-only auditor: reads diffs, runs native compilers/tests, checks stubs/secrets/console, returns `[APPROVED]` or `[HARD REJECT]`; escalates to `XHigh` only for high-risk/architectural audits. |
| [`agents/research-scout.md`](./agents/research-scout.md) | `Gemini Helium (Low)` / `Medium` | Fast read-only fact gathering anchored strictly to `<file>:<line>`. |

---

## 🧰 The 14-Skill Mesh

Skills load **on demand** via progressive disclosure (metadata always visible, full playbook read only when triggered).

### Governance, Reasoning & Swarm (5)
| Skill | Scope |
| :--- | :--- |
| [`universal_prompt_refiner`](./skills/universal_prompt_refiner/SKILL.md) | Ingestion gate, 8-axis signature, Direct vs. Architectural classification, `.planning/refiner_seal.json`. |
| [`adaptive_token_governance`](./skills/adaptive_token_governance/SKILL.md) | Cost-complexity routing, `Neon Medium` + `Helium Low/Medium/XHigh` matrix, drawdown breakers, $\le 10\%$ Quota Brake. |
| [`dynamic_thought_router`](./skills/dynamic_thought_router/SKILL.md) | Dynamic selection between **LCS**, **ToT ($A^*$)**, **GoT**, and **DAS ($K \le 3$)**. |
| [`fractal_thought_graph`](./skills/fractal_thought_graph/SKILL.md) | Project Neural Map maintenance and 3–7 node Lean Modular Graphs in `.planning/nodes/`. |
| [`swarm_orchestration`](./skills/swarm_orchestration/SKILL.md) | Native `/swarm` & `invoke_subagent`, `synaptic_bus.json`, 5-phase contracts, SCDA, and `FsLockEngine`. |

### Engineering, Craft & QA (5)
| Skill | Scope |
| :--- | :--- |
| [`hardened_clean_architecture`](./skills/hardened_clean_architecture/SKILL.md) | Lean core (51 lines) + [`references/implementations.md`](./skills/hardened_clean_architecture/references/implementations.md): `Result<T,E>`, `DeterministicAtomicSwap`, `FsLockEngine`, zero-stub code. |
| [`modern_ui_craft`](./skills/modern_ui_craft/SKILL.md) | Lean core (35 lines) + [`references/components-and-prompts.md`](./skills/modern_ui_craft/references/components-and-prompts.md): 120Hz spring physics, GPU-only motion, 8-variable `image-generator` prompts. |
| [`tactile_audio_sfx`](./skills/tactile_audio_sfx/SKILL.md) | Lean core (39 lines) + [`references/spatial-sound-manager.md`](./skills/tactile_audio_sfx/references/spatial-sound-manager.md): real CC0 Foley via [`scripts/sfx_tool.py`](./scripts/sfx_tool.py), LUFS normalization, 3D HRTF. |
| [`browser_visual_reasoning`](./skills/browser_visual_reasoning/SKILL.md) | Live Chrome verification via `browser-mcp` (`perceptual_audit.js`, `CLS=0`, `INP<=16ms`, zero console/404 errors). |
| [`forensic_adversarial_auditor`](./skills/forensic_adversarial_auditor/SKILL.md) | Independent Red Team Judge, 5-pass Sovereign Gauntlet (G-0..G-4), CAFE premise fuzzing, disk/compiler proof. |

### OS Ops, Repo Grounding, GitHub & Evolution (4)
| Skill | Scope |
| :--- | :--- |
| [`autonomous_computer_use`](./skills/autonomous_computer_use/SKILL.md) | Closed-loop OODA shell ops and OS self-healing (`EADDRINUSE`, zombie PIDs, Windows `EBUSY`/`EPERM`, `.git/*.lock`). |
| [`spoke_rule_factory`](./skills/spoke_rule_factory/SKILL.md) | Onboarding unfamiliar repos with isolated `<repo_root>/.agents/rules/`, `.agents/skills/`, and `spoke_manifest.json`. |
| [`autonomous_rsi_engine`](./skills/autonomous_rsi_engine/SKILL.md) | Dual-Pole friction post-mortems, deduplication, monotonic safety checks, and rollback criteria. |
| [`github_sovereign_workflow`](./skills/github_sovereign_workflow/SKILL.md) | Pre-flight backup snapshots, secret/`.gitignore`/binary hygiene, Conventional Commits, safe `git push`. |

---

## 📜 Rules Layout (`rules/`)

| File | Loading | Purpose |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](./rules/AGENTS.md) | **Always-on** (loaded by Antigravity on every turn) | Core constitution, lifecycle, Dual-Pole autonomy, Layer 0 invariants, model routing, Quota Brake, `/swarm` rules, 14-skill routing table, `STATUS.md`, Definition of Done, and GitHub backup rules. |
| [`rules/rule1.md`](./rules/rule1.md) | On-demand reference | Expanded `/swarm` concurrency, workspace isolation, and 5-phase contract specs. |
| [`rules/rule2.md`](./rules/rule2.md) | On-demand reference | Expanded epistemic uncertainty ($\varepsilon_t$), reasoning topologies, model matrix, and Quota Brake. |
| [`rules/rule3.md`](./rules/rule3.md) | On-demand reference | Expanded 14-skill routing table, Neural Map / `.agents/` standards, and GitHub Sovereign Backup. |

---

## ⚙️ Quick Start

Clone directly into your Google Antigravity plugins folder:

**Windows (PowerShell):**
```powershell
git clone https://github.com/JokerQubit/AGI-Antigravity-skills-concept.git "$env:USERPROFILE\.gemini\config\plugins\agi-research"
```

**macOS / Linux:**
```bash
git clone https://github.com/JokerQubit/AGI-Antigravity-skills-concept.git ~/.gemini/config/plugins/agi-research
```

Open **Google Antigravity**. The plugin loads automatically from [`plugin.json`](./plugin.json), with `rules/AGENTS.md` always active and [`hooks.json`](./hooks.json) protecting git commands and logging recurring tool friction.

> **Note on `browser-mcp`:** [`mcp_config.json`](./mcp_config.json) ships empty (`"mcpServers": {}`) so it does not duplicate a globally configured `browser-mcp`. If you don't already have `browser-mcp` installed globally, add `@agent360/browser-mcp@latest` there.

### Helpful Slash Commands
- **`/plan`** — align on scope and milestones before multi-file edits.
- **`/goal`** — run longer missions thoroughly until all checks pass.
- **`/schedule`** — set recurring reviews (e.g., pruning stale rules/investigations) or post-quota wakeups.

---

## 🤝 Contributing

1. Fork the repo and create a branch (`git checkout -b feat/your-improvement`).
2. Keep `rules/AGENTS.md` compact and move detailed code samples into `skills/<name>/references/`.
3. Verify JSON manifests (`plugin.json`, `mcp_config.json`, `hooks.json`), relative markdown links, and `scripts/` syntax before opening a Pull Request.

<div align="center">
<sub>Hyper-Cortex v6.0 • Google Antigravity Plugin • OmniCognition Labs</sub>
</div>
