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
        "Contexto muito longo (>=280 passos). Antes de novas mutacoes grandes, "
        "atualize .planning/STATUS.md, gere .planning/HANDOFF.md usando "
        ".planning/templates/handoff_template.md e recomende abrir um novo chat "
        "com o prompt de retomada.",
    ),
    (
        200,
        "Sessao longa (>=200 passos). Se houver troca de fase ou repeticao de "
        "erro, considere rodar uma revisao fria via agents/devils-advocate.md ou "
        "preparar .planning/HANDOFF.md para rotacionar o chat.",
    ),
    (
        120,
        "Sessao estendida (>=120 passos). Fique atento a sinais de tunnel vision "
        "(mesmo erro >=2x ou escopo crescendo). Use /compact ou planeje handoff "
        "via .planning/HANDOFF.md ao fechar a etapa atual.",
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

    # Check only once per user turn to keep latency near zero during tool loops.
    if payload.get("invocationNum", 0) != 0:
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
