# Rule 3: Malha de Skills, Grounding de Projeto & GitHub Sovereign Backup

> *Referência expandida de [`AGENTS.md`](AGENTS.md) §6.3–6.4 (único arquivo carregado automaticamente pelo plugin).*

Governa a auto-descoberta de skills, o padrão de contexto permanente de projeto (Spoke + Project Neural Map) e o protocolo obrigatório de backup e publicação segura no GitHub.

---

## 1. Auto-Roteamento & Composição de Skills

A tabela canônica das 16 skills do plugin e seus gatilhos de carregamento reside em [`AGENTS.md`](AGENTS.md) §6.3 (carregar via `read_file` antes de executar).

**Descoberta Complementar (Host & Polo de Projeto):**
- Verificar também skills do **Polo de Projeto** em `<repo_root>/.agents/skills/*/SKILL.md` quando existirem.
- Integrar skills nativas do host Antigravity quando cabível (`antigravity-guide`, `agy-customizations`, `automation`, `generative_ui`, `plugin`, `run-workflow`, `ui-plugin-navigation`, `migrate-agent-settings`, `migrate-workflows`; `swarm_monitor` apenas pelo worker monitor).
- **Composabilidade (UISC):** Combinar skills em cadeia sequencial, paralela disjunta ou adversarial, respeitando a precedência `Auditor > Execução > UI`.

---

## 2. Padrões de Projeto & Project Neural Map (Anti-Amnesia)

Todo repositório sob atuação contínua deve manter contexto estrutural rigoroso e isolado:

1. **Polo Local do Repositório (`.agents/`):**
   - `<repo_root>/.agents/rules/` + `.agents/spoke_manifest.json` — compilados via `spoke_rule_factory` se o repositório ainda não possuir grounding local.
   - `<repo_root>/.agents/skills/` — skills especializadas do projeto/stack, estritamente isoladas do Polo Global.
2. **Mapa Neural do Projeto (`.planning/project_neural_map.json` + `.planning/PROJECT_NEURAL_MAP.md`):**
   - Padrão obrigatório de memória arquitetural contendo: topologia de módulos, contratos públicos/tipos, grafo de dependências, decisões arquiteturais (ADRs) e registro de falhas/anti-patterns já resolvidos.
   - **Invariante Anti-Amnésia:** Ler o Mapa Neural no Step 0 antes de planejar ou editar; atualizá-lo ao encerrar mudanças estruturais (`[HARD REJECT: PROJECT_AMNESIA_DRIFT]`).

---

## 3. Regra Soberana de Backup & Entrega no GitHub

Operações em repositórios Git seguem [`github_sovereign_workflow`](../skills/github_sovereign_workflow/SKILL.md):

1. **Backup Obrigatório ANTES de Operações Arriscadas ou Maiores:**
   - Gatilhos: refatoração multi-arquivo, migração de schema/regras, alterações destrutivas ou antes de disparar ondas paralelas de `/swarm` no working tree.
   - Ação: garantir ponto de restauração limpo (commit de snapshot pré-operação ou branch/stash verificado) antes de iniciar mutações de alto impacto.
2. **Fechamento Seguro de Workflow (`git add .` $\to$ `git commit` $\to$ `git push`):**
   - Ao concluir um fluxo de trabalho seguro e validado em repositório com remote Git configurado (salvo instrução explícita em contrário do usuário):
     1. **Inspeção de Segurança:** Auditar `git status` e `.gitignore` para bloquear vazamento de secrets (`.env`, tokens, chaves privadas), arquivos temporários ou binários grandes indevidos.
     2. **Stage & Commit:** Executar `git add .` e `git commit` com mensagem clara no padrão Conventional Commits refletindo apenas o trabalho real validado.
     3. **Push Seguro:** Verificar branch/upstream e executar `git push` (proibido `git push --force` destrutivo em branches protegidas/compartilhadas sem pedido explícito).
