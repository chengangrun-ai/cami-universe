# -*- coding: utf-8 -*-
"""Qwen4 验收截图：改前/改后同机位对比（书架/机械星/梦境星/知识星/手机）。
用法：python tools/qwen4_shots.py before|after
"""
import os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "qwen4")
os.makedirs(OUT, exist_ok=True)
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "before"
URL = "http://127.0.0.1:8766/index.html?debug=1"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors = []


def attach(page, tag):
    page.on("console", lambda m: errors.append(f"[{tag}] {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"[{tag}] PAGEERROR {e}"))


def shot(page, name):
    path = os.path.join(OUT, f"{PREFIX}-{name}.png")
    page.screenshot(path=path)
    print("shot", path)


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "desktop")
    pg.goto(URL + "#/library", wait_until="load", timeout=60000)
    pg.wait_for_timeout(5600)
    shot(pg, "shelf")

    pg.evaluate("() => { location.hash = '#/planet/machine'; }")
    pg.wait_for_timeout(5000)
    shot(pg, "machine")
    pg.evaluate("() => window.__charCam('front')")
    pg.wait_for_timeout(900)
    shot(pg, "machine-front")
    pg.evaluate("() => window.__charCam(false)")
    pg.wait_for_timeout(600)

    pg.evaluate("() => { location.hash = '#/planet/creative'; }")
    pg.wait_for_timeout(5000)
    shot(pg, "creative")

    pg.evaluate("() => { location.hash = '#/planet/knowledge'; }")
    pg.wait_for_timeout(5000)
    shot(pg, "knowledge")

    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    attach(mob, "mobile")
    mob.goto(URL + "#/library", wait_until="load", timeout=60000)
    mob.wait_for_timeout(5600)
    shot(mob, "mobile-shelf")
    mob.evaluate("() => { location.hash = '#/planet/machine'; }")
    mob.wait_for_timeout(5000)
    shot(mob, "mobile-machine")

    b.close()

print("console errors:", len(errors))
for e in errors[:10]:
    print(" E", e[:200])