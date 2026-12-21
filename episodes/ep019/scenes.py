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
# Episode 19: "In this town, the faster you sled... the younger you get." (Sled Hill, Mayor Hush + rocket sled)
def kk(t, a, b): return ease((t - a) / (b - a))
FL = lambda t, at_, d=0.3: {'flash': flashk(t, at_, d)}
def A(w, after=0.0): return at(w, after)
from words import VO_END

# ---------------------------------------------------------------- hill (from ep011, adapted)
GRAYS = C('#8C8F98')
def mixc(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def hill_y(x, z):
    v = 1 - (x / 30.0) ** 2 - ((z + 26.0) / 18.0) ** 2
    return -10 + 16 * math.sqrt(v) if v > 0 else -99
def gy(x, z): return max(0.0, hill_y(x, z))
def hpine(o, x, z, s=1.0):
    y = gy(x, z)
    cyl(o, T(x, y + 0.4 * s, z) @ S(0.22 * s, 0.4 * s, 0.22 * s), C('#6B4226'), 0.2)
    for h, r in ((1.2, 1.3), (2.1, 1.0), (2.9, 0.7)):
        cone(o, T(x, y + h * s, z) @ S(r * s, 0.95 * s, r * s), C('#2E7D4A'), 0.3)
        cone(o, T(x, y + (h + 0.45) * s, z) @ S(r * 0.55 * s, 0.5 * s, r * 0.55 * s), SNOW, 0.3)

STAND = (5.6, -3.2)
def stand(o, t, steam=True):
    x, z = STAND
    box(o, T(x, 0.55, z), 1.5, 0.55, 0.6, C('#8B5A2B'), 0.05, 0.3)
    box(o, T(x, 1.13, z), 1.6, 0.05, 0.7, C('#F2ECDC'), 0.03, 0.3)
    for sx in (-1, 1): box(o, T(x + sx * 1.45, 1.8, z - 0.5), 0.06, 1.2, 0.06, C('#6B4226'), 0.03, 0.3)
    for i in range(6):
        box(o, T(x - 1.35 + 0.54 * i, 3.0, z - 0.1) @ RX(-0.35), 0.27, 0.05, 0.75, RED if i % 2 == 0 else WHITE, 0.03, 0.4)
    for i in range(4):
        mx = x - 0.9 + 0.6 * i
        cyl(o, T(mx, 1.3, z + 0.3) @ S(0.12, 0.13, 0.12), [C('#E23B3B'), C('#3BA8FF'), C('#35C25A'), YEL][i], 0.5)
        cyl(o, T(mx, 1.43, z + 0.3) @ S(0.1, 0.01, 0.1), C('#6B3A1E'), 0.3, shadow=False)
        if steam:
            for j in range(3):
                u = (t * 0.6 + j / 3 + i * 0.17) % 1
                sph(o, T(mx + 0.08 * math.sin(t * 3 + j + i), 1.5 + 0.8 * u, z + 0.3) @ S(0.07 * (1 - u) + 0.02), WHITE, 0.1, 0.3, shadow=False)
    box(o, T(x, 2.35, z + 0.62), 0.9, 0.22, 0.04, C('#6B3A1E'), 0.03, 0.4)
    for i in range(5): box(o, T(x - 0.6 + 0.3 * i, 2.35, z + 0.67), 0.09, 0.12, 0.01, WHITE, 0.01, 0.4, shadow=False)

FLAG = [(-1.6, 0.6), (1.6, 0.6)]
def hill(o, t, trees=True, sn=True, flags=True, stand_=True):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), SNOW, gloss=0.25)
    sph(o, T(0, -10, -26) @ S(30, 16, 18), SNOW, 0.25)
    # sled track down the middle (slightly bluish)
    for i in range(18):
        z = -24 + 1.3 * i; y = gy(0, z)
        box(o, T(0, y + 0.02, z), 1.0, 0.03, 0.7, C('#DDE7F7'), 0.03, 0.3, shadow=False)
    if trees:
        for (x, z, s) in [(-9, -4, 1.3), (9.5, -6, 1.4), (-12, -12, 1.5), (12, -13, 1.3), (-6.5, -16, 1.2), (7, -18, 1.3),
                          (-15, 2, 1.4), (15, 1, 1.5), (-7.5, -24, 1.0), (8.0, -25, 1.1), (-8, 5, 1.2), (9, 6, 1.3)]:
            hpine(o, x, z, s)
    if flags:
        for x, z in FLAG:   # finish line flags
            cyl(o, T(x, 1.0, z) @ S(0.05, 1.0, 0.05), C('#C9CED8'), 0.7)
            box(o, T(x + 0.3 * (1 if x < 0 else -1), 1.75, z), 0.3, 0.2, 0.02, RED, 0.02, 0.4)
        for i in range(8):
            box(o, T(-1.4 + 0.4 * i, 0.03, 0.6), 0.2, 0.02, 0.12, INK if i % 2 else WHITE, 0.01, 0.3, shadow=False)
    if stand_: stand(o, t)
    if sn: snowfall(o, t, 0, -2, 9, 7, 36, 8)

def path(u, x=0.0):
    """point on the sled track: u 0 = near the top, 1 = past the finish"""
    z = -24.0 + 25.0 * u
    y = gy(x, z)
    dy = gy(x, z + 0.3) - gy(x, z - 0.3)
    return x, y, z, math.atan2(-dy, 0.6)

def sled(o, M, col=None):
    col = col or RED
    box(o, M @ T(0, 0.22, 0), 0.45, 0.05, 0.9, col, 0.05, 0.7)
    for s in (-1, 1):
        box(o, M @ T(s * 0.38, 0.08, 0), 0.03, 0.06, 0.95, C('#C9CED8'), 0.02, 0.9)
        box(o, M @ T(s * 0.38, 0.16, 0.95) @ RX(0.8), 0.03, 0.1, 0.03, C('#C9CED8'), 0.02, 0.9)

def rocket(o, M, t, fire=0.0, brake=True, bk=0.0):
    """rocket sled: long silver sled with a rocket behind the seat (exhaust to -z)"""
    box(o, M @ T(0, 0.22, 0.2), 0.5, 0.06, 1.2, C('#7A1FD1'), 0.05, 0.7)
    for s in (-1, 1):
        box(o, M @ T(s * 0.42, 0.08, 0.2), 0.035, 0.06, 1.25, GOLD, 0.02, 0.9)
        box(o, M @ T(s * 0.42, 0.18, 1.45) @ RX(0.8), 0.035, 0.12, 0.035, GOLD, 0.02, 0.9)
    R = M @ T(0, 0.62, -1.05) @ RX(math.pi / 2)
    cyl(o, R @ S(0.34, 0.55, 0.34), C('#D8DCE6'), 0.9)
    cyl(o, R @ T(0, -0.25, 0) @ S(0.35, 0.06, 0.35), RED, 0.6)
    for a in (0, 2.09, 4.19):
        box(o, M @ T(0.42 * math.cos(a), 0.62 + 0.42 * math.sin(a), -1.45) @ RZ(a), 0.18, 0.04, 0.2, RED, 0.03, 0.6)
    cone(o, M @ T(0, 0.62, -1.7) @ RX(math.pi / 2) @ S(0.26, 0.15, 0.26), C('#4A4A55'), 0.6)
    if fire > 0:
        fl = fire * (0.85 + 0.25 * math.sin(t * 47))
        cone(o, M @ T(0, 0.62, -1.75 - 0.9 * fl) @ RX(-math.pi / 2) @ S(0.28, 0.9 * fl, 0.28), C('#FF8A1F'), 0.0, 2.6, shadow=False)
        cone(o, M @ T(0, 0.62, -1.75 - 0.5 * fl) @ RX(-math.pi / 2) @ S(0.16, 0.5 * fl, 0.16), C('#FFF1A8'), 0.0, 3.2, shadow=False)
    if brake:   # little brake lever on the right; bk 0..1 = it snaps off and falls
        Bm = M @ T(0.5, 0.35 - 0.6 * bk * bk, 0.6 + 0.3 * bk) @ RZ(-0.3 - 2.5 * bk)
        box(o, Bm @ T(0, 0.18, 0), 0.03, 0.18, 0.03, C('#4A4A55'), 0.02, 0.6)
        sph(o, Bm @ T(0, 0.38, 0) @ S(0.06), RED, 0.6)

def trail(o, t, t0, t1, x=0.0, upto=1.0, fire=True, fade=6.0):
    """fire trail on the snow behind the rocket"""
    rnd = random.Random(5)
    for i in range(60):
        u = i / 60 * upto
        tb = t0 + (t1 - t0) * math.sqrt(u)
        if tb > t: continue
        age = t - tb
        if age > fade: continue
        _, y, z, _ = path(u, x)
        k = 1 - age / fade
        s = (0.18 + 0.12 * rnd.random()) * (0.6 + 0.4 * math.sin(t * 20 + i)) * k
        sph(o, T(x + rnd.uniform(-0.4, 0.4), y + 0.15 + 0.2 * rnd.random(), z) @ S(s), C('#FF8A1F') if i % 2 else C('#FFD23F'), 0.0, 2.4, shadow=False)

def speedlines(o, p, t, n=10, L=2.0, dirz=1.0):
    rnd = random.Random(int(t * 15))
    for i in range(n):
        box(o, T(p[0] + rnd.uniform(-0.9, 0.9), p[1] + rnd.uniform(0.3, 1.8), p[2] - dirz * rnd.uniform(0.5, 2.5)), 0.015, 0.015, L * 0.5, WHITE, 0.01, 0.2, 0.8, shadow=False)

def snowspray(o, p, t, t0, n=16, dur=0.9):
    d = t - t0
    if d < 0 or d > dur: return
    rnd = random.Random(int(t0 * 77))
    for i in range(n):
        a = rnd.uniform(-1.2, 1.2) + math.pi / 2 * (1 if i % 2 else -1)
        r = 1.6 * eout(d / dur) * rnd.uniform(0.5, 1.0)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + 0.2 + 1.2 * math.sin(math.pi * d / dur) * rnd.random(), p[2] + math.sin(a) * r * 0.5) @ S(0.1 * (1 - d / dur) + 0.03), WHITE, 0.2, 0.3, shadow=False)

# ---------------------------------------------------------------- ages
def aged(name, key, sc=None, hair=None, extra=None):
    d = dict(CHARS[name]); d.update(extra or {})
    if sc is not None: d['scale'] = sc
    if hair is not None: d['hair'] = hair
    CHARS[key] = d
    return key
CHARS['grandpa'] = dict(CHARS['adult1'], shirt=C('#8A6A4A'), pants=C('#4A4A55'), hair=C('#EDEDF2'), hairstyle='short', face=HAPPY, scale=1.05)
aged('grandpa', 'teen', 0.98, C('#4A2E1A'), {'shirt': C('#FF5D8F'), 'face': GRIN})
aged('mail', 'mailkid', 0.62)
aged('dan', 'babydan', 0.48)
aged('kid1', 'babykid1', 0.48)
aged('granny', 'grannygirl', 0.72, C('#6B3E1F'))
CHARS['babymayor'] = dict(CHARS['mayor'], scale=0.5)
CHARS['oldmilo'] = dict(CHARS['milo'], hair=C('#DCDCE2'))
CHARS['agemilo'] = dict(CHARS['milo'])
BIGHEAD = T(0, 0.12, 0) @ S(1.5)

def guy(o, name, root, pose, t, head=None):
    """person + extras by character (diapers, beards, caps, hats)"""
    d = CHARS[name]; baby = name.startswith('baby')
    Hd = person(o, name, head or name, root, pose, t, head_off=BIGHEAD if baby else None)
    sc = d.get('scale', 1.0)
    R = root @ T(0, pose.get('bounce', 0.0), 0) @ S(sc)
    if baby:   # diaper
        box(o, R @ T(0, 0.88, 0), 0.5, 0.2, 0.3, WHITE, 0.12, 0.3)
        sph(o, R @ T(0.3, 0.98, 0.31) @ S(0.06), C('#7AC8FF'), 0.6)
    if name == 'babymayor':   # giant top hat
        cyl(o, Hd @ T(0, 0.42, 0) @ S(0.95, 0.04, 0.95), C('#18181C'), 0.7)
        cyl(o, Hd @ T(0, 1.15, 0) @ S(0.62, 0.72, 0.62), C('#18181C'), 0.7)
        cyl(o, Hd @ T(0, 0.6, 0) @ S(0.63, 0.12, 0.63), C('#7A1FD1'), 0.6)
    if name in ('grandpa', 'oldmilo') or (name == 'agemilo' and d.get('beard', 0) > 0.05):
        b = 1.0 if name != 'agemilo' else d['beard']
        box(o, Hd @ T(0, -0.3 - 0.12 * b, 0.28), 0.3 * b + 0.05, 0.16 * b + 0.04, 0.1, WHITE, 0.1, 0.2)
        box(o, Hd @ T(0, -0.08, 0.36), 0.18 * b, 0.04, 0.02, WHITE, 0.03, 0.2, shadow=False)
    if name in ('grandpa', 'oldmilo'):
        for sx in (-1, 1): tor(o, Hd @ T(sx * 0.15, 0.05, 0.36) @ RX(math.pi / 2) @ S(0.1, 0.1, 0.25), C('#2A2A30'), 0.6)
        box(o, Hd @ T(0, 0.05, 0.36), 0.05, 0.015, 0.01, C('#2A2A30'), 0.01, 0.6)
    if name in ('mail', 'mailkid'):
        box(o, Hd @ T(0, 0.42, 0.02), 0.4, 0.1, 0.38, C('#24345A'), 0.06, 0.4)
        box(o, Hd @ T(0, 0.34, 0.42), 0.38, 0.03, 0.12, C('#24345A'), 0.02, 0.4)
    if name == 'teen':   # backwards cap
        box(o, Hd @ T(0, 0.42, 0), 0.4, 0.09, 0.38, C('#35C25A'), 0.07, 0.4)
        box(o, Hd @ T(0, 0.36, -0.46), 0.36, 0.03, 0.12, C('#35C25A'), 0.02, 0.4)
    if name == 'dan' or name == 'babydan': headband(o, Hd)
    return Hd

def cane(o, root, sc=1.0):
    cyl(o, root @ S(sc) @ T(0.78, 0.5, 0.25) @ S(0.04, 0.5, 0.04), C('#8B5A2B'), 0.4)
    box(o, root @ S(sc) @ T(0.7, 1.0, 0.25), 0.1, 0.04, 0.04, C('#8B5A2B'), 0.03, 0.4)

SEAT = dict(lL=-1.45, lR=-1.45)
def sledder(o, name, u, t, face=GRIN, x=0.0, back=False, col=None, rock=None, pose=None, nood=False, nface=HAM, yoff=0.0):
    """character sitting on a sled at track position u; back=True: facing uphill"""
    px, py, pz, pitch = path(u, x)
    M = T(px, py + yoff, pz) @ RX(pitch)
    if rock is not None: rocket(o, M, t, **rock)
    else: sled(o, M, col)
    yaw = math.pi if back else 0.0
    sc = CHARS[name].get('scale', 1.0)
    p = {**idle(t), **SEAT, 'face': face, 'aL': -0.9, 'aR': -0.9, 'sL': 0.3, 'sR': 0.3, **(pose or {})}
    R = M @ T(0, 0.27 - 0.46 * sc, 0.0) @ RY(yaw)
    Hd = guy(o, name, R, p, t)
    if nood:
        noodle(o, R @ S(sc) @ T(0.5, 1.88, 0.02) @ S(0.5), {'face': nface, 'arms': 1.0}, t=t)
    return (px, py, pz), Hd

def standp(x, z): return T(x, gy(x, z), z)

def milo2(o, t, x, z, yaw=0.0, face=GRIN, pose=None, nood=True, nface=HAM, narms=0.3, nb=0.0, name='milo'):
    pz = {**idle(t), 'face': face, **(pose or {})}
    R = standp(x, z) @ RY(yaw)
    Hd = guy(o, name, R, pz, t)
    if name == 'oldmilo': cane(o, R)
    if nood:
        sc = CHARS[name].get('scale', 1.0)
        noodle(o, R @ S(sc) @ T(0.5, 1.88 + nb + (0.0 if name != 'oldmilo' else -0.04), 0.02) @ S(0.5), {'face': nface, 'arms': narms}, t=t)
    return Hd

def npt(x, z, yaw=0.0, name='milo'):
    sc = CHARS[name].get('scale', 1.0)
    M = standp(x, z) @ RY(yaw) @ S(sc) @ T(0.5, 1.88 + 0.33 * 0.5, 0.02)
    return hp(M)

def nface_talk(t, a, b, base=HAM):
    return HAMSHOUT if tk(t, a, b, 5.0) else base

TOP = (0.0, -24.6)
def ncu(t, a, b, setf, env, x=TOP[0], z=TOP[1], name='milo', mface=GRIN, post=None, mpose=None, nbase=HAM):
    o = []
    setf(o, t)
    milo2(o, t, x, z, 0.0, face=mface, nface=nface_talk(t, a, b, nbase), narms=1.0 if a <= t <= b else 0.4, nb=0.06 * abs(math.sin(t * 9)) * (a <= t <= b), name=name, pose=mpose)
    p = npt(x, z, 0.0, name)
    k = kk(t, a - 0.2, b + 0.3)
    c = cam((p[0] + 0.75, p[1] + 0.08, p[2] + 1.7), (p[0] + 0.12, p[1] + 0.02, p[2]), (p[0] + 0.6, p[1] + 0.06, p[2] + 1.35), (p[0] + 0.12, p[1] + 0.04, p[2]), k, fov=40, t=t)
    return o, c, env, post or {}

SPECT = [('zoe', -3.4, -0.6), ('lil', -4.5, 0.6), ('kid1', 3.2, -0.2), ('granny', -2.7, 1.6), ('baker', 3.9, 1.3), ('kid3', -5.2, -1.6), ('sis', 2.5, 2.0), ('dad', 4.8, -0.9)]
def crowd(o, t, face=HAPPY, skip=(), cheer=0.0, look=(0.0, 0.2), shout=0.0, dancek=0.0, up=0.0):
    for i, (nm, x, z) in enumerate(SPECT):
        if nm in skip: continue
        yaw = 0.0 if look == 'cam' else faceto(x, z, look[0], look[1])
        f = face
        if f == GRIN and nm in ('zoe', 'lil', 'granny', 'sis'): f = GIRLLAUGH
        if f in (SHOCK, VSHOCK) and nm in ('zoe', 'lil', 'sis', 'granny'): f = SCARED
        if f == HAPPY and nm in ('zoe', 'lil', 'sis'): f = GIRL
        pz = {**idle(t, i), 'face': f, 'nod': -0.35 * up}
        if cheer > 0: pz.update(aL=-2.6 * cheer, aR=-2.6 * cheer, sL=0.3, sR=0.3, bounce=abs(math.sin(t * 8 + i)) * 0.2 * cheer)
        if shout > 0: pz.update(aL=-1.7, aR=-1.7, sL=-0.35, sR=-0.35, face=VSHOCK if nm not in ('zoe', 'lil', 'sis', 'granny') else SCARED, lean=-0.1)
        if dancek > 0: pz.update(dance(t, i, f))
        person(o, nm, nm, T(x, 0, z) @ RY(yaw), pz, t)

ENV_HILL = env_mix(ENV_DAY, ENV_GLOOM, 0.12)
ENV_HOT = env_mix(ENV_HILL, ENV_GOLD, 0.5)
ENV_EVE = env_mix(ENV_DAY, ENV_GOLD, 0.85)

def u_of(t, t0, t1, p=2.0, u0=0.0, u1=1.0):
    k = cl((t - t0) / (t1 - t0))
    return u0 + (u1 - u0) * (k ** p)

def follow(p, t, side=3.0, back=6.5, up=2.2, fov=46, shake=0.0, ahead=True):
    """camera ahead of a sled looking back up at it"""
    e = (p[0] + side, p[1] + up, p[2] + (back if ahead else -back))
    g = (p[0], p[1] + 1.0, p[2])
    return cam(e, g, e, g, 0.0, fov=fov, t=t, shake=shake)

# ---------------------------------------------------------------- timing
W_YOUNG = A('younger')
HU = [A('Huss'), A('Huss', A('Huss') + 0.1), A('Huss', A('Huss', A('Huss') + 0.1) + 0.1)]
L3 = A('But'); W_AND3 = A('and', L3); W_BABY = A('baby', L3)
L4 = A('Grandpa'); W_COMES = A('comes', L4); W_TEEN = A('teenager')
L5 = A('The', W_TEEN); W_AND5 = A('and', L5); W_SIX = A('six', L5)
L6 = A('Dan', W_SIX); W_AND6 = A('and', L6); W_DIAPER = A('diaper'); W_DRIB = A('dribbling')
L7 = A('Me?'); W_PERFECT = A('perfect'); W_JUST = A('just', W_PERFECT); W_COOL = A('cool')
N1 = A('Bro'); N1E = A('scared')
L9 = A('Then', N1E); W_ROCKET = A('rocket', L9)
L10 = A("I'm", L9); W_TODAY = A('Today', L10); W_FOREVER = A('forever', L10)
L11 = A('Nobody'); W_BRAKES = A('brakes')
L12 = A('He', W_BRAKES); W_BLAST = A('blasted'); W_SNOW = A('snow', W_BLAST); W_FIRE = A('fire', W_BLAST)
L13 = A('He', W_FIRE + 0.1); W_TINY = A('tiny'); W_GIANT = A('giant', W_TINY)
HELLY_T = A('What', W_GIANT); HELLY_E = A('bruv')
L15 = A('But', HELLY_E); W_STRAIGHT = A('straight', L15); W_BUNNY = A('bunny', W_STRAIGHT)
PAT = A('Patryk')
L17 = A('Only', PAT); W_MINE = A('Mine', L17)
N2 = A('Bro', W_MINE); W_GOB = A('go', N2); N2E = A('backwards', N2)
L19 = A('So', N2E); W_PUSHED = A('pushed', L19)
L20 = A('Backwards', W_PUSHED); W_ZOOM = A('zoomed'); W_TWEN = A('twenties')
L21 = A('I', W_TWEN); W_GRAB = A('grabbed'); W_BOTTOM = A('bottom')
L22 = A('And', W_BOTTOM); W_STOPPED = A('stopped', L22); W_NINETY = A('ninety'); W_STILL = A('Still', W_NINETY); W_DRIP = A('drip')
L23 = A('The', W_DRIP); W_CHEER = A('cheered'); W_POTATO = A('potato', W_CHEER); W_SANG = A('sang', W_POTATO)
PAPA = A('Papa')
L25 = A('Now', PAPA); W_HURTS = A('hurts', L25); W_BED = A('bed', L25)
N3 = A('Bro', W_BED); N3E = A('old', N3)
L27 = A('And', N3E); W_GOT = A('got', L27); W_RBACK = A('rocket', L27)

# ---------------------------------------------------------------- 1: hook — overhead push down onto the hill, granny zooms down
G1 = (0.5, 1.6)   # granny sled run window
def s01(t):
    o = []
    hill(o, t)
    sledder(o, 'granny', u_of(t, 0.0, 1.55, 1.6, 0.35, 0.98), t, GIRLLAUGH, x=0.0, col=C('#3BA8FF'), pose={'aL': -2.4, 'aR': -2.4})
    sledder(o, 'kid3', u_of(t, -0.6, 1.6, 1.4, 0.0, 0.7), t, GRIN, x=-1.6, col=GREEN)
    sledder(o, 'zoe', u_of(t, -0.2, 2.2, 1.4, 0.0, 0.55), t, GIRLLAUGH, x=1.7, col=YEL)
    crowd(o, t, HAPPY, skip=('zoe', 'kid3', 'granny'))
    c = cam((2.0, 26.0, 12.0), (0.0, 2.0, -8.0), (2.5, 6.5, 9.5), (0.0, 1.4, -1.0), eout(t / 1.6), fov=48, t=t)
    return o, c, ENV_HILL, {}

def s02(t):   # "the younger you get": granny lands -> poof -> a little girl
    o = []
    hill(o, t)
    crowd(o, t, SHOCK if t > W_YOUNG else HAPPY, skip=('granny',), look=(0.0, 0.6))
    T0 = W_YOUNG - 0.05
    nm = 'granny' if t < T0 else 'grannygirl'
    sledder(o, nm, 0.98 + 0.02 * cl((t - 1.6) / 0.4), t, GIRLLAUGH, col=C('#3BA8FF'), pose={'aL': -2.6, 'aR': -2.6, 'bounce': 0.1 * pulse(t, T0 + 0.1, 0.3)})
    puff(o, (0.0, 1.0, 0.95), t, T0, 20, 1.3)
    c = cam((1.2, 2.4, 7.2), (0.0, 1.0, 0.8), (1.0, 2.0, 5.6), (0.0, 0.9, 0.8), kk(t, 1.6, 2.4), fov=44, t=t, shake=0.05 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0, 0.25)

# ---------------------------------------------------------------- {huss}: Dan dribbles at the finish line, then the crowd bounces
def dan_drib(o, t, x, z, yaw=0.0, face=GRIN, name='dan', b0=0.0, per=0.45, sled_=False):
    sc = CHARS[name]['scale']
    R = T(x, 0, z) @ RY(yaw)
    bh = dribble(t, b0, per, 1.0 * sc / 1.05)
    guy(o, name, R, {**idle(t), 'face': face, 'aR': -0.5 + 0.35 * (bh < 0.5), 'sR': 0.25, 'bounce': 0.04 * abs(math.sin(t * 7))}, t)
    bp = R @ T(0.75 * sc, 0, 0.35 * sc)
    ball(o, (float(bp[0, 3]), bh, float(bp[2, 3])), 0.27, t * 6)

def s03(t):
    o = []
    hill(o, t)
    dan_drib(o, t, 0.0, 0.4, 0.0, GRIN if (t - HU[0]) % 0.9 > 0.35 else VSHOCK, b0=HU[0] - 0.22, per=0.45)
    crowd(o, t, GRIN, look=(0.0, 0.4), skip=('kid3', 'lil'))
    c = cam((0.3, 2.0, 6.4), (0.0, 1.5, 0.4), (0.3, 1.9, 5.6), (0.0, 1.5, 0.4), kk(t, HU[0] - 0.2, HU[1] - 0.1), fov=44, t=t, shake=0.05 * pulse(t, HU[0], 0.3))
    return o, c, ENV_HILL, FL(t, HU[0], 0.2)

def s04(t):   # everyone on the hill bounces on the huss beats
    o = []
    hill(o, t)
    b = sum(pulse(t, h, 0.4) for h in HU)
    for i, (nm, x, z) in enumerate(SPECT):
        person(o, nm, nm, T(x, 0.5 * b, z) @ RY(faceto(x, z, 0, 0.4)), {**idle(t, i), 'face': GRIN if nm not in ('zoe', 'lil', 'granny', 'sis') else GIRLLAUGH, 'aL': -2.6 * b, 'aR': -2.6 * b, 'sL': 0.3, 'sR': 0.3}, t)
    dan_drib(o, t, 0.0, 0.4, 0.0, VSHOCK if b > 0.3 else GRIN, b0=HU[0] - 0.22, per=0.45)
    c = cam((0.0, 6.5, 12.0), (0.0, 1.2, 0.0), (0.0, 5.0, 10.0), (0.0, 1.2, 0.0), kk(t, HU[1] - 0.1, L3), fov=50, t=t, shake=0.06 * b)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 3: but go too fast... baby
def s05(t):   # kid1 rockets down, speed lines, camera ahead
    o = []
    hill(o, t, sn=False)
    u = u_of(t, L3 - 0.4, W_AND3 + 0.1, 2.2, 0.15, 0.95)
    p, _ = sledder(o, 'kid1', u, t, VSHOCK, col=ORANGE, pose={'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4})
    speedlines(o, p, t, 14, 2.4)
    c = cam((3.2, p[1] + 2.0, p[2] + 6.0), (p[0], p[1] + 0.8, p[2]), (3.2, p[1] + 2.0, p[2] + 6.0), (p[0], p[1] + 0.8, p[2]), 0.0, fov=50, t=t, shake=0.06)
    return o, c, ENV_HILL, {}

def s06(t):   # poof: a crying baby in a diaper on the sled
    o = []
    hill(o, t)
    T0 = W_BABY - 0.1
    nm = 'kid1' if t < T0 else 'babykid1'
    sledder(o, nm, 0.97 + 0.03 * cl((t - W_AND3) / 0.5), t, VSHOCK if t < T0 else SAD, col=ORANGE, pose={'aL': -0.3 - 2.4 * (t > T0) * (0.5 + 0.5 * math.sin(t * 14)), 'aR': -0.3})
    puff(o, (0.0, 0.8, 0.9), t, T0, 20, 1.2)
    crowd(o, t, SHOCK if t > T0 else HAPPY, look=(0.0, 0.9), skip=('kid1', 'kid3', 'lil'))
    c = cam((-0.6, 1.3, 5.4), (0.0, 0.8, 0.9), (-0.5, 1.15, 4.4), (0.0, 0.75, 0.9), kk(t, W_AND3, L4), fov=44, t=t, shake=0.05 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0, 0.2)

# ---------------------------------------------------------------- 4: Grandpa slow -> teenager on a skateboard
def s07(t):
    o = []
    hill(o, t)
    u = u_of(t, L4 - 1.5, W_COMES + 0.3, 1.0, 0.6, 0.92)
    p, _ = sledder(o, 'grandpa', u, t, HAPPY, col=C('#8B5A2B'), pose={'aL': -0.4, 'aR': -0.4})
    c = cam((p[0] + 2.6, p[1] + 1.8, p[2] + 5.4), (p[0], p[1] + 1.0, p[2]), (p[0] + 2.4, p[1] + 1.7, p[2] + 5.0), (p[0], p[1] + 1.0, p[2]), kk(t, L4, W_COMES), fov=44, t=t)
    return o, c, ENV_HILL, {}

def skateboard(o, M):
    box(o, M @ T(0, 0.14, 0), 0.28, 0.03, 0.75, C('#FF5D8F'), 0.03, 0.5)
    for sz in (-1, 1):
        for sx in (-1, 1): cyl(o, M @ T(sx * 0.22, 0.06, sz * 0.5) @ RZ(math.pi / 2) @ S(0.06, 0.04, 0.06), YEL, 0.5)

def s08(t):
    o = []
    hill(o, t)
    T0 = W_COMES + 0.25
    if t < T0:
        sledder(o, 'grandpa', 0.92 + 0.06 * cl((t - W_COMES) / 0.3), t, HAPPY, col=C('#8B5A2B'))
    else:
        k = cl((t - T0 - 0.3) / 1.5)
        x = 0.0 + 3.5 * k; z = 0.6 + 1.0 * k
        jump = 0.6 * pulse(t, W_TEEN + 0.4, 0.5)
        M = T(x, jump, z) @ RY(1.2) @ RZ(0.4 * pulse(t, W_TEEN + 0.4, 0.5))
        skateboard(o, M)
        guy(o, 'teen', M @ T(0, 0.17, 0), {**idle(t), 'face': GRIN, 'aL': -0.3, 'aR': 0.5, 'sL': 0.9, 'sR': 0.9, 'lL': 0.15, 'lR': -0.15}, t)
        sled(o, T(0, 0, 1.4))
    puff(o, (0.0, 1.0, 1.4), t, T0, 20, 1.3)
    crowd(o, t, SHOCK if t > T0 else HAPPY, look=(0.5, 1.2), skip=('kid3',))
    c = cam((0.8, 2.3, 8.2), (1.0, 1.1, 1.0), (1.2, 2.1, 7.4), (1.6, 1.1, 1.0), kk(t, T0, L5), fov=46, t=t, shake=0.05 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0, 0.2)

# ---------------------------------------------------------------- 5: mailman faster -> six years old
def letters(o, p, t, n=8, t0=0.0):
    rnd = random.Random(3)
    for i in range(n):
        d = (t - t0) * (0.8 + 0.4 * rnd.random())
        M = T(p[0] + rnd.uniform(-1.2, 1.2), p[1] + 1.2 + 0.8 * d + rnd.uniform(0, 0.6), p[2] - 1.5 * d - rnd.uniform(0, 1.0)) @ RY(t * 4 + i) @ RX(t * 3 + i)
        box(o, M, 0.22, 0.14, 0.01, WHITE, 0.02, 0.3)
        box(o, M @ T(0.12, 0.05, 0.012), 0.05, 0.04, 0.005, RED, 0.01, 0.3, shadow=False)

def s09(t):
    o = []
    hill(o, t, sn=False)
    u = u_of(t, L5 - 1.0, W_AND5 + 0.15, 1.6, 0.3, 0.95)
    p, _ = sledder(o, 'mail', u, t, SHOCK, col=C('#3B6FD8'), pose={'aL': -2.5, 'aR': -2.0})
    letters(o, p, t, 10, L5 - 1.0)
    speedlines(o, p, t, 8, 1.6)
    c = cam((p[0] - 3.0, p[1] + 2.0, p[2] + 6.0), (p[0], p[1] + 1.0, p[2]), (p[0] - 3.0, p[1] + 2.0, p[2] + 6.0), (p[0], p[1] + 1.0, p[2]), 0.0, fov=48, t=t, shake=0.04)
    return o, c, ENV_HILL, {}

def s10(t):
    o = []
    hill(o, t)
    T0 = W_AND5 + 0.15
    nm = 'mail' if t < T0 else 'mailkid'
    sledder(o, nm, 0.95 + 0.04 * cl((t - W_AND5) / 0.4), t, SHOCK if t < T0 else GRIN, col=C('#3B6FD8'), pose={'aL': -2.6 * (t > W_SIX), 'aR': -0.4, 'sL': 0.4})
    puff(o, (0.0, 0.9, 1.0), t, T0, 20, 1.2)
    if t > T0:   # six fingers... six candles pop above his head
        for i in range(6):
            k = popk(t, W_SIX + 0.05 * i, 0.25)
            if k > 0:
                cyl(o, T(-0.5 + 0.2 * i, 2.0, 1.0) @ S(0.05 * k, 0.18 * k, 0.05 * k), [RED, YEL, C('#3BA8FF'), GREEN, C('#FF6FD8'), ORANGE][i], 0.5)
                sph(o, T(-0.5 + 0.2 * i, 2.27, 1.0) @ S(0.05 * k, 0.08 * k, 0.05 * k), C('#FFB23F'), 0.2, 2.5, shadow=False)
    c = cam((0.5, 1.6, 5.6), (0.0, 1.1, 1.0), (0.4, 1.5, 4.8), (0.0, 1.1, 1.0), kk(t, T0, L6), fov=44, t=t, shake=0.05 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0, 0.2)

# ---------------------------------------------------------------- 6: Dan way too fast -> baby in a diaper, still dribbling
def s11(t):
    o = []
    hill(o, t, sn=False)
    u = u_of(t, L6 - 0.6, W_AND6 + 0.1, 2.4, 0.1, 0.96)
    p, _ = sledder(o, 'dan', u, t, SHOCK, col=RED, pose={'aL': -2.8, 'aR': -2.8, 'sL': 0.5, 'sR': 0.5})
    ball(o, (p[0] + 0.6, p[1] + 1.2 + 0.3 * abs(math.sin(t * 9)), p[2] + 0.3), 0.27, t * 9)
    speedlines(o, p, t, 18, 3.0)
    c = cam((p[0] + 1.6, p[1] + 1.0, p[2] + 4.0), (p[0], p[1] + 1.0, p[2]), (p[0] + 1.6, p[1] + 1.0, p[2] + 4.0), (p[0], p[1] + 1.0, p[2]), 0.0, fov=54, t=t, shake=0.1)
    return o, c, ENV_HILL, {}

def s12(t):
    o = []
    hill(o, t)
    T0 = W_AND6 + 0.15
    if t < T0:
        sledder(o, 'dan', 0.96 + 0.03 * cl((t - W_AND6) / 0.2), t, VSHOCK, col=RED)
    else:
        sled(o, T(0, 0, 1.0) @ RY(0.4))
        dan_drib(o, t, 0.3, 1.5, 0.0, GRIN, name='babydan', b0=W_DRIB, per=0.3)
    puff(o, (0.0, 0.9, 1.1), t, T0, 22, 1.3)
    crowd(o, t, SHOCK if t > T0 else HAPPY, look=(0.3, 1.5), skip=('kid3', 'lil', 'zoe'))
    c = cam((0.6, 1.25, 5.4), (0.3, 0.75, 1.5), (0.6, 1.15, 4.6), (0.3, 0.7, 1.5), kk(t, T0, L7), fov=44, t=t, shake=0.05 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0, 0.2)

# ---------------------------------------------------------------- 7: Me? Twelve. I just look cool at the top
def s13(t):
    o = []
    hill(o, t)
    x, z = TOP
    lean = ramp(t, L7, L7 + 0.4)
    Hd = milo2(o, t, x, z, 0.0, face=GRIN, pose={'tilt': 0.15 * lean, 'aL': -0.2, 'aR': -1.3 * pulse(t, A('twelve') + 0.1, 0.6), 'sR': 0.2, 'lL': 0.15})
    y = gy(x, z)
    c = cam((x + 0.6, y + 2.2, z + 7.0), (x, y + 1.8, z), (x + 0.4, y + 2.1, z + 5.6), (x, y + 1.9, z), kk(t, L7 - 0.1, W_PERFECT + 0.5), fov=44, t=t)
    return o, c, ENV_HILL, {}

def s14(t):   # low angle: cool pose, finger guns, shades, the sleds race past behind him
    o = []
    hill(o, t)
    x, z = TOP
    fg = ramp(t, W_COOL - 0.1, W_COOL + 0.15)
    milo2(o, t, x, z, 0.3, face=GRIN, pose={'aL': -1.4 * fg, 'aR': -1.4 * fg, 'sL': -0.2, 'sR': -0.2, 'lean': -0.08, 'tilt': 0.1}, nface=GRIN)
    sledder(o, 'zoe', u_of(t, W_JUST - 0.6, W_JUST + 1.6, 1.4, 0.0, 0.35), t, GIRLLAUGH, x=-1.8, col=YEL)
    y = gy(x, z)
    c = cam((x + 1.6, y + 0.5, z + 5.2), (x, y + 2.0, z), (x + 1.3, y + 0.5, z + 4.6), (x, y + 2.1, z), kk(t, W_PERFECT + 0.4, N1), fov=48, t=t, shake=0.04 * pulse(t, W_COOL, 0.3))
    return o, c, ENV_HILL, FL(t, W_COOL, 0.15)

# ---------------------------------------------------------------- Noodle: "Bro is scared." (Milo's knees shake)
def s15(t): return ncu(t, N1, N1E + 0.5, lambda o, t: hill(o, t), ENV_HILL, mface=SHOCK, mpose={'lL': 0.1 * math.sin(t * 30), 'lR': -0.1 * math.sin(t * 30)})

# ---------------------------------------------------------------- 9: Mayor Hush rolls up with a rocket sled (low angle)
MAY = (2.6, -22.8)
def mayor_at(o, t, x, z, yaw=0.0, face=ANGRY, pose=None, wig=0.0):
    return person(o, 'mayor', 'mayor', standp(x, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t, wig)

def s16(t):
    o = []
    hill(o, t)
    k = ramp(t, L9 - 0.2, W_ROCKET)
    mx = 7.0 - (7.0 - MAY[0]) * k
    mayor_at(o, t, mx, MAY[1], -1.2, ANGRY, walk(t, 6.0, 0.4) if k < 1 else None, wig=1.0)
    rocket(o, standp(mx + 1.6, MAY[1] + 0.4) @ RY(-0.2), t, fire=0.0)
    milo2(o, t, TOP[0], TOP[1], 0.6, face=SHOCK, nface=HAMSHOUT)
    y = gy(MAY[0], MAY[1])
    c = cam((mx - 1.6, y + 0.9, MAY[1] + 6.0), (mx + 0.4, y + 2.4, MAY[1]), (mx - 1.4, y + 0.9, MAY[1] + 5.4), (mx + 0.4, y + 2.6, MAY[1]), kk(t, L9 - 0.1, L10), fov=50, t=t)
    return o, c, ENV_HILL, {}

def s17(t):   # reveal: the rocket sled shines (glint)
    o = []
    hill(o, t)
    mayor_at(o, t, MAY[0], MAY[1], -0.4, SMUG, {'aR': -1.5, 'sR': 0.4}, wig=0.5)
    M = standp(MAY[0] + 1.6, MAY[1] + 0.4) @ RY(-0.2)
    rocket(o, M, t)
    sparkle(o, (MAY[0] + 1.6, gy(MAY[0], MAY[1]) + 0.9, MAY[1] + 0.6), t, 8, 1.2, GOLD)
    y = gy(MAY[0], MAY[1])
    c = cam((MAY[0] - 1.2, y + 1.8, MAY[1] + 5.2), (MAY[0] + 1.0, y + 1.1, MAY[1]), (MAY[0] - 1.0, y + 1.7, MAY[1] + 4.6), (MAY[0] + 1.0, y + 1.1, MAY[1]), kk(t, W_ROCKET - 0.2, L10), fov=46, t=t)
    return o, c, ENV_HILL, FL(t, W_ROCKET + 0.1, 0.2)

# ---------------------------------------------------------------- 10: "I'm tired of being old! Today I'll be young forever!"
def s18(t):
    o = []
    hill(o, t)
    Hd = mayor_at(o, t, MAY[0], MAY[1], -0.3, ANGRY if tk(t, L10, W_TODAY, 6) else VSHOCK, {'aL': -0.4, 'aR': -0.4, 'sL': 0.6, 'sR': 0.6, 'lean': -0.1 + 0.08 * math.sin(t * 12)}, wig=1.5)
    y = gy(MAY[0], MAY[1])
    c = cam((MAY[0] - 0.8, y + 1.0, MAY[1] + 5.5), (MAY[0], y + 2.7, MAY[1]), (MAY[0] - 0.7, y + 1.0, MAY[1] + 4.6), (MAY[0], y + 2.8, MAY[1]), kk(t, L10 - 0.1, W_TODAY), fov=48, t=t, shake=0.04)
    return o, c, ENV_HILL, {}

def s19(t):   # he jumps on the rocket sled, fists up
    o = []
    hill(o, t)
    M = standp(MAY[0] + 1.6, MAY[1] + 0.4) @ RY(-0.2)
    rocket(o, M, t)
    jump = ramp(t, W_TODAY, W_TODAY + 0.35)
    R = M @ T(0, 0.27 - 0.46 * 1.25 + 0.7 * pulse(t, W_TODAY + 0.15, 0.35), 0)
    person(o, 'mayor', 'mayor', R, {**idle(t), **SEAT, 'face': VSHOCK if t > W_FOREVER else ANGRY, 'aL': -2.8, 'aR': -2.8, 'sL': 0.3, 'sR': 0.3}, t, 1.0)
    y = gy(MAY[0], MAY[1])
    c = cam((MAY[0] + 2.0, y + 0.6, MAY[1] + 6.2), (MAY[0] + 1.6, y + 1.8, MAY[1]), (MAY[0] + 2.0, y + 0.6, MAY[1] + 5.4), (MAY[0] + 1.6, y + 1.9, MAY[1]), kk(t, W_TODAY - 0.1, L11), fov=50, t=t)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 11: [whisper] no brakes
def s20(t):   # Milo + kids whisper behind their hands
    o = []
    hill(o, t)
    x, z = TOP
    milo2(o, t, x, z, 0.4, face=NEUTRAL, pose={'aL': -1.6, 'sL': -0.25, 'nod': 0.1}, nface=SHOCK)
    person(o, 'zoe', 'zoe', standp(x + 1.3, z + 0.3) @ RY(-0.9), {**idle(t), 'face': SCARED, 'aR': -1.6, 'sR': -0.25}, t)
    whisp(o, (x + 0.3, gy(x, z) + 2.1, z + 0.6), t, L11 + 0.1, 1.2)
    y = gy(x, z)
    c = cam((x + 0.8, y + 2.0, z + 5.6), (x + 0.6, y + 1.8, z), (x + 0.7, y + 2.0, z + 4.8), (x + 0.6, y + 1.9, z), kk(t, L11 - 0.1, W_BRAKES - 0.5), fov=44, t=t)
    return o, c, ENV_HILL, {}

def s21(t):   # close on the sled: the brake lever snaps off
    o = []
    hill(o, t)
    M = standp(MAY[0] + 1.6, MAY[1] + 0.4) @ RY(-0.2)
    rocket(o, M, t, bk=cl((t - W_BRAKES) / 0.5))
    person(o, 'mayor', 'mayor', M @ T(0, 0.27 - 0.46 * 1.25, 0), {**idle(t), **SEAT, 'face': SMUG, 'aL': -0.9, 'aR': -0.9}, t)
    p = hp(M @ T(0.5, 0.4, 0.6))
    c = cam((p[0] - 1.6, p[1] + 1.2, p[2] + 3.4), p, (p[0] - 1.4, p[1] + 1.1, p[2] + 3.0), (p[0], p[1] - 0.1, p[2]), kk(t, W_BRAKES - 0.6, L12), fov=42, t=t, sway=0.3)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 12: he blasted down so fast the snow caught fire
RK0 = W_BLAST - 0.1; RK1 = W_FIRE + 0.4
def ru(t): return u_of(t, RK0, RK1, 2.0, 0.08, 1.0)
def s22(t):
    o = []
    hill(o, t, sn=False)
    u = ru(t)
    p, _ = sledder(o, 'mayor', u, t, VSHOCK, x=0.0, rock={'fire': ramp(t, RK0 - 0.1, RK0 + 0.1), 'brake': False}, pose={'aL': -2.9, 'aR': -2.9, 'sL': 0.5, 'sR': 0.5})
    trail(o, t, RK0, RK1)
    speedlines(o, p, t, 16, 3.0)
    c = cam((p[0] + 2.4, p[1] + 1.4, p[2] + 5.2), (p[0], p[1] + 1.0, p[2]), (p[0] + 2.4, p[1] + 1.4, p[2] + 5.2), (p[0], p[1] + 1.0, p[2]), 0.0, fov=52, t=t, shake=0.12)
    return o, c, ENV_HOT, {}

def s23(t):   # wide: the fire line down the hill
    o = []
    hill(o, t, sn=False)
    u = ru(t)
    p, _ = sledder(o, 'mayor', min(u, 0.99), t, VSHOCK, rock={'fire': 1.0, 'brake': False}, pose={'aL': -2.9, 'aR': -2.9})
    trail(o, t, RK0, RK1, upto=1.0)
    crowd(o, t, SHOCK, look=(0, -6))
    c = cam((7.0, 3.5, 8.0), (0.0, 3.0, -12.0), (6.4, 3.2, 7.4), (0.0, 2.6, -10.0), kk(t, W_SNOW - 0.5, L13), fov=52, t=t, shake=0.06)
    return o, c, ENV_HOT, {}

# ---------------------------------------------------------------- 13: he came out a baby, in a giant top hat
def s24(t):
    o = []
    hill(o, t)
    T0 = L13 + 0.1
    if t < T0:
        sledder(o, 'mayor', 0.99, t, VSHOCK, rock={'fire': 1.0, 'brake': False})
    else:
        sledder(o, 'babymayor', 0.99 + 0.2 * cl((t - T0) / 1.0), t, VSHOCK, rock={'fire': 1.0, 'brake': False}, pose={'aL': -2.6, 'aR': -2.6})
    puff(o, (0.0, 1.2, 0.8), t, T0, 26, 1.6)
    trail(o, t, RK0, RK1)
    c = cam((1.0, 1.6, 7.0), (0.0, 1.0, 1.0), (0.8, 1.4, 6.0), (0.0, 0.9, 2.0), kk(t, L13 - 0.1, W_TINY), fov=46, t=t, shake=0.06 * pulse(t, T0, 0.4))
    return o, c, ENV_HILL, FL(t, T0, 0.3)

def s25(t):   # low angle close on the baby mayor, giant hat drops over his eyes on "hat"
    o = []
    hill(o, t)
    W_HAT = A('hat', W_GIANT)
    x, z = 0.4, 3.2
    sled(o, T(x, 0, z))
    Hd = guy(o, 'babymayor', T(x, 0.27 - 0.46 * 0.5, z), {**idle(t), **SEAT, 'face': VSHOCK if t < W_GIANT else SAD, 'aL': -2.6 * (0.5 + 0.5 * math.sin(t * 12)), 'aR': -0.3}, t)
    c = cam((x + 0.7, 0.5, z + 3.0), (x, 0.95, z), (x + 0.6, 0.45, z + 2.4), (x, 1.05, z), kk(t, W_TINY - 0.2, HELLY_T), fov=46, t=t, shake=0.04 * pulse(t, W_HAT, 0.3))
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- {helly}: hard cut, Noodle deadpan extreme close-up, desaturated
def s26(t):
    o = []
    hill(o, t, sn=False)
    x, z = TOP
    milo2(o, t, x, z, 0.0, face=SHOCK, nface=HAMSHOUT if tk(t, HELLY_T + 0.1, HELLY_E + 0.4, 3.0) else HAM, narms=0.0)
    p = npt(x, z)
    c = cam((p[0] + 0.12, p[1] + 0.05, p[2] + 1.25), (p[0] + 0.1, p[1] + 0.06, p[2]), (p[0] + 0.12, p[1] + 0.05, p[2] + 0.95), (p[0] + 0.1, p[1] + 0.06, p[2]), kk(t, HELLY_T - 0.3, L15), fov=38, t=t, sway=0.0)
    return o, c, ENV_GLOOM, HELLY

# ---------------------------------------------------------------- 15: the rocket keeps going... straight for the bunny
BUN = (0.0, 9.0)
def s27(t):
    o = []
    hill(o, t)
    k = cl((t - L15 + 1.0) / 3.5)
    z = 1.4 + 6.0 * k
    rocket(o, T(0, 0, z), t, fire=1.0, brake=False)
    snowspray(o, (0, 0, z), t, L15 - 0.2 + 0.6 * int((t - L15) / 0.6), 10, 0.6)
    sledder(o, 'babymayor', 1.0, t, SAD, x=-1.2, col=C('#7A1FD1'), pose={'aL': -2.6, 'aR': -2.6})
    c = cam((3.5, 1.5, z + 6.0), (0.0, 0.8, z), (3.5, 1.5, z + 6.0), (0.0, 0.8, z), 0.0, fov=48, t=t, shake=0.05)
    return o, c, ENV_HILL, {}

def s28(t):   # the bunny turns, sees it coming (rocket approaching from behind camera)
    o = []
    hill(o, t)
    bunny(o, T(BUN[0], 0, BUN[1]) @ RY(math.pi * ramp(t, W_STRAIGHT, W_STRAIGHT + 0.3)) @ S(1.4), t, HAMSHOUT if t > W_BUNNY else HAM, 0.0, 1.0)
    k = cl((t - L15 + 1.0) / 3.5)
    zr = 1.4 + 6.0 * k
    rocket(o, T(0, 0, zr), t, fire=1.0, brake=False)
    c = cam((0.8, 1.0, BUN[1] + 3.2), (0.0, 0.9, BUN[1] - 1.5), (0.7, 0.9, BUN[1] + 2.7), (0.0, 0.9, BUN[1] - 1.5), kk(t, W_STRAIGHT - 0.1, PAT), fov=46, t=t, shake=0.03)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- {patryk}: everybody yells his name
def s29(t):
    o = []
    hill(o, t, flags=False)
    crowd(o, t, VSHOCK, shout=1.0, look=(BUN[0], BUN[1]))
    k = cl((t - L15 + 1.0) / 3.5)
    c = cam((0.0, 3.2, 13.5), (0.0, 1.4, 0.5), (0.0, 3.0, 12.2), (0.0, 1.4, 0.5), kk(t, PAT - 0.1, L17), fov=58, t=t, shake=0.06 * pulse(t, PAT, 0.5))
    return o, c, ENV_HILL, FL(t, PAT, 0.25)

# ---------------------------------------------------------------- 17: only one sled was left. Mine.
def s30(t):
    o = []
    hill(o, t)
    x, z = TOP
    sled(o, standp(x + 0.9, z + 0.6) @ RY(0.3), C('#E23B3B'))
    sparkle(o, (x + 0.9, gy(x, z) + 0.6, z + 0.6), t, 6, 0.9, GOLD)
    y = gy(x, z)
    c = cam((x + 1.4, y + 2.6, z + 3.2), (x + 0.9, y + 0.2, z + 0.6), (x + 1.3, y + 2.2, z + 2.8), (x + 0.9, y + 0.2, z + 0.6), kk(t, L17 - 0.1, W_MINE), fov=46, t=t)
    return o, c, ENV_HILL, {}

def s31(t):   # Milo gulps (push-in)
    o = []
    hill(o, t)
    x, z = TOP
    milo2(o, t, x, z, 0.0, face=SCARED if t < W_MINE + 0.3 else DETER, nface=SHOCK)
    sled(o, standp(x + 0.9, z + 0.6) @ RY(0.3))
    y = gy(x, z)
    c = cam((x + 0.3, y + 2.0, z + 4.6), (x, y + 2.0, z), (x + 0.25, y + 2.0, z + 3.7), (x, y + 2.05, z), kk(t, W_MINE - 0.1, N2), fov=42, t=t)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- Noodle: "Bro... go backwards."
def s32(t): return ncu(t, N2, N2E + 0.5, lambda o, t: hill(o, t), ENV_HILL, mface=SHOCK, nbase=HAM)

# ---------------------------------------------------------------- 19: sat on it backwards and pushed off
def s33(t):
    o = []
    hill(o, t)
    u = u_of(t, W_PUSHED + 0.1, W_PUSHED + 2.0, 2.0, 0.0, 0.1)
    p, _ = sledder(o, 'milo', u, t, DETER if t < W_PUSHED else GRIN, back=True, col=RED, nood=True, nface=HAMSHOUT if t > W_PUSHED else HAM,
                   pose={'aL': 0.6 * pulse(t, W_PUSHED, 0.4) - 0.4, 'aR': 0.6 * pulse(t, W_PUSHED, 0.4) - 0.4})
    c = cam((p[0] - 2.6, p[1] + 2.0, p[2] + 4.2), (p[0], p[1] + 1.0, p[2]), (p[0] - 2.4, p[1] + 1.8, p[2] + 3.6), (p[0], p[1] + 1.0, p[2]), kk(t, L19 - 0.1, L20), fov=46, t=t)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 20: backwards makes you older! past my teens, past my twenties
MK0 = L20 - 0.2; MK1 = W_BOTTOM + 0.2
def mu(t): return u_of(t, MK0, MK1, 1.6, 0.1, 0.98)
def agek(t): return ramp(t, W_ZOOM, L22 + 0.2)
def set_age(k):
    d = CHARS['agemilo']
    d['scale'] = 1.0 + 0.12 * min(1.0, k * 2.5) - 0.05 * max(0.0, k - 0.6)
    d['hair'] = mixc(C('#1E140E'), C('#DCDCE2'), cl((k - 0.4) / 0.5))
    d['beard'] = cl((k - 0.3) / 0.6)

def s34(t):   # racing down backwards, sparkles of age
    o = []
    hill(o, t, sn=False)
    set_age(agek(t))
    p, Hd = sledder(o, 'agemilo', mu(t), t, VSHOCK, back=True, col=RED, nood=True, nface=HAMSHOUT, pose={'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4})
    speedlines(o, p, t, 14, 2.6)
    sparkle(o, (p[0], p[1] + 1.6, p[2]), t, 8, 1.1, GOLD)
    c = cam((p[0] + 2.8, p[1] + 1.6, p[2] + 5.0), (p[0], p[1] + 1.1, p[2]), (p[0] + 2.8, p[1] + 1.6, p[2] + 5.0), (p[0], p[1] + 1.1, p[2]), 0.0, fov=50, t=t, shake=0.08)
    return o, c, ENV_HILL, {}

def s35(t):   # close: he grows up as he flies (teen -> twenties, beard starts)
    o = []
    hill(o, t, sn=False)
    set_age(agek(t))
    p, Hd = sledder(o, 'agemilo', mu(t), t, GRIN if t < W_TWEN else SHOCK, back=True, col=RED, nood=True, nface=HAMSHOUT, pose={'aL': -2.8, 'aR': -2.8, 'sL': 0.4, 'sR': 0.4})
    for wt in (A('teens'), W_TWEN):
        puff(o, (p[0], p[1] + 1.8, p[2]), t, wt, 12, 0.9, 0.5)
    speedlines(o, p, t, 10, 2.0)
    c = cam((p[0] + 1.0, p[1] + 2.4, p[2] - 3.6), (p[0], p[1] + 1.6, p[2]), (p[0] + 1.0, p[1] + 2.4, p[2] - 3.6), (p[0], p[1] + 1.6, p[2]), 0.0, fov=46, t=t, shake=0.05)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 21: grabbed the bunny and the baby mayor at the bottom
def s36(t):
    o = []
    hill(o, t, sn=False)
    set_age(agek(t))
    u = mu(t)
    p, Hd = sledder(o, 'agemilo', u, t, DETER, back=True, col=RED, nood=True, nface=HAMSHOUT, pose={'aL': -1.6, 'aR': -1.6, 'sL': 0.6, 'sR': 0.6})
    gb = W_GRAB + 0.15
    if t < gb:
        bunny(o, T(0.0, 0, 0.4) @ S(1.4), t, HAMSHOUT, 0, 1.0)
        guy(o, 'babymayor', T(-0.9, 0, 0.2), {**idle(t), 'face': SAD, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, t)
    else:
        bunny(o, T(p[0] + 0.5, p[1] + 1.0, p[2] + 0.1) @ S(1.0), t, GRIN, 0, 1.0)
        guy(o, 'babymayor', T(p[0] - 0.5, p[1] + 0.85, p[2] + 0.1), {**idle(t), **SEAT, 'face': VSHOCK, 'aL': -2.6, 'aR': -2.6}, t)
    c = cam((4.0, 1.6, 4.0), (0.0, 1.0, max(-6.0, p[2])), (3.6, 1.5, 3.4), (0.0, 1.0, max(-6.0, p[2])), kk(t, L21 - 0.1, L22), fov=48, t=t, shake=0.04)
    return o, c, ENV_HILL, FL(t, gb, 0.2)

# ---------------------------------------------------------------- 22: I stopped. As a ninety year old grandpa. Still with the drip.
STOPZ = 2.6
def old_milo(o, t, x, z, yaw=0.0, face=GRIN, pose=None, nood=True, nface=HAM):
    return milo2(o, t, x, z, yaw, face=face, pose={'lean': 0.18, **(pose or {})}, nood=nood, nface=nface, name='oldmilo')

def s37(t):
    o = []
    hill(o, t)
    T0 = W_STOPPED - 0.05
    sled(o, T(0, 0, STOPZ) @ RY(math.pi))
    snowspray(o, (0, 0, STOPZ), t, T0, 22, 1.0)
    if t < T0 + 0.25:
        set_age(1.0)
        guy(o, 'agemilo', T(0, 0.27 - 0.46 * CHARS['agemilo']['scale'], STOPZ) @ RY(math.pi), {**idle(t), **SEAT, 'face': VSHOCK, 'aL': -1.6, 'aR': -1.6}, t)
    else:
        old_milo(o, t, 0.6, STOPZ + 0.5, -0.2, face=SHOCK if t < W_NINETY + 0.3 else GRIN, nface=SHOCK)
        bunny(o, T(-0.6, 0, STOPZ + 0.6) @ S(1.2), t, GRIN, 0, 1.0)
        guy(o, 'babymayor', T(-1.4, 0, STOPZ + 0.2) @ RY(0.4), {**idle(t), 'face': SAD}, t)
    puff(o, (0.3, 1.2, STOPZ + 0.4), t, T0 + 0.2, 20, 1.4)
    c = cam((0.4, 2.2, STOPZ + 6.6), (0.2, 1.4, STOPZ), (0.4, 2.1, STOPZ + 5.6), (0.3, 1.6, STOPZ), kk(t, L22 - 0.1, W_STILL), fov=46, t=t, shake=0.06 * pulse(t, T0, 0.3))
    return o, c, ENV_HILL, FL(t, T0 + 0.2, 0.25)

def s38(t):   # low angle: old Milo finger guns, chain + watch sparkle
    o = []
    hill(o, t)
    fg = ramp(t, W_STILL, W_STILL + 0.2)
    Hd = old_milo(o, t, 0.6, STOPZ + 0.5, 0.0, face=GRIN, pose={'aL': -1.4 * fg, 'aR': -1.4 * fg, 'sL': -0.2, 'sR': -0.2, 'tilt': 0.1}, nface=GRIN)
    sparkle(o, (0.6, 1.9, STOPZ + 0.85), t, 6, 0.5, GOLD, 0.05)
    c = cam((1.3, 0.6, STOPZ + 4.6), (0.6, 2.0, STOPZ + 0.5), (1.1, 0.6, STOPZ + 4.0), (0.6, 2.1, STOPZ + 0.5), kk(t, W_STILL - 0.1, L23), fov=48, t=t, shake=0.04 * pulse(t, W_DRIP, 0.3))
    return o, c, ENV_HILL, FL(t, W_DRIP, 0.15)

# ---------------------------------------------------------------- 23: the whole hill cheered; the potato at the cocoa stand sang
POT_P = (STAND[0] - 2.2, STAND[1] + 0.6)
def s39(t):
    o = []
    hill(o, t)
    crowd(o, t, GRIN, cheer=1.0, look=(0.6, STOPZ))
    old_milo(o, t, 0.6, STOPZ + 0.5, 0.0, face=GRIN, pose={'aL': -2.4, 'sL': 0.3}, nface=GRIN)
    bunny(o, T(-0.6, 0.3 * abs(math.sin(t * 7)), STOPZ + 0.6) @ S(1.2), t, GRIN, 0, 1.0)
    confetti(o, (0, 6.0, 1.5), t - W_CHEER, n=60, seed=4, spread=6)
    c = cam((0.0, 3.4, STOPZ + 10.0), (0.0, 1.4, 0.6), (0.0, 3.0, STOPZ + 9.0), (0.0, 1.4, 0.6), kk(t, L23 - 0.1, W_POTATO - 0.2), fov=52, t=t)
    return o, c, ENV_HILL, {}

def s40(t):
    o = []
    hill(o, t)
    sing = ramp(t, W_SANG, W_SANG + 0.2) * (0.5 + 0.5 * math.sin(t * 11))
    potato(o, T(POT_P[0], 0, POT_P[1]) @ S(0.8), t, GRIN, sing, 0.0)
    x, z = STAND
    c = cam((x - 2.6, 2.4, z + 7.2), (x - 1.6, 1.9, z), (x - 2.4, 2.3, z + 6.2), (x - 1.6, 1.9, z), kk(t, W_POTATO - 0.3, PAPA), fov=48, t=t)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- {papa_fritas}: party at the bottom
def s41(t):
    o = []
    hill(o, t)
    sing = 0.5 + 0.5 * math.sin(t * 11)
    potato(o, T(POT_P[0], 0, POT_P[1]) @ S(0.8), t, GRIN, sing, 0.08 * math.sin(t * 6))
    notes(o, (POT_P[0] + 0.4, 2.8, POT_P[1] + 0.8), t, [PAPA + 0.2, PAPA + 0.8, PAPA + 1.4])
    crowd(o, t, GRIN, dancek=1.0, look=(STAND[0], STAND[1]))
    confetti(o, (2, 7.0, 0.0), t - PAPA, n=70, seed=6, spread=7)
    c = cam((1.5, 3.2, 10.5), (2.0, 1.8, -1.2), (1.5, 3.0, 9.4), (2.0, 1.8, -1.2), kk(t, PAPA - 0.1, PAPA + 1.6), fov=54, t=t)
    return o, c, ENV_HILL, {'flash': 0.08 * (0.5 + 0.5 * math.sin(t * 12))}

def s42(t):   # old Milo dances slowly with the cane, Noodle dances on his shoulder
    o = []
    hill(o, t)
    d = dance(t * 0.5, 0.4, GRIN)
    old_milo(o, t, 0.6, STOPZ + 0.5, 0.0, face=GRIN, pose={**d, 'aR': -0.3, 'lean': 0.18}, nface=GRIN)
    bunny(o, T(-0.6, 0.3 * abs(math.sin(t * 7)), STOPZ + 0.6) @ S(1.2), t, GRIN, 1.0, 1.0)
    guy(o, 'babymayor', T(-1.4, 0.2 * abs(math.sin(t * 8)), STOPZ + 0.2) @ RY(0.4), {**dance(t, 1.0, GRIN)}, t)
    confetti(o, (0, 6.0, 2.0), t - PAPA - 0.5, n=50, seed=8, spread=5)
    c = cam((0.0, 2.1, STOPZ + 6.6), (-0.2, 1.5, STOPZ), (0.0, 2.0, STOPZ + 5.8), (-0.2, 1.6, STOPZ), kk(t, PAPA + 1.6, L25), fov=48, t=t)
    return o, c, ENV_HILL, {}

# ---------------------------------------------------------------- 25: [sad] my back hurts, bed at six (evening)
def s43(t):
    o = []
    hill(o, t, sn=False)
    crack = pulse(t, W_HURTS, 0.3)
    old_milo(o, t, 0.6, STOPZ + 0.5, 0.0, face=SAD, pose={'lean': 0.45 + 0.1 * crack, 'aL': 0.6, 'sL': 0.2}, nface=SAD)
    c = cam((1.0, 2.0, STOPZ + 5.2), (0.6, 1.5, STOPZ + 0.5), (0.9, 1.9, STOPZ + 4.4), (0.6, 1.5, STOPZ + 0.5), kk(t, L25 - 0.1, W_HURTS + 0.4), fov=46, t=t, shake=0.05 * crack)
    return o, c, ENV_EVE, {}

def nightcap(o, Hd):
    cone(o, Hd @ T(0.05, 0.55, -0.05) @ RZ(-0.4) @ S(0.3, 0.45, 0.3), C('#3BA8FF'), 0.3)
    sph(o, Hd @ T(0.38, 0.88, -0.05) @ S(0.09), WHITE, 0.3)

def s44(t):   # he falls asleep on the bench at the cocoa stand in a nightcap, zzz
    o = []
    hill(o, t, sn=False)
    x, z = STAND[0] - 2.4, STAND[1] + 1.6
    box(o, T(x, 0.45, z), 1.0, 0.07, 0.35, C('#8B5A2B'), 0.03, 0.3)
    for sx in (-1, 1): box(o, T(x + sx * 0.85, 0.22, z), 0.06, 0.22, 0.3, C('#6B4226'), 0.03, 0.3)
    R = T(x, 0.52 - 0.46, z)
    Hd = guy(o, 'oldmilo', R, {**SEAT, 'face': HAPPY, 'nod': 0.35, 'tilt': 0.2, 'aL': -0.3, 'aR': -0.3, 'squash': 1 + 0.01 * math.sin(t * 2)}, t)
    nightcap(o, Hd)
    noodle(o, R @ T(0.5, 1.88, 0.02) @ S(0.5), {'face': HAM, 'arms': 0.2}, t=t)
    zzz(o, (x + 0.3, 2.6, z), t)
    c = cam((x + 0.8, 1.9, z + 4.8), (x, 1.4, z), (x + 0.7, 1.8, z + 4.0), (x, 1.45, z), kk(t, W_HURTS + 0.3, N3), fov=46, t=t)
    return o, c, env_mix(ENV_EVE, ENV_NIGHT, 0.4), {}

# ---------------------------------------------------------------- Noodle: "Bro is old."
def s45(t): return ncu(t, N3, N3E + 0.5, lambda o, t: hill(o, t, sn=False), ENV_EVE, x=0.6, z=STOPZ + 0.5, name='oldmilo', mface=SAD, mpose={'lean': 0.18})

# ---------------------------------------------------------------- 27: baby Mayor Hush just got his rocket back (cliffhanger)
def s46(t):
    o = []
    hill(o, t, sn=False)
    x, z = -1.2, 3.4
    rocket(o, T(x, 0, z) @ RY(0.3), t, fire=0.0, brake=False)
    guy(o, 'babymayor', T(x, 0.27 - 0.46 * 0.5, z) @ RY(0.3), {**idle(t), **SEAT, 'face': SMUG, 'aL': -1.4, 'aR': -1.4 * (1 - pulse(t, W_GOT + 0.2, 0.5))}, t)
    c = cam((x + 0.6, 0.6, z + 3.2), (x, 1.0, z), (x + 0.5, 0.55, z + 2.6), (x, 1.05, z), kk(t, L27 - 0.1, W_RBACK), fov=46, t=t)
    return o, c, ENV_EVE, {}

def s47(t):   # ignition: the rocket roars, he points up the hill
    o = []
    hill(o, t, sn=False)
    x, z = -1.2, 3.4
    rocket(o, T(x, 0, z) @ RY(0.3), t, fire=ramp(t, W_RBACK, W_RBACK + 0.2), brake=False)
    guy(o, 'babymayor', T(x, 0.27 - 0.46 * 0.5, z) @ RY(0.3), {**idle(t), **SEAT, 'face': VSHOCK, 'aL': -2.8, 'aR': -2.8, 'sL': 0.3, 'sR': 0.3}, t)
    old_milo(o, t, 1.4, z - 0.2, -0.6, face=SHOCK, nface=HAMSHOUT)
    c = cam((x + 2.6, 1.6, z + 6.0), (x + 0.6, 1.1, z), (x + 2.4, 1.5, z + 5.4), (x + 0.6, 1.1, z), kk(t, W_RBACK - 0.1, VO_END + 1.3), fov=48, t=t, shake=0.06 * (t > W_RBACK))
    return o, c, ENV_EVE, {}

def s48(t): return s47(t)   # end card

END0 = VO_END + 0.3
TOTAL = round(END0 + 1.0, 2)
B = [0.0, 1.6, HU[0] - 0.05, HU[1] - 0.1, L3 - 0.1, W_AND3 - 0.05, L4 - 0.1, W_COMES + 0.1, L5 - 0.1, W_AND5 + 0.05, L6 - 0.1, W_AND6 + 0.05,
     L7 - 0.1, W_PERFECT + 0.4, N1 - 0.1, L9 - 0.1, W_ROCKET - 0.2, L10 - 0.1, W_TODAY - 0.1, L11 - 0.1, W_BRAKES - 0.6, L12 - 0.1, W_SNOW - 0.4,
     L13 - 0.1, W_TINY - 0.1, HELLY_T - 0.25, L15 - 0.1, W_STRAIGHT - 0.1, PAT - 0.1, L17 - 0.1, W_MINE - 0.1, N2 - 0.1, L19 - 0.1, L20 - 0.1,
     A('teens') - 0.4, L21 - 0.1, L22 - 0.1, W_STILL - 0.1, L23 - 0.1, W_POTATO - 0.3, PAPA - 0.1, PAPA + 1.6, L25 - 0.1, W_HURTS + 0.3, N3 - 0.1,
     L27 - 0.1, W_RBACK - 0.15, END0, TOTAL]
B = [round(b, 2) for b in B]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26,
       s27, s28, s29, s30, s31, s32, s33, s34, s35, s36, s37, s38, s39, s40, s41, s42, s43, s44, s45, s46, s47, s48]
assert len(B) == len(FNS) + 1, (len(B), len(FNS))
assert all(B[i] < B[i + 1] for i in range(len(B) - 1)), B
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
CATCHPHRASE = ['Bro', 'is']
BIG_PHRASES = [['younger'], ['baby.'], ['Backwards'], ['older!'], ['What', 'the', 'helly,', 'bruv?'], ['Mine.']]
EPISODE = 19
