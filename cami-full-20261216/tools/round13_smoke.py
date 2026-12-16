# -*- coding: utf-8 -*-
"""R13 冒烟：书架 HUD 零重叠 / 星球作品索引闪现 / 封面脸活着 / 无 console 报错。"""
import os, sys, json
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站"
OUT = os.path.join(ROOT, "screenshots", "round13")
os.makedirs(OUT, exist_ok=True)
BASE = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
P, FL = [], []
def ok(n, c, e=""):
    (P if c else FL).append(n)
    print(("  PASS " if c else "  FAIL ") + n + (f"  {e}" if e else ""), flush=True)

errs = []
with sync_playwright() as p:
    b = p.chromium.launch(args=F)

    # ---------- 封面 ----------
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto(BASE + "#/", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(2600)
    ok("封面脸就绪", pg.evaluate("() => { try { return !!window.__faceDbg } catch(e){ return false } }"))
    # 呼吸/视差不崩：等 3 秒看 expr 还在
    pg.mouse.move(800, 420); pg.wait_for_timeout(600)
    ok("悬停出表情", pg.evaluate("() => window.__faceDbg().expr") == "smile",
       pg.evaluate("() => window.__faceDbg().expr"))
    pg.screenshot(path=os.path.join(OUT, "smoke-cover.png"))

    # ---------- 书架 ----------
    pg.goto(BASE + "#/library", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(3200)
    rects = pg.evaluate("""() => {
      const ids=['backCover','toOrbit','soundLib'];
      const out={}; ids.forEach(i=>{const e=document.getElementById(i); if(e){const r=e.getBoundingClientRect(); out[i]=[r.x,r.y,r.width,r.height];}});
      // 两两相交判断
      const keys=Object.keys(out); let overlap=false;
      for(let i=0;i<keys.length;i++)for(let j=i+1;j<keys.length;j++){
        const a=out[keys[i]], c=out[keys[j]];
        if(a[0] < c[0]+c[2]-.5 && c[0] < a[0]+a[2]-.5 && a[1] < c[1]+c[3]-.5 && c[1] < a[1]+a[3]-.5) overlap=true;
      }
      return {out, overlap, stats: (document.getElementById('libStats')||{}).innerText || ''};
    }""")
    ok("书架三按钮零重叠", rects["overlap"] is False, json.dumps(rects["out"], ensure_ascii=False))
    ok("馆藏卡有数字", "/" in rects["stats"], rects["stats"].replace("\n", " | "))
    pg.screenshot(path=os.path.join(OUT, "smoke-shelf.png"))

    # ---------- 星球索引 ----------
    pg.goto(BASE + "#/planet/machine", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(4200)
    btn = pg.locator("#wIndexBtn")
    ok("索引按钮存在", btn.count() == 1)
    txt = btn.inner_text()
    ok("索引显示作品数", "作品" in txt, txt)
    pg.screenshot(path=os.path.join(OUT, "smoke-planet.png"))
    btn.click()
    pg.wait_for_timeout(420)
    rows = pg.locator("#wIndex .row")
    ok("索引展开有行", rows.count() >= 1, f"{rows.count()} rows")
    pg.screenshot(path=os.path.join(OUT, "smoke-index-open.png"))
    before = pg.evaluate("() => window.__cardState ? window.__cardState() : null")
    rows.nth(rows.count() - 1).click()
    pg.wait_for_timeout(900)
    st = pg.evaluate("() => window.__cardState ? window.__cardState() : null")
    ok("闪现后弹卡", bool(st) and st.get("show") is True, json.dumps(st, ensure_ascii=False))
    ok("闪现后清单收起", pg.locator("#wIndex.show").count() == 0)
    pg.screenshot(path=os.path.join(OUT, "smoke-jump.png"))

    # 闪现后还能走：按 W
    pos0 = pg.evaluate("() => window.__uDbg ? 1 : 0")
    pg.keyboard.down("w"); pg.wait_for_timeout(900); pg.keyboard.up("w")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, "smoke-walk-after-jump.png"))

    ok("无 console 错误", len(errs) == 0, " | ".join(errs[:4]))
    b.close()

print("\nRESULT", len(P), "PASS /", len(FL), "FAIL")
if FL: print("FAILS:", FL)
sys.exit(0 if not FL else 1)
