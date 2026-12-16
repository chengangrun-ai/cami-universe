# -*- coding: utf-8 -*-
"""把站点整理成可直接挂 GitHub Pages 的干净目录 _ghsite/。
只复制 index.html 与它实际引用到的 assets，剔除截图/存档/工具/源稿。"""
import os, re, shutil, sys

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
SRC = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "_ghsite")

html = open(SRC, encoding="utf-8").read()

# 抓所有 assets/ 路径：src/href/url()/JS 字符串字面量
refs = set(re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:png|webp|jpg|jpeg|svg|js|woff2|woff|ttf|mp4|webm|gif|ico)', html))

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT, exist_ok=True)

shutil.copy2(SRC, os.path.join(OUT, "index.html"))

missing, copied = [], []
for rel in sorted(refs):
    src = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(src):
        missing.append(rel)
        continue
    dst = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    copied.append(rel)

# favicon 若在 src 列表外单独引用，已被正则覆盖；再补一次根级 assets/favicon.png
extra = os.path.join(ROOT, "assets", "favicon.png")
if os.path.exists(extra):
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    shutil.copy2(extra, os.path.join(OUT, "assets", "favicon.png"))

size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
print(f"copied {len(copied)} asset files, {size/1024/1024:.2f} MB")
print("MISSING:")
for m in missing:
    print("  ", m)

# 统计输出目录
for dp, _, fs in os.walk(OUT):
    for f in fs:
        pass
print("OUT tree top:", sorted(os.listdir(OUT)))
