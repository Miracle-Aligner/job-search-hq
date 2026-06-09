"""Generate docs/rubric.md from config/scoring.json — the rubric's source of truth.

Run after changing weights / tiers / labels:

    python3 scripts/gen_rubric.py
"""
from __future__ import annotations

from pathlib import Path

from config_util import load_config
from score import _DEFAULT_AXES, _DEFAULT_TIERS, compute_score, compute_tier

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "rubric.md"

# Axis prose lives here (config carries only key/label/weight). Unknown keys
# fall back to a generic line.
DESCRIPTIONS = {
    "tech": "How directly the stack and responsibilities match the candidate's **Strengths** in `profile/candidate.md`.",
    "comp": "Pay (stated band, or an honest estimate marked `est.`), bonuses, equity, currency, benefits.",
    "level": "Seniority match — does the role's scope line up, or is the candidate over/under-levelled?",
    "company": "Brand strength, product vs services, ethical / domain fit, signal value of the role on a CV.",
    "appeal": "Subjective \"do you want to work on this?\" — domain interest, mission, autonomy, team quality.",
}


def render() -> str:
    cfg = load_config().get("scoring") or {}
    axes = cfg.get("axes") or _DEFAULT_AXES
    tiers = cfg.get("tiers") or [{"label": l, "min": m} for l, m in _DEFAULT_TIERS]
    tiers = sorted(tiers, key=lambda t: -t["min"])
    fallback = cfg.get("fallbackTier", "X")
    risk = cfg.get("riskRange", 5)
    total = sum(a["weight"] for a in axes)
    max_score = round(total * 100)

    sub = "\n".join(f"| `{a['key']}` | {a['label']} | {DESCRIPTIONS.get(a['key'], 'Judgement call for this axis.')} |" for a in axes)
    weights = "\n".join(f"{a['label']:<10}{round(a['weight'] * 100)}%" for a in axes)
    tier_lines = "\n".join(f"{t['label']}  ≥{t['min']}" for t in tiers) + f"\n{fallback}  below {tiers[-1]['min']}"

    ex = {"tech": 95, "comp": 90, "level": 90, "company": 90, "appeal": 90}
    es = compute_score(ex["tech"], ex["comp"], ex["level"], ex["company"], ex["appeal"])

    return f"""# Scoring rubric

> **Generated from [`config/scoring.json`](../config/scoring.json) by
> `scripts/gen_rubric.py` — do not edit by hand.** Change the weights/tiers there
> and re-run the generator. The implementation is [`scripts/score.py`](../scripts/score.py).

Every vacancy carries a sub-score per axis (the `ss` object), 0–100. They roll up
to an overall `score` via fixed weights, and `score` maps to a `tier`.

## Sub-axes

| Key | Label | What it measures |
| --- | --- | --- |
{sub}

Each sub-axis is a judgement call. Read the JD, compare to the profile, pick a number.

## Anchors

| Band | Meaning |
| --- | --- |
| 90–100 | Best-in-class on this axis. Rare. |
| 75–89 | Strong match. |
| 60–74 | Decent, with some friction. |
| 45–59 | Weak — significant gap. |
| <45 | Mismatch — a reason to skip. |

## Weights

```
{weights}
```

The axis weights sum to **{total:.2f}**, so the maximum attainable `score` is
{max_score} and the tier thresholds below are calibrated against that.

## Risk adjustment (optional, ±{risk})

`compute_score()` accepts an optional `risk` integer in `[-{risk}, +{risk}]` for facts that
don't cleanly belong on a sub-axis (visa friction, opaque domain, time-zone
awkwardness, …). Clamped. Use sparingly — a recurring "risk" is really an axis.

## Tier thresholds

```
{tier_lines}
```

Tier is derived from score — never hand-set on new entries. Run
`python3 scripts/score.py retier` after changing weights or thresholds.

## Worked example

```bash
$ python3 scripts/score.py compute {ex['tech']} {ex['comp']} {ex['level']} {ex['company']} {ex['appeal']}
score={es} tier={compute_tier(es)}
```
"""


def main(argv: list[str] | None = None) -> int:
    OUT.write_text(render())
    print(f"generated {OUT.relative_to(ROOT)} from config/scoring.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
