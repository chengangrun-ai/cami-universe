# -*- coding: utf-8 -*-
"""调试钩子统一加 if (DEBUG)：发布版 query 里没有 ?debug=1 就不挂 window。"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()
s, n = re.subn(r'(?m)^(\s*)window\.(__[A-Za-z0-9_]+)\s*=', r"\1if (DEBUG) window.\2 =", s)
print("debug assignments", n)
open(p, "w", encoding="utf-8", newline="\n").write(s)
