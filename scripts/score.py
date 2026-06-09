"""Scoring utilities — single source of truth for the rubric in docs/rubric.md.

Two subcommands:

    python3 scripts/score.py compute <tech> <comp> <level> <company> <appeal> [risk]
        Compute weighted score + tier from the 5 sub-axes. `risk` is an optional
        ±5 adjustment for facts that don't fit a sub-axis (visa friction, opaque
        domain, etc.). Clamped to [-5, +5].

    python3 scripts/score.py retier
        Walk data/vacancies.json and rewrite every `tier` field from its score.
        Idempotent. Use it after rubric changes or to clean up hand-set tiers.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from board import load_board, save_board, vacancies_of

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "vacancies.json"

# Current rubric weights (sum to 0.95 → max attainable score 95).
# docs/rubric.md is the canonical explanation.
WEIGHTS: dict[str, float] = {
    "tech":    0.35,
    "comp":    0.20,
    "level":   0.15,
    "company": 0.15,
    "appeal":  0.10,
}

# Tier label paired with the *minimum* score that earns it. Order matters
# (highest first). Anything below the last threshold is "X".
TIERS: list[tuple[str, int]] = [
    ("S", 85),
    ("A", 75),
    ("B", 65),
    ("C", 55),
]

RISK_RANGE = 5


def compute_score(
    tech: int, comp: int, level: int, company: int, appeal: int, risk: int = 0,
) -> int:
    """Weighted overall score (0–100, with risk allowed to push ±5 outside)."""
    base = (
        tech * WEIGHTS["tech"]
        + comp * WEIGHTS["comp"]
        + level * WEIGHTS["level"]
        + company * WEIGHTS["company"]
        + appeal * WEIGHTS["appeal"]
    )
    clamped_risk = max(-RISK_RANGE, min(RISK_RANGE, risk))
    return int(round(base + clamped_risk))


def compute_tier(score: int) -> str:
    for tier, threshold in TIERS:
        if score >= threshold:
            return tier
    return "X"


def _cmd_compute(args: argparse.Namespace) -> int:
    s = compute_score(args.tech, args.comp, args.level, args.company, args.appeal, args.risk)
    print(f"score={s} tier={compute_tier(s)}")
    return 0


def _cmd_retier(args: argparse.Namespace) -> int:
    path = Path(args.path) if getattr(args, "path", None) else JSON_PATH
    if not path.exists():
        print(f"error: {path} not found", file=sys.stderr)
        return 1
    doc = load_board(path)
    vacs = vacancies_of(doc)
    changed = 0
    for v in vacs:
        score = v.get("score")
        if score is None:
            continue
        new_tier = compute_tier(score)
        if v.get("tier") != new_tier:
            v["tier"] = new_tier
            changed += 1
    save_board(doc, path)
    print(f"retier: {changed}/{len(vacs)} entries updated")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_compute = sub.add_parser("compute", help="compute score+tier from 5 sub-scores")
    p_compute.add_argument("tech",    type=int)
    p_compute.add_argument("comp",    type=int)
    p_compute.add_argument("level",   type=int)
    p_compute.add_argument("company", type=int)
    p_compute.add_argument("appeal",  type=int)
    p_compute.add_argument("risk",    type=int, nargs="?", default=0)
    p_compute.set_defaults(fn=_cmd_compute)

    p_retier = sub.add_parser("retier", help="rewrite tier on every vacancy in a board file")
    p_retier.add_argument("path", nargs="?", default=None, help="board file (default: data/vacancies.json)")
    p_retier.set_defaults(fn=_cmd_retier)

    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
