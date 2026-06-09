"""On-disk board envelope helpers — the v2 schema shape lives here.

The board file is a self-describing envelope:

    { "schemaVersion": 2, "vacancies": [ {…}, {…} ] }

v1 was a bare array. `normalize()` upgrades a legacy array in memory so every
reader can be written against the envelope; `scripts/migrate.py` rewrites the
file on disk. This module is the single place that knows the envelope shape.
"""
from __future__ import annotations

import json
from pathlib import Path

SCHEMA_VERSION = 2


def normalize(raw: object) -> dict:
    """Return a v2 envelope dict from either a v2 envelope or a legacy v1 array."""
    if isinstance(raw, list):
        return {"schemaVersion": SCHEMA_VERSION, "vacancies": raw}
    if isinstance(raw, dict):
        return raw
    raise ValueError(f"board must be a list or object, got {type(raw).__name__}")


def vacancies_of(doc: object) -> list:
    """The vacancy list, whether given an envelope or a bare array."""
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        return doc.get("vacancies", [])
    return []


def as_document(vacancies: list) -> dict:
    return {"schemaVersion": SCHEMA_VERSION, "vacancies": list(vacancies)}


def load_board(path: str | Path) -> dict:
    """Read a board file and return a normalized v2 envelope."""
    return normalize(json.loads(Path(path).read_text()))


def dumps(doc: dict) -> str:
    """Canonical serialization — 2-space indent, Cyrillic preserved, trailing newline."""
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def save_board(doc: dict, path: str | Path) -> None:
    Path(path).write_text(dumps(doc))
