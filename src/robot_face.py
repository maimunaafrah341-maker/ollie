# robot_face.py  -  desktop preview of the Desk Buddy face (run this file)
# Shows exactly what the 128x64 OLED will show, scaled up.

import math
import random
import time
import tkinter as tk

from PIL import Image, ImageDraw, ImageOps, ImageTk
from clock_face import draw_time
from expressions import EXPRESSIONS
from eye_renderer import EyeRenderer, W, H

SCALE = 5                       # 128*5 = 640 x 320 preview
EYE_COLOUR = "#9fe6ff"          # use "white" if your OLED is white
BG = "#100B20"
FPS_MS = 33                     # ~30 fps
SMOOTH = 0.28                   # 0..1, higher = faster mood transitions

# numbers that glide smoothly from one mood to the next
NUMERIC = ["w", "h", "r", "gap", "dy", "tilt", "lid", "cheek", "asym",
           "lid_r", "tilt_r", "cheek_r"]
MOODS = list(EXPRESSIONS.keys())

# one-shot animations: name -> duration in seconds
ACTIONS = {"wink": 0.5, "look around": 2.4, "shake no": 1.0}


class DeskBuddy:

    def __init__(self, root):
        self.root = root
        root.title("Desk Buddy | Face Engine")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.renderer = EyeRenderer()
        self.mood = "neutral"
        self.poll_clock_file()
        self.cur = {k: float(EXPRESSIONS["neutral"][k]) for k in NUMERIC}

        self.t0 = time.time()
        self.blink_start = None
        self.next_blink = time.time() + 2
        self.gaze = [0.0, 0.0]
        self.gaze_target = [0.0, 0.0]
        self.next_gaze = time.time() + 2
        self.action = None
        self.action_t0 = 0.0
        self.photo = None

        tk.Label(root, text="D E S K   B U D D Y", font=("Segoe UI", 18, "bold"),
                 fg="#C5A9FF", bg=BG).pack(pady=(14, 8))

        pad = 20
        self.canvas = tk.Canvas(root, width=W * SCALE + pad * 2,
                                height=H * SCALE + pad * 2,
                                bg=BG, highlightthickness=0)
        self.canvas.pack(padx=14)
        self.canvas.create_rectangle(2, 2, W * SCALE + pad * 2 - 2,
                                     H * SCALE + pad * 2 - 2,
                                     outline="#3a2f5c", width=3)
        self.pad = pad

        self.status = tk.Label(root, text="", font=("Consolas", 12, "bold"),
                               fg="#77DFFF", bg=BG)
        self.status.pack(pady=6)

        # mood buttons
        controls = tk.Frame(root, bg=BG)
        controls.pack(pady=(4, 6))
        for i, m in enumerate(MOODS):
            tk.Button(controls, text=m.upper(), command=lambda m=m: self.set_mood(m),
                      font=("Consolas", 9, "bold"), bg="#292044", fg="#E5D9FF",
                      activebackground="#7047A8", activeforeground="white",
                      relief="flat", bd=0, padx=10, pady=7, cursor="hand2"
                      ).grid(row=i // 5, column=i % 5, padx=4, pady=4)

        # action buttons
        actions = tk.Frame(root, bg=BG)
        actions.pack(pady=(2, 14))
        for i, a in enumerate(ACTIONS):
            tk.Button(actions, text=a.upper(), command=lambda a=a: self.do_action(a),
                      font=("Consolas", 9, "bold"), bg="#3b2a66", fg="#FFE9A8",
                      activebackground="#7047A8", activeforeground="white",
                      relief="flat", bd=0, padx=10, pady=7, cursor="hand2"
                      ).grid(row=0, column=i, padx=4, pady=4)

        self.set_mood("neutral")
        self.animate()
        self.poll_mood_file()
        self.clock_text = ""

    def set_mood(self, mood):
        self.mood = mood
        self.status.config(text=f"● {mood.upper()}")

    def do_action(self, name):
        self.action = name
        self.action_t0 = time.time()

    def poll_clock_file(self):
        try:
            with open("clock.txt") as f:
                t = f.read().strip()
            ok = t == "" or (len(t) == 5 and t[2] == ":")   # ignore half-written text
            if ok:
                self.clock_text = t
        except OSError:
            pass
        self.root.after(200, self.poll_clock_file)

    def render_clock(self, text):
        img = Image.new("1", (W, H), 0)
        d = ImageDraw.Draw(img)
        m, s = text.split(":")
        draw_time(lambda x0, y0, x1, y1: d.rectangle([x0, y0, x1, y1], fill=1),
                  int(m) * 60 + int(s))
        return img

    def poll_mood_file(self):
     try:
            with open("mood.txt") as f:
                m = f.read().strip()
            if m in EXPRESSIONS and m != self.mood:
                self.set_mood(m)
     except OSError:
            pass
     self.root.after(200, self.poll_mood_file)
    # ------------------------------------------------------------ loop
    def animate(self):
        now = time.time()
        t = now - self.t0
        target = EXPRESSIONS[self.mood]

        # 1. glide every number toward the target mood
        for k in NUMERIC:
            self.cur[k] += (target[k] - self.cur[k]) * SMOOTH
        p = dict(self.cur)
        p["mouth"] = target["mouth"] 
        p["tears"] = target["tears"]         # not a number, so it just switches

        # 2. blink (closes and reopens in 0.18 s, sometimes twice in a row)
        blink = 0.0
        if self.blink_start is None:
            if target["blink"] and now >= self.next_blink:
                self.blink_start = now
        else:
            prog = (now - self.blink_start) / 0.18
            if prog >= 1:
                self.blink_start = None
                if random.random() < 0.25:                    # double blink
                    self.next_blink = now + 0.1
                else:
                    self.next_blink = now + random.uniform(2.5, 5.5)
            else:
                blink = math.sin(prog * math.pi)

        # 3. idle gaze drift
        amp = target["wander"]
        if now >= self.next_gaze:
            self.gaze_target = [random.uniform(-amp, amp), random.uniform(-amp / 2, amp / 2)]
            self.next_gaze = now + random.uniform(1.5, 3.5)
        for i in (0, 1):
            self.gaze[i] += (self.gaze_target[i] - self.gaze[i]) * 0.2
        dx, dy = self.gaze

        # 4. mood motion
        if target["motion"] == "bob":
            dy += math.sin(t * 1.6) * 1.5
        elif target["motion"] == "bounce":
            dy -= abs(math.sin(t * 7)) * 4

        # 5. one-shot actions (they override the idle gaze while they play)
        blink_r = None
        if self.action:
            k = (now - self.action_t0) / ACTIONS[self.action]     # 0 -> 1
            if k >= 1:
                self.action = None
            elif self.action == "wink":
                blink_r = math.sin(k * math.pi)                   # right eye only
            elif self.action == "look around":
                dx = -12 * math.sin(k * 3 * math.pi)              # left, right, left, centre
                dy = 0
            elif self.action == "shake no":
                dx = 9 * math.sin(k * 10 * math.pi) * (1 - k)     # fast, fading shake
        tear_phase = (t * 0.9) % 1.0       # 0.9 = speed, about one drop per 1.1 s

        # 6. draw
            
        tear_phase = (t * 0.9) % 1.0       # 0.9 = speed, about one drop per 1.1 s
        if self.clock_text:
            img = self.render_clock(self.clock_text)
        else:
            img = self.renderer.render(p, dx, dy, blink, blink_r, tear_phase)
        img = ImageOps.colorize(img.convert("L"), "black", EYE_COLOUR)
        img = img.resize((W * SCALE, H * SCALE), resample=0)      # 0 = NEAREST
        self.photo = ImageTk.PhotoImage(img)
        self.canvas.delete("face")
        self.canvas.create_image(self.pad, self.pad, anchor="nw",
                                 image=self.photo, tags="face")

        self.root.after(FPS_MS, self.animate)


if __name__ == "__main__":
    root = tk.Tk()
    DeskBuddy(root)
    root.mainloop()