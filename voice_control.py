import socket
import speech_recognition as sr  # pip install SpeechRecognition
import keyboard  # pip install keyboard
import time

# ==== UDP setup ====
ESP32_IP = "192.168.4.1"
ESP32_PORT = 1234
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Test connection
try:
    sock.sendto(b"CONNECTION_TEST", (ESP32_IP, ESP32_PORT))
    print(f"✅ Connected to ESP32 at {ESP32_IP}:{ESP32_PORT}")
except Exception as e:
    print(f"❌ Failed to connect: {e}")

# ==== Voice command mapping ====
movement_commands = {
    "forward": "FORWARD", "aage": "FORWARD", "aagey": "FORWARD",
    "backward": "BACKWARD", "peeche": "BACKWARD",
    "left": "LEFT", "baaye": "LEFT",
    "right": "RIGHT", "daaye": "RIGHT",
    "forward left": "FORWARD_LEFT", "aage baaye": "FORWARD_LEFT",
    "forward right": "FORWARD_RIGHT", "aage daaye": "FORWARD_RIGHT",
    "backward left": "BACKWARD_LEFT", "peeche baaye": "BACKWARD_LEFT",
    "backward right": "BACKWARD_RIGHT", "peeche daaye": "BACKWARD_RIGHT",
    "stop": "STOP", "ruk": "STOP"
}

speed_commands = {
    "0": "0", "1": "1", "2": "2", "3": "3", "4": "4",
    "5": "5", "6": "6", "7": "7", "8": "8", "9": "9",
    "q": "q", "slow": "0", "tezz": "q"
}

last_movement_command = None
last_speed_command = None

print("🎤 Voice Control Started!")
print("Press SPACE to speak, SHIFT to STOP, ESC to quit")

recognizer = sr.Recognizer()
mic = sr.Microphone()

def listen_for_command():
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        print("🎙️ Listening...")
        audio = recognizer.listen(source, phrase_time_limit=3)
    try:
        # Hindi + English support
        text = recognizer.recognize_google(audio, language="en-IN")
        print(f"🗣️ Heard: {text}")
        return text.lower()
    except Exception as e:
        print(f"❌ Could not recognize: {e}")
        return ""

while True:
    try:
        # Instant stop with SHIFT
        if keyboard.is_pressed('shift'):
            if last_movement_command != "STOP":
                sock.sendto("STOP".encode(), (ESP32_IP, ESP32_PORT))
                last_movement_command = "STOP"
                print("📤 Sent STOP (SHIFT key)")
            time.sleep(0.1)
            continue

        # Listen on SPACE
        if keyboard.is_pressed('space'):
            command_text = listen_for_command()

            # Check movement commands
            for key_phrase, cmd in movement_commands.items():
                if key_phrase in command_text:
                    if cmd != last_movement_command:
                        sock.sendto(cmd.encode(), (ESP32_IP, ESP32_PORT))
                        last_movement_command = cmd
                        print(f"📤 Sent movement: {cmd}")
                    break

            # Check speed commands
            for key_phrase, cmd in speed_commands.items():
                if key_phrase in command_text:
                    if cmd != last_speed_command:
                        sock.sendto(cmd.encode(), (ESP32_IP, ESP32_PORT))
                        last_speed_command = cmd
                        print(f"🎛️ Sent speed: {cmd}")
                    break

            time.sleep(0.5)  # small delay after speech

        # Exit
        if keyboard.is_pressed('esc'):
            print("👋 Exiting...")
            break

        time.sleep(0.05)

    except KeyboardInterrupt:
        break

sock.close()
  