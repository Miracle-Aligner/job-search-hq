import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from board import as_document  # noqa: E402
from config_util import load_config  # noqa: E402
from score import WEIGHTS  # noqa: E402
from validate import validate_document  # noqa: E402

VALID = {"id": "a", "co": "C", "role": "R", "url": "https://x", "status": "to_apply"}


class ScoringConfig(unittest.TestCase):
    def test_weights_come_from_config(self):
        axes = load_config()["scoring"]["axes"]
        self.assertEqual(WEIGHTS, {a["key"]: a["weight"] for a in axes})


class PlatformsConfig(unittest.TestCase):
    def setUp(self):
        self.names = {p["name"] for p in load_config()["platforms"]}

    def test_sample_platforms_subset_of_config(self):
        sample = json.loads((ROOT / "data" / "vacancies.sample.json").read_text())
        used = {v["platform"] for v in sample["vacancies"]}
        self.assertTrue(used <= self.names, used - self.names)

    def test_known_platform_passes(self):
        plat = next(iter(self.names))
        errors, _ = validate_document(as_document([dict(VALID, platform=plat)]))
        self.assertEqual(errors, [], errors)

    def test_unknown_platform_fails(self):
        errors, _ = validate_document(as_document([dict(VALID, platform="Telegram")]))
        self.assertTrue(any("Telegram" in e for e in errors), errors)


class SourcesConfig(unittest.TestCase):
    def test_shape(self):
        src = load_config()["sources"]
        self.assertIn("crossLink", src)
        self.assertIsInstance(src["sources"], list)
        self.assertTrue(all("name" in s and "urls" in s for s in src["sources"]))


if __name__ == "__main__":
    unittest.main()
