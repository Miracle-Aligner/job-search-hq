# Scoring rubric

> **Generated from [`config/scoring.json`](../config/scoring.json) by
> `scripts/gen_rubric.py` — do not edit by hand.** Change the weights/tiers there
> and re-run the generator. The implementation is [`scripts/score.py`](../scripts/score.py).

Every vacancy carries a sub-score per axis (the `ss` object), 0–100. They roll up
to an overall `score` via fixed weights, and `score` maps to a `tier`.

## Sub-axes

| Key | Label | What it measures |
| --- | --- | --- |
| `tech` | Tech fit | How directly the stack and responsibilities match the candidate's **Strengths** in `profile/candidate.md`. |
| `comp` | Pay | Pay (stated band, or an honest estimate marked `est.`), bonuses, equity, currency, benefits. |
| `level` | Level | Seniority match — does the role's scope line up, or is the candidate over/under-levelled? |
| `company` | Company | Brand strength, product vs services, ethical / domain fit, signal value of the role on a CV. |
| `appeal` | Appeal | Subjective "do you want to work on this?" — domain interest, mission, autonomy, team quality. |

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
Tech fit  35%
Pay       20%
Level     15%
Company   15%
Appeal    15%
```

The axis weights sum to **1.00**, so the maximum attainable `score` is
100 and the tier thresholds below are calibrated against that.

## Risk adjustment (optional, ±5)

`compute_score()` accepts an optional `risk` integer in `[-5, +5]` for facts that
don't cleanly belong on a sub-axis (visa friction, opaque domain, time-zone
awkwardness, …). Clamped. Use sparingly — a recurring "risk" is really an axis.

## Tier thresholds

```
S  ≥85
A  ≥75
B  ≥65
C  ≥55
X  below 55
```

Tier is derived from score — never hand-set on new entries. Run
`python3 scripts/score.py retier` after changing weights or thresholds.

## Worked example

```bash
$ python3 scripts/score.py compute 95 90 90 90 90
score=92 tier=S
```
