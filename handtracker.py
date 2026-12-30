
import cv2
import mediapipe as mp

# Import MediaPipe drawing tools and hand tracking solutions
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mphands = mp.solutions.hands

# Open the default webcam (0 means built-in camera)
cap = cv2.VideoCapture(0)

# Initialize MediaPipe Hands to detect and track hands
hands = mphands.Hands()

# Continuously capture video from the webcam
while True:

    # Read one frame from the webcam
    data, image = cap.read()

    # Check whether the camera successfully captured an image
    if not data:
        print("Cannot access camera. Check camera permission.")
        break

    # Flip the image horizontally (mirror effect)
    image = cv2.flip(image, 1)

    # Convert image from BGR (OpenCV) to RGB (MediaPipe)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Process the image to detect hand landmarks
    results = hands.process(image)

    # Convert image back from RGB to BGR for OpenCV display
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # Check whether any hands were detected
    if results.multi_hand_landmarks:

        # Loop through each detected hand
        for hand_landmarks in results.multi_hand_landmarks:

            # Draw hand landmarks and connections on the image
            mp_drawing.draw_landmarks(
                image,
                hand_landmarks,
                mphands.HAND_CONNECTIONS
            )

    # Display the webcam video with hand tracking
    cv2.imshow('HandTracker', image)

    # Press Q to stop the webcam
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Close MediaPipe hand tracking
hands.close()

# Release the webcam
cap.release()

# Close all OpenCV windows
cv2.destroyAllWindows()
