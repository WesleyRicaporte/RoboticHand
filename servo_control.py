
# Controls the five servos of the robotic hand using
# the Raspberry Pi GPIO pins and saved calibration values.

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

# PWM pulse width limits in seconds and the delay used
# to prevent collisions between the fingers.
MIN_PULSE = 0.001
MAX_PULSE = 0.0022
MOVE_DELAY = 0.5

# Load the individual servo positions from the calibration file.
# This allows calibration values to be changed without modifying the code.
CALIBRATION_FILE = Path(__file__).parent / "servo_positions.json"

with open(CALIBRATION_FILE, "r") as file:
    POSITIONS = json.load(file)

UP = "up"
DOWN = "down"
OK = "ok"

# Map each gesture number to the required finger positions.
# The order is Thumb, Index, Middle, Ring, Pinky.
GESTURES = {
    0: (DOWN, DOWN, DOWN, DOWN, DOWN),
    1: (DOWN, UP, DOWN, DOWN, DOWN),
    2: (DOWN, UP, UP, DOWN, DOWN),
    3: (DOWN, UP, UP, UP, DOWN),
    4: (DOWN, UP, UP, UP, UP),
    5: (UP, UP, UP, UP, UP),
    6: (UP, DOWN, DOWN, DOWN, UP),
    7: (UP, UP, DOWN, DOWN, UP),
    8: (DOWN, OK, UP, UP, UP),
    9: (DOWN, DOWN, UP, DOWN, DOWN)
}

GESTURE_NAMES = {
    0: "Fist",
    1: "One",
    2: "Peace",
    3: "Three",
    4: "Four",
    5: "Open Hand",
    6: "Hang Loose",
    7: "Love You",
    8: "OK",
    9: "Pointing Up"
}


# Initializes and controls the servos of the robotic hand.
class RoboticHand:

    def __init__(self):

        # Verify that each finger has valid calibration values
        # before initializing the servos.
        for finger in PINS:

            up = POSITIONS[finger]["up"]
            down = POSITIONS[finger]["down"]

            if up is None or down is None:
                raise ValueError(f"{finger} is not calibrated.")

            if not 0 <= down < up <= 180:
                raise ValueError(f"Invalid calibration for {finger}.")

        # Verify that the index finger's OK position is
        # between its fully extended and contracted positions.
        ok = POSITIONS["index"]["ok"]

        if ok is None:
            raise ValueError("Index OK position is not calibrated.")

        if not POSITIONS["index"]["down"] < ok < POSITIONS["index"]["up"]:
            raise ValueError("Invalid OK position.")

        # Use LGPIOFactory to access the Raspberry Pi GPIO pins.
        # Keep track of the commanded finger positions and previous gesture.
        self.factory = LGPIOFactory()
        self.servos = {}
        self.current = {}
        self.last_gesture = None

        try:

            # Initialize each servo with its assigned GPIO pin.
            # A 20 ms PWM period corresponds to a frequency of 50 Hz.
            # No initial angle is assigned to avoid unexpected movement.
            for finger, pin in PINS.items():

                self.servos[finger] = AngularServo(
                    pin,
                    min_angle=0,
                    max_angle=180,
                    min_pulse_width=MIN_PULSE,
                    max_pulse_width=MAX_PULSE,
                    frame_width=0.020,
                    initial_angle=None,
                    pin_factory=self.factory
                )

                self.current[finger] = None

        except Exception:
            self.close()
            raise

    # Convert the requested finger position into its calibrated
    # servo angle and avoid sending unnecessary repeated commands.
    def write_servo(self, finger, position):

        angle = POSITIONS[finger][position]

        if self.current[finger] != position:

            self.servos[finger].angle = angle
            self.current[finger] = position

    # Convert a recognized gesture into individual servo movements.
    def set_gesture(self, gesture):

        # Ignore invalid or repeated gesture commands.
        if gesture not in GESTURES:
            return False

        if gesture == self.last_gesture:
            return True

        targets = dict(zip(PINS, GESTURES[gesture]))

        print(f"Gesture {gesture}: {GESTURE_NAMES[gesture]}")

        # Prevent the thumb and middle finger from colliding.
        # If the thumb needs to move, extend the middle finger first.
        # Allow time for each movement before continuing.
        if self.current["thumb"] != targets["thumb"]:

            if self.current["middle"] != UP:

                self.write_servo("middle", UP)
                sleep(MOVE_DELAY)

            self.write_servo("thumb", targets["thumb"])
            sleep(MOVE_DELAY)

        # Move the fingers to their final positions
        # after the thumb has cleared the middle finger.
        for finger in PINS:

            self.write_servo(finger, targets[finger])

        self.last_gesture = gesture

        return True

    # Return the robotic hand to its open position.
    def reset(self):

        self.last_gesture = None
        self.set_gesture(5)

    # Stop the servo control signals and release the GPIO
    # resources so they can be used by other applications.
    def close(self):

        for servo in self.servos.values():

            servo.detach()
            servo.close()

        self.factory.close()

        print("GPIO released.")
