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
# Episode 12: "In this town, every time you laugh, your hair grows."
# Shape: new setting (the barbershop), Milo must not laugh before the family Christmas photo; Mayor Hush (low angle)
# bans laughing for his calendar photo and turns out bald; Noodle's foam sneeze + "Papa frita!" makes the whole shop
# laugh. Ending: the mayor wins (gorgeous long hair, perfect photo), Milo loses (his photo is a hair ball with eyes).

WHITE = C('#FFFFFF'); INK = C('#1E1E22'); RED = C('#E23B3B'); GOLD = C('#F5C242'); YEL = C('#FFC21A')
CHROME = C('#D8DCE6'); FOAM = C('#FDFDFD')
MILO_HAIR = CHARS['milo']['hair']
ENV_SHOP = env_mix(ENV_ROOM, ENV_DAY, 0.25)
ENV_DIM = env_mix(ENV_SHOP, ENV_GLOOM, 0.45)
ENV_GLOW = env_mix(ENV_SHOP, ENV_GOLD, 0.45)

CHARS['trim'] = dict(CHARS['adult1'], shirt=C('#7FB8F0'), pants=C('#2E2E3A'), hair=C('#A8A8A8'), hairstyle='short', face=SMUG)
CHARS['baldmayor'] = dict(CHARS['mayor'], mayor=False, hairstyle='none')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#2FAE7A'), hairstyle='long', hair=C('#6B3E1F'))
MAYOR_HAIR = C('#F6E7B8')

MX, MZ = -0.9, 0.0        # Milo's barber chair
YX, YZ = 0.9, 0.0         # the second chair (customer / mayor)
SEAT_Y = 0.4
def mhead(x=MX, z=MZ): return (x, SEAT_Y + 2.24, z)

# ------------------------------------------------------------------ props / set
def chair(o, x, z, ry=0.0):
    M = T(x, 0, z) @ RY(ry)
    cyl(o, M @ T(0, 0.05, 0) @ S(0.55, 0.05, 0.55), CHROME, 0.9)
    cyl(o, M @ T(0, 0.45, 0) @ S(0.12, 0.4, 0.12), CHROME, 0.9)
    box(o, M @ T(0, 0.98, 0.1), 0.55, 0.12, 0.55, C('#C8202F'), 0.1, 0.7)
    box(o, M @ T(0, 1.75, -0.42), 0.55, 0.7, 0.1, C('#C8202F'), 0.1, 0.7)
    for s in (-1, 1):
        box(o, M @ T(s * 0.62, 1.35, 0.1), 0.08, 0.05, 0.5, CHROME, 0.03, 0.9)
    box(o, M @ T(0, 0.35, 0.75), 0.4, 0.04, 0.2, CHROME, 0.03, 0.9)

def pole(o, M, t, h=1.6):
    for i in range(12):
        y = (i + 0.5) * h / 12
        col = RED if (i + int(t * 6)) % 3 == 0 else (C('#2E5EC8') if (i + int(t * 6)) % 3 == 1 else WHITE)
        cyl(o, M @ T(0, y, 0) @ S(0.18, h / 24 + 0.002, 0.18), col, 0.6)
    sph(o, M @ T(0, h + 0.1, 0) @ S(0.2), CHROME, 0.9)
    sph(o, M @ T(0, -0.1, 0) @ S(0.2), CHROME, 0.9)

def xtree(o, x, z, s=1.0, t=0.0):
    cyl(o, T(x, 0.3 * s, z) @ S(0.15 * s, 0.3 * s, 0.15 * s), C('#6B4226'), 0.2)
    for h, r in ((0.9, 0.9), (1.6, 0.7), (2.2, 0.45)):
        cone(o, T(x, h * s, z) @ S(r * s, 0.8 * s, r * s), C('#2E8B57'), 0.35)
    for i in range(10):
        a = i * 2.4; hh = 0.6 + 0.17 * i
        r = (0.95 - 0.07 * i) * s
        cols = [RED, YEL, C('#4FA3FF'), C('#FF6FA8')]
        sph(o, T(x + math.cos(a) * r * 0.75, hh * s, z + math.sin(a) * r * 0.75) @ S(0.07 * s), cols[i % 4], 0.6, 0.8 + 0.6 * (math.sin(t * 4 + i) > 0))
    sph(o, T(x, 2.75 * s, z) @ S(0.14 * s), YEL, 0.6, 1.2)

def clock(o, M, t, fast=0.0):
    cyl(o, M @ RX(math.pi / 2) @ S(0.45, 0.05, 0.45), WHITE, 0.5)
    tor(o, M @ RX(math.pi / 2) @ S(0.45, 0.45, 0.45), INK, 0.5)
    a1 = -t * fast; a2 = -t * fast / 12
    box(o, M @ T(0, 0, 0.07) @ RZ(a1) @ T(0, 0.17, 0), 0.02, 0.18, 0.01, INK, 0.005, 0.3)
    box(o, M @ T(0, 0, 0.08) @ RZ(a2 - 1.0) @ T(0, 0.11, 0), 0.03, 0.12, 0.01, RED, 0.005, 0.3)

def shop(o, t, door=0.0, ceiling=True):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#ECE7DD'), checker=0.75, gloss=0.3)
    box(o, T(0, 2.7, -3.8), 7.5, 2.7, 0.15, C('#9ED9C4'), 0.03, 0.2)
    box(o, T(0, 0.55, -3.63), 7.5, 0.55, 0.03, WHITE, 0.02, 0.3)
    box(o, T(0, 1.12, -3.6), 7.5, 0.04, 0.05, C('#C8202F'), 0.02, 0.4)
    # mirror + counter
    box(o, T(0, 2.55, -3.64), 2.5, 0.95, 0.03, GOLD, 0.03, 0.7)
    box(o, T(0, 2.55, -3.6), 2.35, 0.82, 0.03, C('#CDE7F4'), 0.02, 0.95, emis=0.18)
    box(o, T(0, 0.55, -3.25), 2.6, 0.55, 0.3, C('#B07A4F'), 0.05, 0.4)
    box(o, T(0, 1.12, -3.22), 2.7, 0.05, 0.36, WHITE, 0.03, 0.5)
    for i, c in enumerate(('#4FA3FF', '#FF6FA8', '#3BCEAC', '#FFC21A', '#8A3CE0')):
        cyl(o, T(-1.9 + i * 0.32, 1.38, -3.25) @ S(0.09, 0.22, 0.09), C(c), 0.8)
    # door on the right of the back wall
    hx = 4.0
    box(o, T(hx + 0.65, 1.3, -3.64), 0.68, 1.32, 0.02, C('#CFF0FF'), 0.02, 0.2, emis=0.9 * door)
    D = T(hx, 0, -3.56) @ RY(-1.7 * door)
    box(o, D @ T(0.65, 1.3, 0), 0.65, 1.3, 0.05, C('#3F6FB5'), 0.03, 0.4)
    box(o, D @ T(0.65, 1.75, 0.04), 0.4, 0.4, 0.02, C('#CFF0FF'), 0.02, 0.9, emis=0.3)
    sph(o, D @ T(1.1, 1.2, 0.07) @ S(0.06), GOLD, 0.9)
    pole(o, T(3.4, 0.9, -3.35), t)
    clock(o, T(-3.6, 3.7, -3.6), t, 0.6)
    # waiting bench on the left
    box(o, T(-3.8, 0.75, -2.9), 1.5, 0.08, 0.4, C('#B07A4F'), 0.04, 0.4)
    for s in (-1, 1): box(o, T(-3.8 + s * 1.3, 0.35, -2.9), 0.06, 0.35, 0.35, C('#6B4226'), 0.02, 0.3)
    xtree(o, -6.0, -2.6, 1.15, t)
    if ceiling:
        box(o, T(0, 5.45, -1.0), 7.5, 0.1, 7.0, C('#F4F1EA'), 0.02, 0.2, shadow=False)
        for x in (-2.5, 2.5): sph(o, T(x, 5.3, -0.5) @ S(0.35, 0.12, 0.35), C('#FFF7DD'), 0.2, 1.5, shadow=False)

def cape(o, x, z, col=None):
    col = col or C('#EAF4FF')
    box(o, T(x, SEAT_Y + 1.42, z + 0.02), 0.62, 0.5, 0.34, col, 0.18, 0.3)
    box(o, T(x, SEAT_Y + 0.98, z + 0.4), 0.6, 0.14, 0.5, col, 0.12, 0.3)
    box(o, T(x, SEAT_Y + 1.94, z), 0.3, 0.06, 0.28, col, 0.05, 0.3)

def tower(o, Hd, h, col, top=0.38):
    """hair growing straight up out of a head (h in head units)"""
    if h <= 0.02: return
    box(o, Hd @ T(0, top + h / 2, -0.03), 0.41, h / 2 + 0.02, 0.38, col, min(0.18, h / 2), 0.45)
    for i, (x, z, a) in enumerate([(-0.25, 0.2, 0.5), (0.0, 0.25, -0.2), (0.24, 0.18, -0.6), (-0.12, -0.15, 0.3), (0.2, -0.1, -0.3)]):
        box(o, Hd @ T(x, top + h + 0.05, z) @ RZ(a) @ RX(0.3), 0.14, 0.12, 0.14, col, 0.06, 0.45)

def long_hair(o, Hd, k, L, col=MAYOR_HAIR, t=0.0):
    """mayor's new hair: cap + long flowing back/side hair; k = grow 0..1, L = length"""
    if k <= 0.01: return
    s = min(1.0, k * 2)
    box(o, Hd @ T(0, 0.3, -0.02) @ S(1, s, 1), 0.42, 0.12, 0.39, col, 0.1, 0.8)
    box(o, Hd @ T(0, 0.28, 0.33) @ S(1, s, 1), 0.39, 0.07, 0.06, col, 0.04, 0.8)
    l = L * k
    sw = 0.06 * math.sin(t * 3)
    box(o, Hd @ T(0, 0.3, -0.36) @ RX(0.08 + sw) @ T(0, -l / 2, 0), 0.44, l / 2, 0.09, col, 0.08, 0.85)
    for sd in (-1, 1):
        box(o, Hd @ T(sd * 0.42, 0.3, 0.0) @ RZ(sd * 0.05) @ T(0, -l * 0.42, 0), 0.06, l * 0.42, 0.32, col, 0.05, 0.85)

def clumps(o, p, t, at, col, n=9, dur=1.1, seed=1):
    d = t - at
    if d < 0 or d > dur: return
    rnd = random.Random(int(at * 100) + seed)
    for i in range(n):
        vx = rnd.uniform(-1.4, 1.4); vy = rnd.uniform(0.2, 1.6); vz = rnd.uniform(0.0, 1.2)
        y = p[1] + vy * d - 4.9 * d * d
        if y < 0.05: y = 0.05
        box(o, T(p[0] + vx * d, y, p[2] + vz * d) @ RZ(rnd.random() * 6 + d * 5), 0.12, 0.06, 0.1, col, 0.04, 0.4)

def hair_floor(o, cx, cz, n, col, seed=3, w=3.0):
    rnd = random.Random(seed)
    for i in range(n):
        box(o, T(cx + rnd.uniform(-w, w), 0.04, cz + rnd.uniform(-1.5, 1.5)) @ RY(rnd.random() * 6), 0.18, 0.04, 0.12, col, 0.03, 0.3)

def scissors(o, M, op=0.25, col=CHROME):
    for s in (-1, 1):
        R = M @ RZ(s * op)
        box(o, R @ T(0.5, 0, 0.03 * s), 0.5, 0.06, 0.02, col, 0.03, 0.95)
        tor(o, R @ T(-0.28, 0, 0.03 * s) @ S(0.15, 0.15, 0.15), RED, 0.6)
    sph(o, M @ S(0.05), C('#888888'), 0.8)

def snip_op(t, snips):
    v = 0.45
    for a in snips:
        if a - 0.15 < t < a + 0.12: v = min(v, 0.45 * abs(t - a) / 0.15)
    return v

def beard(o, B, k=1.0):
    if k <= 0.01: return
    for x, y, z, r in ((0, -0.12, 0.3, 0.2), (-0.17, -0.05, 0.28, 0.14), (0.17, -0.05, 0.28, 0.14), (0, -0.3, 0.28, 0.16), (-0.1, -0.22, 0.3, 0.13), (0.1, -0.22, 0.3, 0.13)):
        sph(o, B @ T(x, y, z) @ S(r * k), FOAM, 0.3, 0.15)

def santa_hat(o, B, k=1.0):
    if k <= 0.01: return
    H = B @ T(0, 0.36, 0) @ S(k)
    cyl(o, H @ S(0.3, 0.06, 0.3), FOAM, 0.3)
    cone(o, H @ T(0.05, 0.3, 0) @ RZ(-0.3) @ S(0.25, 0.32, 0.25), RED, 0.5)
    sph(o, H @ T(0.24, 0.55, 0) @ S(0.09), FOAM, 0.3)

def nood(o, M, face=HAM, arms=0.3, sq=1.0, bounce=0.0, bk=0.0, hat=0.0, t=0.0, scale=0.56):
    B = noodle(o, M @ S(scale), {'face': face, 'arms': arms, 'squash': sq, 'bounce': bounce}, t=t)
    beard(o, B, bk); santa_hat(o, B, hat)
    return B

def foam_bowl(o, M, k=1.0):
    cyl(o, M @ S(0.42, 0.18, 0.42), CHROME, 0.9)
    for i in range(7):
        a = i * 0.9
        sph(o, M @ T(0.22 * math.cos(a) * (i > 0), 0.2 + 0.08 * (i == 0), 0.22 * math.sin(a) * (i > 0)) @ S(0.2 * k), FOAM, 0.3, 0.15)

def foam_blobs(o, Hd, k):
    if k <= 0.01: return
    for x, y, z, r in ((0, 0.4, 0.05, 0.3), (-0.3, 0.3, 0.2, 0.22), (0.3, 0.35, 0.15, 0.24), (0.15, -0.15, 0.37, 0.18), (-0.18, -0.2, 0.36, 0.17), (0, -0.33, 0.34, 0.2)):
        sph(o, Hd @ T(x, y, z) @ S(r * k), FOAM, 0.3, 0.15)

def bubble(o, head, icon, k=1.0, side=1.0, t=0.0, s=1.0):
    if k <= 0.01: return
    s *= k
    bx, by, bz = head[0] + 0.75 * side * s, head[1] + 1.35 * s, head[2]
    for j, f in enumerate((0.25, 0.5)):
        sph(o, T(head[0] + (0.2 + 0.5 * f) * side * s, head[1] + 0.45 * s + 0.5 * f * s, bz) @ S((0.07 + 0.07 * j) * s), WHITE, 0.3, 0.15, shadow=False)
    for dx, dy, r in ((0, 0, 0.55), (-0.42, -0.06, 0.4), (0.42, -0.04, 0.42), (0.18, 0.3, 0.38), (-0.22, 0.26, 0.36)):
        sph(o, T(bx + dx * s, by + dy * s, bz - 0.1) @ S(r * s, r * 0.85 * s, 0.28 * s), WHITE, 0.3, 0.2, shadow=False)
    M = T(bx, by + 0.03 * s, bz + 0.3 * s) @ S(s) @ RZ(0.08 * math.sin(t * 3))
    if icon == 'photo':
        box(o, M, 0.36, 0.28, 0.02, GOLD, 0.02, 0.6)
        box(o, M @ T(0, 0, 0.02), 0.3, 0.22, 0.01, C('#BFE3FF'), 0.01, 0.3, shadow=False)
        for j, (c, h) in enumerate((('#E85D3A', 0.12), ('#FF7A2C', 0.08), ('#7C5CFF', 0.12))):
            sph(o, M @ T(-0.16 + 0.16 * j, -0.02 + h * 0.3, 0.04) @ S(0.07), C(c), 0.4, shadow=False)
    elif icon == 'sock':
        Q = M @ RZ(0.2)
        box(o, Q @ T(0, 0.08, 0), 0.1, 0.2, 0.06, C('#4F8BFF'), 0.05, 0.3, shadow=False)
        box(o, Q @ T(0.08, -0.12, 0), 0.17, 0.08, 0.06, C('#4F8BFF'), 0.06, 0.3, shadow=False)
        for j in range(3): sph(o, M @ T(-0.12 + 0.1 * j, -0.25 - 0.1 * ((t * 2 + j * 0.3) % 1), 0.02) @ S(0.03, 0.045, 0.03), C('#7FC8F8'), 0.8, shadow=False)
    elif icon == 'soup':
        cyl(o, M @ S(0.24, 0.1, 0.24), C('#E8F0FF'), 0.5, shadow=False)
        cyl(o, M @ T(0, 0.09, 0) @ S(0.2, 0.01, 0.2), C('#9BB86A'), 0.4, shadow=False)
        box(o, M @ T(0.06, 0.14, 0.05) @ RY(0.4), 0.07, 0.07, 0.07, C('#DFF6FF'), 0.02, 0.9, shadow=False)
    elif icon == 'none':
        pass

def laugh(t, ph=0.0, k=1.0):
    return dict(bounce=abs(math.sin(t * 9 + ph)) * 0.08 * k, nod=(-0.15 + 0.1 * math.sin(t * 18 + ph)) * k)

def seated(o, body, head, x, z, pose, t, cape_on=True, wig=0.0):
    p = {**pose}; p.setdefault('lL', -1.45); p.setdefault('lR', -1.45)
    p.setdefault('aL', -0.5); p.setdefault('aR', -0.5)
    Hd = person(o, body, head, T(x, SEAT_Y, z), p, t, wig)
    if cape_on: cape(o, x, z)
    return Hd

def trim(o, x, z, pose, t, snips=(), sc_scale=1.0, hair_h=0.0, ry=0.0):
    p = {**idle(t, 2), 'face': SMUG, **pose}
    Hd = person(o, 'trim', 'trim', T(x, 0, z) @ RY(ry), p, t)
    tower(o, Hd, hair_h, CHARS['trim']['hair'], 0.36)
    # scissors held up in the right hand
    hand = T(x, 0, z) @ RY(ry) @ S(CHARS['trim']['scale']) @ T(0.63, 0.92 + 0.88, 0) @ RZ(p.get('sR', 0.05)) @ RX(p.get('aR', 0.0)) @ T(0, -0.88, 0)
    scissors(o, hand @ RX(-math.pi / 2) @ RZ(math.pi / 2) @ S(sc_scale), snip_op(t, snips))
    return Hd

BENCH = [('kid1', -4.6), ('adult2', -3.0)]
def bench_folks(o, t, hs=(0.6, 0.9), faces=(GRIN, GRIN), lk=0.0):
    for i, (nm, x) in enumerate(BENCH):
        p = {**idle(t, i), 'face': faces[i], 'lL': -1.45, 'lR': -1.45, **laugh(t, i, lk)}
        Hd = person(o, nm, nm, T(x, -0.15, -2.75), p, t)
        tower(o, Hd, hs[i], CHARS[nm]['hair'])

def flashk(t, at, d=0.35):
    x = t - at
    return 0.0 if x < 0 or x > d else (1 - x / d) * 0.9

# ---------------------------------------------------------------- scenes
def s01(t):  # In this town, every time you laugh, your hair grows. 0-2.78
    o = []; shop(o, t)
    h = 0.25 + 2.1 * eout((t - 0.4) / 2.0) + 0.1 * pulse(t, 2.34, 0.3)
    Hd = person(o, 'kid3', 'kid3', T(0, 0, 1.6), {**idle(t), **laugh(t), 'face': GRIN, 'aL': -0.9, 'aR': -0.9, 'sL': 0.25, 'sR': 0.25}, t)
    tower(o, Hd, h, CHARS['kid3']['hair'])
    box(o, T(0, 1.45, 2.25) @ RX(-0.4), 0.38, 0.28, 0.02, C('#FF5D8F'), 0.02, 0.4)   # comic book
    box(o, T(0, 1.45, 2.27) @ RX(-0.4), 0.3, 0.2, 0.005, C('#FFF2B0'), 0.005, 0.3)
    k = ease(t / 2.78)
    c = cam((0.0, 3.0, 11.0), (0.0, 2.6, 1.6), (0.0, 3.6, 10.0), (0.0, 3.2, 1.6), k, fov=44, t=t)
    return o, c, ENV_SHOP, {}

def s02(t):  # A giggle is one inch. A big belly laugh... a whole foot. 2.78-6.46
    o = []; shop(o, t)
    g = pulse(t, 3.1, 0.6)
    Hk = person(o, 'kid2', 'kid2', T(-1.0, 0, 1.4), {**idle(t), 'face': GIRLLAUGH if 3.0 < t < 3.9 else GRIN, **laugh(t, 0, 0.5 * (3.0 < t < 3.9))}, t)
    tower(o, Hk, 0.18 * ramp(t, 3.5, 3.85), CHARS['kid2']['hair'], 0.4)
    bl = 4.72 < t < 5.9
    Ha = person(o, 'adult1', 'adult1', T(1.1, 0, 1.2), {**idle(t, 1), 'face': GRIN if bl or t > 5.9 else HAPPY, **laugh(t, 1, 1.6 * bl),
                                                     'squash': 1 + 0.04 * math.sin(t * 20) * bl}, t)
    tower(o, Ha, 2.0 * eout((t - 4.8) / 0.5) + 0.15 * pulse(t, 6.03, 0.3), CHARS['adult1']['hair'])
    x = -1.0 + 2.1 * ramp(t, 4.0, 4.6)
    y = 2.4 + 1.0 * ramp(t, 5.0, 5.8)
    c = cam((x, y + 0.5, 8.6), (x, y, 1.3), (x, y + 0.5, 8.0), (x, y, 1.3), ease((t - 2.78) / 3.7), fov=42, t=t, shake=0.03 * bl)
    return o, c, ENV_SHOP, {}

S3 = (8.93, 9.25, 9.58)
def s03(t):  # That's why the barbershop is always full. Snip, snip, snip! 6.46-10.03
    o = []; shop(o, t)
    chair(o, MX, MZ); chair(o, YX, YZ)
    bench_folks(o, t, (1.3, 1.8))
    Hc = seated(o, 'kid1', 'kid1', MX, MZ, {**idle(t), 'face': HAPPY}, t)
    tower(o, Hc, 1.5, CHARS['kid1']['hair'])
    n = sum(t > a for a in S3)
    Hd = seated(o, 'friend', 'friend', YX, YZ, {**idle(t, 1), 'face': GRIN if n == 3 else HAPPY}, t)
    tower(o, Hd, [1.8, 1.2, 0.6, 0.0][n], CHARS['friend']['hair'])
    for a in S3: clumps(o, (YX, SEAT_Y + 2.6 + 0.6 * (3 - S3.index(a)), YZ), t, a, CHARS['friend']['hair'])
    trim(o, YX + 1.25, YZ - 0.4, {'aR': -2.4, 'sR': 0.3, 'face': SMUG}, t, S3, 1.0, ry=-0.5)
    hair_floor(o, 0, 0.6, 25, CHARS['friend']['hair'])
    if t < 8.6:
        c = cam((0.0, 4.0, 12.5), (0.0, 2.6, -0.8), (0.0, 3.6, 11.5), (0.0, 2.6, -0.8), ease((t - 6.46) / 2.2), fov=46, t=t)
    else:
        c = cam((YX + 0.3, 3.2, 7.6), (YX + 0.3, 2.9, 0.0), (YX + 0.3, 2.9, 7.0), (YX + 0.3, 2.6, 0.0), ease((t - 8.6) / 1.4), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def s04(t):  # Today I needed a haircut for our family Christmas photo. 10.03-13.24
    o = []; shop(o, t)
    chair(o, MX, MZ); chair(o, YX, YZ)
    seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': HAPPY}, t)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), t=t)
    bubble(o, mhead(), 'photo', back((t - 12.1) / 0.35) if t > 12.1 else 0, 1, t, 1.0)
    c = cam((MX + 0.3, 3.2, 9.0), (MX + 0.3, 2.7, 0.0), (MX + 0.4, 3.1, 8.0), (MX + 0.4, 2.8, 0.0), ease((t - 10.03) / 3.2), fov=42, t=t)
    return o, c, ENV_SHOP, {'flash': flashk(t, 12.77) * 0.5}

def s05(t):  # One hour. No laughing. Easy, right? 13.24-15.38
    o = []; shop(o, t)
    if t < 13.95:
        c = cam((-3.6, 3.7, 2.4), (-3.6, 3.7, -3.6), (-3.6, 3.7, 1.9), (-3.6, 3.7, -3.6), ease((t - 13.24) / 0.7), fov=40, t=t, sway=0.3)
        return o, c, ENV_SHOP, {}
    chair(o, MX, MZ); chair(o, YX, YZ)
    seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': DETER if t < 14.6 else SMUG if False else HAPPY, 'nod': 0.2 * pulse(t, 14.9, 0.35)}, t)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=HAM, t=t)
    c = cam((MX, 2.9, 7.4), (MX, 2.45, 0.0), (MX, 2.9, 6.9), (MX, 2.45, 0.0), ease((t - 13.95) / 1.4), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def s06(t):  # Then my hamster Noodle climbed into the shaving foam. 15.38-18.35
    o = []; shop(o, t)
    bx, by, bz = 0.9, 1.17, -3.15
    foam_bowl(o, T(bx, by, bz), 1.0 + 0.3 * pulse(t, 17.93, 0.4))
    u = ramp(t, 16.7, 17.6)
    if t < 17.85:
        x = -0.6 + (bx + 0.05 + 0.6) * u
        y = by + 0.02 + 0.9 * math.sin(math.pi * u) * (u > 0.4)
        nood(o, T(x, y, bz + 0.05), face=HAMSHOUT if u > 0.3 else HAM, arms=1.0 if u > 0 else 0.3, bounce=0.05 * abs(math.sin(t * 8)) * (u > 0), t=t, scale=0.9)
    else:
        sk = ramp(t, 17.85, 18.1)
        B = T(bx, by + 0.15 - 0.4 * sk, bz)
        if sk < 1: nood(o, B, face=HAMSHOUT, arms=1.0, t=t, scale=0.9 * (1 - 0.3 * sk))
    puff(o, (bx, by + 0.3, bz), t, 17.93, 12, 0.6, 0.6)
    c = cam((0.2, 2.5, 2.4), (0.3, 1.3, -3.1), (0.5, 2.3, 1.8), (0.6, 1.3, -3.1), ease((t - 15.38) / 3.0), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def s07(t):  # He came out with a big white beard. A tiny hamster Santa. 18.35-21.79
    o = []; shop(o, t)
    bx, by, bz = 0.9, 1.17, -3.15
    foam_bowl(o, T(bx, by, bz), 0.8)
    rise = eout((t - 18.6) / 0.5)
    B = T(bx, by + 0.2 + 0.25 * rise, bz)
    nood(o, B, face=HAM if t < 20.0 else GRIN, arms=0.3 + 0.7 * (t > 21.2), bk=1.0 if t > 18.6 else 0.0, hat=back((t - 21.2) / 0.35) if t > 21.2 else 0.0,
         bounce=0.08 * pulse(t, 20.15, 0.3), t=t, scale=0.9)
    if t > 20.15: sparkle(o, (bx, by + 0.8, bz + 0.3), t, 6, 0.6, C('#FFF2B0'), 0.05)
    c = cam((0.9, 2.3, 1.6), (0.9, 1.5, -3.1), (0.9, 2.2, 1.0), (0.9, 1.6, -3.1), ease((t - 18.35) / 3.4), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def milo_h(t):   # Milo's hair tower (head units) during the haircut
    if t < 22.54: return 0.0
    if t < 24.71: return 2.25 * eout((t - 22.54) / 0.45)
    if t < 27.55: return 2.25
    if t < 27.88: return 1.5
    if t < 28.20: return 0.75
    return 0.0

def s08(t):  # I snorted. Fwoop! My hair shot up to the ceiling. 21.79-24.71
    o = []; shop(o, t)
    chair(o, MX, MZ); chair(o, YX, YZ)
    sn = pulse(t, 22.1, 0.3)
    Hd = seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': GRIN if t > 22.05 else BLUSH, 'squash': 1 - 0.06 * sn + 0.04 * pulse(t, 24.15, 0.3), **laugh(t, 0, 0.6 * (t > 22.05))}, t)
    h = milo_h(t)
    tower(o, Hd, h, MILO_HAIR)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=GRIN, bk=1.0, hat=1.0, t=t)
    if t > 24.15: puff(o, (MX, 5.3, 0.0), t, 24.15, 10, 0.7, 0.5)
    up = ramp(t, 22.6, 23.6)
    c = cam((MX, 2.9, 7.4), (MX, 2.5, 0.0), (MX, 2.2, 7.8), (MX, 4.0, 0.0), up, fov=44 + 4 * up, t=t, shake=0.08 * pulse(t, 22.54, 0.4) + 0.05 * pulse(t, 24.15, 0.3))
    return o, c, ENV_SHOP, {}

S9 = (27.55, 27.88, 28.20)
def s09(t):  # The barber, Mister Trim, grabbed bigger scissors. Snip, snip, snip! 24.71-28.65
    o = []; shop(o, t)
    chair(o, MX, MZ); chair(o, YX, YZ)
    Hd = seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': SHOCK if t > 27.4 else BLUSH}, t)
    tower(o, Hd, milo_h(t), MILO_HAIR)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=HAM, bk=1.0, hat=1.0, t=t)
    big = 1.0 + 1.3 * back((t - 26.6) / 0.4) if t > 26.6 else 1.0
    trim(o, MX - 1.25, MZ - 0.3, {'aR': -2.5 - 0.3 * (t > 27.3), 'sR': 0.2, 'face': SMUG if t < 26.3 else DETER}, t, S9, big, ry=0.6)
    for i, a in enumerate(S9): clumps(o, (MX, SEAT_Y + 2.6 + 1.6 - 0.6 * i, MZ), t, a, MILO_HAIR, 12)
    hair_floor(o, MX, 0.6, 10 + 8 * sum(t > a for a in S9), MILO_HAIR, 9, 1.6)
    if t < 26.2:
        c = cam((MX - 1.0, 3.6, 8.5), (MX - 0.8, 3.3, -0.3), (MX - 1.0, 3.5, 7.8), (MX - 0.8, 3.3, -0.3), ease((t - 24.71) / 1.5), fov=44, t=t)
    else:
        c = cam((MX - 0.5, 3.4, 9.6), (MX - 0.5, 3.4, 0.0), (MX - 0.5, 3.1, 8.8), (MX - 0.5, 3.0, 0.0), ease((t - 26.2) / 2.4), fov=46, t=t,
                shake=0.04 * sum(pulse(t, a, 0.2) for a in S9))
    return o, c, ENV_SHOP, {}

def s10(t):  # I bit my lip. I thought about sad things. Wet socks. Cold soup. 28.65-32.60
    o = []; shop(o, t)
    chair(o, MX, MZ); chair(o, YX, YZ)
    hold = t > 29.35
    seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': DETER if hold else GRIN, 'squash': 1 + 0.012 * math.sin(t * 40) * hold}, t)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=GRIN, bk=1.0, hat=1.0, arms=0.3 + 0.6 * abs(math.sin(t * 4)), t=t)
    ic = 'sock' if t < 31.8 else 'soup'
    bubble(o, mhead(), ic, back((t - 31.3) / 0.3) if t > 31.3 else 0, -1, t, 1.0 + 0.1 * pulse(t, 32.14, 0.3))
    c = cam((MX, 2.9, 7.6), (MX, 2.6, 0.0), (MX, 3.0, 7.0), (MX, 2.8, 0.0), ease((t - 28.65) / 3.9), fov=42, t=t)
    return o, c, env_mix(ENV_SHOP, ENV_DIM, ramp(t, 30.5, 31.3)), {}

def s11(t):  # Then the door slammed open. Mayor Hush. 32.60-34.97  (LOW ANGLE)
    o = []; shop(o, t, door=back((t - 33.85) / 0.25) if t > 33.85 else 0.0)
    if t < 34.1:
        chair(o, MX, MZ); chair(o, YX, YZ)
        seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': DETER if t < 33.9 else SHOCK, 'yaw': 0.5 * ramp(t, 33.95, 34.1)}, t)
        c = cam((1.8, 3.0, 6.5), (3.6, 2.0, -3.5), (2.2, 3.0, 5.8), (4.2, 1.8, -3.5), ease((t - 32.6) / 1.5), fov=44, t=t, shake=0.08 * pulse(t, 33.92, 0.35))
        return o, c, ENV_SHOP, {}
    person(o, 'mayor', 'mayor', T(4.6, 0, -3.0), {**idle(t), 'face': ANGRY}, t)
    c = cam((3.6, 0.5, 3.2), (4.6, 3.0, -3.0), (3.7, 0.45, 2.7), (4.6, 3.2, -3.0), ease((t - 34.1) / 0.9), fov=52, t=t, roll=0.06)
    return o, c, ENV_DIM, {}

def s12(t):  # "Nobody laughs today," he said. "My calendar photo must be perfect." 34.97-39.07
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    if t < 37.0:
        person(o, 'mayor', 'mayor', T(2.4, 0, -0.6) @ RY(-0.4), {**idle(t), 'face': ANGRY, 'aR': -1.6 * ramp(t, 35.3, 35.6), 'sR': 0.1, 'nod': 0.1 * pulse(t, 35.58, 0.3)}, t)
        c = cam((1.4, 0.6, 5.2), (2.2, 3.2, -0.6), (1.2, 0.55, 4.7), (2.2, 3.3, -0.6), ease((t - 34.97) / 2.0), fov=50, t=t, roll=0.05)
        return o, c, ENV_DIM, {}
    # holds up the calendar
    person(o, 'mayor', 'mayor', T(2.4, 0, -0.6) @ RY(-0.4), {**idle(t), 'face': SMUG if t < 38.3 else ANGRY, 'aL': -1.5, 'aR': -1.5, 'sL': 0.1, 'sR': 0.1}, t)
    Mc = T(2.4, 0, -0.6) @ RY(-0.4) @ T(0, 2.1, 1.0)
    box(o, Mc, 0.6, 0.45, 0.02, WHITE, 0.02, 0.3)
    box(o, Mc @ T(0, 0.38, 0.02), 0.6, 0.08, 0.01, RED, 0.01, 0.3)
    for i in range(12): box(o, Mc @ T(-0.42 + 0.17 * (i % 6), 0.12 - 0.22 * (i // 6), 0.025), 0.06, 0.07, 0.005, C('#9AA3B5'), 0.005, 0.2, shadow=False)
    sparkle(o, (2.6, 2.6, 0.6), t, 5, 0.7, C('#FFF2B0'), 0.05)
    c = cam((1.9, 2.6, 6.4), (2.5, 2.5, -0.6), (1.9, 2.6, 5.8), (2.5, 2.5, -0.6), ease((t - 37.0) / 2.0), fov=42, t=t)
    return o, c, ENV_DIM, {'flash': flashk(t, 37.62) * 0.4}

def s13(t):  # He took off his top hat. He was totally bald. 39.07-41.67
    o = []; shop(o, t, door=1.0)
    off = ramp(t, 39.9, 40.3)
    R = T(2.4, 0, -0.6) @ RY(-0.3)
    if off < 0.5:
        Hd = person(o, 'mayor', 'mayor', R, {**idle(t), 'face': ANGRY, 'aR': -2.6 * ramp(t, 39.4, 39.9), 'sR': 0.3}, t)
    else:
        Hd = person(o, 'mayor', 'baldmayor', R, {**idle(t), 'face': ANGRY if t < 41.0 else SMUG, 'aR': -2.6 + 1.0 * ramp(t, 40.4, 40.8), 'sR': 0.3}, t)
        # hat lifted up beside his head
        hk = ramp(t, 40.0, 40.4)
        H = T(2.4 + 0.85 * hk, 3.35 + 0.7 * hk, -0.45) @ RZ(-0.3 * hk)
        cyl(o, H @ S(0.68, 0.045, 0.68), C('#18181C'), 0.7)
        cyl(o, H @ T(0, 0.45, 0) @ S(0.45, 0.45, 0.45), C('#18181C'), 0.7)
        cyl(o, H @ T(0, 0.15, 0) @ S(0.46, 0.09, 0.46), C('#7A1FD1'), 0.6)
        if t > 41.2:
            sparkle(o, (2.4, 3.55, -0.2), t, 6, 0.45, C('#FFFFFF'), 0.07)
    c = cam((2.1, 3.5, 6.2), (2.4, 3.0, -0.6), (2.15, 3.5, 5.6), (2.4, 3.1, -0.6), ease((t - 39.07) / 2.6), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def s14(t):  # And he sat down right next to me. 41.67-43.51
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    sit = ramp(t, 42.0, 42.6)
    x = 2.4 + (YX - 2.4) * sit; z = -0.6 + (YZ + 0.6) * sit
    if sit < 1:
        person(o, 'mayor', 'baldmayor', T(x, SEAT_Y * sit, z) @ RY(-0.5 * (1 - sit)), {**walk(t, 6, 0.4 * (1 - sit)), 'face': SMUG, 'lL': -1.45 * sit, 'lR': -1.45 * sit}, t)
    else:
        seated(o, 'mayor', 'baldmayor', YX, YZ, {**idle(t), 'face': SMUG}, t, cape_on=True)
    seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': SHOCK if t > 43.0 else DETER, 'yaw': -0.5 * ramp(t, 42.9, 43.2)}, t)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=HAM, bk=1.0, hat=1.0, t=t)
    c = cam((0.0, 3.2, 10.0), (0.0, 2.5, 0.0), (0.0, 3.1, 9.2), (0.0, 2.5, 0.0), ease((t - 41.67) / 1.8), fov=44, t=t)
    return o, c, ENV_SHOP, {}

def s15(t):  # Noodle looked at that shiny head... and slid across it like an ice rink. 43.51-47.37
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    Hm = seated(o, 'mayor', 'baldmayor', YX, YZ, {**idle(t), 'face': SMUG if t < 46.0 else SHOCK}, t)
    seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': SHOCK if t > 45.6 else DETER, 'yaw': -0.4}, t)
    top = SEAT_Y + (0.92 + 0.98 + 0.34 + 0.34) * 1.25
    if t < 45.4:
        nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ) @ RY(-0.6), face=HAM, bk=1.0, hat=1.0, t=t)
        sparkle(o, (YX, top + 0.1, 0.2), t, 5, 0.4, C('#FFFFFF'), 0.06 * ramp(t, 44.6, 44.9))
        c = cam((0.0, 3.4, 7.8), (0.0, 3.0, 0.0), (-0.1, 3.4, 7.0), (-0.1, 3.0, 0.0), ease((t - 43.51) / 1.9), fov=42, t=t)
    else:
        jump = ramp(t, 45.4, 45.75); sl = ramp(t, 45.75, 47.0)
        x = (MX + 0.62) + (YX - 0.55 - MX - 0.62) * jump + 1.1 * sl
        y = (SEAT_Y + 1.95) + (top - SEAT_Y - 1.95) * jump + 0.5 * math.sin(math.pi * jump) - 0.25 * max(0, sl - 0.85) * 4
        nood(o, T(x, y, MZ + 0.05) @ RZ(-0.15 * sl), face=HAMSHOUT, arms=1.0, bk=1.0, hat=1.0, t=t)
        if sl > 0: sparkle(o, (x - 0.3, y + 0.2, 0.3), t, 5, 0.35, C('#BFEFFF'), 0.05)
        c = cam((YX - 0.2, 3.5, 6.4), (YX, 3.1, 0.0), (YX + 0.1, 3.5, 5.8), (YX + 0.1, 3.1, 0.0), ease((t - 45.4) / 2.0), fov=42, t=t)
    return o, c, ENV_SHOP, {}

PF = 50.16
SNZ = 47.97
def s16(t):  # Then he sneezed foam all over the mayor and yelled, "Papa frita!" 47.37-50.95
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    fk = ramp(t, SNZ, SNZ + 0.25)
    Hm = seated(o, 'mayor', 'baldmayor', YX, YZ, {**idle(t), 'face': VSHOCK if t > SNZ else SHOCK, 'squash': 1 - 0.05 * pulse(t, SNZ, 0.3)}, t)
    foam_blobs(o, Hm, fk)
    pf = pulse(t, PF, 0.5) + pulse(t, PF + 0.3, 0.5)
    nood(o, T(YX + 0.95, SEAT_Y + 1.6 + 0.15 * pf, YZ + 0.3) @ RY(-0.5), face=HAMSHOUT if (SNZ - 0.4 < t < SNZ + 0.2 or t > PF - 0.1) else HAM,
         arms=1.0 if t > PF - 0.1 else 0.3, sq=1 + 0.2 * pf - 0.15 * pulse(t, SNZ, 0.3), bk=1.0 - fk * 0.7, hat=1.0, t=t)
    sneeze_spray(o, (YX + 0.8, SEAT_Y + 1.85, YZ + 0.5), t, SNZ, -1.0)
    puff(o, (YX + 0.3, SEAT_Y + 2.7, YZ + 0.3), t, SNZ + 0.05, 14, 0.8, 0.6)
    if t > PF: sparkle(o, (YX + 0.95, SEAT_Y + 2.4, YZ + 0.3), t, 7, 0.8, C('#FFD23F'), 0.08)
    if t < 49.6:
        c = cam((YX + 0.3, 3.2, 7.2), (YX + 0.3, 2.9, 0.0), (YX + 0.3, 3.1, 6.6), (YX + 0.3, 2.9, 0.0), ease((t - 47.37) / 2.2), fov=42, t=t, shake=0.06 * pulse(t, SNZ, 0.4))
    else:
        c = cam((YX + 1.2, 2.5, 4.4), (YX + 0.9, 2.25, 0.3), (YX + 1.2, 2.5, 3.9), (YX + 0.9, 2.3, 0.3), ease((t - 49.6) / 1.35), fov=42, t=t, shake=0.06 * pf)
    return o, c, ENV_SHOP, {}

BOOM = 52.58
def s17(t):  # That was it. The whole shop exploded laughing. 50.95-53.60
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    lk = t > BOOM - 0.1
    g = eout((t - BOOM) / 0.6) if lk else 0.0
    bench_folks(o, t, (0.5 + 2.2 * g, 0.7 + 2.4 * g), (GRIN, GRIN) if lk else (SHOCK, SHOCK), 1.5 * lk)
    Hd = seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': GRIN if lk else SHOCK, **laugh(t, 0, 1.5 * lk)}, t)
    tower(o, Hd, 2.6 * g, MILO_HAIR)
    Hm = seated(o, 'mayor', 'baldmayor', YX, YZ, {**idle(t), 'face': VSHOCK}, t)
    foam_blobs(o, Hm, 1.0)
    trim(o, 2.6, -1.0, {'face': GRIN if lk else SHOCK, 'aR': -1.8, **laugh(t, 2, 0.6 * lk)}, t, (), 1.0, ry=-0.5)
    nood(o, T(MX + 0.62, SEAT_Y + 1.95, MZ), face=GRIN if lk else HAMSHOUT, arms=1.0, bk=0.3, hat=1.0, bounce=0.1 * abs(math.sin(t * 9)) * lk, t=t)
    c = cam((-0.4, 3.6, 12.5), (-0.4, 3.0, -0.8), (-0.4, 3.9, 11.4), (-0.4, 3.3, -0.8), ease((t - 50.95) / 2.6), fov=48, t=t, shake=0.1 * pulse(t, BOOM, 0.5))
    return o, c, ENV_SHOP, {}

def hair_river(o, pts, t, col=MILO_HAIR, r=0.75, seed=5):
    rnd = random.Random(seed)
    for i, (x, y, z) in enumerate(pts):
        w = 0.15 * math.sin(t * 3 + i * 0.7)
        sph(o, T(x + w, y, z) @ S(r * (0.85 + 0.3 * rnd.random()), r * 0.75, r * (0.85 + 0.3 * rnd.random())), col, 0.45)

def s18(t):  # Hair everywhere. Out the door. Down the street. 53.60-55.90
    o = []
    if t < 54.7:   # inside: hair fills the shop
        shop(o, t, door=1.0)
        k = ramp(t, 53.6, 54.5)
        rnd = random.Random(3)
        pts = []
        for i in range(int(14 + 30 * k)):
            pts.append((rnd.uniform(-4.5, 4.5), rnd.uniform(0.4, 1.2 + 3.0 * k), rnd.uniform(-3.0, 1.5)))
        cols = [MILO_HAIR, CHARS['kid1']['hair'], CHARS['adult2']['hair'], CHARS['trim']['hair']]
        for j in range(4): hair_river(o, pts[j::4], t, cols[j], 0.7, j)
        c = cam((0.0, 3.0, 10.0), (0.0, 2.4, -1.0), (0.0, 3.3, 9.0), (0.0, 2.6, -1.0), ease((t - 53.6) / 1.1), fov=46, t=t)
        return o, c, ENV_SHOP, {}
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#8E8E96'), gloss=0.1)
    for s in (-1, 1): box(o, T(s * 5.0, 0.08, 0), 1.6, 0.08, 40, C('#D9D4CA'), 0.02, 0.2)
    house(o, -9.0, -2.0, C('#F6D365'), C('#C0392B'), 0.0)
    house(o, -9.0, 6.0, C('#9AD3F5'), C('#34495E'), 0.0)
    house(o, 9.0, 4.0, C('#F7A6B8'), C('#8E2E4C'), 0.0)
    # barbershop front at the far end
    box(o, T(0, 2.5, -9.0), 4.5, 2.5, 1.5, C('#9ED9C4'), 0.05, 0.2)
    box(o, T(0, 5.2, -9.0), 4.7, 0.25, 1.7, C('#C8202F'), 0.05, 0.4)
    box(o, T(0, 1.3, -7.48), 0.8, 1.3, 0.03, C('#3A2416'), 0.02, 0.3)
    pole(o, T(-2.0, 0.9, -7.3), t)
    L = 3 + int(26 * ramp(t, 54.75, 55.8))
    pts = [(0.4 * math.sin(i * 0.5), 0.75, -7.2 + i * 0.75) for i in range(L)]
    hair_river(o, pts, t, MILO_HAIR, 0.95)
    for i in range(L // 2): sph(o, T(1.0 * math.sin(i * 0.9 + 1), 1.3, -7.0 + i * 1.5) @ S(0.55), CHARS['adult2']['hair'], 0.45)
    car(o, T(3.5, 0, 2.0) @ RY(math.pi), C('#3B7BE2'))
    c = cam((0.0, 8.5, 12.0), (0.0, 0.5, -3.0), (0.0, 8.0, 11.0), (0.0, 0.5, -2.0), ease((t - 54.7) / 1.2), fov=48, t=t)
    return o, c, ENV_DAY, {}

S19 = (56.3, 56.5, 56.7, 56.9, 57.1, 57.3, 57.5)
def s19(t):  # Mister Trim couldn't keep up... so he laughed too. 55.90-59.00
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ)
    lk = t > 58.2
    Hd = seated(o, 'milo', 'milo', MX, MZ, {**idle(t), 'face': GRIN, **laugh(t, 0, 1.2)}, t)
    tower(o, Hd, 2.6 + 0.3 * math.sin(t * 3), MILO_HAIR)
    for a in S19: clumps(o, (MX, SEAT_Y + 4.0, MZ), t, a, MILO_HAIR, 6, 0.9)
    trim(o, MX + 1.3, MZ + 0.3, {'face': GRIN if lk else DETER, 'aR': -2.5 + 0.4 * math.sin(t * 22) * (not lk), 'sR': 0.3, **laugh(t, 1, 1.4 * lk)},
         t, S19, 1.6, hair_h=1.8 * eout((t - 58.3) / 0.45) if lk else 0.0, ry=-0.5)
    hair_floor(o, MX + 0.5, 0.6, 50, MILO_HAIR, 11, 2.5)
    c = cam((0.0, 3.4, 9.0), (-0.1, 3.0, 0.0), (0.0, 3.3, 8.2), (0.1, 3.2, 0.0), ease((t - 55.9) / 3.1), fov=44, t=t, shake=0.05 * pulse(t, 58.3, 0.4))
    return o, c, ENV_SHOP, {}

def s20(t):  # And the mayor? He laughed for the very first time. 59.00-61.56
    o = []; shop(o, t, door=1.0)
    chair(o, MX, MZ); chair(o, YX, YZ)
    lk = t > 59.95
    Hm = seated(o, 'mayor', 'baldmayor', YX, YZ, {**idle(t), 'face': SMUG if not lk else GRIN, **laugh(t, 0, 1.3 * lk)}, t)
    foam_blobs(o, Hm, 1.0 - ramp(t, 59.0, 59.6))
    k = eout((t - 60.3) / 0.9) if t > 60.3 else 0.0
    long_hair(o, Hm, k, 1.6, MAYOR_HAIR, t)
    if t > 61.0: sparkle(o, (YX, SEAT_Y + 3.4, YZ), t, 7, 0.9, C('#FFF2B0'), 0.07)
    c = cam((YX, 3.3, 7.2), (YX, 3.1, 0.0), (YX, 3.2, 6.4), (YX, 3.0, 0.0), ease((t - 59.0) / 2.6), fov=42, t=t)
    return o, c, env_mix(ENV_SHOP, ENV_GLOW, ramp(t, 60.3, 61.2)), {}

def s21(t):  # Now he has the longest, shiniest hair in town. He loves it. 61.56-64.81
    o = []; shop(o, t, door=1.0, ceiling=False)
    hair_floor(o, 0, 0.6, 40, MILO_HAIR, 12, 3.5)
    fl = pulse(t, 64.2, 0.6)
    R = T(0.3, 0, 1.0)
    Hm = person(o, 'mayor', 'baldmayor', R, {**idle(t), 'face': BLUSH if t > 63.9 else GRIN, 'yaw': 0.35 * math.sin(t * 2), 'tilt': 0.25 * fl, 'aR': -1.2 * (t > 63.9), 'sR': 0.4}, t)
    long_hair(o, Hm, 1.0, 1.95 + 0.4 * ramp(t, 61.6, 62.8), MAYOR_HAIR, t * 1.5 + 2 * fl)
    sparkle(o, (0.3, 2.6, 1.0), t, 9, 1.1, C('#FFF2B0'), 0.08)
    if t > 63.3: sparkle(o, (0.3, 3.4, 1.0), t + 1, 6, 0.6, C('#FFFFFF'), 0.06)
    c = cam((0.3, 2.4, 9.6), (0.3, 2.2, 1.0), (0.6, 2.9, 7.6), (0.3, 2.8, 1.0), ease((t - 61.56) / 3.2), fov=44, t=t)
    return o, c, ENV_GLOW, {}

def frame3d(o, cam_eye, tgt, dist=2.2, w=0.62, h=0.95, col=GOLD):
    e = np.array(cam_eye, 'f4'); g = np.array(tgt, 'f4'); d = (g - e) / np.linalg.norm(g - e)
    p = e + d * dist
    M = T(*p)
    b = 0.06
    box(o, M @ T(0, h, 0), w + b, b, 0.02, col, 0.01, 0.7, shadow=False)
    box(o, M @ T(0, -h, 0), w + b, b, 0.02, col, 0.01, 0.7, shadow=False)
    for s in (-1, 1): box(o, M @ T(s * w, 0, 0), b, h, 0.02, col, 0.01, 0.7, shadow=False)

def s22(t):  # His calendar photo was perfect. 64.81-66.67
    o = []; shop(o, t, door=1.0, ceiling=False)
    R = T(0.0, 0, 0.6)
    Hm = person(o, 'mayor', 'baldmayor', R, {**idle(t), 'face': GRIN, 'tilt': 0.12}, t)
    long_hair(o, Hm, 1.0, 2.35, MAYOR_HAIR, t)
    xtree(o, 1.6, -0.6, 1.0, t)
    sparkle(o, (0.0, 3.0, 0.6), t, 7, 0.9, C('#FFF2B0'), 0.07)
    e, g = (0.0, 2.6, 7.2), (0.0, 2.4, 0.6)
    if t > 65.7: frame3d(o, e, g, 2.2, 0.42 * back((t - 65.7) / 0.3), 0.74 * back((t - 65.7) / 0.3))
    c = cam(e, g, e, g, 0.0, fov=42, t=t, sway=0.3)
    return o, c, ENV_GLOW, {'flash': flashk(t, 65.63)}

S23 = (69.59, 69.93, 70.27)
def s23(t):  # Mine was one giant ball of hair with two eyes. Snip, snip, snip? 66.67-70.72
    o = []; shop(o, t, door=1.0, ceiling=False)
    hair_floor(o, 0, 0.6, 30, MILO_HAIR, 13, 3.5)
    pb = 1 + 0.04 * math.sin(t * 2) + 0.06 * pulse(t, 69.26, 0.3)
    cx, cy, cz = 0.0, 1.75, 0.8
    sph(o, T(cx, cy, cz) @ S(1.75 * pb), MILO_HAIR, 0.4)
    rnd = random.Random(4)
    for i in range(26):
        a = rnd.random() * 6.28; b = rnd.uniform(-1.2, 1.2)
        if math.sin(a) * math.cos(b) > 0.35: continue
        sph(o, T(cx + math.cos(a) * math.cos(b) * 1.7 * pb, cy + math.sin(b) * 1.65 * pb, cz + math.sin(a) * math.cos(b) * 1.7 * pb) @ S(0.35), MILO_HAIR, 0.4)
    blink = 0.15 if (t % 2.3) < 0.12 else 1.0
    for s in (-1, 1):
        sph(o, T(cx + s * 0.42, cy + 0.25, cz + 1.66) @ S(0.3, 0.36 * blink, 0.14), WHITE, 0.6)
        sph(o, T(cx + s * 0.38, cy + 0.22, cz + 1.78) @ S(0.13, 0.17 * blink, 0.06), INK, 0.6)
    for s in (-1, 1): box(o, T(cx + s * 0.4, 0.25, cz + 0.6), 0.21, 0.09, 0.25, WHITE, 0.07, 0.5)
    nood(o, T(cx, cy + 1.7, cz), face=HAM if t < 69.4 else SHOCK, bk=0.0, hat=1.0, t=t, scale=0.7)
    if t > 69.3:
        trim(o, 2.2, 0.6, {'face': SHOCK, 'aR': -2.2, 'sR': 0.3}, t, S23, 0.6, ry=-0.6)
    e, g = (0.0, 2.3, 9.0), (0.0, 2.1, 0.8)
    if 67.0 < t < 69.3: frame3d(o, e, g, 2.2, 0.42, 0.74, C('#8A5233'))
    if t < 69.3:
        c = cam(e, g, e, g, 0.0, fov=44, t=t, sway=0.3)
    else:
        c = cam((0.8, 2.6, 8.8), (0.8, 2.2, 0.8), (0.9, 2.5, 8.2), (0.9, 2.2, 0.8), ease((t - 69.3) / 1.4), fov=46, t=t)
    return o, c, ENV_SHOP, {'flash': flashk(t, 67.14)}

def s24(t):  # Mom framed it anyway. 70.72-72.18
    o = []
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#C8A27C'), gloss=0.2)
    box(o, T(0, 2.7, -2.5), 7, 2.7, 0.12, C('#F2D9B8'), 0.03, 0.2)
    xtree(o, -2.4, -1.6, 1.2, t)
    hang = ramp(t, 71.0, 71.6)
    F = T(0.6, 3.0 - 0.5 * (1 - hang), -2.3)
    box(o, F, 0.75, 0.95, 0.06, GOLD, 0.04, 0.7)
    box(o, F @ T(0, 0, 0.05), 0.62, 0.82, 0.01, C('#BFE3FF'), 0.01, 0.3)
    sph(o, F @ T(0, -0.1, 0.06) @ S(0.5, 0.5, 0.05), MILO_HAIR, 0.4)
    for s in (-1, 1):
        sph(o, F @ T(s * 0.13, -0.02, 0.12) @ S(0.08, 0.1, 0.02), WHITE, 0.5)
        sph(o, F @ T(s * 0.12, -0.03, 0.14) @ S(0.04, 0.05, 0.01), INK, 0.5)
    person(o, 'mom', 'mom', T(1.6, 0, -0.9) @ RY(-0.7), {**idle(t), 'face': GRIN if t > 71.6 else HAPPY, 'aL': -2.2 * (1 - ramp(t, 71.6, 71.9)), 'aR': -2.2 * (1 - ramp(t, 71.6, 71.9)), 'sL': 0.2, 'sR': 0.2}, t)
    c = cam((0.7, 2.7, 6.8), (0.7, 2.5, -2.3), (0.7, 2.7, 6.2), (0.7, 2.6, -2.3), ease((t - 70.72) / 1.5), fov=44, t=t)
    return o, c, ENV_ROOM, {}

def s25(t):  # What would make you laugh? 72.18-73.84
    o = []; shop(o, t, door=1.0)
    Hd = person(o, 'milo', 'milo', T(0, 0, 2.2), {**idle(t), 'face': GRIN, 'aR': -1.55, 'sR': 0.15, 'tilt': 0.1}, t)
    tower(o, Hd, 0.9, MILO_HAIR)
    nood(o, T(0.68, 1.86, 2.18), face=GRIN, bk=1.0, hat=1.0, t=t)
    c = cam((0.0, 2.9, 10.2), (0.0, 2.4, 2.2), (0.0, 2.9, 9.4), (0.0, 2.4, 2.2), ease((t - 72.18) / 1.7), fov=42, t=t)
    return o, c, ENV_SHOP, {}

def s26(t):  # end card 73.84-77.14: everyone laughing, hair growing, confetti
    o = []; shop(o, t, door=1.0)
    g = 0.6 + 0.5 * math.sin(t * 2)
    Hd = person(o, 'milo', 'milo', T(-1.0, 0, 2.0), {**idle(t), **laugh(t), 'face': GRIN}, t)
    tower(o, Hd, 1.2 + g, MILO_HAIR)
    Hm = person(o, 'mayor', 'baldmayor', T(1.1, 0, 1.6), {**idle(t, 1), **laugh(t, 1), 'face': GRIN}, t)
    long_hair(o, Hm, 1.0, 2.2, MAYOR_HAIR, t)
    nood(o, T(-0.32, 1.86, 1.98), face=GRIN, bk=1.0, hat=1.0, t=t)
    confetti(o, (0, 7, 0), t - 73.84, n=70, seed=4, spread=6)
    c = cam((0, 3.6, 11.5), (0, 3.0, 1.8), (0, 3.6, 10.5), (0, 3.0, 1.8), ease((t - 73.84) / 3.3), fov=44, t=t)
    return o, c, ENV_SHOP, {}

B = [0.0, 2.78, 6.46, 10.03, 13.24, 15.38, 18.35, 21.79, 24.71, 28.65, 32.60, 34.97, 39.07, 41.67, 43.51, 47.37, 50.95,
     53.60, 55.90, 59.00, 61.56, 64.81, 66.67, 70.72, 72.18, 73.84, 77.14]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24, s25, s26]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 77.14
CATCHPHRASE = ['Snip,', 'snip,', 'snip!']
BIG_PHRASES = [['Papa', 'frita!'], ['Snip,', 'snip,', 'snip?'], ['What', 'would', 'make', 'you', 'laugh?']]
EPISODE = 12
