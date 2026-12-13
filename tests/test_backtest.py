"""Unit tests for the separation-study maths (no network, no key)."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "backtest", Path(__file__).resolve().parent.parent / "scripts" / "backtest.py")
backtest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backtest)


class TestAuc(unittest.TestCase):
    def test_perfect_separation(self):
        self.assertEqual(backtest.auc([50, 60], [10, 20]), 1.0)

    def test_no_separation(self):
        self.assertEqual(backtest.auc([10, 20], [50, 60]), 0.0)

    def test_ties_count_half(self):
        self.assertEqual(backtest.auc([30], [30]), 0.5)
        self.assertEqual(backtest.auc([35, 55], [32, 40]), 0.75)

    def test_labelled_rugs_are_unique_mints(self):
        mints = [m for m, _ in backtest.RUGS]
        self.assertEqual(len(mints), len(set(mints)))
        self.assertGreaterEqual(len(mints), 10)


if __name__ == "__main__":
    unittest.main()
