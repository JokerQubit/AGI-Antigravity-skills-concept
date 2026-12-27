"""Lightweight PreInvocation guard for context rotation and anti-tunnel-vision.

Fires only on `invocationNum == 0` (start of a user turn) and debounces per
`conversationId` + threshold bucket so each reminder is injected at most once.
Always exits 0 and emits valid strict `PreInvocationHookResult` JSON.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

THRESHOLDS = (
    (
        280,
        "[Aviso de Rotação] Contexto longo (>=280 passos). Ao concluir a etapa atual, "
        "atualize `.planning/STATUS.md` e `.planning/HANDOFF.md` e sugira novo chat.",
    ),
    (
        200,
        "[Aviso de Rotação] Sessão longa (>=200 passos). Na próxima troca de fase, "
        "considere preparar `.planning/HANDOFF.md` para rotacionar o chat.",
    ),
    (
        120,
        "[Aviso de Rotação] Sessão estendida (>=120 passos). Ao fechar a etapa atual, "
        "considere `/compact` ou handoff via `.planning/HANDOFF.md`.",
    ),
)


def _state_path(artifact_dir: str) -> Path | None:
    if not artifact_dir:
        return None
    return Path(artifact_dir) / "scratch" / ".context_guard_state.json"


def _load_state(path: Path | None) -> dict[str, int]:
    if not path or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {str(k): int(v) for k, v in data.items()}
    except Exception:
        pass
    return {}


def _save_state(path: Path | None, state: dict[str, int]) -> None:
    if not path:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state), encoding="utf-8")
    except Exception:
        pass


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    # Check at turn start and every 20 invocations inside long tool loops.
    inv_num = int(payload.get("invocationNum") or 0)
    if inv_num != 0 and inv_num % 20 != 0:
        print("{}")
        return 0

    try:
        num_steps = int(payload.get("initialNumSteps") or 0)
    except Exception:
        print("{}")
        return 0

    matched_bucket = 0
    matched_msg = ""
    for bucket, msg in THRESHOLDS:
        if num_steps >= bucket:
            matched_bucket = bucket
            matched_msg = msg
            break

    if matched_bucket == 0:
        print("{}")
        return 0

    conv_id = str(payload.get("conversationId") or "default")
    state_file = _state_path(str(payload.get("artifactDirectoryPath") or ""))
    state = _load_state(state_file)
    if state.get(conv_id, 0) >= matched_bucket:
        print("{}")
        return 0

    state[conv_id] = matched_bucket
    _save_state(state_file, state)

    print(
        json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": matched_msg,
                        }
                    }
                ],
                "terminationBehavior": "",
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
