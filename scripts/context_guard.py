"""PreInvocation guard for dual-metric context monitoring and automatic chat rotation.

Monitors both step count (`initialNumSteps`) and compact transcript size (`transcript.jsonl`)
with zero HTTP calls, atomic state persistence, subagent filtering, marathon awareness,
and one-time continuation bootstrap for newly rotated chats.

Always exits 0 and emits valid strict `PreInvocationHookResult` JSON.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

# Thresholds ordered from highest to lowest severity.
# Tuple: (bucket_id, min_steps, min_kb, suppress_in_marathon)
THRESHOLDS = (
    (360, 360, 2000.0, False),
    (280, 280, 1400.0, False),
    (200, 200, 900.0, True),
    (120, 120, 500.0, True),
)

ROTATION_TTL_SECONDS = 30 * 24 * 3600
MAX_ROTATION_ENTRIES = 100


def _plugin_root() -> Path:
    env_root = os.environ.get("PLUGIN_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    return Path(__file__).resolve().parent.parent


def _state_path(artifact_dir: str) -> Path | None:
    if not artifact_dir:
        return None
    return Path(artifact_dir) / "scratch" / ".context_guard_state.json"


def _rotations_path(artifact_dir: str) -> Path | None:
    if artifact_dir:
        return Path(artifact_dir).parent / ".agi_chat_rotations.json"
    env_dir = os.environ.get("ANTIGRAVITY_APP_DATA_DIR", "").strip()
    if env_dir:
        return Path(env_dir) / "brain" / ".agi_chat_rotations.json"
    return None


def _load_json(path: Path | None) -> dict[str, object]:
    if not path or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _atomic_save_json(path: Path | None, data: dict[str, object]) -> None:
    if not path:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    except Exception:
        pass


def _prune_rotations(rotations: dict[str, object]) -> dict[str, dict[str, object]]:
    cutoff = time.time() - ROTATION_TTL_SECONDS
    cleaned: dict[str, dict[str, object]] = {"by_source": {}, "by_target": {}}
    for bucket in ("by_source", "by_target"):
        raw_map = rotations.get(bucket)
        if not isinstance(raw_map, dict):
            continue
        items: list[tuple[float, str, dict[str, object]]] = []
        for key, val in raw_map.items():
            if not isinstance(val, dict):
                continue
            try:
                created = float(val.get("created_epoch") or 0.0)
            except Exception:
                created = 0.0
            if created and created < cutoff:
                continue
            items.append((created, str(key), val))
        items.sort(key=lambda item: item[0], reverse=True)
        for _, key, val in items[:MAX_ROTATION_ENTRIES]:
            cleaned[bucket][key] = val
    return cleaned


def _get_state_entry(state: dict[str, object], conv_id: str) -> dict[str, object]:
    raw = state.get(conv_id)
    if isinstance(raw, dict):
        try:
            bucket = int(raw.get("bucket") or 0)
        except Exception:
            bucket = 0
        return {"bucket": bucket, "model": str(raw.get("model") or "")}
    if isinstance(raw, (int, float)):
        return {"bucket": int(raw), "model": ""}
    return {"bucket": 0, "model": ""}


def _is_subagent(conv_id: str) -> bool:
    env_root = os.environ.get("ANTIGRAVITY_ROOT_CONVERSATION_ID", "").strip()
    env_conv = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    if env_root:
        if conv_id and conv_id != "default" and conv_id != env_root:
            return True
        if env_conv and env_conv != env_root:
            return True
    return False


def _is_marathon_active(artifact_dir: str, conv_id: str, cwd: str) -> bool:
    if artifact_dir:
        router_state = _load_json(Path(artifact_dir) / "scratch" / ".skill_router_state.json")
        skills = router_state.get(conv_id)
        if isinstance(skills, list) and "autonomous_marathon_loop" in skills:
            return True
    if cwd and (Path(cwd) / ".planning" / "MARATHON_ACTIVE").is_file():
        return True
    return False


def _transcript_kb(payload: dict[str, object], artifact_dir: str) -> float:
    raw_path = str(payload.get("transcriptPath") or "").strip()
    candidate: Path | None = Path(raw_path) if raw_path else None
    if (not candidate or not candidate.is_file()) and artifact_dir:
        fallback = Path(artifact_dir) / ".system_generated" / "logs" / "transcript.jsonl"
        if fallback.is_file():
            candidate = fallback
    if not candidate or not candidate.is_file():
        return 0.0

    try:
        if candidate.name.lower() == "transcript_full.jsonl":
            sibling = candidate.with_name("transcript.jsonl")
            if sibling.is_file():
                return sibling.stat().st_size / 1024.0
            return (candidate.stat().st_size / 2.0) / 1024.0
        return candidate.stat().st_size / 1024.0
    except Exception:
        return 0.0


def _emit_message(msg: str) -> int:
    print(
        json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": msg,
                        }
                    }
                ],
                "terminationBehavior": "",
            },
            ensure_ascii=False,
        )
    )
    return 0


def _build_message(
    bucket: int,
    num_steps: int,
    size_kb: float,
    marathon: bool,
    cwd: str,
) -> str:
    rotate_script = str(_plugin_root() / "scripts" / "rotate_chat.py")
    cwd_arg = cwd or "."
    flags = "--auto-start --marathon" if marathon else "--idle"
    cmd = f'python -S "{rotate_script}" --cwd "{cwd_arg}" {flags}'
    metrics = f"{num_steps} passos, {size_kb:.0f} KB"

    if bucket >= 360:
        return (
            f"[Rotação Automática de Chat — Crítico] Contexto muito longo ({metrics}). "
            "Encerre o passo atômico atual e feche workers/subagentes ativos, atualize "
            "`.planning/STATUS.md` e `.planning/HANDOFF.md` e execute como ÚLTIMA chamada "
            f"de ferramenta deste turno: `{cmd}` "
            "(use `--auto-start` se houver passo pendente em andamento). "
            "Depois responda apenas com o link do novo chat e pare neste chat."
        )
    if bucket >= 280:
        return (
            f"[Rotação Automática de Chat — Ação Obrigatória] Conversa longa ({metrics}). "
            "1) Conclua o passo atômico e encerre workers/subagentes; "
            "2) Atualize `.planning/STATUS.md` e `.planning/HANDOFF.md` (15–30 linhas); "
            f"3) Execute como ÚLTIMA chamada de ferramenta do turno: `{cmd}` "
            "(troque `--idle` por `--auto-start` se houver tarefa ativa para seguir sem esperar o usuário). "
            "Informe o link retornado `[título](conversation://id)` e encerre este chat "
            "(se a API local falhar, entregue o handoff manual normalmente)."
        )
    if bucket >= 200:
        return (
            f"[Aviso de Rotação] Sessão longa ({metrics}). Na próxima troca de fase, "
            "prepare `.planning/HANDOFF.md` para rotacionar o chat."
        )
    return (
        f"[Aviso de Rotação] Sessão estendida ({metrics}). Ao fechar a etapa atual, "
        "considere `/compact` ou handoff via `.planning/HANDOFF.md`."
    )


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    if not isinstance(payload, dict):
        print("{}")
        return 0

    conv_id = str(payload.get("conversationId") or "default").strip() or "default"
    if _is_subagent(conv_id):
        print("{}")
        return 0

    try:
        inv_num = int(payload.get("invocationNum") or 0)
    except Exception:
        inv_num = 0
    try:
        num_steps = int(payload.get("initialNumSteps") or 0)
    except Exception:
        num_steps = 0

    artifact_dir = str(payload.get("artifactDirectoryPath") or "").strip()
    cwd = str(payload.get("cwd") or "").strip()
    if not cwd:
        wps = payload.get("workspacePaths") or []
        if isinstance(wps, list) and wps:
            cwd = str(wps[0]).strip()

    state_file = _state_path(artifact_dir)
    rot_file = _rotations_path(artifact_dir)
    state = _load_json(state_file)
    entry = _get_state_entry(state, conv_id)
    state_changed = False

    # Capture session model name once/on updates at turn start for rotate_chat.py inheritance.
    if inv_num == 0:
        model_name = str(payload.get("modelName") or "").strip()
        if model_name and model_name.lower() != "auto" and entry.get("model") != model_name:
            entry["model"] = model_name
            state_changed = True

    rotations = _load_json(rot_file)
    by_source = rotations.get("by_source") if isinstance(rotations.get("by_source"), dict) else {}
    by_target = rotations.get("by_target") if isinstance(rotations.get("by_target"), dict) else {}

    # One-time continuation bootstrap for newly rotated chats.
    if inv_num == 0 and num_steps <= 2 and conv_id in by_target:
        target_rec = by_target.get(conv_id)
        if isinstance(target_rec, dict) and not target_rec.get("consumed"):
            target_rec["consumed"] = True
            rotations["by_source"] = by_source
            rotations["by_target"] = by_target
            _atomic_save_json(rot_file, _prune_rotations(rotations))

            if state_changed:
                state[conv_id] = entry
                _atomic_save_json(state_file, state)

            if str(target_rec.get("mode") or "idle") == "idle":
                src_id = str(target_rec.get("source_conversation_id") or "")
                handoff = str(target_rec.get("handoff_path") or "").strip()
                summary = str(target_rec.get("summary") or "").strip()
                parts = [
                    f"[Continuação Automática] Este chat continuou [Chat anterior](conversation://{src_id})."
                ]
                if handoff:
                    parts.append(f"Leia `{handoff}` e `.planning/STATUS.md` antes de responder.")
                else:
                    parts.append("Verifique `.planning/HANDOFF.md` e `.planning/STATUS.md` (se existirem) antes de responder.")
                if summary:
                    parts.append(f"Resumo registrado: {summary}")
                return _emit_message(" ".join(parts))

            print("{}")
            return 0

    # Check thresholds at turn start and every 20 invocations inside long loops.
    if inv_num != 0 and inv_num % 20 != 0:
        if state_changed:
            state[conv_id] = entry
            _atomic_save_json(state_file, state)
        print("{}")
        return 0

    # Skip further rotation alerts if this conversation has already been rotated.
    if conv_id in by_source:
        if state_changed:
            state[conv_id] = entry
            _atomic_save_json(state_file, state)
        print("{}")
        return 0

    size_kb = _transcript_kb(payload, artifact_dir)
    marathon = _is_marathon_active(artifact_dir, conv_id, cwd)

    matched_bucket = 0
    for bucket_id, min_steps, min_kb, suppress_in_marathon in THRESHOLDS:
        if marathon and suppress_in_marathon:
            continue
        if num_steps >= min_steps or size_kb >= min_kb:
            matched_bucket = bucket_id
            break

    prev_bucket = int(entry.get("bucket") or 0)
    if matched_bucket == 0 or prev_bucket >= matched_bucket:
        if state_changed:
            state[conv_id] = entry
            _atomic_save_json(state_file, state)
        print("{}")
        return 0

    entry["bucket"] = matched_bucket
    state[conv_id] = entry
    _atomic_save_json(state_file, state)

    msg = _build_message(matched_bucket, num_steps, size_kb, marathon, cwd)
    return _emit_message(msg)


if __name__ == "__main__":
    raise SystemExit(main())
