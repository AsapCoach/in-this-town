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



# =====================================================================================
# Episode 17: "In this town, one clap turns on any light. But clap twice... and every light goes out until morning."
# Shape: no villain, no mayor; the whole town causes the trouble. Night-time Christmas tree lighting in the plaza.
# Milo is a double clapper (always claps twice), so he wears giant oven mittens. One-off showman Mister Flicker (bulb
# hat, LOW ANGLE) lights the tree with one clap; the town loves it so much it applauds -> every light goes out on the
# longest night of the year. Patryk the bunny gets lost in the dark. Milo takes his mittens off: twice, as always,
# then his hand slips: a THIRD clap, which nobody ever did -> the whole sky lights up (aurora), Papa Frita on the tree
# top lights up and sings. Cliffhanger/loop: nobody knows what four claps do... Noodle claps four times.
# Running gag: Noodle's "Just one clap!"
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



# =====================================================================================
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

HOUSES = []
for _i in range(9):
    a = -1.25 + _i * (2.5 / 8)
    HOUSES.append((math.sin(a) * 15, -6 - math.cos(a) * 9, -a))
HOUSES += [(-13.5, 6.0, math.pi / 2), (13.5, 6.0, -math.pi / 2), (-11, 14, 2.4), (11, 14, -2.4), (0, 17, math.pi)]
LAMPS = [(-5.2, -3.5), (5.2, -3.5), (-6.0, 3.0), (6.0, 3.0), (-3.0, 8.5), (3.0, 8.5)]

def plaza(o, t, L=1.0, lit=0.0, aur=0.0, pot=0.0, sing=0.0, stage=True, lift=0.0, potface=None, snow=True, skyk=1.0):
    ground(o, T(0, -0.5, 0) @ S(90, 0.5, 90), C('#DDE6F4'), checker=0.0, gloss=0.25)
    cyl(o, T(0, 0.01, 0) @ S(10, 0.02, 10), C('#B8C0D8'), 0.2)
    sky(o, t, k=skyk)
    aurora(o, t, aur)
    for i, (x, z, ry) in enumerate(HOUSES):
        wc, rc = HOUSE_COLS[i % 6]
        nhouse(o, x, z, C(wc), C(rc), ry, L, lift=lift * (1.5 + 1.2 * math.sin(i * 1.7)) , seed=i)
    for i, (x, z) in enumerate(LAMPS):
        nlamp(o, x, z, L)
    xtree(o, t, lit, pot, sing, potface=potface)
    if stage:
        box(o, T(0, 0.3, -3.4), 2.0, 0.3, 0.9, C('#B3202A'), 0.05, 0.4)
        box(o, T(0, 0.62, -2.5), 2.0, 0.04, 0.03, GOLD, 0.02, 0.8, 0.4 * L)
        box(o, T(-0.9, 0.3, -2.3), 0.35, 0.15, 0.25, C('#8C5A34'), 0.03, 0.4)
    if snow: snowfall(o, t, 0, 2.0, 12, 8, 50, 9)

# crowd facing the tree; Milo is drawn separately
CROWD = [('granny', -2.6, 1.0), ('baker', 2.9, 1.1), ('dan', -1.2, 2.4), ('zoe', 1.4, 2.6), ('kid1', -3.6, 2.9),
         ('dad', 3.8, 2.8), ('lil', -0.1, 3.6), ('kid2', 2.4, 4.0), ('adult2', -2.3, 4.3), ('kid3', 0.9, 5.0), ('sis', -4.2, 4.9), ('friend', 4.2, 5.1)]
MX, MZ = 0.5, 1.2   # Milo's spot

def crowd(o, t, face=GRIN, clap=None, app=0.0, up=0.0, cheer=0.0, eyes=False, skip=(), dancek=0.0, faces=None, look=(0.0, TZ)):
    for i, (nm, x, z) in enumerate(CROWD):
        if nm in skip: continue
        yaw = faceto(x, z, look[0], look[1])
        f = (faces or {}).get(nm, face)
        if f == GRIN and nm in ('zoe', 'lil', 'kid2', 'sis', 'granny'): f = GIRLLAUGH
        if f == SHOCK and nm in ('zoe', 'lil', 'kid2', 'sis'): f = SCARED
        pz = {**idle(t, i), 'face': f, 'nod': -0.35 * up}
        if clap is not None: pz['clap'] = clapc(t, [c + 0.03 * ((i * 7) % 3) for c in clap])
        if app > 0: pz['clap'] = applause(t, i * 1.3); pz['clapup'] = 0.25 * app
        if cheer > 0:
            pz.update(aL=-2.6 * cheer, aR=-2.6 * cheer, sL=0.3, sR=0.3, bounce=abs(math.sin(t * 8 + i)) * 0.2 * cheer)
        if dancek > 0: pz.update(dance(t, i, f)); pz['nod'] = -0.2 * up
        pz['eyes'] = eyes; pz['ph'] = i * 0.37
        person(o, nm, nm, T(x, 0, z) @ RY(yaw), pz, t)

def milo(o, t, x=MX, z=MZ, yaw=None, face=HAPPY, pose=None, mitt=False, nood=True, nface=HAM, narms=0.3, eyes=False, nbounce=0.0):
    yaw = faceto(x, z, 0.0, TZ) if yaw is None else yaw
    pz = {**idle(t), 'face': face, 'mitt': mitt, 'eyes': eyes, **(pose or {})}
    Hd = person(o, 'milo', 'milo', T(x, 0, z) @ RY(yaw), pz, t)
    if nood:
        nb = noodle(o, T(x, 0, z) @ RY(yaw) @ T(0.5, 1.88 + nbounce, 0.02) @ S(0.5), {'face': nface, 'arms': narms}, t=t)
        if eyes: glow_eyes(o, nb @ T(0, 0.05, 0.0) @ S(1.0), t, 0.5, 0.9)
    return Hd

def flicker(o, t, x=0.0, y=0.0, z=-3.4, yaw=0.0, face=GRIN, pose=None, bulb=1.0, eyes=False):
    return person(o, 'flicker', 'flicker', T(x, y, z) @ RY(yaw), {**idle(t), 'face': face, 'bulb': bulb, 'eyes': eyes, **(pose or {})}, t)

def bunny_lost(o, t, x, z, face=SCARED, eyes=True, ear=1.0, flap=0.0, yaw=0.0):
    bunny(o, T(x, 0, z) @ RY(yaw), t, face, flap, ear)
    if eyes:
        for sx in (-1, 1):
            sph(o, T(x + sx * 0.08, 0.72, z + 0.2) @ S(0.05, 0.07, 0.02), WHITE, 0.3, 2.2, shadow=False)

# --- vignette sets for the montage
def porch(o, t, L):
    ground(o, T(0, -0.5, 0) @ S(60, 0.5, 60), C('#DDE6F4'), gloss=0.25)
    sky(o, t)
    nhouse(o, 0, -2.2, C('#F7A6B8'), C('#8E2E4C'), 0.0, L, w=4.6, h=3.0, seed=2)
    nhouse(o, -7, -4, C('#9AD3F5'), C('#34495E'), 0.3, 0.0)
    nhouse(o, 7, -4, C('#B8E986'), C('#6B3E1F'), -0.3, 0.0)
    # porch lamp right of the door
    box(o, T(0.9, 2.0, -0.62), 0.12, 0.18, 0.12, WARM if L > 0.05 else C('#5A5A66'), 0.04, 0.3, emis=2.8 * L, shadow=False)
    cyl(o, T(0, 0.02, 0.6) @ S(2.6, 0.005, 2.0), WARM, 0.0, 0.25 * L, shadow=False)
    box(o, T(0, 0.12, 0.2), 1.6, 0.12, 0.8, C('#9A7A5A'), 0.03, 0.3)
    pine(o, -3.0, 0.5, 0.9); pine(o, 3.2, 0.3, 0.8)
    snowfall(o, t, 0, 0, 6, 4, 30, 7)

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


# =====================================================================================
# Episode 17 scenes (two shots per narration line)
def kk(t, a, b): return ease((t - a) / (b - a))
FL = lambda t, at_, d=0.3: {'flash': flashk(t, at_, d)}

def street_row(o, t, L, lamps_on=None):
    """a short snowy street: houses both sides, lamps along it"""
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#DDE6F4'), gloss=0.25)
    ground(o, T(0, 0.01, 0) @ S(2.6, 0.02, 80), C('#9AA2B8'))
    sky(o, t)
    for k in range(-3, 4):
        for s in (-1, 1):
            wc, rc = HOUSE_COLS[(k * 3 + (s > 0)) % 6]
            Lk = L(k, s) if callable(L) else L
            nhouse(o, s * 8.0, k * 7.0 - 4, C(wc), C(rc), -s * math.pi / 2, Lk, seed=k + s)
    for i, (x, z) in enumerate(((-3.6, 2.0), (3.6, -1.0), (-3.6, -5.0), (3.6, -9.0))):
        on = lamps_on[i] if lamps_on is not None else (L(0, 1) if callable(L) else L)
        nlamp(o, x, z, on)
    snowfall(o, t, 0, 0, 8, 6, 40, 8)

# 1: hook — overhead push down on Zoe, one clap, the lamp turns on (0.00-2.45)
def s01(t):
    o = []
    on = ramp(t, 1.06, 1.16)
    plaza(o, t, L=0.0, stage=False)
    nlamp(o, 1.4, 1.0, on)
    pz = {**idle(t), 'face': GIRLLAUGH if t > 1.1 else GIRL, 'clap': clapc(t, [1.04]), 'nod': -0.3 * (t > 1.1)}
    person(o, 'zoe', 'zoe', T(0, 0, 1.8), pz, t)
    clapfx(o, hand_pt(T(0, 0, 1.8), 'zoe', pz), t, 1.04)
    c = cam((0.0, 24.0, 14.0), (0.0, 1.0, 0.0), (0.0, 4.2, 8.6), (0.2, 1.7, 1.6), eout(t / 1.6), fov=46, t=t, shake=0.05 * pulse(t, 1.04, 0.3))
    return o, c, envL(0.2 + 0.5 * on), FL(t, 1.06, 0.25)

# 2: {huss} — Dan dribbles, each huss the kids clap once and a lamp lights (2.45-5.45)
HU = [2.594, 3.494, 4.394]
def s02(t):
    o = []
    lamps = [ramp(t, h + 0.08, h + 0.15) for h in HU] + [0.0]
    street_row(o, t, 0.0, lamps_on=[lamps[0], lamps[1], lamps[2], 0.0])
    Hd = person(o, 'dan', 'dan', T(0, 0, 1.0), {**idle(t), 'face': GRIN, 'aR': -0.4, 'sR': 0.25, 'bounce': 0.05 * abs(math.sin(t * 6.28 / 0.9))}, t)
    ball(o, (0.75, dribble(t, HU[0] - 0.45, 0.9, 1.1), 1.2), 0.27, t * 4)
    for i, (nm, x) in enumerate((('kid1', -1.8), ('lil', 1.9))):
        pz = {**idle(t, i), 'face': GRIN if nm == 'kid1' else GIRLLAUGH, 'clap': clapc(t, HU), 'bounce': 0.15 * max(pulse(t, h, 0.3) for h in HU)}
        person(o, nm, nm, T(x, 0, 0.6) @ RY(0.25 * (-1 if x > 0 else 1)), pz, t)
        for h in HU: clapfx(o, hand_pt(T(x, 0, 0.6) @ RY(0.25 * (-1 if x > 0 else 1)), nm, pz), t, h)
    shake = 0.05 * max(pulse(t, h, 0.25) for h in HU)
    c = cam((0.0, 1.6, 8.5), (0.0, 1.9, -1.0), (0.0, 1.3, 7.2), (0.0, 2.0, -1.0), kk(t, 2.45, 5.45), fov=50, t=t, shake=shake)
    return o, c, envL(0.15 + 0.25 * sum(lamps)), FL(t, HU[-1] + 0.1, 0.2)

# 3: "But clap twice..." a dad claps twice (5.45-6.95)
DADCL = [5.85, 6.15]
def s03(t):
    o = []
    porch(o, t, 1.0)
    pz = {**idle(t), 'face': HAPPY if t < 6.3 else SHOCK, 'clap': clapc(t, DADCL)}
    person(o, 'dad', 'dad', T(0, 0, 0.9), pz, t)
    for c_ in DADCL: clapfx(o, hand_pt(T(0, 0, 0.9), 'dad', pz), t, c_)
    c = cam((0.0, 2.2, 6.8), (0.0, 2.0, 0.9), (0.0, 2.1, 5.6), (0.0, 2.1, 0.9), kk(t, 5.45, 6.95), fov=44, t=t)
    return o, c, envL(1.0), {}

# 4: "...and every light goes out until morning." the whole street goes dark in a wave (6.95-9.00)
def s04(t):
    o = []
    def L(k, s): return 1.0 - ramp(t, 7.2 + 0.12 * (3 - k), 7.35 + 0.12 * (3 - k))
    lamps = [1.0 - ramp(t, 7.3 + 0.15 * i, 7.4 + 0.15 * i) for i in range(4)]
    street_row(o, t, L, lamps_on=lamps)
    for i, (nm, x, z) in enumerate((('dad', 0.6, 1.0), ('kid2', -1.4, -2.0), ('adult2', 1.6, -4.5))):
        dark = t > 7.6
        person(o, nm, nm, T(x, 0, z) @ RY(0.3), {**idle(t, i), 'face': SHOCK if nm != 'kid2' else SCARED, 'eyes': dark, 'ph': i * 0.3}, t)
    c = cam((0.0, 9.0, 13.0), (0.0, 0.5, -3.0), (0.0, 7.0, 11.0), (0.0, 0.8, -3.0), kk(t, 6.95, 9.0), fov=50, t=t)
    k = ramp(t, 7.2, 8.0)
    return o, c, env_mix(envL(1.0), ENV_DARK, k), {}

# 5: Grandma claps, her porch lights up (9.00-11.05)
def s05(t):
    o = []
    on = ramp(t, 9.5, 9.6)
    porch(o, t, on)
    pz = {**idle(t), 'face': GIRLLAUGH if t > 9.6 else HAPPY, 'clap': clapc(t, [9.47])}
    person(o, 'granny', 'granny', T(0.0, 0.24, 0.6), pz, t)
    clapfx(o, hand_pt(T(0.0, 0.24, 0.6), 'granny', pz), t, 9.47)
    if t < 10.1:
        c = cam((-1.5, 2.6, 8.0), (0.0, 1.9, 0.4), (-1.0, 2.4, 6.8), (0.0, 2.0, 0.4), kk(t, 9.0, 10.1), fov=44, t=t, shake=0.04 * pulse(t, 9.5, 0.3))
    else:
        c = cam((0.6, 2.3, 4.4), (0.0, 2.3, 0.6), (0.5, 2.3, 4.0), (0.0, 2.3, 0.6), kk(t, 10.1, 11.05), fov=40, t=t)
    return o, c, env_mix(ENV_DARK, ENV_LIT, 0.25 + 0.75 * on), FL(t, 9.52, 0.25)

# 6: the baker claps, his oven glows (11.05-13.10)
def s06(t):
    o = []
    on = ramp(t, 11.75, 11.95)
    bakery(o, t, on)
    pz = {**idle(t), 'face': GRIN, 'clap': clapc(t, [11.72])}
    person(o, 'baker', 'baker', T(-1.5, 0, 0.4) @ RY(0.4), pz, t)
    clapfx(o, hand_pt(T(-1.5, 0, 0.4) @ RY(0.4), 'baker', pz), t, 11.72)
    if t < 12.2:
        c = cam((-0.8, 2.3, 6.6), (-1.0, 1.9, 0.0), (-0.9, 2.2, 5.8), (-1.0, 2.0, 0.0), kk(t, 11.05, 12.2), fov=44, t=t)
    else:
        c = cam((1.6, 1.6, 3.2), (0.0, 1.4, -1.3), (1.3, 1.6, 2.6), (0.0, 1.4, -1.3), kk(t, 12.2, 13.1), fov=44, t=t)
    return o, c, env_mix(ENV_ROOMN, ENV_LIT, 0.3 + 0.4 * on), FL(t, 11.76, 0.2)

# 7: Dan claps, his ball glows like the moon (13.10-15.35)
def s07(t):
    o = []
    on = ramp(t, 13.5, 13.7)
    plaza(o, t, L=0.0, stage=False)
    toss = t < 13.45
    pz = {**idle(t), 'face': GRIN, 'clap': clapc(t, [13.45])} if t < 13.9 else {**idle(t), 'face': GRIN, 'aR': -2.9, 'sR': 0.2, 'aL': -0.3}
    root = T(-1.0, 0, 2.5) @ RY(0.0)
    person(o, 'dan', 'dan', root, pz, t)
    if t < 13.9:
        by = 2.3 + 1.6 * math.sin(math.pi * cl((t - 13.1) / 0.8))
        bp_ = (-1.0, by, 2.9)
    else:
        bp_ = (-0.45, 3.35 + 0.05 * math.sin(t * 3), 2.6)
    sph(o, T(*bp_) @ S(0.3), C('#FFF4C8') if on > 0.05 else BALL, 0.5, 2.4 * on, shadow=False)
    if on > 0.05: sparkle(o, bp_, t, 8, 0.55, C('#FFF4C8'), 0.05)
    clapfx(o, hand_pt(root, 'dan', {'clap': 1}), t, 13.45)
    if t < 14.45:
        c = cam((-1.0, 2.2, 8.4), (-1.0, 2.2, 2.5), (-1.0, 2.1, 7.4), (-1.0, 2.4, 2.5), kk(t, 13.1, 14.45), fov=46, t=t)
    else:   # low angle: ball held up against the night sky next to the real moon
        c = cam((-0.4, 0.5, 6.2), (-0.6, 3.3, 2.5), (-0.4, 0.4, 5.6), (-0.6, 3.6, 2.5), kk(t, 14.45, 15.35), fov=50, t=t)
    return o, c, envL(0.3 * on), FL(t, 13.5, 0.25)

# 8: "Me? I always clap twice." Milo in front of his lit house, claps twice -> dark (15.35-17.00)
MECL = [16.2, 16.46]
def s08(t):
    o = []
    dark = ramp(t, 16.5, 16.6)
    porch(o, t, 1.0 - dark)
    pz = {**idle(t), 'face': GRIN if t < 16.1 else (DETER if t < 16.55 else SHOCK), 'clap': clapc(t, MECL), 'eyes': t > 16.6}
    if t < 15.95: pz.update(tilt=0.15, sL=0.5, sR=0.5, aL=-0.3, aR=-0.3); del pz['clap']
    Hd = person(o, 'milo', 'milo', T(0, 0, 1.0), pz, t)
    for c_ in MECL: clapfx(o, hand_pt(T(0, 0, 1.0), 'milo', {'clap': 1}), t, c_)
    c = cam((0.0, 2.2, 6.0), (0.0, 2.1, 1.0), (0.0, 2.2, 4.9), (0.0, 2.2, 1.0), kk(t, 15.35, 17.0), fov=42, t=t, shake=0.04 * pulse(t, 16.55, 0.35))
    return o, c, env_mix(envL(1.0), ENV_DARK, dark), {}

# 9: "So I wear giant oven mittens." Milo walks down the lit street in big red mittens, kids stare (17.00-18.80)
def s09(t):
    o = []
    street_row(o, t, 1.0)
    z = -1.5 + 0.9 * (t - 17.0)
    pz = {**walk(t, 6.5, 0.45), 'face': BLUSH, 'mitt': True, 'sL': 0.25, 'sR': 0.25}
    person(o, 'milo', 'milo', T(0, 0, z) @ RY(math.pi), pz, t) if False else person(o, 'milo', 'milo', T(0, 0, z), {**pz}, t)
    for i, (nm, x, zz) in enumerate((('kid3', -2.2, -1.0), ('zoe', 2.1, -0.5), ('kid1', 2.6, -3.0))):
        person(o, nm, nm, T(x, 0, zz) @ RY(faceto(x, zz, 0, z)), {**idle(t, i), 'face': SHOCK if nm != 'zoe' else GIRLLAUGH, 'aR': -1.4 if i == 0 else 0, 'sR': 0.2}, t)
    if t < 17.9:
        c = cam((0.0, 2.0, z + 6.5), (0.0, 1.6, z), (0.0, 2.0, z + 5.6), (0.0, 1.6, z), kk(t, 17.0, 17.9), fov=46, t=t)
    else:
        c = cam((1.6, 1.9, z + 4.4), (0.0, 1.5, z), (1.4, 1.9, z + 3.9), (0.0, 1.5, z), kk(t, 17.9, 18.8), fov=44, t=t)
    return o, c, envL(1.0), {}

# 10-11: Noodle on Milo's shoulder: "Just one clap!" (18.80-21.80)
def s10(t):
    o = []
    plaza(o, t, L=1.0, stage=False)
    yaw = 0.0
    milo(o, t, 0.0, 2.0, yaw, face=HAPPY, mitt=True, nface=HAM if t < 20.0 else HAMSHOUT, narms=0.4,
         pose={'aL': -0.4, 'aR': -0.4})
    c = cam((1.0, 2.4, 7.4), (0.2, 2.1, 2.0), (0.9, 2.4, 6.6), (0.2, 2.2, 2.0), kk(t, 18.8, 20.55), fov=42, t=t)
    return o, c, envL(1.0), {}

def s11(t):
    o = []
    plaza(o, t, L=1.0, stage=False)
    milo(o, t, 0.0, 2.0, 0.0, face=GRIN, mitt=True, nface=HAMSHOUT, narms=1.0 if t > 20.7 else 0.5, nbounce=0.12 * pulse(t, 20.75, 0.3))
    c = cam((0.9, 2.3, 4.8), (0.4, 1.95, 2.0), (0.8, 2.3, 4.3), (0.4, 1.95, 2.0), kk(t, 20.55, 21.8), fov=40, t=t, shake=0.03 * pulse(t, 20.75, 0.3))
    return o, c, envL(1.0), {}

# 12: "Tonight was the big tree lighting." wide crane over the crowd to the dark tree (21.80-23.55)
def s12(t):
    o = []
    plaza(o, t, L=1.0)
    crowd(o, t, face=HAPPY)
    milo(o, t, mitt=True)
    c = cam((0.0, 3.0, 13.0), (0.0, 3.0, -4.0), (0.0, 5.5, 11.0), (0.0, 4.0, -6.0), kk(t, 21.8, 23.55), fov=50, t=t)
    return o, c, envL(1.0), {}

# 13-14: Mister Flicker (LOW ANGLE), jumps on stage (23.55-26.20)
def s13(t):
    o = []
    plaza(o, t, L=1.0)
    flicker(o, t, 2.6, 0.0, -1.6, yaw=-0.5, face=GRIN, pose={'aR': -2.7, 'sR': 0.3 + 0.2 * math.sin(t * 8), 'aL': -0.3})
    c = cam((4.6, 0.5, 2.6), (2.4, 2.9, -1.6), (4.2, 0.45, 2.1), (2.4, 3.0, -1.6), kk(t, 23.55, 24.9), fov=48, t=t)
    return o, c, envL(1.0), {}

JU = 25.19; LAND = 25.75
def s14(t):
    o = []
    plaza(o, t, L=1.0)
    k = cl((t - JU) / (LAND - JU))
    x = 2.6 * (1 - k); z = -1.6 - 1.8 * k
    y = 0.6 * k + 1.6 * math.sin(math.pi * k)
    sq = 1 - 0.25 * pulse(t, LAND, 0.25)
    flicker(o, t, x, y, z, yaw=0.0, face=GRIN, pose={'aL': -2.5 * k, 'aR': -2.5 * k, 'sL': 0.4, 'sR': 0.4, 'squash': sq, 'lL': -0.6 * math.sin(math.pi * k), 'lR': 0.3 * math.sin(math.pi * k)})
    crowd(o, t, face=HAPPY)
    milo(o, t, mitt=True)
    c = cam((0.0, 3.6, 9.5), (0.0, 2.2, -3.0), (0.0, 3.4, 8.5), (0.0, 2.4, -3.0), kk(t, 24.9, 26.2), fov=52, t=t, shake=0.06 * pulse(t, LAND, 0.35))
    return o, c, envL(1.0), {}

# 15-16: "Everybody, one clap... now!" (26.20-28.65)
NOW = 28.0
def s15(t):
    o = []
    plaza(o, t, L=1.0)
    flicker(o, t, 0.0, 0.6, -3.4, 0.0, face=GRIN, pose={'aL': -2.8, 'aR': -2.8, 'sL': 0.35, 'sR': 0.35, 'bounce': 0.05 * abs(math.sin(t * 5))})
    c = cam((0.8, 0.7, 2.0), (0.0, 3.4, -3.4), (0.7, 0.6, 1.4), (0.0, 3.5, -3.4), kk(t, 26.2, 27.75), fov=50, t=t)
    return o, c, envL(1.0), {}

def s16(t):
    o = []
    plaza(o, t, L=1.0)
    crowd(o, t, face=DETER if t < NOW else GRIN, clap=[NOW])
    milo(o, t, mitt=True, face=DETER, pose={'aL': -0.5, 'aR': -0.5})
    for nm, x, z in CROWD[:6]:
        clapfx(o, hand_pt(T(x, 0, z) @ RY(faceto(x, z, 0, TZ)), nm, {'clap': 1}), t, NOW)
    c = cam((0.4, 3.0, -3.8), (0.3, 1.6, 3.0), (0.4, 3.0, -3.3), (0.3, 1.6, 3.0), kk(t, 27.75, 28.65), fov=50, t=t, shake=0.05 * pulse(t, NOW, 0.3))
    return o, c, envL(1.0), FL(t, NOW, 0.2)

# 17-18: the tree lights up in a million colors (28.65-31.05)
def treelit(t): return ramp(t, 28.95, 30.0)
def s17(t):
    o = []
    plaza(o, t, L=1.0, lit=treelit(t))
    crowd(o, t, face=SHOCK, up=1.0)
    c = cam((0.0, 0.6, 4.0), (0.0, 2.0, TZ), (0.0, 0.8, 3.2), (0.0, 7.5, TZ), kk(t, 28.65, 29.9), fov=58, t=t)
    return o, c, envL(1.0), {}

def s18(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0)
    crowd(o, t, face=GRIN, up=0.6)
    milo(o, t, mitt=True, face=GRIN, nface=GRIN, narms=1.0, pose={'nod': -0.2})
    c = cam((1.6, 2.0, -2.4), (0.4, 2.0, 2.0), (1.3, 2.0, -1.8), (0.4, 2.1, 2.0), kk(t, 29.9, 31.05), fov=48, t=t)
    return o, c, envL(1.0, env_mix(ENV_TOWN, ENV_LIT, 0.3)), {}

# 19-20: "It was so beautiful..." then everybody starts clapping (31.05-34.10)
APP = 32.63
def s19(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0)
    crowd(o, t, face=BLUSH, up=0.4)
    milo(o, t, mitt=True, face=BLUSH, nface=BLUSH, pose={'nod': -0.3})
    sparkle(o, (MX, 2.2, MZ), t, 6, 0.9)
    c = cam((MX + 0.4, 2.4, MZ - 4.6), (MX, 2.25, MZ), (MX + 0.3, 2.35, MZ - 3.9), (MX, 2.3, MZ), kk(t, 31.05, 32.5), fov=42, t=t)
    return o, c, envL(1.0), {}

def s20(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0)
    a = ramp(t, APP, APP + 0.3)
    crowd(o, t, face=GRIN, app=a if t > APP else 0.0)
    milo(o, t, mitt=True, face=GRIN if t < 33.3 else SHOCK, nface=HAM if t < 33.3 else HAMSHOUT)
    flicker(o, t, 0.0, 0.6, -3.4, 0.0, face=GRIN if t < 33.2 else VSHOCK, pose={'aL': -1.6 * (t > 33.2), 'aR': -1.6 * (t > 33.2), 'sL': 0.3 + 0.3 * math.sin(t * 14) * (t > 33.2), 'sR': 0.3 - 0.3 * math.sin(t * 14) * (t > 33.2)})
    c = cam((2.6, 3.6, -6.6), (0.0, 1.6, 2.6), (2.4, 3.4, -6.0), (0.0, 1.6, 2.6), kk(t, 32.5, 34.1), fov=52, t=t)
    return o, c, envL(1.0), {}

# 21-23: "Clap, clap, clap." three fast hand close-ups (34.10-35.05)
def hands_cu(t, nm, ti, x0, cam_off, yaw=0.0):
    o = []
    plaza(o, t, L=1.0, lit=1.0)
    root = T(x0, 0, 2.0) @ RY(yaw)
    pz = {**idle(t), 'face': GRIN if nm != 'granny' else GIRLLAUGH, 'clap': clapc(t, [ti]), 'clapup': 0.2}
    person(o, nm, nm, root, pz, t)
    hp_ = hand_pt(root, nm, pz)
    clapfx(o, hp_, t, ti, s=0.7)
    c = cam((hp_[0] + cam_off[0], hp_[1] + cam_off[1], hp_[2] + 2.3), hp_, (hp_[0] + cam_off[0] * 0.8, hp_[1] + cam_off[1], hp_[2] + 2.0), hp_, ease(t - ti + 0.2), fov=40, t=t, shake=0.04 * pulse(t, ti, 0.2))
    return o, c, envL(1.0), {'flash': 0.35 * flashk(t, ti, 0.15)}
def s21(t): return hands_cu(t, 'granny', 34.24, 0.0, (0.6, 0.4))
def s22(t): return hands_cu(t, 'baker', 34.53, 0.0, (-0.6, 0.3))
def s23(t): return hands_cu(t, 'dan', 34.82, 0.0, (0.3, 0.5))

# 24: "Every light in town went out." wide high shot: tree, houses, lamps go dark (35.05-36.75)
def s24(t):
    o = []
    off = ramp(t, 35.4, 36.3)
    tl = 1.0 - ramp(t, 35.3, 35.55)
    L = 1.0 - ramp(t, 35.7, 36.0)
    plaza(o, t, L=L, lit=tl)
    crowd(o, t, face=SHOCK if t > 35.5 else GRIN, app=1.0 if t < 35.4 else 0.0, eyes=t > 36.2)
    milo(o, t, mitt=True, face=SHOCK, eyes=t > 36.2)
    c = cam((0.0, 16.0, 16.0), (0.0, 1.0, -3.0), (0.0, 13.0, 14.0), (0.0, 1.0, -3.0), kk(t, 35.05, 36.75), fov=54, t=t)
    return o, c, env_mix(envL(1.0), ENV_DARK, off), {}

# 25: "Pitch black." only eyes blinking in the dark (36.75-37.40)
def s25(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, snow=False, skyk=0.0)
    crowd(o, t, face=SHOCK, eyes=True)
    milo(o, t, mitt=True, face=SHOCK, eyes=True)
    c = cam((0.4, 2.0, -3.0), (0.4, 1.9, 2.5), (0.4, 2.0, -2.6), (0.4, 1.9, 2.5), kk(t, 36.75, 37.4), fov=50, t=t)
    env = dict(ENV_DARK, sunc=hexc('#000000', 0.0), sky=hexc('#000000', 0.0), gnd=hexc('#000000', 0.0), fog=hexc('#000000', 1.0), top=hexc('#000000', 1.0))
    return o, c, env, {}

# 26: "On the longest night of the year." dark town under the moon (37.40-39.05)
def s26(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0)
    crowd(o, t, face=SAD, eyes=True)
    milo(o, t, mitt=True, face=SAD, eyes=True)
    c = cam((-6.0, 3.0, 12.0), (2.0, 6.0, -10.0), (-5.0, 4.0, 11.0), (3.0, 9.0, -14.0), kk(t, 37.4, 39.05), fov=56, t=t)
    return o, c, ENV_DARK, {}

# 27-28: a little bunny got lost; the kids call him (39.05-41.95)
def s27(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    bunny_lost(o, t, 5.5 - 0.6 * (t - 39.05), -1.0, yaw=-1.2)
    c = cam((4.2, 0.8, 1.6), (5.0, 0.7, -1.0), (4.4, 0.75, 1.1), (5.0, 0.7, -1.0), kk(t, 39.05, 40.3), fov=46, t=t)
    return o, c, ENV_DARK, {}

def s28(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0)
    for i, (nm, x, z, y_) in enumerate((('zoe', -0.8, 2.4, 0.5), ('kid1', 0.8, 2.6, -0.4), ('lil', 0.0, 3.6, 0.1))):
        pz = {**idle(t, i), 'face': SCARED if nm != 'kid1' else SHOCK, 'eyes': True, 'ph': i * 0.4,
              'aL': -2.2, 'aR': -2.2, 'sL': -0.35, 'sR': -0.35, 'yaw': 0.5 * math.sin(t * 1.5 + i)}
        person(o, nm, nm, T(x, 0, z) @ RY(y_), pz, t)
    c = cam((0.0, 2.0, 9.0), (0.0, 1.8, 2.6), (0.0, 1.9, 8.0), (0.0, 1.9, 2.6), kk(t, 40.3, 41.95), fov=44, t=t)
    return o, c, ENV_DARK, {}

# 29: {patryk} the kids yell his name (41.95-43.55)
def s29(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0)
    for i, (nm, x) in enumerate((('zoe', -0.55), ('kid1', 0.55))):
        pz = {**idle(t, i), 'face': SHOCK, 'eyes': False, 'aL': -2.2, 'aR': -2.2, 'sL': -0.35, 'sR': -0.35, 'nod': -0.25, 'bounce': 0.06 * abs(math.sin(t * 9))}
        person(o, nm, nm, T(x, 0, 2.5), pz, t)
    c = cam((0.0, 2.3, 7.0), (0.0, 2.1, 2.5), (0.0, 2.3, 5.8), (0.0, 2.15, 2.5), kk(t, 41.95, 43.55), fov=40, t=t, shake=0.04 * (t > 42.05))
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.35), {}

# 30-31: Noodle grabs Milo's ear: "Just one clap!" (43.55-46.05)
def s30(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    tug = 0.18 * pulse(t, 44.69, 0.5)
    milo(o, t, 0.0, 2.0, 0.0, face=SAD if t < 44.6 else SHOCK, mitt=True, nface=DETER if False else HAM, narms=1.0 if t > 44.4 else 0.2, pose={'tilt': -tug})
    c = cam((0.7, 2.4, 6.2), (0.25, 2.2, 2.0), (0.6, 2.4, 5.5), (0.25, 2.2, 2.0), kk(t, 43.55, 44.9), fov=42, t=t)
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.4), {}

def s31(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    milo(o, t, 0.0, 2.0, 0.0, face=SAD, mitt=True, nface=HAMSHOUT, narms=1.0, nbounce=0.12 * pulse(t, 45.0, 0.3))
    c = cam((0.8, 2.3, 4.7), (0.45, 2.0, 2.0), (0.75, 2.3, 4.2), (0.45, 2.0, 2.0), kk(t, 44.9, 46.05), fov=40, t=t, shake=0.03 * pulse(t, 45.0, 0.3))
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.4), {}

# 32: Milo pulls off his mittens (46.05-47.40)
MOFF = 46.75
def s32(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    mitt = t < MOFF
    milo(o, t, 0.0, 2.0, 0.0, face=DETER, mitt=mitt, nface=HAM, narms=0.6,
         pose={'aL': -1.2 + 0.8 * pulse(t, MOFF, 0.4), 'aR': -1.2 - 0.6 * pulse(t, MOFF + 0.3, 0.4), 'sL': 0.2, 'sR': 0.2})
    mittens_fly(o, t, MOFF, 0.0, 2.0, 0.0)
    c = cam((0.0, 2.0, 7.4), (0.0, 1.8, 2.0), (0.0, 2.0, 6.6), (0.0, 1.9, 2.0), kk(t, 46.05, 47.4), fov=46, t=t)
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.4), {}

# 33: "clapped once. Well... twice." nothing happens, Milo sad (47.40-49.75)
ONCE = [47.85, 49.05]
def s33(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    pz = {'clap': clapc(t, ONCE)}
    Hd = milo(o, t, 0.0, 2.0, 0.0, face=DETER if t < 48.1 else (NEUTRAL if t < 49.0 else SAD), nface=HAM if t < 49.1 else SAD, narms=0.2, pose=pz)
    for c_ in ONCE: clapfx(o, hand_pt(T(0, 0, 2.0), 'milo', {'clap': 1}), t, c_, s=0.8)
    if t < 48.6:
        c = cam((0.0, 2.1, 6.6), (0.0, 1.9, 2.0), (0.0, 2.1, 6.0), (0.0, 1.9, 2.0), kk(t, 47.4, 48.6), fov=44, t=t)
    else:
        c = cam((0.4, 2.35, 4.6), (0.15, 2.2, 2.0), (0.35, 2.35, 4.1), (0.15, 2.2, 2.0), kk(t, 48.6, 49.75), fov=40, t=t)
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.4), {}

# 34-35: the hand slips... a THIRD clap (49.75-52.00)
THIRD = 51.3
def s34(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    slip = ramp(t, 50.4, 50.75)
    pz = {'clap': 0.12 + 0.4 * slip, 'roll': 0.12 * slip, 'lL': -0.5 * slip, 'lR': 0.3 * slip}
    milo(o, t, 0.0, 2.0, 0.0, face=SHOCK if t > 50.5 else SAD, nface=HAMSHOUT if t > 50.6 else SAD, narms=1.0 * slip, pose=pz)
    hp_ = hand_pt(T(0, 0, 2.0), 'milo', {})
    c = cam((0.9, 1.6, 4.8), hp_, (0.7, 1.6, 4.2), hp_, kk(t, 49.75, 50.95), fov=44, t=t)
    return o, c, env_mix(ENV_DARK, ENV_TOWN, 0.4), {}

def s35(t):
    o = []
    plaza(o, t, L=0.0, lit=0.0, stage=False)
    pz = {'clap': clapc(t, [THIRD], base=0.3, w=0.12), 'roll': 0.12, 'lL': -0.5, 'lR': 0.3}
    milo(o, t, 0.0, 2.0, 0.0, face=SHOCK, nface=HAMSHOUT, narms=1.0, pose=pz)
    hp_ = hand_pt(T(0, 0, 2.0), 'milo', {'clap': 1})
    clapfx(o, hp_, t, THIRD, C('#C8FFE0'), s=1.6)
    d = t - THIRD
    if 0 <= d < 0.7:   # light shockwave ring
        tor(o, T(*hp_) @ RX(math.pi / 2) @ S(0.3 + 5 * d, 0.3 + 5 * d, 0.6), C('#C8FFE0'), 0.0, 2.0 * (1 - d / 0.7))
    c = cam((0.0, 1.7, 3.4), hp_, (0.0, 1.7, 3.0), hp_, kk(t, 50.95, 52.0), fov=44, t=t, shake=0.08 * pulse(t, THIRD, 0.5))
    return o, c, env_mix(ENV_DARK, ENV_AUR, 0.6 * pulse(t, THIRD, 0.6)), {'flash': 0.9 * flashk(t, THIRD, 0.5)}

# 36: "Nobody had ever clapped three times." everyone gasps, the sky starts to glow (52.00-53.90)
def s36(t):
    o = []
    a = 0.25 * ramp(t, 52.6, 53.9)
    plaza(o, t, L=0.0, lit=0.0, aur=a)
    crowd(o, t, face=SHOCK, eyes=False, look=(0.0, 2.0), skip=())
    milo(o, t, 0.0, 2.0, None, face=SHOCK, nface=HAMSHOUT, narms=1.0)
    c = cam((0.0, 3.6, -4.6), (0.0, 1.6, 2.6), (0.0, 3.3, -4.0), (0.0, 1.7, 2.6), kk(t, 52.0, 53.9), fov=52, t=t)
    return o, c, env_mix(env_mix(ENV_DARK, ENV_TOWN, 0.45), ENV_AUR, a), {}

# 37-38: the sky lights up: green, pink and gold (53.90-56.25)
SKY = 54.45
def s37(t):
    o = []
    a = 0.25 + 0.75 * ramp(t, SKY, SKY + 0.6)
    L = ramp(t, SKY + 0.2, SKY + 0.5)
    plaza(o, t, L=L, lit=L, aur=a)
    crowd(o, t, face=SHOCK, up=1.0)
    milo(o, t, 0.0, 2.0, face=SHOCK, nface=HAMSHOUT, narms=1.0, pose={'nod': -0.4})
    c = cam((0.0, 0.8, 9.0), (0.0, 6.0, -10.0), (0.0, 0.7, 8.2), (0.0, 12.0, -20.0), kk(t, 53.9, 55.0), fov=60, t=t)
    return o, c, env_mix(ENV_DARK, ENV_AUR, a), FL(t, SKY, 0.4)

def s38(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0, aur=1.0)
    crowd(o, t, face=GRIN, up=1.0, cheer=ramp(t, 55.3, 55.6))
    milo(o, t, 0.0, 2.0, face=GRIN, nface=GRIN, narms=1.0, pose={'nod': -0.35, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3})
    c = cam((1.4, 1.6, -2.6), (0.2, 2.4, 3.0), (1.1, 1.6, -2.0), (0.2, 2.4, 3.0), kk(t, 55.0, 56.25), fov=50, t=t)
    return o, c, ENV_AUR, {}

# 39-40: on top of the tree, the potato lights up and sings (56.25-60.40)
POTON = 57.75; SINGS = 59.9
def s39(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=ramp(t, POTON, POTON + 0.3))
    crowd(o, t, face=GRIN, up=1.0)
    c = cam((0.0, 1.8, 2.0), (0.0, 3.0, TZ), (0.0, 4.6, 0.8), (0.0, TOP_Y + 0.9, TZ), kk(t, 56.25, 57.9), fov=50, t=t)
    return o, c, ENV_AUR, FL(t, POTON, 0.3)

def s40(t):
    o = []
    sing = ramp(t, SINGS, SINGS + 0.15) * (0.5 + 0.5 * math.sin(t * 11))
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, sing=sing, potface=GRIN)
    notes(o, (0.6, TOP_Y + 1.6, TZ + 0.6), t, [SINGS, SINGS + 0.25])
    c = cam((0.4, TOP_Y + 1.5, TZ + 5.6), (0.0, TOP_Y + 1.1, TZ), (0.3, TOP_Y + 1.4, TZ + 4.8), (0.0, TOP_Y + 1.1, TZ), kk(t, 58.2, 60.4), fov=44, t=t)
    return o, c, ENV_AUR, {}

# 41-42: {papa_fritas} the plaza parties under the aurora (60.40-63.75)
def s41(t):
    o = []
    sing = 0.5 + 0.5 * math.sin(t * 11)
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, sing=sing, potface=GRIN)
    crowd(o, t, face=GRIN, dancek=1.0, up=0.3)
    milo(o, t, 0.0, 2.0, face=GRIN, nface=GRIN, narms=1.0, pose=dance(t, 0.4, GRIN), nbounce=0.1 * abs(math.sin(t * 9)))
    flicker(o, t, 0.0, 0.6, -3.4, 0.0, GRIN, pose=dance(t, 1.0, GRIN))
    notes(o, (0.6, TOP_Y + 1.6, TZ + 0.6), t, [60.6, 61.2, 61.8])
    confetti(o, (0, 7.0, -1.0), t - 60.45, n=70, seed=4, spread=6)
    c = cam((0.0, 3.2, 12.0), (0.0, 4.2, -3.0), (0.0, 3.0, 10.6), (0.0, 4.4, -3.0), kk(t, 60.4, 62.0), fov=54, t=t)
    return o, c, ENV_AUR, {'flash': 0.08 * (0.5 + 0.5 * math.sin(t * 12))}

def s42(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, sing=0.5 + 0.5 * math.sin(t * 11), potface=GRIN)
    crowd(o, t, face=GRIN, dancek=1.0, skip=('dan', 'zoe', 'lil', 'kid2', 'adult2', 'kid3', 'sis', 'friend', 'kid1', 'dad'))
    person(o, 'dan', 'dan', T(-1.4, 0, 2.6) @ RY(0.4), {**dance(t, 0.2, GRIN), 'aR': -2.9}, t)
    sph(o, T(-1.0, 3.6 + 0.2 * math.sin(t * 5), 2.9) @ S(0.3), C('#FFF4C8'), 0.5, 2.4, shadow=False)
    bunny(o, T(1.4, 0.25 * abs(math.sin(t * 7)), 2.8) @ RY(-0.4), t, GRIN, 1.0, 1.0)
    milo(o, t, 0.0, 2.0, 0.0, face=GRIN, nface=GRIN, narms=1.0, pose=dance(t, 0.4, GRIN), nbounce=0.1 * abs(math.sin(t * 9)))
    confetti(o, (0, 7.0, 1.0), t - 61.0, n=60, seed=6, spread=6)
    c = cam((0.0, 2.2, 8.4), (0.0, 1.9, 2.4), (0.0, 2.1, 7.4), (0.0, 1.9, 2.4), kk(t, 62.0, 63.75), fov=48, t=t)
    return o, c, ENV_AUR, {}

# 43: "But nobody knows what four claps do." Milo to camera, Noodle on his shoulder (63.75-65.95)
def s43(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, potface=GRIN)
    milo(o, t, 0.0, 2.0, 0.0, face=SMUG if False else DETER, nface=HAM, narms=0.3, pose={'tilt': 0.12, 'nod': 0.05})
    if t < 64.95:
        c = cam((0.0, 2.3, 7.2), (0.1, 2.1, 2.0), (0.0, 2.3, 6.2), (0.1, 2.1, 2.0), kk(t, 63.75, 64.95), fov=42, t=t)
    else:
        c = cam((0.2, 2.35, 4.6), (0.2, 2.2, 2.0), (0.2, 2.35, 4.0), (0.2, 2.2, 2.0), kk(t, 64.95, 65.95), fov=40, t=t)
    return o, c, ENV_AUR, {}

# 44: Noodle: "Just one clap!" (65.95-67.95)
def s44(t):
    o = []
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, potface=GRIN)
    milo(o, t, 0.0, 2.0, 0.0, face=HAPPY, nface=HAMSHOUT if t > 66.6 else GRIN, narms=1.0 if t > 66.7 else 0.4, nbounce=0.12 * pulse(t, 66.8, 0.3))
    c = cam((0.9, 2.3, 4.5), (0.45, 2.0, 2.0), (0.8, 2.3, 4.0), (0.45, 2.0, 2.0), kk(t, 65.95, 67.95), fov=40, t=t, shake=0.03 * pulse(t, 66.8, 0.3))
    return o, c, ENV_AUR, {}

# 45: "...and clapped four times." four tiny paw claps -> purple flash, the houses start to float (67.95-69.50)
FOUR = [68.3, 68.5, 68.7, 68.9]; BOOM = 69.05
def nood_claps(t):
    c = 0.0
    for ti in FOUR: c = max(c, math.exp(-((t - ti) / 0.05) ** 2))
    return c
def s45(t):
    o = []
    lift = ramp(t, BOOM, BOOM + 1.4)
    plaza(o, t, L=1.0, lit=1.0, aur=1.0, pot=1.0, potface=SHOCK if t > BOOM else GRIN, lift=lift)
    crowd(o, t, face=SHOCK if t > BOOM else GRIN, up=1.0 if t > BOOM else 0.0, skip=('lil', 'kid2', 'zoe', 'dan'))
    Hd = milo(o, t, 0.0, 2.0, 0.0, face=SHOCK if t > BOOM else HAPPY, nood=False, pose={'nod': -0.4 * (t > BOOM)})
    # Noodle on the shoulder clapping his paws (arms 1 = up; paws meet when clapping)
    nb = T(0, 0, 2.0) @ T(0.5, 1.88, 0.02) @ S(0.5)
    cc = nood_claps(t)
    noodle(o, nb, {'face': GRIN if t < BOOM else HAMSHOUT, 'arms': 0.9 - 0.9 * cc}, t=t)
    for ti in FOUR: clapfx(o, (0.5, 2.15, 2.35), t, ti, C('#E0A8FF'), s=0.5)
    if t < 68.95:
        c = cam((0.7, 2.4, 3.6), (0.5, 2.15, 2.0), (0.65, 2.4, 3.3), (0.5, 2.15, 2.0), kk(t, 67.95, 68.95), fov=40, t=t)
    else:
        c = cam((0.0, 1.6, 8.0), (0.0, 3.0, -2.0), (0.0, 1.4, 9.0), (0.0, 4.0, -2.0), kk(t, 68.95, 70.5), fov=56, t=t, shake=0.06 * (t > BOOM))
    p = ramp(t, BOOM, BOOM + 0.3)
    return o, c, env_mix(ENV_AUR, ENV_PURP, p), {'flash': 0.8 * flashk(t, BOOM, 0.4)}

# 46: end card (69.50-70.50): houses floating in purple light
def s46(t): return s45(t)

B = [0.0, 2.45, 5.45, 6.95, 9.0, 11.05, 13.1, 15.35, 17.0, 18.8, 20.55, 21.8, 23.55, 24.9, 26.2, 27.75, 28.65, 29.9, 31.05,
     32.5, 34.1, 34.5, 34.8, 35.05, 36.75, 37.4, 39.05, 40.3, 41.95, 43.55, 44.9, 46.05, 47.4, 49.75, 50.95, 52.0, 53.9,
     55.0, 56.25, 58.2, 60.4, 62.0, 63.75, 65.95, 67.95, 69.5, 70.5]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23,
       s24, s25, s26, s27, s28, s29, s30, s31, s32, s33, s34, s35, s36, s37, s38, s39, s40, s41, s42, s43, s44, s45, s46]
assert len(B) == len(FNS) + 1
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 70.5
CATCHPHRASE = ['"Just', 'one', 'clap!"']
BIG_PHRASES = [['three', 'times.'], ['four', 'times.'], ['Pitch', 'black.']]
EPISODE = 17
