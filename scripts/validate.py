"""Validate data/vacancies.json.

Checks (hard failures → exit 1):
  - JSON parses
  - Top level is a list
  - Each entry has the required fields
  - `status` and `platform` are from the allowed set
  - `id` is unique across entries
  - If `score` is set, `ss` (the per-axis sub-scores) must also be present

Warnings (do not fail the build):
  - `tier` doesn't match `compute_tier(score)` per docs/rubric.md
  - Entries with no `score` and no `ss` (acceptable but unusual)

Run after any manual edit, and inside skills before re-baking the HTML.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "vacancies.json"

REQUIRED_FIELDS = {"id", "co", "role", "url", "platform", "status"}
VALID_STATUSES = {
    "to_apply", "applied", "hr_screen", "tech_interview", "final",
    "offer", "rejected", "closed", "watch", "disliked",
}
VALID_PLATFORMS = {"DOU", "LinkedIn", "Djinni", "Other"}
VALID_ALTLINK_PLATFORMS = {"DOU", "LinkedIn", "Djinni", "Company", "Indeed", "Other"}
VALID_EVENT_KINDS = {"interview", "take_home_due", "follow_up", "offer_deadline", "other"}
VALID_VIA = {"Zoom", "Teams", "Meet", "Phone", "In-person", "Other"}


def _compute_tier(score: int) -> str:
    # Kept in sync with scripts/score.py — the rubric lives in docs/rubric.md.
    for tier, threshold in (("S", 85), ("A", 75), ("B", 65), ("C", 55)):
        if score >= threshold:
            return tier
    return "X"


def main() -> int:
    if not JSON_PATH.exists():
        print(f"error: {JSON_PATH} not found", file=sys.stderr)
        return 1
    try:
        data = json.loads(JSON_PATH.read_text())
    except json.JSONDecodeError as e:
        print(f"FAIL: JSON does not parse: {e}", file=sys.stderr)
        return 1
    if not isinstance(data, list):
        print("FAIL: top level is not a list", file=sys.stderr)
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()

    for i, v in enumerate(data):
        loc = f"entry[{i}] id={v.get('id', '?')!r}"
        missing = REQUIRED_FIELDS - v.keys()
        if missing:
            errors.append(f"{loc}: missing required fields {sorted(missing)}")
        vid = v.get("id")
        if vid in seen_ids:
            errors.append(f"{loc}: duplicate id")
        seen_ids.add(vid)
        if v.get("status") not in VALID_STATUSES:
            errors.append(f"{loc}: invalid status {v.get('status')!r}")
        if v.get("platform") not in VALID_PLATFORMS:
            errors.append(f"{loc}: invalid platform {v.get('platform')!r}")
        if v.get("score") is not None and "ss" not in v:
            errors.append(f"{loc}: has `score` but no `ss` sub-scores")
        for j, a in enumerate(v.get("altLinks") or []):
            if a.get("platform") not in VALID_ALTLINK_PLATFORMS:
                errors.append(f"{loc}.altLinks[{j}]: invalid platform {a.get('platform')!r}")
            if not a.get("url"):
                errors.append(f"{loc}.altLinks[{j}]: missing url")

        events = v.get("events")
        if events is not None:
            if not isinstance(events, list):
                errors.append(f"{loc}.events: expected list, got {type(events).__name__}")
            else:
                for j, ev in enumerate(events):
                    eloc = f"{loc}.events[{j}]"
                    if not isinstance(ev, dict):
                        errors.append(f"{eloc}: not an object")
                        continue
                    at = ev.get("at")
                    if not at:
                        errors.append(f"{eloc}: missing 'at'")
                    else:
                        try:
                            datetime.fromisoformat(at)
                        except (TypeError, ValueError) as e:
                            errors.append(f"{eloc}: invalid 'at' {at!r}: {e}")
                    kind = ev.get("kind")
                    if not kind:
                        errors.append(f"{eloc}: missing 'kind'")
                    elif kind not in VALID_EVENT_KINDS:
                        errors.append(
                            f"{eloc}: invalid kind {kind!r}; allowed: {sorted(VALID_EVENT_KINDS)}"
                        )
                    via = ev.get("via")
                    if via and via not in VALID_VIA:
                        errors.append(
                            f"{eloc}: invalid via {via!r}; allowed: {sorted(VALID_VIA)}"
                        )
                    dur = ev.get("durationMin")
                    if dur is not None and (not isinstance(dur, int) or dur < 0):
                        errors.append(f"{eloc}: durationMin must be a non-negative int")
                    url = ev.get("meetingUrl")
                    if url is not None and not isinstance(url, str):
                        errors.append(f"{eloc}: meetingUrl must be a string")

        # Warning: tier ↔ score consistency
        score = v.get("score")
        tier = v.get("tier")
        if score is not None and tier:
            expected = _compute_tier(score)
            if tier != expected:
                warnings.append(
                    f"{loc}: tier={tier!r} but score={score} → expected {expected!r} "
                    "(run `python3 scripts/score.py retier` to fix)"
                )

    if errors:
        for e in errors:
            print("FAIL:", e, file=sys.stderr)
    for w in warnings:
        print("warn:", w)

    if errors:
        return 1
    print(f"OK: {len(data)} entries, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
