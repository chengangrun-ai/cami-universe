# -*- coding: utf-8 -*-
"""把 12 张书封面拼成一张核对图。"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK = os.path.join(ROOT, "assets", "books")
names = ["les-miserables", "pride-precipice", "1984", "don-quixote", "little-prince",
         "hundred-years", "lost-time", "stranger", "norwegian-wood",
         "special-ai", "special-creative", "special-knowledge"]
TH = 420
cols = 6
rows = 2
sh = Image.new("RGB", (cols * (int(TH // 1.5) + 10) + 10, rows * (TH + 22) + 10), (18, 18, 18))
d = ImageDraw.Draw(sh)
for i, n in enumerate(names):
    im = Image.open(os.path.join(BK, n + ".jpg")).convert("RGB")
    im.thumbnail((int(TH // 1.5), TH))
    x = 10 + (i % cols) * (int(TH // 1.5) + 10)
    y = 10 + (i // cols) * (TH + 22)
    sh.paste(im, (x, y))
    d.text((x, y + im.height + 4), n, fill=(220, 220, 220))
sh.save(os.path.join(ROOT, "assets", "_preview", "covers.jpg"), quality=88)
print("ok")

