BREAK_LIMIT = 300      # one break: 5 minutes
BREAK_BUDGET = 1200    # whole session: 20 minutes of breaks
PASS_SECS = 120        # phone pass: 2 minutes
MILESTONE = 1500       # study seconds between cheers (25 min)
CELEBRATE_SECS = 8     # how long a cheer lasts
MIN_SESSION = 600      # shortest session that earns a "happy" on stop (10 min)
PHONE_STEPS = [(15, "smirk"), (30, "worried"), (45, "angry")]
EYES_STEPS = [(1.5, "sleepy"), (8, "angry")]
AWAY_STEPS = [(10, "sad"), (60, "crying")]


def ladder(secs, steps):
    """Return the strongest mood whose time limit has been reached, or None."""
    mood = None
    for limit, m in steps:
        if secs >= limit:
            mood = m
    return mood
class StudyState:
    def __init__(self):
        self.mode = "off"            # off | studying | break
        self.break_start = None
        self.session_start = None
        self.break_used = 0.0        # seconds of finished breaks this session
        self.pass_until = 0.0
        self.next_milestone = MILESTONE
        self.celebrate_until = 0.0
        self.celebrate_mood = "neutral"

    def start(self, now):
        self.mode = "studying"
        self.session_start = now
        self.break_used = 0.0        # new session, fresh budget
        self.pass_until = 0.0
        self.next_milestone = MILESTONE
        self.celebrate_until = 0.0

    def stop(self, now):
        if self.mode != "off" and self.study_secs(now) >= MIN_SESSION:
            self.celebrate("happy", now)
        self.mode = "off"
        self.session_start = None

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

    def study_secs(self, now):
        if self.session_start is None:
            return 0.0
        total = now - self.session_start - self.break_used
        if self.mode == "break":
            total -= now - self.break_start   # the current break isn't study time
        return max(0.0, total)

    def break_left(self, now):
        if self.mode != "break":
            return 0.0
        return max(0.0, BREAK_LIMIT - (now - self.break_start))

    def celebrate(self, mood, now):
        self.celebrate_mood = mood
        self.celebrate_until = now + CELEBRATE_SECS

    def mood(self, now, phone_secs, closed_secs, away_secs):
        base = self._base_mood(now, phone_secs, closed_secs, away_secs)
        if base != "neutral":
            return base                      # warnings and breaks always win
        if phone_secs > 0 or closed_secs > 0 or away_secs > 0:
            self.celebrate_until = 0.0       # something is going on: no cheering
            return base
        if self.mode == "studying":
            s = self.study_secs(now)
            if s >= self.next_milestone:
                self.celebrate("excited", now)
                self.next_milestone = (int(s // MILESTONE) + 1) * MILESTONE
        if now < self.celebrate_until:
            return self.celebrate_mood
        return base

    def _base_mood(self, now, phone_secs, closed_secs, away_secs):
        if self.mode == "off":
            return "neutral"
        if self.mode == "break":
            this_break = now - self.break_start
            if this_break > BREAK_LIMIT or self.break_used + this_break > BREAK_BUDGET:
                return "worried"
            return "peaceful"
        # studying
        if now >= self.pass_until:   # no phone pass active
            m = ladder(phone_secs, PHONE_STEPS)
            if m:
                return m
        m = ladder(closed_secs, EYES_STEPS)
        if m:
            return m
        return ladder(away_secs, AWAY_STEPS) or "neutral"