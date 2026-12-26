import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "broadlink_rf_blinds"))
from motion import plan


class TestMotion(unittest.TestCase):
    def test_open(self):
        m = plan(0, 50, 20, 24, .4)
        self.assertAlmostEqual(m.duration - m.brake, 9.6)
        self.assertEqual(m.at(4), 20)
        self.assertEqual(m.at(14), 50)

    def test_close(self):
        m = plan(100, 50, 20, 24, .4)
        self.assertAlmostEqual(m.duration - m.brake, 11.6)
        self.assertEqual(m.at(6), 75)

    def test_unknown(self):
        self.assertIsNone(plan(None, 0, 20, 24, .4).at(2))
        with self.assertRaises(ValueError):
            plan(None, 50, 20, 24, .4)

    def test_reference(self):
        self.assertEqual(plan(50, 100, 20, 24, .4).duration, 20)
        self.assertEqual(plan(50, 0, 20, 24, .4).brake, 0)

    def test_noop(self):
        self.assertIsNone(plan(50, 50, 20, 24, .4))

    def test_ranges(self):
        for t in (-1, 101, 51, float("nan")):
            with self.assertRaises(ValueError):
                plan(50, t, 20, 24, .4)
        for t in range(2, 99):
            self.assertAlmostEqual(plan(0, t, 20, 24, 0).at(25), t)
