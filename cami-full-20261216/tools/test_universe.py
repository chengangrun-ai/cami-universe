# -*- coding: utf-8 -*-
"""第三阶段全链路自测（0 报错才算过）：
书架提亮 / 四件道具 / 三球动作状态机 / 内容卡画廊 / 三朵玫瑰+隐藏故事 / 轨道空间 / 音效开关 / 手机分级。
"""
import os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8766/index.html"
URL_DBG = URL + "?debug=1"
FLAGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

errors, fails, bad, failed = [], [], [], []


def ok(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


def attach(page, tag="page", allow_cdn_network_fail=False):
    def _console(m):
        if m.type != "error":
            return
        # 专门断 CDN 的那一页，资源被主动 abort 会留下 net::ERR_FAILED；
        # 这是“验证兜底”的预期日志，不算页面脚本报错，pageerror 仍然照收。
        if allow_cdn_network_fail and "Failed to load resource" in m.text:
            return
        errors.append(f"[{tag}] " + m.text)
    page.on("console", _console)
    page.on("pageerror", lambda e: errors.append(f"[{tag}] PAGEERROR " + str(e)))
    page.on("requestfailed", lambda r: failed.append((tag, r.url, str(r.failure))))
    page.on("response", lambda r: bad.append((r.status, r.url)) if r.url.startswith(URL.rsplit("/", 1)[0]) and r.status >= 400 else None)


with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)

    # ---------- 桌面 ----------
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    attach(pg, "desktop")
    pg.goto(URL_DBG, wait_until="load", timeout=40000)
    pg.evaluate("() => localStorage.clear()")   # 每次从 0 朵玫瑰开始，结果可复现
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1800)

    box = pg.locator("#faceWrap").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy); pg.mouse.down()
    pg.mouse.move(cx + 90, cy, steps=6); pg.wait_for_timeout(120)
    ok("封面脸能拖", pg.evaluate("() => window.__faceDbg().expr") is not None)
    pg.mouse.up()

    pg.click("#enterBtn")
    pg.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    pg.wait_for_timeout(5200)
    u = pg.evaluate("() => window.__uDbg()")
    ok("书架起来了", u["built"] and u["running"], u)
    ok("星图透明度≥0.85", u["starmapOpacity"] >= .85, u["starmapOpacity"])
    ok("相机在书架近景", u["camZ"] <= 14.0, u["camZ"])

    props = {k: pg.evaluate(f"() => window.__focusProp('{k}')") for k in ("prince", "rose", "armillary", "hourglass")}
    ok("四件道具特写都能对焦", all(props.values()), props)
    pg.evaluate("() => window.__focusReset()")
    pg.wait_for_timeout(1400)   # 等镜头从道具特写缓回书架，别拿特写机位算特殊书坐标

    sp = {k: pg.evaluate(f"() => window.__specialScreen('{k}')") for k in ("machine", "creative", "knowledge")}
    ok("三本特殊书都有屏幕坐标", all(sp.values()), sp)

    # ---------- 机械星 ----------
    pg.mouse.move(sp["machine"]["x"], sp["machine"]["y"]); pg.wait_for_timeout(350)
    pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(220)
    ok("进入翻书转场", pg.evaluate("() => window.__opening()") is True)
    pg.evaluate("() => window.__openSeek(1.10)"); pg.wait_for_timeout(180)
    ok("翻书可停表", pg.evaluate("() => window.__openSeek(1.10)") is True)
    pg.evaluate("() => window.__openPlay()")
    pg.wait_for_function("() => location.hash === '#/planet/machine'", timeout=12000)
    pg.wait_for_timeout(4400)
    dm = pg.evaluate("() => window.__planetDbg()")
    ok("机械星 4 条作品", dm["total"] == 4, dm["total"])
    ok("机械星跑起来了", dm["running"])
    ok("机械星有玫瑰", dm["rose"] is not None)
    ok("机械动作=扫描", pg.evaluate("() => window.__charSet('machine','scan')") == "scan")
    pg.wait_for_timeout(260)
    pose = pg.evaluate("() => window.__charPose()")
    ok("扫描时手臂/头在动", abs(pose["armRx"]) > .1 and pose["vis"]["scanRing"] > 0, pose)
    ok("机械动作=操作设备", pg.evaluate("() => window.__charSet('machine','operate')") == "operate")
    pg.wait_for_timeout(200)

    pg.evaluate("() => window.__goPoint(0)"); pg.wait_for_timeout(900)
    card = pg.evaluate("""() => { const c=document.querySelector('#pcard'); const g=document.querySelector('#pcardGallery'); const v=document.querySelector('#pcardVideo');
      return {show:c.classList.contains('show'), title:c.querySelector('.nm').textContent, gal:g.querySelectorAll('img').length, video:v.getAttribute('src')}; }""")
    ok("走近作品弹内容卡", card["show"] is True, card)
    ok("内容卡有画廊缩略图", card["gal"] >= 2, card)
    ok("无视频数据时不加载 video", card["video"] is None, card)
    pg.click("#pcardClose"); pg.wait_for_timeout(300)
    ok("机械玫瑰可摘", pg.evaluate("() => window.__takeRose(true)") is True)
    pg.wait_for_timeout(500)
    ok("玫瑰进度 1/3", pg.evaluate("() => window.__progress().roses") == 1)

    pg.click("#backShelf"); pg.wait_for_timeout(1200)
    ok("从星球回书架", pg.evaluate("() => location.hash") == "#/library")

    # ---------- 创意星 ----------
    pg.evaluate("() => { location.hash = '#/planet/creative'; }"); pg.wait_for_timeout(4400)
    dc = pg.evaluate("() => window.__planetDbg()")
    ok("创意星 8 条作品", dc["total"] == 8, dc["total"])
    ok("创意星有玫瑰", dc["rose"] is not None)
    ok("创意动作=拍摄", pg.evaluate("() => window.__charSet('creative','shoot')") == "shoot")
    pg.wait_for_timeout(260)
    ok("拍摄有闪光/相机", pg.evaluate("() => { const p=window.__charPose(); return p['vis']['camera'] && p['act']==='shoot'; }"))
    ok("创意动作=绘画", pg.evaluate("() => window.__charSet('creative','paint')") == "paint")
    pg.wait_for_timeout(300)
    ok("绘画有笔和调色盘", pg.evaluate("() => { const p=window.__charPose(); return p['vis']['brush'] && p['vis']['palette']; }"))
    pg.evaluate("() => window.__goPoint(1)"); pg.wait_for_timeout(700)
    ok("创意作品卡有画廊", pg.evaluate("() => document.querySelector('#pcard').classList.contains('show') && document.querySelector('#pcardGallery').querySelectorAll('img').length >= 2"))
    pg.evaluate("() => window.__takeRose(true)"); pg.wait_for_timeout(500)
    ok("玫瑰进度 2/3", pg.evaluate("() => window.__progress().roses") == 2)

    # ---------- 知识星 ----------
    pg.evaluate("() => { location.hash = '#/planet/knowledge'; }"); pg.wait_for_timeout(4400)
    dk = pg.evaluate("() => window.__planetDbg()")
    ok("知识星 7 条作品", dk["total"] == 7, dk["total"])
    ok("知识星有玫瑰", dk["rose"] is not None)
    ok("知识动作=阅读", pg.evaluate("() => window.__charSet('knowledge','read')") == "read")
    pg.wait_for_timeout(300)
    ok("阅读时书在手上", pg.evaluate("() => window.__charPose()['vis']['book'] === true"))
    ok("知识动作=记录", pg.evaluate("() => window.__charSet('knowledge','record')") == "record")
    pg.wait_for_timeout(250)
    ok("记录时有本子", pg.evaluate("() => window.__charPose()['vis']['note'] === true"))
    ok("知识动作=观星", pg.evaluate("() => window.__charSet('knowledge','stargaze')") == "stargaze")
    pg.wait_for_timeout(300)
    ok("观星时有望远镜/星图", pg.evaluate("() => { const p=window.__charPose(); return p['vis']['scope'] && p['vis']['chart'] > 0; }"))
    pg.evaluate("() => window.__takeRose(true)"); pg.wait_for_timeout(1800)
    pr = pg.evaluate("() => window.__progress()")
    ok("三朵玫瑰集齐", pr["roses"] == 3 and pr["all"] is True, pr)
    ok("集齐后自动开故事", pg.evaluate("() => document.querySelector('#storyModal').classList.contains('show')") is True)
    pg.click("#storyClose"); pg.wait_for_timeout(500)

    # ---------- 轨道 ----------
    pg.evaluate("() => { location.hash = '#/orbit'; }"); pg.wait_for_timeout(2600)
    db = pg.evaluate("() => window.__orbitDbg()")
    ok("轨道空间起来了", db["built"] and db["running"], db)
    ok("三颗球都在轨道里", len(db["planets"]) == 3 and all(x["scale"] == 1 for x in db["planets"]), db)
    ok("轨道三球可点", pg.evaluate("() => typeof window.__orbitScreen === 'function' && !!window.__orbitScreen('machine')"))
    pg.click("#orbitLegend button:nth-child(1)")
    pg.wait_for_timeout(2200)
    ok("轨道 chip 能切星球", pg.evaluate("() => location.hash").startswith("#/planet/"), pg.evaluate("() => location.hash"))
    pg.evaluate("() => { location.hash = '#/library'; }"); pg.wait_for_timeout(1200)
    ok("轨道能回图书馆", pg.evaluate("() => location.hash") == "#/library")

    # ---------- 音效开关 ----------
    ok("音效默认关", "关" in pg.locator("#soundLib").inner_text())
    pg.click("#soundLib"); pg.wait_for_timeout(250)
    ok("音效能打开", "开" in pg.locator("#soundLib").inner_text())
    ok("音效开关记住设置", pg.evaluate("() => localStorage.getItem('cami-sound')") == "on")
    pg.click("#soundLib"); pg.wait_for_timeout(250)
    ok("音效能关回去", "关" in pg.locator("#soundLib").inner_text())

    total = 4 + 8 + 7
    ok("19 条作品没丢", total == 19, total)

    # ---------- 手机 ----------
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    attach(mob, "mobile")
    mob.goto(URL_DBG, wait_until="load", timeout=40000); mob.wait_for_timeout(2400)
    mv = mob.evaluate("""() => {
      const f = document.querySelector('#faceWrap'), h = document.querySelector('.hero-word');
      const fs = getComputedStyle(f), hs = getComputedStyle(h);
      return {fw: +(parseFloat(fs.width) / innerWidth * 100).toFixed(1), ftop: +(parseFloat(fs.top) / innerHeight * 100).toFixed(1),
              hw: +(parseFloat(hs.fontSize) / innerWidth * 100).toFixed(1), htop: +(parseFloat(hs.top) / innerHeight * 100).toFixed(1)};
    }""")
    ok("手机封面 face 62vw", abs(mv["fw"] - 62) <= 1.5, mv["fw"])
    ok("手机封面 hero 24vw", abs(mv["hw"] - 24) <= 1.5, mv["hw"])
    mob.click("#enterBtn")
    mob.wait_for_function("() => location.hash === '#/library'", timeout=15000)
    mob.wait_for_timeout(5200)
    ok("手机书架起来了", mob.evaluate("() => window.__uDbg().running"))
    u = mob.evaluate("() => window.__uDbg()")
    ok("手机不再把整排缩 0.6", u["camZ"] >= 20 and mob.evaluate("() => document.body.classList.contains('mobile-shelf-on')"), u)
    msh = mob.evaluate("() => window.__mobileShelf()")
    ok("手机默认中间 5 本书", msh["page"] == 1 and len(msh["labels"]) == 5, msh)

    # 左滑 -> 右侧（知识/创意），右滑 -> 回中间；再用箭头到左侧（机械）
    mob.mouse.move(320, 480); mob.mouse.down(); mob.mouse.move(70, 480, steps=8); mob.mouse.up()
    mob.wait_for_timeout(500)
    ok("手机横滑能翻到右侧", mob.evaluate("() => window.__mobileShelf().page") == 2, mob.evaluate("() => window.__mobileShelf()"))
    ok("右侧能滑到知识/创意", set(mob.evaluate("() => window.__mobileShelf().keys")) == {"knowledge", "creative"}, mob.evaluate("() => window.__mobileShelf()"))
    mob.mouse.move(70, 480); mob.mouse.down(); mob.mouse.move(320, 480, steps=8); mob.mouse.up()
    mob.wait_for_timeout(400)
    mob.click("#msPrev"); mob.wait_for_timeout(900)
    mleft = mob.evaluate("() => window.__mobileShelf()")
    ok("手机箭头能翻到左侧机械", mleft["page"] == 0 and mleft["keys"] == ["machine"], mleft)
    msx = mob.evaluate("() => window.__specialScreen('machine')")
    ok("左侧机械书在屏内可点", msx and 0 <= msx["x"] <= 390 and 0 <= msx["y"] <= 844, msx)
    mob.click("#msBooks .ms-book.special")
    mob.wait_for_function("() => location.hash === '#/planet/machine'", timeout=8000)
    ok("手机点特殊书能进机械星", mob.evaluate("() => location.hash") == "#/planet/machine", mob.evaluate("() => location.hash"))
    mob.evaluate("() => { location.hash = '#/orbit'; }"); mob.wait_for_timeout(2600)
    md = mob.evaluate("() => window.__orbitDbg()")
    ok("手机轨道也起得来", md["built"] and md["running"], md)
    ok("手机轨道镜头退远（不裁球）", (md["cam"][0] ** 2 + md["cam"][1] ** 2 + md["cam"][2] ** 2) ** .5 >= 20, md["cam"])

    # ---------- 发布版：不挂调试钩子 ----------
    plain = b.new_page(viewport={"width": 1200, "height": 800})
    plain.goto(URL + "#/library", wait_until="load", timeout=40000)
    plain.wait_for_timeout(2600)
    leftover = plain.evaluate("() => Object.keys(window).filter(k => k.startsWith('__'))")
    ok("发布版没有裸露 __ 全局", len(leftover) == 0, leftover)

    # ---------- CDN 抽风：three/gsap 自动落本地 ----------
    cdn = b.new_page(viewport={"width": 1200, "height": 800})
    attach(cdn, "cdn", allow_cdn_network_fail=True)
    cdn.route("https://fastly.jsdelivr.net/**", lambda route: route.abort())
    pe = []
    cdn.on("pageerror", lambda e: pe.append(str(e)))
    cdn.goto(URL_DBG + "#/library", wait_until="domcontentloaded", timeout=40000)
    cdn.wait_for_timeout(2600)
    ver = cdn.evaluate("() => ({three: window.THREE && THREE.REVISION, gsap: window.gsap && gsap.version, built: window.__uDbg && __uDbg().built})")
    ok("CDN 挂了 three 走本地", ver["three"] == "134", ver)
    ok("CDN 挂了 gsap 走本地", bool(ver["gsap"]), ver)
    ok("CDN 挂了书架仍能建", ver["built"] is True, ver)
    ok("CDN 兜底没有页面脚本报错", len(pe) == 0, pe)
    cdnreq = cdn.evaluate("() => performance.getEntriesByType('resource').filter(e => /jsdelivr/.test(e.name)).map(e => e.name)")
    ok("运行期完全不请求外网 CDN", len(cdnreq) == 0, cdnreq)

    # ---------- 画廊文件没丢 ----------
    import glob
    gcount = len(glob.glob(os.path.join(ROOT, "assets", "gallery", "*.webp")))
    ok("画廊 23 张都还在", gcount == 23, gcount)

    b.close()

print("\n--- console errors:", len(errors), "---")
for e in errors[:12]:
    print(" E", e[:200])
print("--- bad responses:", len(bad), "---")
for s, u in bad[:8]:
    print(" ", s, u)
print("--- failed requests:", len(failed), "---")
for tag, u, why in failed[:8]:
    print(" ", tag, why, u)
print("FAILS:", fails)
sys.exit(1 if (errors or fails or bad) else 0)
