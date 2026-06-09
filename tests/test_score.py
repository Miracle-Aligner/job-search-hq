import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from score import WEIGHTS, compute_score, compute_tier  # noqa: E402


class ScoreMath(unittest.TestCase):
    def test_weights_are_the_rubric_defaults(self):
        # Preserved as-is. They sum to 0.95, so the max attainable score is 95.
        self.assertEqual(
            WEIGHTS,
            {"tech": 0.35, "comp": 0.20, "level": 0.15, "company": 0.15, "appeal": 0.10},
        )
        self.assertAlmostEqual(sum(WEIGHTS.values()), 0.95, places=9)

    def test_bounds(self):
        self.assertEqual(compute_score(0, 0, 0, 0, 0), 0)
        self.assertEqual(compute_score(100, 100, 100, 100, 100), 95)

    def test_matches_weighted_sum(self):
        expected = round(90 * .35 + 78 * .2 + 82 * .15 + 90 * .15 + 86 * .1)
        self.assertEqual(compute_score(90, 78, 82, 90, 86), expected)

    def test_tech_is_heaviest(self):
        hi_tech = compute_score(100, 0, 0, 0, 0)
        hi_appeal = compute_score(0, 0, 0, 0, 100)
        self.assertGreater(hi_tech, hi_appeal)

    def test_risk_clamped(self):
        base = compute_score(80, 80, 80, 80, 80)
        self.assertEqual(compute_score(80, 80, 80, 80, 80, risk=10), base + 5)
        self.assertEqual(compute_score(80, 80, 80, 80, 80, risk=-10), base - 5)
        self.assertEqual(compute_score(80, 80, 80, 80, 80, risk=3), base + 3)


class Tier(unittest.TestCase):
    def test_thresholds(self):
        cases = {85: "S", 90: "S", 84: "A", 75: "A", 74: "B", 65: "B",
                 64: "C", 55: "C", 54: "X", 0: "X"}
        for score, tier in cases.items():
            self.assertEqual(compute_tier(score), tier, f"score {score}")


if __name__ == "__main__":
    unittest.main()
