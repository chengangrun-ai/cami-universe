import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1#/library'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844})
    await pg.goto(URL, wait_until='networkidle'); await pg.wait_for_timeout(2500)
    info=await pg.evaluate("""(()=>{
      const els=document.elementsFromPoint(195,400);
      return els.map(e=>{const s=getComputedStyle(e);return {tag:e.tagName,id:e.id,cls:e.className,op:s.opacity,bg:s.backgroundColor,bgi:s.backgroundImage,z:s.zIndex,pos:s.position,disp:s.display,blend:s.mixBlendMode}})
    })()""")
    print(info)
    print('html', await pg.evaluate("(()=>{const s=getComputedStyle(document.documentElement);return {bg:s.backgroundColor,op:s.opacity}})()"))
    await b.close()
asyncio.run(main())
