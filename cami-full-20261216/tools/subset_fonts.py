# -*- coding: utf-8 -*-
"""把三份 TTF 子集化成 woff，只保留页面真正出现的字，避免 11MB 字体进包。"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = os.path.join(ROOT, "tools", "_vendor_src")
out = os.path.join(ROOT, "assets", "vendor")
os.makedirs(out, exist_ok=True)

html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
# 额外塞进常用的中文标点和数字，避免动态 toast 里缺字
extra = "，。！？：；、·—“”‘’（）《》…0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
chars = set(html) | set(extra)
# 去掉控制字符
chars = {c for c in chars if c not in "\r\n\t"}
glyphs = "".join(sorted(chars))
gpath = os.path.join(tmp, "glyphs.txt")
open(gpath, "w", encoding="utf-8").write(glyphs)
print("glyphs:", len(glyphs))

jobs = [
    ("archivo-black.ttf", "archivo-black.woff"),
    ("noto-serif-sc.ttf", "noto-serif-sc.woff"),
    ("noto-sans-sc.ttf", "noto-sans-sc.woff"),
]
for src, dst in jobs:
    s = os.path.join(tmp, src)
    d = os.path.join(out, dst)
    cmd = [sys.executable, "-m", "fontTools.subset", s,
           "--text-file=" + gpath, "--output-file=" + d,
           "--flavor=woff", "--layout-features=*", "--glyph-names",
           "--symbol-cmap", "--legacy-cmap", "--notdef-glyph", "--notdef-outline",
           "--recommended-glyphs"]
    subprocess.run(cmd, check=True)
    print(dst, os.path.getsize(d))

for f in ("three.min.js", "gsap.min.js"):
    print(f, os.path.getsize(os.path.join(out, f)))
