# Protocolo Estendido do Barramento Sináptico (`synaptic_bus.json` v6.0)

Referência estendida para [`swarm_orchestration`](../SKILL.md).

## 1. Schema Canônico (`synaptic_bus.json` v6.0)

```json
{
  "bus_version": "6.0.0",
  "meta": {
    "updated_at": "2026-11-19T13:40:00Z",
    "mission_hash": "<sha256>"
  },
  "project_neural_map_ref": ".planning/project_neural_map.json",
  "operational_state": {
    "epistemic_zone": "ZONE_GREEN",
    "active_conflicts_count": 0,
    "active_expediente": 4,
    "active_wave": 1
  },
  "quantum_contracts": {
    "src/core/ports/IStorage.ts": {
      "status": "CONTRACT_STABLE",
      "owner": "storage-worker",
      "sha256": "...",
      "superseded_by": null
    }
  },
  "associative_memory": {
    "engrams": [
      {
        "id": "ENG-001",
        "invariant": "FileSet(Si) ∩ FileSet(Sj) = ∅",
        "active": true
      }
    ]
  },
  "conflict_resolution_engine": {
    "active_conflicts": [],
    "refuted_vectors_blacklist": []
  }
}
```

## 2. Contratos em 5 Fases

`CONTRACT_HOLD` (bloqueio exclusivo do titular; consumidores suspensos) → `CONTRACT_DRAFT` (aberto a peer review) → `CONTRACT_VERIFYING` (congelado para compilação `Result<T,E>` e testes) → `CONTRACT_STABLE` (**GO** imutável para downstream) → `CONTRACT_DEPRECATED` (`superseded_by` obrigatório).

> *Invariante:* Todos os contratos base DEVEM atingir `CONTRACT_STABLE` antes da Época III.

## 3. Resolução de Conflitos (SCDA — Synaptic Consensus & Dialectical Arbitration)

Em colisão de assinaturas ou `[PEER_VETO]` mútuo:
1. Contratos entram em `CONTRACT_HOLD`.
2. Comparar as opções por critérios binários em ordem de precedência:
   - **Tipagem e segurança de erro** (`Result<T,E>` estrito sem `any`/stubs).
   - **Isolamento de falhas e concorrência** (locks, atomicidade, zero race condition).
   - **Aderência a performance e simplicidade** (menor acoplamento mantendo SLA).
3. Se uma opção dominar claramente, adotá-la; em empate real, sintetizar Port Adapter com `Result<T,E>` e revalidar até `CONTRACT_STABLE`.

## 4. Exclusão Mútua em Disco (`FsLockEngine` & `DeterministicAtomicSwap`)

- Escritas concorrentes em arquivos compartilhados (`.planning/synaptic_bus.json`, `expediente_state.json`) usam lockfile atômico `O_CREAT | O_EXCL` (`'wx'`) com `ttl_ms`, PID liveness check para stale lock break e backoff exponencial com Full Jitter.
- Persistência via staging no mesmo volume (`<target>.tmp.<pid>.<ts>`) + `fsync` + dupla verificação SHA-256 + rename atômico, evitando corrupção e `EBUSY` em Windows NTFS.

## 5. Supervisory Rejection Dossier & Blacklist Acumulativa

Reprovações no Gauntlet, Verifier ou Peer Veto gravam `.planning/rejections/rejection_dossier_<slug>.json` contendo `failing_vectors`, `blacklisted_patterns` e `mandatory_mutation_axis`. O autor lê o dossiê antes de corrigir; reiterar padrão banido dispara `[HARD REJECT: BLACKLISTED_VECTOR_REITERATION]`.
