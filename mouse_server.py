# run this on the pc you want to control the mouse of
import socket
from pynput.mouse import Controller, Button

mouse = Controller()

UDP_IP = "0.0.0.0"
UDP_PORT = 5555

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

print("Listening for mouse commands on UDP port 5555...")

while True:
    data, addr = sock.recvfrom(1024)
    msg = data.decode("utf-8", errors="ignore").strip()
    if not msg:
        continue

    parts = msg.split()
    cmd = parts[0].upper()

    if cmd == "MOVE" and len(parts) == 3:
        dx = int(parts[1])
        dy = int(parts[2])
        mouse.move(dx, dy)

    elif cmd == "LCLICK":
        mouse.click(Button.left, 1)

    elif cmd == "RCLICK":
        mouse.click(Button.right, 1)

    # ---- Holds / dragging ----
    elif cmd == "LDOWN":
        mouse.press(Button.left)

    elif cmd == "LUP":
        mouse.release(Button.left)

    elif cmd == "RDOWN":
        mouse.press(Button.right)

    elif cmd == "RUP":
        mouse.release(Button.right)