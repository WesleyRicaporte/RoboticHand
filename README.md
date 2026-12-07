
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

Image Source: [Raspberry Pi 5 GPIO Pinout](INSERT_SOURCE_URL)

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

Before applying power, all connections should be checked with a multimeter to verify continuity, correct polarity, and the absence of short circuits.

