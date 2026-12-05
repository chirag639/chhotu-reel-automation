"""Background music + sound effects synthesised with numpy (no licensed audio), mixed under the voice."""
import subprocess, wave
import numpy as np
from scipy.signal import lfilter, butter

SR = 44100


def _rng(seed):
    return np.random.default_rng(seed)


def lp(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), 'low')
    return lfilter(b, a, x)


def hp(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), 'high')
    return lfilter(b, a, x)


def bp(x, f1, f2):
    b, a = butter(2, [f1 / (SR / 2), f2 / (SR / 2)], 'band')
    return lfilter(b, a, x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(d, a=0.005, dec=0.2):
    t = tt(d)
    return np.minimum(1, t / a) * np.exp(-t / dec)


def nf(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, d, det=0.0):
    t = tt(d)
    return 2 * ((t * f * (1 + det)) % 1) - 1


def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0:
        x = x[-i:]
        i = 0
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i] * g


PROGS = [[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],   # Am F C G
         [[50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 49, 52]],   # Dm Bb C A
         [[52, 55, 59], [48, 52, 55], [50, 54, 57], [47, 50, 54]],   # Em C D Bm
         [[55, 58, 62], [51, 55, 58], [53, 57, 60], [50, 53, 57]]]   # Gm Eb F Dm


def music(total, up, seed=0):
    rng = _rng(seed)
    N = int(total * SR) + SR
    mus = np.zeros(N)
    BPM = [100, 104, 96, 108][seed % 4]
    CH = PROGS[seed % len(PROGS)]
    beat = 60 / BPM
    bar = beat * 4
    nb = int(total / bar) + 2

    t = tt(0.4)
    f = 45 + 110 * np.exp(-t / 0.04)
    K = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    C = bp(rng.standard_normal(int(0.2 * SR)), 900, 3000) * env(0.2, 0.001, 0.06) * 2.5
    Hh = hp(rng.standard_normal(int(0.25 * SR)), 7000) * env(0.25, 0.001, 0.025)
    Ho = hp(rng.standard_normal(int(0.25 * SR)), 7000) * env(0.25, 0.001, 0.09)
    for b in range(nb):
        t0 = b * bar
        ch = CH[b % 4]
        d = bar + 0.3
        pad = np.zeros(int(d * SR))
        for m in ch + [ch[0] + 12]:
            for det in (-0.004, 0, 0.005):
                pad += saw(nf(m), d, det)
        tp = tt(d)
        pe = np.minimum(1, tp / 0.4) * np.minimum(1, (d - tp) / 0.3)
        add(mus, lp(pad, 1400 if t0 >= up else 900) * pe * 0.035, t0)
        if t0 < up - 0.01:
            for k in range(4):
                add(mus, K, t0 + k * beat, 0.35 if k % 2 == 0 else 0.18)
                add(mus, Hh, t0 + k * beat + beat / 2, 0.08)
        else:
            for k in range(4):
                add(mus, K, t0 + k * beat, 0.75)
                if k in (1, 3):
                    add(mus, C, t0 + k * beat, 0.32)
                add(mus, Hh, t0 + k * beat, 0.12)
                add(mus, Ho, t0 + k * beat + beat / 2, 0.14)
            for k in range(8):
                bn = lp(saw(nf(ch[0] - 24), beat / 2 * 0.9), 500) * env(beat / 2 * 0.9, 0.005, 0.25) * 0.35
                add(mus, bn, t0 + k * beat / 2)
            arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
            for k in range(16):
                m = arp[k % 4] + (12 if k % 8 >= 6 else 0)
                tri = 2 * np.abs(saw(nf(m), 0.25)) - 1
                add(mus, tri * env(0.25, 0.002, 0.07) * 0.07, t0 + k * beat / 4)
    s = int(max(0, total - 1.2) * SR)
    mus[s:] *= np.linspace(1, 0, len(mus) - s)
    r = tt(1.0)
    add(mus, hp(rng.standard_normal(len(r)), 2000) * (r / 1.0) ** 2 * 0.15, up - 1.0)
    return mus


class FX:
    def __init__(self, seed=1):
        self.rng = _rng(seed)

    def noise(self, n):
        return self.rng.standard_normal(n)

    def whoosh(self, d=0.5):
        n = self.noise(int(d * SR))
        t = tt(d)
        out = np.zeros_like(n)
        for s in range(0, len(n), 2048):
            q = s / len(n)
            f = 300 + 3500 * np.sin(np.pi * q) ** 2
            seg = n[s:s + 2048]
            if len(seg) > 20:
                out[s:s + 2048] = bp(seg, max(80, f * 0.6), min(20000, f * 1.4))
        return out * np.sin(np.pi * t / d) ** 1.5 * 1.2

    def pop(self):
        t = tt(0.12)
        f = 900 * np.exp(-t / 0.03) + 250
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.12, 0.002, 0.05) * 0.8

    def ding(self):
        t = tt(0.8)
        return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2352 * t) + 0.25 * np.sin(2 * np.pi * 3136 * t)) * env(0.8, 0.002, 0.25) * 0.35

    def click(self):
        p = self.pop() * 0.5
        n = int(0.03 * SR)
        p[:n] += hp(self.noise(n), 2000) * env(0.03, 0.0005, 0.006) * 1.2
        return p

    def boom(self):
        t = tt(1.4)
        f = 30 + 90 * np.exp(-t / 0.12)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5)
        return (s + lp(self.noise(len(t)), 600) * np.exp(-t / 0.25) * 2) * 0.9

    def impact(self):
        t = tt(0.7)
        f = 40 + 120 * np.exp(-t / 0.05)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25)
        nz = bp(self.noise(len(t)), 300, 4000) * np.exp(-t / 0.06)
        sh = sum(np.sin(2 * np.pi * f2 * t) for f2 in (1760, 2217, 2637)) * np.exp(-t / 0.3) * 0.08
        return s * 0.8 + nz * 0.5 + sh

    def riser(self, d=0.6):
        t = tt(d)
        f = 200 + 1400 * (t / d) ** 2
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 1.5 * 0.15 + hp(self.noise(len(t)), 3000) * (t / d) ** 2 * 0.12

    def boing(self):
        t = tt(0.5)
        f = 220 + 80 * np.sin(2 * np.pi * 12 * t) * np.exp(-t / 0.2)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.5, 0.005, 0.2) * 0.5

    def sparkle(self):
        out = np.zeros(int(0.9 * SR))
        for k, m in enumerate([84, 88, 91, 96, 100]):
            x = np.sin(2 * np.pi * nf(m) * tt(0.4)) * env(0.4, 0.002, 0.12) * 0.18
            i = int(k * 0.07 * SR)
            out[i:i + len(x)] += x
        return out

    def counter(self):
        out = np.zeros(int(1.0 * SR))
        for k in range(18):
            x = self.click() * 0.35
            i = int(0.9 * (1 - (1 - k / 18) ** 2) * SR)
            n = min(len(x), len(out) - i)
            out[i:i + n] += x[:n]
        return out

    def pops(self):
        out = np.zeros(int(0.7 * SR))
        for k in range(8):
            x = self.pop() * 0.6
            i = int(k * 0.05 * SR)
            out[i:i + len(x)] += x
        return out

    def poof(self):
        t = tt(0.6)
        return bp(self.noise(len(t)), 500, 5000) * env(0.6, 0.01, 0.15) * 0.9

    def swoosh(self):
        return self.whoosh(0.3) * 1.2

    def saber(self):
        t = tt(1.0)
        hum = (np.sin(2 * np.pi * 95 * t) + 0.5 * np.sin(2 * np.pi * 190 * t + np.sin(2 * np.pi * 3 * t))) * np.minimum(1, t / 0.05) * np.exp(-t / 0.5) * 0.4
        ig = np.sin(2 * np.pi * np.cumsum(300 + 900 * np.exp(-t / 0.1)) / SR) * np.exp(-t / 0.12) * 0.3
        return hum + ig

    def clink(self):
        t = tt(0.6)
        return sum(np.sin(2 * np.pi * f * t) for f in (2400, 3600, 5100)) * env(0.6, 0.001, 0.12) * 0.15

    def rumble(self):
        t = tt(1.6)
        return lp(self.noise(len(t)), 120) * np.sin(np.pi * t / 1.6) * 2.0

    def crowd(self):
        t = tt(2.0)
        x = bp(self.noise(len(t)), 300, 2500) * np.sin(np.pi * t / 2.0) ** 0.7 * 0.6
        for k in range(10):
            f = self.rng.uniform(250, 500)
            s = self.rng.uniform(0, 1.2)
            t2 = tt(0.5)
            y = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * t2)) / SR) * np.sin(np.pi * t2 / 0.5) * 0.05
            i = int(s * SR)
            x[i:i + len(y)] += y
        return x

    def firework(self):
        t = tt(1.0)
        launch = np.zeros(len(t))
        bang = lp(self.noise(len(t)), 2500) * np.exp(-t / 0.12) * 1.2
        crack = np.zeros(len(t))
        for k in range(25):
            i = int(self.rng.uniform(0.1, 0.9) * SR)
            n = int(0.01 * SR)
            crack[i:i + n] += hp(self.noise(n), 3000) * 0.4
        return bang + crack

    def get(self, name):
        fn = getattr(self, name, None)
        return fn() if fn else None


def decode(path, dur, sr=SR):
    af = ('highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,'
          'equalizer=f=3200:t=q:w=1:g=3,equalizer=f=180:t=q:w=1:g=2,afade=t=out:st=%f:d=0.08' % max(0, dur - 0.08))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-t', str(dur), '-af', af, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def mix(out_wav, total, clips, sfx, music_up, seed=0):
    """clips: list of (path, start, dur); sfx: list of (t, name, gain)."""
    N = int(total * SR) + SR
    voc = np.zeros(N)
    for p, st, d in clips:
        add(voc, decode(p, d), st)
    a = np.abs(voc)
    k = int(0.25 * SR)
    sm = np.convolve(a, np.ones(k) / k, 'same')
    act = np.clip(sm / 0.02, 0, 1)
    duck = 1 - 0.55 * act
    mus = music(total, music_up, seed)
    fx = FX(seed + 1)
    sb = np.zeros(N)
    for t0, name, g in sfx:
        x = fx.get(name)
        if x is None:
            continue
        add(sb, x, t0 - (0.55 if name == 'riser' else 0), g * 0.55)
    m = voc + mus * duck * 0.55 + sb * (1 - 0.35 * act)
    m = m[:int(total * SR)]
    m /= max(1e-6, np.max(np.abs(m))) / 0.9
    st = np.stack([m, m], 1)
    with wave.open(out_wav, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    return out_wav
