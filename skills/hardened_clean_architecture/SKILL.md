---
name: hardened_clean_architecture
version: 6.0.0
description: "Build/refactor backend services, APIs, domain logic, atomic persistence, concurrency locks (Result<T,E>, FsLockEngine, zero-stub). Backend, APIs, atomicidade ou concorrência."
---

# Hardened Clean Architecture & Defensive Concurrency — Hyper-Cortex v6.0

Playbook de engenharia defensiva em nível de produção. As implementações completas em TypeScript residem em [`references/implementations.md`](references/implementations.md) (leia sob demanda ao implementar).

> **Escopo & Roteamento v6.0:** Aplicável a qualquer alteração em código de produção, APIs, domínio ou persistência.
> - **Modelagem de Domínio & Concorrência Crítica:** **Gemini 4 Neon Medium** (`gemini-4-neon-medium`)
> - **Implementação Paralela de Camadas & Adaptadores:** **Helium Medium** (`gemini-helium-medium`, padrão) ou **Helium XHigh** (`gemini-helium-xhigh`, último caso em concorrência/estado extremo)

## 1. Camadas Desacopladas
- **`core/`** (`entities/`, `types/`, `ports/`): domínio puro, invariantes, `Result<T,E>`/`Option<T>` e interfaces abstratas (zero importação de I/O).
- **`use_cases/`**: orquestração de fluxos coordenando entidades e portas injetadas.
- **`adapters/`** (`storage/`, `api/`, `ui/`): implementações concretas de infra, validação de payload e UI.

## 2. Erros Tipados (`Result<T, E>` / `Option<T>`)
- Proibido `catch (e) {}` vazio, `return null` para falhas ou `throw` em fluxos esperados.
- Fronteiras externas (I/O, JSON, rede, banco) capturam exceções localmente no adaptador e retornam `Result<T, E>` discriminado; usar `assertNever` para exaustividade.

## 3. Persistência Atômica (`DeterministicAtomicSwap`)
Ciclo obrigatório de 6 fases para gravações críticas:
1. Staging no mesmo volume (`<target>.tmp.<pid>.<time>.<rand>`, evita `EXDEV`).
2. `fs.fsyncSync(fd)` antes de fechar.
3. SHA-256 pré-swap comparado ao buffer esperado.
4. `fs.renameSync` atômico.
5. SHA-256 pós-swap relido do destino consolidado.
6. Retorno de `Result<AtomicWriteReceipt, AtomicSwapError>`.

## 4. Exclusão Mútua (`FsLockEngine`)
- Lock exclusivo via `O_CREAT | O_EXCL` (`'wx'`) — zero TOCTOU.
- `LockMetadata` com `acquiredAt`, `ttlMs`, `ownerPid` e `leaseSignature`.
- Recuperação de stale lock quando expirado ou `!isProcessAlive(ownerPid)` (`process.kill(pid, 0)`).
- Remoção apenas se `leaseSignature` conferir; retry com backoff exponencial + Full Jitter.

## 5. Polling & Zero-Stub
- Preferir eventos/watchers; quando polling for inevitável, usar backoff exponencial com jitter retornando `Result<T, PollingError>`.
- Proibido `TODO`, `FIXME`, `pass`, `return null` para erros ou mocks em produção.

## 6. Checklist Forense Binário
- [ ] **`Result<T,E>` / `Option<T>`:** zero `any`, casts inseguros ou `catch` vazio; `assertNever` em uniões.
- [ ] **Zero-Stub:** zero `TODO`, `pass`, `return null` disfarçando erro ou mocks em produção.
- [ ] **`DeterministicAtomicSwap`:** staging + `fsyncSync` + rename + dupla verificação SHA-256.
- [ ] **`FsLockEngine`:** lock `'wx'`, metadata, liveness check e liberação por `leaseSignature`.
- [ ] **Portas Desacopladas:** zero importação reversa de `core/` para `adapters/`.
- [ ] **Polling Resiliente:** zero `sleep` fixo em loop.
- [ ] **Zero Vazamento Interno:** sem jargão de governança em UIs, logs ou APIs.
- [ ] **Build & Testes:** compilador/typecheck/testes limpos (`$LASTEXITCODE === 0`).

---

## Próximo Passo / Handoff
- Código validado em build/testes segue para auditoria independente via [`forensic_adversarial_auditor`](../forensic_adversarial_auditor/SKILL.md) (`agents/code-verifier.md`) e, após homologação, entrega segura via [`github_sovereign_workflow`](../github_sovereign_workflow/SKILL.md).
