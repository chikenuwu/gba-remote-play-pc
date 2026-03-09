
#!/usr/bin/env python3
import socket, time, threading
from evdev import InputDevice, ecodes

WIN_IP = "do ipconfig to find this on the PC you want to control"
WIN_PORT = 5555
DEVICE = "/dev/input/event7" # change this to match your GBA controller device, run "python3 -m evdev.evtest" to find it

STEP = 10
TICK = 0.02

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
dev = InputDevice(DEVICE)

held = {"up": False, "down": False, "left": False, "right": False}

def send(msg: str):
    sock.sendto(msg.encode(), (WIN_IP, WIN_PORT))

def reader():
    dev.grab()
    try:
        for event in dev.read_loop():
            if event.type != ecodes.EV_KEY:
                continue
            
            v = event.value  # 1 press, 0 release, 2 repeat

            # D-pad movement holds
            # we dont care about repeats for these, only presses and releases
            # does this cause issues for stuff like "hold e to do smth"? yeah but idc
            if event.code == ecodes.BTN_DPAD_UP:
                held["up"] = (v != 0)
            elif event.code == ecodes.BTN_DPAD_DOWN:
                held["down"] = (v != 0)
            elif event.code == ecodes.BTN_DPAD_LEFT:
                held["left"] = (v != 0)
            elif event.code == ecodes.BTN_DPAD_RIGHT:
                held["right"] = (v != 0)

            # Mouse button HOLDS
            elif event.code == ecodes.BTN_SOUTH:  # A
                if v == 1:
                    send("LDOWN")
                elif v == 0:
                    send("LUP")

            elif event.code == ecodes.BTN_EAST:   # B
                if v == 1:
                    send("RDOWN")
                elif v == 0:
                    send("RUP")

            elif event.code == ecodes.BTN_START and v == 1:
                send("LCLICK")
            elif event.code == ecodes.BTN_SELECT and v == 1:
                send("RCLICK")

    finally:
        dev.ungrab()

print("Using:", dev.path, dev.name)
threading.Thread(target=reader, daemon=True).start()

# Movement tick loop
while True:
    dx = (STEP if held["right"] else 0) + (-STEP if held["left"] else 0)
    dy = (STEP if held["down"] else 0) + (-STEP if held["up"] else 0)

    if dx or dy:
        send(f"MOVE {dx} {dy}")

    time.sleep(TICK)