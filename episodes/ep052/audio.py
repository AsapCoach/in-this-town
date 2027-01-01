import numpy as np, math, wave
from scipy.signal import lfilter, butter, sosfilt

SR = 44100
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import VO_END
DUR = round(VO_END + 0.22, 2)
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

import sys as _s
_s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes as Z                      # one source for all word times: cuts and sounds can never drift apart
# ======================= Episode 33 cues: cheat and you get stuck inside the game
def slide_down(d=0.45, f0=1400, f1=300):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.exp(-t / (d * 1.2)) * np.minimum(1, t / 0.01)
def slide_up(d=0.5): return slide_down(d, 300, 1800)
def flick(): t = tt(0.03); return bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t / 0.006)
def shuffle(d=0.6, rate=40):
    out = np.zeros(int(SR * d)); k = 0.0
    while k < d - 0.03:
        i = int(k * SR); f = flick(); out[i:i + len(f)] += f * (0.6 + 0.4 * rng.random()); k += 1 / rate * (0.7 + 0.6 * rng.random())
    return out
def motif():   # rule motif: electric ZAP + a card flip + a little sparkle down
    z = zap() * 0.8; s = slide_down(0.35, 2400, 900) * 0.4; f = shuffle(0.18, 60) * 0.8
    out = np.zeros(int(SR * 0.7)); out[: len(z)] += z; out[int(0.05 * SR): int(0.05 * SR) + len(f)] += f; out[int(0.12 * SR): int(0.12 * SR) + len(s)] += s
    return out
def card_rain(t0, t1, g=0.1):
    out = []; k = t0
    while k < t1: out.append((k, flick(), g)); k += 0.025 + 0.03 * rng.random()
    return out
def arcade_bl(d=0.6):
    t = tt(d); f = np.where((t * 12) % 1 < 0.5, 880, 1320); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 * np.exp(-t / d)
X = Z.X
# ======================= Episode 35 cues: every step you take costs one coin
def coin_snd(f=2637):
    t = tt(0.35); x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t / (0.12 / k)) for k in (1, 1.5, 2.2)) * 0.5
    return x
def motif():   # rule motif: a cash-register "cha-ching" (two bright coin tings)
    a = coin_snd(2637); b = coin_snd(3520); out = np.zeros(int(SR * 0.5)); out[: len(a)] += a; s = int(0.09 * SR); out[s:s + len(b)] += b
    return out
def coin_stream(t0, t1, per=0.09, g=0.12):
    out = []; k = t0
    while k < t1: out.append((k, coin_snd(2400 + 900 * rng.random()), g)); k += per * (0.6 + 0.8 * rng.random())
    return out
def click_snd():
    t = tt(0.04); return bp(rng.standard_normal(len(t)), 2500, 7000) * np.exp(-t / 0.008) + 0.4 * np.sin(2 * np.pi * 3000 * t) * np.exp(-t / 0.01)
def steps(t0, n, per=0.39, g=0.3): return [(t0 + per * k, thud(0.12, 110), g) for k in range(n)]
def oink():
    t = tt(0.35); f = 260 + 80 * np.sin(np.pi * t / 0.35)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * lp(np.ones(len(t)), 50) * np.sin(np.pi * t / 0.35)
X = Z.X
def scribble(d=0.35, seed=0):
    """felt marker on a face: fast squeaky strokes"""
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d)); k = 0.0
    while k < d - 0.07:
        s = squeak(1900 + r.uniform(-300, 500), 0.07) * 0.6 + bp(r.standard_normal(int(0.07 * SR)), 3000, 9000) * 0.25
        i = int(k * SR); out[i:i + len(s)] += s[:len(out) - i]; k += 0.075
    return out
def motif():   # rule motif: marker scribble + a bright pop
    a = scribble(0.28); p = np.concatenate([np.zeros(int(0.26 * SR)), pop() * 1.2, np.zeros(int(0.05 * SR))])
    o = np.zeros(max(len(a), len(p))); o[:len(a)] += a; o[:len(p)] += p
    return o + 0.4 * np.pad(ding(2093), (0, max(0, len(o) - len(ding(2093)))))[:len(o)]
def snores(t0, t1, g=0.25, per=1.1): return [(t0 + per * k, snore(0.8), g) for k in range(int((t1 - t0) / per) + 1)]
def meow_():
    t = tt(0.4); f = 700 + 300 * np.sin(np.pi * t / 0.4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.4) * 0.6
# ======================= Episode 38 cues: say mine and it belongs to everybody
def motif():   # rule motif: an electric ZAP + a bright "everybody" chime (gold flash)
    z = zap() * 0.7; c = ding(1760) * 0.6; p = pop() * 0.8; out = np.zeros(int(SR * 0.6))
    out[:len(z)] += z[:len(out)]; out[int(0.05 * SR):int(0.05 * SR) + len(p)] += p; out[int(0.1 * SR):int(0.1 * SR) + len(c)] += c[:len(out) - int(0.1 * SR)]
    return out
def crowd_run(t0, t1, g=0.25): return [(t0 + 0.12 * k, thud(0.12, 100 + 15 * (k % 3)), g) for k in range(int((t1 - t0) / 0.12))]
def scribble(d=0.35, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d)); k = 0.0
    while k < d - 0.07:
        s_ = squeak(1900 + r.uniform(-300, 500), 0.07) * 0.6 + bp(r.standard_normal(int(0.07 * SR)), 3000, 9000) * 0.25
        i = int(k * SR); out[i:i + len(s_)] += s_[:len(out) - i]; k += 0.075
    return out
def meow_():
    t = tt(0.4); f = 700 + 300 * np.sin(np.pi * t / 0.4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.4) * 0.6
X = Z.X
# ======================= Episode 39 cues: fall asleep before midnight and you pay for every firework
def fw_launch(d=0.6):   # rocket whistle up
    t = tt(d); f = 900 + 1800 * t / d; return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.sin(np.pi * t / d) + bp(rng.standard_normal(len(t)), 2000, 6000) * 0.2 * np.exp(-t / d)
def fw_pop():           # firework burst: boom + crackle
    b = boom() * 0.6; t = tt(0.8); cr = np.zeros(len(t))
    for k in range(40):
        i = int(rng.uniform(0.05, 0.75) * SR); n = int(0.01 * SR); cr[i:i + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / 80)
    out = np.zeros(max(len(b), len(t))); out[:len(b)] += b; out[:len(t)] += hp(cr, 3000) * 0.5
    return out
def motif():   # rule motif: a cash register "cha-ching" right on top of a firework pop (sleep = you pay)
    a = coin_snd(2637); b = coin_snd(3520); p = fw_pop() * 0.7; out = np.zeros(len(p) + int(0.2 * SR))
    out[:len(p)] += p; out[int(0.05 * SR):int(0.05 * SR) + len(a)] += a; out[int(0.14 * SR):int(0.14 * SR) + len(b)] += b
    return out
def fireworks(t0, t1, per=0.45, g=0.25): return [(t0 + per * k, fw_pop(), g * (0.7 + 0.3 * rng.random())) for k in range(int((t1 - t0) / per))]
def paper(d=0.4): t = tt(d); return bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t / 0.12) * 0.6
def violin_bad(d=1.2):   # a sad squeaky tiny violin
    t = tt(d); f = midi(76) * (1 + 0.03 * np.sin(2 * np.pi * 5 * t)) * (1 - 0.06 * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9)); return lp(x, 3500) * np.sin(np.pi * t / d) * 0.6
def gulp(): t = tt(0.18); f = 300 + 400 * np.exp(-t / 0.05); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06)
def poof(d=0.7): t = tt(d); return lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.18)
def cough(d=0.35): t = tt(d); return (lp(rng.standard_normal(len(t)), 1200) + 0.4 * np.sin(2 * np.pi * 140 * t)) * np.exp(-t / 0.1)
# ======================= Episode 43 cues: if you win, you lose everything (sled race on Snow Mountain)
def motif():   # rule motif: a victory fanfare blip that collapses into a sad trombone "wah" + poof (win = lose it all)
    a = ding(2093) * 0.6; b = ding(2637) * 0.5; w = sad_kazoo() * 0.5; p = poof(0.5) * 0.7; out = np.zeros(int(SR * 1.0))
    out[:len(a)] += a[:len(out)]; out[int(0.08 * SR):int(0.08 * SR) + len(b)] += b[:len(out) - int(0.08 * SR)]
    i = int(0.22 * SR); out[i:i + len(p)] += p[:len(out) - i]; i = int(0.25 * SR); n = min(len(w), len(out) - i); out[i:i + n] += w[:n]
    return out
def slide(d=1.0, g=1.0): t = tt(d); return bp(rng.standard_normal(len(t)), 1500, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2).clip(0, 1) * g
def crunch(d=0.3): t = tt(d); return lp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.07)
def snowroll(d): t = tt(d); return (lp(rng.standard_normal(len(t)), 220) * 2.0 + 0.3 * np.sin(2 * np.pi * 45 * t)) * np.minimum(1, t / 0.5)
X = Z.X
# ---------------- ep44: sneeze = your money goes to whoever says bless you
def achoo(d=0.6, f0=520, g=1.0):   # "ah... CHOO": a rising breath then a noisy burst
    t = tt(d); n = rng.standard_normal(len(t)); k = int(0.18 * SR)
    ah = np.zeros(len(t)); ta = t[:k]; ah[:k] = np.sin(2 * np.pi * np.cumsum(f0 * 0.5 + 300 * ta / 0.18) / SR) * (ta / 0.18) * 0.35
    ch = np.zeros(len(t)); ch[k:] = bp(n[k:], 1200, 7500) * np.exp(-(t[k:] - t[k]) / 0.12) * 1.3
    return (ah + ch) * g
def big_achoo(d=1.2): return achoo(d, 260, 1.0) + 0.7 * np.pad(boom()[: int(d * SR)], (0, max(0, int(d * SR) - len(boom()[: int(d * SR)]))))[: int(d * SR)]
def motif():   # rule motif: a little "achoo" + a cash-register cha-ching (sneeze = your money flies away)
    a = achoo(0.45, 600, 0.7); c = coin_snd(2637) * 0.6; c2 = coin_snd(3136) * 0.5
    x = np.zeros(int(0.75 * SR)); x[:len(a)] += a[:len(x)]; i = int(0.22 * SR); x[i:i + len(c)] += c[:len(x) - i]; j = int(0.32 * SR); x[j:j + len(c2)] += c2[:len(x) - j]
    return x
X = Z.X
# ---------------- ep45: lose a game and the winner takes whatever they want (arcade, claw machine)
def blip_up(d=0.35):   # 8-bit win arpeggio
    out = np.zeros(int(SR * d)); n = int(0.06 * SR)
    for i, f in enumerate((1047, 1319, 1568, 2093)):
        t = tt(0.06); s = i * n; x = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 * np.exp(-t / 0.05); out[s:s + len(x)] += x[: len(out) - s]
    return out
def blip_down(d=0.5):  # 8-bit lose "wah wah"
    t = tt(d); f = 600 * (200 / 600) ** (t / d); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * np.exp(-t / (d * 0.9))
def motif():   # rule motif: an 8-bit "lose" wah + ZAP + a cha-ching (the winner takes it)
    a = blip_down(0.35); z = zap() * 0.6; c = coin_snd(2637) * 0.6; x = np.zeros(int(0.8 * SR))
    x[:len(a)] += a[:len(x)]; i = int(0.2 * SR); x[i:i + len(z)] += z[:len(x) - i]; j = int(0.35 * SR); x[j:j + len(c)] += c[:len(x) - j]
    return x
def motor(d=0.8): t = tt(d); f = 180 + 40 * np.sin(2 * np.pi * 3 * t); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1).clip(0, 1)
def bleat(): t = tt(0.5); f = 420 * (1 + 0.08 * np.sign(np.sin(2 * np.pi * 14 * t))); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.5) * 0.6
# ---------------- ep46: laugh = pay whoever made you laugh one dollar (talent show)
def giggle(d=0.6, f0=520, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d)); k = 0.0
    while k < d - 0.09:
        t = tt(0.08); f = f0 * (1 + 0.15 * r.random()) * (1 - 0.3 * t / 0.08)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.08); i = int(k * SR); out[i:i + len(x)] += x[:len(out) - i]; k += 0.11
    return out * 0.6
def motif():   # rule motif: a little giggle + a cash-register cha-ching (laugh = pay a dollar)
    a = giggle(0.35, 600); c = coin_snd(2637) * 0.6; c2 = coin_snd(3520) * 0.5
    x = np.zeros(int(0.7 * SR)); x[:len(a)] += a[:len(x)]; i = int(0.22 * SR); x[i:i + len(c)] += c[:len(x) - i]; j = int(0.31 * SR); x[j:j + len(c2)] += c2[:len(x) - j]
    return x
def squeak_chicken(): t = tt(0.3); f = 1400 + 600 * np.sin(np.pi * t / 0.3); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.2 * np.sin(np.pi * t / 0.3)
def quack(): t = tt(0.25); f = 300 * (1 - 0.3 * t / 0.25); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * np.sin(np.pi * t / 0.25)
def snort(): t = tt(0.3); return lp(rng.standard_normal(len(t)), 600) * np.sin(np.pi * t / 0.3) * 1.5
def crowd_laugh(d=1.6): return sum(np.pad(giggle(d, 300 + 120 * k, k), (0, 0)) for k in range(6)) * 0.5
# ---------------- ep48: make one sound and the mayor takes your voice (bowling night)
def slurp(d=0.4):   # vacuum slurp: noisy sweep down + a cork pop
    t = tt(d); f = 2400 * (300 / 2400) ** (t / d)
    x = bp(rng.standard_normal(len(t)), 800, 5000) * np.sin(np.pi * t / d) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 * np.exp(-t / d)
    return x
def motif():   # rule motif: FWOOP slurp + cork pop + a little glass ding (your voice goes in a jar)
    s_ = slurp(0.4); p = pop() * 1.1; c = ding(2093) * 0.4; x = np.zeros(int(0.8 * SR))
    x[:len(s_)] += s_[:len(x)]; i = int(0.36 * SR); x[i:i + len(p)] += p[:len(x) - i]; j = int(0.42 * SR); x[j:j + len(c)] += c[:len(x) - j]
    return x
def vac(d=1.0, f0=110):   # vacuum motor hum
    t = tt(d); f = f0 + 8 * np.sin(2 * np.pi * 5 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + bp(rng.standard_normal(len(t)), 400, 3000) * 0.35
    return x * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.1).clip(0, 1)
def burp(d=0.55, f0=95):
    t = tt(d); f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 23 * t)) * (1 - 0.3 * t / d)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + lp(rng.standard_normal(len(t)), 500) * 0.6) * np.sin(np.pi * t / d) ** 0.5
def pin_crash(d=0.9):
    out = np.zeros(int(SR * d))
    for k in range(18):
        i = int(rng.uniform(0, 0.6) * SR); c = clang()[: int(0.25 * SR)] * rng.uniform(0.2, 0.6); out[i:i + len(c)] += c[:len(out) - i]
    th = thud(0.4, 80); out[:len(th)] += th * 0.8
    return out
def ball_roll(d=1.0): t = tt(d); return lp(rng.standard_normal(len(t)), 220) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.1) * 1.4
def jingle_snd(): return sum(np.pad(coin_snd(2800 + 400 * k), (int(0.05 * k * SR), int(0.5 * SR)))[: int(0.5 * SR)] for k in range(4)) * 0.5
def bball_drib(t0, t1, per=0.45, g=0.4): return [(t0 + per * k, thud(0.3, 60), g) for k in range(int((t1 - t0) / per))]
# ---------------- ep50: dress like somebody and the cooler one takes it all (mall, Mayor Hush in Milo's outfit)
def motif():   # rule motif: a camera-flash "shhk" + a bright cool sparkle + a cha-ching (the cooler one takes it all)
    f = flick(); sp = chime(2093) * 0.5; c = coin_snd(2637) * 0.8; x = np.zeros(int(0.9 * SR))
    x[:len(f)] += f * 0.9; i = int(0.05 * SR); x[i:i + len(sp)] += sp[:len(x) - i]; j = int(0.35 * SR); x[j:j + len(c)] += c[:len(x) - j]
    return x
def freeze_snd(d=1.2):   # icy crackle spreading + a glassy shimmer
    t = tt(d); cr = hp(rng.standard_normal(len(t)), 3000) * (rng.random(len(t)) > 0.985) * 3.0
    return (cr + 0.4 * np.sin(2 * np.pi * 2637 * t) * np.exp(-t / 0.5)) * np.minimum(1, t / 0.05) * np.exp(-t / 0.7)
def rip_snd(d=0.5): t = tt(d); return bp(rng.standard_normal(len(t)), 800, 6000) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.exp(-t / 0.2)
def doors_snd(d=0.8): t = tt(d); return bp(rng.standard_normal(len(t)), 200, 1500) * np.sin(np.pi * t / d) * 0.6
def steps_w(t0, t1, per=0.32, g=0.25): return [(t0 + per * k, thud(0.12, 120), g) for k in range(int((t1 - t0) / per))]
def crash_glass(d=1.2):
    t = tt(d); return (hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.3) + 0.5 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.2)) * 0.8
def beep(): t = tt(0.15); return np.sin(2 * np.pi * 1800 * t) * (t < 0.12) * 0.6
# ---------------- ep51: splash somebody and they get your house (town pool, Cannonball Carl)
def sploosh(d=0.9, g=1.0):   # a real splash: low thump + bright noisy spray
    t = tt(d); th = thud(0.35, 70); n = rng.standard_normal(len(t))
    x = bp(n, 800, 7000) * np.exp(-t / 0.18) * 0.9 + lp(n, 600) * np.exp(-t / 0.3) * 0.6
    x[:len(th)] += th[:len(x)] * 0.7
    return x * g
def big_sploosh(d=2.0): return sploosh(d) + 0.7 * np.pad(boom(), (0, max(0, int(d * SR) - len(boom()))))[: int(d * SR)]
def motif():   # rule motif: a splash + a little "ding-dong" house chime (splash = your house flies away)
    s_ = sploosh(0.5, 0.7); a = ding(1568) * 0.6; b = ding(1175) * 0.6; x = np.zeros(int(0.9 * SR))
    x[:len(s_)] += s_[:len(x)]; i = int(0.22 * SR); x[i:i + len(a)] += a[:len(x) - i]; j = int(0.42 * SR); x[j:j + len(b)] += b[:len(x) - j]
    return x
def drain_snd(d=1.0):   # gurgling whirlpool
    t = tt(d); f = 220 + 160 * np.sin(2 * np.pi * 9 * t) * (1 - t / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(rng.standard_normal(len(t)), 150, 900) * 0.7) * np.sin(np.pi * t / d)
def geyser(d=1.2): t = tt(d); return bp(rng.standard_normal(len(t)), 300, 6000) * np.minimum(1, t / 0.05) * np.exp(-t / 0.6) * 1.2
def sizzle(d=1.2): t = tt(d); return hp(rng.standard_normal(len(t)), 3500) * np.exp(-t / 0.5) * 0.8
def drips_snd(t0, n=5, g=0.2): return [(t0 + 0.13 * k, squeak(2200 - 150 * k, 0.05), g) for k in range(n)]
# ---------------- ep52: fall down and everybody who sees it takes your stuff (ice rink, a penguin)
def skate_swish(d=0.5): t = tt(d); return bp(rng.standard_normal(len(t)), 2500, 9000) * np.sin(np.pi * t / d) * 0.5
def slip_snd(d=0.35):   # a cartoon slip: fast upward zip
    t = tt(d); f = 300 + 2200 * (t / d) ** 1.5; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25) * 0.6
def ice_crack(d=0.9):
    t = tt(d); n = rng.standard_normal(len(t)); x = hp(n, 1500) * (rng.random(len(t)) < 0.02) * 3.0
    return (x + bp(n, 200, 2000) * np.exp(-t / 0.15)) * np.exp(-t / 0.4)
def motif():   # rule motif: a slip zip + a bonk + a "grab" cha-ching (fall = your stuff flies away)
    a = slip_snd(0.3); b = thud(0.3, 90); c = coin_snd(2637) * 0.7; x = np.zeros(int(0.9 * SR))
    x[:len(a)] += a; i = int(0.25 * SR); x[i:i + len(b)] += b[:len(x) - i]; j = int(0.42 * SR); x[j:j + len(c)] += c[:len(x) - j]
    return x
def grabs(t0, n, per=0.07, g=0.3): return [(t0 + per * k, pop(), g) for k in range(n)]
def honk2(): return honk(440, 0.35)
music_segment(0.0, Z.N1, 1.0); add(music, Z.N1, drone(Z.N1, Z.L7), .3); music_segment(Z.L7, Z.L12, 1.0)
music_segment(Z.L12, Z.HU, .8); music_segment(Z.HU, Z.L13, .45); music_segment(Z.L13, Z.L15, .9)
add(music, Z.L15, drone(Z.L15, Z.HEL), .3); add(music, Z.L16, drone(Z.L16, Z.L19), .35); music_segment(Z.L19, Z.PAT, 1.0)
music_segment(Z.PAT + .8, Z.PAPA - .05, .9); music_segment(Z.L24, Z.L26, .6); add(music, Z.L26, drone(Z.L26, Z.W_BEC), .25)
S = [(0.0, whoosh(.3), .3), (Z.FIRST_HIT - .08, motif(), .9), (Z.FIRST_HIT + .45, gasp(.6), .12), (Z.W_EVERY1, whoosh(.5), .3)] + grabs(Z.W_EVERY1 + .2, 3)
S += [(Z.L2, cheer(1.0), .15), (Z.W_PARTY, ding(1568), .3), (Z.L2 + .3, skate_swish(.6), .25), (X('slipped') - .1, motif(), .8), (Z.W_TWO + .2, gasp(.8), .2)]
S += [(Z.W_SOCK, boing(300, .3), .3), (Z.L4 + .1, skate_swish(.8), .2), (Z.W_SUPER, slide_down(.8, 900, 400), .15)]
S += [(Z.L5, power_chord(), .3), (X('player'), ding(2637), .3), (Z.W_GLIDE, skate_swish(.5), .35), (Z.N1 - .05, scratch(), .15)]
S += [(Z.L7 + .2, skate_swish(.4), .3), (X('ways'), boing(120, .6), .5), (X('ways') + .05, thud(.3, 80), .4), (Z.L8 + .2, whoosh(.5), .3)]
S += [(Z.W_PHONES + .15 + .08 * k, shutter(), .35) for k in range(4)] + [(Z.L9 + .1, boings(Z.L9 + .1, Z.W_GRAB, .18, 250, .15)[0][1], .3)]
S += [(Z.W_GRAB, whoosh(.4), .3), (X('fell', Z.L10), motif(), .9), (Z.W_HER + .1, whoosh(.6), .3), (Z.W_CAR, honk2(), .35), (Z.W_CAR + .4, cheer(.8), .2)]
S += [(Z.L11, engine_run(2.6), .35), (Z.W_SPIN, whoosh(.8), .3)] + bball_drib(Z.L12, Z.HU - .05, .3, .35)
S += [(Z.HU, boom(), .2)] + [(Z.HU + .9 * k, thud(.3, 50), .3) for k in range(3)]
S += [(Z.CRACK0, ice_crack(1.0), .9), (Z.CRACK0, boom(), .35), (Z.FALL0, slip_snd(.4), .6)] + [(Z.FALL0 + .3 + .05 * k, thud(.2, 80 + 10 * k), .25) for k in range(6)]
S += [(Z.W_LIKE + .11 * k, thud(.15, 110), .35) for k in range(6)] + grabs(Z.L14, 10, .09, .25) + [(Z.W_PENG, motif(), .8), (Z.W_OWNS, coin_stream(Z.W_OWNS, Z.W_OWNS + .8)[0][1], .3)]
S += [(Z.W_OWNS + .1, power_chord(), .25), (Z.HEL - .05, scratch(), .2), (Z.W_EXCEPT, ding(2093), .25), (Z.L17 + .2, skate_swish(1.2), .3)]
S += [(Z.W_PUSH, boing(200, .4), .4), (Z.N2 - .05, scratch(), .12), (Z.W_HOLD, pop(), .5), (Z.L19, roll_snd(1.4), .5), (X('rolled', Z.W_IDIDNT), ding(2637), .3)]
S += [(Z.L20, whoosh(1.0), .5), (Z.SLIP_P, slip_snd(.4), .7), (Z.SLIP_P + .2, thud(.5, 70), .6), (Z.W_EVERY20, gasp(.6), .2), (Z.W_EVERY20 + .1, cheer(1.0), .25)]
S += [(Z.L21, motif(), .7)] + grabs(Z.L21 + .2, 10, .06, .22) + [(Z.L21 + .3, honk2(), .25), (Z.L22 + .1, whoosh(.3), .2)]
S += [(Z.L23 + .2, cheer(1.6), .35), (Z.L23 + .1, skate_swish(1.2), .3), (Z.W_POT - .1, boing(220, .4), .35), (Z.PAPA + .2, cheer(2.4), .3)]
S += [(X('stopped') + .1, thud(.3, 100), .5), (X('stopped') + .15, whoosh(.5), .4), (Z.N3 - .05, scratch(), .15), (X('fell', Z.L26), thud(.5, 60), .7), (X('fell', Z.L26) + .05, boing(150, .5), .35)]
S += [(X('jacket'), motif(), .9), (Z.W_BEC, riser(.5), .3), (DUR - .2, whoosh(.2), .3)]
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
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), exist_ok=True)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'bed.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', st.shape[0] / SR)
