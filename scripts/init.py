"""Scaffold a fresh, private working state from the committed examples.

Creates these (only if missing — existing files are never overwritten):

    data/vacancies.json     an empty v2 board
    profile/candidate.md    copied from profile/candidate.example.md
    profile/profile.json    copied from profile/profile.example.json

All three are gitignored, so your real data stays local. Idempotent.

Usage:
    python3 scripts/init.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

from board import as_document, save_board

ROOT = Path(__file__).resolve().parent.parent


def _ensure(path: Path, make) -> None:
    if path.exists():
        print(f"  • {path.relative_to(ROOT)} already exists — left as-is")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    make(path)
    print(f"  ✓ created {path.relative_to(ROOT)}")


def main(argv: list[str] | None = None) -> int:
    print("Scaffolding your private working files (nothing existing is overwritten):")
    _ensure(ROOT / "data" / "vacancies.json", lambda p: save_board(as_document([]), p))
    _ensure(ROOT / "profile" / "candidate.md",
            lambda p: shutil.copyfile(ROOT / "profile" / "candidate.example.md", p))
    _ensure(ROOT / "profile" / "profile.json",
            lambda p: shutil.copyfile(ROOT / "profile" / "profile.example.json", p))
    print("\nNext:")
    print("  • edit profile/candidate.md (or run /build-profile)")
    print("  • python3 scripts/serve.py  →  http://127.0.0.1:8765/job-search-hq.html")
    print("  • /add-vacancy <url>  to start filling the board")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
