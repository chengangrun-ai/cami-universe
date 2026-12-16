# -*- coding: utf-8 -*-
"""手机自适应巡检：390x844 全路由截图 + 横向溢出检测 + 报错收集。"""
import os, json
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
OUT = os.path.join(ROOT, "screenshots", "mobile-audit")
os.makedirs(OUT, exist_ok=True)
BASE = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
VW = int(os.environ.get("MOB_W", "390"))
VH = int(os.environ.get("MOB_H", "844"))
OUT = os.path.join(ROOT, "screenshots", "mobile-audit", f"{VW}x{VH}")
os.makedirs(OUT, exist_ok=True)

routes = [
    ("cover", "#/"),
    ("shelf", "#/library"),
    ("machine", "#/planet/machine"),
    ("creative", "#/planet/creative"),
    ("knowledge", "#/planet/knowledge"),
    ("orbit", "#/orbit"),
]

report = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    for name, hashv in routes:
        pg = b.new_page(viewport={"width": VW, "height": VH}, device_scale_factor=2,
                        is_mobile=True, has_touch=True)
        errs, fails = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        pg.on("response", lambda r: fails.append(r.url) if r.status >= 400 else None)
        pg.goto(f"{BASE}{hashv}", wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(3200)
        pg.screenshot(path=os.path.join(OUT, f"{name}.png"))
        metrics = pg.evaluate("""() => ({
          sw: document.documentElement.scrollWidth,
          iw: window.innerWidth,
          sh: document.documentElement.scrollHeight,
          ih: window.innerHeight,
          overflowX: document.documentElement.scrollWidth - window.innerWidth
        })""")
        report[name] = {**metrics, "errs": errs[:3], "fails": fails[:3]}

        if name == "machine":
            # 索引面板
            pg.locator("#wIndexBtn").click()
            pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(OUT, "machine-index.png"))
            ov = pg.evaluate("""() => {
              const b = document.getElementById('wIndexBtn').getBoundingClientRect();
              const p = document.getElementById('wIndex').getBoundingClientRect();
              const r = document.querySelector('#planet .p-radar canvas');
              const rr = r ? r.getBoundingClientRect() : null;
              return { btn:[b.x,b.y,b.width,b.height], pan:[p.x,p.y,p.width,p.height],
                       radar: rr ? [rr.x,rr.y,rr.width,rr.height] : null };
            }""")
            report["machine-index"] = ov
            # 闪现一个作品，弹内容卡
            pg.locator("#wIndex .row").first.click()
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(OUT, "machine-card.png"))
            card = pg.evaluate("""() => {
              const c = document.querySelector('.pcard'); if(!c) return null;
              const r = c.getBoundingClientRect();
              return [r.x, r.y, r.width, r.height];
            }""")
            report["machine-card"] = card
        pg.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
