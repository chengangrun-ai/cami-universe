# -*- coding: utf-8 -*-
"""第十轮验收截图：改前/改后同机位。

用法：
  python tools/round10_shots.py b0 cover-idle cover-drag shelf machine creative knowledge front mobile-shelf
  python tools/round10_shots.py a-after cover-idle cover-drag
  python tools/round10_shots.py final cover-idle cover-drag shelf machine creative knowledge front mobile-shelf

场景：cover-idle / cover-drag / shelf / machine / creative / knowledge / front / mobile-shelf
正面特写固定等 1800ms（>=1600ms 门禁）。
输出 screenshots/round10/{prefix}-{scene}.png
"""
import os
import sys
import urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round11")
os.makedirs(OUT, exist_ok=True)
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "before"
SCENES = sys.argv[2:] or ["cover-idle", "cover-drag", "shelf", "machine", "creative", "knowledge", "front", "mobile-shelf"]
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

    coverWanted = any(s.startswith("cover") for s in SCENES)
    if coverWanted:
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, "cover")
        pg.goto(URL + "#/", wait_until="load", timeout=60000)
        pg.evaluate("() => localStorage.clear()")
        pg.reload(wait_until="load")
        pg.wait_for_timeout(2400)
        if "cover-idle" in SCENES:
            shot(pg, "cover-idle")
        if "cover-drag" in SCENES:
            box = pg.locator("#faceWrap").bounding_box()
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            pg.mouse.move(cx, cy)
            pg.mouse.down()
            pg.mouse.move(cx + 90, cy, steps=6)
            pg.wait_for_timeout(200)
            shot(pg, "cover-drag")
            pg.mouse.up()
        pg.close()

    shelfWanted = "shelf" in SCENES
    planetKeys = [k for k in ("machine", "creative", "knowledge") if k in SCENES or (k == "machine" and "front" in SCENES)]
    if shelfWanted or planetKeys:
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, "desktop")
        if shelfWanted:
            pg.goto(URL + "#/library", wait_until="load", timeout=60000)
            pg.wait_for_timeout(5600)
            shot(pg, "shelf")
        for key in planetKeys:
            target = f"#/planet/{key}"
            if pg.evaluate("() => location.hash") != target:
                pg.goto(URL + target, wait_until="load", timeout=60000)
            pg.wait_for_timeout(5200)
            if key in SCENES:
                shot(pg, key)
            if key == "machine" and "front" in SCENES:
                pg.evaluate("() => window.__charCam('front')")
                pg.wait_for_timeout(1800)
                shot(pg, "front")
                pg.evaluate("() => window.__charCam(false)")
                pg.wait_for_timeout(500)
        pg.close()

    if "mobile-shelf" in SCENES:
        mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                         is_mobile=True, has_touch=True)
        attach(mob, "mobile")
        mob.goto(URL + "#/library", wait_until="load", timeout=60000)
        mob.wait_for_timeout(5600)
        shot(mob, "mobile-shelf")
        mob.close()

    b.close()

print("console errors:", len(errors))
for e in errors[:10]:
    print(" E", e[:200])
