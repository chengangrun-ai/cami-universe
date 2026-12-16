# -*- coding: utf-8 -*-
"""第八轮：把「本轮开工前」与「本轮全改完」拼成左右对比图。

输出 screenshots/round8/compare-{machine,machine-front,shelf}.png
改前取各项对应的 before 图，改后统一取 final-*。
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round8")
W = 760
GAP = 16
HEAD = 52
SCENES = [
    ("machine", "1-before-machine.png", "final-machine.png",
     "1 真地形 / 深海蓝 / 暖光池  +  2 甲板厚度", "MACHINE PLANET"),
    ("machine-front", "1-before-machine-front.png", "final-machine-front.png",
     "1 真地形对特写背景的影响", "CHARACTER FRONT"),
    ("shelf", "3-before-shelf.png", "final-shelf.png",
     "3 书架暖光氛围", "LIBRARY WARM LIGHT"),
]


def load_font(size):
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf",
              r"C:\Windows\Fonts\simsun.ttc"):
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return None


BIG = load_font(21)
SMALL = load_font(13)


def label(draw, xy, text, color, f):
    if f is None:
        draw.text(xy, text.encode("ascii", "ignore").decode() or text, fill=color)
    else:
        draw.text(xy, text, fill=color, font=f)


for scene, before_name, after_name, title, en in SCENES:
    bp = os.path.join(OUT, before_name)
    ap = os.path.join(OUT, after_name)
    if not (os.path.isfile(bp) and os.path.isfile(ap)):
        print("SKIP", scene, "missing source")
        continue
    a = Image.open(bp).convert("RGB")
    b = Image.open(ap).convert("RGB")
    h = round(a.height * W / a.width)
    a = a.resize((W, h), Image.LANCZOS)
    b = b.resize((W, h), Image.LANCZOS)
    cw, ch = W * 2 + GAP * 3, h + HEAD + GAP * 2
    canvas = Image.new("RGB", (cw, ch), (14, 18, 26))
    d = ImageDraw.Draw(canvas)
    label(d, (GAP, 8), "BEFORE  ·  改前", (188, 196, 210), BIG)
    label(d, (W + GAP * 2, 8), "AFTER  ·  改后", (240, 211, 140), BIG)
    label(d, (GAP, 34), f"{title}   /   {en}", (120, 132, 150), SMALL)
    d.line((GAP, HEAD - 4, cw - GAP, HEAD - 4), fill=(52, 60, 74), width=1)
    canvas.paste(a, (GAP, HEAD))
    canvas.paste(b, (W + GAP * 2, HEAD))
    p = os.path.join(OUT, f"compare-{scene}.png")
    canvas.save(p)
    print("compare", p, canvas.size)
