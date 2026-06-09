---
name: interview-prep
description: >
  Use when the user wants to prepare for an interview tracked in Job Search HQ. Triggers:
  /interview-prep, "prep me for the X interview", "interview prep for <company>", "help me get
  ready for my final round", or accepting the prompt offered by /update-status when an interview
  is scheduled. Researches the company live and builds one brief with everything needed to pass,
  tailored to the candidate's profile + CV and the JD, and stores it on the event (events[].prep).
---

# interview-prep

Produce **one self-contained brief** that gives the candidate everything to walk in prepared.
Invoked standalone (`/interview-prep <id> [eventId]`) or from `/update-status` when an
interview is scheduled.

## Inputs (read these first)

- The vacancy in `data/vacancies.json` — role, JD recap (`summary`, `plus`, `minus`), `score`/`ss`,
  `statusDetail`, the target `event` (stage, time, via, interviewer if noted).
- `profile/candidate.md` + `profile/profile.json` — strengths, **gaps**, comp/level targets.
- The CV digests (`/ingest-cv`) — concrete projects, metrics, evidence to cite.
- **Live research** — `WebSearch` + `WebFetch` the company: what they do, product, stage/funding,
  recent news (last ~6 months), tech signals, Glassdoor-style interview-format hints. Cite nothing
  you didn't actually find; mark unknowns as unknown.

## The brief (markdown → events[].prep)

Tailor depth to the stage (HR screen = light; tech/final = deep). Cover:

1. **Company snapshot** — what they do, product, stage/size, 2–3 recent developments.
2. **Role & JD recap** — the 3–5 things this role actually needs; how the candidate maps.
3. **Stage & format** — what this round is (recruiter / tech / system design / final), who's on it
   if known, likely structure and length.
4. **Likely questions** — behavioral + technical, tailored to the JD stack *and* the candidate's
   gaps. Make them specific to this company/role, not generic.
5. **Strong talking points** — mapped to concrete CV evidence (project, metric, outcome).
6. **Gap defense** — for each real gap (from the profile), an honest, confident framing.
7. **Smart questions to ask them** — sharp, role/company-specific.
8. **Comp & level context** — the candidate's target band vs this role; a negotiation anchor.
9. **Logistics** — date/time, via, meeting URL, what to have open.

Keep it tight and skimmable (headers + bullets). It's a cheat-sheet, not an essay.

## Persist

Write the markdown to the target event's **`prep`** field in `data/vacancies.json`
(`vacancies[i].events[j].prep`). If no specific event, attach to the soonest upcoming
interview-kind event, or create a follow-up event to hold it and say so.

**Idempotent:** if `prep` already exists on that event, show the user a diff/summary and ask
whether to **refresh** (regenerate with newer research) or keep — don't silently duplicate.

The viewer renders `prep` as a collapsible "Interview prep" block on the card with copy-to-clipboard.

## Finish

```bash
python3 scripts/validate.py
python3 scripts/build.py --real
```
