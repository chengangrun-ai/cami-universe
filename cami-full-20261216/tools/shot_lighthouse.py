import asyncio, os
from playwright.async_api import async_playwright

OUT = r'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\screenshots\round5\06-lighthouse.png'
URL = 'http://127.0.0.1:8766/tools/lighthouse-round5-final.report.html'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        await pg.goto(URL, wait_until='networkidle')
        await pg.wait_for_timeout(1200)
        # 尽量把评分卡露全，页面顶部就是这张
        await pg.screenshot(path=OUT)
        print(await pg.evaluate("(() => ({title:document.title,h:document.body.scrollHeight}))()"))
        await b.close()

asyncio.run(main())
