import cv2
import mediapipe as mp # type: ignore
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

keyboard = [
    ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
    ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
    ['Z', 'X', 'C', 'V', 'B', 'N', 'M', 'BACKSPACE']
]

def draw_keyboard(img):
    x, y = 100, 250
    key_width = 40
    key_height = 60
    for row in keyboard:
        for key in row:
            if key == 'BACKSPACE':
                cv2.rectangle(img, (x, y), (x + key_width * 4, y + key_height), (0, 0, 0), 2)
                cv2.putText(img, key, (x + 5, y + 40), cv2.FONT_HERSHEY_TRIPLEX, 0.8, (0, 0, 255), 2)
                x += key_width * 2 + 10
            else:
                cv2.rectangle(img, (x, y), (x + key_width, y + key_height), (0, 0, 0), 2)
                cv2.putText(img, key, (x + 15, y + 40), cv2.FONT_HERSHEY_TRIPLEX, 0.8, (0, 0, 255), 2)
                x += key_width + 10
        x = 100
        y += key_height + 10

def get_clicked_key(x, y):
    key_width = 45
    key_height = 60
    x_start = 100
    y_start = 250
    for i, row in enumerate(keyboard):
        for j, key in enumerate(row):
            if key == 'BACKSPACE':
                key_x = x_start + j * (key_width + 10)
                key_y = y_start + i * (key_height + 10)
                if key_x < x < key_x + key_width * 2 and key_y < y < key_y + key_height:
                    return key
            else:
                key_x = x_start + j * (key_width + 10)
                key_y = y_start + i * (key_height + 10)
                if key_x < x < key_x + key_width and key_y < y < key_y + key_height:
                    return key
    return None

cv2.namedWindow('Virtual Keyboard', cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty('Virtual Keyboard', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
cap = cv2.VideoCapture(0)
text = ''
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    draw_keyboard(frame)
    cv2.rectangle(frame, (100, 150), (590, 220), (0, 0, 0), 2)
    cv2.putText(frame, text, (110, 190), cv2.FONT_HERSHEY_TRIPLEX, 1.2, (0, 0, 255), 2)
    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)
            x = int(hand_lms.landmark[8].x * frame.shape[1])
            y = int(hand_lms.landmark[8].y * frame.shape[0])
            cv2.circle(frame, (x, y), 10, (0, 255, 0), -1)
            clicked_key = get_clicked_key(x, y)
            thumb_tip = hand_lms.landmark[4]
            index_tip = hand_lms.landmark[8]
            distance = ((thumb_tip.x - index_tip.x) ** 2 + (thumb_tip.y - index_tip.y) ** 2) ** 0.5
            if clicked_key and distance < 0.05:
                if clicked_key == 'BACKSPACE':
                    text = text[:-1]
                else:
                    text += clicked_key
    cv2.imshow('Virtual Keyboard', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Typed text:", text)

