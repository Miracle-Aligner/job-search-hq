"""Local server for Job Search HQ — universal auto-load + auto-save.

The HTML normally renders read-only when opened via `file://` (the JSON is
baked in). To get auto-save on every status change / note edit / "+ Add"
without the browser's file-picker friction (and without Chromium-only File
System Access), run this script. It serves the static files and exposes
`GET/PUT /api/vacancies`; the viewer detects the API and switches itself
into live auto-save mode.

Usage:
    python3 scripts/serve.py [port]    # default 8765

Routes:
    GET  /api/vacancies     → application/json  (always fresh from disk)
    PUT  /api/vacancies     → atomic-write data/vacancies.json + re-bake offline snapshot
    GET  /                  → 302 to /job-search-hq.html
    GET  /<path>            → static file from project root

Stops on Ctrl-C. No third-party deps.
"""
from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import shutil
import socketserver
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "data" / "vacancies.json"
HTML_PATH = ROOT / "job-search-hq.html"
# Real data is baked into a GITIGNORED local viewer, never the committed HTML
# (which always ships the sample). In api mode the page reads live data from
# /api/vacancies anyway; this file is just an offline file:// snapshot.
LOCAL_HTML = ROOT / "job-search-hq.local.html"

# Reuse the bake/validate steps on every PUT so the offline snapshot stays in
# sync and we never write a malformed board.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake import main as bake_main  # noqa: E402
from board import normalize  # noqa: E402
from validate import validate_document  # noqa: E402

DEFAULT_PORT = 8765
ENTRY_PATH = "/job-search-hq.html"
API_PATH = "/api/vacancies"


def _etag(body: bytes) -> str:
    """Content hash for optimistic concurrency (GET sends it, PUT checks If-Match)."""
    return '"' + hashlib.sha1(body).hexdigest()[:16] + '"'


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt: str, *args) -> None:  # type: ignore[override]
        # One-line, status-aware. Skip the noisy default format.
        status = args[1] if len(args) > 1 else ""
        sys.stderr.write(f"  {self.command:<4} {self.path}  →  {status}\n")

    def do_GET(self) -> None:  # noqa: N802 — required name from base class
        if self.path == "/":
            self.send_response(302)
            self.send_header("Location", ENTRY_PATH)
            self.end_headers()
            return
        if self.path == API_PATH:
            self._serve_json()
            return
        super().do_GET()

    def do_PUT(self) -> None:  # noqa: N802
        if self.path != API_PATH:
            self.send_error(404)
            return
        try:
            body = self._read_json_body()
        except ValueError as e:
            self.send_error(400, str(e))
            return
        try:
            doc = normalize(body)
        except ValueError as e:
            self.send_error(400, str(e))
            return
        errors, _ = validate_document(doc)
        if errors:
            self.send_error(400, "schema validation failed: " + "; ".join(errors[:3]))
            return
        if_match = self.headers.get("If-Match")
        if if_match:
            try:
                current = _etag(JSON_PATH.read_bytes())
            except FileNotFoundError:
                current = None
            if current is not None and if_match != current:
                self.send_error(409, "board changed on disk since you loaded it; reload to merge")
                return
        self._atomic_write(doc)
        self._rebake_local()
        self.send_response(204)
        self.send_header("ETag", _etag(JSON_PATH.read_bytes()))
        self.end_headers()

    # ----- helpers -----

    def _rebake_local(self) -> None:
        """Bake REAL data into the gitignored offline snapshot only — never the
        committed job-search-hq.html. Seeds the snapshot from the committed HTML
        on first write so the data block has somewhere to land. Best-effort."""
        try:
            if not LOCAL_HTML.exists():
                shutil.copyfile(HTML_PATH, LOCAL_HTML)
            bake_main(["--src", str(JSON_PATH), "--out", str(LOCAL_HTML), "--local"])
        except Exception as e:  # noqa: BLE001 — best-effort
            sys.stderr.write(f"  local re-bake failed after write: {e}\n")

    def _serve_json(self) -> None:
        try:
            body = JSON_PATH.read_bytes()
        except FileNotFoundError:
            self.send_error(404, "data/vacancies.json missing")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("ETag", _etag(body))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> object:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            raise ValueError("missing body")
        raw = self.rfile.read(length)
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValueError(f"invalid JSON: {e}") from e

    def _atomic_write(self, doc: dict) -> None:
        tmp = JSON_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        tmp.replace(JSON_PATH)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "port", type=int, nargs="?", default=DEFAULT_PORT,
        help=f"port to listen on (default: {DEFAULT_PORT})",
    )
    args = parser.parse_args(argv)

    with socketserver.TCPServer(("127.0.0.1", args.port), Handler) as httpd:
        print(f"Job Search HQ → http://127.0.0.1:{args.port}{ENTRY_PATH}")
        print("ctrl-c to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
