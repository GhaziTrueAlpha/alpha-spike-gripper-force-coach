import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from grip_coach.controller import CalibrationError, calibrate

class CalibrationTests(unittest.TestCase):
    def test_interpolates_close_angle(self):
        samples = [(0, 0.0), (5, 1.0), (10, 2.0), (15, 5.0), (20, 12.0), (25, 18.0)]
        result = calibrate("soft", samples)
        self.assertEqual(result.profile, "soft")
        self.assertEqual(result.close_angle, 17)
        self.assertEqual(result.target_force, 8.0)

    def test_rejects_short_sample_list(self):
        with self.assertRaises(CalibrationError):
            calibrate("soft", [(0, 0.0), (10, 4.0)])

    def test_rejects_unreachable_target(self):
        samples = [(0, 0.0), (5, 0.5), (10, 1.0), (15, 1.5), (20, 2.0), (25, 2.5)]
        with self.assertRaises(CalibrationError):
            calibrate("firm", samples)
