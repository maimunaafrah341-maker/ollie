# eye_renderer.py
# Draws ONE frame of the face on a 128 x 64, 1-bit canvas (same size and
# colour depth as the real OLED). Only simple shapes are used (rounded rectangle,
# ellipse, triangle, line), so the same logic ports straight to MicroPython later.

from PIL import Image, ImageDraw

W, H = 128, 64
ON, OFF = 1, 0


class EyeRenderer:

    def __init__(self):
        self.img = Image.new("1", (W, H), OFF)
        self.d = ImageDraw.Draw(self.img)

    # ---------------------------------------------------------- one eye
    def eye(self, cx, cy, w, h, r, side, tilt=0, lid=0, cheek=0):
        w = int(round(w))
        h = max(3, int(round(h)))
        r = max(1, int(min(r, w // 2, h // 2)))

        x0 = int(round(cx - w / 2))
        y0 = int(round(cy - h / 2))
        x1 = x0 + w - 1
        y1 = y0 + h - 1

        # base shape
        self.d.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=ON)

        # happy / excited: cut a copy of the eye shifted down -> ^ crescent
        c = int(round(cheek))
        if c > 0:
            self.d.rounded_rectangle(
                (x0 - 3, y0 + c, x1 + 3, y1 + c), radius=r + 3, fill=OFF
            )

        # sleepy / smirk: flat eyelid from the top
        if lid > 0:
            self.d.rectangle((x0 - 1, y0 - 1, x1 + 1, y0 + int(round(lid)) - 1), fill=OFF)

        # angry / sad: slanted eyelid across the top
        t = int(round(abs(tilt)))
        if t > 0:
            inner_is_right = (side == "L")      # left eye: inner corner is on the right
            angry = tilt > 0
            cut_right = inner_is_right if angry else not inner_is_right
            if cut_right:
                pts = [(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x1 + 1, y0 + t)]
            else:
                pts = [(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x0 - 1, y0 + t)]
            self.d.polygon(pts, fill=OFF)

    # ---------------------------------------------------------- mouth
    def mouth(self, kind):
        if kind == "smirk":
            # a smooth curve (quadratic Bezier) drawn as a trail of small dots:
            # flat on the left, curling up on the right
            p0, p1, p2 = (50, 54), (70, 62), (88, 49)
            for i in range(41):
                t = i / 40
                x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
                y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
                self.d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=ON)

    def tear(self, x, y):
         # body: a small oval, 4 px wide and 6 px tall
         self.d.ellipse((x - 2, y - 2, x + 1, y + 3), fill=ON)
         # tip: a tiny triangle on top
         self.d.polygon([(x - 1, y - 2), (x, y - 5), (x, y - 2)], fill=ON)

    # ---------------------------------------------------------- full face
    def render(self, p, dx=0.0, dy=0.0, blink=0.0, blink_r=None, tear_phase=0.0):
        """p = current (interpolated) expression dict.
        dx, dy  = gaze / motion offset in px.
        blink   = 0 open ... 1 closed (both eyes).
        blink_r = extra closing for the RIGHT eye only (wink)."""
        self.d.rectangle((0, 0, W, H), fill=OFF)

        cy = 32 + p["dy"] + dy
        half_gap = p["gap"] / 2

        for side, sign in (("L", -1), ("R", 1)):
            right = (side == "R")

            b = blink
            if right and blink_r is not None:
                b = max(blink, blink_r)

            h = p["h"] + (p["asym"] if right else -p["asym"])
            lid = p["lid"] + (p["lid_r"] if right else 0)
            tilt = p["tilt"] + (p["tilt_r"] if right else 0)
            cheek = p["cheek"] + (p["cheek_r"] if right else 0)

            self.eye(
                64 + sign * half_gap + dx, cy,
                p["w"], h * (1.0 - b), p["r"], side,
                tilt=tilt * (1.0 - b),
                lid=max(0, lid) * (1.0 - b),
                cheek=max(0, cheek),
            )

        if p.get("tears"):
            eye_bottom = cy + p["h"] / 2
            for sign, offset in ((-1, 0.0), (1, 0.5)):      # left eye, right eye
                phase = (tear_phase + offset) % 1.0         # right eye is half a cycle behind
                if phase < 0.85:                            # vanish before the end
                    x = 64 + sign * half_gap + sign * (p["w"] / 2 - 4) + dx
                    y = eye_bottom + phase * 10
                    self.tear(x, y)

        self.mouth(p.get("mouth"))
        return self.img