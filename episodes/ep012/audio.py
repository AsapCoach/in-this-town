import numpy as np, math, wave
from scipy.signal import lfilter, butter, sosfilt

SR = 44100
DUR = 77.14
N = int(SR * DUR)
rng = np.random.default_rng(7)

def tt(d): return np.arange(int(SR * d)) / SR
def env_ad(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def lp(x, fc, order=2):
    return sosfilt(butter(order, fc / (SR / 2), 'low', output='sos'), x)
def hp(x, fc, order=2):
    return sosfilt(butter(order, fc / (SR / 2), 'high', output='sos'), x)
def bp(x, lo, hi):
    return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)
def midi(m): return 440 * 2 ** ((m - 69) / 12)

music = np.zeros(N); sfx = np.zeros(N)
def add(buf, t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[: N - i]; buf[i:i + len(x)] += x * g

# ---------------- instruments ----------------
def pluck(f, d=0.45, bright=1.0):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.08) + 0.15 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t / 0.05)
    return x * env_ad(len(t), 0.003, d * 0.35)

def bassn(f, d=0.25):
    t = tt(d)
    ph = (f * t) % 1
    x = 2 * np.abs(2 * ph - 1) - 1  # triangle
    return lp(x, 900) * env_ad(len(t), 0.004, d * 0.8) * (t < d * 0.9)

def kick():
    t = tt(0.35); f = 50 + 120 * np.exp(-t / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)

def clap():
    t = tt(0.2); n = rng.standard_normal(len(t))
    e = np.exp(-t / 0.05) + 0.6 * np.exp(-((t - 0.012) % 0.011) / 0.003) * (t < 0.035)
    return bp(n, 900, 4000) * e

def hat(d=0.05):
    t = tt(d); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / 0.015)

FORM = [(700, 120, 1.0), (1150, 160, 0.7), (2500, 300, 0.45), (3400, 400, 0.25)]
def kazoo_note(f0, d, vib=5.5, bend=0.0, amp_env=None, nasal=1.0):
    t = tt(d)
    f = f0 * (1 + 0.012 * np.sin(2 * np.pi * vib * t)) * (1 + bend * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros(len(t))
    fm = f0 * (1 + bend * 0.5)
    for k in range(1, 50):
        fk = k * fm
        if fk > 9000: break
        g = sum(a * math.exp(-((fk - c) / w) ** 2) for c, w, a in FORM) * nasal + 0.25 / k
        x += g * np.sin(k * ph) / k ** 0.3
    buzz = bp(rng.standard_normal(len(t)), 1500, 5000) * 0.25 * (0.5 + 0.5 * np.sin(ph))
    x = x / (np.max(np.abs(x)) + 1e-9) + buzz
    e = amp_env if amp_env is not None else np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05).clip(0, 1)
    return x * e

def honk(f0=330, d=0.45):
    return kazoo_note(f0, d, vib=7, bend=0.06) * 0.9

def chord_tones(root):
    return {'C': [60, 64, 67], 'G': [55, 59, 62], 'Am': [57, 60, 64], 'F': [53, 57, 60], 'Dm': [50, 53, 57], 'E': [52, 56, 59]}[root]

BPM = 116; BEAT = 60 / BPM; BAR = 4 * BEAT
PROG = ['C', 'G', 'Am', 'F']
ARP = [0, 1, 2, 1, 2, 0, 1, 2]

def music_segment(t0, t1, energy=1.0, swing_start=0.0):
    """place upbeat music aligned to global beat grid between t0..t1"""
    b0 = math.ceil(t0 / (BEAT / 2)); b1 = int(t1 / (BEAT / 2))
    for s in range(b0, b1):
        t = s * BEAT / 2
        bar = int(t / BAR); ch = PROG[bar % 4]; tones = chord_tones(ch)
        step = s % 8
        add(music, t, pluck(midi(tones[ARP[step]] + 12), 0.35), 0.18 * energy)
        if step % 2 == 0:
            add(music, t, bassn(midi(tones[0] - 12), BEAT * 0.45), 0.42 * energy)
        if step in (0, 4):
            add(music, t, kick(), 0.55 * energy)
        if step in (2, 6):
            add(music, t, clap(), 0.22 * energy)
        add(music, t, hat(), (0.06 if step % 2 else 0.1) * energy)
        if step == 0 and energy > 0.8:
            # pad
            d = BAR
            tp = tt(d)
            pad = sum(np.sin(2 * np.pi * midi(m) * tp) + 0.3 * np.sin(2 * np.pi * midi(m) * 2.003 * tp) for m in tones)
            add(music, t, pad * np.minimum(1, tp / 0.3) * np.minimum(1, (d - tp) / 0.3), 0.025 * energy)

# ---------------- music timeline ----------------
def drone(t0, t1):
    t = tt(t1 - t0)
    x = sum(np.sin(2 * np.pi * f * t) for f in (midi(45), midi(52) * 1.003)) * 0.5
    return x * np.minimum(1, t / 0.5) * np.minimum(1, (t1 - t0 - t) / 0.5)
music_segment(0.0, 28.6, 0.9)
music_segment(28.7, 32.5, 0.45)                     # holding it in
add(music, 33.9, drone(33.9, 39.0), 0.14)           # Mayor Hush arrives
music_segment(39.1, 47.3, 0.55)
add(music, 50.1, drone(50.1, 51.1), 0.08)           # Papa frita! (music out)
music_segment(52.5, 73.8, 1.05)                     # laughing / hair party
music_segment(73.85, 77.14, 0.8)

def whoosh(d=0.45, up=True):
    t = tt(d); n = rng.standard_normal(len(t))
    e = np.sin(np.pi * t / d) ** 2
    return bp(n, 400, 3000) * e

def pop():
    t = tt(0.12); f = 900 * np.exp(-t / 0.03) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03)

def boing(f0=180, d=0.5):
    t = tt(d); f = f0 * (1 + 0.5 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.2)) * (1 + 1.2 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2)

def chime(base=1046):
    out = np.zeros(int(SR * 1.2))
    for i, m in enumerate([0, 4, 7, 12]):
        x = pluck(base * 2 ** (m / 12), 0.9, 0.3); s = int(i * 0.06 * SR)
        out[s:s + len(x)] += x[: len(out) - s]
    return out

def power_chord():
    t = tt(1.0); x = np.zeros(len(t))
    for m in (40, 47, 52):
        f = midi(m); x += ((f * t) % 1 * 2 - 1)
    x = np.tanh(lp(x, 2500) * 4) * np.exp(-t / 0.5)
    return x

def violin_swell():
    t = tt(1.0); f = midi(76) * (1 + 0.006 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 12))
    return lp(x, 4000) * np.sin(np.pi * t / 1.0) ** 1.5

def sad_kazoo():
    parts = [kazoo_note(midi(m), d, vib=6) for m, d in ((67, 0.3), (66, 0.3), (65, 0.3), (64, 0.9))]
    parts[-1] *= 1
    out = np.concatenate([p for p in parts])
    # final note droops in pitch
    return out

def splat():
    t = tt(0.3); n = rng.standard_normal(len(t))
    return lp(n, 1200) * np.exp(-t / 0.06) + 0.6 * np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.05)

def scratch():
    t = tt(0.35); f = 600 * np.sin(np.pi * t / 0.35) + 150
    return np.tanh(3 * bp(rng.standard_normal(len(t)), 300, 3000) * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 0.35)

def thud(d=0.9, f0=70):
    t = tt(d); f = f0 * (1 + 2 * np.exp(-t / 0.05))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.3) + 0.5 * lp(rng.standard_normal(len(t)), 400) * np.exp(-t / 0.15)

def boom():
    t = tt(2.5)
    x = lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.5) * 1.2
    x += np.sin(2 * np.pi * np.cumsum(45 * (1 + 3 * np.exp(-t / 0.08))) / SR) * np.exp(-t / 0.6)
    return np.tanh(x * 1.5)

def zap():
    t = tt(0.6); f = 1800 * np.exp(-t / 0.15) + 200
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.4
    return lp(x, 5000) * np.exp(-t / 0.25)

def suck():
    t = tt(0.6); f = 200 + 1400 * (t / 0.6) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.6) * 0.6 + bp(rng.standard_normal(len(t)), 600, 3000) * (t / 0.6) * 0.5

def rumble(d):
    t = tt(d); x = lp(rng.standard_normal(len(t)), 160) * 3
    x *= (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t)); return x * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.2)

def sputter(d=1.4):
    t = tt(d); x = np.zeros(len(t))
    for k in range(9):
        s = int((k * 0.15 + rng.random() * 0.05) * SR)
        b = thud(0.15, 90 + rng.random() * 60) * 0.7 + bp(rng.standard_normal(int(0.15 * SR)), 300, 2000) * np.exp(-np.arange(int(0.15 * SR)) / SR / 0.04)
        x[s:s + len(b)] += b[: len(x) - s]
    return x

def riser(d):
    t = tt(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t))
    seg = 2048
    for i in range(0, len(t), seg):
        k = i / len(t); fc = 300 + 7000 * k ** 2
        out[i:i + seg] = bp(n[i:i + seg], fc * 0.7, min(fc * 1.4, 20000))
    f = 150 * 2 ** (3 * t / d)
    return out * (t / d) ** 1.5 * 0.8 + 0.3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d)

def cheer(d=2.4):
    t = tt(d); x = bp(rng.standard_normal(len(t)), 500, 3500) * 0.5
    x *= (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * t))) * np.minimum(1, t / 0.15) * np.exp(-t / 1.4)
    for k in range(18):
        c = clap() * 0.5; s = int(rng.random() * (d - 0.3) * SR)
        x[s:s + len(c)] += c
    return x

def creak(d=1.6):
    t = tt(d); f = 70 + 30 * np.sin(2 * np.pi * 0.6 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    pulses = (np.sin(ph) > 0.97).astype(float)
    return lp(bp(pulses + 0.1 * rng.standard_normal(len(t)), 300, 2500), 2500) * np.sin(np.pi * t / d) * 3

def tapestop():
    t = tt(0.7); f = 220 * (1 - t / 0.7) ** 2 + 20
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / 0.7) * 0.6


def inflate(d=0.35):
    t = tt(d); f = 250 + 900 * (t / d) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.6 + bp(rng.standard_normal(len(t)), 800, 4000) * 0.2 * np.sin(np.pi * t / d)

def bang():
    t = tt(0.25); n = rng.standard_normal(len(t))
    return np.tanh(3 * (hp(n, 600) * np.exp(-t / 0.02) + 0.5 * np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.04)))

def shrink_snd(d=0.45):
    t = tt(d); f = 900 * np.exp(-t / 0.12) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.7 + bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t / 0.05) * 0.3

def grow_snd(d=0.7):
    t = tt(d); f = 200 + 1000 * (t / d) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.7

def gasp(d=0.9):
    t = tt(d); x = bp(rng.standard_normal(len(t)), 700, 3000)
    return x * np.minimum(1, t / 0.05) * np.exp(-t / 0.35)


def yawn_snd(d=1.2, f0=260):
    t = tt(d); f = f0 * (1 + 0.5 * np.sin(np.pi * t / d)) * (1 - 0.35 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 8))
    x = bp(x, 200, 2500) + 0.3 * bp(rng.standard_normal(len(t)), 500, 2500)
    return x * np.sin(np.pi * t / d) ** 1.2

def snore(d=1.0):
    t = tt(d); x = lp(rng.standard_normal(len(t)), 300) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return x * np.sin(np.pi * t / d) * 2

def tick():
    t = tt(0.08); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.01) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.015)

def bell(d=2.5):
    t = tt(d); x = np.zeros(len(t))
    for f in (1800, 2400, 3100):
        x += np.sin(2 * np.pi * f * t)
    return x * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 16 * t))) * np.minimum(1, (d - t) / 0.1) * 0.3

def jingle(t0, g=0.25):
    for i, m in enumerate([76, 79, 84, 88]):
        add(sfx, t0 + i * 0.07, pluck(midi(m) * 1.002, 0.6, 0.3), g)

def opera(d=1.6, f0=1150):
    t = tt(d)
    f = f0 * (1 + 0.03 * np.sin(2 * np.pi * 6.0 * t)) * (1 + 0.25 * np.minimum(1, t / 0.3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    return x * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.3)

def crunch(d=0.18):
    t = tt(d); n = rng.standard_normal(len(t))
    g = (rng.random(len(t)) < 0.08).astype(float)
    x = bp(n * (0.4 + g * 2.5), 1200, 6000) * np.exp(-t / 0.06)
    return x

def sniff(d=0.22):
    t = tt(d); return bp(rng.standard_normal(len(t)), 2000, 7000) * np.sin(np.pi * t / d) * 0.7

def color_pop(f=1318):
    return chime(f) * 0.6 + pop() * 0.0 if False else chime(f)

def sneeze_snd(d=0.55):
    t = tt(d); n = rng.standard_normal(len(t))
    burst = bp(n, 1500, 7000) * np.exp(-t / 0.12) * np.minimum(1, t / 0.01)
    f = 420 * np.exp(-t / 0.15) + 180
    return burst * 1.2 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.1)

def squeak(f0=1800, d=0.18):
    t = tt(d); f = f0 * (1 + 0.4 * np.sin(np.pi * t / d))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)

def shutter():
    return tick() * 0.8 + np.concatenate([np.zeros(int(0.06 * SR)), tick()]) [: int(0.14 * SR)] * 0.6 if False else np.concatenate([tick(), np.zeros(int(0.05 * SR)), tick()])

def swap(t0):
    add(sfx, t0, sneeze_snd(), 0.8); add(sfx, t0 + 0.05, boom(), 0.25); add(sfx, t0 + 0.1, whoosh(0.5), 0.4)

def bloop(k=1.0):
    g = grow_snd(0.3 + 0.1 * k) * 0.8; p = np.concatenate([np.zeros(int(0.22 * SR)), pop()]) * 0.9
    out = np.zeros(max(len(g), len(p))); out[:len(g)] += g; out[:len(p)] += p
    return out



def jingle_x(_): return np.zeros(10)
def puff_snd(): return np.zeros(10)
def snipsnd():
    return np.concatenate([tick() * 0.9, np.zeros(int(0.03 * SR)), tick() * 0.6])

def laugh_snd(d=1.2, f0=300, seed=0):
    t = tt(d); x = np.zeros(len(t))
    r = np.random.default_rng(seed)
    for k in range(int(d / 0.14)):
        s = int(k * 0.14 * SR); n = int(0.1 * SR)
        f = f0 * (1 + 0.1 * r.random())
        tk = np.arange(n) / SR
        seg = sum(np.sin(2 * np.pi * f * m * tk) / m for m in range(1, 6)) * np.sin(np.pi * tk / 0.1)
        x[s:s + n] += seg[: len(x) - s]
    return bp(x, 200, 3000) * np.exp(-t / (d * 0.8))

def fwoop(d=0.5):
    t = tt(d); f = 180 + 1600 * (t / d) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.7 + whoosh(d) * 0.5

S = []
SNIPS = [8.93, 9.25, 9.58, 27.55, 27.88, 28.20, 69.59, 69.93, 70.27] + [56.3 + 0.2 * i for i in range(7)]
for a in SNIPS: S += [(a, snipsnd(), 0.5)]
S += [(0.05, riser(0.6), 0.12), (0.4, laugh_snd(1.6, 340, 1), 0.3), (0.6, grow_snd(1.5), 0.25), (2.34, pop(), 0.35)]
S += [(3.08, laugh_snd(0.5, 520, 2), 0.25), (3.55, grow_snd(0.3), 0.2), (3.8, pop(), 0.3)]
S += [(4.72, laugh_snd(1.2, 200, 3), 0.4), (4.8, fwoop(0.5), 0.35), (6.03, boing(200, 0.4), 0.3)]
S += [(6.5, whoosh(0.4), 0.2), (8.6, whoosh(0.3), 0.15)]
S += [(12.1, pop(), 0.3), (12.77, chime(1568), 0.25), (12.77, tick(), 0.4)]
S += [(13.3, tick(), 0.3), (13.6, tick(), 0.3), (13.9, tick(), 0.3), (14.91, chime(1046), 0.2)]
S += [(16.7, boing(260, 0.4), 0.25), (17.2, squeak(1700, 0.15), 0.25), (17.93, splat(), 0.35), (18.0, inflate(0.35), 0.2)]
S += [(18.7, pop(), 0.3), (20.15, chime(2093), 0.25), (21.31, jingle_x(0), 0.0)]
S += [(21.2, pop(), 0.3)]
S += [(22.1, laugh_snd(0.5, 420, 4), 0.35), (22.54, fwoop(0.6), 0.5), (24.15, thud(0.4, 110), 0.4), (24.2, bang(), 0.2)]
S += [(25.54, honk(300, 0.3), 0.2), (26.6, grow_snd(0.4), 0.3), (26.9, power_chord(), 0.15)]
S += [(29.4, squeak(900, 0.25), 0.2), (31.3, pop(), 0.3), (31.48, sad_kazoo(), 0.15), (31.86, pop(), 0.25)]
S += [(33.9, bang(), 0.5), (33.92, thud(0.8, 60), 0.45), (34.23, boom(), 0.3), (34.3, power_chord(), 0.25)]
S += [(35.58, thud(0.3, 90), 0.3), (37.62, tick(), 0.35), (37.62, chime(1318), 0.15)]
S += [(40.0, whoosh(0.4), 0.3), (40.28, pop(), 0.3), (41.27, chime(2637), 0.35), (41.3, chime(3136), 0.2)]
S += [(42.0, whoosh(0.4), 0.15), (42.6, creak(0.6), 0.3)]
S += [(44.8, chime(2093), 0.2), (45.5, boing(300, 0.4), 0.3), (45.75, scratch(), 0.15), (45.9, whoosh(1.2), 0.25)]
S += [(47.97, sneeze_snd(), 0.6), (48.0, splat(), 0.45), (48.1, puff_snd(), 0.0)]
S += [(50.16, squeak(2400, 0.3), 0.5), (50.16, boom(), 0.3), (50.25, cheer(0.8), 0.15)]
S += [(52.3, riser(0.3), 0.2), (52.58, boom(), 0.45), (52.6, laugh_snd(2.2, 260, 5), 0.45), (52.7, laugh_snd(2.0, 380, 6), 0.35), (52.65, fwoop(0.7), 0.4)]
S += [(53.78, grow_snd(0.6), 0.3), (54.82, whoosh(0.6), 0.3), (55.46, fwoop(0.6), 0.3)]
S += [(58.25, laugh_snd(1.0, 230, 7), 0.4), (58.3, fwoop(0.5), 0.35)]
S += [(60.0, laugh_snd(1.4, 180, 8), 0.45), (60.3, grow_snd(0.9), 0.3), (61.0, violin_swell(), 0.25)]
S += [(63.34, chime(1760), 0.3), (64.2, whoosh(0.5), 0.25), (64.49, chime(2093), 0.2)]
S += [(65.63, tick(), 0.5), (65.66, chime(1568), 0.3), (65.75, pop(), 0.25)]
S += [(67.14, tick(), 0.5), (67.17, sad_kazoo(), 0.25), (69.26, boing(150, 0.5), 0.3)]
S += [(71.0, whoosh(0.4), 0.15), (71.66, thud(0.2, 140), 0.3), (71.7, chime(1318), 0.2)]
S += [(72.36, pop(), 0.25), (73.9, cheer(2.6), 0.3), (73.95, laugh_snd(2.0, 300, 9), 0.25)]
jingle(21.31, 0.3)
for t0, x, g in S:
    add(sfx, t0, x, g)

def norm(x, peak):
    return x / (np.max(np.abs(x)) + 1e-9) * peak

music = norm(music, 0.5)
mix = music * 0.72 + norm(sfx, 0.75)
mix = np.tanh(mix * 1.1) / 1.1
st = np.stack([mix, mix], 1)
# slight stereo width on music via tiny delay
d = int(0.012 * SR)
st[d:, 1] = mix[:-d] * 0.15 + mix[d:] * 0.85
st = norm(st, 0.89)
import os
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'bed.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', st.shape[0] / SR)
