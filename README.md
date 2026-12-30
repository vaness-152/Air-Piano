# Air Piano 

An interactive virtual piano application that allows users to play piano using hand gestures or a computer keyboard.

## Overview

Air Piano uses computer vision and hand tracking to detect finger movements and turn them into piano notes. Users can interact with a virtual piano through a webcam or use keyboard controls.

## Features

- **Gesture Mode:** Play piano using hand movements and fingertip tracking.
- **Keyboard Mode:** Play notes using number keys.
- **Black Keys:** Access black piano keys using Shift + number keys.
- **Learn Mode:** Practice songs with highlighted target notes and progress tracking.
- **Free Play:** Play notes without following a song.
- **Two-Hand Support:** Track both hands with five fingertips per hand.
- **Piano Sounds:** Play audio samples for individual piano notes.

## Technologies Used

- Python
- OpenCV
- MediaPipe
- Pygame
- NumPy

## Songs Available

- Jingle Bells
- Twinkle Twinkle Little Star
- Happy Birthday

## Installation

1. Clone this repository:

   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   cd mediapipe-project
   ```

2. Create a virtual environment:

   ```bash
   python3 -m venv venv
   ```

3. Activate the environment:

   ```bash
   source venv/bin/activate
   ```

4. Install the required packages:

   ```bash
   pip install opencv-contrib-python==4.11.0.86 mediapipe==0.10.21 numpy==1.26.4 pygame==2.6.1 mido
   ```

5. Make sure the `piano_samples/` folder contains the required WAV files.

## How to Run

```bash
python air_piano.py
```

## Controls

| Key | Function |
|---|---|
| K | Keyboard Mode |
| G | Gesture Mode |
| M | Select Song |
| L | Toggle Learn Mode |
| R | Replay Song |
| Q | Quit |
| 1-0 | Play white keys |
| Shift + number | Play black keys |

## Author

Personal project developed independently to explore computer vision, hand tracking, and interactive applications.