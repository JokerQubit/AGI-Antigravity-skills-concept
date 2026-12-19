"""Lightweight PreToolUse safety gate for git push --force and --no-verify."""

import json
import re
import sys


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

    # Prompt before git commit --no-verify
    if re.search(r"\bgit\s+commit\b.*--no-verify\b", cmd):
        print(json.dumps({
            "decision": "ask",
            "reason": "git commit --no-verify bypasses repository hooks. Confirm before proceeding."
        }))
        return 0

    # Prompt before git push --force / -f (allow --force-with-lease)
    if re.search(r"\bgit\s+push\b", cmd) and not re.search(r"--force-with-lease\b", cmd):
        if re.search(r"(\s--force\b|\s-f\b)", cmd):
            print(json.dumps({
                "decision": "ask",
                "reason": "git push --force can overwrite remote history. Confirm or use --force-with-lease."
            }))
            return 0

    print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
