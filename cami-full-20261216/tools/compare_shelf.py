# -*- coding: utf-8 -*-
"""把参考图和当前书架截图上下拼成一张，方便一眼比对。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = r"C:\Users\Administrator\Downloads\星图书房中的文学之旅.png"
CUR = os.path.join(ROOT, "assets", "_preview", "u03-shelf.png")
OUT = os.path.join(ROOT, "assets", "_preview", "compare-shelf.png")

W = 1500
BAR = 64
BG = (14, 12, 10)

ref = Image.open(REF).convert("RGB")
cur = Image.open(CUR).convert("RGB")


def fit(im):
    h = round(im.height * W / im.width)
    return im.resize((W, h), Image.LANCZOS)


ref, cur = fit(ref), fit(cur)
H = BAR + ref.height + BAR + cur.height
canvas = Image.new("RGB", (W, H), BG)
canvas.paste(ref, (0, BAR))
canvas.paste(cur, (0, BAR * 2 + ref.height))

d = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 30)
    small = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
except Exception:
    font = small = None

d.text((28, 16), "参考图 · 星图书房", font=font, fill=(232, 214, 170))
d.text((28, BAR * 2 + ref.height + 16), "当前版 · Three.js 实拍（暖金 / 插画封面 / 四道具 / 前景纵深）", font=font, fill=(232, 214, 170))
for i, t in enumerate(["暖光 ✔", "插画封面 ✔", "道具 ✔", "前景纵深 ✔"]):
    d.text((W - 150, BAR * 2 + ref.height + 18 + i * 12), "", font=small, fill=(200, 180, 140))

canvas.save(OUT, quality=92)
print(OUT, canvas.size)
