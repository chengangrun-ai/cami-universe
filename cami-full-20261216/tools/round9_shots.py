# -*- coding: utf-8 -*-
"""第九轮验收：改前/改后同机位截图。

用法：
  python tools/round9_shots.py b0 machine machine-front shelf creative knowledge mobile-shelf
  python tools/round9_shots.py 1-after machine
  python tools/round9_shots.py final machine machine-front shelf creative knowledge mobile-shelf

场景：shelf / machine / machine-front / creative / creative-front /
      knowledge / knowledge-front / mobile-shelf
正面特写固定等 1800ms 让相机 lerp 收敛（>=1600ms 门禁）。
输出：screenshots/round9/{prefix}-{scene}.png
"""
import os
import sys
import urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round9")
os.makedirs(OUT, exist_ok=True)
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "before"
SCENES = sys.argv[2:] or ["machine", "machine-front", "shelf", "creative", "knowledge", "mobile-shelf"]
URL = "http://127.0.0.1:8766/index.html?debug=1"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors = []

try:
    r = urllib.request.urlopen("http://127.0.0.1:8766/index.html", timeout=4)
    print("SERVICE OK", r.status, len(r.read()), flush=True)
except Exception as e:
    print("SERVICE NOT READY:", type(e).__name__, e, flush=True)
    sys.exit(2)


def attach(page, tag):
    page.on("console", lambda m: errors.append(f"[{tag}] {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"[{tag}] PAGEERROR {e}"))


def shot(page, name):
    path = os.path.join(OUT, f"{PREFIX}-{name}.png")
    page.screenshot(path=path)
    print("shot", path, flush=True)


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "desktop")
    started = False

    if "shelf" in SCENES:
        pg.goto(URL + "#/library", wait_until="load", timeout=60000)
        pg.wait_for_timeout(5600)
        shot(pg, "shelf")
        started = True

    for key in ("machine", "creative", "knowledge"):
        want = [s for s in SCENES if s == key or s == key + "-front"]
        if not want:
            continue
        target = f"#/planet/{key}"
        if not started:
            pg.goto(URL + target, wait_until="load", timeout=60000)
            started = True
        elif pg.evaluate("() => location.hash") != target:
            pg.evaluate("(h) => { location.hash = h; }", target)
        pg.wait_for_timeout(5200)
        if key in SCENES:
            shot(pg, key)
        if key + "-front" in SCENES:
            pg.evaluate("() => window.__charCam('front')")
            pg.wait_for_timeout(1800)
            shot(pg, key + "-front")
            pg.evaluate("() => window.__charCam(false)")
            pg.wait_for_timeout(600)

    if "mobile-shelf" in SCENES:
        mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                         is_mobile=True, has_touch=True)
        attach(mob, "mobile")
        mob.goto(URL + "#/library", wait_until="load", timeout=60000)
        mob.wait_for_timeout(5600)
        shot(mob, "mobile-shelf")

    b.close()

print("console errors:", len(errors))
for e in errors[:10]:
    print(" E", e[:200])
