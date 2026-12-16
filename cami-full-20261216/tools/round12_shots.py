# -*- coding: utf-8 -*-
"""第十二轮验收截图：改前/改后同机位 + 各交互态。

用法：
  python tools/round12_shots.py b0 cover-idle shelf machine creative knowledge orbit ...
  python tools/round12_shots.py a-after cover-idle cover-hover ...
  python tools/round12_shots.py final cover-idle cover-hover shelf machine creative knowledge front mobile-shelf orbit

场景：
  cover-idle / cover-hover / cover-click-eye / cover-click-nose / cover-click-mouth /
  cover-click-cheek / cover-drag-up / cover-drag-down / cover-drag-left / cover-drag-right /
  cover-release / cover-idle-random
  shelf / machine / creative / knowledge / front / mobile-shelf / orbit
  card-open / card-closed / hover-tip
输出 screenshots/round12/{prefix}-{scene}.png
"""
import os
import sys
import urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round12")
os.makedirs(OUT, exist_ok=True)
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "b0"
SCENES = sys.argv[2:] or ["cover-idle", "shelf", "machine", "creative", "knowledge", "orbit"]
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


def face_point(box, fx, fy):
    """fx/fy 为 faceWrap 内相对坐标 0..1；uv.y 上大下小，fy 用屏幕比例。"""
    return box["x"] + box["width"] * fx, box["y"] + box["height"] * fy


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    cover = [s for s in SCENES if s.startswith("cover-")]
    if cover:
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, "cover")
        pg.goto(URL + "#/", wait_until="load", timeout=60000)
        pg.evaluate("() => localStorage.clear()")
        pg.reload(wait_until="load")
        pg.wait_for_timeout(2600)   # 等 CORE 贴图加载完，分区点击才能切表情
        box = pg.locator("#faceWrap").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2

        for s in cover:
            if s == "cover-idle":
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(500)
                shot(pg, s)
            elif s == "cover-hover":
                pg.mouse.move(cx, cy)
                pg.wait_for_timeout(450)
                shot(pg, s)
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(250)
            elif s.startswith("cover-click-"):
                zone = s.split("-")[-1]
                pos = {
                    "eye":   (0.50, 0.20),   # 上 1/3 眼睛 → shock
                    "nose":  (0.50, 0.50),   # 中 1/3 鼻子 → ache
                    "mouth": (0.50, 0.82),   # 下 1/3 嘴 → laugh
                    "cheek": (0.12, 0.50),   # 左侧脸颊 → wink
                }[zone]
                px, py = face_point(box, *pos)
                pg.mouse.move(px, py)
                pg.mouse.down()
                pg.mouse.up()
                pg.wait_for_timeout(320)
                dbg = pg.evaluate("() => window.__faceDbg()")
                shot(pg, s)
                print(f"  {s} expr={dbg.get('expr')} zone={dbg.get('zone')} transient={dbg.get('transient')}", flush=True)
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(1450)   # 等 transient 过期回闲置
            elif s.startswith("cover-drag-"):
                d = s.split("-")[-1]
                pg.mouse.move(cx, cy)
                pg.mouse.down()
                off = {"up": (0, -80), "down": (0, 80), "left": (-80, 0), "right": (80, 0)}[d]
                pg.mouse.move(cx + off[0], cy + off[1], steps=8)
                pg.wait_for_timeout(260)
                dbg = pg.evaluate("() => window.__faceDbg()")
                shot(pg, s)
                print(f"  {s} expr={dbg.get('expr')} blush={dbg.get('blush')}", flush=True)
                pg.mouse.up()
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(400)
            elif s == "cover-release":
                pg.mouse.move(cx, cy)
                pg.mouse.down()
                pg.mouse.move(cx + 70, cy, steps=6)
                pg.mouse.up()
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(500)
                dbg = pg.evaluate("() => window.__faceDbg()")
                shot(pg, s)
                print(f"  {s} expr={dbg.get('expr')} blush={dbg.get('blush')}", flush=True)
            elif s == "cover-idle-random":
                pg.mouse.move(20, 20)
                pg.wait_for_timeout(3300)
                dbg = pg.evaluate("() => window.__faceDbg()")
                shot(pg, s)
                print(f"  {s} expr={dbg.get('expr')} idleExpr={dbg.get('idleExpr')}", flush=True)
        pg.close()

    plain = [s for s in SCENES if s in ("shelf", "machine", "creative", "knowledge", "front", "orbit", "card-open", "card-closed", "hover-tip")]
    if plain:
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, "desktop")
        if "shelf" in plain:
            pg.goto(URL + "#/library", wait_until="load", timeout=60000)
            pg.wait_for_timeout(5600)
            shot(pg, "shelf")
        for key in ("machine", "creative", "knowledge"):
            if key in plain:
                pg.goto(URL + f"#/planet/{key}", wait_until="load", timeout=60000)
                pg.wait_for_timeout(5200)
                shot(pg, key)
        if "front" in plain:
            if pg.evaluate("() => location.hash") != "#/planet/machine":
                pg.goto(URL + "#/planet/machine", wait_until="load", timeout=60000)
                pg.wait_for_timeout(5200)
            pg.evaluate("() => window.__charCam('front')")
            pg.wait_for_timeout(1800)
            shot(pg, "front")
            pg.evaluate("() => window.__charCam(false)")
            pg.wait_for_timeout(400)
        if "card-open" in plain or "card-closed" in plain or "hover-tip" in plain:
            if not pg.evaluate("() => location.hash").startswith("#/planet/"):
                pg.goto(URL + "#/planet/machine", wait_until="load", timeout=60000)
                pg.wait_for_timeout(5200)
            if "hover-tip" in plain:
                # 用调试钩子拿到第一个可见建筑的屏幕坐标，把鼠标移上去
                pt = pg.evaluate("() => window.__workScreen ? window.__workScreen(0) : null")
                if pt:
                    pg.mouse.move(pt["x"], pt["y"])
                    pg.wait_for_timeout(450)
                shot(pg, "hover-tip")
            if "card-open" in plain:
                pg.evaluate("() => window.__cardTest(0)")
                pg.wait_for_timeout(450)
                shot(pg, "card-open")
            if "card-closed" in plain:
                pg.evaluate("() => document.querySelector('#pcardClose').click()")
                pg.wait_for_timeout(500)
                shot(pg, "card-closed")
        if "orbit" in plain:
            pg.goto(URL + "#/orbit", wait_until="load", timeout=60000)
            pg.wait_for_timeout(3000)
            shot(pg, "orbit")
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
