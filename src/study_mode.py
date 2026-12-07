import time
import cv2
from ultralytics import YOLO
import study_state
from study_state import StudyState
import math
from collections import deque
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# study_state.BREAK_LIMIT = 10   # uncomment for quick testing (10s instead of 5 min)
study_state.MILESTONE = 20
model = YOLO("yolov8n.pt")
LEFT  = [33, 160, 158, 133, 153, 144]
RIGHT = [362, 385, 387, 263, 373, 380]
THRESH = 0.18

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def ear(p):
    return (dist(p[1], p[5]) + dist(p[2], p[4])) / (2 * dist(p[0], p[3]))

landmarker = vision.FaceLandmarker.create_from_options(
    vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path="assets/face_landmarker.task"),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
    )
)
recent = deque(maxlen=5)
t0 = time.time()


class Hold:
    """How long has a condition been continuously true? Short gaps are forgiven."""
    def __init__(self, grace=0.0):
        self.since = None
        self.last_seen = None
        self.grace = grace

    def update(self, active, now):
        if active:
            self.last_seen = now
            if self.since is None:
                self.since = now
        elif self.since is not None and now - self.last_seen > self.grace:
            self.since = None
        return (now - self.since) if self.since is not None else 0.0
    
class Meter:
    """Fills while active, drains slowly when not. Survives flicker."""
    def __init__(self, decay=0.5):
        self.value = 0.0
        self.last = None
        self.decay = decay

    def update(self, active, now):
        dt = 0.0 if self.last is None else now - self.last
        self.last = now
        if active:
            self.value += dt
        else:
            self.value = max(0.0, self.value - dt * self.decay)
        return self.value
    
state = StudyState()

last_written = None

def write_mood(mood):
    global last_written
    if mood != last_written:                 # only touch the file when it changes
        with open("mood.txt", "w") as f:
            f.write(mood)
        last_written = mood

last_clock = None
clock_until = 0.0              # clock is visible until this time

def write_clock(text):
    global last_clock
    if text != last_clock:
        with open("clock.txt", "w") as f:
            f.write(text)
        last_clock = text

phone_hold, closed_hold, away_hold = Meter(decay=0.5), Hold(grace=0.3), Hold(grace=0.5)

cap = cv2.VideoCapture(0)

t_prev = time.time()

while True:
    ok, frame = cap.read()
    if not ok:
        print("camera read failed")
        break
    now = time.time()

    # detectors
    phone, closed, away = False, False, False
    if state.mode == "studying":
        # eyes
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        face = landmarker.detect_for_video(img, int((now - t0) * 1000))
        if face.face_landmarks:
            h, w = frame.shape[:2]
            pts = face.face_landmarks[0]
            eye = lambda idx: [(pts[i].x * w, pts[i].y * h) for i in idx]
            e = (ear(eye(LEFT)) + ear(eye(RIGHT))) / 2
            recent.append(e)
            closed = sorted(recent)[len(recent) // 2] < THRESH
        else:
            away = True
            recent.clear()

        # phone
        results = model(frame, conf=0.3, imgsz=320, verbose=False)[0]
        phone = any(model.names[int(b.cls[0])] == "cell phone" for b in results.boxes)
        frame = results.plot()

    phone_s = phone_hold.update(phone, now)
    closed_s = closed_hold.update(closed, now)
    away_s = away_hold.update(away, now)
    mood = state.mood(now, phone_s, closed_s, away_s)
    write_mood(mood)
    show_clock = now < clock_until and state.mode != "off" and mood in ("neutral", "peaceful")
    if show_clock:
        secs = state.break_left(now) if state.mode == "break" else state.study_secs(now)
        m, s = divmod(int(secs), 60)
        write_clock(f"{m:02d}:{s:02d}")
    else:
        write_clock("")

    fps = 1 / max(now - t_prev, 0.001)
    t_prev = now
    cv2.putText(frame, f"{state.mode} | {mood} | {fps:.0f}fps", (20, 40),
    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
   
    cv2.imshow("study mode", frame)

    key = cv2.waitKey(1) & 0xFF
    
    if key == ord("s"):
        if state.mode == "off":
            state.start(now)
        elif state.mode == "break":
            state.end_break(now)
        clock_until = now + 5
    elif key == ord("x"): state.stop(now)
    elif key == ord("b"):
        if state.take_break(now):
            phone_hold.value = 0.0
            clock_until = now + 5
    elif key == ord("e"):
        state.end_break(now)
        clock_until = now + 5
    elif key == ord("p"): state.give_pass(now)
    elif key == ord("c"): clock_until = now + 5
    elif key == ord("q"): break

write_clock("")
cap.release()
cv2.destroyAllWindows()