
# Adapted from Talles Santos's ArduinoRoboticHandControl
# Original file: BasicControl.py
# https://github.com/TallesSantosCUBoulder/ArduinoRoboticHandControl

# Determines which gesture is being performed based on the
# positions of the 21 hand landmarks detected by MediaPipe.

import math


# Convert normalized landmark coordinates to pixel coordinates
# and calculate the Euclidean distance between two points.
def distance(p1, p2, w, h):
    x1, y1 = int(p1.x * w), int(p1.y * h)
    x2, y2 = int(p2.x * w), int(p2.y * h)

    return math.hypot(x2 - x1, y2 - y1)


# Classify hand gestures based on finger positions.
def recognize_gesture(hand_landmarks, label, w, h):

    lm = hand_landmarks

    # Determine whether each finger is extended by comparing
    # the vertical position of the fingertip to its PIP joint.
    # Image coordinates increase downward, so a smaller
    # y-coordinate means the fingertip is higher in the image.
    index_up = lm[8].y < lm[6].y
    middle_up = lm[12].y < lm[10].y
    ring_up = lm[16].y < lm[14].y
    pinky_up = lm[20].y < lm[18].y

    # The thumb moves horizontally when the palm faces the camera.
    # The direction of the comparison depends on handedness.
    if label == "Right":
        thumb_up = lm[4].x < lm[3].x
    else:
        thumb_up = lm[4].x > lm[3].x

    # Calculate the distance between the thumb and index fingertips
    # and use the wrist-to-middle-finger base distance as hand size.
    pinch_distance = distance(lm[4], lm[8], w, h)
    hand_size = distance(lm[0], lm[9], w, h)

    # Normalize the pinch distance by hand size to reduce
    # the effect of the hand's distance from the camera.
    if hand_size > 0:
        pinch_ratio = pinch_distance / hand_size
    else:
        pinch_ratio = 1

    thumb_index_pinch = pinch_ratio < 0.35

    # Compare the detected finger positions to predefined gestures.
    # Each recognized gesture returns a command number and description.

    # Gesture 8: OK
    # Check the pinch gesture first since it uses fingertip distance.
    if thumb_index_pinch and middle_up and ring_up and pinky_up:
        return 8, "Gesture 8: OK"

    # Gesture 7: Love You
    if thumb_up and index_up and not middle_up and not ring_up and pinky_up:
        return 7, "Gesture 7: Love You"

    # Gesture 6: Hang Loose
    if thumb_up and not index_up and not middle_up and not ring_up and pinky_up:
        return 6, "Gesture 6: Hang Loose"

    # Gesture 9: Pointing Up
    if not thumb_up and not index_up and middle_up and not ring_up and not pinky_up:
        return 9, "Gesture 9: Pointing Up"

    # Gesture 5: Open Hand
    if thumb_up and index_up and middle_up and ring_up and pinky_up:
        return 5, "Gesture 5: Five / Open Hand"

    # Gesture 4: Four
    if not thumb_up and index_up and middle_up and ring_up and pinky_up:
        return 4, "Gesture 4: Four"

    # Gesture 3: Three
    if not thumb_up and index_up and middle_up and ring_up and not pinky_up:
        return 3, "Gesture 3: Three"

    # Gesture 2: Peace
    if not thumb_up and index_up and middle_up and not ring_up and not pinky_up:
        return 2, "Gesture 2: Two / Peace"

    # Gesture 1: One
    if not thumb_up and index_up and not middle_up and not ring_up and not pinky_up:
        return 1, "Gesture 1: One"

    # Gesture 0: Fist
    if not thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
        return 0, "Default: Fist"

    # Do not send a new servo command if the gesture is unrecognized.
    return None, "Unknown Gesture"
