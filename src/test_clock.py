from PIL import Image, ImageDraw, ImageOps
from clock_face import draw_time

times = [1500, 465, 5999, 0]
SCALE = 4
sheet = Image.new("RGB", (2 * (128 * SCALE + 16) + 16, 2 * (64 * SCALE + 16) + 16), "#100B20")
for i, secs in enumerate(times):
    img = Image.new("1", (128, 64), 0)
    d = ImageDraw.Draw(img)
    draw_time(lambda x0, y0, x1, y1: d.rectangle((x0, y0, x1, y1), fill=1), secs)
    big = ImageOps.colorize(img.convert("L"), "black", "#9fe6ff").resize((128 * SCALE, 64 * SCALE), resample=0)
    sheet.paste(big, (16 + (i % 2) * (128 * SCALE + 16), 16 + (i // 2) * (64 * SCALE + 16)))
sheet.save("clock_test.png")
sheet.show()