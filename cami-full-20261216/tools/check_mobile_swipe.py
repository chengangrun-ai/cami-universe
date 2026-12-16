import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True)
    errs=[]; pg.on('console',lambda m: errs.append(m.type+':'+m.text) if m.type=='error' else None)
    await pg.goto(URL, wait_until='load'); await pg.wait_for_timeout(1200)
    await pg.click('#enterBtn'); await pg.wait_for_timeout(5400)
    print('start', await pg.evaluate('__mobileShelf()'), await pg.evaluate('location.hash'))
    await pg.mouse.move(320,480); await pg.mouse.down(); await pg.mouse.move(70,480,steps=8); await pg.mouse.up(); await pg.wait_for_timeout(700)
    print('swipe left', await pg.evaluate('__mobileShelf()'), await pg.evaluate('location.hash'))
    await pg.mouse.move(70,480); await pg.mouse.down(); await pg.mouse.move(320,480,steps=8); await pg.mouse.up(); await pg.wait_for_timeout(500)
    print('swipe right', await pg.evaluate('__mobileShelf()'), await pg.evaluate('location.hash'))
    await pg.click('#msPrev'); await pg.wait_for_timeout(1000)
    print('prev', await pg.evaluate('__mobileShelf()'), await pg.evaluate('location.hash'))
    print('btn count', await pg.locator('#msBooks .ms-book.special').count(), await pg.locator('#msBooks .ms-book.special').inner_text())
    print('opening before', await pg.evaluate('__opening && __opening()'))
    await pg.locator('#msBooks .ms-book.special').click()
    await pg.wait_for_timeout(400)
    print('after click 400ms', await pg.evaluate('location.hash'), await pg.evaluate('__opening && __opening()'))
    for t in (1000,1000,1000):
      await pg.wait_for_timeout(t)
      print('after',t, await pg.evaluate('location.hash'), await pg.evaluate('__opening && __opening()'))
    print('errs',errs)
    await b.close()
asyncio.run(main())
