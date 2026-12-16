import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
from faces import *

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

def dance(t, k=1.0):
    b = t * 9.4
    return dict(aL=-1.2 - math.sin(b) * 1.0 * k, aR=-1.2 + math.sin(b) * 1.0 * k, sL=0.5 + 0.4 * math.sin(b * 0.5), sR=0.5 + 0.4 * math.cos(b * 0.5),
                lL=math.sin(b) * 0.35 * k, lR=-math.sin(b) * 0.35 * k, bounce=abs(math.sin(b)) * 0.25 * k,
                tilt=math.sin(b * 0.5) * 0.25 * k, roll=math.sin(b * 0.5) * 0.12 * k, face=GRIN)

def song(objs, center, col, t, k=1.0, n=3, r=0.9, seed=0, emis=1.4):
    if k <= 0.01: return
    for i in range(n):
        a = t * 1.4 + i * 2 * math.pi / n + seed
        y = center[1] + 0.25 * math.sin(t * 2.3 + i * 1.7)
        M = T(center[0] + math.cos(a) * r, y, center[2] + math.sin(a) * r * 0.6) @ RY(math.sin(t + i) * 0.5) @ S(0.75 * k)
        note(objs, M, col, emis)

def notes_pos(center, t, n=3, r=0.9, seed=0):
    out = []
    for i in range(n):
        a = t * 1.4 + i * 2 * math.pi / n + seed
        out.append((center[0] + math.cos(a) * r, center[1] + 0.25 * math.sin(t * 2.3 + i * 1.7), center[2] + math.sin(a) * r * 0.6))
    return out

def sucked(objs, center, target, col, t, t0, t1, n=3, seed=0):
    """notes fly from orbit around center to target between t0..t1 (staggered)"""
    pts = notes_pos(center, t, n, seed=seed)
    for i, p in enumerate(pts):
        a = t0 + (t1 - t0) * i / (n + 1); k = eout((t - a) / ((t1 - t0) * 0.55))
        if k >= 0.999: continue
        q = lerp(p, target, k)
        sc = 0.75 * (1 - 0.8 * k)
        M = T(*q) @ RZ(k * 8) @ S(sc)
        note(objs, M, col)

def beam(objs, a, b, w=0.12, col=None, emis=3.0):
    a = np.array(a, 'f4'); b = np.array(b, 'f4'); d = b - a; L = float(np.linalg.norm(d))
    y = d / L
    x = np.cross(y, [0, 0, 1]);
    if np.linalg.norm(x) < 1e-3: x = np.cross(y, [1, 0, 0])
    x /= np.linalg.norm(x); z = np.cross(x, y)
    M = np.eye(4, dtype='f4'); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = (a + b) / 2
    cyl(objs, M @ S(w, L / 2, w), col or C('#C77DFF'), 0.2, emis, shadow=False)
    cyl(objs, M @ S(w * 2.2, L / 2, w * 2.2), col or C('#8E3BEA'), 0.0, 0.8, shadow=False)

YEL = C('#FFC21A'); RED = C('#FF3B4A'); BLU = C('#3FA9FF'); PNK = C('#FF6FB5'); GRN = C('#38E08A'); PUR = C('#6E2BB8')

# ---------------------------------------------------------------- scenes
def s01(t):  # hook 0-4.4
    o = []; set_street(o)
    u = t
    face = HAPPY if t < 1.3 else (SHOCK if t < 2.0 else SAD)
    honk = pulse(t, 1.36, 0.35)
    pz = idle(t); pz.update(face=face)
    if t > 1.36: pz.update(tilt=-0.15 * ramp(t, 1.36, 1.6), aL=-0.2, aR=-0.2)
    if t > 3.3: pz.update(sL=0.25 + 0.5 * ramp(t, 3.3, 3.6), sR=0.25 + 0.5 * ramp(t, 3.3, 3.6), aL=-0.6, aR=-0.6)
    pz['squash'] = 1 - 0.08 * honk
    character(o, 'milo', T(0, 0.1, 3) @ RY(0.1), pz)
    kz = T(1.0 + 0.05 * math.sin(t * 3), 2.95 + 0.08 * math.sin(t * 2.4), 3.3) @ RY(-0.6) @ RZ(0.2 + 0.3 * honk) @ S(0.65 + 0.4 * honk)
    kazoo(o, kz)
    song(o, (0.6, 3.6, 3.0), YEL, t, k=ramp(t, 0.5, 1.0), n=3, r=0.8)
    c = cam((0.3, 2.3, 9.5), (0.2, 2.0, 3), (0.4, 2.4, 7.0), (0.3, 2.1, 3), ease(t / 4.4), fov=40, t=t, shake=0.06 * honk)
    return o, c, ENV_GOLD, {}

TOWNSFOLK = [('kid1', -4.3, 2, YEL), ('kid2', 4.3, -4, PNK), ('adult1', -4.4, -10, GRN), ('adult2', 4.4, 8, BLU), ('kid3', 4.2, -14, RED), ('friend', -4.2, 12, BLU)]

def s02(t):  # rule 4.4-10.12
    o = []; set_street(o)
    u = t - 4.4
    for i, (nm, x, z, col) in enumerate(TOWNSFOLK):
        zz = z + u * (0.9 if x < 0 else -0.9)
        character(o, nm, T(x, 0.1, zz) @ RY(0 if x < 0 else math.pi), {**walk(u + i, 6.5)})
        song(o, (x, 3.6, zz), col, u + i, k=1.0, n=2, r=0.7, seed=i)
    # birthday kid in middle of road with cake
    bx, bz = 0, 4
    k = ramp(t, 6.0, 6.3)
    character(o, 'kid2', T(bx, 0.1, bz), {**idle(u), 'face': GRIN if t > 6.0 else HAPPY, 'aL': -2.6 * k, 'aR': -2.6 * k, 'sL': 0.4, 'sR': 0.4, 'bounce': 0.3 * pulse(t, 6.0, 0.5)})
    cyl(o, T(bx + 1.2, 0.5, bz + 0.6) @ S(0.15, 0.5, 0.15), C('#EEEEEE'))
    cyl(o, T(bx + 1.2, 1.15, bz + 0.6) @ S(0.55, 0.2, 0.55), C('#FF9EC4'), 0.6)
    cyl(o, T(bx + 1.2, 1.38, bz + 0.6) @ S(0.57, 0.04, 0.57), C('#FFFFFF'), 0.6)
    for j in range(2):
        cyl(o, T(bx + 1.05 + j * 0.3, 1.55, bz + 0.6) @ S(0.03, 0.14, 0.03), C('#4F8BFF'), 0.5)
        sph(o, T(bx + 1.05 + j * 0.3, 1.74, bz + 0.6) @ S(0.04, 0.06, 0.04), C('#FFD24A'), 0.2, 3.0, shadow=False)
    if t > 6.9:
        kk = back((t - 6.96) / 0.5)
        song(o, (bx, 3.8, bz), PNK, u, k=kk * 1.3, n=4, r=1.1)
    if t > 6.96: confetti(o, (bx, 3.5, bz), t - 6.96, n=50, seed=8, spread=4)
    c = cam((0, 24, 34), (0, 2, 0), (0.5, 4.2, 12.5), (0, 2.6, 4), eout(u / 4.0), fov=46, t=t, sway=0.5)
    return o, c, ENV_DAY, {}

def s03(t):  # sister / friend 10.12-13.8
    o = []; set_square(o)
    u = t - 10.12
    rk = pulse(t, 11.0, 0.4)
    nod = math.sin(u * 12) * 0.3 if t > 10.95 else 0
    character(o, 'sis', T(-1.8, 0.1, 2) @ RY(0.25), {**idle(u), 'face': GRIN, 'nod': nod, 'aL': -1.0, 'aR': -0.7 + 0.3 * math.sin(u * 12) * (t > 10.95), 'sL': 0.2, 'sR': 0.25, 'squash': 1 + 0.06 * rk})
    guitar(o, T(-1.7, 1.45, 2.5) @ RY(0.25) @ RZ(0.8))
    song(o, (-1.8, 3.7, 2), RED, u, k=1.0 + 0.6 * rk, n=3, r=0.9)
    vk = ramp(t, 12.8, 13.1)
    character(o, 'friend', T(2.0, 0.1, 2) @ RY(-0.25), {**idle(u, 1), 'face': BLUSH if t > 12.8 else HAPPY, 'tilt': 0.25 + 0.08 * math.sin(u * 3), 'aL': -1.3, 'aR': -0.9 + 0.35 * math.sin(u * 5), 'sL': 0.3, 'sR': 0.1, 'roll': 0.06 * math.sin(u * 3)})
    violin(o, T(1.55, 2.25, 2.5) @ RY(-0.3) @ RZ(-0.9))
    song(o, (2.0, 3.7, 2), BLU, u + 1, k=0.8 + 0.6 * vk, n=3, r=0.9, seed=1)
    k = ease((u - 0.2) / 3.0)
    c = cam((-2.6, 2.6, 8.0), (-1.6, 2.4, 2), (2.6, 2.6, 8.0), (1.8, 2.4, 2), k, fov=42, t=t)
    return o, c, ENV_DAY, {}

def s04(t):  # sad kazoo 13.8-17.24
    o = []; set_street(o)
    u = t - 13.8
    pz = idle(u); pz.update(face=HAPPY if t < 14.6 else (NEUTRAL if t < 16.1 else SAD))
    if 14.0 < t < 14.9: pz.update(aR=-1.0, sR=-0.4)  # points at himself
    if t > 16.1: pz.update(tilt=-0.18, nod=0.15)
    character(o, 'milo', T(0, 0.1, 3), pz)
    kd = ramp(t, 15.0, 16.16)
    droop = pulse(t, 16.3, 0.9)
    kazoo(o, T(0.55, 4.6 - 1.85 * kd, 3.8) @ RZ(-0.2 - 0.5 * droop) @ S(0.8))
    if t > 16.16:
        sc = 0.5 * (1 - ramp(t, 16.6, 17.2))
        note(o, T(0.9, 3.0 - (t - 16.16) * 0.8, 3.9) @ RZ(0.6) @ S(max(sc, 0.01)), YEL)
    c = cam((0.2, 2.45, 7.4), (0.1, 2.05, 3), (0.2, 2.4, 6.2), (0.15, 2.05, 3), ease(u / 3.4), fov=40, t=t)
    return o, c, ENV_DAY, {'sat': 1.08 - 0.3 * ramp(t, 16.1, 16.6)}

def s05(t):  # Noodle 17.24-20.36
    o = []; set_street(o)
    u = t - 17.24
    jk = ramp(t, 17.6, 18.1)
    shout = t > 19.2
    pz = idle(u); pz.update(face=SAD if t < 18.2 else (SHOCK if shout else HAPPY), yaw=0.35 * ramp(t, 17.8, 18.3))
    H = character(o, 'milo', T(0, 0.1, 3), pz)
    # hamster hops from ground to right shoulder
    gp = (1.4, 0.1, 3.5); sp = (0.55, 2.0 + 0.92 * 0, 3.05)
    sh = (0.62, 2.02, 3.05)
    pos = lerp(gp, sh, jk); pos = (pos[0], pos[1] + math.sin(jk * math.pi) * 1.0, pos[2])
    hp = pulse(t, 19.25, 0.7)
    hamster(o, T(*pos) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.0, 'bounce': 0.25 * hp, 'squash': 1 + 0.15 * hp})
    if shout:
        song(o, (0.6, 3.4, 3.1), YEL, u, k=back((t - 19.25) / 0.4) * 1.1, n=4, r=0.9)
    c = cam((1.4, 2.0, 8.2), (0.4, 2.0, 3), (1.0, 1.8, 6.6), (0.5, 2.1, 3), ease(u / 3.1), fov=42, t=t, shake=0.08 * hp)
    return o, c, ENV_DAY, {}

def s06(t):  # classroom 20.36-24.6
    o = []; set_classroom(o)
    u = t - 20.36
    turn = ramp(t, 23.55, 23.8)
    character(o, 'teacher', T(-0.6, 0, -4.4) @ RY(math.pi * (1 - turn)), {**idle(u), 'aR': -1.6 * (1 - turn), 'sR': 0.2, 'face': TEACHER})
    for i, (x, z, nm) in enumerate([(-3.2, 0.4, 'kid1'), (-0.2, 0.4, 'kid2'), (-3.2, 3.0, 'kid3'), (2.8, 3.0, 'friend')]):
        character(o, nm, T(x, -0.35, z), {'lL': -1.5, 'lR': -1.5, 'face': SHOCK if t > 23.6 else HAPPY, 'yaw': 0.7 * ramp(t, 23.6, 23.9), 'aL': -0.6, 'aR': -0.6})
    # milo tiptoe from right to left along front
    k = cl((t - 20.5) / 3.0)
    x = 5.2 - 4.4 * k if t < 23.5 else 0.8
    frozen = t > 23.52
    w = walk(u, 9.0, 0.35) if not frozen else {'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}
    honk = pulse(t, 23.52, 0.35)
    character(o, 'milo', T(x, 0, -2.6) @ RY(-math.pi / 2 if not frozen else -0.2), {**w, 'lean': 0.35 if not frozen else 0, 'face': SHOCK if frozen else DETER, 'bounce': 0.25 * honk})
    kazoo(o, T(x + 0.6, 3.1, -2.6) @ RZ(0.3 * honk) @ S(0.7 + 0.6 * honk))
    if frozen: song(o, (x, 3.6, -2.6), YEL, u, k=back((t - 23.52) / 0.4), n=4, r=1.0)
    c = cam((8.5, 5.2, 9.5), (1.0, 1.6, -2.5), (7.0, 4.4, 7.5), (1.0, 1.8, -2.8), ease(u / 4.2), fov=44, t=t, shake=0.05 * honk)
    return o, c, ENV_ROOM, {}

def s07(t):  # hide & seek 24.6-28.68
    o = []; set_park(o)
    u = t - 24.6
    found = t > 27.84
    honk = pulse(t, 27.84, 0.35)
    pk = 0.0 if not found else back((t - 27.84) / 0.35)
    character(o, 'milo', T(-1.5, -1.1 + 1.0 * pk, -0.8), {'face': SHOCK if found else DETER, 'lL': -1.4, 'lR': -1.4, 'aL': -2.6 * pk, 'aR': -2.6 * pk, 'sL': 0.3, 'sR': 0.3})
    kazoo(o, T(-0.6, 2.0 + 1.0 * pk, 0.0) @ RZ(0.4 * honk) @ S(0.8 + 0.6 * honk)) if found else None
    if found: song(o, (-1.5, 3.4, -0.5), YEL, u, k=pk, n=4, r=1.1)
    # seeker counting against tree then turns and points
    turn = ramp(t, 27.95, 28.2)
    character(o, 'kid3', T(4.2, 0, -5.0) @ RY(math.pi * 0.8 * (1 - turn) - 0.75 * turn), {'aL': -2.5 * (1 - turn), 'aR': -2.5 * (1 - turn) - 1.5 * turn, 'sL': -0.3, 'sR': -0.3 * (1 - turn), 'face': SMUG if turn > 0.5 else NEUTRAL, 'nod': 0.3 * (1 - turn)})
    zoom = ramp(t, 27.9, 28.15)
    c = cam((1.5, 3.4, 10.5), (0.5, 1.4, -1.5), (0.0, 2.2, 6.0), (-1.2, 1.8, -0.8), 0.15 * ease(u / 3.2) + 0.85 * zoom, fov=44, t=t, shake=0.05 * honk)
    return o, c, ENV_DAY, {}

def cone_icecream(o, M, scoop=True):
    cone(o, M @ RX(math.pi) @ S(0.16, 0.42, 0.16), C('#E0A050'), 0.3)
    if scoop: sph(o, M @ T(0, 0.08, 0) @ S(0.2), C('#FF9EC4'), 0.6)

def s08(t):  # crush walks by 28.68-32.04
    o = []; set_street(o)
    u = t - 28.68
    xk = cl(u / 1.8)
    cx = -4.0 + 3.1 * eout(xk)
    stopped = u > 1.8
    cp = walk(u, 7.0) if not stopped else idle(u)
    cp = {**cp, 'face': GIRL, 'yaw': 0.5 if stopped else 0.0, 'aR': -1.2}
    character(o, 'crush', T(cx, 0.1, 3.2) @ RY(math.pi / 2 if not stopped else 0.35), cp)
    hand = T(cx, 0.1, 3.2) @ RY(math.pi / 2 if not stopped else 0.35)
    cone_icecream(o, hand @ T(0.75, 1.95, 0.9) @ RX(-0.2))
    hi = t > 31.16
    squeak = pulse(t, 31.16, 0.5)
    mp = idle(u, 1)
    mp.update(face=BLUSH if not hi else SHOCK, aR=-2.6 + 0.4 * math.sin(u * 10) if t < 31.1 else -0.3, sR=0.5 if t < 31.1 else 0.1, squash=1 + 0.15 * squeak)
    character(o, 'milo', T(1.1, 0.1, 3.0) @ RY(-0.5), mp)
    if hi:
        kazoo(o, T(1.9, 3.1 + 0.5 * squeak, 3.4) @ RZ(0.9) @ S(0.7 + 0.4 * squeak))
        for i in range(3):
            note(o, T(1.3 + i * 0.4, 3.6 + (t - 31.16) * 3.5 + i * 0.5, 3.0) @ S(0.55), YEL)
    c = cam((0.3, 2.4, 12.5), (0.1, 1.8, 3), (0.2, 2.3, 10.5), (0.1, 1.9, 3), ease(u / 3.3), fov=42, t=t, shake=0.05 * squeak)
    return o, c, ENV_GOLD, {}

def s09(t):  # she laughs, drops ice cream 32.04-34.76
    o = []; set_street(o)
    u = t - 32.04
    shk = math.sin(u * 22) * 0.06
    root = T(-1.0, 0.1, 3.2) @ RY(0.35)
    character(o, 'crush', root, {'face': GIRLLAUGH, 'lean': 0.15 + shk, 'tilt': shk * 2, 'aL': -1.0, 'aR': -0.9, 'sL': 0.3, 'squash': 1 + 0.02 * math.sin(u * 22)})
    hand = root @ T(0.75, 1.95, 0.9)
    drop = t > 33.36
    cone_icecream(o, hand @ RX(-0.2) @ RZ(0.6 if drop else 0), scoop=not drop)
    if drop:
        hp = np.array(hand[:3, 3]); d = t - 33.36
        y = hp[1] + 0.08 - 4.9 * d * d * 1.3
        if y > 0.2:
            sph(o, T(hp[0] + d * 0.3, y, hp[2]) @ S(0.2), C('#FF9EC4'), 0.6)
        else:
            sk = eout((d - 0.35) / 0.15)
            sph(o, T(hp[0] + 0.12, 0.12, hp[2]) @ S(0.2 + 0.25 * sk, 0.2 - 0.14 * sk, 0.2 + 0.25 * sk), C('#FF9EC4'), 0.6)
    tilt = ramp(t, 33.4, 34.1)
    c = cam((0.2, 2.6, 7.6), (-0.8, 2.2, 3.2), (0.4, 1.9, 7.4), (-0.4, 1.0, 3.4), tilt, fov=40, t=t)
    return o, c, ENV_GOLD, {}

def s10(t):  # Noodle screams 34.76-36.9
    o = []; set_street(o)
    u = t - 34.76
    shout = t > 35.7
    hp = pulse(t, 35.75, 0.8)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': SAD})
    hamster(o, T(0, 3.22, 3.0) @ S(0.95), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3, 'bounce': 0.3 * hp, 'squash': 1 + 0.2 * hp})
    if shout: song(o, (0, 4.3, 3.0), YEL, u, k=back((t - 35.75) / 0.4), n=5, r=1.1)
    zk = ramp(t, 35.6, 35.85)
    c = cam((0.3, 3.3, 8.6), (0, 3.0, 3), (0.1, 3.6, 6.8), (0, 3.45, 3), zk, fov=40, t=t, shake=0.12 * hp)
    return o, c, ENV_DAY, {}

def env_mix(a, b, k):
    out = {}
    for key in a:
        va, vb = a[key], b.get(key, a[key])
        if isinstance(va, tuple): out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else: out[key] = va + (vb - va) * k
    return out

def s11(t):  # town goes quiet 36.9-39.85
    o = []; set_street(o, quiet=t > 38.6)
    u = t - 36.9
    q = ramp(t, 37.5, 38.9)
    for i, (nm, x, z, col) in enumerate(TOWNSFOLK):
        wk = 1 - q
        zz = z + (u if t < 38.9 else 2.0) * 0.9 * (1 if x < 0 else -1) * 1
        p = walk(u + i, 6.5, 0.55 * wk)
        p.update(face=SHOCK if q > 0.5 else HAPPY, yaw=0.6 * q * (1 if x < 0 else -1))
        character(o, nm, T(x, 0.1, zz) @ RY(0 if x < 0 else math.pi), p)
        song(o, (x, 3.6, zz), col, u + i, k=1 - q, n=2, r=0.7, seed=i)
    character(o, 'milo', T(0, 0.1, 6), {**idle(u), 'face': SHOCK if q > 0.5 else HAPPY, 'yaw': 0.3 * math.sin(u * 2) * q})
    c = cam((0, 9, 22), (0, 2, 2), (0, 7.5, 18), (0, 2, 2), ease(u / 3), fov=44, t=t)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, q), {'sat': 1.08 - 0.45 * q}

MACH_Z = -3.0
def machine_and_mayor(o, t, z=MACH_Z, yaw=0.0, shake=0.0, glow=0.6, mface=SMUG, mpose=None, kazoo_in=False):
    M = T(0, 0, z) @ RY(yaw)
    mute_machine(o, M, shake=shake, glow=glow, t=t, kazoo_in=kazoo_in)
    mp = {'lL': -1.4, 'lR': -1.4, 'face': mface, 'aL': -0.3, 'aR': -0.3}
    if mpose: mp.update(mpose)
    character(o, 'mayor', M @ T(0, 2.0, -0.65), mp)
    return M

def funnel_mouth(M):
    p = M @ np.array([0, 2.2, 1.6 + 1.5, 1], 'f4')
    return tuple(p[:3])

def s12(t):  # Mayor rolls in, LOW ANGLE 39.85-43.6
    o = []; set_square(o, gloom=True)
    u = t - 39.85
    arrive = eout((t - 40.0) / 2.9)
    z = -16 + (MACH_Z + 16) * arrive
    stop = pulse(t, 42.96, 0.35)
    machine_and_mayor(o, t, z=z, shake=0.06 if t < 42.9 else 0.15 * stop, glow=0.6 + 2.0 * stop, mface=SMUG, mpose={'aR': -0.6 * stop, 'bounce': 0.15 * stop})
    c = cam((1.2, 0.45, 9.0), (0, 3.4, -4), (0.6, 0.35, 7.2), (0, 3.8, -4), ease(u / 3.7), fov=48, t=t, shake=0.1 * stop)
    return o, c, ENV_GLOOM, {}

def s13(t):  # villain line 43.6-47.6
    o = []; set_square(o, gloom=True)
    u = t - 43.6
    pt = ramp(t, 44.4, 44.7)
    sil = ramp(t, 46.6, 47.2)
    machine_and_mayor(o, t, glow=0.6 + 1.5 * sil + 0.3 * math.sin(u * 6), mface=SMUG if t < 46.5 else ANGRY,
                      mpose={'aR': -1.5 * pt, 'sR': 0.1, 'aL': -0.3, 'tilt': 0.08 * math.sin(u * 2)})
    c = cam((2.2, 1.3, 6.5), (0.1, 4.9, -3.6), (1.5, 1.5, 5.0), (0.1, 5.0, -3.6), ease(u / 4), fov=44, t=t, roll=0.06)
    return o, c, ENV_GLOOM, {'expo': 1.0 - 0.3 * sil, 'sat': 1.0 - 0.3 * sil, 'vig': 0.9 + 0.8 * sil}

SIS_P = (-2.6, 0.1, 5.0); FRI_P = (2.6, 0.1, 5.0)
def s14(t):  # zap 47.6-53.0
    o = []; set_square(o, gloom=True)
    u = t - 47.6
    M = machine_and_mayor(o, t, glow=0.8 + 0.5 * math.sin(u * 8), mface=SMUG, mpose={'aR': -1.4, 'sR': 0.1})
    fm = funnel_mouth(M)
    sgone = t > 49.96; fgone = t > 52.12
    character(o, 'sis', T(*SIS_P) @ RY(-2.6), {**idle(u), 'face': SAD if sgone else SHOCK, 'aL': -2.4 * (not sgone), 'sL': 0.3})
    character(o, 'friend', T(*FRI_P) @ RY(2.6), {**idle(u, 1), 'face': SAD if fgone else (SHOCK if t > 50.7 else HAPPY), 'aR': -2.4 * (t > 50.7 and not fgone)})
    sc = (SIS_P[0], 3.7, SIS_P[2]); fc = (FRI_P[0], 3.7, FRI_P[2])
    if t < 47.76: song(o, sc, RED, u, n=3)
    else: sucked(o, sc, fm, RED, t, 47.9, 49.9, n=3)
    if t < 50.8: song(o, fc, BLU, u + 1, n=3, seed=1)
    else: sucked(o, fc, fm, BLU, t, 50.85, 52.1, n=3, seed=1)
    flash = 0.0
    if 47.76 < t < 49.9:
        beam(o, fm, (sc[0], sc[1] - 0.5, sc[2]), w=0.08 + 0.03 * math.sin(u * 40)); flash = 0.35 * pulse(t, 47.76, 0.25)
    if 50.8 < t < 52.1:
        beam(o, fm, (fc[0], fc[1] - 0.5, fc[2]), w=0.08 + 0.03 * math.sin(u * 40)); flash = 0.3 * pulse(t, 50.8, 0.25)
    k = ease(u / 5.4)
    c = cam((-1.0, 4.2, 15.5), (0, 2.6, 1), (1.0, 3.8, 13.5), (0, 2.6, 1), k, fov=46, t=t, shake=0.08 * (pulse(t, 47.76, 0.4) + pulse(t, 50.8, 0.4)))
    return o, c, ENV_GLOOM, {'flash': flash}

def s15(t):  # every song stolen 53.0-55.64
    o = []; set_square(o, gloom=True)
    u = t - 53.0
    M = machine_and_mayor(o, t, glow=1.0 + 0.6 * math.sin(u * 10), mface=GRIN if False else SMUG, mpose={'aL': -2.5, 'aR': -2.5, 'sL': 0.4, 'sR': 0.4})
    fm = funnel_mouth(M)
    rnd = random.Random(5)
    cols = [RED, BLU, PNK, GRN, YEL, C('#FF8A3D')]
    for i in range(40):
        a = rnd.random() * 6.28; r = 12 + rnd.random() * 14
        start = (math.cos(a) * r, 2 + rnd.random() * 8, math.sin(a) * r * 0.8 - 4)
        t0 = 53.0 + rnd.random() * 1.6; dur = 0.9 + rnd.random() * 0.5
        k = (t - t0) / dur
        if k < 0: k = 0
        if k >= 1: continue
        kk = k * k
        p = lerp(start, fm, kk)
        p = (p[0] + math.sin(k * 6 + i) * 0.8 * (1 - k), p[1], p[2])
        note(o, T(*p) @ RZ(k * 6 + i) @ S(0.8 * (1 - 0.7 * kk)), cols[i % 6])
    burp = pulse(t, 54.64, 0.4)
    c = cam((0, 20, 16), (0, 1, -3), (0, 17, 13), (0, 1, -3), ease(u / 2.6), fov=48, t=t, shake=0.08 * burp)
    return o, c, ENV_GLOOM, {'flash': 0.25 * burp}

MILO_P = (0.0, 0.1, 6.0)
def s16(t):  # aimed at me, choking 55.64-59.4
    o = []; set_square(o, gloom=True)
    u = t - 55.64
    choke = ramp(t, 58.0, 58.6)
    M = machine_and_mayor(o, t, shake=0.05 + 0.3 * choke, glow=0.8 + 1.2 * choke * (0.5 + 0.5 * math.sin(u * 30)),
                          mface=SMUG if t < 58.4 else VSHOCK, mpose={'aR': -1.5 * (t < 58.4), 'sR': 0.1})
    fm = funnel_mouth(M)
    character(o, 'milo', T(*MILO_P) @ RY(math.pi), {**idle(u), 'face': SHOCK, 'aL': -0.4, 'aR': -0.4})
    hamster(o, T(MILO_P[0], 3.43, MILO_P[2]) @ RY(math.pi) @ S(0.9), {'face': HAM})
    kz = (MILO_P[0] + 0.9, 3.0, MILO_P[2] - 0.3)
    if t > 56.8:
        beam(o, fm, kz, w=0.09 + 0.03 * math.sin(u * 40))
        k = ease((t - 56.9) / 1.2)
        kp = lerp(kz, (fm[0], fm[1], fm[2] + 0.3), k * 0.85)
        kazoo(o, T(*kp) @ RY(math.pi / 2 + 0.3) @ RZ(u * 4 * (1 - k)) @ S(0.8 + 0.8 * k))
    else:
        kazoo(o, T(*kz) @ RZ(0.3) @ S(0.8))
    if choke > 0:
        rnd = random.Random(int(t * 10))
        for i in range(6):
            sph(o, T(fm[0] + rnd.uniform(-1.5, 1.5), fm[1] + rnd.uniform(0, 2) + (t - 58) * 1.5, fm[2] + rnd.uniform(-1, 0)) @ S(0.3 + rnd.random() * 0.4), C('#9A9AA8'), 0.1, 0.1, shadow=False)
    # low angle behind Milo
    c = cam((1.6, 0.6, 10.5), (0, 3.4, -2), (1.2, 0.5, 9.6), (0, 3.6, -2), ease(u / 3.8), fov=48, t=t, shake=0.12 * choke)
    return o, c, ENV_GLOOM, {}

def s17(t):  # kazoo stuck 59.4-62.25
    o = []; set_square(o, gloom=True)
    u = t - 59.4
    honk = pulse(t, 61.28, 0.4)
    M = machine_and_mayor(o, t, shake=0.18 + 0.2 * honk, glow=1.0 + 2 * honk, mface=VSHOCK, mpose={'aL': -2.4, 'aR': -2.4, 'sL': 0.3, 'sR': 0.3}, kazoo_in=True)
    fm = funnel_mouth(M)
    if t > 61.28:
        for i in range(4):
            note(o, T(fm[0] - 1 + i * 0.7, fm[1] + 1 + (t - 61.28) * 3, fm[2] + 1) @ S(0.6 * back((t - 61.28) / 0.3)), YEL)
    c = cam((2.5, 2.6, 7.5), (0, 2.6, 1.0), (1.6, 2.4, 5.6), (0, 2.4, 1.0), ease(u / 2.85), fov=44, t=t, shake=0.08 + 0.1 * honk)
    return o, c, ENV_GLOOM, {}

def s18(t):  # I danced 62.25-66.58
    o = []; set_square(o, gloom=True)
    u = t - 62.25
    dk = ramp(t, 65.6, 65.8)
    M = machine_and_mayor(o, t, shake=0.2, glow=1.2, mface=VSHOCK, kazoo_in=True)
    p = idle(u)
    p.update(face=DETER, nod=-0.1)
    if t > 64.4 and t < 65.6: p.update(aL=-0.3, aR=-0.3, squash=1 + 0.06 * ramp(t, 64.4, 65.0))  # deep breath
    if dk > 0: p = dance(u, dk)
    character(o, 'milo', T(*MILO_P) @ RY(math.pi + 0.3 * math.sin(u * 2) * dk), p)
    hamster(o, T(-1.5, 0.1, MILO_P[2] + 0.5) @ RY(math.pi), {'face': HAM, 'bounce': abs(math.sin(u * 9.4)) * 0.3 * dk})
    song(o, (0, 3.9, MILO_P[2]), YEL, u, k=0.4 + 0.9 * dk, n=3 + int(3 * dk), r=1.2)
    a = 0.12 + 0.3 * ease(u / 4.3)
    c = cam((math.sin(a) * 4.6 + 0.6, 2.2, MILO_P[2] - math.cos(a) * 4.6), (0, 1.8, MILO_P[2]), (math.sin(a) * 4.6 + 0.6, 2.2, MILO_P[2] - math.cos(a) * 4.6), (0, 1.8, MILO_P[2]), 1.0, fov=46, t=t)
    env = env_mix(ENV_GLOOM, ENV_GOLD, ramp(t, 65.6, 66.4))
    return o, c, env, {'flash': 0.2 * pulse(t, 65.64, 0.3)}

def s19(t):  # Noodle on top 66.58-69.62
    o = []; set_square(o)
    u = t - 66.58
    M = machine_and_mayor(o, t, shake=0.25, glow=1.5, mface=VSHOCK, kazoo_in=True, mpose={'yaw': 0.6, 'aL': -2.0})
    cb = ramp(t, 66.7, 67.6)
    top = M @ np.array([0.95, 2.82, 0.95, 1], 'f4')
    start = (1.8, 0.1, 1.0)
    pos = lerp(start, tuple(top[:3]), cb)
    pos = (pos[0], pos[1] + math.sin(cb * math.pi) * 1.2, pos[2])
    shout = t > 68.45
    hp = pulse(t, 68.5, 1.0)
    hamster(o, T(*pos) @ RY(0.2) @ S(1.1), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.5 * math.sin(u * 20), 'bounce': 0.3 * hp, 'squash': 1 + 0.15 * hp})
    if shout: song(o, (pos[0], pos[1] + 1.2, pos[2]), YEL, u, k=back((t - 68.5) / 0.4) * 1.2, n=5, r=1.2)
    c = cam((5.2, 1.0, 6.0), (0.8, 3.6, -2.2), (4.0, 1.1, 4.2), (0.9, 3.8, -2.2), ease(u / 3.0), fov=48, t=t, shake=0.05 + 0.12 * hp)
    return o, c, env_mix(ENV_GLOOM, ENV_GOLD, 0.5), {}

def s20(t):  # louder... exploded 69.62-74.78
    o = []; set_square(o)
    u = t - 69.62
    boom = t > 72.8
    grow = ramp(t, 69.7, 72.8)
    if not boom:
        M = machine_and_mayor(o, t, shake=0.15 + 0.5 * grow, glow=1 + 4 * grow, mface=VSHOCK, kazoo_in=True,
                              mpose={'aL': -2.4, 'aR': -2.4, 'sL': 0.4, 'sR': 0.4})
        fm = funnel_mouth(M)
        for i in range(int(3 + 8 * grow)):
            a = u * 3 + i * 0.8
            note(o, T(math.cos(a) * (3 + i * 0.2), 2 + (i % 4) * 0.9, MACH_Z + math.sin(a) * 2.5) @ S(0.7), YEL)
    else:
        d = t - 72.8
        confetti(o, (0, 2.5, MACH_Z), d, n=170, seed=11, spread=11)
        # mayor flying away
        character(o, 'mayor', T(-d * 4, 4 + d * 9 - 4.9 * d * d, MACH_Z - d * 3) @ RZ(d * 7) @ RX(d * 3), {'face': VSHOCK, 'aL': -2.6, 'aR': -2.6, 'sL': 0.6, 'sR': 0.6, 'lL': 0.6, 'lR': -0.6})
        for i in range(6):
            note(o, T(math.cos(i) * (2 + d * 6), 2.5 + d * 5 + i * 0.3, MACH_Z + math.sin(i) * (2 + d * 6)) @ S(0.8), [RED, BLU, PNK, GRN, YEL, C('#FF8A3D')][i])
    character(o, 'milo', T(*MILO_P) @ RY(math.pi), dance(u, 1.0) if not boom else {'face': GRIN, 'aL': -2.6, 'aR': -2.6, 'sL': 0.4, 'sR': 0.4, 'bounce': 0.4 * abs(math.sin((t - 72.8) * 5))})
    hamster(o, T(-1.5, 0.1, MILO_P[2] + 0.5) @ RY(math.pi), {'face': HAMSHOUT, 'arms': 1.0})
    flash = 0.95 * pulse(t, 72.8, 0.35) + 0.08 * grow * (0.5 + 0.5 * math.sin(u * 20))
    sh = 0.05 + 0.2 * grow if not boom else 0.4 * max(0, 1 - (t - 72.8) * 1.5)
    c = cam((0, 3.2, 17), (0, 3.0, -1), (0, 3.6, 15), (0, 3.4, -1), ease(u / 5.1), fov=48, t=t, shake=sh)
    env = env_mix(ENV_GOLD, ENV_DAY, 0.3) if boom else env_mix(ENV_GLOOM, ENV_GOLD, 0.5 + 0.5 * grow)
    return o, c, env, {'flash': flash}

def s21(t):  # songs fly home, town cheers 74.78-78.15
    o = []; set_square(o)
    u = t - 74.78
    people = [('sis', -3.0, 4.0, RED), ('friend', 3.0, 4.0, BLU), ('kid1', -5.5, 1.5, PNK), ('kid2', 5.5, 1.5, GRN), ('adult1', -1.6, 1.0, C('#FF8A3D')), ('adult2', 1.6, 1.0, C('#B45CFF')), ('teacher', -7.5, -1.0, BLU), ('kid3', 7.5, -1.0, RED)]
    ch = t > 77.3
    for i, (nm, x, z, col) in enumerate(people):
        jump = abs(math.sin((t - 77.3) * 7 + i)) * 0.6 if ch else 0
        character(o, nm, T(x, 0.1, z) @ RY(-x * 0.06), {**idle(u, i), 'face': GRIN, 'aL': -2.7 if ch else -0.2, 'aR': -2.7 if ch else -0.2, 'sL': 0.3, 'sR': 0.3, 'bounce': jump})
        arrive = eout((t - 75.1 - i * 0.12) / 1.0)
        if arrive > 0:
            src = (0, 12, -8)
            for j in range(2):
                tgtp = notes_pos((x, 3.8, z), u + i, 2, 0.7, i)[j]
                p = lerp(src, tgtp, arrive)
                note(o, T(*p) @ S(0.7), col)
    character(o, 'milo', T(0, 0.1, 5.5), {**idle(u), 'face': GRIN, 'aL': -2.7 if ch else 0, 'aR': -2.7 if ch else 0, 'sL': 0.3, 'sR': 0.3, 'bounce': abs(math.sin((t - 77.3) * 7)) * 0.6 if ch else 0})
    hamster(o, T(0, 3.43 + (abs(math.sin((t - 77.3) * 7)) * 0.6 if ch else 0), 5.5) @ S(0.9), {'face': HAMSHOUT if ch else HAM, 'arms': 1.0 if ch else 0})
    song(o, (0, 4.6, 5.5), YEL, u, n=4, r=1.0)
    if ch: confetti(o, (0, 9, 2), t - 77.3, n=90, seed=21, spread=6)
    c = cam((0, 4.5, 17), (0, 2.6, 3), (0, 3.2, 13.5), (0, 2.6, 3), ease(u / 3.4), fov=46, t=t)
    return o, c, ENV_GOLD, {}

def s22(t):  # crush hums 78.15-80.44
    o = []; set_street(o)
    u = t - 78.15
    character(o, 'crush', T(-0.9, 0.1, 3.2) @ RY(0.45), {**idle(u), 'face': BLUSH, 'tilt': 0.15 * math.sin(u * 3), 'aL': -0.2, 'aR': -0.2})
    character(o, 'milo', T(0.9, 0.1, 3.2) @ RY(-0.45), {**idle(u, 2), 'face': BLUSH if t > 79.3 else SHOCK, 'tilt': -0.1})
    for i in range(3):
        ph = (u * 0.8 + i / 3) % 1
        note(o, T(-0.9 + ph * 1.8, 3.4 + ph * 1.2 + 0.2 * math.sin(ph * 9), 3.4) @ S(0.45 * math.sin(ph * math.pi)), YEL)
    hk = pulse(t, 79.36, 0.6)
    for i, s in enumerate((-1, 1)):
        # little hearts as pink spheres pairs
        hy = 4.0 + u * 0.5
        sph(o, T(0.9 + s * 0.14 + 0.3, hy, 3.3) @ S(0.16 * hk), PNK, 0.6, 1.2, shadow=False)
    cone(o, T(1.2, 4.0 + u * 0.5 - 0.05, 3.3) @ RX(math.pi) @ S(0.3 * hk, 0.32 * hk, 0.12 * hk), PNK, 0.6, 1.2, shadow=False)
    c = cam((0, 2.6, 11.5), (0, 2.2, 3), (0, 2.6, 10.0), (0, 2.25, 3), ease(u / 2.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

def bed_milo(o, k_sit, face, t):
    root = T(-2.6, 1.15, -0.35) @ RX(-math.pi / 2 * (1 - k_sit))
    character(o, 'milo', root, {'face': face, 'lL': -math.pi / 2 * k_sit, 'lR': -math.pi / 2 * k_sit, 'aL': -0.3 * k_sit, 'aR': -0.3 * k_sit})
    # blanket
    box(o, T(-2.6, 1.55 - 0.1 * k_sit, -0.55 - 0.6 * k_sit), 1.35, 0.18, 0.9 + 0.3 * (1 - k_sit), C('#FF7A2C'), 0.15, 0.3)

def s23(t):  # night, song stopped 80.44-83.2
    o = []; set_bedroom(o)
    u = t - 80.44
    bed_milo(o, 0.0, BLUSH if t < 82.1 else SHOCK, t)
    fade = 1 - ramp(t, 82.16, 82.7)
    if fade > 0:
        note(o, T(-2.2 + 0.2 * math.sin(u * 2), 3.0 + 0.15 * math.sin(u * 3), -0.9) @ S(0.55 * fade), YEL, 1.4)
    c = cam((1.4, 5.2, 3.2), (-2.4, 1.3, -2.0), (0.6, 4.6, 2.0), (-2.5, 1.3, -2.2), ease(u / 2.8), fov=46, t=t)
    return o, c, ENV_NIGHT, {'vig': 1.4}

def s24(t):  # closet 83.2-87.7
    o = []; set_bedroom(o, closet_open=0.06 + 0.5 * ramp(t, 84.0, 86.4), closet_glow=0.25 + 0.9 * ramp(t, 84.0, 86.6))
    u = t - 83.2
    sit = ramp(t, 83.4, 84.2)
    bed_milo(o, sit, SCARED, t)
    hamster(o, T(-1.9, 1.3, -2.6) @ RY(0.9) @ S(0.7), {'face': SHOCK if False else HAM})
    if t > 86.6:
        k = back((t - 86.7) / 0.6)
        note(o, T(3.0, 2.2 + (t - 86.7) * 0.4, -2.2) @ RY(math.sin(u) * 0.4) @ S(0.75 * k), PUR, 1.0)
    pk = ease((u - 0.3) / 4.2)
    c = cam((-1.0, 3.0, 6.5), (0.6, 1.8, -2.0), (0.8, 2.6, 3.4), (2.6, 2.1, -2.6), pk, fov=48, t=t)
    return o, c, ENV_NIGHT, {'vig': 1.6}

def s25(t):  # end card 87.7-91
    o = []; set_street(o)
    u = t - 87.7
    character(o, 'milo', T(-0.8, 0.1, 3), {**idle(u), 'face': GRIN, 'aR': -2.6 + 0.4 * math.sin(u * 9), 'sR': 0.5})
    hamster(o, T(0.9, 0.1, 3.4), {'face': HAM, 'arms': 0.8 + 0.2 * math.sin(u * 9), 'bounce': abs(math.sin(u * 5)) * 0.25})
    song(o, (-0.8, 3.7, 3), YEL, u, n=3)
    c = cam((0, 2.2, 10), (0, 2.6, 3), (0, 2.2, 9), (0, 2.6, 3), ease(u / 3.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

SCENES = [
    (0.0, 4.4, s01), (4.4, 10.12, s02), (10.12, 13.8, s03), (13.8, 17.24, s04), (17.24, 20.36, s05),
    (20.36, 24.6, s06), (24.6, 28.68, s07), (28.68, 32.04, s08), (32.04, 34.76, s09), (34.76, 36.9, s10),
    (36.9, 39.85, s11), (39.85, 43.6, s12), (43.6, 47.6, s13), (47.6, 53.0, s14), (53.0, 55.64, s15),
    (55.64, 59.4, s16), (59.4, 62.25, s17), (62.25, 66.58, s18), (66.58, 69.62, s19), (69.62, 74.78, s20),
    (74.78, 78.15, s21), (78.15, 80.44, s22), (80.44, 83.2, s23), (83.2, 87.7, s24), (87.7, 91.0, s25),
]
TOTAL = 91.0
CATCHPHRASE = ['Turn', 'it', 'up!']  # exact WORDS tokens of the sidekick catchphrase (big yellow captions)
EPISODE = 1
