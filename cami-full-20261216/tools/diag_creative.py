# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8766/index.html"
p = sync_playwright().start()
b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
pg = b.new_page(viewport={"width": 1600, "height": 900})
errs = []
pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
pg.goto(URL); pg.wait_for_timeout(1200)
pg.evaluate("() => { location.hash = '#/planet/creative'; }")
pg.wait_for_timeout(4000)
print("dbg", pg.evaluate("() => window.__planetDbg()"))
print("state", pg.evaluate("() => window.__charState()"))
print("errs", len(errs))
for e in errs[:12]: print("E", e[:300])
pg.screenshot(path=os.path.join(ROOT, "assets", "_preview", "v09-creative-diag.png"))
b.close(); p.stop()
