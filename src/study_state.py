BREAK_LIMIT = 300     # 5 minutes, in seconds

class StudyState:
    def __init__(self):
        self.mode = "off"            # off | studying | break
        self.break_start = None

    def start(self):
        self.mode = "studying"

    def stop(self):
        self.mode = "off"

    def take_break(self, now):
        self.mode = "break"
        self.break_start = now

    def end_break(self):
        self.mode = "studying"

    def mood(self, now, phone_secs, closed_secs, away_secs):
        # the three *_secs numbers = how long each condition has been true
        if self.mode == "off":
            return "neutral"
        if self.mode == "break":
            if now - self.break_start > BREAK_LIMIT:
                return "worried"
            return "peaceful"
        # studying
        if phone_secs >= 45:
            return "angry"
        if phone_secs >= 15:
            return "smirk"
        if closed_secs >= 1.5:
            return "sleepy"
        if away_secs >= 10:
            return "sad"
        return "neutral"