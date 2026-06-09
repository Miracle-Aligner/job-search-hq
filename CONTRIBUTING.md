# Contributing

Thanks for taking a look! This is a small, dependency-free project — it should
be easy to hack on.

## Setup

There's nothing to install. The scripts are Python **stdlib only** (Python 3.10+).

```bash
python3 scripts/serve.py                # run the app
python3 -m unittest discover -s tests   # run the test suite
python3 scripts/build.py                # validate sample + re-bake the demo viewer
```

## Ground rules

- **Zero runtime dependencies.** No pip installs, no CDN-required JS, no build
  step. Dev/test/CI tooling may add dependencies, but they must be dev-only and
  declared.
- **Single-file portability stays.** `job-search-hq.html` must keep rendering
  over `file://` with no external fetch. Assets are inlined (favicon as a
  data-URI).
- **One source of truth per concern.** Data → `data/`. Config → `config/`.
  Schema → `schema/vacancy.schema.json`. Don't duplicate constants across
  Python/JS/CSS — `bake.py` injects config into the HTML so the UI can't drift.
- **Never commit real data.** Anything under the gitignored data/profile/CV
  paths stays local. Work against the `*.sample` / `*.example` files.
- **Always `python3 scripts/build.py` after editing data**, so the embedded
  block in the HTML never drifts. CI enforces this.

## Commits & PRs

- Use **[Conventional Commits](https://www.conventionalcommits.org/)**
  (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, …). Release
  automation derives the version and changelog from them.
- Keep PRs focused. Make sure `python3 -m unittest discover -s tests` and
  `python3 scripts/validate.py data/vacancies.sample.json` pass.
- No AI-attribution lines in commit messages.

## Pre-commit hook (recommended)

Install the bundled hook so commits can't drift the embedded HTML block or land
with failing tests:

```bash
git config core.hooksPath scripts/hooks
```

On a public GitHub repo, also enable **branch protection** on `main`: require the
`CI` check to pass and require PRs — the `release-please` flow expects merges to
land via PR.

## Tests

The suite is stdlib `unittest` under [`tests/`](tests/). Add a test when you
change scoring math, the bake/validate/migrate scripts, or the schema.
