import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 8: "In this town, when you sneeze, you swap heads with whoever is closest."
# Shape: school picture day in the gym (new setting). Milo has a cold; Mayor Hush barges in for the newspaper photo.
# His feather makes Noodle sneeze -> mayor gets a hamster head, Noodle the mayor's head (top hat and all).
# Milo sneezes -> Milo gets the hamster head, the mayor gets Milo's. Photo "Papa frita!" -> front page; the town
# loves the cute mayor, he wants picture day every week (mayor accidentally wins). Last sneeze: Milo ends up with
# the mayor's head and top hat, Noodle is a hamster again.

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
CHARS['photog'] = dict(CHARS['adult1'], shirt=C('#26262E'), pants=C('#3A3A48'), hair=C('#2A1A10'), hairstyle='short', scale=1.1)
CHARS['dad'] = dict(CHARS['adult1'], shirt=C('#3C9E5A'), hair=C('#4A2E1A'), hairstyle='short')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#E85D9A'), hair=C('#C7652C'), hairstyle='long')
FUR = C('#E9A458'); CREAM = C('#FFF1D6'); PINK = C('#FF6FA8')

# ---------------------------------------------------------------- heads & hybrids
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

# ---------------------------------------------------------------- sets & props
def tripod_cam(o, x, z, ry=0.0, flash=0.0, h=1.7):
    R = T(x, 0, z) @ RY(ry)
    for a in (0, 2.1, 4.2):
        box(o, R @ T(math.sin(a) * 0.3, h / 2, math.cos(a) * 0.3) @ RX(-0.17 * math.cos(a)) @ RZ(0.17 * math.sin(a)), 0.03, h / 2, 0.03, C('#2A2A2A'), 0.02, 0.6)
    box(o, R @ T(0, h + 0.25, 0), 0.38, 0.25, 0.22, C('#1E1E24'), 0.05, 0.6)
    cyl(o, R @ T(0, h + 0.22, 0.3) @ RX(math.pi / 2) @ S(0.16, 0.18, 0.16), C('#3A3A44'), 0.8)
    cyl(o, R @ T(0, h + 0.22, 0.49) @ RX(math.pi / 2) @ S(0.12, 0.01, 0.12), C('#6FA8FF'), 0.95, 0.4)
    box(o, R @ T(0.18, h + 0.62, 0), 0.14, 0.1, 0.1, C('#DDDDDD'), 0.03, 0.6, emis=6.0 * flash)

def gym(o, risers=True, banner=True, front=False):
    ground(o, T(0, -0.1, 0) @ S(30, 0.1, 30), C('#D9A86C'), checker=1.2, gloss=0.45)
    box(o, T(0, 4.5, -6.5), 14, 4.5, 0.2, C('#F2D9A6'), 0.02, 0.1)
    box(o, T(-9, 4.5, 0), 0.2, 4.5, 12, C('#BFE3D9'), 0.02, 0.1)
    box(o, T(9, 4.5, 0), 0.2, 4.5, 12, C('#BFE3D9'), 0.02, 0.1)
    # court lines
    box(o, T(0, 0.005, 2.0), 8, 0.005, 0.05, C('#FFFFFF'), 0.0, 0.2, shadow=False)
    # photo backdrop (blue cloth on a frame)
    box(o, T(0, 3.0, -5.6), 5.2, 3.0, 0.06, C('#4F7FD8'), 0.03, 0.15)
    box(o, T(0, 6.05, -5.55), 5.4, 0.08, 0.08, C('#BBBBBB'), 0.03, 0.7)
    if banner:
        for i in range(12):
            cone(o, T(-5 + i * 0.9, 5.6 - 0.3 * math.sin(math.pi * i / 11), -5.4) @ RX(math.pi) @ S(0.2, 0.28, 0.03),
                 [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#B45CFF')][i % 4], 0.4, 0.15, shadow=False)
    if risers:
        for i, (y, z) in enumerate(((0.3, -2.4), (0.6, -3.3), (0.9, -4.2))):
            box(o, T(0, y / 2 + 0.0, z), 4.2, y / 2, 0.45, C('#8C5A34'), 0.03, 0.5)
    if front: box(o, T(0, 4.5, 10.0), 14, 4.5, 0.2, C('#F2D9A6'), 0.02, 0.1)
    if front: box(o, T(-3.0, 1.6, 9.85), 1.2, 1.6, 0.06, C('#C0392B'), 0.03, 0.5)
    # basketball hoop on the side wall
    box(o, T(-8.7, 5.0, -1), 0.05, 0.6, 0.9, C('#FFFFFF'), 0.02, 0.5)
    tor(o, T(-8.2, 4.4, -1) @ S(0.35, 0.35, 0.35), C('#FF6A1A'), 0.6)

ROW = [((-1.6, 0.3, -2.4), 'kid1'), ((1.6, 0.3, -2.4), 'kid3'), ((-0.8, 0.6, -3.3), 'kid2'), ((0.8, 0.6, -3.3), 'girl'), ((0.0, 0.9, -4.2), 'friend')]
def kids(o, t, face=GRIN, cheer=0.0, turn=0.0):
    for i, (p, nm) in enumerate(ROW):
        hop = abs(math.sin(t * 8 + i)) * 0.25 * cheer
        person(o, nm, nm, T(p[0], p[1] + hop, p[2]) @ RY(turn * (0.4 if p[0] < 0 else -0.4)),
               {**idle(t, i), 'face': face, 'aL': -2.6 * cheer, 'aR': -2.6 * cheer, 'sL': 0.3 * cheer + 0.08, 'sR': 0.3 * cheer + 0.08}, t)

def newspaper_frame(o, z, k=1.0):
    """big newspaper page with a window cut out where the photo is (you see the 3D group through it)"""
    paper = C('#F4F1E8'); ink = C('#3A3A3A')
    W_, H_ = 3.2, 4.6; cy = 2.6
    # border pieces around the window (window: x -2.4..2.4, y 1.2..4.0)
    box(o, T(0, cy + 1.95, z), W_, 0.85 - 0.0, 0.02, paper, 0.01, 0.2)       # top band
    box(o, T(0, 0.55, z), W_, 0.65, 0.02, paper, 0.01, 0.2)                  # bottom band
    for s in (-1, 1): box(o, T(s * 2.8, 2.6, z), 0.4, 1.4, 0.02, paper, 0.01, 0.2)
    # masthead + headline bars
    box(o, T(0, cy + 2.35, z + 0.03), 2.6, 0.22, 0.01, C('#1E1E1E'), 0.005, 0.2, shadow=False)
    box(o, T(0, cy + 1.75, z + 0.03), 2.9, 0.16, 0.01, C('#C0392B'), 0.005, 0.2, shadow=False)
    for i in range(4):
        box(o, T(-1.5 + (i % 2) * 3.0 * 0.5, 0.95 - i * 0.18, z + 0.03), 1.3, 0.04, 0.01, ink, 0.005, 0.2, shadow=False)
        box(o, T(1.5 - (i % 2) * 0.3, 0.95 - i * 0.18, z + 0.03), 1.1, 0.04, 0.01, ink, 0.005, 0.2, shadow=False)
    # photo frame line
    for s in (-1, 1):
        box(o, T(s * 2.4, 2.6, z + 0.025), 0.03, 1.4, 0.01, C('#111111'), 0.005, 0.2, shadow=False)
        box(o, T(0, 2.6 + s * 1.4, z + 0.025), 2.43, 0.03, 0.01, C('#111111'), 0.005, 0.2, shadow=False)

def set_square_lite(o):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#CFC6B8'), checker=1.5)
    for i, (x, z, wc, rc) in enumerate([(-7, -8, '#F6D365', '#C0392B'), (0, -10, '#9AD3F5', '#34495E'), (7, -8, '#F7A6B8', '#8E2E4C')]):
        house(o, x, z, C(wc), C(rc), w=3.6, h=3.4)
    for i, x in enumerate((-10, 10)): tree(o, x, -3, 1.2, seed=60 + i)
    lamp(o, -5, -2); lamp(o, 5, -2)

def kitchen(o):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), C('#E8D9C4'), checker=0.8, gloss=0.35)
    box(o, T(0, 4, -4.5), 9, 4, 0.2, C('#FFE3A3'), 0.02, 0.1)
    box(o, T(0, 0.9, -3.6), 4.5, 0.9, 0.7, C('#5FA8D3'), 0.04, 0.4)
    box(o, T(0, 1.84, -3.6), 4.6, 0.05, 0.75, C('#F4F4F4'), 0.02, 0.5)
    box(o, T(-5.5, 3.6, -4.35), 1.2, 1.0, 0.05, C('#BFE6FF'), 0.02, 0.9, emis=0.8)
    # breakfast table
    cyl(o, T(0, 1.0, 0.6) @ S(1.3, 0.05, 1.3), C('#FFFFFF'), 0.5)
    cyl(o, T(0, 0.5, 0.6) @ S(0.12, 0.5, 0.12), C('#888888'), 0.6)
    for x in (-0.5, 0.5):
        cyl(o, T(x, 1.08, 0.9) @ S(0.3, 0.03, 0.3), C('#F4F4F4'), 0.6)
        sph(o, T(x, 1.13, 0.9) @ S(0.12, 0.04, 0.12), C('#FFD23F'), 0.6)

# ---------------------------------------------------------------- scene timing
SW1 = 31.92   # Noodle's ah-choo: mayor <-> Noodle
SW2 = 51.42   # Milo's ah-choo: Milo <-> mayor
SW3 = 70.54   # last ah-choo: Milo <-> Noodle

MP = (1.55, 0, 2.2)    # mayor spot in the pose line
MI = (0.0, 0, 2.6)     # Milo spot
def noodle_on_shoulder(o, t, head='ham', face=HAM, wig=0.0, mx=0.0, mz=2.6, scale=0.9):
    return noodle(o, T(mx + 0.62, 2.02, mz + 0.05) @ S(scale), {'face': face, 'arms': 0.5 + 0.2 * math.sin(t * 6)}, head=head, t=t, wig=wig)

# ---------------------------------------------------------------- scenes
def s01(t):  # hook 0-3.84: two kids, sneeze, heads swap
    o = []; gym(o)
    sn = 1.3
    a_face = SCARED if t < sn else (VSHOCK if t < sn + 0.3 else SHOCK)
    sw = t > sn + 0.25
    person(o, 'kid1', 'kid2' if sw else 'kid1', T(-0.75, 0, 3.0) @ RY(0.35), {**idle(t), 'face': a_face, 'nod': -0.25 * ramp(t, 0.5, sn) + 0.35 * pulse(t, sn, 0.3)}, t)
    person(o, 'kid2', 'kid1' if sw else 'kid2', T(0.75, 0, 3.0) @ RY(-0.35), {**idle(t, 1), 'face': HAPPY if t < sn else SHOCK}, t)
    sneeze_spray(o, (-0.5, 2.3, 3.3), t, sn, 1.0)
    puff(o, (0, 2.3, 3.0), t, sn + 0.05, 16, 1.0, 0.7)
    if t > 2.3: sparkle(o, (0, 2.4, 3.0), t, 6, 1.1)
    c = cam((0.0, 2.2, 10.5), (0.0, 2.1, 3.0), (0.0, 2.3, 9.4), (0.0, 2.1, 3.0), ease(t / 3.8), fov=42, t=t, shake=0.05 * pulse(t, sn, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.12 * pulse(t, sn + 0.05, 0.3)}

def s02(t):  # mom sneezed at breakfast... now she has Dad's head 3.84-7.34
    o = []; kitchen(o)
    sn = 5.2
    sw = t > sn + 0.25
    person(o, 'mom', 'dad' if sw else 'mom', T(-0.8, 0, 2.2) @ RY(0.3), {**idle(t), 'face': (SCARED if t < sn else VSHOCK) if not sw else (SHOCK if t < 6.4 else GRIN), 'nod': -0.2 * ramp(t, 4.4, sn) + 0.3 * pulse(t, sn, 0.3), 'aR': -1.2, 'sR': -0.2}, t)
    person(o, 'dad', 'mom' if sw else 'dad', T(0.8, 0, 2.2) @ RY(-0.3), {**idle(t, 1), 'face': HAPPY if not sw else (VSHOCK if t < 6.4 else SHOCK), 'aR': -1.0 * sw, 'sR': 0.2}, t)
    sneeze_spray(o, (-0.5, 2.3, 2.6), t, sn, 1.0)
    puff(o, (0, 2.3, 2.3), t, sn + 0.05, 16, 1.0, 0.7)
    c = cam((0.0, 2.3, 10.0), (0.0, 2.0, 2.0), (0.0, 2.2, 9.0), (0.0, 2.1, 2.0), ease((t - 3.84) / 3.5), fov=42, t=t, shake=0.05 * pulse(t, sn, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.1 * pulse(t, sn + 0.05, 0.3)}

def s03(t):  # school picture day, everybody perfect 7.34-10.54
    o = []; gym(o)
    kids(o, t, GRIN if t < 9.0 else SMUG)
    tripod_cam(o, 0.0, 5.5, math.pi, flash=pulse(t, 9.9, 0.25))
    for i, (p, nm) in enumerate(ROW):
        if t > 9.5: sparkle(o, (p[0], p[1] + 2.5, p[2]), t + i, 3, 0.4, s=0.05)
    c = cam((0.0, 4.5, 15.0), (0.0, 2.2, -2.0), (0.0, 3.3, 11.0), (0.0, 2.3, -2.8), ease((t - 7.34) / 3.2), fov=46, t=t)
    return o, c, ENV_ROOM, {'flash': 0.25 * pulse(t, 9.9, 0.25)}

def s04(t):  # Except me. biggest cold 10.54-13.30
    o = []; gym(o)
    kids(o, t, SHOCK if t > 11.9 else GRIN, turn=ramp(t, 11.6, 12.0))
    shiver = 0.03 * math.sin(t * 40) * (t > 11.9)
    person(o, 'milo', 'milo', T(shiver, 0, 2.6), {**idle(t), 'face': SAD if t < 12.0 else SCARED, 'sL': 0.3, 'sR': 0.3, 'aL': -0.9, 'aR': -0.9}, t, nose=True)
    # a tissue box
    box(o, T(0.0, 1.55, 3.05), 0.18, 0.12, 0.12, C('#7FD3FF'), 0.03, 0.4)
    box(o, T(0.0, 1.72, 3.05), 0.08, 0.08, 0.02, C('#FFFFFF'), 0.02, 0.3)
    c = cam((0.0, 2.2, 9.3), (0.0, 2.05, 2.6), (0.0, 2.15, 8.6), (0.0, 2.05, 2.6), ease((t - 10.54) / 2.8), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s05(t):  # Red nose. Itchy nose. held every sneeze in 13.30-16.24
    o = []; gym(o)
    hold = ramp(t, 14.6, 14.9)
    pose = {**idle(t), 'face': SCARED if t < 14.6 else DETER, 'nod': -0.12 * pulse(t, 13.7, 0.4) - 0.12 * pulse(t, 14.35, 0.4),
            'aR': -2.3 * hold, 'sR': -0.55 * hold, 'squash': 1 + 0.05 * math.sin(t * 30) * (t > 15.2), 'bounce': 0.02 * abs(math.sin(t * 30)) * (t > 15.2)}
    person(o, 'milo', 'milo', T(0, 0, 3.0), pose, t, nose=True)
    noodle_on_shoulder(o, t, mz=3.0, face=SHOCK if t > 15.2 else HAM)
    glow = 0.5 + 0.5 * math.sin(t * 10)
    sph(o, T(0, 2.33, 3.43) @ S(0.12 + 0.03 * pulse(t, 13.45, 0.4)), C('#FF3B3B'), 0.6, 0.6 * glow, shadow=False)
    c = cam((0.2, 2.25, 9.6), (0.2, 2.15, 3.0), (0.2, 2.25, 8.8), (0.2, 2.15, 3.0), ease((t - 13.3) / 2.9), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s06(t):  # doors flew open. Mayor Hush. (LOW ANGLE) 16.24-18.48
    o = []; gym(o)
    door = ramp(t, 16.8, 17.15)
    for s in (-1, 1):
        box(o, T(s * (0.6 + 0.9 * door), 1.6, -1.0), 0.6 * (1 - 0.6 * door), 1.6, 0.06, C('#C0392B'), 0.03, 0.5)
    box(o, T(0, 3.25, -1.0), 1.3, 0.08, 0.1, C('#7A4E2D'), 0.03, 0.4)
    z = -1.2 + 2.2 * ramp(t, 17.3, 18.2)
    person(o, 'mayor', 'mayor', T(0, 0, z), {**(walk(t, 6.0, 0.45) if 17.3 < t < 18.2 else idle(t)), 'face': ANGRY if t < 17.9 else SMUG}, t, wig=0.5)
    c = cam((0.3, 0.6, 6.8), (0.0, 3.0, -0.5), (0.2, 0.5, 6.2), (0.0, 3.2, -0.2), ease((t - 16.24) / 2.2), fov=52, t=t, roll=-0.04, shake=0.06 * pulse(t, 16.85, 0.3))
    return o, c, env_mix(ENV_ROOM, ENV_GLOOM, 0.25), {'vig': 1.3, 'flash': 0.1 * pulse(t, 16.85, 0.25)}

def s07(t):  # "This photo goes in the newspaper. Make me look amazing." 18.48-21.78
    o = []; gym(o)
    pt = ramp(t, 20.3, 20.6)
    person(o, 'mayor', 'mayor', T(0, 0, 1.8), {**idle(t), 'face': ANGRY if t < 20.3 else SMUG, 'aR': -1.6 * ramp(t, 18.7, 19.0) * (1 - pt) - 2.4 * pt, 'sR': -0.25 + 0.4 * pt,
                                             'aL': -1.0 * pt, 'tilt': 0.1 * pt}, t, wig=0.4)
    if t > 20.5: sparkle(o, (0, 3.3, 1.8), t, 6, 1.0)
    c = cam((0.0, 2.7, 10.0), (0.0, 2.75, 1.8), (0.0, 2.7, 9.2), (0.0, 2.8, 1.8), ease((t - 18.48) / 3.3), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s08(t):  # fanciest top hat... giant fluffy feather 21.78-25.43
    o = []; gym(o)
    person(o, 'mayor', 'mayor', T(0, 0, 1.8), {**idle(t), 'face': SMUG, 'tilt': 0.08 * math.sin(t * 2), 'aR': -0.8 * ramp(t, 23.0, 23.4), 'sR': 0.2 + 0.9 * ramp(t, 23.0, 23.4)}, t, wig=1.0 + 1.5 * ramp(t, 24.0, 24.8))
    if t > 24.5: sparkle(o, (0.9, 4.0, 1.8), t, 5, 0.6, C('#FFB0D0'), 0.06)
    k = ease((t - 21.78) / 3.6)
    c = cam((0.0, 3.4, 10.0), (0.2, 3.3, 1.8), (0.3, 3.7, 8.0), (0.4, 3.7, 1.8), k, fov=40, t=t)
    return o, c, ENV_ROOM, {}

def s09(t):  # stood right next to my hamster, Noodle 25.43-27.93
    o = []; gym(o)
    kids(o, t, HAPPY)
    x = 3.5 - (3.5 - MP[0]) * ramp(t, 25.6, 26.6)
    person(o, 'mayor', 'mayor', T(x, 0, MP[2]) @ RY(-0.25), {**(walk(t, 6, 0.4) if t < 26.6 else idle(t)), 'face': SMUG}, t, wig=0.5)
    person(o, 'milo', 'milo', T(*MI), {**idle(t), 'face': SHOCK if t > 26.3 else HAPPY}, t, nose=True)
    noodle_on_shoulder(o, t, face=HAM if t < 27.2 else HAMSHOUT)
    c = cam((0.6, 2.9, 12.0), (0.7, 2.4, 1.5), (0.7, 2.8, 10.8), (0.7, 2.5, 1.8), ease((t - 25.43) / 2.5), fov=44, t=t)
    return o, c, ENV_ROOM, {}

def s10(t):  # feather tickled Noodle's tiny nose. Ah... ah... ah-choo! 27.93-32.75
    o = []; gym(o)
    ah = pulse(t, 30.2, 0.6) + pulse(t, 30.98, 0.7)
    choo = t > SW1
    person(o, 'milo', 'milo', T(*MI), {**idle(t), 'face': SHOCK}, t, nose=True)
    B = noodle(o, T(0.62, 2.02, 2.65) @ S(0.9), {'face': HAMSHOUT if choo or ah > 0.3 else HAM, 'arms': 0.8, 'squash': 1 + 0.12 * ah - 0.25 * pulse(t, SW1, 0.3), 'bounce': -0.06 * ah}, t=t)
    # mayor next to them; only his plume reaches into the shot
    person(o, 'mayor', 'mayor', T(*MP) @ RY(-0.25), {**idle(t), 'face': SMUG}, t, wig=2.0)
    # the tip of the feather on Noodle's nose
    fx = 0.95 + 0.06 * math.sin(t * 12)
    for i in range(5):
        sph(o, T(fx + i * 0.12, 2.42 + 0.04 * math.sin(t * 12 + i), 2.95) @ S(0.09 - 0.01 * i, 0.06, 0.06), PINK, 0.3, 0.15)
    sneeze_spray(o, (0.6, 2.4, 3.1), t, SW1, -1.0)
    puff(o, (1.0, 2.8, 2.4), t, SW1 + 0.05, 22, 1.4, 0.85)
    k = ease((t - 27.93) / 3.0)
    c = cam((0.7, 2.5, 9.0), (0.6, 2.4, 2.6), (0.65, 2.45, 7.6), (0.6, 2.4, 2.6), k, fov=40, t=t, shake=0.08 * pulse(t, SW1, 0.35))
    return o, c, ENV_ROOM, {'flash': 0.2 * pulse(t, SW1 + 0.05, 0.35)}

def s11(t):  # Pop! The mayor got a tiny hamster head 32.75-34.97
    o = []; gym(o)
    person(o, 'mayor', 'ham', T(0, 0, 1.8), {**idle(t), 'face': HAM if t < 33.6 else HAMSHOUT, 'aL': -2.6 * ramp(t, 33.6, 33.9), 'aR': -2.6 * ramp(t, 33.6, 33.9), 'sL': 0.5, 'sR': 0.5,
                                       'squash': 1 + 0.06 * pulse(t, 32.85, 0.3)}, t)
    puff(o, (0, 3.4, 1.8), t, 32.6, 14, 1.0, 0.5)
    sparkle(o, (0, 3.4, 1.8), t, 5, 0.7)
    c = cam((0.0, 2.9, 9.8), (0.0, 2.75, 1.8), (0.0, 2.9, 8.6), (0.0, 2.85, 1.8), ease((t - 32.75) / 2.2), fov=42, t=t, shake=0.05 * pulse(t, 32.85, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.12 * pulse(t, 32.85, 0.25)}

def s12(t):  # And Noodle got the mayor's head... top hat and all 34.97-37.93
    o = []; gym(o)
    person(o, 'milo', 'milo', T(0, 0, 2.6), {**idle(t), 'face': VSHOCK if t > 35.3 else SHOCK, 'yaw': 0.35}, t, nose=True)
    tip = 0.25 * pulse(t, 36.95, 0.6)
    noodle(o, T(0.62, 2.02, 2.65) @ S(0.9) @ RZ(-tip), {'face': ANGRY if t < 36.9 else SMUG}, head='mayor', t=t, wig=0.8)
    if t > 36.9: sparkle(o, (0.62, 3.2, 2.7), t, 4, 0.5, s=0.05)
    c = cam((0.4, 2.6, 7.0), (0.45, 2.55, 2.6), (0.45, 2.6, 6.2), (0.5, 2.6, 2.6), ease((t - 34.97) / 3.0), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s13(t):  # mayor could only squeak. Noodle bossed everybody around 37.93-41.28
    o = []; gym(o)
    if t < 39.45:
        sq = pulse(t, 38.6, 0.25) + pulse(t, 39.1, 0.25)
        person(o, 'mayor', 'ham', T(0, 0, 1.8), {**idle(t), 'face': HAMSHOUT if sq > 0.2 else HAM, 'squash': 1 + 0.05 * sq, 'aL': -1.4, 'aR': -1.4, 'sL': 0.4, 'sR': 0.4, 'bounce': 0.1 * sq}, t)
        c = cam((0.0, 2.9, 9.6), (0.0, 2.8, 1.8), (0.0, 2.9, 9.0), (0.0, 2.8, 1.8), ease((t - 37.93) / 1.5), fov=42, t=t)
        return o, c, ENV_ROOM, {}
    kids(o, t, SHOCK)
    # Noodle with the mayor's head marching on a gym chair, pointing at everyone
    box(o, T(0, 0.5, 1.0), 0.4, 0.04, 0.4, C('#4F8BFF'), 0.03, 0.5)
    for sx in (-0.35, 0.35):
        for sz in (-0.35, 0.35): box(o, T(sx, 0.25, 1.0 + sz), 0.03, 0.25, 0.03, C('#5A5A66'), 0.02, 0.5)
    yaw = math.sin((t - 39.45) * 4.0) * 0.6
    noodle(o, T(0, 0.55 + abs(math.sin(t * 8)) * 0.1, 1.0) @ RY(yaw), {'face': ANGRY, 'arms': 1.0 * (int(t * 4) % 2)}, head='mayor', t=t, wig=0.6)
    c = cam((0.0, 1.5, 5.2), (0.0, 1.25, 0.0), (0.0, 1.6, 5.8), (0.0, 1.4, -1.0), ease((t - 39.45) / 1.8), fov=46, t=t)
    return o, c, ENV_ROOM, {}

def s14(t):  # photographer didn't even notice. "Everybody squeeze in!" 41.28-44.80
    o = []; gym(o, front=True)
    tripod_cam(o, 0.35, 2.8, math.pi)
    wave_ = ramp(t, 43.3, 43.6)
    person(o, 'photog', 'photog', T(-0.55, 0, 2.6) @ RY(math.pi), {**idle(t), 'face': HAPPY if t < 43.3 else GRIN, 'aL': -2.4 * wave_ + 0.4 * math.sin(t * 10) * wave_, 'sL': 0.4 * wave_,
                                                  'aR': -1.3 * (1 - wave_), 'nod': 0.25 * (1 - wave_)}, t)
    # beret
    cyl(o, T(-0.55, 2.82 * 1.1 / 1.1 + 0.0, 2.6) @ T(0, 0.12, 0) @ S(0.47, 0.06, 0.47), C('#C0392B'), 0.4)
    c = cam((0.0, 2.3, -4.0), (-0.2, 2.2, 2.6), (0.0, 2.3, -3.2), (-0.2, 2.25, 2.6), ease((t - 41.28) / 3.5), fov=44, t=t)
    return o, c, ENV_ROOM, {}

def s15(t):  # hamster-headed mayor squished right next to me 44.80-47.73
    o = []; gym(o)
    kids(o, t, GRIN)
    sq = ramp(t, 46.2, 46.7)
    mx = 1.55 - 0.6 * sq
    person(o, 'mayor', 'ham', T(mx, 0, 2.3) @ RY(-0.2), {**idle(t), 'face': HAM, 'lean': 0.0, 'roll': 0.15 * sq}, t)
    person(o, 'milo', 'milo', T(-0.25 * sq, 0, 2.6) @ RZ(0.06 * sq), {**idle(t), 'face': SHOCK if sq > 0.3 else SAD, 'sL': 0.05, 'sR': 0.05}, t, nose=True)
    noodle_on_shoulder(o, t, head='mayor', face=SMUG, wig=1.0, mx=-0.25 * sq)
    c = cam((0.3, 2.9, 11.0), (0.4, 2.5, 2.2), (0.3, 2.8, 9.8), (0.4, 2.5, 2.3), ease((t - 44.8) / 2.9), fov=44, t=t, shake=0.03 * pulse(t, 46.5, 0.3))
    return o, c, ENV_ROOM, {}

def s16(t):  # feather right under my nose. Ah... ah... ah-choo! 47.73-52.24
    o = []; gym(o)
    ah = pulse(t, 49.72, 0.6) + pulse(t, 50.48, 0.7)
    choo = t > SW2
    face = SHOCK if t < 49.6 else (SCARED if not choo else VSHOCK)
    person(o, 'mayor', 'ham', T(0.95, 0, 2.3) @ RY(-0.2), {**idle(t), 'face': HAM}, t)
    person(o, 'milo', 'milo', T(-0.25, 0, 2.6), {**idle(t), 'face': face, 'nod': -0.22 * ah + 0.4 * pulse(t, SW2, 0.3), 'squash': 1 + 0.05 * ah}, t, nose=True)
    noodle_on_shoulder(o, t, head='mayor', face=SMUG if t < 50 else SHOCK, wig=2.5, mx=-0.25)
    sneeze_spray(o, (-0.25, 2.3, 3.0), t, SW2, 1.0)
    puff(o, (0.4, 2.6, 2.6), t, SW2 + 0.05, 24, 1.5, 0.85)
    if t < 49.5:
        c = cam((0.4, 2.5, 8.2), (0.3, 2.45, 2.5), (0.35, 2.5, 7.4), (0.3, 2.45, 2.5), ease((t - 47.73) / 1.8), fov=40, t=t)
    else:
        c = cam((0.0, 2.3, 7.6), (0.0, 2.35, 2.6), (0.0, 2.3, 6.8), (0.0, 2.35, 2.6), ease((t - 49.5) / 2.0), fov=40, t=t, shake=0.09 * pulse(t, SW2, 0.35))
    return o, c, ENV_ROOM, {'flash': 0.2 * pulse(t, SW2 + 0.05, 0.35)}

def s17(t):  # Pop! Now I had the hamster head. The mayor had mine. 52.24-55.01
    o = []; gym(o)
    puff(o, (0.3, 2.8, 2.5), t, 52.0, 14, 1.0, 0.5)
    person(o, 'milo', 'ham', T(-0.4, 0, 2.6), {**idle(t), 'face': HAMSHOUT if t < 53.7 else HAM, 'aL': -2.0 * pulse(t, 53.3, 0.6), 'sL': 0.3}, t)
    noodle_on_shoulder(o, t, head='mayor', face=SHOCK, wig=0.6, mx=-0.4)
    gm = ramp(t, 54.1, 54.4)
    person(o, 'mayor', 'milo', T(1.1, 0, 2.3) @ RY(-0.25), {**idle(t), 'face': SHOCK if t < 54.3 else GRIN, 'aR': -2.0 * gm, 'sR': 0.3 * gm}, t, nose=True)
    if t > 54.3: sparkle(o, (1.1, 3.4, 2.3), t, 5, 0.7)
    c = cam((0.4, 2.8, 10.0), (0.35, 2.55, 2.4), (0.4, 2.8, 9.0), (0.35, 2.6, 2.4), ease((t - 52.24) / 2.8), fov=44, t=t, shake=0.05 * pulse(t, 52.34, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.12 * pulse(t, 52.34, 0.25)}

FL = 58.59
def s18(t):  # "Everybody say... Papa frita!" Flash! 55.01-59.21
    o = []; gym(o)
    yell = t > 57.75
    kids(o, t, GRIN if yell else HAPPY, cheer=0.6 * yell)
    person(o, 'milo', 'ham', T(-0.4, 0, 2.6), {**idle(t), 'face': HAMSHOUT if yell else HAM, 'aL': -2.6 * yell, 'aR': -2.6 * yell, 'sL': 0.3, 'sR': 0.3}, t)
    noodle_on_shoulder(o, t, head='mayor', face=GRIN if yell else SMUG, wig=0.8, mx=-0.4)
    person(o, 'mayor', 'milo', T(1.1, 0, 2.3) @ RY(-0.25), {**idle(t), 'face': GRIN, 'aR': -2.6 * yell, 'sR': 0.3}, t, nose=True)
    if t < 57.6: tripod_cam(o, 0.3, 8.2, math.pi, flash=pulse(t, FL, 0.25))
    if yell: confetti(o, (0.3, 4.2, 1.5), t - 57.8, n=60, seed=8, spread=5)
    if t < 57.6:
        # photographer close-up from behind the group
        person(o, 'photog', 'photog', T(-0.6, 0, 8.4) @ RY(math.pi), {**idle(t), 'face': GRIN, 'aL': -1.6, 'sL': 0.2}, t)
        cyl(o, T(-0.6, 2.94, 8.4) @ S(0.47, 0.06, 0.47), C('#C0392B'), 0.4)
        c = cam((-0.3, 2.6, 3.8), (-0.5, 2.5, 8.4), (-0.3, 2.6, 4.4), (-0.5, 2.5, 8.4), ease((t - 55.01) / 2.6), fov=44, t=t)
    else:
        c = cam((0.3, 2.6, 10.2), (0.3, 2.3, 1.0), (0.3, 2.6, 9.4), (0.3, 2.3, 1.0), ease((t - 57.6) / 1.6), fov=46, t=t, shake=0.06 * pulse(t, 57.8, 0.3))
    return o, c, ENV_ROOM, {'flash': 0.6 * pulse(t, FL, 0.3), 'vig': 1.1}

def group_pose(o, t):
    kids(o, t, GRIN, cheer=0.0)
    person(o, 'milo', 'ham', T(-0.4, 0, 2.6), {**idle(t), 'face': HAMSHOUT, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, t)
    noodle_on_shoulder(o, t, head='mayor', face=GRIN, wig=0.5, mx=-0.4)
    person(o, 'mayor', 'milo', T(1.1, 0, 2.3) @ RY(-0.25), {**idle(t), 'face': GRIN, 'aR': -2.6, 'sR': 0.3}, t, nose=True)

def s19(t):  # Our picture made the front page 59.21-60.97
    o = []; gym(o)
    group_pose(o, 0.0)
    newspaper_frame(o, 6.2)
    k = ease((t - 59.21) / 1.7)
    c = cam((0.0, 2.6, 11.5), (0.0, 2.6, 2.0), (0.0, 2.6, 10.7), (0.0, 2.6, 2.0), k, fov=42, t=t, sway=0.3)
    return o, c, ENV_ROOM, {'flash': 0.5 * max(0, 1 - (t - 59.21) / 0.3)}

def s20(t):  # whole town loved it. mayor never looked so cute 60.97-63.91
    o = []; set_square_lite(o)
    if t < 62.15:
        for i, (nm, x, z) in enumerate([('kid1', -2.4, 0.5), ('adult1', -1.2, -0.4), ('kid2', 0.0, 0.6), ('adult2', 1.2, -0.4), ('kid3', 2.4, 0.5)]):
            hop = abs(math.sin(t * 7 + i)) * 0.3
            Hd = person(o, nm, nm, T(x, hop, z), {**idle(t, i), 'face': GRIN, 'aL': -1.4, 'aR': -1.4, 'sL': -0.25, 'sR': -0.25}, t)
            box(o, T(x, 1.75 + hop, z + 0.55), 0.42, 0.3, 0.02, C('#F4F1E8'), 0.01, 0.2)
            box(o, T(x, 1.95 + hop, z + 0.575), 0.34, 0.04, 0.01, C('#1E1E1E'), 0.005, 0.2, shadow=False)
            box(o, T(x, 1.7 + hop, z + 0.575), 0.25, 0.14, 0.01, C('#4F7FD8'), 0.005, 0.2, shadow=False)
        confetti(o, (0, 4.5, 0), t - 61.0, n=70, seed=3, spread=6)
        c = cam((0.0, 3.0, 11.0), (0.0, 2.0, 0.0), (0.0, 2.8, 10.0), (0.0, 2.0, 0.0), ease((t - 60.97) / 1.2), fov=46, t=t)
        return o, c, ENV_DAY, {}
    person(o, 'mayor', 'milo', T(0, 0, 1.8), {**idle(t), 'face': GRIN if t < 63.2 else BLUSH, 'tilt': 0.18 * ramp(t, 63.0, 63.4), 'aL': -1.2, 'aR': -1.2, 'sL': -0.35, 'sR': -0.35}, t, nose=True)
    for i in range(5):
        a = t * 1.3 + i * 1.256
        sph(o, T(math.cos(a) * 1.5, 3.2 + 0.4 * math.sin(a * 2), 1.8 + math.sin(a) * 0.4) @ S(0.13), PINK, 0.6, 0.8, shadow=False)
    c = cam((0.0, 2.9, 9.0), (0.0, 2.85, 1.8), (0.0, 2.9, 8.2), (0.0, 2.9, 1.8), ease((t - 62.15) / 1.8), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s21(t):  # Now he wants picture day every single week 63.91-66.39
    o = []; gym(o)
    tripod_cam(o, -1.6, 4.2, math.pi * 0.85, flash=pulse(t, 64.7, 0.2))
    tripod_cam(o, 1.8, 4.4, -math.pi * 0.85, flash=pulse(t, 65.3, 0.2))
    tripod_cam(o, 0.0, 5.2, math.pi, flash=pulse(t, 65.9, 0.2))
    poses = [(-2.4, -0.4, 0.2), (-1.0, 0.6, -0.3), (-2.8, 0.3, 0.5)]
    pi_ = min(2, int((t - 63.91) / 0.8))
    aR, sR, tl = poses[pi_]
    person(o, 'mayor', 'milo', T(0, 0, 1.0), {**idle(t), 'face': GRIN, 'aR': aR, 'sR': sR, 'tilt': tl * 0.3, 'aL': -0.5, 'sL': 0.6}, t, nose=True)
    c = cam((0.0, 2.6, 10.5), (0.0, 2.5, 1.0), (0.0, 2.6, 9.5), (0.0, 2.6, 1.0), ease((t - 63.91) / 2.5), fov=44, t=t)
    fl = pulse(t, 64.7, 0.2) + pulse(t, 65.3, 0.2) + pulse(t, 65.9, 0.2)
    return o, c, ENV_ROOM, {'flash': 0.3 * fl}

def s22(t):  # Noodle won't give the mayor's head back. Ah... ah... ah-choo! 66.39-71.37
    o = []; gym(o)
    if t < 68.75:
        x = -3.0 + 5.0 * ramp(t, 66.5, 68.6)
        noodle(o, T(x, abs(math.sin(t * 14)) * 0.2, 2.2) @ RY(math.pi / 2), {'face': SMUG, 'arms': 1.0}, head='mayor', t=t, wig=1.5)
        person(o, 'mayor', 'milo', T(x - 2.2, 0, 1.6) @ RY(math.pi / 2), {**walk(t, 10, 0.7), 'face': VSHOCK, 'lean': 0.2, 'aL': -1.6, 'aR': -1.6}, t, nose=True)
        c = cam((x - 1.1, 2.2, 10.0), (x - 1.1, 1.6, 1.8), (x - 1.1, 2.2, 10.0), (x - 1.1, 1.6, 1.8), 0.0, fov=46, t=t)
        return o, c, ENV_ROOM, {}
    ah = pulse(t, 68.87, 0.6) + pulse(t, 69.6, 0.7)
    choo = t > SW3
    person(o, 'milo', 'ham', T(0, 0, 2.6), {**idle(t), 'face': HAMSHOUT if ah > 0.3 or choo else HAM, 'nod': -0.2 * ah + 0.35 * pulse(t, SW3, 0.3), 'squash': 1 + 0.05 * ah}, t)
    noodle(o, T(0.75, 0, 2.9), {'face': SHOCK, 'arms': 0.8}, head='mayor', t=t, wig=2.0)
    sneeze_spray(o, (0.1, 2.3, 3.1), t, SW3, 1.0)
    puff(o, (0.3, 2.0, 2.8), t, SW3 + 0.05, 26, 1.6, 0.85)
    c = cam((0.2, 2.0, 8.4), (0.25, 1.8, 2.7), (0.2, 2.0, 7.4), (0.25, 1.85, 2.7), ease((t - 68.75) / 2.0), fov=42, t=t, shake=0.1 * pulse(t, SW3, 0.35))
    return o, c, ENV_ROOM, {'flash': 0.22 * pulse(t, SW3 + 0.05, 0.35)}

def s23(t):  # Who would you swap heads with? 71.37-73.15
    o = []; gym(o)
    puff(o, (0.3, 2.0, 2.8), t, 71.1, 14, 1.2, 0.5)
    person(o, 'milo', 'mayor', T(0, 0, 2.6), {**idle(t), 'face': SHOCK if t < 72.0 else GRIN, 'aR': -1.5, 'sR': 0.3, 'tilt': 0.12}, t, wig=0.8, nose=True)
    noodle(o, T(0.85, abs(math.sin(t * 6)) * 0.15, 2.9), {'face': HAM, 'arms': 0.8}, t=t)
    c = cam((0.2, 2.6, 9.6), (0.2, 2.55, 2.6), (0.2, 2.6, 8.9), (0.2, 2.6, 2.6), ease((t - 71.37) / 1.8), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s24(t):  # end card 73.15-76.45
    o = []; gym(o)
    person(o, 'milo', 'mayor', T(-0.8, 0.1 + abs(math.sin(t * 4)) * 0.1, 2.6), {**idle(t), 'face': GRIN}, t, wig=0.6, nose=True)
    noodle(o, T(0.9, abs(math.sin(t * 5)) * 0.25, 3.0), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(t * 9)}, t=t)
    person(o, 'mayor', 'milo', T(2.4, 0, 1.6) @ RY(-0.4), {**idle(t), 'face': BLUSH}, t, nose=True)
    sparkle(o, (-0.8, 1.8, 2.6), t, 6, 1.1)
    c = cam((0, 3.4, 11.0), (0, 3.8, 2.2), (0, 3.4, 10.0), (0, 3.8, 2.2), ease((t - 73.15) / 3.3), fov=44, t=t)
    return o, c, ENV_ROOM, {}

SCENES = [
    (0.0, 3.84, s01), (3.84, 7.34, s02), (7.34, 10.54, s03), (10.54, 13.30, s04), (13.30, 16.24, s05),
    (16.24, 18.48, s06), (18.48, 21.78, s07), (21.78, 25.43, s08), (25.43, 27.93, s09), (27.93, 32.75, s10),
    (32.75, 34.97, s11), (34.97, 37.93, s12), (37.93, 41.28, s13), (41.28, 44.80, s14), (44.80, 47.73, s15),
    (47.73, 52.24, s16), (52.24, 55.01, s17), (55.01, 59.21, s18), (59.21, 60.97, s19), (60.97, 63.91, s20),
    (63.91, 66.39, s21), (66.39, 71.37, s22), (71.37, 73.15, s23), (73.15, 76.45, s24),
]
TOTAL = 76.45
CATCHPHRASE = ['Ah...', 'ah...', 'ah-choo!']
BIG_PHRASES = [['Papa', 'frita!"'], ['Who', 'would', 'you', 'swap', 'heads', 'with?']]
EPISODE = 8
