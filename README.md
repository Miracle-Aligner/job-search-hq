# Job Search HQ

A personal job-search tracker. Vacancies are scored against the candidate's
profile, status-tracked through the pipeline, and viewed in a static HTML page.
Three Claude Code skills + three stdlib Python scripts handle ingest, status
sweeps and aggregator refreshes.

## What's here

- **[`data/vacancies.json`](data/vacancies.json)** — source of truth (a single
  JSON array of vacancy objects).
- **[`job-search-hq.html`](job-search-hq.html)** — the viewer. Carries the JSON
  baked into a `<script type="application/json">` block so `file://` opens work
  in any browser. Regenerate with `scripts/bake.py` after editing the JSON.
- **[`profile/candidate.md`](profile/candidate.md)** — candidate profile, used by
  the skills for assessment.
- **[`docs/rubric.md`](docs/rubric.md)** — scoring rubric (axes, weights, tiers).
- **[`scripts/`](scripts/)** — `serve.py` (local auto-save server), `bake.py`,
  `validate.py`, `score.py`.
- **[`.claude/skills/`](.claude/skills/)** — three skills: `add-vacancy`,
  `recheck-statuses`, `refresh-listings`.
- **[`CLAUDE.md`](CLAUDE.md)** — orientation for Claude Code in this repo.

## Setup

Stdlib only — nothing to install.

```bash
git clone <this>
cd job_search
python3 scripts/validate.py     # sanity-check the JSON
```

### Live auto-save (recommended)

```bash
python3 scripts/serve.py
# Job Search HQ → http://127.0.0.1:8765/job-search-hq.html
```

Open the URL in any browser (Safari, Firefox, Chrome). Every status change,
note edit, or **+ Add vacancy** persists straight to `data/vacancies.json` via
`PUT /api/vacancies`, and the HTML's embedded JSON block is re-baked on every
write so the `file://` view stays in sync. Stop with `Ctrl-C`.

### Read-only viewing

Without the server, double-click `job-search-hq.html`. It works in any
browser via plain `file://` — the data lives in a
`<script type="application/json">` block at the bottom of the HTML. UI edits
autosave to browser storage and can be exported via **💾 Save**.

## Operations

| Task                                       | How                                                                |
| ------------------------------------------ | ------------------------------------------------------------------ |
| Start the auto-save server                 | `python3 scripts/serve.py [port]`  (default 8765)                  |
| Add a vacancy                              | `/add-vacancy <url>` (or paste an aggregator URL)                  |
| Sweep for dead postings                    | `/recheck-statuses`                                                |
| Pull fresh roles from DOU+Djinni+LinkedIn  | `/refresh-listings`                                                |
| Re-bake the HTML's embedded JSON           | `python3 scripts/bake.py`                                          |
| Validate the JSON                          | `python3 scripts/validate.py`                                      |
| Compute a score from sub-axes              | `python3 scripts/score.py compute <tech> <comp> <level> <company> <appeal>` |
| Re-derive every tier from its score        | `python3 scripts/score.py retier`                                  |

## Extending later (DB, auth, etc.)

The on-disk shape is the contract — both the viewer and the skills depend on it.
All file I/O is concentrated in `scripts/`. To swap the JSON store for a DB
later: rewrite those three scripts as a thin DAL, keep the JSON shape behind a
serialiser, and nothing else changes. The HTML reads either a generated JSON
file (over HTTP) or its own baked-in block (over `file://`) — both go through
the same shape, so any backend that round-trips the schema keeps it working.

## License

Personal repo, no license — copy if useful.
