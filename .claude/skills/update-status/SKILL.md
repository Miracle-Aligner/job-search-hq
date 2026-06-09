---
name: update-status
description: >
  Use when the user reports progress on a role and wants the board updated. Triggers:
  /update-status, "move X to tech interview", "I got an HR screen with Y", "Z rejected me",
  "got an offer from W", "schedule my interview with V". Moves a vacancy through the pipeline,
  appends a timestamped statusDetail (preserving history), optionally adds a schedule event,
  honors pipeline-lock rules, and — when an interview is being scheduled — offers to generate
  interview prep notes.
---

# update-status

Reflect a real conversation/outcome on the board. Edits one vacancy in
`data/vacancies.json` (the v2 envelope's `vacancies[]`).

## Steps

1. **Identify the vacancy** — by id, or company/role match. If ambiguous, ask.
2. **Set `status`** to the new stage: `to_apply` · `applied` · `hr_screen` · `tech_interview` ·
   `final` · `offer` · `rejected` · `closed` · `watch` · `disliked`.
3. **Append to `statusDetail`** — never overwrite. Prepend a dated line and keep the prior text:

   ```
   2026-06-09 · HR screen booked for the 12th (recruiter: friendly, comp TBD).
   <previous statusDetail…>
   ```

   Use today's real date (check the environment date). `statusDetail` may contain light
   formatting (`<b>`, `<a href>`, …) — the viewer sanitizes it.
4. **Schedule event (optional)** — if the update involves a meeting/deadline, add an entry to
   `events[]`: `{id, kind, at (ISO YYYY-MM-DDTHH:MM), durationMin?, title?, via?, meetingUrl?}`.
   `kind` ∈ interview · take_home_due · follow_up · offer_deadline · other.

## Pipeline-lock rule (sacred)

A real pipeline status — `applied`, `hr_screen`, `tech_interview`, `final`, `offer`,
`rejected` — reflects a real conversation. **Never silently downgrade it** (e.g. a dead posting
doesn't turn `tech_interview` into `closed`). Only move it on the user's explicit say-so.

## Interview-prep prompt (the important bit)

**When this update schedules an interview** — i.e. you're adding an `interview`-kind event, or
moving the role into `hr_screen` / `tech_interview` / `final` — **ask the user**:

> "Want me to prepare interview prep notes for this? I'll research the company and build a brief
> tailored to your profile and the JD."

If **yes**, run **`/interview-prep <id> [eventId]`** and persist the brief on that event
(`events[].prep`). If no, just save the status change.

## Finish

```bash
python3 scripts/validate.py
python3 scripts/build.py --real   # refresh the gitignored file:// snapshot
```

If `scripts/serve.py` is running and the board is open in a browser, the viewer auto-loads the
new data on next change; a stale open page that tries to save will get a 409 and offer to reload.
