# -*- coding: utf-8 -*-
"""第三阶段冒烟：能不能起来、有没有报错、几个钩子是否在。"""
import os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors = []

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    pg.goto(URL, wait_until="load", timeout=40000)
    pg.wait_for_timeout(1500)
    print("hooks:", pg.evaluate("() => [typeof window.__uDbg, typeof window.__planetDbg, typeof window.__orbitDbg, typeof window.__charSet, typeof window.__storyOpen, typeof window.orbit]"))
    pg.click("#enterBtn")
    pg.wait_for_function("() => location.hash === '#/library'", timeout=20000)
    pg.wait_for_timeout(2600)
    print("u:", pg.evaluate("() => window.__uDbg()"))
    pg.screenshot(path=os.path.join(ROOT, "assets", "_preview", "v01-shelf-bloom.png"))
    print("errors:", len(errors))
    for e in errors[:20]:
        print(" E", e[:300])
    b.close()
