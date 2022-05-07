"""Grip calibration logic for SPIKE Prime."""
from dataclasses import dataclass

PROFILES = {
    "soft": {"target_n": 8.0, "band_n": 1.2, "hold_ms": 1600, "creep_n": 1.0, "max_duty": 35},
    "medium": {"target_n": 18.0, "band_n": 2.2, "hold_ms": 2000, "creep_n": 1.8, "max_duty": 55},
    "firm": {"target_n": 30.0, "band_n": 3.0, "hold_ms": 1800, "creep_n": 2.5, "max_duty": 75},
}

class CalibrationError(ValueError):
    pass

@dataclass
class Calibration:
    profile: str
    close_angle: int
    safe_duty: int
    target_force: float
    overshoot: float

def calibrate(profile_name, samples, min_samples=6):
    p = PROFILES[profile_name]
    pts = [(int(a), float(f)) for a, f in samples if float(f) >= 0.0]
    if len(pts) < min_samples:
        raise CalibrationError("need at least " + str(min_samples) + " valid samples")
    target = p["target_n"]
    for i, (angle, force) in enumerate(pts):
        if force >= target * 0.9:
            if i == 0:
                close_angle = angle
            else:
                lo_a, lo_f = pts[i - 1]
                span = max(1e-6, force - lo_f)
                ratio = max(0.0, min(1.0, (target - lo_f) / span))
                close_angle = int(round(lo_a + ratio * (angle - lo_a)))
            safe = int(round(p["max_duty"] * 0.65))
            return Calibration(profile_name, max(0, close_angle), max(18, safe), target,
                               round(max(0.0, force - target), 3))
    raise CalibrationError("target force was not reached")
