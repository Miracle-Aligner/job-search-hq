---
name: build-profile
description: >
  Use when the user wants to create or refresh their candidate profile for Job Search HQ.
  Triggers: /build-profile, "build my profile", "set up my profile", "generate my candidate
  profile", "update my profile from my CV / LinkedIn". Produces profile/candidate.md (prose,
  read by the assessment skills) and profile/profile.json (structured) — either by parsing
  existing materials (CV, LinkedIn, an old profile) or by a short interview.
---

# build-profile

Two outputs, gitignored, mirroring the committed examples:

- **`profile/candidate.md`** — prose, the shape of `profile/candidate.example.md`
  (Strengths · Gaps · Languages · CV variants). Assessment skills `Read` this at scoring time.
- **`profile/profile.json`** — structured, the shape of `profile/profile.example.json`
  (name, title, experienceYears, education, targetRole, targetComp, location, strengths,
  gaps, languages, cvVariants).

## Pick a mode

**Mode A — parse existing materials (preferred).** If the user has a CV (run `/ingest-cv`
first or point at `profile/cv/`), a LinkedIn export/URL, or an old profile, read those and
synthesize. Don't interrogate them for facts already on the page.

**Mode B — interview.** Otherwise ask a *short* set of questions (don't exhaust them):
1. Target role(s) and seniority.
2. Core strengths — the 4–6 things they're genuinely strong at.
3. Honest gaps — what they'd be stretched or rejected on.
4. Comp expectations (currency, monthly band) and location/timezone/relocation.
5. Languages + levels.
6. CV variants they keep (e.g. a backend/LLM CV vs a voice CV).

## Synthesize

- Be **concise and honest** — gaps are as useful as strengths (they drive accurate `level`/`tech`
  scoring and gap-defense in interview prep). Don't inflate.
- Keep `candidate.md` skimmable: bullet lists, no fluff.
- `cvVariants[]` entries reference files under `profile/cv/` (see `/ingest-cv`).

## Finish

Write both files (never overwrite without confirming if they already exist — offer to merge).
Then tell the user they're ready to score roles (`/add-vacancy`) and that the files are local
(gitignored). No bake needed — the profile isn't part of the board.
