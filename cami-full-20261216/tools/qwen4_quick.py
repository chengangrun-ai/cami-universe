# -*- coding: utf-8 -*-
"""快速单景截图：python tools/qwen4_quick.py <machine|creative|knowledge|library> [name]"""
import os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "qwen4")
os.makedirs(OUT, exist_ok=True)
route = sys.argv[1] if len(sys.argv) > 1 else "machine"
name = sys.argv[2] if len(sys.argv) > 2 else route
URL = "http://127.0.0.1:8766/index.html?debug=1#/" + ("library" if route == "library" else "planet/" + route)
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    pg.goto(URL, wait_until="load", timeout=60000)
    pg.wait_for_timeout(5600)
    pg.screenshot(path=os.path.join(OUT, f"quick-{name}.png"))
    if route == "machine":
        pg.evaluate("() => window.__charCam('front')")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, f"quick-{name}-front.png"))
    b.close()
print("errors:", len(errors))
for e in errors[:10]:
    print(" E", e[:220])