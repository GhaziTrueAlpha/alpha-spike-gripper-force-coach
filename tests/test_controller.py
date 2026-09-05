import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from grip_coach.controller import CalibrationError, HoldMonitor, calibrate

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

def drive(profile, force_fn):
    monitor = HoldMonitor(profile)
    outcome = "timeout"
    for ms in range(0, monitor.duration_ms + 50, 50):
        outcome = monitor.update(force_fn(ms), ms)
        if outcome in ("pass", "slip", "creep", "overforce"):
            break
    return monitor, outcome

class HoldMonitorTests(unittest.TestCase):
    def test_steady_hold_passes_with_full_score(self):
        monitor, outcome = drive("soft", lambda ms: 8.0)
        self.assertEqual(outcome, "pass")
        self.assertEqual(monitor.report(outcome)["score"], 100)

    def test_slip_after_entering_band(self):
        _, outcome = drive("soft", lambda ms: 8.0 if ms < 500 else 5.0)
        self.assertEqual(outcome, "slip")

    def test_creep_after_entering_band(self):
        def force(ms):
            return 8.0 if ms < 400 else (9.5 if ms < 800 else 11.0)
        _, outcome = drive("soft", force)
        self.assertEqual(outcome, "creep")

    def test_overforce_spike_is_penalized(self):
        monitor, outcome = drive("medium", lambda ms: 18.0 if ms < 300 else 30.0)
        self.assertEqual(outcome, "overforce")
        report = monitor.report(outcome)
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["outcome"], "overforce")
