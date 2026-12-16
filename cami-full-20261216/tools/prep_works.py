# -*- coding: utf-8 -*-
"""把仓库截图整理成作品封面（assets/works/*.jpg）。
没有截图的仓库 → 生成一张明确标注「待补截图」的占位封面，不编造内容。
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GH = os.path.join(ROOT, "tools", "_gh")
OUT = os.path.join(ROOT, "assets", "works")
os.makedirs(OUT, exist_ok=True)

F_SANS = "C:\\Windows\\Fonts\\segoeui.ttf"
F_SANS_B = "C:\\Windows\\Fonts\\segoeuib.ttf"
CW, CH = 720, 460          # 作品卡片用的横版封面

PICK = {
    "agent-reach": "img_1.png",
    "camiai-programming-workflow": "img_1.png",
    "cleanup-junk": "img_1.png",
    "mt5-ex5-fallback": "img_1.png",
    "cv-studio": "img_1.png",
    "gongzi-original": "img_1.png",
    "pindou-gongzi": "img_1.png",
    "shanleme": "img_1.png",
    "opensourceoss": "img_2.png",
    "wordbridge": "img_1.png",
    "gongzi-teaches-code": "img_1.png",
    "gongzi-teaches-code-audit": "img_1.png",
    "gongzi-teaches-code-debt": "img_1.png",
    "gongzi-teaches-code-gain": "img_1.png",
    "gongzi-teaches-code-help": "img_1.png",
    "gongzi-teaches-code-review": "img_1.png",
}
NO_SHOT = ["jimo", "lumastack-web", "deck-foundry-site"]


def cover(src, dst):
    im = Image.open(src).convert("RGB")
    s = max(CW / im.width, CH / im.height)     # 铺满，允许轻微裁切
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    left = (im.width - CW) // 2
    top = (im.height - CH) // 2
    im.crop((left, top, left + CW, top + CH)).save(dst, quality=88)
    return "shot"


def placeholder(name, dst):
    im = Image.new("RGB", (CW, CH), (16, 17, 20))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, CW - 18, CH - 18], outline=(201, 162, 39), width=1)
    for i in range(CW):
        a = i / CW
        d.line([(i, 18), (i, CH - 18)], fill=(int(16 + 8 * a), int(17 + 7 * a), int(20 + 6 * a)))
    d.rectangle([18, 18, CW - 18, CH - 18], outline=(201, 162, 39), width=1)
    f1 = ImageFont.truetype(F_SANS_B, 34)
    f2 = ImageFont.truetype(F_SANS, 18)
    d.text((CW / 2, CH / 2 - 40), name, font=f1, fill=(238, 232, 218), anchor="ma")
    d.text((CW / 2, CH / 2 + 16), "SCREENSHOT PENDING · 待补截图", font=f2, fill=(200, 170, 110), anchor="ma")
    d.text((CW / 2, CH - 48), "CAMI · DIGITAL UNIVERSE", font=ImageFont.truetype(F_SANS, 12), fill=(120, 118, 112), anchor="ma")
    im.save(dst, quality=88)
    return "placeholder"


for repo, fn in PICK.items():
    p = os.path.join(GH, repo, fn)
    if not os.path.exists(p):
        print("missing shot:", repo, fn)
        placeholder(repo, os.path.join(OUT, repo + ".jpg"))
        continue
    print(repo, cover(p, os.path.join(OUT, repo + ".jpg")))

for repo in NO_SHOT:
    print(repo, placeholder(repo, os.path.join(OUT, repo + ".jpg")))

files = [f for f in os.listdir(OUT) if f.endswith(".jpg")]
print("total", len(files), "bytes", sum(os.path.getsize(os.path.join(OUT, f)) for f in files))
