# preview_all.py - shows every mood in ONE image (run: python src\preview_all.py)

from PIL import Image, ImageDraw, ImageOps

from expressions import EXPRESSIONS
from eye_renderer import EyeRenderer, W, H

SCALE = 3          # each face is 128*3 = 384 x 192
COLS = 3
PAD = 16
LABEL = 22
EYE_COLOUR = "#9fe6ff"
BG = "#100B20"

names = list(EXPRESSIONS)
rows = (len(names) + COLS - 1) // COLS
cell_w, cell_h = W * SCALE, H * SCALE + LABEL

sheet = Image.new("RGB", (COLS * (cell_w + PAD) + PAD, rows * (cell_h + PAD) + PAD), BG)
draw = ImageDraw.Draw(sheet)

for i, name in enumerate(names):
    frame = EyeRenderer().render(EXPRESSIONS[name])
    frame = ImageOps.colorize(frame.convert("L"), "black", EYE_COLOUR)
    frame = frame.resize((W * SCALE, H * SCALE), resample=0)   # NEAREST

    x = PAD + (i % COLS) * (cell_w + PAD)
    y = PAD + (i // COLS) * (cell_h + PAD)
    sheet.paste(frame, (x, y))
    draw.text((x, y + H * SCALE + 5), name.upper(), fill="#C5A9FF")

sheet.save("moods.png")      # also saved in the folder you ran the command from
sheet.show()