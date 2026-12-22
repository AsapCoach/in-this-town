import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *
from cast import *      # the shared cast (person, noodle, hair...): never copy those here

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def pulse(t, at, dur=0.25):
    d = t - at
    return 0.0 if d < 0 or d > dur else math.sin(math.pi * d / dur)

def cam(e0, g0, e1, g1, k, fov=45, sway=1.0, t=0.0, shake=0.0, roll=0.0):
    eye = np.array(lerp(e0, e1, k), 'f4'); tgt = np.array(lerp(g0, g1, k), 'f4')
    eye += np.array([math.sin(t * 0.9) * 0.05, math.sin(t * 1.3 + 1) * 0.04, 0], 'f4') * sway
    if shake:
        rnd = random.Random(int(t * 30) * 7 + 1)
        j = np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)], 'f4') * shake
        eye += j; tgt += j * 0.6
    return dict(eye=tuple(eye), tgt=tuple(tgt), fov=fov, roll=roll)

def walk(t, sp=7.0, amp=0.55):
    s = math.sin(t * sp)
    return dict(lL=s * amp, lR=-s * amp, aL=-s * amp * 0.8, aR=s * amp * 0.8, bounce=abs(math.cos(t * sp)) * 0.07)

def idle(t, ph=0.0):
    return dict(aL=math.sin(t * 1.6 + ph) * 0.05, aR=-math.sin(t * 1.6 + ph) * 0.05, tilt=math.sin(t * 0.8 + ph) * 0.04,
                squash=1 + math.sin(t * 2.2 + ph) * 0.008, sL=0.08, sR=0.08)

def env_mix(a, b, k):
    out = {}
    for key in a:
        va, vb = a[key], b.get(key, a[key])
        if isinstance(va, tuple): out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else: out[key] = va + (vb - va) * k
    return out

CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony')
FUR = C('#E9A458'); CREAM = C('#FFF1D6'); PINK = C('#FF6FA8')

def puff(o, p, t, at, n=18, r=1.1, dur=0.8):
    d = t - at
    if d < 0 or d > dur: return
    k = d / dur
    rnd = random.Random(int(at * 100))
    for i in range(n):
        a = rnd.random() * 6.28; b = rnd.random() * 3.14
        rr = r * (0.3 + 0.9 * eout(k * 1.6)) * (0.6 + 0.4 * rnd.random())
        s = (0.35 + 0.25 * rnd.random()) * (1 - k) ** 0.7 * r
        sph(o, T(p[0] + math.cos(a) * math.sin(b) * rr, p[1] + math.cos(b) * rr * 0.8, p[2] + math.sin(a) * math.sin(b) * rr * 0.5) @ S(s),
            C('#FFFFFF'), 0.2, 0.35, shadow=False)

def sparkle(o, p, t, n=6, r=1.2, col=None, s=0.07):
    for i in range(n):
        a = t * 1.7 + i * 6.28 / n
        tw = 0.5 + 0.5 * math.sin(t * 7 + i * 2)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a * 1.6) * 0.6 * r, p[2] + math.sin(a) * r * 0.5) @ S(s * (0.5 + tw)),
            col or C('#FFF2B0'), 0.5, 1.6, shadow=False)

def sneeze_spray(o, p, t, at, dirx=1.0):
    d = t - at
    if d < 0 or d > 0.5: return
    rnd = random.Random(int(at * 77))
    for i in range(14):
        v = 3 + rnd.random() * 3; a = rnd.uniform(-0.5, 0.5)
        sph(o, T(p[0] + dirx * math.cos(a) * v * d, p[1] + math.sin(a) * v * d * 0.6 - d * d, p[2] + 0.6 * v * d * 0.3) @ S(0.05 * (1 - d * 1.5)),
            C('#CFEFFF'), 0.9, 0.5, shadow=False)

def snowfall(o, t, cx=0.0, cz=0.0, w=9.0, d=6.0, n=40, top=7.0):
    rnd = random.Random(11)
    for i in range(n):
        x0 = rnd.uniform(-w, w); z0 = rnd.uniform(-d, d); ph = rnd.random(); sp = 0.25 + 0.15 * rnd.random()
        u = (ph + t * sp / top * 1.6) % 1
        sph(o, T(cx + x0 + 0.3 * math.sin(t + i), top * (1 - u), cz + z0) @ S(0.045), WHITE, 0.2, 0.6, shadow=False)
def pine(o, x, z, s=1.0):
    cyl(o, T(x, 0.4 * s, z) @ S(0.22 * s, 0.4 * s, 0.22 * s), C('#6B4226'), 0.2)
    for h, r in ((1.2, 1.3), (2.1, 1.0), (2.9, 0.7)):
        cone(o, T(x, h * s, z) @ S(r * s, 0.95 * s, r * s), C('#2E7D4A'), 0.3)
        cone(o, T(x, (h + 0.45) * s, z) @ S(r * 0.55 * s, 0.5 * s, r * 0.55 * s), SNOW, 0.3)
def fry(o, M, col=None, s=1.0):
    box(o, M @ S(s), 0.035, 0.2, 0.035, col or GOLD, 0.02, 0.5)

def frybox(o, M, s=1.0, n=7):
    box(o, M @ S(s) @ T(0, 0.18, 0), 0.16, 0.18, 0.1, RED, 0.03, 0.5)
    for i in range(n):
        fry(o, M @ S(s) @ T(-0.12 + 0.04 * i, 0.42 + 0.03 * (i % 3), -0.02 + 0.02 * (i % 2)) @ RZ(-0.2 + 0.07 * i))

def frypile(o, M, w, h, n=30, seed=1):
    rnd = random.Random(seed)
    if h > 0.05: sph(o, M @ S(w, h, w * 0.6), GOLD, 0.4)
    for i in range(n):
        x = rnd.uniform(-0.9, 0.9) * w; z = rnd.uniform(-0.5, 0.5) * w * 0.6
        y = h * math.sqrt(max(0.0, 1 - (x / w) ** 2 - (z / (w * 0.6)) ** 2))
        fry(o, M @ T(x, y, z) @ RZ(rnd.uniform(-1.2, 1.2)) @ RX(rnd.uniform(-0.8, 0.8)))


WHITE = C('#FFFFFF'); INK = C('#1E1E22'); RED = C('#E23B3B'); GOLD = C('#F5C242'); YEL = C('#FFC21A')
SNOW = C('#F4F8FF'); BALL = C('#F07A1A'); POT = C('#C99A5B')

def ball(o, p, s=0.27, spin=0.0):
    M = T(*p) @ RY(spin) @ RX(spin * 0.7)
    sph(o, M @ S(s), BALL, 0.45)
    box(o, M, s * 1.01, 0.012, 0.012, INK, 0.005, 0.2, shadow=False)
    box(o, M, 0.012, s * 1.01, 0.012, INK, 0.005, 0.2, shadow=False)
    box(o, M, 0.012, 0.012, s * 1.01, INK, 0.005, 0.2, shadow=False)

def potato(o, M, t, face=GRIN, sing=0.0, sway=0.0):
    R = M @ RZ(sway)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    for x, y, z in ((-0.5, 1.9, 0.6), (0.6, 1.0, 0.55), (-0.3, 0.7, 0.68), (0.7, 1.8, 0.4), (-0.75, 1.2, 0.4)):
        sph(o, R @ T(x, y, z) @ S(0.07), C('#9C7240'), 0.2, shadow=False)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing, 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=face)
    for sx in (-1, 1):
        a = sx * (0.6 + 1.6 * sing * (0.5 + 0.5 * math.sin(t * 10 + sx)))
        box(o, R @ T(sx * 0.95, 1.35, 0) @ RZ(a) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3)
        box(o, M @ T(sx * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, C('#8B5A2B'), 0.06, 0.3)
    # fry bag hat
    H = R @ T(0, 2.75, 0) @ RZ(-0.08)
    box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    box(o, H @ T(0, 0.05, 0.345), 0.22, 0.16, 0.01, YEL, 0.02, 0.5, shadow=False)
    for i in range(9):
        fry(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i), s=1.7)

def flashk(t, at, d=0.35):
    x = t - at
    return 0.0 if x < 0 or x > d else (1 - x / d) * 0.9

def faceto(px, pz, cx, cz):
    return math.atan2(cx - px, cz - pz)


def dribble(t, beat0=0.0, per=0.5, hand=1.0):
    """ball height above ground when dribbling at the side (period per)"""
    u = ((t - beat0) / per) % 1
    return 0.27 + (hand - 0.27) * (1 - abs(1 - 2 * u)) ** 0.8

def stars(o, p, t, n=5, r=0.6):
    for i in range(n):
        a = t * 5 + i * 6.28 / n
        sph(o, T(p[0] + math.cos(a) * r, p[1] + 0.15 * math.sin(a * 2), p[2] + math.sin(a) * r * 0.6) @ S(0.09), YEL, 0.6, 1.5, shadow=False)

def notes(o, p, t, times, col=None):
    for j, wa in enumerate(times):
        d = t - wa
        if 0 <= d < 1.2:
            note(o, T(p[0] + 0.25 + 0.35 * d + 0.15 * j, p[1] + 0.3 + 0.9 * d, p[2] + 0.1) @ S(0.55 * (1 - d / 1.4)), col or [YEL, C('#FF6FA8'), C('#4FA3FF')][j % 3])

def laugh(t, ph=0.0, k=1.0):
    return dict(bounce=abs(math.sin(t * 9 + ph)) * 0.08 * k, nod=(-0.15 + 0.1 * math.sin(t * 18 + ph)) * k)



from words import WORDS

def at(word, after=0.0):
    w0 = word.lower().strip('.,!?"\'')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.lower().strip('.,!?"\'').startswith(w0): return a
    return after
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=C('#E23B3B'), pants=C('#E23B3B'), shoes=WHITE, hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['lil'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), hair=C('#3B2416'), hairstyle='pony', face=GIRL, scale=0.92)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
def bunny(o, M, t, face=HAM, flap=0.0, ear=1.0):
    """white bunny with one giant ear (Patryk); flap>0 = the ear flaps like a wing"""
    R = M
    sph(o, R @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), WHITE, 0.35)
    box(o, R @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, WHITE, 0.12, 0.35, face=face)
    sph(o, R @ T(0, 0.2, -0.22) @ S(0.09), WHITE, 0.3)
    for sx in (-1, 1):
        sph(o, R @ T(sx * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), WHITE, 0.3)
        sph(o, R @ T(sx * 0.17, 0.33, 0.17) @ S(0.06), WHITE, 0.3)
    E = R @ T(-0.09, 0.84, 0) @ RZ(0.35) @ T(0, 0.15, 0)
    box(o, E, 0.05, 0.15, 0.035, WHITE, 0.04, 0.3)
    L = 0.22 * (1 + 3.0 * ear)
    E = R @ T(0.09, 0.84, 0) @ RZ(-0.08 + 0.12 * math.sin(t * 3) - flap * (0.9 + 0.7 * math.sin(t * 10))) @ T(0, L, 0)
    box(o, E, 0.07, L, 0.04, WHITE, 0.05, 0.3)
    box(o, E @ T(0, 0, 0.035), 0.04, L * 0.85, 0.01, C('#FF9FB0'), 0.01, 0.3, shadow=False)

def cloud(o, x, y, z, s=1.0):
    for dx, dy, r in ((-0.8, 0, 0.6), (0, 0.25, 0.8), (0.8, 0, 0.6), (0.3, -0.15, 0.6), (-0.35, -0.15, 0.6)):
        sph(o, T(x + dx * s, y + dy * s, z) @ S(r * s, r * 0.75 * s, r * 0.7 * s), WHITE, 0.15, 0.25)

def zzz(o, p, t):
    for i in range(3):
        u = (t * 0.5 + i / 3) % 1
        s = 0.06 + 0.08 * u
        box(o, T(p[0] + 0.3 * u + 0.1 * math.sin(t * 2 + i), p[1] + 1.0 * u, p[2]), s, s * 0.25, 0.01, WHITE, 0.01, 0.3, 0.6, shadow=False)

CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.1)
CHARS['flicker'] = dict(CHARS['adult1'], shirt=C('#FFC21A'), pants=C('#7A1FD1'), shoes=C('#F4F4F4'), hair=INK, hairstyle='short', face=GRIN, scale=1.15)
CHARS['dad'] = dict(CHARS['adult1'], shirt=C('#3BAA6A'), pants=C('#2A3A5A'), face=HAPPY)
def clapfx(o, p, t, ti, col=None, s=1.0):
    d = t - ti
    if d < 0 or d > 0.3: return
    k = d / 0.3
    for i in range(8):
        a = i * math.pi / 4
        r = (0.25 + 0.6 * eout(k)) * s
        box(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2] + 0.05) @ RZ(a), 0.14 * s * (1 - k), 0.025 * s, 0.01,
            col or C('#FFF6C8'), 0.01, 0.2, 2.5, shadow=False)

def dance(t, ph=0.0, face=GRIN):
    return dict(aL=-2.6 + 0.4 * math.sin(t * 9 + ph), aR=-2.6 - 0.4 * math.sin(t * 9 + ph), sL=0.3, sR=0.3, bounce=0.12 * abs(math.sin(t * 9 + ph)), tilt=0.12 * math.sin(t * 4.5 + ph), face=face)



HELLY = {'sat': 0.12, 'expo': 0.72, 'vig': 1.6}

def tk(t, a, b, rate=9.0):
    """talking mouth: True on 'open' frames while a<=t<=b"""
    return a <= t <= b and math.sin(t * rate * 6.28) > -0.2

def wh(t, a, b): return a <= t <= b   # inside a word span

# ---------- fx
def whisp(o, p, t, t0, dur=1.1, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    for i in range(7):
        u = cl(d / dur * 1.3 - i * 0.07)
        if u <= 0: continue
        a = u * 7 + i
        r = 0.15 + 0.7 * u
        sph(o, T(p[0] + math.cos(a) * r * 0.6 + 0.6 * u, p[1] + 0.4 * u + math.sin(a) * r * 0.3, p[2] + 0.3 * u) @ S(0.05 * (1 - u * 0.6)),
            col or C('#9FF4FF'), 0.3, 2.2, shadow=False)

def magic(o, p, t, t0, s=1.4, col=None):
    clapfx(o, p, t, t0, col or C('#BFFBFF'), s)
    d = t - t0
    if 0 <= d < 1.0: sparkle(o, p, t, 8, 0.6 + 0.8 * d, col or C('#BFFBFF'), 0.07 * (1 - d))

def rings(o, p, t, t0, n=3, col=None, sp=3.5, yaw=0.0):
    for k in range(n):
        d = t - t0 - 0.12 * k
        if 0 <= d < 0.6:
            r = 0.3 + sp * d
            M = T(*p) @ RY(yaw) @ T(0, 0, sp * d * 0.25)
            for i in range(16):
                a = i * math.pi / 8
                box(o, M @ T(r * math.cos(a), r * math.sin(a), 0) @ RZ(a + math.pi / 2), 0.09 * r, 0.025, 0.01, col or C('#FFF6C8'), 0.01, 0.2, 1.6 * (1 - d / 0.6), shadow=False)

# ---------- props
def shades(o, Hd):
    for sx in (-1, 1): box(o, Hd @ T(sx * 0.15, 0.06, 0.36), 0.12, 0.07, 0.02, INK, 0.02, 0.95)
    box(o, Hd @ T(0, 0.08, 0.36), 0.3, 0.015, 0.02, INK, 0.01, 0.9)

def kk(t, a, b): return ease((t - a) / (b - a))
FL = lambda t, at_, d=0.3: {'flash': flashk(t, at_, d)}
def A(w, after=0.0): return at(w, after)
from words import VO_END

def nface_talk(t, a, b, base=HAM):
    return HAMSHOUT if tk(t, a, b, 5.0) else base

# ======================================================================== Episode 20: compliments make you float
from words import VO_END
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['grandpa'] = dict(CHARS['adult1'], shirt=C('#C0392B'), pants=C('#4A4A55'), hair=C('#EDEDF2'), hairstyle='short', face=HAPPY, scale=1.05, sleeve='long', stripe=C('#FFFFFF'))
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#2CB5A0'), pants=C('#2A3A5A'), hair=C('#4A2A18'), hairstyle='long', face=GIRL, scale=1.02)
CHARS['grumble'] = dict(CHARS['adult2'], shirt=C('#4B5A3A'), pants=C('#3A2E3A'), shoes=C('#2A1E1A'), hair=C('#9A9AA4'), hairstyle='bun', face=ANGRY, scale=1.14, sleeve='long')
GIRLS = ('granny', 'mom', 'zoe', 'lil', 'grumble')

CEIL = 6.0
GREEN = C('#35C25A')
WALLC = C('#F1D9B5'); WAIN = C('#9C5A3C'); WOOD = C('#8B5A2B'); CLOTH = C('#FFF8EE'); TURK = C('#B86A2C')
ENV_DIN = env_mix(ENV_ROOM, ENV_GOLD, 0.3)
ENV_GRUM = env_mix(ENV_DIN, ENV_GLOOM, 0.4)
ENV_EXT = dict(ENV_NIGHT, sunc=hexc('#B8C6FF', 2.3), sky=hexc('#7A8CE0', 1.0), gnd=hexc('#5A5A88', 0.7), top=hexc('#101A4A', 1.0), fog=hexc('#2A3A7A', 1.0), sun=(0.4, 0.8, 0.8))
ENV_SPACE = dict(ENV_NIGHT, sunc=hexc('#D8E0FF', 2.4), sky=hexc('#3A3A7A', 1.0), gnd=hexc('#20203A', 0.6), top=hexc('#05061A', 1.0), fog=hexc('#0A0C2A', 1.0), sun=(0.5, 0.6, 0.9))

# ---------------------------------------------------------------- word times
L1 = A('In'); W_FLOAT1 = A('float.')
HU = [A('Huss'), A('Huss', A('Huss') + 0.1)]; HU.append(A('Huss', HU[1] + 0.1))
L3 = A('But'); W_SINK3 = A('sink', L3); L4 = A('At'); W_NICE4 = A('"nice', L4); W_BONK = A('bonks')
L5 = A('Mom'); W_SWEET = A("\"you're", L5); W_BOUNCE = A('bounce', L5); L6 = A('Even'); W_FLOATS6 = A('floats,', L6); W_CUTE = A('cute.')
L7 = A('Me?'); W_JACK = A('Nice', L7); W_BRAIDS = A('Great', L7); L8 = A('And', W_BRAIDS); W_SINK8 = A('sink', L8)
N1 = A('Bro', L8); N1E = A('plant.') + 0.6
L9 = A('By'); W_BELLY = A('belly.'); L10 = A('Then', L9); W_WALKED = A('walked'); W_NEVER = A('never', L10)
L11 = A('"Cold'); W_TREE = A('Crooked'); W_WHY = A('why', L11); W_CARPET1 = A('carpet?"')
L12 = A('Nobody'); L13 = A('I', L12); W_CLIMB = A('climb'); W_TRY = A('"nice', L13); W_SANK = A('sank', L13)
L14 = A('Then', W_SANK); W_LOOK = A('"I', L14); W_LAST = A('time...', L14); W_ONLY = A('only', L14); W_SHADES = A('shades', L14)
HEL = A('What', W_SHADES); HELE = A('bruv?') + 0.55
L15 = A('Grandma', HEL); W_SHOUT = A('shouted', L15); W_CHIM = A('chimney.')
PAT = A('Patryk'); L16 = A('Everybody', PAT); W_ONLY16 = A('Only', L16)
N2 = A('Bro...', L16); N2E = A('nice.', N2) + 0.6
L17 = A('From'); W_YELLED = A('yelled,'); W_HAT = A('hat!"')
L18 = A('For', W_HAT); W_FLOATED = A('floated.'); W_SMILED = A('smiled.')
L19 = A('"Fine...'); W_JACK19 = A('jacket,', L19)
L20 = A('I', W_JACK19); W_POPPED = A('popped'); W_CORK = A('cork'); W_CEIL20 = A('ceiling', W_CORK)
L21 = A('The', W_CEIL20); W_CHEERED = A('cheered'); W_POTATO = A('potato', L21); W_SANG = A('sang.')
PAPA = A('Papa'); L22 = A('Now', PAPA); W_DINNER = A('dinner', L22)
N3 = A('Bro...', L22); N3E = A('jacket.', N3) + 0.5
L23 = A('And', N3E - 0.2); W_COMPL = A('complimenting'); W_TURKEY = A('turkey.'); W_SPACE = A('space')

# ---------------------------------------------------------------- positions
POS = {'granny': (-1.3, -3.0, 0.0), 'grandpa': (0.3, -3.0, 0.0), 'mom': (1.9, -3.0, 0.0),
       'zoe': (-3.5, -1.4, 1.3), 'lil': (3.5, -1.3, -1.3), 'dan': (-3.3, 0.2, 0.9), 'kid1': (3.2, 0.5, -0.8)}
MX, MZ = 0.9, 1.3                 # Milo's spot (and his hole)
NPX, NPZ = MX + 0.85, MZ + 0.45   # Noodle on the carpet next to the hole
GX, GZ = -2.3, 1.6                # Aunt Grumble stands here
BUN0 = (2.0, 0.97, -0.85)         # the bunny on the table

def fl(name, t):
    """0..1 how far up to the ceiling"""
    if name == 'grandpa': return ramp(t, W_BONK - 0.7, W_BONK)
    if name in ('zoe', 'lil', 'dan'): return ramp(t, W_BOUNCE - 0.5, W_BOUNCE + 0.4)
    if name in ('granny', 'mom'): return ramp(t, L16 - 0.6, L16 + 0.4)
    if name == 'grumble': return 0.42 * ramp(t, W_FLOATED - 0.2, W_FLOATED + 0.9) + 0.58 * ramp(t, L21 - 0.6, L21 - 0.1)
    return 0.0

def sinkm(t):
    s = 0.35 * ramp(t, W_JACK + 0.2, W_JACK + 0.5) + 0.35 * ramp(t, W_BRAIDS + 0.25, W_BRAIDS + 0.55) + 0.3 * ramp(t, W_SINK8 - 0.05, W_SINK8 + 0.3)
    s += 0.25 * ramp(t, L9 + 0.2, W_BELLY + 0.2) + 0.75 * ramp(t, W_SANK - 0.05, W_SANK + 0.5) + 1.4 * ramp(t, W_LAST - 0.1, W_LAST + 0.5)
    if t >= W_POPPED - 0.05:
        k = cl((t - W_POPPED + 0.05) / (W_CEIL20 - W_POPPED + 0.05))
        top = CEIL - 2.72
        s = 3.1 - (3.1 + top) * eout(k)
    return s

def UD(t): return t >= L21 - 0.15    # everybody hangs upside down from the ceiling

def float_root(name, x, z, yaw, k, t, ph=0.0):
    sc = CHARS[name].get('scale', 1.0)
    if UD(t) and k > 0.95:
        return T(x, CEIL, z) @ RZ(math.pi) @ RY(-yaw)
    top = CEIL - 2.72 * sc - 0.03
    bob = 0.06 * math.sin(t * 2.4 + ph) * cl(k * 3 - 2)
    return T(x, top * k + bob, z) @ RY(yaw)

def flpose(t, k, ph=0.0):
    if k <= 0.02: return {}
    w = math.sin(t * 5 + ph)
    return dict(sL=0.9 * k, sR=0.9 * k, aL=-0.3 * w * k, aR=0.3 * w * k, lL=0.25 * w * k, lR=-0.25 * w * k, kL=0.3 * k, kR=0.3 * k)

def gface(nm, f):
    if nm in GIRLS:
        if f == GRIN: return GIRLLAUGH
        if f in (SHOCK, VSHOCK): return SCARED
        if f == HAPPY: return GIRL
    return f

# ---------------------------------------------------------------- props
def plate(o, x, z, y=0.97, food=True, seed=0):
    cyl(o, T(x, y, z) @ S(0.3, 0.015, 0.3), WHITE, 0.6)
    if food:
        rnd = random.Random(seed)
        sph(o, T(x - 0.08, y + 0.05, z) @ S(0.11, 0.06, 0.1), C('#F4E6C4'), 0.3)
        for i in range(5): sph(o, T(x + 0.08 + rnd.uniform(-0.05, 0.05), y + 0.04, z + rnd.uniform(-0.08, 0.08)) @ S(0.035), C('#4CB050'), 0.4)

def turkey(o, M, glow=0.0):
    sph(o, M @ T(0, 0.22, 0) @ S(0.42, 0.28, 0.34), TURK, 0.75, glow)
    for sx in (-1, 1):
        cyl(o, M @ T(sx * 0.3, 0.3, 0.22) @ RX(0.9) @ RZ(sx * 0.4) @ S(0.08, 0.16, 0.08), TURK, 0.7)
        sph(o, M @ T(sx * 0.38, 0.42, 0.36) @ S(0.07), WHITE, 0.4)
    cyl(o, M @ T(0, 0.02, 0) @ S(0.55, 0.02, 0.45), C('#E8E8EE'), 0.8)

def cake(o, x, z, y=0.97):
    cyl(o, T(x, y + 0.16, z) @ S(0.32, 0.16, 0.32), C('#FF9FC0'), 0.4)
    cyl(o, T(x, y + 0.36, z) @ S(0.22, 0.08, 0.22), WHITE, 0.4)
    sph(o, T(x, y + 0.5, z) @ S(0.07), RED, 0.6)

def gravy(o, x, z, y=0.97):
    sph(o, T(x, y + 0.08, z) @ S(0.16, 0.08, 0.1), WHITE, 0.6)
    sph(o, T(x, y + 0.14, z) @ S(0.12, 0.02, 0.07), C('#8A5A2A'), 0.5)

def table(o, t, dessert=False, turkey_up=0.0, pot=True, sing=0.0, potface=GRIN):
    x, z = 0.0, -1.6
    box(o, T(x, 0.92, z), 2.7, 0.06, 0.95, WOOD, 0.03, 0.5)
    box(o, T(x, 0.985, z), 2.75, 0.008, 1.0, CLOTH, 0.01, 0.2, shadow=False)
    box(o, T(x, 0.995, z), 2.75, 0.006, 0.28, RED, 0.01, 0.3, shadow=False)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, T(x + sx * 2.5, 0.45, z + sz * 0.75), 0.07, 0.45, 0.07, C('#6B4226'), 0.03, 0.4)
    for i, px in enumerate((-1.9, -0.9, 0.9, 1.9)):
        plate(o, px, z + 0.55, seed=i); plate(o, px, z - 0.55, seed=i + 5)
    for cx in (-1.4, 1.4):
        cyl(o, T(cx, 1.2, z) @ S(0.04, 0.22, 0.04), C('#FFF4D8'), 0.3)
        sph(o, T(cx, 1.47, z) @ S(0.035, 0.06, 0.035), C('#FFB43A'), 0.5, 2.5, shadow=False)
    if turkey_up <= 0: turkey(o, T(-0.3, 0.99, z))
    gravy(o, -1.5, z - 0.1)
    if dessert: cake(o, 0.45, z + 0.1)
    if pot: potato(o, T(1.2, 0.99, z - 0.05) @ S(0.3), t, potface, sing, 0.06 * sing * math.sin(t * 6))

def chair(o, x, z, ry):
    M = T(x, 0, z) @ RY(ry)
    box(o, M @ T(0, 0.5, 0), 0.32, 0.04, 0.32, WOOD, 0.02, 0.4)
    box(o, M @ T(0, 1.0, -0.3), 0.32, 0.5, 0.04, WOOD, 0.02, 0.4)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.27, 0.25, sz * 0.27), 0.03, 0.25, 0.03, C('#6B4226'), 0.02, 0.3)

def xtree(o, t, x=6.0, z=-4.6, s=0.9):
    M = T(x, 0, z) @ S(s)
    cyl(o, M @ T(0, 0.3, 0) @ S(0.25, 0.3, 0.25), C('#6B4226'), 0.2)
    for i, (h, r) in enumerate(((1.1, 1.5), (2.2, 1.15), (3.2, 0.8), (4.0, 0.5))):
        cone(o, M @ T(0, h, 0) @ S(r, 0.9, r), C('#2E7D4A'), 0.3)
        for j in range(7):
            a = j * 0.9 + i
            sph(o, M @ T(math.cos(a) * r * 0.85, h - 0.35, math.sin(a) * r * 0.85) @ S(0.1), BULBC[(i + j) % 6], 0.8, 1.6 + 0.5 * math.sin(t * 5 + j), shadow=False)
    sph(o, M @ T(0, 4.9, 0) @ S(0.25), C('#FFD23F'), 0.8, 2.0, shadow=False)
    for k, (dx, dz, c) in enumerate(((-0.8, 0.7, RED), (0.7, 0.8, C('#3B6FD8')), (0.1, 1.1, GOLD))):
        box(o, T(x + dx, 0.25, z + dz), 0.3, 0.25, 0.3, c, 0.04, 0.4)
        box(o, T(x + dx, 0.25, z + dz), 0.31, 0.26, 0.06, WHITE, 0.02, 0.4, shadow=False)

def fireplace(o, t, x=-5.2, z=-6.05):
    box(o, T(x, 1.2, z + 0.2), 1.5, 1.2, 0.4, C('#B0553A'), 0.03, 0.2, checker=0.3)
    box(o, T(x, 0.75, z + 0.5), 0.8, 0.7, 0.12, C('#1A1010'), 0.03, 0.2)
    box(o, T(x, 2.45, z + 0.55), 1.7, 0.08, 0.4, WOOD, 0.03, 0.4)
    box(o, T(x, 4.3, z + 0.05), 1.0, 1.8, 0.3, C('#B0553A'), 0.03, 0.2, checker=0.3)
    for i in range(4):
        f = 0.5 + 0.5 * math.sin(t * 13 + i * 2)
        sph(o, T(x - 0.3 + 0.2 * i, 0.35 + 0.1 * f, z + 0.65) @ S(0.13, 0.22 + 0.1 * f, 0.1), C('#FF8A1F'), 0.2, 2.6, shadow=False)
    for i in range(3):   # stockings
        box(o, T(x - 0.8 + 0.8 * i, 2.15, z + 0.98), 0.12, 0.22, 0.05, [RED, GREEN, RED][i], 0.05, 0.3)

def dining(o, t, dessert=False, turkey_up=0.0, pot=True, sing=0.0, potface=GRIN, hole=False, ceil=True, door=0.0, bunny_feet=False):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), C('#A8743E'), checker=0.5, gloss=0.4)
    box(o, T(0, 0.008, -0.8), 4.4, 0.008, 3.4, C('#8E1F2E'), 0.01, 0.15, shadow=False)          # carpet
    box(o, T(0, 0.014, -0.8), 4.0, 0.008, 3.0, C('#C99A3B'), 0.01, 0.15, shadow=False)
    box(o, T(0, 0.02, -0.8), 3.85, 0.008, 2.85, C('#8E1F2E'), 0.01, 0.15, shadow=False)
    if hole:
        cyl(o, T(MX, 0.026, MZ) @ S(0.62, 0.006, 0.5), C('#120806'), 0.1, shadow=False)
        for i in range(8):
            a = i * 0.785 + 0.3
            box(o, T(MX + math.cos(a) * 0.68, 0.03, MZ + math.sin(a) * 0.55) @ RY(-a), 0.14, 0.012, 0.025, C('#5A3010'), 0.01, 0.2, shadow=False)
    # walls
    box(o, T(0, 3.0, -6.3), 9.2, 3.0, 0.2, WALLC, 0.03, 0.15)
    box(o, T(0, 0.6, -6.08), 9.2, 0.6, 0.05, WAIN, 0.02, 0.3)
    for sx in (-1, 1):
        box(o, T(sx * 9.2, 3.0, 0), 0.2, 3.0, 7.0, WALLC, 0.03, 0.15)
        box(o, T(sx * 8.98, 0.6, 0), 0.05, 0.6, 7.0, WAIN, 0.02, 0.3)
    # window with night snow
    wx = 2.4
    box(o, T(wx, 3.2, -6.2), 1.4, 1.3, 0.05, C('#2A3A7A'), 0.02, 0.6, emis=0.35, shadow=False)
    for dx in (-1.4, 0.0, 1.4): box(o, T(wx + dx, 3.2, -6.12), 0.07, 1.3, 0.07, WHITE, 0.03, 0.4)
    box(o, T(wx, 3.2, -6.12), 1.4, 0.07, 0.07, WHITE, 0.03, 0.4)
    rnd = random.Random(5)
    for i in range(12):
        u = (rnd.random() + t * 0.15) % 1
        sph(o, T(wx + rnd.uniform(-1.2, 1.2), 4.4 - 2.4 * u, -6.27) @ S(0.045), WHITE, 0.2, 0.9, shadow=False)
    # garland
    for i in range(20):
        sph(o, T(-7.6 + i * 0.8, 5.2 - 0.25 * math.sin(math.pi * (i % 4) / 3), -6.05) @ S(0.11), BULBC[i % 6], 0.8, 1.6, shadow=False)
    # door on the left wall
    D = T(-8.98, 0, 1.6 - 0.8) @ RY(1.25 * door) @ T(0, 0, 0.8)
    box(o, D @ T(0, 1.6, 0), 0.1, 1.6, 0.8, C('#6B3A1E'), 0.04, 0.45)
    sph(o, D @ T(0.12, 1.5, 0.55) @ S(0.08), GOLD, 0.95)
    fireplace(o, t)
    if bunny_feet:
        for sx in (-1, 1):
            sph(o, T(-5.2 + sx * 0.12, 1.32 + 0.04 * math.sin(t * 12 + sx), -5.45) @ S(0.08, 0.05, 0.11), WHITE, 0.3)
        sph(o, T(-5.2, 1.45, -5.5) @ S(0.09), WHITE, 0.3)
    xtree(o, t)
    table(o, t, dessert, turkey_up, pot, sing, potface)
    for x, z, ry in ((-1.3, -2.55, 0), (0.3, -2.55, 0), (1.9, -2.55, 0), (-1.3, -0.55, math.pi), (1.9, -0.55, math.pi)):
        chair(o, x, z, ry)
    if ceil:
        box(o, T(0, CEIL + 0.08, -1.2), 9.4, 0.08, 5.3, C('#FFF6E6'), 0.02, 0.1, 0.12, shadow=False)
        cyl(o, T(0, CEIL - 0.25, -1.6) @ S(0.02, 0.25, 0.02), INK, 0.3)
        sph(o, T(0, CEIL - 0.55, -1.6) @ S(0.4, 0.2, 0.4), C('#FFE8B0'), 0.6, 1.8, shadow=False)

def grumble_hat(o, Hd, lift=0.0):
    H = Hd @ T(0, 0.42 + lift, 0) @ RZ(-0.12)
    cyl(o, H @ S(0.62, 0.03, 0.62), C('#5A2A6A'), 0.4)
    cyl(o, H @ T(0, 0.18, 0) @ S(0.34, 0.18, 0.34), C('#5A2A6A'), 0.4)
    cyl(o, H @ T(0, 0.06, 0) @ S(0.35, 0.05, 0.35), C('#C99A3B'), 0.6)
    for i in range(3): sph(o, H @ T(0.25 + 0.06 * i, 0.12, 0.2 - 0.08 * i) @ S(0.08), [PINK, RED, PINK][i], 0.4)

def grumble(o, t, x=GX, z=GZ, yaw=0.0, face=ANGRY, pose=None, k=None):
    kk_ = fl('grumble', t) if k is None else k
    R = float_root('grumble', x, z, yaw, kk_, t)
    pz = {**idle(t), **flpose(t, kk_), 'face': face, **(pose or {})}
    Hd = person(o, 'grumble', 'grumble', R, pz, t)
    for sx in (-1, 1): ring(o, Hd @ T(sx * 0.145, 0.03, 0.352), 0.105, C('#2A2A30'), 0.016)
    grumble_hat(o, Hd)
    return Hd

def grumble_x(t):
    """walk in from the door"""
    k = ramp(t, W_WALKED - 0.5, W_WALKED + 1.1)
    return -8.4 + (GX + 8.4) * k, (0 < k < 1)

def noodle_floor(o, t, face=HAM, arms=0.3, bounce=0.0, yaw=-0.5):
    noodle(o, T(NPX, bounce, NPZ) @ RY(yaw) @ S(0.62), {'face': face, 'arms': arms}, t=t)

def bunny_at(o, t, face=HAM):
    if t >= L15 - 0.2: return
    k = ramp(t, W_FLOATS6 - 0.1, W_FLOATS6 + 1.1)
    y = BUN0[1] + (CEIL - 1.3 - BUN0[1]) * k + 0.05 * math.sin(t * 3) * k
    if UD(t): return
    bunny(o, T(BUN0[0] + 0.4 * k, y, BUN0[2]) @ RY(-0.3) @ S(0.8), t, face, flap=0.6 * k, ear=1.0)

def milo_at(o, t, face=GRIN, pose=None, nood=None, nface=HAM, narms=0.3, yaw=0.0):
    s = sinkm(t)
    if UD(t):
        R = T(MX, CEIL, MZ) @ RZ(math.pi)
        pz = {**idle(t), 'face': face, **(pose or {})}
        Hd = person(o, 'milo', 'milo', R, pz, t)
        return Hd
    if s > 3.0: return None
    R = T(MX, -s, MZ) @ RY(yaw)
    pz = {**idle(t), 'face': face, **(pose or {})}
    if s < -0.5: pz.update(flpose(t, 1.0))
    Hd = person(o, 'milo', 'milo', R, pz, t)
    if nood is None: nood = t < L8 - 0.1
    if nood: noodle(o, R @ T(0.5, 1.88, 0.02) @ S(0.5), {'face': nface, 'arms': narms}, t=t)
    return Hd

def shades_floor(o):
    for sx in (-1, 1): box(o, T(MX + sx * 0.15, 0.06, MZ + 0.05), 0.12, 0.012, 0.075, INK, 0.02, 0.95, shadow=False)
    box(o, T(MX, 0.065, MZ + 0.05), 0.3, 0.01, 0.015, INK, 0.01, 0.9, shadow=False)

def family(o, t, faces=None, skip=(), cheer=0.0, look=None, dancek=0.0, ph=0.0):
    faces = faces or {}
    for i, (nm, (x, z, yaw)) in enumerate(POS.items()):
        if nm in skip: continue
        k = fl(nm, t)
        if look is not None: yaw = faceto(x, z, look[0], look[1])
        f = gface(nm, faces.get(nm, GRIN if k > 0.5 else HAPPY))
        pz = {**idle(t, i), **flpose(t, k, i), 'face': f}
        if nm == 'kid1': R = T(x, -0.55 * ramp(t, W_SINK3 - 0.05, W_SINK3 + 0.35), z) @ RY(yaw)
        else: R = float_root(nm, x, z, yaw, k, t, i)
        if cheer > 0: pz.update(aL=-2.6 * cheer, aR=-2.6 * cheer, sL=0.3, sR=0.3)
        if dancek > 0: pz.update(dance(t, i, f))
        person(o, nm, nm, R, pz, t)

def scene(t, faces=None, mface=GRIN, mpose=None, gface_=ANGRY, gpose=None, skip=(), dessert=None, extra=None, nfloor=None, nface=HAM, narms=0.3,
          cheer=0.0, dancek=0.0, look=None, sing=0.0, potface=GRIN, door=None, turkey_up=0.0, bfeet=False, ceil=True, nyaw=-0.5):
    o = []
    if dessert is None: dessert = t >= L9 - 0.4
    if door is None: door = ramp(t, W_WALKED - 1.0, W_WALKED - 0.4) * (1 - ramp(t, W_WALKED + 1.2, W_WALKED + 1.8))
    dining(o, t, dessert, turkey_up, sing=sing, potface=potface, door=door, bunny_feet=bfeet, ceil=ceil, hole=sinkm(t) > 0.03)
    family(o, t, faces, skip, cheer, look, dancek)
    if 'milo' not in skip: milo_at(o, t, mface, mpose)
    if sinkm(t) > 3.0 and t < W_POPPED: shades_floor(o)
    if nfloor is None: nfloor = t >= L8 - 0.1
    if nfloor and 'noodle' not in skip: noodle_floor(o, t, nface, narms, yaw=nyaw)
    if t >= W_WALKED - 0.6 and 'grumble' not in skip:
        gx, walking = grumble_x(t)
        if walking: grumble(o, t, gx, GZ, math.pi / 2, gface_, walk(t, 6.0, 0.45))
        else: grumble(o, t, GX, GZ, 0.6, gface_, gpose)
    if 'bunny' not in skip: bunny_at(o, t)
    if extra: extra(o, t)
    return o

def talkf(t, a, b, open_=GRIN, closed=HAPPY): return open_ if tk(t, a, b, 4.0) else closed

def ncu(t, a, b, face0=HAM, post=None, dist=2.0, mpose=None):
    o = scene(t, skip=('bunny',), nface=HAMSHOUT if tk(t, a, b, 5.0) else face0, narms=1.0 if a <= t <= b else 0.4, nyaw=0.25)
    p = (NPX, 0.62 * 0.33 + 0.05, NPZ)
    k = kk(t, a - 0.2, b + 0.3)
    c = cam((p[0] + 0.5, p[1] + 0.35, p[2] + dist), (p[0] - 0.05, p[1] - 0.12, p[2]), (p[0] + 0.4, p[1] + 0.3, p[2] + dist * 0.82), (p[0] - 0.05, p[1] - 0.1, p[2]), k, fov=40, t=t)
    return o, c, ENV_DIN, post or {}

# ================================================================ scenes
def s01(t):   # high angle onto the table: grandma compliments, a cousin floats on "float"
    o = scene(t, skip=('milo',), faces={'zoe': GRIN}, ceil=False)
    # a little demo: zoe rises on "float" then drops back (huss bounce)
    c = cam((0.0, 9.0, 6.5), (0.0, 0.8, -1.6), (0.0, 6.5, 6.0), (0.0, 1.2, -1.6), kk(t, 0.0, 2.6), fov=50, t=t)
    return o, c, ENV_DIN, {}

def hop(t):   # everybody hops on the huss beats
    return sum(pulse(t, h + 0.05, 0.45) for h in HU)

def s02(t):   # wide: the whole family hops on each huss, dan dribbles
    o = []
    dining(o, t)
    for i, (nm, (x, z, yaw)) in enumerate(POS.items()):
        f = gface(nm, GRIN)
        person(o, nm, nm, T(x, 0.5 * hop(t), z) @ RY(yaw), {**idle(t, i), 'face': f, 'aL': -2.4 * hop(t), 'aR': -2.4 * hop(t), 'sL': 0.3, 'sR': 0.3}, t)
    milo_at(o, t, GRIN, {'bounce': 0.5 * hop(t)})
    bunny(o, T(*BUN0) @ RY(-0.3) @ S(0.8) @ T(0, 0.3 * hop(t), 0), t, GRIN)
    c = cam((0.0, 3.4, 9.5), (0.0, 1.8, -1.2), (0.0, 3.2, 8.6), (0.0, 1.8, -1.2), kk(t, HU[0] - 0.1, HU[1]), fov=52, t=t, shake=0.05 * hop(t))
    return o, c, ENV_DIN, FL(t, HU[0] + 0.05)

def s03(t):   # close on Dan dribbling a ball on the huss beats
    o = []
    dining(o, t)
    x, z, yaw = POS['dan']
    b = dribble(t, HU[1], 0.45, 1.0)
    person(o, 'dan', 'dan', T(x, 0.3 * hop(t), z) @ RY(0.5), {**idle(t), 'face': GRIN, 'aR': -0.6, 'sR': 0.2}, t)
    ball(o, (x + 0.55, b, z + 0.45), spin=t * 6)
    person(o, 'zoe', 'zoe', T(-3.5, 0.3 * hop(t), -1.4) @ RY(0.9), {**idle(t), 'face': GIRLLAUGH, 'aL': -2.4 * hop(t), 'aR': -2.4 * hop(t)}, t)
    c = cam((x + 2.2, 1.9, z + 5.2), (x + 0.2, 1.4, z), (x + 1.8, 1.8, z + 4.4), (x + 0.2, 1.4, z), kk(t, HU[1] - 0.1, L3), fov=46, t=t, shake=0.04 * hop(t))
    return o, c, ENV_DIN, FL(t, HU[1] + 0.05) if t < HU[2] else FL(t, HU[2] + 0.05)

KX, KZ = POS['kid1'][0], POS['kid1'][1]
def s04(t):   # [suspense] cousin kid1 admires himself in a shiny ornament
    o = scene(t, skip=(), faces={'kid1': GRIN})
    sph(o, T(KX - 0.4, 1.6, KZ + 0.6) @ S(0.22), C('#E8E8F8'), 0.98)
    c = cam((KX - 1.2, 1.9, KZ + 5.0), (KX, 1.6, KZ), (KX - 1.0, 1.85, KZ + 4.0), (KX, 1.6, KZ), kk(t, L3 - 0.1, W_SINK3), fov=44, t=t)
    return o, c, ENV_GRUM, {}

def s05(t):   # ... he sinks into the floor to the knees
    o = scene(t, faces={'kid1': SHOCK if t > W_SINK3 else GRIN})
    puff(o, (KX, 0.1, KZ), t, W_SINK3 + 0.05, n=12, r=0.8)
    c = cam((KX - 0.6, 1.0, KZ + 4.2), (KX, 0.9, KZ), (KX - 0.5, 0.9, KZ + 3.6), (KX, 0.8, KZ), kk(t, W_SINK3 - 0.3, W_SINK3 + 0.5), fov=46, t=t, shake=0.05 * pulse(t, W_SINK3 + 0.1, 0.3))
    return o, c, ENV_DIN, {}

GPX, GPZ = POS['grandpa'][0], POS['grandpa'][1]
def s06(t):   # grandma tells grandpa "nice sweater"
    o = scene(t, faces={'granny': talkf(t, W_NICE4, W_NICE4 + 0.8, GIRLLAUGH, GIRL), 'grandpa': BLUSH if t > W_NICE4 + 0.3 else HAPPY}, skip=('milo',))
    c = cam((GPX - 0.6, 2.2, GPZ + 6.0), (GPX - 0.8, 1.9, GPZ), (GPX - 0.5, 2.1, GPZ + 5.0), (GPX - 0.8, 1.9, GPZ), kk(t, L4 - 0.1, W_BONK - 0.5), fov=44, t=t)
    return o, c, ENV_DIN, {}

def s07(t):   # low angle: grandpa floats up and bonks the ceiling
    o = scene(t, faces={'grandpa': WINCE if t > W_BONK else STAR}, skip=('milo',))
    stars(o, (GPX, CEIL - 0.2, GPZ), t, 5, 0.5) if t > W_BONK else None
    c = cam((GPX + 0.8, 1.0, GPZ + 6.2), (GPX, 3.6, GPZ), (GPX + 0.7, 1.0, GPZ + 5.6), (GPX, 4.4, GPZ), kk(t, W_BONK - 0.8, W_BONK + 0.1), fov=50, t=t, shake=0.08 * pulse(t, W_BONK, 0.3))
    return o, c, ENV_DIN, FL(t, W_BONK, 0.2)

def s08(t):   # mom: "you're so sweet" to the cousins
    o = scene(t, faces={'mom': talkf(t, W_SWEET, W_SWEET + 0.7, GIRLLAUGH, GIRL), 'lil': BLUSH, 'zoe': BLUSH, 'dan': BLUSH})
    c = cam((1.2, 2.6, 6.8), (2.4, 1.8, -1.8), (1.4, 2.5, 6.0), (2.6, 1.8, -1.8), kk(t, L5 - 0.1, W_BOUNCE), fov=48, t=t)
    return o, c, ENV_DIN, {}

def s09(t):   # the cousins bounce on the ceiling like balloons
    o = scene(t)
    c = cam((0.0, 1.4, 8.0), (0.0, 4.4, -1.4), (0.0, 1.6, 7.0), (0.0, 4.6, -1.4), kk(t, W_BOUNCE - 0.3, L6), fov=56, t=t)
    return o, c, ENV_DIN, {}

def s10(t):   # everyone coos at the bunny on the table
    o = scene(t, faces={'granny': GIRLLAUGH, 'mom': GIRLLAUGH})
    x, y, z = BUN0
    c = cam((x + 0.3, 1.7, z + 3.2), (x, 1.3, z), (x + 0.2, 1.6, z + 2.6), (x, 1.35, z), kk(t, L6 - 0.1, W_FLOATS6 + 0.3), fov=44, t=t)
    return o, c, ENV_DIN, {}

def s11(t):   # the bunny floats up, ear flapping, hearts
    o = scene(t)
    x, y, z = BUN0
    yy = y + (CEIL - 1.3 - y) * ramp(t, W_FLOATS6 - 0.1, W_FLOATS6 + 1.1)
    if t > W_CUTE - 0.2: sparkle(o, (x + 0.4, yy + 0.6, z), t, 6, 0.7, PINK, 0.08)
    c = cam((x + 0.4, 2.2, z + 5.0), (x + 0.3, yy + 0.4, z), (x + 0.4, 2.6, z + 4.6), (x + 0.3, yy + 0.4, z), kk(t, W_FLOATS6, L7), fov=48, t=t)
    return o, c, ENV_DIN, {}

COOL = {'lean': -0.12, 'aL': -1.5, 'aR': -1.5, 'sL': -0.1, 'sR': -0.1}
def s12(t):   # low angle: Milo, the smoothest guy here, finger guns
    o = scene(t, mface=SMUG if t < A('smoothest') else GRIN, mpose=COOL, skip=('bunny',))
    c = cam((MX + 1.0, 0.9, MZ + 5.0), (MX, 1.9, MZ), (MX + 0.8, 0.9, MZ + 4.2), (MX, 2.0, MZ), kk(t, L7 - 0.1, W_JACK), fov=46, t=t)
    return o, c, ENV_DIN, {}

def s13(t):   # close: "nice jacket, me" (pats jacket) / "great braids, me" (touches braids), sinking each time
    pz = {'aR': -1.0, 'eR': 1.6, 'sR': -0.2} if t < W_BRAIDS else {'aR': -2.6, 'eR': 1.6, 'sR': 0.2}
    o = scene(t, mface=SMUG, mpose=pz, skip=('bunny',), nfloor=False)
    s = sinkm(t)
    puff(o, (MX, 0.1, MZ), t, W_JACK + 0.3, n=10, r=0.7); puff(o, (MX, 0.1, MZ), t, W_BRAIDS + 0.35, n=10, r=0.7)
    c = cam((MX + 0.5, 2.0 - s, MZ + 5.0), (MX, 1.75 - s, MZ), (MX + 0.4, 1.9 - s, MZ + 4.2), (MX, 1.75 - s, MZ), kk(t, W_JACK - 0.1, L8), fov=42, t=t,
            shake=0.04 * (pulse(t, W_JACK + 0.3, 0.3) + pulse(t, W_BRAIDS + 0.35, 0.3)))
    return o, c, ENV_DIN, {}

def s14(t):   # [confused] wide: he sinks a little more, everyone on the ceiling looks down
    o = scene(t, mface=SHOCK if t > W_SINK8 else SIDEEYE, faces={'zoe': SHOCK, 'lil': SHOCK, 'dan': SHOCK, 'grandpa': SHOCK}, skip=('bunny',))
    puff(o, (MX, 0.1, MZ), t, W_SINK8 + 0.05, n=12, r=0.8)
    c = cam((MX - 0.6, 3.6, MZ + 7.5), (MX - 0.3, 2.0, MZ - 1.0), (MX - 0.5, 3.4, MZ + 6.5), (MX - 0.3, 1.8, MZ - 1.0), kk(t, L8 - 0.1, N1), fov=54, t=t, shake=0.05 * pulse(t, W_SINK8 + 0.1, 0.3))
    return o, c, ENV_DIN, {}

def s15(t): return ncu(t, N1, N1E - 0.4)   # Noodle: "Bro is a plant."

def s16(t):   # dessert arrives: wide over the table (cake)
    o = scene(t, mface=SAD, skip=('bunny',))
    c = cam((0.6, 3.0, 6.2), (0.5, 1.0, -1.2), (0.6, 2.8, 5.4), (0.5, 1.0, -1.0), kk(t, L9 - 0.2, W_BELLY - 0.8), fov=50, t=t)
    return o, c, ENV_DIN, {}

def s17(t):   # stuck up to the belly, eating cake glumly
    o = scene(t, mface=SAD, mpose={'aR': -1.2, 'eR': 1.4})
    s = sinkm(t)
    c = cam((MX + 0.5, 1.2, MZ + 3.8), (MX, 0.85, MZ), (MX + 0.4, 1.1, MZ + 3.2), (MX, 0.85, MZ), kk(t, W_BELLY - 0.8, L10), fov=44, t=t)
    return o, c, ENV_DIN, {}

def s18(t):   # LOW ANGLE: the door swings open, Aunt Grumble stomps in
    o = scene(t, faces={k: SHOCK for k in POS}, mface=SHOCK)
    gx, _ = grumble_x(t)
    c = cam((-5.2, 0.6, 4.6), (gx, 2.2, GZ), (-4.8, 0.6, 4.2), (gx, 2.3, GZ), kk(t, L10 - 0.1, W_NEVER), fov=50, t=t, shake=0.03 * abs(math.sin(t * 6)) * (t < W_WALKED + 1.1))
    return o, c, ENV_GRUM, FL(t, W_WALKED - 0.6, 0.2)

def s19(t):   # close on Aunt Grumble's sour face; never said one nice thing
    o = scene(t, gface_=SIDEEYE if t < A('nice', W_NEVER) else ANGRY)
    gx, _ = grumble_x(t)
    c = cam((gx + 1.4, 1.7, GZ + 4.2), (gx, 2.45, GZ), (gx + 1.1, 1.75, GZ + 3.4), (gx, 2.5, GZ), kk(t, W_NEVER - 0.1, L11), fov=42, t=t)
    return o, c, ENV_GRUM, {}

def s20(t):   # LOW ANGLE: "Cold gravy. Crooked tree." she points
    pz = {'aR': -1.6, 'sR': 0.1} if t < W_TREE else {'aL': -1.6, 'sL': -0.1}
    o = scene(t, gface_=YELL if tk(t, L11, W_WHY, 4.0) else ANGRY, gpose=pz)
    c = cam((GX + 0.8, 0.7, GZ + 4.0), (GX, 2.5, GZ), (GX + 0.6, 0.7, GZ + 3.4), (GX, 2.6, GZ), kk(t, L11 - 0.1, W_WHY), fov=48, t=t, shake=0.04 * pulse(t, W_TREE, 0.3))
    return o, c, ENV_GRUM, {}

def s21(t):   # "why is that boy in the carpet?" points at Milo; Milo's sheepish grin
    o = scene(t, gface_=ANGRY, gpose={'aR': -1.5, 'sR': -0.3}, mface=BLUSH if t < W_CARPET1 else SHOCK)
    c = cam((MX - 1.6, 1.6, MZ + 4.4), (MX - 1.0, 1.4, MZ - 0.1), (MX - 1.4, 1.5, MZ + 3.6), (MX - 0.9, 1.3, MZ - 0.1), kk(t, W_WHY - 0.1, L12), fov=50, t=t)
    return o, c, ENV_GRUM, {}

def s22(t):   # [whisper] wide: everybody up on the ceiling, a dark circle around Aunt Grumble
    o = scene(t, faces={k: SCARED for k in POS}, gface_=ANGRY)
    c = cam((-0.8, 2.6, 9.4), (-0.8, 3.0, -1.0), (-0.8, 2.5, 8.4), (-0.8, 3.0, -1.0), kk(t, L12 - 0.1, L13), fov=56, t=t)
    return o, c, ENV_GRUM, {}

def s23(t):   # he tries to climb out, pushing on the carpet
    w = math.sin(t * 14)
    o = scene(t, mface=DETER, mpose={'aL': -1.9 + 0.2 * w, 'aR': -1.9 - 0.2 * w, 'sL': 0.5, 'sR': 0.5, 'bounce': 0.05 * abs(w)})
    c = cam((MX + 0.4, 1.4, MZ + 3.6), (MX, 0.9, MZ), (MX + 0.3, 1.3, MZ + 3.0), (MX, 0.9, MZ), kk(t, L13 - 0.1, W_TRY), fov=44, t=t)
    return o, c, ENV_GRUM, {}

def s24(t):   # "nice try, me"... sinks to his chin (cry)
    o = scene(t, mface=SMUG if t < W_SANK else CRY)
    s = sinkm(t)
    puff(o, (MX, 0.1, MZ), t, W_SANK + 0.05, n=12, r=0.8)
    c = cam((MX + 0.3, 1.2, MZ + 3.4), (MX, 0.8, MZ), (MX + 0.25, 0.7, MZ + 2.6), (MX, 0.4, MZ), kk(t, W_TRY - 0.1, W_SANK + 0.6), fov=44, t=t, shake=0.05 * pulse(t, W_SANK + 0.1, 0.3))
    return o, c, ENV_GRUM, {}

def s25(t):   # [loud] "I look so good" one last time... gone (down the hole)
    o = scene(t, mface=SMUG)
    puff(o, (MX, 0.1, MZ), t, W_LAST + 0.1, n=16, r=1.0)
    c = cam((MX + 0.2, 0.55, MZ + 2.6), (MX, 0.25, MZ), (MX + 0.15, 0.5, MZ + 2.2), (MX, 0.2, MZ), kk(t, L14 - 0.1, W_ONLY), fov=42, t=t, shake=0.06 * pulse(t, W_LAST + 0.15, 0.4))
    return o, c, ENV_GRUM, FL(t, W_LAST + 0.1, 0.25)

def s26(t):   # top-down: only his shades left on the carpet, slow push in
    o = scene(t)
    c = cam((MX + 0.05, 3.2, MZ + 1.0), (MX, 0.0, MZ), (MX + 0.04, 2.0, MZ + 0.7), (MX, 0.0, MZ), kk(t, W_ONLY - 0.1, HEL), fov=44, t=t, sway=0.2)
    return o, c, ENV_GRUM, {}

def s27(t):   # {helly}: hard cut, extreme deadpan close-up of Noodle, dark and desaturated
    o = scene(t, nface=HAMFLAT, narms=0.0, skip=('bunny',), nyaw=0.1)
    p = (NPX, 0.62 * 0.33 + 0.05, NPZ)
    c = cam((p[0] + 0.12, p[1] + 0.12, p[2] + 1.25), (p[0] - 0.02, p[1] - 0.06, p[2]), (p[0] + 0.1, p[1] + 0.1, p[2] + 1.0), (p[0] - 0.02, p[1] - 0.05, p[2]), kk(t, HEL - 0.2, HELE), fov=38, t=t, sway=0.0)
    return o, c, ENV_GRUM, HELLY

def s28(t):   # Grandma at the fireplace: bunny feet dangling in the chimney
    o = scene(t, skip=('granny', 'bunny'), bfeet=True)
    person(o, 'granny', 'granny', T(-3.9, 0, -5.0) @ RY(-1.75), {**idle(t), 'face': SCARED, 'aL': -0.6, 'aR': -0.6, 'sL': 0.8, 'sR': 0.8}, t)
    c = cam((-7.4, 1.9, -1.6), (-4.5, 1.6, -5.2), (-7.1, 1.8, -2.1), (-4.5, 1.6, -5.2), kk(t, L15 - 0.1, W_CHIM), fov=48, t=t)
    return o, c, ENV_DIN, {}

def roofhouse(o, t):
    ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), SNOW, gloss=0.1)
    box(o, T(0, 2.2, 0), 4.2, 2.2, 3.4, C('#E8C090'), 0.04, 0.2)
    for sx in (-1, 1):
        box(o, T(sx * 2.2, 5.3, 0) @ RZ(sx * -0.62), 2.9, 0.15, 3.6, C('#8E2E2E'), 0.04, 0.3)
        box(o, T(sx * 2.2, 5.45, 0) @ RZ(sx * -0.62), 2.9, 0.06, 3.6, SNOW, 0.04, 0.2, shadow=False)
    box(o, T(-2.2, 6.6, -0.6), 0.5, 1.3, 0.5, C('#B0553A'), 0.03, 0.2, checker=0.3)
    box(o, T(-2.2, 7.95, -0.6), 0.58, 0.08, 0.58, SNOW, 0.03, 0.2)
    for x, y in ((-2.4, 2.6), (2.4, 2.6), (0.0, 2.6)):
        box(o, T(x, y, 3.42), 0.6, 0.6, 0.03, C('#FFD98A'), 0.02, 0.3, 1.4, shadow=False)
    for i in range(30):
        rnd = random.Random(i)
        sph(o, T(rnd.uniform(-18, 18), rnd.uniform(9, 22), rnd.uniform(-25, -12)) @ S(0.08), WHITE, 0.2, 2.5, shadow=False)
    snowfall(o, t, 0, 2, 8, 5, 30, 10)

def s29(t):   # exterior: the bunny stuck in the chimney, ear wiggling
    o = []
    roofhouse(o, t)
    bunny(o, T(-2.2, 7.78, -0.6) @ S(0.9), t, HAMSHOUT if t > W_CHIM else HAM, flap=0.3, ear=1.0)
    c = cam((-0.6, 7.2, 5.0), (-2.2, 7.8, -0.6), (-0.9, 7.6, 4.0), (-2.2, 8.0, -0.6), kk(t, W_CHIM - 0.6, PAT), fov=48, t=t)
    return o, c, ENV_EXT, {}

def s30(t):   # {patryk}: Grandma yells up the chimney, shout rings
    o = scene(t, skip=('granny', 'bunny'), bfeet=True)
    gx, gz = -3.9, -5.0
    gy_ = -1.75
    Hd = person(o, 'granny', 'granny', T(gx, 0, gz) @ RY(gy_), {'face': YELL, 'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4, 'nod': -0.3}, t)
    rings(o, (gx - 0.4, 2.4, gz - 0.2), t, PAT + 0.1, 3, yaw=gy_)
    rings(o, (gx - 0.4, 2.4, gz - 0.2), t, PAT + 0.6, 3, yaw=gy_)
    c = cam((gx - 3.1, 1.7, gz + 3.0), (gx - 0.4, 2.0, gz - 0.2), (gx - 2.8, 1.7, gz + 2.5), (gx - 0.4, 2.05, gz - 0.2), kk(t, PAT - 0.1, L16), fov=48, t=t, shake=0.05 * pulse(t, PAT + 0.15, 0.4))
    return o, c, ENV_DIN, FL(t, PAT + 0.1)

def s31(t):   # low angle: everybody on the ceiling now (grandma + mom rise too)
    o = scene(t, faces={k: SCARED for k in POS}, skip=('bunny',))
    c = cam((0.0, 0.8, 7.2), (0.0, 4.6, -1.6), (0.0, 0.8, 6.4), (0.0, 4.7, -1.6), kk(t, L16 - 0.3, W_ONLY16), fov=58, t=t)
    return o, c, ENV_GRUM, {}

def s32(t):   # Aunt Grumble alone on the floor, arms crossed
    o = scene(t, gface_=SIDEEYE, gpose={'aL': -1.3, 'aR': -1.3, 'sL': -0.5, 'sR': -0.5, 'eL': 1.2, 'eR': 1.2}, skip=('bunny',))
    c = cam((GX + 0.8, 1.9, GZ + 5.2), (GX, 1.8, GZ), (GX + 0.6, 1.85, GZ + 4.4), (GX, 1.85, GZ), kk(t, W_ONLY16 - 0.1, N2), fov=46, t=t)
    return o, c, ENV_GRUM, {}

def s33(t): return ncu(t, N2, N2E - 0.4)   # Noodle: "Bro... say something nice."

def s34(t):   # the hole: shout rings come out of the floor, "Aunt Grumble! Nice hat!"
    o = scene(t)
    rings(o, (MX, 0.2, MZ), t, W_YELLED + 0.1, 3, yaw=0.0)
    for k in range(3):
        d = t - W_YELLED - 0.25 - 0.2 * k
        if 0 <= d < 0.7:
            r = 0.4 + 2.5 * d
            tor(o, T(MX, 0.06 + 0.4 * d, MZ) @ S(r, 0.03, r * 0.8), C('#FFF6C8'), 0.2, 1.6 * (1 - d / 0.7))
    c = cam((MX + 0.6, 2.4, MZ + 3.2), (MX, 0.2, MZ), (MX + 0.5, 2.1, MZ + 2.7), (MX, 0.2, MZ), kk(t, L17 - 0.1, W_HAT - 0.3), fov=46, t=t, shake=0.04 * pulse(t, W_YELLED + 0.2, 0.4))
    return o, c, ENV_GRUM, {}

def s35(t):   # close on Aunt Grumble: "Nice hat!" the hat glitters
    o = scene(t, gface_=SHOCK if t > W_HAT else ANGRY)
    if t > W_HAT - 0.1: sparkle(o, (GX, 3.3, GZ), t, 7, 0.6, GOLD, 0.07)
    c = cam((GX + 0.7, 2.6, GZ + 3.4), (GX, 2.75, GZ), (GX + 0.6, 2.65, GZ + 2.9), (GX, 2.8, GZ), kk(t, W_HAT - 0.6, L18), fov=42, t=t)
    return o, c, ENV_GRUM, {}

def s36(t):   # she starts to float for the first time ever, shocked
    o = scene(t, gface_=SHOCK, gpose={'sL': 0.7, 'sR': 0.7})
    y = fl('grumble', t) * (CEIL - 2.72 * 1.14)
    c = cam((GX + 1.2, 1.4 + 0.5 * y, GZ + 4.6), (GX, 2.2 + y, GZ), (GX + 1.0, 1.5 + 0.6 * y, GZ + 4.0), (GX, 2.3 + y, GZ), kk(t, L18 - 0.1, W_FLOATED + 0.2), fov=46, t=t)
    return o, c, ENV_DIN, {}

def s37(t):   # low angle: floating, she SMILES; warm light comes back
    o = scene(t, gface_=GIRL if t < W_SMILED else GIRLLAUGH)
    y = fl('grumble', t) * (CEIL - 2.72 * 1.14)
    if t > W_SMILED: sparkle(o, (GX, 2.6 + y, GZ), t, 6, 0.8, C('#FFF2B0'), 0.07)
    c = cam((GX + 1.0, 1.0, GZ + 4.4), (GX, 2.5 + y, GZ), (GX + 0.8, 1.0, GZ + 3.8), (GX, 2.6 + y, GZ), kk(t, W_FLOATED - 0.1, L19), fov=48, t=t)
    return o, c, env_mix(ENV_GRUM, ENV_DIN, ramp(t, W_SMILED - 0.2, W_SMILED + 0.6)), {}

def s38(t):   # [whisper] "Fine... nice jacket, boy." looking down at the hole, wink
    o = scene(t, gface_=talkf(t, L19, W_JACK19 + 0.5, GIRLLAUGH, GIRL), gpose={'nod': 0.35})
    y = fl('grumble', t) * (CEIL - 2.72 * 1.14)
    c = cam((GX + 1.6, 1.4, GZ + 4.6), (GX + 0.7, 1.8 + 0.6 * y, GZ), (GX + 1.4, 1.4, GZ + 4.0), (GX + 0.7, 1.8 + 0.6 * y, GZ), kk(t, L19 - 0.1, L20), fov=52, t=t)
    return o, c, ENV_DIN, {}

def s39(t):   # POP! Milo bursts out of the floor like a cork
    o = scene(t, mface=STAR, mpose={'aL': -2.8, 'aR': -2.8, 'sL': 0.2, 'sR': 0.2})
    puff(o, (MX, 0.2, MZ), t, W_POPPED + 0.02, n=22, r=1.4)
    confetti(o, (MX, 0.3, MZ), t - W_POPPED, n=50, seed=2, spread=5)
    c = cam((MX + 0.6, 1.4, MZ + 5.0), (MX, 1.4, MZ), (MX + 0.5, 1.8, MZ + 4.6), (MX, 2.4, MZ), kk(t, W_POPPED - 0.1, W_CORK + 0.2), fov=50, t=t, shake=0.1 * pulse(t, W_POPPED + 0.05, 0.4))
    return o, c, ENV_DIN, FL(t, W_POPPED + 0.02, 0.3)

def s40(t):   # he shoots straight to the ceiling: bonk, stars
    o = scene(t, mface=STAR if t < W_CEIL20 else WINCE, mpose={'aL': -2.8, 'aR': -2.8, 'sL': 0.2, 'sR': 0.2})
    if t > W_CEIL20: stars(o, (MX, CEIL - 0.3, MZ), t, 5, 0.5)
    c = cam((MX + 0.5, 1.2, MZ + 5.0), (MX, 3.6, MZ), (MX + 0.4, 1.1, MZ + 4.6), (MX, 4.6, MZ), kk(t, W_CORK, W_CEIL20 + 0.2), fov=52, t=t, shake=0.09 * pulse(t, W_CEIL20, 0.35))
    return o, c, ENV_DIN, FL(t, W_CEIL20, 0.2)

def s41(t):   # wide from below: the whole family cheering upside down on the ceiling
    o = scene(t, mface=GRIN, mpose={'aL': 2.6, 'aR': 2.6}, gface_=GIRLLAUGH, cheer=1.0)
    confetti(o, (0, CEIL - 0.3, 0), t - W_CHEERED, n=60, seed=4, spread=6)
    c = cam((0.0, 0.7, 7.6), (0.0, 4.0, -1.0), (0.0, 0.8, 6.8), (0.0, 4.1, -1.0), kk(t, L21 - 0.1, W_POTATO), fov=60, t=t)
    return o, c, ENV_DIN, {}

def s42(t):   # the potato on the table starts singing
    sing = ramp(t, W_SANG, W_SANG + 0.2) * (0.5 + 0.5 * math.sin(t * 11))
    o = scene(t, sing=sing, potface=GRIN)
    x, z = 1.2, -1.65
    c = cam((x + 0.2, 1.5, z + 2.6), (x, 1.45, z), (x + 0.15, 1.45, z + 2.1), (x, 1.45, z), kk(t, W_POTATO - 0.3, PAPA), fov=44, t=t)
    return o, c, ENV_DIN, {}

def s43(t):   # {papa_fritas}: potato sings, notes, flashing light
    sing = 0.5 + 0.5 * math.sin(t * 11)
    o = scene(t, sing=sing, potface=GRIN, dancek=1.0, gface_=GIRLLAUGH)
    x, z = 1.2, -1.65
    notes(o, (x + 0.15, 1.9, z + 0.2), t, [PAPA + 0.1, PAPA + 0.6, PAPA + 1.1])
    c = cam((x + 0.5, 1.9, z + 3.0), (x, 1.6, z), (x + 0.4, 1.85, z + 2.5), (x, 1.6, z), kk(t, PAPA - 0.1, PAPA + 1.5), fov=46, t=t)
    return o, c, ENV_DIN, {'flash': 0.08 * (0.5 + 0.5 * math.sin(t * 12))}

def s44(t):   # party: everybody dances upside down, confetti
    o = scene(t, dancek=1.0, mface=GRIN, mpose=dance(t, 0.3, GRIN), gface_=GIRLLAUGH, sing=0.5 + 0.5 * math.sin(t * 11))
    confetti(o, (0, CEIL - 0.3, 0), t - PAPA - 1.0, n=70, seed=6, spread=7)
    c = cam((0.5, 1.6, 8.6), (0.3, 3.6, -1.0), (0.5, 1.5, 7.8), (0.3, 3.7, -1.0), kk(t, PAPA + 1.4, L22), fov=58, t=t)
    return o, c, ENV_DIN, {'flash': 0.06 * (0.5 + 0.5 * math.sin(t * 12))}

def mplate(o, t, drop0=None):
    """Milo's plate (upside down he holds it up to the ceiling): food falls off"""
    px, py, pz = MX + 0.55, CEIL - 1.35, MZ + 0.5
    cyl(o, T(px, py, pz) @ S(0.25, 0.015, 0.25), WHITE, 0.6)
    if drop0 is not None:
        for i in range(6):
            d = t - drop0 - 0.12 * i
            y = py - 0.06 if d < 0 else max(1.0, py - 0.06 - 4.9 * d * d)
            sph(o, T(px - 0.12 + 0.05 * i, y, pz + 0.03 * (i % 3)) @ S(0.05), [C('#4CB050'), C('#F4E6C4'), TURK][i % 3], 0.4)

def s45(t):   # [sad] Milo lives on the ceiling now (upside down, sad)
    o = scene(t, mface=SAD, mpose={'aR': 2.2, 'eR': 0.6}, skip=())
    mplate(o, t)
    c = cam((MX + 0.6, 3.0, MZ + 4.4), (MX, 4.6, MZ), (MX + 0.5, 3.1, MZ + 3.8), (MX, 4.6, MZ), kk(t, L22 - 0.1, W_DINNER), fov=46, t=t)
    return o, c, ENV_DIN, {}

def s46(t):   # the dinner falls off his plate onto the table
    o = scene(t, mface=CRY, mpose={'aR': 2.2, 'eR': 0.6})
    mplate(o, t, W_DINNER + 0.3)
    c = cam((MX + 1.6, 2.0, MZ + 5.4), (MX + 0.4, 3.0, MZ), (MX + 1.4, 2.0, MZ + 4.8), (MX + 0.4, 2.8, MZ), kk(t, W_DINNER - 0.2, N3), fov=56, t=t)
    return o, c, ENV_DIN, {}

def s47(t): return ncu(t, N3, N3E - 0.3, face0=GRIN)   # Noodle: "Bro... nice jacket."

def s48(t):   # Aunt Grumble compliments the turkey, which floats up off the table
    k = ramp(t, W_COMPL, W_TURKEY + 0.6)
    o = scene(t, turkey_up=1.0, gface_=talkf(t, W_COMPL, W_TURKEY + 0.4, GIRLLAUGH, GIRL))
    y = 0.99 + (CEIL - 1.0 - 0.99) * k
    turkey(o, T(-0.3, y, -1.6) @ RY(t * 0.8) @ RZ(0.2 * math.sin(t * 3)))
    if k > 0: sparkle(o, (-0.3, y + 0.3, -1.6), t, 6, 0.6, GOLD, 0.06)
    c = cam((-0.4, 1.6, 4.8), (-0.3, 1.8 + 0.8 * k, -1.6), (-0.4, 1.4, 4.2), (-0.3, 2.4 + 1.2 * k, -1.6), kk(t, L23 - 0.1, W_SPACE - 0.4), fov=54, t=t)
    return o, c, ENV_DIN, {}

def s49(t):   # space: the turkey drifts past the moon, the snowy town far below
    o = []
    for i in range(80):
        rnd = random.Random(i + 3)
        sph(o, T(rnd.uniform(-30, 30), rnd.uniform(-10, 30), rnd.uniform(-40, -20)) @ S(0.1), WHITE, 0.2, 2.6 + 0.6 * math.sin(t * 3 + i), shadow=False)
    sph(o, T(4.0, 5.0, -14) @ S(2.6), C('#F2F0E0'), 0.2, 0.9, shadow=False)
    for x, y, r in ((3.0, 5.8, 0.5), (4.8, 4.2, 0.4), (4.4, 6.2, 0.3)):
        sph(o, T(x, y, -11.5) @ S(r, r, 0.1), C('#D0CCB8'), 0.2, 0.6, shadow=False)
    sph(o, T(0, -38, -20) @ S(36), C('#E8F0FF'), 0.2, 0.25)
    d = t - W_SPACE + 1.0
    turkey(o, T(-1.0 + 0.5 * d, 1.6 + 0.2 * d, -2.0) @ RY(t * 1.1) @ RX(0.4 * math.sin(t)) @ S(1.4), glow=0.15)
    c = cam((0.0, 1.8, 6.0), (0.0, 2.2, -4.0), (0.0, 2.0, 5.2), (0.0, 2.4, -4.0), kk(t, L23 + 2.0, VO_END + 1.3), fov=50, t=t)
    return o, c, ENV_SPACE, {}

def s50(t): return s49(t)   # end card

END0 = VO_END + 0.3
TOTAL = round(END0 + 1.0, 2)
B = [0.0, HU[0] - 0.1, HU[1] - 0.1, L3 - 0.1, W_SINK3 - 0.35, L4 - 0.1, W_BONK - 0.8, L5 - 0.1, W_BOUNCE - 0.3, L6 - 0.1, W_FLOATS6,
     L7 - 0.1, W_JACK - 0.1, L8 - 0.1, N1 - 0.1, L9 - 0.2, W_BELLY - 0.8, L10 - 0.1, W_NEVER - 0.1, L11 - 0.1, W_WHY - 0.1, L12 - 0.1,
     L13 - 0.1, W_TRY - 0.1, L14 - 0.1, W_ONLY - 0.1, HEL - 0.15, L15 - 0.15, W_CHIM - 0.6, PAT - 0.1, L16 - 0.15, W_ONLY16 - 0.1,
     N2 - 0.1, L17 - 0.1, W_HAT - 0.5, L18 - 0.05, W_FLOATED - 0.1, L19 - 0.1, L20 - 0.1, W_CORK, L21 - 0.1, W_POTATO - 0.3, PAPA - 0.1,
     PAPA + 1.5, L22 - 0.1, W_DINNER - 0.2, N3 - 0.1, L23 - 0.1, W_SPACE - 0.5, END0, TOTAL]
B = [round(b, 2) for b in B]
FNS = [globals()['s%02d' % i] for i in range(1, 51)]
assert len(B) == len(FNS) + 1, (len(B), len(FNS))
assert all(B[i] < B[i + 1] for i in range(len(B) - 1)), B
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['float.'], ['sink'], ['Nice', 'hat!"'], ['cork'], ['What', 'the', 'helly,', 'bruv?'], ['space']]
EPISODE = 20
