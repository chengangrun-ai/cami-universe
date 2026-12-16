# -*- coding: utf-8 -*-
"""生成压图前后对比图，交付用，不依赖网页。"""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round5", "05-size-compare.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
W, H = 1200, 760
BG = (18, 15, 11)
GOLD = (211, 174, 100)
PAPER = (242, 236, 222)
DIM = (160, 150, 132)
RED = (196, 105, 78)
GREEN = (126, 165, 132)

F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"
def font(size, bold=False):
    return ImageFont.truetype(FB if bold else F, size)

im = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(im)

# 背景细线 + 边
for i in range(0, W, 40):
    d.line((i, 0, i, H), fill=(25, 21, 16), width=1)
d.rectangle((0, 0, W-1, H-1), outline=(70, 57, 38), width=1)

d.text((70, 54), "发布资源体积", font=font(38, True), fill=PAPER)
d.text((70, 108), "BOOKS / WORKS / GALLERY / FACES / VENDOR", font=font(14), fill=DIM)
d.text((70, 142), "图片压缩 + 本地兜底库打包，原图全部保留", font=font(17), fill=GOLD)

# 总计
d.text((70, 205), "线上首发资源（含本地 vendor）", font=font(19, True), fill=PAPER)
d.text((70, 240), "7.05 MB", font=font(48, True), fill=RED)
d.text((300, 256), "→", font=font(32), fill=DIM)
d.text((370, 240), "3.43 MB", font=font(48, True), fill=GREEN)
d.text((650, 252), "-51.3%", font=font(24, True), fill=GOLD)
d.text((70, 305), "四目录图片本体：5.02 MB → 2.55 MB（-49.2%）；老 jpg/png 不删，发布只带 webp。", font=font(15), fill=DIM)

# 分类条
rows = [
    ("书籍封面", 2.03, 1.31),
    ("作品截图", 0.78, 0.27),
    ("画廊图", 0.72, 0.24),
    ("表情图", 1.07, 0.35),
    ("星图", 0.42, 0.38),
]
x0, y0 = 250, 365
maxw = 720
maxv = 2.1
for i, (name, before, after) in enumerate(rows):
    y = y0 + i * 58
    d.text((70, y + 5), name, font=font(18), fill=PAPER)
    # before
    d.rounded_rectangle((x0, y, x0 + int(maxw * before / maxv), y + 15), radius=4, fill=(95, 62, 43))
    d.text((x0 + int(maxw * before / maxv) + 10, y - 2), f"{before:.2f}", font=font(13), fill=DIM)
    # after
    yy = y + 22
    d.rounded_rectangle((x0, yy, x0 + int(maxw * after / maxv), yy + 15), radius=4, fill=(63, 103, 78))
    cut = (1 - after / before) * 100
    d.text((x0 + int(maxw * after / maxv) + 10, yy - 2), f"{after:.2f}  -{cut:.0f}%", font=font(13), fill=GREEN)

# 新增 vendor 说明
d.text((70, 665), "本地 vendor：three 0.134 UMD 601 KB + GSAP 70 KB + 三份按用字取子集字体 301 KB", font=font(14), fill=DIM)
d.text((70, 692), "three / gsap / 字体全部本地优先，不请求 CDN；旧图与原始字体仍保留在磁盘。", font=font(14), fill=DIM)
d.text((70, 722), "数据源：tools/optimize-report.json · 2026-11-20", font=font(12), fill=(120, 110, 96))

im.save(OUT, "PNG")
print(OUT, os.path.getsize(OUT))
