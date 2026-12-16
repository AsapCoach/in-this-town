import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
from faces import *

# Episode 2: "In this town, every lie you tell pops out of your head as a balloon."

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

def dangle(t, ph=0.0):
    return dict(lL=0.25 + 0.2 * math.sin(t * 3 + ph), lR=-0.15 - 0.2 * math.sin(t * 3 + ph), aL=-0.3, aR=-0.3, sL=0.35, sR=0.35,
                tilt=math.sin(t * 1.2 + ph) * 0.06)

def clap_pose(t, ph=0.0):
    c = abs(math.sin(t * 9 + ph))
    return dict(aL=-1.3, aR=-1.3, sL=-0.15 + 0.35 * c, sR=-0.15 + 0.35 * c, face=GRIN, bounce=0.05 * c)

def env_mix(a, b, k):
    out = {}
    for key in a:
        va, vb = a[key], b.get(key, a[key])
        if isinstance(va, tuple): out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else: out[key] = va + (vb - va) * k
    return out

YEL = C('#FFC21A'); RED = C('#FF3B4A'); BLU = C('#3FA9FF'); PNK = C('#FF6FB5'); GRN = C('#38E08A'); PUR = C('#9B5CFF'); ORG = C('#FF8A3D')
BCOLS = [RED, BLU, PNK, GRN, YEL, PUR, ORG]

CHARS['mayor_bare'] = dict(CHARS['mayor'], mayor=False, hairstyle='none')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#FF9EC4'))

# ---------------------------------------------------------------- props
def string(o, a, b, col=None):
    a = np.array(a, 'f4'); b = np.array(b, 'f4'); d = b - a; L = float(np.linalg.norm(d))
    if L < 1e-3: return
    y = d / L
    x = np.cross(y, [0, 0, 1])
    if np.linalg.norm(x) < 1e-3: x = np.cross(y, [1, 0, 0])
    x /= np.linalg.norm(x); z = np.cross(x, y)
    M = np.eye(4, dtype='f4'); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = (a + b) / 2
    cyl(o, M @ S(0.018, L / 2, 0.018), col or C('#F4F4F4'), 0.2, 0.25, shadow=False)

def balloon(o, p, col, k=1.0, squish=0.0, anchor=None):
    if k <= 0.01: return
    sx = 0.42 * k * (1 + squish); sy = 0.52 * k * (1 - 0.75 * squish)
    sph(o, T(*p) @ S(sx, sy, sx), col, 0.95, 0.12)
    sph(o, T(p[0] - 0.13 * k, p[1] + 0.2 * k, p[2] + 0.3 * k) @ S(0.07 * k, 0.1 * k, 0.04 * k), C('#FFFFFF'), 0.9, 1.2, shadow=False)
    bot = (p[0], p[1] - sy, p[2])
    cone(o, T(bot[0], bot[1] - 0.05 * k, bot[2]) @ S(0.07 * k, 0.09 * k, 0.07 * k), col, 0.8)
    if anchor is not None: string(o, anchor, (bot[0], bot[1] - 0.05 * k, bot[2]))

OFF = [(0.0, 1.45, 0.0), (-0.65, 1.3, 0.1), (0.65, 1.35, -0.1), (-0.3, 2.15, -0.2), (0.38, 2.2, 0.15),
       (-0.95, 2.0, 0.25), (0.95, 1.95, 0.0), (0.0, 2.8, 0.0), (-0.6, 2.75, 0.2), (0.6, 2.7, -0.2)]

def head_balloons(o, anchor, times, t, seed=0, scale=1.0, cols=None, pop_at=None):
    """balloons that pop out of a head (anchor) at given times and stay on strings."""
    cols = cols or BCOLS
    for i, t0 in enumerate(times):
        if t < t0: continue
        if pop_at is not None and t > pop_at + i * 0.09:
            d = t - pop_at - i * 0.09
            if d < 0.6:
                ox, oy, oz = OFF[i % len(OFF)]
                confetti(o, (anchor[0] + ox * scale, anchor[1] + oy * scale, anchor[2] + oz * scale), d, n=14, seed=i + 50, spread=3)
            continue
        ox, oy, oz = OFF[i % len(OFF)]
        k = eout((t - t0) / 0.45)
        sw = math.sin(t * 1.6 + i * 1.3 + seed) * 0.1
        p = (anchor[0] + (ox + sw) * scale * k, anchor[1] + (0.2 + (oy - 0.2) * k) * scale, anchor[2] + oz * scale * k)
        if pop_at is not None and t > pop_at + i * 0.09 - 0.15:
            sq = ramp(t, pop_at + i * 0.09 - 0.15, pop_at + i * 0.09)
            balloon(o, p, cols[(i + seed) % len(cols)], scale * (1 + 0.25 * sq), 0, anchor)
        else:
            balloon(o, p, cols[(i + seed) % len(cols)], back((t - t0) / 0.35) * scale, 0, anchor)

def top(x, y, z, sc=1.0): return (x, y + 2.72 * sc, z)

MILO_TIMES = [17.6, 23.2, 29.32, 30.6, 31.52]  # his lies of the day

def broccoli(o, M):
    cyl(o, M @ T(0, 0.15, 0) @ S(0.07, 0.18, 0.07), C('#7FC55A'), 0.3)
    for dx, dy, r in ((0, 0.42, 0.17), (-0.13, 0.36, 0.13), (0.13, 0.36, 0.13), (0, 0.33, 0.13)):
        sph(o, M @ T(dx, dy, 0.03) @ S(r), C('#2E9E3A'), 0.25)

def podium(o, M):
    box(o, M @ T(0, 0.65, 0), 0.75, 0.65, 0.4, C('#8B5A2B'), 0.06, 0.5)
    box(o, M @ T(0, 0.75, 0.41), 0.55, 0.3, 0.02, C('#7A1FD1'), 0.02, 0.6)
    box(o, M @ T(0, 1.34, 0.05), 0.85, 0.05, 0.48, C('#6B4A2E'), 0.03, 0.5)
    cyl(o, M @ T(0.3, 1.6, 0.2) @ RX(-0.4) @ S(0.03, 0.25, 0.03), C('#2E2E36'), 0.7)
    sph(o, M @ T(0.3, 1.86, 0.3) @ S(0.08), C('#2E2E36'), 0.8)

def tophat(o, M, inside=0.0, t=0.0, stuffed=0.0):
    """M: hat base (brim) frame, already scaled like the head."""
    cyl(o, M @ S(0.55, 0.035, 0.55), C('#18181C'), 0.7)
    cyl(o, M @ T(0, 0.37, 0) @ S(0.36, 0.36, 0.36), C('#18181C'), 0.7)
    cyl(o, M @ T(0, 0.12, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
    if inside > 0:
        cyl(o, M @ T(0, 0.735, 0) @ S(0.31, 0.006, 0.31), C('#0A0A10'), 0.2)
        rnd = random.Random(4)
        n = int(5 + 14 * stuffed)
        for i in range(n):
            a = rnd.random() * 6.28; r = rnd.random() * 0.22
            b = 1 + 0.15 * math.sin(t * 5 + i) * stuffed
            sc = (0.09 + 0.05 * rnd.random()) * inside * b
            sph(o, M @ T(math.cos(a) * r, 0.74 + 0.02 * i / n + 0.05 * stuffed * rnd.random(), math.sin(a) * r) @ S(sc * 1.3, sc * 0.45, sc), BCOLS[i % 7], 0.9, 0.1)

def mayor_at(o, root, pose, hat=True, inside=0.0, t=0.0, stuffed=0.0):
    if hat:
        Hd = character(o, 'mayor_bare', root, pose)
        tophat(o, Hd @ T(0, 0.38, 0), inside, t, stuffed)
        tie(o, root, pose)
    else:
        Hd = character(o, 'mayor_bare', root, pose)
        tie(o, root, pose)
    for s in (-1, 1):
        sph(o, Hd @ T(s * 0.42, 0.0, 0) @ S(0.11, 0.2, 0.2), C('#D7263D'), 0.3)
    return Hd

def tie(o, root, p):
    sc = 1.25
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(o, Tor @ T(0, 0.55, 0.255), 0.09, 0.32, 0.02, C('#F2F2F2'), 0.02, 0.2)
    box(o, Tor @ T(0, 0.62, 0.28), 0.06, 0.22, 0.02, C('#B3202A'), 0.02, 0.5)
    box(o, Tor @ T(0, 0.08, 0), 0.46, 0.06, 0.27, C('#222226'), 0.03, 0.6)

MAY_P = (0.0, 0.03, -2.2)
def hd_top(Hd): return tuple((Hd @ np.array([0, 0.38 * 1 + 0.74 * 1.0, 0, 1], 'f4'))[:3])

CROWD = [('kid1', -2.6, 2.2), ('kid2', -0.9, 2.6), ('adult1', 1.0, 2.4), ('kid3', 2.7, 2.2), ('friend', -3.4, 4.0), ('sis', -1.6, 4.3), ('teacher', 0.6, 4.4), ('adult2', 2.4, 4.1)]
def crowd(o, t, mode='watch', u=0.0):
    for i, (nm, x, z) in enumerate(CROWD):
        if mode == 'clap': p = clap_pose(u, i)
        elif mode == 'cheer':
            p = {'face': GRIN, 'aL': -2.7, 'aR': -2.7, 'sL': 0.3, 'sR': 0.3, 'bounce': abs(math.sin(u * 7 + i)) * 0.5}
        elif mode == 'shock': p = {'face': VSHOCK if i % 2 else SHOCK, 'aL': -2.2, 'aR': -2.2, 'sL': 0.5, 'sR': 0.5, 'lean': -0.1}
        else: p = {**idle(u, i), 'face': HAPPY}
        character(o, nm, T(x, 0.1, z) @ RY(math.pi + x * 0.05), p)

# ---------------------------------------------------------------- scenes
def s01(t):  # hook 0-5.38
    o = []; set_street(o)
    times = [0.48, 1.28, 3.0, 4.08, 4.68]
    face = GRIN if t < 3.0 else (SHOCK if t < 4.6 else VSHOCK)
    pz = idle(t); pz.update(face=face)
    hits = sum(pulse(t, a, 0.3) for a in times)
    pz['squash'] = 1 - 0.07 * hits
    if t > 4.6: pz.update(aL=-2.4, aR=-2.4, sL=0.5, sR=0.5)
    character(o, 'milo', T(0, 0.1, 3) @ RY(0.1), pz)
    head_balloons(o, top(0, 0.1, 3), times, t)
    c = cam((0.3, 2.4, 8.5), (0.1, 2.3, 3), (0.4, 2.7, 12.1), (0.1, 2.7, 3), ease((t - 0.3) / 4.8), fov=42, t=t, shake=0.05 * hits)
    return o, c, ENV_GOLD, {}

TOWNSFOLK = [('kid2', -4.3, 2, 1), ('adult1', 4.3, -4, 2), ('teacher', -4.4, -10, 3), ('adult2', 4.4, 8, 1), ('kid3', 4.2, -14, 2), ('friend', -4.2, 12, 0)]
def s02(t):  # rule 5.38-10.82
    o = []; set_street(o)
    u = t - 5.38
    for i, (nm, x, z, nb) in enumerate(TOWNSFOLK):
        zz = z + u * (0.9 if x < 0 else -0.9)
        sc = CHARS[nm].get('scale', 1.0)
        character(o, nm, T(x, 0.1, zz) @ RY(0 if x < 0 else math.pi), {**walk(u + i, 6.5)})
        head_balloons(o, top(x, 0.1, zz, sc), [-9] * nb, t, seed=i)
    # kid in the middle tells a lie -> pop on 'pops'
    pp = pulse(t, 7.96, 0.3)
    character(o, 'kid1', T(0, 0.1, 4), {**idle(u), 'face': SMUG if t < 7.9 else SHOCK, 'squash': 1 - 0.1 * pp, 'aL': -2.4 * ramp(t, 8.0, 8.2), 'sL': 0.4})
    head_balloons(o, top(0, 0.1, 4), [7.96], t, seed=3)
    c = cam((0, 9, 22), (0, 2.5, 0), (0.5, 4.4, 12.5), (0, 3.0, 4), eout(u / 3.6), fov=46, t=t, sway=0.5, shake=0.04 * pp)
    return o, c, ENV_DAY, {}

def s03(t):  # Noodle loves the rule 10.82-15.08
    o = []; set_street(o)
    u = t - 10.82
    jk = ramp(t, 10.95, 11.4)
    shout = t > 13.7
    hp = pulse(t, 13.75, 0.7)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': HAPPY if not shout else SHOCK, 'yaw': 0.35 * ramp(t, 11.2, 11.6)})
    gp = (1.4, 0.1, 3.5); sh = (0.62, 2.02, 3.05)
    pos = lerp(gp, sh, jk); pos = (pos[0], pos[1] + math.sin(jk * math.pi) * 1.0, pos[2])
    hamster(o, T(*pos) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3 * math.sin(u * 8), 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    c = cam((1.4, 2.0, 8.2), (0.4, 2.0, 3), (1.0, 1.9, 6.6), (0.5, 2.15, 3), ease(u / 4.2), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_DAY, {}

def s04(t):  # Mom, brushed teeth 15.08-19.4
    o = []; set_bedroom(o)
    u = t - 15.08
    pp = pulse(t, 17.6, 0.3)
    mp = {**idle(u, 1), 'face': HAPPY if t < 17.7 else SMUG}
    if t > 17.8: mp.update(aL=-1.4, aR=-1.4, sL=-0.55, sR=-0.55, tilt=0.12)
    character(o, 'mom', T(1.6, 0, 0.4) @ RY(-0.55), mp)
    pz = {**idle(u), 'face': GRIN if t < 17.6 else SHOCK, 'squash': 1 - 0.08 * pp}
    if t < 17.5: pz.update(aR=-1.8 + 0.3 * math.sin(u * 6), sR=0.2)  # waves toothbrush
    character(o, 'milo', T(-0.5, 0, 0.9) @ RY(0.45), pz)
    if t < 17.5:
        hand = T(-0.5, 0, 0.9) @ RY(0.45) @ T(0.63, 1.8, 0) @ RX(-1.8 + 0.3 * math.sin(u * 6)) @ T(0, -0.95, 0)
        box(o, hand @ T(0, -0.25, 0), 0.04, 0.3, 0.04, C('#3FA9FF'), 0.02, 0.8)
        box(o, hand @ T(0, -0.55, 0.05), 0.05, 0.06, 0.08, C('#FFFFFF'), 0.02, 0.5)
    head_balloons(o, top(-0.5, 0, 0.9), MILO_TIMES[:1], t)
    c = cam((0.4, 2.8, 9.0), (0.5, 2.6, 0.6), (0.5, 2.9, 8.0), (0.5, 2.8, 0.6), ease(u / 4.3), fov=44, t=t, shake=0.05 * pp)
    return o, c, ENV_ROOM, {}

def s05(t):  # school, dog ate homework 19.4-24.42
    o = []; set_classroom(o)
    u = t - 19.4
    turn = ramp(t, 21.8, 22.1)
    character(o, 'teacher', T(-1.2, 0, -4.2) @ RY(0.3), {**idle(u), 'face': TEACHER if t < 22.4 else SMUG, 'aL': -1.4 * turn, 'aR': -1.4 * turn, 'sL': -0.5 * turn, 'sR': -0.5 * turn})
    for i, (x, z, nm) in enumerate([(-3.2, 0.4, 'kid1'), (-0.2, 0.4, 'kid2'), (-3.2, 3.0, 'kid3'), (2.8, 3.0, 'friend')]):
        character(o, nm, T(x, -0.35, z), {'lL': -1.5, 'lR': -1.5, 'face': GRIN if t > 23.3 else HAPPY, 'aL': -0.6, 'aR': -0.6})
    pp = pulse(t, 23.2, 0.3)
    pz = {**idle(u), 'face': DETER if t < 21.8 else (NEUTRAL if t < 23.2 else SHOCK), 'squash': 1 - 0.08 * pp}
    if t < 21.8: pz.update(aR=-0.9 + 0.4 * math.sin(u * 5), sR=0.3, aL=-0.4)
    character(o, 'milo', T(1.4, 0, -2.6) @ RY(-0.5), pz)
    head_balloons(o, top(1.4, 0, -2.6), MILO_TIMES[:2], t)
    c = cam((4.0, 3.4, 6.5), (0.2, 2.6, -3.0), (3.4, 3.3, 5.2), (0.2, 2.8, -3.0), ease(u / 5.0), fov=46, t=t, shake=0.05 * pp)
    return o, c, ENV_ROOM, {}

def s06(t):  # crush + broccoli 24.42-29.26
    o = []; set_street(o)
    u = t - 24.42
    root = T(-1.0, 0.1, 3.2) @ RY(0.45)
    character(o, 'crush', root, {**idle(u), 'face': GIRL if t < 28.4 else GIRLLAUGH, 'aR': -1.2, 'sR': 0.1})
    broccoli(o, root @ T(0.75, 1.75, 0.95))
    fake = t > 27.9
    pz = {**idle(u, 1), 'face': BLUSH if t < 26.9 else (NEUTRAL if not fake else GRIN), 'tilt': 0.1 * fake}
    if fake: pz.update(aR=-2.5, sR=0.4, squash=1 + 0.04 * math.sin(u * 20))  # thumbs up, sweating
    character(o, 'milo', T(1.0, 0.1, 3.0) @ RY(-0.45), pz)
    head_balloons(o, top(1.0, 0.1, 3.0), MILO_TIMES[:2], t)
    c = cam((0.3, 3.0, 12.5), (0.1, 2.8, 3), (0.2, 3.0, 10.8), (0.1, 2.9, 3), ease(u / 4.8), fov=42, t=t)
    return o, c, ENV_GOLD, {}

def s07(t):  # three, four, five 29.26-32.3
    o = []; set_street(o)
    u = t - 29.26
    hits = sum(pulse(t, a, 0.3) for a in MILO_TIMES[2:])
    n = sum(1 for a in MILO_TIMES[2:] if t > a)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': [GRIN, SHOCK, VSHOCK, VSHOCK][n], 'squash': 1 - 0.09 * hits, 'aL': -0.5 * n, 'aR': -0.5 * n, 'sL': 0.2 * n, 'sR': 0.2 * n})
    head_balloons(o, top(0, 0.1, 3), MILO_TIMES, t)
    c = cam((0.2, 2.6, 11.0), (0, 2.6, 3), (0.2, 2.8, 12.3), (0, 2.8, 3), ease(u / 3.0), fov=42, t=t, shake=0.06 * hits)
    return o, c, ENV_GOLD, {}

def lift(t, t0=32.56):
    if t < t0: return 0.0
    d = t - t0
    return 0.5 * d * d if d < 1.0 else 0.5 + (d - 1.0) * 1.0

def s08(t):  # feet left the ground 32.3-33.96
    o = []; set_street(o)
    u = t - 32.3
    h = lift(t)
    character(o, 'crush', T(-1.8, 0.1, 3.4) @ RY(0.5), {'face': SHOCK, 'aR': -1.2, 'aL': -0.4, 'nod': -0.25 * ramp(t, 32.6, 33.2)})
    broccoli(o, T(-1.8, 0.1, 3.4) @ RY(0.5) @ T(0.75, 1.75, 0.95))
    pz = dangle(u) if h > 0.05 else idle(u)
    pz['face'] = VSHOCK
    character(o, 'milo', T(0.6, 0.1 + h, 3.0) @ RY(-0.3), pz)
    head_balloons(o, top(0.6, 0.1 + h, 3.0), MILO_TIMES, t)
    c = cam((0.0, 1.2, 12.0), (0.0, 3.4, 3), (0.0, 1.0, 11.5), (0.0, 3.8, 3), ease(u / 1.7), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s09(t):  # Noodle grabs shoelace 33.96-37.26
    o = []; set_street(o)
    u = t - 33.96
    h = lift(t)
    mx, mz = 0.6, 3.0
    pz = dangle(u); pz['face'] = SCARED
    character(o, 'milo', T(mx, 0.1 + h, mz) @ RY(-0.3), pz)
    head_balloons(o, top(mx, 0.1 + h, mz), MILO_TIMES, t)
    foot = (mx + 0.25, 0.1 + h - 0.05, mz + 0.05)
    jk = ramp(t, 34.3, 34.75)
    hang = (foot[0], foot[1] - 0.75, foot[2])
    pos = lerp((1.6, 0.1, 3.5), hang, jk)
    if t > 34.75: pos = (hang[0] + 0.1 * math.sin(u * 4), hang[1], hang[2])
    shout = t > 35.9
    hp = pulse(t, 35.92, 0.7)
    if jk > 0.98: string(o, foot, (pos[0], pos[1] + 0.75, pos[2]), C('#FFFFFF'))
    hamster(o, T(*pos) @ RY(-0.2) @ S(0.85), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0, 'bounce': 0.0, 'squash': 1 + 0.15 * hp})
    ty = 2.6 + 0.75 * max(0, h)
    c = cam((0.4, ty - 0.6, 10.5), (0.5, ty, 3), (0.4, ty - 0.3, 9.5), (0.5, ty, 3), ease(u / 3.3), fov=46, t=t, shake=0.07 * hp)
    return o, c, ENV_GOLD, {}

SKY_M = (1.6, 8.6, 5.2)
def s10(t):  # float over town square, mayor speech 37.26-41.6
    o = []; set_square(o)
    u = t - 37.26
    podium(o, T(0, 0, -1.3))
    mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG, 'aR': -1.0 + 0.3 * math.sin(u * 2), 'sR': 0.2})
    crowd(o, t, 'watch', u)
    mx = SKY_M[0] + 0.3 * math.sin(u * 0.7); my = SKY_M[1] + 0.2 * math.sin(u * 1.1)
    pz = dangle(u); pz['face'] = SHOCK if t > 39.8 else SCARED; pz['nod'] = 0.35
    character(o, 'milo', T(mx, my, SKY_M[2]) @ RY(math.pi + 0.3), pz)
    head_balloons(o, top(mx, my, SKY_M[2]), MILO_TIMES, t)
    hamster(o, T(mx - 0.25, my - 0.8, SKY_M[2] - 0.1) @ RY(math.pi) @ S(0.85), {'face': HAM, 'arms': 1.0})
    string(o, (mx - 0.25, my - 0.05, SKY_M[2] - 0.05), (mx - 0.25, my - 0.05 - 0.05, SKY_M[2] - 0.1))
    c = cam((4.5, 13.5, 14.0), (0.3, 3.0, -1.0), (3.6, 12.5, 12.0), (0.0, 2.5, -1.5), ease(u / 4.3), fov=48, t=t, sway=0.6)
    return o, c, ENV_DAY, {}

def s11(t):  # LOW ANGLE villain speech 41.6-45.16
    o = []; set_square(o, gloom=False)
    u = t - 41.6
    podium(o, T(0, 0, -1.3))
    hk = ramp(t, 42.3, 42.6)
    mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG, 'aR': -1.2 * hk, 'sR': -0.55 * hk, 'aL': -2.4 * ramp(t, 43.9, 44.3), 'sL': 0.4, 'nod': -0.12})
    c = cam((0.9, 0.55, 4.9), (0.0, 2.2, -2.2), (0.5, 0.45, 4.1), (0.0, 2.35, -2.2), ease(u / 3.6), fov=48, t=t, roll=0.05)
    env = env_mix(ENV_DAY, ENV_GLOOM, 0.65)
    return o, c, env, {'vig': 1.3}

def s12(t):  # no balloon, town clapped 45.16-48.0
    o = []; set_square(o)
    u = t - 45.16
    podium(o, T(0, 0, -1.3))
    mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG, 'aL': -2.6, 'aR': -2.6, 'sL': 0.45, 'sR': 0.45})
    crowd(o, t, 'clap' if t > 47.0 else 'watch', u)
    c = cam((0.0, 5.8, 12.5), (0.0, 1.5, -1.0), (0.0, 5.6, 11.0), (0.0, 1.6, -1.5), ease(u / 2.8), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s13(t):  # from up there: look into the hat 48.0-51.8
    o = []; set_square(o)
    u = t - 48.0
    podium(o, T(0, 0, -1.3))
    ins = ramp(t, 49.6, 50.2)
    Hd = mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG, 'aL': -2.6, 'aR': -2.6, 'sL': 0.45, 'sR': 0.45}, inside=ins, t=t)
    crowd(o, t, 'clap', u)
    ht = hd_top(Hd)
    z = ramp(t, 50.8, 51.5)
    c = cam((ht[0] + 0.4, ht[1] + 9.0, ht[2] + 4.0), ht, (ht[0] + 0.2, ht[1] + 4.5, ht[2] + 2.4), ht, 0.5 * ease(u / 3.8) + 0.5 * z, fov=44, t=t)
    return o, c, ENV_DAY, {}

def s14(t):  # stuffed with a thousand balloons 51.8-54.74
    o = []; set_square(o)
    u = t - 51.8
    podium(o, T(0, 0, -1.3))
    st = ramp(t, 52.2, 53.4)
    Hd = mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG, 'aL': -2.6, 'aR': -2.6, 'sL': 0.45, 'sR': 0.45}, inside=1.0, t=t, stuffed=st)
    ht = hd_top(Hd)
    c = cam((ht[0] + 0.15, ht[1] + 2.6, ht[2] + 1.6), ht, (ht[0] + 0.1, ht[1] + 1.9, ht[2] + 1.1), ht, ease(u / 2.9), fov=44, t=t, shake=0.02 * st)
    return o, c, ENV_DAY, {'vig': 1.2}

def s15(t):  # he'd been hiding every lie 54.74-57.48
    o = []; set_square(o)
    u = t - 54.74
    mx, my, mz = 0.0, 7.6, 5.0
    pz = dangle(u); pz.update(face=DETER, aR=-1.0 - 0.2 * math.sin(u * 10) * (t > 56.5), sR=0.1, nod=0.25)
    character(o, 'milo', T(mx, my, mz) @ RY(0.15), pz)
    head_balloons(o, top(mx, my, mz), MILO_TIMES, t)
    hamster(o, T(mx + 0.25, my - 0.8, mz + 0.1) @ S(0.85), {'face': HAM, 'arms': 1.0})
    string(o, (mx + 0.25, my - 0.02, mz + 0.05), (mx + 0.25, my - 0.07, mz + 0.1))
    c = cam((0.7, 8.8, 13.2), (0.0, 10.0, mz), (0.5, 9.2, 12.0), (0.0, 10.2, mz), ease(u / 2.7), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s16(t):  # Noodle jumps onto the hat 57.48-61.8
    o = []; set_square(o)
    u = t - 57.48
    podium(o, T(0, 0, -1.3))
    Hd = mayor_at(o, T(*MAY_P), {**idle(u), 'face': SMUG if t < 59.3 else VSHOCK, 'nod': -0.3 * ramp(t, 59.3, 59.6)}, inside=1.0, t=t, stuffed=1.0)
    ht = hd_top(Hd)
    mx, my, mz = 1.2, 7.4, -1.8
    pz = dangle(u); pz['face'] = SHOCK
    character(o, 'milo', T(mx, my, mz) @ RY(-0.8), pz)
    head_balloons(o, top(mx, my, mz), MILO_TIMES, t)
    hang = (mx + 0.2, my - 0.8, mz)
    fk = cl((t - 58.04) / 1.24)
    if fk <= 0:
        pos = hang
        string(o, (mx + 0.2, my - 0.05, mz), (hang[0], hang[1] + 0.75, hang[2]))
    else:
        pos = (hang[0] + (ht[0] - hang[0]) * fk, hang[1] + (ht[1] - hang[1]) * fk + 1.2 * math.sin(fk * math.pi), hang[2] + (ht[2] - hang[2]) * fk)
    hp = pulse(t, 60.47, 0.8)
    land = pulse(t, 59.28, 0.3)
    hamster(o, T(*pos) @ RY(0.5) @ RZ(fk * 6.28 * (fk < 1)) @ S(0.85), {'face': HAMSHOUT if t > 60.4 else HAM, 'arms': 1.0, 'bounce': 0.25 * hp, 'squash': 1 - 0.3 * land + 0.15 * hp})
    zk = ramp(t, 59.2, 60.4)
    c = cam((7.0, 5.6, 7.0), (0.4, 5.6, -2.0), (2.8, 5.0, 3.2), (0.0, 4.3, -2.2), 0.15 * ease(u / 1.7) + 0.85 * zk, fov=46, t=t, shake=0.1 * hp + 0.08 * land)
    return o, c, ENV_DAY, {}

def s17(t):  # hat popped off 61.8-63.0
    o = []; set_square(o)
    u = t - 61.8
    podium(o, T(0, 0, -1.3))
    off = t > 62.24
    pp = pulse(t, 62.24, 0.3)
    pose = {**idle(u), 'face': VSHOCK, 'aL': -2.4 * off, 'aR': -2.4 * off, 'sL': 0.5, 'sR': 0.5, 'squash': 1 - 0.1 * pp}
    Hd = mayor_at(o, T(*MAY_P), pose, hat=not off, inside=1.0, t=t, stuffed=1.0)
    ht = hd_top(Hd)
    if not off:
        hamster(o, T(*ht) @ RY(0.5) @ S(0.85), {'face': HAMSHOUT, 'arms': 1.0, 'bounce': 0.1 * abs(math.sin(u * 12))})
    else:
        d = t - 62.24
        hb = Hd @ T(0, 0.38, 0)
        hp = (hb[0, 3] + d * 1.5, hb[1, 3] + d * 6 - 4.9 * d * d, hb[2, 3] + d * 0.8)
        tophat(o, T(*hp) @ RZ(-d * 5) @ S(1.25), 1.0, t, 0.0)
        hamster(o, T(ht[0] - 0.8 - d * 2, ht[1] + d * 4 - 4.9 * d * d, ht[2] + 0.4) @ RZ(d * 8) @ S(0.85), {'face': HAMSHOUT, 'arms': 1.0})
        if d < 0.5: confetti(o, ht, d, n=40, seed=12, spread=4)
    c = cam((1.4, 3.5, 5.0), (0.0, 3.4, -2.2), (1.2, 3.6, 4.4), (0.0, 3.6, -2.2), ease(u / 1.2), fov=46, t=t, shake=0.12 * pp)
    return o, c, ENV_DAY, {'flash': 0.25 * pp}

BURST = None
def s18(t):  # a thousand balloons burst out 63.0-65.72
    o = []; set_square(o)
    u = t - 63.0
    podium(o, T(0, 0, -1.3))
    Hd = mayor_at(o, T(*MAY_P), {'face': VSHOCK, 'aL': -2.6, 'aR': -2.6, 'sL': 0.6, 'sR': 0.6, 'lean': -0.15}, hat=False)
    ht = hd_top(Hd)
    crowd(o, t, 'shock' if t > 63.9 else 'watch', u)
    rnd = random.Random(9)
    for i in range(70):
        a = rnd.random() * 6.28; el = 0.5 + rnd.random() * 1.0; sp = 3 + rnd.random() * 6
        t0 = 63.8 + rnd.random() * 1.0
        d = t - t0
        if d < 0: continue
        k = 1 - math.exp(-d * 2.5)
        p = (ht[0] + math.cos(a) * math.cos(el) * sp * k, ht[1] + math.sin(el) * sp * k + d * 1.2, ht[2] + math.sin(a) * math.cos(el) * sp * k * 0.7)
        balloon(o, p, BCOLS[i % 7], back(d / 0.3) * (0.7 + 0.4 * rnd.random()))
    bp = pulse(t, 63.84, 0.4)
    c = cam((0.0, 1.8, 13.0), (0.0, 4.6, -2.0), (0.0, 1.6, 15.0), (0.0, 5.4, -2.0), ease(u / 2.7), fov=48, t=t, shake=0.12 * bp)
    return o, c, ENV_DAY, {'flash': 0.3 * bp}

def s19(t):  # mayor floats up up and away 65.72-69.1
    o = []; set_square(o)
    u = t - 65.72
    podium(o, T(0, 0, -1.3))
    d = max(0.0, t - 65.9)
    h = 0.8 * d * d + 0.6 * d
    root = T(MAY_P[0] + d * 0.5, MAY_P[1] + h, MAY_P[2] - d * 0.6)
    pose = {'face': VSHOCK, 'aL': -2.9, 'aR': -2.9, 'sL': 0.15, 'sR': 0.15, 'lL': 0.5 * math.sin(u * 9), 'lR': -0.5 * math.sin(u * 9)}
    Hd = mayor_at(o, root, pose, hat=False)
    ht = hd_top(Hd)
    hand = (ht[0], ht[1] + 0.55, ht[2])
    rnd = random.Random(3)
    for i in range(28):
        a = rnd.random() * 6.28; r = 0.3 + rnd.random() * 1.2; yy = 0.7 + rnd.random() * 1.8
        p = (hand[0] + math.cos(a) * r, hand[1] + yy, hand[2] + math.sin(a) * r * 0.6)
        balloon(o, p, BCOLS[i % 7], 0.75, 0, hand)
    ty = 3.6 + h * 0.8
    c = cam((0.0, 1.0, 9.0), (0.0, ty, -2.0), (0.0, 0.8, 9.0), (0.0, ty, -2.0), 0.0, fov=52, t=t)
    return o, c, ENV_DAY, {}

def s20(t):  # cheers, I float back down 69.1-72.4
    o = []; set_square(o)
    u = t - 69.1
    crowd(o, t, 'cheer', u)
    land = 71.92
    h = 4.0 * (1 - ease((t - 69.3) / (land - 69.3)))
    bp = pulse(t, land, 0.3)
    pz = dangle(u) if h > 0.05 else {**idle(u), 'face': GRIN, 'aL': -2.6, 'aR': -2.6, 'sL': 0.4, 'sR': 0.4, 'squash': 1 - 0.12 * bp}
    pz['face'] = GRIN
    character(o, 'milo', T(0, 0.1 + h, 6.0) @ RY(0), pz)
    head_balloons(o, top(0, 0.1 + h, 6.0), MILO_TIMES, t)
    hamster(o, T(1.4, 0.1, 6.6), {'face': HAMSHOUT, 'arms': 1.0, 'bounce': abs(math.sin(u * 6)) * 0.35})
    if t > 69.7: confetti(o, (0, 9, 2), t - 69.7, n=90, seed=21, spread=6)
    c = cam((0.0, 4.6, 17.0), (0.0, 3.6, 4.0), (0.0, 3.6, 15.0), (0.0, 2.8, 4.0), ease(u / 3.3), fov=46, t=t, shake=0.05 * bp)
    return o, c, ENV_GOLD, {}

def s21(t):  # crush, truth, balloons pop 72.4-76.86
    o = []; set_square(o)
    u = t - 72.4
    character(o, 'crush', T(-0.95, 0.1, 3.2) @ RY(0.45), {**idle(u), 'face': GIRL if t < 75.2 else BLUSH, 'tilt': 0.1 * math.sin(u * 2)})
    character(o, 'milo', T(0.95, 0.1, 3.0) @ RY(-0.45), {**idle(u, 2), 'face': NEUTRAL if t < 75.0 else (SHOCK if t < 75.9 else GRIN)})
    head_balloons(o, top(0.95, 0.1, 3.0), MILO_TIMES, t, pop_at=75.04)
    hk = pulse(t, 75.9, 0.8)
    if hk > 0:
        sph(o, T(0.44, 4.0 + u * 0.1, 3.3) @ S(0.16 * hk), PNK, 0.6, 1.2, shadow=False)
        sph(o, T(0.72, 4.0 + u * 0.1, 3.3) @ S(0.16 * hk), PNK, 0.6, 1.2, shadow=False)
        cone(o, T(0.58, 3.95 + u * 0.1, 3.3) @ RX(math.pi) @ S(0.3 * hk, 0.32 * hk, 0.12 * hk), PNK, 0.6, 1.2, shadow=False)
    c = cam((0.0, 3.4, 12.0), (0.0, 3.0, 3), (0.0, 2.8, 10.0), (0.0, 2.5, 3), ease(u / 4.4), fov=42, t=t, shake=0.04 * pulse(t, 75.1, 0.5))
    return o, c, ENV_GOLD, {}

def bed_milo(o, k_sit, face, t):
    root = T(-2.6, 1.15, -0.35) @ RX(-math.pi / 2 * (1 - k_sit))
    character(o, 'milo', root, {'face': face, 'lL': -math.pi / 2 * k_sit, 'lR': -math.pi / 2 * k_sit, 'aL': -0.3 * k_sit, 'aR': -0.3 * k_sit})
    box(o, T(-2.6, 1.55 - 0.1 * k_sit, -0.55 - 0.6 * k_sit), 1.35, 0.18, 0.9 + 0.3 * (1 - k_sit), C('#FF7A2C'), 0.15, 0.3)

NOO_P = (0.8, 0.02, 0.4)
def noodle_night(o, t, face):
    hamster(o, T(*NOO_P) @ RY(0.3) @ S(0.9), {'face': face})
    a = (NOO_P[0], NOO_P[1] + 0.62, NOO_P[2])
    if t >= 78.56:
        k = eout((t - 78.56) / 0.5)
        p = (a[0] + 0.05 * math.sin(t * 1.7), a[1] + 0.25 + 0.75 * k, a[2])
        balloon(o, p, PUR, back((t - 78.56) / 0.35) * 0.4, 0, a)

def s22(t):  # that night 76.86-81.0
    o = []; set_bedroom(o)
    u = t - 76.86
    bed_milo(o, 0.0, BLUSH, t)
    noodle_night(o, t, HAM if t < 78.5 else HAMSHOUT if t < 79.0 else HAM)
    c = cam((2.8, 3.6, 5.6), (-0.4, 1.0, -0.8), (2.4, 2.4, 4.2), (0.7, 0.9, 0.3), ease(u / 4.1), fov=46, t=t, shake=0.03 * pulse(t, 78.56, 0.3))
    return o, c, ENV_NIGHT, {'vig': 1.4}

def s23(t):  # what is my hamster lying about 81.0-83.54
    o = []; set_bedroom(o)
    u = t - 81.0
    bed_milo(o, 0.0, BLUSH, t)
    noodle_night(o, t, SMUG if t > 82.0 else HAM)
    c = cam((1.5, 1.5, 3.4), (0.8, 0.95, 0.4), (1.25, 1.35, 2.7), (0.8, 1.0, 0.4), ease(u / 2.5), fov=42, t=t)
    return o, c, ENV_NIGHT, {'vig': 1.6}

def s24(t):  # end card 83.54-86.84
    o = []; set_street(o)
    u = t - 83.54
    character(o, 'milo', T(-0.8, 0.1, 3), {**idle(u), 'face': GRIN, 'aR': -2.6 + 0.4 * math.sin(u * 9), 'sR': 0.5})
    head_balloons(o, top(-0.8, 0.1, 3), [-9, -9, -9], t)
    hamster(o, T(0.9, 0.1, 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(u * 9), 'bounce': abs(math.sin(u * 5)) * 0.25})
    a = (0.9, 0.73, 3.4)
    balloon(o, (0.95 + 0.05 * math.sin(t * 1.7), 1.7, 3.4), PUR, 0.4, 0, a)
    c = cam((0, 2.6, 10.5), (0, 2.9, 3), (0, 2.6, 9.5), (0, 2.9, 3), ease(u / 3.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

SCENES = [
    (0.0, 5.38, s01), (5.38, 10.82, s02), (10.82, 15.08, s03), (15.08, 19.4, s04), (19.4, 24.42, s05),
    (24.42, 29.26, s06), (29.26, 32.3, s07), (32.3, 33.96, s08), (33.96, 37.26, s09), (37.26, 41.6, s10),
    (41.6, 45.16, s11), (45.16, 48.0, s12), (48.0, 51.8, s13), (51.8, 54.74, s14), (54.74, 57.48, s15),
    (57.48, 61.8, s16), (61.8, 63.0, s17), (63.0, 65.72, s18), (65.72, 69.1, s19), (69.1, 72.4, s20),
    (72.4, 76.86, s21), (76.86, 81.0, s22), (81.0, 83.54, s23), (83.54, 86.84, s24),
]
TOTAL = 86.84
CATCHPHRASE = ['Busted,', 'buddy!']  # exact WORDS tokens of the sidekick catchphrase (big yellow captions)
EPISODE = 2
