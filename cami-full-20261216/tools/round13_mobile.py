# -*- coding: utf-8 -*-
"""R13 手机端（390x844）核对：书架 HUD 不叠、馆藏行可读、索引按钮/面板不压摇杆。"""
import os
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
OUT = os.path.join(ROOT, "screenshots", "round13")
BASE = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    pg.goto(f"{BASE}#/library", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(OUT, "m-shelf.png"))
    # HUD 矩形检测
    rects = pg.evaluate("""() => {
      const ids = {b:'backCover', o:'toOrbit', s:'soundLib'};
      const out = {};
      for (const k in ids) { const el = document.getElementById(ids[k]); if (!el) continue;
        const r = el.getBoundingClientRect(); out[k] = [r.x, r.y, r.width, r.height]; }
      return out;
    }""")
    ov = pg.evaluate("""() => {
      const a = document.getElementById('backCover').getBoundingClientRect();
      const t = document.querySelector('.lib-tools').getBoundingClientRect();
      const hit = !(a.right < t.left || a.left > t.right || a.bottom < t.top || a.top > t.bottom);
      return {overlap: hit, a: [a.x,a.y,a.width,a.height], t: [t.x,t.y,t.width,t.height]};
    }""")
    print("HUD", rects, "overlap", ov)

    pg.goto(f"{BASE}#/planet/machine", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(3600)
    pg.screenshot(path=os.path.join(OUT, "m-planet.png"))
    pg.locator("#wIndexBtn").click()
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(OUT, "m-index.png"))
    geo = pg.evaluate("""() => {
      const b = document.getElementById('wIndexBtn').getBoundingClientRect();
      const p = document.getElementById('wIndex').getBoundingClientRect();
      const r = document.querySelector('#planet .p-radar canvas');
      const rr = r ? r.getBoundingClientRect() : null;
      return {btn:[b.x,b.y,b.width,b.height], pan:[p.x,p.y,p.width,p.height],
              radar: rr ? [rr.x,rr.y,rr.width,rr.height] : null};
    }""")
    print("PLANET", geo)
    b.close()
