import os
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots")
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors, bad = [], []

def attach(pg):
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    pg.on("response", lambda r: bad.append((r.status, r.url)) if r.url.startswith("http://127.0.0.1:8766") and r.status >= 400 else None)

def shot(pg, name):
    path = os.path.join(OUT, name + ".png")
    pg.screenshot(path=path)
    Image.open(path).convert("RGB").save(os.path.join(OUT, name + ".jpg"), quality=92)

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900}); attach(pg)
    pg.goto(URL); pg.evaluate("() => localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1000)
    for key in ("machine", "creative", "knowledge"):
        pg.evaluate(f"() => {{ location.hash = '#/planet/{key}'; }}")
        pg.wait_for_timeout(4300)
        pg.evaluate("() => window.__takeRose(true)")
        pg.wait_for_timeout(1500)
    pg.evaluate("() => { location.hash = '#/orbit'; }")
    pg.wait_for_timeout(3000)
    pg.evaluate("() => { const c=document.querySelector('#storyClose'); if (c) c.click(); }")
    pg.wait_for_timeout(600)
    print("orbit", pg.evaluate("() => window.__orbitDbg()"))
    shot(pg, "10-orbit")
    # 手机轨道：单独一页，从 0 玫瑰花也拍一张完整布局
    mb = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True); attach(mb)
    mb.goto(URL); mb.wait_for_timeout(1200)
    mb.evaluate("() => { location.hash = '#/library'; }"); mb.wait_for_timeout(5600)
    mb.evaluate("() => { location.hash = '#/orbit'; }"); mb.wait_for_timeout(2800)
    shot(mb, "12-mobile-orbit")
    print("errors", len(errors), "bad", len(bad))
    b.close()
