import time
import cv2
import study_state
from study_state import StudyState

study_state.BREAK_LIMIT = 10      # TESTING ONLY: 10s instead of 5 min. Delete later.


class Hold:
    """How long has a condition been continuously true?"""
    def __init__(self):
        self.since = None

    def update(self, active, now):
        if active:
            if self.since is None:
                self.since = now
            return now - self.since
        self.since = None
        return 0.0


state = StudyState()
phone_hold, closed_hold, away_hold = Hold(), Hold(), Hold()

cap = cv2.VideoCapture(0)
while True:
    ok, frame = cap.read()
    if not ok:
        break
    now = time.time()

    # detectors: fake for now, real ones come in parts 2 and 3
    phone, closed, away = False, False, False

    phone_s = phone_hold.update(phone, now)
    closed_s = closed_hold.update(closed, now)
    away_s = away_hold.update(away, now)
    mood = state.mood(now, phone_s, closed_s, away_s)

    cv2.putText(frame, f"{state.mode} | {mood}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("study mode", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("s"):   state.start()
    elif key == ord("x"): state.stop()
    elif key == ord("b"): state.take_break(now)
    elif key == ord("e"): state.end_break()
    elif key == ord("q"): break

cap.release()
cv2.destroyAllWindows()