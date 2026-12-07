import network
import time
try:
    import requests
except ImportError:
    import urequests as requests
from wifi_config import SSID, PASSWORD

URL = "http://192.168.0.125:5000/mood"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
if not wlan.isconnected():
    wlan.connect(SSID, PASSWORD)
    for _ in range(20):
        if wlan.isconnected():
            break
        time.sleep(1)

if not wlan.isconnected():
    print("WiFi failed")
else:
    print("IP:", wlan.ifconfig()[0])
    for _ in range(15):
        try:
            r = requests.get(URL)
            data = r.json()
            r.close()
            print(data["mood"], "|", data["clock"])
        except Exception as e:
            print("fetch failed:", e)
        time.sleep(2)