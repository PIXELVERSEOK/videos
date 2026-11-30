# -*- coding: utf-8 -*-
"""Sistema gráfico del montaje EVO LABS (amarillo / azul eléctrico / negro)."""
import sys
sys.path.insert(0, "/home/user/videos/_work")
from gfx import glow_text, text_width, font as _font
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

W, H = 1920, 1080
Y = (255, 204, 0); B = (0, 158, 255); K = (5, 7, 11)
Wm = (236, 240, 246); MUT = (146, 160, 180); DIM = (98, 110, 128)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(sz, kind="bold"):
    return ImageFont_truetype(FR if kind == "reg" else FB, sz)
from PIL import ImageFont
def ImageFont_truetype(p, sz):
    return ImageFont.truetype(p, sz)

def tracked(img, xy, text, fnt, fill, tracking=0, anchor="la"):
    d = ImageDraw.Draw(img)
    widths = [d.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    x = xy[0] - (total / 2 if anchor[0] == "m" else total if anchor[0] == "r" else 0)
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=fnt, fill=fill)
        x += w + tracking
    return img

def tracked_simple(d, xy, text, fnt, fill, track=0):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill)
        x += d.textlength(c, font=fnt) + track

def backdrop(seed=0, glow_x=0.78, glow_y=0.10):
    img = Image.new("RGB", (W, H), K)
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(seed)
    for i in range(9):
        x = int(rng.integers(-int(W * 0.5), W)); w = int(rng.integers(120, 520)); v = int(rng.integers(8, 20))
        d.polygon([(x, 0), (x + w, 0), (x + w - int(H * 0.62), H), (x - int(H * 0.62), H)], fill=(v, v + 2, v + 6, 255))
    for gx in range(0, W + 1, 96): d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 8))
    for gy in range(0, H + 1, 96): d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 6))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([W*glow_x-900, H*glow_y-700, W*glow_x+900, H*glow_y+700], fill=(14, 62, 110, 150))
    img = Image.alpha_composite(img.convert("RGBA"), gl.filter(ImageFilter.GaussianBlur(230)))
    gl2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl2).ellipse([-700, H*0.72, 900, H*1.6], fill=(90, 70, 0, 42))
    img = Image.alpha_composite(img, gl2.filter(ImageFilter.GaussianBlur(300)))
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-W*.22, -H*.30, W*1.22, H*1.30], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(240))
    return Image.composite(img.convert("RGB"), Image.new("RGB", (W, H), (2, 3, 5)), v)

def logo(w):
    lg = Image.open("/home/user/videos/_work/gfx/logo_full.png").convert("RGBA")
    return lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)

def chip(d, xy, text, fnt, fg=K, bg=Y, pad=(16, 9), anchor="la", track=0):
    tw = text_width(text, fnt) + track * max(0, len(text) - 1)
    th = fnt.size
    x, y = xy
    if anchor[0] == "m": x -= (tw + 2*pad[0]) / 2
    elif anchor[0] == "r": x -= (tw + 2*pad[0])
    d.rectangle([x, y, x + tw + 2*pad[0], y + th + 2*pad[1]], fill=bg)
    tracked_simple(d, (x + pad[0], y + pad[1]), text, fnt, fg, track)

def corners(img, box, col=Y, w=3, corner=46, alpha=200):
    d = ImageDraw.Draw(img, "RGBA"); x0, y0, x1, y1 = box; c = (*col, alpha)
    for cx, cy, dx, dy in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(cx, cy), (cx + dx*corner, cy)], fill=c, width=w)
        d.line([(cx, cy), (cx, cy + dy*corner)], fill=c, width=w)
    return img

def _plate_base():
    try: return Image.open("/home/user/videos/_work/gfx2/plate.png").convert("RGB")
    except Exception: return backdrop(5, 0.2, 0.15)

# ---------------------------------------------------------------- lower third (por jugada)
def lower_third(i, total, tag, label, lo, hi):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov, "RGBA")
    x, y = 92, H - 190
    f_tag = F(23); f_lab = F(52); f_met = F(19)
    w1 = text_width(tag, f_tag) + 4 * max(0, len(tag)-1) + 34
    w2 = text_width(label, f_lab) + 40
    w3 = text_width(f"JUGADA {i:02d}/{total:02d}   ·   FPS REALES {lo}–{hi}", f_met) + 40
    wbox = int(min(max(w1, w2, w3, 330), 720))
    d.rectangle([x, y, x + wbox, y + 132], fill=(4, 6, 10, 238))
    d.rectangle([x, y, x + 5, y + 132], fill=(*Y, 255))
    d.line([(x, y), (x + wbox, y)], fill=(255, 255, 255, 44), width=1)
    tracked_simple(d, (x + 24, y + 15), tag, f_tag, Y, 4)
    d.text((x + 22, y + 48), label, font=f_lab, fill=(255, 255, 255))
    d.text((x + 24, y + 104), f"JUGADA {i:02d}/{total:02d}", font=f_met, fill=MUT)
    tw = text_width(f"FPS REALES {lo}–{hi}", f_met)
    d.text((x + wbox - 24 - tw, y + 104), f"FPS REALES {lo}–{hi}", font=f_met, fill=(226, 232, 240))
    d.rectangle([x + 5, y + 130, x + wbox, y + 132], fill=(*B, 200))
    return ov.crop((x - 6, y - 6, x + wbox + 6, y + 138)), (x - 6, y - 6)

# ---------------------------------------------------------------- capítulo
def chapter_card(i, total, file, tag, label, lo, hi, res, reason=""):
    img = _plate_base().convert("RGBA")
    od = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov, "RGBA").rectangle([0,0,W,H], fill=(3,4,8,120))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(0, 0), (470, 0), (410, H), (0, H)], fill=(6, 8, 13, 225))
    d.line([(470, 0), (410, H)], fill=(*Y, 255), width=4)
    img = glow_text(img, (205, H//2 - 40), f"{i:02d}", F(230), (255,255,255), anchor="mm", glow=Y, radius=22, strength=0.7)
    img = tracked(img, (205, H//2 + 108), f"/ {total:02d}", F(34), Y, tracking=4, anchor="ma")
    x = 560
    img = tracked(img, (x, 300), f"JUGADA {i:02d}", F(24), MUT, tracking=7)
    chip(ImageDraw.Draw(img, "RGBA"), (x, 336), tag, F(26), K, Y, (16, 10), "la", 4)
    fk = F(86); maxw = W - 120 - x; lines = []; cur = ""
    for wd in label.split():
        t = (cur + " " + wd).strip()
        if text_width(t, fk) <= maxw: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur)
    yy = 410
    for ln in lines[:2]:
        img = glow_text(img, (x, yy), ln, fk, (255,255,255), glow=B, radius=16, strength=0.5); yy += 96
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(x, yy+16), (W-120, yy+16)], fill=(255,255,255,40), width=2)
    d.line([(x, yy+16), (x+170, yy+16)], fill=(*Y, 255), width=3)
    img = tracked(img, (x, yy+44), f"FPS REALES EN PANTALLA {lo}–{hi}   ·   FUENTE {res}   ·   SALIDA 1080p60",
                  F(24), MUT, tracking=2)
    if reason:
        fr = F(21, "reg"); maxw2 = W - 120 - x; l2 = []; c2 = ""
        for wd in reason.split():
            t = (c2 + " " + wd).strip()
            if text_width(t, fr) <= maxw2: c2 = t
            else: l2.append(c2); c2 = wd
        l2.append(c2); yy2 = yy + 118
        for ln in l2[:2]:
            ImageDraw.Draw(img).text((x, yy2), ln, font=fr, fill=(128,141,160)); yy2 += 28
    d = ImageDraw.Draw(img, "RGBA")
    bx0, by0, bx1 = x, H - 168, W - 120
    d.rectangle([bx0, by0, bx1, by0+4], fill=(255,255,255,34))
    d.rectangle([bx0, by0, bx0 + (bx1-bx0)*i/total, by0+4], fill=(*Y, 255))
    for k in range(1, total):
        px = bx0 + (bx1-bx0)*k/total
        d.line([(px, by0-6), (px, by0+10)], fill=(255,255,255,60), width=1)
    img = tracked(img, (bx0, by0+22), f"RECOPILACIÓN · {i:02d} DE {total:02d}", F(20), DIM, tracking=5)
    img = tracked(img, (bx1, by0+22), "EVO LABS PC", F(20), (150,164,184), tracking=7, anchor="ra")
    return corners(img.convert("RGB"), (44, 44, W-44, H-44), Y, 3, 44).convert("RGB")

# ---------------------------------------------------------------- estinger de intro (sobre acción viva)
def intro_overlay():
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([W*0.13, H*0.13, W*0.82, H*0.80], fill=190)
    v = v.filter(ImageFilter.GaussianBlur(170))
    dark = Image.new("RGBA", (W, H), (3, 4, 8, 255)); dark.putalpha(v)
    ov = Image.alpha_composite(ov, dark)
    L = logo(300); ov.alpha_composite(L, (W//2 - L.width//2, 168))
    ov = tracked(ov, (W//2, 452), "EVO LABS", F(96), (255,255,255), tracking=10, anchor="ma")
    d = ImageDraw.Draw(ov, "RGBA"); d.rectangle([W//2-190, 566, W//2+190, 571], fill=(*Y, 255))
    ov = tracked(ov, (W//2, 592), "RECOPILACIÓN DE JUGADAS", F(36), Y, tracking=10, anchor="ma")
    ov = tracked(ov, (W//2, 648), "CS2  ·  13 JUGADAS  ·  FPS CONTADOS EN PANTALLA", F(21, "reg"), (208,216,228), tracking=4, anchor="ma")
    return ov

# ---------------------------------------------------------------- slate + cierre
def mid_slate():
    img = _plate_base().convert("RGBA")
    L = logo(210); img.alpha_composite(L, (W//2 - L.width//2, 250))
    img = tracked(img, (W//2, 470), "RACHA FINAL", F(110), (255,255,255), tracking=8, anchor="ma")
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([W//2-250, 606, W//2+250, 611], fill=(*Y, 255))
    img = tracked(img, (W//2, 638), "MULTI-KILL  ·  4 ELIMINACIONES", F(34), Y, tracking=8, anchor="ma")
    img = tracked(img, (W//2, 700), "148 FPS MÁXIMOS LEÍDOS EN PANTALLA", F(22, "reg"), MUT, tracking=4, anchor="ma")
    return corners(img.convert("RGB"), (60, 60, W-60, H-60), B, 3, 60).convert("RGBA")

def outro():
    img = _plate_base().convert("RGBA")
    L = logo(340); img.alpha_composite(L, (W//2 - L.width//2, 150))
    img = tracked(img, (W//2, 520), "SUSCRÍBETE PARA MÁS HIGHLIGHTS", F(70), (255,255,255), tracking=3, anchor="ma")
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([W//2-220, 626, W//2+220, 631], fill=(*Y, 255))
    img = tracked(img, (W//2, 664), "EVO LABS PC", F(46), Y, tracking=14, anchor="ma")
    img = tracked(img, (W//2, 748), "NO LO CREAS. COMPRUÉBALO.", F(27, "reg"), MUT, tracking=6, anchor="ma")
    img = tracked(img, (W//2, 846), "CS2  ·  1080p  ·  H.264  ·  60 fps  ·  FPS CONTADOS EN PANTALLA", F(22, "reg"), DIM, tracking=3, anchor="ma")
    return corners(img.convert("RGB"), (54, 54, W-54, H-54), B, 3, 54).convert("RGB")

# ---------------------------------------------------------------- chip de FPS
def fps_chip(lo, hi):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov, "RGBA")
    x, y = W - 520, H - 150
    d.rectangle([x, y, x+400, y+86], fill=(4, 6, 10, 170))
    d.rectangle([x, y, x+400, y+3], fill=(*Y, 255))
    d.text((x+18, y+14), "FPS REALES", font=F(19), fill=MUT)
    d.text((x+18, y+38), f"{lo}–{hi}", font=F(40), fill=(255,255,255))
    d.text((x+200, y+48), "lectura OCR", font=F(17, "reg"), fill=DIM)
    return ov.crop((x-6, y-6, x+406, y+92)), (x-6, y-6)
