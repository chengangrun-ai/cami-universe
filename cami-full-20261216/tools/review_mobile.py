# 审查用：手机视口实测书架是否白屏（不覆盖 Ds4.1 的 diag_*）
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8766/index.html'
OUT = 'assets/_preview/review-mobile.png'

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(5000)
    pg.evaluate("location.hash='#/library'")
    pg.wait_for_timeout(5000)
    info = pg.evaluate("() => ({ ms: document.body.classList.contains('mobile-shelf-on'), "
                       "msBooks: document.querySelectorAll('.ms-book').length, "
                       "canvases: document.querySelectorAll('canvas').length, "
                       "bg: getComputedStyle(document.body).backgroundColor })")
    pg.screenshot(path=OUT)
    print('INFO', info)
    print('ERRORS', errs)
    b.close()