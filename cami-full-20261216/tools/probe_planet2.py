# -*- coding: utf-8 -*-
"""隐藏海面网格看那块发白面片是否消失。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "_preview")
URL = "http://127.0.0.1:8766/index.html#/planet/creative"

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.goto(URL, wait_until="load", timeout=40000)
    pg.wait_for_timeout(2500)
    pg.evaluate("""() => {
      const s = window.__planetDbg().scene;
      s.traverse(o => { if (o.isMesh && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 1) o.visible = false; });
    }""")
    pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, "probe-no-ocean.png"))
    print("shot ok")
    b.close()
