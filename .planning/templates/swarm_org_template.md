# Template: Organização de `/swarm` por Raias (2 vs. 3 Camadas)

> Prefira **especialização por raia (domínio)** + **quadro compartilhado**, não hierarquias de 5 camadas que geram *telefone sem fio* e queimam tokens.

## Padrão (2–6 workers — 2 Camadas)
- **Diretor (`Gemini Neon (Medium)`):** define escopo (`specs/`), trava contratos (`CONTRACT_STABLE`), integra `workspace:"share"` e atualiza `.planning/STATUS.md`.
- **Raias de Especialistas:** `FileSet` disjuntos, `workspace:"share"`:
  - `raia-core` (`Gemini Helium (Medium)`; `XHigh` só em último caso para concorrência/estado extremo)
  - `raia-ui` (`Gemini Helium (Medium)`)
  - `raia-tests` (`Gemini Helium (Medium)`)
- **Qualidade & Monitoramento (`workspace:"inherit"`):**
  - `@verifier` (`Gemini Helium (Medium)` padrão; `XHigh` apenas em missões arquiteturais/alto risco) — 1 para cada 2–4 autores; somente leitura + testes.
  - `monitor` (`Gemini Helium (Low)`) — apenas em tarefas longas.

## Sistemas Grandes (8–15 workers — 3 Camadas)
Ative um **Lead de Área** (`Gemini Helium (Medium)`; `XHigh` apenas em coordenação técnica extrema) apenas quando uma área tiver 3+ especialistas:
- **Diretor (`Gemini Neon (Medium)`)** → **Leads por canal:** `[channel:backend]`, `[channel:ui]`, `[channel:qa]` → **Especialistas** + **1 `@verifier` por área**.

## Regras Anti-Caos & Segurança
- **Brief enxuto e fechado:** arquivos que possui, arquivos proibidos, contrato de entrada/saída e critério de pronto.
- **Handoffs `@peer` silenciosos:** `autor → @verifier`, `verifier → @autor`. Só marque `@coordinator` em `[done]` ou bloqueio real.
- **Teto de escopo:** zero ação fora do diretório/escopo autorizado, zero desabilitação de testes/tipos/locks para "fazer passar".
- **Freio de quota:** checar `swarm{action:"models"}` antes de abrir nova onda (`<= 10%` pausa + checkpoint; `<= 5%` suspende + `schedule`).
