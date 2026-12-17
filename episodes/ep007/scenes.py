import math, random, sys, os, colorsys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 7: "In this town, you turn the color of the last thing you eat."
# Shape: hide-and-seek championship in the park; no mayor. One-off seeker Granny Pickle (40 years undefeated)
# finds all the salad-green kids; fries-yellow Milo hides on the yellow slide, rainbow Noodle distracts her,
# Milo wins -> prize is a trophy full of salad, Noodle eats it and turns green. Hero wins, prize backfires.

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

SKIN0 = Wd.SKIN
GOLD = '#FFC21A'; GREEN = '#46B23A'; ORANGE = '#FF8A1F'; BLUE = '#3C6CFF'; RED = '#E8283C'; PURPLE = '#9B3CE0'
WHITE = C('#FFFFFF')

def tint_col(base, stages, f=1.0):
    c = base
    for hx, k in stages:
        if k <= 0: continue
        tc = C(hx, f)
        c = tuple(x + (y - x) * k for x, y in zip(c, tc))
    return c

def person(o, name, root, pose, stages=()):
    """character tinted by a chain of (hex, k) color changes; whole body incl. skin"""
    stages = [(h, round(cl(k), 2)) for h, k in stages if k > 0.004]
    if not stages: return character(o, name, root, pose)
    key = name + '|' + '|'.join(f'{h}{k}' for h, k in stages)
    if key not in CHARS:
        b = CHARS[name]
        CHARS[key] = dict(b, shirt=tint_col(b['shirt'], stages, 1.0), pants=tint_col(b['pants'], stages, 0.62),
                          shoes=tint_col(b['shoes'], stages, 0.5), hair=tint_col(b['hair'], stages, 0.42))
    old = Wd.SKIN; Wd.SKIN = tint_col(SKIN0, stages, 1.12)
    Hd = character(o, key, root, pose)
    Wd.SKIN = old
    return Hd

def hexrgb(r, g, b): return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
def rainbow_hex(t, off=0.0):
    r, g, b = colorsys.hsv_to_rgb((t * 0.7 + off) % 1.0, 0.85, 1.0); return hexrgb(r, g, b)

def noodle(o, root, pose=None, stages=(), glow=0.0, rainbow_t=None):
    p = pose or {}
    R = root @ T(0, p.get('bounce', 0), 0) @ S(p.get('scale', 1.0))
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    fur = C('#E9A458'); cream = C('#FFF1D6')
    if rainbow_t is not None:
        fur = C(rainbow_hex(rainbow_t)); cream = C(rainbow_hex(rainbow_t, 0.35))
    else:
        st = [(h, cl(k)) for h, k in stages]
        fur = tint_col(fur, st); cream = tint_col(cream, st, 1.3)
    B = R @ T(0, 0.33, 0)
    box(o, B, 0.34, 0.3, 0.3, fur, 0.22, 0.4, emis=glow, face=p.get('face', HAM))
    box(o, B @ T(0, -0.25, 0.06), 0.22, 0.06, 0.245, cream, 0.05, 0.3, emis=glow)
    for s in (-1, 1):
        sph(o, B @ T(s * 0.22, 0.3, -0.02) @ S(0.1, 0.1, 0.06), fur, 0.3, glow)
        sph(o, B @ T(s * 0.22, 0.3, 0.02) @ S(0.06, 0.06, 0.03), C('#FF9FB0'), 0.3)
        aw = p.get('arms', 0.0)
        sph(o, B @ T(s * (0.3 + 0.14 * aw), -0.18 + aw * 0.42, 0.22) @ S(0.075), cream, 0.3, glow)
        sph(o, B @ T(s * 0.16, -0.3, 0.12) @ S(0.09, 0.06, 0.11), cream, 0.3, glow)
        box(o, B @ T(s * 0.37, 0.05, 0), 0.06, 0.13, 0.12, C('#FF4D8D'), 0.05, 0.8)
    arc(o, B @ T(0, 0.05, 0), 0.4, C('#30303A'))
    if rainbow_t is not None and glow > 0.05:
        for i in range(6):
            a = rainbow_t * 5 + i * 1.047
            sph(o, B @ T(math.cos(a) * 0.6, 0.1 + 0.25 * math.sin(a * 1.3), math.sin(a) * 0.6) @ S(0.05), C(rainbow_hex(rainbow_t, i / 6)), 0.5, 1.5, shadow=False)
    return B

CHARS['granny'] = dict(CHARS['teacher'], shirt=C('#6E9E2E'), pants=C('#5B4A3A'), hair=C('#F0F0F0'), hairstyle='bun', scale=1.05)
CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony')

def granny(o, root, pose, medal=1.0, glasses_drop=0.0):
    Hd = character(o, 'granny', root, pose)
    for s in (-1, 1):
        tor(o, Hd @ T(s * 0.16, 0.04 - glasses_drop, 0.37) @ RX(math.pi / 2) @ S(0.13, 0.13, 0.13), C('#2A2A2A'), 0.7)
    box(o, Hd @ T(0, 0.04 - glasses_drop, 0.37), 0.05, 0.015, 0.015, C('#2A2A2A'), 0.01, 0.7)
    if medal > 0:
        sc = 1.05
        Tor = root @ T(0, pose.get('bounce', 0.0), 0) @ S(sc) @ T(0, 0.92, 0) @ RX(pose.get('lean', 0.0))
        box(o, Tor @ T(0, 0.75, 0.27), 0.05, 0.18, 0.01, C('#D7263D'), 0.01, 0.4)
        cyl(o, Tor @ T(0, 0.52, 0.29) @ RX(math.pi / 2) @ S(0.14, 0.02, 0.14), C('#FFC21A'), 0.95, 0.3 * medal)
    return Hd

def milo(o, x, y, z, pose, ry=0.0, gold=1.0):
    return person(o, 'milo', T(x, y, z) @ RY(ry), pose, [(GOLD, gold)])

def sparkle(o, p, t, n=6, r=1.2, col=None, s=0.07):
    for i in range(n):
        a = t * 1.7 + i * 6.28 / n
        tw = 0.5 + 0.5 * math.sin(t * 7 + i * 2)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a * 1.6) * 0.6 * r, p[2] + math.sin(a) * r * 0.5) @ S(s * (0.5 + tw)),
            col or C('#FFF2B0'), 0.5, 1.6, shadow=False)

def ring(o, p, t, at, maxr=4.0, col=None):
    d = t - at
    if d < 0 or d > 0.6: return
    r = 0.3 + maxr * eout(d / 0.6)
    for i in range(22):
        a = i * 2 * math.pi / 22
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]) @ S(0.07 * (1 - d / 0.6) + 0.02), col or C('#FFF2B0'), 0.5, 1.0, shadow=False)

# ---------------------------------------------------------------- props
def strawberry(o, M, s=1.0):
    sph(o, M @ S(0.2 * s, 0.24 * s, 0.2 * s), C(RED), 0.7)
    cone(o, M @ T(0, 0.22 * s, 0) @ S(0.12 * s, 0.07 * s, 0.12 * s), C('#3E9E2E'), 0.4)

def carrot(o, M):
    cone(o, M @ RX(math.pi) @ S(0.09, 0.38, 0.09), C(ORANGE), 0.5)
    for a in (-0.4, 0, 0.4): box(o, M @ T(0, 0.42, 0) @ RZ(a) @ T(0, 0.1, 0), 0.02, 0.12, 0.02, C('#3E9E2E'), 0.01, 0.3)

def blueberry(o, M, s=1.0):
    sph(o, M @ S(0.12 * s), C(BLUE, 0.8), 0.8)

def fries(o, M, n=6):
    box(o, M, 0.2, 0.18, 0.12, C('#E8283C'), 0.03, 0.5)
    box(o, M @ T(0, 0.02, 0.125), 0.1, 0.06, 0.005, C('#FFD23F'), 0.01, 0.3)
    rnd = random.Random(5)
    for i in range(n):
        box(o, M @ T(-0.14 + i * 0.056, 0.22 + rnd.random() * 0.1, rnd.uniform(-0.05, 0.05)) @ RZ(rnd.uniform(-0.2, 0.2)), 0.025, 0.16, 0.025, C('#FFC83A'), 0.01, 0.5)

def fry(o, M):
    box(o, M, 0.025, 0.16, 0.025, C('#FFC83A'), 0.01, 0.5)

def salad_bowl(o, M, full=1.0, s=1.0):
    cyl(o, M @ S(0.42 * s, 0.16 * s, 0.42 * s), C('#F4F4F4'), 0.6)
    rnd = random.Random(9)
    for i in range(9):
        if rnd.random() > full: continue
        a = i * 0.7
        sph(o, M @ T(math.cos(a) * 0.22 * s, 0.17 * s + rnd.random() * 0.08 * s, math.sin(a) * 0.22 * s) @ S(0.15 * s, 0.09 * s, 0.15 * s),
            C(['#4CAF3A', '#6CCB4A', '#2E8B3A'][i % 3]), 0.4)
    if full > 0.3: sph(o, M @ T(0.1 * s, 0.26 * s, 0.05 * s) @ S(0.07 * s), C(RED), 0.7)

def trophy(o, M, salad=0.0, glow=0.3):
    g = C('#FFC21A')
    cyl(o, M @ T(0, 0.04, 0) @ S(0.3, 0.04, 0.3), C('#6B3E1F'), 0.5)
    cyl(o, M @ T(0, 0.2, 0) @ S(0.07, 0.14, 0.07), g, 0.95, glow)
    cyl(o, M @ T(0, 0.55, 0) @ S(0.32, 0.22, 0.32), g, 0.95, glow)
    for s in (-1, 1): tor(o, M @ T(s * 0.36, 0.58, 0) @ RX(math.pi / 2) @ S(0.13, 0.13, 0.13), g, 0.95, glow)
    if salad > 0.02:
        rnd = random.Random(3)
        for i in range(10):
            if i / 10 > salad: continue
            a = i * 0.9
            sph(o, M @ T(math.cos(a) * 0.17, 0.78 + rnd.random() * 0.12 + 0.1 * (i % 3), math.sin(a) * 0.17) @ S(0.14, 0.1, 0.14),
                C(['#4CAF3A', '#6CCB4A', '#2E8B3A'][i % 3]), 0.4)

def snack_table(o, x, z, eaten=0):
    box(o, T(x, 1.1, z), 1.7, 0.06, 0.75, C('#FF4D6D'), 0.03, 0.4, checker=0.0)
    for sx in (-1.5, 1.5):
        for sz in (-0.6, 0.6): box(o, T(x + sx, 0.55, z + sz), 0.06, 0.55, 0.06, C('#F4F4F4'), 0.02, 0.4)
    # bowls: blueberries, strawberries, jelly jar, sprinkles
    rnd = random.Random(4)
    for bi, (bx, col) in enumerate(((-1.15, BLUE), (-0.4, RED), (0.35, PURPLE), (1.1, None))):
        if bi < eaten: cyl(o, T(x + bx, 1.24, z) @ S(0.3, 0.08, 0.3), C('#F4F4F4'), 0.6); continue
        if bi == 2:
            cyl(o, T(x + bx, 1.4, z) @ S(0.2, 0.25, 0.2), C(PURPLE, 0.7), 0.9, 0.15)
            cyl(o, T(x + bx, 1.68, z) @ S(0.22, 0.04, 0.22), C('#FFFFFF'), 0.4)
            continue
        cyl(o, T(x + bx, 1.24, z) @ S(0.3, 0.08, 0.3), C('#F4F4F4'), 0.6)
        for i in range(10):
            a = rnd.random() * 6.28; r = rnd.random() * 0.2
            p = T(x + bx + math.cos(a) * r, 1.36 + rnd.random() * 0.1, z + math.sin(a) * r)
            if col is None:
                box(o, p @ RY(a) @ RZ(a), 0.06, 0.015, 0.015, C(rainbow_hex(i / 10)), 0.01, 0.5, emis=0.2, shadow=False)
            elif col == RED: strawberry(o, p, 0.45)
            else: blueberry(o, p, 0.7)

def home_base(o, x, z, hit=0.0):
    cyl(o, T(x, 0.03, z) @ S(0.7, 0.03, 0.7), C('#FFFFFF'), 0.5, 0.4 * hit)
    cyl(o, T(x, 1.3, z - 0.55) @ S(0.05, 1.3, 0.05), C('#F4F4F4'), 0.6)
    box(o, T(x + 0.38, 2.3, z - 0.55), 0.36, 0.22, 0.02, C('#E8283C'), 0.01, 0.4, emis=0.2 * hit)

BUNT = [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#4F8BFF'), C('#B45CFF')]
def bunting(o, x0, x1, y, z, n=14):
    for i in range(n):
        u = i / (n - 1); x = x0 + (x1 - x0) * u; yy = y - 0.5 * math.sin(math.pi * u)
        cone(o, T(x, yy - 0.2, z) @ RX(math.pi) @ S(0.16, 0.22, 0.03), BUNT[i % 5], 0.4, 0.15, shadow=False)

HB = [(-3.0, -0.2), (-0.9, -0.7), (1.2, -0.2)]   # hiding bushes
def hbush(o, x, z, s=1.4, shake=0.0):
    for dx, dy, r in ((-0.4, 0.4, 0.6), (0.3, 0.45, 0.65), (0, 0.7, 0.55), (0.0, 0.35, 0.6)):
        sph(o, T(x + dx * s + shake, dy * s, z + 0.15 * s) @ S(r * s), C('#4CAF3A'), 0.25)

SLIDE = (6.0, -4.0)
CH_C = np.array((6.0, 0.7, -2.2)); CH_DOWN = np.array((0.0, -math.sin(0.6), math.cos(0.6))); CH_N = np.array((0.0, math.cos(0.6), math.sin(0.6)))
def park(o, bushes=True, flags=True):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#6CC24A'), checker=2.0)
    ground(o, T(9, 0.02, 0) @ S(1.2, 0.04, 40), C('#E3CFA0'))
    for i, (x, z, s) in enumerate([(-7, -6, 1.2), (4, -11, 1.1), (-10, 2, 1.0), (11, 1, 1.3), (-3, -14, 1.2), (9, -16, 1.0), (-13, -10, 1.3), (13, -7, 1.2)]):
        tree(o, x, z, s, seed=100 + i)
    if bushes:
        for x, z in HB: hbush(o, x, z)
    sx, sz = SLIDE
    box(o, T(sx, 1.2, sz), 0.8, 0.08, 0.8, C('#FF4D6D'), 0.04, 0.7)
    for ax in (-0.7, 0.7):
        for az in (-0.7, 0.7): cyl(o, T(sx + ax, 0.6, sz + az) @ S(0.06, 0.6, 0.06), C('#4F8BFF'), 0.7)
    box(o, T(*CH_C) @ RX(0.6), 0.5, 0.05, 1.3, C('#FFC21A'), 0.05, 0.9)
    for s in (-1, 1): box(o, T(CH_C[0] + s * 0.5, CH_C[1] + 0.08, CH_C[2]) @ RX(0.6), 0.04, 0.1, 1.3, C('#FFC21A'), 0.03, 0.9)
    if flags: bunting(o, -6, 4, 4.6, -3.5)

def on_chute(u, lift=0.32):
    """point on chute; u=-1 top .. +1 bottom"""
    p = CH_C + CH_DOWN * 1.25 * u + CH_N * lift
    return tuple(p)

KIDS = [('kid1', -2.4), ('kid2', -1.2), ('friend', 0.0), ('kid3', 1.2), ('girl', 2.4)]

# ---------------------------------------------------------------- scenes
def s01(t):  # hook: you turn the color of the last thing you eat 0-2.9
    o = []; park(o)
    for i, (nm, x, z, hx) in enumerate([('adult1', -2.6, -0.5, BLUE), ('adult2', 2.7, -1.0, ORANGE), ('kid3', -1.2, -2.5, PURPLE), ('kid2', 1.6, -3.2, GREEN)]):
        person(o, nm, T(x, 0, z) @ RY(0.3 * (1 if x < 0 else -1)), {**idle(t, i), 'face': HAPPY}, [(hx, 1.0)])
    bite = 0.91
    k = ramp(t, bite, bite + 0.45)
    person(o, 'kid1', T(0, 0, 3), {**idle(t), 'face': GRIN if t < bite else (SHOCK if t < 2.0 else GRIN), 'aR': -1.5 * (t < bite + 0.2), 'sR': -0.3}, [(RED, k)])
    if t < bite + 0.15: strawberry(o, T(0.38, 2.15 - 0.3 * ramp(t, 0.2, 0.7) + 0.3, 3.5), 1.0 - 0.4 * ramp(t, bite, bite + 0.15))
    ring(o, (0, 2.2, 3.2), t, bite + 0.1, 2.0, C('#FF9AA8'))
    c = cam((0.0, 2.1, 9.6), (0.0, 2.0, 3.0), (0.0, 2.6, 12.5), (0.0, 1.9, 1.0), ease((t - 1.4) / 1.5), fov=44, t=t)
    return o, c, ENV_DAY, {'flash': 0.15 * pulse(t, bite + 0.1, 0.3)}

def s02(t):  # carrot -> orange, blueberry -> blue 2.9-5.7
    o = []; park(o)
    ko = ramp(t, 3.4, 3.85); kb = ramp(t, 4.7, 5.15)
    face = HAPPY if t < 3.4 else (SHOCK if t < 4.2 else (GRIN if t < 4.7 else VSHOCK))
    person(o, 'friend', T(0, 0, 3), {**idle(t), 'face': face, 'aR': -1.5, 'sR': -0.3}, [(ORANGE, ko), (BLUE, kb)])
    if t < 3.45: carrot(o, T(0.4, 2.35, 3.5) @ RZ(0.4))
    elif 4.0 < t < 4.75: blueberry(o, T(0.4, 2.4, 3.5), 2.0)
    ring(o, (0, 2.2, 3.2), t, 3.5, 1.8, C('#FFB070'))
    ring(o, (0, 2.2, 3.2), t, 4.8, 1.8, C('#8AA8FF'))
    c = cam((0.0, 2.1, 9.6), (0.0, 2.05, 3.0), (0.0, 2.1, 9.0), (0.0, 2.05, 3.0), ease((t - 2.9) / 2.8), fov=42, t=t)
    return o, c, ENV_DAY, {'flash': 0.1 * (pulse(t, 3.5, 0.3) + pulse(t, 4.8, 0.3))}

def s03(t):  # hide-and-seek championship in the park 5.7-8.85
    o = []; park(o)
    home_base(o, 3.5, 3.0)
    for i, (nm, x) in enumerate(KIDS):
        j = abs(math.sin(t * 5 + i)) * 0.25 * (t > 6.7)
        character(o, nm, T(x * 1.1, j, 2.2 + 0.4 * (i % 2)), {**idle(t, i), 'face': GRIN, 'aL': -2.6 * (i % 2), 'aR': -2.6 * ((i + 1) % 2), 'sL': 0.3, 'sR': 0.3})
    milo(o, 0.6, 0, 4.0, {**idle(t), 'face': GRIN}, gold=0.0)
    noodle(o, T(1.3, 0, 4.2), {'face': HAM, 'bounce': abs(math.sin(t * 6)) * 0.2, 'arms': 0.7})
    c = cam((0.0, 7.0, 17.0), (0.0, 2.5, -1.0), (0.0, 3.3, 12.0), (0.0, 1.8, 1.5), ease((t - 5.7) / 3.1), fov=48, t=t)
    return o, c, ENV_DAY, {}

def s04(t):  # every kid ate a giant salad... turned bush green 8.85-12.38
    o = []; park(o)
    gk = ramp(t, 11.75, 12.1)
    for i, (nm, x) in enumerate(KIDS):
        eat = (t > 10.0) and (int(t * 6 + i) % 2 == 0)
        person(o, nm, T(x, 0, 2.0), {**idle(t, i), 'face': (GRIN if eat else HAPPY) if gk < 0.5 else SMUG, 'aL': -1.2, 'aR': -1.2, 'sL': -0.3, 'sR': -0.3, 'nod': 0.15 * eat}, [(GREEN, gk)])
        salad_bowl(o, T(x, 1.55 + 0.05 * eat, 2.55), 1.0 - 0.6 * ramp(t, 10.2, 11.5), 0.8)
    for i, (nm, x) in enumerate(KIDS): ring(o, (x, 2.0, 2.4), t, 11.85 + i * 0.04, 1.2, C('#9CFF8A'))
    c = cam((0.0, 2.5, 11.5), (0.0, 1.9, 2.0), (0.0, 2.4, 10.2), (0.0, 1.9, 2.0), ease((t - 8.85) / 3.5), fov=44, t=t)
    return o, c, ENV_DAY, {'flash': 0.15 * pulse(t, 11.9, 0.3)}

def s05(t):  # Except me. french fries for breakfast 12.38-15.0
    o = []; park(o)
    for i, (nm, x) in enumerate(KIDS[:4]):
        person(o, nm, T(x * 1.4, 0, -1.0), {**idle(t, i), 'face': SMUG}, [(GREEN, 1.0)])
    chew = t > 13.74 and int(t * 8) % 2 == 0
    milo(o, 0, 0, 3.0, {**idle(t), 'face': SMUG if t < 13.3 else GRIN, 'aR': -1.4, 'sR': -0.25, 'nod': 0.08 * chew})
    fries(o, T(0.45, 1.95, 3.55))
    if 13.5 < t < 13.9: fry(o, T(0.25, 2.45 + 0.2 * ramp(t, 13.5, 13.75), 3.45) @ RZ(1.2))
    sparkle(o, (0, 1.8, 3.0), t, 6, 1.1)
    c = cam((0.0, 2.2, 9.8), (0.0, 2.05, 3.0), (0.0, 2.15, 9.2), (0.0, 2.05, 3.0), ease((t - 12.38) / 2.6), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s06(t):  # bright golden yellow. Everybody laughed 15.0-17.84
    o = []; park(o)
    laugh = t > 17.0
    for i, (nm, x, z) in enumerate([('kid1', -2.3, 1.2), ('kid2', -1.3, 0.0), ('kid3', 1.3, 0.0), ('girl', 2.3, 1.2)]):
        hop = abs(math.sin(t * 9 + i)) * 0.15 * laugh
        person(o, nm, T(x, hop, z) @ RY(0.5 if x < 0 else -0.5), {**idle(t, i), 'face': GRIN if laugh else SHOCK,
               'aR': -1.6 * laugh, 'sR': -0.2, 'nod': -0.15 * laugh * abs(math.sin(t * 12))}, [(GREEN, 1.0)])
    gl = pulse(t, 15.81, 0.7)
    milo(o, 0, 0, 2.6, {**idle(t), 'face': HAPPY if t < 16.8 else SAD, 'nod': 0.2 * laugh})
    sparkle(o, (0, 1.8, 2.6), t, 8, 1.2 + 0.4 * gl, s=0.08 + 0.05 * gl)
    c = cam((0.0, 2.6, 10.5), (0.0, 1.8, 1.2), (0.0, 2.5, 9.6), (0.0, 1.8, 1.2), ease((t - 15.0) / 2.8), fov=46, t=t)
    return o, c, ENV_DAY, {'flash': 0.12 * gl}

def s07(t):  # the seeker: Granny Pickle, forty years undefeated (LOW ANGLE) 17.74-20.86
    o = []; park(o)
    arrive = 18.9
    z = 1.2 - 3.0 * (1 - ramp(t, 17.74, arrive))
    pose = {**(walk(t, 6.0, 0.45) if t < arrive else idle(t)), 'face': SMUG if t < 19.9 else ANGRY}
    if t > 19.95: pose.update(aR=-2.4 * ramp(t, 19.95, 20.2), sR=-0.45)
    granny(o, T(0.0, 0, z), pose, medal=1.0 + 2.0 * pulse(t, 20.1, 0.5))
    sparkle(o, (0.0, 2.6, z + 0.4), t, 3, 0.4, s=0.05 + 0.08 * pulse(t, 20.1, 0.5))
    c = cam((0.3, 0.55, 6.6), (0.0, 2.9, 0.5), (0.2, 0.5, 6.0), (0.0, 3.1, 0.5), ease((t - 17.74) / 3.1), fov=50, t=t, roll=-0.04, shake=0.04 * pulse(t, arrive, 0.3))
    return o, c, ENV_DAY, {'vig': 1.3, 'flash': 0.08 * pulse(t, 20.1, 0.3)}

def s08(t):  # counted to ten... green kids dove into the bushes 20.86-24.48
    o = []; park(o, bushes=False)
    for x, z in HB: hbush(o, x, z, shake=0.12 * math.sin(t * 40) * sum(pulse(t, 23.5 + 0.12 * i, 0.4) for i in range(3)))
    granny(o, T(4.8, 0, 2.6) @ RY(math.pi * 0.85), {**idle(t), 'face': SMUG, 'aL': -2.3, 'aR': -2.3, 'sL': 0.35, 'sR': 0.35, 'nod': 0.1})
    for i, (nm, x) in enumerate(KIDS[:3] + KIDS[3:]):
        bx, bz = HB[i % 3]; bx += (i // 3) * 0.6 - 0.3 * (i >= 3)
        sx, sz = x * 0.9, 3.2
        d0 = 23.2 + 0.08 * i
        k = ramp(t, d0, d0 + 0.5)
        if k >= 1: continue
        x_ = sx + (bx - sx) * k; z_ = sz + (bz - sz) * k; y_ = 1.4 * math.sin(math.pi * k) - 1.0 * k * k
        pose = {**(walk(t, 9.0, 0.6) if 21.8 < t < d0 else idle(t, i)), 'face': SHOCK if t > 21.8 else HAPPY}
        if k > 0: pose.update(aL=-2.8, aR=-2.8, lean=0.9 * k)
        person(o, nm, T(x_, y_, z_) @ RY(math.pi * 0.95 if t > 21.8 else 0.0), pose, [(GREEN, 1.0)])
    c = cam((0.5, 4.2, 14.0), (0.5, 1.2, 0.5), (0.5, 3.6, 12.5), (0.0, 1.2, 0.5), ease((t - 20.86) / 3.6), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s09(t):  # nowhere to hide... lay flat on the big yellow slide 24.48-28.08
    o = []; park(o)
    if t < 25.95:
        look = math.sin((t - 24.6) * 5.0) * 0.7 * (t > 24.9)
        milo(o, 0, 0, 3.0, {**idle(t), 'face': SHOCK, 'yaw': look, 'aL': -0.6, 'aR': -0.6, 'sL': 0.6, 'sR': 0.6})
        c = cam((0.0, 2.2, 9.8), (0.0, 2.05, 3.0), (0.0, 2.15, 9.0), (0.0, 2.05, 3.0), ease((t - 24.48) / 1.5), fov=42, t=t)
        return o, c, ENV_DAY, {}
    k = ramp(t, 26.0, 26.45)
    feet = on_chute(0.85, 0.08)
    a = -0.97 * k
    Mroot = T(feet[0], feet[1] + 1.5 * (1 - k), feet[2] + 1.2 * (1 - k)) @ RX(a)
    milo(o, 0, 0, 0, {'face': SMUG if t > 27.2 else SHOCK, 'aL': 0.0, 'aR': 0.0, 'sL': 0.05, 'sR': 0.05}, ry=0.0) if False else None
    person(o, 'milo', Mroot, {'face': SMUG if t > 27.2 else SHOCK, 'sL': 0.05, 'sR': 0.05}, [(GOLD, 1.0)])
    c = cam((2.6, 3.4, 3.6), (6.0, 1.3, -2.4), (3.0, 3.6, 3.0), (6.0, 1.4, -2.4), ease((t - 25.95) / 2.1), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s10(t):  # Granny Pickle marched straight to the bushes 28.08-30.44
    o = []; park(o)
    x = 5.5 - 3.6 * ramp(t, 28.1, 30.2)
    granny(o, T(x, 0, 1.6) @ RY(-math.pi / 2), {**walk(t, 7.5, 0.6), 'face': ANGRY, 'lean': 0.12})
    c = cam((x + 2.5, 1.0, 9.0), (x - 1.2, 2.3, 1.0), (x + 2.0, 1.0, 8.5), (x - 1.4, 2.4, 1.0), 0.5, fov=46, t=t)
    return o, c, ENV_DAY, {}

GK = (30.44, 31.05, 31.67)
def s11(t):  # Green kid x3, found them all in ten seconds 30.34-34.58
    o = []; park(o, bushes=False)
    grab = sum(pulse(t, a, 0.3) for a in GK)
    granny(o, T(3.3, 0, 1.4) @ RY(-1.2), {**idle(t), 'face': SMUG if t < 33.1 else GRIN, 'aR': -2.0 * cl(grab * 2), 'sR': -0.2})
    for i, (x, z) in enumerate(HB):
        a = GK[i]
        k = back((t - a) / 0.3) if t > a else 0.0
        hbush(o, x, z, shake=0.15 * math.sin(t * 50) * pulse(t, a, 0.3))
        if k > 0:
            person(o, KIDS[i][0], T(x, -2.4 + 2.4 * k, z + 0.9 * k), {**idle(t, i), 'face': SHOCK if t < 33.1 else SAD, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, [(GREEN, 1.0)])
        ring(o, (x, 2.2, z + 1.0), t, a, 1.2, C('#9CFF8A'))
    c = cam((0.0, 3.0, 11.5), (0.0, 1.5, 0.0), (0.0, 2.8, 10.5), (0.0, 1.6, 0.0), ease((t - 30.34) / 4.2), fov=46, t=t, shake=0.04 * grab)
    return o, c, ENV_DAY, {}

CR1 = (37.18, 37.54, 37.91)
TBL = (0.0, 1.0)
def s12(t):  # Noodle found the snack table... Crunch, crunch, munch! 34.48-38.53
    o = []; park(o, flags=False)
    snack_table(o, *TBL)
    hop = ramp(t, 35.6, 36.1)
    hx = -2.6 + 1.5 * hop; hy = 1.16 * hop + 0.6 * math.sin(math.pi * hop)
    hp = sum(pulse(t, a, 0.25) for a in CR1)
    st = [(BLUE, ramp(t, 37.0, 38.2) * 0.35)]
    noodle(o, T(hx, hy, TBL[1] + 0.1) @ RY(0.5 * (1 - hop)), {'face': HAMSHOUT if hp > 0.2 else HAM, 'arms': 1.0 if t > 37.0 else 0.3 * math.sin(t * 9), 'squash': 1 - 0.2 * hp, 'bounce': (1 - hop) * abs(math.sin(t * 8)) * 0.15}, stages=st)
    for k, a in enumerate(CR1):
        d = t - a
        if 0 < d < 0.5:
            for j in range(5):
                blueberry(o, T(hx + math.cos(j * 1.3 + k) * d * 1.6, hy + 0.7 + d * 1.5 - 4 * d * d, TBL[1] + 0.3 + math.sin(j * 1.3) * 0.3), 0.4)
    if t < 36.0:
        c = cam((-0.6, 2.4, 8.5), (-0.6, 1.4, 1.0), (-0.8, 2.3, 7.8), (-0.8, 1.4, 1.0), ease((t - 34.48) / 1.5), fov=44, t=t)
    else:
        c = cam((-1.3, 2.2, 5.6), (-1.2, 1.6, 1.0), (-1.3, 2.1, 5.0), (-1.2, 1.6, 1.0), ease((t - 36.0) / 2.5), fov=42, t=t, shake=0.03 * hp)
    return o, c, ENV_DAY, {}

FOODS = ((38.53, -1.15, BLUE), (39.15, -0.4, RED), (39.80, 0.35, PURPLE))
def s13(t):  # Blueberries, strawberries, grape jelly, rainbow sprinkles 38.43-41.67
    o = []
    park(o, flags=False)
    eaten = sum(1 for a, _, _ in FOODS if t > a + 0.45) + (1 if t > 41.0 else 0)
    snack_table(o, *TBL, eaten=eaten)
    xs = [(-1.15, 38.43), (-0.4, 39.05), (0.35, 39.7), (1.1, 40.36)]
    hx = xs[0][0]
    for x, a in xs:
        if t > a: hx = x
    st = []
    for a, _, hx_ in FOODS: st.append((hx_, ramp(t, a + 0.15, a + 0.4)))
    rb = t > 40.6
    hop = sum(pulse(t, a, 0.2) for _, a in xs)
    noodle(o, T(hx - 0.25, 1.16 + 0.2 * hop, TBL[1] + 0.35), {'face': HAMSHOUT if hop > 0.3 else HAM, 'arms': 1.0, 'squash': 1 + 0.15 * hop},
           stages=st, rainbow_t=(t if rb else None), glow=0.25 * ramp(t, 40.6, 41.4))
    if rb: ring(o, (hx, 1.6, TBL[1] + 0.5), t, 40.62, 1.0, C('#FFFFFF'))
    c = cam((hx, 2.1, 5.6), (hx, 1.55, 1.0), (hx, 2.1, 5.6), (hx, 1.55, 1.0), 0.0, fov=40, t=t)
    return o, c, ENV_DAY, {'flash': 0.12 * pulse(t, 40.62, 0.3)}

def s14(t):  # tiny glowing rainbow... and ran 41.57-44.98
    o = []; park(o, flags=False)
    snack_table(o, *TBL, eaten=4)
    run = ramp(t, 44.2, 44.9)
    hx = 1.1 + 5.0 * run
    gl = 0.3 + 0.6 * ramp(t, 42.6, 43.3)
    noodle(o, T(hx, 1.16 * (1 - run) + abs(math.sin(t * 14)) * 0.2 * (run > 0), TBL[1] + 0.35) @ RY(1.2 * (run > 0)),
           {'face': HAMSHOUT if t > 43.1 else SMUG, 'arms': 1.0, 'squash': 1 + 0.08 * math.sin(t * 10)}, rainbow_t=t, glow=gl)
    if run > 0:
        for i in range(6):
            sph(o, T(hx - 0.5 - i * 0.35, 1.16 * (1 - run) + 0.4, TBL[1] + 0.35) @ S(0.1 * (1 - i / 6)), C(rainbow_hex(t, i / 6)), 0.5, 1.4, shadow=False)
    cx = 1.1 + 2.0 * run
    c = cam((cx, 2.0, 5.4), (cx, 1.5, 1.0), (cx, 2.0, 5.0), (cx, 1.5, 1.0), ease((t - 41.57) / 3.0), fov=42, t=t)
    return o, c, ENV_DAY, {'flash': 0.06 * pulse(t, 43.2, 0.4)}

CR2 = (46.95, 47.36, 47.77)
def s15(t):  # Granny chased him in circles. Crunch x3 44.88-48.44
    o = []; park(o, bushes=False)
    a = (t - 44.88) * 3.2
    R = 1.7
    hp = sum(pulse(t, x, 0.25) for x in CR2)
    nx, nz = math.cos(a) * R, math.sin(a) * R + 2.0
    noodle(o, T(nx, abs(math.sin(t * 14)) * 0.25 + 0.3 * hp, nz) @ RY(-a), {'face': HAMSHOUT if hp > 0.2 else SMUG, 'arms': 1.0, 'squash': 1 - 0.2 * hp}, rainbow_t=t, glow=0.7)
    b = a - 0.9
    gx, gz = math.cos(b) * R, math.sin(b) * R + 2.0
    granny(o, T(gx, 0, gz) @ RY(-b), {**walk(t, 10.0, 0.75), 'face': ANGRY, 'lean': 0.2, 'aL': -1.6, 'aR': -1.6})
    for i in range(4):
        tr = a - 0.15 * (i + 1)
        sph(o, T(math.cos(tr) * R, 0.4, math.sin(tr) * R + 2.0) @ S(0.09), C(rainbow_hex(t, i / 4)), 0.5, 1.2, shadow=False)
    if t > 45.9: dz = 1; [sph(o, T(gx + math.cos(t * 6 + i * 2.1) * 0.5, 3.6, gz + math.sin(t * 6 + i * 2.1) * 0.5) @ S(0.08), C('#FFF2B0'), 0.5, 1.2, shadow=False) for i in range(3)]
    c = cam((0.0, 6.0, 12.5), (0.0, 1.0, 1.8), (0.0, 5.4, 11.8), (0.0, 1.1, 1.8), ease((t - 44.88) / 3.5), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s16(t):  # She stopped. She sniffed. "I smell... french fries." 48.34-51.8
    o = []; park(o)
    sn = pulse(t, 49.22, 0.25) + pulse(t, 49.45, 0.25) + pulse(t, 49.75, 0.3)
    face = ANGRY if t < 49.0 else (NEUTRAL if t < 50.5 else SHOCK)
    granny(o, T(0, 0, 3.0) @ RY(0.25), {**idle(t), 'face': face, 'nod': -0.18 * sn, 'squash': 1 + 0.02 * sn, 'bounce': 0.04 * math.sin(t * 9) * (t < 48.9)})
    for i in range(7):
        u = ((t - 48.6) * 0.5 + i / 7) % 1.0
        sph(o, T(-2.6 + 2.4 * u, 2.3 + 0.25 * math.sin(u * 9 + i), 3.2 + 0.2 * math.sin(i)) @ S(0.07 + 0.05 * math.sin(math.pi * u)), C('#FFD23F'), 0.3, 0.6 * (t > 49.0), shadow=False)
    c = cam((0.0, 2.25, 9.9), (0.0, 2.2, 3.0), (0.0, 2.25, 9.2), (0.0, 2.25, 3.0), ease((t - 48.34) / 3.4), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s17(t):  # spun around and yelled... Papa frita! 51.7-54.58
    o = []; park(o)
    sp = ramp(t, 51.97, 52.4)
    yell = t > 53.4
    hp = pulse(t, 53.45, 0.5) + pulse(t, 53.81, 0.5)
    pose = {**idle(t), 'face': VSHOCK if yell else (ANGRY if sp > 0.5 else SHOCK), 'aR': -1.6 * ramp(t, 52.5, 52.8), 'sR': -0.1, 'squash': 1 + 0.06 * hp}
    if yell: pose.update(aL=-2.8, sL=0.6)
    granny(o, T(0, 0.15 * hp, 2.6) @ RY(math.pi * (1 - sp) * 1.0 + 0.0), pose)
    if yell: confetti(o, (0, 3.6, 2.0), t - 53.45, n=55, seed=11, spread=4)
    c = cam((0.4, 1.4, 9.4), (0.0, 2.5, 2.6), (0.3, 1.3, 8.6), (0.0, 2.55, 2.6), ease((t - 51.7) / 2.8), fov=44, t=t, shake=0.07 * hp, roll=-0.03)
    return o, c, ENV_DAY, {'flash': 0.12 * pulse(t, 53.45, 0.25), 'vig': 1.15}

HOME = (6.0, 2.2)
def s18(t):  # zoomed down the slide and hit home base first 54.48-57.85
    o = []; park(o)
    hit = t > 56.75
    home_base(o, *HOME, hit=pulse(t, 56.75, 0.6) * 2 + 0.5 * hit)
    s = ramp(t, 55.2, 55.9)
    if t < 55.9:
        feet = on_chute(0.85 - 0.0 * s, 0.08)
        u = -0.2 + 1.3 * s
        p = on_chute(u, 0.08)
        person(o, 'milo', T(p[0], p[1], p[2] + 0.0) @ RX(-0.97 + 0.4 * s), {'face': DETER if t < 55.2 else GRIN, 'aL': -2.6 * s, 'aR': -2.6 * s, 'sL': 0.3, 'sR': 0.3}, [(GOLD, 1.0)])
    else:
        k = ramp(t, 55.9, 56.75)
        z = -0.9 + (HOME[1] - 0.1 + 0.9) * k
        jump = 0.6 * math.sin(math.pi * ramp(t, 57.1, 57.6))
        pose = {**(walk(t, 12, 0.7) if k < 1 else idle(t)), 'face': GRIN}
        if t > 57.1: pose.update(aL=-2.8, aR=-2.8, sL=0.4, sR=0.4)
        milo(o, 6.0, jump, z, pose)
    gx = 0.5 + 3.5 * ramp(t, 55.3, 57.2)
    granny(o, T(gx, 0, 1.0) @ RY(math.pi / 2), {**walk(t, 10, 0.7), 'face': VSHOCK, 'lean': 0.2, 'aL': -1.6, 'aR': -1.6})
    if hit: confetti(o, (6, 1.5, HOME[1]), t - 56.75, n=40, seed=2, spread=4)
    c = cam((2.8, 2.6, 8.5), (5.8, 1.3, -0.8), (2.4, 2.4, 9.2), (5.6, 1.4, 0.4), ease((t - 54.48) / 3.3), fov=46, t=t, shake=0.05 * pulse(t, 56.75, 0.3))
    return o, c, ENV_DAY, {'flash': 0.12 * pulse(t, 56.75, 0.3)}

def s19(t):  # whole park cheered; Granny's first loss in forty years 57.75-61.56
    o = []; park(o)
    if t < 59.0:
        home_base(o, 0.0, 3.2, 0.5)
        milo(o, 0, 0.3 * abs(math.sin(t * 6)), 3.0, {**idle(t), 'face': GRIN, 'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4})
        for i, (nm, x) in enumerate(KIDS):
            j = abs(math.sin(t * 7 + i)) * 0.4 * (t > 58.5)
            person(o, nm, T(x * 1.2, j, 1.0 - abs(x) * 0.3), {**idle(t, i), 'face': GRIN, 'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4}, [(GREEN, 1.0)])
        if t > 58.6: confetti(o, (0, 4.0, 2.0), t - 58.6, n=80, seed=5, spread=6)
        c = cam((0.0, 2.8, 12.0), (0.0, 1.9, 1.8), (0.0, 2.6, 11.0), (0.0, 1.9, 1.8), ease((t - 57.75) / 1.3), fov=46, t=t)
        return o, c, ENV_DAY, {}
    drop = ramp(t, 60.1, 60.5) * 0.25
    granny(o, T(0, 0, 3.0), {**idle(t), 'face': SHOCK if t < 59.9 else SAD, 'nod': 0.25 * ramp(t, 60.1, 60.8), 'sL': 0.05, 'sR': 0.05}, medal=1.0 - ramp(t, 60.2, 60.4), glasses_drop=drop)
    if t > 60.2:
        d = t - 60.2
        cyl(o, T(0.1, max(0.05, 2.5 - 6 * d * d), 3.35) @ RX(math.pi / 2 + d * 6) @ S(0.15, 0.02, 0.15), C('#FFC21A'), 0.95, 0.3)
    c = cam((0.0, 2.3, 9.6), (0.0, 2.2, 3.0), (0.0, 2.3, 9.0), (0.0, 2.2, 3.0), ease((t - 59.0) / 2.5), fov=42, t=t)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.4), {'vig': 1.2}

def s20(t):  # My prize? A golden trophy... full of salad 61.46-64.61
    o = []; park(o)
    sal = ramp(t, 63.9, 64.2)
    milo(o, 0, 0, 3.0, {**idle(t), 'face': GRIN if t < 63.9 else (VSHOCK if t < 64.3 else SAD), 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    trophy(o, T(0, 0.7 + 0.1 * pulse(t, 62.61, 0.4), 3.95) @ S(1.1), salad=sal, glow=0.3 + 1.0 * pulse(t, 62.61, 0.6))
    sparkle(o, (0, 1.5, 3.6), t, 6, 0.6 + 0.3 * pulse(t, 62.61, 0.6), s=0.06)
    c = cam((0.0, 2.0, 9.4), (0.0, 1.85, 3.0), (0.0, 1.95, 8.7), (0.0, 1.85, 3.0), ease((t - 61.46) / 3.2), fov=42, t=t)
    return o, c, ENV_DAY, {'flash': 0.08 * pulse(t, 62.61, 0.3)}

CR3 = (65.58, 65.96, 66.33)
def s21(t):  # Noodle ate it all. Crunch x3 64.51-66.97
    o = []; park(o)
    eatk = ramp(t, 65.4, 66.5)
    hp = sum(pulse(t, a, 0.25) for a in CR3)
    milo(o, 0, 0, 3.0, {**idle(t), 'face': SHOCK, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    trophy(o, T(0, 0.7, 3.95) @ S(1.1), salad=1.0 - eatk)
    jk = ramp(t, 64.7, 65.3)
    hy = 1.5 + 0.6 * math.sin(math.pi * jk) + 0.2 * hp
    noodle(o, T(-1.2 * (1 - jk), hy - 0.8 * (1 - jk), 4.0) @ S(0.7), {'face': HAMSHOUT if hp > 0.2 else HAM, 'arms': 1.0, 'squash': 1 - 0.2 * hp}, stages=[(GREEN, 0.25 * eatk)])
    for k, a in enumerate(CR3):
        d = t - a
        if 0 < d < 0.5:
            for j in range(5):
                sph(o, T(math.cos(j * 1.3 + k) * d * 1.5, hy + 0.6 + d * 1.5 - 4 * d * d, 3.9 + math.sin(j) * 0.3) @ S(0.07), C('#4CAF3A'), 0.4, shadow=False)
    c = cam((0.0, 1.9, 8.2), (0.0, 1.75, 3.0), (0.0, 1.9, 7.6), (0.0, 1.8, 3.0), ease((t - 64.51) / 2.4), fov=42, t=t, shake=0.03 * hp)
    return o, c, ENV_DAY, {}

def s22(t):  # Now he's green. And I'm still a french fry. 66.87-69.35
    o = []; park(o)
    g = ramp(t, 67.3, 67.6)
    shrug = ramp(t, 68.6, 68.9)
    milo(o, 0, 0, 3.0, {**idle(t), 'face': SAD if t < 68.0 else SMUG, 'sL': 0.05 + 0.55 * shrug, 'sR': 0.05 + 0.55 * shrug, 'aL': -0.6 * shrug, 'aR': -0.6 * shrug, 'tilt': 0.15 * shrug})
    noodle(o, T(0.62, 2.02, 3.05) @ S(0.9), {'face': SMUG, 'arms': 0.6}, stages=[(GREEN, 0.25 + 0.75 * g)])
    ring(o, (0.62, 2.4, 3.2), t, 67.4, 1.0, C('#9CFF8A'))
    sparkle(o, (0, 1.8, 3.0), t, 6, 1.1)
    c = cam((0.0, 2.2, 9.8), (0.2, 2.1, 3.0), (0.0, 2.2, 9.1), (0.2, 2.1, 3.0), ease((t - 66.87) / 2.5), fov=42, t=t)
    return o, c, ENV_DAY, {'flash': 0.08 * pulse(t, 67.4, 0.3)}

def s23(t):  # What color would you be right now? 69.25-71.23
    o = []; park(o)
    milo(o, 0, 0, 3.0, {**idle(t), 'face': HAPPY, 'aR': -1.5, 'sR': 0.3, 'tilt': 0.12})
    noodle(o, T(0.62, 2.02, 3.05) @ S(0.9), {'face': HAM, 'arms': 0.6}, stages=[(GREEN, 1.0)])
    for i in range(5):
        a = t * 1.2 + i * 1.256
        sph(o, T(math.cos(a) * 1.4, 2.2 + 0.4 * math.sin(a * 2), 3.0 + math.sin(a) * 0.4) @ S(0.12), C([RED, ORANGE, GOLD, GREEN, BLUE][i]), 0.6, 0.6, shadow=False)
    c = cam((0.0, 2.2, 9.4), (0.0, 2.1, 3.0), (0.0, 2.2, 8.8), (0.0, 2.1, 3.0), ease((t - 69.25) / 2.0), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s24(t):  # end card 71.23-74.53
    o = []; park(o)
    milo(o, -0.8, 0.1 + abs(math.sin(t * 4)) * 0.1, 3.0, {**idle(t), 'face': GRIN})
    noodle(o, T(0.9, abs(math.sin(t * 5)) * 0.25, 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(t * 9)}, stages=[(GREEN, 1.0)])
    sparkle(o, (-0.8, 1.8, 3.0), t, 6, 1.1)
    c = cam((0, 3.2, 10.5), (0, 3.6, 3), (0, 3.2, 9.5), (0, 3.6, 3), ease((t - 71.23) / 3.3), fov=42, t=t)
    return o, c, ENV_DAY, {}

SCENES = [
    (0.0, 2.9, s01), (2.9, 5.7, s02), (5.7, 8.85, s03), (8.85, 12.38, s04), (12.38, 15.0, s05),
    (15.0, 17.74, s06), (17.74, 20.86, s07), (20.86, 24.48, s08), (24.48, 28.08, s09), (28.08, 30.34, s10),
    (30.34, 34.48, s11), (34.48, 38.43, s12), (38.43, 41.57, s13), (41.57, 44.88, s14), (44.88, 48.34, s15),
    (48.34, 51.7, s16), (51.7, 54.48, s17), (54.48, 57.75, s18), (57.75, 61.46, s19), (61.46, 64.51, s20),
    (64.51, 66.87, s21), (66.87, 69.25, s22), (69.25, 71.23, s23), (71.23, 74.53, s24),
]
TOTAL = 74.53
CATCHPHRASE = ['Crunch,', 'crunch,', 'munch!']
BIG_PHRASES = [['Papa', 'frita!'], ['What', 'color', 'would', 'you', 'be', 'right', 'now?']]
EPISODE = 7
