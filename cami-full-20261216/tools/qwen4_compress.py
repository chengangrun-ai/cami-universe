# -*- coding: utf-8 -*-
"""Qwen4 压图：books_v2/works/gallery/starmap 再压一档（webp q75 左右），
只在新文件更小时才覆盖；尺寸不动，书封文字不糊。打印前后体积。"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
PLAN = [
    ("books_v2", 75),   # 600x900 书封，保持尺寸，文字清晰
    ("works", 75),      # 640 宽作品卡
    ("gallery", 72),    # 480 宽画廊缩略
    ("planets", 80),    # 星图背景
]
total_before = total_after = 0
for sub, q in PLAN:
    d = os.path.join(A, sub)
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".webp"):
            continue
        p = os.path.join(d, fn)
        before = os.path.getsize(p)
        im = Image.open(p).convert("RGB")
        tmp = p + ".tmp"
        im.save(tmp, "WEBP", quality=q, method=6)
        after = os.path.getsize(tmp)
        if after < before:
            os.replace(tmp, p)
        else:
            os.remove(tmp)
            after = before
        total_before += before
        total_after += after
        print(f"{sub}/{fn}: {before} -> {after} ({im.size[0]}x{im.size[1]})")
print(f"TOTAL webp: {total_before} -> {total_after}  saved {total_before - total_after} bytes ({(1 - total_after / total_before) * 100:.1f}%)")