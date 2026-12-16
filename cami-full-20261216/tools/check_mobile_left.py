import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1#/library'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844})
    errs=[]
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    await pg.goto(URL, wait_until='networkidle'); await pg.wait_for_timeout(1800)
    print('initial', await pg.evaluate('__mobileShelf()'))
    await pg.click('#msPrev'); await pg.wait_for_timeout(700)
    print('left', await pg.evaluate('__mobileShelf()'))
    print('specialScreen', await pg.evaluate("__specialScreen('machine')"))
    await pg.screenshot(path=r'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\assets\_preview\r4-mobile-left.png')
    # 点标签进机械星球（不再回上一步）
    await pg.click('#msBooks .ms-book.special')
    await pg.wait_for_timeout(2600)
    print('route', await pg.evaluate('location.hash'))
    print('planet', await pg.evaluate('__planetDbg && __planetDbg()'))
    print('errs', errs)
    await b.close()
asyncio.run(main())
