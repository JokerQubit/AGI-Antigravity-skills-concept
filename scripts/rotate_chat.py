"""Deterministic CLI to rotate an extended Antigravity conversation into a fresh chat.

Uses Antigravity's local Connect HTTP+JSON ConversationService API:
- GetConversation (read source metadata, check parentConversationId)
- CreateConversation (create continuation chat, idle by default or auto-start)
- UpdateConversation (preserve conversationGroupId, best-effort)

Stdlib-only and `python -S` compatible. Never logs or prints ANTIGRAVITY_CSRF_TOKEN.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CONT_RE = re.compile(r"\s*\(cont\.\s*(\d+)\)\s*$", re.IGNORECASE)
PROMPT_SECTION_RE = re.compile(
    r"^##\s+Prompt\s+(?:para\s+colar\s+no\s+chat\s+novo|de\s+retomada)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
DEFAULT_MODEL = "gemini-helium-medium"
FALLBACK_MODEL = "pro"
ROTATION_TTL_SECONDS = 30 * 24 * 3600
MAX_ROTATION_ENTRIES = 100


def _app_data_dir() -> Path:
    env_dir = os.environ.get("ANTIGRAVITY_APP_DATA_DIR", "").strip()
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".gemini" / "antigravity"


def _default_state_file() -> Path:
    env_dir = os.environ.get("ANTIGRAVITY_APP_DATA_DIR", "").strip()
    if env_dir:
        return Path(env_dir) / "brain" / ".agi_chat_rotations.json"
    plugin_data = os.environ.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        return Path(plugin_data) / ".agi_chat_rotations.json"
    return Path.home() / ".gemini" / "antigravity" / "brain" / ".agi_chat_rotations.json"


def _load_json(path: Path) -> dict[str, object]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _prune_rotations(state: dict[str, object]) -> dict[str, dict[str, object]]:
    now = time.time()
    cutoff = now - ROTATION_TTL_SECONDS
    cleaned: dict[str, dict[str, object]] = {"by_source": {}, "by_target": {}}
    for bucket in ("by_source", "by_target"):
        raw_map = state.get(bucket)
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


def _atomic_save_json(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _load_rotations(path: Path) -> dict[str, dict[str, object]]:
    raw = _load_json(path)
    by_source = raw.get("by_source")
    by_target = raw.get("by_target")
    return {
        "by_source": dict(by_source) if isinstance(by_source, dict) else {},
        "by_target": dict(by_target) if isinstance(by_target, dict) else {},
    }


def _save_rotations(path: Path, state: dict[str, object]) -> None:
    pruned = _prune_rotations(state)
    _atomic_save_json(path, pruned)


def _rpc_call(ls_address: str, csrf_token: str, method: str, body: dict[str, object], timeout: int = 10) -> tuple[int, dict[str, object], str]:
    url = f"http://{ls_address}/product.v1.ConversationService/{method}"
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf_token,
        },
        method="POST",
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            parsed = json.loads(text) if text.strip() else {}
            return int(resp.status), (parsed if isinstance(parsed, dict) else {}), ""
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        return int(exc.code), {}, err_body[:400]
    except Exception as exc:
        return 0, {}, str(exc)[:300]


def _compute_next_title(base_title: str) -> tuple[str, int]:
    title = re.sub(r"\s+", " ", base_title).strip()
    if not title:
        title = "Continuation Chat"
    match = CONT_RE.search(title)
    if match:
        prev_gen = max(1, int(match.group(1)))
        next_gen = prev_gen + 1
        stem = title[: match.start()].strip() or "Continuation Chat"
        return f"{stem} (cont. {next_gen})", next_gen
    return f"{title} (cont. 2)", 2


def _extract_handoff_prompt(handoff_path: Path) -> str:
    if not handoff_path.is_file():
        return ""
    try:
        text = handoff_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""
    match = PROMPT_SECTION_RE.search(text)
    if not match:
        return ""
    tail = text[match.end() :]
    lines: list[str] = []
    for raw_line in tail.splitlines():
        if raw_line.startswith("## "):
            break
        stripped = raw_line.strip()
        if not stripped:
            if lines:
                break
            continue
        if stripped.startswith(">"):
            stripped = stripped.lstrip(">").strip()
        lines.append(stripped)
    return " ".join(lines).strip()


def _detect_planning_files(cwd: Path, handoff_override: str) -> tuple[str, list[str]]:
    planning = cwd / ".planning"
    handoff_path = Path(handoff_override) if handoff_override else (planning / "HANDOFF.md")
    handoff_str = str(handoff_path) if handoff_path.is_file() else ""
    found: list[str] = []
    if handoff_str:
        found.append(str(handoff_path))
    for name in ("STATUS.md", "DECISIONS.md", "ssot_registry.json", "OWNER_CHARTER.md"):
        candidate = planning / name
        if candidate.is_file():
            found.append(str(candidate))
    return handoff_str, found


def _read_saved_model(source_id: str) -> str:
    if not source_id:
        return ""
    state_path = _app_data_dir() / "brain" / source_id / "scratch" / ".context_guard_state.json"
    data = _load_json(state_path)
    entry = data.get(source_id)
    if isinstance(entry, dict):
        model = str(entry.get("model") or "").strip()
        if model and model.lower() != "auto":
            return model
    return ""


def _build_continuation_prompt(
    source_id: str,
    handoff_path: str,
    planning_files: list[str],
    summary: str,
    explicit_prompt: str,
    marathon: bool,
) -> str:
    if explicit_prompt.strip():
        return explicit_prompt.strip()

    if handoff_path:
        extracted = _extract_handoff_prompt(Path(handoff_path))
        if extracted:
            parts = [f"Continuação automática de [Chat anterior](conversation://{source_id}).", extracted]
            if summary.strip():
                parts.append(f"Contexto extra: {summary.strip()}")
            if marathon:
                parts.append("Modo maratona ativo: retome o próximo ciclo sem aguardar confirmação.")
            return " ".join(parts)

    parts = [f"Continuação automática de [Chat anterior](conversation://{source_id})."]
    if planning_files:
        file_list = ", ".join(f"`{p}`" for p in planning_files[:5])
        parts.append(f"Leia primeiro: {file_list}.")
    if summary.strip():
        parts.append(f"Resumo do ponto atual: {summary.strip()}")
    if marathon:
        parts.append("Modo maratona ativo: prossiga imediatamente a partir do próximo passo pendente.")
    else:
        parts.append("Continue a partir do próximo passo pendente sem recriar módulos já ativos.")
    return " ".join(parts)


def _manual_fallback(reason: str, manual_prompt: str, detail: str = "") -> dict[str, object]:
    out: dict[str, object] = {
        "ok": False,
        "fallback": "manual_handoff",
        "reason": reason,
        "manual_prompt": manual_prompt,
    }
    if detail:
        out["detail"] = detail
    return out


def _emit(data: dict[str, object], exit_code: int) -> int:
    print(json.dumps(data, ensure_ascii=False))
    return exit_code


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Rotate an extended Antigravity conversation into a fresh chat."
    )
    parser.add_argument("--cwd", default=os.getcwd(), help="Target workspace directory.")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--mode", choices=("idle", "auto-start"), default="idle")
    mode_group.add_argument("--auto-start", action="store_true", help="Send initial continuation prompt.")
    mode_group.add_argument("--idle", action="store_true", help="Create an empty idle chat (default).")
    parser.add_argument("--marathon", action="store_true", help="Enable auto-start with marathon tag/directive.")
    parser.add_argument("--title", default="", help="Override base title for the new chat.")
    parser.add_argument("--model", default="", help="Override model ID/alias for the new chat.")
    parser.add_argument("--handoff", default="", help="Override path to HANDOFF.md.")
    parser.add_argument("--summary", default="", help="Short inline summary for continuation context.")
    parser.add_argument("--prompt", default="", help="Explicit initial prompt for auto-start mode.")
    parser.add_argument("--tag", action="append", default=[], help="Extra tag (repeatable).")
    parser.add_argument("--conversation-id", default="", help="Override ANTIGRAVITY_CONVERSATION_ID.")
    parser.add_argument("--ls-address", default="", help="Override ANTIGRAVITY_LS_ADDRESS.")
    parser.add_argument("--state-file", default="", help="Override shared rotation ledger JSON path.")
    parser.add_argument("--cooldown-seconds", type=int, default=120, help="Anti-chain cooldown in seconds.")
    parser.add_argument("--force", action="store_true", help="Bypass idempotency and cooldown guards.")
    parser.add_argument("--allow-child", action="store_true", help="Allow rotating child/subagent chats.")
    parser.add_argument("--dry-run", action="store_true", help="Preview payload without creating a chat.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    mode = "auto-start" if (args.marathon or args.auto_start or args.mode == "auto-start") else "idle"
    cwd_path = Path(args.cwd).resolve()
    state_path = Path(args.state_file) if args.state_file else _default_state_file()

    env_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    env_root_id = os.environ.get("ANTIGRAVITY_ROOT_CONVERSATION_ID", "").strip()
    source_id = args.conversation_id.strip() or env_conv_id
    ls_address = args.ls_address.strip() or os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf_token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    env_project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()

    handoff_path, planning_files = _detect_planning_files(cwd_path, args.handoff)
    manual_prompt = _build_continuation_prompt(
        source_id=source_id or "previous",
        handoff_path=handoff_path,
        planning_files=planning_files,
        summary=args.summary,
        explicit_prompt=args.prompt,
        marathon=args.marathon,
    )

    # Guard 1: Env availability
    env_ready = bool(ls_address and csrf_token and source_id)
    if not env_ready and not args.dry_run:
        missing = []
        if not ls_address:
            missing.append("ANTIGRAVITY_LS_ADDRESS")
        if not csrf_token:
            missing.append("ANTIGRAVITY_CSRF_TOKEN")
        if not source_id:
            missing.append("ANTIGRAVITY_CONVERSATION_ID")
        return _emit(
            _manual_fallback(
                reason=f"missing_env: {', '.join(missing)}",
                manual_prompt=manual_prompt,
            ),
            1,
        )

    # Guard 2a: Child/subagent env check (when conversation_id was not explicitly overridden)
    if not args.allow_child and not args.conversation_id.strip():
        if env_root_id and source_id and source_id != env_root_id:
            return _emit(
                {
                    "ok": False,
                    "reason": "child_conversation_blocked",
                    "source_conversation_id": source_id,
                    "root_conversation_id": env_root_id,
                },
                2,
            )

    rotations = _load_rotations(state_path)

    # Guard 3: Idempotency check (1 rotation per source_id unless --force)
    if not args.force and source_id and source_id in rotations["by_source"]:
        existing = rotations["by_source"][source_id]
        new_id = str(existing.get("new_conversation_id") or "")
        ex_title = str(existing.get("title") or "Continuation Chat")
        if new_id:
            return _emit(
                {
                    "ok": True,
                    "already_rotated": True,
                    "source_conversation_id": source_id,
                    "new_conversation_id": new_id,
                    "title": ex_title,
                    "mode": str(existing.get("mode") or mode),
                    "handoff_path": str(existing.get("handoff_path") or handoff_path),
                    "markdown_link": f"[{ex_title}](conversation://{new_id})",
                },
                0,
            )

    # Guard 4: Anti-chain cooldown check
    if not args.force and source_id and source_id in rotations["by_target"]:
        prev_target = rotations["by_target"][source_id]
        try:
            created_epoch = float(prev_target.get("created_epoch") or 0.0)
        except Exception:
            created_epoch = 0.0
        elapsed = time.time() - created_epoch
        if created_epoch > 0 and elapsed < max(0, args.cooldown_seconds):
            return _emit(
                {
                    "ok": False,
                    "reason": "cooldown_active",
                    "source_conversation_id": source_id,
                    "elapsed_seconds": round(elapsed, 1),
                    "cooldown_seconds": args.cooldown_seconds,
                },
                3,
            )

    # Fetch source conversation metadata when API is reachable
    source_conv: dict[str, object] = {}
    if env_ready:
        status, data, err = _rpc_call(
            ls_address,
            csrf_token,
            "GetConversation",
            {"conversationId": source_id},
        )
        if status == 200:
            source_conv = data
        elif not args.dry_run:
            return _emit(
                _manual_fallback(
                    reason="get_conversation_failed",
                    manual_prompt=manual_prompt,
                    detail=f"HTTP {status}: {err}" if status else err,
                ),
                1,
            )

    metadata = source_conv.get("metadata") if isinstance(source_conv.get("metadata"), dict) else {}
    annotations = source_conv.get("annotations") if isinstance(source_conv.get("annotations"), dict) else {}
    conv_state = source_conv.get("state") if isinstance(source_conv.get("state"), dict) else {}

    # Guard 2b: Child/subagent metadata check
    parent_id = str(metadata.get("parentConversationId") or "").strip()
    if parent_id and not args.allow_child:
        return _emit(
            {
                "ok": False,
                "reason": "child_conversation_blocked",
                "source_conversation_id": source_id,
                "parent_conversation_id": parent_id,
            },
            2,
        )

    raw_base_title = (
        args.title.strip()
        or str(annotations.get("title") or "").strip()
        or str(conv_state.get("summary") or "").strip()[:60]
        or cwd_path.name
        or "Continuation Chat"
    )
    next_title, generation = _compute_next_title(raw_base_title)

    project_id = str(metadata.get("projectId") or env_project_id).strip()
    environment_id = str(metadata.get("environmentId") or "").strip()
    group_id = str(annotations.get("conversationGroupId") or "").strip()

    chosen_model = args.model.strip() or _read_saved_model(source_id) or DEFAULT_MODEL

    tags: list[str] = ["auto-rotated"]
    if args.marathon:
        tags.append("marathon")
    for raw_tag in args.tag:
        clean_tag = raw_tag.strip()
        if clean_tag and clean_tag not in tags:
            tags.append(clean_tag)

    create_payload: dict[str, object] = {
        "title": next_title,
        "model": chosen_model,
        "tags": tags,
    }
    if project_id:
        create_payload["projectId"] = project_id
        if environment_id:
            create_payload["environmentId"] = environment_id
    if mode == "auto-start":
        create_payload["prompt"] = [{"text": manual_prompt}]

    if args.dry_run:
        return _emit(
            {
                "ok": True,
                "dry_run": True,
                "env_ready": env_ready,
                "source_conversation_id": source_id,
                "title": next_title,
                "generation": generation,
                "mode": mode,
                "model": chosen_model,
                "project_id": project_id,
                "conversation_group_id": group_id,
                "handoff_path": handoff_path,
                "state_file": str(state_path),
                "payload": create_payload,
            },
            0,
        )

    # CreateConversation with graceful model fallback on HTTP 400
    attempts: list[str] = [chosen_model]
    if chosen_model != FALLBACK_MODEL:
        attempts.append(FALLBACK_MODEL)
    attempts.append("")  # empty string means omit "model"

    created_data: dict[str, object] = {}
    last_status = 0
    last_err = ""
    model_used = ""

    for attempt_model in attempts:
        req_body = dict(create_payload)
        if attempt_model:
            req_body["model"] = attempt_model
        else:
            req_body.pop("model", None)

        status, resp_data, err = _rpc_call(ls_address, csrf_token, "CreateConversation", req_body)
        last_status, last_err = status, err
        if status == 200:
            created_data = resp_data
            model_used = attempt_model or "server-default"
            break
        if status != 400:
            break

    if not created_data:
        return _emit(
            _manual_fallback(
                reason="create_conversation_failed",
                manual_prompt=manual_prompt,
                detail=f"HTTP {last_status}: {last_err}" if last_status else last_err,
            ),
            1,
        )

    conv_obj = created_data.get("conversation") if isinstance(created_data.get("conversation"), dict) else created_data
    new_id = str(conv_obj.get("id") or "").strip()
    if not new_id:
        return _emit(
            _manual_fallback(
                reason="missing_new_conversation_id",
                manual_prompt=manual_prompt,
                detail="CreateConversation returned 200 without conversation.id",
            ),
            1,
        )

    # Best-effort: preserve conversationGroupId
    if group_id:
        _rpc_call(
            ls_address,
            csrf_token,
            "UpdateConversation",
            {
                "conversationId": new_id,
                "annotations": {"conversationGroupId": group_id},
            },
        )

    # Persist rotation ledger atomically with TTL/cap pruning
    now_epoch = time.time()
    created_iso = dt.datetime.now(dt.timezone.utc).isoformat()
    record: dict[str, object] = {
        "source_conversation_id": source_id,
        "new_conversation_id": new_id,
        "title": next_title,
        "generation": generation,
        "mode": mode,
        "model_used": model_used,
        "project_id": project_id,
        "cwd": str(cwd_path),
        "handoff_path": handoff_path,
        "summary": args.summary.strip(),
        "marathon": bool(args.marathon),
        "created_at": created_iso,
        "created_epoch": now_epoch,
        "consumed": False,
    }
    rotations["by_source"][source_id] = dict(record)
    rotations["by_target"][new_id] = dict(record)
    try:
        _save_rotations(state_path, rotations)
    except Exception:
        pass

    return _emit(
        {
            "ok": True,
            "source_conversation_id": source_id,
            "new_conversation_id": new_id,
            "title": next_title,
            "generation": generation,
            "mode": mode,
            "model_used": model_used,
            "project_id": project_id,
            "handoff_path": handoff_path,
            "markdown_link": f"[{next_title}](conversation://{new_id})",
        },
        0,
    )


if __name__ == "__main__":
    raise SystemExit(main())
