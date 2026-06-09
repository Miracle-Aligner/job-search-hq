import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import migrate  # noqa: E402
from board import SCHEMA_VERSION, vacancies_of  # noqa: E402


class Migrate(unittest.TestCase):
    def _write(self, d, obj):
        p = Path(d) / "board.json"
        p.write_text(json.dumps(obj))
        return p

    def test_v1_array_to_v2_envelope(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, [{"id": "a"}, {"id": "b"}])
            migrate.migrate_file(p)
            doc = json.loads(p.read_text())
            self.assertEqual(doc["schemaVersion"], SCHEMA_VERSION)
            self.assertEqual(vacancies_of(doc), [{"id": "a"}, {"id": "b"}])

    def test_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, [{"id": "a"}])
            migrate.migrate_file(p)
            first = p.read_text()
            migrate.migrate_file(p)
            self.assertEqual(p.read_text(), first)

    def test_preserves_existing_v2(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, {"schemaVersion": 2, "vacancies": [{"id": "z"}]})
            migrate.migrate_file(p)
            doc = json.loads(p.read_text())
            self.assertEqual(vacancies_of(doc), [{"id": "z"}])

    def test_note_renamed_to_cover_letter(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, [{"id": "a", "note": "hi"}])
            migrate.migrate_file(p)
            v = vacancies_of(json.loads(p.read_text()))[0]
            self.assertEqual(v.get("coverLetter"), "hi")
            self.assertNotIn("note", v)

    def test_existing_cover_letter_not_clobbered(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._write(d, [{"id": "a", "note": "old", "coverLetter": "keep"}])
            migrate.migrate_file(p)
            v = vacancies_of(json.loads(p.read_text()))[0]
            self.assertEqual(v["coverLetter"], "keep")


if __name__ == "__main__":
    unittest.main()
