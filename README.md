
# Real-Time Hand Gesture Recognition and Robotic Hand Control Using Raspberry Pi 5

**Author:** Wesley Ricaporte

**Course:** Digital Signal Processing

**Instructor:** Dr. Santos

**Date:** December 8, 2026

**Project Repository:** [GitHub - RoboticHand](https://github.com/WesleyRicaporte/RoboticHand)

---

## 1. Introduction


### 1.1 Background and Motivation

Hand gesture recognition is a form of human-computer interaction that allows users to control electronic and mechanical systems through hand movements. Using computer vision and digital image processing, a camera can capture images of a human hand, identify individual finger positions, and classify gestures in real time.

This project builds upon a previous robotic hand project developed by joshua-d-thomas, ArduinoRoboticHandControl. The original project used a computer to perform hand gesture recognition and an Arduino to control five servo motors. Gesture commands were transmitted from the computer to the Arduino through serial communication.

The motivation for this project was to simplify the original system by combining image processing, gesture recognition, and servo control into a single platform using a Raspberry Pi 5.

### 1.2 Problem Statement

The original implementation required both a computer and an Arduino to operate the robotic hand. The goal of this project was to eliminate the need for these separate devices and develop a standalone system capable of performing real-time hand gesture recognition and controlling the robotic hand directly.

The main challenges included maintaining a reasonable processing frame rate, accurately recognizing gestures, generating PWM signals, calibrating individual servo positions, and preventing mechanical collisions between fingers.

Another important consideration was making the system easy to operate, maintain, and reproduce without requiring modifications to the source code for normal operation or servo calibration.

### 1.3 Project Objectives

The main objectives of this project were to:

- Implement real-time hand tracking using a Raspberry Pi 5 and USB camera.
- Detect hand landmarks using MediaPipe and classify ten predefined hand gestures.
- Control five servo motors directly through the Raspberry Pi GPIO pins using pulse width modulation (PWM).
- Eliminate the need for an Arduino and an external computer during operation.
- Develop a calibration program for adjusting individual servo positions.
- Implement collision prevention between the thumb and middle finger.
- Develop a user interface for displaying the processed camera feed and recognized gestures.
- Create a standalone system that is easy to operate, maintain, and reproduce.


## 2. Methodology

### 2.1 Hardware Components

The hardware for this project consists of a Raspberry Pi 5, a USB camera, five servo motors, and a 3D-printed robotic hand from the original project. The Raspberry Pi performs both image processing and servo control, eliminating the need for a separate computer and Arduino.

| Component | Quantity | Purpose |
|---|---:|---|
| Raspberry Pi 5 | 1 | Image processing, gesture recognition, and servo control |
| Logitech USB Camera | 1 | Captures real-time images of the user's hand |
| SG90 Servo Motor | 5 | Controls the movement of individual fingers |
| 3D-Printed Robotic Hand | 1 | Mechanical structure of the robotic hand |
| External 5V Power Supply | 1 | Provides power to the servo motors |
| Raspberry Pi Power Supply | 1 | Provides power to the Raspberry Pi |
| Prototyping PCB | 1 | Distributes power and routes GPIO signals |
| Connecting Wires and Headers | As needed | Electrical connections between components |
| Fishing Line | As needed | Transfers servo movement to the fingers |
| Elastic Bands | As needed | Provides finger return tension |

The original mechanical design was reused and repaired as needed. Each finger is controlled by an individual servo motor connected to the finger through fishing line. The servo positions are calibrated individually to account for differences in the mechanical assembly and line tension.

The servo motors are powered by an external 5V power supply rather than the Raspberry Pi. This prevents the motors from drawing their operating current directly from the Raspberry Pi.

### 2.2 Electrical Connections

The five servo motors are controlled directly through the Raspberry Pi GPIO pins. Each servo receives an independent PWM control signal while sharing a common power and ground connection with the other servos.

The servo motors are powered by an external 5V power supply to prevent excessive current draw from the Raspberry Pi. The ground of the external power supply is connected to the Raspberry Pi ground to establish a common reference for the PWM signals.

#### GPIO Pin Assignments

| Finger | BCM GPIO | Physical Pin |
|---|---:|---:|
| Thumb | GPIO 17 | 11 |
| Index | GPIO 18 | 12 |
| Middle | GPIO 22 | 15 |
| Ring | GPIO 23 | 16 |
| Pinky | GPIO 24 | 18 |
| Common Ground | GND | 14 |

BCM numbering is used throughout the Python programs.

<p align="center">
  <img src="images/raspberry_pi_5_pinout.png" width="600" alt="Raspberry Pi 5 GPIO pinout">
</p>

<p align="center">
  <em>Figure 1. Raspberry Pi 5 GPIO pinout.</em>
</p>

Image Source: [Raspberry Pi 5 GPIO Pinout] https://i0.wp.com/randomnerdtutorials.com/wp-content/uploads/2023/03/Raspberry-Pi-Pinout-Random-Nerd-Tutorials.png?resize=1024%2C576&quality=100&strip=all&ssl=1

#### Servo Connections

Each SG90 servo has three electrical connections:

| Wire Color | Function | Connection |
|---|---|---|
| Orange | PWM Signal | Assigned Raspberry Pi GPIO pin |
| Red | Power | External 5V power supply |
| Brown | Ground | Common ground |

#### Power Distribution

A prototyping board is used to organize the electrical connections and distribute power to the five servo motors. Separate power and ground rails provide parallel connections to each servo, while the individual PWM signals remain electrically isolated from one another.

Removable connectors allow individual servos to be disconnected for maintenance, replacement, and calibration.

The external 5V supply is not connected to the Raspberry Pi's 5V pins. Only the ground connection is shared between the two power supplies.
<p align="center">
  <img src="images/circuit_diagram.png" width="800" alt="Robotic hand circuit diagram">
</p>

<p align="center">
  <em>Figure 2. Robotic hand electrical wiring diagram created using AutoCAD.</em>
</p>

#### 2.3 Software Environment

The software was developed using Python on a Raspberry Pi 5 running Debian Linux. Visual Studio Code and Remote SSH were used to develop, modify, and test the programs directly on the Raspberry Pi.

A Python virtual environment was created to manage project dependencies while allowing access to the system-installed GPIO libraries.




#### Software and Dependencies

| Software | Version | Purpose |
|---|---|---|
| Debian Linux | 13.8 (Trixie) | Operating system |
| Python | 3.13.5 | Primary programming language |
| OpenCV | 5.1.0 | Image capture, processing, and visualization |
| MediaPipe | 1.3.0 | Hand landmark detection and tracking |
| NumPy | 2.2.4 | Numerical operations and image arrays |
| GPIO Zero | 2.0.1 | Servo control through GPIO pins |
| lgpio | 0.2.2.0 | Low-level GPIO interface |

OpenCV is responsible for capturing and processing images from the USB camera. MediaPipe uses a pretrained hand landmark detection model to identify 21 landmarks on the user's hand. These landmarks are then processed by a rule-based gesture recognition algorithm.

GPIO Zero and lgpio are used to generate PWM signals for controlling the five servo motors directly from the Raspberry Pi.

The project dependencies and their versions are documented in the `requirements.txt` file included in this repository. The pretrained MediaPipe model is located in the `models` directory.

After the initial software installation, the robotic hand can operate without an external computer or internet connection.

### 2.4 System Architecture

The system combines image processing, gesture recognition, and servo control on a single Raspberry Pi 5. The software is divided into several Python files, each responsible for a specific part of the system. This modular approach makes the program easier to understand, troubleshoot, and maintain.

#### Software Structure

| File | Description |
|---|---|
| `hand_tracking.py` | Captures camera frames, detects hand landmarks, and manages the web interface |
| `gesture_recognition.py` | Classifies gestures based on detected hand landmarks |
| `servo_control.py` | Converts gesture commands into calibrated servo movements |
| `servo_calibration.py` | Allows individual servo positions to be adjusted and saved |
| `gesture_test.py` | Allows manual testing of gestures without using the camera |
| `servo_positions.json` | Stores individual servo calibration values |
| `requirements.txt` | Documents the required Python libraries |
| `models/` | Contains the pretrained MediaPipe hand landmark model |
| `setup/` | Contains the Linux service and desktop shortcuts |

#### System Flow

The USB camera continuously captures images of the user's hand. Each image is processed using OpenCV and passed to MediaPipe for hand landmark detection.

The detected landmarks are evaluated by the gesture recognition algorithm, which returns a gesture number corresponding to one of ten predefined gestures.

When a new gesture is recognized, the servo controller retrieves the required finger positions and their calibrated angles. PWM signals are then generated through the Raspberry Pi GPIO pins to move the robotic hand.

The processed camera frames are also displayed through a local web interface. The web server operates in a separate thread, allowing gesture recognition and servo control to continue independently of the browser.

#### System Block Diagram

```mermaid
flowchart TD
    A[USB Camera] --> B[Image Capture and Preprocessing]
    B --> C[MediaPipe Hand Landmark Detection]
    C --> D[Gesture Recognition]
    D --> E[Servo Controller]
    F[Saved Calibration Values] --> E
    E --> G[GPIO PWM Signals]
    G --> H[Robotic Hand]
    D --> I[Processed Camera Frame]
    I --> J[Local Web Interface]
    K[Servo Calibration Program] --> F
    L[Manual Gesture Test] --> E
```

*Figure 3. System architecture and information flow.*

Unlike the original project, all processing and control operations are performed on the Raspberry Pi. This eliminates the need for serial communication between a computer and an Arduino.

### 2.5 Image Processing and Hand Tracking

The USB camera captures a continuous sequence of images using OpenCV. Each image is represented as a multidimensional array containing pixel intensity values for three color channels.

#### Camera Configuration

The camera was configured using the following parameters:

| Parameter | Value |
|---|---|
| Resolution | 640 x 480 pixels |
| Requested Frame Rate | 30 FPS |
| Video Format | MJPEG |
| Camera Interface | Video4Linux2 |
| Requested Buffer Size | 1 frame |

A resolution of 640 x 480 was selected to balance image quality and computational requirements. A small camera buffer was requested to reduce delays caused by previously captured frames.

#### Image Preprocessing

Before performing hand landmark detection, each image undergoes two preprocessing operations:

1. Horizontal image flipping to provide a mirrored view of the user's hand.
2. Color space conversion from BGR to RGB, which is required by MediaPipe.

The following OpenCV functions perform these operations:

```python
img = cv2.flip(img, 1)
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
```

The processed image is then converted into a MediaPipe image object and passed to the hand landmark detection model.


#### Hand Landmark Detection

MediaPipe Hand Landmarker uses a pretrained machine learning model to detect 21 landmarks representing different locations on the human hand, including the wrist, finger joints, and fingertips.

<p align="center">
  <img src="images/hand_landmarks.png" width="500" alt="MediaPipe hand landmarks">
</p>

<p align="center">
  <em>Figure 4. MediaPipe's 21 hand landmarks.</em>
</p>

Image Source: [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)

The model was configured to operate in VIDEO mode using the following parameters:


| Parameter | Value |
|---|---|
| Running Mode | VIDEO |
| Maximum Number of Hands | 1 |
| Minimum Detection Confidence | 0.5 |
| Minimum Hand Presence Confidence | 0.5 |
| Minimum Tracking Confidence | 0.5 |

Each frame is assigned an increasing timestamp in milliseconds, allowing MediaPipe to process consecutive video frames.

MediaPipe provides normalized landmark coordinates. For visualization and distance calculations, the horizontal and vertical coordinates are converted into pixel coordinates using the image width and height:

$$
x_{pixel} = x_{normalized} \cdot W
$$

$$
y_{pixel} = y_{normalized} \cdot H
$$

where W and H represent the image width and height.

The detected landmarks are connected using lines to display a visual representation of the hand skeleton. The program is configured to recognize gestures performed with the right hand while the palm faces the camera.

#### Frame Rate Calculation and Filtering

The processing frame rate is calculated using the elapsed time between consecutive processed frames:

$$
FPS = \frac{1}{\Delta t}
$$

Because the instantaneous frame rate can fluctuate, an exponential moving average is applied to produce a more stable displayed frame rate.

$$
y[n] = 0.9y[n-1] + 0.1x[n]
$$

where:

- $x[n]$ is the current instantaneous frame rate.
- $y[n-1]$ is the previous filtered frame rate.
- $y[n]$ is the updated filtered frame rate.

This is a first-order infinite impulse response (IIR) low-pass filter. The previous output is weighted by 0.9, while the current measurement is weighted by 0.1.

The filter reduces rapid fluctuations in the displayed frame rate without requiring a large buffer of previous measurements. It is applied only to the frame rate measurement and does not affect gesture classification.

#### Image Compression and Visualization

After processing, the camera image contains the detected hand landmarks, recognized gesture, command number, and filtered frame rate.

The image is encoded into JPEG format with a quality setting of 80 and made available to the local web interface. Camera processing continues independently of whether the web interface is open.


### 2.6 Gesture Recognition

The gesture recognition algorithm was adapted from the original ArduinoRoboticHandControl project. Rather than training a separate machine learning model for gesture classification, the algorithm uses the landmark coordinates provided by MediaPipe and applies predefined logical conditions.

#### Finger Position Detection

The index, middle, ring, and pinky fingers are classified as extended or contracted by comparing the vertical coordinate of each fingertip to its proximal interphalangeal (PIP) joint.

Since image coordinates increase downward, a finger is classified as extended when the vertical coordinate of its fingertip is less than that of its PIP joint.

| Finger | Fingertip Landmark | PIP Joint Landmark |
|---|---:|---:|
| Index | 8 | 6 |
| Middle | 12 | 10 |
| Ring | 16 | 14 |
| Pinky | 20 | 18 |

For example, the index finger is classified using the following condition:

```python
index_up = lm[8].y < lm[6].y
```

The same approach is applied to the remaining three fingers.

The thumb requires a different comparison because its movement is primarily horizontal when the palm faces the camera. The horizontal coordinates of landmarks 4 and 3 are compared, with the direction of the comparison depending on handedness.

#### Gesture Classification

After determining the individual finger positions, Boolean logic is used to classify ten predefined gestures. The OK gesture also uses a normalized distance comparison between the thumb and index fingertips.

| Command | Gesture |
|---:|---|
| 0 | Fist |
| 1 | One |
| 2 | Peace |
| 3 | Three |
| 4 | Four |
| 5 | Open Hand |
| 6 | Hang Loose |
| 7 | Love You |
| 8 | OK |
| 9 | Pointing Up |

For example, the Peace gesture is recognized when the index and middle fingers are extended while the thumb, ring, and pinky fingers are contracted.

```python
if not thumb_up and index_up and middle_up and not ring_up and not pinky_up:
    return 2, "Gesture 2: Two / Peace"
```

The algorithm returns a gesture number and description. The gesture number is passed to the servo controller, while the description is displayed on the processed camera image.

If the detected finger positions do not match a predefined gesture, no new servo command is sent. Repeated gesture commands are also avoided by comparing the recognized gesture with the previous command.

#### Algorithm Limitations

The algorithm relies primarily on two-dimensional landmark comparisons. As a result, recognition accuracy can be affected by hand rotation and palm orientation.

The system is therefore configured to recognize gestures performed with the right hand while the palm faces the camera.


### 2.7 PWM Servo Control

The five SG90 servo motors are controlled using pulse width modulation (PWM) signals generated through the Raspberry Pi GPIO pins. PWM controls the position of each servo by changing the width of a repeating digital pulse.

The GPIO Zero library is used to convert commanded servo angles into the corresponding PWM signals.

#### PWM Configuration

| Parameter | Value |
|---|---:|
| Minimum Pulse Width | 1.0 ms |
| Maximum Pulse Width | 2.2 ms |
| PWM Period | 20 ms |
| PWM Frequency | 50 Hz |
| Commanded Angle Range | 0 to 180 degrees |

The PWM frequency is calculated using:

$$
f = \frac{1}{T} = \frac{1}{0.020} = 50 \text{ Hz}
$$

The frequency remains constant while the pulse width changes depending on the commanded servo angle.

| Commanded Angle | Pulse Width |
|---:|---:|
| 0° | 1.0 ms |
| 90° | 1.6 ms |
| 180° | 2.2 ms |

The pulse width limits were determined through testing to provide an appropriate range of motion for the servo motors.

#### Servo Movement

Each recognized gesture is assigned a combination of extended and contracted finger positions. The servo controller loads the calibrated angles and generates the corresponding PWM signals.

The program keeps track of previously commanded finger positions to avoid unnecessary repeated commands.

Unlike the original project, the Raspberry Pi generates the PWM signals directly, eliminating the need for an Arduino.

### 2.8 Servo Calibration

Each finger requires different servo angles to fully extend and contract due to differences in fishing line tension, servo placement, and the mechanical assembly.

A separate calibration program, `servo_calibration.py`, was developed to allow the user to adjust each servo individually without modifying the source code.

The calibration program allows the user to select a finger, enter a specific servo angle, and make adjustments until the desired finger position is reached.

#### Calibration Commands

| Command | Function |
|---|---|
| 0 to 180 | Set the commanded servo angle |
| + / - | Adjust the angle by 5 degrees |
| ++ / -- | Adjust the angle by 1 degree |
| up | Save the extended position |
| down | Save the contracted position |
| ok | Save the intermediate index finger position |
| stop | Release the servo |
| back | Return to the main menu |

The calibrated positions are saved in `servo_positions.json`. The main servo controller automatically loads these values when the program starts.

The calibration program also checks that the saved angles are within the configured range and that the contracted position is less than the extended position.

Storing the calibration values separately from the source code makes the system easier to maintain. If a servo is replaced or the fishing line tension is adjusted, the affected finger can be recalibrated without changing the gesture recognition or servo control programs.

During calibration, the user must observe the physical movement of each finger to avoid excessive tension, mechanical collisions, or servo stalling.

Proper servo calibration minimizes interference between fingers. The servo controller also includes a movement sequence to reduce the risk of collisions between the thumb and middle finger.

### 2.9 Standalone Operation and User Interface

One of the main objectives of this project was to allow the robotic hand to operate independently without requiring an external computer or Arduino.

A systemd service was created to allow the hand tracking program to run in the background on the Raspberry Pi. The service can be started and stopped without opening the Python source code or manually activating the virtual environment.

Three desktop shortcuts were created to simplify operation:

| Shortcut | Function |
|---|---|
| Start Robotic Hand | Starts gesture recognition and servo control |
| Stop Robotic Hand | Stops the program and releases GPIO resources |
| View Robotic Hand | Opens the live camera preview |

The user interface was developed using HTML and CSS and is hosted locally on the Raspberry Pi using Python's HTTP server.

The interface can be accessed through a web browser at:

http://localhost:8080

The interface displays the following information:

- Live camera feed
- Detected hand landmarks
- Recognized gesture
- Gesture command number
- Processing frame rate

The web server operates in a separate thread, allowing gesture recognition and servo control to continue even when the browser is closed.

The robotic hand does not start automatically when the Raspberry Pi boots. This allows the Raspberry Pi to be used for other applications when the robotic hand is not needed.

### 2.10 Installation and Setup Instructions

The following instructions describe how to install, configure, and operate the robotic hand on a Raspberry Pi 5.

#### Step 1: Clone the Repository

Open a terminal on the Raspberry Pi and run:

```bash
cd ~
git clone https://github.com/WesleyRicaporte/RoboticHand.git
cd RoboticHand
```

Access to the repository is required if it is private.

#### Step 2: Install System Dependencies

```bash
sudo apt update
sudo apt install python3-venv python3-pip python3-numpy python3-gpiozero python3-lgpio git
```

#### Step 3: Create a Virtual Environment

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
```

The system-site-packages option allows the virtual environment to access the GPIO libraries installed on the Raspberry Pi.

#### Step 4: Install Python Dependencies

```bash
python -m pip install -r requirements.txt
```

The required MediaPipe hand landmark model is included in the models directory.

#### Step 5: Connect the Hardware

Connect the USB camera and the five servo motors according to the GPIO pin assignments provided in Section 2.2.

Use a separate 5V power supply for the servo motors and connect its ground to the Raspberry Pi ground. Verify all electrical connections before applying power.

#### Step 6: Calibrate the Servos

Run the calibration program:

```bash
python servo_calibration.py
```

Select each finger and determine its extended and contracted positions. Save the corresponding angles using the calibration commands described in Section 2.8.

The index finger also requires an intermediate position for the OK gesture.

Adjust the angles gradually and observe the physical movement to avoid excessive tension or mechanical interference.

#### Step 7: Test the Gestures

Run the manual gesture testing program:

```bash
python gesture_test.py
```

Select each gesture individually to verify that the robotic hand performs the correct movements before using camera-based control.

#### Step 8: Run Hand Gesture Recognition

```bash
python hand_tracking.py
```

Open a web browser on the Raspberry Pi and navigate to:

http://localhost:8080

The robotic hand should respond to recognized gestures while displaying the processed camera feed.

Press Ctrl+C in the terminal to stop the program.

#### Step 9: Configure Standalone Operation (Optional)

The setup directory contains the systemd service and desktop shortcuts.

Open the service configuration:

```bash
nano setup/robotic-hand.service
```

Modify the User, WorkingDirectory, and ExecStart fields to match the username and project location on the Raspberry Pi.

Install the service:

```bash
sudo cp setup/robotic-hand.service /etc/systemd/system/
sudo systemctl daemon-reload
```

Start the robotic hand:

```bash
sudo systemctl start robotic-hand
```

Stop the robotic hand:

```bash
sudo systemctl stop robotic-hand
```

The service should remain disabled at startup so that the Raspberry Pi can be used for other applications.

```bash
sudo systemctl disable robotic-hand
```

#### Step 10: Install Desktop Shortcuts (Optional)

```bash
mkdir -p ~/Desktop
cp setup/*.desktop ~/Desktop/
chmod +x ~/Desktop/*-robotic-hand.desktop
```

The desktop shortcuts allow the user to start the robotic hand, stop the robotic hand, and open the live camera preview without manually entering terminal commands.

#### Safety and Operating Notes

- Verify all electrical connections before applying power.
- Use an external power supply for the servo motors.
- Recalibrate the servos if the mechanical assembly is modified.
- Stop the system if a servo stalls or produces unusual noise.
- Stop the systemd service before running the calibration or manual testing programs.
- Do not run multiple servo control programs simultaneously.


## 3. Results

### 3.1 Gesture Recognition Results

All ten predefined gestures were successfully demonstrated using the completed robotic hand.

| Command | Gesture | Result |
|---:|---|---|
| 0 | Fist | Successful |
| 1 | One | Successful |
| 2 | Peace | Successful |
| 3 | Three | Successful |
| 4 | Four | Successful |
| 5 | Open Hand | Successful |
| 6 | Hang Loose | Successful |
| 7 | Love You | Successful |
| 8 | OK | Successful |
| 9 | Pointing Up | Successful |

Gesture recognition was most reliable when the right hand was positioned upright with the palm facing the camera. Hand rotation and partially obstructed fingers occasionally caused incorrect recognition.

### 3.2 Processing Performance

During initial camera testing, the Raspberry Pi 5 achieved approximately 18.7 frames per second (FPS) at a resolution of 640 × 480 pixels.

The completed system was capable of performing real-time hand tracking, gesture recognition, and servo control on a single device.

The processing frame rate decreased during certain gesture transitions due to the programmed servo movement delays.

### 3.3 Challenges and Limitations

Several challenges were encountered during the development and testing of the robotic hand.

- **Servo Calibration:** Incorrect servo angles and excessive fishing line tension initially caused the servos to stall and produce unwanted noise. Adjusting the pulse width limits and calibrating each finger individually improved operation.

- **Mechanical Failure:** The ring finger servo failed during testing and required replacement.

- **Hand Orientation:** Gesture recognition was less reliable when the hand was rotated or the fingers were obstructed.

- **Processing Delays:** Certain gesture transitions required additional servo movement time, temporarily reducing the processing frame rate.

- **Position Feedback:** The system does not measure the actual position of each robotic finger and relies on accurate servo calibration.

Despite these limitations, the completed system successfully demonstrated all ten predefined gestures.

### 3.4 System Demonstration

The following demonstration shows the completed robotic hand recognizing and replicating hand gestures in real time using the Raspberry Pi 5.

<p align="center">
  <img src="images/robotic_hand_demo.gif" width="650" alt="Robotic hand demonstration">
</p>

<p align="center">
  <em>Figure 5. Real-time hand gesture recognition and robotic hand control.</em>
</p>

## 4. Conclusion

This project successfully demonstrated real-time hand gesture recognition and robotic hand control using a Raspberry Pi 5. By combining image processing, landmark-based gesture recognition, and PWM servo control on a single device, the need for an external computer and Arduino was eliminated. The completed system successfully replicated all ten predefined gestures and provided a standalone platform that is easy to operate, calibrate, and maintain.

Future improvements could include improving gesture recognition at different hand orientations, reducing delays between gesture transitions, and implementing continuous finger tracking rather than relying on predefined gestures. Additional testing could also be performed to quantify recognition accuracy and system response time.

## 5. References

1. Joshua Thomas. *Arduino Robotic Hand Control*. GitHub.
   - https://github.com/TallesSantosCUBoulder/ArduinoRoboticHandControl

2. Google. *MediaPipe Hand Landmarker Documentation*.
   - https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker

3. OpenCV. *VideoCapture Documentation*.
   - https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html

4. Raspberry Pi. *Raspberry Pi Hardware and GPIO Documentation*.
   - https://www.raspberrypi.com/documentation/computers/raspberry-pi.html

5. GPIO Zero. *Output Devices and AngularServo Documentation*.
   - https://gpiozero.readthedocs.io/en/v2.0.1/api_output.html

6. GPIO Zero. *Pin Factory and LGPIO Documentation*.
   - https://gpiozero.readthedocs.io/en/v2.0.1/api_pins.html

7. Python. *HTTP Server Documentation*.
   - https://docs.python.org/3/library/http.server.html
