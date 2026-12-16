import os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("console", lambda m: errs.append(m.type + " " + m.text))
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto("http://127.0.0.1:8766/index.html"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { location.hash = '#/library'; }"); pg.wait_for_timeout(5000)
    print("lib", pg.evaluate("""() => ({
      hash: location.hash,
      libOn: document.body.className,
      lib: getComputedStyle(document.querySelector('#library')).display,
      libOpacity: getComputedStyle(document.querySelector('#library')).opacity,
      libVis: getComputedStyle(document.querySelector('#library')).visibility,
      libClass: document.querySelector('#library').className,
      orbitOpacity: getComputedStyle(document.querySelector('#orbit')).opacity,
      orbitVis: getComputedStyle(document.querySelector('#orbit')).visibility,
      orbitClass: document.querySelector('#orbit').className,
      orbitZ: getComputedStyle(document.querySelector('#orbit')).zIndex,
      canvas: document.querySelector('#orbitCanvas').getBoundingClientRect().toJSON()
    })""" ))
    pg.evaluate("() => { location.hash = '#/orbit'; }"); pg.wait_for_timeout(2200)
    print("orbit", pg.evaluate("""() => ({
      hash: location.hash,
      cls: document.body.className,
      lib: getComputedStyle(document.querySelector('#library')).display,
      libOpacity: getComputedStyle(document.querySelector('#library')).opacity,
      libVis: getComputedStyle(document.querySelector('#library')).visibility,
      libClass: document.querySelector('#library').className,
      orbitOpacity: getComputedStyle(document.querySelector('#orbit')).opacity,
      orbitVis: getComputedStyle(document.querySelector('#orbit')).visibility,
      orbitClass: document.querySelector('#orbit').className,
      orbitZ: getComputedStyle(document.querySelector('#orbit')).zIndex,
      libZ: getComputedStyle(document.querySelector('#library')).zIndex,
      canvas: document.querySelector('#orbitCanvas').getBoundingClientRect().toJSON(),
      dbg: window.__orbitDbg ? window.__orbitDbg() : null
    })""" ))
    pg.screenshot(path=os.path.join(ROOT, "assets", "_preview", "diag-mobile-orbit.png"))
    print("errs"); [print(x[:200]) for x in errs if 'error' in x.lower() or 'PAGEERROR' in x]
    b.close()
