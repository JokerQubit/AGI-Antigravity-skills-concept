"""PreInvocation reminder hook for autonomous RSI (§4), Devil's Advocate (§6.5), and unread candidates.

Uses strict Antigravity PreInvocationHookResult JSON (`injectSteps` + `terminationBehavior`).
Debounces every signal in `artifactDirectoryPath/scratch/.rsi_learn_state.json` so normal turns
receive zero injected noise. Always exits 0 and emits valid JSON.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _plugin_root() -> Path:
    env_root = os.environ.get("PLUGIN_ROOT")
    if env_root:
        return Path(env_root)
    return Path(__file__).resolve().parent.parent


def _load_json(path: Path | None) -> dict[str, object]:
    if not path or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_json(path: Path | None, data: dict[str, object]) -> None:
    if not path:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
    except Exception:
        pass


def _latest_mission_mtime(cwd: str) -> tuple[float, str]:
    if not cwd:
        return 0.0, ""
    root = Path(cwd)
    candidates: list[Path] = []
    status_md = root / ".planning" / "STATUS.md"
    if status_md.is_file():
        candidates.append(status_md)
    planning_dir = root / ".planning"
    if planning_dir.is_dir():
        for pattern in ("mission_*/*.md", "reports/*.md", "audit/*.md"):
            for p in planning_dir.glob(pattern):
                if p.is_file():
                    candidates.append(p)
    best_mtime = 0.0
    best_name = ""
    for p in candidates:
        try:
            mt = p.stat().st_mtime
            if mt > best_mtime:
                best_mtime = mt
                best_name = p.name
        except Exception:
            continue
    return best_mtime, best_name


def _count_pending_candidates(plugin_root: Path) -> int:
    c_dir = plugin_root / ".planning" / "rsi" / "candidates"
    if not c_dir.is_dir():
        return 0
    count = 0
    for p in c_dir.glob("rsi_*.md"):
        try:
            if "pending_review" in p.read_text(encoding="utf-8", errors="ignore"):
                count += 1
        except Exception:
            continue
    return count


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    inv_num = int(payload.get("invocationNum") or 0)
    # Run at start of user turn and periodically inside long autonomous loops.
    if inv_num != 0 and inv_num % 12 != 0:
        print("{}")
        return 0

    conv_id = str(payload.get("conversationId") or "default")
    art_dir = str(payload.get("artifactDirectoryPath") or "")
    cwd = str(payload.get("cwd") or "")
    if not cwd:
        wps = payload.get("workspacePaths") or []
        if isinstance(wps, list) and wps:
            cwd = str(wps[0])

    state_file = (Path(art_dir) / "scratch" / ".rsi_learn_state.json") if art_dir else None
    rt_file = (Path(art_dir) / "scratch" / ".rsi_runtime.json") if art_dir else None
    state = _load_json(state_file)
    c_state = state.get(conv_id)
    if not isinstance(c_state, dict):
        c_state = {}

    notes: list[str] = []
    changed = False

    # 1. Autonomous Project-Pole learning check after STATUS.md or mission report changes
    mtime, fname = _latest_mission_mtime(cwd)
    last_mtime = float(c_state.get("last_mission_mtime") or 0.0)
    if mtime > 0.0 and last_mtime == 0.0:
        # Seed baseline silently on first sight so existing files do not spam.
        c_state["last_mission_mtime"] = mtime
        changed = True
    elif mtime > last_mtime + 1.0:
        c_state["last_mission_mtime"] = mtime
        changed = True
        notes.append(
            f"[RSI §4] `{fname}` foi atualizado. Antes de encerrar: "
            "(1) grave aprendizados empíricos/armadilhas em `.agents/skills/` (ou declare 'sem aprendizado novo'); "
            "(2) registre decisões aprovadas/descartadas em `.planning/DECISIONS.md` (se houver); "
            "(3) mantenha o Boletim de Estrada em linguagem simples no topo de `.planning/STATUS.md`."
        )

    # 2. Anti-tunnel-vision / Devil's Advocate after >= 2 recurring/consecutive failures
    rt = _load_json(rt_file)
    consec = int(rt.get("consecutive_failures") or 0)
    last_da = int(c_state.get("last_da_alert_seq") or 0)
    fail_seq = int(rt.get("failure_seq") or 0)
    if consec >= 2 and fail_seq > last_da:
        c_state["last_da_alert_seq"] = fail_seq
        changed = True
        notes.append(
            f"[Anti-Hipnose §6.5] {consec} falhas consecutivas detectadas. "
            "Antes da 3ª tentativa, despache `agents/devils-advocate.md` em contexto limpo."
        )

    # 3. Pending RSI candidates triage reminder (once per count increase, at turn start)
    if inv_num == 0:
        pending = _count_pending_candidates(_plugin_root())
        last_pending = int(c_state.get("last_pending_rsi") or 0)
        if pending > last_pending:
            c_state["last_pending_rsi"] = pending
            changed = True
            notes.append(
                f"[RSI Candidates] Há {pending} candidato(s) `pending_review` em "
                "`.planning/rsi/candidates/` do plugin. Revise ao fechar a tarefa atual."
            )

    if changed:
        state[conv_id] = c_state
        _save_json(state_file, state)

    if not notes:
        print("{}")
        return 0

    print(
        json.dumps(
            {
                "injectSteps": [
                    {
                        "systemMessage": {
                            "systemMessage": " ".join(notes),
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
