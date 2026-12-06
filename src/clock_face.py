# clock_face.py - big seven-segment clock digits built only from filled rectangles.
# rect(x0, y0, x1, y1) must fill that box (inclusive), so this ports to MicroPython
# later: just pass a function that calls oled.fill_rect(x0, y0, x1-x0+1, y1-y0+1, 1).

DIGITS = {
    "0": 0x3F, "1": 0x06, "2": 0x5B, "3": 0x4F, "4": 0x66,
    "5": 0x6D, "6": 0x7D, "7": 0x07, "8": 0x7F, "9": 0x6F,
}

DW, DH, T = 20, 36, 4          # digit width, height, stroke thickness


def draw_digit(rect, ch, x, y):
    h2 = DH // 2
    seg = {
        "a": (x,          y,            x + DW - 1, y + T - 1),
        "b": (x + DW - T, y,            x + DW - 1, y + h2),
        "c": (x + DW - T, y + h2,       x + DW - 1, y + DH - 1),
        "d": (x,          y + DH - T,   x + DW - 1, y + DH - 1),
        "e": (x,          y + h2,       x + T - 1,  y + DH - 1),
        "f": (x,          y,            x + T - 1,  y + h2),
        "g": (x,          y + h2 - 2,   x + DW - 1, y + h2 + 1),
    }
    for i, name in enumerate("abcdefg"):
        if DIGITS[ch] & (1 << i):        # is bit i switched on?
            rect(*seg[name])


def draw_time(rect, seconds):
    """Draw MM:SS centred on the 128x64 screen."""
    seconds = max(0, int(seconds))
    mm, ss = min(seconds // 60, 99), seconds % 60
    text = "%02d%02d" % (mm, ss)
    x0, y0 = 11, (64 - DH) // 2
    xs = [x0, x0 + 24, x0 + 62, x0 + 86]
    for ch, x in zip(text, xs):
        draw_digit(rect, ch, x, y0)
    cx = x0 + 53                                   # colon: two small squares
    for cy in (y0 + DH // 3 - 2, y0 + 2 * DH // 3 - 2):
        rect(cx, cy, cx + 3, cy + 3)