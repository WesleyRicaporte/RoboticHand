
# Manually test each gesture without using the camera
# or the hand gesture recognition program.

from servo_control import RoboticHand, GESTURE_NAMES

# Initialize the robotic hand using the saved calibration values.
hand = RoboticHand()

try:

    input("Confirm servos are unloaded. Press Enter to begin.")

    # Start with the robotic hand in the open position.
    hand.reset()

    # Display the available gestures and accept manual commands.
    while True:

        print("\n--- Robotic Hand Gesture Test ---")

        for number, name in GESTURE_NAMES.items():
            print(f"{number}. {name}")

        print("r. Reset to open hand")
        print("q. Quit")

        choice = input("Select gesture: ").strip().lower()

        # Return the hand to the open position before quitting.
        if choice == "q":
            hand.reset()
            break

        elif choice == "r":
            hand.reset()

        # Send the selected gesture number to the servo controller.
        elif choice.isdigit():

            gesture = int(choice)

            hand.set_gesture(gesture)

        else:
            print("Invalid selection.")

except KeyboardInterrupt:

    print("\nTest interrupted.")

# Release the GPIO resources when testing is complete.
finally:

    hand.close()
