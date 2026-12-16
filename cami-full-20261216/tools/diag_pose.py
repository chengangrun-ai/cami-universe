# -*- coding: utf-8 -*-
"""动作特写诊断：看手臂角度、道具可见性，拍近景。"""
import os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "_preview")
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
p = sync_playwright().start(); b = p.chromium.launch(args=FLAGS)
pg = b.new_page(viewport={"width": 1600, "height": 900}); errs = []
pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
pg.goto(URL); pg.wait_for_timeout(1200)
for key, act in (("machine", "scan"), ("creative", "paint"), ("knowledge", "read")):
    pg.evaluate(f"() => {{ location.hash = '#/planet/{key}'; }}")
    pg.wait_for_timeout(4400)
    pg.evaluate("() => window.__charCam('front')")
    pg.wait_for_timeout(1000)
    print(key, "set", pg.evaluate(f"() => window.__charSet('{key}', '{act}')"))
    pg.wait_for_timeout(260)
    print(key, pg.evaluate("() => window.__charPose()"))
    pg.screenshot(path=os.path.join(OUT, f"v06-{key}-{act}.png"))
print("errs", len(errs)); [print("E", e[:200]) for e in errs[:8]]
b.close(); p.stop()
