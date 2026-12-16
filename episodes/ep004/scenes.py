import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 4: "In this town, when you yawn, everyone who sees it falls asleep."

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

PNK = C('#FF6FB5'); RED = C('#E8283C'); YEL = C('#FFC21A')
WHT = C('#FFFFFF'); ZC = C('#CFE4FF')

# ---------------------------------------------------------------- helpers
def zee(o, M, s=0.3, col=None):
    col = col or ZC
    M = M @ S(s)
    box(o, M @ T(0, 0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ T(0, -0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ RZ(0.9), 0.62, 0.09, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)

def zzz(o, p, t, s=1.0, seed=0):
    """three Zs drifting up from point p"""
    if t < 0: return
    for i in range(3):
        u = (t * 0.7 + i / 3.0 + seed * 0.13) % 1.0
        x = p[0] + 0.35 * s * math.sin(u * 6 + i) + 0.25 * s * u * 3
        y = p[1] + 1.4 * s * u
        sc = 0.18 * s * (0.6 + u) * min(1, t * 3) * (1 - max(0, u - 0.85) / 0.15)
        zee(o, T(x, y, p[2]) @ RZ(0.2 * math.sin(u * 5)), max(sc, 0.001))

YAWN = {'face': GRIN, 'aL': -2.9, 'aR': -2.9, 'sL': 0.35, 'sR': 0.35, 'nod': -0.3}
def yawn_pose(t, a, d=1.4, base=None):
    """pose blend into a yawn starting at time a"""
    base = dict(base or {})
    k = ramp(t, a, a + 0.35) * (1 - ramp(t, a + d, a + d + 0.35))
    if k <= 0: return base
    out = dict(base)
    for kk in ('aL', 'aR', 'sL', 'sR', 'nod'):
        out[kk] = base.get(kk, 0.0) + (YAWN[kk] - base.get(kk, 0.0)) * k
    if k > 0.3: out['face'] = GRIN
    return out

def sleeper(o, name, x, z, t, at, ry=0.0, dirn=1, seed=0, sc=1.0):
    """character who tips over sideways (facing camera) and sleeps"""
    k = back((t - at) / 0.45) if t > at else 0.0
    k = min(k, 1.05)
    sway = 0.08 * math.sin(t * 9 + seed) * (t > at - 0.6) * (t < at)
    root = T(x, 0.1 + 0.38 * cl(k) * sc, z) @ RY(ry) @ RZ(dirn * (k * math.pi / 2 + sway)) @ S(sc)
    face = BLUSH if t > at - 0.3 else (HAPPY if t < at - 0.9 else NEUTRAL)
    character(o, name, root, {'face': face, 'nod': 0.2 * cl(k), 'sL': 0.05, 'sR': 0.05})
    if t > at + 0.3:
        zzz(o, (x - dirn * 1.3 * sc, 0.9 * sc, z + 0.3), t - at - 0.3, 0.8 * sc, seed)

def milo(o, x, y, z, pose, ry=0.0, s=1.0):
    return character(o, 'milo', T(x, y, z) @ RY(ry) @ S(s), pose)

def paper_A(o, M):
    box(o, M, 0.32, 0.42, 0.01, WHT, 0.02, 0.2)
    box(o, M @ T(-0.09, 0.0, 0.015) @ RZ(-0.35), 0.035, 0.24, 0.01, RED, 0.01, 0.3, emis=0.2, shadow=False)
    box(o, M @ T(0.09, 0.0, 0.015) @ RZ(0.35), 0.035, 0.24, 0.01, RED, 0.01, 0.3, emis=0.2, shadow=False)
    box(o, M @ T(0, -0.04, 0.015), 0.09, 0.03, 0.01, RED, 0.01, 0.3, emis=0.2, shadow=False)

def icecream(o, M, col=None):
    col = col or C('#FF9EC4')
    cone(o, M @ T(0, -0.16, 0) @ RX(math.pi) @ S(0.12, 0.2, 0.12), C('#E0A050'), 0.3)
    sph(o, M @ T(0, 0.06, 0) @ S(0.14), col, 0.5)

def truck(o, M, driver_t=None, t=0.0):
    box(o, M @ T(0, 1.4, 0), 2.2, 1.1, 1.1, C('#FFF3F8'), 0.15, 0.6)
    box(o, M @ T(0, 0.5, 0), 2.25, 0.18, 1.12, C('#FF6FB5'), 0.06, 0.6)
    box(o, M @ T(2.7, 1.0, 0), 0.6, 0.75, 1.0, C('#FF6FB5'), 0.15, 0.7)
    box(o, M @ T(2.8, 1.35, 0), 0.5, 0.3, 1.02, C('#BFE6FF'), 0.08, 1.0, emis=0.1)
    # serving window
    box(o, M @ T(-0.2, 1.55, 1.11), 1.2, 0.5, 0.02, C('#3A2A40'), 0.02, 0.4)
    box(o, M @ T(-0.2, 1.02, 1.25), 1.25, 0.05, 0.18, C('#FFC21A'), 0.03, 0.5)
    for sx in (-1.4, 1.4, 2.6):
        for sz in (-1.0, 1.0):
            cyl(o, M @ T(sx, 0.38, sz) @ RX(math.pi / 2) @ S(0.38, 0.12, 0.38), C('#1E1E22'), 0.3)
    # giant cone on roof
    cone(o, M @ T(0, 3.1, 0) @ RX(math.pi) @ S(0.55, 0.6, 0.55), C('#E0A050'), 0.3)
    sph(o, M @ T(0, 3.85, 0) @ S(0.62), C('#FF9EC4'), 0.5)
    sph(o, M @ T(0, 4.45, 0) @ S(0.5), C('#8B5A3C'), 0.5)
    sph(o, M @ T(0, 4.95, 0) @ S(0.16), RED, 0.9)

CLK = (0.0, 0.0, -2.0)
def alarm_clock(o, M, ring=0.0, t=0.0, droop=0.0, face_sleep=False):
    sh = 0.08 * ring * math.sin(t * 70)
    B = M @ T(sh, 0, 0) @ RZ(droop * 0.35)
    body = B @ T(0, 3.0, 0)
    cyl(o, body @ RX(math.pi / 2) @ S(2.4, 0.9, 2.4), C('#E8283C'), 0.85)
    cyl(o, body @ T(0, 0, 0.88) @ RX(math.pi / 2) @ S(2.1, 0.05, 2.1), C('#FFF8EC'), 0.4, emis=0.15)
    for i in range(12):
        a = i * math.pi / 6
        box(o, body @ T(math.sin(a) * 1.8, math.cos(a) * 1.8, 0.95), 0.06, 0.14, 0.02, C('#2A2A30'), 0.02, 0.3, shadow=False)
    ha = -t * 2.0
    box(o, body @ T(0, 0, 0.97) @ RZ(ha) @ T(0, 0.6, 0), 0.07, 0.6, 0.02, C('#2A2A30'), 0.03, 0.4, shadow=False)
    box(o, body @ T(0, 0, 0.99) @ RZ(ha * 0.1 + 1.2) @ T(0, 0.45, 0), 0.09, 0.45, 0.02, C('#2A2A30'), 0.03, 0.4, shadow=False)
    sph(o, body @ T(0, 0, 1.0) @ S(0.12), C('#2A2A30'), 0.5)
    # sleepy eyelids drawn as dark arcs on the face
    if face_sleep:
        for s in (-1, 1):
            box(o, body @ T(s * 0.8, 0.5, 1.0) @ RZ(s * 0.1), 0.4, 0.06, 0.02, C('#2A2A30'), 0.03, 0.3, shadow=False)
    # bells + hammer
    for s in (-1, 1):
        bm = body @ T(s * 1.45, 2.15, 0) @ RZ(-s * 0.5)
        sph(o, bm @ S(0.75, 0.6, 0.75), C('#D9D9E0'), 0.95)
        cyl(o, bm @ T(0, 0.65, 0) @ S(0.08, 0.15, 0.08), C('#D9D9E0'), 0.9)
    hk = 0.3 * math.sin(t * 60) * ring
    box(o, body @ T(0, 2.55, 0) @ RZ(hk) @ T(0, 0.15, 0), 0.06, 0.3, 0.06, C('#D9D9E0'), 0.03, 0.9)
    # legs
    for s in (-1, 1):
        box(o, B @ T(s * 1.5, 0.35, 0) @ RZ(s * 0.4), 0.15, 0.5, 0.15, C('#2A2A30'), 0.05, 0.6)
        sph(o, B @ T(s * 1.75, 0.12, 0) @ S(0.3, 0.14, 0.3), C('#2A2A30'), 0.6)
    return B @ T(0, 5.4, 0)   # top for the mayor

def mayor(o, root, pose=None, sc=1.0):
    if sc != 1.0:
        CHARS['_m'] = dict(CHARS['mayor'], scale=1.25 * sc); return character(o, '_m', root, pose or {})
    return character(o, 'mayor', root, pose or {})

CROWD = [('kid1', -3.2, 3.0), ('kid2', -1.6, 3.6), ('adult1', 1.8, 3.4), ('kid3', 3.3, 2.9), ('friend', -4.4, 4.8),
         ('sis', -2.6, 5.4), ('teacher', 2.8, 5.2), ('adult2', 4.6, 4.6)]
def crowd(o, mode, u, facecam=True):
    for i, (nm, x, z) in enumerate(CROWD):
        ry = 0.0 if facecam else math.pi
        if mode == 'ears':
            p = {'face': SHOCK if i % 2 else SAD, 'aL': -2.6, 'aR': -2.6, 'sL': 1.0, 'sR': 1.0, 'bounce': abs(math.sin(u * 20 + i)) * 0.05}
        elif mode == 'zombie':
            p = {'face': SAD, 'aL': -1.5, 'aR': -1.5, 'nod': 0.3, 'lean': 0.15, **{k: v * 0.6 for k, v in walk(u + i, 3.0, 0.3).items() if k in ('lL', 'lR')}}
        elif mode == 'cheer':
            p = {'face': GRIN, 'aL': -2.7, 'aR': -2.7, 'sL': 0.3, 'sR': 0.3, 'bounce': abs(math.sin(u * 7 + i)) * 0.5}
        elif mode == 'scared':
            p = {'face': SCARED, 'aL': -2.0, 'aR': -2.0, 'sL': 0.5, 'sR': 0.5, 'lean': -0.1}
        else: p = {**idle(u, i), 'face': HAPPY}
        character(o, nm, T(x, 0.1, z) @ RY(ry + x * 0.06), p)

# ---------------------------------------------------------------- scenes
def s01(t):  # hook: one yawn, school asleep 0-3.8
    o = []; set_classroom(o)
    u = t
    kids = [(-3.2, 0.4, 'kid1'), (-0.2, 0.4, 'kid2'), (-3.2, 3.0, 'kid3'), (2.8, 0.4, 'friend'), (-0.2, 3.0, 'sis')]
    for i, (x, z, nm) in enumerate(kids):
        at = 2.84 + i * 0.09
        k = back((t - at) / 0.35) if t > at else 0.0
        character(o, nm, T(x, -0.35, z), {'lL': -1.5, 'lR': -1.5, 'face': BLUSH if t > at else HAPPY, 'lean': 0.75 * k, 'nod': 0.4 * k, 'aL': -1.3 * k, 'aR': -1.3 * k})
        if t > at + 0.3: zzz(o, (x + 0.3, 1.9, z - 0.4), t - at - 0.3, 0.7, i)
    # teacher at the board faces class, falls asleep standing
    at = 3.1
    tk = ramp(t, at, at + 0.4)
    character(o, 'teacher', T(-1.2, 0, -4.2) @ RZ(0.12 * tk), {**idle(u), 'face': TEACHER if t < at else BLUSH, 'nod': 0.35 * tk, 'aL': 0.1, 'aR': 0.1})
    milo(o, 1.4, 0.0, -2.4, yawn_pose(t, 0.4, 1.5, idle(u)), -0.2)
    c = cam((1.6, 2.3, 4.4), (1.3, 2.0, -2.4), (0.0, 4.6, 11.5), (-0.6, 1.4, -0.5), ease((t - 1.9) / 1.4), fov=44, t=t)
    return o, c, ENV_ROOM, {}

TOWN = [('kid2', -2.2, 1.0, 1), ('adult1', 2.4, 0.2, -1), ('teacher', -3.4, -2.0, 1), ('adult2', 3.2, -2.8, -1), ('kid3', -1.0, -4.0, 1), ('friend', 1.4, -5.5, -1)]
def s02(t):  # rule 3.8-8.07
    o = []; set_street(o, cars=False)
    u = t - 3.8
    milo(o, 0.0, 0.1, 4.2, yawn_pose(t, 5.3, 1.2, idle(u)), 0.0)
    for i, (nm, x, z, d) in enumerate(TOWN):
        at = 7.13 + i * 0.07
        if t < 5.6:
            character(o, nm, T(x, 0.1, z + u * 0.4 * d) @ RY(0 if d > 0 else math.pi), {**walk(u + i, 6.5)})
        else:
            zz = z + 1.8 * 0.4 * d
            sleeper(o, nm, x, zz, t, at, 0.0, -d, i)
    c = cam((0.4, 3.0, 13.5), (0.0, 1.8, 1.0), (0.3, 3.6, 12.0), (0.0, 1.5, 0.0), ease(u / 4.2), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s03(t):  # Noodle: Nap attack! 8.07-11.0
    o = []; set_street(o)
    u = t - 8.07
    shout = t > 9.85
    hp = pulse(t, 9.92, 0.7)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': GRIN if shout else HAPPY, 'yaw': 0.35 * ramp(t, 8.3, 8.7)})
    sh = (0.62, 2.02, 3.05)
    hamster(o, T(*sh) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3 * math.sin(u * 8), 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    if shout:
        for i in range(4): sleeper(o, ['kid1', 'kid2', 'kid3', 'adult1'][i], -2.6 + i * 1.8, -3.0, t, 9.95 + i * 0.08, 0.0, 1 if i % 2 else -1, i)
    c = cam((1.4, 2.0, 8.2), (0.4, 2.0, 3), (1.0, 1.9, 6.6), (0.5, 2.15, 3), ease(u / 2.9), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_DAY, {}

def s04(t):  # math class teacher snores 11.0-16.55
    o = []; set_classroom(o)
    u = t - 11.0
    at = 14.1
    tk = ramp(t, at, at + 0.5)
    snore = abs(math.sin((t - at) * 3.0)) * tk
    character(o, 'teacher', T(-1.2, 0, -4.2) @ RY(0.3) @ RZ(0.1 * tk), {**idle(u), 'face': TEACHER if t < at else BLUSH, 'nod': 0.35 * tk, 'squash': 1 + 0.03 * snore})
    if t > at + 0.4: zzz(o, (-0.6, 3.6, -3.8), t - at - 0.4, 1.1, 2)
    for i, (x, z, nm) in enumerate([(-3.2, 0.4, 'kid1'), (-0.2, 0.4, 'kid2'), (-3.2, 3.0, 'kid3')]):
        lau = t > 15.2
        character(o, nm, T(x, -0.35 + 0.06 * abs(math.sin(u * 9 + i)) * lau, z), {'lL': -1.5, 'lR': -1.5, 'face': GRIN if lau else HAPPY, 'aL': -0.6 - 0.8 * lau, 'aR': -0.6})
    milo(o, 1.4, 0, -2.6, yawn_pose(t, 12.3, 1.2, idle(u)), -0.5)
    c = cam((4.0, 3.4, 6.5), (0.2, 2.4, -3.0), (2.6, 3.0, 4.2), (-0.6, 2.6, -3.6), ease((t - 13.2) / 3.0), fov=46, t=t)
    return o, c, ENV_ROOM, {}

def s05(t):  # everybody got an A 16.55-18.2
    o = []; set_classroom(o)
    u = t - 16.55
    up = back((t - 17.75) / 0.35) if t > 17.75 else 0.0
    for i, (x, nm) in enumerate([(-2.4, 'kid1'), (-0.8, 'kid2'), (0.8, 'milo'), (2.4, 'kid3')]):
        b = abs(math.sin(u * 8 + i)) * 0.25 * (t > 17.75)
        character(o, nm, T(x, 0 + b, 1.5), {'face': GRIN, 'aL': -2.8 * up, 'aR': -0.4, 'sL': 0.15})
        paper_A(o, T(x - 0.65, 1.35 + 1.25 * up + b, 1.5 + 0.5 * up) @ S(1.0))
    zzz(o, (-1.0, 3.8, -3.8), t, 1.1, 2)
    character(o, 'teacher', T(-1.2, 0, -4.2) @ RY(0.3) @ RZ(0.1), {'face': BLUSH, 'nod': 0.35})
    c = cam((0.0, 2.6, 9.5), (0.0, 2.0, 1.5), (0.0, 2.4, 8.6), (0.0, 2.1, 1.5), ease(u / 1.65), fov=44, t=t, shake=0.03 * pulse(t, 17.8, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.1 * pulse(t, 17.8, 0.25)}

def s06(t):  # park, yawn at the ice cream truck 18.2-21.25
    o = []; set_park(o)
    u = t - 18.2
    TM = T(-1.0, 0, -3.0)
    truck(o, TM)
    at = 20.5
    dk = ramp(t, at, at + 0.5)
    character(o, 'adult1', TM @ T(-0.2, 0.2, 0.6) @ RZ(0.2 * dk), {**idle(u), 'face': HAPPY if t < at else BLUSH, 'nod': 0.5 * dk, 'lean': 0.3 * dk})
    if t > at + 0.3: zzz(o, (-0.6, 3.0, -1.9), t - at - 0.3, 0.9, 1)
    milo(o, 2.6, 0.1, 1.2, yawn_pose(t, 19.17, 1.3, idle(u)), -2.3)
    hamster(o, T(3.3, 0.1, 1.9) @ RY(-2.0) @ S(0.9), {'face': HAM})
    c = cam((3.6, 2.4, 10.5), (1.0, 2.0, -0.5), (3.2, 2.2, 9.2), (1.0, 2.1, -0.8), ease(u / 3.0), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s07(t):  # free ice cream for everyone 21.25-23.5
    o = []; set_park(o)
    u = t - 21.25
    truck(o, T(-1.0, 0, -3.0))
    character(o, 'adult1', T(-1.2, 0.2, -2.4) @ RZ(0.2), {'face': BLUSH, 'nod': 0.5, 'lean': 0.3})
    zzz(o, (-0.6, 3.0, -1.9), u + 1, 0.9, 1)
    cols = [C('#FF9EC4'), C('#8B5A3C'), C('#9AF0C8'), C('#FFE66B'), C('#B9A4FF')]
    for i, (nm, x, z) in enumerate([('kid1', -2.6, 1.0), ('kid2', -1.0, 1.6), ('milo', 0.6, 1.8), ('kid3', 2.2, 1.2), ('friend', 3.4, 0.4)]):
        b = abs(math.sin(u * 7 + i)) * 0.3 * (t > 21.4)
        character(o, nm, T(x, 0.1 + b, z) @ RY(-x * 0.08), {'face': GRIN, 'aR': -2.6, 'sR': 0.2, 'aL': -0.3})
        icecream(o, T(x + 0.68, 2.55 + b, z + 0.2), cols[i])
    hamster(o, T(1.4, 0.1, 2.6) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0, 'bounce': abs(math.sin(u * 8)) * 0.3})
    if t > 21.4: confetti(o, (0, 6, 0), t - 21.4, n=60, seed=4, spread=5)
    c = cam((0.0, 2.8, 11.0), (0.2, 2.2, 0.5), (0.0, 2.6, 10.0), (0.2, 2.2, 0.5), ease(u / 2.25), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s08(t):  # Noodle yelled Nap attack! 23.5-25.8
    o = []; set_park(o)
    u = t - 23.5
    hp = pulse(t, 24.72, 0.7)
    shout = t > 24.65
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': GRIN, 'aR': -2.4, 'sR': 0.2, 'yaw': 0.3})
    icecream(o, T(0.68, 2.45, 3.2), C('#FF9EC4'))
    hamster(o, T(-0.62, 2.02, 3.05) @ RY(0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3, 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    sph(o, T(-0.62, 2.95, 3.25) @ S(0.12), C('#9AF0C8'), 0.5)  # ice cream on his nose
    c = cam((-0.6, 2.0, 7.8), (-0.3, 2.0, 3), (-0.6, 2.0, 6.6), (-0.4, 2.2, 3), ease(u / 2.3), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_GOLD, {}

TICKS = [25.88, 26.45, 26.86, 27.32]
def s09(t):  # ground started ticking 25.8-28.0
    o = []; set_square(o)
    sh = sum(pulse(t, a, 0.25) for a in TICKS)
    face = SHOCK if t > 26.4 else HAPPY
    jump = 0.15 * sh
    milo(o, -0.35, 0.1 + jump, 3.0, {'face': face, 'aL': -2.0 * (t > 26.8), 'aR': -2.0 * (t > 26.8), 'sL': 0.5, 'sR': 0.5}, math.pi * 0.1)
    hamster(o, T(0.55, 0.1 + jump * 1.2, 3.2) @ S(0.9), {'face': HAMSHOUT if t > 26.4 else HAM, 'arms': 1.0 * (t > 26.4)})
    c = cam((0.0, 1.8, 8.4), (0.0, 1.4, 3.0), (0.0, 1.6, 7.6), (0.0, 1.5, 3.0), ease((t - 25.8) / 2.2), fov=44, t=t, shake=0.08 * sh)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.2), {}

def clock_z(t):
    return -2.0 - 22.0 * (1 - ease((t - 28.0) / 2.6)) if t < 30.6 else -2.0

def s10(t):  # giant alarm clock rolls in 28.0-30.6
    o = []; set_square(o)
    z = clock_z(t)
    bob = abs(math.sin(t * 6)) * 0.25
    alarm_clock(o, T(0, bob, z), 0.0, t)
    crowd(o, 'scared' if t > 28.9 else 'watch', t - 28, facecam=False)
    c = cam((0.0, 2.4, 22.0), (0.0, 3.6, -2.0), (0.0, 2.2, 19.0), (0.0, 3.8, -2.0), ease((t - 28) / 2.6), fov=46, t=t, shake=0.04 * abs(math.sin(t * 6)))
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.4), {}

def s11(t):  # LOW ANGLE: Mayor Hush on top 30.6-36.4
    o = []; set_square(o)
    u = t - 30.6
    top = alarm_clock(o, T(*CLK), 0.0, t)
    character(o, 'mayor', top, {**idle(u), 'face': SMUG, 'aL': -1.0, 'aR': -1.0, 'sL': -0.55, 'sR': -0.55})
    milo(o, -0.4, 0.1, 6.0, {'face': SCARED, 'nod': -0.5}, math.pi)
    hamster(o, T(0.4, 0.1, 6.1) @ RY(math.pi) @ S(0.9), {'face': HAM})
    # "never slept" — eyes wide
    c = cam((1.2, 0.5, 14.5), (0.0, 5.6, -2.0), (0.7, 0.45, 11.5), (0.0, 7.2, -2.0), ease(u / 5.8), fov=50, t=t, roll=0.04)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.6), {'vig': 1.3}

def s12(t):  # villain quote 36.4-42.35
    o = []; set_square(o)
    u = t - 36.4
    top = alarm_clock(o, T(*CLK), 0.0, t)
    pt = ramp(t, 39.5, 39.8)
    pose = {'face': ANGRY if t > 38.8 else SMUG, 'aR': -1.6 * pt, 'sR': -0.2, 'aL': -1.0, 'sL': -0.55, 'nod': 0.3, 'lean': 0.15 * pt}
    character(o, 'mayor', top, pose)
    c = cam((0.5, 4.0, 4.6), (0.0, 7.8, -2.0), (0.3, 4.2, 3.6), (0.0, 8.0, -1.8), ease(u / 5.9), fov=48, t=t, roll=0.06, shake=0.02 * pulse(t, 41.82, 0.4))
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.75), {'vig': 1.4}

def s13(t):  # set alarm to ring forever 42.35-44.9
    o = []; set_square(o)
    ring = ramp(t, 43.8, 43.9)
    top = alarm_clock(o, T(*CLK), ring, t)
    character(o, 'mayor', top, {'face': GRIN if ring else SMUG, 'aL': -2.6 * ring, 'aR': -2.6 * ring, 'sL': 0.3, 'sR': 0.3, 'bounce': abs(math.sin(t * 8)) * 0.2 * ring})
    crowd(o, 'ears' if ring else 'scared', t, facecam=False)
    c = cam((0.0, 3.2, 20.0), (0.0, 4.5, -2.0), (0.0, 3.0, 18.0), (0.0, 4.6, -2.0), ease((t - 42.35) / 2.5), fov=46, t=t, shake=0.05 * ring)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.5), {}

def s14(t):  # three days later: zombies 44.9-48.6
    o = []; set_street(o, quiet=True, cars=False)
    u = t - 44.9
    for i, (nm, x, z, d) in enumerate(TOWN):
        zz = z + u * 0.25
        character(o, nm, T(x * 0.9, 0.1, zz), {'face': SAD, 'aL': -1.5, 'aR': -1.5, 'nod': 0.35, 'lean': 0.15, 'tilt': 0.15 * math.sin(u * 2 + i),
                                              'lL': math.sin(u * 3 + i) * 0.3, 'lR': -math.sin(u * 3 + i) * 0.3})
    # dark eye bags sign: gloomy env
    c = cam((0.0, 2.2, 11.5), (0.0, 1.8, 0.0), (0.0, 2.0, 10.0), (0.0, 1.8, 0.5), ease(u / 3.7), fov=46, t=t, sway=1.5)
    return o, c, env_mix(ENV_GLOOM, ENV_NIGHT, 0.2), {'vig': 1.3, 'sat': 0.6}

def s15(t):  # I tried to yawn... too scared 48.6-52.05
    o = []; set_street(o, quiet=True, cars=False)
    u = t - 48.6
    tr = ramp(t, 49.4, 49.7) * (1 - ramp(t, 50.4, 50.7))
    face = SAD if t < 49.4 else (SHOCK if t < 50.6 else SCARED)
    milo(o, 0.0, 0.1, 3.0, {**idle(u), 'face': face, 'aL': -1.4 * tr, 'aR': -1.4 * tr, 'sL': 0.3, 'nod': -0.15 * tr, 'squash': 1 + 0.01 * math.sin(u * 40) * (t > 50.6)})
    c = cam((0.0, 2.2, 7.4), (0.0, 2.05, 3.0), (0.0, 2.15, 6.4), (0.0, 2.1, 3.0), ease(u / 3.4), fov=42, t=t, sway=0.5)
    return o, c, env_mix(ENV_GLOOM, ENV_NIGHT, 0.2), {'vig': 1.3, 'sat': 0.7}

def s16(t):  # Noodle tiny cute yawn 52.05-56.4
    o = []; set_street(o, quiet=True, cars=False)
    u = t - 52.05
    yk = ramp(t, 54.7, 54.95) * (1 - ramp(t, 55.9, 56.2))
    hamster(o, T(0.0, 0.1, 3.0) @ RZ(0.08 * math.sin(u * 2)) @ S(0.9), {'face': HAMSHOUT if yk > 0.3 else HAM, 'arms': 1.0 * yk, 'squash': 1 + 0.12 * yk})
    k = 0.6 * ease(u / 2.6) + 0.4 * yk
    c = cam((0.0, 0.8, 4.6), (0.0, 0.5, 3.0), (0.0, 0.66, 4.4), (0.0, 0.45, 3.0), k, fov=42, t=t, sway=0.2)
    sat = 0.7 + 0.4 * ramp(t, 54.6, 55.2)
    return o, c, env_mix(env_mix(ENV_GLOOM, ENV_NIGHT, 0.2), ENV_GOLD, 0.5 * ramp(t, 54.6, 55.2)), {'sat': sat}

def s17(t):  # couldn't help it 56.4-58.0
    o = []; set_street(o, quiet=True, cars=False)
    u = t - 56.4
    flick = int(t * 8) % 2
    face = NEUTRAL if t < 57.0 else (SHOCK if flick else NEUTRAL)
    milo(o, 0.0, 0.1, 3.0, {**idle(u), 'face': face, 'squash': 1 + 0.02 * math.sin(u * 30) * (t > 57.0)})
    c = cam((0.0, 2.15, 6.6), (0.0, 2.1, 3.0), (0.0, 2.1, 5.4), (0.0, 2.15, 3.0), ease(u / 1.6), fov=42, t=t, shake=0.01 * (t > 57.2))
    return o, c, env_mix(ENV_GLOOM, ENV_GOLD, 0.3), {'vig': 1.2}

def s18(t):  # biggest yawn of my life 58.0-60.95
    o = []; set_square(o)
    u = t - 58.0
    at = 59.45
    k = ramp(t, at - 0.3, at + 0.1)
    p = yawn_pose(t, at - 0.3, 4.0, idle(u))
    p['squash'] = 1 + 0.15 * k
    milo(o, 0.0, 0.1, 3.0, p)
    hamster(o, T(1.0, 0.1, 3.3) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0})
    # yawn shockwave rings
    for j in range(3):
        d = t - at - j * 0.22
        if 0 < d < 0.9:
            r = 0.8 + d * 9
            tor(o, T(0, 1.2 + j * 0.6, 3.0) @ S(r, r * 0.25, r), C('#CFE4FF'), 0.3, emis=1.0 * (1 - d / 1.4))
    e0, g0 = (0.0, 2.2, 7.0), (0.0, 2.1, 3.0)
    e1, g1 = (0.0, 4.0, 14.0), (0.0, 2.6, 3.0)
    c = cam(e0, g0, e1, g1, ease((t - at) / 0.8), fov=44, t=t, shake=0.12 * pulse(t, at, 0.8))
    return o, c, env_mix(ENV_GLOOM, ENV_GOLD, 0.6), {'flash': 0.3 * pulse(t, at, 0.3)}

def s19(t):  # whole town asleep + even the alarm clock 60.95-64.6
    o = []; set_square(o)
    u = t - 60.95
    dr = ramp(t, 63.6, 64.2)
    alarm_clock(o, T(*CLK), 1.0 - ramp(t, 63.6, 63.8), t, droop=dr, face_sleep=t > 63.6)
    if t > 63.9: zzz(o, (2.2, 6.5, -1.0), t - 63.9, 2.4, 7)
    character(o, 'mayor', T(0, 0.1, 0.5), {'face': SHOCK, 'aL': -2.3, 'aR': -2.3, 'sL': 0.5, 'sR': 0.5})
    for i, (nm, x, z) in enumerate(CROWD):
        sleeper(o, nm, x, z, t, 62.0 + (i % 4) * 0.08, 0.0, 1 if i % 2 else -1, i)
    c = cam((0.0, 3.6, 21.0), (0.0, 3.0, 0.0), (0.0, 4.2, 19.0), (0.0, 3.6, -1.0), ease(u / 3.6), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s20(t):  # Mayor asleep standing, snoring like a leaf blower 64.6-69.45
    o = []; set_square(o)
    u = t - 64.6
    sl = ramp(t, 65.5, 66.0)
    snore = abs(math.sin((t - 67.5) * 4.0)) * (t > 67.5)
    sway = 0.12 * math.sin(u * 1.4) * sl
    character(o, 'mayor', T(0, 0.1, 0.5) @ RZ(sway), {'face': BLUSH if t > 65.6 else SHOCK, 'nod': 0.35 * sl, 'aL': -2.3 * (1 - sl), 'aR': -2.3 * (1 - sl), 'sL': 0.5 * (1 - sl), 'sR': 0.5 * (1 - sl), 'squash': 1 + 0.05 * snore})
    if t > 66.0: zzz(o, (0.6, 3.6, 0.9), t - 66.0, 1.2 + 0.6 * snore, 3)
    # leaf blower snore: leaves blowing from his face
    if t > 67.5:
        for i in range(14):
            d = ((t - 67.5) * 1.6 + i / 14) % 1.0
            box(o, T(0.3 + d * 5.0, 3.0 + 0.6 * math.sin(i * 2.1 + d * 6), 1.0 + d * 2.0 * math.sin(i)) @ RZ(d * 9 + i) @ RX(i),
                0.1, 0.06, 0.01, [C('#E8A23A'), C('#D9542B'), C('#7FB548')][i % 3], 0.01, 0.4, shadow=False)
    c = cam((0.4, 3.1, 8.6), (0.0, 2.9, 0.5), (0.2, 3.0, 7.6), (0.0, 2.95, 0.5), ease(u / 4.8), fov=42, t=t, shake=0.03 * snore)
    return o, c, ENV_GOLD, {}

def hammock(o, x0, x1, z, y=1.4, sag=0.5):
    n = 12
    for i in range(n):
        a = i / (n - 1); b = (i + 1) / (n - 1)
        if b > 1: break
        xa = x0 + (x1 - x0) * a; xb = x0 + (x1 - x0) * b
        ya = y - sag * math.sin(math.pi * a); yb = y - sag * math.sin(math.pi * b)
        ang = math.atan2(yb - ya, xb - xa)
        box(o, T((xa + xb) / 2, (ya + yb) / 2, z) @ RZ(ang), math.hypot(xb - xa, yb - ya) / 2 + 0.02, 0.03, 0.5, C('#FFC21A') if i % 2 else C('#E8283C'), 0.02, 0.3)

def s21(t):  # tucked him into a hammock 69.45-71.1
    o = []; set_park(o)
    u = t - 69.45
    tree(o, -2.6, 0.0, 0.8, seed=3); tree(o, 2.6, 0.0, 0.8, seed=9)
    hammock(o, -2.4, 2.4, 0.0, 1.6, 0.55)
    character(o, 'mayor', T(1.4, 1.55, 0.0) @ RZ(math.pi / 2 - 0.05), {'face': BLUSH, 'nod': 0.1})
    bk = ramp(t, 70.0, 70.5)
    box(o, T(0.6, 1.55, 0.12) @ RZ(0.05), 0.9 * bk + 0.01, 0.5, 0.42, C('#7CB8FF'), 0.15, 0.3)
    zzz(o, (-1.5, 2.3, 0.4), u + 1, 1.0, 5)
    milo(o, 3.0, 0.1, 1.6, {**idle(u), 'face': GRIN, 'aL': -1.4 * (1 - bk), 'aR': -1.4 * (1 - bk)}, -2.0)
    hamster(o, T(-3.0, 0.1, 1.8) @ RY(1.2) @ S(0.9), {'face': HAM})
    c = cam((0.0, 2.6, 9.4), (0.0, 1.6, 0.0), (0.0, 2.4, 8.4), (0.0, 1.6, 0.0), ease(u / 1.65), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s22(t):  # Noodle whispered: Nap attack. 71.1-73.8
    o = []; set_park(o)
    u = t - 71.1
    wh = t > 72.55
    hamster(o, T(0.0, 0.1, 3.0) @ RY(-0.2) @ S(0.9), {'face': SMUG if wh else HAM, 'arms': 0.8 if not wh else 0.4, 'bounce': 0.0})
    # paw to mouth (shh) marker
    character(o, 'mayor', T(2.4, 1.55, -3.0) @ RZ(math.pi / 2), {'face': BLUSH})
    zzz(o, (1.2, 2.4, -2.6), u + 2, 0.9, 6)
    c = cam((-0.3, 0.75, 4.8), (0.0, 0.6, 3.0), (-0.3, 0.7, 4.1), (0.0, 0.58, 3.0), ease(u / 2.7), fov=42, t=t, sway=0.2)
    return o, c, env_mix(ENV_GOLD, ENV_NIGHT, 0.3), {}

WIN = (-1.5, 3.8, -3.74)
def window_thing(o, t, at):
    """a shadowy figure at the window that yawns at `at`"""
    k = ramp(t, at - 1.2, at - 0.6)
    if k <= 0: return
    y = WIN[1] - 0.9 + 0.75 * k
    box(o, T(WIN[0] + 0.15, y, WIN[2]), 0.38, 0.36, 0.02, C('#0B0B14'), 0.12, 0.2, shadow=False)
    yk = ramp(t, at, at + 0.3) * (1 - ramp(t, at + 1.6, at + 1.9))
    for s in (-1, 1):
        sph(o, T(WIN[0] + 0.15 + s * 0.15, y + 0.08 - 0.03 * yk, WIN[2] + 0.03) @ S(0.06, 0.05 * (1 - 0.7 * yk) + 0.01, 0.01), C('#FFE14D'), 0.2, 2.5, shadow=False)
    if yk > 0:
        sph(o, T(WIN[0] + 0.15, y - 0.16, WIN[2] + 0.03) @ S(0.1 * yk + 0.01, 0.14 * yk + 0.01, 0.01), C('#C8283C'), 0.2, 1.0, shadow=False)

def bed_milo(o, face):
    character(o, 'milo', T(-2.6, 1.15, -0.35) @ RX(-math.pi / 2), {'face': face})
    box(o, T(-2.6, 1.55, -0.55), 1.35, 0.18, 1.2, C('#FF7A2C'), 0.15, 0.3)

def s23(t):  # that night... someone yawned outside 73.8-77.6
    o = []; set_bedroom(o)
    u = t - 73.8
    bed_milo(o, BLUSH if t < 75.7 else SCARED)
    hamster(o, T(-0.6, 1.0, -3.3) @ S(0.5), {'face': HAM if t < 75.8 else HAMSHOUT, 'arms': 1.0 * (t > 75.9)})
    window_thing(o, t, 75.8)
    c = cam((1.6, 2.6, 3.2), (-1.6, 2.6, -3.0), (0.9, 2.9, 1.6), (-1.5, 3.4, -3.6), ease(u / 3.8), fov=46, t=t, sway=0.3)
    return o, c, env_mix(ENV_NIGHT, ENV_ROOM, 0.2), {'vig': 1.4}

def s24(t):  # and it wasn't me 77.6-79.61
    o = []; set_bedroom(o)
    u = t - 77.6
    bed_milo(o, SCARED)
    window_thing(o, t, 75.8)
    c = cam((-0.2, 3.9, -1.6), (-1.5, 3.75, -3.74), (-0.7, 3.85, -2.4), (-1.45, 3.7, -3.74), ease(u / 2.0), fov=46, t=t, sway=0.2, roll=0.05)
    return o, c, env_mix(ENV_NIGHT, ENV_ROOM, 0.15), {'vig': 1.5}

def s25(t):  # end card 79.61-82.91
    o = []; set_street(o)
    u = t - 79.61
    character(o, 'milo', T(-0.8, 0.1, 3), {**yawn_pose(t, 79.8, 1.2, idle(u))})
    hamster(o, T(0.9, 0.1, 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(u * 9), 'bounce': abs(math.sin(u * 5)) * 0.25})
    zzz(o, (0.3, 2.6, 2.6), u, 1.0, 9)
    c = cam((0, 2.6, 10.5), (0, 2.9, 3), (0, 2.6, 9.5), (0, 2.9, 3), ease(u / 3.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

SCENES = [
    (0.0, 3.8, s01), (3.8, 8.07, s02), (8.07, 11.0, s03), (11.0, 16.55, s04), (16.55, 18.2, s05),
    (18.2, 21.25, s06), (21.25, 23.5, s07), (23.5, 25.8, s08), (25.8, 28.0, s09), (28.0, 30.6, s10),
    (30.6, 36.4, s11), (36.4, 42.35, s12), (42.35, 44.9, s13), (44.9, 48.6, s14), (48.6, 52.05, s15),
    (52.05, 56.4, s16), (56.4, 58.0, s17), (58.0, 60.95, s18), (60.95, 64.6, s19), (64.6, 69.45, s20),
    (69.45, 71.1, s21), (71.1, 73.8, s22), (73.8, 77.6, s23), (77.6, 79.61, s24), (79.61, 82.91, s25),
]
TOTAL = 82.91
CATCHPHRASE = ['Nap', 'attack!']
EPISODE = 4
