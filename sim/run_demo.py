"""Run simulated grip sessions for every force profile."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grip_coach.controller import PROFILES, HoldMonitor, calibrate
from sim.hub_sim import SpringGripper, hold_trace, sweep

FAULTS = ("pass", "slip", "creep", "overforce")

def run_session(profile_name, mode="steady", gripper=None):
    gripper = gripper or SpringGripper()
    calibration = calibrate(profile_name, sweep(profile_name, gripper))
    monitor = HoldMonitor(profile_name)
    outcome = "timeout"
    for ms, force in hold_trace(profile_name, calibration.close_angle, mode, gripper):
        outcome = monitor.update(force, ms)
        if monitor.fault or outcome in FAULTS:
            break
    return calibration, monitor.report(outcome)

if __name__ == "__main__":
    for name in PROFILES:
        parts = []
        for mode in ("steady", "slip", "creep", "overforce"):
            calibration, report = run_session(name, mode, SpringGripper())
            parts.append(mode + "=" + report["outcome"] + ":" + str(report["score"]))
        print(name, "angle", calibrate(name, sweep(name, SpringGripper())).close_angle, " ".join(parts))
