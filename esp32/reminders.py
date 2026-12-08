import network
import time
import ntptime
from machine import Pin
from wifi_config import SSID, PASSWORD

# Edit these. Time is IST in 24-hour HH:MM. Fill in the real times from your own timetable.
REMINDERS = [
    ("09:00", "Water"),
    ("22:40", "Test"),
]

led = Pin(2, Pin.OUT)   # built-in LED, stands in for the face and beeper


def connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(SSID, PASSWORD)
        for _ in range(20):
            if wlan.isconnected():
                break
            time.sleep(1)
    return wlan.isconnected()


def sync_time():
    try:
        ntptime.settime()   # sets the clock to UTC
        return True
    except OSError:
        return False


def ist():
    return time.localtime(time.time() + 19800)   # IST = UTC + 5.5h


def blink(n):
    for _ in range(n):
        led.value(1)
        time.sleep(0.2)
        led.value(0)
        time.sleep(0.2)


if not connect() or not sync_time():
    print("WiFi or time sync failed")
else:
    print("Running. Ctrl+C to stop.")
    fired = set()
    last_sync = time.time()
    last_minute = None
    while True:
        t = ist()
        hhmm = "%02d:%02d" % (t[3], t[4])
        if hhmm != last_minute:
            print("IST", hhmm)
            last_minute = hhmm
        for when, text in REMINDERS:
            key = (t[0], t[1], t[2], when)   # year, month, day, time
            if when == hhmm and key not in fired:
                fired.add(key)
                print("REMINDER:", text)
                blink(5)
        if time.time() - last_sync > 3600:   # re-sync once an hour
            if sync_time():
                last_sync = time.time()
        time.sleep(1)