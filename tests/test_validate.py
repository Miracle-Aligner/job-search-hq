import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from board import as_document  # noqa: E402
from validate import validate_document  # noqa: E402

VALID = {"id": "a", "co": "C", "role": "R", "url": "https://x", "platform": "DOU", "status": "to_apply"}


def doc(*vacs):
    return as_document(list(vacs))


class Happy(unittest.TestCase):
    def test_sample_dataset_valid(self):
        sample = json.loads((ROOT / "data" / "vacancies.sample.json").read_text())
        errors, _ = validate_document(sample)
        self.assertEqual(errors, [], errors)

    def test_minimal_valid(self):
        errors, _ = validate_document(doc(dict(VALID)))
        self.assertEqual(errors, [], errors)


class Sad(unittest.TestCase):
    def test_missing_required(self):
        errors, _ = validate_document(doc({"id": "a", "co": "C"}))
        self.assertTrue(errors)

    def test_bad_status(self):
        v = dict(VALID, status="bogus")
        errors, _ = validate_document(doc(v))
        self.assertTrue(any("bogus" in e for e in errors), errors)

    def test_bad_platform(self):
        v = dict(VALID, platform="Telegram")
        errors, _ = validate_document(doc(v))
        self.assertTrue(any("Telegram" in e for e in errors), errors)

    def test_duplicate_id(self):
        errors, _ = validate_document(doc(dict(VALID), dict(VALID)))
        self.assertTrue(any("duplicate" in e for e in errors), errors)

    def test_score_without_ss(self):
        v = dict(VALID, score=80)
        errors, _ = validate_document(doc(v))
        self.assertTrue(any("ss" in e for e in errors), errors)

    def test_bad_event_kind(self):
        v = dict(VALID, events=[{"kind": "lunch", "at": "2026-01-01T10:00"}])
        errors, _ = validate_document(doc(v))
        self.assertTrue(errors)

    def test_event_missing_at(self):
        v = dict(VALID, events=[{"kind": "interview"}])
        errors, _ = validate_document(doc(v))
        self.assertTrue(any("at" in e for e in errors), errors)

    def test_wrong_schema_version(self):
        errors, _ = validate_document({"schemaVersion": 1, "vacancies": []})
        self.assertTrue(errors)


class Warnings(unittest.TestCase):
    def test_tier_mismatch_warns_not_fails(self):
        v = dict(VALID, score=90, ss={"tech": 90, "comp": 90, "level": 90, "company": 90, "appeal": 90}, tier="C")
        errors, warnings = validate_document(doc(v))
        self.assertEqual(errors, [])
        self.assertTrue(warnings)


if __name__ == "__main__":
    unittest.main()
