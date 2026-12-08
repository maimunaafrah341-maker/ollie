import time
from machine import Pin
from gestures import Gestures

PIN = 0              # BOOT button on most 30-pin boards
ACTIVE_LOW = True    # BOOT button: pressed = 0. For the TTP223 later: PIN = its pin, False

btn = Pin(PIN, Pin.IN, Pin.PULL_UP if ACTIVE_LOW else None)
g = Gestures()
print("Ready. Try tap, double, triple, hold 2s. Ctrl+C to stop.")

while True:
    pressed = (btn.value() == 0) if ACTIVE_LOW else (btn.value() == 1)
    out = g.update(pressed, time.ticks_ms())
    if out:
        print(out)
    time.sleep_ms(10)