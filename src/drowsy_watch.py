import math, time
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from collections import deque

LEFT  = [33, 160, 158, 133, 153, 144]
RIGHT = [362, 385, 387, 263, 373, 380]

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def ear(p):
    return (dist(p[1], p[5]) + dist(p[2], p[4])) / (2 * dist(p[0], p[3]))

opts = vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path="assets/face_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=1,
)
detector = vision.FaceLandmarker.create_from_options(opts)

cap = cv2.VideoCapture(0)
t0 = time.time()

recent = deque(maxlen=5)
low_since = None
THRESH = 0.18

away_since = None   # add this before the while loop

while True:
    ok, frame = cap.read()
    if not ok:
        break
    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    res = detector.detect_for_video(img, int((time.time() - t0) * 1000))

    now = time.time()
    if res.face_landmarks:
        pts = res.face_landmarks[0]
        eye = lambda idx: [(pts[i].x * w, pts[i].y * h) for i in idx]
        e = (ear(eye(LEFT)) + ear(eye(RIGHT))) / 2
        recent.append(e)
        smooth = sorted(recent)[len(recent) // 2]      # median of last 5 frames
        low_since = (low_since or now) if smooth < THRESH else None
        drowsy = low_since is not None and now - low_since > 1.5
        text = f"EAR {smooth:.2f} {'DROWSY' if drowsy else 'ok'}"
    else:
        low_since = None
        away_since = away_since or now
        text = "no face" if now - away_since < 10 else "AWAY"

    cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("drowsy watch", frame)
    if cv2.waitKey(1) == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()