# Data schema

The machine-readable contract is [`schema/vacancy.schema.json`](../schema/vacancy.schema.json)
(JSON Schema, draft 2020-12) — it is the source of truth and what
`scripts/validate.py` checks against. This page is the human-readable mirror.

## Envelope

```json
{ "schemaVersion": 2, "vacancies": [ /* vacancy objects */ ] }
```

| Field | Type | Notes |
| --- | --- | --- |
| `schemaVersion` | `2` | Must be exactly `2`. v1 was a bare array — run `scripts/migrate.py`. |
| `vacancies` | array | List of vacancy objects (below). |

Extra top-level keys are rejected; extra keys *inside* a vacancy/event are
allowed (forward-compatibility and user-added fields).

## Vacancy

**Required:** `id`, `co`, `role`, `url`, `platform`, `status`.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Unique across the board. |
| `co` | string | Company. |
| `role` | string | Role title. |
| `url` | string | Canonical posting URL. |
| `platform` | enum | `DOU` · `LinkedIn` · `Djinni` · `Other`. |
| `status` | enum | `to_apply` · `applied` · `hr_screen` · `tech_interview` · `final` · `offer` · `rejected` · `closed` · `watch` · `disliked`. |
| `statusDetail` | string | Free text; the one field allowed light formatting in the viewer. |
| `score` | integer \| null | 0–95 (see [rubric](rubric.md)). |
| `tier` | string | `S`/`A`/`B`/`C`/`X` — derived from `score`, never hand-set. |
| `ss` | object | Sub-scores `{tech, comp, level, company, appeal}` (numbers). Required if `score` is set. |
| `salary` / `salNum` | string / number\|null | Display string and a numeric sort key. |
| `loc` | string | Location. |
| `voice` / `isNew` | boolean | UI flags. |
| `plus` / `minus` | string[] | Assessment bullet points. |
| `summary` | string | One-line "what you'd do". |
| `note` / `coverLetter` | string | Application note / tailored cover letter. |
| `userNotes` | string | Your private notes. |
| `chat` | string | HR-chat URL. |
| `cv` | object \| null | CV tailoring — `{variant, verdict: asis\|light\|real, changes[], snippet?}`. |
| `altLinks` | array | `{platform, url, label?}` — the same role on other platforms. |
| `events` | array | Schedule events (below). |

## Event

**Required:** `kind`, `at`.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Stable event id. |
| `kind` | enum | `interview` · `take_home_due` · `follow_up` · `offer_deadline` · `other`. |
| `at` | string | ISO datetime (`YYYY-MM-DDTHH:MM`). |
| `durationMin` | integer\|null | Minutes, ≥ 0. |
| `title` | string | Display title. |
| `via` | enum | `Zoom` · `Teams` · `Meet` · `Phone` · `In-person` · `Other`. |
| `meetingUrl` | string | Join link. |
| `notes` | string | Short notes. |
| `prep` | string | Interview-prep brief (markdown), produced by `/interview-prep`. |
