# -*- coding: utf-8 -*-
"""第三阶段验收试拍：书架 / 道具 / 轨道 / 手机。"""
import os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "_preview")
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, name + ".png"))

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900}); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto(URL); pg.wait_for_timeout(1200)
    # 直接进书架，跳过入场
    pg.evaluate("() => { location.hash = '#/library'; }")
    pg.wait_for_timeout(5600)
    shot(pg, "v07-shelf")
    # 道具特写
    for prop in ("prince", "rose", "armillary", "hourglass"):
        ok = pg.evaluate(f"() => window.__focusProp && window.__focusProp('{prop}')")
        pg.wait_for_timeout(500)
        print("prop", prop, ok)
        shot(pg, "v08-prop-" + prop)
    pg.evaluate("() => window.__focusReset && window.__focusReset()")
    # 轨道：先把故事关掉，不然弹窗盖住
    pg.evaluate("() => { location.hash = '#/orbit'; }")
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { const s = document.querySelector('#storyModal'); if (s) s.classList.remove('show'); const c = document.querySelector('#storyClose'); if (c) c.click(); }")
    pg.wait_for_timeout(400)
    print("orbit", pg.evaluate("() => window.__orbitDbg && window.__orbitDbg()"))
    shot(pg, "v09-orbit")
    # 手机：单独开一页，避免“桌面先建场景再缩窗口”的假象
    mb = b.new_page(viewport={"width": 390, "height": 844}); merrs = []
    mb.on("console", lambda m: merrs.append(m.text) if m.type == "error" else None)
    mb.on("pageerror", lambda e: merrs.append("PAGEERROR " + str(e)))
    mb.goto(URL); mb.wait_for_timeout(1200)
    mb.evaluate("() => { location.hash = '#/library'; }")
    mb.wait_for_timeout(5600)
    shot(mb, "v10-mobile-shelf")
    mb.evaluate("() => { location.hash = '#/orbit'; }")
    mb.wait_for_timeout(1600)
    mb.evaluate("() => { const c = document.querySelector('#storyClose'); if (c) c.click(); }")
    shot(mb, "v10-mobile-orbit")
    print("errs", len(errs), "mobile errs", len(merrs))
    for e in (errs + merrs)[:10]: print("E", e[:200])
    b.close()
