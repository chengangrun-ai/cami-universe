# -*- coding: utf-8 -*-
"""第九轮：把「本轮开工前 (b0)」与「全改完 (final)」拼成左右对比图。

输出 screenshots/round9/compare-{machine,machine-front,shelf,creative,knowledge,mobile-shelf}.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round9")
W = 760
GAP = 16
HEAD = 52
SCENES = [
    ("machine", "1 甲板贴地 / 2 特写浮灯补光", "MACHINE PLANET"),
    ("machine-front", "2 特写浮灯 + 补光 / 7 可爱脸", "CHARACTER FRONT"),
    ("shelf", "3 书感倾角厚度 + 第二排 / 4 体积光", "LIBRARY"),
    ("creative", "5 巨玫瑰 / 胶片河 / 彩阶 / 夕阳云海", "CREATIVE PLANET"),
    ("knowledge", "6 环状书阶 / 螺旋梯 / 星图穹顶", "KNOWLEDGE PLANET"),
    ("mobile-shelf", "本轮未改（无回归核对）", "MOBILE SHELF"),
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


for scene, title, en in SCENES:
    bp = os.path.join(OUT, f"b0-{scene}.png")
    ap = os.path.join(OUT, f"final-{scene}.png")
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
