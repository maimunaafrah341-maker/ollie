import network
import time
import ntptime
from wifi_config import SSID, PASSWORD

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

for _ in range(20):
    if wlan.isconnected():
        break
    time.sleep(1)

if not wlan.isconnected():
    print("WiFi failed")
else:
    print("IP:", wlan.ifconfig()[0])
    ntptime.settime()  # sets the clock to UTC
    t = time.localtime(time.time() + 19800)  # IST = UTC + 5.5h
    print("IST: %02d:%02d:%02d" % (t[3], t[4], t[5]))