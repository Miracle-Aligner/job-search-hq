---
name: add-source
description: >
  Use when the user wants to add, edit, disable, or remove a job-listing source that
  /refresh-listings sweeps. Triggers: /add-source, "add a source", "also pull from <site>",
  "stop pulling from LinkedIn", "I only want DOU", "just parse these links for me". Edits
  config/sources.json (the source list, crossLink toggle, title-noise regex) — selectors stay
  in the refresh-listings skill.
---

# add-source

`config/sources.json` is the single source of truth for where `/refresh-listings` looks. This
skill edits it; no skill-prose changes needed.

## Add / edit a source

Append or modify an entry in `sources[]`:

```json
{
  "name": "Indeed",
  "platform": "Indeed",
  "auth": false,
  "enabled": true,
  "urls": ["https://www.indeed.com/q-ai-engineer-jobs.html"],
  "filters": { "categories": [], "expRange": [] }
}
```

- `enabled: false` keeps the config but skips it on a sweep.
- `auth: true` means it needs the user's logged-in session in Claude in Chrome.
- If the platform is new, also add it to `config/platforms.json` (see the platform note in the
  README) so cards/filter colour-code it.
- **Selectors are NOT config** — they rot. `/refresh-listings` adapts selectors at runtime; only
  stable bits (URLs, auth, filters, title-noise) live here.

## "Just give me links to parse" (no sources at all)

If the user would rather hand you a list of job URLs than configure sweeps, **don't use
`/refresh-listings` or sources at all** — pass the links straight to `/add-vacancy` (bulk mode).
Sources config is only for recurring sweeps. You can also set `crossLink: false` (below) to keep
the board to exactly the links given, with no alt-source lookup.

## Toggles

- **`crossLink`** (top level, default `true`): when `false`, `/add-vacancy` skips the
  "find the same role on other platforms" step and won't populate `altLinks`. Set `false` if the
  user wants only the exact links they provide.
- **`titleNoise`**: the case-insensitive regex of titles to drop before assessment. Edit to tune.

## Finish

No bake needed — `sources.json` is read by the skills, not the viewer. Confirm the change and
run `python3 scripts/validate.py data/vacancies.sample.json` only if you also touched platforms.
