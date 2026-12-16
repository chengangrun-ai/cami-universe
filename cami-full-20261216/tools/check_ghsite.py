# -*- coding: utf-8 -*-
"""校验 _ghsite 干净目录：起静态服务，跑封面/书架/机械星，统计 404 与 console 错误。"""
import os, sys, threading, functools
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\_ghsite"
SHOT = r"C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\screenshots\round13"
PORT = 8771
handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
httpd = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()

F = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
fails, errs = [], []
with sync_playwright() as p:
    b = p.chromium.launch(args=F)
    pg = b.new_page(viewport={"width": 1600, "height": 900})
    pg.on("requestfailed", lambda r: fails.append(r.url))
    pg.on("response", lambda r: fails.append(r.url) if r.status >= 400 else None)
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto(f"http://127.0.0.1:{PORT}/#/", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(SHOT, "gh-cover.png"))
    pg.goto(f"http://127.0.0.1:{PORT}/#/library", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(2200)
    pg.goto(f"http://127.0.0.1:{PORT}/#/planet/machine", wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(3600)
    pg.screenshot(path=os.path.join(SHOT, "gh-planet.png"))
    b.close()

httpd.shutdown()
print("FAILED:", sorted(set(fails)))
print("ERRORS:", errs[:5], "n=", len(errs))
sys.exit(1 if fails or errs else 0)
