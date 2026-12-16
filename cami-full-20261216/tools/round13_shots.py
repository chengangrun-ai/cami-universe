# -*- coding: utf-8 -*-
"""R13 三星球终图（放大 3.4 后看有没有互穿 / 贴边）。"""
import os
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
OUT = os.path.join(ROOT, "screenshots", "round13")
BASE = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errs = []

with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    for key in ["machine", "creative", "knowledge"]:
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        pg.goto(f"{BASE}#/planet/{key}", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(4600)
        pg.screenshot(path=os.path.join(OUT, f"final-{key}.png"))
        # 索引面板展开一张（只看机械）
        if key == "machine":
            pg.locator("#wIndexBtn").click()
            pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(OUT, "final-index.png"))
        pg.close()
    b.close()
print("errors:", errs[:3], "n=", len(errs))
