# Real-Time Posture Detection

A real-time posture monitoring system using Python, OpenCV, and MediaPipe Pose.

## Features

- Real-time posture detection using webcam
- Detects shoulder tilt
- Detects forward head posture
- Uses calibration to establish the user's normal posture
- Gives an alert when bad posture is maintained for several seconds

## Technologies Used

- Python
- OpenCV
- MediaPipe

## How It Works

The system uses MediaPipe Pose to detect upper-body landmarks such as the
nose and shoulders.

During calibration, the system establishes a baseline posture. It then
compares the user's current posture against this baseline.

If poor posture is detected for a certain amount of time, the system
displays a "SIT STRAIGHT!" warning.

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL