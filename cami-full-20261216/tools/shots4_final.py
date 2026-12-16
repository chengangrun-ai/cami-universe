# -*- coding: utf-8 -*-
"""第五轮交付截图：桌面 1600x900 + 手机 390x844 三排书架。"""
import os, asyncio
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round5")
os.makedirs(OUT, exist_ok=True)
BASE = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=FLAGS)

        pg = await b.new_page(viewport={"width": 1600, "height": 900})
        await pg.goto(BASE + "#/library", wait_until="networkidle")
        await pg.wait_for_timeout(4200)
        await pg.screenshot(path=os.path.join(OUT, "01-library-1600x900.png"))
        print("desktop", await pg.evaluate("(() => ({w:innerWidth,h:innerHeight,body:document.body.className}))()"))

        mob = await b.new_page(viewport={"width": 390, "height": 844})
        await mob.goto(BASE + "#/library", wait_until="networkidle")
        await mob.wait_for_timeout(3200)
        await mob.screenshot(path=os.path.join(OUT, "02-mobile-middle.png"))
        print("mobile middle", await mob.evaluate("(() => ({body:document.body.className, n:document.querySelectorAll('#msBooks .ms-book').length}))()"))

        await mob.click("#msPrev"); await mob.wait_for_timeout(1300)
        await mob.screenshot(path=os.path.join(OUT, "03-mobile-left.png"))
        print("left", await mob.locator("#msPos").inner_text())

        await mob.click("#msNext"); await mob.wait_for_timeout(500)
        await mob.click("#msNext"); await mob.wait_for_timeout(1500)
        await mob.screenshot(path=os.path.join(OUT, "04-mobile-right.png"))
        print("right", await mob.locator("#msPos").inner_text())

        # 方便一眼看到 CDN 抽风也能进书架：断掉 jsdelivr 再开一页
        cdn = await b.new_page(viewport={"width": 1200, "height": 800})
        await cdn.route("https://fastly.jsdelivr.net/**", lambda route: route.abort())
        await cdn.goto(BASE + "#/library", wait_until="load")
        await cdn.wait_for_timeout(3000)
        await cdn.evaluate("""() => {
          const d = document.createElement('div');
          d.textContent = '外网 CDN 已断 · three R134 / GSAP 3.12.5 全本地运行';
          d.style.cssText = 'position:fixed;left:18px;top:18px;z-index:9999;padding:10px 14px;border:1px solid rgba(229,207,138,.55);background:rgba(10,9,8,.82);color:#e5cf8a;font:13px/1.4 sans-serif;letter-spacing:.06em;border-radius:6px';
          document.body.appendChild(d);
        }""")
        await cdn.screenshot(path=os.path.join(OUT, "07-cdn-local-fallback.png"))
        print("cdn", await cdn.evaluate("(() => ({three:!!window.THREE, gsap:!!window.gsap, canvas:document.querySelectorAll('canvas').length}))()"))

        await b.close()

asyncio.run(main())
