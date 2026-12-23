# Registro de Decisões (`.planning/DECISIONS.md`)

> Log curto de decisões de arquitetura e workflow (evita rediscutir escolhas já feitas). Formato: **Contexto → Decisão → Motivo → Descartado**.

## 2026-12-22 — Pool Único de Cota & Dois Eixos (`Neon Medium` vs. `Helium`)
- **Contexto:** Benchmarks empíricos de assinatura e latência mostraram que: (a) cálculo de cota ≠ preço bruto de token; (b) `Helium` consome ~31%+ menos cota que `Neon Medium` no trabalho árduo (e `Helium` > `Hydrogen`); (c) `Helium High` (~11m16s) é zona morta perto de `Helium XHigh` (~13m22s) com qualidade bem inferior; (d) `Neon Medium` (~1% cota / 15m) é o *sweet spot* da família Neon, enquanto `Neon High` (~3% cota / 24m) e `Neon XHigh` (~5% cota / 34m) custam 3×–5× mais cota; (e) todos os modelos Gemini (**Neon + Helium**) compartilham o mesmo pool único de cota.
- **Decisão:** Roteamento em **2 eixos**: **`Gemini Neon (Medium)` para pensar/orquestrar/auditar arquitetura**; **`Gemini Helium` para trabalho árduo** (`Low` ~58s mecânica/monitor, `Medium` ~3m43s padrão geral incluindo pesquisa e `@verifier`, `XHigh` ~13m22s último recurso de execução pesada). Em 10–20% de cota, deslocar tarefas não críticas para `Helium Medium`/`Low`.
- **Descartado:** **`Gemini 4 Carbon`**, **`Helium High`** (zona morta), **`Neon High`** e **`Neon XHigh`** (fora da rota automática; `Neon XHigh` só por pedido explícito do usuário), e qualquer instrução de "trocar de família" para contornar cota esgotada.

## 2026-12-19 — Hierarquia de Modelos v6.0
- **Decisão:** `Gemini Neon (Medium)` como orquestrador/raciocínio; `Gemini Helium (Low / Medium / XHigh)` como executores (`Medium` padrão geral para pesquisa, análise, execução e `@verifier`; `Low` simples/monitor; `XHigh` último recurso para codificação ou análise extremamente complexa).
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
- **Decisão:** organizar enxames com **Diretor (`Gemini Neon (Medium)`) → [Lead opcional em 8+ workers] → Raias de Especialistas (`Helium`) + `@verifier` (`Medium` padrão; `XHigh` só alto risco)**, usando [`templates/swarm_org_template.md`](templates/swarm_org_template.md).
- **Motivo:** entrega especialização real sem *telefone sem fio*; travas externas (`hooks.json` + aprovação humana no Polo Global do RSI) evitam atalhos fora do escopo.
- **Descartado:** hierarquia rígida de 5 camadas (`diretor → gerente → coordenador → gestor → especialista`).

## 2026-12-19 — Rotação Autônoma de Chat & Advogado do Diabo
- **Decisão:** hook `context-health-guard` (`PreInvocation`, debounce em 120/200/280 passos) + `.planning/templates/handoff_template.md` + `agents/devils-advocate.md` (contexto limpo após 2 falhas seguidas ou expansão de escopo).
- **Motivo:** previne perda de precisão em chats longos e quebra viés de confirmação sem teatro de "auto-debate" no mesmo contexto.

---

## Gotchas (Armadilhas Já Resolvidas)

> Formato curto: **Sintoma → Causa raiz → Fix → Como evitar**.

### `rule1..3.md` não aplicavam automaticamente fora do plugin
- **Sintoma:** regras de modelo, quota e `/swarm` não apareciam em `<user_rules>` em novos turnos.
- **Causa raiz:** o loader de plugins do Antigravity injeta exclusivamente `rules/AGENTS.md`.
- **Fix:** núcleo sempre ativo consolidado em `rules/AGENTS.md`; `rule1..3.md` ficaram como referência expandida.
- **Como evitar:** toda regra que precisar valer em todo turno deve entrar em `rules/AGENTS.md`.

### `browser-mcp` aparecia duplicado
- **Sintoma:** duas cópias das mesmas 40+ ferramentas do `browser-mcp` montadas simultaneamente.
- **Causa raiz:** servidor declarado em `mcp_config.json` do plugin além do `browser-mcp` global.
- **Fix:** `mcp_config.json` limpo (`"mcpServers": {}`).
- **Como evitar:** antes de adicionar um MCP ao plugin, conferir se ele já existe globalmente.

### Rajada de `image-generator` gerou `HTTP 429` / `503`
- **Sintoma:** 4 chamadas paralelas (ou 2 seguidas) de geração de imagem falharam por limite/capacidade.
- **Causa raiz:** concorrência alta no endpoint de imagem.
- **Fix:** disparar 1 imagem por vez; se retornar `503`/`429`, parar e não entrar em retry loop.
- **Como evitar:** em geração de mídia, preferir lotes sequenciais curtos.
