
# Captures and processes camera images to recognize hand gestures
# and control the robotic hand using the Raspberry Pi.
# A web interface is used to display the processed camera feed.

import cv2
import mediapipe as mp
import time
import threading
import signal

from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from gesture_recognition import recognize_gesture
from servo_control import RoboticHand

# Location of the MediaPipe model and port for the web interface
MODEL_PATH = Path(__file__).parent / "models/hand_landmarker.task"
PORT = 8080

# Shared variables allow the camera and web server to run independently
latest_frame = None
frame_lock = threading.Lock()
stop_event = threading.Event()

# Keep track of the previous gesture and frame timestamp
last_sent = None
last_timestamp = -1

hand = None
hands = None
cam = None
server = None
server_thread = None

# MediaPipe detects 21 landmarks on the hand.
# These connections are used to draw the hand skeleton.
CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


# Processes each camera frame, detects hand landmarks,
# recognizes gestures, and controls the robotic hand.
def process_frame(img):
    global last_sent, last_timestamp

    # Mirror the image and convert from BGR to RGB
    # since MediaPipe requires RGB images.
    img = cv2.flip(img, 1)
    h, w, _ = img.shape
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    # MediaPipe VIDEO mode requires each frame to have
    # an increasing timestamp in milliseconds.
    timestamp = max(
        last_timestamp + 1,
        time.monotonic_ns() // 1_000_000
    )

    last_timestamp = timestamp
    results = hands.detect_for_video(mp_image, timestamp)

    gesture_number = None
    gesture_text = "No Hand Detected"

    if results.hand_landmarks and results.handedness:
        hand_landmarks = results.hand_landmarks[0]
        label = results.handedness[0][0].category_name

        # Correct the reversed handedness observed during testing.
        label = "Left" if label == "Right" else "Right"

        # Only recognize gestures performed with the right hand.
        if label == "Right":

            # Convert normalized landmark coordinates into pixel coordinates.
            points = [
                (int(lm.x * w), int(lm.y * h))
                for lm in hand_landmarks
            ]

            # Draw the hand skeleton on the camera image.
            for start, end in CONNECTIONS:
                cv2.line(
                    img, points[start], points[end],
                    (0, 255, 0), 2
                )

            for point in points:
                cv2.circle(img, point, 4, (0, 165, 255), -1)

            # Pass the detected landmarks to the gesture recognition
            # function to determine which gesture is being performed.
            gesture_number, gesture_text = recognize_gesture(
                hand_landmarks, label, w, h
            )

            # Only send a command when the recognized gesture changes.
            # This prevents unnecessary servo commands.
            if (
                gesture_number is not None
                and gesture_number != last_sent
            ):
                print(
                    f"Command: {gesture_number} | {gesture_text}",
                    flush=True
                )

                if hand.set_gesture(gesture_number):
                    last_sent = gesture_number

            cv2.putText(
                img, "Keep Palm Facing the Camera",
                (20, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 0, 255), 2
            )

        else:
            gesture_text = "Show Right Hand Only"
            last_sent = None

    else:
        last_sent = None

    # Display the recognized gesture and corresponding command number.
    cv2.putText(
        img, gesture_text,
        (20, 65), cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (0, 255, 0), 2
    )

    cv2.putText(
        img, f"Command: {gesture_number}",
        (20, 100), cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (255, 255, 0), 2
    )

    return img


# Continuously capture and process camera frames regardless
# of whether the web interface is open.
def camera_loop():
    global latest_frame

    fps = 0.0
    previous_time = time.perf_counter()

    while not stop_event.is_set():
        success, img = cam.read()

        if not success:
            time.sleep(0.02)
            continue

        img = process_frame(img)

        # Calculate FPS using the time between processed frames.
        # An exponential moving average reduces fluctuations
        # in the displayed frame rate.
        now = time.perf_counter()
        elapsed = now - previous_time
        previous_time = now

        if elapsed > 0:
            fps = 0.9 * fps + 0.1 / elapsed

        cv2.putText(
            img, f"FPS: {fps:.1f}",
            (20, 460), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 0), 2
        )

        # Compress the processed image as a JPEG for the web interface.
        success, jpeg = cv2.imencode(
            ".jpg", img,
            [cv2.IMWRITE_JPEG_QUALITY, 80]
        )

        # A thread lock prevents simultaneous access to the shared frame.
        if success:
            with frame_lock:
                latest_frame = jpeg.tobytes()


# Handles browser requests and displays the processed camera feed.
class VideoHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()

            # HTML and CSS for the appearance of the web interface.
            self.wfile.write(b"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport"
                      content="width=device-width, initial-scale=1">
                <title>Robotic Hand Control</title>
                <style>
                    body {
                        background: #181818;
                        color: #ffffff;
                        font-family: Arial, sans-serif;
                        text-align: center;
                        margin: 0;
                        padding: 30px 15px;
                    }

                    h1 {
                        font-size: 32px;
                        margin-bottom: 8px;
                    }

                    .subtitle {
                        color: #b0b0b0;
                        margin-bottom: 25px;
                    }

                    img {
                        width: 640px;
                        max-width: 100%;
                        height: auto;
                        border-radius: 8px;
                        border: 1px solid #444;
                    }

                    footer {
                        color: #999;
                        font-size: 14px;
                        margin-top: 25px;
                    }
                </style>
            </head>
            <body>
                <h1>Robotic Hand Control</h1>

                <p class="subtitle">
                    Real-Time Hand Gesture Recognition
                </p>

                <img src="/video" alt="Live camera feed">

                <footer>
                    Digital Signal Processing | Raspberry Pi 5
                </footer>
            </body>
            </html>
            """)

            return

        if self.path != "/video":
            self.send_error(404)
            return

        # Stream consecutive JPEG images to create a live video feed.
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "multipart/x-mixed-replace; boundary=frame"
        )
        self.end_headers()

        previous_frame = None

        try:
            while not stop_event.is_set():
                with frame_lock:
                    image = latest_frame

                # Only send a frame when a new one is available.
                if image is None or image is previous_frame:
                    time.sleep(0.01)
                    continue

                self.wfile.write(
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n"
                    + f"Content-Length: {len(image)}\r\n\r\n".encode()
                    + image
                    + b"\r\n"
                )

                previous_frame = image

        # Closing the browser does not stop the robotic hand.
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, format, *args):
        pass


# Allows the program to shut down when stopped from
# the terminal or through the desktop shortcut.
def stop_program(signum, frame):
    stop_event.set()


signal.signal(signal.SIGTERM, stop_program)
signal.signal(signal.SIGINT, stop_program)


# Initialize and run the robotic hand system.
try:

    # Configure MediaPipe to track one hand using consecutive
    # video frames with confidence thresholds of 0.5.
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(
            model_asset_path=str(MODEL_PATH)
        ),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )

    hands = mp.tasks.vision.HandLandmarker.create_from_options(
        options
    )

    # Initialize the USB camera using Video4Linux2.
    cam = cv2.VideoCapture(0, cv2.CAP_V4L2)

    if not cam.isOpened():
        raise RuntimeError("Could not open camera")

    # Request MJPEG compression, 640x480 resolution, and 30 FPS.
    # A small camera buffer helps reduce frame delay.
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cam.set(cv2.CAP_PROP_FPS, 30)
    cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Initialize the servos using their saved calibration values.
    hand = RoboticHand()

    if not stop_event.is_set():

        # Start the robotic hand in the open position.
        hand.reset()
        last_sent = 5

        # Run the web server in a separate thread so that
        # camera processing does not depend on the browser.
        try:
            server = ThreadingHTTPServer(
                ("127.0.0.1", PORT),
                VideoHandler
            )

            server_thread = threading.Thread(
                target=server.serve_forever,
                daemon=True
            )

            server_thread.start()

            print("Camera preview: http://localhost:8080")

        except OSError as error:
            print(f"Web preview unavailable: {error}")

        print("Robotic hand controller running.")

        camera_loop()

except KeyboardInterrupt:
    pass

finally:
    stop_event.set()

    # Release the web server, camera, MediaPipe model, and GPIO
    # pins so the Raspberry Pi can be used for other applications.
    if server is not None:
        if server_thread is not None and server_thread.is_alive():
            server.shutdown()

        server.server_close()

    if cam is not None:
        cam.release()

    if hands is not None:
        hands.close()

    if hand is not None:
        hand.close()

    print("Robotic hand controller stopped.")
