# Handoff — `<slug-da-missão>`

> Salve em `.planning/HANDOFF.md` antes de rotacionar para um chat novo. Mantenha entre **15 e 30 linhas** (nunca cole o histórico inteiro).

- **Data:** `YYYY-MM-DD`
- **Objetivo atual:** *(1–2 linhas)*
- **Fase:** `research` | `spec` | `implementação` | `auditoria`
- **Último commit / branch:** `<sha>` (`<branch>`)

## Já pronto e validado
- ... *(arquivos + comando/resultado que provou)*

## Próximos passos (1–3 exatos)
1. ...
2. ...
3. ...

## Decisões / gotchas que NÃO podem ser violados
- Ver [`.planning/DECISIONS.md`](DECISIONS.md) e [`.planning/STATUS.md`](STATUS.md).
- ...

## Canônicos Ativos & Harness Único (NÃO duplicar)
- **Catálogo SSOT:** `.planning/ssot_registry.json` (`PROJECT_SSOT_CATALOG.md`)
- **Harness principal:** `<comando-do-harness>`
- **Módulos/guards ativos:** `<id -> canonical_path>`

## Arquivos para ler primeiro
- `.planning/ssot_registry.json` (ou `PROJECT_SSOT_CATALOG.md`)
- `...`

## Prompt para colar no chat novo
> Leia `.planning/HANDOFF.md`, `.planning/STATUS.md` e `.planning/ssot_registry.json` (se existir) e continue a partir do passo 1 sem recriar módulos já ativos.

> **Rotação automática (CLI):** `python -S ~/.gemini/config/plugins/agi-research/scripts/rotate_chat.py --cwd "<cwd>"` (padrão `--idle` aguarda o dono; use `--auto-start` ou `--marathon` para retomar imediatamente). Use sempre como última chamada de ferramenta do turno.
