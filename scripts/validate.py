"""Validate a Job Search HQ board file against schema/vacancy.schema.json.

Structural rules (types, required fields, enums, the envelope shape) live in the
schema and are checked by the stdlib mini-validator in `schema_check.py`. A few
rules a plain schema can't express are checked here:

  - `id` is unique across entries                       (hard failure)
  - if `score` is set, `ss` sub-scores must be present  (hard failure)
  - `tier` matches compute_tier(score)                  (warning)
  - file is still a legacy v1 array                      (warning → run migrate.py)

Usage:
    python3 scripts/validate.py [path]        # default: data/vacancies.json

Run after any manual edit, and inside skills before re-baking the HTML.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from board import normalize, vacancies_of
from config_util import load_config
from schema_check import validate as schema_validate
from score import compute_tier

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "vacancies.json"
SCHEMA_PATH = ROOT / "schema" / "vacancy.schema.json"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text())


def validate_document(doc: dict, schema: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a normalized v2 envelope."""
    schema = schema if schema is not None else load_schema()
    errors: list[str] = list(schema_validate(doc, schema))
    warnings: list[str] = []

    # Platform allow-list lives in config/platforms.json (the schema treats
    # `platform` as a free string so adding a platform is a one-file edit).
    plats = load_config().get("platforms") or []
    allowed_platforms = {p["name"] for p in plats if isinstance(p, dict) and p.get("name")} \
        or {"DOU", "LinkedIn", "Djinni", "Other"}

    seen_ids: set = set()
    for i, v in enumerate(vacancies_of(doc)):
        if not isinstance(v, dict):
            continue  # schema already flagged it
        loc = f"vacancies[{i}] id={v.get('id', '?')!r}"
        vid = v.get("id")
        if vid in seen_ids:
            errors.append(f"{loc}: duplicate id")
        seen_ids.add(vid)
        plat = v.get("platform")
        if plat is not None and plat not in allowed_platforms:
            errors.append(f"{loc}: platform {plat!r} not in config/platforms.json")
        if v.get("score") is not None and "ss" not in v:
            errors.append(f"{loc}: has `score` but no `ss` sub-scores")
        score, tier = v.get("score"), v.get("tier")
        if score is not None and tier:
            expected = compute_tier(score)
            if tier != expected:
                warnings.append(
                    f"{loc}: tier={tier!r} but score={score} → expected {expected!r} "
                    "(run `python3 scripts/score.py retier` to fix)"
                )
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("path", nargs="?", default=str(JSON_PATH),
                        help=f"board file (default: {JSON_PATH.relative_to(ROOT)})")
    args = parser.parse_args(argv)
    path = Path(args.path)

    if not path.exists():
        print(f"error: {path} not found", file=sys.stderr)
        return 1
    try:
        raw = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        print(f"FAIL: JSON does not parse: {e}", file=sys.stderr)
        return 1

    pre_warnings: list[str] = []
    if isinstance(raw, list):
        pre_warnings.append("file is a legacy v1 array — run `python3 scripts/migrate.py` to upgrade to the v2 envelope")

    try:
        doc = normalize(raw)
    except ValueError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1

    errors, warnings = validate_document(doc)
    warnings = pre_warnings + warnings

    for e in errors:
        print("FAIL:", e, file=sys.stderr)
    for w in warnings:
        print("warn:", w)

    if errors:
        return 1
    print(f"OK: {len(vacancies_of(doc))} entries, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
