"""Spring gripper model used for offline grip sessions."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from grip_coach.controller import PROFILES

class SpringGripper:
    def __init__(self, contact_deg=16, stiffness=1.1):
        self.contact_deg = contact_deg
        self.stiffness = stiffness

    def force(self, angle):
        return round(max(0.0, (angle - self.contact_deg) * self.stiffness), 3)

def sweep(profile_name, gripper=None, step=3):
    gripper = gripper or SpringGripper()
    profile = PROFILES[profile_name]
    samples = []
    for angle in range(0, 110, step):
        value = gripper.force(angle)
        samples.append((angle, value))
        if value >= profile["target_n"] * 1.05:
            break
    return samples

def hold_trace(profile_name, close_angle, mode="steady", gripper=None):
    gripper = gripper or SpringGripper()
    profile = PROFILES[profile_name]
    base = gripper.force(close_angle)
    total = profile["hold_ms"] + 1200
    trace = []
    for ms in range(0, total + 1, 50):
        frac = ms / float(total)
        value = base
        if mode == "creep" and frac > 0.0:
            value += frac * (profile["band_n"] + profile["creep_n"]) * 2.2
        elif mode == "slip" and frac > 0.25:
            value -= (frac - 0.25) * profile["band_n"] * 5.0
        elif mode == "overforce" and frac > 0.2:
            value = profile["target_n"] + profile["band_n"] + profile["creep_n"] * 3.0
        elif mode == "steady":
            value += 0.2 * profile["band_n"] * (1 if (ms // 50) % 2 else -1)
        trace.append((ms, round(value, 3)))
    return trace
