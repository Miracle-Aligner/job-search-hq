"""Migrate a board file to the current schema version.

  v1 (bare array)  →  v2 ({"schemaVersion": 2, "vacancies": [ … ]})

Idempotent: a file already at v2 is rewritten canonically but otherwise
unchanged, so it round-trips. Future field migrations (e.g. note → coverLetter)
slot into `migrate_file`, keyed off the previous version.

Usage:
    python3 scripts/migrate.py [path ...]
        # default: data/vacancies.json and data/vacancies.sample.json (if present)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from board import SCHEMA_VERSION, normalize, save_board, vacancies_of

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATHS = [ROOT / "data" / "vacancies.json", ROOT / "data" / "vacancies.sample.json"]


def migrate_file(path: Path) -> str:
    raw = json.loads(path.read_text())
    was_legacy = isinstance(raw, list)
    doc = normalize(raw)
    prev = doc.get("schemaVersion")
    doc["schemaVersion"] = SCHEMA_VERSION
    # --- future field migrations go here, branching on `prev` ---
    save_board(doc, path)
    n = len(vacancies_of(doc))
    if was_legacy:
        return f"{path.name}: v1 array → v2 envelope ({n} entries)"
    if prev != SCHEMA_VERSION:
        return f"{path.name}: schemaVersion {prev!r} → {SCHEMA_VERSION} ({n} entries)"
    return f"{path.name}: already v{SCHEMA_VERSION} ({n} entries) — rewritten canonically"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("paths", nargs="*", help="board files to migrate")
    args = parser.parse_args(argv)

    paths = [Path(p) for p in args.paths] if args.paths else [p for p in DEFAULT_PATHS if p.exists()]
    if not paths:
        print("nothing to migrate", file=sys.stderr)
        return 0

    rc = 0
    for p in paths:
        if not p.exists():
            print(f"error: {p} not found", file=sys.stderr)
            rc = 1
            continue
        try:
            print(migrate_file(p))
        except (json.JSONDecodeError, ValueError) as e:
            print(f"FAIL {p}: {e}", file=sys.stderr)
            rc = 1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
