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
print("--- budget and pass ---")
s = StudyState()
s.start()
print(s.take_break(0))          # True
s.end_break(1000)               # used 1000s of the 1200s budget
print(s.take_break(1000))       # True (200s left)
print(s.mood(1100, 0, 0, 0))    # 100s in -> peaceful
print(s.mood(1250, 0, 0, 0))    # 250s in, budget gone -> worried
s.end_break(1250)
print(s.take_break(1250))       # False, no budget left

s.start()                       # new session resets the budget
s.give_pass(0)
print(s.mood(10, 60, 0, 0))     # pass active -> neutral
print(s.mood(200, 60, 0, 0))    # pass over -> angry