ffmpeg -f gdigrab -framerate 30 -i desktop -vf scale=240:160 -preset ultrafast -tune zerolatency -f mpegts udp://RaspberryPisIP:1234

sudo ./ffmpeg -fflags nobuffer -flags low_delay -i "udp://0.0.0.0:1234?fifo_size=5000000&overrun_nonfatal=1" -vf format=bgra -pix_fmt bgra -f fbdev /dev/fb0