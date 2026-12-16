# 审查用：定位加载失败的资源 / 控制台报错来源
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8766/index.html'

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    fails, cons = [], []
    pg.on('requestfailed', lambda r: fails.append((r.url, r.failure)))
    pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(6000)
    pg.evaluate("location.hash='#/library'")
    pg.wait_for_timeout(4000)
    pg.evaluate("location.hash='#/orbit'")
    pg.wait_for_timeout(3000)
    print('FAILED REQUESTS:')
    for u, f in fails:
        print('  ', u, f)
    print('CONSOLE ERRORS:')
    for c in cons:
        print('  ', c)
    b.close()