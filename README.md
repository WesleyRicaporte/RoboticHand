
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

