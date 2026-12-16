import asyncio
from playwright.async_api import async_playwright

URL = 'http://127.0.0.1:8766/index.html?debug=1#/library'
OUT = r'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\assets\_preview\r4-mobile-first.png'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        pg = await b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        errs, bad = [], []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: bad.append(r.url + ' ' + str(r.failure)))
        await pg.goto(URL, wait_until='networkidle')
        await pg.wait_for_timeout(1500)
        print('dbg', await pg.evaluate('typeof __mobileShelf'))
        print('mobile', await pg.evaluate('__mobileShelf && __mobileShelf()'))
        print('body', await pg.evaluate('document.body.className'))
        print('errs', errs)
        print('bad', bad)
        await pg.screenshot(path=OUT)
        await b.close()

asyncio.run(main())
