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


# =====================================================================================
# Episode 16: "In this town, every pet can fly... except mine."
# Shape: Noodle saves the day. Pet show in the school gym, judge Mayor Hush (LOW ANGLE) with his super fast parrot.
# Noodle can only roll in his hamster ball; he crashes into the trash can and the mayor laughs him out. The mayor opens
# the big window for his parrot's finale, a giant wind blows every flying pet out of the window; only Noodle is too
# heavy, rolls across the gym and slams the window shut. Noodle wins the golden bone, Papa Frita sings.
# Ending loop: now every pet rolls in a ball... except Noodle, who flaps on Milo's bed. Running gag "Watch me fly!"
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

# ------------------------------------------------------------------ gym with a big window on the right wall
WX = 8.85; WZ0 = -1.0; WZ1 = 2.0; WY0 = 0.3; WY1 = 3.6
WIN_C = (WX, 1.95, 0.5)
def gym(o, t, win=0.0, outside=1.0, banner=True, pedestal=True, bone_on=True, risers=True):
    ground(o, T(0, -0.1, 0) @ S(30, 0.1, 30), C('#D9A86C'), checker=1.2, gloss=0.45)
    box(o, T(0, 4.5, -6.5), 14, 4.5, 0.2, C('#F2D9A6'), 0.02, 0.1)
    box(o, T(-9, 4.5, 0), 0.2, 4.5, 12, C('#BFE3D9'), 0.02, 0.1)
    wc = C('#BFE3D9')
    box(o, T(9, 4.5, -3.75), 0.2, 4.5, 2.75, wc, 0.02, 0.1)        # z -6.5..-1
    box(o, T(9, 4.5, 7.0), 0.2, 4.5, 5.0, wc, 0.02, 0.1)           # z 2..12
    box(o, T(9, WY0 / 2, 0.5), 0.2, WY0 / 2, 1.5, wc, 0.02, 0.1)
    box(o, T(9, (WY1 + 9) / 2, 0.5), 0.2, (9 - WY1) / 2, 1.5, wc, 0.02, 0.1)
    # window frame
    for z in (WZ0, WZ1): box(o, T(WX, (WY0 + WY1) / 2, z), 0.12, (WY1 - WY0) / 2 + 0.08, 0.08, WHITE, 0.02, 0.4)
    for y in (WY0, WY1): box(o, T(WX, y, 0.5), 0.12, 0.08, 1.58, WHITE, 0.02, 0.4)
    # outside: sky + clouds
    if outside:
        box(o, T(10.5, 4.0, 0.5), 0.05, 5.0, 6.0, C('#8FD0FF'), 0.0, 0.1, emis=0.9, shadow=False)
        sph(o, T(10.3, 2.6, -0.2) @ S(0.6, 0.4, 0.05), WHITE, 0.1, 1.0, shadow=False)
        sph(o, T(10.3, 2.8, 1.3) @ S(0.8, 0.45, 0.05), WHITE, 0.1, 1.0, shadow=False)
        ground(o, T(10, 0.0, 0.5) @ S(1.2, 0.02, 6), C('#6CC24A'))
    # panes (swing outward)
    hw = (WZ1 - WZ0) / 4; hy = (WY1 - WY0) / 2 - 0.05; yc = (WY0 + WY1) / 2
    a = win * 1.35
    for z0, sgn in ((WZ0, 1), (WZ1, -1)):
        Pm = T(WX, yc, z0) @ RY(sgn * a) @ T(0, 0, sgn * hw)
        box(o, Pm, 0.05, hy, hw - 0.02, WHITE, 0.02, 0.4)
        box(o, Pm @ T(0.02, 0, 0), 0.04, hy - 0.08, hw - 0.1, GLASS, 0.02, 0.95, 0.25, shadow=False)
    box(o, T(-5.0, 0.005, 2.0), 0.05, 0.005, 6, WHITE, 0.0, 0.2, shadow=False)
    box(o, T(0, 0.005, 2.0), 8, 0.005, 0.05, WHITE, 0.0, 0.2, shadow=False)
    if banner:
        for i in range(12):
            cone(o, T(-5 + i * 0.9, 5.6 - 0.3 * math.sin(math.pi * i / 11), -5.4) @ RX(math.pi) @ S(0.2, 0.28, 0.03),
                 [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#B45CFF')][i % 4], 0.4, 0.15, shadow=False)
        # paw-print banner
        box(o, T(0, 4.6, -6.25), 3.0, 0.7, 0.04, C('#3B6FD8'), 0.02, 0.3)
        for i in range(5):
            px = -2.2 + 1.1 * i
            sph(o, T(px, 4.5, -6.18) @ S(0.22, 0.2, 0.02), WHITE, 0.2, 0.3, shadow=False)
            for k in range(3): sph(o, T(px - 0.18 + 0.18 * k, 4.82, -6.18) @ S(0.08, 0.08, 0.02), WHITE, 0.2, 0.3, shadow=False)
    if risers:
        for i, (y, z) in enumerate(((0.3, -2.4), (0.6, -3.3), (0.9, -4.2))):
            box(o, T(0, y / 2, z), 4.2, y / 2, 0.45, C('#8C5A34'), 0.03, 0.5)
    box(o, T(-8.7, 5.0, -1), 0.05, 0.6, 0.9, WHITE, 0.02, 0.5)
    tor(o, T(-8.2, 4.4, -1) @ S(0.35, 0.35, 0.35), C('#FF6A1A'), 0.6)
    if pedestal:
        box(o, T(0, 0.55, -1.3), 0.45, 0.55, 0.45, C('#7A1FD1'), 0.05, 0.5)
        if bone_on: bone(o, T(0, 1.42 + 0.05 * math.sin(t * 2), -1.3) @ RY(t * 0.8), 1.0, 0.45)

ROW = [((-1.6, 0.3, -2.4), 'kid1'), ((1.6, 0.3, -2.4), 'kid3'), ((-0.8, 0.6, -3.3), 'kid2'), ((0.8, 0.6, -3.3), 'girl'),
       ((0.0, 0.9, -4.2), 'friend'), ((-2.6, 0.6, -3.3), 'adult1'), ((2.6, 0.6, -3.3), 'adult2'), ((-3.2, 0.3, -2.4), 'crush'), ((3.2, 0.3, -2.4), 'sis')]
def crowd(o, t, face=GRIN, cheer=0.0, lean=0.0, look=None):
    for i, (p, nm) in enumerate(ROW):
        hop = abs(math.sin(t * 8 + i)) * 0.25 * cheer
        yaw = 0.0 if look is None else faceto(p[0], p[2], look[0], look[1])
        f = face if not isinstance(face, dict) else face.get(i, GRIN)
        person(o, nm, nm, T(p[0], p[1] + hop, p[2]) @ RY(yaw) @ RZ(-0.25 * lean),
               {**idle(t, i), 'face': f, 'aL': -2.6 * cheer + 1.2 * lean, 'aR': -2.6 * cheer - 1.5 * lean, 'sL': 0.3 * cheer + 0.08, 'sR': 0.3 * cheer + 0.08 + 0.8 * lean, 'lean': 0.1 * lean}, t)

# owners in the front row and their pets' resting spots
OWN = {'dan': (-2.4, 0.8), 'zoe': (-0.8, 0.9), 'kid3': (0.8, 0.9), 'lil': (2.4, 0.8)}
PET = {'dan': 'dog', 'zoe': 'cat', 'kid3': 'bunny', 'lil': 'fish'}
MILO = (-1.4, 2.7); NB = (-0.5, 0.58, 3.0)     # Milo and Noodle's ball
MAYOR = (3.8, -0.4)
TRASH = (2.0, 3.2)

def pet(o, kind, M, t, face=HAM, flap=1.0):
    if kind == 'dog': dog(o, M @ T(0, -0.5, 0), t, BROWN, face, run=0.4)
    elif kind == 'cat': cat(o, M @ T(0, -0.4, 0), t, GRAYC, face)
    elif kind == 'fish': fish(o, M, t, ORANGE, face)
    elif kind == 'bunny': bunny(o, M @ T(0, -0.4, 0), t, face, flap)
    elif kind == 'parrot': parrot(o, M @ T(0, -0.35, 0), t, face, flap)

def loop_pos(i, t, n=4, r=2.4, cy=3.4, cz=0.3, sp=1.6):
    a = t * sp + i * 2 * math.pi / n
    return (r * math.cos(a), cy + 0.9 * math.sin(a * 2), cz + 1.0 * math.sin(a)), a

def owners(o, t, faces=None, cheer=0.0, lean=0.0, look=None, skip=()):
    for i, (nm, (x, z)) in enumerate(OWN.items()):
        if nm in skip: continue
        yaw = 0.0 if look is None else faceto(x, z, look[0], look[1])
        f = (faces or {}).get(nm, GIRLLAUGH if nm in ('zoe', 'lil') else GRIN)
        hop = abs(math.sin(t * 8 + i)) * 0.2 * cheer
        Hd = person(o, nm, nm, T(x, hop, z) @ RY(yaw) @ RZ(-0.25 * lean),
                    {**idle(t, i), 'face': f, 'aL': -2.6 * cheer + 1.2 * lean, 'aR': -2.6 * cheer - 1.5 * lean, 'sL': 0.3 * cheer + 0.08, 'sR': 0.3 * cheer + 0.08 + 0.8 * lean}, t)
        if nm == 'dan': headband(o, Hd)

def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, wig=0.0, hat=True, parrot_on=True):
    Hd = person(o, 'mayor', 'mayor', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t, wig) if hat else \
         person(o, 'mayor', 'baldmayor', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t)
    if parrot_on:
        parrot(o, T(x, 0, z) @ RY(yaw) @ T(0.7, 2.62 * 1.25 - 0.95, 0) @ S(0.9), t, HAM, 0.2, 8)
    return Hd

CHARS['baldmayor'] = dict(CHARS['mayor'], mayor=False)

def milo(o, t, face=HAPPY, pose=None, x=None, z=None, yaw=0.3):
    x = MILO[0] if x is None else x; z = MILO[1] if z is None else z
    return person(o, 'milo', 'milo', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t)

def streaks(o, t, k=1.0, n=40, seed=5, to=WIN_C):
    """wind streaks rushing toward the window"""
    if k <= 0.01: return
    rnd = random.Random(seed)
    for i in range(n):
        y = rnd.uniform(0.4, 5.0); z = rnd.uniform(-3.0, 5.0); ph = rnd.random(); sp = 0.9 + 0.6 * rnd.random()
        u = (ph + t * sp) % 1
        x = -6 + 15 * u
        yy = y + (to[1] - y) * u * 0.5; zz = z + (to[2] - z) * u * 0.6
        box(o, T(x, yy, zz), 0.55 * k, 0.012, 0.012, WHITE, 0.005, 0.2, 0.7 * k, shadow=False)

def dance(t, ph=0.0, face=GRIN):
    return dict(aL=-2.6 + 0.4 * math.sin(t * 9 + ph), aR=-2.6 - 0.4 * math.sin(t * 9 + ph), sL=0.3, sR=0.3, bounce=0.12 * abs(math.sin(t * 9 + ph)), tilt=0.12 * math.sin(t * 4.5 + ph), face=face)

# ------------------------------------------------------------------ street pets
def street_pets(o, t, mail=True, cats=True, fishes=True):
    if mail:
        for i in range(2):
            u = (t * 0.25 + i * 0.5) % 1
            M = T(-6 + 12 * u, 3.2 + 0.5 * math.sin(t * 2 + i), -6 - 4 * i) @ RY(math.pi / 2)
            dog(o, M, t, [BROWN, C('#EFEFEF')][i], HAM, 0.5); letter(o, M @ T(0, 0.65, 0.78) @ RX(-0.2))
    if cats:
        cloud(o, 2.6, 6.0, -8.0, 1.3); cat(o, T(2.6, 6.55, -8.0) @ RY(0.6), t, GRAYC, HAM, sleep=True)
        cloud(o, -3.5, 7.0, -14.0, 1.6); cat(o, T(-3.5, 7.7, -14.0) @ RY(-0.4), t, C('#FF9A3C'), HAM, sleep=True)
    if fishes:
        for i in range(3):
            u = (t * 0.18 + i * 0.33) % 1
            fish(o, T(3 - 6 * u, 1.8 + 0.6 * i + 0.2 * math.sin(t * 3 + i), 1.0 - 3 * i) @ RY(-math.pi / 2), t, [ORANGE, C('#FFD23F'), C('#FF5D5D')][i])

# ================================================================== scenes
L1_EX = at('except')
def s01(t):  # In this town, every pet can fly... except mine. 0-3.07
    o = []; set_street(o, cars=False)
    street_pets(o, t)
    # a dog loops right in front of the camera
    a = t * 2.2
    dog(o, T(1.2 * math.cos(a), 3.4 + 0.8 * math.sin(a), 1.0) @ RY(math.pi / 2 + 0.3 * math.sin(a)) @ RX(-0.4 * math.cos(a)), t, BROWN, GRIN, 1.0)
    if t < L1_EX - 0.05:
        person(o, 'mail', 'mail', T(-1.2, 0, -1.0) @ RY(0.3), {**idle(t), 'face': HAPPY}, t)
        c = cam((0.0, 1.4, 9.0), (0.0, 3.4, -2.0), (0.0, 1.6, 7.6), (0.0, 3.6, -2.0), ease(t / 2.2), fov=50, t=t)
        return o, c, ENV_DAY, {}
    milo(o, t, SAD, x=-1.0, z=2.2, yaw=0.2)
    hball(o, (0.0, 0.66, 2.6), t, roll=0.0, face=HAM)
    c = cam((0.2, 1.7, 8.4), (-0.5, 1.4, 2.4), (0.2, 1.6, 7.6), (-0.5, 1.3, 2.4), ease((t - L1_EX) / 0.9), fov=44, t=t)
    return o, c, ENV_DAY, {}

HB = [w[1] for w in WORDS if w[0].lower().startswith('huss')]
def hop_on(t, beats, h=1.2, d=0.6):
    y = 0.0
    for a in beats: y = max(y, h * math.sin(math.pi * cl((t - a + 0.1) / d)))
    return y

def s02(t):  # {huss} Dribble Dan's dog does a loop on every huss
    o = []; set_street(o, cars=False); street_pets(o, t, cats=False)
    y = hop_on(t, HB, 1.3, 0.75); air = y > 0.05
    Hd = person(o, 'dan', 'dan', T(0, y, 2.5), {'face': GRIN, 'aL': -3.0 if air else -0.3, 'aR': -3.0 if air else 0.2, 'lL': -0.3 * air, 'lR': -0.5 * air, 'sL': 0.15, 'sR': 0.15}, t)
    headband(o, Hd)
    ball(o, (0.0, y + 3.05, 2.55) if air else (0.75, dribble(t, 3.0, 0.42, 1.1), 2.8), spin=t * 8)
    # the dog does a flip over Dan on every huss
    k = max([cl((t - a) / 0.75) if t >= a else 0 for a in HB] + [0])
    a = 2 * math.pi * k
    dog(o, T(1.6 * math.cos(a + math.pi / 2), 4.3 + 1.2 * math.sin(a + math.pi / 2), 2.2) @ RY(math.pi / 2) @ RX(-a), t, BROWN, GRIN, 1.0)
    if t < HB[1] - 0.1:
        c = cam((0.6, 0.6, 7.7), (0.0, 2.6, 2.5), (0.7, 0.55, 7.3), (0.0, 2.8, 2.5), ease((t - 3.07) / 0.9), fov=58, t=t, roll=0.05)
    elif t < HB[2] - 0.1:
        c = cam((4.0, 2.4, 9.4), (0.0, 2.6, 2.1), (3.6, 2.4, 8.8), (0.0, 2.8, 2.1), ease((t - HB[1]) / 0.9), fov=50, t=t)
    else:
        c = cam((-0.8, 0.5, 8.4), (0.0, 3.4, 2.5), (-0.9, 0.5, 7.8), (0.0, 3.6, 2.5), ease((t - HB[2]) / 1.2), fov=60, t=t, roll=-0.06)
    return o, c, ENV_DAY, {'flash': sum(flashk(t, a, 0.2) for a in HB) * 0.25}

def s03(t):  # Dogs fly to fetch the mail. 6.07-7.75
    o = []; set_street(o, cars=False)
    mailbox(o, 3.0, 1.0, ramp(t, 6.3, 6.6))
    k = ramp(t, 6.2, 7.2)
    p = lerp((0.0, 4.0, -3.0), (2.85, 1.0, 1.5), ease(cl(k * 1.6))) if k < 0.62 else lerp((2.85, 1.0, 1.5), (-1.0, 3.6, 4.0), ease((k - 0.62) / 0.38))
    M = T(*p) @ RY(0.6 if k < 0.62 else -2.2)
    dog(o, M, t, C('#EFEFEF'), GRIN, 0.8)
    if k > 0.6: letter(o, M @ T(0, 0.65, 0.78) @ RX(-0.2))
    person(o, 'mail', 'mail', T(4.0, 0, 3.0) @ RY(-0.9), {**idle(t), 'face': SHOCK if k > 0.6 else HAPPY, 'aR': -1.0}, t)
    c = cam((-1.5, 1.8, 9.2), (1.5, 1.8, 1.2), (-1.2, 1.8, 8.4), (1.5, 1.9, 1.2), ease((t - 6.07) / 1.7), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s04(t):  # Cats nap on the clouds. 7.75-9.23
    o = []; set_street(o, cars=False)
    cloud(o, 0.0, 5.5, 0.0, 1.4); cat(o, T(0.0, 6.12, 0.0) @ RY(0.5), t, GRAYC, HAM, sleep=True); zzz(o, (0.4, 6.9, 0.2), t)
    cloud(o, -2.6, 6.8, -3.0, 1.2); cat(o, T(-2.6, 7.3, -3.0) @ RY(-0.5), t, C('#FF9A3C'), HAM, sleep=True); zzz(o, (-2.3, 8.0, -3.0), t + 1)
    cloud(o, 2.4, 7.4, -5.0, 1.0); cat(o, T(2.4, 7.85, -5.0), t, INK, HAM, sleep=True)
    c = cam((0.6, 5.4, 4.6), (0.0, 6.3, 0.0), (0.4, 5.4, 3.9), (0.0, 6.4, 0.0), ease((t - 7.75) / 1.5), fov=50, t=t)
    return o, c, ENV_DAY, {}

def s05(t):  # Even goldfish swim through the air. 9.23-11.15
    o = []; set_street(o, cars=False)
    for i in range(5):
        u = (t * 0.22 + i * 0.2) % 1
        fish(o, T(2.5 - 5 * u, 1.3 + 0.55 * i + 0.2 * math.sin(t * 3 + i), 2.0 - 1.2 * i) @ RY(-math.pi / 2), t, [ORANGE, C('#FFD23F'), C('#FF5D5D'), ORANGE, C('#FFB0D0')][i])
    person(o, 'lil', 'lil', T(-0.8, 0, 2.6) @ RY(0.4), {**idle(t), 'face': GIRLLAUGH, 'aR': -2.4, 'sR': 0.3}, t)
    c = cam((0.8, 1.6, 8.4), (0.0, 2.0, 1.0), (0.6, 1.7, 7.6), (0.0, 2.1, 1.0), ease((t - 9.23) / 1.9), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s06(t):  # My hamster, Noodle? He just rolls in his ball. 11.15-13.81
    o = []; set_street(o, cars=False); street_pets(o, t, cats=False, fishes=False)
    rl = at('rolls', 11.5)
    x = -1.2 + 2.2 * ramp(t, rl, rl + 1.6)
    hball(o, (x, 0.66, 2.6), t, roll=(x + 1.2) / 0.58, face=HAM if t < rl else GRIN)
    milo(o, t, HAPPY, x=-2.3, z=2.0, yaw=0.5, pose=walk(t, 5, 0.3) if t > rl else None)
    c = cam((x - 0.2, 1.5, 8.0), (x - 0.4, 1.1, 2.4), (x + 0.1, 1.4, 7.4), (x - 0.2, 1.1, 2.4), ease((t - 11.15) / 2.6), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s07(t):  # But he still yells, "Watch me fly!" 13.81-15.9
    o = []; set_street(o, cars=False); street_pets(o, t, cats=False)
    wa = at('"watch', 13.8); fl = at('fly', wa)
    hop = 0.9 * math.sin(math.pi * cl((t - fl) / 0.5))
    hball(o, (0.0, 0.66, 2.6), t, face=HAMSHOUT if t > wa - 0.1 else HAM, arms=1.0 if t > wa else 0.3, hop=hop)
    c = cam((0.0, 1.4, 7.0), (0.0, 1.1, 2.6), (0.0, 1.3, 6.3), (0.0, 1.15, 2.6), ease((t - 13.81) / 2.0), fov=44, t=t, shake=0.04 * pulse(t, fl + 0.5, 0.3))
    return o, c, ENV_DAY, {}

def s08(t):  # Today was the big pet show. First prize? A golden bone. 15.9-19.33
    o = []; gym(o, t)
    crowd(o, t, cheer=0.3)
    owners(o, t)
    for nm, (x, z) in OWN.items():
        pet(o, PET[nm], T(x + 0.5, 2.2 + 0.15 * math.sin(t * 3 + x), z + 0.3), t)
    milo(o, t, HAPPY); hball(o, NB, t)
    fp = at('first', 16)
    if t < fp - 0.05:
        c = cam((0.0, 3.6, 13.0), (0.0, 2.2, -1.0), (0.0, 3.4, 11.8), (0.0, 2.2, -1.0), ease((t - 15.9) / 1.7), fov=50, t=t)
        return o, c, ENV_GYM, {}
    gd = at('golden', fp)
    sparkle(o, (0, 1.45, -1.3), t, 8, 0.6)
    c = cam((0.0, 1.8, 0.4), (0.0, 1.45, -1.3), (0.0, 1.65, -0.1), (0.0, 1.45, -1.3), ease((t - fp) / 1.6), fov=44, t=t)
    return o, c, ENV_GYM, {'flash': flashk(t, gd, 0.3) * 0.4}

def s09(t):  # The judge was Mayor Hush, with his super fast parrot. 19.33-22.16 (LOW ANGLE)
    o = []; gym(o, t)
    crowd(o, t, face=SHOCK)
    pa = at('parrot', 20)
    mayor(o, MAYOR[0], MAYOR[1], t, SMUG, pose={'aR': -1.4, 'sR': 0.4} if t > pa - 0.3 else None, yaw=-0.5, parrot_on=t < pa - 0.2)
    if t > pa - 0.2:   # parrot zooms around the mayor
        a = (t - pa) * 7
        Pm = T(MAYOR[0] - 0.3 + 1.2 * math.cos(a), 3.0 + 0.3 * math.sin(a * 2), MAYOR[1] + 1.0 + 0.5 * math.sin(a)) @ RY(-a)
        parrot(o, Pm, t, HAM, 1.0)
        for k in range(1, 6):
            b = a - 0.18 * k
            sph(o, T(MAYOR[0] - 0.3 + 1.2 * math.cos(b), 3.3 + 0.3 * math.sin(b * 2), MAYOR[1] + 1.0 + 0.5 * math.sin(b)) @ S(0.08 * (1 - k / 6)), GREEN, 0.3, 0.8, shadow=False)
    c = cam((MAYOR[0] - 2.2, 0.5, MAYOR[1] + 6.6), (MAYOR[0], 2.9, MAYOR[1]), (MAYOR[0] - 1.9, 0.45, MAYOR[1] + 5.8), (MAYOR[0], 3.0, MAYOR[1]),
            ease((t - 19.33) / 2.8), fov=50, t=t, roll=0.04)
    return o, c, ENV_GYM, {}

def s10(t):  # Every pet did a loop in the air. The crowd went wild. 22.16-25.25
    o = []; gym(o, t)
    cw = at('crowd', 23)
    crowd(o, t, cheer=1.0 if t > cw else 0.2, face=GRIN if t > cw else SHOCK)
    if t < cw: owners(o, t, cheer=0.5)
    for i, kind in enumerate(('dog', 'cat', 'bunny', 'fish')):
        p, a = loop_pos(i, t - 22.16)
        pet(o, kind, T(*p) @ RY(-a) @ RZ(0.5 * math.sin(a)), t, GRIN, 1.0)
    mayor(o, MAYOR[0], MAYOR[1], t, SMUG, yaw=-0.6)
    if t < cw - 0.05:
        c = cam((0.0, 1.8, 7.8), (0.0, 3.4, 0.3), (0.0, 1.7, 7.0), (0.0, 3.5, 0.3), ease((t - 22.16) / 1.9), fov=56, t=t)
    else:
        confetti(o, (0, 6.0, -2.5), t - cw, n=60, seed=2, spread=6)
        c = cam((1.5, 2.2, 6.0), (0.0, 1.8, -3.0), (1.2, 2.1, 5.2), (0.0, 1.9, -3.0), ease((t - cw) / 1.2), fov=50, t=t)
    return o, c, ENV_GYM, {}

def s11(t):  # Then a little bunny flapped one giant ear, and the kids yelled his name. 25.25-29.22
    o = []; gym(o, t)
    fp = at('flapped', 25.3); ks = at('kids', fp)
    u = t - fp
    bx = 0.8 + 0.4 * math.sin(u * 1.5); by = 0.8 + 1.8 * ramp(t, fp, fp + 1.2) + 0.25 * math.sin(t * 5)
    if t < ks - 0.05:
        owners(o, t, faces={'kid3': SHOCK})
        bunny(o, T(bx, by - 0.4, 1.6) @ RZ(0.2 * math.sin(t * 5)) @ S(1.4), t, GRIN, 1.0 if t > fp else 0.0)
        c = cam((0.9, 2.0 + 0.8 * ramp(t, fp, fp + 1.2), 6.6), (0.8, 1.8 + 1.0 * ramp(t, fp, fp + 1.2), 1.2), (0.9, 2.2 + 0.8 * ramp(t, fp, fp + 1.2), 5.9), (0.8, 2.0 + 1.0 * ramp(t, fp, fp + 1.2), 1.2), ease((t - 25.25) / 2.0), fov=46, t=t)
    else:
        crowd(o, t, face=GRIN, cheer=0.6, look=(bx, 1.4))
        bunny(o, T(-0.7, 2.0 + 0.25 * math.sin(t * 5), 2.4) @ RZ(0.2 * math.sin(t * 5)) @ S(1.2), t, GRIN, 1.0)
        c = cam((-1.0, 1.5, 4.8), (0.0, 1.6, -3.0), (-0.8, 1.4, 4.2), (0.0, 1.7, -3.0), ease((t - ks) / 1.6), fov=50, t=t)
    return o, c, ENV_GYM, {}

def s12(t):  # {patryk} 29.22-30.87 the kids yell the bunny's name; he waves his ear
    o = []; gym(o, t)
    crowd(o, t, face={0: VSHOCK, 1: GRIN, 2: GIRLLAUGH, 3: GIRLLAUGH, 4: GRIN, 5: GRIN, 6: HAPPY, 7: GIRLLAUGH, 8: GIRLLAUGH}, cheer=1.0)
    bunny(o, T(0.0, 2.2 + 0.2 * math.sin(t * 6), 0.8) @ RY(0.2), t, BLUSH, 1.0)
    c = cam((0.0, 2.6, 5.8), (0.0, 2.3, -1.0), (0.0, 2.6, 5.0), (0.0, 2.3, -1.0), ease((t - 29.22) / 1.65), fov=52, t=t, shake=0.03)
    return o, c, ENV_GYM, {}

R0 = at('rolled', 30.9); WA2 = at('"watch', R0); ST = at('straight', WA2)
def nood_ball13(t):
    x0, y0, z0 = NB
    if t < ST:
        k = ramp(t, R0, R0 + 0.8); x = x0 + 1.0 * k
        hop = 0.7 * math.sin(math.pi * cl((t - (WA2 + 0.3)) / 0.5))
        return (x, y0, z0), hop, k * 1.0 / 0.58
    k = ramp(t, ST, ST + 0.9); x = x0 + 1.0 + (TRASH[0] - x0 - 1.0) * k; z = z0 + (TRASH[1] - z0) * k
    return (x, y0 + 0.5 * math.sin(math.pi * k) + 0.4 * (k >= 1), z), 0.0, (x - x0) / 0.58

def s13(t):  # Noodle rolled out. "Watch me fly!" Straight into the trash can. 30.87-34.54
    o = []; gym(o, t)
    owners(o, t, faces={'dan': SHOCK})
    milo(o, t, SHOCK if t > ST + 0.8 else HAPPY, pose={'aR': -1.8, 'sR': 0.3} if t > WA2 else None)
    c_, hop, roll = nood_ball13(t)
    inside = t > ST + 0.85
    hit = ST + 0.85
    trashcan(o, TRASH[0], TRASH[1], wob=0.2 * math.sin((t - hit) * 18) * math.exp(-(t - hit) * 3) if inside else 0.0, lid=ramp(t, hit - 0.1, hit + 0.15) * (1 - ramp(t, hit + 0.4, hit + 0.7)))
    if not inside:
        hball(o, c_, t, roll=roll, face=HAMSHOUT if t > WA2 else GRIN, arms=1.0 if t > WA2 else 0.5, hop=hop)
    else:
        stars(o, (TRASH[0], 1.5, TRASH[1]), t)
    if t < ST - 0.05:
        c = cam((NB[0] + 0.6, 1.2, NB[2] + 5.0), (NB[0] + 0.6, 0.9, NB[2]), (NB[0] + 0.8, 1.1, NB[2] + 4.3), (NB[0] + 0.8, 0.9, NB[2]), ease((t - 30.87) / 2.0), fov=44, t=t)
    else:
        c = cam((0.3, 1.6, 8.6), (1.4, 0.9, 3.0), (0.4, 1.6, 8.0), (1.6, 0.9, 3.0), ease((t - ST) / 1.5), fov=44, t=t, shake=0.05 * pulse(t, hit, 0.3))
    return o, c, ENV_GYM, {}

def s14(t):  # The mayor laughed. "A pet that can't fly? Get out!" 34.54-37.19 (LOW ANGLE)
    o = []; gym(o, t)
    la = at('laughed', 34.5); go = at('get', la)
    mayor(o, MAYOR[0], MAYOR[1], t, GRIN if t < go else ANGRY,
          pose={**laugh(t, 0, 1.0 if t < go else 0.0), **({'aR': -1.6, 'sR': 0.2, 'aL': 0.0} if t > go else {'aL': -0.6, 'aR': -0.6})}, yaw=-0.7)
    c = cam((MAYOR[0] - 1.8, 0.5, MAYOR[1] + 5.6), (MAYOR[0], 3.0, MAYOR[1]), (MAYOR[0] - 1.6, 0.45, MAYOR[1] + 5.0), (MAYOR[0], 3.1, MAYOR[1]),
            ease((t - 34.54) / 2.6), fov=52, t=t, roll=-0.05, shake=0.05 * pulse(t, go, 0.3))
    return o, c, ENV_GYM, {}

OPEN = at('opened', 37.2)
def win_k(t):
    w = ramp(t, OPEN, OPEN + 0.6)
    sl = SLAM
    return w * (1 - ramp(t, sl - 0.15, sl)) + ramp(t, BACK_IN, BACK_IN + 1.0) * 0.6

def s15(t):  # Then he opened the big window for his parrot's grand finale. 37.19-40.47
    o = []; gym(o, t, win=win_k(t))
    MX, MZ = 7.4, 0.4
    gf = at('grand', OPEN)
    mayor(o, MX, MZ, t, SMUG if t < gf else GRIN, pose={'aR': -1.6 * ramp(t, OPEN - 0.3, OPEN), 'sR': 0.2, 'aL': -2.5 * ramp(t, gf, gf + 0.3), 'sL': 0.3}, yaw=math.pi / 2 - 1.2, parrot_on=t < gf)
    if t > gf:
        a = (t - gf) * 5
        parrot(o, T(MX - 1.6, 3.4 + 0.3 * math.sin(a * 2), MZ + 1.0 * math.sin(a)) @ RY(-math.pi / 2 + 0.3 * math.sin(a)), t, GRIN, 1.0)
        sparkle(o, (MX - 1.6, 3.6, MZ), t, 6, 0.7)
    c = cam((4.6, 2.3, 6.6), (7.6, 2.3, 0.4), (4.9, 2.3, 6.0), (7.6, 2.4, 0.4), ease((t - 37.19) / 3.2), fov=48, t=t)
    return o, c, ENV_GYM, {}

WH = at('whoosh', 40.4)
def s16(t):  # Whoosh! A giant wind came roaring by. 40.47-42.71
    o = []; gym(o, t, win=1.0)
    k = ramp(t, WH, WH + 0.4)
    streaks(o, t, k)
    crowd(o, t, face=VSHOCK, lean=-k)
    owners(o, t, faces={'dan': VSHOCK, 'zoe': SCARED, 'kid3': SHOCK, 'lil': SCARED}, lean=-k)
    for i, (nm, (x, z)) in enumerate(OWN.items()):
        pet(o, PET[nm], T(x + 0.5 + 0.4 * k * math.sin(t * 9 + i), 2.2 + 0.2 * math.sin(t * 7 + i), z + 0.3) @ RZ(-0.6 * k), t, HAMSHOUT if PET[nm] != 'fish' else HAM)
    mayor(o, 7.4, 0.4, t, VSHOCK, yaw=-math.pi / 2, pose={'lean': -0.2 * k})
    c = cam((-0.5, 2.4, 11.0), (0.5, 2.2, -0.5), (-0.4, 2.4, 10.2), (0.5, 2.2, -0.5), ease((t - 40.47) / 2.2), fov=52, t=t, shake=0.07 * k)
    return o, c, ENV_WIND, {}

BL = at('blown', 42.8); EP_ = at('even', BL); PAR = at('parrot', EP_)
def blow_pos(i, t, t0):
    """pet i blown from its spot to the window and out"""
    nm = list(OWN)[i]; x, z = OWN[nm]
    s = (x + 0.5, 2.2, z + 0.3)
    k = cl((t - t0) / 0.9)
    if k <= 0: return s, 0.0
    pts = [s, (4.0, 3.0, 0.8), (WX - 0.2, 2.2, 0.5), (13.0, 3.0, 0.5)]
    seg = min(2, int(k * 3)); u = k * 3 - seg
    return lerp(pts[seg], pts[seg + 1], ease(u)), k

def s17(t):  # Every flying pet got blown right out the window. Even the parrot. 42.71-46.58
    o = []; gym(o, t, win=1.0)
    streaks(o, t, 1.0)
    crowd(o, t, face=VSHOCK, lean=-1.0)
    owners(o, t, faces={'dan': VSHOCK, 'zoe': SCARED, 'kid3': SHOCK, 'lil': SCARED}, lean=-1.0, look=WIN_C[::2])
    for i, nm in enumerate(OWN):
        p, k = blow_pos(i, t, BL - 0.2 + 0.3 * i)
        if k < 1: pet(o, PET[nm], T(*p) @ RY(t * 6 * k) @ RZ(t * 5 * k), t, HAMSHOUT if PET[nm] != 'fish' else HAM)
    # the mayor holds his hat while the parrot is pulled off his arm
    MX, MZ = 7.0, -0.8
    pk = cl((t - PAR) / 0.8)
    mayor(o, MX, MZ, t, VSHOCK, yaw=-0.3, pose={'aL': -2.8, 'sL': 0.2, 'aR': -1.6 + 0.6 * pk, 'sR': 0.6, 'lean': -0.15}, parrot_on=False)
    if pk < 1:
        pp = lerp((MX + 0.8, 3.2, MZ + 0.4), (13.0, 3.0, 0.5), ease(pk))
        parrot(o, T(*pp) @ RZ(pk * 8), t, HAMSHOUT, 1.0)
    if t < EP_ - 0.05:
        c = cam((-1.0, 5.8, 9.5), (3.8, 2.2, 0.0), (-0.4, 5.6, 8.8), (4.6, 2.2, 0.0), ease((t - 42.71) / 2.4), fov=52, t=t, shake=0.05)
    else:
        c = cam((3.6, 2.4, 5.8), (8.0, 2.6, 0.0), (4.0, 2.4, 5.4), (8.4, 2.6, 0.2), ease((t - EP_) / 1.5), fov=48, t=t, shake=0.05)
    return o, c, ENV_WIND, {}

NOOD18 = at('noodle', 48.0)
def s18(t):  # Only one pet was too heavy to fly away. Noodle. 46.58-49.67
    o = []; gym(o, t, win=1.0)
    streaks(o, t, 1.0, n=28)
    trashcan(o, TRASH[0], TRASH[1], tip=-1.5 * ramp(t, 46.8, 47.1))
    k = ramp(t, 47.0, 47.6)
    bx = TRASH[0] - 1.3 * k
    if t > 47.0:
        hball(o, (bx, 0.58, TRASH[1] + 0.1), t, roll=-bx, face=GRIN if t > NOOD18 else HAM, arms=0.2)
    milo(o, t, SHOCK, pose={'lean': -0.15, 'aL': -1.2, 'aR': -1.4}, yaw=0.6)
    if t < NOOD18 - 0.05:
        c = cam((0.0, 1.4, 9.0), (1.0, 0.9, 2.8), (0.3, 1.3, 8.2), (1.0, 0.9, 2.8), ease((t - 46.58) / 2.0), fov=44, t=t, shake=0.03)
    else:
        sparkle(o, (bx, 0.9, TRASH[1] + 0.1), t, 6, 0.8)
        c = cam((bx, 0.9, TRASH[1] + 3.6), (bx, 0.7, TRASH[1]), (bx, 0.85, TRASH[1] + 3.0), (bx, 0.7, TRASH[1]), ease((t - NOOD18) / 1.0), fov=44, t=t)
    return o, c, ENV_WIND, {}

SLAM = at('shut', 50.0); R19 = at('rolled', 49.6)
BACK_IN = at('floated', SLAM)
def s19(t):  # He rolled across the gym and slammed the window shut. 49.67-52.42
    o = []; gym(o, t, win=1.0 - ramp(t, SLAM - 0.15, SLAM))
    streaks(o, t, 1.0 - ramp(t, SLAM, SLAM + 0.2), n=28)
    k = ramp(t, R19, SLAM - 0.15)
    x = (TRASH[0] - 1.3) + (WX - 0.7 - TRASH[0] + 1.3) * k; z = TRASH[1] + (1.6 - TRASH[1]) * k
    hball(o, (x, 0.58, z), t, roll=x, face=HAMSHOUT, arms=0.2)
    mayor(o, 7.0, -0.8, t, VSHOCK if t < SLAM else SHOCK, yaw=-0.3, pose={'aL': -2.8, 'sL': 0.2}, parrot_on=False)
    if t < SLAM - 0.6:
        c = cam((x - 4.0, 1.2, z + 5.0), (x, 0.7, z), (x - 3.6, 1.1, z + 4.6), (x, 0.7, z), 0.0, fov=46, t=t, shake=0.03)
    else:
        c = cam((5.2, 1.6, 6.0), (WX, 1.6, 0.8), (5.4, 1.6, 5.6), (WX, 1.6, 0.8), ease((t - SLAM + 0.6) / 1.2), fov=48, t=t, shake=0.09 * pulse(t, SLAM, 0.35))
    return o, c, env_mix(ENV_WIND, ENV_GYM, ramp(t, SLAM, SLAM + 0.5)), {'flash': flashk(t, SLAM, 0.25) * 0.3}

def s20(t):  # The wind stopped. Every pet floated back inside, safe. 52.42-55.55
    o = []; gym(o, t, win=win_k(t))
    crowd(o, t, face=HAPPY if t > BACK_IN + 0.8 else SHOCK, look=WIN_C[::2] if t < BACK_IN + 0.8 else None)
    owners(o, t, faces={'dan': GRIN, 'zoe': GIRLLAUGH, 'kid3': GRIN, 'lil': GIRLLAUGH} if t > BACK_IN + 0.8 else {'dan': SHOCK, 'zoe': SCARED, 'kid3': SHOCK, 'lil': SCARED})
    hball(o, (WX - 0.9, 0.58, 1.6), t, face=GRIN)
    for i, nm in enumerate(OWN):
        x, z = OWN[nm]
        k = ramp(t, BACK_IN + 0.15 * i, BACK_IN + 1.6 + 0.15 * i)
        p = lerp((10.5, 3.0 + 0.3 * i, 0.5), (x + 0.5, 2.2, z + 0.3), k)
        if k > 0: pet(o, PET[nm], T(*p) @ RY(-math.pi / 2 * (1 - k)), t, GRIN if k > 0.9 else HAM)
    k = ramp(t, BACK_IN + 0.6, BACK_IN + 2.2)
    parrot(o, T(*lerp((10.5, 3.8, 0.5), (7.0, 3.0, -0.4), k)), t, HAM, 1.0)
    mayor(o, 7.0, -0.8, t, SAD, yaw=-0.3, parrot_on=False)
    if t < BACK_IN - 0.05:
        c = cam((3.0, 2.4, 9.0), (2.0, 2.0, -1.0), (2.8, 2.4, 8.4), (2.0, 2.0, -1.0), ease((t - 52.42) / 1.0), fov=50, t=t)
    else:
        c = cam((1.0, 2.6, 9.6), (4.2, 2.3, 0.0), (0.4, 2.6, 9.2), (2.0, 2.3, 0.0), ease((t - BACK_IN) / 2.5), fov=50, t=t)
    return o, c, ENV_GYM, {}

WON = at('won', 55.6); MASC = at('mascot', WON); SANG = at('sang', MASC)
def s21(t):  # Noodle won the golden bone. The mascot, a giant potato in a fry hat, sang. 55.55-60.48
    if t < MASC - 0.1:
        o = []; gym(o, t, bone_on=False)
        crowd(o, t, cheer=1.0)
        hball(o, (0.0, 0.58, 0.4), t, face=GRIN, arms=1.0)
        bk = ramp(t, WON, WON + 0.5)
        bone(o, T(0.0, 1.45 + 0.3 * bk + 0.05 * math.sin(t * 3), 0.4) @ RZ(0.2 * math.sin(t * 2)), 0.8, 0.6)
        sparkle(o, (0, 1.8, 0.4), t, 8, 0.8)
        mayor(o, 1.5, -0.7, t, SAD, yaw=-0.6, parrot_on=True)
        confetti(o, (0, 6.0, 0.0), t - WON, n=60, seed=3, spread=5)
        c = cam((0.0, 1.6, 5.6), (0.3, 1.4, 0.4), (0.0, 1.5, 4.8), (0.3, 1.4, 0.4), ease((t - 55.55) / 1.4), fov=46, t=t)
        return o, c, ENV_WIN, {}
    o = []; gym(o, t)
    k = ramp(t, MASC, MASC + 1.0)
    sing = ramp(t, SANG, SANG + 0.2)
    potato(o, T(-3.0 + 3.0 * k, 0.15 * abs(math.sin(t * 6)) * (1 - k), 0.2), t, GRIN, sing * (0.5 + 0.5 * math.sin(t * 11)), 0.08 * math.sin(t * 6))
    notes(o, (0.4, 3.0, 0.4), t, [SANG, SANG + 0.25])
    crowd(o, t, face=SHOCK if t < SANG else GRIN, cheer=0.3)
    c = cam((0.4, 1.0, 8.0), (0.0, 2.2, 0.2), (0.4, 0.9, 7.2), (0.0, 2.3, 0.2), ease((t - MASC) / 2.0), fov=50, t=t)
    return o, c, ENV_WIN, {}

def s22(t):  # {papa_fritas} 60.48-63.88 Papa Frita sings, the gym parties, pets loop
    o = []; gym(o, t)
    potato(o, T(0.0, 0.15 * abs(math.sin(t * 6)), -0.2), t, GRIN, 0.5 + 0.5 * math.sin(t * 11), 0.1 * math.sin(t * 6))
    crowd(o, t, cheer=1.0)
    for i, kind in enumerate(('dog', 'cat', 'bunny', 'fish', 'parrot')):
        p, a = loop_pos(i, t, n=5, r=2.6, cy=4.0, cz=0.0)
        pet(o, kind, T(*p) @ RY(-a), t, GRIN)
    hball(o, (-1.6, 0.58 + 0.3 * abs(math.sin(t * 6)), 1.8), t, face=GRIN, arms=1.0)
    bone(o, T(-1.6, 1.55 + 0.3 * abs(math.sin(t * 6)), 1.8), 0.5, 0.5)
    Hd = person(o, 'milo', 'milo', T(1.4, 0, 1.8), dance(t, 0.5, GRIN), t)
    confetti(o, (0, 6.5, 0), t - 60.48, n=70, seed=4, spread=6)
    if t < 62.2:
        c = cam((0.0, 1.0, 9.6), (0.0, 2.6, 0.0), (0.0, 1.0, 8.6), (0.0, 2.6, 0.0), ease((t - 60.48) / 1.7), fov=54, t=t)
    else:
        c = cam((-1.2, 1.4, 6.0), (-1.4, 1.2, 1.8), (-1.0, 1.3, 5.2), (-1.4, 1.2, 1.8), ease((t - 62.2) / 1.7), fov=46, t=t)
    return o, c, ENV_WIN, {'flash': 0.12 * (0.5 + 0.5 * math.sin(t * 12))}

EX23 = at('except', 64.0)
def s23(t):  # Now every pet in town rolls in a ball... except Noodle. 63.88-67.26
    o = []; set_street(o, cars=False)
    if t < EX23 - 0.05:
        for i, kind in enumerate(('dog', 'cat', 'dog', 'cat', 'bunny')):
            x = -3 + ((t - 63.9) * 1.6 + i * 1.5) % 6.5
            z = 2.0 - 1.8 * i
            r = 0.75
            hball(o, (x, r, z), t, roll=x / r, nood=False, r=r)
            if kind == 'dog': dog(o, T(x, 0.12, z) @ RY(math.pi / 2), t, [BROWN, C('#EFEFEF')][i % 2], GRIN, 1.0, fly=False)
            elif kind == 'cat': cat(o, T(x, 0.12, z) @ RY(math.pi / 2), t, [GRAYC, C('#FF9A3C')][i % 2], GRIN, fly=False)
            else: bunny(o, T(x, 0.08, z) @ RY(math.pi / 2) @ S(0.8), t, GRIN, 0.0, 0.6)
        person(o, 'mail', 'mail', T(-2.6, 0, 3.4) @ RY(0.5), {**idle(t), 'face': HAPPY}, t)
        c = cam((0.0, 1.6, 9.0), (0.0, 1.0, 0.0), (0.0, 1.5, 8.2), (0.0, 1.0, 0.0), ease((t - 63.88) / 1.9), fov=48, t=t)
        return o, c, ENV_DAY, {}
    o = []; set_bedroom(o)
    noodle(o, T(-2.6, 1.08 + 0.3 * abs(math.sin(t * 5)), -0.9) @ RY(0.3), {'face': HAMSHOUT, 'arms': 0.5 + 0.5 * math.sin(t * 18)}, t=t)
    c = cam((-1.6, 1.8, 3.4), (-2.6, 1.4, -0.9), (-1.8, 1.7, 2.8), (-2.6, 1.4, -0.9), ease((t - EX23) / 1.3), fov=44, t=t)
    return o, c, ENV_BED, {}

WA3 = at('"watch', 67.3); FL3 = at('fly', WA3)
def s24(t):  # He's on my bed, flapping. "Watch me fly!" 67.26-69.73
    o = []; set_bedroom(o)
    hop = 0.9 * math.sin(math.pi * cl((t - FL3) / 0.55))
    noodle(o, T(-2.6, 1.08 + hop + 0.2 * abs(math.sin(t * 5)) * (t < FL3), -0.9) @ RY(0.4),
           {'face': HAMSHOUT if t > WA3 - 0.1 else HAM, 'arms': 0.5 + 0.5 * math.sin(t * 20)}, t=t)
    wings(o, T(-2.6, 1.6 + hop, -1.0), t, 0.18, 24, C('#FFFFFF'))
    person(o, 'milo', 'milo', T(-0.6, 0, 0.6) @ RY(-0.9), {**idle(t), 'face': GRIN if t > FL3 else HAPPY, **laugh(t, 0, 1.0 if t > FL3 + 0.4 else 0)}, t)
    if t < WA3 - 0.05:
        c = cam((0.6, 2.4, 6.0), (-1.6, 1.4, -0.6), (0.4, 2.3, 5.4), (-1.6, 1.4, -0.6), ease((t - 67.26) / 1.2), fov=46, t=t)
    else:
        c = cam((-2.0, 1.2, 3.0), (-2.6, 1.7, -0.9), (-2.1, 1.1, 2.6), (-2.6, 1.9, -0.9), ease((t - WA3) / 1.6), fov=50, t=t)
    return o, c, ENV_BED, {}

def s25(t):  # What can your pet do? 69.73-71.31
    o = []; set_bedroom(o)
    Hd = person(o, 'milo', 'milo', T(0.4, 0, 0.6) @ RY(-0.1), {**idle(t), 'face': HAPPY, 'aR': -1.2, 'sR': 0.3}, t)
    noodle(o, Hd @ T(0, 0.5, 0) @ S(0.55), {'face': GRIN, 'arms': 1.0}, t=t)
    c = cam((0.4, 2.3, 6.6), (0.4, 2.2, 0.6), (0.4, 2.3, 5.8), (0.4, 2.2, 0.6), ease((t - 69.73) / 1.6), fov=42, t=t)
    return o, c, ENV_BED, {}

def s26(t):  # end card 71.31-74.61: the gym party
    o = []; gym(o, t)
    potato(o, T(-2.4, 0.15 * abs(math.sin(t * 6)), -1.0), t, GRIN, 0.5 + 0.5 * math.sin(t * 11), 0.1 * math.sin(t * 6))
    crowd(o, t, cheer=1.0)
    for i, kind in enumerate(('dog', 'cat', 'bunny', 'fish', 'parrot')):
        p, a = loop_pos(i, t, n=5, r=2.6, cy=4.2, cz=0.0)
        pet(o, kind, T(*p) @ RY(-a), t, GRIN)
    person(o, 'milo', 'milo', T(0.6, 0, 2.0), dance(t, 0.5, GRIN), t)
    hball(o, (-0.6, 0.58 + 0.3 * abs(math.sin(t * 6)), 2.3), t, face=GRIN, arms=1.0)
    confetti(o, (0, 6.5, 0), t - 71.31, n=70, seed=4, spread=6)
    c = cam((0, 3.8, 12.0), (0, 2.4, 0.0), (0, 3.6, 11.0), (0, 2.4, 0.0), ease((t - 71.31) / 3.3), fov=48, t=t)
    return o, c, ENV_WIN, {}

B = [0.0, 3.07, 6.07, 7.75, 9.23, 11.15, 13.81, 15.9, 19.33, 22.16, 25.25, 29.22, 30.87, 34.54, 37.19, 40.47, 42.71, 46.58,
     49.67, 52.42, 55.55, 60.48, 63.88, 67.26, 69.73, 71.31, 74.61]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23,
       s24, s25, s26]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 74.61
CATCHPHRASE = ['"Watch', 'me', 'fly!"']
BIG_PHRASES = [['What', 'can', 'your', 'pet', 'do?']]
EPISODE = 16
