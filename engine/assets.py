"""Cartoon sprite library for the Chhotu vs Monsters series (pure Pillow, no external art)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 3  # supersampling factor for sprites
LZ = Image.LANCZOS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'fonts', 'Montserrat-VF.ttf')
_fc = {}


def F(sz):
    sz = max(6, int(sz))
    if sz not in _fc:
        f = ImageFont.truetype(FONT, sz)
        try:
            f.set_variation_by_name('ExtraBold')
        except Exception:
            pass
        _fc[sz] = f
    return _fc[sz]


OL = '#24103a'


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Cv:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)

    def P(s, pts):
        return [(x * S, y * S) for x, y in pts]

    def ell(s, x0, y0, x1, y1, fill=None, ol=OL, w=3):
        s.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=ol if w else None, width=int(w * S))

    def circ(s, cx, cy, r, fill=None, ol=OL, w=3):
        s.ell(cx - r, cy - r, cx + r, cy + r, fill, ol, w)

    def rr(s, x0, y0, x1, y1, r, fill=None, ol=OL, w=3):
        s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill,
                              outline=ol if w else None, width=int(w * S))

    def poly(s, pts, fill=None, ol=OL, w=3):
        s.d.polygon(s.P(pts), fill=fill)
        if w and ol:
            s.d.line(s.P(pts + [pts[0]]), fill=ol, width=int(w * S), joint='curve')

    def line(s, pts, fill, w):
        s.d.line(s.P(pts), fill=fill, width=int(w * S), joint='curve')
        for x, y in (pts[0], pts[-1]):
            s.d.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=fill)

    def limb(s, pts, fill, w):
        s.line(pts, OL, w + 6)
        s.line(pts, fill, w)

    def arc(s, x0, y0, x1, y1, a0, a1, fill, w):
        s.d.arc([x0 * S, y0 * S, x1 * S, y1 * S], a0, a1, fill=fill, width=int(w * S))

    def chord(s, x0, y0, x1, y1, a0, a1, fill, ol=OL, w=3):
        s.d.chord([x0 * S, y0 * S, x1 * S, y1 * S], a0, a1, fill=fill, outline=ol if w else None, width=int(w * S))

    def text(s, xy, t, sz, fill, anchor='mm', stroke=0, sf=OL):
        s.d.text((xy[0] * S, xy[1] * S), t, font=F(sz * S), fill=fill, anchor=anchor,
                 stroke_width=int(stroke * S), stroke_fill=sf)

    def done(s):
        return s.im.resize((s.w, s.h), LZ)


def radial(w, h, color, power=2.0, maxa=255):
    y, x = np.mgrid[0:h, 0:w]
    nx = (x - w / 2) / (w / 2)
    ny = (y - h / 2) / (h / 2)
    r = np.sqrt(nx * nx + ny * ny)
    a = np.clip(1 - r, 0, 1) ** power * maxa
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')


def grad_fill(mask, top, bot):
    w, h = mask.size
    g = np.zeros((h, w, 4), np.uint8)
    t = np.linspace(0, 1, h)[:, None]
    for i in range(3):
        g[..., i] = (top[i] * (1 - t) + bot[i] * t).astype(np.uint8)
    g[..., 3] = np.array(mask)
    return Image.fromarray(g, 'RGBA')


def fancy_text(t, sz, top='#fff3a0', bot='#ffb000', stroke=6, sc=OL, glow=None, spacing=0):
    f = F(sz)
    bb = f.getbbox(t, stroke_width=stroke)
    tw = int(f.getlength(t)) + stroke * 2 + spacing * len(t) + 20
    th = bb[3] - bb[1] + stroke * 2 + 20
    pad = 30 if glow else 6
    W_, H_ = tw + pad * 2, th + pad * 2
    base = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    m = Image.new('L', (W_, H_), 0)
    dm = ImageDraw.Draw(m)
    x = pad + stroke + 10
    y = pad + stroke + 10 - bb[1]

    def draw_all(drawer, **kw):
        if spacing == 0:
            drawer.text((x, y), t, font=f, **kw)
        else:
            xx = x
            for ch in t:
                drawer.text((xx, y), ch, font=f, **kw)
                xx += f.getlength(ch) + spacing

    draw_all(d, fill=sc, stroke_width=stroke, stroke_fill=sc)
    draw_all(dm, fill=255)
    if glow:
        gl = base.getchannel('A').filter(ImageFilter.GaussianBlur(14))
        gi = Image.new('RGBA', (W_, H_), hexc(glow) + (0,))
        gi.putalpha(gl.point(lambda v: min(255, int(v * 1.3))))
        gi.alpha_composite(base)
        base = gi
    base.alpha_composite(grad_fill(m, hexc(top), hexc(bot)))
    return base.crop(base.getbbox())


# ---------------- characters ----------------
SKIN = '#f5c49c'
HAIR = '#2b1a12'


def head(c, cx, cy, mood, hair=True, helmet=False, band=None):
    c.circ(cx - 80, cy + 5, 16, SKIN)
    c.circ(cx + 80, cy + 5, 16, SKIN)
    c.circ(cx, cy, 80, SKIN)
    if hair and not helmet:
        pts = [(cx - 84, cy - 5), (cx - 80, cy - 45), (cx - 95, cy - 60), (cx - 62, cy - 70), (cx - 70, cy - 98),
               (cx - 30, cy - 85), (cx - 20, cy - 112), (cx + 10, cy - 88), (cx + 35, cy - 110), (cx + 45, cy - 80),
               (cx + 82, cy - 92), (cx + 74, cy - 55), (cx + 92, cy - 40), (cx + 84, cy - 5), (cx + 60, cy - 40),
               (cx + 20, cy - 30), (cx - 20, cy - 42), (cx - 55, cy - 30)]
        c.poly(pts, HAIR)
    if band:
        c.poly([(cx - 82, cy - 42), (cx + 82, cy - 42), (cx + 84, cy - 20), (cx - 84, cy - 20)], band)
        c.poly([(cx + 78, cy - 38), (cx + 130, cy - 60), (cx + 122, cy - 36), (cx + 82, cy - 26)], band)
        c.poly([(cx + 78, cy - 30), (cx + 125, cy - 12), (cx + 112, cy - 2), (cx + 80, cy - 22)], band)
    if helmet:
        c.chord(cx - 90, cy - 100, cx + 90, cy + 60, 180, 360, '#c9d1dc')
        c.rr(cx - 92, cy - 28, cx + 92, cy - 12, 6, '#f2c14e')
        c.poly([(cx - 14, cy - 98), (cx, cy - 140), (cx + 14, cy - 98)], '#f2c14e')
        c.poly([(cx, cy - 80), (cx + 9, cy - 60), (cx + 30, cy - 60), (cx + 13, cy - 48), (cx + 19, cy - 28), (cx, cy - 40),
                (cx - 19, cy - 28), (cx - 13, cy - 48), (cx - 30, cy - 60), (cx - 9, cy - 60)], '#f2c14e', w=2)
    ex, ey = 32, cy + 8
    for sx in (-1, 1):
        x = cx + sx * ex
        c.ell(x - 17, ey - 21, x + 17, ey + 21, 'white', w=3)
        px = x + (3 if mood not in ('sleepy', 'scared') else 0)
        c.circ(px, ey + 4, 10, '#1a1026', w=0)
        c.circ(px + 4, ey - 1, 3.5, 'white', w=0)
        if mood == 'sleepy':
            c.chord(x - 18, ey - 22, x + 18, ey + 22, 180, 360, SKIN, w=0)
            c.d.chord([(x - 18) * S, (ey - 22) * S, (x + 18) * S, (ey + 22) * S], 180, 360, fill=None, outline=OL, width=3 * S)
            c.line([(x - 17, ey), (x + 17, ey)], OL, 3)
        if mood in ('brave', 'fierce'):
            c.line([(cx + sx * 12, ey - 26), (cx + sx * 50, ey - 36)], OL, 7)
        elif mood == 'happy':
            c.line([(cx + sx * 18, ey - 34), (cx + sx * 48, ey - 36)], OL, 6)
        elif mood == 'sleepy':
            c.line([(cx + sx * 18, ey - 30), (cx + sx * 48, ey - 26)], OL, 5)
        elif mood == 'scared':
            c.line([(cx + sx * 16, ey - 30), (cx + sx * 46, ey - 40)], OL, 5)
    c.ell(cx - 62, cy + 28, cx - 42, cy + 40, '#f59aa0', w=0)
    c.ell(cx + 42, cy + 28, cx + 62, cy + 40, '#f59aa0', w=0)
    my = cy + 48
    if mood == 'sleepy':
        c.ell(cx - 13, my - 10, cx + 13, my + 16, '#6b1d2a', w=3)
    elif mood == 'scared':
        c.ell(cx - 16, my - 6, cx + 16, my + 14, '#6b1d2a', w=3)
    elif mood == 'happy':
        c.chord(cx - 24, my - 14, cx + 24, my + 14, 0, 180, '#6b1d2a')
    elif mood == 'brave':
        c.arc(cx - 22, my - 16, cx + 22, my + 8, 20, 160, OL, 5)
    elif mood == 'fierce':
        c.chord(cx - 22, my - 10, cx + 22, my + 14, 0, 180, 'white')


def character(kind, shirt=None):
    """340x450 canvas, feet at bottom centre (x=170)."""
    c = Cv(340, 450)
    cx = 170
    if kind == 'sust':
        sh = shirt or '#4cc3d9'
        c.limb([(150, 345), (150, 420)], SKIN, 22)
        c.limb([(190, 345), (190, 420)], SKIN, 22)
        c.ell(128, 410, 166, 436, '#3b2a5c')
        c.ell(174, 410, 212, 436, '#3b2a5c')
        c.rr(128, 300, 212, 360, 10, '#c9b37e')
        c.limb([(130, 238), (116, 300), (118, 335)], SKIN, 20)
        c.limb([(210, 238), (224, 300), (222, 335)], SKIN, 20)
        c.rr(126, 222, 214, 318, 22, sh)
        head(c, cx, 150, 'scared')
        c.poly([(242, 95), (250, 115), (242, 122), (234, 115)], '#8fd8ff', w=2)
    elif kind == 'gym':
        sh = shirt or '#e63946'
        c.limb([(146, 345), (144, 420)], SKIN, 26)
        c.limb([(194, 345), (196, 420)], SKIN, 26)
        c.ell(118, 410, 162, 438, '#1f2a44')
        c.ell(178, 410, 222, 438, '#1f2a44')
        c.rr(116, 300, 224, 362, 12, '#1f3a8a')
        for sx in (-1, 1):
            c.limb([(cx + sx * 50, 238), (cx + sx * 112, 246), (cx + sx * 118, 178)], SKIN, 30)
            c.circ(cx + sx * 96, 222, 22, SKIN, w=0)
            c.circ(cx + sx * 118, 170, 20, SKIN)
        c.rr(108, 218, 232, 318, 26, sh)
        c.d.polygon(c.P([(140, 218), (200, 218), (185, 250), (155, 250)]), fill=SKIN)
        head(c, cx, 148, 'happy', band='#ffd23f')
    elif kind in ('ninja', 'laser'):
        su = '#25243a'
        c.limb([(146, 345), (140, 420)], su, 26)
        c.limb([(194, 345), (200, 420)], su, 26)
        c.ell(114, 410, 160, 438, '#111')
        c.ell(180, 410, 226, 438, '#111')
        c.rr(116, 300, 224, 362, 12, su)
        bx, by = 262, 150
        if kind == 'laser':
            c.limb([(122, 240), (92, 292), (130, 300)], su, 24)
            c.circ(134, 298, 16, SKIN)
            c.limb([(214, 240), (250, 205), (bx, by + 8)], su, 24)
            c.line([(bx, by + 30), (bx, by - 6)], '#444', 10)
            c.line([(bx - 20, by - 6), (bx + 20, by - 6)], '#f2c14e', 8)
        else:
            c.limb([(122, 240), (90, 288), (126, 296)], su, 24)
            c.circ(130, 294, 16, SKIN)
            c.limb([(218, 240), (252, 286), (214, 292)], su, 24)
            c.circ(210, 290, 16, SKIN)
        c.rr(110, 218, 230, 318, 24, su)
        c.poly([(150, 220), (170, 262), (190, 220)], '#3a3960', w=2)
        c.rr(112, 296, 228, 312, 4, '#f1f1f1', w=2)
        head(c, cx, 148, 'fierce', band='#e63946')
        if kind == 'laser':
            c.circ(bx, by + 10, 15, SKIN)
    elif kind == 'hero':
        c.poly([(116, 226), (224, 226), (286, 440), (54, 440)], '#c1121f')
        c.poly([(140, 236), (200, 236), (240, 430), (100, 430)], '#8d0b16', w=0)
        c.limb([(146, 345), (140, 418)], '#2b2d42', 28)
        c.limb([(194, 345), (200, 418)], '#2b2d42', 28)
        c.rr(112, 392, 166, 440, 10, '#c1121f')
        c.rr(174, 392, 228, 440, 10, '#c1121f')
        c.rr(112, 298, 228, 362, 12, '#2b2d42')
        c.rr(112, 296, 228, 314, 4, '#f2c14e', w=2)
        c.limb([(226, 240), (256, 290), (222, 312)], '#c9d1dc', 26)
        c.circ(218, 312, 17, SKIN)
        c.rr(104, 216, 236, 316, 28, '#c9d1dc')
        c.rr(122, 232, 218, 300, 18, '#a8b3c2', w=2)
        c.circ(170, 264, 22, '#7df9ff', ol='#e0ffff', w=4)
        c.circ(100, 236, 24, '#f2c14e')
        c.circ(240, 236, 24, '#f2c14e')
        c.limb([(112, 242), (86, 286)], '#c9d1dc', 26)
        c.circ(74, 290, 62, '#1d4ed8', ol='#f2c14e', w=8)
        c.circ(74, 290, 44, None, ol='#93c5fd', w=3)
        head(c, cx, 148, 'brave', helmet=True)
    return c.done()


HERO_SHIELD = (74, 290)
SWORD_TIP = (262, 144)


# ---------------- monsters ----------------
def monster(col, size=200, eyes=2, seed=0):
    c = Cv(220, 220)
    c.poly([(60, 62), (52, 22), (84, 50)], '#f8e6ff')
    c.poly([(160, 62), (168, 22), (136, 50)], '#f8e6ff')
    c.ell(28, 40, 192, 196, col)
    for i in range(5):
        c.circ(40 + i * 35, 188, 18, col, w=0)
    c.d.ellipse([30 * S, 44 * S, 190 * S, 190 * S], fill=col)
    c.d.arc([28 * S, 40 * S, 192 * S, 196 * S], 150, 390, fill=OL, width=3 * S)
    for i in range(5):
        x = 40 + i * 35
        c.d.arc([(x - 18) * S, 170 * S, (x + 18) * S, 206 * S], 0, 180, fill=OL, width=3 * S)
    c.ell(55, 140, 85, 155, tuple(min(255, v + 40) for v in hexc(col)), w=0)
    if eyes == 1:
        c.circ(110, 92, 30, 'white')
        c.circ(114, 96, 14, '#1a1026', w=0)
        c.circ(119, 90, 5, 'white', w=0)
    else:
        for x in (82, 138):
            c.circ(x, 94, 22, 'white')
            c.circ(x + 3, 98, 10, '#1a1026', w=0)
            c.circ(x + 6, 94, 4, 'white', w=0)
        c.line([(64, 64), (98, 74)], OL, 5)
        c.line([(156, 64), (122, 74)], OL, 5)
    c.chord(62, 118, 158, 170, 0, 180, '#3a0c2a')
    for i in range(4):
        x = 72 + i * 24
        c.poly([(x, 144), (x + 18, 144), (x + 9, 158)], 'white', w=1.5)
    im = c.done()
    return im.resize((size, size), LZ) if size != 220 else im


def _prop(c, kind):
    """Draw a prop on a 320x320 boss canvas (monster body occupies ~40..280)."""
    if kind == 'phone':
        c.rr(236, 150, 300, 262, 12, '#1f2230')
        c.rr(244, 160, 292, 242, 6, '#55d6ff', w=0)
        c.text((268, 200), '99+', 16, '#ff2e4d')
        c.circ(268, 252, 4, '#888', w=0)
    elif kind == 'pillow':
        c.rr(220, 205, 312, 268, 26, '#f2f2ff')
        c.text((266, 236), 'Zzz', 20, '#6b4fd8')
    elif kind == 'burger':
        c.chord(232, 190, 306, 250, 180, 360, '#e8a33d')
        c.rr(230, 218, 308, 230, 4, '#4caf50', w=2)
        c.rr(234, 228, 304, 240, 4, '#7a3b1e', w=2)
        c.rr(232, 238, 306, 252, 6, '#e8a33d')
    elif kind == 'calendar':
        c.rr(228, 170, 308, 256, 10, 'white')
        c.rr(228, 170, 308, 196, 10, '#ff4f6d')
        c.text((268, 228), 'KAL', 22, '#3a2050')
    elif kind == 'clock':
        c.circ(270, 214, 40, '#fff1a8')
        c.line([(270, 214), (270, 188)], OL, 5)
        c.line([(270, 214), (290, 224)], OL, 5)
        c.circ(270, 214, 5, OL, w=0)
    elif kind == 'crown':
        c.poly([(110, 52), (130, 8), (150, 40), (160, 2), (170, 40), (190, 8), (210, 52)], '#f2c14e')
        for x in (130, 160, 190):
            c.circ(x, 10 if x != 160 else 4, 6, '#ff4f6d', w=2)
    elif kind == 'bolt':
        c.poly([(270, 120), (240, 196), (266, 196), (246, 270), (304, 176), (276, 176), (298, 120)], '#ffd23f')
    elif kind == 'cloud':
        for (x, y, r) in [(250, 70, 26), (282, 64, 30), (306, 86, 22), (262, 96, 22), (292, 100, 24)]:
            c.circ(x, y, r, '#e9e4ff')
        for (x, y, r) in [(250, 70, 24), (282, 64, 28), (306, 86, 20), (262, 96, 20), (292, 100, 22)]:
            c.circ(x, y, r, '#e9e4ff', w=0)
        c.text((280, 82), '???', 18, '#6b4fd8')
    elif kind == 'coin':
        for k in range(3):
            c.circ(262 + k * 14, 230 - k * 18, 22, '#f2c14e')
            c.text((262 + k * 14, 230 - k * 18), '₹' if False else 'Rs', 12, '#7a5a00')


def boss_sprite(col, eyes=1, prop=None, seed=0):
    c = Cv(320, 320)
    _prop_back = prop in ('crown',)
    im = c.done()
    m = monster(col, 250, eyes=eyes, seed=seed)
    base = Image.new('RGBA', (320, 320))
    base.alpha_composite(m, (35, 62))
    if prop:
        pc = Cv(320, 320)
        _prop(pc, prop)
        p = pc.done()
        if _prop_back:
            p2 = Image.new('RGBA', (320, 320))
            p2.alpha_composite(p, (0, 34))
            base.alpha_composite(p2)
        else:
            base.alpha_composite(p)
    return base


def silhouette(sp, col=(10, 4, 22), a=235):
    arr = np.array(sp)
    out = np.zeros_like(arr)
    out[..., 0], out[..., 1], out[..., 2] = col
    out[..., 3] = (arr[..., 3].astype(np.uint16) * a // 255).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    q = fancy_text('?', 120, '#ffffff', '#c9a7ff', stroke=8, glow='#9b5de5')
    im.alpha_composite(q, (im.width // 2 - q.width // 2, im.height // 2 - q.height // 2 + 10))
    return im


def card(mon, label, border='#ff4fa3'):
    c = Cv(170, 230)
    c.rr(6, 6, 164, 224, 20, '#2a0f44', ol=border, w=5)
    im = c.done()
    m = mon.resize((140, 140), LZ)
    im.alpha_composite(m, (15, 28))
    t = fancy_text(label, 24 if len(label) < 9 else 18, '#ffffff', '#ffd6ef', stroke=4)
    im.alpha_composite(t, (85 - t.width // 2, 182))
    g = radial(230, 290, hexc(border), 2.2, 150)
    out = Image.new('RGBA', (230, 290))
    out.alpha_composite(g)
    out.alpha_composite(im, (30, 30))
    return out


def pill(text, sub=None, col='#ffd23f', sz=22):
    f = F(sz)
    tw = int(max(f.getlength(text), F(15).getlength(sub) if sub else 0))
    w = tw + 44
    h = sz + 18 if not sub else sz + 40
    c = Cv(w + 10, h + 10)
    c.rr(5, 5, w + 5, h + 5, 14, '#1a0b2e', ol=col, w=3)
    c.text(((w + 10) / 2, 5 + (sz + 18) / 2 + 1), text, sz, col)
    if sub:
        c.text(((w + 10) / 2, 5 + sz + 26), sub, 15, '#cfe8ff')
    return c.done()


def name_tag(name, sz=13, col='#3ad1ff'):
    f = F(sz)
    w = int(f.getlength(name)) + 20
    h = sz + 12
    c = Cv(w + 4, h + 4)
    c.rr(2, 2, w + 2, h + 2, h // 2, '#0e1b3d', ol=col, w=2)
    c.text(((w + 4) / 2, (h + 4) / 2 + 1), name, sz, 'white')
    return c.done()


def gate_layers():
    W = 720
    cols = ['#9b5de5', '#f15bb5', '#00bbf9', '#00f5d4', '#fee440', '#ff7b54', '#7bd389', '#c77dff']
    mons = [monster(cols[i % 8], 70, eyes=1 + (i % 2), seed=i) for i in range(16)]
    rows = []
    for r, (y, sz) in enumerate([(40, 58), (80, 64), (125, 70), (175, 76), (225, 80)]):
        row = Image.new('RGBA', (W + 80, sz + 10), (0, 0, 0, 0))
        x = -30 + (r % 2) * 20
        i = r * 3
        while x < W + 40:
            m = mons[i % 16].resize((sz, sz), LZ)
            row.alpha_composite(m, (x, 0))
            x += int(sz * 0.62)
            i += 5
        rows.append((row, y))
    fence = Cv(W, 380)
    for x in range(4, W, 15):
        fence.rr(x, 50, x + 7, 350, 3, '#d8d8e6', ol='#5b5675', w=1.5)
    for x in range(0, W + 1, 180):
        fence.rr(x - 12, 30, x + 12, 365, 6, '#f2c14e')
        fence.circ(x, 26, 15, '#f2c14e')
    fence.rr(-10, 48, W + 10, 62, 5, '#f2c14e')
    fence.rr(-10, 330, W + 10, 346, 5, '#f2c14e')
    fence.rr(-10, 190, W + 10, 200, 4, '#e0b84a', w=2)

    def chain(p0, p1):
        n = int(math.dist(p0, p1) / 16)
        for i in range(n):
            t = i / n
            x = p0[0] + (p1[0] - p0[0]) * t
            y = p0[1] + (p1[1] - p0[1]) * t
            if i % 2:
                fence.ell(x - 9, y - 5, x + 9, y + 5, None, ol='#b7b7c8', w=3.5)
            else:
                fence.ell(x - 5, y - 9, x + 5, y + 9, None, ol='#8e8ea6', w=3.5)

    fence_plain = None
    chain((10, 90), (710, 310))
    chain((10, 310), (710, 90))
    chain((0, 215), (720, 215))
    sc = Cv(460, 170)
    sc.line([(150, 10), (230, -20)], '#f2c14e', 6)
    sc.line([(310, 10), (230, -20)], '#f2c14e', 6)
    sc.rr(10, 10, 450, 160, 22, '#2a0828', ol='#f2c14e', w=8)
    sc.rr(24, 24, 436, 146, 14, None, ol='#ff4fa3', w=3)
    sign = sc.done()
    t1 = fancy_text('1 JANUARY', 62, '#ffffff', '#ffe7a8', stroke=5)
    t2 = fancy_text('GATE OPEN', 32, '#ff8fc8', '#ff3d9a', stroke=4, spacing=4)
    sign.alpha_composite(t1, (230 - t1.width // 2, 30))
    sign.alpha_composite(t2, (230 - t2.width // 2, 104))
    lk = Cv(110, 130)
    lk.arc(25, 5, 85, 75, 180, 360, '#5b4a1a', 16)
    lk.arc(25, 5, 85, 75, 180, 360, '#e8c35a', 10)
    lk.rr(10, 42, 100, 122, 14, '#f5c542')
    lk.circ(55, 72, 10, '#3a2a08', w=0)
    lk.poly([(49, 76), (61, 76), (58, 100), (52, 100)], '#3a2a08', w=0)
    lock = lk.done()
    return rows, fence.done(), sign, lock


def icon(kind, active, col):
    c = Cv(110, 128)
    bg = col if active else '#3a3352'
    fg = 'white' if active else '#8a83a5'
    c.rr(8, 8, 102, 102, 22, bg, ol='#14081f', w=3)
    if kind == 'like':
        c.rr(28, 52, 40, 84, 3, fg, w=0)
        c.rr(44, 48, 80, 84, 8, fg, w=0)
        c.poly([(44, 52), (54, 26), (64, 28), (62, 50)], fg, w=0)
        c.circ(59, 29, 6, fg, w=0)
    elif kind == 'comment':
        c.rr(24, 28, 86, 72, 12, fg, w=0)
        c.poly([(36, 68), (32, 86), (54, 70)], fg, w=0)
        for x in (40, 55, 70):
            c.circ(x, 50, 5, bg, w=0)
    elif kind == 'follow':
        c.circ(48, 40, 13, fg, w=0)
        c.d.chord([26 * S, 58 * S, 70 * S, 98 * S], 180, 360, fill=fg)
        c.line([(78, 46), (78, 70)], fg, 7)
        c.line([(66, 58), (90, 58)], fg, 7)
    elif kind == 'share':
        c.line([(30, 80), (34, 60), (48, 50), (66, 48)], fg, 9)
        c.poly([(62, 32), (86, 48), (62, 64)], fg, w=0)
    lab = {'like': 'LIKE', 'comment': 'COMMENT', 'follow': 'FOLLOW', 'share': 'SHARE'}[kind]
    c.text((55, 118), lab, 12, 'white' if active else '#8a83a5')
    im = c.done()
    out = Image.new('RGBA', (170, 188))
    if active:
        out.alpha_composite(radial(170, 170, hexc(col), 2, 170), (0, -6))
    out.alpha_composite(im, (30, 30))
    return out


def rays(n=18, size=1000, col=(255, 214, 120), a=55):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for i in range(n):
        a0 = math.radians(i * 360 / n)
        a1 = math.radians(i * 360 / n + 360 / n / 2)
        d.polygon([(c, c), (c + c * 1.5 * math.cos(a0), c + c * 1.5 * math.sin(a0)),
                   (c + c * 1.5 * math.cos(a1), c + c * 1.5 * math.sin(a1))], fill=tuple(col) + (a,))
    m = radial(size, size, (255, 255, 255), 0.6, 255).getchannel('A')
    al = Image.fromarray((np.array(im.getchannel('A')).astype(float) * np.array(m) / 255).astype(np.uint8))
    im.putalpha(al)
    return im


def sparkle(sz=40, col='#ffffff'):
    c = Cv(sz, sz)
    h = sz / 2
    c.poly([(h, 0), (h + sz * 0.1, h - sz * 0.1), (sz, h), (h + sz * 0.1, h + sz * 0.1), (h, sz),
            (h - sz * 0.1, h + sz * 0.1), (0, h), (h - sz * 0.1, h - sz * 0.1)], col, w=0)
    return c.done()


def zzz():
    c = Cv(120, 110)
    c.circ(20, 95, 8, 'white', ol='#b9a7ff', w=2)
    c.circ(38, 78, 12, 'white', ol='#b9a7ff', w=2)
    c.ell(40, 0, 118, 62, 'white', ol='#b9a7ff', w=3)
    c.text((79, 31), 'Zzz', 26, '#6b4fd8')
    return c.done()


def sweat():
    c = Cv(40, 50)
    c.poly([(20, 2), (34, 30), (20, 46), (6, 30)], '#8fd8ff', w=2)
    return c.done()


def username_badge(name='@username', sz=40):
    t = fancy_text(name, sz, '#ffffff', '#bfe9ff', stroke=5)
    if t.width > 560:
        t = t.resize((560, int(t.height * 560 / t.width)), LZ)
    w, h = t.width + 50, t.height + 28
    c = Cv(w, h)
    c.rr(4, 4, w - 4, h - 4, (h - 8) // 2, '#0e1b3d', ol='#3ad1ff', w=4)
    im = c.done()
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    out = Image.new('RGBA', (w + 60, h + 60))
    out.alpha_composite(radial(w + 60, h + 60, (58, 209, 255), 1.6, 140))
    out.alpha_composite(im, (30, 30))
    return out


def key_icon(sz=60, col='#f2c14e'):
    c = Cv(120, 60)
    c.circ(28, 30, 22, col)
    c.circ(28, 30, 9, '#2a0f44', w=0)
    c.rr(46, 24, 112, 36, 4, col)
    c.rr(86, 34, 96, 50, 2, col)
    c.rr(100, 34, 110, 46, 2, col)
    im = c.done()
    return im.resize((sz * 2, sz), LZ)


def chip(text, icon_im=None, col='#ffd23f', sz=24):
    f = F(sz)
    tw = int(f.getlength(text))
    iw = icon_im.width + 8 if icon_im is not None else 0
    w = tw + iw + 36
    h = sz + 22
    c = Cv(w, h)
    c.rr(2, 2, w - 2, h - 2, h // 2 - 2, '#1a0b2ecc', ol=col, w=3)
    im = c.done()
    if icon_im is not None:
        im.alpha_composite(icon_im, (16, (h - icon_im.height) // 2))
    d = ImageDraw.Draw(im)
    d.text((16 + iw + tw / 2, h / 2 + 1), text, font=f, fill=col, anchor='mm')
    return im


def leaderboard(rows, title='TOP YODHA'):
    """rows: list of (name, count)."""
    n = len(rows)
    W_, H_ = 600, 110 + 56 * n
    c = Cv(W_, H_)
    c.rr(6, 6, W_ - 6, H_ - 6, 28, '#1a0b2e', ol='#ffd23f', w=5)
    im = c.done()
    t = fancy_text(title, 40, '#ffffff', '#ffd23f', stroke=5)
    im.alpha_composite(t, (W_ // 2 - t.width // 2, 22))
    d = ImageDraw.Draw(im)
    medal = ['#ffd23f', '#d9dde6', '#e09a5b']
    for i, (name, cnt) in enumerate(rows):
        y = 100 + i * 56
        col = medal[i] if i < 3 else '#9b8cc9'
        d.rounded_rectangle([30, y, W_ - 30, y + 46], radius=18, fill=(46, 22, 78, 255))
        d.ellipse([40, y + 5, 76, y + 41], fill=col)
        d.text((58, y + 24), str(i + 1), font=F(20), fill='#1a0b2e', anchor='mm')
        nm = name if len(name) <= 22 else name[:21] + '…'
        d.text((92, y + 24), nm, font=F(24), fill='white', anchor='lm')
        d.text((W_ - 48, y + 24), f'{cnt} 💬' if False else f'{cnt}', font=F(24), fill='#ffd23f', anchor='rm')
    return im


def x_mark(sz=70):
    c = Cv(sz, sz)
    c.line([(10, 10), (sz - 10, sz - 10)], '#ff2e4d', 10)
    c.line([(sz - 10, 10), (10, sz - 10)], '#ff2e4d', 10)
    return c.done()


def particle(col, r):
    c = Cv(r * 2 + 4, r * 2 + 4)
    c.circ(r + 2, r + 2, r, col, w=0)
    return c.done()


def blade():
    w, h = 90, 250
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([w / 2 - 11, 10, w / 2 + 11, h - 4], radius=11, fill=(60, 220, 255, 255))
    im = im.filter(ImageFilter.GaussianBlur(12))
    im2 = Image.new('RGBA', (w, h))
    d2 = ImageDraw.Draw(im2)
    d2.rounded_rectangle([w / 2 - 9, 16, w / 2 + 9, h - 4], radius=9, fill=(90, 230, 255, 255))
    d2.rounded_rectangle([w / 2 - 4, 20, w / 2 + 4, h - 6], radius=4, fill=(255, 255, 255, 255))
    im.alpha_composite(im2)
    return im


def slash():
    im = Image.new('RGBA', (420, 200))
    d = ImageDraw.Draw(im)
    d.arc([0, -180, 420, 180], 20, 160, fill=(255, 255, 255, 255), width=14)
    g = im.filter(ImageFilter.GaussianBlur(8))
    g.alpha_composite(im)
    return g


def ring():
    c = Cv(120, 120)
    c.circ(60, 60, 52, None, ol='white', w=5)
    return c.done()
