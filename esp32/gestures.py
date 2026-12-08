# gestures.py - turns a raw button/touch signal into tap, double, triple, long
from time import ticks_diff

TAP_MS = 400     # a press shorter than this counts as a tap
GAP_MS = 500     # wait this long after the last tap before deciding
LONG_MS = 2000   # hold this long for a long press
MIN_MS = 30      # ignore presses shorter than this (contact bounce)


class Gestures:
    def __init__(self):
        self.down_at = None
        self.taps = 0
        self.last_release = 0
        self.long_sent = False

    def update(self, pressed, now):
        """Call every ~10 ms. Returns 'tap', 'double', 'triple', 'long' or None."""
        if pressed:
            if self.down_at is None:
                self.down_at = now
            elif not self.long_sent and ticks_diff(now, self.down_at) >= LONG_MS:
                self.long_sent = True
                self.taps = 0
                return "long"
            return None

        if self.down_at is not None:              # just released
            held = ticks_diff(now, self.down_at)
            self.down_at = None
            if self.long_sent:
                self.long_sent = False
            elif MIN_MS <= held <= TAP_MS:
                self.taps += 1
                self.last_release = now
            else:                                  # too short or too long: not a tap
                self.taps = 0
            return None

        if self.taps and ticks_diff(now, self.last_release) >= GAP_MS:
            n = self.taps
            self.taps = 0
            return "tap" if n == 1 else "double" if n == 2 else "triple"
        return None