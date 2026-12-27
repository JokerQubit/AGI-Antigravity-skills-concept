# Research: <ID> — <Título curto>

> Salve em `.planning/investigations/inv_XXX_<slug>.md` e registre 1 linha em [`../investigations/INDEX.md`](../investigations/INDEX.md).

## Metadados
- **Status:** `active` | `superseded` | `archived`
- **Verificado em:** `YYYY-MM-DD`
- **Válido até:** `YYYY-MM-DD` *(30–90 dias para APIs/libs/modelos; longo prazo para arquitetura)*
- **Destino:** `ADR / DECISIONS.md` | `Skill` | `Descartado`

## 1. Pergunta & Decisão alvo
- **Memória & Canônicos consultados:** *(rodou `search_memory.py --root .` e leu `.planning/ssot_registry.json`? Quais módulos/investigações já existem?)*
- **Pergunta concreta:** *O que exatamente precisamos descobrir?*
- **Decisão que depende disso:** *Escolher A vs. B, validar viabilidade ou descartar.*
- **Limite de parada:** *Parar assim que houver evidência suficiente para decidir.*

## 2. Tabela de Evidências
| Opção / Achado | Prós | Contras / Riscos | Evidência (`arquivo:linha` ou URL) |
|---|---|---|---|
| Opção A | ... | ... | ... |
| Opção B | ... | ... | ... |

## 3. Fato Verificado vs. Em Aberto
- **Verificado:** ... *(com fonte/saída real)*
- **Em aberto / não confirmado:** ...

## 4. Veredito (máx. 3 linhas)
- **Escolha:** ...
- **Motivo:** ...
- **Próximo passo:** (destilar para `DECISIONS.md` / `PROJECT_NEURAL_MAP.md` ou criar spec em `.planning/specs/`).
