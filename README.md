# Job Search HQ

**An agent-maintained job-search CRM.** One JSON file is the source of truth, a
single self-contained HTML file is the viewer, and a handful of Claude Code
skills do the heavy lifting — ingesting roles, scoring them against your
profile, sweeping for dead postings, drafting cover letters, and prepping you
for interviews.

It is **Claude-Code-first but degrades gracefully**: without Claude it's still a
perfectly good static board you can open in any browser and edit by hand.

> **▶ Live demo: <https://miracle-aligner.github.io/job-search-hq/>** — a synthetic
> board, regenerated daily so the schedule stays current.

<!-- Screenshots: save the Board + Schedule views to docs/ and uncomment these. -->
<!-- ![Board](docs/screenshot.png) -->
<!-- ![Schedule](docs/screenshot-schedule.png) -->

> No frameworks. No build step. No runtime dependencies — Python **stdlib only**.

## Quick start (try the demo)

```bash
git clone https://github.com/Miracle-Aligner/job-search-hq.git
cd job-search-hq
python3 scripts/serve.py            # → http://127.0.0.1:8765/job-search-hq.html
```

Open the URL in any browser. Out of the box you'll see a **synthetic demo
board** (`data/vacancies.sample.json`) — fabricated companies, no real data.

Prefer zero setup? Just double-click **`job-search-hq.html`**. The data is baked
into the file, so it renders over `file://` in any browser, read-only.

## Make it yours

```bash
python3 scripts/init.py     # scaffold gitignored data/vacancies.json + profile from the examples
python3 scripts/serve.py    # → http://127.0.0.1:8765/job-search-hq.html
```

The viewer auto-detects the server and switches into **live auto-save** mode —
every status change, note, and "+ Add vacancy" writes straight back to
`data/vacancies.json` (which stays gitignored).

Or let an agent set you up: `/build-profile` (interview or parse your CV) and
`/add-vacancy <url>`.

## What needs Claude (and what doesn't)

| Capability | Needs |
| --- | --- |
| View, sort, filter, edit statuses/notes, schedule events | **Nothing** — any browser |
| Score a role, tailor a CV, draft a cover letter, prep an interview | **Claude Code** + the bundled skills |
| Pull fresh roles from DOU / Djinni / LinkedIn | **Claude Code** + **Claude in Chrome**, with an interactive logged-in session (Djinni & LinkedIn are auth-gated) |
| Sweep for dead postings | **Claude Code** (mostly `WebFetch`; some auth-gated sources need Chrome) |

The default sources lean toward the **Ukrainian / EU-remote AI-engineering
market** (DOU, Djinni). All of that is configurable — see
[`config/sources.json`](config/sources.json).

## How it's built

| Path | Role |
| --- | --- |
| [`data/vacancies.json`](data/vacancies.sample.json) | Source of truth — `{ "schemaVersion": 2, "vacancies": [ … ] }`. Real file is gitignored; the committed demo is `vacancies.sample.json`. |
| [`job-search-hq.html`](job-search-hq.html) | The viewer. Carries the data + config baked into `<script type="application/json">` blocks so `file://` works anywhere. |
| [`config/`](config/) | App title, scoring rubric, platforms, and sources — the knobs. `*.local.json` overrides are gitignored. |
| [`schema/vacancy.schema.json`](schema/vacancy.schema.json) | The machine-readable data contract. `validate.py` checks against it. |
| [`profile/`](profile/) | Your candidate profile + CVs (gitignored), read by the skills at scoring time. |
| [`scripts/`](scripts/) | `serve.py`, `build.py` (validate + bake), `bake.py`, `validate.py`, `score.py`, `migrate.py`, `init.py`, `make_demo.py`. |
| [`.claude/skills/`](.claude/skills/) | The Claude Code skills. |

## Operations

| Task | How |
| --- | --- |
| Start the live auto-save server | `python3 scripts/serve.py [port]` (default 8765) |
| Validate + re-bake the viewer | `python3 scripts/build.py` |
| Validate the data | `python3 scripts/validate.py [path]` |
| Score a role from sub-axes | `python3 scripts/score.py compute <tech> <comp> <level> <company> <appeal>` |
| Re-derive every tier from its score | `python3 scripts/score.py retier` |
| Scaffold a fresh, empty board | `python3 scripts/init.py` |
| Regenerate the synthetic demo | `python3 scripts/make_demo.py` |

## Use as a Claude Code plugin

The skills ship as a Claude Code plugin (manifest at
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json)) so you can install
them instead of copying `.claude/skills/` by hand — add this repo as a plugin
source in Claude Code and enable **`job-search-hq`**. When working *inside* the
repo the skills are already available as project skills.

Skills: `build-profile` · `ingest-cv` · `add-vacancy` · `refresh-listings` ·
`recheck-statuses` · `update-status` · `interview-prep` · `cover-letter` ·
`add-source`.

## Privacy

Your real board, profile, and CVs **never enter git** — they're gitignored and
the repo ships synthetic `*.sample` / `*.example` stand-ins. The committed
`job-search-hq.html` and the GitHub Pages demo are always baked from the sample.
See [SECURITY.md](SECURITY.md).

## Extending later (DB, auth, …)

The on-disk **shape** is the contract — both the viewer and the skills depend on
it, not on the storage. All file I/O is concentrated in `scripts/`. To swap the
JSON store for SQLite/Postgres later, rewrite those scripts as a thin DAL that
round-trips the same schema; nothing else changes.

## License

[MIT](LICENSE).
