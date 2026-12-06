# Desk Buddy build log

## Done
- Desktop face engine: expressions.py, eye_renderer.py, robot_face.py (PIL, 128x64 1-bit)
- study_watch.py: YOLOv8n phone detection, 3s debounce
- drowsy_watch.py: MediaPipe 1.3.0 FaceLandmarker (Tasks API, no mp.solutions), live EAR

## Next
- Set EAR threshold from my own numbers (open / closed / sleepy), add 1.5s timer
- Hook detections to face mood (desktop preview first)
- ESP32: flash MicroPython, OLED, then port the face with framebuf (no PIL there)

## Gotchas
- Use `python -m pip`, not `pip` (pip.exe was blocked by Windows app control)
- Smart App Control blocked MediaPipe's DLL until turned off
- Run scripts from the project root (model path is relative: assets/face_landmarker.task)