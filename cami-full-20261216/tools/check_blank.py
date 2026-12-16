import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1#/library'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844})
    await pg.goto(URL, wait_until='networkidle'); await pg.wait_for_timeout(2200)
    print('u', await pg.evaluate('__uDbg && __uDbg()'))
    print('veil', await pg.evaluate("(()=>{const e=document.querySelector('#veil');return {op:getComputedStyle(e).opacity,bg:getComputedStyle(e).background,disp:getComputedStyle(e).display}})()"))
    print('body', await pg.evaluate("(()=>({bg:getComputedStyle(document.body).backgroundColor, cls:document.body.className}))()"))
    print('canvas', await pg.evaluate("(()=>{const c=document.querySelector('#universeCanvas'); return {w:c.width,h:c.height,disp:getComputedStyle(c).display,op:getComputedStyle(c).opacity}})()"))
    print('shelf', await pg.evaluate("(()=>{const e=document.querySelector('#library');return {op:getComputedStyle(e).opacity,vis:getComputedStyle(e).visibility}})()"))
    await b.close()
asyncio.run(main())
