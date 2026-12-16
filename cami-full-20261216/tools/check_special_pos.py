import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':1600,'height':900})
    await pg.goto(URL, wait_until='load'); await pg.wait_for_timeout(1200)
    await pg.click('#enterBtn'); await pg.wait_for_timeout(5200)
    for k in ('prince','rose','armillary','hourglass'):
      await pg.evaluate(f"__focusProp('{k}')"); await pg.wait_for_timeout(500)
    await pg.evaluate('__focusReset()'); await pg.wait_for_timeout(1400)
    print(await pg.evaluate('__uDbg()'))
    print({k: await pg.evaluate(f"__specialScreen('{k}')") for k in ('machine','creative','knowledge')})
    await b.close()
asyncio.run(main())
