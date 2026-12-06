from study_state import StudyState

s = StudyState()
print(s.mood(0, 0, 0, 0))              # off -> neutral
s.start()
print(s.mood(0, 20, 0, 0))    # phone 20s -> smirk
print(s.mood(0, 50, 0, 0))    # phone 50s -> angry            # phone 4s -> angry
print(s.mood(0, 0, 2, 0))              # eyes closed 2s -> sleepy
s.take_break(now=100)
print(s.mood(200, 0, 0, 0))            # 100s into break -> peaceful
print(s.mood(450, 0, 0, 0))            # 350s into break -> worried