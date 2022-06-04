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

class HoldMonitor:
    def __init__(self, profile_name, duration_ms=None):
        self.name = profile_name
        self.p = PROFILES[profile_name]
        self.duration_ms = duration_ms or (self.p["hold_ms"] + 2800)
        self.samples = 0
        self.peak = 0.0
        self.low = 1e9
        self.ever_in_band = False
        self.first_in_ms = None
        self.fault = None

    def update(self, force, now_ms):
        p = self.p
        lo, hi = p["target_n"] - p["band_n"], p["target_n"] + p["band_n"]
        self.samples += 1
        self.peak = max(self.peak, force)
        self.low = min(self.low, force)
        over_limit = hi + p["creep_n"] * 1.8
        if force > over_limit:
            self.fault = self.fault or "overforce"
        elif force > hi + p["creep_n"]:
            self.fault = self.fault or ("creep" if self.ever_in_band else "overforce")
        elif self.ever_in_band and force < lo:
            self.fault = self.fault or "slip"
        if self.fault:
            return self.fault
        if lo <= force <= hi:
            if not self.ever_in_band:
                self.ever_in_band = True
                self.first_in_ms = now_ms
            if now_ms - self.first_in_ms >= p["hold_ms"]:
                return "pass"
        if now_ms >= self.duration_ms:
            return "timeout"
        return "holding" if self.ever_in_band and lo <= force <= hi else "seek"

    def report(self, outcome):
        p = self.p
        overshoot = max(0.0, self.peak - p["target_n"])
        spread = max(0.0, self.peak - self.low) if self.samples else 0.0
        penalty = overshoot * 4.0 + max(0.0, spread - p["band_n"]) * 0.8
        if self.fault:
            penalty += 35.0
        if outcome != "pass":
            penalty += 20.0
        score = int(max(0, min(100, round(100.0 - penalty))))
        return {"profile": self.name, "outcome": outcome, "score": score,
                "peak_n": round(self.peak, 2), "low_n": round(self.low, 2) if self.samples else 0.0,
                "samples": self.samples}
