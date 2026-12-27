"""Fast local memory & research search across `<root>/.planning/` and `.agents/` (no external deps).

Usage:
    python -S scripts/search_memory.py [--root <path>] <query> [--include-history] [--max N]
    python -S scripts/search_memory.py [--root <path>] --summary
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _plugin_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _resolve_root(explicit_root: str | None) -> Path:
    if explicit_root:
        return Path(explicit_root).resolve()
    cwd = Path.cwd().resolve()
    if (cwd / ".planning").is_dir() or (cwd / ".agents").is_dir():
        return cwd
    return _plugin_root()


def _collect_targets(root: Path, include_history: bool) -> list[Path]:
    targets: list[Path] = []
    planning_dir = root / ".planning"
    if planning_dir.is_dir():
        for rel in (
            "ssot_registry.json",
            "PROJECT_SSOT_CATALOG.md",
            "OWNER_CHARTER.md",
            "HANDOFF.md",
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

    agents_dir = root / ".agents"
    if agents_dir.is_dir():
        skills_dir = agents_dir / "skills"
        if skills_dir.is_dir():
            targets.extend(sorted(p for p in skills_dir.glob("*/SKILL.md") if p.is_file()))
        rules_dir = agents_dir / "rules"
        if rules_dir.is_dir():
            targets.extend(sorted(p for p in rules_dir.glob("*.md") if p.is_file()))

    seen: set[Path] = set()
    unique: list[Path] = []
    for p in targets:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique


def _print_summary(root: Path) -> int:
    reg_file = root / ".planning" / "ssot_registry.json"
    if not reg_file.is_file():
        print(f"No ssot_registry.json in {root / '.planning'}")
        return 0
    data = json.loads(reg_file.read_text(encoding="utf-8"))
    harnesses = data.get("harnesses") or []
    entries = [e for e in (data.get("entries") or []) if e.get("status") in ("ACTIVE", "EXPERIMENTAL")]
    print(f"SSOT Summary ({root}): {len(harnesses)} harnesses, {len(entries)} active/experimental")
    for h in harnesses[:3]:
        print(f"  [HARNESS] {h.get('id')}: {h.get('path')} -> {h.get('command')}")
    for e in entries[:12]:
        print(f"  [{e.get('status')}] {e.get('id')}: {e.get('canonical_path')} ({e.get('purpose','')[:60]})")
    if len(entries) > 12:
        print(f"  ... (+{len(entries) - 12} more in .planning/ssot_registry.json)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Search local .planning/ and .agents/ memory.")
    parser.add_argument("query", nargs="?", default="", help="Case-insensitive substring to search for")
    parser.add_argument("--root", default="", help="Target repository root (defaults to cwd or plugin root)")
    parser.add_argument("--summary", action="store_true", help="Print compact summary of ssot_registry.json")
    parser.add_argument(
        "--include-history",
        action="store_true",
        help="Also search full inv_*.md files and .planning/archive/",
    )
    parser.add_argument("--max", type=int, default=20, help="Maximum number of matches to print")
    args = parser.parse_args()

    root = _resolve_root(args.root or None)
    if args.summary:
        return _print_summary(root)
    if not args.query:
        parser.error("query is required unless --summary is used")

    needle = args.query.lower()
    targets = _collect_targets(root, args.include_history)
    if not targets:
        print(f"No .planning/ or .agents/ memory found under {root}.", file=sys.stderr)
        return 1

    hits = 0
    for path in targets:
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
