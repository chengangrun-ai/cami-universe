import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        pg = await b.new_page(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        await pg.add_init_script("""
          window.__lcp = [];
          try {
            new PerformanceObserver(list => {
              for (const e of list.getEntries()) {
                window.__lcp.push({t: e.startTime, size: e.size, tag: e.element && e.element.tagName, sel: e.element && e.element.id});
              }
            }).observe({type:'largest-contentful-paint', buffered:true});
          } catch(e) {}
        """)
        await pg.goto("http://127.0.0.1:8766/index.html", wait_until="domcontentloaded", timeout=30000)
        for i in range(10):
            await pg.wait_for_timeout(1000)
            print(i+1, await pg.evaluate("() => window.__lcp"))
        await b.close()

asyncio.run(main())
