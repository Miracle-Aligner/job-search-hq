"""Validate a board, then bake it into the viewer — one step.

By default this builds the COMMITTED demo artifact (sample → job-search-hq.html)
so the tracked HTML never carries real data:

    python3 scripts/build.py

Build the gitignored local viewer from your REAL data (config overrides applied):

    python3 scripts/build.py --real

Or target anything explicitly:

    python3 scripts/build.py --src data/vacancies.json --out job-search-hq.local.html --local
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import bake as _bake
import validate as _validate

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "vacancies.sample.json"
REAL = ROOT / "data" / "vacancies.json"
COMMITTED_HTML = ROOT / "job-search-hq.html"
LOCAL_HTML = ROOT / "job-search-hq.local.html"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--real", action="store_true",
                        help="build the gitignored local viewer from real data")
    parser.add_argument("--src", help="board file to bake in")
    parser.add_argument("--out", help="HTML file to write")
    parser.add_argument("--local", action="store_true",
                        help="merge config/*.local.json overrides into the baked config")
    args = parser.parse_args(argv)

    if args.real:
        src = args.src or str(REAL)
        out = args.out or str(LOCAL_HTML)
        local = True
    else:
        src = args.src or str(SAMPLE)
        out = args.out or str(COMMITTED_HTML)
        local = args.local

    # Seed a missing output (e.g. the local snapshot) from the committed template
    # so bake has a sentinel block to replace.
    if not Path(out).exists() and COMMITTED_HTML.exists() and Path(out) != COMMITTED_HTML:
        shutil.copyfile(COMMITTED_HTML, out)

    rc = _validate.main([src])
    if rc:
        return rc
    bake_args = ["--src", src, "--out", out] + (["--local"] if local else [])
    return _bake.main(bake_args)


if __name__ == "__main__":
    raise SystemExit(main())
