import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        cases = [
            ("desktop", {"width":1600,"height":900}, "http://127.0.0.1:8766/index.html?debug=1"),
            ("mobile", {"width":390,"height":844}, "http://127.0.0.1:8766/index.html?debug=1"),
            ("plain", {"width":1200,"height":800}, "http://127.0.0.1:8766/index.html#/library"),
            ("cdn", {"width":1200,"height":800}, "http://127.0.0.1:8766/index.html?debug=1#/library"),
        ]
        for name, vp, url in cases:
            pg = await b.new_page(viewport=vp)
            errs, fails = [], []
            pg.on("console", lambda m, n=name: errs.append((n, m.type, m.text)) if m.type=="error" else None)
            pg.on("pageerror", lambda e, n=name: errs.append((n,"pageerror",str(e))))
            pg.on("requestfailed", lambda r, n=name: fails.append((n, r.url, r.failure)))
            if name == "cdn":
                await pg.route("https://fastly.jsdelivr.net/**", lambda route: route.abort())
            try:
                await pg.goto(url, wait_until="domcontentloaded", timeout=25000)
                await pg.wait_for_timeout(2500)
            except Exception as e:
                print(name, "gotoerr", type(e).__name__, str(e)[:100])
            print(name, "errs", errs, "failed", fails)
            await pg.close()
        await b.close()

asyncio.run(main())
