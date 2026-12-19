"""Fast local memory & research search across `.planning/` (no external deps).

Usage:
    python scripts/search_memory.py <query> [--include-history] [--max N]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _plugin_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _collect_targets(planning_dir: Path, include_history: bool) -> list[Path]:
    targets: list[Path] = []
    for rel in (
        "STATUS.md",
        "ROADMAP.md",
        "DECISIONS.md",
        "PROJECT_NEURAL_MAP.md",
        "project_neural_map.json",
        "investigations/INDEX.md",
        "post_mortem/friction_log.jsonl",
    ):
        p = planning_dir / rel
        if p.is_file():
            targets.append(p)

    for folder in ("specs", "rsi/candidates"):
        d = planning_dir / folder
        if d.is_dir():
            targets.extend(sorted(p for p in d.glob("*.md") if p.is_file()))

    if include_history:
        for folder in ("investigations", "archive"):
            d = planning_dir / folder
            if d.is_dir():
                targets.extend(
                    sorted(
                        p
                        for p in d.rglob("*")
                        if p.is_file()
                        and p.suffix.lower() in {".md", ".json", ".jsonl"}
                        and p.name != "INDEX.md"
                    )
                )

    seen: set[Path] = set()
    unique: list[Path] = []
    for p in targets:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique


def main() -> int:
    parser = argparse.ArgumentParser(description="Search local .planning/ memory and research.")
    parser.add_argument("query", help="Case-insensitive substring to search for")
    parser.add_argument(
        "--include-history",
        action="store_true",
        help="Also search full inv_*.md files and .planning/archive/",
    )
    parser.add_argument("--max", type=int, default=20, help="Maximum number of matches to print")
    args = parser.parse_args()

    needle = args.query.lower()
    planning = _plugin_root() / ".planning"
    if not planning.is_dir():
        print("No .planning/ directory found.", file=sys.stderr)
        return 1

    hits = 0
    root = _plugin_root()
    for path in _collect_targets(planning, args.include_history):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            if needle in line.lower():
                snippet = line.strip()[:160]
                print(f"{rel}:{lineno}: {snippet}")
                hits += 1
                if hits >= args.max:
                    print(f"... (stopped at --max {args.max})")
                    return 0

    if hits == 0:
        hint = "" if args.include_history else " Try adding --include-history."
        print(f"No matches for '{args.query}'.{hint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
