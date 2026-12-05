"""Episode spec -> animated frames.

An episode spec is a dict with "lines": each line has Devanagari text to speak ("say"),
Roman caption text ("cap", '_' marks a word merged into the previous caption word),
highlight words ("hi") and a list of effects ("fx"). Each effect fires at a word index
("at": int), at "start"/"end" of the line, plus an optional "dt" offset in seconds.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import assets as A

W, H, FPS = 720, 1280, 30
FEET = 1078
GT = 150  # gate top


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eob(x):
    x = clamp(x)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def eoc(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def eio(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def popf(t, t0, d=0.35):
    return eob((t - t0) / d) if t >= t0 else 0.0


def fin(t, t0, d=0.25):
    return clamp((t - t0) / d)


def fout(t, t0, d=0.25):
    return 1 - clamp((t - t0) / d)


def paste(fr, sp, cx, cy, sc=1.0, al=1.0, rot=0, anchor='c'):
    if sp is None or sc <= 0.02 or al <= 0.01:
        return
    if abs(sc - 1) > 0.004:
        sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BILINEAR)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if al < 0.995:
        a = (np.asarray(sp.getchannel('A'), dtype=np.uint16) * int(al * 256)) >> 8
        sp = sp.copy()
        sp.putalpha(Image.fromarray(a.astype(np.uint8)))
    w, h = sp.size
    x = int(round(cx - w / 2))
    y = int(round(cy - h / 2)) if anchor == 'c' else int(round(cy - h))
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(w, fr.width - x), min(h, fr.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    fr.alpha_composite(sp, (x + sx0, y + sy0), (sx0, sy0, sx1, sy1))


# ---------------------------------------------------------------- static assets
class Library:
    def __init__(self):
        random.seed(7)
        self.bg = self._bg()
        self.rows, self.fence, self.sign, self.lock = A.gate_layers()
        self.fence_l = self.fence.crop((0, 0, 360, self.fence.height))
        self.fence_r = self.fence.crop((360, 0, 720, self.fence.height))
        self.signglow = A.radial(560, 280, (255, 80, 180), 1.6, 200)
        self.chars = {k: A.character(k) for k in ['sust', 'gym', 'ninja', 'laser', 'hero']}
        self.glows = {'sust': A.radial(520, 520, (150, 90, 255), 2, 110),
                      'gym': A.radial(560, 560, (255, 140, 40), 1.8, 170),
                      'ninja': A.radial(560, 560, (230, 57, 70), 1.8, 170),
                      'laser': A.radial(560, 560, (60, 220, 255), 1.8, 180),
                      'hero': A.radial(600, 600, (255, 200, 60), 1.6, 200)}
        self.spot = A.radial(480, 130, (200, 140, 255), 1.4, 200)
        r0 = A.rays(18, 1000)
        self.rays = [r0.rotate(a, resample=Image.BICUBIC) for a in range(0, 20)]
        self.mcols = ['#9b5de5', '#f15bb5', '#00bbf9', '#00f5d4', '#fee440', '#ff7b54', '#7bd389', '#c77dff']
        self.mon = [A.monster(self.mcols[i % 8], 80, eyes=1 + (i % 2), seed=i) for i in range(16)]
        self.icks = ['like', 'comment', 'follow', 'share']
        icol = ['#2f80ed', '#27ae60', '#e84a6f', '#f2a03d']
        self.icon_off = [A.icon(k, False, c) for k, c in zip(self.icks, icol)]
        self.icon_on = [A.icon(k, True, c) for k, c in zip(self.icks, icol)]
        self.ring = A.ring()
        self.spk = A.sparkle(44)
        self.spk_c = A.sparkle(44, '#bff6ff')
        self.spk_g = A.sparkle(44, '#ffe27a')
        self.zzz = A.zzz()
        self.sweat = A.sweat()
        self.shglow = A.radial(220, 220, (58, 209, 255), 1.6, 220)
        self.parts = [A.particle(c, r) for c in ['#ffffff', '#ff9ad5', '#c9a7ff', '#fff1a8'] for r in (8, 14)]
        self.fw_parts = {c: A.particle(c, 5) for c in ['#ffd23f', '#ff4fa3', '#3ad1ff', '#7bd389', '#ffffff', '#c77dff', '#ff7b54']}
        self.blade = A.blade()
        self.slash = A.slash()
        self.key = A.key_icon(34)
        self.bigkey = A.key_icon(110)
        self.keyglow = A.radial(420, 300, (255, 210, 80), 1.5, 220)
        self.supc = ['#ff4f6d', '#3ad1ff', '#ffd23f', '#7bd389', '#c77dff', '#ff9f43', '#f15bb5', '#00f5d4', '#4cc3d9', '#e63946']
        self.sup = [A.character('gym', shirt=c).resize((92, 122), A.LZ) for c in self.supc]
        self.light = A.radial(900, 700, (255, 236, 180), 1.2, 255)
        self.cache = {}

    def T(self, key, *a, **k):
        if key not in self.cache:
            self.cache[key] = A.fancy_text(*a, **k)
        return self.cache[key]

    def get(self, key, fn):
        if key not in self.cache:
            self.cache[key] = fn()
        return self.cache[key]

    def _bg(self):
        HOR = 548
        y = np.arange(H)[:, None].astype(float)
        t = np.clip(y / HOR, 0, 1)
        sky = np.array([8, 4, 28]) * (1 - t) + np.array([58, 16, 92]) * t
        ft = np.clip((y - HOR) / (H - HOR), 0, 1) ** 0.8
        fl = np.array([84, 24, 126]) * (1 - ft) + np.array([20, 6, 38]) * ft
        arr = np.where(y < HOR, sky, fl)
        im = Image.fromarray(np.ascontiguousarray(np.broadcast_to(arr.reshape(H, 1, 3), (H, W, 3))).astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(im)
        for _ in range(140):
            x = random.randint(0, W)
            yy = random.randint(0, HOR - 20)
            r = random.choice([1, 1, 1, 1.5, 2])
            b = random.randint(140, 255)
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(b, b, 255, 255))
        im.alpha_composite(A.radial(260, 260, (220, 200, 255), 2.2, 120), (610 - 130, 120 - 130))
        mc = A.Cv(110, 110)
        mc.circ(55, 55, 50, '#ece6f7', w=0)
        mc.circ(38, 40, 10, '#d6cde8', w=0)
        mc.circ(70, 66, 14, '#d6cde8', w=0)
        mc.circ(66, 32, 6, '#d6cde8', w=0)
        im.alpha_composite(mc.done(), (555, 65))
        ov = Image.new('RGBA', (W, H))
        od = ImageDraw.Draw(ov)
        for k in range(1, 18):
            yy = HOR + (k / 17) ** 2.2 * (H - HOR)
            od.line([(0, yy), (W, yy)], fill=(255, 90, 220, int(30 + 40 * k / 17)), width=2)
        for k in range(-12, 13):
            od.line([(360 + k * 14, HOR), (360 + k * 150, H)], fill=(255, 90, 220, 45), width=2)
        im.alpha_composite(ov)
        im.alpha_composite(A.radial(1200, 120, (255, 80, 200), 1.5, 90), (-240, HOR - 60))
        return im


_LIB = None


def lib():
    global _LIB
    if _LIB is None:
        _LIB = Library()
    return _LIB


# ---------------------------------------------------------------- captions
def caption_img(ws, hi):
    sz = 56
    f = A.F(sz)
    while True:
        sp = f.getlength(' ')
        widths = [f.getlength(x) for x in ws]
        tot = sum(widths) + sp * (len(ws) - 1)
        if tot < 650 or sz <= 34:
            break
        sz -= 4
        f = A.F(sz)
    Wc, Hc = int(tot) + 60, sz + 64
    base = Image.new('RGBA', (Wc, Hc))
    d = ImageDraw.Draw(base)
    mw = Image.new('L', (Wc, Hc))
    mh = Image.new('L', (Wc, Hc))
    dw, dh = ImageDraw.Draw(mw), ImageDraw.Draw(mh)
    x, y = 30, Hc // 2
    for wd, ww in zip(ws, widths):
        d.text((x, y), wd, font=f, anchor='lm', fill=A.OL, stroke_width=8, stroke_fill=A.OL)
        (dh if wd.strip('!?.,') in hi or wd in hi else dw).text((x, y), wd, font=f, anchor='lm', fill=255)
        x += ww + sp
    sh = base.getchannel('A').filter(ImageFilter.GaussianBlur(7))
    shadow = Image.new('RGBA', (Wc, Hc), (5, 0, 15, 0))
    shadow.putalpha(sh)
    out = Image.new('RGBA', (Wc, Hc))
    out.alpha_composite(shadow, (0, 5))
    out.alpha_composite(base)
    wl = Image.new('RGBA', (Wc, Hc), (255, 255, 255, 0))
    wl.putalpha(mw)
    out.alpha_composite(wl)
    out.alpha_composite(A.grad_fill(mh, (255, 243, 160), (255, 170, 0)))
    return out


# ---------------------------------------------------------------- timeline compile
FORM_LABEL = {'sust': 'CHHOTU', 'gym': 'GYM BOY', 'ninja': 'NINJA MASTER', 'laser': 'LASER NINJA', 'hero': 'SUPER HERO'}
FORM_SCALE = {'sust': 1.0, 'gym': 1.08, 'ninja': 1.08, 'laser': 1.08, 'hero': 1.15}
BTN = {'like': 0, 'comment': 1, 'follow': 2, 'share': 3}


class Timeline:
    def __init__(self, spec, words, line_starts, total):
        """words: per line list of word start times (absolute)."""
        self.total = total
        self.spec = spec
        self.ev = []  # (t, op dict)
        self.LS = line_starts
        self.WT = words
        for i, line in enumerate(spec['lines']):
            for fx in line.get('fx', []):
                self.ev.append((self.when(i, fx.get('at', 'start'), fx.get('dt', 0.0)), fx))
        self.ev.sort(key=lambda e: e[0])
        self._compile()

    def when(self, i, at, dt):
        if at == 'start':
            t = self.LS[i]
        elif at == 'end':
            t = self.WT[i][-1] + 0.25
        else:
            at = int(at)
            ws = self.WT[i]
            t = ws[min(max(at, 0), len(ws) - 1)]
        return t + dt

    def _compile(self):
        T = self.total
        self.intro_end = None
        self.chips = []          # dicts {kind,text,t0}
        self.key_have = []       # (t, value)
        self.key_total = 26
        self.counter = None
        self.boss = []           # list of boss dicts
        self.char = None         # dict
        self.badges = []
        self.bar_t0 = None
        self.presses = {}
        self.mcrowd = []
        self.horde = []
        self.supporters = []
        self.namegrid = []
        self.comics = []
        self.rays = []
        self.shakes = []
        self.flashes = []
        self.silhouettes = []
        self.keypieces = []
        self.bigkey = None
        self.gate_open = None
        self.fireworks = []
        self.banners = []
        self.leaderboards = []
        self.credits = []
        self.push = None
        self.counters = []
        self.sfx = []
        cur = {}
        for t, fx in self.ev:
            op = fx['op']
            if op == 'intro_cam':
                self.intro_end = t
            elif op == 'chip':
                self.chips.append({'slot': fx.get('slot', 'left'), 'text': fx['text'], 't0': t, 'col': fx.get('col', '#ffd23f')})
            elif op == 'keymeter':
                self.key_total = fx.get('total', 26)
                self.key_have.append((t, fx['have']))
                self.chips.append({'slot': 'key', 'text': None, 't0': t})
            elif op == 'counter':
                c = {'t0': t, 'frm': fx['frm'], 'to': fx['to'], 'label': fx['label'], 'dur': fx.get('dur', 1.0),
                     'y': fx.get('y', 80), 't1': T}
                if self.counters:
                    self.counters[-1]['t1'] = min(self.counters[-1]['t1'], t)
                self.counters.append(c)
                self.sfx.append((t, 'counter', 0.9))
                self.sfx.append((t + c['dur'], 'ding', 0.5))
            elif op == 'counter_off':
                if self.counters:
                    self.counters[-1]['t1'] = min(self.counters[-1]['t1'], t)
            elif op == 'boss':
                if self.boss and self.boss[-1]['t1'] > t:
                    self.boss[-1]['t1'] = t
                b = {'t0': t, 't1': T, 'name': fx['name'], 'color': fx['color'], 'eyes': fx.get('eyes', 1),
                     'prop': fx.get('prop'), 'moves': [(t, fx.get('x', 360), fx.get('sc', 1.15), fx.get('feet', FEET + 8))],
                     'hits': [], 'defeat': None}
                self.boss.append(b)
                self.sfx.append((t, 'whoosh', 0.6))
                self.sfx.append((t + 0.05, 'pop', 1.0))
            elif op == 'boss_move' and self.boss:
                self.boss[-1]['moves'].append((t, fx.get('x', 545), fx.get('sc', 0.85), fx.get('feet', FEET + 8)))
            elif op == 'boss_hit' and self.boss:
                self.boss[-1]['hits'].append(t)
                self.shakes.append((t, fx.get('amp', 8)))
                if fx.get('comic'):
                    self.comics.append({'t0': t, 'text': fx['comic'], 'x': fx.get('x', 520), 'y': fx.get('y', 650),
                                        'rot': fx.get('rot', -8), 'size': fx.get('size', 60), 'dur': 1.1})
                self.sfx.append((t, 'impact', 0.9))
            elif op == 'boss_laugh' and self.boss:
                self.boss[-1]['hits'].append(t)
                self.comics.append({'t0': t, 'text': fx.get('comic', 'HA HA HA!'), 'x': fx.get('x', 470), 'y': fx.get('y', 640),
                                    'rot': fx.get('rot', 8), 'size': fx.get('size', 50), 'dur': 1.2,
                                    'top': '#d7ffb0', 'bot': '#7bd389', 'glow': '#2a8f3a'})
                self.sfx.append((t, 'boing', 0.7))
            elif op == 'boss_defeat' and self.boss:
                self.boss[-1]['defeat'] = t
                self.boss[-1]['t1'] = min(self.boss[-1]['t1'], t + 0.7)
                self.shakes.append((t, 12))
                self.flashes.append((t, 0.6))
                if fx.get('comic'):
                    self.comics.append({'t0': t + 0.05, 'text': fx['comic'], 'x': fx.get('x', 360), 'y': fx.get('y', 640),
                                        'rot': -6, 'size': 80, 'dur': 1.2})
                self.sfx.append((t, 'boom', 0.9))
                self.sfx.append((t + 0.05, 'poof', 0.8))
            elif op == 'boss_off' and self.boss:
                self.boss[-1]['t1'] = min(self.boss[-1]['t1'], t + 0.3)
                self.boss[-1]['exit'] = t
            elif op == 'char':
                form = fx['form']
                if self.char is None or self.char.get('t1', T) <= t:
                    self.char = {'t0': t, 't1': T, 'forms': [(t, form)], 'moves': [(t, fx.get('x', 360), fx.get('sc', 1.0))],
                                 'labels': [], 'shield': [], 'sweat': fx.get('sweat', form == 'sust')}
                    self.sfx.append((t, 'pop', 0.8))
                else:
                    self.char['forms'].append((t, form))
                    self.flashes.append((t, 0.95 if form == 'hero' else 0.7))
                    self.shakes.append((t, 6))
                    self.sfx.append((t - 0.3, 'riser', 0.6))
                    self.sfx.append((t, 'impact', 1.0))
                    if form == 'laser':
                        self.sfx.append((t + 0.02, 'saber', 0.9))
                if fx.get('label'):
                    self.char['labels'].append((t, fx['label']))
            elif op == 'char_move' and self.char:
                self.char['moves'].append((t, fx.get('x', 360), fx.get('sc', 1.0)))
            elif op == 'char_label' and self.char:
                self.char['labels'].append((t, fx['label']))
            elif op == 'char_off' and self.char:
                self.char['t1'] = t
            elif op == 'shield' and self.char:
                self.char['shield'].append((t, fx['name']))
            elif op == 'badge':
                if self.badges and self.badges[-1]['t1'] > t:
                    self.badges[-1]['t1'] = t
                self.badges.append({'t0': t, 't1': T, 'name': fx['name'], 'fly': None, 'y': fx.get('y', 650)})
                self.sfx.append((t, 'sparkle', 0.9))
            elif op == 'badge_fly' and self.badges:
                b = self.badges[-1]
                b['fly'] = t
                b['t1'] = t + 0.42
                if self.char is not None:
                    self.char['shield'].append((t + 0.4, b['name']))
                self.sfx.append((t, 'swoosh', 0.8))
                self.sfx.append((t + 0.4, 'sparkle', 0.8))
            elif op == 'badge_off' and self.badges:
                self.badges[-1]['t1'] = min(self.badges[-1]['t1'], t + 0.25)
                self.badges[-1]['fade'] = t
            elif op == 'bar':
                if self.bar_t0 is None:
                    self.bar_t0 = t
                    self.sfx.append((t, 'whoosh', 0.5))
            elif op == 'press':
                if self.bar_t0 is None:
                    self.bar_t0 = t - 0.3
                bi = BTN[fx['btn']]
                if bi not in self.presses:
                    self.presses[bi] = t
                    self.sfx.append((t, 'click', 1.0))
                    self.sfx.append((t + 0.05, 'ding', 0.6))
            elif op == 'mcrowd':
                self.mcrowd.append({'t0': t, 't1': T, 'tremble': None})
                self.sfx.append((t, 'pops', 0.6))
            elif op == 'mcrowd_tremble' and self.mcrowd:
                self.mcrowd[-1]['tremble'] = t
                self.sfx.append((t, 'rumble', 0.7))
            elif op == 'mcrowd_off' and self.mcrowd:
                self.mcrowd[-1]['t1'] = min(self.mcrowd[-1]['t1'], t + 0.6)
                self.mcrowd[-1]['off'] = t
            elif op == 'horde':
                self.horde.append({'t0': t, 'poof': None, 'text': None})
                self.sfx.append((t, 'pops', 0.7))
            elif op == 'horde_poof' and self.horde:
                self.horde[-1]['poof'] = t
                self.horde[-1]['text'] = fx.get('text', 'UDD GAYE!')
                self.sfx.append((t - 0.08, 'swoosh', 1.0))
                self.sfx.append((t, 'poof', 1.0))
            elif op == 'supporters':
                self.supporters.append({'t0': t, 't1': T, 'names': fx.get('names', []), 'layout': fx.get('layout', 'row')})
                self.sfx.append((t, 'crowd', 0.8))
            elif op == 'supporters_off' and self.supporters:
                self.supporters[-1]['t1'] = min(self.supporters[-1]['t1'], t + 0.4)
                self.supporters[-1]['off'] = t
            elif op == 'namegrid':
                self.namegrid.append({'t0': t, 't1': t + fx.get('dur', 3.5), 'names': fx['names'], 'title': fx.get('title', 'TEAM CHHOTU')})
                self.sfx.append((t, 'sparkle', 0.9))
            elif op == 'namegrid_off' and self.namegrid:
                self.namegrid[-1]['t1'] = min(self.namegrid[-1]['t1'], t + 0.3)
            elif op == 'comic':
                self.comics.append({'t0': t, 'text': fx['text'], 'x': fx.get('x', 360), 'y': fx.get('y', 640),
                                    'rot': fx.get('rot', -6), 'size': fx.get('size', 64), 'dur': fx.get('dur', 1.0)})
                self.sfx.append((t, fx.get('sfx', 'impact'), 0.7))
            elif op == 'rays':
                self.rays.append({'t0': t, 't1': T, 'a': fx.get('a', 1.0)})
            elif op == 'rays_off' and self.rays:
                self.rays[-1]['t1'] = min(self.rays[-1]['t1'], t)
            elif op == 'shake':
                self.shakes.append((t, fx.get('amp', 8)))
            elif op == 'flash':
                self.flashes.append((t, fx.get('a', 0.8)))
            elif op == 'silhouette':
                self.silhouettes.append({'t0': t, 't1': T, 'color': fx.get('color', '#9b5de5'), 'eyes': fx.get('eyes', 1),
                                         'prop': fx.get('prop'), 'x': fx.get('x', 545)})
                self.sfx.append((t, 'rumble', 0.6))
            elif op == 'keypiece':
                self.keypieces.append({'t0': t, 'x': fx.get('x', 545), 'y': fx.get('y', 860)})
                self.sfx.append((t, 'sparkle', 1.0))
                self.sfx.append((t + 0.8, 'ding', 0.8))
            elif op == 'key_set':
                self.key_have.append((t, fx['have']))
            elif op == 'bigkey':
                self.bigkey = {'t0': t, 'fly': None}
                self.sfx.append((t, 'sparkle', 1.0))
            elif op == 'bigkey_fly' and self.bigkey:
                self.bigkey['fly'] = t
                self.sfx.append((t, 'swoosh', 1.0))
                self.sfx.append((t + 0.6, 'clink', 1.0))
            elif op == 'gate_open':
                self.gate_open = t
                self.shakes.append((t, 14))
                self.flashes.append((t + 0.4, 0.9))
                self.sfx.append((t, 'boom', 1.0))
                self.sfx.append((t + 0.3, 'crowd', 1.0))
            elif op == 'gate_opened':
                self.gate_open = -10.0
            elif op == 'fireworks':
                self.fireworks.append({'t0': t, 't1': T})
                n = int((T - t) / 0.45)
                for k in range(n):
                    self.sfx.append((t + k * 0.45 + 0.1, 'firework', 0.5))
            elif op == 'banner':
                if self.banners and self.banners[-1]['t1'] > t:
                    self.banners[-1]['t1'] = t
                self.banners.append({'t0': t, 't1': t + fx['dur'] if 'dur' in fx else T, 'text': fx['text'], 'y': fx.get('y', 620),
                                     'size': fx.get('size', 60), 'top': fx.get('top', '#ffffff'), 'bot': fx.get('bot', '#ffd23f'),
                                     'glow': fx.get('glow', '#ff3d9a'), 'pulse': fx.get('pulse', True)})
                self.sfx.append((t, 'impact', 0.6))
            elif op == 'banner_off' and self.banners:
                self.banners[-1]['t1'] = min(self.banners[-1]['t1'], t)
            elif op == 'leaderboard':
                self.leaderboards.append({'t0': t, 't1': T, 'rows': fx['rows'], 'title': fx.get('title', 'TOP YODHA')})
                self.sfx.append((t, 'whoosh', 0.7))
            elif op == 'leaderboard_off' and self.leaderboards:
                self.leaderboards[-1]['t1'] = min(self.leaderboards[-1]['t1'], t + 0.3)
            elif op == 'credits':
                self.credits.append({'t0': t, 't1': T, 'names': fx['names'], 'title': fx.get('title', 'TEAM CHHOTU')})
            elif op == 'push_cam':
                self.push = t
            elif op == 'sfx':
                self.sfx.append((t, fx['name'], fx.get('g', 1.0)))
        if self.char is not None:
            for t0, form in self.char['forms']:
                pass

    # ---- helpers
    def key_value(self, t):
        v = None
        for tt, h in self.key_have:
            if t >= tt:
                v = h
        for kp in self.keypieces:
            if t >= kp['t0'] + 0.85 and v is not None:
                v += 1
        return v


# ---------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, spec, words, line_starts, total, chunks):
        self.L = lib()
        self.tl = Timeline(spec, words, line_starts, total)
        self.chunks = chunks
        for c in self.chunks:
            c['img'] = caption_img(c['w'], c['hi'])
        self.boss_sprites = {}
        for b in self.tl.boss:
            k = (b['color'], b['eyes'], b['prop'])
            if k not in self.boss_sprites:
                self.boss_sprites[k] = A.boss_sprite(b['color'], b['eyes'], b['prop'])
        self.sil_sprites = {}
        for s in self.tl.silhouettes:
            k = (s['color'], s['eyes'], s['prop'])
            self.sil_sprites[k] = A.silhouette(A.boss_sprite(s['color'], s['eyes'], s['prop']))
        rnd = random.Random(3)
        self.HORDE = [(rnd.uniform(500, 685), rnd.uniform(780, 1040), rnd.randrange(16), i) for i in range(13)]
        self.CROWD = []
        for r, (yy, sz) in enumerate([(770, 0.62), (845, 0.72), (925, 0.82)]):
            n = 11
            for k in range(n):
                x = 20 + k * (680 / (n - 1)) + (r % 2) * 25 + rnd.uniform(-8, 8)
                self.CROWD.append((x, yy, sz, rnd.randrange(16), rnd.random()))
        # supporters layout (behind char, both sides)
        self.SUPP_ROW = [(120, 860, 1.05), (600, 860, 1.05), (230, 885, 1.1), (490, 885, 1.1), (60, 950, 1.3), (660, 950, 1.3),
                         (150, 1020, 1.4), (570, 1020, 1.4), (55, 1090, 1.5), (665, 1090, 1.5), (300, 840, 0.95), (420, 840, 0.95)]
        self.name_tags = {}
        self.fw = []
        for f in self.tl.fireworks:
            rr = random.Random(11)
            t = f['t0']
            while t < f['t1']:
                self.fw.append((t, rr.uniform(80, 640), rr.uniform(60, 420), rr.choice(list(self.L.fw_parts.keys())), rr.uniform(90, 160)))
                t += rr.uniform(0.25, 0.5)
        self.rnd = random.Random(5)

    def tag(self, name, sz=13):
        k = (name, sz)
        if k not in self.name_tags:
            self.name_tags[k] = A.name_tag(name, sz)
        return self.name_tags[k]

    # ---------------- character helpers
    def char_state(self, t):
        c = self.tl.char
        if c is None or t < c['t0'] or t >= c['t1']:
            return None
        form, ft = c['forms'][0][1], c['forms'][0][0]
        for tt, f in c['forms']:
            if t >= tt:
                form, ft = f, tt
        # position keyframes with easing
        x, sc = c['moves'][0][1], c['moves'][0][2]
        for i, (tt, xx, ss) in enumerate(c['moves']):
            if t >= tt:
                if i > 0:
                    q = eio((t - tt) / 0.5)
                    px, ps = c['moves'][i - 1][1], c['moves'][i - 1][2]
                    # previous may itself be interpolating, ignore for simplicity
                    x, sc = px + (xx - px) * q, ps + (ss - ps) * q
                else:
                    x, sc = xx, ss
        label = FORM_LABEL[form]
        for tt, lb in c['labels']:
            if t >= tt and tt >= ft - 0.01:
                label = lb
        shield = None
        for tt, nm in c['shield']:
            if t >= tt:
                shield = nm
        return {'form': form, 'ft': ft, 'x': x, 'sc': sc * FORM_SCALE[form], 'label': label, 'shield': shield,
                'first': ft == c['t0']}

    def boss_state(self, t):
        for b in self.tl.boss:
            if b['t0'] <= t < b['t1']:
                x, sc, feet = b['moves'][0][1:]
                for i, (tt, xx, ss, ff) in enumerate(b['moves']):
                    if t >= tt and i > 0:
                        q = eio((t - tt) / 0.5)
                        px, ps, pf = b['moves'][i - 1][1:]
                        x, sc, feet = px + (xx - px) * q, ps + (ss - ps) * q, pf + (ff - pf) * q
                return b, x, sc, feet
        return None

    # ---------------- frame
    def frame(self, t):
        L, tl = self.L, self.tl
        fr = L.bg.copy()
        # fireworks (sky)
        for (t0, x, y, col, rad) in self.fw:
            if t0 <= t < t0 + 1.3:
                q = (t - t0) / 1.3
                for k in range(22):
                    a = k * 2 * math.pi / 22
                    d = eoc(q) * rad
                    paste(fr, L.fw_parts[col], x + math.cos(a) * d, y + math.sin(a) * d + 40 * q * q, 1.0, 1 - q)
        # gate
        opn = 0.0
        if tl.gate_open is not None:
            opn = eio((t - tl.gate_open) / 1.6) if tl.gate_open > 0 else 1.0
        if opn > 0:
            paste(fr, L.light, 360, GT + 200, 0.6 + 0.6 * opn, min(1, opn * 1.4))
        gate = Image.new('RGBA', (720, 420))
        for k, (row, y) in enumerate(L.rows):
            dy = 2.5 * math.sin(t * 3.2 + k * 1.3)
            ra = 1 - opn
            if ra > 0.02:
                rr = row if ra > 0.99 else _fade(row, ra)
                gate.alpha_composite(rr, (-40 + int(4 * math.sin(t * 1.5 + k)), max(0, int(y + dy - opn * 60))))
        if opn <= 0:
            gate.alpha_composite(L.fence, (0, 0))
        else:
            off = int(opn * 380)
            paste(gate, L.fence_l, 180 - off, 190, 1.0)
            paste(gate, L.fence_r, 540 + off, 190, 1.0)
        sg = False
        for b in tl.banners:
            pass
        if tl.gate_open is not None and tl.gate_open > 0 and t > tl.gate_open - 3:
            sg = True
        if sg or opn > 0:
            paste(gate, L.signglow, 360, 150, 1.0, 0.6 + 0.4 * math.sin(t * 8))
        gate.alpha_composite(L.sign, (130, int(60 - opn * 40)))
        if opn <= 0:
            ls = 0
            if tl.bigkey and tl.bigkey['fly'] and t > tl.bigkey['fly'] + 0.6:
                ls = 6 * math.sin((t - tl.bigkey['fly']) * 40)
            paste(gate, L.lock, 360 + ls, 305, 1.0)
        elif tl.gate_open > 0 and t < tl.gate_open + 1.2:
            q = (t - tl.gate_open) / 1.2
            paste(gate, L.lock, 360 + q * 60, 305 + q * q * 300, 1.0, 1 - q, rot=q * 120)
        fr.alpha_composite(gate, (0, GT))
        # rays
        ra = 0
        for r in tl.rays:
            if r['t0'] - 0.1 < t < r['t1'] + 0.4:
                ra = max(ra, fin(t, r['t0'] - 0.1, 0.3) * fout(t, r['t1'], 0.4) * r['a'])
        if ra > 0:
            paste(fr, L.rays[int(t * 12) % 20], 360, 860, 1.0, ra)
        cs = self.char_state(t)
        if cs:
            gp = 0.75 + 0.25 * math.sin(t * 4)
            paste(fr, L.glows[cs['form']], cs['x'], FEET - 200 * cs['sc'], 1.0, fin(t, cs['ft'], 0.3) * gp)
            paste(fr, L.spot, cs['x'], FEET, 1.0, fin(t, tl.char['t0'], 0.3))
        # monster crowd
        for mc in tl.mcrowd:
            if mc['t0'] <= t < mc['t1']:
                for idx, (x, y, sz, mi, ph) in enumerate(self.CROWD):
                    tt = mc['t0'] + idx * 0.018
                    if t < tt:
                        continue
                    s = sz * popf(t, tt, 0.3)
                    jx = jy = 0
                    if mc['tremble'] and t > mc['tremble']:
                        jx, jy = self.rnd.uniform(-3, 3), self.rnd.uniform(-2, 2)
                    al = 1.0
                    yy = y
                    if mc.get('off') and t > mc['off']:
                        al = fout(t, mc['off'], 0.45)
                        yy = y - (t - mc['off']) * 260
                        s *= max(0.2, 1 - (t - mc['off']))
                    paste(fr, L.mon[mi], x + jx, yy + jy + 2 * math.sin(t * 5 + ph * 6), s, al, anchor='b')
        # supporters
        for sp in tl.supporters:
            if sp['t0'] - 0.05 <= t < sp['t1']:
                self._supporters(fr, t, sp)
        # silhouette (next boss)
        for s in tl.silhouettes:
            if s['t0'] <= t < s['t1']:
                k = (s['color'], s['eyes'], s['prop'])
                paste(fr, self.sil_sprites[k], s['x'], FEET + 8 + 3 * math.sin(t * 2), 0.9 * popf(t, s['t0'], 0.5), anchor='b')
        # boss
        bs = self.boss_state(t)
        if bs:
            b, x, sc, feet = bs
            sp = self.boss_sprites[(b['color'], b['eyes'], b['prop'])]
            s = sc * popf(t, b['t0'], 0.45)
            al = 1.0
            for h in b['hits']:
                if h <= t < h + 0.4:
                    q = (t - h) / 0.4
                    s *= 1 + 0.1 * math.sin(q * math.pi * 3) * (1 - q)
                    x += 10 * math.sin(q * 30) * (1 - q)
            if b.get('exit') and t > b['exit']:
                x += (t - b['exit']) * 1400
                al = fout(t, b['exit'], 0.3)
            if b['defeat'] and t >= b['defeat']:
                q = (t - b['defeat']) / 0.6
                al = 1 - q
                s *= 1 + 0.3 * q
            paste(fr, sp, x, feet + 4 * math.sin(t * 3), s, al, anchor='b')
            if not b['defeat'] or t < b['defeat']:
                pl = L.get(('bpill', b['name']), lambda: A.pill(b['name'], col='#ff7bd5', sz=26))
                paste(fr, pl, x, feet - 262 * sc - 22, popf(t, b['t0'] + 0.25, 0.35), al)
            if b['defeat'] and t >= b['defeat']:
                q = (t - b['defeat'])
                for n in range(16):
                    a = n * 2.3
                    d = eoc(q / 0.6) * 230 * sc
                    paste(fr, L.parts[n % 8], x + math.cos(a) * d, feet - 150 * sc + math.sin(a) * d, 1.3, fout(t, b['defeat'] + 0.15, 0.6))
        # horde
        for hd in tl.horde:
            if hd['t0'] <= t < (hd['poof'] or 1e9) + 1.0:
                tu = hd['poof'] or 1e9
                for (x, y, mi, i) in self.HORDE:
                    tt = hd['t0'] + i * 0.035
                    if t < tt:
                        continue
                    if t < tu:
                        paste(fr, L.mon[mi], x, y + 3 * math.sin(t * 7 + i), 1.05 * popf(t, tt, 0.3), anchor='b')
                    else:
                        for n in range(5):
                            a = n * 1.26 + i
                            d = eoc((t - tu) / 0.5) * 55
                            paste(fr, L.parts[(n + i) % 8], x + math.cos(a) * d, y - 35 + math.sin(a) * d, 1.0, fout(t, tu + 0.15, 0.45))
                if hd['poof'] and t > tu - 0.08:
                    paste(fr, L.slash, 585, 880, 1.0, fout(t, tu + 0.1, 0.25), rot=-20)
        # character
        if cs:
            self._char(fr, t, cs)
        # key pieces
        for kp in tl.keypieces:
            if kp['t0'] <= t < kp['t0'] + 0.9:
                q = (t - kp['t0'])
                if q < 0.4:
                    x, y = kp['x'], kp['y'] - 60 * eoc(q / 0.4)
                    s = 1.3 * popf(t, kp['t0'], 0.3)
                    paste(fr, L.keyglow, x, y, 0.5, 0.8)
                else:
                    u = eio((q - 0.4) / 0.45)
                    x = kp['x'] + (650 - kp['x']) * u
                    y = kp['y'] - 60 + (442 - kp['y'] + 60) * u
                    s = 1.3 - 0.6 * u
                paste(fr, L.key, x, y, s, rot=-20)
        # big key (finale)
        if tl.bigkey and t >= tl.bigkey['t0']:
            bk = tl.bigkey
            if not bk['fly'] or t < bk['fly'] + 0.7:
                x, y, s = 360, 700, popf(t, bk['t0'], 0.5)
                if bk['fly'] and t > bk['fly']:
                    u = eio((t - bk['fly']) / 0.6)
                    x, y, s = 360, 700 + (GT + 300 - 700) * u, 1 - 0.55 * u
                paste(fr, L.keyglow, x, y, 1.6 * s, 0.9)
                paste(fr, L.bigkey, x, y, 1.9 * s, rot=-12 + 6 * math.sin(t * 3))
        # badges
        for bd in tl.badges:
            if bd['t0'] <= t < bd['t1']:
                ub = L.get(('badge', bd['name']), lambda: A.username_badge(bd['name']))
                s = 1.0 * popf(t, bd['t0'], 0.4)
                x, y = 360, bd['y']
                al = 1.0
                if bd.get('fade') and t > bd['fade']:
                    al = fout(t, bd['fade'], 0.25)
                if bd['fly'] and t > bd['fly'] and cs:
                    q = eio((t - bd['fly']) / 0.4)
                    sx, sy = self._shield_pos(cs)
                    x, y = 360 + (sx - 360) * q, bd['y'] + (sy - bd['y']) * q
                    s = 1.0 + (0.3 - 1.0) * q
                paste(fr, ub, x, y, s, al)
                if not bd['fly'] or t < bd['fly']:
                    for n in range(4):
                        ph = (t * 1.5 + n / 4) % 1
                        paste(fr, L.spk, x - 170 + n * 110, y - 60 + (n % 2) * 120, 0.6 * math.sin(ph * math.pi), math.sin(ph * math.pi) * al)
        # char transform bursts
        if tl.char:
            for (tt, form) in tl.char['forms'][1:]:
                if tt <= t < tt + 0.5 and cs:
                    q = (t - tt) / 0.5
                    cy = FEET - 210 * cs['sc']
                    paste(fr, L.ring, cs['x'], cy, 1 + q * 5, 1 - q)
                    for n in range(10):
                        a = n * 0.63
                        d = eoc(q) * 260
                        paste(fr, L.parts[(n * 3) % 8], cs['x'] + math.cos(a) * d, cy + math.sin(a) * d, 1.0, 1 - q)
        # horde text
        for hd in tl.horde:
            if hd['poof'] and hd['poof'] < t < hd['poof'] + 1.0:
                tu = hd['poof']
                tx = L.T(('comic', hd['text'], 52), hd['text'], 52, '#ffef6b', '#ff8a00', stroke=7, glow='#ff4fa3')
                paste(fr, tx, 540, 700, popf(t, tu + 0.05, 0.3), fout(t, tu + 0.75, 0.2), rot=6)
        # comics
        for cm in tl.comics:
            if cm['t0'] <= t < cm['t0'] + cm['dur']:
                tx = L.T(('comic', cm['text'], cm['size'], cm.get('top')), cm['text'], cm['size'], cm.get('top', '#ffef6b'),
                         cm.get('bot', '#ff8a00'), stroke=8, glow=cm.get('glow', '#ff4fa3'))
                if tx.width > 680:
                    tx = tx.resize((680, int(tx.height * 680 / tx.width)), A.LZ)
                paste(fr, tx, cm['x'], cm['y'], popf(t, cm['t0'], 0.3), fout(t, cm['t0'] + cm['dur'] - 0.25, 0.25), rot=cm['rot'])
        # ---- camera
        z, ccx, ccy = 1.0, 360, 640
        if tl.intro_end is not None and t < tl.intro_end + 0.7:
            zi = 1.42 + 0.06 * clamp(t / max(0.1, tl.intro_end))
            q = eio((t - (tl.intro_end - 0.15)) / 0.85)
            z = zi + (1.0 - zi) * q
            ccy = 372 + (640 - 372) * q
        if tl.push is not None and t > tl.push:
            q = eio((t - tl.push) / 1.2)
            z = 1 + 0.07 * q
            ccy = 640 - 150 * q
        shake = 0
        for tt, amp in tl.shakes:
            if tt <= t < tt + 0.4:
                shake = max(shake, amp * (1 - (t - tt) / 0.4))
        sx, sy = self.rnd.uniform(-shake, shake), self.rnd.uniform(-shake, shake)
        if z != 1.0 or shake:
            w_, h_ = W / z, H / z
            x0 = clamp(ccx - w_ / 2 + sx, -shake, W - w_ + shake)
            y0 = clamp(ccy - h_ / 2 + sy, -shake, H - h_ + shake)
            fr = fr.transform((W, H), Image.EXTENT, (x0, y0, x0 + w_, y0 + h_), Image.BILINEAR)
        # ---- UI
        self._ui(fr, t)
        out = fr.convert('RGB')
        if t < 0.35:
            out = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), out, clamp(t / 0.35))
        fl = 0
        for tt, a in tl.flashes:
            if tt - 0.05 <= t < tt + 0.35:
                fl = max(fl, a * (1 - (t - tt + 0.05) / 0.4))
        if fl > 0:
            out = Image.blend(out, Image.new('RGB', (W, H), (255, 255, 255)), clamp(fl))
        if t > tl.total - 0.35:
            out = Image.blend(out, Image.new('RGB', (W, H), (0, 0, 0)), clamp((t - (tl.total - 0.35)) / 0.35) * 0.0)
        return out

    def _shield_pos(self, cs):
        s = cs['sc']
        x0 = cs['x'] - 170 * s
        y0 = FEET - 450 * s
        return x0 + A.HERO_SHIELD[0] * s, y0 + A.HERO_SHIELD[1] * s

    def _char(self, fr, t, cs):
        L = self.L
        k, t0 = cs['form'], cs['ft']
        sc = cs['sc']
        if cs['first']:
            s = sc * popf(t, t0, 0.4)
        elif k == 'laser':
            s = sc
        else:
            s = sc * (0.55 + 0.45 * popf(t, t0, 0.4))
        bob = 4 * math.sin(t * 2.6) if k != 'sust' else 2 * math.sin(t * 1.5)
        x = cs['x']
        paste(fr, L.chars[k], x, FEET + bob, s, anchor='b')
        x0 = x - 170 * s
        y0 = FEET + bob - 450 * s
        if k == 'laser':
            tip = (x0 + 262 * s, y0 + 144 * s)
            Lq = eoc((t - t0) / 0.25)
            paste(fr, L.blade, tip[0], tip[1] + 10, s * (0.3 + 0.7 * Lq), anchor='b')
            for n in range(3):
                ph = (t * 1.7 + n / 3) % 1
                paste(fr, L.spk_c, tip[0] + (n - 1) * 40, tip[1] - 80 - n * 50, 0.5 * math.sin(ph * math.pi), math.sin(ph * math.pi))
        if k == 'sust' and self.tl.char.get('sweat'):
            paste(fr, L.sweat, x + 70 * s, y0 + 90 * s + 6 * ((t * 1.3) % 1), s, 1 - ((t * 1.3) % 1) * 0.6)
        if k == 'hero':
            if cs['shield']:
                shc = (x0 + A.HERO_SHIELD[0] * s, y0 + A.HERO_SHIELD[1] * s)
                paste(fr, L.shglow, shc[0], shc[1], s, 0.6 + 0.4 * math.sin(t * 6))
                nm = cs['shield']
                st = L.get(('shieldtxt', nm), lambda: _fit(A.fancy_text(nm, 17, '#ffffff', '#bfe9ff', stroke=3), 108))
                paste(fr, st, shc[0], shc[1], s / 1.15)
            for n in range(5):
                ph = (t * 1.1 + n / 5) % 1
                ang = n * 1.25
                paste(fr, L.spk_g, x + math.cos(ang) * 200, FEET - 260 * s + math.sin(ang) * 170, 0.55 * math.sin(ph * math.pi), math.sin(ph * math.pi))
        sub = cs['shield'] if k == 'hero' else None
        pl = L.get(('pill', cs['label'], sub), lambda: A.pill(cs['label'], sub))
        paste(fr, pl, x, y0 + 14, popf(t, t0 + 0.05, 0.35))

    def _supporters(self, fr, t, sp):
        L = self.L
        names = sp['names'] or []
        al = 1.0
        if sp.get('off') and t > sp['off']:
            al = fout(t, sp['off'], 0.35)
        if sp['layout'] == 'army':
            # finale: rows of supporters marching toward the open gate, many names
            n = max(12, min(40, len(names)))
            for idx in range(n):
                row, col = divmod(idx, 8)
                tt = sp['t0'] + idx * 0.04
                if t < tt:
                    continue
                march = (t - sp['t0']) * 18
                x = 55 + col * 87 + (row % 2) * 40
                y = 1100 - row * 70 - march * 0.0
                s = 1.25 - row * 0.12
                bob = 5 * abs(math.sin(t * 6 + idx))
                paste(fr, L.sup[idx % 10], x, y - bob, max(0.5, s) * popf(t, tt, 0.35), al, anchor='b')
                if idx < len(names):
                    paste(fr, self.tag(names[idx], 12), x, y - 122 * max(0.5, s) - 12 - bob, popf(t, tt, 0.35), al)
            return
        for idx, (x, y, s) in enumerate(self.SUPP_ROW):
            tt = sp['t0'] + idx * 0.07
            if t < tt:
                continue
            ps = popf(t, tt, 0.35)
            bob = 4 * abs(math.sin(t * 6 + idx))
            paste(fr, L.sup[idx % 10], x, y - bob, s * ps, al, anchor='b')
            nm = names[idx] if idx < len(names) else None
            if nm:
                paste(fr, self.tag(nm, 13), x, y - 122 * s - 14 - bob, ps * 0.95, al)

    def _ui(self, fr, t):
        L, tl = self.L, self.tl
        # chips
        left_y = 442
        for ch in tl.chips:
            if t < ch['t0']:
                continue
            a = fin(t, ch['t0'], 0.3)
            if ch['slot'] == 'key':
                v = tl.key_value(t)
                if v is None:
                    continue
                txt = f'{v}/{tl.key_total}'
                im = L.get(('kchip', txt), lambda: A.chip(txt, L.key, col='#ffd23f', sz=26))
                pop = 1.0
                for kp in tl.keypieces:
                    if kp['t0'] + 0.85 <= t < kp['t0'] + 1.2:
                        pop = 1 + 0.25 * (1 - (t - kp['t0'] - 0.85) / 0.35)
                paste(fr, im, 708 - im.width / 2, 442, pop, a)
            else:
                im = L.get(('chip', ch['text'], ch['col']), lambda: A.chip(ch['text'], None, col=ch['col'], sz=24))
                paste(fr, im, 12 + im.width / 2, left_y, 1.0, a)
                left_y += 50
        # counters
        for c in tl.counters:
            if c['t0'] - 0.05 <= t < c['t1'] + 0.3:
                n = int(c['frm'] + (c['to'] - c['frm']) * eoc((t - c['t0']) / c['dur'])) if t > c['t0'] else c['frm']
                al = fout(t, c['t1'], 0.3)
                s = f'{n:,}'
                bump = 1.0 + 0.08 * max(0, 1 - abs(t - c['t0'] - c['dur']) / 0.15)
                paste(fr, L.T(('n', s), s, 84, '#ffffff', '#ffc24a', stroke=7, glow='#ff8a00'), 360, c['y'], bump * popf(t, c['t0'] - 0.05, 0.3), al)
                paste(fr, L.T(('cl', c['label']), c['label'], 30, '#ff9ad5', '#ff3d9a', stroke=5, spacing=2), 360, c['y'] + 63, popf(t, c['t0'], 0.3), al)
        # reaction bar
        if tl.bar_t0 is not None and t > tl.bar_t0 - 0.05:
            yo = -150 * (1 - eoc((t - tl.bar_t0 + 0.05) / 0.4))
            ICX = [150, 290, 430, 570]
            for n in range(4):
                on = n in tl.presses and t >= tl.presses[n]
                sp = L.icon_on[n] if on else L.icon_off[n]
                s = 0.86
                if on:
                    s *= 1 + 0.35 * max(0, 1 - (t - tl.presses[n]) / 0.25)
                paste(fr, sp, ICX[n], 78 + yo, s)
                if on and t < tl.presses[n] + 0.45:
                    q = (t - tl.presses[n]) / 0.45
                    paste(fr, L.ring, ICX[n], 68 + yo, 0.8 + q * 1.0, 1 - q)
        # name grid
        for ng in tl.namegrid:
            if ng['t0'] <= t < ng['t1'] + 0.3:
                self._namegrid(fr, t, ng)
        # leaderboard
        for lb in tl.leaderboards:
            if lb['t0'] <= t < lb['t1'] + 0.3:
                im = L.get(('lb', tuple(tuple(r) for r in lb['rows']), lb['title']), lambda: A.leaderboard(lb['rows'], lb['title']))
                paste(fr, im, 360, 640, 1.0 * popf(t, lb['t0'], 0.45), fout(t, lb['t1'], 0.3))
        # credits roll
        for cr in tl.credits:
            if cr['t0'] <= t < cr['t1']:
                self._credits(fr, t, cr)
        # banners
        for b in tl.banners:
            if b['t0'] <= t < b['t1'] + 0.25:
                tx = L.T(('ban', b['text'], b['size'], b['bot']), b['text'], b['size'], b['top'], b['bot'], stroke=8, glow=b['glow'])
                if tx.width > 690:
                    tx = tx.resize((690, int(tx.height * 690 / tx.width)), A.LZ)
                pul = 1 + 0.05 * math.sin((t - b['t0']) * 6) if b['pulse'] else 1
                paste(fr, tx, 360, b['y'], popf(t, b['t0'], 0.4) * pul, fout(t, b['t1'], 0.25))
        # captions
        for c in self.chunks:
            if c['t'] <= t < c['end']:
                s = 0.86 + 0.14 * eob((t - c['t']) / 0.16)
                paste(fr, c['img'], 360, 1172, s)
                break

    def _namegrid(self, fr, t, ng):
        L = self.L
        names = ng['names'][:12]
        al = fout(t, ng['t1'], 0.3) * fin(t, ng['t0'], 0.2)
        dim = Image.new('RGBA', (W, H), (12, 4, 26, int(150 * al)))
        fr.alpha_composite(dim)
        title = L.T(('ngt', ng['title']), ng['title'], 46, '#ffffff', '#ffd23f', stroke=6, glow='#ff3d9a')
        paste(fr, title, 360, 300, popf(t, ng['t0'], 0.35), al)
        cols = 2 if len(names) > 4 else 1
        rows = math.ceil(len(names) / cols) if names else 0
        y0 = 390
        step = min(66, int(620 / max(1, rows)))
        for i, nm in enumerate(names):
            r, c = divmod(i, cols)
            x = 360 if cols == 1 else (190 + c * 340)
            y = y0 + r * step
            tt = ng['t0'] + 0.15 + i * 0.12
            im = L.get(('ngp', nm), lambda: _fit(A.username_badge(nm, 28), 330))
            paste(fr, im, x, y, popf(t, tt, 0.35) * 0.95, al)

    def _credits(self, fr, t, cr):
        L = self.L
        names = cr['names']
        dur = cr['t1'] - cr['t0']
        panel_top, panel_bot = 560, 1110
        layer = Image.new('RGBA', (W, panel_bot - panel_top))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle([40, 0, 680, panel_bot - panel_top - 1], radius=28, fill=(20, 8, 40, 190), outline=(255, 210, 63, 255), width=4)
        rows = [names[i:i + 2] for i in range(0, len(names), 2)]
        total_h = len(rows) * 44 + 120
        speed = max(40, (total_h - (panel_bot - panel_top) + 200) / max(1.0, dur - 0.5))
        off = (t - cr['t0']) * speed
        y = 30 - off
        if y > -60:
            d.text((360, y + 24), cr['title'], font=A.F(40), fill='#ffd23f', anchor='mm', stroke_width=4, stroke_fill=A.OL)
        y += 80
        f = A.F(26)
        for r in rows:
            if -40 < y < panel_bot - panel_top:
                for j, nm in enumerate(r):
                    d.text((200 + j * 320, y + 18), nm, font=f, fill='white', anchor='mm')
            y += 44
        mask = Image.new('L', layer.size, 255)
        layer2 = Image.new('RGBA', layer.size)
        layer2.alpha_composite(layer)
        paste(fr, layer2, 360, (panel_top + panel_bot) / 2, 1.0, fin(t, cr['t0'], 0.4))


def _fade(im, a):
    arr = np.array(im)
    arr[..., 3] = (arr[..., 3].astype(np.uint16) * int(a * 256) >> 8).astype(np.uint8)
    return Image.fromarray(arr)


def _fit(im, maxw):
    if im.width <= maxw:
        return im
    return im.resize((maxw, int(im.height * maxw / im.width)), A.LZ)
