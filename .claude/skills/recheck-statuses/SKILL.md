---
name: recheck-statuses
description: >
  Use when the user wants to verify which Job Search HQ vacancies are still live vs closed /
  deleted. Triggers: /recheck-statuses, "check dead listings", "clean closed roles", "are these
  still open?", "refresh statuses". Walks `data/vacancies.json`, opens each URL (web_fetch first,
  Chrome fallback for auth-gated), and flips dead postings to `status: closed` — without ever
  overwriting a real pipeline status (`applied`, `hr_screen`, `tech_interview`, `final`, `offer`,
  `rejected`).
---

# recheck-statuses

## Flow

1. **Segment** entries into sweepable vs pipeline-locked.
2. **Probe** each sweepable URL (cheapest tool first).
3. **Apply** `closed` to dead postings, preserving prior `statusDetail`.
4. **Report** + `python3 scripts/validate.py` → `python3 scripts/bake.py`.

## Segmentation

Statuses are about the candidate's pipeline, not the posting's liveness — they don't undo each
other. Only flip rows that are currently:

- `to_apply` — not yet engaged
- `watch` — already on hold
- `closed` — already dead (re-verify; postings sometimes reopen)

Skip rows in any of these stages, even if their URL looks dead:

- `applied`, `hr_screen`, `tech_interview`, `final`, `offer`, `rejected`

The reasoning: a posting going dark doesn't undo a real conversation. If the user wants to
reopen one of these, they'll say so explicitly.

## Probing

| Primary URL host                | Tool                       | "Closed" signal                                                                          |
| ------------------------------- | -------------------------- | ---------------------------------------------------------------------------------------- |
| `jobs.dou.ua/companies/...`     | `WebFetch`                 | HTTP 404 · `вакансія неактивна` / `закрита` · page redirects to `/companies/<co>/vacancies/` |
| `djinni.co/jobs/<id>-<slug>/`   | `WebFetch`, Chrome fallback | 404 · `Вакансія неактуальна` · `архівована`                                              |
| `linkedin.com/jobs/view/...`    | Claude in Chrome (auth)    | "No longer accepting applications" · 404; if not logged in, mark `unknown`, don't guess |
| Google Docs / Other             | `WebFetch`                 | Title + role text present → alive; else `unknown`, ask the user                          |

Throttling: DOU 429s under parallel load. Cap concurrent `WebFetch`s at ~3. If you hit two 429s
in a row, back off 60s and mark the rest `unknown` instead of looping.

A **slug change** (same role, new vacancy id) reads as `deleted` here. If the user has the new
URL, they'll re-add via `/add-vacancy`.

## Applying

For each dead row:

```jsonc
{
  "status": "closed",
  "statusDetail": "<b>Auto-closed YYYY-MM-DD by /recheck-statuses</b> — <reason>. Was: <prior statusDetail>."
}
```

- Use today's ISO date.
- Quote the **reason** specifically: `HTTP 404`, `вакансія неактивна banner`, `redirected to company list`, `URL repurposed for different role`, etc.
- **Preserve the prior `statusDetail` text** inside the new one — don't lose the original context.
- Never touch `score`, `ss`, `plus`, `minus`, `summary`, `cv`, `note`, `altLinks`. Those are
  fresh-at-add judgements, not liveness signals.

For rows that came back alive: no change. For rows that came back **`unknown`**: no change, but
include them in the final report so the user can check manually.

## Reporting

```
Closed (will be auto-marked):
  - <id>  <co>  <role>  →  <reason>
Alive (no change):
  - <id>  ...
Unknown (needs a human):
  - <id>  <co>  <role>  →  <why>
Skipped (active pipeline):
  - <id>  <status>  <co>
```

Bulk runs operate with pre-approval — apply directly. Single-vacancy runs (e.g.
"recheck langate"): apply directly too.

## Finish

```bash
python3 scripts/validate.py
python3 scripts/bake.py
```

## Pairing

This skill is paired with `/refresh-listings` (the other direction — find new postings). A
common cadence: run `/recheck-statuses` first to clear out dead rows, then `/refresh-listings`
to top up.
