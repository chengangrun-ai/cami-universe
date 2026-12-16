# -*- coding: utf-8 -*-
"""抓 GitHub 仓库的 README + 截图。只用公开页面，不登录。
输出：
  tools/_gh/<repo>/README.md     原文
  tools/_gh/<repo>/img_*.png|jpg 仓库里的截图
  tools/_gh/report.txt           每个仓库的摘要（人工分类用）
"""
import os, re, json, urllib.request, urllib.parse, sys, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tools", "_gh")
os.makedirs(OUT, exist_ok=True)

REPOS = [
    "agent-reach", "camiai-programming-workflow", "cleanup-junk", "cv-studio",
    "deck-foundry-site", "gongzi-original", "gongzi-teaches-code",
    "gongzi-teaches-code-audit", "gongzi-teaches-code-debt",
    "gongzi-teaches-code-gain", "gongzi-teaches-code-help",
    "gongzi-teaches-code-review", "jimo", "lumastack-web", "mt5-ex5-fallback",
    "opensourceoss", "pindou-gongzi", "shanleme", "wordbridge", "chengangrun-ai",
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
      "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}


def get(url, timeout=30, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def repo_meta(repo):
    """从仓库主页拿 meta description / 语言 / topics"""
    try:
        html = get(f"https://github.com/chengangrun-ai/{repo}")
    except Exception as e:
        return {"desc": "", "lang": "", "note": str(e)[:60]}
    desc = ""
    m = re.search(r'<meta name="description" content="([^"]*)"', html)
    if m:
        desc = m.group(1).strip()
    langs = re.findall(r'<span class="color-fg-default text-bold mr-1">([^<]+)</span>\s*<span>([\d.]+%)</span>', html)
    note = ""
    if 'This repository is empty' in html:
        note = "empty"
    return {"desc": desc, "lang": ",".join(f"{a}({b})" for a, b in langs[:3]), "note": note}


def readme(repo):
    for name in ("README.md", "readme.md", "Readme.md", "README.MD", "README_zh.md"):
        for br in ("HEAD", "main", "master"):
            url = f"https://raw.githubusercontent.com/chengangrun-ai/{repo}/{br}/{name}"
            try:
                txt = get(url, timeout=20)
                if txt.strip():
                    return txt, url
            except Exception:
                continue
    return "", ""


IMG_MD = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
IMG_HTML = re.compile(r'<img[^>]+src="([^"]+)"')
IMG_BARE = re.compile(r'(?:^|\s)(https://[^\s"\'<>]+\.(?:png|jpg|jpeg|gif|webp))', re.I)


def resolve(repo, br_hint, path):
    """把 README 里的相对图片路径换成 raw 直链"""
    path = path.strip().strip("'\"")
    if path.startswith("http"):
        # github blob 链接转 raw
        path = path.replace("github.com/chengangrun-ai/", "raw.githubusercontent.com/chengangrun-ai/")
        path = path.replace("/blob/", "/")
        return path
    path = path.lstrip("./")
    return f"https://raw.githubusercontent.com/chengangrun-ai/{repo}/HEAD/{path}"


report = []
for repo in REPOS:
    d = os.path.join(OUT, repo)
    os.makedirs(d, exist_ok=True)
    meta = repo_meta(repo)
    txt, src = readme(repo)
    if txt:
        with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
            f.write(txt)
    # 抓图
    cands = []
    for rx in (IMG_MD, IMG_HTML, IMG_BARE):
        for m in rx.finditer(txt):
            u = resolve(repo, "HEAD", m.group(1))
            if u.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and u not in cands:
                cands.append(u)
    saved = []
    for i, u in enumerate(cands[:8]):
        ext = os.path.splitext(urllib.parse.urlparse(u).path)[1].lower() or ".png"
        if ext == ".jpeg": ext = ".jpg"
        fn = f"img_{i+1}{ext}"
        fp = os.path.join(d, fn)
        if os.path.exists(fp):
            saved.append(fn); continue
        try:
            data = get(u, timeout=40, binary=True)
            if len(data) < 3000:      # 太小的多半是徽章
                continue
            with open(fp, "wb") as f:
                f.write(data)
            saved.append(fn)
        except Exception:
            continue
    report.append({
        "repo": repo, "desc": meta["desc"], "lang": meta["lang"],
        "note": meta["note"], "readme_len": len(txt),
        "imgs": saved, "img_urls": cands[:8],
    })
    print(f"{repo}  readme={len(txt)}  imgs={len(saved)}  lang={meta['lang']}")

with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print("done ->", os.path.join(OUT, "report.json"))
