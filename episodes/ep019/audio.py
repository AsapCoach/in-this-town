import numpy as np, math, wave
from scipy.signal import lfilter, butter, sosfilt

SR = 44100
DUR = 68.34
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

BPM = 124; BEAT = 60 / BPM; BAR = 4 * BEAT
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


def dribble_snd():
    t = tt(0.18); f = 95 * (1 + 1.5 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) + 0.4 * bp(rng.standard_normal(len(t)), 300, 1800) * np.exp(-t / 0.015)

def chant(d=0.7):
    t = tt(d); x = bp(rng.standard_normal(len(t)), 250, 1800) * 0.6
    f = 180 * (1 + 0.05 * np.sin(2 * np.pi * 5 * t))
    x += sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6)) * 0.4
    return x * np.minimum(1, t / 0.03) * np.exp(-t / 0.25)

def dribbles(t0, t1, per=0.42, g=0.35):
    out = []; k = t0
    while k < t1: out.append((k, dribble_snd(), g)); k += per
    return out

def boings(t0, t1, per, f0=200, g=0.18):
    out = []; k = t0
    while k < t1: out.append((k, boing(f0 + 40 * ((k * 7) % 3), 0.35), g)); k += per
    return out


import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import WORDS
def at(word, after=0.0):
    w0 = word.lower().strip('.,!?"\'')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.lower().strip('.,!?"\'').startswith(w0): return a
    return after

def flutter(d=0.6, rate=18):
    t = tt(d); n = bp(rng.standard_normal(len(t)), 300, 2500)
    return n * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t))) * np.sin(np.pi * t / d)
def wind(d):
    t = tt(d); n = rng.standard_normal(len(t))
    x = bp(n, 200, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t)) + 0.4 * bp(n, 1500, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t + 1))
    return x * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.2).clip(0, 1)
def roll_snd(d=1.0):
    t = tt(d); n = bp(rng.standard_normal(len(t)), 80, 600)
    return n * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1).clip(0, 1)
def bark():
    t = tt(0.18); f = 520 * np.exp(-t / 0.08) + 250
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * bp(rng.standard_normal(len(t)), 600, 2500)) * np.exp(-t / 0.06)
def meow():
    t = tt(0.5); f = 600 + 300 * np.sin(np.pi * t / 0.5)
    return sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3)) * np.sin(np.pi * t / 0.5) * 0.5
def tweet():
    t = tt(0.15); f = 2800 + 1200 * np.sin(2 * np.pi * 20 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.15)
def slam():
    a = thud(0.6, 60); b = bang(); n = max(len(a), len(b)); x = np.zeros(n); x[:len(a)] += a; x[:len(b)] += 0.6 * b
    return x
def clang():
    t = tt(0.8); x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((420, 0.3), (1130, 0.2), (2210, 0.12), (3150, 0.08)))
    th = thud(0.4, 90); x = x * 0.4; x[:len(th)] += th[:len(x)] * 0.6
    return x

def ding(f=1568):
    return chime(f) * 0.8
def motif(): return ding(1760)
def tromb():
    parts = [kazoo_note(midi(m), d, vib=6) for m, d in ((60, 0.25), (59, 0.25), (58, 0.25), (57, 0.8))]
    return np.concatenate(parts)
def offsnd():
    t = tt(0.5); f = 400 * np.exp(-t / 0.12) + 60
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.8 + 0.3 * zap()[: len(t)]
def shimmer(d=2.5):
    out = np.zeros(int(SR * d))
    for i in range(int(d / 0.08)):
        x = pluck(midi(84 + [0, 4, 7, 11, 12, 16][i % 6]), 0.5, 0.2); s = int(i * 0.08 * SR)
        out[s:s + len(x)] += x[: len(out) - s] * (1 - i * 0.08 / d)
    return out


# ======================= Episode 18 cues (word times from WORDS)
def wsp_snd(d=0.6):
    t = tt(d); n = bp(rng.standard_normal(len(t)), 2500, 7000)
    return n * np.sin(np.pi * t / d) ** 2 * 0.6
def motif(): return chime(1568) * 0.8 + 0.3 * np.pad(chime(2093), (0, 0))[: len(chime(1568))]
def rattle(d=1.0):
    out = np.zeros(int(SR * d))
    for i in range(int(d / 0.09)):
        x = thud(0.12, 120 + 20 * (i % 3)); s = int(i * 0.09 * SR); out[s:s + len(x)] += x[: len(out) - s]
    return out
def patter(t0, t1, g=0.12, seed=1):
    r = np.random.default_rng(seed); out = []
    t = t0
    while t < t1:
        out.append((t, crunch(0.12), g * (0.6 + 0.4 * r.random()))); t += 0.08 + 0.12 * r.random()
    return out
def hooves(t0, n=6, per=0.25, g=0.5):
    return [(t0 + per * i, thud(0.25, 90 + 10 * (i % 2)), g) for i in range(n)] + [(t0 + per * i + 0.08, thud(0.2, 120), g * 0.6) for i in range(n)]

# ======================= Episode 19 cues (sled hill)
W = lambda w, after=0.0: at(w, after)
def motif():   # rule motif: magical "younger" poof (sparkly bloop + chime)
    return np.concatenate([bloop(1.0)[: int(SR * 0.25)], np.zeros(10)]) * 0.6 if False else chime(1975) * 0.7
def swoosh(d=1.0): return whoosh(d, True)
def rocket_roar(d):
    t = tt(d); n = lp(rng.standard_normal(len(t)), 900) * 0.8 + bp(rng.standard_normal(len(t)), 1500, 4000) * 0.25
    return n * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.3)
def baby_cry(d=0.8):
    t = tt(d); f = 520 + 120 * np.sin(2 * np.pi * 3 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.5
W_YOUNG = W('younger'); HU1 = W('Huss'); HU = [HU1, W('Huss', HU1 + 0.1), W('Huss', W('Huss', HU1 + 0.1) + 0.1)]
L3 = W('But'); W_AND3 = W('and', L3); W_BABY = W('baby', L3); L4 = W('Grandpa'); W_COMES = W('comes', L4); W_TEEN = W('teenager')
L5 = W('The', W_TEEN); W_AND5 = W('and', L5); W_SIX = W('six', L5); L6 = W('Dan', W_SIX); W_AND6 = W('and', L6); W_DRIB = W('dribbling')
L7 = W('Me?'); W_COOL = W('cool'); N1 = W('Bro'); L9 = W('Then', N1 + 0.5); W_ROCKET = W('rocket', L9); L10 = W("I'm", L9)
W_TODAY = W('Today', L10); L11 = W('Nobody'); W_BRAKES = W('brakes'); L12 = W('He', W_BRAKES); W_BLAST = W('blasted'); W_FIRE = W('fire', W_BLAST)
L13 = W('He', W_FIRE + 0.1); W_TINY = W('tiny'); HEL = W('What', W_TINY); HELE = W('bruv'); L15 = W('But', HELE); W_STR = W('straight', L15)
PAT = W('Patryk'); L17 = W('Only', PAT); W_MINE = W('Mine', L17); N2 = W('Bro', W_MINE); L19 = W('So', N2 + 0.5); W_PUSHED = W('pushed', L19)
L20 = W('Backwards', W_PUSHED); W_TEENS = W('teens'); W_TWEN = W('twenties'); L21 = W('I', W_TWEN); W_GRAB = W('grabbed'); W_BOTTOM = W('bottom')
L22 = W('And', W_BOTTOM); W_STOPPED = W('stopped', L22); W_DRIP = W('drip'); L23 = W('The', W_DRIP); W_CHEER = W('cheered'); W_SANG = W('sang', W_CHEER)
PAPA = W('Papa'); L25 = W('Now', PAPA); W_HURTS = W('hurts', L25); W_BED = W('bed', L25); N3 = W('Bro', W_BED); L27 = W('And', N3 + 0.5); W_RB = W('rocket', L27)

music_segment(0.0, HU[0] - 0.2, 0.85)
music_segment(L3 - 0.2, L9, 0.9)                          # montage + Milo
music_segment(L9, L11, 1.0)                               # the mayor arrives
music_segment(L11, L12, 0.3)                              # whisper
music_segment(L12 + 0.1, HEL - 0.3, 1.0)                  # rocket + baby
# {helly}: music fully out
music_segment(L15, L17, 0.8)
add(music, L17, drone(L17, L20), 0.12)
music_segment(L17, L20 - 0.1, 0.3)                        # suspense
music_segment(L20 - 0.1, PAPA - 0.1, 1.0)                 # backwards run + win
music_segment(PAPA - 0.1, L25, 0.3)                       # under the papa-fritas clip
add(music, L25, drone(L25, N3), 0.12)
music_segment(L25, N3, 0.3)                               # sad: old Milo
music_segment(N3, DUR, 0.8)

S = []
S += [(0.2, swoosh(1.2), 0.3), (W_YOUNG, pop(), 0.5), (W_YOUNG, motif(), 0.45), (W_YOUNG + 0.3, shimmer(0.8), 0.15)]
S += dribbles(HU[0] - 0.45, L3 - 0.2, 0.45, 0.4) + [(a + 0.1, chant(0.6), 0.25) for a in HU] + [(a + 0.1, motif(), 0.2) for a in HU]
S += [(L3, swoosh(0.9), 0.35), (W_BABY - 0.1, pop(), 0.5), (W_BABY - 0.1, motif(), 0.45), (W_BABY + 0.1, baby_cry(0.9), 0.3)]
S += [(L4, creak(1.4), 0.15), (W_COMES + 0.25, pop(), 0.5), (W_COMES + 0.25, motif(), 0.45), (W_TEEN + 0.4, boing(240, 0.4), 0.25)]
S += [(L5 - 0.3, swoosh(0.9), 0.3), (W_AND5 + 0.15, pop(), 0.5), (W_AND5 + 0.15, motif(), 0.45)] + [(W_SIX + 0.05 * i, color_pop(1318 + 80 * i), 0.15) for i in range(6)]
S += [(L6 - 0.4, swoosh(1.2), 0.45), (W_AND6 + 0.15, pop(), 0.55), (W_AND6 + 0.15, motif(), 0.45), (W_AND6 + 0.35, baby_cry(0.6), 0.25)]
S += [(W_DRIB + 0.3 * i, dribble_snd(), 0.3) for i in range(3)]
S += [(W_COOL, ding(2637), 0.3), (N1 + 0.1, boing(300, 0.3), 0.15)]
S += [(L9, rumble(1.0), 0.3), (W_ROCKET + 0.1, shimmer(0.6), 0.2), (L10 + 0.2, thud(0.5, 70), 0.3)]
S += [(L11 + 0.1, wsp_snd(1.2), 0.4), (W_BRAKES + 0.05, clang(), 0.3), (W_BRAKES + 0.4, thud(0.3, 140), 0.25)]
S += [(W_BLAST - 0.15, boom(), 0.6), (W_BLAST - 0.1, rocket_roar(2.6), 0.45), (W_FIRE, whoosh(0.6), 0.3)]
S += [(L13 + 0.1, pop(), 0.6), (L13 + 0.1, motif(), 0.5), (L13 + 0.3, baby_cry(1.2), 0.35), (W('hat', W_TINY), boing(160, 0.5), 0.3)]
S += [(L15, rocket_roar(2.2), 0.3), (W_STR + 0.3, squeak(1800, 0.2), 0.3)]
S += [(L17 + 0.2, ding(1047), 0.2), (W_MINE, thud(0.4, 60), 0.3), (N2 + 0.1, boing(300, 0.3), 0.15)]
S += [(W_PUSHED, swoosh(1.0), 0.4), (L20, riser(1.4), 0.25), (W_TEENS, pop(), 0.4), (W_TEENS, motif(), 0.4), (W_TWEN, pop(), 0.4), (W_TWEN, motif(), 0.4)]
S += [(W_GRAB, whoosh(0.4), 0.3), (W_GRAB + 0.15, squeak(1700, 0.15), 0.3), (W_STOPPED - 0.1, scratch(), 0.3), (W_STOPPED, thud(0.6, 70), 0.4), (W_STOPPED + 0.15, pop(), 0.5), (W_STOPPED + 0.15, motif(), 0.5)]
S += [(W_DRIP, ding(2637), 0.35), (W_DRIP + 0.1, shimmer(0.6), 0.2)]
S += [(W_CHEER - 0.1, cheer(2.2), 0.45), (W_SANG, ding(1568), 0.2)]
S += [(W_HURTS, crunch(0.2), 0.5), (L25 + 0.3, sad_kazoo(), 0.18), (W_BED + 0.4, snore(1.2), 0.25)]
S += [(N3 + 0.1, boing(300, 0.3), 0.15), (W_RB, boom(), 0.5), (W_RB + 0.05, rocket_roar(1.8), 0.4)]

for t0, x, g in S:
    add(sfx, t0, x, g)

def norm(x, peak):
    return x / (np.max(np.abs(x)) + 1e-9) * peak

music = norm(music, 0.5)
mix = music * 0.72 + norm(sfx, 0.75)
mix = np.tanh(mix * 1.1) / 1.1
st = np.stack([mix, mix], 1)
d = int(0.012 * SR)
st[d:, 1] = mix[:-d] * 0.15 + mix[d:] * 0.85
st = norm(st, 0.89)
import os
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), exist_ok=True)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'bed.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', st.shape[0] / SR)
