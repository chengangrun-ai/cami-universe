# -*- coding: utf-8 -*-
"""画书架用的书封面 + 星图背景。
- 9 本经典文学：程序化绘制（书名/作者准确，各自配色，无乱码）
- 3 本特殊书：仓库真实截图做封面主体 + 星球纹样
- assets/planets/starmap.png：圆形蓝色星象图（金线星座 + 行星 + 暖金边）
注意：只画静态图，不改任何原素材。
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = os.path.join(ROOT, "assets", "books")
PLANETS = os.path.join(ROOT, "assets", "planets")
GH = os.path.join(ROOT, "tools", "_gh")
os.makedirs(BOOKS, exist_ok=True)
os.makedirs(PLANETS, exist_ok=True)

W, H = 600, 900
GOLD = (201, 162, 39)
GOLD_L = (231, 208, 148)
PAPER = (243, 239, 230)

F_SERIF = "C:\\Windows\\Fonts\\georgia.ttf"
F_SERIF_B = "C:\\Windows\\Fonts\\georgiab.ttf"
F_SERIF_I = "C:\\Windows\\Fonts\\georgiai.ttf"
F_SANS = "C:\\Windows\\Fonts\\segoeui.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def center(d, xy, text, f, fill, spacing=0):
    """带字距的居中文字"""
    if spacing:
        widths = [d.textlength(c, font=f) for c in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = xy[0] - total / 2
        for c, w in zip(text, widths):
            d.text((x, xy[1]), c, font=f, fill=fill, anchor="la")
            x += w + spacing
    else:
        d.text(xy, text, font=f, fill=fill, anchor="ma")


def frame(d, inset=34, color=GOLD, width=2, inner=True):
    d.rectangle([inset, inset, W - inset, H - inset], outline=color, width=width)
    if inner:
        d.rectangle([inset + 8, inset + 8, W - inset - 8, H - inset - 8], outline=(*color,), width=1)


def corner_orn(d, x, y, s=1, color=GOLD):
    """四角小花饰"""
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cx, cy = x + dx * 26 * s, y + dy * 26 * s
        d.line([cx, cy, cx + dx * 18 * s, cy], fill=color, width=1)
        d.line([cx, cy, cx, cy + dy * 18 * s], fill=color, width=1)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=color)


def vgrad(size, top, bottom):
    im = Image.new("RGB", (1, size[1]))
    d = ImageDraw.Draw(im)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        d.point((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return im.resize(size)


def paper_grain(im, amount=10):
    px = im.load()
    w, h = im.size
    rnd = random.Random(7)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            n = rnd.randint(-amount, amount)
            r, g, b = px[x, y][:3]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im


def classic(slug, title_lines, author, bg_top, bg_bottom, ink, emblem_fn, sub=None, small="A NOVEL"):
    im = vgrad((W, H), bg_top, bg_bottom).convert("RGB")
    d = ImageDraw.Draw(im)
    paper_grain(im, 6)
    frame(d)
    corner_orn(d, 40, 40)
    corner_orn(d, W - 40, H - 40)

    # 顶部小字
    center(d, (W / 2, 74), small.upper(), font(F_SANS, 15), GOLD_L, spacing=4)

    # 书名
    fsize = 62 if max(len(l) for l in title_lines) <= 11 else 46
    f_title = font(F_SERIF_B, fsize)
    y = 132
    for line in title_lines:
        center(d, (W / 2, y), line, f_title, ink, spacing=2)
        y += int(fsize * 1.12)

    # 分隔线 + 作者
    d.line([W / 2 - 78, y + 16, W / 2 + 78, y + 16], fill=GOLD, width=1)
    d.ellipse([W / 2 - 4, y + 12, W / 2 + 4, y + 20], fill=GOLD)
    center(d, (W / 2, y + 34), author, font(F_SERIF_I, 25), ink)

    # 主图区
    emblem_fn(d, (W / 2, 620), ink)

    if sub:
        center(d, (W / 2, H - 86), sub, font(F_SANS, 14), GOLD_L, spacing=3)

    im.save(os.path.join(BOOKS, f"{slug}.jpg"), quality=92)
    print("cover", slug)


# ---------------- 各书主图（只用几何形状，避免乱码） ----------------
def em_silhouette(d, c, ink):
    """悲惨世界：低头的人影 + 光晕"""
    x, y = c
    d.ellipse([x - 120, y - 150, x + 120, y + 90], outline=(*GOLD,), width=1)
    body = [(x - 26, y + 110), (x - 26, y - 10), (x - 14, y - 58), (x + 14, y - 58), (x + 26, y - 10), (x + 26, y + 110)]
    d.polygon(body, fill=ink)
    d.ellipse([x - 18, y - 96, x + 18, y - 60], fill=ink)


def em_flowers(d, c, ink):
    """傲慢与偏见：玫瑰小花丛"""
    x, y = c
    rnd = random.Random(3)
    for i in range(7):
        px = x - 110 + i * 36
        py = y + 40 - (i % 3) * 30
        r = 22 - (i % 3) * 3
        d.ellipse([px - r, py - r, px + r, py + r], outline=(120, 60, 60), width=2)
        for a in range(6):
            ang = a * math.pi / 3
            d.ellipse([px + math.cos(ang) * r * .55 - r * .34, py + math.sin(ang) * r * .55 - r * .34,
                       px + math.cos(ang) * r * .55 + r * .34, py + math.sin(ang) * r * .55 + r * .34],
                      outline=(150, 80, 70), width=1)
        d.line([px, py + r, px + rnd.randint(-8, 8), y + 130], fill=(90, 110, 70), width=2)
    d.ellipse([x - 150, y + 110, x + 150, y + 150], fill=(90, 110, 70))


def em_eye(d, c, ink):
    """1984：巨眼"""
    x, y = c
    d.ellipse([x - 150, y - 78, x + 150, y + 78], fill=(238, 230, 214))
    d.ellipse([x - 46, y - 46, x + 46, y + 46], fill=(40, 20, 20))
    d.ellipse([x - 18, y - 30, x + 10, y - 2], fill=(235, 225, 210))
    d.ellipse([x - 150, y - 78, x + 150, y + 78], outline=ink, width=5)


def em_windmill(d, c, ink):
    """堂吉诃德：风车 + 山丘"""
    x, y = c
    d.polygon([(x - 210, y + 150), (x - 40, y + 150), (x - 125, y + 20)], fill=(*ink,))
    d.rectangle([x - 62, y - 40, x + 62, y + 150], fill=(120, 96, 70))
    d.polygon([(x - 76, y - 40), (x + 76, y - 40), (x, y - 96)], fill=(96, 76, 56))
    for a in range(4):
        ang = a * math.pi / 2 + 0.35
        px, py = x + math.cos(ang) * 96, y - 10 + math.sin(ang) * 96
        d.line([x, y - 10, px, py], fill=ink, width=6)
        d.rectangle([px - 26, py - 8, px + 26, py + 8], fill=ink)
    d.ellipse([x - 8, y - 18, x + 8, y - 2], fill=GOLD)


def em_littleprince(d, c, ink):
    """小王子：星球 + 星星 + 小人"""
    x, y = c
    d.ellipse([x - 108, y - 20, x + 108, y + 120], fill=(210, 196, 168))
    d.ellipse([x - 108, y - 20, x + 108, y + 120], outline=GOLD, width=2)
    # 小人
    d.ellipse([x - 14, y - 78, x + 14, y - 50], fill=(236, 210, 160))
    d.polygon([(x - 18, y - 50), (x + 18, y - 50), (x + 34, y - 6), (x - 34, y - 6)], fill=(120, 170, 120))
    d.line([x + 25, y - 40, x + 70, y - 62], fill=(220, 120, 90), width=4)
    for sx, sy, r in ((-160, -60, 9), (-120, 10, 6), (120, -90, 11), (150, -10, 5), (-40, -120, 7), (60, 60, 4)):
        star(d, (x + sx, y + sy), r, GOLD_L)


def star(d, c, r, color):
    x, y = c
    d.polygon([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3),
               (x, y + r), (x - r * .3, y + r * .3), (x - r, y), (x - r * .3, y - r * .3)], fill=color)


def em_house(d, c, ink):
    """百年孤独：马孔多的房子 + 棕榈"""
    x, y = c
    d.rectangle([x - 120, y - 20, x + 120, y + 120], fill=(226, 208, 178))
    d.polygon([(x - 140, y - 20), (x + 140, y - 20), (x, y - 100)], fill=(120, 70, 50))
    d.rectangle([x - 20, y + 40, x + 20, y + 120], fill=(90, 60, 40))
    for px in (x - 170, x + 170):
        d.line([px, y + 120, px + (10 if px > x else -10), y - 70], fill=(80, 70, 40), width=7)
        for a in (-0.7, -0.2, 0.3):
            d.arc([px - 60, y - 110, px + 60, y - 20], int(math.degrees(a)), int(math.degrees(a)) + 40, fill=(90, 110, 70), width=6)


def em_arch(d, c, ink):
    """追忆似水年华：石板路 + 拱门"""
    x, y = c
    d.rectangle([x - 150, y - 40, x + 150, y + 140], fill=(216, 200, 172))
    d.rounded_rectangle([x - 90, y + 10, x + 90, y + 140], radius=60, fill=(150, 130, 105))
    d.rounded_rectangle([x - 60, y + 40, x + 60, y + 140], radius=40, fill=(110, 95, 78))
    for i in range(5):
        d.line([x - 190 + i * 12, y + 150, x + 190 - i * 12, y + 150 - i * 12], fill=(170, 150, 120), width=3)


def em_lone(d, c, ink):
    """局外人：烈日下的人影"""
    x, y = c
    d.ellipse([x - 60, y - 150, x + 60, y - 30], fill=(230, 190, 110))
    for a in range(16):
        ang = a * math.pi / 8
        d.line([x + math.cos(ang) * 72, y - 90 + math.sin(ang) * 72,
                x + math.cos(ang) * 108, y - 90 + math.sin(ang) * 108], fill=(230, 190, 110), width=3)
    d.polygon([(x - 18, y + 150), (x - 14, y + 10), (x + 14, y + 10), (x + 18, y + 150)], fill=ink)
    d.ellipse([x - 15, y - 26, x + 15, y + 4], fill=ink)


def em_forest(d, c, ink):
    """挪威的森林：树干"""
    x, y = c
    rnd = random.Random(11)
    for i in range(7):
        px = x - 165 + i * 55 + rnd.randint(-8, 8)
        w = rnd.randint(12, 20)
        d.rectangle([px, y - 160, px + w, y + 160], fill=(38, 52, 66))
        d.line([px + w // 2, y - 160, px + w // 2, y + 160], fill=(120, 140, 150), width=2)
    d.ellipse([x - 150, y + 120, x + 150, y + 170], fill=(24, 34, 44))


# ---------------- 9 本经典 ----------------
classic("les-miserables", ["Les", "Misérables"], "Victor Hugo",
        (28, 30, 36), (12, 13, 16), (238, 232, 218), em_silhouette, sub="VICTOR HUGO", small="Tome I · Fantine")

classic("pride-precipice", ["Pride and", "Prejudice"], "Jane Austen",
        (242, 228, 208), (226, 205, 178), (74, 46, 44), em_flowers, small="A Novel")

classic("1984", ["1984"], "George Orwell",
        (120, 30, 28), (70, 16, 16), (245, 238, 224), em_eye, small="Nineteen Eighty-Four")

classic("don-quixote", ["Don", "Quixote"], "Miguel de Cervantes",
        (222, 202, 166), (200, 178, 140), (72, 58, 40), em_windmill, small="El Ingenioso Hidalgo")

classic("little-prince", ["The Little", "Prince"], "Antoine de Saint-Exupéry",
        (26, 42, 84), (12, 20, 46), (242, 233, 214), em_littleprince, sub="SAINT-EXUPÉRY", small="Le Petit Prince")

classic("hundred-years", ["One Hundred", "Years of", "Solitude"], "Gabriel García Márquez",
        (44, 70, 52), (20, 36, 28), (238, 230, 208), em_house, small="Cien años de soledad")

classic("lost-time", ["In Search", "of Lost Time"], "Marcel Proust",
        (232, 218, 194), (208, 190, 162), (72, 60, 46), em_arch, small="À la recherche")

classic("stranger", ["The", "Stranger"], "Albert Camus",
        (84, 88, 92), (46, 50, 54), (240, 236, 226), em_lone, small="L'Étranger")

classic("norwegian-wood", ["Norwegian", "Wood"], "Haruki Murakami",
        (30, 48, 70), (14, 24, 38), (236, 230, 214), em_forest, small="Noruwei no mori")


# ---------------- 3 本特殊书：截图 + 星球纹样 ----------------
def special(slug, shot, title_lines, kicker, accent, planet_glyph):
    im = Image.new("RGB", (W, H), (10, 11, 14))
    src = Image.open(shot).convert("RGB")
    # 截图等比缩放进上方版心，不裁切，四周留深色边
    box = (44, 44, W - 44, 520)
    tw, th = box[2] - box[0], box[3] - box[1]
    s = min(tw / src.width, th / src.height)
    rs = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
    px = box[0] + (tw - rs.width) // 2
    py = box[1] + (th - rs.height) // 2
    im.paste(rs, (px, py))
    d = ImageDraw.Draw(im)

    # 金色细框 + 星球纹样（封面暗含星球，不抢镜）
    d.rectangle([26, 26, W - 26, H - 26], outline=(accent[0], accent[1], accent[2]), width=2)
    d.rectangle([36, 36, W - 36, H - 36], outline=(*GOLD,), width=1)
    d.rectangle([*box], outline=(90, 80, 60), width=1)

    # 下半区：星球纹样水印
    cx, cy, r = W / 2, H * 0.79, 96
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    if planet_glyph == "gear":
        for a in range(24):
            ang = a * math.pi / 12
            wd.line([cx + math.cos(ang) * (r - 8), cy + math.sin(ang) * (r - 8),
                     cx + math.cos(ang) * (r + 12), cy + math.sin(ang) * (r + 12)], fill=(*GOLD, 130), width=3)
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 165), width=2)
        wd.ellipse([cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42], outline=(*GOLD, 165), width=2)
    elif planet_glyph == "burst":
        for a in range(18):
            ang = a * math.pi / 9
            wd.line([cx + math.cos(ang) * r, cy + math.sin(ang) * r,
                     cx + math.cos(ang) * (r + 40), cy + math.sin(ang) * (r + 40)],
                    fill=(accent[0], accent[1], accent[2], 115), width=3)
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 165), width=2)
    else:  # ring
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 165), width=2)
        wd.arc([cx - r * 1.9, cy - r * .42, cx + r * 1.9, cy + r * .42], 0, 360, fill=(*GOLD, 165), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), wm).convert("RGB")
    d = ImageDraw.Draw(im)

    center(d, (W / 2, 556), kicker, font(F_SANS, 14), (accent[0], accent[1], accent[2]), spacing=5)
    f_title = font(F_SERIF_B, 44)
    y = 592
    for line in title_lines:
        center(d, (W / 2, y), line, f_title, (246, 240, 228), spacing=3)
        y += 52
    center(d, (W / 2, H - 52), "CAMI · 数字宇宙", font(F_SANS, 13), (200, 190, 170), spacing=3)

    im.save(os.path.join(BOOKS, f"{slug}.jpg"), quality=92)
    print("special", slug)


special("special-ai", os.path.join(GH, "agent-reach", "img_1.png"),
        ["AI &", "AGENTS"], "VOLUME I · THE MACHINE PLANET", (217, 120, 66), "gear")
special("special-creative", os.path.join(GH, "pindou-gongzi", "img_1.png"),
        ["CREATIVE", "WORKS"], "VOLUME II · THE CREATIVE PLANET", (240, 168, 96), "burst")
special("special-knowledge", os.path.join(GH, "wordbridge", "img_1.png"),
        ["KNOWLEDGE", "& PROMPTS"], "VOLUME III · THE KNOWLEDGE PLANET", (160, 196, 230), "ring")


# ---------------- 星图 ----------------
def starmap():
    S = 1800
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    R = S / 2 - 8

    # 底色圆：深蓝，中心稍亮
    for i in range(int(R), 0, -1):
        t = i / R
        col = (int(18 + 14 * (1 - t) ** 2), int(30 + 20 * (1 - t) ** 2), int(58 + 34 * (1 - t) ** 2), 255)
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=col)

    # 内圈暖光
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(320, 0, -4):
        a = int(16 * (1 - i / 320) ** 1.6)
        gd.ellipse([cx - i, cy - i * 0.9, cx + i, cy + i * 0.9], fill=(255, 214, 150, a))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)

    # 金色同心环
    for rr in (R * 0.97, R * 0.86, R * 0.66, R * 0.44, R * 0.24):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(212, 176, 106, 150), width=2 if rr > R * .6 else 1)

    # 12 条放射刻度
    for a in range(72):
        ang = a * math.pi / 36
        r1 = R * 0.955
        r2 = R * (0.995 if a % 6 else 1.0)
        d.line([cx + math.cos(ang) * r1, cy + math.sin(ang) * r1,
                cx + math.cos(ang) * r2, cy + math.sin(ang) * r2], fill=(214, 180, 120, 170), width=2 if a % 6 == 0 else 1)

    # 星座：随机点 + 连线
    rnd = random.Random(2026)
    for _ in range(46):
        ang = rnd.random() * math.tau
        rad = R * (0.26 + rnd.random() * 0.63)
        px, py = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad
        pts = []
        n = rnd.randint(3, 5)
        for i in range(n):
            ax = px + rnd.uniform(-70, 70)
            ay = py + rnd.uniform(-70, 70)
            pts.append((ax, ay))
        for i in range(n - 1):
            d.line([pts[i], pts[i + 1]], fill=(196, 160, 100, 120), width=1)
        for (ax, ay) in pts:
            r = rnd.choice([2, 3, 3, 4, 5])
            d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(240, 222, 178, 230))
            if r >= 4:
                d.ellipse([ax - r * 3, ay - r * 3, ax + r * 3, ay + r * 3], outline=(240, 222, 178, 60), width=1)

    # 行星：带阴影的球
    for (ang, rad, pr) in ((0.4, 0.72, 34), (2.1, 0.52, 22), (3.6, 0.8, 48), (5.1, 0.36, 16), (4.2, 0.9, 28)):
        px = cx + math.cos(ang) * R * rad
        py = cy + math.sin(ang) * R * rad
        for i in range(pr, 0, -1):
            t = i / pr
            c = int(200 - 60 * t)
            d.ellipse([px - i, py - i, px + i, py + i], fill=(c, int(c * .92), int(c * .78), 245))
        d.ellipse([px - pr, py - pr, px + pr, py + pr], outline=(120, 96, 66, 180), width=1)
        # 阴影
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse([px - pr, py - pr - 1, px + pr, py + pr], fill=(6, 10, 20, 190))
        mask = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([px - pr * 1.02 + pr * .18, py - pr * 1.02, px + pr * 1.02 + pr * .55, py + pr * 1.02], fill=255)
        sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", (S, S), 0), mask.point(lambda v: 255 - v)))
        im = Image.alpha_composite(im, sh)
        d = ImageDraw.Draw(im)

    # 外圈金边（暖光）
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(236, 200, 132, 220), width=6)
    d.ellipse([cx - R + 9, cy - R + 9, cx + R - 9, cy + R - 9], outline=(180, 140, 80, 170), width=2)

    edge = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    for i in range(70):
        ed.ellipse([cx - R - i, cy - R - i, cx + R + i, cy + R + i], outline=(255, 208, 140, max(0, 26 - i // 3)), width=2)
    im = Image.alpha_composite(im, edge.filter(ImageFilter.GaussianBlur(6)))

    im.save(os.path.join(PLANETS, "starmap.png"))
    print("starmap ok")


# 只在星图缺失时重画，避免每次改书封都把星图重新随机
if not os.path.exists(os.path.join(PLANETS, "starmap.png")):
    starmap()
else:
    print("starmap 已存在，跳过")
