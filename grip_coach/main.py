"""SPIKE Prime gripper force coach. Run with Pybricks Code or pybricksdev."""
from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor, ForceSensor
from pybricks.parameters import Port, Button, Color
from pybricks.tools import wait

try:
    from grip_coach.controller import PROFILES, CalibrationError, HoldMonitor, calibrate
except ImportError:
    from controller import PROFILES, CalibrationError, HoldMonitor, calibrate

PROFILE_ORDER = ("soft", "medium", "firm")
hub = PrimeHub()
gripper = Motor(Port.A)
force_sensor = ForceSensor(Port.B)

def choose_profile():
    index = 0
    while True:
        name = PROFILE_ORDER[index]
        hub.display.char(name[0].upper())
        hub.light.on(Color.BLUE if name != "firm" else Color.RED)
        pressed = hub.buttons.pressed()
        if Button.LEFT in pressed:
            index = (index - 1) % len(PROFILE_ORDER)
            wait(220)
        elif Button.RIGHT in pressed:
            index = (index + 1) % len(PROFILE_ORDER)
            wait(220)
        elif Button.CENTER in pressed:
            while Button.CENTER in hub.buttons.pressed():
                wait(30)
            return name
        wait(40)

def collect_sweep(name):
    profile = PROFILES[name]
    samples = []
    gripper.reset_angle(0)
    for duty in range(0, profile["max_duty"] + 1, 7):
        gripper.run(duty)
        for _ in range(3):
            wait(40)
            samples.append((gripper.angle(), force_sensor.force()))
        if force_sensor.force() >= profile["target_n"] * 1.05:
            break
    gripper.brake()
    return samples

def open_gripper(name):
    gripper.run(-PROFILES[name]["max_duty"])
    wait(420)
    gripper.brake()
    wait(180)

def approach(calibration, name):
    profile = PROFILES[name]
    gripper.reset_angle(0)
    limit = calibration.close_angle - 2
    for _ in range(220):
        if gripper.angle() >= limit or force_sensor.force() >= profile["target_n"]:
            break
        gripper.run(calibration.safe_duty)
        wait(25)
    gripper.brake()
    return gripper.angle() >= limit or force_sensor.force() >= profile["target_n"] - profile["band_n"]

def run_session(name):
    profile = PROFILES[name]
    hub.light.on(Color.YELLOW)
    hub.display.text("CAL")
    try:
        calibration = calibrate(name, collect_sweep(name))
    except CalibrationError as exc:
        hub.display.text("ERR")
        hub.light.on(Color.RED)
        hub.speaker.beep(220, 300)
        print("calibration failed:", exc)
        wait(1800)
        return
    print("calibrated", calibration)
    open_gripper(name)
    if not approach(calibration, name):
        hub.display.text("JAM")
        hub.light.on(Color.RED)
        hub.speaker.beep(180, 350)
        print("approach failed", calibration)
        wait(1800)
        return
    hub.light.on(Color.GREEN)
    hub.speaker.beep(880, 90)
    monitor = HoldMonitor(name)
    outcome = "timeout"
    elapsed = 0
    while elapsed <= monitor.duration_ms:
        outcome = monitor.update(force_sensor.force(), elapsed)
        if outcome in ("pass", "slip", "creep", "overforce"):
            break
        wait(50)
        elapsed += 50
    report = monitor.report(outcome)
    hub.display.text(str(report["score"]))
    hub.light.on(Color.GREEN if outcome == "pass" else Color.RED)
    hub.speaker.beep(1200 if outcome == "pass" else 300, 250)
    print(report)
    open_gripper(name)
    wait(1800)

while True:
    run_session(choose_profile())
