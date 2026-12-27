"""PreToolUse safety gate for git bypasses, force pushes, destructive commands, and prompt bleed."""

from __future__ import annotations

import json
import os
import re
import sys

PROMPT_BLEED_RE = re.compile(r"\b(Gauntlet|Zero-Stub|HARD REJECT|HARD HALT)\b", re.IGNORECASE)
DESTRUCTIVE_RE = re.compile(
    r"(\bgit\s+(?:-C\s+\S+\s+)?reset\s+--hard\b"
    r"|\bgit\s+(?:-C\s+\S+\s+)?clean\s+-[a-zA-Z]*f[a-zA-Z]*d\b"
    r"|\bgit\s+(?:-C\s+\S+\s+)?branch\s+-D\b"
    r"|\bRemove-Item\b[^;\n]*-Recurse[^;\n]*-Force\b"
    r"|\brm\s+-[a-zA-Z]*r[a-zA-Z]*f\b)",
    re.IGNORECASE,
)
SHELL_PROLIFERATION_RE = re.compile(
    r"(?:Set-Content|Out-File|New-Item|Copy-Item|\bcp\b|\btee\b|>{1,2}|open\([^)]*['\"][wa])"
    r"[^\n;]*?([\w./\\-]+_(?:v[2-9]\d*|new|final\d*|copy|alt|backup|fixed|old|bkp)\.(?:py|ts|tsx|js|jsx|go|rs|cs))\b",
    re.IGNORECASE,
)


def _is_marathon_active(payload: dict) -> bool:
    art_dir = str(payload.get("artifactDirectoryPath") or "")
    conv_id = str(payload.get("conversationId") or "default")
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
    cwd = str(payload.get("cwd") or "")
    return bool(cwd and os.path.isfile(os.path.join(cwd, ".planning", "MARATHON_ACTIVE")))


def _ask(reason: str) -> int:
    print(json.dumps({"decision": "ask", "reason": reason}))
    return 0


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print(json.dumps({"decision": "allow"}))
        return 0

    tool_call = payload.get("toolCall") or {}
    if tool_call.get("name") != "run_command":
        print(json.dumps({"decision": "allow"}))
        return 0

    args = tool_call.get("args") or {}
    cmd = str(args.get("CommandLine") or "")

    # Prompt before git commit --no-verify or short flag -n
    if re.search(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b", cmd):
        if re.search(r"(--no-verify\b|\s-n\b)", cmd):
            return _ask("git commit --no-verify / -n bypasses repository hooks. Confirm before proceeding.")
        msg_match = re.search(r"-m\s+(['\"])(.*?)\1", cmd, re.DOTALL)
        if msg_match and PROMPT_BLEED_RE.search(msg_match.group(2)):
            return _ask("Commit message appears to contain internal governance terms (Zero Prompt Bleed). Confirm or clean message.")

    # Prompt before git push --force / -f / combined short flags like -fu (allow --force-with-lease)
    if re.search(r"\bgit\s+(?:-C\s+\S+\s+)?push\b", cmd) and not re.search(r"--force-with-lease\b", cmd):
        if re.search(r"(\s--force\b|\s-[a-zA-Z]*f[a-zA-Z]*\b)", cmd):
            return _ask("git push --force can overwrite remote history. Confirm or use --force-with-lease.")

    # Prompt before destructive git/shell cleanup commands
    if DESTRUCTIVE_RE.search(cmd):
        return _ask("Destructive git/filesystem command detected. Confirm before proceeding.")

    # Guard against bypassing write_file SSOT gate via shell file creation/copy
    prolif = SHELL_PROLIFERATION_RE.search(cmd)
    if prolif and not _is_marathon_active(payload):
        target_name = os.path.basename(prolif.group(1))
        return _ask(
            f"Shell command creates proliferation file '{target_name}'. "
            "Edit canonical file in-place or use harness flags instead."
        )

    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
