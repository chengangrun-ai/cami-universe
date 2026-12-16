# -*- coding: utf-8 -*-
"""排查创意星球左侧那块发白的面片：逐个隐藏候选网格再截图。"""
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
    pg.evaluate("() => window.__planetDbg().running")
    # 列出场景里所有网格
    info = pg.evaluate("""() => {
      const s = window.__planetDbg().scene;
      const out = [];
      s.traverse(o => {
        if (!o.isMesh) return;
        const g = o.geometry, m = o.material;
        out.push({
          type: g.type, params: g.parameters ? Object.keys(g.parameters).reduce((a,k)=>{a[k]=g.parameters[k];return a;},{}) : {},
          mesh: !!o.isInstancedMesh, mat: m.type,
          opacity: m.opacity, transparent: m.transparent,
          order: o.renderOrder, visible: o.visible,
          pos: o.getWorldPosition(new (window.THREE ? window.THREE.Vector3 : Object)()) ? null : null
        });
      });
      return out;
    }""")
    for i, m in enumerate(info):
        print(i, m["type"], m["mat"], "op=", m["opacity"], "tr=", m["transparent"], m["params"])
    b.close()
