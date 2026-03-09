# [GBA-Remote‑Play](https://github.com/afska/gba-remote-play) + PC Stream + GBA→Mouse Control 

## Main Steps:
1) Boot a Pi 4 from USB with RetroPie  
2) Run **gba-remote-play** on the GBA(SP) to display the Pi's framebuffer(visual data)
3) Stream your **Windows PC screen → Pi (UDP)** and display it on the Pi framebuffer  
4) Use the **GBA buttons → control the Windows mouse** (tap + holds/drag)

## What you'll need
- Hardware: 
    - **Raspberry Pi 4** (NOT 5)
    - USB drive (e.g., 128GB),
    - HDMI display (FYI: a monitor MUST be connected to the pi. idk why)
    - A wifi connection
- GB**C** link cable
- Windows PC on the same LAN. We'll be using these as an example
  - **Pi**: `106.42.59.161`
  - **Windows PC**: `106.42.59.162`
- Have the [original repository](https://github.com/afska/gba-remote-play?tab=readme-ov-file#setup) readily available
- I recommend you use lever nuts instead of welding so that you don't ruin your raspberry pi
- A multimeter

---

## Step 0 — Wire the cable up to the pi
- this is already well-explained in the gba-remote-play repository, but i'll just explain it here
![gbc cable labels](serial_connector.png)
1. We'll connect 6(GND) to a GND pin on our pi(I chose pin 6 for that)
2. We'll connect 4(SOUT) to GPIO9(pin 21)
3. We'll connect 2(SIN) to GPIO10(pin 19)
4. Lastly, connect 3(SCK) to GPIO11(pin 23)

The video I made for diagnosing which wire is which makes it clearer than what I write ever will (self promo) 

## Step 1 — Flash RetroPie to USB

### 1a) Flash image (PC)
1. Plug the USB drive into your PC.
2. Open **Raspberry Pi Imager**.
3. Choose:
   - **Device**: Raspberry Pi 4
   - **OS**: RetroPie image for Pi 4 (official image)
   - **Storage**: your USB drive
4. Click **Write**.

### 1b) First boot
1. Plug USB into the Pi 4 and boot.
2. Let RetroPie expand/finish first-time setup.

---

## Step 2 — SSH into the Pi + enable SPI
This will make our life SO MUCH EASIER

### 2a) Find Pi IP
On the Pi:
```bash
hostname -I
```

### 2b) SSH from Windows
```powershell
ssh pi@106.42.59.161
```

If Windows says “REMOTE HOST IDENTIFICATION HAS CHANGED”, run this:
```powershell
ssh-keygen -R 106.42.59.161
```
Then try connecting again :)

**Default RetroPie user** is typically:
- user: `pi`
- password: `raspberry`  

### 2c) Enable [SPI](https://en.wikipedia.org/wiki/Serial_Peripheral_Interface) on the pi
On the Pi:
```bash
sudo raspi-config
```
- Interface Options → **SPI → Enable**
Reboot:
```bash
sudo reboot
```

After reboot, verify:
```bash
ls -la /dev/spidev*
```
You should see `/dev/spidev0.0` (and often `/dev/spidev0.1` but it differed in my 129873419 attempts)

---

## Step 3 — Fix framebuffer to 240×160 @ 32bpp (required by gbarplay)

This was arguably the most tedious step, since you have to mess with configs and other stuff...

### 3a) Edit `/boot/config.txt`
```bash
sudo nano /boot/config.txt
```

Use this as a working reference :) 

```ini
dtparam=spi=on

[pi4]
#dtoverlay=vc4-fkms-v3d
max_framebuffers=2

[all]
disable_overscan=1

# Force GBA-sized framebuffer
framebuffer_width=240
framebuffer_height=160

# Force 32bpp (gbarplay expects 32bpp)
framebuffer_depth=32
framebuffer_ignore_alpha=1
```

Reboot:
```bash
sudo reboot
```

### 3b) Confirm framebuffer is correct
```bash
fbset
cat /sys/class/graphics/fb0/bits_per_pixel
```

You want:
- `mode "240x160"` (or geometry 240×160)
- `bits_per_pixel` = `32`

If you still see `16`, your display driver/config is overriding it — double-check `config.txt`

---

## Step 4 — Put `gba-remote-play` runtime files on the Pi

### 4a) Install git + other libraries
```bash
sudo apt update
sudo apt install git -y
sudo apt install unzip -y
```

### 4b) Clone gbarplay into the pi and then unzip it
```bash
wget https://github.com/afska/gba-remote-play/releases/download/v1.1/gba-remote-play.zip
unzip gba-remote-play.zip
```

### 4c) Create a clean run folder (just to be safe)
```bash
mkdir -p ~/gba-remote-play-run
cd ~/gba-remote-play-run
```

### 4d) Copy files into it
Copy `~/gba-remote-play/` into `~/gba-remote-play-run/`:
```bash
cp ~/gba-remote-play/* ~/gba-remote-play-run/
```

Then make them executable:
```bash
cd ~/gba-remote-play-run
chmod +x gbarplay.sh multiboot.tool raspi.run
```

> If your release file is named differently, just change the chmod command

---

## Step 5 — Run gba-remote-play to the GBA

### 5a) Install required packages (RetroPie image usually has these)
```bash
sudo apt-get install -y wiringpi python-pigpio python3-pigpio
```
- if it fails, check out `troubleshoot.md`

### 5b) Run gbarplay
```bash
cd ~/gba-remote-play-run
sudo ./gbarplay.sh
```

### 5c) NOW turn on your GBA
```
there are no commands it just looks weird if this step doesnt have smth
```
- On the GBA you should see the gba-remote-play menu.

---

## Step 6 — Stream your Windows PC screen → Pi framebuffer

### 6a) Windows: send a small stream (UDP/MPEG-TS) to the Pi
On Windows (CMD/PowerShell), using ffmpeg:
```powershell
ffmpeg -f gdigrab -framerate 30 -i desktop -vf scale=240:160 -preset ultrafast -tune zerolatency -f mpegts udp://106.42.59.161:1234
```
- This sends your desktop scaled to **240×160**.

### 6b) Pi: receive the stream and write to framebuffer
```bash
cd ~
sudo apt install tar
wget https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-armhf-static.tar.xz
tar -xf ffmpeg-release-armhf-static.tar.xz
```
- this will install a folder like `ffmpeg-7.0.2-armhf-static`

Run on the Pi:
```bash
cd ~/ffmpeg-*-armhf-static
sudo ./ffmpeg -fflags nobuffer -flags low_delay -i "udp://0.0.0.0:1234?fifo_size=5000000 overrun_nonfatal=1" -vf format=bgra -pix_fmt bgra -f fbdev /dev/fb0
```
- At this point, your HDMI display on the Pi should show the stream.

### 6c) Now the GBA should show the same content
On the GBA:
- In the gba-remote-play menu, choose **Start Streaming**
- You should now see your PC stream on the GBA screen.

---

## Step 7 — Control Windows mouse with GBA buttons

General Pipeline:  
**GBA buttons → Pi evdev input device → Pi script → UDP to Windows → Windows mouse_server moves/clicks**

### 7a) Windows: create and run `mouse_server.py`
- Create a folder, e.g. `C:Downloads\gba-control\`.
- Create `mouse_server.py`
- Install dependencies if you haven't already:
```powershell
pip install pynput
```

Run(make sure you cd to your directory COUGOCUGOHOGCUHCGOUH):
```powershell
py mouse_server.py
```

### 7b) Pi: make sure UDP test works
From the Pi:
```bash
echo "MOVE 50 0" | nc -u -w1 106.42.59.162 5555
```
and see if that works

If `nc` isn’t installed:
```bash
sudo apt-get install -y netcat
```

### 7c) Pi: install python evdev + find the “Linked GBA” input device
Verify with `evtest` that the input device exists
- `name "Linked GBA"`

Install tools:
```bash
sudo apt-get install -y evtest python3-evdev
```
> If your RetroPie image is old “buster” and apt repos 404, go to `troubleshoot.md`

Find the event number:
```bash
ls -la /dev/input/by-id/
sudo evtest
```


### 7d) Pi: create `gba_mouse.py`
In your home dir:
```bash
nano ~/gba_mouse.py
```

Paste `gba_mouse.py`
and make it executable AFTER YOU PASTE IT AND SAVE:
```bash
chmod +x ~/gba_mouse.py
```

Run:
```bash
python3 ~/gba_mouse.py
```

Now:
- D-pad held = continuous mouse movement
- A held = left click hold (drag)
- B held = right click hold
- Start = left click
- Select = right click

---

## FINAL STEP — Understanding the general flow once everything works

### 1) On Windows
Start your mouse server:
```powershell
py C:\gba-control\mouse_server.py
```

Start the PC→Pi ffmpeg stream:
```powershell
ffmpeg -f gdigrab -framerate 30 -i desktop -vf scale=240:160 -preset ultrafast -tune zerolatency -f mpegts udp://106.42.59.161:1234
```

### 2) On Pi (SSH)
Connect to the pi's terminal on pc with SSH
```powershell
ssh pi@106.42.59.161
```
Start the framebuffer receiver:
```bash
cd ~/ffmpeg-*-armhf-static
sudo ./ffmpeg -fflags nobuffer -flags low_delay -i "udp://0.0.0.0:1234?fifo_size=5000000&overrun_nonfatal=1" -vf format=bgra -pix_fmt bgra -f fbdev /dev/fb0
```

In a second SSH session (or after backgrounding it), start GBA remote-play:
```bash
cd ~/gba-remote-play-run
sudo ./gbarplay.sh
```

On the GBA:
- turn it on
- choose **Start Streaming**

Then start GBA→mouse control:
```bash
python3 ~/gba_mouse.py
```

---

## Quick troubleshoots (troubleshoot.md for not-quick ones)

### “only 32bpp is supported”
Your framebuffer is still 16bpp:
```bash
cat /sys/class/graphics/fb0/bits_per_pixel
```
Fix `/boot/config.txt` and reboot until it is `32`.

### “frame buffer resolution doesn't match render resolution”
Your fb geometry doesn’t match what the program expects. Confirm:
```bash
fbset
```
Make sure it shows `240x160` when running gba-remote-play
- Fix `/boot/config.txt` for that

### GBA stays on the Game Boy boot screen (no menu)
That’s usually **wiring** or **SPI** not enabled.
- Confirm `/dev/spidev0.0` exists
- Re-check wiring for `VCC/GND/SIN/SOUT/SCK/SD`
---
