import numpy as np, math, wave
from scipy.signal import lfilter, butter, sosfilt

SR = 44100
DUR = 74.38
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

# ======================= Episode 21 cues (the bus goes wherever the loudest kid yells)
W = lambda w, after=0.0: at(w, after)
def motif():   # rule motif: a two-tone bus horn every time the bus obeys a yell
    a = honk(392, 0.22); b = honk(330, 0.3)
    return np.concatenate([a, np.zeros(int(0.03 * SR)), b])
def engine_run(d):
    t = tt(d); f = 55 + 6 * np.sin(2 * np.pi * 0.7 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rng.standard_normal(len(t)) * 0.15
    return lp(x, 300) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3).clip(0, 1)
def skid(d=1.0):
    t = tt(d); f = 1400 + 300 * np.sin(2 * np.pi * 7 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bp(rng.standard_normal(len(t)), 1500, 4000) * 0.6
    return x * np.sin(np.pi * t / d)
def brakes(d=0.6):
    t = tt(d); return bp(rng.standard_normal(len(t)), 2500, 6000) * np.exp(-t / 0.25) + 0.3 * np.sin(2 * np.pi * 2200 * t) * np.exp(-t / 0.2)
def splash(d=0.8):
    t = tt(d); return lp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.2)
def door_snd(): return np.concatenate([bp(rng.standard_normal(int(0.25 * SR)), 300, 2000) * 0.6, thud(0.3, 110)])

HU1 = W('Huss'); HU = [HU1, W('Huss', HU1 + 0.1)]; HU.append(W('Huss', HU[1] + 0.1))
W_LOUD = W('loudest'); L3 = W('But'); W_STRAIGHT = W('straight'); W_SCHOOL3 = W('school.', L3)
L4 = W('Dan'); W_BASK = W('"Basketball'); W_DROVE4 = W('drove', L4); W_COURT = W('court.')
L5 = W('Zoe'); W_BEACH = W('"Beach'); W_OCEAN = W('ocean.'); W_DEC = W('December.')
L6 = W('Me?'); W_BRAIDS = W('braids,'); N1 = W('Bro', L6)
L8 = W('Then', N1); W_DUNK = W('"Dunk'); W_JUMPED = W('jumped'); W_SLAM = W('slam'); W_HOOP = W('hoop.')
HEL = W('What', W_HOOP); HELE = W('bruv?', HEL) + 0.6
L9 = W('Then', HEL); W_STOPPED = W('stopped...'); W_CLIMBED = W('climbed', L9)
L10 = W('"No', W_CLIMBED); W_FOREVER = W('Forever!"'); L11 = W('Nobody', W_FOREVER)
L12 = W('The', W('breathed.')); W_TURNED = W('turned', L12); W_SCHOOL12 = W('school', W('drove', L12)); W_XMAS = W('Christmas.')
L13 = W('I', W_XMAS); W_PIZZA = W('"Pizza'); W_SMOOTH = W('smooth.', L13); W_BLINK = W('blink.')
L14 = W('Then', W_BLINK); W_BUNNY = W('bunny', L14); W_RULES = W('rules.')
PAT = W('Patryk'); L15 = W('The', PAT); W_SWERVED = W('swerved'); W_RED = W('red.'); W_SAT = W('Saturdays')
N2 = W('Bro...', W_SAT); L16 = W('Noodle', N2 + 1.0); W_DEEPEST = W('deepest'); N3 = W('Fries.', W_DEEPEST)
L17 = W('The', N3); W_DRIFT = W('drift,'); W_SNOWMAN = W('snowman,'); W_STAND = W('stand!'); W_SINGING = W('singing.')
PAPA = W('Papa'); L19 = W('Even', PAPA); W_KETCHUP = W('ketchup.'); L20 = W('But', W_KETCHUP); N4 = W('Seeds.')

music_segment(0.0, HU[0] - 0.2, 0.85)
music_segment(L3 - 0.2, W_SCHOOL3 + 0.4, 0.45)
music_segment(W_SCHOOL3 + 0.4, HEL - 0.3, 1.0)       # montage + smooth Milo + dunk
# {helly}: music out
music_segment(L9, L10, 0.55)
add(music, L10, drone(L10, L13), 0.14)                # the mayor: drone + quiet
music_segment(L12, L13, 0.25)
music_segment(L13, PAT - 0.2, 0.5)
music_segment(L15, N2, 0.6)
add(music, N2, drone(N2, N3 + 0.2), 0.12)
music_segment(N3 + 0.6, PAPA - 0.1, 1.0)              # drift, snowman, fry stand
music_segment(PAPA - 0.1, L19, 0.3)                   # under the papa-fritas clip
music_segment(L19, N4 - 0.2, 0.8)
music_segment(N4 + 0.8, DUR, 0.7)

S = []
S += [(0.1, engine_run(2.4), 0.25), (W_LOUD + 0.2, motif(), 0.4)]
S += dribbles(HU[0] - 0.45, L3 - 0.2, 0.45, 0.4) + [(a + 0.1, chant(0.6), 0.25) for a in HU] + [(a + 0.1, boing(200, 0.4), 0.25) for a in HU]
S += [(L3 + 0.2, wsp_snd(0.8), 0.2), (W_STRAIGHT, engine_run(1.4), 0.25), (W_SCHOOL3, bell(1.2), 0.2)]
S += [(W_BASK + 0.2, motif(), 0.45), (W_DROVE4, engine_run(1.2), 0.3), (W_COURT, dribble_snd(), 0.4), (W_COURT + 0.3, dribble_snd(), 0.3)]
S += [(W_BEACH + 0.2, motif(), 0.45), (W_OCEAN - 0.15, splash(), 0.5), (W_DEC, wind(1.2), 0.25)]
S += [(L6 + 0.1, ding(2637), 0.3), (W_BRAIDS, shimmer(0.8), 0.2), (N1 + 0.1, boing(300, 0.3), 0.15)]
S += [(W_DUNK + 0.2, motif(), 0.45), (W_JUMPED, boing(120, 0.7), 0.45), (W_JUMPED + 0.1, whoosh(1.0), 0.35), (W_HOOP - 0.1, slam(), 0.6), (W_HOOP, boom(), 0.45), (W_HOOP + 0.2, cheer(1.4), 0.3)]
S += [(W_STOPPED, brakes(), 0.45), (W_STOPPED + 0.3, door_snd(), 0.4)] + [(W_CLIMBED + 0.25 * i, thud(0.25, 70), 0.4) for i in range(4)]
S += [(L10, scratch(), 0.35), (W_FOREVER, thud(0.6, 60), 0.5)]
S += [(L11 + 0.1, wsp_snd(1.2), 0.25), (W_TURNED, skid(0.8), 0.25), (W_SCHOOL12, bell(1.5), 0.2), (W_XMAS, sad_kazoo(), 0.2)]
S += [(W_PIZZA + 0.1, ding(1568), 0.2), (W_SMOOTH, shimmer(0.6), 0.2), (W_BLINK, tick(), 0.4)]
S += [(W_BUNNY, squeak(1800, 0.2), 0.25), (W_RULES, gasp(0.6), 0.25)]
S += [(W_SWERVED - 0.2, motif(), 0.45), (W_SWERVED, skid(0.9), 0.35), (W_RED, boil if False else rumble(1.0), 0.2), (W_SAT, thud(0.4, 80), 0.3)]
S += [(N2 + 0.1, boing(300, 0.3), 0.15), (L16 + 0.2, squeak(2000, 0.15), 0.25), (W_DEEPEST, inflate(0.9), 0.45)]
S += [(N3 + 0.05, boom(), 0.35), (N3 + 0.4, motif(), 0.5)]
S += [(W_DRIFT - 0.3, skid(1.2), 0.45), (W_SNOWMAN - 0.05, crunch(0.3), 0.6), (W_SNOWMAN, puff_snd(), 0.3), (W_STAND, brakes(), 0.45), (W_STAND + 0.2, ding(1568), 0.3)]
S += [(W_SINGING, ding(2093), 0.2), (L19 + 0.3, cheer(1.6), 0.3), (W_KETCHUP, splat(), 0.3)]
S += [(L20 + 0.3, motif(), 0.3), (N4 + 0.1, boing(250, 0.4), 0.2), (N4 + 0.7, motif(), 0.35)]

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
