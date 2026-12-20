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
    if hs == 'messy':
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
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(o, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, d['shirt'], 0.1, 0.35)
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
# Episode 15: "In this town, whatever you draw comes to life."
# Shape: school art contest, no Mayor Hush. Milo can only draw potatoes (his Noodle drawing becomes a square potato
# with legs, his bunny gets one giant ear = Patryk). One-off judge Miss Smudge (LOW ANGLE) hates mess and draws a giant
# eraser out of the blackboard that rubs out everything. Milo's potato curse saves the day: he draws a potato on
# purpose, out comes a giant singing potato in a fry hat (Papa Frita), the eraser dances until it rubs itself out.
# Ending: the potato Noodle sleeps in Noodle's bed. Running gag: Noodle's "That's not me!"

PAPER = C('#FFFFFF'); WOOD = C('#B07A4F'); POT2 = C('#A87A44'); CAKE = C('#FF8FB8'); EPINK = C('#FF9EB5'); EBLUE = C('#3E6FD8')
ENV_ART = env_mix(ENV_ROOM, ENV_DAY, 0.25)
ENV_TENSE = env_mix(ENV_ART, ENV_GLOOM, 0.5)
ENV_WIN = env_mix(ENV_ART, ENV_GOLD, 0.5)
ENV_BED = env_mix(ENV_ROOM, ENV_NIGHT, 0.35)

CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=C('#E23B3B'), pants=C('#E23B3B'), shoes=WHITE, hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['lil'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), hair=C('#3B2416'), hairstyle='pony', face=GIRL, scale=0.92)
CHARS['smudge'] = dict(CHARS['teacher'], shirt=C('#2A2A35'), pants=C('#2A2A35'), shoes=C('#B3202A'), hair=C('#1E1E26'), hairstyle='bun', face=TEACHER, scale=1.18)

EZ = {'milo': (0.0, 1.6), 'zoe': (-2.8, 0.2), 'dan': (2.8, 0.2), 'kid1': (-4.6, -2.4), 'lil': (-1.6, -2.8), 'friend': (1.6, -2.8), 'kid3': (4.6, -2.4)}
SIDE = {'milo': 1, 'zoe': -1, 'dan': 1, 'kid1': 1, 'lil': 1, 'friend': 1, 'kid3': -1}
ART = {'zoe': 'cake', 'dan': 'ball', 'kid1': 'house', 'lil': 'flower', 'friend': 'rocket', 'kid3': 'sun'}
DESK = (-4.6, -4.2)
CAKE_P = (-2.8, 0.0, 1.35)
NOOD_P = (-0.6, 0.0, 3.1)      # where the potato Noodle stands
STOOL = (-1.5, 2.3)

CAKE_GONE = 39.25; BALL_GONE = 39.72; DESK_GONE = 40.85; ERASED = 60.3

# ------------------------------------------------------------------ helpers
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; sc = d.get('scale', 1.0)
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks = ('aL', 'sL') if side < 0 else ('aR', 'sR')
    M = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)) @ T(0, -0.42, 0)
    return M @ T(0, -0.56, 0)

def crayon(o, M, col, s=1.0, emis=0.0):
    cyl(o, M @ S(0.055 * s, 0.22 * s, 0.055 * s), col, 0.6, emis)
    cyl(o, M @ T(0, 0.02 * s, 0) @ S(0.058 * s, 0.1 * s, 0.058 * s), C('#FFFFFF') if col != GOLD else C('#FFF3B0'), 0.3, emis * 0.5)
    cone(o, M @ T(0, -0.22 * s, 0) @ RX(math.pi) @ S(0.055 * s, 0.1 * s, 0.055 * s), col, 0.6, emis)

def pop_k(t, at, d=0.4):
    return 0.0 if t < at else back((t - at) / d)

def crumbs(o, p, t, at, n=18, r=1.2, col=None):
    d = t - at
    if d < 0 or d > 2.5: return
    rnd = random.Random(int(at * 91))
    for i in range(n):
        a = rnd.random() * 6.28; v = (0.6 + rnd.random()) * r * 2.2
        x = p[0] + math.cos(a) * v * min(d, 0.6); z = p[2] + math.sin(a) * v * min(d, 0.6) * 0.6
        y = max(0.05, p[1] + 2.5 * min(d, 0.7) - 6 * min(d, 0.7) ** 2)
        box(o, T(x, y, z) @ RY(i) @ RX(d * 5 * (y > 0.06) + i), 0.06, 0.035, 0.05, col or (EPINK if i % 3 else C('#B9B9C4')), 0.02, 0.2, shadow=False)

# ------------------------------------------------------------------ drawings on the canvas (flat shapes on the paper)
def fl(o, M, x, y, rx, ry, col, z=0.0, emis=0.0):
    sph(o, M @ T(x, y, 0.006 + z) @ S(rx, ry, 0.006), col, 0.2, emis, shadow=False)
def fb(o, M, x, y, hx, hy, col, a=0.0, z=0.0):
    box(o, M @ T(x, y, 0.006 + z) @ RZ(a), hx, hy, 0.004, col, 0.002, 0.2, shadow=False)

def art_items(kind):
    """list of draw calls (lambda o, M) in drawing order"""
    L = []
    if kind == 'cake':
        L += [lambda o, M: fb(o, M, 0, -0.2, 0.32, 0.14, CAKE), lambda o, M: fb(o, M, 0, 0.02, 0.24, 0.1, C('#FFFFFF'), z=0.002),
              lambda o, M: fb(o, M, 0, 0.18, 0.2, 0.08, CAKE, z=0.003), lambda o, M: fb(o, M, 0, 0.36, 0.02, 0.1, YEL, z=0.004),
              lambda o, M: fl(o, M, 0, 0.5, 0.04, 0.06, C('#FF7A2C'), 0.005, 1.0)]
    elif kind == 'ball':
        L += [lambda o, M: fl(o, M, 0, 0, 0.3, 0.3, BALL), lambda o, M: fb(o, M, 0, 0, 0.3, 0.012, INK, z=0.003),
              lambda o, M: fb(o, M, 0, 0, 0.012, 0.3, INK, z=0.003), lambda o, M: fb(o, M, -0.15, 0, 0.012, 0.26, INK, 0.3, 0.003)]
    elif kind == 'nood':   # Milo's lumpy hamster (a potato)
        L += [lambda o, M: fl(o, M, 0, -0.05, 0.34, 0.26, POT), lambda o, M: fl(o, M, -0.22, 0.24, 0.07, 0.07, POT, 0.002),
              lambda o, M: fl(o, M, 0.25, 0.2, 0.05, 0.05, POT, 0.002), lambda o, M: fl(o, M, -0.1, 0.0, 0.03, 0.04, INK, 0.003),
              lambda o, M: fl(o, M, 0.12, 0.02, 0.03, 0.04, INK, 0.003), lambda o, M: fb(o, M, 0.0, -0.12, 0.08, 0.012, INK, 0.2, 0.003),
              lambda o, M: fb(o, M, -0.1, -0.36, 0.012, 0.08, INK), lambda o, M: fb(o, M, 0.1, -0.36, 0.012, 0.08, INK)]
    elif kind == 'bunny':
        L += [lambda o, M: fl(o, M, 0, -0.2, 0.26, 0.22, C('#E4E4EE')), lambda o, M: fl(o, M, 0, 0.05, 0.16, 0.14, C('#E4E4EE'), 0.002),
              lambda o, M: fb(o, M, 0.1, 0.45, 0.05, 0.3, C('#FF9FB0'), -0.15, 0.003), lambda o, M: fl(o, M, -0.06, 0.07, 0.025, 0.035, INK, 0.004),
              lambda o, M: fl(o, M, 0.06, 0.07, 0.025, 0.035, INK, 0.004)]
    elif kind == 'potato':
        L += [lambda o, M: fl(o, M, 0, -0.12, 0.3, 0.38, POT), lambda o, M: fb(o, M, 0, 0.42, 0.2, 0.14, RED, z=0.003),
              lambda o, M: fb(o, M, -0.1, 0.6, 0.02, 0.08, GOLD, 0.2, 0.004), lambda o, M: fb(o, M, 0.0, 0.62, 0.02, 0.09, GOLD, 0, 0.004),
              lambda o, M: fb(o, M, 0.1, 0.6, 0.02, 0.08, GOLD, -0.2, 0.004), lambda o, M: fl(o, M, -0.1, -0.02, 0.035, 0.045, INK, 0.004),
              lambda o, M: fl(o, M, 0.1, -0.02, 0.035, 0.045, INK, 0.004), lambda o, M: fl(o, M, 0, -0.2, 0.09, 0.06, C('#8B2A2A'), 0.004)]
    elif kind == 'house':
        L += [lambda o, M: fb(o, M, 0, -0.2, 0.28, 0.22, C('#F6D365')), lambda o, M: fb(o, M, -0.15, 0.16, 0.24, 0.05, RED, 0.6, 0.002),
              lambda o, M: fb(o, M, 0.15, 0.16, 0.24, 0.05, RED, -0.6, 0.002), lambda o, M: fb(o, M, 0, -0.3, 0.07, 0.12, C('#8B5A2B'), z=0.003),
              lambda o, M: fl(o, M, 0.3, 0.5, 0.09, 0.09, YEL)]
    elif kind == 'flower':
        L += [lambda o, M: fb(o, M, 0, -0.25, 0.015, 0.35, C('#35B862'))] + \
             [(lambda i: (lambda o, M: fl(o, M, 0.15 * math.cos(i * 1.257), 0.15 + 0.15 * math.sin(i * 1.257), 0.09, 0.09, C('#FF6FA8'), 0.002)))(i) for i in range(5)] + \
             [lambda o, M: fl(o, M, 0, 0.15, 0.07, 0.07, YEL, 0.004)]
    elif kind == 'rocket':
        L += [lambda o, M: fb(o, M, 0, -0.05, 0.1, 0.3, C('#C8CCD8')), lambda o, M: fb(o, M, 0, 0.3, 0.07, 0.07, RED, 0.785, 0.002),
              lambda o, M: fl(o, M, 0, 0.02, 0.05, 0.05, C('#4FA3FF'), 0.003), lambda o, M: fb(o, M, -0.14, -0.3, 0.06, 0.08, RED, 0.4, 0.002),
              lambda o, M: fb(o, M, 0.14, -0.3, 0.06, 0.08, RED, -0.4, 0.002), lambda o, M: fl(o, M, 0, -0.45, 0.06, 0.1, C('#FF7A2C'), 0.002, 0.8)]
    elif kind == 'sun':
        L += [lambda o, M: fl(o, M, 0, 0, 0.2, 0.2, YEL)] + \
             [(lambda i: (lambda o, M: fb(o, M, 0.32 * math.cos(i * 0.785), 0.32 * math.sin(i * 0.785), 0.08, 0.018, C('#FFA62B'), i * 0.785)))(i) for i in range(8)]
    elif kind == 'eraser':   # chalk lines on the blackboard
        L += [lambda o, M: fb(o, M, 0, 0.32, 0.6, 0.025, WHITE), lambda o, M: fb(o, M, 0, -0.32, 0.6, 0.025, WHITE),
              lambda o, M: fb(o, M, -0.6, 0, 0.025, 0.34, WHITE), lambda o, M: fb(o, M, 0.6, 0, 0.025, 0.34, WHITE),
              lambda o, M: fb(o, M, -0.1, 0, 0.025, 0.34, WHITE), lambda o, M: fl(o, M, 0.28, 0.05, 0.04, 0.05, WHITE),
              lambda o, M: fl(o, M, 0.42, 0.05, 0.04, 0.05, WHITE)]
    return L

def draw_art(o, M, kind, k=1.0):
    L = art_items(kind)
    n = int(math.ceil(len(L) * cl(k) - 1e-6))
    for f in L[:n]: f(o, M)

def easel(o, x, z, art=None, k=1.0, yaw=0.0):
    M = T(x, 0, z) @ RY(yaw)
    for sx in (-1, 1): box(o, M @ T(sx * 0.42, 1.25, 0.12) @ RZ(sx * 0.1) @ RX(-0.08), 0.045, 1.25, 0.045, WOOD, 0.03, 0.4)
    box(o, M @ T(0, 1.2, -0.42) @ RX(0.32), 0.045, 1.25, 0.045, WOOD, 0.03, 0.4)
    box(o, M @ T(0, 1.17, 0.27), 0.6, 0.035, 0.08, WOOD, 0.02, 0.4)
    Cm = M @ T(0, 1.95, 0.22) @ RX(-0.08)
    box(o, Cm, 0.56, 0.7, 0.02, PAPER, 0.01, 0.15)
    if art and k > 0: draw_art(o, Cm @ T(0, 0, 0.02), art, k)
    return Cm

def canvas_pt(x, z, lx=0.0, ly=0.0, f=0.0):
    return (x + lx, 1.95 + ly, z + 0.25 + f)

# ------------------------------------------------------------------ set
def artroom(o, t, desk=1.0, board=None, board_k=0.0, banner=True, gloom=0.0):
    wall = C('#BFE3D9')
    ground(o, T(0, -0.1, 0) @ S(16, 0.1, 16), C('#D9A86C'), checker=0.9, gloss=0.35)
    box(o, T(0, 4.5, -6.2), 10, 4.5, 0.2, wall, 0.02, 0.1)
    box(o, T(-8.5, 4.5, 0), 0.2, 4.5, 8, wall, 0.02, 0.1)
    box(o, T(8.5, 4.5, 0), 0.2, 4.5, 8, C('#F2D9A6'), 0.02, 0.1)
    box(o, T(0, 3.6, -5.95), 3.8, 1.55, 0.08, C('#7A4E2D'), 0.05, 0.3)
    Bm = T(0, 3.6, -5.85)
    box(o, Bm, 3.6, 1.4, 0.03, C('#2F5D4A'), 0.02, 0.2)
    if board: draw_art(o, Bm @ T(0, 0, 0.03) @ S(1.6, 1.6, 1.0), board, board_k)
    else:
        for i in range(4): box(o, Bm @ T(-2.6 + i * 0.5, 0.9 - (i % 2) * 0.3, 0.04), 0.18, 0.03, 0.005, C('#EEEEEE'), 0.005, 0.1, 0.2, shadow=False)
    for z in (-3, 1.5):
        box(o, T(-8.3, 3.8, z), 0.05, 1.3, 1.1, WHITE, 0.02, 0.2)
        box(o, T(-8.25, 3.8, z), 0.05, 1.15, 0.95, C('#BFE6FF'), 0.02, 0.9, emis=0.8)
    # paper-chain garland on the back wall
    cols = [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#4F8BFF'), C('#B45CFF')]
    for i in range(26):
        x = -9.0 + 0.72 * i; y = 6.4 - 0.5 * math.sin(math.pi * ((x + 9) % 6) / 6)
        tor(o, T(x, y, -5.9) @ RY(1.57 * (i % 2)) @ S(0.22, 0.22, 0.22), cols[i % 5], 0.4)
    # paint shelf on the right wall
    box(o, T(8.1, 2.2, -2.0), 0.35, 0.06, 1.8, WOOD, 0.02, 0.4)
    for i in range(6):
        cyl(o, T(8.0, 2.45, -3.4 + 0.55 * i) @ S(0.17, 0.2, 0.17), cols[i % 5], 0.6)
    # kids' drawings pinned on the left wall
    for i, (y, z) in enumerate(((2.4, -4.6), (2.7, -0.6), (2.3, 3.6))):
        box(o, T(-8.25, y, z), 0.02, 0.45, 0.35, PAPER, 0.01, 0.1)
        sph(o, T(-8.22, y, z) @ S(0.01, 0.2, 0.2), cols[i], 0.2, shadow=False)
    if desk > 0.01:
        M = T(DESK[0], 0, DESK[1]) @ S(desk)
        box(o, M @ T(0, 0.85, 0), 1.3, 0.08, 0.65, C('#8B5A2B'), 0.04, 0.5)
        box(o, M @ T(0, 0.42, 0), 1.2, 0.42, 0.55, C('#7A4E2D'), 0.04, 0.4)
        sph(o, M @ T(0.8, 1.07, 0) @ S(0.15), RED, 0.9)
        for i in range(3): box(o, M @ T(-0.5 + 0.2 * i, 1.0, 0.1), 0.08, 0.06 + 0.02 * i, 0.12, cols[i], 0.02, 0.4)
    if banner:
        for i in range(11):
            box(o, T(-3.0 + 0.6 * i, 5.7 - 0.15 * math.sin(math.pi * i / 10), -5.6) @ RZ(math.pi / 4), 0.22, 0.22, 0.02, cols[i % 5], 0.02, 0.4)

def eraser(o, M, t, face=ANGRY, sc=1.0, wig=0.0, hop=0.0):
    R = M @ T(0, hop, 0) @ S(sc) @ RZ(wig)
    for sx in (-1, 1):
        a = math.sin(t * 12 + sx * 1.5) * 0.4 * (hop > 0.01)
        box(o, R @ T(sx * 0.45, 0.18, 0) @ RX(a) @ T(0, -0.08, 0), 0.08, 0.14, 0.08, EPINK, 0.04, 0.3)
    box(o, R @ T(0, 0.85, 0), 1.0, 0.55, 0.5, EPINK, 0.2, 0.3)
    box(o, R @ T(-0.42, 0.85, 0), 0.62, 0.59, 0.54, EBLUE, 0.05, 0.5)
    box(o, R @ T(-0.42, 0.85, 0.0), 0.63, 0.08, 0.55, WHITE, 0.02, 0.4)
    box(o, R @ T(0.5, 0.88, 0.5), 0.34, 0.32, 0.03, EPINK, 0.05, 0.3, face=face)
    for sx in (-1, 1):   # little arms
        box(o, R @ T(sx * 1.05, 0.8, 0.1) @ RZ(sx * (0.4 + 0.6 * abs(math.sin(t * 8)) * (wig != 0))) @ T(0, -0.2, 0), 0.07, 0.22, 0.07, EPINK, 0.05, 0.3)

def sqnood(o, M, t, face=HAM, walk_=0.0, shiver=0.0, sc=1.0):
    sh = 0.03 * math.sin(t * 40) * shiver
    R = M @ T(sh, 0, 0) @ S(sc)
    for sx in (-1, 1):
        a = math.sin(t * 14 + sx * 1.5) * 0.6 * walk_
        box(o, R @ T(sx * 0.14, 0.16, 0) @ RX(a) @ T(0, -0.07, 0), 0.045, 0.1, 0.045, POT2, 0.03, 0.3)
    B = R @ T(0, 0.6 + 0.04 * abs(math.sin(t * 14)) * walk_, 0)
    box(o, B, 0.42, 0.36, 0.36, POT, 0.05, 0.25, face=face)
    for x, y, z in ((-0.3, 0.2, 0.37), (0.28, -0.2, 0.37), (0.25, 0.25, 0.37)):
        sph(o, B @ T(x, y, z) @ S(0.035, 0.035, 0.01), POT2, 0.2, shadow=False)
    for sx in (-1, 1):
        box(o, B @ T(sx * 0.28, 0.42, 0), 0.08, 0.08, 0.05, POT, 0.02, 0.3)
        box(o, B @ T(sx * 0.45, 0.05, 0), 0.06, 0.13, 0.12, C('#FF4D8D'), 0.05, 0.8)

def bigbunny(o, M, t, face=HAM, ear=1.0, shiver=0.0):
    sh = 0.03 * math.sin(t * 40) * shiver
    R = M @ T(sh, 0, 0)
    sph(o, R @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), WHITE, 0.35)
    box(o, R @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, WHITE, 0.12, 0.35, face=face)
    sph(o, R @ T(0, 0.2, -0.22) @ S(0.09), WHITE, 0.3)
    for sx in (-1, 1):
        sph(o, R @ T(sx * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), WHITE, 0.3)
        sph(o, R @ T(sx * 0.17, 0.33, 0.17) @ S(0.06), WHITE, 0.3)
    E = R @ T(-0.09, 0.84, 0) @ RZ(0.35) @ T(0, 0.15, 0)
    box(o, E, 0.05, 0.15, 0.035, WHITE, 0.04, 0.3)
    L = 0.22 * (1 + 3.0 * ear)
    E = R @ T(0.09, 0.84, 0) @ RZ(-0.08 + 0.12 * math.sin(t * 3)) @ T(0, L, 0)
    box(o, E, 0.07, L, 0.04, WHITE, 0.05, 0.3)
    box(o, E @ T(0, 0, 0.035), 0.04, L * 0.85, 0.01, C('#FF9FB0'), 0.01, 0.3, shadow=False)

def cake(o, M, sc=1.0):
    if sc <= 0.01: return
    M = M @ S(sc)
    cyl(o, M @ T(0, 0.3, 0) @ S(0.6, 0.3, 0.6), CAKE, 0.4)
    tor(o, M @ T(0, 0.6, 0) @ S(0.55, 0.3, 0.55), WHITE, 0.4)
    cyl(o, M @ T(0, 0.8, 0) @ S(0.42, 0.22, 0.42), CAKE, 0.4)
    tor(o, M @ T(0, 1.02, 0) @ S(0.38, 0.3, 0.38), WHITE, 0.4)
    for i in range(3):
        x = -0.2 + 0.2 * i
        cyl(o, M @ T(x, 1.15, 0) @ S(0.03, 0.14, 0.03), YEL, 0.5)
        sph(o, M @ T(x, 1.34, 0) @ S(0.04, 0.06, 0.04), C('#FF9A2C'), 0.3, 1.5, shadow=False)
    sph(o, M @ T(0.0, 1.06, 0.2) @ S(0.08), RED, 0.9)

def slice_plate(o, M):
    cyl(o, M @ S(0.2, 0.015, 0.2), WHITE, 0.6)
    box(o, M @ T(0, 0.08, 0), 0.1, 0.07, 0.07, CAKE, 0.02, 0.4)
    box(o, M @ T(0, 0.16, 0), 0.1, 0.015, 0.07, WHITE, 0.01, 0.4)

def stool(o, x, z, h=0.9):
    cyl(o, T(x, h, z) @ S(0.35, 0.05, 0.35), C('#E23B3B'), 0.5)
    for i in range(3):
        a = i * 2.094
        box(o, T(x + 0.22 * math.cos(a), h / 2, z + 0.22 * math.sin(a)), 0.03, h / 2, 0.03, C('#5A5A66'), 0.02, 0.5)

def golden(o, M, t, s=2.5):
    crayon(o, M, GOLD, s, 0.35)

# ------------------------------------------------------------------ characters
def kid(o, name, t, drawing=0.0, face=None, pose=None, crayon_col=None, art_k=None, art=None, x=None, z=None, yaw=None, hat=None):
    """a kid standing at its easel; drawing>0 = arm scribbling on the canvas"""
    ex, ez = EZ[name]; s = SIDE[name]
    if x is None: x = ex + s * 0.95
    if z is None: z = ez + 0.4
    if yaw is None: yaw = -s * 0.55
    sd = -s
    ka, ks = ('aL', 'sL') if sd < 0 else ('aR', 'sR')
    p = {'face': face or CHARS[name]['face'], **idle(t, hash(name) % 7)}
    if drawing > 0:
        p[ka] = -1.45 + 0.22 * math.sin(t * 16 * drawing); p[ks] = 0.35 + 0.12 * math.cos(t * 13 * drawing)
        p['yaw'] = sd * 0.25
    p.update(pose or {})
    root = T(x, 0, z) @ RY(yaw)
    if name == 'milo':
        Hd = person(o, 'milo', 'milo', root, p, t)
    else:
        Hd = person(o, name, name, root, p, t)
        if name == 'dan': headband(o, Hd)
    if crayon_col is not None:
        crayon(o, hand_mat(root, name, p, sd) @ T(0, -0.08, 0.06) @ RX(-0.3), crayon_col)
    return Hd, root, p

def headband(o, Hd):
    box(o, Hd @ T(0, 0.2, 0), 0.39, 0.05, 0.36, WHITE, 0.03, 0.3)

def all_easels(o, t, ks=None, skip=(), arts=None):
    for nm, (x, z) in EZ.items():
        a = (arts or {}).get(nm, ART.get(nm))
        easel(o, x, z, a, (ks or {}).get(nm, 1.0 if a else 0.0))

def class_kids(o, t, faces=None, skip=('milo',), poses=None, drawing=0.0):
    for nm in EZ:
        if nm in skip: continue
        f = (faces or {}).get(nm)
        kid(o, nm, t, drawing, f, (poses or {}).get(nm))

def milo_at(o, t, face=HAPPY, drawing=0.0, nood=None, pose=None, crayon_col=C('#4F8BFF')):
    Hd, root, p = kid(o, 'milo', t, drawing, face, pose, crayon_col)
    if nood is not None:
        noodle(o, Hd @ T(0, 0.5 + nood.get('hop', 0.0), 0) @ S(0.55), nood, t=t)
    return Hd

MX, MZ = 0.95, 2.0   # Milo's spot
def mcam(t, a, d, dist=7.2, y=2.0, dx=0.4, push=0.6, fov=42):
    k = ease((t - a) / d)
    return cam((MX + dx, y + 0.35, MZ + dist), (MX - 0.1, y, MZ), (MX + dx, y + 0.3, MZ + dist - push), (MX - 0.1, y, MZ), k, fov=fov, t=t)

def zzz(o, p, t):
    for i in range(3):
        u = (t * 0.5 + i / 3) % 1
        s = 0.06 + 0.08 * u
        box(o, T(p[0] + 0.3 * u + 0.1 * math.sin(t * 2 + i), p[1] + 1.0 * u, p[2]), s, s * 0.25, 0.01, WHITE, 0.01, 0.3, 0.6, shadow=False)

# ---------------------------------------------------------------- scenes
def s01(t):  # In this town, whatever you draw comes to life. 0-2.6
    o = []; artroom(o, t); all_easels(o, t, arts={'friend': 'rocket' if t < 0.35 else None, 'lil': 'flower' if t < 1.45 else None})
    class_kids(o, t, faces={'friend': GRIN, 'lil': GIRLLAUGH if t > 1.6 else GIRL, 'kid1': SHOCK})
    milo_at(o, t, HAPPY, 0.0, {'face': HAM})
    # rocket zooms off the friend's canvas and loops around the room
    k = cl((t - 0.35) / 2.2)
    if t > 0.35:
        fx, fz = EZ['friend']
        a = k * 5.0
        p = (fx - 0.2 - 2.5 * math.sin(a) * k, 2.0 + 2.2 * k + 0.4 * math.sin(a * 2), fz + 0.3 + 2.0 * (1 - math.cos(a)) * 0.6)
        Rk = T(*p) @ RZ(-0.6 + 0.5 * math.sin(a)) @ S(0.6 * pop_k(t, 0.35))
        cyl(o, Rk @ S(0.18, 0.5, 0.18), C('#D8DCE8'), 0.8); cone(o, Rk @ T(0, 0.5, 0) @ S(0.18, 0.35, 0.18), RED, 0.6)
        for sx in (-1, 1): box(o, Rk @ T(sx * 0.2, -0.4, 0) @ RZ(-sx * 0.4), 0.06, 0.15, 0.1, RED, 0.03, 0.5)
        sph(o, Rk @ T(0, -0.65, 0) @ S(0.14, 0.25, 0.14), C('#FFB23F'), 0.2, 2.0, shadow=False)
        puff(o, canvas_pt(fx, fz), t, 0.35, 10, 0.7, 0.6)
    if t > 1.45:   # flower grows out of Lil's canvas
        lx, lz = EZ['lil']; g = pop_k(t, 1.45, 0.45)
        Fm = T(lx, 1.6, lz + 0.45) @ S(g)
        box(o, Fm @ T(0, 0.5, 0), 0.04, 0.5, 0.04, C('#35B862'), 0.03, 0.3)
        for i in range(6):
            sph(o, Fm @ T(0.28 * math.cos(i * 1.047), 1.15 + 0.28 * math.sin(i * 1.047), 0.05) @ S(0.2, 0.2, 0.08), C('#FF6FA8'), 0.4)
        sph(o, Fm @ T(0, 1.15, 0.1) @ S(0.16, 0.16, 0.08), YEL, 0.5)
    c = cam((0.0, 4.2, 12.5), (0.0, 2.6, -1.0), (0.0, 3.6, 10.8), (0.0, 2.6, -1.0), ease(t / 2.6), fov=48, t=t)
    return o, c, ENV_ART, {}

HB = (2.69, 3.59, 4.49)
def hop_on(t, beats, h=1.2, d=0.6):
    y = 0.0
    for a in beats: y = max(y, h * math.sin(math.pi * cl((t - a + 0.1) / d)))
    return y

def s02(t):  # {huss} 2.6-5.6  the class jumps on every huss, the rocket circles above
    o = []; artroom(o, t); all_easels(o, t, arts={'friend': None, 'lil': None})
    y = hop_on(t, HB, 1.3, 0.75)
    for i, nm in enumerate(['zoe', 'kid1', 'lil', 'friend', 'kid3']):
        a = math.pi * (0.2 + 0.6 * i / 4)
        x = math.cos(a) * 3.8; z = -math.sin(a) * 2.2 + 0.6
        hh = hop_on(t, HB, 0.5, 0.55)
        person(o, nm, nm, T(x, hh, z) @ RY(faceto(x, z, 0, 1.2)), {'face': GRIN if nm not in ('zoe', 'lil') else GIRLLAUGH, 'aL': -2.9, 'aR': -2.9, 'sL': 0.3, 'sR': 0.3}, t)
    air = y > 0.05
    Hd = person(o, 'dan', 'dan', T(0, y, 2.5), {'face': GRIN, 'aL': -3.0 if air else -0.3, 'aR': -3.0 if air else 0.2, 'lL': -0.3 * air, 'lR': -0.5 * air, 'sL': 0.15, 'sR': 0.15}, t)
    headband(o, Hd)
    ball(o, (0.0, y + 3.05, 2.55) if air else (0.75, dribble(t, 2.6, 0.42, 1.1), 2.8), spin=t * 8)
    if t < 3.5:
        c = cam((0.6, 0.6, 7.7), (0.0, 2.4, 2.5), (0.7, 0.55, 7.3), (0.0, 2.6, 2.5), ease((t - 2.6) / 0.9), fov=56, t=t, roll=0.05)
    elif t < 4.4:
        c = cam((5.0, 2.4, 8.9), (0.0, 2.2, 2.1), (4.6, 2.4, 8.3), (0.0, 2.4, 2.1), ease((t - 3.5) / 0.9), fov=48, t=t)
    else:
        c = cam((-0.8, 0.5, 8.1), (0.0, 3.4, 2.5), (-0.9, 0.5, 7.5), (0.0, 3.6, 2.5), ease((t - 4.4) / 1.2), fov=58, t=t, roll=-0.06)
    return o, c, ENV_ART, {'flash': sum(flashk(t, a, 0.2) for a in HB) * 0.25}

CAKE_T = 6.33
def s03(t):  # Zoe draws a cake. The whole class gets a slice. 5.6-8.4
    o = []; artroom(o, t)
    zx, zz = EZ['zoe']
    if t < 6.75:
        easel(o, zx, zz, 'cake' if t < CAKE_T else None, ramp(t, 5.65, 6.25))
        kid(o, 'zoe', t, 1.0 if t < CAKE_T else 0.0, GIRL if t < CAKE_T else GIRLLAUGH, crayon_col=C('#FF6FA8'))
        if t > CAKE_T:
            g = pop_k(t, CAKE_T, 0.4)
            cake(o, T(CAKE_P[0], 1.4 * (1 - cl((t - CAKE_T) / 0.35)), CAKE_P[2]), g)
            puff(o, canvas_pt(zx, zz), t, CAKE_T, 12, 0.8, 0.6)
        c = cam((zx + 0.2, 2.4, zz + 6.6), (zx - 0.4, 1.9, zz + 0.4), (zx + 0.2, 2.3, zz + 6.0), (zx - 0.4, 1.8, zz + 0.4), ease((t - 5.6) / 1.1), fov=44, t=t)
        return o, c, ENV_ART, {'flash': flashk(t, CAKE_T) * 0.3}
    easel(o, zx, zz, None)
    cake(o, T(*CAKE_P), 1.0)
    for i, (nm, x, z) in enumerate((('zoe', -4.0, 1.9), ('kid1', -2.0, 2.4), ('lil', -3.3, 2.9))):
        root = T(x, 0, z) @ RY(faceto(x, z, CAKE_P[0], CAKE_P[2]) * 0.4)
        p = {'face': GIRLLAUGH if nm != 'kid1' else GRIN, 'aR': -1.4, 'sR': 0.1, **laugh(t, i, 0.5)}
        person(o, nm, nm, root, p, t)
        slice_plate(o, hand_mat(root, nm, p, 1) @ RX(1.4) @ T(0, 0.0, 0.0))
    Hd = person(o, 'milo', 'milo', T(-1.0, 0, 3.4) @ RY(-0.5), {'face': GRIN, 'aR': -1.4}, t)
    noodle(o, Hd @ T(0, 0.5, 0) @ S(0.55), {'face': HAMSHOUT, 'arms': 0.7, 'squash': 1 + 0.05 * math.sin(t * 20)}, t=t)
    box(o, Hd @ T(0.0, 0.62, 0.22), 0.06, 0.05, 0.05, CAKE, 0.02, 0.4)
    c = cam((-2.0, 3.0, 10.8), (-2.6, 1.6, 2.0), (-2.2, 2.8, 10.0), (-2.6, 1.6, 2.0), ease((t - 6.75) / 1.7), fov=44, t=t)
    return o, c, ENV_ART, {}

BALL_T = 9.93
def ball_path(t):
    """drawn ball bounces off Dan's page across the room"""
    dx, dz = EZ['dan']
    d = t - BALL_T
    x = dx + 0.0 - 1.3 * d; z = dz + 0.5 + 0.9 * d
    hb = 2.2 * math.exp(-d * 0.35)
    u = (d * 1.6) % 1
    y = 0.3 + hb * 4 * u * (1 - u) if d > 0.32 else 1.95 - 1.6 * (d / 0.32) ** 2 + 0.3 * (d / 0.32)
    return (x, max(0.3, y), z)

def s04(t):  # Dan draws a basketball. It bounces right off the page. 8.4-11.65
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    dx, dz = EZ['dan']
    easel(o, dx, dz, 'ball' if t < BALL_T else None, ramp(t, 8.6, 9.6))
    kid(o, 'dan', t, 1.0 if t < BALL_T else 0.0, GRIN if t < BALL_T else SHOCK, crayon_col=BALL)
    if t > BALL_T:
        ball(o, ball_path(t), 0.3 * pop_k(t, BALL_T, 0.25), t * 6)
        puff(o, canvas_pt(dx, dz), t, BALL_T, 10, 0.7, 0.6)
    if t < 10.25:
        c = cam((dx - 0.6, 2.5, dz + 6.4), (dx + 0.3, 1.9, dz + 0.4), (dx - 0.6, 2.4, dz + 5.8), (dx + 0.3, 1.9, dz + 0.4), ease((t - 8.4) / 1.8), fov=44, t=t)
    else:
        bp_ = ball_path(t)
        all_easels(o, t, arts={'dan': None, 'zoe': None})
        class_kids(o, t, skip=('milo', 'dan'), faces={k: (SHOCK if k not in ('zoe', 'lil') else GIRLLAUGH) for k in EZ})
        milo_at(o, t, SHOCK, 0.0, {'face': HAMSHOUT})
        c = cam((bp_[0] + 1.5, 2.2, bp_[2] + 7.0), (bp_[0], 1.3, bp_[2]), (bp_[0] + 1.5, 2.2, bp_[2] + 6.8), (bp_[0], 1.3, bp_[2]), 0.0, fov=46, t=t)
    return o, c, ENV_ART, {'flash': flashk(t, BALL_T) * 0.25}

def bouncing_ball(o, t):
    k = (t * 0.9) % 1
    x = 3.6 - 1.2 * math.sin(t * 1.3); z = 2.0 + 0.6 * math.cos(t * 1.1)
    ball(o, (x, 0.3 + 1.3 * 4 * k * (1 - k), z), 0.3, t * 5)

def pedestal(o, t, glow=0.0):
    P = T(0, 0, -4.4)
    cyl(o, P @ T(0, 0.6, 0) @ S(0.45, 0.6, 0.45), C('#F2F2F2'), 0.5)
    box(o, P @ T(0, 1.28, 0), 0.5, 0.08, 0.5, C('#B3202A'), 0.1, 0.3)
    golden(o, T(0, 1.75 + 0.06 * math.sin(t * 3), -4.4) @ RZ(0.3) @ RY(t * 1.2), t, 2.2)
    sparkle(o, (0, 1.8, -4.4), t, 7, 0.7, C('#FFF2B0'), 0.06 + 0.04 * glow)

def s05(t):  # Today was the art contest. The prize? A golden crayon. 11.65-15.12
    o = []; artroom(o, t, desk=1.0); cake(o, T(*CAKE_P), 1.0); bouncing_ball(o, t)
    pedestal(o, t, pulse(t, 14.1, 0.6))
    if t < 13.4:
        all_easels(o, t, ks={k: 0.0 for k in EZ}, arts={})
        class_kids(o, t, faces={k: DETER for k in EZ}, skip=())
        c = cam((0.0, 3.6, 11.5), (0.0, 2.2, -1.0), (0.0, 3.3, 10.2), (0.0, 2.2, -1.0), ease((t - 11.65) / 1.8), fov=50, t=t)
        return o, c, ENV_ART, {}
    c = cam((0.4, 2.3, 1.6), (0.0, 1.6, -4.4), (0.3, 2.2, 0.6), (0.0, 1.55, -4.4), ease((t - 13.4) / 1.7), fov=40, t=t)
    return o, c, ENV_WIN, {'flash': flashk(t, 14.08) * 0.35}

def s06(t):  # Everybody drew something perfect... except me. 15.12-18.22  quick cuts
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0); bouncing_ball(o, t)
    shots = [(15.12, 'kid1'), (15.82, 'friend'), (16.5, 'kid3'), (17.15, 'milo')]
    nm = [s for a, s in shots if t >= a][-1]; a0 = [a for a, s in shots if s == nm][0]
    if nm != 'milo':
        ex, ez = EZ[nm]
        easel(o, ex, ez, ART[nm], ramp(t, a0, a0 + 0.55))
        kid(o, nm, t, 1.0, GRIN, crayon_col=[RED, C('#4F8BFF'), YEL][shots.index((a0, nm)) % 3])
        c = cam((ex + 0.3, 2.3, ez + 5.4), (ex, 1.95, ez + 0.2), (ex + 0.3, 2.25, ez + 4.9), (ex, 1.95, ez + 0.2), ease((t - a0) / 0.7), fov=42, t=t)
        return o, c, ENV_ART, {}
    easel(o, 0, EZ['milo'][1], None)
    milo_at(o, t, NEUTRAL if t < 17.3 else SAD, 0.0, {'face': HAM}, {'sL': 0.15 + 0.4 * pulse(t, 17.7, 0.5), 'sR': 0.15 + 0.4 * pulse(t, 17.7, 0.5)})
    c = cam((0.3, 2.6, MZ + 7.6), (0.5, 2.0, MZ - 0.1), (0.3, 2.5, MZ + 6.8), (0.5, 2.0, MZ - 0.1), ease((t - 17.15) / 1.0), fov=42, t=t)
    return o, c, ENV_ART, {}

def pose_nood(o, t, face=HAM, arms=0.6, x=None, z=None):
    sx, sz = STOOL
    stool(o, sx, sz)
    noodle(o, T(sx if x is None else x, 0.95, sz if z is None else z) @ RY(0.5) @ S(0.75), {'face': face, 'arms': arms}, t=t)

NOOD_T = 20.5
def s07(t):  # I tried to draw my hamster, Noodle. 18.22-20.2
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    easel(o, 0, EZ['milo'][1], 'nood', ramp(t, 18.4, 20.0))
    milo_at(o, t, DETER, 1.0)
    pose_nood(o, t, GRIN, 0.9 + 0.1 * math.sin(t * 3))
    sparkle(o, (STOOL[0], 1.5, STOOL[1]), t, 5, 0.5, C('#FFF2B0'), 0.05)
    if t < 19.35:
        c = cam((-0.2, 2.6, 9.4), (-0.3, 1.8, 1.9), (-0.2, 2.5, 8.6), (-0.3, 1.8, 1.9), ease((t - 18.22) / 1.1), fov=44, t=t)
    else:
        c = cam((0.3, 2.1, 5.2), (0.0, 1.95, 1.8), (0.3, 2.05, 4.8), (0.0, 1.95, 1.8), ease((t - 19.35) / 0.9), fov=42, t=t)
    return o, c, ENV_ART, {}

def nood_walk_pos(t):
    k = cl((t - NOOD_T) / 0.45)
    if t < NOOD_T + 0.45:
        return (0.0 - 0.6 * k, 1.4 * (1 - k) + 0.8 * math.sin(math.pi * k), EZ['milo'][1] + 0.4 + 1.1 * k)
    return (NOOD_P[0] - 0.15 * math.sin((t - NOOD_T) * 2.0), 0.0, NOOD_P[2])

def s08(t):  # Out jumped a square potato with tiny legs. 20.2-22.72
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    easel(o, 0, EZ['milo'][1], 'nood' if t < NOOD_T else None, 1.0)
    milo_at(o, t, SHOCK if t > NOOD_T else DETER, 0.0)
    pose_nood(o, t, HAMSHOUT if t > 21.0 else HAM, 0.2)
    if t > NOOD_T:
        p = nood_walk_pos(t)
        sqnood(o, T(*p) @ RY(0.3 * math.sin(t * 3)), t, HAM, 1.0 if t > NOOD_T + 0.45 else 0.0, sc=pop_k(t, NOOD_T, 0.35))
        puff(o, canvas_pt(0, EZ['milo'][1]), t, NOOD_T, 12, 0.8, 0.6)
    if t < 21.0:
        c = cam((0.0, 2.4, 9.0), (-0.3, 1.6, 2.0), (0.0, 2.3, 8.4), (-0.3, 1.5, 2.2), ease((t - 20.2) / 0.8), fov=46, t=t)
    elif t < 21.9:
        c = cam((NOOD_P[0] + 0.3, 1.0, NOOD_P[2] + 3.6), (NOOD_P[0], 0.7, NOOD_P[2]), (NOOD_P[0] + 0.3, 0.95, NOOD_P[2] + 3.2), (NOOD_P[0], 0.7, NOOD_P[2]), ease((t - 21.0) / 0.9), fov=42, t=t)
    else:
        c = cam((NOOD_P[0] - 0.3, 0.35, NOOD_P[2] + 2.6), (NOOD_P[0], 0.4, NOOD_P[2]), (NOOD_P[0] - 0.3, 0.35, NOOD_P[2] + 2.3), (NOOD_P[0], 0.45, NOOD_P[2]), ease((t - 21.9) / 0.8), fov=44, t=t)
    return o, c, ENV_ART, {'flash': flashk(t, NOOD_T) * 0.3}

def s09(t):  # Noodle stared at it. "That's not me!" 22.72-25.0
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    shout = 23.9 < t < 24.9
    sx, sz = STOOL
    stool(o, sx, sz)
    noodle(o, T(sx, 0.95, sz) @ RY(0.9) @ S(0.75), {'face': HAMSHOUT if shout else ANGRY, 'arms': 1.0 if shout else 0.0, 'bounce': 0.06 * shout * abs(math.sin(t * 20))}, t=t)
    sqnood(o, T(NOOD_P[0] + 0.2, 0, NOOD_P[2] - 0.3) @ RY(-0.9), t, HAM if not shout else BLUSH, 0.0)
    easel(o, 0, EZ['milo'][1], None)
    mid = ((sx + NOOD_P[0]) / 2, 0.9, (sz + NOOD_P[2]) / 2)
    if t < 23.85:
        c = cam((mid[0] + 0.2, 1.3, mid[2] + 4.8), (mid[0], 0.75, mid[2]), (mid[0] + 0.2, 1.25, mid[2] + 4.4), (mid[0], 0.75, mid[2]), ease((t - 22.72) / 1.1), fov=42, t=t)
    else:
        c = cam((sx + 0.9, 1.2, sz + 3.0), (sx, 0.85, sz), (sx + 0.8, 1.2, sz + 2.7), (sx, 0.85, sz), ease((t - 23.85) / 1.1), fov=42, t=t, shake=0.03 * shout)
    return o, c, ENV_ART, {}

BUN_T = 25.94; BUN_P = (1.9, 0.0, 3.2)
def bun_pos(t):
    k = cl((t - BUN_T) / 0.45)
    if t < BUN_T + 0.45:
        return (0.0 + 1.9 * k, 1.4 * (1 - k) + 0.7 * math.sin(math.pi * k), EZ['milo'][1] + 0.4 + 1.2 * k)
    return BUN_P

def s10(t):  # I tried a bunny. It came out with one giant ear. 25.0-27.73
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    easel(o, 0, EZ['milo'][1], 'bunny' if t < BUN_T else None, ramp(t, 25.05, 25.8))
    milo_at(o, t, DETER if t < BUN_T else SHOCK, 1.0 if t < BUN_T else 0.0, crayon_col=C('#FF6FA8'))
    sqnood(o, T(*NOOD_P) @ RY(0.4), t, HAM, 0.0)
    if t > BUN_T:
        g = pop_k(t, BUN_T, 0.35)
        bigbunny(o, T(*bun_pos(t)) @ RY(-0.3) @ S(g), t, HAM if t < 26.8 else GRIN, ear=ramp(t, 26.75, 27.2))
        puff(o, canvas_pt(0, EZ['milo'][1]), t, BUN_T, 12, 0.8, 0.6)
    if t < 26.6:
        c = cam((0.6, 2.4, 8.6), (0.6, 1.8, 2.2), (0.6, 2.3, 8.0), (0.6, 1.7, 2.4), ease((t - 25.0) / 1.6), fov=44, t=t)
    else:
        k = ease((t - 26.6) / 1.0)
        c = cam((BUN_P[0] + 0.2, 0.9, BUN_P[2] + 4.4), (BUN_P[0], 0.5, BUN_P[2]), (BUN_P[0] + 0.2, 1.4, BUN_P[2] + 5.6), (BUN_P[0], 1.2, BUN_P[2]), k, fov=44, t=t)
    return o, c, ENV_ART, {}

def s11(t):  # The class laughed so hard, somebody yelled his new name. 27.73-30.78
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    all_easels(o, t, arts={'zoe': None, 'dan': None, 'friend': None, 'lil': None})
    if t < 29.45:
        for i, nm in enumerate(['zoe', 'dan', 'kid1', 'friend', 'kid3', 'lil']):
            x = -3.6 + 1.45 * i; z = -0.6 - 0.6 * (i % 2)
            p = {**laugh(t, i, 1.0), 'face': GIRLLAUGH if nm in ('zoe', 'lil') else GRIN, 'aR': -1.6 if i % 2 else -0.2, 'sR': 0.2, 'yaw': 0.0}
            Hd = person(o, nm, nm, T(x, 0, z) @ RY(faceto(x, z, BUN_P[0], BUN_P[2]) * 0.5), p, t)
            if nm == 'dan': headband(o, Hd)
        bigbunny(o, T(*BUN_P) @ RY(-0.6), t, BLUSH, 1.0)
        sqnood(o, T(*NOOD_P) @ RY(0.4), t, BLUSH, 0.0)
        c = cam((3.4, 3.2, 9.8), (0.2, 1.6, 0.6), (3.0, 3.0, 9.0), (0.2, 1.6, 0.6), ease((t - 27.73) / 1.7), fov=48, t=t)
        return o, c, ENV_ART, {}
    yell = t > 29.5
    person(o, 'lil', 'lil', T(-1.0, 0, 0.2), {'face': SHOCK if yell else GIRLLAUGH, 'aL': -2.0 if yell else -0.3, 'aR': -2.0 if yell else -0.3, 'sL': -0.35, 'sR': -0.35, 'nod': -0.3, 'lean': -0.12}, t)
    c = cam((-0.8, 2.0, 5.4), (-1.0, 2.05, 0.2), (-0.8, 2.0, 4.9), (-1.0, 2.1, 0.2), ease((t - 29.45) / 1.3), fov=42, t=t)
    return o, c, ENV_ART, {}

def s12(t):  # {patryk} 30.78-32.42
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0)
    if t < 31.6:
        bigbunny(o, T(*BUN_P) @ RY(-0.2) @ T(0, 0.25 * abs(math.sin((t - 30.8) * 6)), 0), t, GRIN, 1.0)
        sparkle(o, (BUN_P[0], 1.2, BUN_P[2]), t, 6, 0.8, C('#FF9FB0'), 0.06)
        c = cam((BUN_P[0] + 0.1, 1.1, BUN_P[2] + 3.6), (BUN_P[0], 1.25, BUN_P[2]), (BUN_P[0] + 0.1, 1.1, BUN_P[2] + 3.2), (BUN_P[0], 1.3, BUN_P[2]), ease((t - 30.78) / 0.8), fov=46, t=t)
        return o, c, ENV_ART, {'flash': flashk(t, 30.87) * 0.3}
    all_easels(o, t, arts={'zoe': None, 'dan': None, 'friend': None, 'lil': None})
    for i, nm in enumerate(['zoe', 'dan', 'kid1', 'friend', 'kid3', 'lil']):
        x = -3.6 + 1.45 * i; z = -0.6 - 0.6 * (i % 2)
        Hd = person(o, nm, nm, T(x, 0.3 * abs(math.sin(t * 7 + i)), z), {'face': GIRLLAUGH if nm in ('zoe', 'lil') else GRIN, 'aL': -2.8, 'aR': -2.8, 'sL': 0.3, 'sR': 0.3}, t)
        if nm == 'dan': headband(o, Hd)
    bigbunny(o, T(*BUN_P) @ RY(-0.6), t, GRIN, 1.0)
    c = cam((0.4, 2.8, 9.0), (0.0, 2.0, 0.0), (0.4, 2.7, 8.4), (0.0, 2.0, 0.0), ease((t - 31.6) / 0.8), fov=48, t=t)
    return o, c, ENV_ART, {}

def smudge(o, x, z, t, face=TEACHER, pose=None, yaw=0.0, glasses=True):
    root = T(x, 0, z) @ RY(yaw)
    p = {'face': face, **(pose or {})}
    Hd = person(o, 'smudge', 'smudge', root, p, t)
    if glasses:
        for sx in (-1, 1):
            box(o, Hd @ T(sx * 0.14, 0.04, 0.35), 0.1, 0.075, 0.01, C('#B3202A'), 0.02, 0.6, shadow=False)
        box(o, Hd @ T(0, 0.06, 0.35), 0.06, 0.015, 0.01, C('#B3202A'), 0.01, 0.6, shadow=False)
    return Hd, root, p

def s13(t):  # Then the judge walked in. Miss Smudge. She hates mess. 32.42-35.38  (LOW ANGLE)
    o = []; artroom(o, t); cake(o, T(*CAKE_P), 1.0); bouncing_ball(o, t)
    all_easels(o, t, arts={'zoe': None, 'dan': None, 'friend': None, 'lil': None, 'milo': None})
    if t < 34.5:
        x = 6.0 - 3.6 * ease((t - 32.42) / 1.9)
        smudge(o, x, 0.9, t, TEACHER, {**walk(t, 5.0, 0.35)} if t < 34.2 else {}, yaw=-1.57 if t < 34.2 else -0.3)
        c = cam((x - 1.0, 0.5, 7.6), (x, 2.6, 0.9), (x - 1.2, 0.5, 7.0), (x, 2.7, 0.9), ease((t - 32.42) / 2.0), fov=56, t=t, roll=0.04)
        return o, c, ENV_TENSE, {}
    class_kids(o, t, faces={k: SCARED for k in EZ}, skip=())
    smudge(o, 2.4, 0.9, t, ANGRY, {'aL': -0.5, 'aR': -0.5, 'sL': -0.3, 'sR': -0.3}, yaw=-0.5)
    c = cam((1.8, 0.5, 5.4), (2.4, 2.9, 0.9), (1.8, 0.5, 5.0), (2.4, 3.0, 0.9), ease((t - 34.5) / 0.9), fov=56, t=t, roll=-0.04)
    return o, c, ENV_TENSE, {}

ER_T = 37.18; ER_LAND = 37.65; ER_P = (0.0, 0.0, -1.2)
def er_pos(t):
    if t < ER_T: return (0, 2.2, -5.6), 0.0
    k = cl((t - ER_T) / (ER_LAND - ER_T))
    return (0.0, 2.2 * (1 - k) + 1.6 * math.sin(math.pi * k), -5.6 + (ER_P[2] + 5.6) * k), back(cl((t - ER_T) / 0.4))

def s14(t):  # She drew just one thing... a giant eraser. 35.38-38.27
    o = []
    bk = ramp(t, 35.5, 36.8)
    artroom(o, t, board='eraser' if t < ER_T else None, board_k=bk); cake(o, T(*CAKE_P), 1.0); bouncing_ball(o, t)
    if t > 36.95:
        for nm in ('kid1', 'kid3'): easel(o, *EZ[nm], None)
    if t < 36.95:
        root = T(1.6, 0, -5.1) @ RY(math.pi * 0.85)
        p = {'face': ANGRY, 'aR': -2.3 + 0.25 * math.sin(t * 15), 'sR': 0.4 + 0.25 * math.cos(t * 11), 'yaw': 0.4}
        person(o, 'smudge', 'smudge', root, p, t)
        crayon(o, hand_mat(root, 'smudge', p, 1) @ T(0, -0.08, 0.06), WHITE)
        c = cam((2.6, 2.8, 2.6), (0.6, 3.2, -5.6), (2.4, 2.9, 1.9), (0.4, 3.3, -5.6), ease((t - 35.38) / 1.6), fov=48, t=t)
        return o, c, ENV_TENSE, {}
    smudge(o, 2.6, -4.2, t, TEACHER, {'aR': -0.4}, yaw=-0.6)
    p, g = er_pos(t)
    eraser(o, T(*p), t, ANGRY, 1.3 * g)
    puff(o, (0, 3.0, -5.4), t, ER_T, 14, 1.2, 0.7)
    if t > ER_LAND: crumbs(o, (0, 0.1, ER_P[2]), t, ER_LAND, 10, 0.6, C('#C9B08A'))
    if t < 37.7:
        c = cam((0.0, 2.4, 6.0), (0.0, 2.4, -3.0), (0.0, 2.2, 5.2), (0.0, 2.0, -2.0), ease((t - 36.95) / 0.75), fov=50, t=t)
    else:
        c = cam((0.7, 0.5, ER_P[2] + 4.6), (0.0, 1.6, ER_P[2]), (0.8, 0.45, ER_P[2] + 4.2), (0.0, 1.7, ER_P[2]), ease((t - 37.7) / 0.6), fov=58, t=t, shake=0.12 * pulse(t, ER_LAND, 0.35), roll=0.05)
    return o, c, ENV_TENSE, {'flash': flashk(t, ER_T) * 0.35}

def s15(t):  # It rubbed out the cake. The ball. Even the teacher's desk. 38.27-41.29
    o = []
    desk = 1 - ramp(t, DESK_GONE - 0.3, DESK_GONE)
    artroom(o, t, desk=desk)
    rub = 0.35 * math.sin(t * 22)
    if t < 39.5:
        cs = 1 - ramp(t, CAKE_GONE - 0.35, CAKE_GONE)
        cake(o, T(*CAKE_P), cs)
        ex = CAKE_P[0] + 2.2 - 0.4 * ramp(t, 38.3, 38.8) + 0.15 * math.sin(t * 22)
        eraser(o, T(ex, 0.0, CAKE_P[2] + 0.1) @ RY(-0.2), t, ANGRY, 1.3, rub * 0.3, 0.1 * abs(math.sin(t * 22)))
        crumbs(o, (CAKE_P[0], 0.8, CAKE_P[2]), t, CAKE_GONE - 0.3, 18, 1.0)
        person(o, 'zoe', 'zoe', T(-4.4, 0, 2.6) @ RY(0.6), {'face': SHOCK, 'aL': -1.5, 'aR': -1.5}, t)
        c = cam((CAKE_P[0] + 1.0, 2.2, CAKE_P[2] + 7.0), (CAKE_P[0] + 0.9, 1.2, CAKE_P[2]), (CAKE_P[0] + 1.0, 2.1, CAKE_P[2] + 6.4), (CAKE_P[0] + 0.9, 1.2, CAKE_P[2]), ease((t - 38.27) / 1.2), fov=44, t=t)
        return o, c, ENV_TENSE, {}
    if t < 39.98:
        bx, bz = 2.4, 2.0
        bs = 1 - ramp(t, BALL_GONE - 0.15, BALL_GONE)
        if bs > 0.01: ball(o, (bx, 0.3 + 0.6 * abs(math.sin(t * 9)), bz), 0.3 * bs, t * 6)
        eraser(o, T(bx - 1.4 + 0.15 * math.sin(t * 22), 0, bz) @ RY(0.3), t, ANGRY, 1.3, rub * 0.3)
        crumbs(o, (bx, 0.6, bz), t, BALL_GONE - 0.1, 14, 0.8)
        person(o, 'dan', 'dan', T(3.6, 0, 0.6) @ RY(-0.5), {'face': VSHOCK, 'aL': -1.8, 'aR': -1.8}, t)
        c = cam((bx - 0.3, 1.8, bz + 5.6), (bx - 0.5, 1.2, bz), (bx - 0.3, 1.7, bz + 5.2), (bx - 0.5, 1.2, bz), ease((t - 39.5) / 0.5), fov=46, t=t)
        return o, c, ENV_TENSE, {}
    dx, dz = DESK
    eraser(o, T(dx + 2.2 + 0.15 * math.sin(t * 22), 0, dz + 0.6) @ RY(-0.3), t, ANGRY, 1.3, rub * 0.3)
    crumbs(o, (dx, 0.9, dz), t, DESK_GONE - 0.3, 22, 1.2)
    smudge(o, dx + 3.6, dz + 1.6, t, TEACHER, {'aL': -0.6, 'aR': -0.6, 'sL': -0.2, 'sR': -0.2}, yaw=-0.4)
    c = cam((dx + 2.6, 2.8, dz + 8.0), (dx + 0.8, 1.2, dz), (dx + 2.4, 2.6, dz + 7.4), (dx + 0.8, 1.2, dz), ease((t - 39.98) / 1.3), fov=46, t=t)
    return o, c, ENV_TENSE, {}

def s16(t):  # Then it came for my potato Noodle. Noodle shrugged. "That's not me!" 41.29-45.12
    o = []; artroom(o, t, desk=0.0)
    all_easels(o, t, arts={'zoe': None, 'dan': None, 'friend': None, 'lil': None, 'milo': None})
    if t < 43.2:
        k = ease((t - 41.29) / 1.9)
        ex = NOOD_P[0] - 4.0 + 2.2 * k
        eraser(o, T(ex, 0, NOOD_P[2]) @ RY(1.2), t, ANGRY, 1.3, 0.0, 0.25 * abs(math.sin(t * 9)))
        sqnood(o, T(*NOOD_P) @ RY(-0.6), t, SCARED, 0.0, 1.0)
        c = cam((NOOD_P[0] + 1.6, 0.4, NOOD_P[2] + 3.0), (NOOD_P[0] - 0.8, 1.0, NOOD_P[2]), (NOOD_P[0] + 1.5, 0.4, NOOD_P[2] + 2.6), (NOOD_P[0] - 0.8, 1.1, NOOD_P[2]), k, fov=54, t=t)
        return o, c, ENV_TENSE, {}
    shrug = pulse(t, 43.55, 0.6)
    say = 44.0 < t < 44.95
    Hd = milo_at(o, t, SHOCK, 0.0, None, {'yaw': 0.2})
    noodle(o, Hd @ T(0, 0.5 + 0.12 * shrug, 0) @ S(0.55), {'face': GRIN if not say else HAMSHOUT, 'arms': 1.2 * shrug + 0.6 * say, 'squash': 1 - 0.1 * shrug}, t=t)
    c = cam((MX + 0.2, 2.9, MZ + 5.6), (MX, 2.45, MZ), (MX + 0.2, 2.85, MZ + 5.1), (MX, 2.45, MZ), ease((t - 43.2) / 1.9), fov=42, t=t)
    return o, c, ENV_TENSE, {}

def s17(t):  # I had one idea. Everything I draw looks like a potato. 45.12-48.6
    o = []; artroom(o, t, desk=0.0)
    if t < 46.1:
        easel(o, 0, EZ['milo'][1], None)
        milo_at(o, t, DETER, 0.0, {'face': HAM}, {'nod': -0.1, 'aR': -1.2 * ramp(t, 45.4, 45.7), 'sR': 0.2})
        sparkle(o, (MX, 3.4, MZ), t, 6, 0.6, C('#FFF2B0'), 0.07 + 0.05 * pulse(t, 45.8, 0.4))
        c = mcam(t, 45.12, 1.0, 6.8, 2.1)
        return o, c, ENV_ART, {'flash': flashk(t, 45.83) * 0.3}
    # pan over his creations: square potato Noodle, one-ear bunny, the lumpy drawing
    k = ease((t - 46.1) / 2.5)
    sqnood(o, T(-1.0, 0, 2.6) @ RY(0.3), t, HAM)
    bigbunny(o, T(0.4, 0, 2.6) @ RY(-0.2), t, HAM, 1.0)
    easel(o, 1.9, 1.8, 'nood', 1.0, yaw=-0.3)
    eraser(o, T(-4.5, 0, 1.0) @ RY(0.9), t, ANGRY, 1.3)
    if t > 47.95: sparkle(o, (0.0, 1.2, 2.6), t, 8, 1.5, C('#FFE27A'), 0.07)
    c = cam((-1.4, 1.5, 6.4), (-1.0, 0.9, 2.6), (1.6, 1.7, 6.6), (1.4, 1.4, 2.2), k, fov=44, t=t)
    return o, c, ENV_ART, {'flash': flashk(t, 47.95) * 0.25}

POT_T = 50.95
def s18(t):  # So I drew a potato. On purpose. 48.6-50.76
    o = []; artroom(o, t, desk=0.0)
    easel(o, 0, EZ['milo'][1], 'potato', ramp(t, 48.7, 49.8))
    fast = 1.6 if t < 49.85 else 0.0
    Hd = milo_at(o, t, DETER if t < 49.85 else GRIN, fast, {'face': HAMSHOUT if t < 49.85 else GRIN}, crayon_col=C('#C99A5B'))
    if t < 49.85:
        c = cam((0.8, 2.3, 6.0), (0.4, 2.0, 1.8), (0.8, 2.25, 5.5), (0.4, 2.0, 1.8), ease((t - 48.6) / 1.3), fov=42, t=t, shake=0.02)
    else:
        c = mcam(t, 49.85, 0.9, 6.6, 2.15)
    return o, c, ENV_ART, {}

GP = (-1.3, 0.0, 3.6)
def gpot_pos(t):
    k = cl((t - POT_T) / 0.6)
    return (0.0 + GP[0] * k, 1.0 * (1 - k) + 0.8 * math.sin(math.pi * k), EZ['milo'][1] + 0.4 + (GP[2] - EZ['milo'][1] - 0.4) * k), back(cl((t - POT_T) / 0.55))

def s19(t):  # Out came a giant potato in a fry hat... and it sang. 50.76-54.36
    o = []; artroom(o, t, desk=0.0)
    easel(o, 0, EZ['milo'][1], 'potato' if t < POT_T else None, 1.0)
    if t < 52.85:
        class_kids(o, t, faces={k: SHOCK for k in EZ}, skip=('milo',))
        all_easels(o, t, arts={'zoe': None, 'dan': None, 'friend': None, 'lil': None, 'milo': 'potato' if t < POT_T else None})
        milo_at(o, t, SHOCK if t > POT_T else GRIN, 0.0, {'face': HAMSHOUT})
        eraser(o, T(4.2, 0, 2.8) @ RY(-0.9), t, SHOCK if t > 51.8 else ANGRY, 1.3)
        if t > POT_T:
            p, g = gpot_pos(t)
            potato(o, T(*p) @ S(g), t, HAPPY)
            puff(o, canvas_pt(0, EZ['milo'][1]), t, POT_T, 16, 1.2, 0.7)
        c = cam((0.0, 3.2, 12.0), (-0.3, 2.0, 1.5), (0.0, 3.0, 11.0), (-0.3, 2.2, 1.5), ease((t - 50.76) / 2.0), fov=48, t=t, shake=0.08 * pulse(t, POT_T + 0.6, 0.4))
        return o, c, ENV_ART, {'flash': flashk(t, POT_T) * 0.4}
    sing = 0.0 if t < 53.84 else 0.5 + 0.5 * math.sin(t * 11)
    potato(o, T(*GP), t, GRIN if t > 53.84 else HAPPY, sing)
    if t > 53.84: notes(o, (GP[0] + 0.5, 3.0, GP[2] + 0.4), t, (53.84, 54.1))
    c = cam((GP[0] + 0.2, 2.2, GP[2] + 7.6), (GP[0], 1.8, GP[2]), (GP[0] + 0.2, 2.4, GP[2] + 6.8), (GP[0], 1.9, GP[2]), ease((t - 52.85) / 1.5), fov=46, t=t)
    return o, c, ENV_WIN, {}

def dance(t, ph=0.0, face=GRIN):
    return dict(aL=-2.6 + 0.4 * math.sin(t * 9 + ph), aR=-2.6 - 0.4 * math.sin(t * 9 + ph), sL=0.3, sR=0.3, bounce=0.12 * abs(math.sin(t * 9 + ph)), tilt=0.12 * math.sin(t * 4.5 + ph), face=face)

def party(o, t, er_scale=1.3, er_x=2.6, er_z=0.6):
    for i, nm in enumerate(['zoe', 'dan', 'kid1', 'friend', 'kid3', 'lil']):
        x = -4.2 + 1.7 * i; z = -0.4 - 0.9 * (i % 2)
        Hd = person(o, nm, nm, T(x, 0, z), dance(t, i, GIRLLAUGH if nm in ('zoe', 'lil') else GRIN), t)
        if nm == 'dan': headband(o, Hd)
    if er_scale > 0.01:
        eraser(o, T(er_x, 0.2 * abs(math.sin(t * 9)), er_z) @ RY(-0.3), t, GRIN, er_scale, 0.25 * math.sin(t * 9))

def s20(t):  # {papa_fritas} 54.36-57.76  the potato sings, everybody dances, even the eraser
    o = []; artroom(o, t, desk=0.0)
    sing = 0.5 + 0.5 * math.sin(t * 11)
    if t < 56.0:
        potato(o, T(GP[0], 0.15 * abs(math.sin(t * 6)), GP[2]), t, GRIN, sing, 0.15 * math.sin(t * 6))
        sparkle(o, (GP[0], 2.0, GP[2]), t, 8, 1.6, C('#FFE27A'), 0.09)
        notes(o, (GP[0] + 0.6, 2.8, GP[2] + 0.4), t, (54.5, 54.95, 55.4))
        c = cam((GP[0], 2.3, GP[2] + 7.8), (GP[0], 1.8, GP[2]), (GP[0], 2.2, GP[2] + 7.0), (GP[0], 1.8, GP[2]), ease((t - 54.36) / 1.6), fov=46, t=t)
        return o, c, ENV_WIN, {'flash': flashk(t, 54.45) * 0.35}
    potato(o, T(GP[0], 0.15 * abs(math.sin(t * 6)), GP[2] - 0.6), t, GRIN, sing, 0.15 * math.sin(t * 6))
    party(o, t)
    Hd = person(o, 'milo', 'milo', T(0.9, 0, 2.6), dance(t, 0.5, GRIN), t)
    noodle(o, Hd @ T(0, 0.5 + 0.2 * abs(math.sin(t * 9)), 0) @ S(0.55), {'face': GRIN, 'arms': 1.0}, t=t)
    sqnood(o, T(2.0, 0.25 * abs(math.sin(t * 9 + 1)), 3.0) @ RY(-0.4), t, GRIN, 1.0)
    bigbunny(o, T(-3.4, 0.3 * abs(math.sin(t * 9 + 2)), 2.8) @ RY(0.4), t, GRIN, 1.0)
    confetti(o, (0, 6.5, 0), t - 56.0, n=90, seed=5, spread=7)
    c = cam((0.0, 3.6, 11.0), (0.0, 2.0, 0.6), (0.0, 3.4, 10.2), (0.0, 2.1, 0.6), ease((t - 56.0) / 1.7), fov=48, t=t)
    return o, c, ENV_WIN, {}

def s21(t):  # The eraser danced so hard, it rubbed itself out. 57.76-60.7
    o = []; artroom(o, t, desk=0.0)
    sing = 0.5 + 0.5 * math.sin(t * 11)
    potato(o, T(GP[0] - 1.6, 0.15 * abs(math.sin(t * 6)), GP[2] - 2.2), t, GRIN, sing, 0.15 * math.sin(t * 6))
    sc = 1.3 * (1 - ramp(t, 59.2, ERASED))
    spin = (t - 57.76) * (3 + 6 * ramp(t, 58.6, 59.5))
    EP_ = (1.2, 0.0, 1.2)
    if sc > 0.01:
        eraser(o, T(EP_[0], 0.25 * abs(math.sin(t * 10)), EP_[2]) @ RY(spin), t, GRIN if t < 59.3 else VSHOCK, sc, 0.3 * math.sin(t * 10))
    crumbs(o, (EP_[0], 0.6, EP_[2]), t, 59.3, 26, 1.4)
    puff(o, (EP_[0], 0.8, EP_[2]), t, ERASED, 14, 1.0, 0.7)
    if t < 59.1:
        c = cam((EP_[0] + 0.3, 1.8, EP_[2] + 8.2), (EP_[0], 1.0, EP_[2]), (EP_[0] + 0.3, 1.7, EP_[2] + 7.4), (EP_[0], 1.0, EP_[2]), ease((t - 57.76) / 1.4), fov=46, t=t)
    else:
        party(o, t, 0.0)
        c = cam((EP_[0], 2.6, EP_[2] + 8.6), (EP_[0] - 0.5, 1.4, EP_[2] - 0.5), (EP_[0], 2.4, EP_[2] + 8.0), (EP_[0] - 0.5, 1.3, EP_[2] - 0.5), ease((t - 59.1) / 1.6), fov=48, t=t, shake=0.05 * pulse(t, ERASED, 0.4))
    return o, c, ENV_WIN, {'flash': flashk(t, ERASED) * 0.3}

GIVE = 62.3
def s22(t):  # Even Miss Smudge laughed. I won the golden crayon. 60.7-63.5
    o = []; artroom(o, t, desk=0.0)
    if t < 62.0:
        smudge(o, 0.0, 1.0, t, GIRLLAUGH, {**laugh(t, 0, 1.2), 'aL': -0.9, 'aR': -0.9, 'sL': -0.2, 'sR': -0.2}, yaw=0.0)
        crumbs(o, (0.0, 0.05, 1.0), 0.0, -1.0)
        c = cam((0.2, 2.6, 8.2), (0.0, 2.6, 1.0), (0.2, 2.65, 7.4), (0.0, 2.7, 1.0), ease((t - 60.7) / 1.3), fov=42, t=t)
        return o, c, ENV_WIN, {}
    p = {'face': GRIN, 'aR': -3.0, 'sR': 0.05, 'aL': -0.3}
    root = T(0.0, 0, 2.0)
    Hd = person(o, 'milo', 'milo', root, p, t)
    noodle(o, Hd @ T(0, 0.5 + 0.15 * abs(math.sin(t * 8)), 0) @ S(0.55), {'face': GRIN, 'arms': 1.0}, t=t)
    golden(o, hand_mat(root, 'milo', p, 1) @ T(0, -0.25, 0.0) @ RX(math.pi), t, 2.2)
    sparkle(o, (0.6, 4.3, 2.0), t, 8, 0.7, C('#FFF2B0'), 0.08)
    confetti(o, (0, 6.5, 1.0), t - 62.0, n=60, seed=8, spread=5)
    c = cam((0.2, 2.6, 9.8), (0.2, 2.6, 2.0), (0.2, 2.5, 9.0), (0.2, 2.6, 2.0), ease((t - 62.0) / 1.5), fov=44, t=t)
    return o, c, ENV_WIN, {'flash': flashk(t, GIVE) * 0.3}

HB_P = (0.8, 0.0, 0.5)
def hambed(o):
    M = T(*HB_P)
    box(o, M @ T(0, 0.12, 0), 0.6, 0.12, 0.42, C('#4F8BFF'), 0.08, 0.4)
    box(o, M @ T(0, 0.27, 0), 0.52, 0.06, 0.36, C('#FFF1D6'), 0.06, 0.2)
    box(o, M @ T(0, 0.38, -0.38), 0.6, 0.26, 0.06, C('#4F8BFF'), 0.05, 0.4)
    box(o, M @ T(-0.32, 0.38, -0.18), 0.14, 0.08, 0.12, WHITE, 0.06, 0.2)
    box(o, M @ T(0.1, 0.36, 0.12), 0.42, 0.05, 0.26, C('#FF6FA8'), 0.05, 0.2)   # blanket

def s23(t):  # Now my potato Noodle sleeps in Noodle's bed. 63.5-66.17
    o = []; set_bedroom(o); hambed(o)
    sqnood(o, T(HB_P[0] - 0.05, 0.12, HB_P[2] - 0.05) @ RX(-0.35) @ S(0.75), t, HAPPY)
    zzz(o, (HB_P[0] + 0.3, 1.2, HB_P[2]), t)
    if t < 65.0:
        c = cam((HB_P[0] + 0.3, 1.5, HB_P[2] + 3.6), (HB_P[0], 0.55, HB_P[2]), (HB_P[0] + 0.3, 1.4, HB_P[2] + 3.2), (HB_P[0], 0.55, HB_P[2]), ease((t - 63.5) / 1.5), fov=42, t=t)
        return o, c, ENV_BED, {}
    noodle(o, T(HB_P[0] + 1.0, 0, HB_P[2] + 0.5) @ RY(-0.7) @ S(0.8), {'face': ANGRY, 'arms': 0.0}, t=t)
    c = cam((HB_P[0] + 0.6, 1.2, HB_P[2] + 3.8), (HB_P[0] + 0.5, 0.55, HB_P[2] + 0.2), (HB_P[0] + 0.6, 1.15, HB_P[2] + 3.4), (HB_P[0] + 0.5, 0.55, HB_P[2] + 0.2), ease((t - 65.0) / 1.1), fov=42, t=t)
    return o, c, ENV_BED, {}

def s24(t):  # Noodle is not happy. "That's not me!" 66.17-68.5
    o = []; set_bedroom(o); hambed(o)
    sqnood(o, T(HB_P[0] - 0.05, 0.12, HB_P[2] - 0.05) @ RX(-0.35) @ S(0.75), t, HAPPY)
    zzz(o, (HB_P[0] + 0.3, 1.2, HB_P[2]), t)
    say = t > 67.35
    NP = (HB_P[0] + 1.0, 0, HB_P[2] + 0.5)
    noodle(o, T(*NP) @ RY(-0.2 if say else -0.7) @ S(0.8), {'face': HAMSHOUT if say else ANGRY, 'arms': 1.1 if say else 0.0, 'bounce': 0.05 * say * abs(math.sin(t * 22))}, t=t)
    c = cam((NP[0] - 0.2, 0.7, NP[2] + 2.6), (NP[0], 0.2, NP[2]), (NP[0] - 0.2, 0.68, NP[2] + 2.3), (NP[0], 0.2, NP[2]), ease((t - 66.17) / 2.2), fov=42, t=t, shake=0.025 * say)
    return o, c, ENV_BED, {}

def s25(t):  # What would you draw? 68.5-69.9
    o = []; artroom(o, t, desk=0.0)
    easel(o, 1.6, 0.6, 'potato', 1.0, yaw=-0.3)
    p = {'face': GRIN, 'aR': -1.6, 'sR': 0.1, 'tilt': 0.1}
    root = T(0, 0, 2.6)
    Hd = person(o, 'milo', 'milo', root, p, t)
    noodle(o, Hd @ T(0, 0.5, 0) @ S(0.55), {'face': ANGRY, 'arms': 0.0}, t=t)
    golden(o, hand_mat(root, 'milo', p, 1) @ T(0, -0.2, 0.05) @ RX(-0.4), t, 1.6)
    sqnood(o, T(-0.9, 0, 3.0) @ RY(0.3), t, GRIN)
    c = cam((0.0, 2.2, 9.6), (0.0, 1.9, 2.6), (0.0, 2.2, 8.8), (0.0, 1.95, 2.6), ease((t - 68.5) / 1.4), fov=42, t=t)
    return o, c, ENV_ART, {}

def s26(t):  # end card 69.9-73.2: the class party, the potato sings
    o = []; artroom(o, t, desk=0.0)
    potato(o, T(-2.6, 0.15 * abs(math.sin(t * 6)), -1.6), t, GRIN, 0.5 + 0.5 * math.sin(t * 11), 0.1 * math.sin(t * 6))
    party(o, t, 0.0)
    Hd = person(o, 'milo', 'milo', T(0.6, 0, 2.2), dance(t, 0.5, GRIN), t)
    noodle(o, Hd @ T(0, 0.5 + 0.2 * abs(math.sin(t * 9)), 0) @ S(0.55), {'face': GRIN, 'arms': 1.0}, t=t)
    sqnood(o, T(1.8, 0.25 * abs(math.sin(t * 9 + 1)), 2.8) @ RY(-0.4), t, GRIN, 1.0)
    bigbunny(o, T(-1.0, 0.3 * abs(math.sin(t * 9 + 2)), 2.8) @ RY(0.4), t, GRIN, 1.0)
    bouncing_ball(o, t)
    confetti(o, (0, 6.5, 0), t - 69.9, n=70, seed=4, spread=6)
    c = cam((0, 3.8, 12.0), (0, 2.2, 0.0), (0, 3.6, 11.0), (0, 2.2, 0.0), ease((t - 69.9) / 3.3), fov=48, t=t)
    return o, c, ENV_WIN, {}

B = [0.0, 2.6, 5.6, 8.4, 11.65, 15.12, 18.22, 20.2, 22.72, 25.0, 27.73, 30.78, 32.42, 35.38, 38.27, 41.29, 45.12, 48.6,
     50.76, 54.36, 57.76, 60.7, 63.5, 66.17, 68.5, 69.9, 73.2]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23,
       s24, s25, s26]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 73.2
CATCHPHRASE = ['"That\'s', 'not', 'me!"']
BIG_PHRASES = [['What', 'would', 'you', 'draw?']]
EPISODE = 15
