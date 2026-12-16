import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 3: "In this town, every time you get embarrassed, you shrink."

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
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#FF9EC4'))
SKIN0 = Wd.SKIN
REDSKIN = C('#FF5A4E')

# ---------------------------------------------------------------- helpers
def milo(o, x, y, z, s, pose, ry=0.0):
    return character(o, 'milo', T(x, y, z) @ RY(ry) @ S(s), pose)

def milo_size(t):
    s = 1.0
    for t0, a, b in ((16.64, 1.0, 0.8), (20.64, 0.8, 0.62), (25.68, 0.62, 0.18)):
        if t > t0: s = a + (b - a) * back((t - t0) / 0.4)
    if t > 69.94: s = 0.18 + 0.82 * back((t - 69.94) / 0.55)
    return s

def puff(o, p, d, s=1.0):
    if d < 0 or d > 0.55: return
    k = eout(d / 0.55)
    for i in range(10):
        a = i * 0.628 + 0.3
        r = (0.25 + 0.9 * k) * s
        sz = 0.2 * s * (1 - d / 0.55) + 0.01
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(sz), C('#FFFFFF'), 0.3, 0.6, shadow=False)

def heart(o, M, col=None):
    col = col or RED
    sph(o, M @ T(-0.28, 0.1, 0) @ S(0.34, 0.34, 0.15), col, 0.6, 0.15, shadow=False)
    sph(o, M @ T(0.28, 0.1, 0) @ S(0.34, 0.34, 0.15), col, 0.6, 0.15, shadow=False)
    cone(o, M @ T(0, -0.05, 0) @ RX(math.pi) @ S(0.6, 0.62, 0.15), col, 0.6, 0.15, shadow=False)

def mayor(o, root, sc, pose=None, drop=-1.0, red=0.0):
    """mayor at any scale. drop<0: wearing pants. drop 0..1: pants falling, underwear showing."""
    pose = pose or {}
    if red > 0: Wd.SKIN = lerp(SKIN0, REDSKIN, red)
    d = dict(CHARS['mayor'], scale=sc)
    if drop >= 0: d['pants'] = Wd.SKIN
    CHARS['_m'] = d
    Hd = character(o, '_m', root, pose)
    if drop >= 0:
        R = root @ T(0, pose.get('bounce', 0.0), 0) @ S(sc)
        Tor = R @ T(0, 0.92, 0) @ RX(pose.get('lean', 0.0)) @ RZ(pose.get('roll', 0.0))
        box(o, Tor @ T(0, -0.13, 0), 0.465, 0.17, 0.275, C('#FFB3D1'), 0.06, 0.5)
        for (hx, hy) in ((-0.3, -0.12), (0.0, -0.2), (0.3, -0.12), (-0.15, -0.05), (0.15, -0.05)):
            heart(o, Tor @ T(hx, hy, 0.28) @ S(0.09))
        k = eout(drop)
        for side in (-1, 1):
            box(o, R @ T(side * 0.22, 0.46 - 0.31 * k, 0), 0.225, 0.46 * (1 - 0.72 * k), 0.24, C('#3F4452'), 0.08, 0.3)
    Wd.SKIN = SKIN0
    return Hd

def bus_stop(o, x, z):
    cyl(o, T(x, 1.4, z) @ S(0.06, 1.4, 0.06), C('#9AA0B5'), 0.7)
    cyl(o, T(x, 2.9, z) @ RX(math.pi / 2) @ S(0.42, 0.03, 0.42), C('#2F80ED'), 0.6, 0.1)
    box(o, T(x, 2.9, z + 0.04), 0.2, 0.2, 0.01, C('#FFFFFF'), 0.02, 0.4, emis=0.3, shadow=False)
    box(o, T(x + 1.3, 0.5, z - 0.3), 1.0, 0.06, 0.3, C('#8B5A2B'), 0.04, 0.4)
    for sx in (-0.8, 0.8): box(o, T(x + 1.3 + sx, 0.25, z - 0.3), 0.05, 0.25, 0.25, C('#5A5A66'), 0.02, 0.5)

CROWD = [('kid1', -3.2, 3.0), ('kid2', -1.6, 3.6), ('adult1', 1.8, 3.4), ('kid3', 3.3, 2.9), ('friend', -4.4, 4.8),
         ('sis', -2.6, 5.4), ('teacher', 2.8, 5.2), ('adult2', 4.6, 4.6)]
def crowd(o, mode='watch', u=0.0, facecam=False):
    for i, (nm, x, z) in enumerate(CROWD):
        if mode == 'cheer':
            p = {'face': GRIN, 'aL': -2.7, 'aR': -2.7, 'sL': 0.3, 'sR': 0.3, 'bounce': abs(math.sin(u * 7 + i)) * 0.5}
        elif mode == 'shock': p = {'face': VSHOCK if i % 2 else SHOCK, 'aL': -2.2, 'aR': -2.2, 'sL': 0.5, 'sR': 0.5, 'lean': -0.1}
        elif mode == 'laugh': p = {'face': GRIN, 'aL': -1.3, 'aR': -1.3, 'sL': -0.2, 'sR': -0.2, 'bounce': abs(math.sin(u * 9 + i)) * 0.12}
        else: p = {**idle(u, i), 'face': HAPPY, 'nod': -0.35}
        character(o, nm, T(x, 0.1, z) @ RY((0.0 if facecam else math.pi) + x * 0.06), p)

MAY = (0.0, 0.08, -1.0)
GIANT = 5.0

# ---------------------------------------------------------------- scenes
def s01(t):  # hook 0-4.88
    o = []; set_street(o)
    s = 1.0
    if t > 1.36: s = 1.0 - 0.45 * back((t - 1.36) / 0.4)
    if t > 3.12: s = 0.55 - 0.37 * back((t - 3.12) / 0.4)
    face = BLUSH if t < 3.12 else SHOCK
    pz = {**idle(t), 'face': face}
    if t > 3.3: pz.update(aL=-2.3, aR=-2.3, sL=0.5, sR=0.5)
    milo(o, -0.35, 0.1, 3.0, s, pz, 0.15)
    puff(o, (-0.35, 1.6 * s + 0.2, 3.0), t - 1.36, 0.9)
    puff(o, (-0.35, 0.5, 3.0), t - 3.12, 0.45)
    lp = pulse(t, 4.28, 0.6)
    hamster(o, T(0.45, 0.1, 3.2) @ RY(-0.4) @ S(0.9), {'face': HAMSHOUT if t > 4.2 else HAM, 'arms': 1.0 if t > 4.2 else 0.2, 'bounce': 0.15 * lp})
    k = ease((t - 1.4) / 3.0)
    c = cam((0.2, 2.2, 10.0), (0.1, 2.0, 3), (0.05, 0.85, 6.8), (0.05, 0.32, 3), k, fov=42, t=t, sway=1 - 0.7 * k, shake=0.03 * pulse(t, 1.36, 0.3) + 0.02 * pulse(t, 3.12, 0.3))
    return o, c, ENV_GOLD, {}

TOWNSFOLK = [('kid2', -4.3, 2, 0.55), ('adult1', 4.3, -4, 1.0), ('teacher', -4.4, -10, 0.7), ('adult2', 4.4, 8, 0.45), ('kid3', 4.2, -14, 0.8), ('friend', -4.2, 12, 0.35)]
def s02(t):  # rule 4.88-8.12
    o = []; set_street(o)
    u = t - 4.88
    for i, (nm, x, z, sc) in enumerate(TOWNSFOLK):
        zz = z + u * (0.9 if x < 0 else -0.9)
        character(o, nm, T(x, 0.1, zz) @ RY(0 if x < 0 else math.pi) @ S(sc), {**walk(u + i, 6.5)})
    s = 1.0 if t < 7.36 else 1.0 - 0.5 * back((t - 7.36) / 0.4)
    slip = ramp(t, 6.3, 6.6)
    pz = {**idle(u), 'face': HAPPY if t < 6.44 else BLUSH, 'lean': -0.25 * slip * (t < 7.0), 'aL': -2.0 * slip * (t < 7.0), 'aR': -2.0 * slip * (t < 7.0), 'sL': 0.5, 'sR': 0.5}
    character(o, 'kid1', T(0, 0.1, 4) @ S(s), pz)
    puff(o, (0, 1.4, 4), t - 7.36, 0.9)
    # banana peel
    box(o, T(0.25, 0.14, 4.5) @ RY(0.6), 0.22, 0.03, 0.08, C('#FFE14D'), 0.04, 0.6)
    c = cam((0, 9, 22), (0, 2.5, 0), (0.5, 3.4, 12.0), (0, 2.2, 4), eout(u / 2.8), fov=46, t=t, sway=0.5, shake=0.04 * pulse(t, 7.36, 0.3))
    return o, c, ENV_DAY, {}

def s03(t):  # Noodle hilarious 8.12-12.36
    o = []; set_street(o)
    u = t - 8.12
    jk = ramp(t, 8.3, 8.75)
    shout = t > 10.62
    hp = pulse(t, 10.7, 0.7)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': NEUTRAL if not shout else SHOCK, 'yaw': 0.35 * ramp(t, 8.6, 9.0)})
    gp = (1.4, 0.1, 3.5); sh = (0.62, 2.02, 3.05)
    pos = lerp(gp, sh, jk); pos = (pos[0], pos[1] + math.sin(jk * math.pi) * 1.0, pos[2])
    lb = abs(math.sin(u * 9)) * 0.08 * (t > 8.9 and t < 10.6)
    hamster(o, T(pos[0], pos[1] + lb, pos[2]) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if (shout or lb > 0.02) else HAM, 'arms': 1.0 if shout else 0.3 * math.sin(u * 8), 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    c = cam((1.4, 2.0, 8.2), (0.4, 2.0, 3), (1.0, 1.9, 6.6), (0.5, 2.15, 3), ease(u / 4.2), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_DAY, {}

def s04(t):  # bus stop kiss 12.36-17.64
    o = []; set_street(o, cars=False)
    u = t - 12.36
    bus_stop(o, 2.6, 1.6)
    for i, (nm, x, z) in enumerate([('kid2', 2.0, 0.9), ('kid3', 3.3, 1.0), ('friend', 4.3, 0.6)]):
        lau = t > 14.3
        character(o, nm, T(x, 0.1, z) @ RY(-0.5), {**idle(u, i), 'face': GRIN if lau else HAPPY, 'bounce': 0.1 * abs(math.sin(u * 9 + i)) * lau, 'aL': -1.2 * lau, 'aR': -1.2 * lau, 'sL': -0.2, 'sR': -0.2})
    kiss = ramp(t, 13.5, 13.76) * (1 - ramp(t, 14.4, 14.7))
    character(o, 'mom', T(0.9, 0.1, 3.2) @ RY(-1.0), {**idle(u, 1), 'face': GRIN if kiss > 0.3 else HAPPY, 'lean': 0.35 * kiss, 'aL': -1.0 * kiss, 'aR': -1.0 * kiss})
    s = milo_size(t)
    milo(o, -0.45, 0.1, 3.4, s, {**idle(u), 'face': HAPPY if t < 13.76 else BLUSH, 'tilt': -0.15 * kiss}, 0.6)
    hk = pulse(t, 13.8, 1.2)
    if hk > 0: heart(o, T(-0.1, 2.9 + (t - 13.8) * 0.6, 3.6) @ S(0.35 * hk), PNK)
    puff(o, (-0.45, 1.3, 3.4), t - 16.64, 0.9)
    c = cam((0.6, 2.8, 12.0), (0.9, 2.3, 2.6), (0.3, 2.5, 10.4), (0.4, 2.2, 2.8), ease(u / 5.2), fov=44, t=t, shake=0.04 * pulse(t, 16.64, 0.3))
    return o, c, ENV_GOLD, {}

def s05(t):  # class, called teacher Mom 17.64-21.56
    o = []; set_classroom(o)
    u = t - 17.64
    character(o, 'teacher', T(-1.2, 0, -4.2) @ RY(0.3), {**idle(u), 'face': TEACHER if t < 19.5 else SMUG})
    lau = t > 19.6
    for i, (x, z, nm) in enumerate([(-3.2, 0.4, 'kid1'), (-0.2, 0.4, 'kid2'), (-3.2, 3.0, 'kid3')]):
        character(o, nm, T(x, -0.35 + 0.08 * abs(math.sin(u * 9 + i)) * lau, z), {'lL': -1.5, 'lR': -1.5, 'face': GRIN if lau else HAPPY, 'aL': -0.6 - 0.7 * lau, 'aR': -0.6 - 0.7 * lau})
    s = milo_size(t)
    hand = ramp(t, 18.0, 18.3) * (1 - ramp(t, 19.4, 19.6))
    milo(o, 1.4, 0, -2.6, s, {**idle(u), 'face': HAPPY if t < 19.3 else (SHOCK if t < 19.9 else BLUSH), 'aR': -2.8 * hand, 'sR': 0.1}, -0.5)
    puff(o, (1.4, 1.1, -2.6), t - 20.64, 0.8)
    c = cam((4.0, 3.4, 6.5), (0.2, 2.4, -3.0), (3.4, 3.1, 5.2), (0.3, 2.2, -3.0), ease(u / 3.9), fov=46, t=t, shake=0.04 * pulse(t, 20.64, 0.3))
    return o, c, ENV_ROOM, {}

def s06(t):  # waved at crush 21.56-25.64
    o = []; set_street(o)
    u = t - 21.56
    cw = ramp(t, 22.6, 22.9)
    character(o, 'crush', T(-1.2, 0.1, 3.0) @ RY(0.5), {**idle(u), 'face': GIRL if t < 24.2 else GIRLLAUGH, 'aR': -2.7 * cw + 0.3 * math.sin(u * 9) * cw, 'sR': 0.4 * cw})
    character(o, 'kid3', T(1.6, 0.1, 1.0) @ RY(-0.6), {**idle(u, 2), 'face': GRIN, 'aL': -2.7 * cw + 0.3 * math.sin(u * 9 + 1) * cw, 'sL': 0.4 * cw})
    s = milo_size(t)
    mw = ramp(t, 21.9, 22.1) * (1 - ramp(t, 24.5, 24.8))
    milo(o, 0.6, 0.1, 3.4, s, {**idle(u, 1), 'face': GRIN if t < 24.4 else (SHOCK if t < 24.96 else BLUSH), 'aR': -2.7 * mw + 0.3 * math.sin(u * 9) * mw, 'sR': 0.4 * mw}, -0.4)
    c = cam((0.0, 2.6, 12.4), (0.1, 2.2, 2.6), (0.1, 2.3, 10.6), (0.2, 2.0, 2.6), ease(u / 4.0), fov=44, t=t)
    return o, c, ENV_GOLD, {}

def s07(t):  # poof, hamster-sized 25.64-28.36
    o = []; set_street(o)
    u = t - 25.64
    s = milo_size(t)
    milo(o, 0.6, 0.1, 3.4, s, {**idle(u, 1), 'face': BLUSH if t < 26.3 else VSHOCK, 'aL': -2.3 * (t > 26.3), 'aR': -2.3 * (t > 26.3), 'sL': 0.5, 'sR': 0.5}, -0.2)
    puff(o, (0.6, 0.9, 3.4), t - 25.68, 1.3)
    hx = 2.6 - 1.5 * ramp(t, 26.3, 27.0)
    hamster(o, T(hx, 0.1, 3.5) @ RY(-0.9 + 0.7 * ramp(t, 26.9, 27.2)) @ S(0.9), {'face': HAM, 'arms': 0.4 * math.sin(u * 12), 'bounce': abs(math.sin(u * 12)) * 0.1 * (t < 27.0)})
    k = ease((t - 25.9) / 2.2)
    c = cam((0.6, 2.2, 10.0), (0.6, 1.8, 3.4), (0.95, 0.6, 6.0), (0.9, 0.28, 3.4), k, fov=42, t=t, sway=0.5, shake=0.05 * pulse(t, 25.68, 0.4))
    return o, c, ENV_GOLD, {'flash': 0.2 * pulse(t, 25.68, 0.25)}

def s08(t):  # Noodle looks down: catchphrase 28.36-31.6
    o = []; set_street(o)
    u = t - 28.36
    milo(o, -0.3, 0.1, 3.1, 0.18, {**idle(u), 'face': SAD if t < 30.0 else SHOCK, 'nod': -0.3}, 0.4)
    hp = pulse(t, 30.12, 0.7)
    lean = 0.35 * ramp(t, 28.5, 28.9)
    hamster(o, T(0.35, 0.1, 3.0) @ RY(-0.5) @ RZ(lean * 0.6) @ S(0.9), {'face': SMUG if t < 30.0 else HAMSHOUT, 'arms': 1.0 if t > 30.0 else 0.2, 'bounce': 0.2 * hp, 'squash': 1 + 0.15 * hp})
    c = cam((0.0, 0.75, 6.6), (0.0, 0.36, 3.0), (0.0, 0.7, 6.0), (0.0, 0.34, 3.0), ease(u / 3.2), fov=42, t=t, sway=0.3, shake=0.04 * hp)
    return o, c, ENV_GOLD, {}

def s09(t):  # ground shaking 31.6-34.84
    o = []; set_square(o)
    u = t - 31.6
    steps = [32.68, 33.36, 34.04]
    n = sum(1 for a in steps if t > a)
    sh = sum(pulse(t, a, 0.35) for a in steps)
    mz = -14 + 3.2 * n
    pose = {'face': SMUG, 'lL': 0.25 * (-1) ** n, 'lR': -0.25 * (-1) ** n}
    mayor(o, T(0.3, 0.08, mz), GIANT, pose)
    jump = 0.12 * sh
    milo(o, -0.35, 0.1 + jump, 3.0, 0.18, {'face': SHOCK if t < 32.6 else VSHOCK, 'nod': -0.4, 'aL': -2.3 * (t > 33.0), 'aR': -2.3 * (t > 33.0), 'sL': 0.5, 'sR': 0.5}, math.pi * 0.95)
    hamster(o, T(0.45, 0.1 + jump * 0.8, 3.1) @ RY(math.pi * 1.05) @ S(0.9), {'face': HAM, 'arms': 1.0 * (t > 33.0)})
    c = cam((0.0, 0.5, 7.6), (0.0, 1.1, 2.0), (0.0, 0.45, 7.2), (0.0, 1.8, 2.0), ease(u / 3.2), fov=48, t=t, sway=0.3, shake=0.09 * sh)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.3), {}

def s10(t):  # LOW ANGLE: Mayor Hush 34.84-40.44
    o = []; set_square(o)
    u = t - 34.84
    pose = {**idle(u), 'face': SMUG, 'aL': -1.0, 'aR': -1.0, 'sL': -0.55, 'sR': -0.55, 'nod': -0.15}
    mayor(o, T(*MAY), GIANT, pose)
    milo(o, -0.3, 0.1, 6.5, 0.18, {'face': SCARED, 'nod': -0.5}, math.pi)
    hamster(o, T(0.3, 0.1, 6.6) @ RY(math.pi) @ S(0.9), {'face': HAM})
    c = cam((1.4, 0.45, 15.5), (0.0, 6.6, -1.0), (0.8, 0.4, 12.0), (0.0, 7.6, -1.0), ease(u / 5.6), fov=50, t=t, roll=0.04)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.6), {'vig': 1.3}

def s11(t):  # twenty feet tall 40.44-42.44
    o = []; set_square(o)
    u = t - 40.44
    mayor(o, T(*MAY), GIANT, {**idle(u), 'face': SMUG, 'aL': -1.0, 'aR': -1.0, 'sL': -0.55, 'sR': -0.55})
    crowd(o, 'watch', u)
    c = cam((0.0, 3.5, 34.0), (0.0, 7.2, -1.0), (0.0, 3.0, 31.0), (0.0, 7.4, -1.0), ease(u / 2.0), fov=46, t=t, sway=0.5)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.3), {}

def s12(t):  # looks down, laughs, threat 42.44-47.42
    o = []; set_square(o)
    u = t - 42.44
    lau = 43.6 < t < 44.4
    bend = ramp(t, 42.5, 43.0)
    pose = {'face': GRIN if lau else (SMUG if t < 46.6 else ANGRY), 'nod': 0.45 * bend, 'lean': 0.25 * bend, 'bounce': 0.04 * abs(math.sin(u * 14)) * lau,
            'aL': -0.4, 'aR': -1.6 * ramp(t, 45.9, 46.2), 'sR': -0.3}
    mayor(o, T(*MAY), GIANT, pose)
    c = cam((0.6, 0.35, 8.0), (0.0, 8.0, -1.0), (0.4, 0.3, 6.6), (0.0, 9.0, -0.5), ease(u / 5.0), fov=50, t=t, roll=0.06, shake=0.03 * lau)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.75), {'vig': 1.4}

def s13(t):  # Noodle had an idea 47.42-49.4
    o = []; set_square(o)
    u = t - 47.42
    milo(o, -0.4, 0.1, 3.1, 0.18, {**idle(u), 'face': SAD, 'nod': -0.3}, 0.5)
    hamster(o, T(0.3, 0.1, 3.0) @ RY(-0.2) @ S(0.9), {'face': HAM if t < 48.7 else HAMSHOUT, 'arms': 1.0 * (t > 48.7)})
    ik = back((t - 48.72) / 0.35)
    if t > 48.72:
        sph(o, T(0.3, 1.08, 3.0) @ S(0.16 * ik, 0.2 * ik, 0.16 * ik), C('#FFE66B'), 0.6, 2.2, shadow=False)
        cyl(o, T(0.3, 0.86, 3.0) @ S(0.07 * ik, 0.05 * ik, 0.07 * ik), C('#9AA0B5'), 0.7)
    c = cam((0.4, 0.75, 5.6), (0.2, 0.55, 3.0), (0.4, 0.75, 5.0), (0.25, 0.6, 3.0), ease(u / 2.0), fov=42, t=t, sway=0.3)
    return o, c, ENV_DAY, {'flash': 0.12 * pulse(t, 48.72, 0.3)}

def noodle_climb(t):
    """hamster position on the giant's leg / belt."""
    x = 1.1
    zf = MAY[2] + 0.24 * GIANT + 0.25
    if t < 49.6: return (x + 0.6, 0.1, zf + 1.2), 0.0
    if t < 50.9:
        k = ease((t - 49.6) / 1.3)
        return (x, 0.1 + 4.3 * k, zf), k
    if t < 52.4:
        k = ramp(t, 50.9, 51.1)
        return (x - 0.6 * k, 4.4 + 0.45 * k, MAY[2] + 0.28 * GIANT + 0.3), 1.0
    k = ramp(t, 52.4, 52.7)
    return (0.5, 4.85 - 0.7 * k, MAY[2] + 0.28 * GIANT + 0.3 + 0.6 * k), 1.0

def s14(t):  # runs up leg, belt, pulls 49.4-53.28
    o = []; set_square(o)
    u = t - 49.4
    mayor(o, T(*MAY), GIANT, {**idle(u), 'face': SMUG, 'aL': -1.0, 'aR': -1.0, 'sL': -0.55, 'sR': -0.55})
    p, cl_ = noodle_climb(t)
    pk = pulse(t, 52.4, 0.5)
    hamster(o, T(*p) @ RY(math.pi * 0.0) @ RX(-0.5 * cl_ * (t < 50.9)) @ S(0.9), {'face': HAM if t < 52.3 else HAMSHOUT, 'arms': 1.0 if t > 50.9 else abs(math.sin(u * 14)), 'squash': 1 + 0.2 * pk})
    if t > 52.4:  # belt stretches
        box(o, T(0.5, 4.95, MAY[2] + 0.28 * GIANT + 0.3 * ramp(t, 52.4, 52.6)), 0.12, 0.12, 0.3, C('#222226'), 0.03, 0.6)
    ty = p[1] + 0.3
    c = cam((2.6, ty + 0.5, p[2] + 5.0), (0.6, ty, p[2]), (2.2, ty + 0.4, p[2] + 4.3), (0.6, ty, p[2]), ease(u / 3.9), fov=46, t=t, sway=0.4, shake=0.05 * pk)
    return o, c, ENV_DAY, {}

def s15(t):  # pants dropped in front of whole town 53.28-56.68
    o = []; set_square(o)
    u = t - 53.28
    dr = -1.0 if t < 53.76 else cl((t - 53.76) / 0.45)
    pose = {**idle(u), 'face': SMUG if t < 54.2 else VSHOCK, 'aL': -1.0 * (t < 54.2) - 2.3 * (t >= 54.2), 'aR': -1.0 * (t < 54.2) - 2.3 * (t >= 54.2), 'sL': -0.55 if t < 54.2 else 0.5, 'sR': -0.55 if t < 54.2 else 0.5}
    mayor(o, T(*MAY), GIANT, pose, drop=dr)
    crowd(o, 'shock' if t > 54.5 else 'watch', u)
    hamster(o, T(2.0, 0.1, 1.8) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0, 'bounce': abs(math.sin(u * 8)) * 0.3})
    c = cam((0.0, 3.0, 26.0), (0.0, 7.0, -1.0), (0.0, 3.4, 23.5), (0.0, 6.6, -1.0), ease(u / 3.4), fov=46, t=t, shake=0.06 * pulse(t, 53.9, 0.4))
    return o, c, ENV_DAY, {}

def s16(t):  # heart-print underwear 56.68-58.64
    o = []; set_square(o)
    u = t - 56.68
    pose = {'face': VSHOCK, 'aL': -2.3, 'aR': -2.3, 'sL': 0.5, 'sR': 0.5}
    mayor(o, T(*MAY), GIANT, pose, drop=1.0)
    c = cam((0.4, 4.2, 9.0), (0.0, 4.4, -1.0), (0.3, 4.3, 7.6), (0.0, 4.4, -1.0), ease(u / 2.0), fov=44, t=t, shake=0.03 * pulse(t, 56.72, 0.3))
    return o, c, ENV_DAY, {}

def s17(t):  # everyone gasped 58.64-59.74
    o = []; set_square(o)
    u = t - 58.64
    mayor(o, T(*MAY), GIANT, {'face': VSHOCK, 'aL': -2.3, 'aR': -2.3, 'sL': 0.5, 'sR': 0.5}, drop=1.0)
    crowd(o, 'shock' if t > 59.1 else 'watch', u, facecam=True)
    c = cam((0.0, 2.6, 13.5), (0.0, 2.6, 3.5), (0.0, 2.4, 12.5), (0.0, 2.5, 3.5), ease(u / 1.1), fov=46, t=t, shake=0.05 * pulse(t, 59.12, 0.4))
    return o, c, ENV_DAY, {}

def s18(t):  # turned bright red 59.74-61.72
    o = []; set_square(o)
    u = t - 59.74
    red = ramp(t, 60.9, 61.5)
    mayor(o, T(*MAY), GIANT, {'face': VSHOCK if t < 61.0 else BLUSH, 'aL': -2.3, 'aR': -2.3, 'sL': 0.5, 'sR': 0.5, 'squash': 1 + 0.03 * math.sin(u * 20) * red}, drop=1.0, red=red)
    c = cam((0.4, 9.2, 7.5), (0.0, 11.0, -1.0), (0.3, 9.6, 6.4), (0.0, 11.0, -1.0), ease(u / 2.0), fov=46, t=t, shake=0.02 * red)
    return o, c, ENV_DAY, {}

def may_size(t):
    s = GIANT
    for t0, a, b in ((61.84, GIANT, 2.2), (62.88, 2.2, 0.6), (64.4, 0.6, 0.06)):
        if t > t0: s = a + (b - a) * back((t - t0) / 0.45)
    return max(s, 0.04)

def s19(t):  # shrank and shrank to a jellybean 61.72-66.2
    o = []; set_square(o)
    u = t - 61.72
    s = may_size(t)
    mayor(o, T(*MAY), s, {'face': BLUSH if t < 64.0 else SHOCK, 'aL': -2.3, 'aR': -2.3, 'sL': 0.5, 'sR': 0.5}, drop=1.0, red=1.0)
    crowd(o, 'shock', u)
    for a in (61.84, 62.88, 64.4): puff(o, (0, 1.6 * may_size(a + 0.4), -0.6), t - a, max(0.3, may_size(a + 0.4) * 0.6))
    sv = max(s, 0.25)
    tgt = (0.0, 2.0 * sv, -1.0)
    eye = (0.35 * sv, 2.0 * sv + 0.5 * sv, -1.0 + 5.2 * sv + 0.9)
    c = cam(eye, tgt, eye, tgt, 0.0, fov=46, t=t, sway=0.3 * sv, shake=0.04 * sum(pulse(t, a, 0.35) for a in (61.84, 62.88, 64.4)))
    return o, c, ENV_DAY, {}

def s20(t):  # town cheered, I grew back 66.2-71.6
    o = []; set_square(o)
    u = t - 66.2
    crowd(o, 'cheer' if t > 67.1 else 'watch', u, facecam=True)
    s = milo_size(t)
    milo(o, 0.0, 0.1, 7.0, s, {**idle(u), 'face': HAPPY if t < 68.9 else GRIN, 'aL': -2.6 * (t > 70.0), 'aR': -2.6 * (t > 70.0), 'sL': 0.4, 'sR': 0.4})
    hamster(o, T(1.0, 0.1, 7.3) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0, 'bounce': abs(math.sin(u * 6)) * 0.3})
    puff(o, (0, 1.4, 7.0), t - 69.94, 1.2)
    if t > 67.2: confetti(o, (0, 9, 0), t - 67.2, n=90, seed=21, spread=6)
    st = ramp(t, 69.9, 70.6)
    e0 = (0.3, 0.8, 11.2); g0 = (0.4, 0.5, 7.0)
    e1 = (0.0, 3.4, 18.5); g1 = (0.0, 2.6, 6.0)
    k = 0.35 * ease((t - 66.9) / 2.5) + 0.65 * st
    c = cam(e0, g0, e1, g1, k, fov=46, t=t, shake=0.05 * pulse(t, 69.94, 0.4))
    return o, c, ENV_GOLD, {'flash': 0.15 * pulse(t, 69.94, 0.3)}

def s21(t):  # Noodle bows + catchphrase 71.6-75.04
    o = []; set_square(o)
    u = t - 71.6
    hp = pulse(t, 73.42, 0.7)
    bow = pulse(t, 72.2, 0.9)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': GRIN, 'yaw': 0.3})
    sh = (0.62, 2.02, 3.05)
    hamster(o, T(*sh) @ RY(-0.3) @ RX(0.8 * bow) @ S(0.9), {'face': HAMSHOUT if t > 73.3 else HAM, 'arms': 1.0 if t > 73.3 else 0.0, 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    if t > 71.8: confetti(o, (0, 7, 1), t - 71.8, n=50, seed=5, spread=4)
    c = cam((1.2, 2.0, 7.6), (0.4, 2.1, 3), (1.0, 2.0, 6.6), (0.5, 2.2, 3), ease(u / 3.4), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_GOLD, {}

PIL = (-2.6, 1.33, -3.2)
def bed_milo(o, face):
    root = T(-2.6, 1.15, -0.35) @ RX(-math.pi / 2)
    character(o, 'milo', root, {'face': face})
    box(o, T(-2.6, 1.55, -0.55), 1.35, 0.18, 1.2, C('#FF7A2C'), 0.15, 0.3)

def tiny_mayor_pos(t):
    if t < 76.48: return (-1.8, 1.07, -3.2), 0.0
    k = ease((t - 76.48) / 0.8)
    return (-1.8 - 0.8 * k, 1.07 + 0.26 * k + 0.25 * math.sin(k * math.pi), -3.2), k

def s22(t):  # that night, climbed onto my pillow 75.04-78.12
    o = []; set_bedroom(o)
    u = t - 75.04
    bed_milo(o, BLUSH if t < 76.4 else SCARED)
    p, k = tiny_mayor_pos(t)
    mayor(o, T(*p) @ RY(-0.6 + 0.6 * k), 0.16, {**(walk(u, 10, 0.5) if 0 < k < 1 else idle(u)), 'face': SMUG}, drop=1.0)
    c = cam((-0.4, 2.5, -1.0), (-2.3, 1.3, -2.9), (-1.1, 2.0, -1.7), (-2.4, 1.38, -3.0), ease(u / 3.1), fov=46, t=t, sway=0.3)
    return o, c, env_mix(ENV_NIGHT, ENV_ROOM, 0.2), {'vig': 1.3}

def s23(t):  # jellybean mayor whispers 78.12-83.86
    o = []; set_bedroom(o)
    u = t - 78.12
    bed_milo(o, SCARED)
    pt = ramp(t, 81.3, 81.6)
    mayor(o, T(PIL[0], PIL[1], PIL[2]) @ RY(math.pi / 2), 0.16, {**idle(u), 'face': SMUG, 'aR': -1.6 * pt, 'sR': 0.1, 'nod': -0.1}, drop=1.0)
    c = cam((-1.1, 1.45, -2.9), (-2.6, 1.62, -3.2), (-1.45, 1.42, -3.0), (-2.6, 1.64, -3.2), ease(u / 5.7), fov=46, t=t, sway=0.12, roll=0.05)
    return o, c, env_mix(ENV_NIGHT, ENV_ROOM, 0.2), {'vig': 1.4}

def s24(t):  # end card 83.86-87.16
    o = []; set_street(o)
    u = t - 83.86
    character(o, 'milo', T(-0.8, 0.1, 3), {**idle(u), 'face': GRIN, 'aR': -2.6 + 0.4 * math.sin(u * 9), 'sR': 0.5})
    hamster(o, T(0.9, 0.1, 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(u * 9), 'bounce': abs(math.sin(u * 5)) * 0.25})
    mayor(o, T(0.15, 0.1, 3.9) @ RY(-0.3), 0.16, {**walk(u, 12, 0.5), 'face': ANGRY, 'aR': -2.5 + 0.5 * math.sin(u * 14)}, drop=1.0, red=1.0)
    c = cam((0, 2.6, 10.5), (0, 2.9, 3), (0, 2.6, 9.5), (0, 2.9, 3), ease(u / 3.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

SCENES = [
    (0.0, 4.88, s01), (4.88, 8.12, s02), (8.12, 12.36, s03), (12.36, 17.64, s04), (17.64, 21.56, s05),
    (21.56, 25.64, s06), (25.64, 28.36, s07), (28.36, 31.6, s08), (31.6, 34.84, s09), (34.84, 40.44, s10),
    (40.44, 42.44, s11), (42.44, 47.42, s12), (47.42, 49.4, s13), (49.4, 53.28, s14), (53.28, 56.68, s15),
    (56.68, 58.64, s16), (58.64, 59.74, s17), (59.74, 61.72, s18), (61.72, 66.2, s19), (66.2, 71.6, s20),
    (71.6, 75.04, s21), (75.04, 78.12, s22), (78.12, 83.86, s23), (83.86, 87.16, s24),
]
TOTAL = 87.16
CATCHPHRASE = ['Shrinky', 'dinky!']  # exact WORDS tokens of the sidekick catchphrase (big yellow captions)
EPISODE = 3
