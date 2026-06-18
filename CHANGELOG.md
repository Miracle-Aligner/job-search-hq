# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

This file is managed by release automation; manual entries above the latest
release tag may be rewritten.

## [0.2.0](https://github.com/Miracle-Aligner/job-search-hq/compare/v0.1.0...v0.2.0) (2026-06-09)


### Features

* Board/Schedule tabs, live schedule clock, accessibility ([7a7fc7b](https://github.com/Miracle-Aligner/job-search-hq/commit/7a7fc7b7f8c57d238a2153050bd1cd0ef3e1dea9))
* config-driven scoring, platforms, and sources ([0555276](https://github.com/Miracle-Aligner/job-search-hq/commit/05552761e18bedb33087bbddbf30e4b8bab39d10))
* schema v2, config injection, governance, tests + CI ([4dc39ac](https://github.com/Miracle-Aligner/job-search-hq/commit/4dc39ac85714c53629957d176231cf90b8902d19))
* skills suite (profile, CV, status, interview prep, cover letter) + plugin ([a6c9a80](https://github.com/Miracle-Aligner/job-search-hq/commit/a6c9a807b46525ef3812562f3ff030bf1d2f565c))
* synthetic evergreen demo, GitHub Pages, favicon ([6798b33](https://github.com/Miracle-Aligner/job-search-hq/commit/6798b332b71156f03594bbf95168b759c218655e))


### Bug Fixes

* escape untrusted fields, sanitize hrefs, fix persistence, add concurrency guard ([37c09f4](https://github.com/Miracle-Aligner/job-search-hq/commit/37c09f4247e083c730d4e65ea7865f5388572af0))
* **favicon:** vertically center the HQ monogram ([e1d64d5](https://github.com/Miracle-Aligner/job-search-hq/commit/e1d64d50b4463d5d96e620a47e8c9617919d1350))
* **scoring:** weights now sum to 1.0 (max score 100) ([c9460c3](https://github.com/Miracle-Aligner/job-search-hq/commit/c9460c3b6f59704b6f5a509d7f50c51f781bdd37))

## [Unreleased]

### Added
- Open-source baseline: privacy gate, synthetic demo dataset, MIT license,
  governance docs, JSON Schema data contract, schema v2 envelope, test suite,
  and CI.
