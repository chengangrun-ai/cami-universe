# -*- coding: utf-8 -*-
"""把 index.html 的图片引用切到新 webp；asset-sink 加懒加载和尺寸，避免首屏全下。"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()

pairs = [
    (r"assets/books_v2/([A-Za-z0-9_-]+)\.jpg", r"assets/books_v2/\1.webp"),
    (r"assets/works/([A-Za-z0-9_-]+)\.jpg", r"assets/works/\1.webp"),
    (r"assets/gallery/([A-Za-z0-9_-]+)\.jpg", r"assets/gallery/\1.webp"),
    (r"assets/planets/starmap\.png", r"assets/planets/starmap.webp"),
]
for pat, rep in pairs:
    s, n = re.subn(pat, rep, s)
    print(pat, n)

# 表情：只换 faces 根目录的，不碰已带 /opt/ 的
s, n = re.subn(r"assets/faces/(face-[A-Za-z0-9_-]+\.webp)", r"assets/faces/opt/\1", s)
print("faces", n)

# asset-sink 块里的图：补 width/height + lazy（本来就是隐藏扫描用，不该首屏真下）
m = re.search(r'(<div class="asset-sink"[\s\S]*?</div>)', s)
if m:
    block = m.group(1)
    block2 = re.sub(r'<img src="([^"]+)" alt="">',
                    r'<img src="\1" alt="" width="1" height="1" loading="lazy" decoding="async">', block)
    s = s.replace(block, block2)
    print("asset-sink imgs", block2.count("<img"))

# 内容卡大图也懒加载
s = s.replace('<img class="shot" id="pcardShot" src="assets/works/agent-reach.webp" alt="" width="640" height="400">',
              '<img class="shot" id="pcardShot" src="assets/works/agent-reach.webp" alt="" width="640" height="400" loading="lazy" decoding="async">')

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("bytes", os.path.getsize(p))
