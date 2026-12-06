from machine import Pin
import time

led = Pin(2, Pin.OUT)      # the blue LED on most ESP32 boards is on GPIO 2

for _ in range(10):
    led.value(1)
    time.sleep(0.3)
    led.value(0)
    time.sleep(0.3)