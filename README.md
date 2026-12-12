# SPIKE Prime Gripper Force Coach

Robotics labs burn time guessing gripper duty cycles and crush fragile parts while students have no feedback on grip quality. This Pybricks coach sweeps the gripper to find the safe close angle for soft, medium, or firm targets, then monitors the hold live and scores creep, slip, and over-force faults on the hub.

**Stack:** Robotics - SPIKE Prime  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Profile picker for soft, medium, and firm grip targets using hub buttons and LED cues
- Median-filtered calibration sweep fits a close angle from force versus motor-angle samples
- Hold monitor scores stability and flags slip, creep, over-force, timeout, or jammed approaches
- Offline spring-gripper simulator and unit tests run the controller without a hub

## Quick start
```bash
Copy grip_coach into a Pybricks PrimeHub project (or run pybricksdev run primehub grip_coach/main.py). Pick a profile with Left/Right, press Center to calibrate, then present the part and hold. Run python sim/run_demo.py and python -m unittest discover -s tests for offline checks.
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `config/targets.json`
- `docs/DEVLOG.md`
- `grip_coach/__init__.py`
- `grip_coach/controller.py`
- `grip_coach/main.py`
- `sim/__init__.py`
- `sim/hub_sim.py`
- `sim/run_demo.py`
- `tests/test_controller.py`
- `tests/test_integration.py`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
