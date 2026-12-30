
import cv2
import mediapipe as mp
import pygame
import os
import time

# ==========================================
# 1. INITIAL SETUP
# ==========================================

pygame.mixer.init()

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

# Load piano sounds
piano_sounds = {}

notes = [
    "C4", "Cs4", "D4", "Ds4", "E4", "F4",
    "Fs4", "G4", "Gs4", "A4", "As4", "B4",
    "C5", "Cs5", "D5", "Ds5", "E5", "F5",
    "Fs5", "G5", "Gs5", "A5", "As5", "B5"
]

for note in notes:
    sound_path = os.path.join("piano_samples", note + ".wav")

    if os.path.exists(sound_path):
        piano_sounds[note] = pygame.mixer.Sound(sound_path)
    else:
        print("Missing sound:", sound_path)


# ==========================================
# 2. KEYBOARD MODE
# ==========================================

# Normal number keys play white keys
keyboard_notes = {
    ord("1"): "C4",
    ord("2"): "D4",
    ord("3"): "E4",
    ord("4"): "F4",
    ord("5"): "G4",
    ord("6"): "A4",
    ord("7"): "B4",
    ord("8"): "C5",
    ord("9"): "D5",
    ord("0"): "E5"
}

# Shift + number keys play black keys
shift_keyboard_notes = {
    ord("!"): "Cs4",
    ord("@"): "Ds4",
    ord("$"): "Fs4",
    ord("%"): "Gs4",
    ord("^"): "As4",
    ord("*"): "Cs5",
    ord("("): "Ds5"
}


# ==========================================
# 3. LEARN MODE SONGS
# ==========================================

songs = {

    "Jingle Bells": [
        "E4", "E4", "E4",
        "E4", "E4", "E4",
        "E4", "G4", "C4", "D4", "E4",
        "F4", "F4", "F4", "F4",
        "F4", "E4", "E4", "E4",
        "E4", "D4", "D4", "E4", "D4", "G4"
    ],

    "Twinkle Twinkle Little Star": [
        "C4", "C4", "G4", "G4",
        "A4", "A4", "G4",
        "F4", "F4", "E4", "E4",
        "D4", "D4", "C4"
    ],

    "Happy Birthday": [
        "C4", "C4", "D4", "C4", "F4", "E4",
        "C4", "C4", "D4", "C4", "G4", "F4",
        "C4", "C4", "C5", "A4", "F4", "E4", "D4"
    ]
}

song_names = list(songs.keys())

selected_song = 0
current_song = songs[song_names[selected_song]]
current_note = 0

learn_mode = True
playing_mode = "GESTURE"


# ==========================================
# 4. PIANO KEYBOARD DESIGN
# ==========================================

keyboard_top = 20
keyboard_bottom = 270

white_keys = [
    "C4", "D4", "E4", "F4", "G4", "A4", "B4",
    "C5", "D5", "E5", "F5", "G5", "A5", "B5"
]

black_keys = [
    "Cs4", "Ds4", "Fs4", "Gs4", "As4",
    "Cs5", "Ds5", "Fs5", "Gs5", "As5"
]

black_positions = [0, 1, 3, 4, 5, 7, 8, 10, 11, 12]


def draw_keyboard(image, target_note=None):
    """Draw white and black virtual piano keys."""

    height, width, _ = image.shape
    key_width = width / len(white_keys)

    # Draw white keys
    for i, note in enumerate(white_keys):

        x1 = int(i * key_width)
        x2 = int((i + 1) * key_width)

        if note == target_note:
            color = (80, 220, 80)
        else:
            color = (255, 255, 255)

        cv2.rectangle(
            image,
            (x1, keyboard_top),
            (x2, keyboard_bottom),
            color,
            -1
        )

        cv2.rectangle(
            image,
            (x1, keyboard_top),
            (x2, keyboard_bottom),
            (0, 0, 0),
            2
        )

        cv2.putText(
            image,
            note,
            (x1 + 5, keyboard_bottom - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (0, 0, 0),
            1
        )

    # Draw black keys over white keys
    black_width = int(key_width * 0.55)
    black_height = int((keyboard_bottom - keyboard_top) * 0.62)

    for i, note in enumerate(black_keys):

        position = black_positions[i]
        center_x = int((position + 1) * key_width)

        x1 = center_x - black_width // 2
        x2 = center_x + black_width // 2

        if note == target_note:
            color = (80, 220, 80)
        else:
            color = (20, 20, 20)

        cv2.rectangle(
            image,
            (x1, keyboard_top),
            (x2, keyboard_top + black_height),
            color,
            -1
        )

        cv2.rectangle(
            image,
            (x1, keyboard_top),
            (x2, keyboard_top + black_height),
            (255, 255, 255),
            1
        )

        cv2.putText(
            image,
            note,
            (x1 + 2, keyboard_top + black_height - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.28,
            (255, 255, 255),
            1
        )


# ==========================================
# 5. FIND PIANO KEY FROM FINGER POSITION
# ==========================================

def find_key(x, y, width):
    """Find the piano key underneath a fingertip."""

    if y < keyboard_top or y > keyboard_bottom:
        return None

    key_width = width / len(white_keys)

    # Check black keys first
    black_width = key_width * 0.55
    black_height = (keyboard_bottom - keyboard_top) * 0.62

    for i, note in enumerate(black_keys):

        position = black_positions[i]
        center_x = (position + 1) * key_width

        if (
            center_x - black_width / 2 <= x <= center_x + black_width / 2
            and y <= keyboard_top + black_height
        ):
            return note

    # Check white keys
    key_index = int(x / key_width)

    if 0 <= key_index < len(white_keys):
        return white_keys[key_index]

    return None


# ==========================================
# 6. PLAY NOTES AND LEARN MODE
# ==========================================

message = ""
message_time = 0


def play_note(note):
    """Play the selected piano sound."""

    if note in piano_sounds:
        piano_sounds[note].play()
    else:
        print("Sound not available:", note)


def handle_note(note):
    """Handle notes in Free Play or Learn Mode."""

    global current_note, message, message_time

    if not learn_mode:
        play_note(note)

        message = "Playing: " + note
        message_time = time.time()
        return

    if current_note >= len(current_song):
        return

    target = current_song[current_note]

    if note == target:

        play_note(note)
        current_note += 1

        message = "CORRECT!"
        message_time = time.time()

        if current_note >= len(current_song):
            message = "SONG COMPLETED!"

    else:

        play_note(note)

        message = "TRY AGAIN! Target: " + target
        message_time = time.time()


# ==========================================
# 7. SONG SELECTION MENU
# ==========================================

def show_song_menu():
    """Display the song menu and select using number keys."""

    global selected_song, current_song, current_note

    while True:

        success, image = cap.read()

        if not success:
            continue

        image = cv2.flip(image, 1)

        height, width, _ = image.shape

        # Menu background
        cv2.rectangle(
            image,
            (width // 2 - 300, 80),
            (width // 2 + 300, 450),
            (35, 35, 35),
            -1
        )

        cv2.putText(
            image,
            "SELECT A SONG",
            (width // 2 - 160, 150),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 255),
            2
        )

        # Display all three songs
        for i, name in enumerate(song_names):

            y = 230 + i * 75

            color = (100, 255, 100)

            if i == selected_song:
                color = (0, 255, 255)

            cv2.putText(
                image,
                str(i + 1) + ". " + name,
                (width // 2 - 250, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                color,
                2
            )

        cv2.putText(
            image,
            "Press 1-3 to select a song",
            (width // 2 - 170, 400),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            1
        )

        cv2.putText(
            image,
            "Press Q to return",
            (width // 2 - 110, 430),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1
        )

        cv2.imshow("Air Piano", image)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            return

        if ord("1") <= key <= ord("3"):

            selected_song = int(chr(key)) - 1

            current_song = songs[song_names[selected_song]]
            current_note = 0

            print("Selected song:", song_names[selected_song])

            return


# ==========================================
# 8. START CAMERA
# ==========================================

cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    print("Could not open camera.")
    raise SystemExit


# ==========================================
# 9. FINGER TRACKING SETTINGS
# ==========================================

# Fingertip landmark IDs
finger_tips = [4, 8, 12, 16, 20]

previous_positions = {}
last_press_time = {}

tap_threshold = 0.015
cooldown = 0.25


# ==========================================
# 10. MAIN AIR PIANO LOOP
# ==========================================

print("\nAIR PIANO STARTED!")
print("--------------------------------")
print("K = Keyboard Mode")
print("G = Gesture Mode")
print("M = Select Song")
print("L = Toggle Learn Mode")
print("R = Replay Song")
print("Q = Quit")
print("--------------------------------")

running = True

while running:

    success, image = cap.read()

    if not success:
        break

    # Mirror the camera
    image = cv2.flip(image, 1)

    height, width, _ = image.shape

    # Convert image from BGR to RGB
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb_image)

    # Get the next target note
    target_note = None

    if learn_mode and current_note < len(current_song):
        target_note = current_song[current_note]

    # Draw the piano keyboard
    draw_keyboard(image, target_note)

    # ======================================
    # GESTURE MODE
    # ======================================

    if playing_mode == "GESTURE":

        if results.multi_hand_landmarks:

            for hand_number, hand_landmarks in enumerate(
                results.multi_hand_landmarks
            ):

                mp_drawing.draw_landmarks(
                    image,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                # Track all five fingertips
                for finger_id in finger_tips:

                    landmark = hand_landmarks.landmark[finger_id]

                    x = int(landmark.x * width)
                    y = int(landmark.y * height)

                    finger_key = (hand_number, finger_id)

                    cv2.circle(
                        image,
                        (x, y),
                        10,
                        (0, 255, 255),
                        -1
                    )

                    current_y = landmark.y

                    if finger_key in previous_positions:

                        previous_y = previous_positions[finger_key]

                        # Detect downward finger movement
                        movement = current_y - previous_y

                        now = time.time()

                        last_time = last_press_time.get(
                            finger_key, 0
                        )

                        if (
                            movement > tap_threshold
                            and now - last_time > cooldown
                        ):

                            pressed_note = find_key(x, y, width)

                            if pressed_note is not None:

                                handle_note(pressed_note)

                                last_press_time[finger_key] = now

                    previous_positions[finger_key] = current_y

        else:
            previous_positions.clear()

    # ======================================
    # MODE DISPLAY
    # ======================================

    cv2.putText(
        image,
        "MODE: " + playing_mode,
        (20, 320),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    # Show keyboard layout
    if playing_mode == "KEYBOARD":

        cv2.putText(
            image,
            "1:C4 2:D4 3:E4 4:F4 5:G4",
            (20, 355),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            1
        )

        cv2.putText(
            image,
            "6:A4 7:B4 8:C5 9:D5 0:E5",
            (20, 385),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            1
        )

        cv2.putText(
            image,
            "Shift+1:Cs4 Shift+2:Ds4 Shift+4:Fs4",
            (20, 415),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1
        )

        cv2.putText(
            image,
            "Shift+5:Gs4 Shift+6:As4 Shift+8:Cs5 Shift+9:Ds5",
            (20, 445),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

    # ======================================
    # LEARN MODE DISPLAY
    # ======================================

    if learn_mode:

        cv2.putText(
            image,
            "LEARN MODE: " + song_names[selected_song],
            (20, 485),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (100, 255, 100),
            2
        )

        progress = current_note
        total = len(current_song)

        cv2.putText(
            image,
            "Progress: " + str(progress) + " / " + str(total),
            (20, 520),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Progress bar
        bar_width = 350
        filled_width = int(bar_width * progress / total)

        cv2.rectangle(
            image,
            (20, 540),
            (20 + bar_width, 560),
            (255, 255, 255),
            2
        )

        cv2.rectangle(
            image,
            (20, 540),
            (20 + filled_width, 560),
            (0, 255, 0),
            -1
        )

        if target_note:

            cv2.putText(
                image,
                "NEXT NOTE: " + target_note,
                (20, 600),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

        else:

            cv2.putText(
                image,
                "SONG COMPLETED!",
                (20, 600),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

    else:

        cv2.putText(
            image,
            "FREE PLAY",
            (20, 485),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

    # ======================================
    # MESSAGE DISPLAY
    # ======================================

    if time.time() - message_time < 1.5:

        cv2.putText(
            image,
            message,
            (width // 2 - 180, 330),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    # ======================================
    # CONTROL DISPLAY
    # ======================================

    cv2.putText(
        image,
        "K: Keyboard | G: Gesture | M: Songs | L: Learn | R: Replay | Q: Quit",
        (20, height - 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1
    )

    cv2.imshow("Air Piano", image)

    # Read keyboard input
    key = cv2.waitKey(1) & 0xFF

    # ======================================
    # CONTROL INPUTS
    # ======================================

    if key == ord("q"):

        running = False

    elif key == ord("k"):

        playing_mode = "KEYBOARD"
        print("Keyboard Mode activated")

    elif key == ord("g"):

        playing_mode = "GESTURE"

        previous_positions.clear()
        last_press_time.clear()

        print("Gesture Mode activated")

    elif key == ord("m"):

        show_song_menu()

        previous_positions.clear()
        last_press_time.clear()

    elif key == ord("l"):

        learn_mode = not learn_mode
        print("Learn Mode:", learn_mode)

    elif key == ord("r"):

        current_note = 0

        previous_positions.clear()
        last_press_time.clear()

        print("Song restarted")

    # ======================================
    # PLAY NOTES USING KEYBOARD
    # ======================================

    elif playing_mode == "KEYBOARD":

        # Normal number keys play white keys
        if key in keyboard_notes:

            pressed_note = keyboard_notes[key]
            handle_note(pressed_note)

        # Shift + number keys play black keys
        elif key in shift_keyboard_notes:

            pressed_note = shift_keyboard_notes[key]
            handle_note(pressed_note)


# ==========================================
# 11. CLOSE EVERYTHING
# ==========================================

cap.release()
cv2.destroyAllWindows()

hands.close()
pygame.mixer.quit()

print("Air Piano closed.")
