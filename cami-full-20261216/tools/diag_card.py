import os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900}); errs = []
    pg.on("console", lambda m: errs.append(m.type + " " + m.text))
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto("http://127.0.0.1:8766/index.html"); pg.wait_for_timeout(1000)
    pg.evaluate("() => { location.hash = '#/planet/creative'; }")
    pg.wait_for_timeout(4800)
    print("go", pg.evaluate("() => window.__goPoint(2)"))
    pg.wait_for_timeout(800)
    print("dbg", pg.evaluate("""() => { const d=window.__planetDbg(); return { near:d.near, page:d.page, dot:d.dot.slice(0,6), vis: window.__pointVis ? window.__pointVis() : null }; }"""))
    print("log", pg.evaluate("() => window.__cardLog || []"))
    print("cardtest", pg.evaluate("() => window.__cardTest(2)"))
    pg.wait_for_timeout(300)
    info = pg.evaluate("""() => {
      const card = document.querySelector('#pcard');
      const gal = document.querySelector('#pcardGallery');
      const vid = document.querySelector('#pcardVideo');
      return {
        cardShow: card ? card.classList.contains('show') : null,
        title: card ? card.querySelector('.nm').textContent : null,
        gallery: gal ? gal.querySelectorAll('img').length : -1,
        gallerySrcs: gal ? [...gal.querySelectorAll('img')].slice(0,3).map(i => i.getAttribute('src')) : [],
        videoSrc: vid ? vid.getAttribute('src') : null,
        videoOn: vid ? vid.classList.contains('on') : null
      };
    }""")
    print(info)
    pg.screenshot(path=os.path.join(ROOT, "assets", "_preview", "v11-card.png"))
    print("errs"); [print(x[:200]) for x in errs if 'error' in x.lower() or 'PAGEERROR' in x]
    b.close()
