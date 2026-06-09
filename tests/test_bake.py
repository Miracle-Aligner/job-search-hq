import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import bake  # noqa: E402

COMMITTED_HTML = ROOT / "job-search-hq.html"
SAMPLE = ROOT / "data" / "vacancies.sample.json"


class Bake(unittest.TestCase):
    def _bake_into_copy(self, base_html: str) -> str:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.html"
            out.write_text(base_html)
            rc = bake.main(["--src", str(SAMPLE), "--out", str(out)])
            self.assertEqual(rc, 0)
            return out.read_text()

    def test_no_drift(self):
        """The committed HTML must already be the sample bake (CI gate)."""
        before = COMMITTED_HTML.read_text()
        after = self._bake_into_copy(before)
        self.assertEqual(after, before, "job-search-hq.html drifted — run `python3 scripts/build.py`")

    def test_idempotent(self):
        once = self._bake_into_copy(COMMITTED_HTML.read_text())
        twice = self._bake_into_copy(once)
        self.assertEqual(once, twice)

    def test_blocks_present(self):
        html = COMMITTED_HTML.read_text()
        self.assertIn('id="vacancies-data"', html)
        self.assertIn('id="app-config"', html)
        self.assertIn('"schemaVersion": 2', html)


if __name__ == "__main__":
    unittest.main()
