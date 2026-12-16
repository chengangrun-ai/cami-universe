# -*- coding: utf-8 -*-
"""
发布前压图：只新增 .webp，不覆盖旧 .jpg/.png/.webp 原件。
- books_v2：600x900，质量 88（保留封面文字边缘）
- works：640 宽，质量 84
- gallery：480x300，质量 80
- faces：核心表情 512，视线表情 320，保留透明通道
- planets/starmap：1600，质量 88
输出 JSON 记录每个目录压前/压后体积，供交接引用。
"""
import os, json, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
OUT_FACES = os.path.join(A, "faces", "opt")
os.makedirs(OUT_FACES, exist_ok=True)

report = {}

def save(src, dst, size=None, quality=84):
    im = Image.open(src)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "transparent" in im.info or im.mode == "P" else "RGB")
    if size and (im.width > size[0] or im.height > size[1]):
        im.thumbnail(size, Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=quality, method=6)
    return os.path.getsize(src), os.path.getsize(dst)

def batch(folder, pattern, outdir, size, quality, name_fn=None):
    srcs = sorted(glob.glob(os.path.join(A, folder, pattern)))
    before = sum(os.path.getsize(f) for f in srcs)
    rows = []
    for src in srcs:
        base = os.path.splitext(os.path.basename(src))[0]
        name = name_fn(base) if name_fn else base + ".webp"
        dst = os.path.join(outdir, name)
        a, b = save(src, dst, size, quality)
        rows.append({"file": os.path.basename(dst), "before": a, "after": b})
    after = sum(r["after"] for r in rows)
    report[folder] = {"count": len(rows), "before": before, "after": after, "rows": rows}
    print(f"{folder}: {len(rows)} 张 {before/1048576:.2f}MB -> {after/1048576:.2f}MB")

batch("books_v2", "*.jpg", os.path.join(A, "books_v2"), (600, 900), 88)
batch("works", "*.jpg", os.path.join(A, "works"), (640, 410), 84)
batch("gallery", "*.jpg", os.path.join(A, "gallery"), (480, 300), 80)
batch("faces", "*.webp", OUT_FACES, (512, 512), 82,
      name_fn=lambda b: b + ".webp" if "gaze" not in b else b + ".webp")
# 视线表情单独再缩到 320，省一大截；核心表情保持 512
for f in sorted(glob.glob(os.path.join(OUT_FACES, "face-gaze-*.webp"))):
    im = Image.open(f)
    im.thumbnail((320, 320), Image.Resampling.LANCZOS)
    im.save(f, "WEBP", quality=82, method=6)

# 星图是全书架最大单图，顺手压到 1600
src = os.path.join(A, "planets", "starmap.png")
dst = os.path.join(A, "planets", "starmap.webp")
a, b = save(src, dst, (1600, 1600), 88)
report["planets/starmap"] = {"before": a, "after": b}
print(f"starmap: {a/1048576:.2f}MB -> {b/1048576:.2f}MB")

total_before = sum(v["before"] for v in report.values())
total_after = sum(v["after"] for v in report.values())
report["_total"] = {"before": total_before, "after": total_after}
print(f"TOTAL: {total_before/1048576:.2f}MB -> {total_after/1048576:.2f}MB ({(1-total_after/total_before)*100:.1f}% off)")

with open(os.path.join(ROOT, "tools", "optimize-report.json"), "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=2)
