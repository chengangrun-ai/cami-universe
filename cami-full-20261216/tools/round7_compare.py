# -*- coding: utf-8 -*-
"""第七轮：把每项 before/after 同机位截图拼成左右对比图。

输出 screenshots/round7/compare-{machine,machine-front,shelf}.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round7")
W = 760
GAP = 16
HEAD = 52
SCENES = [
    ("machine", "1 机械星脚下纵深", "MACHINE PLANET"),
    ("machine-front", "2 小人正面特写", "CHARACTER FRONT"),
    ("shelf", "3 书架底部提示", "LIBRARY HINT"),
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
    if f is None:  # 没有中文字体时退回纯英文，避免豆腐块
        text = text.encode("ascii", "ignore").decode() or text
        draw.text(xy, text, fill=color)
    else:
        draw.text(xy, text, fill=color, font=f)


for scene, title, en in SCENES:
    bp = os.path.join(OUT, f"before-{scene}.png")
    ap = os.path.join(OUT, f"after-{scene}.png")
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
