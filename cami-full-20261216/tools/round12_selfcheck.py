# -*- coding: utf-8 -*-
"""第十二轮 E 项：全功能自检（用户硬性要求，做完不许急着交）。

严格按用户清单逐项走一遍并截图核对：
  封面 悬停/点眼/点鼻/点嘴/点脸颊/四方向拖动/闲置3s随机/松手还原/回封面不冻结
  书架 三本特殊书翻开穿页
  三星 走路+点地走+转向+hover建筑出名字+走近弹窗+×关闭+摘玫瑰
  轨道 点星切换+中心小脸
  手机 横滑；音效 开关
  确认无穿模、白板、卡片关不掉、表情卡住。
输出 screenshots/round12/selfcheck-*.png 与 PASS/FAIL 汇总。
"""
import os
import sys
import urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "screenshots", "round12")
os.makedirs(OUT, exist_ok=True)
URL = "http://127.0.0.1:8766/index.html?debug=1"
F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

try:
    r = urllib.request.urlopen("http://127.0.0.1:8766/index.html", timeout=4)
    print("SERVICE OK", r.status, len(r.read()), flush=True)
except Exception as e:
    print("SERVICE NOT READY:", type(e).__name__, e, flush=True)
    sys.exit(2)

PASS, FAIL = [], []
def ok(name, cond, extra=""):
    (PASS if cond else FAIL).append(name)
    print(("  PASS " if cond else "  FAIL ") + name + (f"  {extra}" if extra else ""), flush=True)

errors = []
def attach(pg, tag):
    pg.on("console", lambda m: errors.append(f"[{tag}] {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(f"[{tag}] PAGEERROR {e}"))
    pg.on("response", lambda r: errors.append(f"[{tag}] HTTP{r.status} {r.url}") if r.status >= 400 else None)
    pg.on("requestfailed", lambda r: errors.append(f"[{tag}] REQFAIL {r.url}"))

def shot(pg, name):
    pg.screenshot(path=os.path.join(OUT, f"selfcheck-{name}.png"))

with sync_playwright() as p:
    b = p.chromium.launch(args=F)

    # ---------------- 封面 ----------------
    print("\n== 封面表情 ==", flush=True)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "cover")
    # new_page 是独立 context，localStorage 本就干净；不做 clear+reload，
    # 避免软件渲染下 reload(load) 偶发 30s 超时。
    pg.goto(URL + "#/", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(2600)
    box = pg.locator("#faceCanvas").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    fd = lambda: pg.evaluate("() => window.__faceDbg()")

    pg.mouse.move(20, 20); pg.wait_for_timeout(400)
    ok("封面闲置肤色正常(blush=0)", fd()["blush"] == 0, f"expr={fd()['expr']}")
    pg.mouse.move(cx, cy); pg.wait_for_timeout(420)
    ok("封面悬停固定 smile", fd()["expr"] == "smile", f"expr={fd()['expr']}")
    shot(pg, "cover-hover")
    pg.mouse.move(20, 20); pg.wait_for_timeout(300)
    for name, (fx, fy), want in [("eye", (.5, .2), "shock"), ("nose", (.5, .5), "ache"),
                                 ("mouth", (.5, .82), "laugh"), ("cheek", (.12, .5), "wink")]:
        pg.mouse.move(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
        pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(300)
        d = fd(); ok(f"封面点{name}→{want}", d["expr"] == want and d["zone"] == want,
                     f"expr={d['expr']} zone={d['zone']}")
        shot(pg, f"cover-click-{name}")
        pg.mouse.move(20, 20); pg.wait_for_timeout(1400)
    for name, off, want in [("up", (0, -80), "gaze-up"), ("down", (0, 80), "gaze-down"),
                            ("left", (-80, 0), "gaze-left"), ("right", (80, 0), "gaze-right")]:
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + off[0], cy + off[1], steps=8)
        pg.wait_for_timeout(260)
        d = fd(); ok(f"封面{name}拖→{want}", d["expr"] == want, f"expr={d['expr']}")
        shot(pg, f"cover-drag-{name}")
        pg.mouse.up(); pg.mouse.move(20, 20); pg.wait_for_timeout(300)
    # 闲置每 3 秒切一个 CORE（与上一个不同）：按 3 秒节奏采样，每次采样读切换后的值
    seq = []
    for i in range(4):
        pg.wait_for_timeout(3100); seq.append(fd()["idleExpr"])
    ok("封面闲置3s随机切CORE(相邻不重复)",
       len(set(seq)) >= 2 and all(seq[i] != seq[i - 1] for i in range(1, len(seq))),
       f"seq={seq}")
    shot(pg, "cover-idle-random")
    # 松手 / 离开 / 切场景回封面
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 70, cy, steps=6); pg.mouse.up()
    pg.wait_for_timeout(350)
    ok("封面松手泛红归零", fd()["blush"] == 0, f"blush={fd()['blush']}")
    pg.mouse.move(20, 20); pg.wait_for_timeout(350)
    ok("封面离开泛红归零", fd()["blush"] == 0)
    pg.evaluate("() => {location.hash='#/library'}"); pg.wait_for_timeout(1600)
    pg.evaluate("() => {location.hash='#/'}"); pg.wait_for_timeout(2200)
    ok("切场景回封面不冻结暗红", fd()["blush"] == 0, f"blush={fd()['blush']} expr={fd()['expr']}")
    pg.close()

    # ---------------- 书架三本特殊书穿页 ----------------
    print("\n== 书架翻书穿页 ==", flush=True)
    # 每本书用独立 page：穿页动画结束后会 go('#/planet/xxx')，若共用 page 会串到下一轮。
    shelf0 = b.new_page(viewport={"width": 1600, "height": 900})
    attach(shelf0, "shelf")
    shelf0.goto(URL + "#/library", wait_until="load", timeout=60000)
    shelf0.wait_for_timeout(5600)
    sp = {k: shelf0.evaluate(f"() => window.__specialScreen('{k}')") for k in ("machine", "creative", "knowledge")}
    ok("三本特殊书都有屏幕坐标", all(sp.values()), str({k: (round(v["x"]), round(v["y"])) if v else None for k, v in sp.items()}))
    shelf0.screenshot(path=os.path.join(OUT, "selfcheck-shelf.png"))
    shelf0.close()

    for k in ("machine", "creative", "knowledge"):
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, "shelf-" + k)
        pg.goto(URL + "#/library", wait_until="load", timeout=60000)
        pg.wait_for_timeout(5200)
        s = pg.evaluate(f"() => window.__specialScreen('{k}')")
        pg.mouse.move(s["x"], s["y"]); pg.wait_for_timeout(320)
        pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(260)
        opened = pg.evaluate("() => window.__opening()")
        landed = pg.evaluate("() => location.hash") == f"#/planet/{k}"
        ok(f"书架点{k}进翻书穿页", (opened is True) or landed,
           f"opening={opened} hash={pg.evaluate('() => location.hash')}")
        if opened:
            pg.evaluate("() => window.__openSeek(1.10)"); pg.wait_for_timeout(160)
            if k == "machine":
                ok("翻书可停表", pg.evaluate("() => window.__openSeek(1.10)") is True)
                shot(pg, "shelf-pageflip")
            pg.evaluate("() => window.__openPlay()")
            pg.wait_for_timeout(2600)
            if k == "machine":
                ok("穿页落到机械星球", pg.evaluate("() => location.hash") == "#/planet/machine",
                   pg.evaluate("() => location.hash"))
        pg.close()

    # ---------------- 三星：走路 / 点地 / hover / 弹窗 / × / 玫瑰 ----------------
    print("\n== 三星交互 ==", flush=True)
    for key, total in (("machine", 4), ("creative", 8), ("knowledge", 7)):
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        attach(pg, key)
        pg.goto(URL + f"#/planet/{key}", wait_until="load", timeout=60000)
        pg.wait_for_timeout(5200)
        d = pg.evaluate("() => window.__planetDbg()")
        ok(f"{key} 作品数 {total}", d["total"] == total, f"total={d['total']}")
        ok(f"{key} running", d["running"] is True)
        # 走路：按 W 后角位移 > 0
        c0 = pg.evaluate("() => window.__planetDbg().cd")
        pg.keyboard.down("w"); pg.wait_for_timeout(1100); pg.keyboard.up("w")
        c1 = pg.evaluate("() => window.__planetDbg().cd")
        moved = sum(abs(a - bb) for a, bb in zip(c0, c1))
        ok(f"{key} WASD 走路生效", moved > 1e-4, f"Δ={moved:.4f}")
        # 点地走
        pg.mouse.click(800, 720); pg.wait_for_timeout(900)
        ok(f"{key} 点地走 speed>0", pg.evaluate("() => window.__planetDbg().speed") > 0,
           f"speed={pg.evaluate('() => window.__planetDbg().speed')}")
        # hover 建筑出名字
        ws = pg.evaluate("() => window.__workScreen(0)")
        if ws:
            pg.mouse.move(ws["x"], ws["y"]); pg.wait_for_timeout(420)
            c = pg.evaluate("() => window.__cardState()")
            ok(f"{key} hover建筑出名字", c["tip"] and len(c["tipText"]) > 0, f"tipText={c['tipText']!r}")
            if key == "machine": shot(pg, "planet-hover-name")
            pg.mouse.move(20, 20); pg.wait_for_timeout(250)
        else:
            ok(f"{key} hover建筑出名字", False, "workScreen(0)=null")
        # 走近弹窗
        pg.evaluate("() => window.__goPoint(0)"); pg.wait_for_timeout(950)
        ok(f"{key} 走近弹作品卡", pg.evaluate("() => window.__cardState().show") is True)
        if key == "machine": shot(pg, "planet-card-open")
        # × 一次关掉且不重开
        pg.click("#pcardClose"); pg.wait_for_timeout(1100)
        c = pg.evaluate("() => window.__cardState()")
        ok(f"{key} × 一次点中即关且不重开", c["show"] is False, f"dismissed={c['dismissed']}")
        if key == "machine": shot(pg, "planet-card-closed")
        # Esc 关闭 + 关闭后能再开
        pg.evaluate("() => window.__goPoint(1)"); pg.wait_for_timeout(950)
        ok(f"{key} 关闭后能开新卡", pg.evaluate("() => window.__cardState().show") is True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(900)
        ok(f"{key} Esc 关闭", pg.evaluate("() => window.__cardState().show") is False)
        # 摘玫瑰
        pg.evaluate("() => window.__takeRose(true)"); pg.wait_for_timeout(600)
        ok(f"{key} 玫瑰可摘", pg.evaluate("() => window.__planetDbg().roseTaken") is True)
        shot(pg, f"planet-{key}")
        pg.close()

    # ---------------- 轨道：点星切换 + 中心小脸 ----------------
    print("\n== 轨道 ==", flush=True)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "orbit")
    pg.goto(URL + "#/orbit", wait_until="load", timeout=60000)
    pg.wait_for_timeout(3000)
    od = pg.evaluate("() => window.__orbitDbg()")
    ok("轨道三球都在", len(od["planets"]) == 3)
    ok("轨道中心不再是黄球(含平面脸+光晕+环)",
       any("MeshBasicMaterial" in t for t in od["coreTypes"]) and any("Sprite" in t for t in od["coreTypes"]),
       f"coreTypes={od['coreTypes']}")
    shot(pg, "orbit-core-face")
    s = pg.evaluate("() => window.__orbitScreen('machine')")
    ok("轨道星球可点(有屏幕坐标)", s is not None)
    pg.click("#orbitLegend button:nth-child(1)"); pg.wait_for_timeout(2200)
    ok("轨道 chip 切到星球", pg.evaluate("() => location.hash").startswith("#/planet/"),
       pg.evaluate("() => location.hash"))
    pg.close()

    # ---------------- 手机横滑 ----------------
    print("\n== 手机 ==", flush=True)
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    attach(mob, "mobile")
    mob.goto(URL + "#/library", wait_until="load", timeout=60000)
    mob.wait_for_timeout(5600)
    mp0 = mob.evaluate("() => window.__mobileShelf().page")
    mob.mouse.move(320, 480); mob.mouse.down(); mob.mouse.move(70, 480, steps=8); mob.mouse.up()
    mob.wait_for_timeout(800)
    mp1 = mob.evaluate("() => window.__mobileShelf().page")
    ok("手机横滑能翻页", mp0 != mp1, f"page {mp0}→{mp1}")
    mob.screenshot(path=os.path.join(OUT, "selfcheck-mobile-shelf.png"))
    mob.close()

    # ---------------- 音效开关 ----------------
    print("\n== 音效 ==", flush=True)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "sound")
    pg.goto(URL + "#/library", wait_until="load", timeout=60000)
    pg.wait_for_timeout(3000)
    # 用 text_content 而非 inner_text：后者对 visibility:hidden 的元素返回空串，
    # 在场景过渡那一帧会误判（test_universe.py 首跑偶发 FAIL 就是这个原因）。
    tx = lambda: pg.locator("#soundLib").text_content()
    ok("音效默认关", "关" in tx(), f"text={tx()!r}")
    pg.click("#soundLib"); pg.wait_for_timeout(250)
    ok("音效能打开", "开" in tx(), f"text={tx()!r}")
    ok("音效记住设置", pg.evaluate("() => localStorage.getItem('cami-sound')") == "on")
    pg.click("#soundLib"); pg.wait_for_timeout(250)
    ok("音效能关回去", "关" in tx(), f"text={tx()!r}")
    pg.close()

    b.close()

print("\n===== 自检汇总 =====", flush=True)
print(f"PASS {len(PASS)} / FAIL {len(FAIL)}", flush=True)
for f in FAIL: print("  FAIL:", f, flush=True)
print("console/HTTP/request errors:", len(errors), flush=True)
for e in errors[:12]: print("  E", e[:180], flush=True)
sys.exit(1 if FAIL or errors else 0)
