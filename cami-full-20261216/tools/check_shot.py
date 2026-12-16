import asyncio
from playwright.async_api import async_playwright
from PIL import Image
URL='http://127.0.0.1:8766/index.html?debug=1#/library'
OUT=r'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\assets\_preview\r4-mobile-second.png'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844})
    await pg.goto(URL, wait_until='networkidle'); await pg.wait_for_timeout(3000)
    print('wipe', await pg.evaluate("(()=>{const e=document.querySelector('#pageWipe');return {op:getComputedStyle(e).opacity,bg:getComputedStyle(e).background,disp:getComputedStyle(e).display}})()"))
    print('bloom', await pg.evaluate("(()=>{const e=document.querySelector('#libBloom');return {op:getComputedStyle(e).opacity,bg:getComputedStyle(e).background}})()"))
    await pg.screenshot(path=OUT)
    im=Image.open(OUT); print(im.size, im.getpixel((195,400)), im.getpixel((195,50)))
    await b.close()
asyncio.run(main())
