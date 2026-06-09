---
name: cover-letter
description: >
  Use when the user wants a tailored cover letter / application note for a tracked role.
  Triggers: /cover-letter, "write a cover letter for X", "draft an application note", "write the
  'about you' blurb for this DOU posting". Generates a specific, human-sounding letter from the
  JD + CV + profile and stores it on the vacancy's coverLetter field.
---

# cover-letter

Replace the old DOU "note" with a real, tailored cover letter. Writes the `coverLetter` field
on one vacancy in `data/vacancies.json`.

## Inputs

- The vacancy — role, JD recap, `plus`/`minus`, `summary`, company.
- `profile/candidate.md` + CV digests — the candidate's voice and concrete evidence.
- Ask the user for length/format if it matters (DOU "about you" blurb ≈ 4–6 sentences; a full
  letter ≈ 3 short paragraphs). Default to the short blurb.

## Write it like a human

- **Specific, not generic.** Name the actual product/problem and one concrete reason the
  candidate fits (a real project or result from the CV). A reader should be unable to paste it
  into another application unchanged.
- **No AI tells / clichés.** Ban: "I am excited to apply", "passion for", "leverage", "synergy",
  "fast-paced environment", "wear many hats", "I believe I would be a great fit", em-dash-stuffing,
  triads-of-three everywhere. Plain, direct sentences.
- **Honest.** Don't claim experience the profile says is a gap. Lead with real overlap.
- **The candidate's register** — match the tone in `profile/candidate.md` / their CV; not corporate.
- Open with the hook (why *this* role), middle with one piece of proof, close with a light,
  non-grovelling sign-off.

Show the draft, take one round of edits, then save.

## Persist

Write to `vacancies[i].coverLetter` (markdown/plain text). The viewer shows it in a "Cover letter"
card with copy-to-clipboard. (Legacy `note` is still read by the viewer, but write `coverLetter`.)

## Finish

```bash
python3 scripts/validate.py
python3 scripts/build.py --real
```
