
# Allows individual servos to be calibrated manually.
# Calibrated positions are saved to a JSON file and used
# by the robotic hand controller during operation.

import json
from pathlib import Path
from time import sleep
from gpiozero import AngularServo
from gpiozero.pins.lgpio import LGPIOFactory

# Assign a BCM GPIO pin to each finger.
PINS = {
    "thumb": 17,
    "index": 18,
    "middle": 22,
    "ring": 23,
    "pinky": 24
}

# Use the same PWM pulse width limits as the servo controller.
MIN_PULSE = 0.001
MAX_PULSE = 0.0022

CALIBRATION_FILE = Path(__file__).parent / "servo_positions.json"

# Initialize calibration values for each finger.
# The index finger also requires an intermediate position
# for performing the OK gesture.
positions = {
    finger: {"up": None, "down": None}
    for finger in PINS
}

positions["index"]["ok"] = None

# Load existing calibration values if the file already exists.
if CALIBRATION_FILE.exists():
    with open(CALIBRATION_FILE, "r") as file:
        positions = json.load(file)

factory = LGPIOFactory()


# Save the updated calibration values to the JSON file.
def save_positions():
    with open(CALIBRATION_FILE, "w") as file:
        json.dump(positions, file, indent=4)

    print("Calibration saved.")


# Calibrate one servo at a time to determine its
# open and contracted positions.
def calibrate(finger):

    servo = AngularServo(
        PINS[finger],
        min_angle=0,
        max_angle=180,
        min_pulse_width=MIN_PULSE,
        max_pulse_width=MAX_PULSE,
        frame_width=0.020,
        initial_angle=None,
        pin_factory=factory
    )

    angle = None

    try:

        # Display the available calibration commands.
        print(f"\nCalibrating {finger}")
        print("Enter an angle between 0 and 180.")
        print("+ / -   : Adjust by 5 degrees")
        print("++ / -- : Adjust by 1 degree")
        print("up      : Save open position")
        print("down    : Save contracted position")

        if finger == "index":
            print("ok      : Save OK position")

        print("stop    : Release servo")
        print("back    : Return to menu")

        while True:

            print(f"\nCurrent angle: {angle}")
            print(f"Saved positions: {positions[finger]}")

            command = input("Command: ").strip().lower()

            if command == "back":
                break

            # Stop sending PWM signals to the selected servo.
            elif command == "stop":
                servo.detach()
                angle = None
                continue

            # Save the current angle as a calibrated finger position.
            elif command in ["up", "down", "ok"]:

                if command == "ok" and finger != "index":
                    print("OK position is only for index.")
                    continue

                if angle is None:
                    print("Set an angle first.")
                    continue

                # Create a temporary copy to validate the new position
                # before overwriting the existing calibration.
                trial = positions[finger].copy()
                trial[command] = angle

                up = trial.get("up")
                down = trial.get("down")
                ok = trial.get("ok")

                # Verify that the calibrated positions are in the
                # correct order for the mechanical setup.
                if up is not None and down is not None:

                    if down >= up:
                        print("DOWN must be less than UP.")
                        continue

                    if ok is not None:
                        if not down < ok < up:
                            print("OK must be between DOWN and UP.")
                            continue

                positions[finger] = trial
                save_positions()

                print(f"{finger} {command} saved at {angle}")

                continue

            # Allow small angle adjustments for more precise calibration.
            elif command in ["+", "-", "++", "--"]:

                if angle is None:
                    print("Enter a starting angle first.")
                    continue

                changes = {
                    "+": 5,
                    "-": -5,
                    "++": 1,
                    "--": -1
                }

                target = angle + changes[command]

            # Allow the user to enter a specific servo angle.
            else:

                try:
                    target = int(command)

                except ValueError:
                    print("Invalid command.")
                    continue

            # Keep the commanded angle within the configured servo range.
            if not 0 <= target <= 180:
                print("Angle must be between 0 and 180.")
                continue

            servo.angle = target
            angle = target

            # Allow time for the servo to move before the next adjustment.
            sleep(0.3)

    # Release the selected servo when returning to the menu.
    finally:
        servo.detach()
        servo.close()


# Main calibration menu for selecting individual fingers
# and displaying previously saved calibration values.
try:

    while True:

        print("\nServo Calibration")

        for number, finger in enumerate(PINS, start=1):
            print(f"{number}. {finger}")

        print("6. Show saved calibration")
        print("0. Exit")

        choice = input("Select: ").strip()

        if choice == "0":
            break

        elif choice == "6":
            print(json.dumps(positions, indent=4))

        elif choice in ["1", "2", "3", "4", "5"]:
            finger = list(PINS)[int(choice) - 1]
            calibrate(finger)

        else:
            print("Invalid selection.")

except KeyboardInterrupt:
    print("\nCalibration stopped.")

# Release GPIO resources when the calibration program exits.
finally:
    factory.close()
    print("GPIO released.")
