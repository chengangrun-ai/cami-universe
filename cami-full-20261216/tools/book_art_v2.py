# -*- coding: utf-8 -*-
"""第二版书封：9 本经典用生图插画 + 金饰边/衬线书名作者；3 本特殊书做皮书小窗。
输出到 assets/books_v2/（不动第一版 assets/books/）。
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "books_src")
OUT = os.path.join(ROOT, "assets", "books_v2")
GH = os.path.join(ROOT, "tools", "_gh")
os.makedirs(OUT, exist_ok=True)

W, H = 600, 900
GOLD = (198, 160, 88)
GOLD_L = (233, 208, 150)

F_SERIF = "C:\\Windows\\Fonts\\georgia.ttf"
F_SERIF_B = "C:\\Windows\\Fonts\\georgiab.ttf"
F_SERIF_I = "C:\\Windows\\Fonts\\georgiai.ttf"
F_SANS = "C:\\Windows\\Fonts\\segoeui.ttf"
F_SANS_B = "C:\\Windows\\Fonts\\seguisb.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def center_sp(d, xy, text, f, fill, spacing=0):
    if spacing:
        widths = [d.textlength(c, font=f) for c in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = xy[0] - total / 2
        for c, w in zip(text, widths):
            d.text((x, xy[1]), c, font=f, fill=fill)
            x += w + spacing
    else:
        d.text(xy, text, font=f, fill=fill, anchor="ma")


def grain(im, amount=6, seed=3):
    px = im.load()
    w, h = im.size
    rnd = random.Random(seed)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            n = rnd.randint(-amount, amount)
            r, g, b = px[x, y][:3]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im


def sample_bottom(im):
    """取底部纯色区的中位色，用来决定书名该用深字还是浅字"""
    px = im.convert("RGB").load()
    pts = [(x, y) for x in range(W // 4, W * 3 // 4, 20) for y in range(700, 860, 20)]
    cols = [px[p] for p in pts]
    r = sorted(c[0] for c in cols)[len(cols) // 2]
    g = sorted(c[1] for c in cols)[len(cols) // 2]
    b = sorted(c[2] for c in cols)[len(cols) // 2]
    return (r, g, b)


def gold_frame(d, inset=20):
    d.rectangle([inset, inset, W - inset, H - inset], outline=GOLD, width=2)
    d.rectangle([inset + 7, inset + 7, W - inset - 7, H - inset - 7], outline=(*GOLD,), width=1)
    # 四角回纹
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = inset + (26 if sx > 0 else -26) + (0 if sx > 0 else W - 2 * inset)
        cy = inset + (26 if sy > 0 else -26) + (0 if sy > 0 else H - 2 * inset)
        cx = inset + 26 if sx > 0 else W - inset - 26
        cy = inset + 26 if sy > 0 else H - inset - 26
        d.line([cx - 10, cy, cx + 10, cy], fill=GOLD, width=1)
        d.line([cx, cy - 10, cx, cy + 10], fill=GOLD, width=1)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=GOLD_L)


def classic(slug, title_lines, author, kicker):
    src = Image.open(os.path.join(SRC, slug + ".png")).convert("RGB")
    # 去掉生图自带的书脊阴影边（往里裁 3%），再统一成 600×900
    cut = int(src.width * 0.030)
    src = src.crop((cut, int(src.height * 0.012), src.width - cut, src.height - int(src.height * 0.012)))
    im = src.resize((W, H), Image.LANCZOS)
    im = grain(im, 5)

    bottom = sample_bottom(im)
    lum = 0.299 * bottom[0] + 0.587 * bottom[1] + 0.114 * bottom[2]
    ink = (38, 28, 18) if lum > 150 else (240, 232, 214)
    ink_soft = tuple(int(c * .82) for c in ink) if lum > 150 else (206, 178, 120)

    d = ImageDraw.Draw(im, "RGBA")
    # 轻微暗角，让画面往中间聚
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for i in range(70):
        vd.ellipse([-i * 4, -i * 4, W + i * 4, H + i * 4], outline=int(8 + i * 1.2))
    dark = Image.new("RGB", (W, H), (20, 14, 9))
    im = Image.composite(im, dark, vig.filter(ImageFilter.GaussianBlur(40)).point(lambda v: 255 - v))
    d = ImageDraw.Draw(im, "RGBA")

    gold_frame(d)

    # 顶部小字
    center_sp(d, (W / 2, 44), kicker, font(F_SANS_B, 13), (*GOLD_L, 235), 3.4)

    # 标题区（底部纯色区，保证不压画）
    y = 664
    f_title = font(F_SERIF_B, 46 if len(title_lines) <= 2 else 40)
    for i, line in enumerate(title_lines):
        center_sp(d, (W / 2, y + i * (58 if len(title_lines) <= 2 else 48)), line, f_title, (*ink, 255), 1.2)
    y_after = y + (len(title_lines) - 1) * (58 if len(title_lines) <= 2 else 48)

    # 金线 + 菱形
    ly = y_after + 52
    d.line([W / 2 - 74, ly, W / 2 - 16, ly], fill=(*GOLD, 210), width=1)
    d.line([W / 2 + 16, ly, W / 2 + 74, ly], fill=(*GOLD, 210), width=1)
    d.polygon([(W / 2, ly - 5), (W / 2 + 5, ly), (W / 2, ly + 5), (W / 2 - 5, ly)], fill=(*GOLD_L, 235))

    center_sp(d, (W / 2, ly + 26), author, font(F_SERIF_I, 21), (*ink_soft, 255), 1.0)
    center_sp(d, (W / 2, 862), "CAMI · 数字宇宙", font(F_SANS, 10), (*GOLD_L, 150), 2.6)

    im.save(os.path.join(OUT, slug + ".jpg"), quality=92)
    print("cover", slug)


def leather(w, h, base=(36, 26, 19), seed=11):
    im = Image.new("RGB", (w, h), base)
    px = im.load()
    rnd = random.Random(seed)
    for y in range(h):
        for x in range(0, w, 1):
            n = rnd.randint(-7, 7)
            px[x, y] = tuple(max(0, min(255, base[i] + n)) for i in range(3))
    # 中心柔光
    lg = Image.new("L", (w, h), 0)
    ld = ImageDraw.Draw(lg)
    ld.ellipse([w * .1, h * -.15, w * .9, h * .55], fill=70)
    lg = lg.filter(ImageFilter.GaussianBlur(90))
    warm = Image.new("RGB", (w, h), (92, 68, 40))
    im = Image.composite(warm, im, lg)
    return im


def special(slug, shot, title_lines, kicker, accent, glyph):
    im = leather(W, H)
    d = ImageDraw.Draw(im, "RGBA")

    src = Image.open(shot).convert("RGB")
    # 小窗：上半部约 45%，等比放进去，不裁切
    box = (62, 84, W - 62, 84 + 372)
    tw, th = box[2] - box[0], box[3] - box[1]
    s = min(tw / src.width, th / src.height)
    rs = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
    px = box[0] + (tw - rs.width) // 2
    py = box[1] + (th - rs.height) // 2
    im.paste(rs, (px, py))
    # 小窗内阴影 + 金框
    d.rectangle([box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3], outline=(*GOLD, 200), width=2)
    d.rectangle([box[0] - 9, box[1] - 9, box[2] + 9, box[3] + 9], outline=(*GOLD, 90), width=1)

    gold_frame(d, 20)

    # 星球纹样水印（下 1/3）
    cx, cy, r = W / 2, 700, 92
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    if glyph == "gear":
        for a in range(24):
            ang = a * math.pi / 12
            wd.line([cx + math.cos(ang) * (r - 6), cy + math.sin(ang) * (r - 6),
                     cx + math.cos(ang) * (r + 12), cy + math.sin(ang) * (r + 12)],
                    fill=(*GOLD, 120), width=3)
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 150), width=2)
        wd.ellipse([cx - r * .4, cy - r * .4, cx + r * .4, cy + r * .4], outline=(*GOLD, 150), width=2)
    elif glyph == "burst":
        for a in range(18):
            ang = a * math.pi / 9
            wd.line([cx + math.cos(ang) * r, cy + math.sin(ang) * r,
                     cx + math.cos(ang) * (r + 42), cy + math.sin(ang) * (r + 42)],
                    fill=(*GOLD, 110), width=3)
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 150), width=2)
    else:
        wd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*GOLD, 150), width=2)
        wd.arc([cx - r * 1.9, cy - r * .42, cx + r * 1.9, cy + r * .42], 0, 360, fill=(*GOLD, 150), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), wm).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")

    center_sp(d, (W / 2, 512), kicker, font(F_SANS_B, 13), (*accent, 230), 3.2)

    f_title = font(F_SERIF_B, 42)
    y = 560
    for i, line in enumerate(title_lines):
        center_sp(d, (W / 2, y + i * 52), line, f_title, (247, 240, 226), 1.4)
    yy = y + (len(title_lines) - 1) * 52

    d.line([W / 2 - 60, yy + 42, W / 2 - 14, yy + 42], fill=(*GOLD, 210), width=1)
    d.line([W / 2 + 14, yy + 42, W / 2 + 60, yy + 42], fill=(*GOLD, 210), width=1)
    d.polygon([(W / 2, yy + 37), (W / 2 + 5, yy + 42), (W / 2, yy + 47), (W / 2 - 5, yy + 42)], fill=(*GOLD_L, 235))

    center_sp(d, (W / 2, 848), "CAMI · 数字宇宙", font(F_SANS, 10), (*GOLD_L, 165), 2.6)
    im.save(os.path.join(OUT, slug + ".jpg"), quality=92)
    print("special", slug)


classic("les-miserables", ["Les", "Misérables"], "Victor Hugo", "ILLUSTRATED EDITION")
classic("pride-precipice", ["Pride and", "Prejudice"], "Jane Austen", "ILLUSTRATED EDITION")
classic("1984", ["1984"], "George Orwell", "A NOVEL")
classic("don-quixote", ["Don", "Quixote"], "Miguel de Cervantes", "ILLUSTRATED EDITION")
classic("little-prince", ["The Little", "Prince"], "Antoine de Saint-Exupéry", "LE PETIT PRINCE")
classic("hundred-years", ["One Hundred", "Years of", "Solitude"], "Gabriel García Márquez", "A NOVEL")
classic("lost-time", ["In Search", "of Lost Time"], "Marcel Proust", "A NOVEL")
classic("stranger", ["The", "Stranger"], "Albert Camus", "A NOVEL")
classic("norwegian-wood", ["Norwegian", "Wood"], "Haruki Murakami", "A NOVEL")

special("special-ai", os.path.join(GH, "agent-reach", "img_1.png"),
        ["AI &", "AGENTS"], "VOLUME I · THE MACHINE PLANET", (217, 133, 74), "gear")
special("special-creative", os.path.join(GH, "pindou-gongzi", "img_1.png"),
        ["CREATIVE", "WORKS"], "VOLUME II · THE CREATIVE PLANET", (240, 168, 96), "burst")
special("special-knowledge", os.path.join(GH, "wordbridge", "img_1.png"),
        ["KNOWLEDGE", "& PROMPTS"], "VOLUME III · THE KNOWLEDGE PLANET", (196, 178, 128), "ring")
print("done")
