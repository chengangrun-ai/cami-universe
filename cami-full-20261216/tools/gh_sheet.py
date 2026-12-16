# -*- coding: utf-8 -*-
"""把所有仓库截图拼成联系表，方便人工挑封面（带文件名标签）。"""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GH = os.path.join(ROOT, "tools", "_gh")
SS = os.path.join(ROOT, "assets", "books", "_raw")
os.makedirs(SS, exist_ok=True)

repo = json.load(open(os.path.join(GH, "report.json"), encoding="utf-8"))
items = []
for r in repo:
    for fn in r["imgs"]:
        p = os.path.join(GH, r["repo"], fn)
        if os.path.exists(p):
            items.append((r["repo"], fn, p))

print("图片总数:", len(items))

COLS, TH_W, TH_H = 5, 300, 200
font = ImageFont.load_default()

def sheet(batch, path, title):
    rows = (len(batch) + COLS - 1) // COLS
    sh = Image.new("RGB", (COLS * (TH_W + 8) + 8, rows * (TH_H + 26) + 34), (24, 24, 24))
    d = ImageDraw.Draw(sh)
    d.text((8, 8), title, fill=(240, 230, 210), font=font)
    for i, (rep, fn, p) in enumerate(batch):
        x = 8 + (i % COLS) * (TH_W + 8)
        y = 30 + (i // COLS) * (TH_H + 26)
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((TH_W, TH_H))
            sh.paste(im, (x, y))
            d.text((x + 2, y + TH_H + 2), f"{rep}/{fn} {im.width}x{im.height}", fill=(200, 200, 200), font=font)
        except Exception as e:
            d.text((x, y), "FAIL " + str(e)[:20], fill=(255, 80, 80), font=font)
    sh.save(path, quality=85)
    print("sheet ->", path)

for n in range(0, len(items), 30):
    batch = items[n:n + 30]
    sheet(batch, os.path.join(ROOT, "assets", "_preview", f"gh-sheet-{n//30+1}.jpg"), f"GitHub screenshots #{n//30+1}")
