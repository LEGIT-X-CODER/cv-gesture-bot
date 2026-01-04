import socket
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

# ==== Command mapping ====
movement_keys = {
    'w': 'FORWARD',
    'a': 'LEFT',
    's': 'BACKWARD',
    'd': 'RIGHT'
}

speed_keys = {
    '0': '0', '1': '1', '2': '2', '3': '3', '4': '4',
    '5': '5', '6': '6', '7': '7', '8': '8', '9': '9',
    'q': 'q'  # 100%
}

last_command_sent = None
last_speed_command = "None"

print("🎮 Keyboard Control Started!")
print("Controls:")
print(" W/A/S/D: Move | SPACE/X: STOP | 0-9/Q: Speed | ESC: Quit")
print(" Combinations: W+A/D, S+A/D for diagonal movements")

def get_combination_command():
    """Determine the movement command based on pressed keys."""
    w = keyboard.is_pressed('w')
    a = keyboard.is_pressed('a')
    s = keyboard.is_pressed('s')
    d = keyboard.is_pressed('d')
    space = keyboard.is_pressed('space')
    x_key = keyboard.is_pressed('x')

    # If space or x pressed, stop immediately
    if space or x_key:
        return "STOP"

    # Diagonal movements
    if w and a:
        return "FORWARD_LEFT"
    elif w and d:
        return "FORWARD_RIGHT"
    elif s and a:
        return "BACKWARD_LEFT"
    elif s and d:
        return "BACKWARD_RIGHT"
    # Single movements
    elif w:
        return "FORWARD"
    elif s:
        return "BACKWARD"
    elif a:
        return "LEFT"
    elif d:
        return "RIGHT"
    else:
        return "STOP"

while True:
    try:
        # Check movement
        command = get_combination_command()
        if command != last_command_sent:
            sock.sendto(command.encode(), (ESP32_IP, ESP32_PORT))
            last_command_sent = command
            print(f"📤 Sent movement: {command}")
        
        # Check speed
        for key, speed_command in speed_keys.items():
            if keyboard.is_pressed(key):
                if speed_command != last_speed_command:
                    sock.sendto(speed_command.encode(), (ESP32_IP, ESP32_PORT))
                    last_speed_command = speed_command
                    print(f"🎛️ Sent speed: {speed_command}")
                break  # Only one speed key at a time

        # Exit
        if keyboard.is_pressed('esc'):
            print("👋 Exiting...")
            break

        time.sleep(0.05)  # Small delay to prevent CPU overload

    except KeyboardInterrupt:
        break

sock.close()