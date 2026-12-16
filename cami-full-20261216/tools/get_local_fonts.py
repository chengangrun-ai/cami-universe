# -*- coding: utf-8 -*-
"""从 Google Fonts 按页面实际字符取子集，合并成两个本地 woff 兜底字体。"""
import os, re, io, urllib.parse, urllib.request
from fontTools.ttLib import TTFont
from fontTools.merge import Merger

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "vendor")
TMP = os.path.join(ROOT, "tools", "_vendor_src")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
extra = "，。！？：；、·—“”‘’（）《》…0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
chars = sorted({c for c in (set(html) | set(extra)) if c not in "\r\n\t"})
print("chars", len(chars))

def get_css(family, text):
    url = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote(family) + ":wght@400&display=swap&text=" + urllib.parse.quote(text)
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8")

def urls_from_css(css):
    return re.findall(r"src: url\((https://[^)]+)\)", css)

def fetch(url, path):
    req = urllib.request.Request(url, headers=UA)
    data = urllib.request.urlopen(req, timeout=60).read()
    open(path, "wb").write(data)
    return path

def build(family, slug):
    # 字符分块，避免 GET URL 过长；每块可能被 Google 再切成多个 unicode-range
    chunks = ["".join(chars[i:i+240]) for i in range(0, len(chars), 240)]
    files = []
    for i, ch in enumerate(chunks):
        css = get_css(family, ch)
        for j, u in enumerate(urls_from_css(css)):
            p = os.path.join(TMP, f"{slug}-{i}-{j}.woff2")
            fetch(u, p)
            files.append(p)
    print(family, "chunks", len(chunks), "files", len(files))
    merged = Merger().merge(files)
    out = os.path.join(OUT, slug + ".woff")
    merged.flavor = "woff"
    merged.save(out)
    print(out, os.path.getsize(out))

build("Noto Sans SC", "noto-sans-sc")
build("Noto Serif SC", "noto-serif-sc")

# Archivo Black 只要拉丁，直接取一份
css = get_css("Archivo Black", "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789")
u = urls_from_css(css)[0]
p = fetch(u, os.path.join(TMP, "archivo.woff2"))
f = TTFont(p)
f.flavor = "woff"
f.save(os.path.join(OUT, "archivo-black.woff"))
print("archivo", os.path.getsize(os.path.join(OUT, "archivo-black.woff")))
