import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grip_coach.controller import PROFILES, CalibrationError, HoldMonitor, calibrate
from sim.hub_sim import SpringGripper, hold_trace, sweep
from sim.run_demo import run_session

class IntegrationTests(unittest.TestCase):
    def test_profiles_match_config(self):
        config = json.loads((ROOT / "config" / "targets.json").read_text(encoding="utf-8"))
        self.assertEqual(config, PROFILES)

    def test_simulated_sessions_for_every_profile(self):
        for name in PROFILES:
            calibration, steady = run_session(name, "steady", SpringGripper())
            self.assertGreater(calibration.close_angle, 0)
            self.assertEqual(steady["outcome"], "pass", name)
            self.assertGreaterEqual(steady["score"], 90, name)
            for mode in ("slip", "creep", "overforce"):
                _, report = run_session(name, mode, SpringGripper())
                self.assertEqual(report["outcome"], mode, name + " " + mode)

    def test_median_filter_rejects_single_spike(self):
        samples = [(0, 0.0), (3, 0.2), (6, 0.4), (9, 25.0), (12, 1.0), (15, 1.2), (18, 1.4)]
        with self.assertRaises(CalibrationError):
            calibrate("firm", samples)
        noisy = [(i * 3, i * 3.0) for i in range(8)]
        noisy[4] = (12, 99.0)
        result = calibrate("soft", noisy)
        self.assertLess(result.close_angle, 12)

    def test_monitor_rejects_bad_inputs_and_duration(self):
        with self.assertRaises(ValueError):
            HoldMonitor("soft", duration_ms=100)
        monitor = HoldMonitor("soft")
        with self.assertRaises(ValueError):
            monitor.update(float("nan"), 0)
        with self.assertRaises(CalibrationError):
            calibrate("unknown", [(0, 0.0)] * 8)
