"""Lightweight PostToolUse friction collector for autonomous RSI (Layer 0 sensor).

Logs only failed tool calls (non-empty `error`) into the plugin's
`.planning/post_mortem/friction_log.jsonl`. When the same normalized error
signature recurs >= 2 times, writes a review candidate to
`.planning/rsi/candidates/rsi_<sig>.md` without modifying rules or skills.
Always prints `{}` and exits 0 so it never disrupts tool execution.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def _plugin_root() -> Path:
    env_root = os.environ.get("PLUGIN_ROOT")
    if env_root:
        return Path(env_root)
    return Path(__file__).resolve().parent.parent


def _normalize_signature(tool_name: str, command: str, error: str) -> str:
    text = f"{tool_name}|{error.strip()[:240]}"
    # Strip volatile values so recurring errors of the same kind group together
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[^\s]*", "<TS>", text)
    text = re.sub(r"\b[0-9a-f]{7,40}\b", "<HEX>", text, flags=re.IGNORECASE)
    text = re.sub(r"\b\d+\b", "<N>", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()[:10]


def _write_candidate(
    candidates_dir: Path,
    sig: str,
    count: int,
    tool_name: str,
    sample_error: str,
    sample_cwd: str,
    sample_cmd: str,
) -> None:
    candidates_dir.mkdir(parents=True, exist_ok=True)
    cand_path = candidates_dir / f"rsi_{sig}.md"
    if cand_path.exists():
        return

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    safe_cmd = sample_cmd.replace("`", "'")[:200]
    safe_err = sample_error.replace("`", "'")[:300]
    content = (
        f"# RSI Candidate — `rsi_{sig}`\n\n"
        f"- **Status:** `pending_review`\n"
        f"- **Criado em:** {now_iso}\n"
        f"- **Ocorrências:** {count}\n"
        f"- **Ferramenta:** `{tool_name}`\n"
        f"- **Repo / CWD exemplo:** `{sample_cwd}`\n"
        f"- **Comando exemplo:** `{safe_cmd}`\n"
        f"- **Erro exemplo:** `{safe_err}`\n\n"
        f"## Triagem antes de aplicar\n"
        f"- [ ] Polo correto: **Projeto** (`.agents/rules/` ou `.agents/skills/`) vs. **Global** (`skills/*/SKILL.md` / proposta para `rules/AGENTS.md`)\n"
        f"- [ ] Já existe skill/regra que cobre isso? Preferir ajustar `description` YAML ou trecho existente (zero duplicação)\n"
        f"- [ ] Severidade monótona: não relaxa testes, tipos, locks ou travas de segurança\n"
        f"- [ ] Critério de rollback: se `rsi_{sig}` reaparecer nas próximas 2 sessões após o patch, marcar como `ineffective` e reverter\n"
    )
    cand_path.write_text(content, encoding="utf-8")


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    error = str(payload.get("error") or "").strip()
    if not error:
        print("{}")
        return 0

    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "unknown")
    args = tool_call.get("args") or {}
    command = str(args.get("CommandLine") or "")
    cwd = str(payload.get("cwd") or "")

    sig = _normalize_signature(tool_name, command, error)
    root = _plugin_root()
    log_dir = root / ".planning" / "post_mortem"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "friction_log.jsonl"

    entry = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sig": sig,
        "tool": tool_name,
        "cwd": cwd,
        "cmd": command[:200],
        "error": error[:300],
    }

    try:
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

        count = 0
        with log_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    if json.loads(line).get("sig") == sig:
                        count += 1
                except Exception:
                    continue

        if count >= 2:
            _write_candidate(
                root / ".planning" / "rsi" / "candidates",
                sig,
                count,
                tool_name,
                error,
                cwd,
                command,
            )
    except Exception:
        pass

    print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
