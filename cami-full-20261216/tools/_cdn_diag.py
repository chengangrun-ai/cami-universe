import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = await b.new_page(viewport={"width": 1200, "height": 800})
        logs=[]
        pg.on("console", lambda m: logs.append((m.type, m.text)))
        pg.on("pageerror", lambda e: logs.append(("pageerror", str(e))))
        await pg.route("https://fastly.jsdelivr.net/**", lambda route: route.abort())
        try:
            await pg.goto("http://127.0.0.1:8766/index.html?debug=1#/library", wait_until="domcontentloaded", timeout=25000)
            print("goto domcontentloaded ok")
        except Exception as e:
            print("goto err", type(e).__name__, str(e)[:200])
        await pg.wait_for_timeout(4000)
        print(await pg.evaluate("() => ({ready:document.readyState, three:window.THREE&&THREE.REVISION, gsap:window.gsap&&gsap.version, dbg:window.__uDbg?__uDbg().built:null})"))
        print("logs", logs[:6])
        await b.close()

asyncio.run(main())
