import asyncio
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?debug=1#/library'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(headless=True)
    pg=await b.new_page(viewport={'width':390,'height':844})
    await pg.goto(URL, wait_until='networkidle'); await pg.wait_for_timeout(2500)
    ids=['cover','stage','library','universeCanvas','hud','libBloom','enterBtn','intro','veil','pageWipe','mobile-shelf','mshelf','assetSink']
    for id in ids:
      r=await pg.evaluate("""(id)=>{const e=document.getElementById(id)||document.querySelector('.'+id); if(!e)return null; const s=getComputedStyle(e); const b=e.getBoundingClientRect(); return {tag:e.tagName,op:s.opacity,bg:s.backgroundColor,bgi:s.backgroundImage,z:s.zIndex,pos:s.position,disp:s.display,vis:s.visibility,pe:s.pointerEvents,w:b.width,h:b.height,x:b.x,y:b.y}}""",id)
      print(id,r)
    await b.close()
asyncio.run(main())
