# -*- coding: utf-8 -*-
"""R13 细节核对：序号牌是否可读、闪现后机位、雷达点。"""
import os
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
OUT = os.path.join(ROOT, "screenshots", "round13")
BASE = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.goto(BASE + "#/planet/machine", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(4500)
    pg.locator("#wIndexBtn").click()
    pg.wait_for_timeout(300)
    pg.locator("#wIndex .row").nth(0).click()
    pg.wait_for_timeout(700)
    pg.locator("#pcardClose").click()      # 关掉卡，看落地机位和序号牌
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, "detail-after-jump.png"))
    pg.locator("#wIndexBtn").click()
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, "detail-index.png"))
    b.close()
print("done")
