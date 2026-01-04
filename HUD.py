import cv2
import mediapipe as mp
import socket
import math
import random
import time
import numpy as np

# ==== UDP setup ====
ESP32_IP = "192.168.4.1"
ESP32_PORT = 1234
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

try:
    sock.sendto(b"CONNECTION_TEST", (ESP32_IP, ESP32_PORT))
    connected = True
except (socket.error, OSError):
    connected = False

# ==== Mediapipe setup (compatible with MediaPipe < 0.10.30) ====
# Using the classic solutions API which works with MediaPipe 0.10.0 - 0.10.29
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Check if drawing_styles module exists (available in some versions)
try:
    mp_drawing_styles = mp.solutions.drawing_styles
    HAS_DRAWING_STYLES = True
except AttributeError:
    # drawing_styles not available in older versions
    HAS_DRAWING_STYLES = False
    mp_drawing_styles = None

# Get HAND_CONNECTIONS
HAND_CONNECTIONS = mp_hands.HAND_CONNECTIONS

# Initialize hands detector with static_image_mode=False for video
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ==== UI Setup ====
quotes = [
    "Learning from gestures is learning from motion.",
    "Machines understand when humans move with meaning.",
    "A single gesture can speak louder than words.",
    "Technology with a human pulse feels alive.",
    "Precision meets personality — that’s real AI."
]
quote = random.choice(quotes)
font = cv2.FONT_HERSHEY_DUPLEX

last_speed = 0
fps_time = time.time()
frame_count = 0
fps = 0.0
last_command = "None"

cursor_visible = True
cursor_timer = time.time()

# ==== Helper ====
def calculate_distance(p1, p2):
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)

def send_udp(message):
    try:
        sock.sendto(message.encode(), (ESP32_IP, ESP32_PORT))
    except Exception as e:
        print("UDP send failed:", e)

# ==== Gesture recognition ====
def recognize_gesture(landmarks):
    fingers = []
    fingers.append(1 if landmarks.landmark[4].x < landmarks.landmark[3].x else 0)
    for tip in [8, 12, 16, 20]:
        fingers.append(1 if landmarks.landmark[tip].y < landmarks.landmark[tip - 2].y else 0)

    thumb_up, index_up = fingers[0] == 1, fingers[1] == 1
    middle_down = fingers[2] == 0
    ring_down = fingers[3] == 0
    pinky_down = fingers[4] == 0

    if thumb_up and index_up and middle_down and ring_down and pinky_down:
        pinch = calculate_distance(landmarks.landmark[4], landmarks.landmark[8])
        pinch = max(0.02, min(0.25, pinch))
        speed = int(((pinch - 0.02) / (0.25 - 0.02)) * 100)
        if speed >= 100:
            return "SPEED", "q", speed
        else:
            return "SPEED", str(speed // 10), speed

    if fingers == [0,1,0,0,0]: return "FORWARD", None, None
    if fingers == [0,1,1,0,0]: return "LEFT", None, None
    if fingers == [0,1,1,1,0]: return "RIGHT", None, None
    if fingers == [0,1,1,1,1]: return "BACKWARD", None, None
    if fingers == [0,0,0,0,0]: return "STOP", None, None
    return "STOP", None, None

# ==== Camera setup ====
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("ERROR: Camera not found! Please check your camera connection.")
    print("Trying camera index 1...")
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("ERROR: No camera available!")
        exit(1)
print("🧠 Retro Console Gesture Interface Active")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    h, w, _ = frame.shape
    console_width = 400
    total_width = w + console_width
    console = np.zeros((h, console_width, 3), dtype=np.uint8)

    # FPS calculation
    frame_count += 1
    time_diff = time.time() - fps_time
    if time_diff >= 1.0:
        fps = frame_count / time_diff if time_diff > 0 else 0.0
        fps_time = time.time()
        frame_count = 0

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks (compatible with both old and new MediaPipe versions)
            try:
                if HAS_DRAWING_STYLES and mp_drawing_styles is not None:
                    # Newer MediaPipe API with styles
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        HAND_CONNECTIONS,
                        mp_drawing_styles.get_default_hand_landmarks_style(),
                        mp_drawing_styles.get_default_hand_connections_style()
                    )
                else:
                    # Older MediaPipe API (backward compatible)
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        HAND_CONNECTIONS
                    )
            except Exception as e:
                # Fallback if drawing fails - just continue without drawing
                print(f"Drawing warning: {e}")
            
            gesture, cmd, speed = recognize_gesture(hand_landmarks)

            if gesture == "SPEED" and cmd:
                last_speed = speed
                send_udp(cmd)
                last_command = f"Speed {speed}% ({cmd})"
            elif gesture:
                send_udp(gesture)
                last_command = gesture

    # === Retro Console ===
    color_text = (0, 255, 170)
    color_dim = (0, 180, 120)
    color_warn = (0, 0, 255)
    y = 50
    x0 = 20

    cv2.putText(console, "NEXT-GEN Gesture Control v2", (x0, y), font, 0.6, color_text, 1)
    y += 30
    cv2.putText(console, "────────────────────────────", (x0, y), font, 0.5, color_dim, 1)
    y += 40

    cv2.putText(console, "STATUS >", (x0, y), font, 0.6, color_dim, 1)
    cv2.putText(console, "Connected" if connected else "Disconnected",
                (x0 + 130, y), font, 0.6,
                (0,255,0) if connected else color_warn, 1)
    y += 40

    cv2.putText(console, "LAST CMD >", (x0, y), font, 0.6, color_dim, 1)
    y += 25
    cv2.putText(console, f"{last_command}", (x0 + 20, y), font, 0.6, color_text, 1)
    y += 40

    cv2.putText(console, "SPEED >", (x0, y), font, 0.6, color_dim, 1)
    y += 25
    bar_len = int((last_speed / 100) * (console_width - 80))
    cv2.rectangle(console, (x0, y), (x0 + console_width - 80, y + 15), (0, 60, 0), 1)
    cv2.rectangle(console, (x0, y), (x0 + bar_len, y + 15), (0, 255, 120), -1)
    y += 40

    cv2.putText(console, f"FPS >", (x0, y), font, 0.6, color_dim, 1)
    cv2.putText(console, f"{fps:.1f}", (x0 + 80, y), font, 0.6, color_text, 1)
    y += 50

    cv2.putText(console, "────────────────────────────", (x0, y), font, 0.5, color_dim, 1)
    y += 40

    # Cursor blink for human feel
    if time.time() - cursor_timer > 0.5:
        cursor_visible = not cursor_visible
        cursor_timer = time.time()

    quote_text = quote + (" _" if cursor_visible else "")
    cv2.putText(console, "> " + quote_text, (x0, y), font, 0.45, (0, 255, 170), 1)

    # === Combine feed + console ===
    combined = np.zeros((h, total_width, 3), dtype=np.uint8)
    combined[:, :w] = frame
    combined[:, w:] = console

    cv2.imshow("NEXT-GEN Gesture Control", combined)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
sock.close()
print("👋 Retro Console Interface Closed Gracefully.")
