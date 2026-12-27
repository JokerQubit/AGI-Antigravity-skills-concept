"""Universal SSOT Catalog & Anti-Redundancy CLI (stdlib-only, atomic writes).

Usage:
    python -S scripts/ssot_catalog.py init [--root <path>]
    python -S scripts/ssot_catalog.py sync [--root <path>]
    python -S scripts/ssot_catalog.py validate [--root <path>] [--strict]
    python -S scripts/ssot_catalog.py register --id ID --path PATH --kind KIND --purpose TEXT [--root <path>] [--status ACTIVE|EXPERIMENTAL] [--aliases a,b] [--tags t1,t2] [--flag FLAG] [--verified CMD]
    python -S scripts/ssot_catalog.py supersede --old ID --new ID [--root <path>]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

ANTI_PATTERN_RE = re.compile(
    r"_(v[2-9]\d*|new|final\d*|copy|alt|backup|fixed|old|bkp)\.(py|ts|tsx|js|jsx|go|rs|cs)$",
    re.IGNORECASE,
)
ALLOWED_SUFFIX_DIRS = (
    "migrations/",
    "alembic/",
    "fixtures/",
    "snapshots/",
    ".planning/",
    ".agents/",
    "scratch/",
    "node_modules/",
    ".git/",
    "venv/",
    ".venv/",
)
API_VERSION_DIR_RE = re.compile(r"(^|/)api/v\d+/", re.IGNORECASE)
VALID_STATUSES = ("ACTIVE", "EXPERIMENTAL", "DEPRECATED", "SUPERSEDED")


def _today() -> str:
    return dt.date.today().isoformat()


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def _registry_path(root: Path) -> Path:
    return root / ".planning" / "ssot_registry.json"


def _catalog_path(root: Path) -> Path:
    return root / ".planning" / "PROJECT_SSOT_CATALOG.md"


def _load_registry(root: Path) -> dict:
    reg_file = _registry_path(root)
    if not reg_file.is_file():
        raise FileNotFoundError(f"Registry not found: {reg_file}")
    data = json.loads(reg_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Invalid ssot_registry.json root object")
    data.setdefault("schema_version", 1)
    data.setdefault("harnesses", [])
    data.setdefault("entries", [])
    data.setdefault("invariants", [])
    return data


def _save_registry(root: Path, data: dict) -> None:
    data["updated_at"] = _today()
    data["harnesses"] = sorted(
        data.get("harnesses", []),
        key=lambda x: str(x.get("id", "")),
    )
    data["entries"] = sorted(
        data.get("entries", []),
        key=lambda x: str(x.get("id", "")),
    )
    _atomic_write(
        _registry_path(root),
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
    )


def _render_catalog_md(data: dict) -> str:
    lines = [
        "# Project SSOT Catalog (`PROJECT_SSOT_CATALOG.md`)",
        "",
        f"> Gerado automaticamente a partir de `.planning/ssot_registry.json` (atualizado em `{data.get('updated_at', _today())}`).",
        "> Regra de Ouro (Search-Before-Build): antes de criar qualquer novo módulo, filtro, teste ou script, consulte este catálogo e evolua o dono canônico *in-place*.",
        "",
        "## Harnesses Canônicos (Composição Única)",
        "| ID | Caminho | Comando | Papel | Status |",
        "|---|---|---|---|---|",
    ]
    harnesses = data.get("harnesses") or []
    if not harnesses:
        lines.append("| *(nenhum)* | — | — | — | — |")
    else:
        for h in harnesses:
            lines.append(
                f"| `{h.get('id','')}` | `{h.get('path','')}` | `{h.get('command','')}` | {h.get('role','')} | `{h.get('status','ACTIVE')}` |"
            )

    lines.extend(
        [
            "",
            "## Componentes Registrados",
            "| ID | Tipo | Dono Canônico (`canonical_path`) | Status | Flag / Composição | Propósito |",
            "|---|---|---|---|---|---|",
        ]
    )
    entries = data.get("entries") or []
    if not entries:
        lines.append("| *(nenhum)* | — | — | — | — | — |")
    else:
        for e in entries:
            sup = f" -> `{e['superseded_by']}`" if e.get("superseded_by") else ""
            lines.append(
                f"| `{e.get('id','')}` | `{e.get('kind','module')}` | `{e.get('canonical_path','')}` | `{e.get('status','ACTIVE')}`{sup} | `{e.get('harness_flag','') or 'default'}` | {e.get('purpose','')} |"
            )

    invariants = data.get("invariants") or []
    if invariants:
        lines.extend(["", "## Invariantes de Composição"])
        for inv in invariants:
            lines.append(f"- {inv}")
    lines.append("")
    return "\n".join(lines)


def cmd_init(root: Path) -> int:
    reg_file = _registry_path(root)
    if reg_file.is_file():
        print(f"Already exists: {reg_file}")
        return 0
    data = {
        "schema_version": 1,
        "updated_at": _today(),
        "harnesses": [],
        "entries": [],
        "invariants": [
            "Evoluir componentes ACTIVE in-place; nunca criar arquivos *_v2, *_new ou *_final.",
            "Todo novo módulo EXPERIMENTAL deve rodar via flag no harness único antes de promoção.",
        ],
    }
    _save_registry(root, data)
    _atomic_write(_catalog_path(root), _render_catalog_md(data))
    print(f"Initialized SSOT catalog at {reg_file}")
    return 0


def cmd_sync(root: Path) -> int:
    data = _load_registry(root)
    _save_registry(root, data)
    _atomic_write(_catalog_path(root), _render_catalog_md(data))
    print(f"Synced {_catalog_path(root)} ({len(data['entries'])} entries, {len(data['harnesses'])} harnesses)")
    return 0


def cmd_register(args: argparse.Namespace, root: Path) -> int:
    data = _load_registry(root)
    rel_path = args.path.replace("\\", "/").lstrip("./")
    now = _today()
    entry = {
        "id": args.id,
        "kind": args.kind,
        "canonical_path": rel_path,
        "owner_symbol": args.symbol or "",
        "purpose": args.purpose,
        "status": args.status,
        "harness_flag": args.flag or "",
        "aliases": [a.strip().replace("\\", "/") for a in (args.aliases or "").split(",") if a.strip()],
        "superseded_by": None,
        "verified_by": args.verified or "",
        "tags": [t.strip() for t in (args.tags or "").split(",") if t.strip()],
        "updated_at": now,
    }
    entries = [e for e in data["entries"] if e.get("id") != args.id]
    entries.append(entry)
    data["entries"] = entries
    _save_registry(root, data)
    _atomic_write(_catalog_path(root), _render_catalog_md(data))
    print(f"Registered '{args.id}' -> {rel_path} [{args.status}]")
    return 0


def cmd_supersede(old_id: str, new_id: str, root: Path) -> int:
    data = _load_registry(root)
    found_old = False
    found_new = False
    for e in data["entries"]:
        if e.get("id") == old_id:
            e["status"] = "SUPERSEDED"
            e["superseded_by"] = new_id
            e["updated_at"] = _today()
            found_old = True
        elif e.get("id") == new_id:
            e["status"] = "ACTIVE"
            e["updated_at"] = _today()
            found_new = True
    if not found_old:
        print(f"Error: old entry '{old_id}' not found", file=sys.stderr)
        return 1
    if not found_new:
        print(f"Error: new entry '{new_id}' not found", file=sys.stderr)
        return 1
    _save_registry(root, data)
    _atomic_write(_catalog_path(root), _render_catalog_md(data))
    print(f"Superseded '{old_id}' -> '{new_id}'")
    return 0


def _is_exempt(rel_posix: str) -> bool:
    low = rel_posix.lower()
    if any(low.startswith(prefix) or f"/{prefix}" in low for prefix in ALLOWED_SUFFIX_DIRS):
        return True
    return bool(API_VERSION_DIR_RE.search(low))


def cmd_validate(root: Path, strict: bool) -> int:
    data = _load_registry(root)
    errors: list[str] = []
    warnings: list[str] = []

    for h in data.get("harnesses", []):
        hp = str(h.get("path") or "")
        if hp and not (root / hp).exists():
            errors.append(f"Missing harness path: {hp} (id={h.get('id')})")

    for e in data.get("entries", []):
        cp = str(e.get("canonical_path") or "")
        st = str(e.get("status") or "ACTIVE")
        if st in ("ACTIVE", "EXPERIMENTAL") and cp and not (root / cp).exists():
            errors.append(f"Missing {st} canonical_path: {cp} (id={e.get('id')})")

    # Scan workspace for anti-pattern suffix files created outside write_file (e.g. shell/swarm)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in {".git", "node_modules", ".venv", "venv", "__pycache__", ".planning", ".agents", "scratch"}
        ]
        for fname in filenames:
            full = Path(dirpath) / fname
            rel = full.relative_to(root).as_posix()
            if _is_exempt(rel):
                continue
            if ANTI_PATTERN_RE.search(fname):
                errors.append(f"Proliferation anti-pattern filename detected: {rel}")

    cat_file = _catalog_path(root)
    if not cat_file.is_file():
        warnings.append("PROJECT_SSOT_CATALOG.md missing (run sync)")

    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)

    if errors or (strict and warnings):
        return 1
    print(f"SSOT validation OK ({len(data.get('entries', []))} entries, {len(data.get('harnesses', []))} harnesses)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Universal SSOT Catalog CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ("init", "sync"):
        p = sub.add_parser(name)
        p.add_argument("--root", default=".")

    p_val = sub.add_parser("validate")
    p_val.add_argument("--root", default=".")
    p_val.add_argument("--strict", action="store_true")

    p_reg = sub.add_parser("register")
    p_reg.add_argument("--root", default=".")
    p_reg.add_argument("--id", required=True)
    p_reg.add_argument("--path", required=True)
    p_reg.add_argument("--kind", default="module")
    p_reg.add_argument("--purpose", required=True)
    p_reg.add_argument("--status", default="ACTIVE", choices=VALID_STATUSES)
    p_reg.add_argument("--symbol", default="")
    p_reg.add_argument("--flag", default="")
    p_reg.add_argument("--aliases", default="")
    p_reg.add_argument("--tags", default="")
    p_reg.add_argument("--verified", default="")

    p_sup = sub.add_parser("supersede")
    p_sup.add_argument("--root", default=".")
    p_sup.add_argument("--old", required=True)
    p_sup.add_argument("--new", required=True)

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.cmd == "init":
        return cmd_init(root)
    if args.cmd == "sync":
        return cmd_sync(root)
    if args.cmd == "validate":
        return cmd_validate(root, args.strict)
    if args.cmd == "register":
        return cmd_register(args, root)
    if args.cmd == "supersede":
        return cmd_supersede(args.old, args.new, root)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
