# -*- coding: utf-8 -*-
"""第三阶段试拍 2：道具特写 / 动作正面 / 三玫瑰解锁 / 轨道。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "_preview")
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors = []

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    pg.goto(URL, wait_until="load", timeout=40000)
    pg.wait_for_timeout(1600)
    pg.click("#enterBtn")
    pg.wait_for_function("() => location.hash === '#/library'", timeout=20000)
    pg.wait_for_timeout(2400)

    for name in ("prince", "rose", "armillary"):
        pg.evaluate(f"() => window.__focusProp('{name}')")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(OUT, f"v02-prop-{name}.png"))
    pg.evaluate("() => window.__focusReset()")
    pg.wait_for_timeout(600)

    for key, act in (("machine", "scan"), ("creative", "paint"), ("knowledge", "read")):
        pg.evaluate(f"() => {{ location.hash = '#/planet/{key}'; }}")
        pg.wait_for_timeout(4600)
        pg.evaluate("() => window.__charCam('front')")
        pg.wait_for_timeout(1100)
        got = pg.evaluate(f"() => window.__charSet('{key}', '{act}')")
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, f"v03-{key}-{act}.png"))
        print("act", key, act, got, pg.evaluate("() => { const s = window.__charState(); return s && s.act; }"))
        pg.evaluate("() => window.__takeRose(true)")
        print("rose", key, pg.evaluate("() => window.__progress()"))

    pg.evaluate("() => { location.hash = '#/orbit'; }")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(OUT, "v04-orbit-allrose.png"))
    print("orbit:", pg.evaluate("() => window.__orbitDbg()"))
    print("story open:", pg.evaluate("() => document.getElementById('storyModal').classList.contains('show')"))
    if pg.evaluate("() => document.getElementById('storyModal').classList.contains('show')"):
        pg.screenshot(path=os.path.join(OUT, "v05-story.png"))

    print("errors:", len(errors))
    for e in errors[:20]:
        print(" E", e[:300])
    b.close()
