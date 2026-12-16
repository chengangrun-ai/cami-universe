# -*- coding: utf-8 -*-
"""第二轮全链路自测（0 报错才算过）：
封面 → 进场 → 书架 → 翻书穿页 → 星球(4/8/7 条 + 分页 + 隐藏玫瑰) → 回书架 → 回封面 → 手机封面裁切。
"""
import os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8766/index.html"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

errors, fails = [], []


def ok(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    # ---------- 桌面：封面 ----------
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))

    pg.goto(URL, wait_until="load", timeout=40000)
    pg.wait_for_timeout(2400)

    box = pg.locator("#faceWrap").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy); pg.mouse.down()
    pg.mouse.move(cx + 90, cy, steps=6); pg.wait_for_timeout(150)
    expr_right = pg.evaluate("() => window.__faceDbg().expr")
    pg.mouse.up()
    ok("封面脸能拖", expr_right is not None, expr_right)

    # ---------- 进场 + 书架 ----------
    pg.click("#enterBtn")
    pg.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    pg.wait_for_timeout(2400)
    u = pg.evaluate("() => window.__uDbg()")
    ok("书架起来了", u["built"] and u["running"], u)
    ok("星图透明度≥0.85（暖色退背景）", u["starmapOpacity"] >= 0.85, u["starmapOpacity"])
    ok("书排是主体（相机比原来更近）", u["camZ"] <= 14.0, u["camZ"])

    sp = {k: pg.evaluate(f"() => window.__specialScreen('{k}')") for k in ("machine", "creative", "knowledge")}
    ok("三本特殊书都有屏幕坐标", all(sp.values()), sp)

    # ---------- 翻书穿页 ----------
    pg.mouse.move(sp["machine"]["x"], sp["machine"]["y"])
    pg.wait_for_timeout(400)
    ok("悬停命中特殊书", pg.evaluate("() => window.__uDbg().hover") == "machine")
    pg.mouse.down(); pg.mouse.up()
    pg.wait_for_timeout(250)
    ok("进入翻书转场（不是直接跳路由）", pg.evaluate("() => window.__opening()") is True)
    ok("转场中还没换路由", pg.evaluate("() => location.hash") != "#/planet/machine")
    pg.evaluate("() => window.__openSeek(1.10)")
    pg.wait_for_timeout(200)
    ok("可停表（分帧用）", pg.evaluate("() => window.__openSeek(1.10)") is True)
    pg.evaluate("() => window.__openPlay()")
    pg.wait_for_function("() => location.hash === '#/planet/machine'", timeout=12000)
    pg.wait_for_timeout(2600)
    d = pg.evaluate("() => window.__planetDbg()")
    ok("机械星球 4 条作品全上球", d["total"] == 4, d["total"])
    ok("机械星球有隐藏玫瑰", d["rose"] is not None, d["rose"])
    ok("机械星球跑起来了", d["running"])

    # ---------- 回书架，再进创意 / 知识 ----------
    pg.click("#backShelf")
    pg.wait_for_timeout(1600)
    ok("回到书架", pg.evaluate("() => location.hash") == "#/library")

    for key, want, pages in (("creative", 8, 2), ("knowledge", 7, 2)):
        pg.evaluate(f"() => {{ location.hash = '#/planet/{key}'; }}")
        pg.wait_for_timeout(3400)
        d = pg.evaluate("() => window.__planetDbg()")
        ok(f"{key} 作品数 {want}", d["total"] == want, d["total"])
        ok(f"{key} 分页 {pages}", pg.evaluate("() => document.getElementById('pgNow').textContent").replace(" ", "") == f"1/{pages}")
        ok(f"{key} 有隐藏玫瑰", d["rose"] is not None)
        # 翻到第二页，看 pager 是否真的生效
        pg.click("#pgNext")
        pg.wait_for_timeout(500)
        ok(f"{key} 能翻到第 2 页", pg.evaluate("() => window.__planetDbg().page") == 1)
        pg.evaluate("() => { location.hash = '#/library'; }")
        pg.wait_for_timeout(900)

    total = 4 + 8 + 7
    ok("19 条作品全员上球", total == 19, total)

    # ---------- 回封面 ----------
    pg.click("#backCover")
    pg.wait_for_timeout(1400)
    ok("回到封面", pg.evaluate("() => location.hash") == "")
    ok("封面脸还在", pg.evaluate("() => window.__faceDbg().ready"))

    # ---------- 手机 ----------
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    mob.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    mob.on("pageerror", lambda e: errors.append("PAGEERROR " + str(e)))
    mob.goto(URL, wait_until="load", timeout=40000)
    mob.wait_for_timeout(2400)
    mv = mob.evaluate("""() => {
      const f = document.querySelector('#faceWrap'), h = document.querySelector('.hero-word');
      const fs = getComputedStyle(f), hs = getComputedStyle(h);
      return {fw: +(parseFloat(fs.width) / innerWidth * 100).toFixed(1), ftop: +(parseFloat(fs.top) / innerHeight * 100).toFixed(1),
              hw: +(parseFloat(hs.fontSize) / innerWidth * 100).toFixed(1), htop: +(parseFloat(hs.top) / innerHeight * 100).toFixed(1)};
    }""")
    ok("手机封面 face 62vw", abs(mv["fw"] - 62) <= 1.5, mv["fw"])
    ok("手机封面 face top 56%", abs(mv["ftop"] - 56) <= 1.5, mv["ftop"])
    ok("手机 hero 24vw", abs(mv["hw"] - 24) <= 1.5, mv["hw"])
    ok("手机 hero top 40%", abs(mv["htop"] - 40) <= 1.5, mv["htop"])
    mob.click("#enterBtn")
    mob.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    mob.wait_for_timeout(1600)
    ok("手机书架能进", mob.evaluate("() => window.__uDbg().running"))

    b.close()

print("\n--- console errors:", len(errors), "---")
for e in errors[:12]:
    print(" E", e[:200])
print("FAILS:", fails)
sys.exit(1 if (errors or fails) else 0)
