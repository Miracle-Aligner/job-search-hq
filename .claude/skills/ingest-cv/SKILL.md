---
name: ingest-cv
description: >
  Use when the user wants to import a CV/résumé into Job Search HQ so it can drive scoring and
  CV-tailoring. Triggers: /ingest-cv, "ingest my CV", "parse my resume", "import my CV",
  "read my CV in profile/cv". Parses PDF/DOCX/Markdown CV files in profile/cv/ (gitignored) into
  structured CV data linked from profile/profile.json.
---

# ingest-cv

Turn a real CV file into structured data the assessment skills can use.

## Input

CV files live in **`profile/cv/`** (gitignored; only `.gitkeep` + `example-cv.md` are tracked).
The user drops `Backend-CV.pdf`, `Voice-CV.docx`, etc. there. If the folder is empty, ask them
to add a file (or point you at a path) first.

## Parse

- **PDF** → use the **pdf** skill to extract text (and OCR if scanned).
- **DOCX** → use the **docx** skill.
- **Markdown / txt** → read directly.

Extract: summary line, experience (company, title, dates, 2–4 impact bullets each), education,
skills/stack, and anything that maps to a profile axis (years, seniority signals).

## Link it

For each CV, add/update an entry in `profile/profile.json` `cvVariants[]`:

```json
{ "key": "VOICE", "label": "ASR/TTS / voice-bot roles", "file": "profile/cv/Voice-CV.pdf" }
```

Keep a concise structured digest per variant (don't dump the whole CV) so assessment skills can
reference concrete evidence (projects, metrics) when scoring `tech`/`level` and when tailoring.

## How assessment uses it

`/add-vacancy` and `/cover-letter` read `profile/candidate.md` **and** the CV digests to:
- score `tech`/`level` against real evidence, not just self-reported strengths;
- pick the right CV `variant` and propose concrete, evidence-backed `changes`.

`scripts/score.py` stays pure rubric math — CV influence lives in the skill's judgement, not
the script.

## Finish

Save `profile/profile.json` (gitignored). Confirm which variants are now available.
