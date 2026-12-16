# -*- coding: utf-8 -*-
"""本地跑通 + 出图（第二轮）：
封面 / 进场中段 / 书架 / 悬停 / 翻书穿页分帧 / 三星球 / 手机。
只负责出图，链路断言在 test_universe.py。
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "_preview")
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

errors = []

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    # ---------- 桌面 ----------
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))

    pg.goto(URL, wait_until="load", timeout=40000)
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(OUT, "u01-cover.png"))

    # 进场中段
    pg.click("#enterBtn")
    pg.wait_for_timeout(150)
    pg.evaluate("() => window.__introSeek(0.9)")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, "u02-transition.png"))
    pg.evaluate("() => window.__introPlay()")
    pg.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    pg.wait_for_timeout(2400)

    # 书架主体
    pg.screenshot(path=os.path.join(OUT, "u03-shelf.png"))
    print("shelf:", pg.evaluate("() => window.__uDbg()"))

    # 悬停（拍铭牌）
    sp = pg.evaluate("() => window.__specialScreen('creative')")
    if sp:
        pg.mouse.move(sp["x"], sp["y"] - 12)
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, "u04-hover.png"))

    # 翻书穿页：停表拍分帧
    sp = pg.evaluate("() => window.__specialScreen('machine')")
    pg.mouse.move(sp["x"], sp["y"])
    pg.wait_for_timeout(250)
    pg.mouse.down(); pg.mouse.up()
    pg.wait_for_timeout(200)
    for i, t in enumerate((0.0, 0.55, 1.10, 1.75, 2.30)):
        pg.evaluate(f"() => window.__openSeek({t})")
        pg.wait_for_timeout(220)
        pg.screenshot(path=os.path.join(OUT, f"u10-open-{i}.png"))

    pg.evaluate("() => window.__openPlay()")
    pg.wait_for_function("() => location.hash === '#/planet/machine'", timeout=12000)
    pg.wait_for_timeout(450)
    pg.screenshot(path=os.path.join(OUT, "u10-open-5-macro.png"))
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(OUT, "u05-planet-machine.png"))

    # 另两颗
    for key, name in (("creative", "u06-planet-creative.png"), ("knowledge", "u07-planet-knowledge.png")):
        pg.evaluate(f"() => {{ location.hash = '#/planet/{key}'; }}")
        pg.wait_for_timeout(4200)
        pg.screenshot(path=os.path.join(OUT, name))
        print(key, pg.evaluate("() => { const d = window.__planetDbg(); return {r:d.running, n:d.total, page:d.page}; }"))

    # ---------- 手机 ----------
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    mob.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    mob.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    mob.goto(URL, wait_until="load", timeout=40000)
    mob.wait_for_timeout(2400)
    mob.screenshot(path=os.path.join(OUT, "u08-mobile-cover.png"))
    mob.click("#enterBtn")
    mob.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    mob.wait_for_timeout(1800)
    mob.screenshot(path=os.path.join(OUT, "u09-mobile-shelf.png"))
    print("mobile cover:", mob.evaluate("""() => {
      const f = document.querySelector('#faceWrap').getBoundingClientRect();
      const h = document.querySelector('.hero-word').getBoundingClientRect();
      return {fw: +(f.width / innerWidth * 100).toFixed(1), ftop: +(f.top / innerHeight * 100).toFixed(1),
              hw: +(h.width / innerWidth * 100).toFixed(1), htop: +(h.top / innerHeight * 100).toFixed(1)};
    }"""))

    b.close()

print("errors:", len(errors))
for e in errors[:12]:
    print(" E", e[:200])
