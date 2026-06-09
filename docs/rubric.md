# Scoring rubric

Every vacancy carries five sub-scores (the `ss` object) on five axes, each 0–100.
They roll up to an overall `score` (0–100) via fixed weights, and `score` maps to
a `tier` (S/A/B/C/X).

The implementation lives in [`scripts/score.py`](../scripts/score.py); this file
is the prose explanation.

## Sub-axes

| Key       | What it measures                                                                                                |
| --------- | --------------------------------------------------------------------------------------------------------------- |
| `tech`    | How directly the stack and responsibilities match the candidate's **Strengths** in `profile/candidate.md`.       |
| `comp`    | Pay (stated band, or honest estimate marked `est.`), bonuses, equity, currency, benefits.                        |
| `level`   | Seniority match — does the role's "min years" / scope line up, or is the candidate over/under-levelled?         |
| `company` | Brand strength, product vs services, ethical / domain fit, signal value of the role on a CV.                    |
| `appeal`  | Subjective "do you want to work on this?" — domain interest, mission, autonomy, team quality.                   |

Each sub-axis is a judgement call. Read the JD, compare to the profile, pick a number.

## Anchors

| Band   | Meaning                                                                                |
| ------ | -------------------------------------------------------------------------------------- |
| 90–100 | Best-in-class match on this axis. Rare; reserve for true outliers.                     |
| 75–89  | Strong match. The role clearly works on this axis.                                     |
| 60–74  | Decent match. Workable, with some friction.                                            |
| 45–59  | Weak match. Significant gap or downside.                                               |
| <45    | Mismatch. This axis is a real reason to skip.                                          |

## Weights

```
tech    35%   ← the strongest determinant
comp    20%
level   15%
company 15%
appeal  10%
```

The axis weights sum to **0.95**, so the maximum attainable `score` is 95 and
the tier thresholds below are calibrated against that. (Kept as-is so existing
scored entries stay comparable.)

## Risk adjustment (optional, ±5)

`compute_score()` accepts an optional `risk` integer in `[-5, +5]` for facts that
don't cleanly belong on a sub-axis: visa friction, opaque company domain (adult /
microloans / gambling), two-step language gates, time-zone awkwardness, etc.
Clamped to ±5. Use sparingly — if a "risk" comes up often, it's actually an axis.

## Tier thresholds

```
S  ≥85   exceptional fit; the small set of roles worth tailoring hard for
A  75–84 strong fit; actively pursue
B  65–74 solid; worth a shot if pipeline has room
C  55–64 consider only if low-friction (warm contact, fast loop)
X  <55   skip
```

Tier is derived from score — never hand-set in new entries. Run
`python3 scripts/score.py retier` after editing weights or thresholds to
re-derive every existing tier.

## Worked example

```bash
$ python3 scripts/score.py compute 95 90 90 90 90
score=87 tier=S
```

That reads: tech=95 (perfect stack match), comp=90, level=90, company=90,
appeal=90 → weighted 87.25 → rounded to 87 → tier S.
