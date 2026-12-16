# -*- coding: utf-8 -*-
"""第三阶段正式交付截图：书架 / 道具 / 三个小人动作 / 轨道 / 集齐玫瑰 / 内容卡 / 手机。"""
import os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
errors, bad = [], []


def attach(pg):
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    pg.on("response", lambda r: bad.append((r.status, r.url)) if r.url.startswith("http://127.0.0.1:8766") and r.status >= 400 else None)


def shot(pg, name):
    path = os.path.join(OUT, name + ".png")
    pg.screenshot(path=path)
    Image.open(path).convert("RGB").save(os.path.join(OUT, name + ".jpg"), quality=92)
    print("shot", name)


def enter_library(pg, wait=5600):
    pg.evaluate("() => { location.hash = '#/library'; }")
    pg.wait_for_timeout(wait)


def take_rose(pg):
    pg.evaluate("() => window.__takeRose(true)")
    pg.wait_for_timeout(1400)


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    # ---------- 桌面主流程 ----------
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg)
    pg.goto(URL, wait_until="load", timeout=40000)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1200)
    enter_library(pg)
    shot(pg, "01-library-glow")

    for prop, name in (("prince", "02-prop-prince"), ("rose", "03-prop-rose"), ("armillary", "04-prop-armillary")):
        pg.evaluate(f"() => window.__focusProp('{prop}')")
        pg.wait_for_timeout(600)
        shot(pg, name)
    pg.evaluate("() => window.__focusReset()")

    # 机械：扫描
    pg.evaluate("() => { location.hash = '#/planet/machine'; }")
    pg.wait_for_timeout(4600)
    pg.evaluate("() => window.__charCam('front')")
    pg.wait_for_timeout(900)
    pg.evaluate("() => window.__charSet('machine','scan')")
    pg.wait_for_timeout(550)
    shot(pg, "05-action-machine-scan")
    take_rose(pg)

    # 创意：绘画
    pg.evaluate("() => { location.hash = '#/planet/creative'; }")
    pg.wait_for_timeout(4600)
    pg.evaluate("() => window.__charCam('front')")
    pg.wait_for_timeout(900)
    pg.evaluate("() => window.__charSet('creative','paint')")
    pg.wait_for_timeout(550)
    shot(pg, "06-action-creative-paint")
    # 内容卡 + 画廊（趁在创意星，站到作品点）
    pg.evaluate("() => window.__charCam(false)")
    pg.evaluate("() => window.__goPoint(1)")
    pg.wait_for_timeout(900)
    if pg.evaluate("() => document.querySelector('#pcard').classList.contains('show')"):
        shot(pg, "07-card-gallery")
    take_rose(pg)

    # 知识：阅读
    pg.evaluate("() => { location.hash = '#/planet/knowledge'; }")
    pg.wait_for_timeout(4600)
    pg.evaluate("() => window.__charCam('front')")
    pg.wait_for_timeout(900)
    pg.evaluate("() => window.__charSet('knowledge','read')")
    pg.wait_for_timeout(550)
    shot(pg, "08-action-knowledge-read")
    take_rose(pg)
    pg.wait_for_timeout(900)
    if pg.evaluate("() => document.querySelector('#storyModal').classList.contains('show')"):
        shot(pg, "09-story-all-roses")

    # 轨道：集齐三朵后的进度
    pg.evaluate("() => { location.hash = '#/orbit'; }")
    pg.wait_for_timeout(3000)
    pg.evaluate("() => { const c=document.querySelector('#storyClose'); if (c) c.click(); }")
    pg.wait_for_timeout(500)
    shot(pg, "10-orbit")
    print("progress", pg.evaluate("() => window.__progress()"))

    # ---------- 手机 ----------
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    attach(mob)
    mob.goto(URL, wait_until="load", timeout=40000); mob.wait_for_timeout(1800)
    enter_library(mob)
    shot(mob, "11-mobile-library")
    mob.evaluate("() => { location.hash = '#/orbit'; }")
    mob.wait_for_timeout(2800)
    mob.evaluate("() => { const c=document.querySelector('#storyClose'); if (c) c.click(); }")
    shot(mob, "12-mobile-orbit")

    b.close()

print("errors", len(errors), "bad", len(bad))
for e in errors[:8]: print("E", e[:160])
for s, u in bad[:8]: print("B", s, u)
sys.exit(1 if (errors or bad) else 0)
