# Scheduling routines

Two skills are worth running regularly. One can run unattended; the other can't.

## What can run unattended

- **`/recheck-statuses`** — mostly `WebFetch`, so it works in a headless / cron run.
- **`/refresh-listings`** — needs an **interactive, logged-in browser**. The Djinni dashboard
  and LinkedIn feed are auth-gated (driven via Claude in Chrome), so it **cannot fully run
  headless**. Run it from an interactive session where you're already logged in. DOU (no auth)
  is the only part that would work unattended.

## Morning-sweep recipe

A good daily routine, run interactively:

1. **`/refresh-listings`** — pull new AI/ML roles (logged-in browser).
2. **`/recheck-statuses`** — mark dead postings `closed` (pipeline-locked statuses stay).
3. Skim the board and **`/update-status`** anything that moved; accept interview-prep prompts.

## Scheduling it

Use the **`/schedule`** skill (a cron routine) or **`/loop`** to make it recurring:

- Schedule the unattended part (`/recheck-statuses`) freely.
- For `/refresh-listings`, prefer a scheduled **reminder** over a fully headless run, since it
  needs your logged-in session. When it does run, it reads `config/sources.json` for which
  sources to sweep (and honors `enabled` / `crossLink`).

The GitHub Pages demo republishes itself daily (see `.github/workflows/pages.yml`) — that's
independent of your board and needs no action.
