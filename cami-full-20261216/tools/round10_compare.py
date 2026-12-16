# -*- coding: utf-8 -*-
"""第十轮：把「本轮开工前 (b0)」与「全改完 (final)」拼成左右对比图。

输出 screenshots/round10/compare-{cover-idle,cover-drag,shelf,machine,creative,knowledge,front,mobile-shelf}.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round10")
W = 760
GAP = 16
HEAD = 52
SCENES = [
    ("cover-idle", "A 封面闲置：正常肤色", "COVER IDLE"),
    ("cover-drag", "A 拖动互动：才泛红", "COVER DRAG"),
    ("shelf", "B1 白板修复 / B2 书不穿模 / B3 特殊书入墙 / B4 背景层次", "LIBRARY"),
    ("machine", "C 零穿模 / D 黄铜工作坊 / E 点地走 / F 提示", "MACHINE PLANET"),
    ("creative", "D 画室画廊亭 / C 放置碰撞", "CREATIVE PLANET"),
    ("knowledge", "C 穹顶抬高 / D 档案书塔", "KNOWLEDGE PLANET"),
    ("front", "E 走路手感 / 特写", "CHARACTER FRONT"),
    ("mobile-shelf", "无回归核对", "MOBILE SHELF"),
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
