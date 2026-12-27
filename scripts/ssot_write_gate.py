"""Fast PreToolUse gate for `write_file` preventing serial context amnesia & *_v2 proliferation.

Fail-open on any parse/IO error. Runs under `python -S` with minimal stdlib imports
(json, os, re, sys) to stay well under 150ms on Windows.
"""

from __future__ import annotations

import json
import os
import re
import sys

CODE_EXTS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".go",
    ".rs",
    ".cs",
    ".lua",
    ".cpp",
    ".c",
    ".h",
    ".sql",
    ".ps1",
    ".sh",
}
ANTI_PATTERN_RE = re.compile(
    r"_(v[2-9]\d*|new|final\d*|copy|alt|backup|fixed|old|bkp)$",
    re.IGNORECASE,
)
EXEMPT_PATH_RE = re.compile(
    r"(^|/)(\.planning|\.agents|docs|migrations|alembic|fixtures|snapshots|scratch|api/v\d+)/",
    re.IGNORECASE,
)
TEST_FILE_RE = re.compile(
    r"(^|/)(test_[^/]+|[^/]+_test\.[^/]+|[^/]+\.(test|spec)\.[^/]+)$",
    re.IGNORECASE,
)


def _allow() -> int:
    print('{"decision": "allow"}')
    return 0


def _ask(reason: str) -> int:
    print(json.dumps({"decision": "ask", "reason": reason}, ensure_ascii=False))
    return 0


def _is_marathon_active(art_dir: str, conv_id: str, cwd: str) -> bool:
    if art_dir:
        state_file = os.path.join(art_dir, "scratch", ".skill_router_state.json")
        try:
            with open(state_file, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            skills = data.get(conv_id)
            if isinstance(skills, list) and "autonomous_marathon_loop" in skills:
                return True
        except Exception:
            pass
    if cwd and os.path.isfile(os.path.join(cwd, ".planning", "MARATHON_ACTIVE")):
        return True
    return False


def _record_dirty(art_dir: str, conv_id: str, rel_path: str, reason: str) -> None:
    if not art_dir:
        return
    dirty_file = os.path.join(art_dir, "scratch", ".ssot_dirty.json")
    try:
        os.makedirs(os.path.dirname(dirty_file), exist_ok=True)
        try:
            with open(dirty_file, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if not isinstance(data, dict):
                data = {}
        except Exception:
            data = {}
        entry = data.get(conv_id)
        if not isinstance(entry, dict):
            entry = {"unregistered": [], "violations": []}
        violations = entry.setdefault("violations", [])
        msg = f"{rel_path}: {reason}"
        if msg not in violations:
            violations.append(msg)
        data[conv_id] = entry
        tmp = f"{dirty_file}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
        os.replace(tmp, dirty_file)
    except Exception:
        pass


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        return _allow()

    if not isinstance(payload, dict):
        return _allow()

    tool_call = payload.get("toolCall") or {}
    if tool_call.get("name") != "write_file":
        return _allow()

    args = tool_call.get("args") or {}
    raw_path = str(args.get("Path") or args.get("path") or args.get("TargetFile") or "").strip()
    if not raw_path:
        return _allow()

    # Fast-allow existing files (in-place edits) and exempt paths/non-code files.
    if os.path.exists(raw_path):
        return _allow()

    norm = raw_path.replace("\\", "/")
    _, ext = os.path.splitext(norm)
    if ext.lower() not in CODE_EXTS:
        return _allow()

    cwd = str(payload.get("cwd") or "")
    if not cwd:
        wps = payload.get("workspacePaths") or []
        if isinstance(wps, list) and wps:
            cwd = str(wps[0])

    rel = norm
    if cwd:
        cwd_norm = cwd.replace("\\", "/").rstrip("/")
        if norm.lower().startswith(cwd_norm.lower() + "/"):
            rel = norm[len(cwd_norm) + 1 :]

    if EXEMPT_PATH_RE.search(rel):
        return _allow()

    base = os.path.basename(rel)
    stem, _ = os.path.splitext(base)

    hit_reason = ""
    # Signal A: explicit proliferation suffix (*_v2, *_new, *_final, etc.)
    if ANTI_PATTERN_RE.search(stem):
        hit_reason = (
            f"Anti-padrão de proliferação detectado ('{base}'). "
            "Edite o arquivo canônico in-place ou registre uma variante EXPERIMENTAL no harness único."
        )

    # Signal B: direct collision with .planning/ssot_registry.json (aliases / canonical_path / stem)
    if not hit_reason and cwd and not TEST_FILE_RE.search(rel):
        reg_path = os.path.join(cwd, ".planning", "ssot_registry.json")
        if os.path.isfile(reg_path):
            try:
                with open(reg_path, "r", encoding="utf-8") as fh:
                    reg = json.load(fh)
                low_rel = rel.lower()
                low_stem = stem.lower()
                for entry in reg.get("entries") or []:
                    if not isinstance(entry, dict):
                        continue
                    cp = str(entry.get("canonical_path") or "").replace("\\", "/")
                    cp_stem = os.path.splitext(os.path.basename(cp))[0].lower()
                    aliases = [str(a).replace("\\", "/").lower() for a in (entry.get("aliases") or [])]
                    eid = str(entry.get("id") or "").lower()
                    if low_rel in aliases or (cp_stem and low_stem == cp_stem) or (eid and low_stem == eid):
                        status = entry.get("status", "ACTIVE")
                        hit_reason = (
                            f"Colisão SSOT com '{entry.get('id')}' [{status}] em `{cp}`. "
                            "Reutilize ou evolua o dono canônico in-place em vez de recriar do zero."
                        )
                        break
            except Exception:
                pass

    if not hit_reason:
        return _allow()

    art_dir = str(payload.get("artifactDirectoryPath") or "")
    conv_id = str(payload.get("conversationId") or "default")
    if _is_marathon_active(art_dir, conv_id, cwd):
        # Never deadlock an overnight marathon waiting for human confirmation.
        _record_dirty(art_dir, conv_id, rel, hit_reason)
        return _allow()

    return _ask(hit_reason)


if __name__ == "__main__":
    raise SystemExit(main())
