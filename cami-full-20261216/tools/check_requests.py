import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':1600,'height':900})
    req=[]
    pg.on('request', lambda r: req.append(r.url) if '/assets/' in r.url else None)
    await pg.goto(URL, wait_until='load'); await pg.wait_for_timeout(1800)
    print('after cover',len(req))
    print('\n'.join(x.split('/assets/')[1] for x in req[:40]))
    await pg.click('#enterBtn'); await pg.wait_for_timeout(5500)
    print('after library',len(req))
    print('works',sum('assets/works/' in x for x in req),'gallery',sum('assets/gallery/' in x for x in req),'books',sum('assets/books_v2/' in x for x in req),'faces',sum('assets/faces/' in x for x in req))
    await b.close()
asyncio.run(main())
