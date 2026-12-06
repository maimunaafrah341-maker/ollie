BREAK_LIMIT = 300      # one break: 5 minutes
BREAK_BUDGET = 1200    # whole session: 20 minutes of breaks
PASS_SECS = 120        # phone pass: 2 minutes


class StudyState:
    def __init__(self):
        self.mode = "off"            # off | studying | break
        self.break_start = None
        self.break_used = 0.0        # seconds of finished breaks this session
        self.pass_until = 0.0

    def start(self):
        self.mode = "studying"
        self.break_used = 0.0        # new session, fresh budget
        self.pass_until = 0.0

    def stop(self):
        self.mode = "off"

    def take_break(self, now):
        if self.mode == "studying" and self.break_used < BREAK_BUDGET:
            self.mode = "break"
            self.break_start = now
            return True
        return False                 # not studying, or no budget left

    def end_break(self, now):
        if self.mode == "break":
            self.break_used += now - self.break_start
            self.mode = "studying"

    def give_pass(self, now):
        self.pass_until = now + PASS_SECS

    def mood(self, now, phone_secs, closed_secs, away_secs):
        if self.mode == "off":
            return "neutral"
        if self.mode == "break":
            this_break = now - self.break_start
            if this_break > BREAK_LIMIT or self.break_used + this_break > BREAK_BUDGET:
                return "worried"
            return "peaceful"
        # studying
        if now >= self.pass_until:   # no phone pass active
            if phone_secs >= 45:
                return "angry"
            if phone_secs >= 15:
                return "smirk"
        if closed_secs >= 1.5:
            return "sleepy"
        if away_secs >= 10:
            return "sad"
        return "neutral"