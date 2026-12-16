# -*- coding: utf-8 -*-
"""第三阶段试拍：道具特写 / 动作 / 轨道，先看有没有硬伤。"""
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
    pg.screenshot(path=os.path.join(OUT, "v01-shelf-bloom.png"))

    for name in ("prince", "rose", "armillary"):
        ok = pg.evaluate(f"() => window.__focusProp('{name}')")
        pg.wait_for_timeout(1300)
        pg.screenshot(path=os.path.join(OUT, f"v02-prop-{name}.png"))
        print("focus", name, ok)
    pg.evaluate("() => window.__focusReset()")
    pg.wait_for_timeout(700)

    pg.evaluate("() => { location.hash = '#/planet/machine'; }")
    pg.wait_for_timeout(3600)
    print("planet:", pg.evaluate("() => { const d = window.__planetDbg(); return {total:d.total, act:d.act, parts:d.parts, speed:d.speed}; }"))
    for act in ("scan", "operate", "observe", "idle"):
        print("set", act, pg.evaluate(f"() => window.__charSet('machine', '{act}')"))
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, f"v03-mach-{act}.png"))
    print("state:", pg.evaluate("() => { const s = window.__charState(); return {act:s.act, locked:s.locked, props:Object.keys(s.props)}; }"))

    pg.evaluate("() => { location.hash = '#/orbit'; }")
    pg.wait_for_timeout(2600)
    print("orbit:", pg.evaluate("() => window.__orbitDbg()"))
    pg.screenshot(path=os.path.join(OUT, "v04-orbit.png"))

    print("prog:", pg.evaluate("() => window.__progress()"))
    print("errors:", len(errors))
    for e in errors[:20]:
        print(" E", e[:300])
    b.close()
