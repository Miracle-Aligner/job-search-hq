# Security policy

## Reporting a vulnerability

Please report security issues privately via **GitHub Security Advisories**
("Report a vulnerability" on the Security tab) rather than a public issue.
If that's unavailable, open an issue titled `security:` with no sensitive
details and ask for a private channel.

## Threat model

This is a **single-user, local-first** tool. There is no hosted backend, no
auth, no multi-tenant data. The two things worth stating explicitly:

### 1. No real personal data in the repository

Your real board, profile, and CVs are **gitignored** and never committed
(`data/vacancies.json`, `profile/candidate.md`, `profile/profile.json`,
`profile/cv/*`, `config/*.local.json`). The repo ships synthetic `*.sample` /
`*.example` files. The committed `job-search-hq.html` and the GitHub Pages demo
are always baked from the **sample**, never your real data — `serve.py` writes
real data only into the gitignored `job-search-hq.local.html`. CI fails the
Pages build if any gitignored/PII pattern appears in the artifact.

If you fork this, keep that invariant: **never commit anything under the
gitignored data/profile/CV paths.**

### 2. Client-side rendering of untrusted text

Vacancy fields (company, role, summary, notes, links, …) often come from
third-party job pages. The viewer escapes untrusted text before inserting it
into the DOM and sanitizes link hrefs (only `http(s)`/`mailto` are honored;
`javascript:` and other schemes are neutralized). One field, `statusDetail`,
is intentionally allowed a small, fixed set of formatting tags; everything else
is treated as plain text.

`serve.py` binds to `127.0.0.1` only and validates every `PUT` against the
schema before writing. Don't expose it to a public interface.

## Supported versions

This is a personal tool; the latest `main` is the supported version.
