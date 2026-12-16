# -*- coding: utf-8 -*-
"""把 tools/_gh 里每个仓库的原截图裁成画廊小图（640x400），输出 assets/gallery。
不覆盖旧图；已存在就跳过。只给内容面板做缩略图用。"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "_gh")
OUT = os.path.join(ROOT, "assets", "gallery")
os.makedirs(OUT, exist_ok=True)

PICK = {
    "agent-reach": 3,
    "camiai-programming-workflow": 3,
    "cv-studio": 3,
    "gongzi-original": 3,
    "pindou-gongzi": 3,
    "shanleme": 3,
    "opensourceoss": 3,
    "wordbridge": 3,
    "jimo": 3,
    "lumastack-web": 3,
}

for slug, n in PICK.items():
    d = os.path.join(SRC, slug)
    if not os.path.isdir(d):
        print("skip", slug)
        continue
    imgs = sorted([f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))])
    for i, f in enumerate(imgs[:n], 1):
        dst = os.path.join(OUT, f"{slug}-{i}.jpg")
        if os.path.exists(dst):
            continue
        try:
            im = Image.open(os.path.join(d, f)).convert("RGB")
            w, h = im.size
            # 顶部裁成 16:10，产品截图一般头图信息最多
            target = 16 / 10
            if w / h > target:
                nw = int(h * target)
                im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
            else:
                nh = int(w / target)
                im = im.crop((0, 0, w, nh))
            im = im.resize((640, 400), Image.LANCZOS)
            im.save(dst, quality=82, optimize=True)
            print("ok", dst)
        except Exception as e:
            print("err", dst, e)
print("done")
