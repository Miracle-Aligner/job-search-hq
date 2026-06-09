# Job Search HQ — Claude Code project context

A personal job-search tracker. JSON-backed, vanilla static HTML viewer, three
Claude Code skills, three stdlib Python scripts. No frameworks, no third-party
deps.

## Where things live

- `data/vacancies.json` — source of truth (one array of vacancy objects).
- `job-search-hq.html` — the viewer. Carries a `<script type="application/json"
  id="vacancies-data">` block baked from `data/vacancies.json` so `file://` opens
  work in any browser. Regenerate with `scripts/bake.py`.
- `profile/candidate.md` — candidate profile. Load this when assessing a role.
- `docs/rubric.md` — scoring rubric. The implementation is `scripts/score.py`.
- `scripts/` — `serve.py` (local auto-save server), `bake.py`, `validate.py`,
  `score.py`.
- `.claude/skills/` — the three skills (`add-vacancy`, `recheck-statuses`,
  `refresh-listings`).

## Conventions

- **Single source of truth is `data/vacancies.json`.** Everything reads/writes
  there. The HTML's embedded JSON block is downstream.
- **Always re-run validate + bake after editing the JSON:**
  `python3 scripts/validate.py && python3 scripts/bake.py`.
- **Profile is data, not skill prose.** Skills `Read` `profile/candidate.md` at
  assessment time. Don't embed the profile in skill markdown.
- **Score via the script, never by eye.** Pick 5 honest sub-scores (`tech`,
  `comp`, `level`, `company`, `appeal` per `docs/rubric.md`), then run
  `python3 scripts/score.py compute ...`. Tier is derived from score — never
  hand-set on new entries.
- **Pipeline-locked statuses are sacred.** Never overwrite `applied`,
  `hr_screen`, `tech_interview`, `final`, `offer`, or `rejected` during a status
  sweep. A dead posting doesn't undo a real conversation.
- **`altLinks` are verified, not synthesised.** Every URL in `altLinks` must
  return a 200 with role-relevant body. If you can't verify, omit.

## Extending to a real DB

The JSON file is read or written from exactly three places: `scripts/*.py`. To
move to SQLite or Postgres later, swap those scripts for a thin DAL — same
public on-disk shape. The HTML viewer and the skills both depend on the shape,
not on the storage. No other code touches data I/O directly.

## Running

Nothing to install. The scripts are stdlib-only.

- **Auto-save** (recommended): `python3 scripts/serve.py`, then open
  `http://127.0.0.1:8765/job-search-hq.html` in any browser. The viewer detects
  `/api/vacancies` and switches into live auto-save mode — every status change,
  note edit, and "+ Add vacancy" PUTs to the server, which atomic-writes
  `data/vacancies.json` and re-bakes the HTML.
- **Read-only**: open `job-search-hq.html` directly via `file://` in any
  browser. The data is baked into a `<script type="application/json">` block
  at the bottom of the HTML; UI edits autosave to browser localStorage and
  can be exported via **💾 Save**.

## Skills overview

| Skill              | Purpose                                                                     |
| ------------------ | --------------------------------------------------------------------------- |
| `add-vacancy`      | Ingest one URL, a bulk list, or an aggregator URL → score → append.         |
| `recheck-statuses` | Walk sweepable rows, mark dead postings `closed`. Pipeline-locked stays.    |
| `refresh-listings` | Sweep DOU (2 URLs, no auth) + Djinni dashboard (auth) + LinkedIn (auth).    |
