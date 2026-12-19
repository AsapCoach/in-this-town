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


# =====================================================================================
# Episode 11: "In this town, snow tastes like whatever you're thinking about."
# Shape: no villain, new setting (Sled Hill on a snow day). The problem is Milo's own worry: his math-test
# thoughts turn the whole hill's snow gray; trying to think of nothing stops the snow (school tomorrow);
# Noodle's "Papa frita!" makes him think of fries -> golden fry snow -> school closed, the town copies him.

FUR = C('#E9A458'); CREAM = C('#FFF1D6')
SNOW = C('#F4F8FF'); GRAYS = C('#8C8F98'); GOLD = C('#F5C242'); RED = C('#E23B3B'); YEL = C('#FFC21A')
INK = C('#1E1E22'); WHITE = C('#FFFFFF')
ENV_SNOW = env_mix(ENV_DAY, ENV_GLOOM, 0.2)
ENV_GRAY = env_mix(ENV_DAY, ENV_GLOOM, 0.75)
ENV_FRY = env_mix(ENV_DAY, ENV_GOLD, 0.55)

CHARS['grandma'] = dict(CHARS['teacher'], shirt=C('#C25BA0'), hair=C('#EDEDED'), face=HAPPY, scale=1.0)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#FFFFFF'), pants=C('#7A7A88'))

FLAV = {'straw': C('#FF8FB8'), 'cocoa': C('#8A5233'), 'bun': C('#E3B279'), 'seed': C('#4A4A50'),
        'test': GRAYS, 'fries': GOLD, 'none': SNOW, 'snow': SNOW}

def mixc(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))

def hill_y(x, z):
    v = 1 - (x / 30.0) ** 2 - ((z + 26.0) / 18.0) ** 2
    return -10 + 16 * math.sqrt(v) if v > 0 else -99

def pine(o, x, z, s=1.0, snowcol=None, y=None):
    y = max(0.0, hill_y(x, z)) if y is None else y
    sc = snowcol or SNOW
    cyl(o, T(x, y + 0.4 * s, z) @ S(0.22 * s, 0.4 * s, 0.22 * s), C('#6B4226'), 0.2)
    for i, (h, r) in enumerate(((1.2, 1.3), (2.1, 1.0), (2.9, 0.7))):
        cone(o, T(x, y + h * s, z) @ S(r * s, 0.95 * s, r * s), C('#2E7D4A'), 0.3)
        cone(o, T(x, y + (h + 0.45) * s, z) @ S(r * 0.55 * s, 0.5 * s, r * 0.55 * s), sc, 0.3)

def hill(o, gold=0.0, gray=0.0, trees=True):
    col = mixc(mixc(SNOW, GRAYS, gray), GOLD, gold)
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), col, gloss=0.25)
    sph(o, T(0, -10, -26) @ S(30, 16, 18), col, 0.25)
    if trees:
        for i, (x, z, s) in enumerate([(-9, -4, 1.3), (9.5, -5, 1.4), (-12, -12, 1.5), (12, -13, 1.3), (-6.5, -16, 1.2),
                                       (7, -18, 1.3), (-15, 2, 1.4), (15, 1, 1.5), (-3, -22, 1.1), (3.5, -24, 1.2)]):
            pine(o, x, z, s, col)
    # little cabin on the left
    box(o, T(-13, 1.3, -7), 1.6, 1.3, 1.4, C('#B5462E'), 0.05, 0.3)
    box(o, T(-13, 2.9, -7) @ RZ(0.0), 1.9, 0.35, 1.7, col, 0.15, 0.3)
    box(o, T(-13, 1.6, -5.58), 0.45, 0.4, 0.04, C('#FFD66B'), 0.02, 0.6, emis=0.6)

def school(o, M, closed=0.0, fry=0.0):
    box(o, M @ T(0, 2.4, 0), 4.5, 2.4, 2.5, C('#E8A25A'), 0.06, 0.3)
    box(o, M @ T(0, 4.95, 0), 4.7, 0.15, 2.7, C('#8E3B2E'), 0.05, 0.4)
    box(o, M @ T(0, 4.2, 2.52), 1.6, 0.35, 0.04, WHITE, 0.03, 0.3)
    for i in range(6): box(o, M @ T(-1.2 + i * 0.48, 4.2, 2.57), 0.14, 0.18, 0.01, C('#2A3A7A'), 0.01, 0.3, shadow=False)
    for row in (1.3, 3.2):
        for x in (-3.2, -1.6, 1.6, 3.2):
            box(o, M @ T(x, row, 2.52), 0.55, 0.5, 0.04, C('#9FD8FF'), 0.02, 0.9, emis=0.2)
    box(o, M @ T(0, 1.0, 2.53), 0.7, 1.0, 0.05, C('#B5462E'), 0.04, 0.5)
    cyl(o, M @ T(0, 5.9, 0) @ S(0.05, 0.9, 0.05), C('#CCCCCC'), 0.6)
    box(o, M @ T(0.45, 6.5, 0), 0.4, 0.25, 0.02, RED, 0.02, 0.4)
    if closed > 0:   # big red X board over the door
        k = back(closed)
        for a in (0.7, -0.7):
            box(o, M @ T(0, 1.1, 2.62) @ RZ(a) @ S(k), 0.95, 0.12, 0.03, RED, 0.03, 0.5)
    if fry > 0:
        frypile(o, M @ T(0, 0, 3.4), 3.0 * fry, 1.2 * fry, 40, 7)

def fry(o, M, col=None):
    box(o, M, 0.035, 0.2, 0.035, col or GOLD, 0.02, 0.5)

def frypile(o, M, w, h, n=30, seed=1):
    rnd = random.Random(seed)
    if h > 0.05: sph(o, M @ S(w, h, w * 0.5), GOLD, 0.4)
    for i in range(n):
        x = rnd.uniform(-0.9, 0.9) * w; z = rnd.uniform(-0.5, 0.5) * w * 0.5
        y = h * math.sqrt(max(0.0, 1 - (x / w) ** 2 - (z / (w * 0.5)) ** 2))
        fry(o, M @ T(x, y, z) @ RZ(rnd.uniform(-1.2, 1.2)) @ RX(rnd.uniform(-0.8, 0.8)))

def fall(o, t, kind, cx, cz, w=10.0, d=8.0, top=8.0, n=60, seed=5, sp=0.32, floor=0.0, start=None, stop=None):
    """falling flakes / fries / seeds over an area. start: time the first flakes leave the top; stop: last ones leave"""
    rnd = random.Random(seed)
    col = FLAV.get(kind, SNOW)
    h = top - floor
    for i in range(n):
        x = cx + (rnd.random() - 0.5) * w; z = cz + (rnd.random() - 0.5) * d
        ph = rnd.random(); spin = rnd.random() * 6.28
        u = t * sp + ph
        if start is not None and u < start * sp + 1.0 and (u - start * sp) < 0: continue
        if start is not None and t < start + (1 - ph) / sp and (t - start) * sp < (u % 1.0) and False: pass
        uu = u % 1.0
        born = t - uu / sp            # time this flake left the top
        if start is not None and born < start: continue
        if stop is not None and born > stop: continue
        y = top - uu * h
        x += 0.15 * math.sin(t * 1.7 + i)
        if kind == 'fries':
            fry(o, T(x, y, z) @ RZ(spin + t * 3) @ RX(spin * 0.7 + t * 2))
        elif kind == 'seed':
            M = T(x, y, z) @ RZ(spin + t * 2) @ S(0.05, 0.09, 0.035)
            sph(o, M, col, 0.5, shadow=False)
        elif kind == 'test' and i % 7 == 0:   # an old pencil now and then
            M = T(x, y, z) @ RZ(spin + t * 2.5)
            box(o, M, 0.035, 0.2, 0.035, YEL, 0.02, 0.4, shadow=False)
            sph(o, M @ T(0, 0.22, 0) @ S(0.04), C('#FF8FA8'), 0.3, shadow=False)
        else:
            sph(o, T(x, y, z) @ S(0.065), col, 0.25, 0.25 if kind in ('snow', 'none') else 0.05, shadow=False)

def head_snow(o, head, t, kind, seed=0, n=16, r=0.75, floor=0.0, start=None, stop=None):
    fall(o, t, kind, head[0], head[2], 2 * r, 1.4 * r, head[1] + 1.5, n, seed, 0.55, floor, start, stop)

def bubble(o, head, icon, k=1.0, side=1.0, t=0.0, s=1.0):
    """thought bubble above a head with a picture inside. k = pop-in 0..1"""
    if k <= 0.01: return
    s *= k
    bx, by, bz = head[0] + 0.75 * side * s, head[1] + 1.35 * s, head[2]
    for j, f in enumerate((0.25, 0.5)):
        sph(o, T(head[0] + (0.2 + 0.5 * f) * side * s, head[1] + 0.45 * s + 0.5 * f * s, bz) @ S((0.07 + 0.07 * j) * s), WHITE, 0.3, 0.15, shadow=False)
    for dx, dy, r in ((0, 0, 0.55), (-0.42, -0.06, 0.4), (0.42, -0.04, 0.42), (0.18, 0.3, 0.38), (-0.22, 0.26, 0.36)):
        sph(o, T(bx + dx * s, by + dy * s, bz - 0.1) @ S(r * s, r * 0.85 * s, 0.28 * s), WHITE, 0.3, 0.2, shadow=False)
    M = T(bx, by + 0.03 * s, bz + 0.3 * s) @ S(s) @ RZ(0.08 * math.sin(t * 3))
    if icon == 'straw':
        sph(o, M @ S(0.24, 0.28, 0.2), C('#E8283C'), 0.6, 0.1, shadow=False)
        cone(o, M @ T(0, 0.27, 0) @ RX(math.pi) @ S(0.16, 0.08, 0.16), C('#2E9E4A'), 0.4, shadow=False)
        for a in range(5): sph(o, M @ T(0.12 * math.cos(a * 1.3), 0.12 * math.sin(a * 2.1), 0.19) @ S(0.02), YEL, 0.5, shadow=False)
    elif icon == 'cocoa':
        cyl(o, M @ S(0.2, 0.22, 0.2), C('#E8F0FF'), 0.5, shadow=False)
        cyl(o, M @ T(0, 0.21, 0) @ S(0.17, 0.02, 0.17), C('#7A4524'), 0.5, shadow=False)
        tor(o, M @ T(0.24, 0.0, 0) @ RX(math.pi / 2) @ S(0.1, 0.1, 0.1), C('#E8F0FF'), 0.5)
        for j in range(3): sph(o, M @ T(-0.06 + 0.06 * j, 0.32 + 0.08 * math.sin(t * 4 + j), 0) @ S(0.03), WHITE, 0.2, 0.3, shadow=False)
    elif icon == 'bun':
        tor(o, M @ RX(math.pi / 2) @ S(0.22, 0.22, 0.22), C('#D99A55'), 0.5)
        sph(o, M @ S(0.12, 0.12, 0.08), C('#B5763A'), 0.4, shadow=False)
        sph(o, M @ T(0.05, 0.08, 0.1) @ S(0.14, 0.05, 0.05), WHITE, 0.5, shadow=False)
    elif icon == 'seed':
        for j, (x, y, a) in enumerate(((-0.15, 0.0, 0.4), (0.12, 0.05, -0.3), (0.0, -0.12, 1.4))):
            Q = M @ T(x, y, 0) @ RZ(a)
            sph(o, Q @ S(0.07, 0.15, 0.05), C('#3A3A40'), 0.5, shadow=False)
            box(o, Q @ T(0, 0, 0.045), 0.012, 0.11, 0.008, C('#EDEDED'), 0.005, 0.3, shadow=False)
    elif icon == 'test':
        box(o, M, 0.26, 0.32, 0.015, WHITE, 0.01, 0.2, shadow=False)
        for j in range(4): box(o, M @ T(-0.04, 0.2 - j * 0.12, 0.02), 0.16, 0.012, 0.005, C('#7A7F8C'), 0.004, 0.2, shadow=False)
        for a in (0.7, -0.7): box(o, M @ T(0.12, -0.2, 0.03) @ RZ(a), 0.09, 0.018, 0.005, RED, 0.004, 0.3, shadow=False)
        box(o, M @ T(0.18, 0.22, 0.03), 0.05, 0.05, 0.005, RED, 0.004, 0.3, shadow=False)
    elif icon == 'fries':
        box(o, M @ T(0, -0.1, 0), 0.18, 0.16, 0.08, RED, 0.03, 0.5)
        for j in range(6): box(o, M @ T(-0.13 + j * 0.052, 0.1 + 0.04 * (j % 2), 0) @ RZ(0.1 * (j - 2.5)), 0.022, 0.16, 0.022, GOLD, 0.01, 0.5, shadow=False)
        sph(o, M @ T(0, -0.1, 0.085) @ S(0.06, 0.06, 0.01), YEL, 0.4, shadow=False)

def snowman(o, M, s=1.0, mood=1.0, col=None, fry_man=False, hat=True):
    M = M @ S(s); col = col or SNOW
    if fry_man: col = GOLD
    sph(o, M @ T(0, 0.7, 0) @ S(0.8), col, 0.3)
    sph(o, M @ T(0, 1.75, 0) @ S(0.58), col, 0.3)
    sph(o, M @ T(0, 2.55, 0) @ S(0.42), col, 0.3)
    if fry_man:
        rnd = random.Random(int(s * 100))
        for i in range(26):
            a = rnd.random() * 6.28; ly, rr = [(0.7, 0.8), (1.75, 0.58), (2.55, 0.42)][i % 3]
            fry(o, M @ T(math.sin(a) * rr * 0.92, ly + rnd.uniform(-0.3, 0.3) * rr, math.cos(a) * rr * 0.92) @ RY(a) @ RX(1.2) @ RZ(rnd.uniform(-0.6, 0.6)))
    for sx in (-1, 1): sph(o, M @ T(sx * 0.14, 2.65, 0.36) @ S(0.06), INK, 0.5)
    cone(o, M @ T(0, 2.55, 0.55) @ RX(math.pi / 2) @ S(0.08, 0.3, 0.08), C('#FF8A1F'), 0.4)
    for i in range(5):   # coal mouth: smile (mood 1) or frown (mood -1)
        x = (i - 2) * 0.075; y = 2.38 + mood * 0.025 * (i - 2) ** 2 - 0.05 * (mood < 0)
        sph(o, M @ T(x, y, 0.37) @ S(0.03), INK, 0.5)
    box(o, M @ T(0, 2.2, 0), 0.5, 0.08, 0.5, RED, 0.06, 0.3)
    if hat:
        cyl(o, M @ T(0, 2.95, 0) @ S(0.42, 0.03, 0.42), INK, 0.6)
        cyl(o, M @ T(0, 3.2, 0) @ S(0.28, 0.25, 0.28), INK, 0.6)

def sled(o, M, col=None):
    col = col or RED
    box(o, M @ T(0, 0.22, 0), 0.45, 0.05, 0.9, col, 0.05, 0.7)
    for s in (-1, 1):
        box(o, M @ T(s * 0.38, 0.08, 0), 0.03, 0.06, 0.95, C('#C9CED8'), 0.02, 0.9)
        box(o, M @ T(s * 0.38, 0.16, 0.95) @ RX(0.8), 0.03, 0.1, 0.03, C('#C9CED8'), 0.02, 0.9)

def chef_hat(o, Hd):
    cyl(o, Hd @ T(0, 0.48, 0) @ S(0.34, 0.16, 0.34), WHITE, 0.3)
    sph(o, Hd @ T(0, 0.72, 0) @ S(0.44, 0.24, 0.44), WHITE, 0.3)

def mug(o, M, fill=None):
    cyl(o, M @ S(0.12, 0.14, 0.12), C('#E8283C'), 0.5)
    cyl(o, M @ T(0, 0.135, 0) @ S(0.1, 0.01, 0.1), fill or C('#7A4524'), 0.4)
    tor(o, M @ T(0.14, 0, 0) @ RX(math.pi / 2) @ S(0.06, 0.06, 0.06), C('#E8283C'), 0.5)

def head_of(root_xyz, name='milo'):
    sc = CHARS[name].get('scale', 1.0)
    x, y, z = root_xyz
    return (x, y + 2.62 * sc, z)

def milo(o, root, pose, t, nood=True, nface=HAM, narms=0.3, nb=0.0, nsq=1.0, on_head=False):
    Hd = person(o, 'milo', 'milo', root, pose, t)
    if nood:
        if on_head: R = root @ T(0.0, 2.66 + pose.get('bounce', 0.0) + nb, 0.0) @ S(0.56)
        else: R = root @ T(0.68, 1.86 + pose.get('bounce', 0.0) + nb, -0.02) @ S(0.56)
        noodle(o, R, {'face': nface, 'arms': narms, 'squash': nsq}, t=t)
    return Hd

def laugh(t, ph=0.0):
    return dict(bounce=abs(math.sin(t * 9 + ph)) * 0.08, nod=-0.15 + 0.1 * math.sin(t * 18 + ph))

CROWD = [('kid1', -3.2, -0.6, 'straw'), ('kid2', -1.4, -2.0, 'bun'), ('friend', 1.6, -1.6, 'cocoa'), ('kid3', 3.4, -0.4, 'straw'),
         ('girl', -4.6, -3.4, 'cocoa'), ('adult2', 4.8, -3.2, 'bun')]

def crowd(o, t, icons=None, faces=None, gray=0.0, snow=True, bob=0.0, turn=0.0, kk=1.0, seeds=0, start=None, stop=None, yaw_to=None):
    for i, (nm, x, z, ic) in enumerate(CROWD):
        icn = icons[i] if icons else ic
        fc = faces[i] if faces else GRIN
        b = abs(math.sin(t * 7 + i)) * bob
        y = 0.0
        pose = {**idle(t, i), 'face': fc, 'bounce': b}
        if yaw_to is not None: pose['yaw'] = turn * (0.9 if x < yaw_to else -0.9)
        person(o, nm, nm, T(x, y, z), pose, t)
        hd = head_of((x, y, z), nm)
        if kk > 0: bubble(o, hd, icn, kk, 1 if x < 0 else -1, t, 0.8)
        if snow: head_snow(o, hd, t, 'test' if gray > 0.5 else icn, seeds + i, 12, 0.7, 0.0, start, stop)

# ---------------------------------------------------------------- scenes
def s01(t):  # In this town, snow tastes like whatever you're thinking about. 0-3.15
    o = []; hill(o)
    fall(o, t, 'snow', 0, -6, 24, 20, 10, 50, 1)
    cast = [('kid1', -1.7, 1.4, 'straw'), ('grandma', 0.2, 0.2, 'cocoa'), ('kid3', 2.0, 1.6, 'seed')]
    for i, (nm, x, z, ic) in enumerate(cast):
        Hd = person(o, nm, nm, T(x, 0, z) @ RY(-0.2 * (x / 2)), {**idle(t, i), 'face': GRIN, 'nod': -0.35}, t)
        hd = head_of((x, 0, z), nm)
        bubble(o, hd, ic, back((t - 0.6 - 0.35 * i) / 0.35) if t > 0.6 + 0.35 * i else 0, 1 if i < 2 else -1, t, 0.8)
        head_snow(o, hd, t + 3, 'straw' if ic == 'straw' else ic, 10 + i, 16, 0.6)
    c = cam((0.2, 3.2, 12.5), (0.2, 2.1, 0.5), (0.2, 3.0, 10.4), (0.2, 2.0, 0.8), ease(t / 3.1), fov=44, t=t)
    return o, c, ENV_SNOW, {}

def s02(t):  # Think strawberry... and pink snow lands right on your tongue. 3.15-6.52
    o = []; hill(o)
    fall(o, t, 'snow', 0, -6, 24, 20, 10, 40, 2)
    x, z = 0.0, 2.6
    lick = t > 5.6
    person(o, 'kid2', 'kid2', T(x, 0, z), {**idle(t), 'face': SHOCK if 5.0 < t < 5.95 else GRIN, 'nod': -0.5 * ramp(t, 4.6, 5.0),
                                       'squash': 1 + 0.05 * pulse(t, 5.99, 0.3)}, t)
    hd = head_of((x, 0, z), 'kid2')
    bubble(o, hd, 'straw', back((t - 3.45) / 0.35) if t > 3.45 else 0, 1, t, 0.85)
    head_snow(o, hd, t - 4.5, 'straw', 21, 22, 0.8, 0.0, start=0.0)
    if lick:
        sparkle(o, (x, hd[1] - 0.1, z + 0.4), t, 6, 0.6, C('#FF8FB8'), 0.06)
    c = cam((0.4, 2.4, 10.5), (0.1, 2.0, z), (0.2, 2.3, 8.8), (0.0, 1.9, z), ease((t - 3.15) / 3.3), fov=42, t=t)
    return o, c, ENV_SNOW, {}

def s03(t):  # whole town climbs Sled Hill and thinks really hard. 6.52-10.78
    o = []; hill(o)
    fall(o, t, 'snow', 0, -12, 30, 28, 14, 70, 3)
    u = t - 6.52
    rnd = random.Random(7)
    names = ['kid1', 'kid2', 'kid3', 'friend', 'girl', 'adult1', 'adult2', 'grandma']
    icons = ['straw', 'bun', 'cocoa', 'straw', 'seed', 'bun', 'cocoa', 'cocoa']
    for i, nm in enumerate(names):
        x = -5 + i * 1.45 + rnd.uniform(-0.3, 0.3)
        z = -11.0 - 3.0 * (u / 4.2) - (i % 3) * 1.4
        y = max(0.0, hill_y(x, z))
        th = t > 9.53 + 0.05 * i
        person(o, nm, nm, T(x, y, z) @ RY(math.pi * (0 if th else 1)), {**(idle(t, i) if th else walk(t + i, 6, 0.5)), 'face': DETER if th else GRIN, 'lean': 0.25 * (not th)}, t)
        if not th: sled(o, T(x, y, z + 0.9) @ RY(math.pi) @ S(0.6), [RED, C('#4F8BFF'), YEL, C('#3BCEAC')][i % 4])
        hd = head_of((x, y, z), nm)
        bubble(o, hd, icons[i], back((t - 9.53 - 0.05 * i) / 0.35) if th else 0, 1 if i % 2 else -1, t, 0.9)
    c = cam((0.0, 3.5, 2.0), (0.0, 3.5, -12.0), (0.0, 8.0, 3.5), (0.0, 5.5, -14.0), ease(u / 4.2), fov=46, t=t)
    return o, c, ENV_SNOW, {}

def s04(t):  # Grandma thinks hot cocoa. The baker thinks cinnamon buns. 10.78-14.12
    o = []; hill(o)
    fall(o, t, 'snow', 0, -6, 24, 20, 10, 40, 4)
    gx, bx = -2.2, 2.2
    Hd = person(o, 'grandma', 'grandma', T(gx, 0, 1.0) @ RY(0.2), {**idle(t), 'face': GRIN, 'nod': -0.3 * (t > 11.9), 'aR': -0.9, 'sR': 0.2}, t)
    mug(o, T(gx + 0.35, 1.05, 1.5))
    hd = head_of((gx, 0, 1.0), 'grandma')
    bubble(o, hd, 'cocoa', back((t - 11.0) / 0.35) if t > 11.0 else 0, 1, t, 0.85)
    head_snow(o, hd, t - 11.5, 'cocoa', 31, 18, 0.7, start=0.0)
    Hb = person(o, 'baker', 'baker', T(bx, 0, 1.0) @ RY(-0.2), {**idle(t, 1), 'face': GRIN, 'nod': -0.3 * (t > 13.2)}, t)
    chef_hat(o, Hb)
    hb = head_of((bx, 0, 1.0), 'baker')
    bubble(o, (hb[0], hb[1] + 0.35, hb[2]), 'bun', back((t - 12.5) / 0.35) if t > 12.5 else 0, -1, t, 0.85)
    head_snow(o, (hb[0], hb[1] + 0.4, hb[2]), t - 12.9, 'bun', 32, 18, 0.7, start=0.0)
    k = ramp(t, 12.1, 12.6)
    x = gx + (bx - gx) * k
    c = cam((x, 2.7, 9.2), (x, 2.1, 1.0), (x, 2.6, 8.4), (x, 2.0, 1.0), ease((t - 10.78) / 3.3), fov=42, t=t)
    return o, c, ENV_SNOW, {}

NOMS1 = (17.08, 17.40, 17.72)
def s05(t):  # My hamster Noodle only thinks sunflower seeds. Nom, nom, nom! 14.12-18.24
    o = []; hill(o)
    fall(o, t, 'snow', 0, -6, 24, 20, 10, 40, 5)
    hp = sum(pulse(t, a, 0.3) for a in NOMS1)
    R = T(0, 0, 2.6)
    milo(o, R, {**idle(t), 'face': HAPPY, 'yaw': 0.3}, t, nface=HAMSHOUT if hp > 0.1 else HAM, narms=1.0 if t > 16.9 else 0.3, nb=0.12 * hp, nsq=1 + 0.12 * hp)
    nh = (0.68, 2.3, 2.58)
    bubble(o, nh, 'seed', back((t - 15.2) / 0.35) if t > 15.2 else 0, 1, t, 0.7)
    fall(o, t, 'seed', 0.7, 2.6, 1.6, 1.0, 4.2, 22, 41, 0.5, 0.0, start=16.0)
    c = cam((1.2, 2.5, 9.6), (0.5, 2.0, 2.6), (0.9, 2.4, 8.4), (0.6, 1.95, 2.6), ease((t - 14.12) / 4.0), fov=42, t=t, shake=0.03 * hp)
    return o, c, ENV_SNOW, {}

def s06(t):  # But this year, I had a giant math test on Monday. 18.24-21.10
    o = []; hill(o)
    fall(o, t, 'snow', 0, -6, 24, 20, 10, 40, 6)
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': SCARED if t > 19.8 else HAPPY, 'squash': 1 - 0.04 * pulse(t, 19.85, 0.3)}, t, nface=HAM)
    hd = head_of((0, 0, 2.6))
    bubble(o, hd, 'test', back((t - 19.8) / 0.4) if t > 19.8 else 0, -1, t, 1.0 + 0.25 * ramp(t, 19.9, 20.5))
    c = cam((0.0, 2.6, 9.4), (0.0, 2.1, 2.6), (0.0, 2.6, 8.6), (-0.2, 2.1, 2.6), ease((t - 18.24) / 2.9), fov=42, t=t)
    return o, c, ENV_SNOW, {}

def s07(t):  # And I could not stop thinking about it. 21.10-23.04
    o = []; hill(o)
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': SCARED, 'squash': 1 + 0.015 * math.sin(t * 40)}, t, nface=SHOCK)
    hd = head_of((0, 0, 2.6))
    n = 1 + int(ramp(t, 21.4, 22.8) * 3.99)
    for j in range(n):
        a = j * 1.9
        bubble(o, (hd[0] + (0.0 if j == 0 else 0.9 * math.cos(a)), hd[1] + (0 if j == 0 else 0.6 + 0.3 * j), hd[2]), 'test',
               back((t - 21.4 - 0.35 * j) / 0.3) if j else 1.0, -1 if j % 2 == 0 else 1, t + j, 1.25 - 0.15 * j)
    c = cam((0.0, 2.6, 9.6), (0.0, 2.1, 2.6), (0.0, 3.0, 11.0), (0.0, 2.4, 2.6), ease((t - 21.1) / 1.9), fov=44, t=t, roll=0.04 * math.sin(t * 2))
    return o, c, env_mix(ENV_SNOW, ENV_GLOOM, 0.3), {}

def s08(t):  # My snow came down gray... and tasted like old pencils. 23.04-26.33
    o = []; hill(o, gray=0.15)
    lick = t > 25.0
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': SAD if lick else SCARED, 'nod': -0.45 * ramp(t, 24.6, 25.0) + 0.45 * ramp(t, 25.7, 26.0),
                            'squash': 1 - 0.05 * pulse(t, 25.95, 0.3), 'tilt': 0.1 * math.sin(t * 30) * (t > 25.9)}, t, nface=SAD if lick else HAM)
    hd = head_of((0, 0, 2.6))
    bubble(o, hd, 'test', 1.0, -1, t, 0.9)
    head_snow(o, hd, t - 23.4, 'test', 51, 26, 0.9, start=0.0)
    c = cam((0.3, 2.5, 10.0), (0.0, 2.0, 2.6), (0.2, 2.4, 8.8), (0.0, 1.95, 2.6), ease((t - 23.04) / 3.3), fov=42, t=t)
    return o, c, env_mix(ENV_SNOW, ENV_GLOOM, 0.45), {}

def gray_cloud(o, p, s):
    for dx, dy, dz, r in ((0, 0, 0, 0.62), (-0.55, -0.1, 0.05, 0.46), (0.55, -0.08, 0, 0.5), (0.22, 0.28, -0.05, 0.44), (-0.25, 0.22, 0.1, 0.4)):
        sph(o, T(p[0] + dx * s, p[1] + dy * s, p[2] + dz * s) @ S(r * s, r * s * 0.8, r * s), C('#7E828E'), 0.2, shadow=False)

def s09(t):  # Then it got worse. My gray snow started to spread. 26.57-29.40
    o = []; hill(o, gray=0.15 + 0.35 * ramp(t, 27.6, 29.2))
    u = t - 26.57
    k = 0.6 + 5.0 * ramp(t, 27.5, 29.2)
    gray_cloud(o, (0, 4.2 + 2.5 * ramp(t, 27.5, 29.2), 0.5), k)
    fall(o, t, 'test', 0, 0.5, 1.2 * k + 1, 0.9 * k + 1, 4.2 + 2.5 * ramp(t, 27.5, 29.2), int(20 + 25 * k), 61, 0.5)
    milo(o, T(0, 0, 0.5), {**idle(t), 'face': SCARED, 'aL': -0.3, 'aR': -0.3}, t, nface=SHOCK)
    crowd(o, t, faces=[GRIN] * 6, snow=False, kk=0.0)
    c = cam((0.0, 3.0, 9.5), (0.0, 2.8, 0.0), (0.0, 7.0, 15.0), (0.0, 4.0, -1.0), ease(u / 2.8), fov=48, t=t)
    return o, c, ENV_GRAY, {}

def s10(t):  # It fell on the sleds. On the snowmen. Right into Grandma's cocoa. 29.40-33.25
    o = []; hill(o, gray=0.6)
    if t < 30.68:     # sleds turn gray
        for i, x in enumerate((-1.4, 0.0, 1.4)):
            k = ramp(t, 29.9 + 0.12 * i, 30.4 + 0.12 * i)
            sled(o, T(x, 0, 1.5) @ RY(0.2 * (i - 1)), mixc([RED, C('#4F8BFF'), YEL][i], GRAYS, k))
        fall(o, t, 'test', 0, 1.5, 5, 3, 5, 40, 71, 0.5)
        c = cam((0.0, 2.6, 6.5), (0.0, 0.3, 1.5), (0.0, 2.3, 5.8), (0.0, 0.3, 1.5), ease((t - 29.4) / 1.3), fov=44, t=t)
    elif t < 31.5:    # snowman frowns
        snowman(o, T(0, 0, 1.0), 1.0, mood=1.0 if t < 31.14 else -1.0, col=mixc(SNOW, GRAYS, ramp(t, 30.9, 31.2)))
        fall(o, t, 'test', 0, 1.0, 5, 3, 6, 40, 72, 0.5)
        c = cam((0.0, 2.4, 8.4), (0.0, 1.9, 1.0), (0.0, 2.4, 7.6), (0.0, 2.0, 1.0), ease((t - 30.68) / 0.8), fov=44, t=t)
    else:             # grandma's cocoa
        sp = pulse(t, 32.69, 0.4)
        person(o, 'grandma', 'grandma', T(0, 0, 2.2), {**idle(t), 'face': VSHOCK if t > 32.7 else HAPPY, 'aR': -0.9, 'sR': 0.2, 'squash': 1 - 0.05 * sp}, t)
        mug(o, T(0.35, 1.05, 2.7), fill=GRAYS if t > 32.7 else None)
        fall(o, t, 'test', 0.3, 2.7, 1.2, 0.8, 4.2, 18, 73, 0.6)
        if t > 32.69: puff(o, (0.35, 1.25, 2.7), t, 32.69, 10, 0.35, 0.5)
        c = cam((0.4, 2.2, 8.4), (0.25, 1.9, 2.4), (0.4, 2.1, 7.4), (0.3, 1.9, 2.4), ease((t - 31.5) / 1.75), fov=42, t=t, shake=0.03 * sp)
    return o, c, ENV_GRAY, {}

def s11(t):  # "Yuck! Who is thinking about homework?" everybody yelled. 33.25-36.22
    o = []; hill(o, gray=0.6)
    fall(o, t, 'test', 0, -2, 16, 12, 9, 90, 81, 0.4)
    yk = pulse(t, 33.35, 0.4)
    crowd(o, t, icons=['none'] * 6, faces=[ANGRY if t > 33.6 else VSHOCK] * 6, snow=False, kk=0.0, bob=0.15 * (t > 35.2))
    for i, (nm, x, z, ic) in enumerate(CROWD):
        sh = 0.1 * math.sin(t * 30 + i) * (t < 34.0)
    c = cam((0.0, 2.6, 9.4), (0.0, 1.9, -1.5), (0.0, 2.6, 8.2), (0.0, 1.9, -1.5), ease((t - 33.25) / 3.0), fov=46, t=t, shake=0.06 * yk)
    return o, c, ENV_GRAY, {}

def s12(t):  # Every single face turned to me. 36.22-38.03 (crowd turns, then Milo close-up)
    o = []; hill(o, gray=0.6)
    fall(o, t, 'test', 0, 0, 16, 12, 9, 70, 82, 0.4)
    if t < 37.4:
        tn = ramp(t, 36.6, 37.1)
        for i, (nm, x, z, ic) in enumerate(CROWD):
            person(o, nm, nm, T(x, 0, z - 2.0) @ RY(math.pi * (1 - tn) * (1 if i % 2 else -1) * 0.9), {**idle(t, i), 'face': ANGRY}, t)
        milo(o, T(-0.9, 0, 3.2) @ RY(math.pi), {**idle(t), 'face': SCARED}, t)
        c = cam((1.6, 4.2, 10.4), (0.0, 1.8, -1.5), (1.4, 4.0, 9.8), (0.0, 1.8, -1.5), ease((t - 36.22) / 1.2), fov=46, t=t)
    else:
        milo(o, T(0, 0, 2.6), {**idle(t), 'face': BLUSH, 'squash': 1 - 0.05 * pulse(t, 37.6, 0.3)}, t, nface=SHOCK)
        c = cam((0.0, 2.3, 8.6), (0.0, 1.9, 2.6), (0.0, 2.3, 7.8), (0.0, 1.9, 2.6), ease((t - 37.4) / 0.7), fov=42, t=t)
    return o, c, ENV_GRAY, {}

def s13(t):  # So I tried really hard to think about nothing at all. 38.03-40.96
    o = []; hill(o, gray=0.6)
    fall(o, t, 'test', 0, 2.6, 6, 4, 6, 50, 91, 0.4)
    st = t > 38.7
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': DETER if st else BLUSH, 'squash': 1 + 0.02 * math.sin(t * 35) * st, 'aL': 0.2, 'aR': 0.2}, t, nface=HAM)
    hd = head_of((0, 0, 2.6))
    emp = t > 39.99
    bubble(o, hd, 'none' if emp else 'test', 1.0 - 0.25 * ramp(t, 38.7, 39.9) + 0.2 * pulse(t, 40.0, 0.3), -1, t, 1.0)
    c = cam((0.0, 2.7, 10.6), (0.0, 2.1, 2.6), (0.0, 2.7, 9.4), (-0.2, 2.1, 2.6), ease((t - 38.03) / 2.9), fov=42, t=t)
    return o, c, ENV_GRAY, {}

def s14(t):  # And the snow... just stopped. 40.96-43.22
    o = []; hill(o, gray=0.6)
    fall(o, t, 'test', 0, -2, 18, 14, 9, 90, 92, 0.45, stop=40.2)
    crowd(o, t, icons=['none'] * 6, faces=[ANGRY if t < 42.5 else SHOCK] * 6, snow=False, kk=0.0)
    milo(o, T(0, 0, 1.4), {**idle(t), 'face': DETER if t < 42.5 else SHOCK, 'yaw': 0.4 * ramp(t, 42.6, 42.9)}, t)
    c = cam((0.0, 6.5, 12.0), (0.0, 4.5, -1.0), (0.0, 5.0, 11.0), (0.0, 3.0, -1.0), ease((t - 40.96) / 2.2), fov=46, t=t)
    return o, c, env_mix(ENV_GRAY, ENV_SNOW, ramp(t, 42.4, 43.2)), {}

def s15(t):  # No snow means no snow day. School again tomorrow. (LOW ANGLE on the school) 43.22-46.50
    o = []; hill(o, gray=0.3, trees=False)
    if t < 44.9:
        crowd(o, t, icons=['none'] * 6, faces=[SAD] * 6, snow=False, kk=0.0)
        for i, x in enumerate((-2.0, 0.0, 2.0)):
            sled(o, T(x, 0, 2.2) @ RY(0.3 * (i - 1)), [RED, C('#4F8BFF'), YEL][i])
        c = cam((0.0, 2.4, 9.0), (0.0, 1.4, 0.0), (0.0, 2.2, 8.4), (0.0, 1.3, 0.0), ease((t - 43.22) / 1.7), fov=46, t=t)
        return o, c, ENV_SNOW, {}
    school(o, T(0, 0, -4.0))
    for x in (-8, -6, 6, 8): pine(o, x, -5.5, 1.2, y=0)
    c = cam((0.0, 0.5, 9.5), (0.0, 3.6, -4.0), (0.0, 0.4, 8.2), (0.0, 4.0, -4.0), ease((t - 44.9) / 1.6), fov=52, t=t, roll=0.04)
    return o, c, env_mix(ENV_SNOW, ENV_GLOOM, 0.5), {}

def s16(t):  # The whole hill groaned. Even the snowmen looked sad. 46.50-49.27
    o = []; hill(o, gray=0.3)
    if t < 47.85:
        groan = ramp(t, 46.9, 47.3)
        crowd(o, t, icons=['none'] * 6, faces=[SAD] * 6, snow=False, kk=0.0)
        milo(o, T(0, 0, 1.6), {**idle(t), 'face': SAD, 'nod': 0.25 * groan}, t, nface=SAD)
        c = cam((0.0, 3.0, 9.5), (0.0, 2.4, -0.5), (0.0, 2.8, 8.8), (0.0, 2.2, -0.5), ease((t - 46.5) / 1.35), fov=46, t=t)
    else:
        for i, x in enumerate((-2.2, 0.0, 2.2)):
            snowman(o, T(x, 0, 0.6 - abs(x) * 0.4) @ RY(-0.15 * x) @ RX(0.12 * ramp(t, 48.4, 48.9)), 1.0, mood=1.0 if t < 48.6 + 0.1 * i else -1.0)
        c = cam((0.0, 2.7, 8.2), (0.0, 2.2, 0.0), (0.0, 2.6, 7.4), (0.0, 2.3, 0.0), ease((t - 47.85) / 1.4), fov=44, t=t)
    return o, c, env_mix(ENV_SNOW, ENV_GLOOM, 0.35), {}

PF = 51.51
def s17(t):  # Then Noodle jumped on my head and yelled, "Papa frita!" 49.27-52.39
    o = []; hill(o, gray=0.3)
    jp = ramp(t, 49.9, 50.4)
    pf = pulse(t, PF, 0.5) + pulse(t, PF + 0.3, 0.5)
    R = T(0, 0, 2.6)
    milo(o, R, {**idle(t), 'face': SAD if t < 50.5 else SHOCK, 'nod': -0.15 * (t > 50.5)}, t, nood=False)
    # Noodle hops from shoulder to head
    sx, sy = 0.68 + (0.0 - 0.68) * jp, 1.86 + (2.66 - 1.86) * jp + 0.7 * math.sin(math.pi * jp)
    noodle(o, R @ T(sx, sy + 0.15 * pf, 0.0) @ S(0.56), {'face': HAMSHOUT if t > PF - 0.1 else HAM, 'arms': 1.0 if t > PF - 0.1 else 0.3,
                                                     'squash': 1 + 0.2 * pf}, t=t)
    if t > PF: sparkle(o, (0, 3.6, 2.6), t, 7, 0.9, C('#FFD23F'), 0.08)
    c = cam((0.4, 2.9, 9.6), (0.0, 2.1, 2.6), (0.2, 2.9, 8.2), (0.0, 2.2, 2.6), ease((t - 49.27) / 3.1), fov=42, t=t, shake=0.06 * pf)
    return o, c, env_mix(ENV_SNOW, ENV_GLOOM, 0.3), {}

FR = 54.88
def s18(t):  # And just like that... I was thinking about fries. 52.39-55.39
    o = []; hill(o, gray=0.3 * (1 - ramp(t, 54.9, 55.3)))
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': SHOCK if t < 54.0 else GRIN, 'squash': 1 + 0.05 * pulse(t, FR, 0.3)}, t, on_head=True, nface=GRIN)
    hd = head_of((0, 0, 2.6))
    bubble(o, (hd[0], hd[1] + 0.45, hd[2]), 'fries', back((t - 54.0) / 0.4) if t > 54.0 else 0, -1, t, 1.15)
    if t > FR: sparkle(o, (-0.9, hd[1] + 1.9, 2.6), t, 6, 0.8, C('#FFD23F'), 0.07)
    c = cam((0.0, 3.0, 11.0), (0.0, 2.3, 2.6), (0.0, 3.0, 10.0), (-0.2, 2.3, 2.6), ease((t - 52.39) / 3.0), fov=42, t=t)
    return o, c, env_mix(ENV_SNOW, ENV_FRY, ramp(t, 54.9, 55.3)), {}

NOMS2 = (58.23, 58.55, 58.88)
def s19(t):  # Hot, golden, crispy snow came pouring down. Nom, nom, nom! 55.39-59.40 (LOW ANGLE up into the fry snow)
    o = []; hill(o, gold=0.15 * ramp(t, 56.0, 59.0))
    fall(o, t, 'fries', 0, 2.0, 10, 8, 9, 110, 101, 0.35, start=55.3)
    hp = sum(pulse(t, a, 0.3) for a in NOMS2)
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': GRIN, 'aL': -2.6 * ramp(t, 56.2, 56.6), 'aR': -2.6 * ramp(t, 56.2, 56.6), 'sL': 0.3, 'sR': 0.3,
                            'bounce': abs(math.sin(t * 6)) * 0.12 * (t > 56.6)}, t, on_head=True, nface=HAMSHOUT if hp > 0.1 else GRIN,
         narms=1.0, nb=0.15 * hp, nsq=1 + 0.15 * hp)
    for k, a in enumerate(NOMS2):
        if t > a - 0.3 and t < a:
            fry(o, T(0.05 * k, 3.6 + (a - t) * 4, 2.75) @ RZ(t * 6))
    c = cam((0.6, 0.8, 7.6), (0.0, 3.0, 1.0), (0.3, 0.9, 6.8), (0.0, 3.4, 1.0), ease((t - 55.39) / 4.0), fov=50, t=t, shake=0.03 * hp)
    return o, c, ENV_FRY, {}

def s20(t):  # Then everybody started thinking about fries. 59.40-61.89
    o = []; hill(o, gold=0.2)
    fall(o, t, 'fries', 0, -1, 16, 12, 9, 110, 111, 0.35)
    icons = []
    for i in range(6):
        icons.append('fries' if t > 60.3 + 0.15 * i else CROWD[i][3])
    crowd(o, t, icons=icons, faces=[GRIN if t > 60.3 + 0.15 * i else SHOCK for i in range(6)], snow=False, bob=0.12 * (t > 61.2))
    milo(o, T(0, 0, 1.6), {**idle(t), 'face': GRIN}, t, on_head=True, nface=GRIN)
    c = cam((0.0, 3.2, 11.0), (0.0, 2.4, -1.0), (0.0, 3.4, 10.0), (0.0, 2.5, -1.0), ease((t - 59.4) / 2.5), fov=46, t=t)
    return o, c, ENV_FRY, {}

def s21(t):  # The hill turned gold. We built snowmen out of fries. 61.89-64.89
    if t < 63.0:
        o = []; hill(o, gold=0.2 + 0.8 * ramp(t, 62.3, 62.9))
        fall(o, t, 'fries', 0, -14, 30, 26, 16, 120, 121, 0.3)
        crowd(o, t, icons=['fries'] * 6, snow=False, bob=0.3, kk=0.0, faces=[GRIN] * 6)
        c = cam((0.0, 4.0, 10.0), (0.0, 5.0, -14.0), (0.0, 7.0, 12.0), (0.0, 5.5, -16.0), ease((t - 61.89) / 1.1), fov=48, t=t)
        return o, c, ENV_FRY, {}
    o = []; hill(o, gold=1.0)
    fall(o, t, 'fries', 0, 0, 10, 8, 8, 70, 122, 0.3)
    snowman(o, T(0.6, 0, 0.3), 1.0 * back((t - 63.4) / 0.4) + 0.001 if t > 63.4 else 0.001, fry_man=True)
    milo(o, T(-1.3, 0, 1.4) @ RY(0.4), {**idle(t), 'face': GRIN, 'aR': -1.4, 'sR': 0.2}, t, on_head=True, nface=GRIN)
    person(o, 'kid2', 'kid2', T(2.3, 0, 1.2) @ RY(-0.4), {**idle(t, 1), 'face': GRIN, 'aL': -1.4}, t)
    c = cam((0.0, 2.6, 8.4), (0.0, 2.0, 0.6), (0.0, 2.5, 7.6), (0.0, 2.1, 0.6), ease((t - 63.0) / 1.9), fov=44, t=t)
    return o, c, ENV_FRY, {}

def s22(t):  # School stayed closed all week. The roads were full of fries. 64.89-68.21
    o = []
    if t < 66.45:
        hill(o, gold=1.0, trees=False)
        school(o, T(0, 0, -4.0), closed=cl((t - 65.6) / 0.35), fry=1.0)
        for x in (-8, -6, 6, 8): pine(o, x, -5.5, 1.2, GOLD, y=0)
        fall(o, t, 'fries', 0, -1, 14, 10, 9, 80, 131, 0.3)
        c = cam((0.0, 2.2, 9.0), (0.0, 3.0, -4.0), (0.0, 2.0, 7.6), (0.0, 2.4, -4.0), ease((t - 64.89) / 1.56), fov=48, t=t)
        return o, c, ENV_FRY, {}
    set_street(o, cars=False)
    ground(o, T(0, 0.05, 0) @ S(80, 0.1, 80), GOLD, gloss=0.35)
    for k in range(-3, 4):
        frypile(o, T(-1.2 + 2.4 * (k % 2), 0.1, k * 4.0), 1.6, 0.55, 18, 40 + k)
    car(o, T(1.6, 0.0, 1.5) @ RY(-math.pi / 2), C('#3B7BE2'))
    frypile(o, T(1.6, 0.2, 1.5), 1.9, 1.2, 30, 51)
    fall(o, t, 'fries', 0, 0, 12, 14, 8, 70, 132, 0.3)
    c = cam((0.0, 5.5, 12.0), (0.0, 0.8, 0.0), (0.0, 5.0, 10.5), (0.0, 0.8, -1.0), ease((t - 66.45) / 1.8), fov=46, t=t)
    return o, c, ENV_FRY, {}

NOMS3 = (71.63, 71.94, 72.25)
def s23(t):  # Now the whole town thinks about fries every snow day. Nom, nom, nom! 68.21-72.76
    o = []; hill(o, gold=1.0)
    fall(o, t, 'fries', 0, -1, 16, 12, 9, 110, 141, 0.32)
    hp = sum(pulse(t, a, 0.3) for a in NOMS3)
    crowd(o, t, icons=['fries'] * 6, snow=False, bob=0.15 + 0.25 * (hp > 0.1), faces=[GRIN] * 6)
    person(o, 'grandma', 'grandma', T(-2.0, 0, 1.6), {**laugh(t), 'face': GRIN}, t)
    Hb = person(o, 'baker', 'baker', T(2.2, 0, 1.6), {**laugh(t, 1), 'face': GRIN}, t); chef_hat(o, Hb)
    milo(o, T(0, 0, 2.4), {**idle(t), 'face': GRIN, 'aL': -2.6 * (t > 71.5), 'aR': -2.6 * (t > 71.5), 'sL': 0.3, 'sR': 0.3, 'bounce': 0.25 * hp},
         t, on_head=True, nface=HAMSHOUT if hp > 0.1 else GRIN, narms=1.0, nb=0.15 * hp, nsq=1 + 0.15 * hp)
    for k, a in enumerate(NOMS3): puff(o, (0.3 * (k - 1), 3.9, 2.5), t, a, 8, 0.4, 0.4)
    if t > 71.6: confetti(o, (0, 7, 0), t - 71.6, n=70, seed=4, spread=6)
    c = cam((0.0, 3.4, 12.0), (0.0, 2.1, 0.0), (0.0, 2.8, 8.6), (0.0, 2.1, 1.0), ease((t - 68.21) / 4.5), fov=46, t=t, shake=0.03 * hp)
    return o, c, ENV_FRY, {}

def s24(t):  # What would your snow taste like? 72.76-74.66
    o = []; hill(o, gold=1.0)
    fall(o, t, 'fries', 0, 1, 8, 6, 7, 40, 151, 0.3)
    milo(o, T(0, 0, 2.6), {**idle(t), 'face': HAPPY, 'aR': -1.55, 'sR': 0.15, 'tilt': 0.1}, t, on_head=True, nface=GRIN)
    hd = head_of((0, 0, 2.6))
    bubble(o, (hd[0], hd[1] + 0.45, hd[2]), 'none', back((t - 73.0) / 0.35) if t > 73.0 else 0, -1, t, 1.0)
    c = cam((0.0, 2.6, 10.2), (0.0, 2.1, 2.6), (0.0, 2.6, 9.4), (0.0, 2.1, 2.6), ease((t - 72.76) / 1.9), fov=42, t=t)
    return o, c, ENV_FRY, {}

def s25(t):  # end card 74.66-77.96: back on a white snow day, Milo thinks fries again, Noodle munches
    o = []; hill(o, gold=0.3)
    fall(o, t, 'fries', 0, 1, 10, 8, 8, 60, 161, 0.32)
    milo(o, T(-0.8, 0, 2.6), {**idle(t), 'face': GRIN}, t, nood=False)
    bubble(o, head_of((-0.8, 0, 2.6)), 'fries', 1.0, 1, t, 0.8)
    noodle(o, T(0.9, 0, 3.0) @ S(0.9), {'face': HAMSHOUT if math.sin(t * 9) > 0 else GRIN, 'arms': 1.0, 'bounce': abs(math.sin(t * 5)) * 0.2}, t=t)
    frypile(o, T(0.9, 0, 3.0), 0.9, 0.25, 12, 77)
    c = cam((0, 2.8, 10.5), (0, 2.3, 2.6), (0, 2.8, 9.5), (0, 2.3, 2.6), ease((t - 74.66) / 3.3), fov=42, t=t)
    return o, c, ENV_FRY, {}

B = [0.0, 3.15, 6.52, 10.78, 14.12, 18.24, 21.10, 23.04, 26.57, 29.40, 33.25, 36.22, 38.03, 40.96, 43.22, 46.50,
     49.27, 52.39, 55.39, 59.40, 61.89, 64.89, 68.21, 72.76, 74.66, 77.96]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 77.96
CATCHPHRASE = ['Nom,', 'nom,', 'nom!']
BIG_PHRASES = [['Papa', 'frita!'], ['What', 'would', 'your', 'snow', 'taste', 'like?']]
EPISODE = 11
