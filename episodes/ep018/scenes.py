import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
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

def env_mix(a, b, k):
    out = {}
    for key in a:
        va, vb = a[key], b.get(key, a[key])
        if isinstance(va, tuple): out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        else: out[key] = va + (vb - va) * k
    return out

CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony')
FUR = C('#E9A458'); CREAM = C('#FFF1D6'); PINK = C('#FF6FA8')

def feather(o, M, t, wig=0.0):
    """big fluffy pink plume, hanging down the right side from M (hat band)"""
    for i in range(9):
        u = i / 8
        a = 0.3 + 1.9 * u + 0.25 * math.sin(t * 7 + u * 3) * wig
        p = M @ T(0.38 + 0.55 * math.sin(a) * (1 - 0.2 * u), 0.25 + 0.45 * math.cos(a), 0.05) @ S(0.17 - 0.06 * u, 0.12, 0.1)
        sph(o, p, PINK, 0.3, 0.12)

def human_head(o, Hd, name, face, t=0.0, wig=0.0, nose=False):
    d = CHARS[name]
    box(o, Hd, 0.37, 0.34, 0.34, SKIN, 0.17, 0.55, face=face)
    hs = d['hairstyle']; hc = d['hair']
    if hs == 'braids':   # Milo's player skin (engine/world.py)
        player_head(o, Hd, hc, t, d.get('player'))
    elif hs == 'messy':
        box(o, Hd @ T(0, 0.31, -0.03), 0.4, 0.1, 0.37, hc, 0.08, 0.45)
        for x, z, a in [(-0.25, 0.22, 0.5), (0.0, 0.26, -0.2), (0.24, 0.2, -0.6), (-0.1, -0.1, 0.3), (0.18, -0.05, -0.3)]:
            box(o, Hd @ T(x, 0.4, z) @ RZ(a) @ RX(0.3), 0.13, 0.11, 0.13, hc, 0.06, 0.45)
        box(o, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
    elif hs == 'short':
        box(o, Hd @ T(0, 0.3, -0.03), 0.4, 0.1, 0.37, hc, 0.09, 0.45)
        box(o, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
    elif hs in ('long', 'pony'):
        box(o, Hd @ T(0, 0.31, -0.02), 0.41, 0.11, 0.38, hc, 0.1, 0.5)
        box(o, Hd @ T(0, 0.27, 0.33), 0.38, 0.07, 0.05, hc, 0.04, 0.5)
        if hs == 'long':
            box(o, Hd @ T(0, -0.2, -0.32), 0.42, 0.55, 0.08, hc, 0.08, 0.5)
            for s in (-1, 1): box(o, Hd @ T(s * 0.4, -0.12, 0.0), 0.05, 0.45, 0.3, hc, 0.05, 0.5)
        else:
            box(o, Hd @ T(0, 0.05, -0.34), 0.4, 0.3, 0.06, hc, 0.06, 0.5)
            pz = Hd @ T(0, 0.15, -0.45) @ RX(0.35 + 0.15 * math.sin(t * 6))
            box(o, pz @ T(0, -0.25, 0), 0.13, 0.32, 0.13, hc, 0.12, 0.5)
    elif hs == 'bun':
        box(o, Hd @ T(0, 0.3, -0.03), 0.4, 0.1, 0.37, hc, 0.09, 0.45)
        box(o, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
        sph(o, Hd @ T(0, 0.48, -0.12) @ S(0.18), hc, 0.45)
    if d.get('mayor'):
        cyl(o, Hd @ T(0, 0.38, 0) @ S(0.55, 0.035, 0.55), C('#18181C'), 0.7)
        cyl(o, Hd @ T(0, 0.75, 0) @ S(0.36, 0.36, 0.36), C('#18181C'), 0.7)
        cyl(o, Hd @ T(0, 0.5, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
        feather(o, Hd @ T(0, 0.5, 0), t, wig)
        for s in (-1, 1):
            sph(o, Hd @ T(s * 0.42, 0.0, 0) @ S(0.11, 0.2, 0.2), C('#D7263D'), 0.3)
        arc(o, Hd @ T(0, 0.0, -0.05), 0.46, C('#3A3A3A'))
    if nose:
        sph(o, Hd @ T(0, -0.04, 0.36) @ S(0.075, 0.065, 0.05), C('#FF3B3B'), 0.7, 0.25)

def ham_head(o, Hd, face=HAM, t=0.0):
    H = Hd @ T(0, -0.16, 0) @ S(0.68)
    box(o, H, 0.34, 0.3, 0.3, FUR, 0.22, 0.4, face=face)
    box(o, H @ T(0, -0.25, 0.06), 0.22, 0.06, 0.245, CREAM, 0.05, 0.3)
    for s in (-1, 1):
        sph(o, H @ T(s * 0.24, 0.32, -0.02) @ S(0.13, 0.13, 0.07), FUR, 0.3)
        sph(o, H @ T(s * 0.22, 0.3, 0.02) @ S(0.06, 0.06, 0.03), C('#FF9FB0'), 0.3)
        box(o, H @ T(s * 0.37, 0.05, 0), 0.06, 0.13, 0.12, C('#FF4D8D'), 0.05, 0.8)
    arc(o, H @ T(0, 0.05, 0), 0.4, C('#30303A'))

def draw_head(o, Hd, head, face, t=0.0, wig=0.0, nose=False):
    if head == 'ham': ham_head(o, Hd, HAMSHOUT if face in (VSHOCK, SHOCK, HAMSHOUT) else HAM, t)
    else: human_head(o, Hd, head, face, t, wig, nose)

def person(o, body, head, root, pose=None, t=0.0, wig=0.0, nose=False, head_off=None):
    """character with the body of `body` and the head of `head` ('ham' = hamster head)"""
    d = CHARS[body]; p = pose or {}
    sc = d.get('scale', 1.0)
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    for side, key in ((-1, 'lL'), (1, 'lR')):
        M = R @ T(side * 0.22, 0.92, 0) @ RX(p.get(key, 0.0)) @ T(0, -0.46, 0)
        box(o, M, 0.2, 0.46, 0.22, d['pants'], 0.08, 0.3)
        box(o, M @ T(0, -0.38, 0.03), 0.21, 0.09, 0.25, d['shoes'], 0.07, 0.5)
        if d.get('player'): player_leg(o, M, d['shoes'])
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(o, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, d['shirt'], 0.1, 0.35)
    if d.get('player'): player_torso(o, Tor)
    if d.get('mayor'):
        box(o, Tor @ T(0, 0.55, 0.255), 0.09, 0.32, 0.02, C('#F2F2F2'), 0.02, 0.2)
        box(o, Tor @ T(0, 0.62, 0.28), 0.06, 0.22, 0.02, C('#B3202A'), 0.02, 0.5)
        box(o, Tor @ T(0, 0.08, 0), 0.46, 0.06, 0.27, C('#222226'), 0.03, 0.6)
    if d.get('hood'):
        box(o, Tor @ T(0, 0.96, -0.2), 0.36, 0.12, 0.12, d['shirt'], 0.1, 0.3)
        box(o, Tor @ T(0, 0.3, 0.265), 0.22, 0.1, 0.02, hexc('#E5651E'), 0.03, 0.3)
    for side, ka, ks in ((-1, 'aL', 'sL'), (1, 'aR', 'sR')):
        M = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)) @ T(0, -0.42, 0)
        box(o, M, 0.17, 0.44, 0.19, d['shirt'], 0.08, 0.35)
        box(o, M @ T(0, -0.46, 0), 0.15, 0.12, 0.16, SKIN, 0.08, 0.5)
        if d.get('player') and side == 1: player_wrist(o, M)
    Hd = Tor @ T(0, 0.98, 0) @ RY(p.get('yaw', 0.0)) @ RX(p.get('nod', 0.0)) @ RZ(p.get('tilt', 0.0)) @ T(0, 0.34, 0)
    if head_off is not None: Hd = Hd @ head_off
    draw_head(o, Hd, head, p.get('face', CHARS[head]['face'] if head != 'ham' else HAM), t, wig, nose)
    return Hd

def noodle(o, root, pose=None, head='ham', t=0.0, wig=0.0):
    p = pose or {}
    R = root @ T(0, p.get('bounce', 0), 0) @ S(p.get('scale', 1.0))
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    B = R @ T(0, 0.33, 0)
    if head == 'ham':
        box(o, B, 0.34, 0.3, 0.3, FUR, 0.22, 0.4, face=p.get('face', HAM))
        for s in (-1, 1):
            sph(o, B @ T(s * 0.22, 0.3, -0.02) @ S(0.1, 0.1, 0.06), FUR, 0.3)
            sph(o, B @ T(s * 0.22, 0.3, 0.02) @ S(0.06, 0.06, 0.03), C('#FF9FB0'), 0.3)
            box(o, B @ T(s * 0.37, 0.05, 0), 0.06, 0.13, 0.12, C('#FF4D8D'), 0.05, 0.8)
        arc(o, B @ T(0, 0.05, 0), 0.4, C('#30303A'))
    else:
        box(o, B @ T(0, -0.06, 0), 0.32, 0.24, 0.28, FUR, 0.2, 0.4)
        human_head(o, B @ T(0, 0.18 + 0.34 * 0.62, 0) @ S(0.62), head, p.get('face', ANGRY), t, wig)
    box(o, B @ T(0, -0.25, 0.06), 0.22, 0.06, 0.245, CREAM, 0.05, 0.3)
    for s in (-1, 1):
        aw = p.get('arms', 0.0)
        sph(o, B @ T(s * (0.3 + 0.14 * aw), -0.18 + aw * 0.42, 0.22) @ S(0.075), CREAM, 0.3)
        sph(o, B @ T(s * 0.16, -0.3, 0.12) @ S(0.09, 0.06, 0.11), CREAM, 0.3)
    return B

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

BROWN = C('#B5773E'); GRAYC = C('#9A9AA8'); ORANGE = C('#FF8A1F'); GREEN = C('#35C25A'); GLASS = C('#BFE9FF')
ENV_GYM = env_mix(ENV_ROOM, ENV_DAY, 0.3)
ENV_WIND = env_mix(ENV_GYM, ENV_GLOOM, 0.45)
ENV_WIN = env_mix(ENV_GYM, ENV_GOLD, 0.5)
ENV_BED = env_mix(ENV_ROOM, ENV_NIGHT, 0.25)

def headband(o, Hd):
    box(o, Hd @ T(0, 0.2, 0), 0.39, 0.05, 0.36, WHITE, 0.03, 0.3)

# ------------------------------------------------------------------ pets
def wings(o, M, t, span=0.35, sp=18.0, col=None):
    a = 0.5 * math.sin(t * sp)
    for sx in (-1, 1):
        W = M @ RZ(sx * (0.3 + a)) @ T(sx * span, 0, 0)
        box(o, W, span, 0.03, 0.16, col or WHITE, 0.03, 0.4)

def dog(o, M, t, col=BROWN, face=HAM, run=0.0, tail=True, fly=True):
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1):
            a = math.sin(t * 12 + (sx * sz) * 1.5) * 0.5 * run
            box(o, M @ T(sx * 0.15, 0.3, sz * 0.3) @ RX(a) @ T(0, -0.12, 0), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45)
    box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face)
    box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3)
    sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1):
        box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226'), 0.04, 0.3)
    if tail:
        box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
    if fly: wings(o, M @ T(0, 0.7, 0.05), t)
    return H

def cat(o, M, t, col=GRAYC, face=HAM, sleep=False, fly=True):
    box(o, M @ T(0, 0.4, 0), 0.2, 0.17, 0.36, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(o, M @ T(sx * 0.12, 0.2, sz * 0.25), 0.06, 0.13, 0.06, col, 0.04, 0.3)
    H = M @ T(0, 0.68, 0.36)
    box(o, H, 0.22, 0.19, 0.18, col, 0.12, 0.35, face=face)
    for sx in (-1, 1):
        cone(o, H @ T(sx * 0.13, 0.24, 0) @ RZ(-sx * 0.25) @ S(0.08, 0.13, 0.05), col, 0.3)
        for k in (-1, 1): box(o, H @ T(sx * 0.27, -0.04 + 0.04 * k, 0.17), 0.09, 0.006, 0.006, WHITE, 0.003, 0.2, shadow=False)
    box(o, M @ T(0, 0.75, -0.42) @ RX(-0.3 + 0.2 * math.sin(t * 3)) @ T(0, 0.22, 0), 0.035, 0.24, 0.035, col, 0.03, 0.3)
    if fly and not sleep: wings(o, M @ T(0, 0.6, 0.05), t, 0.3, 14)
    return H

def fish(o, M, t, col=ORANGE, face=HAM):
    sw = 0.35 * math.sin(t * 9)
    R = M @ RY(0.1 * math.sin(t * 9))
    sph(o, R @ T(0, 0, 0) @ S(0.17, 0.2, 0.32), col, 0.7)
    box(o, R @ T(0, 0.02, 0.2), 0.13, 0.13, 0.1, col, 0.08, 0.6, face=face)
    cone(o, R @ T(0, 0, -0.38) @ RY(sw) @ RX(math.pi / 2) @ S(0.03, 0.14, 0.18), col, 0.6)
    cone(o, R @ T(0, 0.22, -0.02) @ S(0.02, 0.1, 0.12), col, 0.6)
    for k in range(3):
        u = (t * 0.8 + k / 3) % 1
        sph(o, R @ T(0.05 * k, 0.25 + 0.6 * u, 0.25) @ S(0.03 + 0.03 * u), GLASS, 0.9, 0.3, shadow=False)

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

def parrot(o, M, t, face=HAM, flap=1.0, sp=22.0):
    sph(o, M @ T(0, 0.3, 0) @ RX(0.3) @ S(0.17, 0.26, 0.17), GREEN, 0.5)
    sph(o, M @ T(0, 0.2, 0.08) @ S(0.12, 0.16, 0.1), YEL, 0.5)
    H = M @ T(0, 0.62, 0.05)
    box(o, H, 0.15, 0.14, 0.14, RED, 0.1, 0.5, face=face)
    cone(o, H @ T(0, -0.04, 0.2) @ RX(math.pi / 2 + 0.4) @ S(0.05, 0.1, 0.05), C('#FFD24A'), 0.6)
    box(o, M @ T(0, 0.05, -0.3) @ RX(0.7) @ T(0, -0.2, 0), 0.07, 0.22, 0.02, C('#3B6FD8'), 0.02, 0.5)
    a = flap * 0.7 * math.sin(t * sp)
    for sx in (-1, 1):
        box(o, M @ T(sx * 0.17, 0.38, 0) @ RZ(sx * (0.2 + a)) @ T(sx * 0.22, 0, 0), 0.22, 0.03, 0.14, C('#2E9E4A') if sx < 0 else C('#3B6FD8'), 0.03, 0.4)

def hball(o, c, t, roll=0.0, face=HAM, r=0.58, arms=0.5, hop=0.0, nood=True, scale=1.0):
    """Noodle in his hamster ball, ball center c (ball bottom = c.y - r)"""
    x, y, z = c
    y += hop
    if nood:
        run = abs(roll) > 0.01
        noodle(o, T(x, y - r * 0.95, z) @ S(scale), {'face': face, 'arms': arms, 'bounce': 0.04 * abs(math.sin(t * 14)) if run else 0.0}, t=t)
    Bm = T(x, y, z) @ RZ(-roll)
    n = 20
    for ring, Rm in enumerate((RY(0.0), RY(math.pi / 2), RX(math.pi / 2))):
        for i in range(n):
            a = 2 * math.pi * i / n
            box(o, Bm @ Rm @ T(r * math.cos(a), r * math.sin(a), 0) @ RZ(a), 0.025, 0.1, 0.025, GLASS, 0.02, 0.95, 0.35, shadow=False)
    # glossy highlight
    sph(o, T(x - r * 0.45, y + r * 0.5, z + r * 0.6) @ S(0.09, 0.06, 0.02), WHITE, 0.9, 1.4, shadow=False)

def letter(o, M):
    box(o, M, 0.22, 0.15, 0.015, WHITE, 0.01, 0.3)
    cone(o, M @ T(0, 0.05, 0.02) @ RX(math.pi / 2) @ S(0.2, 0.01, 0.1), C('#E5E5E5'), 0.3, shadow=False)
    box(o, M @ T(0.12, 0.07, 0.02), 0.04, 0.04, 0.005, RED, 0.005, 0.3, shadow=False)

def cloud(o, x, y, z, s=1.0):
    for dx, dy, r in ((-0.8, 0, 0.6), (0, 0.25, 0.8), (0.8, 0, 0.6), (0.3, -0.15, 0.6), (-0.35, -0.15, 0.6)):
        sph(o, T(x + dx * s, y + dy * s, z) @ S(r * s, r * 0.75 * s, r * 0.7 * s), WHITE, 0.15, 0.25)

def zzz(o, p, t):
    for i in range(3):
        u = (t * 0.5 + i / 3) % 1
        s = 0.06 + 0.08 * u
        box(o, T(p[0] + 0.3 * u + 0.1 * math.sin(t * 2 + i), p[1] + 1.0 * u, p[2]), s, s * 0.25, 0.01, WHITE, 0.01, 0.3, 0.6, shadow=False)

def mailbox(o, x, z, flag=0.0):
    box(o, T(x, 0.55, z), 0.05, 0.55, 0.05, C('#6B4226'), 0.02, 0.3)
    box(o, T(x, 1.25, z), 0.2, 0.18, 0.32, C('#3B6FD8'), 0.12, 0.6)
    box(o, T(x + 0.22, 1.35, z - 0.1) @ RZ(-1.2 * flag), 0.02, 0.15, 0.03, RED, 0.01, 0.4)

def bone(o, M, s=1.0, glow=0.35):
    M = M @ S(s)
    cyl(o, M @ RZ(math.pi / 2) @ S(0.08, 0.32, 0.08), GOLD, 0.95, glow)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sph(o, M @ T(sx * 0.34, sy * 0.07, 0) @ S(0.1), GOLD, 0.95, glow)

def trashcan(o, x, z, tip=0.0, wob=0.0, lid=0.0):
    M = T(x, 0, z) @ RZ(tip) @ RX(wob)
    cyl(o, M @ T(0, 0.5, 0) @ S(0.45, 0.5, 0.45), C('#7D8A96'), 0.7)
    for i in range(6):
        a = i * math.pi / 3
        box(o, M @ T(0.45 * math.cos(a), 0.5, 0.45 * math.sin(a)) @ RY(-a), 0.02, 0.45, 0.04, C('#5D6A76'), 0.01, 0.6)
    L = M @ T(0, 1.02 + 0.6 * lid, 0) @ RZ(0.8 * lid)
    cyl(o, L @ S(0.5, 0.04, 0.5), C('#5D6A76'), 0.7)
    sph(o, L @ T(0, 0.06, 0) @ S(0.08, 0.05, 0.08), C('#5D6A76'), 0.7)

# Episode 17 helpers
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.1)
CHARS['flicker'] = dict(CHARS['adult1'], shirt=C('#FFC21A'), pants=C('#7A1FD1'), shoes=C('#F4F4F4'), hair=INK, hairstyle='short', face=GRIN, scale=1.15)
CHARS['dad'] = dict(CHARS['adult1'], shirt=C('#3BAA6A'), pants=C('#2A3A5A'), face=HAPPY)
MITT = C('#E23B3B'); WARM = C('#FFD98A'); PURP = C('#B45CFF')
BULBC = [C('#FF3B5C'), C('#FFD23F'), C('#3BA8FF'), C('#3BE07A'), C('#FF6FD8'), C('#FF9A3C')]

ENV_TOWN = dict(ENV_NIGHT, sunc=hexc('#9FB0FF', 1.55), sky=hexc('#4A5AA0', 1.0), gnd=hexc('#2A2A44', 0.5),
                fog=hexc('#1A2244', 1.0), top=hexc('#070A1E', 1.0), fogn=45, fogf=200)
ENV_LIT = dict(ENV_TOWN, sunc=hexc('#FFE2B8', 1.75), sky=hexc('#6A6AA8', 1.0), gnd=hexc('#5A4A44', 0.6))
ENV_DARK = dict(ENV_TOWN, sunc=hexc('#5A6AB8', 0.55), sky=hexc('#1E2448', 0.6), gnd=hexc('#0A0A14', 0.3),
                fog=hexc('#05060E', 1.0), top=hexc('#000000', 1.0))
ENV_AUR = dict(ENV_TOWN, sunc=hexc('#C8FFE0', 1.9), sky=hexc('#5AA888', 1.0), gnd=hexc('#4A3A5A', 0.6),
               fog=hexc('#16324A', 1.0), top=hexc('#06122A', 1.0))
ENV_PURP = dict(ENV_TOWN, sunc=hexc('#E0A8FF', 2.0), sky=hexc('#8A4AC8', 1.0), fog=hexc('#2A1046', 1.0), top=hexc('#12042A', 1.0))
ENV_ROOMN = env_mix(ENV_ROOM, ENV_TOWN, 0.55)

def envL(L, base=None):
    """night env brightened by the town lights L (0..1)"""
    return env_mix(base or ENV_TOWN, ENV_LIT, cl(L))

def clapc(t, times, base=0.12, w=0.06):
    c = base
    for ti in times: c = max(c, math.exp(-((t - ti) / w) ** 2))
    return c

def applause(t, ph=0.0): return 0.5 + 0.5 * math.sin(t * 22 + ph)

def person(o, body, head, root, pose=None, t=0.0, wig=0.0, nose=False, head_off=None):
    """ep17 person: pose 'clap' (0 open..1 hands together, arms forward; 'clapup' raises them), 'mitt' = oven mittens"""
    d = CHARS[body]; p = pose or {}
    sc = d.get('scale', 1.0)
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    for side, key in ((-1, 'lL'), (1, 'lR')):
        M = R @ T(side * 0.22, 0.92, 0) @ RX(p.get(key, 0.0)) @ T(0, -0.46, 0)
        box(o, M, 0.2, 0.46, 0.22, d['pants'], 0.08, 0.3)
        box(o, M @ T(0, -0.38, 0.03), 0.21, 0.09, 0.25, d['shoes'], 0.07, 0.5)
        if d.get('player'): player_leg(o, M, d['shoes'])
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(o, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, d['shirt'], 0.1, 0.35)
    if d.get('player'): player_torso(o, Tor)
    if body == 'flicker':
        for i, (x, y) in enumerate(((-0.25, 0.75), (0.2, 0.6), (-0.1, 0.3), (0.3, 0.2), (0.0, 0.85), (-0.32, 0.15))):
            sph(o, Tor @ T(x, y, 0.27) @ S(0.045), BULBC[i % 6], 0.8, 1.2 + 0.8 * math.sin(t * 9 + i), shadow=False)
        box(o, Tor @ T(0, 0.9, 0.2), 0.2, 0.06, 0.08, C('#E23B3B'), 0.03, 0.6)
    if body == 'baker':
        box(o, Tor @ T(0, 0.3, 0.27), 0.36, 0.36, 0.02, C('#FFFFFF'), 0.02, 0.2)
    if d.get('hood'):
        box(o, Tor @ T(0, 0.96, -0.2), 0.36, 0.12, 0.12, d['shirt'], 0.1, 0.3)
        box(o, Tor @ T(0, 0.3, 0.265), 0.22, 0.1, 0.02, hexc('#E5651E'), 0.03, 0.3)
    mitt = p.get('mitt', False)
    for side, ka, ks in ((-1, 'aL', 'sL'), (1, 'aR', 'sR')):
        if 'clap' in p:
            c = p['clap']; yi = 0.12 + (0.34 if mitt else 0.46) * c
            M = Tor @ T(side * 0.63, 0.88, 0) @ RY(-side * yi) @ RX(-1.25 - 1.3 * p.get('clapup', 0.0)) @ T(0, -0.42, 0)
        else:
            M = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)) @ T(0, -0.42, 0)
        box(o, M, 0.17, 0.44, 0.19, d['shirt'], 0.08, 0.35)
        if mitt:
            box(o, M @ T(0, -0.55, 0), 0.25, 0.26, 0.24, MITT, 0.14, 0.3)
            box(o, M @ T(0, -0.32, 0), 0.22, 0.06, 0.22, WHITE, 0.05, 0.2)
            box(o, M @ T(side * -0.24, -0.5, 0.08), 0.07, 0.12, 0.09, MITT, 0.05, 0.3)
        else:
            box(o, M @ T(0, -0.46, 0), 0.15, 0.12, 0.16, SKIN, 0.08, 0.5)
            if d.get('player') and side == 1: player_wrist(o, M)
    Hd = Tor @ T(0, 0.98, 0) @ RY(p.get('yaw', 0.0)) @ RX(p.get('nod', 0.0)) @ RZ(p.get('tilt', 0.0)) @ T(0, 0.34, 0)
    if head_off is not None: Hd = Hd @ head_off
    draw_head(o, Hd, head, p.get('face', CHARS[head]['face'] if head != 'ham' else HAM), t, wig, nose)
    if body == 'baker':
        cyl(o, Hd @ T(0, 0.5, 0) @ S(0.3, 0.2, 0.3), WHITE, 0.3)
        sph(o, Hd @ T(0, 0.8, 0) @ S(0.42, 0.24, 0.42), WHITE, 0.3)
    if body == 'flicker':
        bl = p.get('bulb', 1.0)
        cyl(o, Hd @ T(0, 0.48, 0) @ S(0.18, 0.12, 0.18), C('#9A9AA8'), 0.9)
        sph(o, Hd @ T(0, 0.92, 0) @ S(0.4, 0.42, 0.4), C('#FFF1A8') if bl > 0.05 else C('#8A8A70'), 0.9, 2.2 * bl, shadow=False)
    if body == 'granny':
        for sx in (-1, 1):
            box(o, Hd @ T(sx * 0.14, 0.06, 0.36), 0.1, 0.07, 0.01, C('#F2F2F2'), 0.02, 0.9, 0.15, shadow=False)
    if body == 'dan': headband(o, Hd)
    if p.get('eyes'):
        bl = 1.0 if (t * 0.7 + p.get('ph', 0)) % 1 > 0.06 else 0.15
        for sx in (-1, 1):
            sph(o, Hd @ T(sx * 0.13, 0.06, 0.35) @ S(0.07, 0.1 * bl, 0.02), WHITE, 0.3, 2.2, shadow=False)
    return Hd

def hand_pt(root, name, pose):
    """world point between the hands of a clapping pose"""
    sc = CHARS[name].get('scale', 1.0)
    up = pose.get('clapup', 0.0)
    a = 1.25 + 1.3 * up
    y = 0.92 + 0.88 - 0.9 * math.cos(a); z = 0.9 * math.sin(a)
    M = root @ T(0, pose.get('bounce', 0.0), 0) @ S(sc) @ T(0, y, z)
    return tuple(float(v) for v in M[:3, 3])

def clapfx(o, p, t, ti, col=None, s=1.0):
    d = t - ti
    if d < 0 or d > 0.3: return
    k = d / 0.3
    for i in range(8):
        a = i * math.pi / 4
        r = (0.25 + 0.6 * eout(k)) * s
        box(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2] + 0.05) @ RZ(a), 0.14 * s * (1 - k), 0.025 * s, 0.01,
            col or C('#FFF6C8'), 0.01, 0.2, 2.5, shadow=False)

def glow_eyes(o, Hd, t, ph=0.0, s=1.0):
    bl = 1.0 if (t * 0.7 + ph) % 1 > 0.06 else 0.15
    for sx in (-1, 1):
        sph(o, Hd @ T(sx * 0.13, 0.06, 0.35) @ S(0.07 * s, 0.1 * bl * s, 0.02), WHITE, 0.3, 2.2, shadow=False)

def nlamp(o, x, z, on=0.0, pool=True):
    cyl(o, T(x, 1.8, z) @ S(0.07, 1.8, 0.07), C('#2E2E36'), 0.6)
    box(o, T(x, 3.65, z), 0.24, 0.12, 0.24, C('#2E2E36'), 0.04, 0.6)
    box(o, T(x, 3.46, z), 0.18, 0.09, 0.18, WARM if on > 0.05 else C('#5A5A66'), 0.04, 0.3, emis=2.6 * on, shadow=False)
    if pool and on > 0.02:
        cyl(o, T(x, 0.03, z) @ S(1.7, 0.005, 1.7), WARM, 0.0, 0.22 * on, shadow=False)

def nhouse(o, x, z, wall, roof, ry=0.0, L=0.0, w=3.4, h=2.8, d=3.0, lift=0.0, string=True, seed=0):
    M = T(x, lift, z) @ RY(ry)
    box(o, M @ T(0, h / 2, 0), w / 2, h / 2, d / 2, wall, 0.06, 0.2)
    rw = w / 2 + 0.25
    for s in (-1, 1):
        box(o, M @ T(s * rw * 0.5, h + 0.62, 0) @ RZ(-s * 0.6), rw * 0.62, 0.1, d / 2 + 0.25, roof, 0.05, 0.4)
        box(o, M @ T(s * rw * 0.5, h + 0.75, 0) @ RZ(-s * 0.6), rw * 0.6, 0.04, d / 2 + 0.2, SNOW, 0.05, 0.2)
    box(o, M @ T(0, h + 0.4, 0), w / 2 - 0.2, 0.45, d / 2 - 0.05, wall, 0.05, 0.2)
    for s in (-1, 1):
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.02), 0.38, 0.38, 0.04, C('#FFFFFF'), 0.03, 0.3)
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.05), 0.3, 0.3, 0.03, WARM if L > 0.05 else C('#1E2A4A'), 0.02, 0.9, emis=1.7 * L, shadow=False)
    box(o, M @ T(0, 0.75, d / 2 + 0.03), 0.36, 0.75, 0.05, C('#B5462E'), 0.04, 0.5)
    sph(o, M @ T(0.22, 0.75, d / 2 + 0.1) @ S(0.05), C('#FFD24A'), 0.9)
    if string:
        n = 9
        for i in range(n):
            u = i / (n - 1) - 0.5
            sph(o, M @ T(u * (w - 0.2), h + 0.02 - 0.08 * math.sin(math.pi * (i % 3) / 2), d / 2 + 0.15) @ S(0.07),
                BULBC[(i + seed) % 6] if L > 0.05 else C('#3A3A48'), 0.8, 1.8 * L, shadow=False)

STARS = []
_r = random.Random(17)
for _i in range(70):
    a = _r.uniform(-1.4, 1.4); el = _r.uniform(0.25, 1.1)
    STARS.append((math.sin(a) * math.cos(el) * 110, math.sin(el) * 110, -math.cos(a) * math.cos(el) * 110 - 10, _r.uniform(0.25, 0.5), _r.random()))
def sky(o, t, moon=True, k=1.0):
    for x, y, z, s, ph in STARS:
        tw = 0.6 + 0.4 * math.sin(t * 3 + ph * 20)
        sph(o, T(x, y, z) @ S(s * tw), WHITE, 0.0, 2.5 * k, shadow=False)
    if moon:
        sph(o, T(32, 46, -95) @ S(5.5), C('#FFF4C8'), 0.0, 1.6 * k, shadow=False)

def aurora(o, t, k):
    if k <= 0.01: return
    for j, (col, y, z, ph) in enumerate(((C('#3BFF9A'), 30, -85, 0.0), (C('#FF5AD8'), 42, -95, 1.7), (C('#FFD23F'), 36, -110, 3.1))):
        for i in range(36):
            x = -75 + 4.2 * i
            yy = y + 4 * math.sin(x * 0.06 + t * 0.7 + ph)
            zz = z + 6 * math.sin(x * 0.04 + ph)
            box(o, T(x, yy, zz) @ RZ(0.15 * math.sin(x * 0.1 + t)), 2.2, 4.5 * k, 0.1, col, 0.0, 0.0, emis=0.95 * k, shadow=False)
# --- the giant tree in the plaza
TZ = -7.0
_r = random.Random(5)
BULBS = []
TIERS = [(0.9, 3.2, 2.2), (2.5, 2.6, 2.0), (4.0, 2.0, 1.8), (5.4, 1.4, 1.6), (6.6, 0.85, 1.4)]
for _ti, (_h, _r0, _hh) in enumerate(TIERS):
    nb = int(18 * _r0 / 3.2) + 4
    for _k in range(nb):
        a = 2 * math.pi * _k / nb + _r.uniform(-0.2, 0.2) + _ti
        u = _r.uniform(0.08, 0.45)
        rr = _r0 * (1 - u) + 0.05
        BULBS.append((math.cos(a) * rr, _h + u * _hh, math.sin(a) * rr, _k + _ti))
TOP_Y = 8.05

def xtree(o, t, lit=0.0, pot=0.0, sing=0.0, x=0.0, z=TZ, potface=None):
    M = T(x, 0, z)
    cyl(o, M @ T(0, 0.6, 0) @ S(0.5, 0.6, 0.5), C('#6B4226'), 0.2)
    for h, r, hh in TIERS:
        cone(o, M @ T(0, h, 0) @ S(r, hh, r), C('#2E7D4A'), 0.3)
        cone(o, M @ T(0, h + hh * 0.55, 0) @ S(r * 0.42, hh * 0.45, r * 0.42), SNOW, 0.3)
    for bx, by, bz, i in BULBS:
        on = cl((lit * 1.25 - by / 8.0) * 6)
        sph(o, M @ T(bx, by, bz) @ S(0.15), BULBC[i % 6] if on > 0.05 else C('#30303C'), 0.8, (1.8 + 0.5 * math.sin(t * 5 + i)) * on, shadow=False)
    # Papa Frita, the tree topper
    pm = M @ T(0, TOP_Y, 0) @ S(0.6)
    potato(o, pm, t, potface or (GRIN if pot > 0.5 else NEUTRAL), sing, 0.06 * math.sin(t * 6) * cl(sing * 3))
    if pot > 0.01:
        sparkle(o, (x, TOP_Y + 1.1, z), t, 10, 1.6 * pot, YEL, 0.11)
        for i in range(10):
            a = i * math.pi / 5 + t * 0.6
            box(o, T(x, TOP_Y + 1.0, z - 0.6) @ RZ(a) @ T(0, 1.9 * pot, 0), 0.06, 0.9 * pot, 0.02, C('#FFF1A8'), 0.0, 0.0, 1.6 * pot, shadow=False)

def mittens_fly(o, t, t0, x, z, yaw):
    """two mittens tossed off at t0 (and t0+0.3)"""
    for k, sgn in ((0, -1), (1, 1)):
        d = t - (t0 + 0.3 * k)
        if d < 0:
            continue
        px = x + sgn * (0.6 + 1.6 * d); py = 1.6 + 3.0 * d - 4.9 * d * d; pz = z + 0.8 * d
        if py < 0.25: py = 0.25
        box(o, T(px, py, pz) @ RZ(d * 9 * sgn) @ RX(d * 5), 0.25, 0.26, 0.24, MITT, 0.14, 0.3)

def dance(t, ph=0.0, face=GRIN):
    return dict(aL=-2.6 + 0.4 * math.sin(t * 9 + ph), aR=-2.6 - 0.4 * math.sin(t * 9 + ph), sL=0.3, sR=0.3, bounce=0.12 * abs(math.sin(t * 9 + ph)), tilt=0.12 * math.sin(t * 4.5 + ph), face=face)



def oven(o, t, on):
    box(o, T(0, 1.6, -2.2), 2.4, 1.6, 0.9, C('#A85A3A'), 0.08, 0.3)    # brick oven
    for i in range(6):
        box(o, T(-2.0 + 0.8 * i, 0.6 + 0.9 * (i % 2), -1.29), 0.3, 0.1, 0.01, C('#8A4A2E'), 0.01, 0.2, shadow=False)
    box(o, T(0, 1.4, -1.28), 0.9, 0.6, 0.03, C('#FF8A2C') if on > 0.05 else C('#2A1A14'), 0.05, 0.6, emis=2.6 * on, shadow=False)
    box(o, T(0, 1.4, -1.25), 1.0, 0.7, 0.01, C('#3A3A40'), 0.02, 0.8) if False else None
    for sx in (-1, 1):
        box(o, T(sx * 1.0, 1.4, -1.26), 0.08, 0.72, 0.04, C('#3A3A40'), 0.02, 0.8)
    for sy in (-1, 1):
        box(o, T(0, 1.4 + sy * 0.68, -1.26), 1.0, 0.06, 0.04, C('#3A3A40'), 0.02, 0.8)
    for i in range(3):   # loaves inside
        sph(o, T(-0.5 + 0.5 * i, 1.05, -1.4) @ S(0.22, 0.14, 0.14), C('#D9A05A'), 0.4, 0.6 * on, shadow=False)
    cyl(o, T(0, 3.6, -2.2) @ S(0.3, 0.6, 0.3), C('#7A3A2A'), 0.3)

def bakery(o, t, on):
    ground(o, T(0, -0.1, 0) @ S(20, 0.1, 20), C('#C8A27C'), checker=0.8, gloss=0.3)
    box(o, T(0, 3.5, -3.2), 8, 3.5, 0.2, C('#F2D9A6'), 0.02, 0.1)
    oven(o, t, on)
    box(o, T(3.0, 0.55, 0.6), 1.4, 0.55, 0.6, C('#8B5A2B'), 0.04, 0.4)    # counter with bread
    for i in range(4):
        sph(o, T(2.2 + 0.5 * i, 1.25, 0.6) @ S(0.24, 0.13, 0.13) @ RY(0.3 * i), C('#D9A05A'), 0.4)
    box(o, T(-3.2, 2.6, -3.0), 1.0, 0.05, 0.25, C('#8B5A2B'), 0.03, 0.3)
    for i in range(3):
        cyl(o, T(-3.8 + 0.6 * i, 2.85, -3.0) @ S(0.18, 0.2, 0.18), [C('#F4F4F4'), C('#FFB4C8'), C('#B8E986')][i], 0.4)
    # warm glow from the oven
    cyl(o, T(0, 0.02, -0.6) @ S(2.8, 0.005, 1.6), C('#FF9A4A'), 0.0, 0.3 * on, shadow=False)


# =====================================================================================
# Episode 18: "In this town, whatever you whisper comes true... for ten seconds. But if you say it out loud... it stays forever."
# Shape: no mayor; one-off strict librarian Miss Shush; the hero's own loudness causes the trouble AND saves the day.
# Setting: the town library on Christmas Eve story night (new set). Milo (player skin) can't whisper, shouts "Cookies!"
# -> cookies forever, the library fills up, whispers only stop it for ten seconds, Patryk the bunny gets buried;
# Noodle: "Bro... just eat them." Milo shouts "Everybody... eat!", the whole library shouts with him, Papa Frita
# (story-time potato) sings. Cliffhanger: Miss Shush shouts her first wish -> reindeer on the roof.
# Running gag: Noodle's "Inside voice, bro."
CHARS['shush'] = dict(CHARS['adult2'], shirt=C('#2E8B6A'), pants=C('#5A3A2A'), shoes=C('#3A2A20'), hair=C('#8A6A5A'), hairstyle='bun', face=ANGRY, scale=1.15)
CHARS['granny'] = dict(CHARS['granny'], face=GIRLLAUGH)
COOK = C('#C98A4B'); CHIP = C('#4A2A18'); WOOD = C('#8B5A2B'); WALL = C('#2F5D50'); SKYB = C('#2A3A7A')
ENV_SNOWDAY = dict(ENV_DAY, sunc=hexc('#F4F7FF', 2.0), sky=hexc('#CFE2F5', 1.0), gnd=hexc('#B8C4D8', 0.7), fog=hexc('#E4EEF8', 1.0), top=hexc('#8FB8E8', 0.9))
ENV_SUMMER = dict(ENV_GOLD, sunc=hexc('#FFE6A8', 2.6))
ENV_LIB = env_mix(ENV_ROOM, ENV_NIGHT, 0.18)
ENV_LIBW = env_mix(ENV_ROOM, ENV_GOLD, 0.45)
ENV_EXT = dict(ENV_TOWN)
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
def cookie(o, M, s=1.0):
    cyl(o, M @ S(0.2 * s, 0.035 * s, 0.2 * s), COOK, 0.25)
    for x, z in ((0.08, 0.05), (-0.07, -0.02), (0.0, -0.1)):
        sph(o, M @ T(x * s, 0.035 * s, z * s) @ S(0.035 * s, 0.02 * s, 0.035 * s), CHIP, 0.3, shadow=False)

_cr = random.Random(18)
RAIN = [(_cr.uniform(-7.5, 7.5), _cr.uniform(-5.2, 3.5), _cr.random(), _cr.uniform(0.8, 1.3), _cr.random() * 6) for _ in range(46)]
def cookie_rain(o, t, k=1.0, floor=0.0, top=7.2, freeze=0.0, n=46, near=None):
    """falling cookies; freeze 0..1 stops them in mid-air"""
    for i, (x, z, ph, sp, rot) in enumerate(RAIN[:n]):
        if i / n > k: continue
        tt_ = t if freeze <= 0 else (t - freeze * (t % 100))
        u = (ph + tt_ * 0.45 * sp) % 1
        y = top - (top - floor) * u
        if near is not None:
            x = near[0] + x * 0.35; z = near[2] + z * 0.35
        cookie(o, T(x, y, z) @ RX(rot + tt_ * 3 * (1 - freeze)) @ RZ(rot * 0.7 + tt_ * 2 * (1 - freeze)))

_cp = random.Random(7)
PILE = [(_cp.uniform(-8.5, 8.5), _cp.uniform(-5.5, 5.0), _cp.uniform(-0.6, 0.6), _cp.uniform(-0.6, 0.6), _cp.random()) for _ in range(70)]
def cookie_pile(o, h, n=70, x0=-8.8, x1=8.8, z0=-5.8, z1=5.5):
    if h <= 0.01: 
        return
    box(o, T((x0 + x1) / 2, h / 2 - 0.05, (z0 + z1) / 2), (x1 - x0) / 2, h / 2, (z1 - z0) / 2, C('#B87A40'), 0.05, 0.2, shadow=False)
    for i, (x, z, a, b, r) in enumerate(PILE[:n]):
        if not (x0 < x < x1 and z0 < z < z1): continue
        cookie(o, T(x, h - 0.02 + 0.06 * r, z) @ RX(a) @ RZ(b), 1.0 + 0.3 * r)
    for i in range(8):   # humps
        x, z = PILE[i][0], PILE[i][1]
        if x0 < x < x1 and z0 < z < z1:
            sph(o, T(x, h - 0.05, z) @ S(1.2, 0.3 + 0.1 * (i % 3), 1.0), C('#C08445'), 0.2, shadow=False)

def book(o, M, t, col, flap=1.0, ph=0.0):
    a = 0.25 + 0.55 * flap * (0.5 + 0.5 * math.sin(t * 14 + ph))
    for sx in (-1, 1):
        box(o, M @ RZ(sx * a) @ T(sx * 0.17, 0, 0), 0.17, 0.015, 0.22, col, 0.01, 0.4)
        box(o, M @ RZ(sx * a * 0.8) @ T(sx * 0.15, 0.02, 0), 0.14, 0.012, 0.2, C('#FFF8E8'), 0.01, 0.2, shadow=False)

BOOKC = [C('#E23B3B'), C('#3B6FD8'), C('#35C25A'), C('#F5C242'), C('#B45CFF'), C('#FF8A1F'), C('#2CC4C4'), C('#8B2E2E')]
FLY = [(random.Random(i).uniform(-6, 6), random.Random(i + 50).uniform(3.0, 5.8), random.Random(i + 90).uniform(-4.5, 2.5), i) for i in range(12)]
def flying_books(o, t, k=1.0):
    for x, y, z, i in FLY:
        if k <= 0: return
        a = t * 0.8 + i
        px = x + 1.6 * math.sin(a); py = y + 0.4 * math.sin(a * 2.1) - (1 - k) * 6; pz = z + 1.0 * math.cos(a)
        book(o, T(px, py, pz) @ RY(-a + math.pi / 2) @ RX(0.2 * math.sin(a * 3)), t, BOOKC[i % 8], 1.0, i)

def shelf(o, x, z, ry=0.0, w=1.0, h=5.0, seed=0):
    M = T(x, 0, z) @ RY(ry)
    box(o, M @ T(0, h / 2, -0.05), w, h / 2, 0.42, WOOD, 0.04, 0.35)
    rnd = random.Random(seed)
    for r in range(5):
        y = 0.35 + r * (h - 0.4) / 5
        box(o, M @ T(0, y, 0.12), w - 0.06, 0.04, 0.34, C('#6B4226'), 0.02, 0.3)
        xx = -w + 0.12
        while xx < w - 0.15:
            bw = rnd.uniform(0.06, 0.12); bh = rnd.uniform(0.28, 0.4)
            box(o, M @ T(xx + bw, y + 0.04 + bh, 0.15), bw * 0.92, bh, 0.27, BOOKC[rnd.randrange(8)], 0.02, 0.45, shadow=False)
            xx += bw * 2 + 0.01

def ltree(o, t, x, z, s=0.6, lit=1.0):
    M = T(x, 0, z) @ S(s)
    cyl(o, M @ T(0, 0.6, 0) @ S(0.5, 0.6, 0.5), C('#6B4226'), 0.2)
    for h, r, hh in TIERS:
        cone(o, M @ T(0, h, 0) @ S(r, hh, r), C('#2E7D4A'), 0.3)
    for bx, by, bz, i in BULBS[::2]:
        sph(o, M @ T(bx, by, bz) @ S(0.17), BULBC[i % 6], 0.8, (1.6 + 0.5 * math.sin(t * 5 + i)) * lit, shadow=False)
    sph(o, M @ T(0, 8.0, 0) @ S(0.45), C('#FFD23F'), 0.8, 2.0 * lit, shadow=False)

def armchair(o, x, z, ry=0.0):
    M = T(x, 0, z) @ RY(ry)
    box(o, M @ T(0, 0.45, 0), 0.75, 0.25, 0.65, C('#B3202A'), 0.12, 0.35)
    box(o, M @ T(0, 1.15, -0.55), 0.75, 0.75, 0.15, C('#B3202A'), 0.12, 0.35)
    for sx in (-1, 1): box(o, M @ T(sx * 0.68, 0.85, 0), 0.12, 0.25, 0.65, C('#9A1A24'), 0.1, 0.35)

TBL = (1.2, -2.2)   # reading table centre
def table(o, x=TBL[0], z=TBL[1]):
    box(o, T(x, 0.92, z), 1.6, 0.06, 0.7, WOOD, 0.03, 0.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(o, T(x + sx * 1.45, 0.45, z + sz * 0.55), 0.06, 0.45, 0.06, C('#6B4226'), 0.03, 0.4)
    book(o, T(x - 0.8, 1.0, z) @ RY(0.3), 0, C('#3B6FD8'), 0.0)
    cyl(o, T(x + 0.9, 1.1, z) @ S(0.12, 0.12, 0.12), C('#F4F4F4'), 0.5)

DESK = (-4.6, -0.8)
def desk(o, bell=0.0):
    x, z = DESK
    box(o, T(x, 0.55, z), 1.3, 0.55, 0.55, C('#6B4226'), 0.04, 0.45)
    box(o, T(x, 1.13, z), 1.4, 0.04, 0.62, WOOD, 0.02, 0.6)
    cyl(o, T(x + 0.8, 1.22, z + 0.1) @ S(0.16, 0.06, 0.16), GOLD, 0.95)
    sph(o, T(x + 0.8, 1.28, z + 0.1) @ S(0.12, 0.1 + 0.02 * bell, 0.12), GOLD, 0.95)
    # little sign with a finger-on-lips face
    box(o, T(x - 0.7, 1.45, z + 0.3), 0.28, 0.28, 0.02, C('#F4F4F4'), 0.02, 0.3, face=NEUTRAL)
    box(o, T(x - 0.7, 1.4, z + 0.33), 0.03, 0.13, 0.01, C('#E23B3B'), 0.01, 0.3, shadow=False)
    for i in range(3):
        box(o, T(x - 0.1 + 0.05 * i, 1.24 + 0.08 * i, z - 0.1), 0.3, 0.04, 0.22, BOOKC[i + 2], 0.01, 0.4)

def library(o, t, pile=0.0, snow=False, books=0.0, ceil=True, treelit=1.0, door=0.0, wobble=0.0):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), C('#A8743E'), checker=0.5, gloss=0.4)
    box(o, T(0, 0.01, -0.5), 3.8, 0.01, 2.8, C('#B3202A'), 0.01, 0.15, shadow=False)            # rug
    box(o, T(0, 0.02, -0.5), 3.3, 0.01, 2.4, C('#D9A441'), 0.01, 0.15, shadow=False)
    box(o, T(0, 0.025, -0.5), 3.1, 0.01, 2.2, C('#B3202A'), 0.01, 0.15, shadow=False)
    # back wall with a big window in the middle
    for sx in (-1, 1):
        box(o, T(sx * 5.5, 4.0, -6.3), 3.5, 4.0, 0.2, WALL, 0.03, 0.15)
    box(o, T(0, 0.8, -6.3), 2.0, 0.8, 0.2, WALL, 0.03, 0.15)
    box(o, T(0, 6.9, -6.3), 2.0, 1.1, 0.2, WALL, 0.03, 0.15)
    box(o, T(0, 3.7, -6.45), 2.0, 2.2, 0.05, SKYB, 0.02, 0.6, emis=0.35, shadow=False)
    for x in (-2.0, 0.0, 2.0): box(o, T(x, 3.7, -6.25), 0.08, 2.2, 0.08, C('#F4F4F4'), 0.03, 0.4)
    box(o, T(0, 3.7, -6.25), 2.0, 0.08, 0.08, C('#F4F4F4'), 0.03, 0.4)
    rnd = random.Random(3)
    for i in range(14):   # snow outside the window
        u = (rnd.random() + t * 0.15) % 1
        sph(o, T(rnd.uniform(-1.8, 1.8), 5.8 - 4.2 * u, -6.5) @ S(0.05), WHITE, 0.2, 0.9, shadow=False)
    # side walls
    for sx in (-1, 1):
        box(o, T(sx * 9.2, 4.0, 0), 0.2, 4.0, 7.0, WALL, 0.03, 0.15)
    # shelves
    for i, x in enumerate((-8.0, -6.0, -4.0, 4.0, 6.0, 8.0)):
        shelf(o, x, -5.65, 0.0, 0.95, 5.2, seed=i)
    for i, z in enumerate((-3.0, -1.0, 1.0)):
        shelf(o, -8.7, z, math.pi / 2, 0.95, 5.2, seed=10 + i)
    # door on the right wall
    box(o, T(8.95, 1.6, 2.6) @ RY(-1.2 * door), 0.12, 1.6, 0.85, C('#6B3A1E'), 0.04, 0.45)
    sph(o, T(8.8, 1.5, 2.0) @ S(0.08), GOLD, 0.95)
    box(o, T(8.95, 3.35, 2.6), 0.15, 0.15, 1.0, C('#4A2A10'), 0.02, 0.4)
    # garland along the back wall
    for i in range(22):
        x = -8.4 + i * 0.8
        sph(o, T(x, 5.5 - 0.25 * math.sin(math.pi * (i % 4) / 3), -6.0) @ S(0.12), BULBC[i % 6], 0.8, 1.6, shadow=False)
    ltree(o, t, -2.6, -4.6, 0.55, treelit)
    armchair(o, 3.2, -4.4, -0.25)
    table(o)
    if ceil:
        box(o, T(0, 8.1 + 0.05 * wobble, 0), 9.5, 0.12, 7.5, C('#E8DCC8'), 0.02, 0.1)
        for x in (-4.0, 0.0, 4.0):
            cyl(o, T(x, 7.6, -1.0) @ S(0.02, 0.5, 0.02), INK, 0.3)
            sph(o, T(x, 7.0, -1.0) @ S(0.35, 0.25, 0.35), C('#FFE8B0'), 0.6, 1.8, shadow=False)
    desk(o)
    if snow: snowfall(o, t, 0, -1.0, 7, 5, 45, 7.5)
    if books > 0: flying_books(o, t, books)
    cookie_pile(o, pile)

def shush(o, t, x=DESK[0], y=0.0, z=DESK[1] + 0.8, yaw=0.0, face=ANGRY, pose=None):
    Hd = person(o, 'shush', 'shush', T(x, y, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t)
    for sx in (-1, 1):   # big round glasses + chain
        tor(o, Hd @ T(sx * 0.15, 0.05, 0.36) @ RX(math.pi / 2) @ S(0.11, 0.11, 0.25), C('#2A2A30'), 0.6)
    box(o, Hd @ T(0, 0.05, 0.36), 0.05, 0.015, 0.01, C('#2A2A30'), 0.01, 0.6)
    sph(o, Hd @ T(0, 0.5, -0.05) @ S(0.03, 0.2, 0.03), C('#F5C242'), 0.8)   # pencil in the bun
    return Hd

MILO0 = (0.4, 2.0)
def milo(o, t, x=MILO0[0], z=MILO0[1], yaw=0.0, face=GRIN, pose=None, nood=True, nface=HAM, narms=0.3, nbounce=0.0, ny=1.88):
    pz = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', T(x, 0, z) @ RY(yaw), pz, t)
    if nood:
        noodle(o, T(x, 0, z) @ RY(yaw) @ T(0.5, ny + nbounce, 0.02) @ S(0.5), {'face': nface, 'arms': narms}, t=t)
    return Hd

def nood_pt(x=MILO0[0], z=MILO0[1], yaw=0.0):
    M = T(x, 0, z) @ RY(yaw) @ T(0.5, 1.88 + 0.33 * 0.5, 0.02)
    return tuple(float(v) for v in M[:3, 3])

KIDS = [('zoe', -1.6, 0.6), ('dan', -2.8, 1.7), ('lil', 1.9, 0.5), ('kid1', 3.0, 1.6), ('granny', 4.4, 0.3), ('baker', -4.0, 2.4), ('kid3', -0.6, -0.4), ('sis', 2.6, -0.6)]
def kids(o, t, face=HAPPY, look=None, skip=(), up=0.0, cheer=0.0, eat=0.0, wsp=None, dancek=0.0, faces=None, sink=0.0):
    for i, (nm, x, z) in enumerate(KIDS):
        if nm in skip: continue
        if look == 'cam': yaw = 0.0
        else:
            lx, lz = look if look else (MILO0[0], MILO0[1])
            yaw = faceto(x, z, lx, lz)
        f = (faces or {}).get(nm, face)
        if f == GRIN and nm in ('zoe', 'lil', 'granny', 'sis'): f = GIRLLAUGH
        if f in (SHOCK, VSHOCK) and nm in ('zoe', 'lil', 'sis', 'granny'): f = SCARED
        if f == HAPPY and nm in ('zoe', 'lil', 'sis'): f = GIRL
        pz = {**idle(t, i), 'face': f, 'nod': -0.35 * up}
        if cheer > 0: pz.update(aL=-2.6 * cheer, aR=-2.6 * cheer, sL=0.3, sR=0.3, bounce=abs(math.sin(t * 8 + i)) * 0.2 * cheer)
        if eat > 0:
            ch = math.sin(t * 10 + i)
            pz.update(aR=-1.9 * eat, sR=0.15, face=GRIN if ch > 0 else HAPPY)
            if nm in ('zoe', 'lil', 'sis', 'granny'): pz['face'] = GIRLLAUGH if ch > 0 else GIRL
        if wsp is not None and wsp[0] <= t <= wsp[1]:
            pz.update(aL=-1.6, aR=-1.6, sL=-0.25, sR=-0.25, nod=0.15, face=NEUTRAL)
        if dancek > 0: pz.update(dance(t, i, f))
        Hd = person(o, nm, nm, T(x, -sink, z) @ RY(yaw), pz, t)
        if eat > 0: cookie(o, Hd @ T(0.25, -0.25, 0.45) @ RX(1.2), 0.9)
        if wsp is not None and wsp[0] <= t <= wsp[1]:
            p = Hd @ T(0, -0.1, 0.5); whisp(o, tuple(float(v) for v in p[:3, 3]), t, wsp[0] + 0.1 * i, 1.0)

def cake(o, M, s=1.0):
    M = M @ S(s)
    for i, (r, h, col) in enumerate(((1.0, 0.45, C('#FF9FC0')), (0.75, 0.4, C('#FFF4F8')), (0.5, 0.35, C('#FF9FC0')))):
        y = sum(x[1] * 2 for x in ((1.0, 0.45), (0.75, 0.4), (0.5, 0.35))[:i])
        cyl(o, M @ T(0, y + h, 0) @ S(r, h, r), col, 0.4)
        for k in range(10):
            a = k * 0.628
            sph(o, M @ T(math.cos(a) * r, y + 2 * h, math.sin(a) * r) @ S(0.09), WHITE, 0.4)
    cyl(o, M @ T(0, 2.75, 0) @ S(0.05, 0.25, 0.05), C('#3BA8FF'), 0.5)
    sph(o, M @ T(0, 3.08, 0) @ S(0.06, 0.1, 0.06), C('#FFB23F'), 0.3, 2.5, shadow=False)
    sph(o, M @ T(0, 2.45, 0) @ S(0.16), RED, 0.8)

def snowman(o, M, s=1.0):
    M = M @ S(s)
    sph(o, M @ T(0, 0.9, 0) @ S(0.95), SNOW, 0.2); sph(o, M @ T(0, 2.2, 0) @ S(0.7), SNOW, 0.2)
    box(o, M @ T(0, 3.2, 0), 0.45, 0.4, 0.45, SNOW, 0.3, 0.2, face=GRIN)
    cone(o, M @ T(0, 3.2, 0.6) @ RX(math.pi / 2) @ S(0.08, 0.3, 0.08), C('#FF8A1F'), 0.4)
    cyl(o, M @ T(0, 3.65, 0) @ S(0.55, 0.04, 0.55), INK, 0.6); cyl(o, M @ T(0, 4.0, 0) @ S(0.35, 0.35, 0.35), INK, 0.6)
    box(o, M @ T(0, 2.75, 0), 0.55, 0.08, 0.55, RED, 0.05, 0.3)

def popk(t, t0, d=0.35): return back(cl((t - t0) / d)) if t >= t0 else 0.0

def snowday(o, t, summer=0.0, snow=True):
    g = lerp((0.86, 0.9, 0.96), (0.45, 0.78, 0.35), summer)
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), tuple(g), gloss=0.2)
    ground(o, T(0, 0.01, 0) @ S(2.6, 0.02, 80), C('#9AA2B8'))
    for k in range(-3, 3):
        for s in (-1, 1):
            wc, rc = HOUSE_COLS[(k * 3 + (s > 0)) % 6]
            nhouse(o, s * 8.0, k * 7.0 - 4, C(wc), C(rc), -s * math.pi / 2, 0.0, string=False, seed=k + s)
    for x, z in ((-4.5, -14), (4.5, -18), (-4.5, 6), (4.5, 2)):
        pine(o, x, z, 1.1)
    if summer > 0.05:
        sph(o, T(18, 30, -60) @ S(5 * summer), C('#FFE27A'), 0.0, 2.5, shadow=False)
    if snow and summer < 0.5: snowfall(o, t, 0, 0, 8, 6, 40, 8)

def dayporch(o, t, summer=0.0):
    ground(o, T(0, -0.5, 0) @ S(60, 0.5, 60), lerp((0.86, 0.9, 0.96), (0.45, 0.78, 0.35), summer), gloss=0.25)
    nhouse(o, 0, -2.2, C('#F7A6B8'), C('#8E2E4C'), 0.0, 0.0, w=4.6, h=3.0, string=False)
    nhouse(o, -7, -4, C('#9AD3F5'), C('#34495E'), 0.3, 0.0, string=False)
    nhouse(o, 7, -4, C('#B8E986'), C('#6B3E1F'), -0.3, 0.0, string=False)
    box(o, T(0, 0.12, 0.2), 1.6, 0.12, 0.8, C('#9A7A5A'), 0.03, 0.3)
    pine(o, -3.0, 0.5, 0.9); pine(o, 3.2, 0.3, 0.8)
    if summer > 0.05:
        sph(o, T(12, 22, -50) @ S(4 * summer), C('#FFE27A'), 0.0, 2.5, shadow=False)
        for i in range(5):   # flowers pop
            sph(o, T(-2.2 + 1.1 * i, 0.15, 1.6) @ S(0.15 * summer), [RED, YEL, C('#FF6FD8'), C('#3BA8FF'), WHITE][i], 0.4)
    if summer < 0.5: snowfall(o, t, 0, 0, 6, 4, 30, 7)

def shades(o, Hd):
    for sx in (-1, 1): box(o, Hd @ T(sx * 0.15, 0.06, 0.36), 0.12, 0.07, 0.02, INK, 0.02, 0.95)
    box(o, Hd @ T(0, 0.08, 0.36), 0.3, 0.015, 0.02, INK, 0.01, 0.9)

def libext(o, t, light=1.0, reindeer=0.0, crowd=True, sign=False):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#DDE6F4'), gloss=0.25)
    sky(o, t)
    M = T(0, 0, -4)
    box(o, M @ T(0, 2.6, 0), 6.0, 2.6, 3.0, C('#D8C8A8'), 0.05, 0.2)
    box(o, M @ T(0, 5.35, 0), 6.4, 0.18, 3.3, C('#B8A888'), 0.04, 0.3)
    box(o, M @ T(0, 5.6, 0), 6.2, 0.08, 3.1, SNOW, 0.05, 0.2)
    box(o, M @ T(0, 0.15, 3.4), 6.2, 0.15, 0.5, C('#B8B8C0'), 0.03, 0.3)
    for x in (-4.5, -1.8, 1.8, 4.5):
        cyl(o, M @ T(x, 2.6, 3.2) @ S(0.3, 2.5, 0.3), C('#F2ECDC'), 0.3)
    box(o, M @ T(0, 4.6, 3.05), 2.6, 0.45, 0.05, C('#2F5D50'), 0.03, 0.4)
    for i in range(7):    # gold "letters"
        box(o, M @ T(-2.0 + 0.66 * i, 4.6, 3.12), 0.2, 0.26, 0.02, GOLD, 0.02, 0.9, 0.3, shadow=False)
    for x in (-3.0, 3.0):
        box(o, M @ T(x, 2.6, 3.02), 0.8, 1.1, 0.04, WARM, 0.02, 0.8, emis=1.6 * light, shadow=False)
    box(o, M @ T(0, 1.35, 3.03), 0.75, 1.35, 0.04, C('#6B3A1E'), 0.03, 0.4)
    for i in range(15):
        sph(o, M @ T(-6 + 0.85 * i, 5.15 - 0.15 * (i % 2), 3.25) @ S(0.1), BULBC[i % 6], 0.8, 1.7 * light, shadow=False)
    if sign:   # NO MILO sign by the door: red circle-slash over a braids face
        S0 = M @ T(1.2, 1.4, 3.3)
        box(o, S0 @ T(0, -0.6, 0), 0.04, 0.6, 0.04, INK, 0.02, 0.4)
        box(o, S0 @ T(0, 0.25, 0.0), 0.45, 0.45, 0.03, WHITE, 0.05, 0.3)
        box(o, S0 @ T(0, 0.22, 0.05), 0.2, 0.2, 0.01, SKIN, 0.05, 0.4, face=GRIN)
        box(o, S0 @ T(0, 0.43, 0.05), 0.22, 0.05, 0.01, C('#1E140E'), 0.02, 0.4)
        tor(o, S0 @ T(0, 0.22, 0.07) @ RX(math.pi / 2) @ S(0.36, 0.36, 0.3), RED, 0.4)
        box(o, S0 @ T(0, 0.22, 0.08) @ RZ(0.785), 0.36, 0.035, 0.01, RED, 0.01, 0.4)
    if reindeer > 0:
        for i, x in enumerate((-3.5, -1.5, 0.5)):
            rd(o, M @ T(x, 5.7 + 0.15 * abs(math.sin(t * 6 + i)) * reindeer, 0.8) @ RY(math.pi / 2), t, i)
        S1 = M @ T(2.8, 5.7, 0.8)
        box(o, S1 @ T(0, 0.45, 0), 1.1, 0.35, 0.6, RED, 0.12, 0.6)
        box(o, S1 @ T(0.9, 0.9, 0), 0.2, 0.3, 0.6, RED, 0.08, 0.6)
        for sz in (-1, 1): box(o, S1 @ T(0, 0.06, sz * 0.5), 1.3, 0.05, 0.05, GOLD, 0.03, 0.9)
        box(o, S1 @ T(-0.3, 0.95, 0), 0.5, 0.35, 0.5, C('#7A3A1E'), 0.2, 0.3)   # sack
    if crowd:
        for i, (nm, x, z) in enumerate((('granny', -2.0, 1.2), ('kid1', 1.5, 2.0), ('zoe', -0.6, 2.6), ('baker', 2.8, 1.0))):
            person(o, nm, nm, T(x, 0, z) @ RY(math.pi), {**walk(t + i, 6.0, 0.4)}, t)

def rd(o, M, t, i=0):
    """reindeer, facing +z of M"""
    col = C('#9A6A3A')
    box(o, M @ T(0, 0.75, 0), 0.25, 0.25, 0.5, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(o, M @ T(sx * 0.15, 0.3, sz * 0.38) @ RX(0.4 * math.sin(t * 10 + sx + i)), 0.06, 0.3, 0.06, C('#6B4226'), 0.04, 0.3)
    H = M @ T(0, 1.2, 0.55)
    box(o, H, 0.2, 0.2, 0.22, col, 0.1, 0.35, face=HAM)
    sph(o, H @ T(0, -0.05, 0.25) @ S(0.07), RED if i == 0 else INK, 0.8, 1.5 if i == 0 else 0.0)
    for sx in (-1, 1):
        A = H @ T(sx * 0.15, 0.25, 0) @ RZ(-sx * 0.4)
        box(o, A @ T(0, 0.22, 0), 0.03, 0.22, 0.03, C('#5A3A1E'), 0.02, 0.3)
        box(o, A @ T(sx * 0.12, 0.3, 0) @ RZ(sx * 1.0), 0.025, 0.12, 0.025, C('#5A3A1E'), 0.02, 0.3)

def dribble_dan(o, t, x, z, yaw=0.0, face=GRIN, pose=None):
    Hd = person(o, 'dan', 'dan', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, 'aR': -0.4, 'sR': 0.25, **(pose or {})}, t)
    return Hd

def hp(M):
    return tuple(float(v) for v in M[:3, 3])


# =====================================================================================
# Episode 18 timing (all from WORDS, so a re-voice keeps the cuts on the words)
def kk(t, a, b): return ease((t - a) / (b - a))
FL = lambda t, at_, d=0.3: {'flash': flashk(t, at_, d)}
def A(w, after=0.0): return at(w, after)
W_TRUE = A('true'); W_TEN = A('ten')
HU = [A('Huss'), A('Huss', A('Huss') + 0.1), A('Huss', A('Huss', A('Huss') + 0.1) + 0.1)]
L3 = A('But'); W_LOUD = A('loud', L3); W_STAYS = A('stays')
L4 = A('Grandma'); W_SUMMER = A('summer'); W_SUN = A('sunshine')
L5 = A('Dan', W_SUN); W_BB = A('basketballs', L5); W_RAINS = A('rains')
L6 = A('The', W_RAINS); W_CAKE = A('cake', L6); W_POPS = A('pops')
L7 = A('Me?'); W_IM = A("I'm", L7); W_BORN = A('born'); W_LOUD2 = A('loud', W_BORN)
N1 = A('Inside'); N1E = A('library') - 0.4
L9 = A('So', N1); L10 = A('But', L9); W_AT = A('at', L10)
L11 = A('Miss', L10); W_FLAKE = A('snowflake')
L12 = A('"One'); W_MILO = A('Milo', L12); W_OUT = A('out', W_MILO)
L13 = A('Everybody', W_OUT); W_SNOW = A('Snow', L13); W_BOOKS = A('Books', L13)
L14 = A('Then', W_BOOKS)
N2 = A('Inside', L14)
L16 = A('I', N2 + 1.0); W_WHISP = A('whisper', L16)
L17 = A('"Cookies!"', W_WHISP)
L18 = A('Cookies.', L17 + 0.3); W_FALL = A('Falling'); W_NEVER = A('never', W_FALL)
HELLY_T = A('What', W_NEVER); HELLY_E = A('bruv?')
L20 = A('Miss', HELLY_E); W_DESK = A('desk'); W_OUT2 = A('Out!"', W_DESK)
L21 = A('But', W_OUT2); W_DOOR = A('door', L21)
L22 = A('Everybody', W_DOOR); W_STOP = A('stop', L22); W_BUT = A('but', W_STOP)
L23 = A('The', W_BUT); W_KIDS = A('kids', L23)
PAT = A('Patryk')
L25 = A('Then', PAT); W_NOOD = A('Noodle', L25)
N3 = A('Bro', W_NOOD); W_EAT = A('eat', N3)
L27 = A('So', W_EAT); W_EVERY = A('"Everybody...', L27); W_EAT2 = A('eat!"', W_EVERY)
L28 = A('And', W_EAT2)
L29 = A('We', L28); W_EVEN = A('Even', L29)
L30 = A('Then', W_EVEN); W_JUMP = A('jumped', L30); W_SANG = A('sang', W_JUMP)
PAPA = A('Papa')
L32 = A('Now', PAPA)
L33 = A('But', L32); W_AND = A('and', L33); W_REIN = A('reindeer')
N4 = A('Inside', W_REIN)
from words import VO_END

def pileh(t):
    h = 0.55 * ramp(t, L18, L20) + 0.65 * ramp(t, L20, L22) + 0.25 * ramp(t, L22 + 1.5, L25)
    return h * (1.0 - ramp(t, W_EAT2 + 0.3, L30 - 0.2))

def nface_talk(t, a, b, base=HAM):
    return HAMSHOUT if tk(t, a, b, 5.0) else base

# ---------------------------------------------------------------- 1: hook (0 - L1 'ten')
def s01(t):   # overhead push down on Zoe whispering into her hands
    o = []
    snowday(o, t)
    whisper = t < W_TRUE + 0.2
    pz = {**idle(t), 'face': NEUTRAL if whisper else GIRLLAUGH, 'aL': -1.6 if whisper else -0.3, 'aR': -1.6 if whisper else -2.6, 'sL': -0.25, 'sR': -0.25 if whisper else 0.3, 'nod': 0.15 if whisper else -0.3}
    Hd = person(o, 'zoe', 'zoe', T(0, 0, 1.8), pz, t)
    whisp(o, hp(Hd @ T(0, -0.1, 0.5)), t, 0.4, 1.3)
    k = popk(t, W_TRUE, 0.4)
    if k > 0:   # a pony-sized glowing present pops next to her
        Mp = T(1.6, 0, 1.2) @ S(k)
        box(o, Mp @ T(0, 0.8, 0), 0.8, 0.8, 0.8, C('#B45CFF'), 0.08, 0.5)
        box(o, Mp @ T(0, 0.8, 0), 0.82, 0.8, 0.15, GOLD, 0.03, 0.8)
        box(o, Mp @ T(0, 0.8, 0), 0.15, 0.8, 0.82, GOLD, 0.03, 0.8)
        for sx in (-1, 1): sph(o, Mp @ T(sx * 0.25, 1.75, 0) @ S(0.28, 0.18, 0.18), GOLD, 0.8)
        magic(o, (1.6, 1.0, 1.4), t, W_TRUE)
    c = cam((0.0, 22.0, 13.0), (0.0, 1.0, 0.0), (0.4, 4.0, 8.4), (0.6, 1.6, 1.5), eout(t / 1.7), fov=46, t=t, shake=0.05 * pulse(t, W_TRUE, 0.3))
    return o, c, ENV_SNOWDAY, FL(t, W_TRUE, 0.25)

def s02(t):   # "...for ten seconds." close: Zoe hugs the present, a clock ring ticks
    o = []
    snowday(o, t)
    person(o, 'zoe', 'zoe', T(0, 0, 1.8) @ RY(0.5), {**idle(t), 'face': GIRLLAUGH, 'aL': -1.3, 'aR': -1.3, 'sL': 0.4, 'sR': 0.4}, t)
    Mp = T(1.6, 0, 1.2)
    box(o, Mp @ T(0, 0.8, 0), 0.8, 0.8, 0.8, C('#B45CFF'), 0.08, 0.5)
    box(o, Mp @ T(0, 0.8, 0), 0.82, 0.8, 0.15, GOLD, 0.03, 0.8)
    box(o, Mp @ T(0, 0.8, 0), 0.15, 0.8, 0.82, GOLD, 0.03, 0.8)
    for i in range(10):   # ten glowing ticks around the present
        on = (t - W_TEN) * 6 > i
        sph(o, T(1.6 + 1.3 * math.sin(i * 0.628), 1.0 + 1.3 * math.cos(i * 0.628), 2.1) @ S(0.1), C('#9FF4FF') if on else C('#5A6A7A'), 0.4, 2.0 if on else 0.0, shadow=False)
    c = cam((0.6, 2.2, 7.0), (0.8, 1.6, 1.5), (0.6, 2.1, 6.2), (0.8, 1.7, 1.5), kk(t, W_TRUE + 0.2, HU[0]), fov=46, t=t)
    return o, c, ENV_SNOWDAY, {}

# ---------------------------------------------------------------- {huss}: Dan dribbles, each huss a whisper-ball pops
def s03(t):
    o = []
    snowday(o, t)
    dribble_dan(o, t, 0, 1.0, 0.0, GRIN, {'bounce': 0.05 * abs(math.sin(t * 6.98))})
    ball(o, (0.75, dribble(t, HU[0] - 0.45, 0.9, 1.1), 1.2), 0.27, t * 4)
    for j, h in enumerate(HU):
        k = popk(t, h, 0.3)
        if k > 0: ball(o, (-1.6 + 1.6 * j, 0.6 + 2.2 * k * (1 - 0.2 * j), -0.5 - 0.3 * j), 0.27 + 0.1 * k, t * 3 + j)
        magic(o, (-1.6 + 1.6 * j, 2.6, -0.5), t, h, 1.0)
    for i, (nm, x) in enumerate((('kid1', -1.9), ('lil', 2.0))):
        pz = {**idle(t, i), 'face': GRIN if nm == 'kid1' else GIRLLAUGH, 'aL': -2.6 * max(pulse(t, h, 0.4) for h in HU), 'aR': -2.6 * max(pulse(t, h, 0.4) for h in HU), 'sL': 0.3, 'sR': 0.3,
              'bounce': 0.15 * max(pulse(t, h, 0.3) for h in HU)}
        person(o, nm, nm, T(x, 0, 0.6) @ RY(0.25 * (-1 if x > 0 else 1)), pz, t)
    shake = 0.05 * max(pulse(t, h, 0.25) for h in HU)
    c = cam((0.0, 1.6, 8.5), (0.0, 1.9, -1.0), (0.0, 1.3, 7.2), (0.0, 2.0, -1.0), kk(t, HU[0] - 0.2, L3), fov=50, t=t, shake=shake)
    return o, c, ENV_SNOWDAY, FL(t, HU[-1] + 0.1, 0.2)

# ---------------------------------------------------------------- 3: say it out loud -> forever
def s04(t):   # kid3 SHOUTS "snowman"; a giant snowman pops behind him
    o = []
    snowday(o, t)
    sh = t > L3 + 0.3
    Hd = person(o, 'kid3', 'kid3', T(0, 0, 1.5), {**idle(t), 'face': VSHOCK if tk(t, L3 + 0.3, W_LOUD + 0.3) else GRIN, 'aL': -2.4 * sh, 'aR': -2.4 * sh, 'sL': 0.4, 'sR': 0.4, 'nod': -0.2 * sh}, t)
    rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, L3 + 0.35)
    k = popk(t, W_LOUD + 0.2, 0.45)
    if k > 0: snowman(o, T(-1.8, 0, -1.5) @ S(k), 1.2); magic(o, (-1.8, 2.5, -1.0), t, W_LOUD + 0.2, 2.0)
    c = cam((0.4, 2.6, 9.6), (-0.3, 2.4, 1.0), (0.3, 2.6, 8.8), (-0.6, 2.6, 0.5), kk(t, L3 - 0.1, W_STAYS - 0.1), fov=48, t=t, shake=0.04 * pulse(t, W_LOUD + 0.2, 0.3))
    return o, c, ENV_SNOWDAY, FL(t, W_LOUD + 0.2, 0.2)

def s05(t):   # "it stays forever." low angle snowman towering; kid3 sighs, snow piles on his head
    o = []
    snowday(o, t)
    snowman(o, T(-1.8, 0, -1.5), 1.2)
    Hd = person(o, 'kid3', 'kid3', T(0, 0, 1.5) @ RY(-0.4), {**idle(t), 'face': SAD, 'nod': 0.2}, t)
    sph(o, Hd @ T(0, 0.45, 0) @ S(0.3 * ramp(t, W_STAYS, L4), 0.15 * ramp(t, W_STAYS, L4), 0.3 * ramp(t, W_STAYS, L4)), SNOW, 0.2)
    c = cam((1.4, 0.5, 6.4), (-0.8, 3.2, -0.5), (1.2, 0.45, 5.6), (-0.8, 3.5, -0.5), kk(t, W_STAYS - 0.1, L4 - 0.1), fov=52, t=t)
    return o, c, ENV_SNOWDAY, {}

# ---------------------------------------------------------------- 4: Grandma "summer"
SUM0 = W_SUN - 0.15
def summer_k(t): return ramp(t, SUM0, SUM0 + 0.35)
def s06(t):
    o = []
    su = summer_k(t)
    dayporch(o, t, su)
    w = W_SUMMER - 0.3 <= t <= W_SUMMER + 0.6
    Hd = person(o, 'granny', 'granny', T(0, 0.24, 0.6), {**idle(t), 'face': NEUTRAL if w else GIRLLAUGH, 'aL': -1.6 if w else -0.2, 'aR': -1.6 if w else -0.2, 'sL': -0.25, 'sR': -0.25}, t)
    whisp(o, hp(Hd @ T(0, -0.1, 0.5)), t, W_SUMMER - 0.2, 1.2)
    c = cam((-1.5, 2.6, 8.0), (0.0, 1.9, 0.4), (-1.0, 2.4, 6.8), (0.0, 2.0, 0.4), kk(t, L4 - 0.1, SUM0 - 0.4), fov=44, t=t)
    return o, c, env_mix(ENV_SNOWDAY, ENV_SUMMER, su), {}

def s07(t):   # sunshine: snow melts, grandma in shades, flowers
    o = []
    su = summer_k(t)
    dayporch(o, t, su)
    Hd = person(o, 'granny', 'granny', T(0, 0.24, 0.6), {**idle(t), 'face': GIRLLAUGH, 'aL': -2.6 * su, 'aR': -2.6 * su, 'sL': 0.3, 'sR': 0.3, 'bounce': 0.1 * abs(math.sin(t * 8)) * su}, t)
    if su > 0.5: shades(o, Hd)
    magic(o, (0, 2.6, 1.0), t, SUM0 + 0.1, 2.2, C('#FFE27A'))
    c = cam((0.8, 2.2, 5.2), (0.0, 2.2, 0.6), (0.6, 2.2, 4.4), (0.0, 2.3, 0.6), kk(t, SUM0 - 0.4, L5 - 0.1), fov=44, t=t)
    return o, c, env_mix(ENV_SNOWDAY, ENV_SUMMER, su), FL(t, SUM0 + 0.1, 0.3)

# ---------------------------------------------------------------- 5: Dan "basketballs"
_rb = random.Random(5)
BRAIN = [(_rb.uniform(-4, 4), _rb.uniform(-3, 3), _rb.random(), _rb.uniform(0.9, 1.3)) for _ in range(28)]
def s08(t):
    o = []
    snowday(o, t)
    w = W_BB - 0.3 <= t <= W_BB + 0.6
    Hd = dribble_dan(o, t, 0, 1.0, 0.0, NEUTRAL if w else GRIN, {'aL': -1.6 if w else -0.2, 'aR': -1.6 if w else -0.4, 'sL': -0.25, 'sR': -0.25 if w else 0.25, 'nod': 0.15 * w})
    whisp(o, hp(Hd @ T(0, -0.1, 0.5)), t, W_BB - 0.2, 1.2)
    c = cam((0.0, 2.3, 6.0), (0.0, 2.1, 1.0), (0.0, 2.3, 5.2), (0.0, 2.2, 1.0), kk(t, L5 - 0.1, W_RAINS - 0.1), fov=44, t=t)
    return o, c, ENV_SNOWDAY, {}

def s09(t):   # it rains basketballs
    o = []
    snowday(o, t, snow=False)
    k = ramp(t, W_RAINS - 0.1, W_RAINS + 0.3)
    dribble_dan(o, t, 0, 1.0, 0.0, GRIN, {'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3, 'bounce': 0.15 * abs(math.sin(t * 8))})
    for i, (nm, x) in enumerate((('kid1', -2.0), ('lil', 2.1))):
        person(o, nm, nm, T(x, 0, 0.4), {**idle(t, i), 'face': SHOCK if nm == 'kid1' else SCARED, 'aL': -2.8, 'aR': -2.8, 'sL': -0.2, 'sR': -0.2}, t)
    for x, z, ph, sp in BRAIN:
        if ph > k: continue
        u = (ph + (t - W_RAINS) * 0.8 * sp) % 1
        y = 0.27 + 7 * (1 - u) ** 1.4
        ball(o, (x, y, z), 0.27, t * 5 + ph * 9)
    c = cam((0.0, 1.0, 8.6), (0.0, 2.8, 0.0), (0.0, 0.9, 7.6), (0.0, 3.2, 0.0), kk(t, W_RAINS - 0.1, L6 - 0.1), fov=54, t=t, shake=0.03)
    return o, c, ENV_SNOWDAY, {}

# ---------------------------------------------------------------- 6: the baker "cake"
def s10(t):
    o = []
    bakery(o, t, 1.0)
    w = W_CAKE - 0.3 <= t <= W_CAKE + 0.6
    Hd = person(o, 'baker', 'baker', T(-1.5, 0, 0.4) @ RY(0.4), {**idle(t), 'face': NEUTRAL if w else GRIN, 'aL': -1.6 if w else -0.2, 'aR': -1.6 if w else -0.2, 'sL': -0.25, 'sR': -0.25, 'nod': 0.15 * w}, t)
    whisp(o, hp(Hd @ T(0, -0.1, 0.5)), t, W_CAKE - 0.2, 1.2)
    c = cam((-0.8, 2.3, 6.6), (-1.0, 2.0, 0.0), (-0.9, 2.3, 5.6), (-1.0, 2.1, 0.0), kk(t, L6 - 0.1, W_POPS - 0.6), fov=44, t=t)
    return o, c, env_mix(ENV_ROOMN, ENV_LIT, 0.6), {}

def s11(t):   # a giant cake pops out and pushes him back
    o = []
    bakery(o, t, 1.0)
    k = popk(t, W_POPS - 0.15, 0.45)
    if k > 0: cake(o, T(0.9, 0, 0.6), 1.25 * k)
    push = ramp(t, W_POPS - 0.15, W_POPS + 0.2)
    person(o, 'baker', 'baker', T(-1.5 - 0.8 * push, 0, 0.4) @ RY(0.4), {**idle(t), 'face': SHOCK if t < W_POPS + 0.5 else GRIN, 'aL': -2.6 * push, 'aR': -2.6 * push, 'sL': 0.3, 'sR': 0.3, 'lean': -0.2 * push}, t)
    magic(o, (0.9, 2.5, 1.0), t, W_POPS - 0.15, 2.2, C('#FFB4D8'))
    c = cam((-0.4, 1.0, 7.6), (0.0, 2.2, 0.4), (-0.4, 0.9, 6.8), (0.0, 2.4, 0.4), kk(t, W_POPS - 0.6, L7 - 0.1), fov=52, t=t, shake=0.05 * pulse(t, W_POPS - 0.1, 0.35))
    return o, c, env_mix(ENV_ROOMN, ENV_LIT, 0.6), FL(t, W_POPS - 0.15, 0.25)

# ---------------------------------------------------------------- 7: "Me? I can't whisper. I'm Milo. I was born loud."
def s12(t):   # Milo, player pose on the snowy street, smug lean
    o = []
    snowday(o, t)
    Hd = milo(o, t, 0.0, 1.5, 0.0, face=DETER if not tk(t, L7, W_IM - 0.1, 3.0) else GRIN, pose={'tilt': 0.15, 'sL': 0.45, 'sR': 0.45, 'aL': -0.25, 'aR': -0.25, 'lean': -0.08}, nface=HAM)
    c = cam((0.0, 1.0, 7.0), (0.0, 2.0, 1.5), (0.0, 1.0, 6.0), (0.0, 2.1, 1.5), kk(t, L7 - 0.1, W_IM - 0.1), fov=46, t=t)
    return o, c, ENV_SNOWDAY, {}

def s13(t):   # finger guns, then "born loud": shout rings knock the snow off the roofs
    o = []
    snowday(o, t, snow=t < W_LOUD2)
    sh = t > W_BORN
    fg = {'aR': -1.5, 'aL': -1.5, 'sL': -0.15, 'sR': -0.15} if not sh else {'aL': -2.5, 'aR': -2.5, 'sL': 0.35, 'sR': 0.35, 'nod': -0.2}
    Hd = milo(o, t, 0.0, 1.5, 0.0, face=(SHOCK if tk(t, W_BORN, W_LOUD2 + 0.3, 6.0) else GRIN) if sh else DETER, pose=fg, nface=SHOCK if sh else HAM, nbounce=0.15 * pulse(t, W_BORN, 0.4))
    if sh: rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, W_BORN, 4, sp=4.5)
    c = cam((0.6, 2.25, 5.4), (0.0, 2.15, 1.5), (0.5, 2.25, 4.6), (0.0, 2.2, 1.5), kk(t, W_IM - 0.1, N1 - 0.1), fov=42, t=t, shake=0.07 * (t > W_BORN) * (1 - ramp(t, W_LOUD2, W_LOUD2 + 0.6)))
    return o, c, ENV_SNOWDAY, FL(t, W_BORN, 0.25)

# ---------------------------------------------------------------- Noodle: "Inside voice, bro."
def noodle_cu(t, a, b, setf, env, x=0.0, z=1.5, cam_k=None, mface=GRIN, extra=None):
    o = []
    setf(o, t)
    milo(o, t, x, z, 0.0, face=mface, nface=nface_talk(t, a, b), narms=1.0 if a <= t <= b else 0.4, nbounce=0.06 * abs(math.sin(t * 9)) * (a <= t <= b))
    if extra: extra(o, t)
    p = nood_pt(x, z)
    k = kk(t, a - 0.2, b + 0.3) if cam_k is None else cam_k
    c = cam((p[0] + 0.75, p[1] + 0.08, p[2] + 1.7), (p[0] + 0.12, p[1] + 0.02, p[2]), (p[0] + 0.6, p[1] + 0.06, p[2] + 1.35), (p[0] + 0.12, p[1] + 0.04, p[2]), k, fov=40, t=t)
    return o, c, env, {}

N1B = A('bro.', N1)
def s14(t): return noodle_cu(t, N1, N1B + 0.5, lambda o, t: snowday(o, t), ENV_SNOWDAY, mface=GRIN)

# ---------------------------------------------------------------- 9: "So I'm banned from the library." (day exterior, NO MILO sign)
def s15(t):
    o = []
    libext(o, t, 0.3, crowd=False, sign=True)
    milo(o, t, 2.5, 0.4, -0.35, face=SAD, nface=SAD, pose={'nod': 0.15})
    c = cam((0.4, 2.1, 6.8), (1.8, 1.7, -0.3), (0.5, 2.1, 6.0), (1.8, 1.7, -0.3), kk(t, L9 - 0.1, L10 - 0.1), fov=44, t=t)
    return o, c, ENV_SNOWDAY, {}

# ---------------------------------------------------------------- 10: Christmas Eve story night... at the library
def s16(t):
    o = []
    libext(o, t, 1.0, crowd=True)
    c = cam((0.0, 6.0, 16.0), (0.0, 3.0, -2.0), (0.0, 3.0, 12.0), (0.0, 3.2, -2.0), kk(t, L10 - 0.1, W_AT - 0.1), fov=50, t=t)
    return o, c, ENV_EXT, {}

def s17(t):   # interior wide, Milo sneaks in
    o = []
    library(o, t)
    kids(o, t, face=HAPPY, look=(TBL[0], TBL[1]))
    shush(o, t, face=NEUTRAL)
    milo(o, t, 6.0 - 1.4 * ramp(t, W_AT, L11), 2.6, -0.8, face=GRIN, pose=walk(t, 6.0, 0.35), nface=HAM)
    c = cam((0.0, 3.6, 11.0), (0.0, 2.4, -2.0), (0.0, 3.2, 10.0), (0.0, 2.3, -2.0), kk(t, W_AT - 0.1, L11 - 0.1), fov=52, t=t)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 11: Miss Shush (LOW ANGLE) can hear a snowflake land
def s18(t):
    o = []
    library(o, t)
    shush(o, t, face=NEUTRAL)
    x, z = DESK[0], DESK[1] + 0.8
    c = cam((x + 1.8, 0.6, z + 5.6), (x, 2.4, z), (x + 1.6, 0.55, z + 4.9), (x, 2.5, z), kk(t, L11 - 0.1, W_FLAKE - 0.3), fov=48, t=t)
    return o, c, ENV_LIB, {}

def s19(t):   # a snowflake lands on the window sill; her head snaps toward it
    o = []
    library(o, t)
    snap = ramp(t, W_FLAKE + 0.2, W_FLAKE + 0.35)
    Hd = shush(o, t, face=ANGRY if snap > 0.5 else NEUTRAL, pose={'yaw': 0.45 * snap})
    fy = 2.6 - 0.9 * ramp(t, W_FLAKE - 0.3, W_FLAKE + 0.3)
    sph(o, T(DESK[0] + 0.6, fy, DESK[1] + 2.0) @ RZ(t) @ S(0.06), WHITE, 0.3, 1.5, shadow=False)
    p = hp(Hd)
    c = cam((p[0] + 0.3, p[1] + 0.1, p[2] + 3.4), (p[0] + 0.4, p[1] - 0.2, p[2]), (p[0] + 0.3, p[1] + 0.1, p[2] + 2.9), (p[0] + 0.4, p[1] - 0.2, p[2]), kk(t, W_FLAKE - 0.3, L12 - 0.1), fov=44, t=t, shake=0.02 * pulse(t, W_FLAKE + 0.3, 0.3))
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 12: "One sound from you, Milo... and you are out!"
def s20(t):
    o = []
    library(o, t)
    Hd = shush(o, t, DESK[0] + 1.6, 0, DESK[1] + 1.6, 0.9, ANGRY, {'aR': -1.6, 'sR': -0.1, 'nod': 0.1 * math.sin(t * 9) * tk(t, L12, W_MILO + 0.4)})
    c = cam((DESK[0] + 3.8, 0.7, DESK[1] + 6.4), (DESK[0] + 1.6, 2.5, DESK[1] + 1.6), (DESK[0] + 3.6, 0.65, DESK[1] + 5.8), (DESK[0] + 1.6, 2.6, DESK[1] + 1.6), kk(t, L12 - 0.1, W_MILO + 0.4), fov=48, t=t)
    return o, c, ENV_LIB, {}

def s21(t):   # Milo gulps, Noodle hides behind his braids
    o = []
    library(o, t)
    milo(o, t, face=BLUSH if t < W_OUT else SHOCK, nface=SHOCK, narms=1.0, pose={'sL': 0.1, 'sR': 0.1, 'nod': 0.1}, nbounce=-0.05)
    kids(o, t, face=SHOCK, skip=('granny', 'baker', 'kid1', 'dan'))
    c = cam((MILO0[0] + 0.3, 2.25, MILO0[1] + 4.4), (MILO0[0] + 0.15, 2.15, MILO0[1]), (MILO0[0] + 0.25, 2.25, MILO0[1] + 3.8), (MILO0[0] + 0.15, 2.2, MILO0[1]), kk(t, W_MILO + 0.4, L13 - 0.1), fov=42, t=t, shake=0.03 * pulse(t, W_OUT, 0.3))
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 13: wishes: whispers, snow inside, books fly
def s22(t):
    o = []
    library(o, t)
    kids(o, t, wsp=(L13 - 0.1, W_SNOW - 0.1), look=(TBL[0], TBL[1]))
    shush(o, t, face=HAPPY)
    c = cam((0.0, 2.6, 7.4), (0.0, 2.0, 0.5), (0.0, 2.5, 6.6), (0.0, 2.0, 0.5), kk(t, L13 - 0.1, W_SNOW - 0.1), fov=50, t=t)
    return o, c, ENV_LIB, {}

def s23(t):
    o = []
    library(o, t, snow=True)
    kids(o, t, face=GRIN, up=0.8, look=(TBL[0], TBL[1]))
    magic(o, (0, 5.5, -1.0), t, W_SNOW, 2.5)
    c = cam((0.0, 1.0, 8.0), (0.0, 4.0, -2.0), (0.0, 0.9, 7.0), (0.0, 4.6, -2.0), kk(t, W_SNOW - 0.1, W_BOOKS - 0.1), fov=56, t=t)
    return o, c, ENV_LIB, {}

def s24(t):
    o = []
    library(o, t, snow=True, books=ramp(t, W_BOOKS - 0.1, W_BOOKS + 0.4))
    kids(o, t, face=GRIN, up=1.0, cheer=0.6, look=(TBL[0], TBL[1]))
    c = cam((2.0, 3.4, 7.0), (0.0, 4.2, -2.0), (1.4, 3.6, 6.0), (0.0, 4.4, -2.0), kk(t, W_BOOKS - 0.1, L14 - 0.1), fov=54, t=t)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 14: "Then it was my turn." everyone turns to Milo
def s25(t):
    o = []
    library(o, t, books=1.0)
    kids(o, t, face=NEUTRAL)
    shush(o, t, face=ANGRY, yaw=0.6)
    milo(o, t, face=GRIN, nface=HAM)
    c = cam((MILO0[0], 2.4, MILO0[1] + 8.0), (MILO0[0], 2.0, MILO0[1]), (MILO0[0], 2.3, MILO0[1] + 5.0), (MILO0[0], 2.1, MILO0[1]), kk(t, L14 - 0.1, N2 - 0.1), fov=46, t=t)
    return o, c, ENV_LIB, {}

N2B = A('bro.', N2)
def s26(t): return noodle_cu(t, N2, N2B + 0.5, lambda o, t: library(o, t, books=1.0), ENV_LIB, MILO0[0], MILO0[1], mface=GRIN)

# ---------------------------------------------------------------- 16: "I tried my best whisper." cheeks puffing, shaking
def s27(t):
    o = []
    library(o, t, books=1.0)
    kids(o, t, face=SHOCK, skip=('granny', 'baker', 'kid1', 'dan', 'sis'))
    Hd = milo(o, t, face=DETER, nface=SCARED, narms=1.0, pose={'aL': -1.7, 'aR': -1.7, 'sL': -0.25, 'sR': -0.25, 'nod': 0.1, 'squash': 1.0 + 0.04 * math.sin(t * 40)})
    c = cam((MILO0[0], 2.25, MILO0[1] + 4.0), (MILO0[0], 2.2, MILO0[1]), (MILO0[0], 2.25, MILO0[1] + 3.3), (MILO0[0], 2.2, MILO0[1]), kk(t, L16 - 0.1, L17 - 0.05), fov=42, t=t, shake=0.02)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 17: "Cookies!" the shout
def s28(t):
    o = []
    library(o, t, books=1.0 - ramp(t, L17 + 0.1, L17 + 0.5), wobble=math.sin(t * 50) * pulse(t, L17, 0.6))
    kids(o, t, face=VSHOCK, skip=('granny', 'baker'), look=(MILO0[0], MILO0[1]))
    Hd = milo(o, t, face=SHOCK, nface=HAMSHOUT, narms=1.0, pose={'aL': -1.9, 'aR': -1.9, 'sL': 0.75, 'sR': 0.75, 'nod': -0.25}, nbounce=0.3 * pulse(t, L17, 0.5))
    rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, L17, 4, sp=4.5)
    c = cam((MILO0[0], 0.9, MILO0[1] + 4.4), (MILO0[0], 2.4, MILO0[1]), (MILO0[0], 0.9, MILO0[1] + 3.6), (MILO0[0], 2.5, MILO0[1]), kk(t, L17 - 0.05, L18 - 0.1), fov=50, t=t, shake=0.1 * (1 - ramp(t, L17, L18)))
    return o, c, ENV_LIB, FL(t, L17, 0.3)

# ---------------------------------------------------------------- 18: cookies. forever.
def s29(t):   # wide: cookies rain from the ceiling
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, ramp(t, L18 - 0.1, L18 + 0.4), pileh(t))
    kids(o, t, face=SHOCK, up=1.0)
    shush(o, t, face=VSHOCK if False else SHOCK)
    milo(o, t, face=SHOCK, nface=HAMSHOUT, pose={'nod': -0.3})
    c = cam((0.0, 3.4, 11.0), (0.0, 3.6, -2.0), (0.0, 3.2, 10.0), (0.0, 3.8, -2.0), kk(t, L18 - 0.1, W_FALL - 0.1), fov=54, t=t)
    return o, c, ENV_LIB, {}

def s30(t):   # kids catch cookies, laughing; then frightened as they keep coming
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, 1.0, pileh(t))
    late = t > W_NEVER
    kids(o, t, face=SHOCK if late else GRIN, cheer=0.0 if late else 0.8, up=0.6, skip=('granny', 'baker', 'kid3'))
    milo(o, t, face=SHOCK if late else GRIN, nface=HAM, pose={'nod': -0.3})
    c = cam((-1.0, 1.9, 7.0), (0.0, 2.6, 0.5), (-0.8, 1.9, 6.0), (0.0, 2.6, 0.5), kk(t, W_FALL - 0.1, HELLY_T - 0.3), fov=52, t=t)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- {helly}: hard cut, deadpan extreme close-up of Noodle, desaturated
def s31(t):
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, 1.0, pileh(t))
    milo(o, t, face=SHOCK, nface=HAMSHOUT if tk(t, HELLY_T, HELLY_E + 0.4, 2.2) else HAM, narms=0.0)
    p = nood_pt()
    cookie(o, T(p[0] + 0.02, p[1] + 0.22, p[2]) @ RZ(0.15), 0.8)   # one cookie landed on his head
    k = ease((t - HELLY_T + 0.3) / 2.8)
    c = cam((p[0], p[1] + 0.03, p[2] + 1.6), p, (p[0], p[1] + 0.03, p[2] + 1.05), p, k, fov=36, t=t, sway=0.2)
    return o, c, ENV_LIB, HELLY

# ---------------------------------------------------------------- 20: Miss Shush jumps on her desk (LOW ANGLE): "Milo! Out!"
def s32(t):
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, 1.0, pileh(t))
    j = cl((t - (L20 + 0.3)) / 0.5)
    y = 1.17 * j + 0.9 * math.sin(math.pi * j)
    x = DESK[0] + 0.0; z = DESK[1] + 0.8 - 0.8 * j
    yell = t > W_DESK
    shush(o, t, x, y, z, 0.6, ANGRY, {'aR': -1.6 if yell else -2.4 * j, 'aL': -0.3 if yell else -2.4 * j, 'sR': -0.1, 'sL': 0.3, 'nod': 0.15 * math.sin(t * 12) * yell, 'squash': 1 - 0.2 * pulse(t, L20 + 0.8, 0.25)})
    hy = pileh(t) + 0.45
    c = cam((x + 2.8, hy, z + 5.6), (x, 3.0, z), (x + 2.5, hy, z + 5.0), (x, 3.3, z), kk(t, L20 - 0.1, L21 - 0.1), fov=50, t=t, shake=0.05 * pulse(t, L20 + 0.8, 0.3) + 0.03 * yell)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 21: the pile rises, the door will not open
def s33(t):
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, 1.0, pileh(t))
    kids(o, t, face=SCARED)
    milo(o, t, face=SHOCK, nface=SHOCK)
    c = cam((0.0, 6.5, 10.0), (0.0, 1.0, -1.0), (0.0, 6.0, 9.0), (0.0, 1.0, -1.0), kk(t, L21 - 0.1, W_DOOR - 0.2), fov=54, t=t)
    return o, c, ENV_LIB, {}

def s34(t):
    o = []
    library(o, t, pile=pileh(t), door=0.04 * abs(math.sin(t * 20)))
    cookie_rain(o, t, 1.0, pileh(t), near=(7.0, 0, 2.0))
    for i, (nm, z) in enumerate((('dan', 2.2), ('baker', 3.0))):
        person(o, nm, nm, T(8.1, 0, z) @ RY(math.pi / 2), {**idle(t, i), 'face': ANGRY if nm == 'dan' else SHOCK, 'aL': -1.5, 'aR': -1.5, 'lean': 0.2 + 0.05 * math.sin(t * 20 + i)}, t)
    c = cam((5.0, 2.6, -1.6), (8.4, 1.7, 2.6), (5.4, 2.5, -1.0), (8.4, 1.7, 2.6), kk(t, W_DOOR - 0.2, L22 - 0.1), fov=50, t=t, shake=0.02)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 22: whispered "stop": cookies freeze... for ten seconds
FRZ0 = W_STOP + 0.2; FRZ1 = W_BUT + 0.5
def frz(t): return ramp(t, FRZ0, FRZ0 + 0.1) * (1 - ramp(t, FRZ1, FRZ1 + 0.15))
def s35(t):
    o = []
    library(o, t, pile=pileh(t))
    tf = t if t < FRZ0 else (FRZ0 + max(0.0, t - FRZ1) if t > FRZ1 else FRZ0)
    cookie_rain(o, tf, 1.0, pileh(t))
    kids(o, t, wsp=(L22, FRZ0 + 0.3), face=SAD)
    milo(o, t, face=SAD, nface=SAD, pose={'aL': -1.6, 'aR': -1.6, 'sL': -0.25, 'sR': -0.25} if L22 <= t <= FRZ0 + 0.3 else None)
    c = cam((0.0, 2.6, 8.0), (0.0, 2.4, 0.5), (0.0, 2.5, 7.0), (0.0, 2.4, 0.5), kk(t, L22 - 0.1, W_BUT - 0.1), fov=50, t=t)
    return o, c, ENV_LIB, {'sat': 1.08 - 0.6 * frz(t)}

def s36(t):
    o = []
    library(o, t, pile=pileh(t))
    tf = FRZ0 + max(0.0, t - FRZ1) if t > FRZ1 else FRZ0
    cookie_rain(o, tf, 1.0, pileh(t))
    kids(o, t, face=SAD, skip=('baker', 'granny', 'kid1', 'dan'))
    milo(o, t, face=SAD, nface=SAD)
    c = cam((MILO0[0] - 0.6, 2.3, MILO0[1] + 5.0), (MILO0[0] - 0.4, 2.1, MILO0[1]), (MILO0[0] - 0.5, 2.3, MILO0[1] + 4.3), (MILO0[0] - 0.4, 2.15, MILO0[1]), kk(t, W_BUT - 0.1, L23 - 0.1), fov=44, t=t)
    return o, c, ENV_LIB, {'sat': 1.08 - 0.6 * frz(t)}

# ---------------------------------------------------------------- 23: the bunny got buried; the kids yell his name
BUN = (3.6, -0.9)
def s37(t):
    o = []
    h = pileh(t)
    library(o, t, pile=h)
    cookie_rain(o, t, 1.0, h, near=(BUN[0], 0, BUN[1]))
    bunny(o, T(BUN[0], h - 0.5 - 0.8 * ramp(t, L23 + 0.5, W_KIDS), BUN[1]), t, SCARED, 0.0, 1.0)
    c = cam((BUN[0] - 0.4, h + 1.0, BUN[1] + 3.6), (BUN[0], h + 0.6, BUN[1]), (BUN[0] - 0.3, h + 0.9, BUN[1] + 3.0), (BUN[0], h + 0.6, BUN[1]), kk(t, L23 - 0.1, W_KIDS - 0.1), fov=44, t=t)
    return o, c, ENV_LIB, {}

def s38(t):   # kids yell (and {patryk})
    o = []
    h = pileh(t)
    library(o, t, pile=h)
    cookie_rain(o, t, 1.0, h)
    for i, (nm, x) in enumerate((('zoe', -0.6), ('kid1', 0.6))):
        Hd = person(o, nm, nm, T(x, 0, 2.5), {**idle(t, i), 'face': SCARED if nm == 'zoe' else SHOCK, 'aL': -2.2, 'aR': -2.2, 'sL': -0.35, 'sR': -0.35, 'nod': -0.25, 'bounce': 0.06 * abs(math.sin(t * 9)) * (t > PAT)}, t)
        if t > PAT: rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, PAT + 0.1 * i, 2, sp=6)
    c = cam((0.0, 2.3, 7.0), (0.0, 2.1, 2.5), (0.0, 2.3, 5.8), (0.0, 2.15, 2.5), kk(t, W_KIDS - 0.1, L25 - 0.1), fov=40, t=t, shake=0.04 * (t > PAT))
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 25: Noodle climbs on my shoulder
def s39(t):
    o = []
    h = pileh(t)
    library(o, t, pile=h)
    cookie_rain(o, t, 0.5, h)
    k = ramp(t, W_NOOD, N3 - 0.2)
    milo(o, t, face=SAD, nood=False, pose={'nod': 0.15})
    x, z = MILO0
    py = h + (1.88 - h) * k
    noodle(o, T(x + 0.5 + 0.3 * (1 - k), py, z + 0.3 * (1 - k)) @ S(0.5), {'face': DETER if False else HAM, 'arms': 1.0, 'bounce': 0.05 * abs(math.sin(t * 12))}, t=t)
    c = cam((x + 0.6, 2.1, z + 4.8), (x + 0.3, 1.9, z), (x + 0.5, 2.15, z + 4.1), (x + 0.3, 2.0, z), kk(t, L25 - 0.1, N3 - 0.1), fov=42, t=t)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- Noodle: "Bro... just eat them." (bites a cookie)
def s40(t):
    def extra(o, t):
        p = nood_pt()
        bite = t > W_EAT + 0.3
        cookie(o, T(p[0] + 0.02, p[1] - 0.13, p[2] + 0.2) @ RX(1.1), 0.42 if not bite else 0.3)
    return noodle_cu(t, N3, A('them.', N3) + 0.2, lambda o, t: library(o, t, pile=pileh(t)), ENV_LIB, mface=SAD, extra=extra)

# ---------------------------------------------------------------- 27: "So I shouted as loud as I could. Everybody... eat!"
def s41(t):   # inhale
    o = []
    library(o, t, pile=pileh(t))
    milo(o, t, face=DETER, nface=GRIN, pose={'lean': -0.15, 'squash': 1.0 + 0.06 * ramp(t, L27, W_EVERY), 'aL': -0.5, 'aR': -0.5})
    c = cam((MILO0[0], 2.2, MILO0[1] + 5.4), (MILO0[0], 2.1, MILO0[1]), (MILO0[0], 2.2, MILO0[1] + 4.0), (MILO0[0], 2.15, MILO0[1]), kk(t, L27 - 0.1, W_EVERY - 0.1), fov=44, t=t)
    return o, c, ENV_LIB, {}

def s42(t):   # LOW ANGLE hero shout
    o = []
    library(o, t, pile=pileh(t))
    cookie_rain(o, t, 1.0, pileh(t))
    Hd = milo(o, t, face=SHOCK if tk(t, W_EVERY, W_EAT2 + 0.4, 5) else GRIN, nface=HAMSHOUT, narms=1.0, pose={'aL': -1.9, 'aR': -1.9, 'sL': 0.75, 'sR': 0.75, 'nod': -0.2})
    rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, W_EVERY, 3, sp=4.5); rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, W_EAT2, 4, sp=4.5)
    hy = pileh(t) + 0.35
    c = cam((MILO0[0] + 1.2, hy, MILO0[1] + 3.8), (MILO0[0], 2.6, MILO0[1]), (MILO0[0] + 1.0, hy, MILO0[1] + 3.2), (MILO0[0], 2.7, MILO0[1]), kk(t, W_EVERY - 0.1, L28 - 0.1), fov=52, t=t, shake=0.08 * pulse(t, W_EAT2, 0.6))
    return o, c, ENV_LIB, FL(t, W_EAT2, 0.3)

# ---------------------------------------------------------------- 28: the whole library shouts with me
def s43(t):
    o = []
    library(o, t, pile=pileh(t))
    kids(o, t, face=VSHOCK if math.sin(t * 30) > 0 else GRIN, cheer=1.0)
    shush(o, t, face=SHOCK)
    milo(o, t, face=GRIN, nface=HAMSHOUT, narms=1.0, pose={'aL': -2.6, 'aR': -2.6, 'sL': 0.4, 'sR': 0.4})
    c = cam((0.0, 2.0, 9.6), (0.0, 2.3, 0.0), (0.0, 2.2, 8.4), (0.0, 2.4, 0.0), kk(t, L28 - 0.1, L29 - 0.1), fov=54, t=t, shake=0.03)
    return o, c, ENV_LIBW, {}

# ---------------------------------------------------------------- 29: we ate a mountain of cookies. Even Miss Shush.
def s44(t):
    o = []
    library(o, t, pile=pileh(t))
    kids(o, t, eat=1.0, look='cam')
    milo(o, t, face=GRIN if math.sin(t * 10) > 0 else HAPPY, nface=GRIN, pose={'aR': -1.9, 'sR': 0.15})
    c = cam((0.0, 7.0, 9.0), (0.0, 0.8, -0.5), (0.0, 5.0, 8.0), (0.0, 1.2, -0.5), kk(t, L29 - 0.1, W_EVEN - 0.1), fov=54, t=t)
    return o, c, ENV_LIBW, {}

def s45(t):
    o = []
    library(o, t, pile=pileh(t))
    ch = math.sin(t * 9) > 0
    Hd = shush(o, t, face=BLUSH if ch else GRIN, pose={'aR': -1.9, 'sR': 0.15})
    cookie(o, Hd @ T(0.2, -0.25, 0.45) @ RX(1.2), 1.0 - 0.4 * ramp(t, W_EVEN + 0.3, L30))
    p = hp(Hd)
    c = cam((p[0] + 0.4, p[1] + 0.1, p[2] + 3.8), (p[0], p[1] - 0.3, p[2]), (p[0] + 0.35, p[1] + 0.1, p[2] + 3.2), (p[0], p[1] - 0.25, p[2]), kk(t, W_EVEN - 0.1, L30 - 0.1), fov=44, t=t)
    return o, c, ENV_LIBW, {}

# ---------------------------------------------------------------- 30: the story-time potato jumps on the table and sings
CH = (3.2, -4.4); TB = (TBL[0], TBL[1])
def potato_at(t):
    j = cl((t - W_JUMP) / 0.6)
    x = CH[0] + (TB[0] - CH[0]) * j; z = CH[1] + (TB[1] - CH[1]) * j
    y = 0.72 + (0.98 - 0.72) * j + 1.4 * math.sin(math.pi * j)
    return x, y, z, j
def s46(t):
    o = []
    library(o, t, pile=pileh(t))
    kids(o, t, face=SHOCK, look=(TBL[0], TBL[1]), skip=('kid3', 'sis', 'lil', 'kid1'))
    x, y, z, j = potato_at(t)
    sing = ramp(t, W_SANG, W_SANG + 0.2) * (0.5 + 0.5 * math.sin(t * 11))
    potato(o, T(x, y, z) @ RY(-0.3 + 0.3 * j) @ S(0.62), t, GRIN, sing, 0.0)
    c = cam((2.4, 2.4, 5.2), (2.0, 1.9, -3.0), (2.0, 2.6, 4.6), (1.4, 2.0, -2.4), kk(t, L30 - 0.1, PAPA - 0.1), fov=48, t=t, shake=0.05 * pulse(t, W_JUMP + 0.6, 0.3))
    return o, c, ENV_LIBW, {}

# ---------------------------------------------------------------- {papa_fritas}: party
def s47(t):
    o = []
    library(o, t, books=0.6)
    sing = 0.5 + 0.5 * math.sin(t * 11)
    potato(o, T(TB[0], 0.98, TB[1]) @ S(0.62), t, GRIN, sing, 0.08 * math.sin(t * 6))
    notes(o, (TB[0] + 0.4, 2.7, TB[1] + 0.4), t, [PAPA + 0.2, PAPA + 0.8, PAPA + 1.4])
    kids(o, t, face=GRIN, dancek=1.0, look=(TBL[0], TBL[1]))
    confetti(o, (0, 7.0, 0.0), t - PAPA, n=70, seed=4, spread=6)
    c = cam((0.0, 3.0, 10.0), (0.4, 2.0, -1.5), (0.0, 2.8, 8.8), (0.4, 2.1, -1.5), kk(t, PAPA - 0.1, PAPA + 1.6), fov=52, t=t)
    return o, c, ENV_LIBW, {'flash': 0.08 * (0.5 + 0.5 * math.sin(t * 12))}

def s48(t):
    o = []
    library(o, t, books=0.6)
    milo(o, t, face=GRIN, nface=GRIN, narms=1.0, pose=dance(t, 0.4, GRIN), nbounce=0.1 * abs(math.sin(t * 9)))
    shush(o, t, MILO0[0] - 1.6, 0, MILO0[1] - 0.4, 0.3, GRIN, dance(t, 1.3, GRIN))
    bunny(o, T(MILO0[0] + 1.5, 0.25 * abs(math.sin(t * 7)), MILO0[1] + 0.2) @ RY(-0.4), t, GRIN, 1.0, 1.0)
    confetti(o, (0, 7.0, 1.0), t - PAPA - 0.5, n=60, seed=6, spread=6)
    c = cam((MILO0[0] - 0.2, 2.2, MILO0[1] + 7.0), (MILO0[0] - 0.2, 1.9, MILO0[1]), (MILO0[0] - 0.2, 2.1, MILO0[1] + 6.0), (MILO0[0] - 0.2, 1.9, MILO0[1]), kk(t, PAPA + 1.6, L32 - 0.1), fov=48, t=t)
    return o, c, ENV_LIBW, {}

# ---------------------------------------------------------------- 32: Now Miss Shush lets me in every night (fist bump, smug)
def s49(t):
    o = []
    library(o, t)
    bump = ramp(t, L32 + 0.4, L32 + 0.7)
    milo(o, t, MILO0[0], MILO0[1], -0.6, face=GRIN, nface=GRIN, pose={'aL': -1.4 * bump, 'sL': -0.1, 'tilt': 0.12})
    shush(o, t, MILO0[0] - 1.5, 0, MILO0[1] - 0.6, 0.9, GRIN, {'aR': -1.4 * bump, 'sR': -0.05})
    if t > L32 + 0.7: clapfx(o, (MILO0[0] - 0.75, 1.75, MILO0[1] + 0.05), t, L32 + 0.72, C('#FFF6C8'), 0.8)
    c = cam((MILO0[0] - 0.4, 2.2, MILO0[1] + 6.0), (MILO0[0] - 0.7, 1.9, MILO0[1] - 0.3), (MILO0[0] - 0.5, 2.2, MILO0[1] + 5.0), (MILO0[0] - 0.7, 2.0, MILO0[1] - 0.3), kk(t, L32 - 0.1, L33 - 0.1), fov=44, t=t)
    return o, c, ENV_LIB, {}

# ---------------------------------------------------------------- 33: she shouts her first wish... reindeer on the roof
def s50(t):
    o = []
    library(o, t)
    Hd = shush(o, t, DESK[0] + 1.6, 0, DESK[1] + 1.6, 0.6, VSHOCK if tk(t, L33 + 0.6, W_AND - 0.2, 5) else GRIN, {'aL': -2.6, 'aR': -2.6, 'sL': 0.35, 'sR': 0.35, 'nod': -0.2})
    if t > L33 + 0.6: rings(o, hp(Hd @ T(0, -0.1, 0.4)), t, L33 + 0.6, 4, sp=4.5, yaw=0.6)
    x, z = DESK[0] + 1.6, DESK[1] + 1.6
    c = cam((x + 2.6, 1.0, z + 6.0), (x, 2.6, z), (x + 2.4, 1.0, z + 5.4), (x, 2.8, z), kk(t, L33 - 0.1, W_AND - 0.1), fov=50, t=t, shake=0.05 * (t > L33 + 0.6))
    return o, c, ENV_LIB, {}

def s51(t):   # the ceiling thumps; everyone looks up
    o = []
    th = sum(pulse(t, W_AND + 0.25 * i, 0.15) for i in range(6))
    library(o, t, wobble=th)
    kids(o, t, face=SHOCK, up=1.0, skip=('granny', 'baker', 'kid1', 'dan'))
    milo(o, t, face=SHOCK, nface=SHOCK, pose={'nod': -0.4})
    c = cam((MILO0[0], 1.4, MILO0[1] + 5.0), (MILO0[0], 2.6, MILO0[1]), (MILO0[0], 1.3, MILO0[1] + 4.3), (MILO0[0], 2.8, MILO0[1]), kk(t, W_AND - 0.1, W_REIN - 0.1), fov=46, t=t, shake=0.05 * th)
    return o, c, ENV_LIB, {}

def s52(t):   # exterior: reindeer + sleigh on the library roof under the moon
    o = []
    libext(o, t, 1.0, reindeer=1.0, crowd=False)
    c = cam((4.0, 5.0, 9.0), (0.0, 6.4, -3.2), (3.4, 5.4, 7.8), (0.0, 6.5, -3.2), kk(t, W_REIN - 0.1, N4 - 0.1), fov=46, t=t)
    return o, c, ENV_EXT, {}

# ---------------------------------------------------------------- Noodle: "Inside voice, bro." (looking up at the ceiling)
N4B = A('bro.', N4)
def s53(t): return noodle_cu(t, N4, N4B + 0.5, lambda o, t: library(o, t, wobble=0.3 * pulse(t, N4 + 0.6, 0.2)), ENV_LIB, mface=SHOCK)

def s54(t): return s53(t)   # end card

END0 = VO_END + 0.3
TOTAL = round(END0 + 1.0, 2)
B = [0.0, W_TRUE + 0.2, HU[0] - 0.2, L3 - 0.1, W_STAYS - 0.1, L4 - 0.1, SUM0 - 0.4, L5 - 0.1, W_RAINS - 0.1, L6 - 0.1, W_POPS - 0.6, L7 - 0.1,
     W_IM - 0.1, N1 - 0.1, L9 - 0.1, L10 - 0.1, W_AT - 0.1, L11 - 0.1, W_FLAKE - 0.3, L12 - 0.1, W_MILO + 0.4, L13 - 0.1, W_SNOW - 0.1,
     W_BOOKS - 0.1, L14 - 0.1, N2 - 0.1, L16 - 0.1, L17 - 0.05, L18 - 0.1, W_FALL - 0.1, HELLY_T - 0.3, L20 - 0.1, L21 - 0.1, W_DOOR - 0.2,
     L22 - 0.1, W_BUT - 0.1, L23 - 0.1, W_KIDS - 0.1, L25 - 0.1, N3 - 0.1, L27 - 0.1, W_EVERY - 0.1, L28 - 0.1, L29 - 0.1, W_EVEN - 0.1,
     L30 - 0.1, PAPA - 0.1, PAPA + 1.6, L32 - 0.1, L33 - 0.1, W_AND - 0.1, W_REIN - 0.1, N4 - 0.1, END0, TOTAL]
B = [round(b, 2) for b in B]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26,
       s27, s28, s29, s30, s31, s32, s33, s34, s35, s36, s37, s38, s39, s40, s41, s42, s43, s44, s45, s46, s47, s48, s49, s50, s51, s52, s53, s54]
assert len(B) == len(FNS) + 1, (len(B), len(FNS))
assert all(B[i] < B[i + 1] for i in range(len(B) - 1)), B
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
CATCHPHRASE = ['Inside', 'voice,', 'bro.']
BIG_PHRASES = [['"Cookies!"'], ['Forever.'], ['"Everybody...', 'eat!"'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 18
