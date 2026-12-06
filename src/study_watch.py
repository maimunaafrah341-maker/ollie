# study_watch.py - detect a phone on the webcam, with a 3-second debounce
import cv2
import time
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0)

phone_since = None                      # set up ONCE, before the loop

while True:
    ok, frame = cap.read()              # a new frame each pass
    if not ok:
        break

    results = model(frame, conf=0.4, verbose=False)[0]
    phone = any(model.names[int(b.cls[0])] == "cell phone" for b in results.boxes)

    now = time.time()
    phone_since = (phone_since or now) if phone else None
    distracted = phone_since is not None and now - phone_since > 3

    print("DISTRACTED" if distracted else ("phone?" if phone else "ok"))
    cv2.imshow("study watch", results.plot())
    if cv2.waitKey(1) == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()