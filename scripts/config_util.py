"""Load config/*.json into one dict, with optional *.local.json overrides.

The committed defaults (config/app.json, later config/scoring.json,
config/platforms.json, config/sources.json) are the public, no-PII baseline.
A user can drop config/<name>.local.json (gitignored) to override; pass
`local=True` to merge those over the defaults.

Returns a dict keyed by file stem, e.g. {"app": {...}, "scoring": {...}}.
`bake.py` injects this into the HTML so the UI can never drift from config.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
_LOCAL_SUFFIX = ".local.json"


def _deep_merge(base: object, override: object) -> object:
    if isinstance(base, dict) and isinstance(override, dict):
        out = dict(base)
        for k, v in override.items():
            out[k] = _deep_merge(out.get(k), v) if k in out else v
        return out
    return override


def load_config(local: bool = False) -> dict:
    out: dict = {}
    if not CONFIG_DIR.exists():
        return out
    for f in sorted(CONFIG_DIR.glob("*.json")):
        if f.name.endswith(_LOCAL_SUFFIX):
            continue
        try:
            out[f.stem] = json.loads(f.read_text())
        except (OSError, json.JSONDecodeError):
            continue
    if local:
        for f in sorted(CONFIG_DIR.glob("*" + _LOCAL_SUFFIX)):
            stem = f.name[: -len(_LOCAL_SUFFIX)]
            try:
                override = json.loads(f.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            out[stem] = _deep_merge(out.get(stem), override)
    return out
