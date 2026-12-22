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
# ======================================================================== Episode 21: the bus goes wherever the loudest kid yells
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['lil'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), hair=C('#3B2416'), hairstyle='pony', face=GIRL, scale=0.92)
GIRLS = ('zoe', 'lil', 'kid2')
BUSY = C('#FFC21A'); BUSD = C('#E0A010'); SEATC = C('#3E8E5A'); RUB = C('#5A5E6A'); ASPH = C('#4A4E5A'); ORANGE = C('#E8873A')
GREEN = C('#35C25A'); WOOD = C('#8B5A2B')
ENV_EXT = env_mix(ENV_DAY, ENV_ROOM, 0.15)
ENV_IN = env_mix(ENV_ROOM, ENV_DAY, 0.35)
ENV_SUS = env_mix(ENV_IN, ENV_GLOOM, 0.45)
ENV_SCH = env_mix(ENV_DAY, ENV_GLOOM, 0.5)
FLOOR = 0.6; CEILY = 3.95

def gface(nm, f):
    if nm in GIRLS:
        if f in (GRIN, STAR): return GIRLLAUGH
        if f in (SHOCK, VSHOCK): return SCARED
        if f == HAPPY: return GIRL
        if f == SMUG: return GIRL
    return f

# ---------------------------------------------------------------- word times
L1 = A('In'); W_LOUD = A('loudest'); W_YELLS1 = A('yells.')
HU = [A('Huss'), A('Huss', A('Huss') + 0.1)]; HU.append(A('Huss', HU[1] + 0.1))
L3 = A('But'); W_NOBODY = A('nobody', L3); W_STRAIGHT = A('straight'); W_SCHOOL3 = A('school.', L3)
L4 = A('Dan'); W_BASK = A('"Basketball'); W_DROVE4 = A('drove', L4); W_COURT = A('court.')
L5 = A('Zoe'); W_BEACH = A('"Beach'); W_PARKED5 = A('parked', L5); W_OCEAN = A('ocean.'); W_DEC = A('December.')
L6 = A('Me?'); W_SMOOTH = A('smoothest'); L7 = A('I', A('bus.', L6)); W_LEAN = A('lean'); W_BRAIDS = A('braids,'); W_OTHERS = A('others')
N1 = A('Bro', L7); N1E = A('library.') + 0.7
L8 = A('Then', N1); W_DUNK = A('"Dunk'); W_JUMPED = A('jumped'); W_SLAM = A('slam'); W_HOOP = A('hoop.')
HEL = A('What', W_HOOP); HELE = A('bruv?', HEL) + 0.6
L9 = A('Then', HEL); W_STOPPED = A('stopped...'); W_MAYOR9 = A('Mayor', L9); W_CLIMBED = A('climbed', L9)
L10 = A('"No', W_CLIMBED); W_THISBUS = A('This', L10); W_FOREVER = A('Forever!"')
L11 = A('Nobody', W_FOREVER); W_BREATH = A('breathed.')
L12 = A('The', W_BREATH); W_TURNED = A('turned', L12); W_DROVE12 = A('drove', L12); W_SCHOOL12 = A('school', W_DROVE12); W_XMAS = A('Christmas.')
L13 = A('I', W_XMAS); W_PIZZA = A('"Pizza'); W_SMOOTH13 = A('smooth.', L13); W_BLINK0 = A('The', W_SMOOTH13); W_BLINK = A('blink.')
L14 = A('Then', W_BLINK); W_BUNNY14 = A('bunny', L14); W_STOP14 = A('stop,', L14); W_ZOE14 = A('Zoe', L14); W_RULES = A('rules.')
PAT = A('Patryk'); L15 = A('The', PAT); W_SWERVED = A('swerved'); W_MAYOR15 = A('mayor', L15); W_RED = A('red.'); W_ONEMORE = A('"One', L15); W_SAT = A('Saturdays')
N2 = A('Bro...', W_SAT); N2E = A('cook.') + 0.6
L16 = A('Noodle', N2E - 0.3); W_SHOULDER = A('shoulder'); W_DEEPEST = A('deepest'); W_LIFE = A('life.')
N3 = A('Fries.', W_LIFE); N3E = N3 + 1.2
L17 = A('The', N3); W_DRIFT = A('drift,'); W_SMASHED = A('smashed'); W_SNOWMAN = A('snowman,'); W_PARKED17 = A('parked', L17); W_STAND = A('stand!')
L18 = A('The', W_STAND); W_POTATO = A('potato', L18); W_SINGING = A('singing.')
PAPA = A('Papa'); L19 = A('Even', PAPA); W_ATE = A('ate', L19); W_KETCHUP = A('ketchup.')
L20 = A('But', W_KETCHUP); W_LISTENS = A('listens'); W_NOODLE20 = A('Noodle...', L20); W_ONLY20 = A('only', W_NOODLE20 + 0.3); W_WORD = A('word.')
N4 = A('Seeds.')

# ---------------------------------------------------------------- the bus
SEATX = [2.1, 0.9, -0.3, -1.5, -2.7]
KIDS = {'dan': (2.1, -0.78), 'zoe': (2.1, 0.78), 'kid1': (0.9, -0.78), 'milo': (0.9, 0.86), 'lil': (-0.3, -0.78), 'kid3': (-0.3, 0.78), 'kid2': (-1.5, -0.78)}
NSEAT = (0.95, 0.3)        # Noodle sits on the bench next to Milo (aisle side)

def wheel(o, M, x, z, spin=0.0):
    W_ = M @ T(x, 0.62, z) @ RX(math.pi / 2)
    cyl(o, W_ @ S(0.62, 0.22, 0.62), C('#1E1E22'), 0.3)
    cyl(o, W_ @ RY(spin) @ S(0.3, 0.24, 0.3), C('#C8CCD6'), 0.8)

def bus(o, M, t, face=GRIN, spin=0.0, door=0.0, inside=False, blink=False, cut=False):
    """yellow school bus facing +x; M = ground root. Open windows (no glass) so kids show through"""
    # floor + chassis
    box(o, M @ T(0, FLOOR - 0.1, 0), 3.7, 0.12, 1.28, C('#3A3A44'), 0.04, 0.3)
    box(o, M @ T(0, FLOOR + 0.02, 0), 3.6, 0.02, 1.2, RUB, 0.02, 0.2, shadow=False)
    # side walls: lower panel, black stripe, pillars, roof
    for sz in (-1, 1):
        box(o, M @ T(-0.05, 1.45, sz * 1.25), 3.65, 0.85, 0.06, BUSY, 0.04, 0.55)
        box(o, M @ T(-0.05, 1.55, sz * 1.31), 3.66, 0.06, 0.02, INK, 0.02, 0.4, shadow=False)
        box(o, M @ T(-0.05, 1.0, sz * 1.31), 3.66, 0.05, 0.02, INK, 0.02, 0.4, shadow=False)
        for i, px in enumerate([3.25, 2.55, 1.35, 0.15, -1.05, -2.25, -3.45]):
            box(o, M @ T(px, 2.9, sz * 1.25), 0.15 if i else 0.3, 0.62, 0.06, BUSY, 0.03, 0.55)
        box(o, M @ T(-0.05, 3.72, sz * 1.25), 3.65, 0.22, 0.06, BUSY, 0.04, 0.55)
    # roof (no shadow, or the inside goes dark)
    box(o, M @ T(-0.05, CEILY + 0.06, 0), 3.7, 0.08, 1.3, C('#FFFFFF'), 0.06, 0.3, shadow=False)
    for i in range(4): sph(o, M @ T(-3.0 + 2.0 * i, CEILY + 0.15, 0) @ S(0.2, 0.05, 0.2), C('#FF5A3A'), 0.5, 1.2 * (0.5 + 0.5 * math.sin(t * 8 + i)), shadow=False)
    # back
    box(o, M @ T(-3.68, 2.3, 0), 0.06, 1.65, 1.28, BUSY, 0.04, 0.55)
    for sz in (-1, 1): box(o, M @ T(-3.72, 1.3, sz * 0.9), 0.03, 0.12, 0.14, RED, 0.03, 0.5, 1.2, shadow=False)
    # front: windshield frame + hood + face
    F = M @ T(3.62, 0, 0)
    if cut: F = M @ T(30, -30, 0)
    box(o, F @ T(0, 1.45, 0), 0.06, 0.85, 1.28, BUSY, 0.04, 0.55)
    box(o, F @ T(0, 3.72, 0), 0.06, 0.22, 1.28, BUSY, 0.04, 0.55)
    for sz in (-1, 1): box(o, F @ T(0, 2.9, sz * 1.2), 0.06, 0.62, 0.1, BUSY, 0.03, 0.55)
    box(o, F @ T(0.55, 1.15, 0), 0.55, 0.55, 1.1, BUSY, 0.1, 0.55)                      # hood
    box(o, F @ T(1.12, 0.95, 0), 0.06, 0.18, 1.15, C('#C8CCD6'), 0.04, 0.9)              # bumper
    for sz in (-1, 1): sph(o, F @ T(1.1, 1.35, sz * 0.82) @ S(0.05, 0.16, 0.16), C('#FFF6D0'), 0.6, 1.6, shadow=False)
    # the bus's own face on the hood front (it has no driver)
    box(o, F @ T(1.11, 1.32, 0) @ RY(math.pi / 2), 0.62, 0.32, 0.02, BUSY, 0.02, 0.4, face=(NEUTRAL if blink else face))
    # stop arm + door (right side = +z)
    box(o, M @ T(2.9, 2.0, 1.33 + 0.4 * door) @ RY(-1.2 * door), 0.32, 0.8, 0.03, C('#2A2A30'), 0.02, 0.4)
    for x in (-2.5, 2.4):
        for sz in (-1, 1): wheel(o, M, x, sz * 1.2, spin)
    if inside:
        for i, x in enumerate(SEATX):
            for sz in (-1, 1):
                if x > 0 and sz > 0 and door > 0 and x > 2: pass
                box(o, M @ T(x, FLOOR + 0.5, sz * 0.72), 0.32, 0.07, 0.46, SEATC, 0.05, 0.35)
                box(o, M @ T(x - 0.38, FLOOR + 0.95, sz * 0.72), 0.07, 0.55, 0.46, SEATC, 0.06, 0.35)
                box(o, M @ T(x, FLOOR + 0.22, sz * 0.72), 0.05, 0.22, 0.05, INK, 0.02, 0.3)
        # side walls inside: light cream
        for sz in (-1, 1): box(o, M @ T(-0.05, 1.45, sz * 1.18), 3.6, 0.85, 0.01, C('#F4EBD8'), 0.02, 0.2, shadow=False)
        # steering wheel turning on its own
        W_ = M @ T(3.25, 2.05, -0.72) @ RZ(0.9) @ RX(math.pi / 2)
        if not cut: tor(o, W_ @ RY(0.6 * math.sin(t * 2.3)) @ S(0.26, 0.05, 0.26), INK, 0.5)

SEATP = dict(lL=-1.45, lR=-1.45, kL=1.4, kR=1.4)
def seated_kid(o, nm, M, t, face=HAPPY, pose=None, ph=0.0, hop=0.0):
    x, z = KIDS[nm]
    sc = CHARS[nm].get('scale', 1.0)
    R = M @ T(x, FLOOR + 0.57 - 0.92 * sc + 0.22 + hop, z) @ RY(math.pi / 2)
    pz = {**idle(t, ph), **SEATP, 'face': gface(nm, face), 'aL': -0.6, 'aR': -0.6, **(pose or {})}
    return person(o, nm, nm, R, pz, t), R

def nood_root(M, t):
    """Noodle on the bench, from L16 on Milo's shoulder"""
    k = ramp(t, W_SHOULDER - 0.6, W_SHOULDER + 0.2)
    x0, z0 = NSEAT
    p0 = (x0, FLOOR + 0.57, z0)
    mx, mz = KIDS['milo']
    p1 = (mx + 0.02, FLOOR + 0.57 - 0.92 + 0.22 + 1.88, mz - 0.5)
    y = p0[1] + (p1[1] - p0[1]) * k + 0.4 * math.sin(math.pi * k)
    return M @ T(p0[0] + (p1[0] - p0[0]) * k, y, p0[2] + (p1[2] - p0[2]) * k) @ RY(math.pi * 0.78)

def nood_pt(M, t):
    R = nood_root(M, t) @ S(0.62 if t < W_SHOULDER else 0.5) @ T(0, 0.33, 0)
    return tuple(float(v) for v in (R @ np.array([0, 0, 0, 1], 'f4'))[:3])

def kids(o, M, t, faces=None, skip=(), poses=None, hop=0.0, dancek=0.0, nface=HAM, narms=0.3, nscale=None):
    faces = faces or {}; poses = poses or {}
    hd = {}
    for i, nm in enumerate(KIDS):
        if nm in skip: continue
        f = faces.get(nm, HAPPY if nm != 'milo' else SMUG)
        pz = dict(poses.get(nm, {}))
        if dancek: pz.update(dict(aL=-2.5 + 0.4 * math.sin(t * 9 + i), aR=-2.5 - 0.4 * math.sin(t * 9 + i), sL=0.3, sR=0.3))
        hd[nm], _ = seated_kid(o, nm, M, t, f, pz, i, hop * (0.6 + 0.4 * ((i * 37) % 3) / 2))
    if 'noodle' not in skip:
        sc = nscale or (0.62 if t < W_SHOULDER else 0.5)
        noodle(o, nood_root(M, t) @ S(sc), {'face': nface, 'arms': narms}, t=t)
    return hd

# ---------------------------------------------------------------- places
def snowground(o, w=60):
    ground(o, T(0, -0.1, 0) @ S(w, 0.1, w), SNOW, gloss=0.1)

def road(o, t, xs=0.0, houses=True):
    snowground(o)
    ground(o, T(0, 0.0, 0) @ S(60, 0.03, 2.3), ASPH)
    for k in range(-8, 9):
        x = ((k * 3.0 - xs) % 48) - 24
        ground(o, T(x, 0.035, 0) @ S(0.7, 0.01, 0.08), C('#FFE27A'))
    for k in range(-6, 7):
        x = ((k * 5.0 - xs) % 60) - 30
        pine(o, x, -5.5 - (k % 2) * 1.5, 1.0 + 0.15 * (k % 3))
    if houses:
        for k in range(-4, 5):
            x = ((k * 8.0 - xs * 0.7) % 72) - 36
            wc, rc = HOUSE_COLS[k % 6]
            house(o, x, -12.0, C(wc), C(rc), w=3.6, h=2.8)
            box(o, T(x, 3.55, -12.0), 1.95, 0.08, 1.7, SNOW, 0.04, 0.2, shadow=False)

def snowman(o, M, t, smash=None):
    parts = [((0, 0.55, 0), 0.6), ((0, 1.4, 0), 0.45), ((0, 2.05, 0), 0.32)]
    for i, (p, r) in enumerate(parts):
        q = p; rot = np.eye(4, dtype='f4')
        if smash is not None and t > smash:
            d = t - smash; rnd = random.Random(i + 3)
            vx, vy, vz = 3 + 4 * rnd.random(), 4 + 3 * rnd.random(), rnd.uniform(-3, 3)
            q = (p[0] + vx * d, max(r * 0.6, p[1] + vy * d - 6 * d * d), p[2] + vz * d)
            rot = RZ(d * 6) @ RX(d * 3)
        sph(o, M @ T(*q) @ rot @ S(r), WHITE, 0.25)
        if i == 2:
            for sx in (-1, 1): sph(o, M @ T(*q) @ rot @ T(sx * 0.11, 0.06, 0.28) @ S(0.045), INK, 0.6)
            cone(o, M @ T(*q) @ rot @ T(0, 0, 0.3) @ RX(math.pi / 2) @ S(0.06, 0.25, 0.06), ORANGE, 0.4)
            cyl(o, M @ T(*q) @ rot @ T(0, 0.38, 0) @ S(0.22, 0.18, 0.22), INK, 0.4)

def school(o, t, glum=True):
    snowground(o)
    ground(o, T(0, 0.0, 0) @ S(60, 0.03, 2.3), ASPH)
    B = T(0, 0, -7.0)
    box(o, B @ T(0, 3.2, 0), 8.0, 3.2, 2.5, C('#C0553A'), 0.03, 0.2, checker=0.4)
    box(o, B @ T(0, 6.5, 0), 8.3, 0.2, 2.7, C('#E8E0D0'), 0.03, 0.3)
    box(o, B @ T(0, 7.4, 0), 2.0, 0.9, 1.0, C('#C0553A'), 0.03, 0.2, checker=0.4)       # clock tower
    cyl(o, B @ T(0, 7.4, 1.02) @ RX(math.pi / 2) @ S(0.65, 0.04, 0.65), WHITE, 0.4)
    for a, L in ((t * 0.3, 0.45), (t * 4, 0.55)):
        box(o, B @ T(0, 7.4, 1.08) @ RZ(-a) @ T(0, L / 2, 0), 0.04, L / 2, 0.02, INK, 0.02, 0.3, shadow=False)
    box(o, B @ T(0, 1.3, 2.52), 1.1, 1.3, 0.05, C('#5A2E1E'), 0.03, 0.4)
    for x in (-5.5, -3.0, 3.0, 5.5):
        for y in (2.0, 4.6):
            box(o, B @ T(x, y, 2.52), 0.8, 0.7, 0.04, C('#9FD8FF'), 0.03, 0.8, 0.25, shadow=False)
    box(o, B @ T(0, 6.5, 2.75), 8.3, 0.08, 0.1, SNOW, 0.03, 0.2, shadow=False)
    for x in (-9.5, 9.5): pine(o, x, -4.5, 1.2)
    if glum:
        for i in range(3): cloud(o, -6 + 6 * i, 11, -16, 1.6)

def court(o, t):
    snowground(o)
    ground(o, T(0, 0.0, -2.0) @ S(14, 0.03, 9), C('#E0884A'), checker=0.0, gloss=0.3)
    for z in (-2.0,):
        tor(o, T(0, 0.04, z) @ S(2.4, 0.01, 2.4), WHITE, 0.2)
    ground(o, T(0, 0.035, -2.0) @ S(0.06, 0.01, 9), WHITE)
    # giant hoop at the back
    box(o, T(0, 6.0, -9.5), 0.3, 6.0, 0.3, C('#7A7A88'), 0.04, 0.6)
    box(o, T(0, 11.0, -8.6), 6.0, 3.2, 0.15, WHITE, 0.05, 0.5)
    box(o, T(0, 9.6, -8.42), 2.2, 1.4, 0.02, RED, 0.02, 0.4, shadow=False)
    box(o, T(0, 9.6, -8.4), 2.0, 1.25, 0.02, WHITE, 0.02, 0.4, shadow=False)
    RIM = (0.0, 8.0, -4.2)
    for i in range(28):
        a = i * 2 * math.pi / 28
        box(o, T(RIM[0] + 4.2 * math.cos(a), RIM[1], RIM[2] + 4.2 * math.sin(a)) @ RY(-a), 0.12, 0.12, 0.5, ORANGE, 0.06, 0.6)
    for i in range(16):   # net
        a = i * 2 * math.pi / 16
        for j in range(4):
            r0 = 4.1 - 0.5 * j; r1 = 4.1 - 0.5 * (j + 1)
            x0, z0 = RIM[0] + r0 * math.cos(a), RIM[2] + r0 * math.sin(a)
            x1, z1 = RIM[0] + r1 * math.cos(a + 0.2), RIM[2] + r1 * math.sin(a + 0.2)
            box(o, T((x0 + x1) / 2, RIM[1] - 0.6 - 1.2 * j, (z0 + z1) / 2), 0.04, 0.62, 0.04, WHITE, 0.02, 0.2, shadow=False)
    for x in (-12, 12): pine(o, x, -8, 1.4)
COURT_RIM = (0.0, 8.0, -4.2)

def beach(o, t):
    ground(o, T(0, -0.1, 0) @ S(60, 0.1, 60), C('#F2D9A0'), gloss=0.1)
    box(o, T(0, 0.75, -10), 60, 0.75, 12, C('#3BA8E0'), 0.02, 0.95, 0.12, shadow=False)
    for i in range(6):
        x = -12 + 5 * i + 0.6 * math.sin(t * 1.4 + i)
        box(o, T(x, 1.52, 1.95 + 0.15 * math.sin(t * 2 + i)), 1.6, 0.03, 0.08, WHITE, 0.02, 0.4, shadow=False)
    # umbrella with snow on it
    cyl(o, T(-4.5, 1.3, 4.0) @ S(0.05, 1.3, 0.05), WHITE, 0.4)
    cone(o, T(-4.5, 2.7, 4.0) @ S(1.4, 0.45, 1.4), RED, 0.4)
    cone(o, T(-4.5, 2.95, 4.0) @ S(0.9, 0.25, 0.9), SNOW, 0.3)
    snowfall(o, t, 0, 0, 10, 6, 50, 8)

def busstop(o, t, xs=0.0):
    road(o, t, xs)
    x0 = -xs + 8.0
    cyl(o, T(x0, 1.3, 3.0) @ S(0.06, 1.3, 0.06), C('#7A7A88'), 0.6)
    box(o, T(x0, 2.7, 3.0), 0.45, 0.3, 0.03, C('#3B6FD8'), 0.03, 0.5)
    box(o, T(x0 + 1.4, 0.5, 3.4), 0.9, 0.05, 0.3, WOOD, 0.03, 0.3)
    for sx in (-1, 1): box(o, T(x0 + 1.4 + sx * 0.8, 0.25, 3.4), 0.05, 0.25, 0.25, INK, 0.02, 0.3)
    return x0

def frystand(o, t, sing=0.0, potface=GRIN, xs=0.0):
    x0 = 6.5 - xs
    box(o, T(x0, 1.0, -3.6), 2.2, 1.0, 1.0, C('#FFFFFF'), 0.05, 0.3)
    box(o, T(x0, 1.0, -2.58), 2.2, 0.35, 0.03, RED, 0.02, 0.4, shadow=False)
    box(o, T(x0, 2.08, -3.0), 2.3, 0.08, 1.4, C('#F4F0E8'), 0.03, 0.3)
    for i in range(8):
        box(o, T(x0 - 2.0 + 0.57 * i, 4.5, -2.95) @ RX(-0.35), 0.28, 0.05, 1.2, RED if i % 2 == 0 else WHITE, 0.03, 0.4)
    for sx in (-1, 1): box(o, T(x0 + sx * 2.1, 3.3, -2.3), 0.06, 1.25, 0.06, C('#C8CCD6'), 0.02, 0.6)
    potato(o, T(x0, 2.16, -3.2) @ S(0.62), t, potface, sing, 0.08 * sing * math.sin(t * 6))
    for i, dx in enumerate((-1.75, -1.25, 1.25, 1.75)): frybox(o, T(x0 + dx, 2.16, -2.2), 0.9)
    # sign: a big fry on top
    for i in range(5): fry(o, T(x0 - 0.4 + 0.2 * i, 5.5, -3.0) @ RZ(-0.3 + 0.15 * i), s=4.0)

# ---------------------------------------------------------------- motion helpers
def hop(t): return sum(pulse(t, h + 0.05, 0.45) for h in HU)

def busM(x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    return T(x, y, z) @ RY(yaw) @ RZ(pitch) @ RX(roll)

def ext(t, place='road', M=None, face=GRIN, xs=None, kf=None, inside=True, door=0.0, extra=None, skip=(), sp=8.0, nface=HAM, hop_=0.0, dancek=0.0, kposes=None, blink=False):
    o = []
    if xs is None: xs = t * sp
    if place == 'road': road(o, t, xs)
    elif place == 'school': school(o, t)
    elif place == 'court': court(o, t)
    elif place == 'beach': beach(o, t)
    elif place == 'stop': busstop(o, t, xs)
    elif place == 'fries': road(o, t, xs, houses=False)
    M = M if M is not None else busM()
    bus(o, M, t, face, spin=-xs / 0.62, door=door, inside=inside, blink=blink)
    if inside: kids(o, M, t, kf, skip, kposes, hop=hop_, dancek=dancek, nface=nface)
    if extra: extra(o, t)
    return o

def inn(t, M=None, faces=None, skip=(), poses=None, hop_=0.0, nface=HAM, narms=0.3, door=0.0, extra=None, dancek=0.0, outside='road', sp=8.0, xs=None, cut=True):
    o = []
    if xs is None: xs = t * sp
    if outside == 'road': road(o, t, xs)
    elif outside == 'school': school(o, t)
    elif outside == 'fries': road(o, t, xs, houses=False)
    M = M if M is not None else busM()
    bus(o, M, t, GRIN, spin=-xs / 0.62, door=door, inside=True, cut=cut)
    hd = kids(o, M, t, faces, skip, poses, hop_, dancek, nface, narms)
    if extra: extra(o, t)
    return o, hd

def kp(nm, dy=0.0):
    x, z = KIDS[nm]
    return (x, FLOOR + 2.1 + dy, z)

FRONT = lambda zz=0.0: (3.35, 2.75, zz)
def yelling(t, nm, a, b, others=None):
    f = {nm: YELL if a <= t <= b + 0.4 else GRIN}
    if others: f.update(others)
    return f
YELLP = {'aL': -2.7, 'aR': -2.7, 'sL': 0.35, 'sR': 0.35}

# ================================================================ scenes
def s01(t):   # high overhead: the bus rolls through the snowy town, push down
    o = ext(t, 'road', kf={'dan': YELL if t > W_LOUD else GRIN})
    c = cam((2.0, 16.0, 9.0), (0.0, 0.5, 0.0), (1.5, 9.0, 7.0), (0.3, 1.2, 0.0), kk(t, 0.0, W_LOUD), fov=50, t=t)
    return o, c, ENV_EXT, {}

def s02(t):   # inside: Dan yells, shout rings
    o, hd = inn(t, faces=yelling(t, 'dan', W_LOUD - 0.1, W_YELLS1 + 0.3), poses={'dan': YELLP})
    p = kp('dan')
    rings(o, (p[0] + 0.4, p[1], p[2]), t, W_LOUD, 3, yaw=math.pi / 2)
    c = cam((6.0, 3.0, -0.2), (2.1, 2.75, -0.78), (5.4, 2.95, -0.35), (2.1, 2.75, -0.78), kk(t, W_LOUD - 0.6, HU[0]), fov=50, t=t, shake=0.04 * pulse(t, W_LOUD + 0.1, 0.4))
    return o, c, ENV_IN, {}

def s03(t):   # outside: the bus bounces on every huss
    h = hop(t)
    o = ext(t, 'road', M=busM(0, 0.9 * h, 0, 0, 0.05 * h), kf={k: GRIN for k in KIDS}, hop_=0.3 * h)
    c = cam((9.0, 2.0, 10.0), (0.5, 2.0, 0.0), (8.0, 2.2, 9.0), (0.5, 2.2, 0.0), kk(t, HU[0] - 0.1, HU[1]), fov=46, t=t, shake=0.06 * h)
    return o, c, ENV_EXT, FL(t, HU[0] + 0.05)

def s04(t):   # inside: Dan dribbles, everybody hops
    h = hop(t)
    o, hd = inn(t, faces={k: GRIN for k in KIDS}, poses={'dan': {'aR': -0.4, 'sR': 0.5}, 'zoe': YELLP}, hop_=0.35 * h)
    x, z = KIDS['dan']
    b = dribble(t, HU[1], 0.45, 0.9)
    ball(o, (x + 0.5, FLOOR + b, z + 0.55), spin=t * 6)
    c = cam((7.0, 3.2, 0.2), (0.8, 2.4, -0.1), (6.5, 3.1, 0.0), (0.8, 2.4, -0.1), kk(t, HU[1] - 0.1, L3), fov=56, t=t, shake=0.05 * h)
    return o, c, ENV_IN, FL(t, HU[1] + 0.05) if t < HU[2] else FL(t, HU[2] + 0.05)

def s05(t):   # [suspense] quiet: nobody yells, everyone looks at each other
    o, hd = inn(t, faces={'dan': SIDEEYE, 'zoe': SIDEEYE, 'kid1': SIDEEYE, 'lil': SCARED, 'kid3': SIDEEYE, 'kid2': SCARED, 'milo': SMUG})
    c = cam((7.2, 3.2, 0.0), (0.0, 2.4, 0.0), (6.6, 3.1, 0.0), (0.0, 2.4, 0.0), kk(t, L3 - 0.1, W_STRAIGHT), fov=58, t=t)
    return o, c, ENV_SUS, {}

def s06(t):   # the bus pulls up at school by itself (gloomy)
    k = ramp(t, W_STRAIGHT - 0.4, W_SCHOOL3 + 0.3)
    o = ext(t, 'school', M=busM(-9 + 9 * k, 0, 0), xs=0.0, kf={k_: SAD for k_ in KIDS}, face=SMUG)
    c = cam((6.0, 2.4, 11.0), (0.0, 3.0, -2.0), (5.2, 2.3, 10.0), (0.0, 3.2, -2.0), k, fov=52, t=t)
    return o, c, ENV_SCH, {}

def s07(t):   # Dan: "Basketball!"
    o, hd = inn(t, faces=yelling(t, 'dan', W_BASK, W_BASK + 0.8), poses={'dan': YELLP})
    p = kp('dan')
    rings(o, (p[0] + 0.4, p[1], p[2]), t, W_BASK + 0.1, 3, yaw=math.pi / 2)
    c = cam((5.6, 2.9, -0.6), (2.1, 2.75, -0.78), (5.1, 2.85, -0.62), (2.1, 2.75, -0.78), kk(t, L4 - 0.1, W_DROVE4), fov=46, t=t, shake=0.05 * pulse(t, W_BASK + 0.15, 0.4))
    return o, c, ENV_IN, {}

def s08(t):   # the bus drives right onto the basketball court
    k = ramp(t, W_DROVE4 - 0.4, W_COURT + 0.2)
    o = ext(t, 'court', M=busM(-10 + 10 * k, 0, 0.5), xs=0.0, kf={k_: GRIN for k_ in KIDS}, face=GRIN)
    c = cam((7.0, 2.4, 12.0), (0.0, 3.5, -2.0), (6.2, 2.4, 11.0), (0.0, 3.8, -2.0), k, fov=56, t=t, shake=0.04 * pulse(t, W_COURT, 0.3))
    return o, c, ENV_EXT, {}

def s09(t):   # Zoe: "Beach!"
    o, hd = inn(t, faces=yelling(t, 'zoe', W_BEACH, W_BEACH + 0.7), poses={'zoe': YELLP})
    p = kp('zoe')
    rings(o, (p[0] + 0.4, p[1], p[2]), t, W_BEACH + 0.1, 3, yaw=math.pi / 2)
    c = cam((5.6, 2.9, 0.6), (2.1, 2.75, 0.78), (5.1, 2.85, 0.62), (2.1, 2.75, 0.78), kk(t, L5 - 0.1, W_PARKED5), fov=46, t=t, shake=0.05 * pulse(t, W_BEACH + 0.15, 0.4))
    return o, c, ENV_IN, {}

def s10(t):   # parked in the ocean... in December (snow on the beach umbrella)
    k = ramp(t, W_PARKED5 - 0.5, W_OCEAN)
    o = ext(t, 'beach', M=busM(-6 + 6 * k, 0, -0.5 - 1.0 * k), xs=0.0, kf={k_: (SHOCK if t > W_DEC else GRIN) for k_ in KIDS})
    puff(o, (3.5, 1.3, -1.5), t, W_OCEAN - 0.1, n=14, r=1.3)
    c = cam((6.5, 2.6, 11.0), (0.5, 2.0, -1.0), (5.8, 2.4, 10.0), (0.5, 2.1, -1.0), k, fov=54, t=t)
    return o, c, ENV_EXT, {}

COOL = {'lean': -0.15, 'aL': -1.5, 'aR': -1.5, 'sL': -0.1, 'sR': -0.1}
def s11(t):   # low angle on Milo leaning back, smug
    o, hd = inn(t, faces={'milo': SMUG if t < W_SMOOTH + 0.3 else GRIN, 'dan': YELL}, poses={'milo': COOL, 'dan': YELLP}, skip=('zoe', 'kid1'))
    mx, mz = KIDS['milo']
    c = cam((mx + 2.4, 1.9, mz - 0.9), (mx, 2.75, mz), (mx + 2.1, 1.9, mz - 0.8), (mx, 2.75, mz), kk(t, L6 - 0.1, L7), fov=50, t=t)
    return o, c, ENV_IN, {}

def s12(t):   # close: fixes his braids, finger guns
    pz = {'aR': -2.7, 'eR': 1.7, 'sR': 0.2, 'lean': -0.1} if t < W_BRAIDS + 0.3 else {'aR': -1.4, 'aL': -1.4, 'eR': 0.2, 'eL': 0.2, 'lean': -0.12}
    o, hd = inn(t, faces={'milo': SMUG}, poses={'milo': pz}, skip=('zoe', 'kid1'))
    mx, mz = KIDS['milo']
    if t > W_BRAIDS + 0.3: sparkle(o, (mx + 0.3, 2.9, mz), t, 5, 0.5, GOLD, 0.05)
    c = cam((mx + 2.2, 2.9, mz - 0.4), (mx, 2.7, mz), (mx + 1.9, 2.85, mz - 0.35), (mx, 2.72, mz), kk(t, W_LEAN - 0.3, W_OTHERS), fov=44, t=t)
    return o, c, ENV_IN, {}

def s13(t):   # wide: everyone else yelling, Milo chill in the middle
    f = {k: YELL for k in KIDS}; f['milo'] = SMUG
    o, hd = inn(t, faces=f, poses={k: YELLP for k in KIDS if k != 'milo'} | {'milo': COOL})
    c = cam((7.4, 3.4, 0.3), (-0.5, 2.3, 0.2), (6.8, 3.3, 0.25), (-0.5, 2.3, 0.2), kk(t, W_OTHERS - 0.3, N1), fov=60, t=t, shake=0.02)
    return o, c, ENV_IN, {}

def ncam(p, d0, d1, k, t, fov=42, up=0.25, shake=0.0, sway=1.0):
    """camera from the aisle, in front of Noodle (he faces +x/-z)"""
    v = (0.42, 0.0, -0.91)
    return cam((p[0] + v[0] * d0, p[1] + up * d0, p[2] + v[2] * d0), (p[0], p[1] - 0.02, p[2]), (p[0] + v[0] * d1, p[1] + up * d1, p[2] + v[2] * d1), (p[0], p[1], p[2]), k, fov=fov, t=t, shake=shake, sway=sway)

def ncu(t, a, b, face0=HAM, post=None, d=1.5, env=None, rr=None):
    """Noodle close-up on the bus (bench or Milo's shoulder)"""
    talk = tk(t, a, b, 5.0)
    o, hd = inn(t, faces={'milo': SMUG}, nface=HAMSHOUT if talk else face0, narms=1.0 if a <= t <= b else 0.4, skip=('zoe', 'kid1'))
    if rr: rr(o, t)
    p = nood_pt(busM(), t)
    k = kk(t, a - 0.2, b + 0.3)
    c = ncam(p, d, d * 0.82, k, t)
    return o, c, env or ENV_IN, post or {}

def s14(t): return ncu(t, N1, N1E - 0.5)   # Noodle: "Bro is a library."

def s15(t):   # Dan: "Dunk it!"
    o, hd = inn(t, faces=yelling(t, 'dan', W_DUNK, W_DUNK + 0.6, {'zoe': STAR}), poses={'dan': YELLP})
    p = kp('dan')
    rings(o, (p[0] + 0.4, p[1], p[2]), t, W_DUNK + 0.1, 3, yaw=math.pi / 2)
    c = cam((5.4, 2.85, -0.5), (2.1, 2.75, -0.78), (4.9, 2.8, -0.55), (2.1, 2.75, -0.78), kk(t, L8 - 0.1, W_JUMPED), fov=48, t=t, shake=0.06 * pulse(t, W_DUNK + 0.1, 0.4))
    return o, c, ENV_IN, {}

def dunk(t):
    """bus path for the slam dunk: run up, jump, arc above the rim, nose-down through it, land"""
    t0 = W_JUMPED - 0.9; t1 = W_JUMPED; t2 = W_SLAM + 0.15; t3 = W_HOOP + 0.1
    rx, ry, rz = COURT_RIM
    if t < t1:
        k = ramp(t, t0, t1); return busM(-14 + 6 * k, 0, rz)
    if t < t2:
        k = (t - t1) / (t2 - t1)
        x = -8 + 8 * eout(k); y = 15 * math.sin(math.pi * 0.5 * k)
        return busM(x, y, rz, 0, -0.5 * math.pi * k * k)
    k = cl((t - t2) / (t3 - t2))
    y = 15 - 15 * k * k
    return busM(0, y, rz, 0, -math.pi / 2) @ T(-3.6 * 0, 0, 0)

def s16(t):   # the whole bus jumps toward the giant hoop
    o = ext(t, 'court', M=dunk(t), xs=0.0, kf={k_: STAR for k_ in KIDS}, inside=True)
    c = cam((10.0, 3.0, 16.0), (-2.0, 6.0, -3.0), (9.0, 3.2, 15.0), (-1.0, 8.0, -3.5), kk(t, W_JUMPED - 0.6, W_SLAM + 0.2), fov=58, t=t)
    return o, c, ENV_EXT, {}

def s17(t):   # low angle: SLAM, nose first through the net, shake + flash
    o = ext(t, 'court', M=dunk(t), xs=0.0, kf={k_: STAR for k_ in KIDS}, inside=True)
    rx, ry, rz = COURT_RIM
    if t > W_HOOP: confetti(o, (0, 8.0, rz), t - W_HOOP, n=60, seed=3, spread=8)
    c = cam((3.0, 0.8, 13.0), (0.0, 8.5, rz), (2.6, 0.8, 12.0), (0.0, 7.0, rz), kk(t, W_SLAM, W_HOOP + 0.3), fov=62, t=t, shake=0.12 * pulse(t, W_HOOP + 0.1, 0.4))
    return o, c, ENV_EXT, FL(t, W_HOOP + 0.1, 0.3)

def s18(t):   # {helly}: hard cut, extreme deadpan close-up of Noodle, dark, desaturated
    o, hd = inn(t, faces={k: SHOCK for k in KIDS}, nface=HAMFLAT, narms=0.0, xs=0.0, skip=('zoe', 'kid1'))
    p = nood_pt(busM(), t)
    c = ncam(p, 0.95, 0.75, kk(t, HEL - 0.2, HELE), t, fov=38, up=0.05, sway=0.0)
    return o, c, ENV_SUS, HELLY

def mayor_on(t):
    """mayor walks up the steps and down the aisle to the front"""
    k = ramp(t, W_CLIMBED - 0.3, W_CLIMBED + 0.8)
    return 4.2 - 1.0 * k, 2.0 - 2.0 * k, k

def mayor_in(o, M, t, face=ANGRY, pose=None, k=None):
    x, z, kk_ = mayor_on(t)
    if k is not None: x, z = 3.2, 0.0
    R = M @ T(x, FLOOR if kk_ > 0.3 or k is not None else 0.0, z) @ RY(-math.pi / 2)
    pz = {**idle(t), 'face': face, 'squash': 0.9, 'nod': 0.12, **(pose or {})}
    if kk_ < 1 and k is None: pz.update(walk(t, 6.0, 0.4))
    return person(o, 'mayor', 'mayor', R, pz, t)

def s19(t):   # outside: bus stopped, door opens, Mayor Hush steps on (low angle)
    door = ramp(t, W_STOPPED, W_STOPPED + 0.5)
    def ex(o, t_):
        x, z, k = mayor_on(t_)
        if k < 0.5:
            mayor_in(o, busM(), t_, ANGRY)
    o = ext(t, 'road', xs=40.0, door=door, kf={k_: SCARED for k_ in KIDS}, extra=ex, face=SHOCK)
    c = cam((6.4, 0.8, 6.5), (3.0, 2.6, 1.6), (6.0, 0.8, 6.0), (3.0, 2.8, 1.6), kk(t, L9 - 0.1, W_CLIMBED + 0.4), fov=54, t=t)
    return o, c, ENV_EXT, {}

def s20(t):   # inside LOW ANGLE: the mayor fills the aisle, his hat bumps the roof
    def ex(o, t_): mayor_in(o, busM(), t_, ANGRY, k=1)
    o, hd = inn(t, faces={k_: SCARED for k_ in KIDS}, extra=ex, cut=False, xs=40.0, skip=('dan', 'zoe'))
    c = cam((1.65, 1.6, 0.0), (3.2, 3.2, 0.0), (1.8, 1.6, 0.0), (3.2, 3.3, 0.0), kk(t, W_CLIMBED + 0.3, L10), fov=58, t=t, shake=0.03 * pulse(t, W_CLIMBED + 0.8, 0.3))
    return o, c, ENV_SUS, {}

def s21(t):   # "No more yelling! This bus goes to school."
    def ex(o, t_): mayor_in(o, busM(), t_, YELL if tk(t_, L10, W_FOREVER + 0.3, 4.0) else ANGRY, {'aR': -1.8, 'sR': 0.1}, k=1)
    o, hd = inn(t, faces={k_: SCARED for k_ in KIDS}, extra=ex, cut=False, xs=40.0)
    c = cam((1.5, 3.1, 0.0), (3.2, 3.2, 0.0), (1.75, 3.1, 0.0), (3.2, 3.25, 0.0), kk(t, L10 - 0.1, W_FOREVER), fov=48, t=t, shake=0.04 * pulse(t, L10 + 0.1, 0.3))
    return o, c, ENV_SUS, {}

def s22(t):   # "Forever!": kids shocked, flash
    def ex(o, t_): mayor_in(o, busM(), t_, YELL, {'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, k=1)
    o, hd = inn(t, faces={k_: SHOCK for k_ in KIDS}, extra=ex, xs=40.0)
    c = cam((6.4, 4.0, 0.7), (0.0, 2.5, 0.0), (6.0, 3.9, 0.6), (0.0, 2.5, 0.0), kk(t, W_FOREVER - 0.2, L11), fov=60, t=t, shake=0.07 * pulse(t, W_FOREVER, 0.4))
    return o, c, ENV_SUS, FL(t, W_FOREVER, 0.25)

def s23(t):   # [whisper] nobody even breathes: puffed cheeks, slow push
    o, hd = inn(t, faces={k_: SIDEEYE if (int(t * 2) + i) % 3 else SCARED for i, k_ in enumerate(KIDS)}, poses={k_: {'squash': 1.02} for k_ in KIDS}, xs=40.0, sp=0.0)
    c = cam((5.6, 3.0, 0.4), (0.9, 2.65, 0.6), (5.2, 2.95, 0.45), (0.9, 2.65, 0.7), kk(t, L11 - 0.1, L12), fov=48, t=t, sway=0.3)
    return o, c, ENV_SUS, {'sat': 0.8}

def s24(t):   # the bus turns around (U-turn on the road), top view
    k = ramp(t, W_TURNED - 0.2, W_DROVE12)
    o = ext(t, 'road', M=busM(0, 0, 0, math.pi * k), xs=40.0 + 3 * k, kf={k_: SAD for k_ in KIDS}, face=SMUG)
    c = cam((2.0, 15.0, 8.0), (0.0, 0.5, 0.0), (1.8, 14.0, 7.5), (0.0, 0.5, 0.0), k, fov=52, t=t)
    return o, c, ENV_SCH, {}

def s25(t):   # gloomy school arrives
    k = ramp(t, W_DROVE12 - 0.3, W_SCHOOL12 + 0.5)
    o = ext(t, 'school', M=busM(-9 + 9 * k, 0, 0), xs=0.0, kf={k_: SAD for k_ in KIDS}, face=SMUG)
    c = cam((-5.0, 1.6, 10.0), (0.5, 3.6, -3.0), (-4.4, 1.6, 9.0), (0.5, 3.8, -3.0), k, fov=54, t=t)
    return o, c, ENV_SCH, {}

def s26(t):   # [sad] inside: the kids cry, last day before Christmas
    o, hd = inn(t, faces={k_: CRY for k_ in KIDS} | {'milo': SAD}, outside='school', xs=0.0)
    c = cam((7.0, 3.2, 0.0), (0.0, 2.4, 0.0), (6.5, 3.1, 0.0), (0.0, 2.4, 0.0), kk(t, W_SCHOOL12 - 0.2, L13), fov=56, t=t)
    return o, c, ENV_SCH, {'sat': 0.85}

def s27(t):   # Milo tries to yell "Pizza!"... it comes out smooth (a little heart floats out)
    pz = {'aL': -2.0, 'aR': -2.0, 'sL': 0.3, 'sR': 0.3} if W_PIZZA - 0.2 < t < W_SMOOTH13 else COOL
    o, hd = inn(t, faces={'milo': YELL if W_PIZZA - 0.1 < t < W_PIZZA + 0.25 else SMUG}, poses={'milo': pz}, outside='school', xs=0.0, skip=('zoe', 'kid1'))
    mx, mz = KIDS['milo']
    whisp(o, (mx + 0.45, 2.55, mz), t, W_PIZZA + 0.1, 1.4, C('#FFB0D8'))
    c = cam((mx + 2.2, 2.9, mz - 0.4), (mx, 2.7, mz), (mx + 1.9, 2.85, mz - 0.35), (mx, 2.72, mz), kk(t, L13 - 0.1, W_BLINK0), fov=44, t=t)
    return o, c, ENV_SCH, {}

def s28(t):   # the bus's own face: deadpan, does not even blink
    o = ext(t, 'school', xs=0.0, face=SIDEEYE, kf={k_: SAD for k_ in KIDS})
    c = cam((7.2, 1.6, 2.5), (4.7, 1.35, 0.0), (6.6, 1.55, 2.1), (4.7, 1.35, 0.0), kk(t, W_BLINK0 - 0.2, L14), fov=44, t=t, sway=0.2)
    return o, c, ENV_SCH, {}

def bunny_stop(o, t, x0):
    face = HAMSHOUT if t > PAT else HAM
    bunny(o, T(x0 + 1.0, 0.0, 3.6) @ RY(-0.5) @ S(1.2), t, face, flap=0.0)

def s29(t):   # driving past the bus stop: a bunny waits there
    xs = 40.0 + 6.0 * (t - W_BUNNY14)
    def ex(o, t_): x0 = 8.0 - xs; bunny_stop(o, t_, x0)
    o = []
    x0 = busstop(o, t, xs)
    bus(o, busM(), t, SMUG, spin=-xs / 0.62, inside=True)
    kids(o, busM(), t, {k_: SAD for k_ in KIDS})
    bunny_stop(o, t, x0)
    c = cam((x0 + 3.0, 1.4, 8.0), (x0 + 1.0, 1.2, 3.6), (x0 + 3.0, 1.4, 7.6), (x0 + 1.0, 1.3, 3.6), kk(t, L14 - 0.1, W_ZOE14), fov=48, t=t)
    return o, c, ENV_SCH, {}

def s30(t):   # Zoe sees the bunny, gasps (forgets the rules)
    o, hd = inn(t, faces={'zoe': SHOCK if t < W_RULES else STAR}, poses={'zoe': {'yaw': -1.0}}, outside='road', xs=48.0)
    c = cam((5.6, 2.9, 0.4), (2.1, 2.75, 0.78), (5.1, 2.85, 0.45), (2.1, 2.75, 0.78), kk(t, W_ZOE14 - 0.2, PAT), fov=46, t=t)
    return o, c, ENV_SCH, {}

def s31(t):   # {patryk}: Zoe yells out of the window, shout rings
    o = []
    road(o, t, 48.0)
    M = busM()
    bus(o, M, t, SHOCK, spin=0, inside=True)
    kids(o, M, t, {'zoe': YELL, 'dan': SHOCK, 'milo': SHOCK}, poses={'zoe': {'yaw': -1.3, 'aR': -2.6, 'sR': 0.3}})
    p = kp('zoe')
    rings(o, (p[0], p[1], p[2] + 0.8), t, PAT + 0.05, 3, yaw=0.0)
    rings(o, (p[0], p[1], p[2] + 0.8), t, PAT + 0.7, 3, yaw=0.0)
    c = cam((p[0] + 1.0, p[1] + 0.4, 7.2), (p[0], p[1], p[2] + 0.3), (p[0] + 0.8, p[1] + 0.35, 6.2), (p[0], p[1], p[2] + 0.3), kk(t, PAT - 0.1, L15), fov=42, t=t, shake=0.05 * pulse(t, PAT + 0.1, 0.4))
    return o, c, ENV_EXT, FL(t, PAT + 0.05)

def s32(t):   # the bus swerves to the bunny
    k = ramp(t, W_SWERVED - 0.3, W_SWERVED + 0.5)
    xs = 48.0 + 3.0 * k
    o = []
    x0 = busstop(o, t, xs)
    M = busM(0, 0, 1.2 * k, -0.5 * math.sin(math.pi * k), 0, -0.08 * math.sin(math.pi * k))
    bus(o, M, t, GRIN, spin=-xs / 0.62, inside=True)
    kids(o, M, t, {k_: SHOCK for k_ in KIDS} | {'zoe': STAR})
    bunny_stop(o, t, x0)
    snowspray_(o, t, (-3.0, 0.2, 1.5 + 1.2 * k), W_SWERVED - 0.2, W_SWERVED + 0.6)
    c = cam((10.0, 3.0, 11.0), (2.0, 1.8, 1.5), (9.0, 3.0, 10.0), (2.0, 1.8, 1.5), k, fov=52, t=t, shake=0.05 * pulse(t, W_SWERVED + 0.2, 0.4))
    return o, c, ENV_EXT, {}

def snowspray_(o, t, p, a, b, n=26):
    if not (a <= t <= b + 0.6): return
    rnd = random.Random(int(t * 30))
    for i in range(n):
        d = rnd.random() * 0.6
        sph(o, T(p[0] - 2.5 * d - rnd.random(), p[1] + 2.0 * d * (1 - d), p[2] + rnd.uniform(-1.2, 1.2) * d * 2) @ S(0.12 + 0.12 * rnd.random()), SNOW, 0.2, 0.3, shadow=False)

def s33(t):   # the mayor turns red: "One more yell, and it's school on Saturdays too!"
    red = ramp(t, W_RED - 0.4, W_RED + 0.2)
    def ex(o, t_):
        Hd = mayor_in(o, busM(), t_, YELL if tk(t_, W_ONEMORE, W_SAT + 0.5, 4.0) else ANGRY, {'aR': -1.8, 'sR': 0.1, 'bounce': 0.04 * abs(math.sin(t_ * 12)) * red}, k=1)
        if red > 0.05:
            box(o, Hd @ T(0, -0.02, 0.0), 0.375, 0.345, 0.345, C('#FF3030'), 0.15, 0.3, 0.25 * red, shadow=False) if False else None
            for i in range(3): puff(o, (3.0, 4.0, 0.3 * (i - 1)), t_, W_RED + 0.1 * i, n=6, r=0.5)
    o, hd = inn(t, faces={k_: SCARED for k_ in KIDS}, extra=ex, cut=False, xs=51.0, sp=0.0)
    c = cam((1.5, 3.1, 0.0), (3.2, 3.2, 0.0), (1.8, 3.1, 0.0), (3.2, 3.25, 0.0), kk(t, L15 + 1.0, N2), fov=46, t=t, shake=0.03 * red)
    return o, c, env_mix(ENV_SUS, dict(ENV_SUS, sunc=hexc('#FF8A7A', 2.2)), 0.6 * red), {}

def s34(t): return ncu(t, N2, N2E - 0.5, face0=GRIN)   # Noodle: "Bro... let me cook."

def s35(t):   # Noodle climbs up onto Milo's shoulder
    o, hd = inn(t, faces={'milo': SIDEEYE}, nface=HAM, narms=1.0, xs=51.0, sp=0.0, skip=('zoe', 'kid1'))
    mx, mz = KIDS['milo']
    c = cam((mx + 2.3, 2.6, mz - 0.6), (mx, 2.4, mz - 0.25), (mx + 2.0, 2.6, mz - 0.55), (mx, 2.5, mz - 0.25), kk(t, L16 - 0.1, W_DEEPEST), fov=48, t=t)
    return o, c, ENV_IN, {}

def s36(t):   # the deepest breath of his tiny life: Noodle inflates
    k = ramp(t, W_DEEPEST - 0.2, W_LIFE + 0.2)
    o, hd = inn(t, faces={'milo': SHOCK}, skip=('noodle', 'zoe', 'kid1'), xs=51.0, sp=0.0)
    noodle(o, nood_root(busM(), t) @ S(0.5 * (1 + 0.6 * k)), {'face': HAMSHOUT if k > 0.3 else HAM, 'arms': 1.0, 'squash': 1 - 0.1 * k}, t=t)
    p = nood_pt(busM(), t)
    c = ncam(p, 1.9, 1.6, k, t, fov=46, up=0.15)
    return o, c, ENV_SUS, {}

def s37(t):   # [noodle] "Fries." : deep, the whole bus shakes, rings
    def rr(o, t_):
        p = nood_pt(busM(), t_)
        rings(o, (p[0] + 0.3, p[1], p[2]), t_, N3 + 0.05, 3, col=GOLD, yaw=math.pi / 2)
        rings(o, (p[0] + 0.3, p[1], p[2]), t_, N3 + 0.5, 3, col=GOLD, yaw=math.pi / 2)
    o, c, env, post = ncu(t, N3, N3 + 0.8, face0=HAMSHOUT, rr=rr)
    c = ncam(nood_pt(busM(), t), 1.25, 1.0, kk(t, N3 - 0.1, N3E), t, fov=44, up=0.12, shake=0.07 * cl((t - N3) * 2) * (t < N3E))
    return o, c, ENV_IN, FL(t, N3 + 0.05, 0.25)

def drift(t):
    k = ramp(t, L17 - 0.1, W_SMASHED)
    return busM(0, 0, 0.6 * math.sin(math.pi * k), -0.7 * math.sin(math.pi * k), 0, 0.08 * math.sin(math.pi * k))

def s38(t):   # full drift on the snowy road, snow spray
    o = ext(t, 'road', M=drift(t), xs=51.0 + 9.0 * (t - L17), kf={k_: STAR for k_ in KIDS}, face=GRIN)
    snowspray_(o, t, (-3.5, 0.2, 0.8), L17, W_SMASHED, 34)
    c = cam((8.0, 2.4, 10.5), (0.0, 1.8, 0.0), (7.0, 2.5, 9.5), (0.0, 1.9, 0.0), kk(t, L17 - 0.1, W_SMASHED), fov=50, t=t, shake=0.04)
    return o, c, ENV_EXT, {}

def s39(t):   # smashes through a snowman
    bx = -7.0 + 9.0 * (t - W_SMASHED + 0.6)
    o = []
    road(o, t, 60.0, houses=False)
    snowman(o, T(4.6, 0, 0.0), t, smash=W_SNOWMAN - 0.05)
    bus(o, busM(bx - 2.0, 0, 0), t, STAR, spin=-bx / 0.62, inside=True)
    kids(o, busM(bx - 2.0, 0, 0), t, {k_: STAR for k_ in KIDS})
    puff(o, (4.6, 1.2, 0), t, W_SNOWMAN - 0.05, n=24, r=1.8)
    c = cam((9.5, 1.4, 7.0), (3.5, 1.6, 0.0), (9.0, 1.4, 6.5), (3.5, 1.7, 0.0), kk(t, W_SMASHED - 0.2, W_PARKED17), fov=50, t=t, shake=0.1 * pulse(t, W_SNOWMAN, 0.4))
    return o, c, ENV_EXT, FL(t, W_SNOWMAN - 0.05, 0.25)

def s40(t):   # skids to a stop at the fry stand
    k = ramp(t, W_PARKED17 - 0.2, W_STAND + 0.2)
    o = ext(t, 'fries', M=busM(-4.0 + 3.0 * eout(k), 0, 0, 0.15 * math.sin(math.pi * k)), xs=66.0, kf={k_: STAR for k_ in KIDS}, face=GRIN,
            extra=lambda o_, t_: frystand(o_, t_, xs=66.0 - 66.0 + 0.0))
    c = cam((9.0, 2.2, 10.0), (3.0, 2.2, -1.5), (8.4, 2.2, 9.4), (3.0, 2.3, -1.5), k, fov=54, t=t, shake=0.05 * pulse(t, W_STAND, 0.3))
    return o, c, ENV_EXT, {}

def s41(t):   # the potato behind the counter starts singing
    sing = ramp(t, W_SINGING, W_SINGING + 0.2) * (0.5 + 0.5 * math.sin(t * 11))
    o = []
    road(o, t, 66.0, houses=False)
    frystand(o, t, sing)
    bus(o, busM(-1.0, 0, 0), t, GRIN, inside=False)
    c = cam((7.0, 3.3, 2.2), (6.5, 3.1, -3.2), (6.9, 3.25, 1.4), (6.5, 3.1, -3.2), kk(t, W_POTATO - 0.4, PAPA), fov=44, t=t)
    return o, c, ENV_EXT, {}

def s42(t):   # {papa_fritas}: potato sings, notes, flashing light
    sing = 0.5 + 0.5 * math.sin(t * 11)
    o = []
    road(o, t, 66.0, houses=False)
    frystand(o, t, sing)
    bus(o, busM(-1.0, 0, 0), t, STAR, inside=False)
    notes(o, (6.8, 3.9, -2.8), t, [PAPA + 0.1, PAPA + 0.6, PAPA + 1.1])
    c = cam((7.8, 3.4, 3.4), (6.5, 3.2, -3.2), (7.6, 3.35, 2.6), (6.5, 3.2, -3.2), kk(t, PAPA - 0.1, PAPA + 1.5), fov=46, t=t)
    return o, c, ENV_EXT, {'flash': 0.08 * (0.5 + 0.5 * math.sin(t * 12))}

FRYKIDS = [('dan', 4.0, 0.0), ('zoe', 5.2, 0.6), ('milo', 6.5, 0.9), ('kid1', 7.8, 0.5), ('lil', 9.0, 0.1)]
def fry_party(o, t, dancek=1.0, mayor=False, mface=GRIN):
    road(o, t, 66.0, houses=False)
    frystand(o, t, 0.5 + 0.5 * math.sin(t * 11))
    bus(o, busM(-1.0, 0, 0), t, STAR, inside=False)
    for i, (nm, x, z) in enumerate(FRYKIDS):
        pz = {**dance(t, i, gface(nm, GRIN))} if dancek else {**idle(t, i), 'face': gface(nm, GRIN)}
        R = T(x, 0, z) @ RY(-0.15 + 0.1 * i)
        Hd = person(o, nm, nm, R, pz, t)
        if nm == 'milo': noodle(o, R @ T(0.5, 1.88, 0.02) @ S(0.5), {'face': HAMSHOUT, 'arms': 1.0}, t=t)
        if nm != 'milo': frybox(o, R @ T(0.62, 1.55 + 0.4 * dancek, 0.25) @ S(0.8))
    if mayor:
        R = T(5.6, 0, 2.6) @ RY(-0.35)
        return person(o, 'mayor', 'mayor', R, {**idle(t), 'face': mface, 'aR': -1.6, 'eR': 1.2, 'sR': 0.15}, t), R
    return None, None

def s43(t):   # everybody dances outside with fries
    o = []
    fry_party(o, t)
    confetti(o, (6.5, 4.5, 0), t - PAPA - 1.0, n=60, seed=6, spread=6)
    c = cam((6.8, 3.0, 11.5), (6.5, 2.0, 0.0), (6.6, 2.8, 10.5), (6.5, 2.0, 0.0), kk(t, PAPA + 1.3, L19), fov=52, t=t)
    return o, c, ENV_EXT, {'flash': 0.06 * (0.5 + 0.5 * math.sin(t * 12))}

def s44(t):   # even Mayor Hush eats fries, with a ketchup mustache
    o = []
    Hd, R = fry_party(o, t, dancek=0.0, mayor=True, mface=GRIN if t > W_ATE else SIDEEYE)
    fry(o, R @ T(0.75, 1.2 + 0.5 * pulse(t % 0.6, 0.1, 0.4), 0.55) @ RX(-0.6), s=1.6)
    frybox(o, R @ T(-0.62, 1.4, 0.3) @ S(1.1))
    if t > W_KETCHUP - 0.2:
        box(o, Hd @ T(0, -0.16, 0.37), 0.2, 0.035, 0.02, RED, 0.02, 0.6, shadow=False)
    c = cam((6.7, 3.0, 8.8), (5.6, 2.85, 2.6), (6.5, 3.0, 8.0), (5.6, 2.9, 2.6), kk(t, L19 - 0.1, L20), fov=44, t=t)
    return o, c, ENV_EXT, {}

def s45(t):   # now the bus only listens to Noodle: Noodle on the roof, bus grins at him
    def ex(o, t_):
        noodle(o, T(1.5, CEILY + 0.15, 0) @ RY(math.pi / 2) @ S(0.9), {'face': HAMSHOUT if tk(t_, W_LISTENS, W_NOODLE20 + 0.5, 3.0) else GRIN, 'arms': 1.0}, t=t_)
    o = ext(t, 'road', xs=70.0 + 2 * t, kf={k_: SIDEEYE for k_ in KIDS}, skip=('noodle',), face=GRIN, extra=ex, inside=True)
    c = cam((4.6, 5.8, 4.6), (1.5, 4.4, 0.0), (4.0, 5.5, 4.0), (1.5, 4.5, 0.0), kk(t, L20 - 0.1, W_ONLY20), fov=48, t=t)
    return o, c, ENV_GOLD, {}

def s46(t):   # ...and Noodle only knows one word (kids side-eye him)
    o, hd = inn(t, faces={k_: SIDEEYE for k_ in KIDS}, xs=70.0 + 2 * t, skip=('zoe', 'kid1'))
    p = nood_pt(busM(), t)
    c = ncam(p, 1.3, 1.1, kk(t, W_ONLY20 - 0.2, N4), t, fov=52, up=0.2)
    return o, c, ENV_GOLD, {}

def s47(t): return ncu(t, N4, N4 + 0.7, face0=GRIN, env=ENV_GOLD, d=1.15)   # [noodle] "Seeds."

def s48(t):   # end card over the bus driving off
    o = ext(t, 'road', kf={k_: GRIN for k_ in KIDS}, face=GRIN)
    c = cam((9.0, 3.0, 10.0), (0.5, 2.0, 0.0), (8.5, 3.0, 9.5), (0.5, 2.0, 0.0), 0.5, fov=50, t=t)
    return o, c, ENV_GOLD, {}

END0 = VO_END + 0.3
TOTAL = round(END0 + 1.0, 2)
B = [0.0, W_LOUD - 0.35, HU[0] - 0.1, HU[1] - 0.1, L3 - 0.1, W_STRAIGHT - 0.3, L4 - 0.1, W_DROVE4 - 0.3, L5 - 0.1, W_PARKED5 - 0.3,
     L6 - 0.1, W_LEAN - 0.3, W_OTHERS - 0.3, N1 - 0.12, L8 - 0.1, W_JUMPED - 0.6, W_SLAM, HEL - 0.12, L9 - 0.1, W_CLIMBED + 0.3,
     L10 - 0.1, W_FOREVER - 0.2, L11 - 0.1, L12 - 0.1, W_DROVE12 - 0.3, W_SCHOOL12 - 0.2, L13 - 0.1, W_BLINK0 - 0.15, L14 - 0.1, W_ZOE14 - 0.2,
     PAT - 0.1, L15 - 0.1, L15 + 1.0, N2 - 0.12, L16 - 0.1, W_DEEPEST - 0.2, N3 - 0.1, L17 - 0.1, W_SMASHED - 0.2, W_PARKED17 - 0.2,
     L18 - 0.1, PAPA - 0.1, PAPA + 1.4, L19 - 0.1, L20 - 0.1, W_ONLY20 - 0.2, N4 - 0.1, END0, TOTAL]
B = [round(b, 2) for b in B]
FNS = [globals()['s%02d' % i] for i in range(1, 49)]
assert len(B) == len(FNS) + 1, (len(B), len(FNS))
assert all(B[i] < B[i + 1] for i in range(len(B) - 1)), B
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['yells.'], ['school.'], ['"Dunk', 'it!"...'], ['What', 'the', 'helly,', 'bruv?'], ['Fries.'], ['Seeds.']]
EPISODE = 21
