# expressions.py
# Every mood is just a set of numbers. The screen is 128 x 64 pixels.
#
#   w, h   : eye width / height in pixels
#   r      : corner radius (r >= w/2 makes the eye a pill / oval)
#   gap    : distance between the two eye centres
#   dy     : vertical offset of both eyes from the screen centre
#   tilt   : + = angry (inner corner pulled down), - = sad/worried (outer corner down)
#   lid    : flat eyelid coming down from the top, in px (sleepy)
#   cheek  : > 0 turns the eye into a ^ crescent; value = crescent thickness in px
#   asym   : right eye taller by this much, left eye shorter (curious)
#   wander : how far the eyes drift around when idle, in px
#   blink  : can this mood blink?
#   motion : None, "bob" (slow float) or "bounce" (happy hop)
#   lid_r, tilt_r, cheek_r : added to the right eye only -> lopsided faces (smirk)
#   mouth  : None or "smirk"

DEFAULT = dict(
    w=26, h=34, r=10, gap=48, dy=0,
    tilt=0, lid=0, cheek=0, asym=0,
    wander=5, blink=True, motion=None,
    lid_r=0, tilt_r=0, cheek_r=0,     # extra amounts added to the RIGHT eye only
    mouth=None, tears=False                       # None or "smirk"
)


def mood(**kw):
    d = dict(DEFAULT)
    d.update(kw)
    return d


EXPRESSIONS = {
    "neutral":   mood(),

    "happy":     mood(w=30, h=30, r=15, cheek=10, wander=0, blink=False, dy=3),

    "excited":   mood(w=32, h=30, r=15, cheek=13, wander=0, blink=False,
                      motion="bounce"),

    "angry":     mood(w=30, h=27, r=9, tilt=12, gap=46, dy=3, wander=1),

    "sad":       mood(w=26, h=30, r=10, tilt=-11, gap=50, dy=4, wander=2),

    "crying":    mood(w=26, h=28, r=10, tilt=-12, gap=50, dy=4, wander=0, blink=False, tears=True),

    "worried":   mood(w=24, h=36, r=11, tilt=-6, gap=52, dy=1, wander=4),

    "sleepy":    mood(w=30, h=30, r=8, lid=15, dy=4, wander=0, blink=False,
                      motion="bob"),

    "peaceful":  mood(w=28, h=4, r=2, gap=50, dy=2, wander=0, blink=False),

    "surprised": mood(w=22, h=44, r=11, gap=46, wander=0),

    "curious":   mood(w=24, h=32, r=10, asym=5, wander=8),

    "smirk":     mood(w=28, h=32, r=10, lid=12, tilt=3, lid_r=-12, tilt_r=-3,
                      dy=-5, wander=2, mouth="smirk"),
}