# -*- coding: utf-8 -*-
"""本地预览服务器：队列开大，避免大量图片预加载时偶发 connection refused。"""
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8766

Handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer.request_queue_size = 128

with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"serving {ROOT} at http://127.0.0.1:{PORT}", flush=True)
    httpd.serve_forever()
