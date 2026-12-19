# Registro de Decisões (`.planning/DECISIONS.md`)

> Log curto de decisões de arquitetura e workflow (evita rediscutir escolhas já feitas). Formato: **Contexto → Decisão → Motivo → Descartado**.

## 2026-12-19 — Hierarquia de Modelos v6.0
- **Decisão:** `Gemini Neon (Medium)` como orquestrador/raciocínio; `Gemini Helium (Low / Medium / XHigh)` como executores (`Medium` padrão, `Low` simples/monitor, `XHigh` complexas/`@verifier` de código).
- **Motivo:** separação clara sem zonas cinzentas e melhor custo-benefício no uso real.
- **Descartado:** **Gemini 4 Carbon** (fora de uso) e tier **`high`** (fora da rota padrão).

## 2026-12-19 — Regra Única Sempre Ativa (`rules/AGENTS.md`)
- **Decisão:** concentrar todos os invariantes ativos em `rules/AGENTS.md`, mantendo `rule1..3.md` apenas como referências expandidas.
- **Motivo:** o loader de plugins do Antigravity injeta exclusivamente `rules/AGENTS.md` em todo turno.
- **Descartado:** depender de `rule1..3.md` para carregamento automático (não acontece).

## 2026-12-19 — `mcp_config.json` Vazio no Plugin
- **Decisão:** deixar `"mcpServers": {}` em `mcp_config.json`.
- **Motivo:** `browser-mcp` já está instalado globalmente; mantê-lo no plugin montava duas cópias idênticas das mesmas ferramentas.

## 2026-12-19 — `SKILL.md` Enxuto + `references/`
- **Decisão:** mover blocos longos de código de `hardened_clean_architecture`, `modern_ui_craft` e `tactile_audio_sfx` para `references/`.
- **Motivo:** reduziu 76%–82% do tamanho carregado por ativação sem perder nenhum exemplo.

## 2026-12-19 — `/swarm` por Raias (2–3 Camadas) + Limites Externos
- **Decisão:** organizar enxames com **Diretor (`Gemini Neon (Medium)`) → [Lead opcional em 8+ workers] → Raias de Especialistas (`Helium`) + `@verifier` (`XHigh`)**, usando [`templates/swarm_org_template.md`](templates/swarm_org_template.md).
- **Motivo:** entrega especialização real sem *telefone sem fio*; travas externas (`hooks.json` + aprovação humana no Polo Global do RSI) evitam atalhos fora do escopo.
- **Descartado:** hierarquia rígida de 5 camadas (`diretor → gerente → coordenador → gestor → especialista`).
