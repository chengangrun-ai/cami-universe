# -*- coding: utf-8 -*-
"""第十二轮 B：移动手感数值验证（前进/后退/左右线速度一致、斜向不自动跑、
转向阻尼、点地走平滑加减速）。每个方向开独立页面，避免切场景清空状态。

用法： python tools/round12_move_check.py before|after
"""
import math
import sys
from playwright.sync_api import sync_playwright

TAG = sys.argv[1] if len(sys.argv) > 1 else "before"
URL = "http://127.0.0.1:8766/index.html?debug=1#/planet/machine"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

def ang(a, b):
    d = max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b))))
    return math.acos(d)

def new_page(b, tag):
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.on("console", lambda m: errs.append("CONSOLE " + m.text) if m.type == "error" else None)
    pg.goto(URL, wait_until="load", timeout=60000)
    pg.wait_for_timeout(4600)
    return pg, errs

with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    results = {}
    allerrs = []
    for label, keys, hold in [("W", ["w"], 1400), ("S", ["s"], 1400),
                              ("A", ["a"], 1400), ("D", ["d"], 1400),
                              ("W+D", ["w", "d"], 1400), ("Shift+W", ["Shift", "w"], 1400)]:
        pg, errs = new_page(b, label)
        c0 = pg.evaluate("() => window.__planetDbg().cd")
        for k in keys:
            pg.keyboard.down(k)
        pg.wait_for_timeout(hold)
        c1 = pg.evaluate("() => window.__planetDbg().cd")
        spd = pg.evaluate("() => window.__planetDbg().speed")
        for k in reversed(keys):
            pg.keyboard.up(k)
        a = ang(c0, c1)
        results[label] = a
        print(f"  {TAG} {label:9s} move={a:.4f} rad  speed={spd:.3f}", flush=True)
        allerrs += errs
        pg.close()

    walk = [results[k] for k in ("W", "S", "A", "D")]
    print(f"  {TAG} WALK spread = {max(walk)-min(walk):.4f} rad (W/S/A/D 极差)", flush=True)
    if results["W"] > 0:
        print(f"  {TAG} diagonal/single = {results['W+D']/results['W']:.3f} (应≈1.0，不应≈1.7 自动跑)", flush=True)
        print(f"  {TAG} shift/single = {results['Shift+W']/results['W']:.3f} (应≈1.7)", flush=True)

    # 点地走：点画面下方空地，采 speed 序列
    pg, errs = new_page(b, "clickmove")
    pg.mouse.click(800, 700)
    speeds = []
    for i in range(10):
        pg.wait_for_timeout(300)
        speeds.append(pg.evaluate("() => window.__planetDbg().speed"))
    print(f"  {TAG} click-to-move speed seq = {speeds}", flush=True)
    allerrs += errs
    print(f"  {TAG} ERRORS = {allerrs[:5]}", flush=True)
    b.close()
