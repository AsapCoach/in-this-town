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
CHARS['photog'] = dict(CHARS['adult1'], shirt=C('#26262E'), pants=C('#3A3A48'), hair=C('#2A1A10'), hairstyle='short', scale=1.1)
CHARS['dad'] = dict(CHARS['adult1'], shirt=C('#3C9E5A'), hair=C('#4A2E1A'), hairstyle='short')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#E85D9A'), hair=C('#C7652C'), hairstyle='long')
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
# Episode 9: "In this town, the more you love someone, the bigger your present for them grows."
# Shape: Milo's home + his street (new setting). No mayor. One-off grumpy neighbor Mister Grumbleton
# (presents the size of a pea) wants Milo's giant present cut down; Noodle saves the day with a hug,
# Grumbleton's pea present grows bigger than Milo's ("Papa frita!"), the whole street hugs him,
# and Noodle ignores every present and plays in the empty box.

CHARS['grum'] = dict(CHARS['adult1'], shirt=C('#8A6A44'), pants=C('#4A4A55'), shoes=C('#3A2A1A'), hair=C('#E4E4E4'), hairstyle='short', face=ANGRY, scale=1.12)
CHARS['grandma'] = dict(CHARS['adult2'], shirt=C('#B07CD8'), hair=C('#E8E8E8'), hairstyle='bun', face=HAPPY)
RED = C('#E23B3B'); GOLD = C('#FFD23F'); GREEN = C('#35B862')
PRES = [('#E23B3B', '#FFD23F'), ('#3BCEAC', '#FF4D6D'), ('#4F7FD8', '#FFFFFF'), ('#B45CFF', '#FFD23F'), ('#FFD23F', '#E23B3B'), ('#35B862', '#E23B3B'), ('#FF8A3C', '#4F7FD8')]

def bloops(t, times, sizes, dur=0.32):
    s = sizes[0]
    for i, tm in enumerate(times):
        if t >= tm: s = sizes[i] + (sizes[i + 1] - sizes[i]) * back((t - tm) / dur)
    return s

def present(o, M, sx, sy=None, sz=None, col=RED, rib=GOLD, bow=True):
    sy = sx if sy is None else sy; sz = sx if sz is None else sz
    m = min(sx, sy, sz)
    B = M @ T(0, sy, 0)
    box(o, B, sx, sy, sz, col, 0.06 * m + 0.004, 0.45)
    box(o, B, sx * 0.17, sy * 1.012, sz * 1.012, rib, 0.02 * m + 0.002, 0.6)
    box(o, B, sx * 1.012, sy * 1.012, sz * 0.17, rib, 0.02 * m + 0.002, 0.6)
    if bow:
        for s in (-1, 1):
            sph(o, M @ T(s * 0.3 * m, 2 * sy + 0.16 * m, 0) @ RZ(-s * 0.5) @ S(0.3 * m, 0.16 * m, 0.13 * m), rib, 0.6)
        sph(o, M @ T(0, 2 * sy + 0.08 * m, 0) @ S(0.12 * m), rib, 0.6)

def heart(o, p, s, col=None, emis=0.5):
    col = col or C('#FF4D8D')
    for k in (-1, 1):
        sph(o, T(p[0] + k * 0.3 * s, p[1] + 0.15 * s, p[2]) @ S(0.42 * s, 0.42 * s, 0.25 * s), col, 0.5, emis, shadow=False)
    box(o, T(p[0], p[1] - 0.12 * s, p[2]) @ RZ(math.pi / 4), 0.42 * s, 0.42 * s, 0.22 * s, col, 0.1 * s, 0.5, emis=emis, shadow=False)

def hearts(o, p, t, at, n=6, dur=1.8, s=0.2, spread=0.8):
    for i in range(n):
        d = t - at - i * 0.13
        if 0 < d < dur:
            rnd = random.Random(i * 13 + int(at * 10))
            x = p[0] + (rnd.random() - 0.5) * spread + 0.15 * math.sin(d * 4 + i)
            sz = s * (0.6 + 0.5 * rnd.random()) * min(1, d * 5) * (1 - max(0, d - dur + 0.3) / 0.3)
            heart(o, (x, p[1] + d * 1.1, p[2] + (rnd.random() - 0.5) * 0.3), sz)

def scissors(o, M, op=0.25):
    for s in (-1, 1):
        R = M @ RZ(s * op)
        box(o, R @ T(1.0, 0, 0.03 * s), 1.0, 0.09, 0.025, C('#D8DCE6'), 0.04, 0.95)
        cyl(o, R @ T(-0.45, 0, 0.03 * s) @ RX(math.pi / 2) @ S(0.3, 0.05, 0.3), C('#E23B3B'), 0.6)
    sph(o, M @ S(0.08), C('#888888'), 0.8)

def crane(o, x, z, hook_y, load):
    Y = C('#FFC21A')
    box(o, T(x, 4.5, z), 0.25, 4.5, 0.25, Y, 0.04, 0.5)
    box(o, T(x + 1.5, 9.0, z), 3.0, 0.18, 0.18, Y, 0.04, 0.5)
    box(o, T(x - 0.8, 0.3, z), 1.0, 0.3, 1.0, C('#3A3A44'), 0.06, 0.4)
    cx = x + 3.6
    box(o, T(cx, (9.0 + hook_y) / 2, z), 0.025, (9.0 - hook_y) / 2, 0.025, C('#333333'), 0.01, 0.4)
    box(o, T(cx, hook_y, z), 0.12, 0.08, 0.12, C('#555555'), 0.03, 0.7)
    present(o, T(cx, hook_y - 2 * load - 0.08, z), load, col=C('#B45CFF'), rib=GOLD)

def myhouse(o, x, z, wall, roof, ry=0.0, w=5.0, h=3.0, d=5.0, lift=0.0, rot=0.0, gable=True):
    M = T(x, 0, z) @ RY(ry)
    box(o, M @ T(0, h / 2, 0), w / 2, h / 2, d / 2, wall, 0.06, 0.2)
    Rf = M @ T(0, h + lift, 0) @ RZ(rot) @ T(0, -h, 0)
    rw = w / 2 + 0.25
    for s in (-1, 1):
        box(o, Rf @ T(s * rw * 0.5, h + 0.62, 0) @ RZ(-s * 0.6), rw * 0.62, 0.1, d / 2 + 0.25, roof, 0.05, 0.4)
    if gable: box(o, Rf @ T(0, h + 0.4, 0), w / 2 - 0.2, 0.45, d / 2 - 0.05, wall, 0.05, 0.2)
    win = C('#9FD8FF')
    for s in (-1, 1):
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.02), 0.42, 0.42, 0.04, C('#FFFFFF'), 0.03, 0.3)
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.05), 0.34, 0.34, 0.03, win, 0.02, 0.9, emis=0.25)
    box(o, M @ T(0, 0.8, d / 2 + 0.03), 0.4, 0.8, 0.05, C('#2E7D4F'), 0.04, 0.5)
    tor(o, M @ T(0, 1.15, d / 2 + 0.1) @ RX(math.pi / 2) @ S(0.22, 0.22, 0.22), C('#2F9E44'), 0.3)
    sph(o, M @ T(0.25, 0.8, d / 2 + 0.1) @ S(0.05), C('#FFD24A'), 0.9)

MH = (0.0, -5.0)   # Milo's house
GP = (6.4, -4.0)   # where Grumbleton's present for Noodle stands

def street(o, roof_lift=0.0, roof_rot=0.0, mbox=0.0, gbox=0.0, pile=0.0, t=0.0, far=True):
    ground(o, T(0, -0.5, 0) @ S(90, 0.5, 90), C('#7CC85A'), checker=2.0)
    ground(o, T(0, 0.02, 3.6) @ S(90, 0.05, 1.6), C('#4A4E5A'))
    for k in range(-12, 13):
        ground(o, T(k * 3.0, 0.08, 3.6), C('#F4F4F4')) if False else None
        ground(o, T(k * 3.0, 0.075, 3.6) @ S(0.8, 0.02, 0.1), C('#F4F4F4'))
    ground(o, T(0, 0.06, 1.4) @ S(90, 0.07, 0.6), C('#D7D2C8'))
    if roof_lift < 30:
        myhouse(o, MH[0], MH[1], C('#F6D365'), C('#C0392B'), lift=roof_lift, rot=roof_rot, gable=roof_lift < 0.01)
    else:
        myhouse(o, MH[0], MH[1], C('#F6D365'), C('#C0392B'), lift=-100, gable=False)
    for i, x in enumerate((-13, 13, -20, 20)):
        wc, rc = Wd.HOUSE_COLS[(i * 2 + 1) % 6]
        house(o, x, -6, C(wc), C(rc), w=4.6, h=3.4, d=4)
    if far:
        for i, x in enumerate((-12, -4, 4, 12)):
            wc, rc = Wd.HOUSE_COLS[(i * 3 + 2) % 6]
            house(o, x * 1.3, 17.5, C(wc), C(rc), ry=math.pi, w=4.6, h=3.4, d=4)
        for x in (-10, 0, 10): tree(o, x, 21.0, 1.0, seed=int(x) + 30)
    for x in (-8.5, 9.8, -16): tree(o, x, -3.5, 1.0, seed=int(x) + 70)
    lamp(o, -4, 0.6); lamp(o, 4, 0.6)
    if mbox > 0: present(o, T(MH[0], 0, MH[1]), mbox, col=RED, rib=GOLD)
    if gbox > 0: present(o, T(GP[0], 0, GP[1]), gbox, col=GREEN, rib=RED)
    if pile > 0:
        rnd = random.Random(5)
        for i in range(26):
            x = rnd.uniform(-22, 22); z = rnd.uniform(-1.5, 7.5)
            if abs(x - 2) < 4.5 and z < 2.5: continue
            s = rnd.uniform(0.3, 1.3) * min(1, pile * 2 - i / 26)
            if s <= 0.02: continue
            c, r = PRES[i % len(PRES)]
            present(o, T(x, 0, z) @ RY(rnd.uniform(-0.6, 0.6)), s, col=C(c), rib=C(r))

def room(o, tree_=True):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), C('#C9915A'), checker=1.0, gloss=0.35)
    box(o, T(0, 4, -4.5), 9, 4, 0.2, C('#9FD3C7'), 0.02, 0.1)
    box(o, T(-7, 4, 0), 0.2, 4, 6, C('#9FD3C7'), 0.02, 0.1)
    box(o, T(2.6, 3.6, -4.35), 1.3, 1.0, 0.05, C('#FFFFFF'), 0.02, 0.2)
    box(o, T(2.6, 3.6, -4.3), 1.15, 0.85, 0.05, C('#BFE6FF'), 0.02, 0.9, emis=0.8)
    # couch
    box(o, T(-3.2, 0.5, -3.3), 2.0, 0.5, 0.7, C('#E85D3A'), 0.15, 0.3)
    box(o, T(-3.2, 1.2, -3.85), 2.0, 0.6, 0.2, C('#E85D3A'), 0.15, 0.3)
    if tree_:
        tx, tz = 4.8, -3.0
        cyl(o, T(tx, 0.3, tz) @ S(0.15, 0.3, 0.15), C('#7A4E2D'), 0.3)
        for i, (y, r) in enumerate(((1.0, 1.0), (1.9, 0.78), (2.7, 0.52))):
            cone(o, T(tx, y, tz) @ S(r, 0.9, r), C('#2F9E44'), 0.3)
        for i in range(10):
            a = i * 2.3; y = 0.9 + (i % 5) * 0.45
            rr = 0.95 - (y - 0.9) * 0.33
            sph(o, T(tx + math.cos(a) * rr, y, tz + math.sin(a) * rr) @ S(0.1), C(PRES[i % 7][0]), 0.9, 0.4)
        sph(o, T(tx, 3.7, tz) @ S(0.18), GOLD, 0.8, 1.2)

def grum(o, root, pose, t, cheeks=0.0):
    Hd = person(o, 'grum', 'grum', root, pose, t)
    cyl(o, Hd @ T(0, 0.36, -0.02) @ S(0.42, 0.07, 0.42), C('#6A6A72'), 0.3)
    box(o, Hd @ T(0, 0.33, 0.36), 0.3, 0.025, 0.12, C('#6A6A72'), 0.02, 0.3)
    if cheeks > 0:
        for s in (-1, 1):
            sph(o, Hd @ T(s * 0.24, -0.1, 0.335) @ S(0.08, 0.06, 0.02), C('#FF5D8F'), 0.4, 0.8 * cheeks, shadow=False)
    return Hd

def cardbox(o, M, s=0.42):
    c = C('#C8925A')
    box(o, M @ T(0, 0.02, 0), s, 0.02, s, c, 0.01, 0.2)
    for sx, sz, hx, hz in ((-1, 0, 0.02, s), (1, 0, 0.02, s), (0, -1, s, 0.02), (0, 1, s, 0.02)):
        box(o, M @ T(sx * s, s * 0.8, sz * s), hx, s * 0.8, hz, c, 0.01, 0.2)
    for s_ in (-1, 1):
        box(o, M @ T(s_ * (s + 0.18), s * 1.6 + 0.12, 0) @ RZ(-s_ * 0.5), 0.22, 0.015, s * 0.95, c, 0.01, 0.2)

# ---------------------------------------------------------------- scenes
def s01(t):  # hook: the more you love someone, the bigger your present grows 0-4.15
    o = []; street(o)
    person(o, 'girl', 'girl', T(-0.85, 0, 2.6) @ RY(0.45), {**idle(t), 'face': GRIN if t < 1.4 else BLUSH, 'aL': -0.9, 'aR': -0.9, 'sL': 0.2, 'sR': 0.2}, t)
    person(o, 'kid1', 'kid1', T(0.85, 0, 2.6) @ RY(-0.45), {**idle(t, 1), 'face': HAPPY if t < 2.3 else VSHOCK, 'bounce': 0.05 * pulse(t, 3.7, 0.3)}, t)
    s = bloops(t, [2.31, 3.69], [0.16, 0.42, 0.8])
    present(o, T(0, 0, 3.25) @ RY(0.3), s, col=RED, rib=GOLD)
    hearts(o, (-0.6, 2.6, 2.8), t, 1.4, 5, 1.6, 0.2, 0.5)
    c = cam((0.0, 2.1, 10.2), (0.0, 1.75, 2.8), (0.0, 2.2, 9.2), (0.0, 1.8, 2.8), ease(t / 4.1), fov=42, t=t, shake=0.04 * (pulse(t, 2.31, 0.3) + pulse(t, 3.69, 0.3)))
    return o, c, ENV_DAY, {}

def s02(t):  # Mom wrapped socks for Dad... size of a fridge 4.15-7.58
    o = []; room(o)
    person(o, 'mom', 'mom', T(-1.15, 0, 1.6) @ RY(0.35), {**idle(t), 'face': BLUSH if t > 5.6 else HAPPY, 'aR': -0.6, 'sR': 0.25}, t)
    person(o, 'dad', 'dad', T(1.4, 0, 1.4) @ RY(-0.4), {**idle(t, 1), 'face': HAPPY if t < 5.7 else (SHOCK if t < 7.0 else VSHOCK)}, t)
    sx = bloops(t, [5.68, 7.05], [0.14, 0.32, 0.58]); sy = bloops(t, [5.68, 7.05], [0.14, 0.55, 1.15])
    present(o, T(0.15, 0, 0.6), sx, sy, sx * 0.9, col=C('#4F7FD8'), rib=C('#FFFFFF'))
    hearts(o, (-1.0, 2.7, 1.8), t, 4.4, 4, 1.4, 0.17, 0.4)
    c = cam((0.0, 2.4, 10.6), (0.1, 1.8, 1.0), (0.0, 2.4, 9.6), (0.1, 1.85, 1.0), ease((t - 4.15) / 3.4), fov=44, t=t, shake=0.05 * pulse(t, 7.05, 0.3))
    return o, c, ENV_ROOM, {}

def s03(t):  # Grandma's presents for me need a crane 7.58-9.73
    o = []; street(o)
    hy = 2.6 + 6.4 * (1 - ramp(t, 7.6, 9.27))
    crane(o, -5.2, -1.0, hy, 1.25)
    person(o, 'grandma', 'grandma', T(1.4, 0, 1.8) @ RY(-0.3), {**idle(t), 'face': GRIN, 'aR': -2.6 + 0.4 * math.sin(t * 9), 'sR': 0.3}, t)
    person(o, 'milo', 'milo', T(2.6, 0, 2.3) @ RY(-0.5), {**idle(t, 2), 'face': HAPPY if t < 9.2 else VSHOCK, 'nod': -0.3}, t)
    c = cam((0.2, 3.6, 15.0), (-0.3, 3.4, 0.0), (0.2, 3.3, 13.8), (-0.3, 3.2, 0.0), ease((t - 7.58) / 2.2), fov=46, t=t, shake=0.07 * pulse(t, 9.3, 0.35))
    return o, c, ENV_DAY, {}

def s04(t):  # I wrapped one sunflower seed for my hamster, Noodle 9.73-13.30
    o = []; room(o)
    cyl(o, T(0, 1.0, 1.0) @ S(1.25, 0.05, 1.0), C('#FFFFFF'), 0.5)
    cyl(o, T(0, 0.5, 1.0) @ S(0.12, 0.5, 0.12), C('#888888'), 0.6)
    wrap = t > 11.95
    person(o, 'milo', 'milo', T(0, 0, 0.1), {**idle(t), 'face': DETER if t < 11.9 else GRIN, 'aL': -1.15 + 0.15 * math.sin(t * 9) * (t < 11.9), 'aR': -1.15 - 0.15 * math.sin(t * 9) * (t < 11.9), 'sL': -0.2, 'sR': -0.2, 'nod': 0.25}, t)
    if not wrap:
        sph(o, T(-0.15, 1.08, 1.25) @ RZ(0.3) @ S(0.07, 0.035, 0.045), C('#2A2A2A'), 0.6)
        box(o, T(-0.15, 1.055, 1.25), 0.26, 0.004, 0.26, C('#E23B3B'), 0.002, 0.4)
    else:
        present(o, T(-0.15, 1.05, 1.25) @ RY(0.4), 0.085 * (0.7 + 0.3 * back((t - 11.95) / 0.3)), col=RED, rib=GOLD)
    sparkle(o, (-0.15, 1.2, 1.25), t, 4, 0.25, s=0.03) if wrap else None
    noodle(o, T(0.55, 1.05 + 0.25 * pulse(t, 12.76, 0.4), 1.2) @ RY(-0.3) @ S(0.75), {'face': HAMSHOUT if t > 12.7 else HAM, 'arms': 0.6 * (t > 12.7)}, t=t)
    c = cam((0.2, 2.3, 7.4), (0.15, 1.6, 0.9), (0.2, 2.15, 6.4), (0.15, 1.55, 0.9), ease((t - 9.73) / 3.5), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s05(t):  # I love Noodle a lot. Maybe a little too much. 13.30-15.85
    o = []; room(o)
    hug = ramp(t, 14.1, 14.4)
    person(o, 'milo', 'milo', T(0, 0, 1.4), {**idle(t), 'face': BLUSH if t > 13.6 else HAPPY, 'aL': -1.3 - 0.3 * hug, 'aR': -1.3 - 0.3 * hug, 'sL': -0.3 * hug, 'sR': -0.3 * hug, 'tilt': 0.15 * hug * math.sin(t * 5)}, t)
    ny = 1.5 + 0.35 * hug; nz = 1.95 - 0.1 * hug
    noodle(o, T(0.42 * hug, ny, nz) @ S(0.8), {'face': HAPPY if t < 15.1 else SHOCK, 'arms': 0.5 + 0.5 * hug, 'squash': 1 - 0.08 * hug * abs(math.sin(t * 6))}, t=t)
    hearts(o, (0, 2.5, 1.9), t, 13.6, 4, 1.4, 0.16, 0.6)
    hearts(o, (0, 2.4, 1.9), t, 15.2, 9, 1.2, 0.24, 1.8)
    c = cam((0.0, 2.2, 7.8), (0.0, 2.0, 1.5), (0.0, 2.15, 6.8), (0.0, 2.05, 1.5), ease((t - 13.3) / 2.5), fov=42, t=t)
    return o, c, ENV_ROOM, {}

B1 = [16.64, 17.48, 18.45]
def s06(t):  # The box went bloop... bloop... bloop! 15.85-19.10
    o = []; room(o)
    s = bloops(t, B1, [0.12, 0.42, 0.8, 1.45])
    present(o, T(0, 0, -0.4), s, col=RED, rib=GOLD)
    sc = ramp(t, 16.6, 18.6)
    person(o, 'milo', 'milo', T(-1.45 - 0.3 * sc, 0, 2.3) @ RY(0.35), {**idle(t), 'face': HAPPY if t < 16.6 else (SHOCK if t < 18.4 else VSHOCK), 'lean': -0.1 * sc}, t)
    noodle(o, T(1.5 + 0.3 * sc, 0.25 * pulse(t, 17.48, 0.3), 2.2) @ RY(-0.4), {'face': HAM if t < 17.4 else HAMSHOUT, 'arms': 0.9 * (t > 17.4)}, t=t)
    for b in B1: sparkle(o, (0, 2 * s + 0.3, -0.4), t, 4, 0.6, s=0.05) if 0 < t - b < 0.6 else None
    k = ease((t - 15.85) / 3.2)
    sh = sum(pulse(t, b, 0.3) for b in B1)
    c = cam((0.0, 2.3, 9.6), (0.0, 1.5, 0.0), (0.0, 3.0, 12.2), (0.0, 2.0, 0.0), k, fov=44, t=t, shake=0.06 * sh)
    return o, c, ENV_ROOM, {}

def s07(t):  # Bigger than my bed. Bigger than my room. 19.10-21.25
    o = []; set_bedroom(o)
    s = bloops(t, [19.94, 20.84], [0.95, 1.5, 3.3])
    present(o, T(-0.8, 0, -1.4), s, col=RED, rib=GOLD)
    squ = ramp(t, 20.84, 21.1)
    person(o, 'milo', 'milo', T(1.9 + 0.3 * squ, 0, 3.0) @ RY(-0.4) @ RZ(-0.12 * squ), {**idle(t), 'face': SHOCK if t < 20.8 else SCARED, 'aL': -2.0 * squ, 'sL': 0.6 * squ}, t)
    c = cam((0.6, 3.0, 11.0), (0.0, 2.2, -1.0), (0.6, 3.6, 12.5), (0.0, 2.6, -1.0), ease((t - 19.1) / 2.1), fov=46, t=t, shake=0.05 * (pulse(t, 19.94, 0.3) + pulse(t, 20.84, 0.3)))
    return o, c, ENV_ROOM, {}

R1 = 22.2
def s08(t):  # it pushed the roof right off our house 21.25-23.42
    o = []
    lift = 9.0 * eout((t - R1) / 1.0) if t > R1 else 0.12 * abs(math.sin(t * 30)) * (t > 21.75)
    rot = 0.9 * ramp(t, R1, R1 + 1.0)
    s = bloops(t, [21.75, R1], [1.5, 1.75, 2.4])
    street(o, roof_lift=lift, roof_rot=rot, mbox=s, far=False)
    person(o, 'milo', 'milo', T(3.0, 0, 1.6) @ RY(-0.3), {**idle(t), 'face': SHOCK if t < R1 else VSHOCK, 'nod': -0.35, 'aL': -2.6 * ramp(t, R1, R1 + 0.2), 'aR': -2.6 * ramp(t, R1, R1 + 0.2), 'sL': 0.4, 'sR': 0.4}, t)
    noodle(o, T(3.6, 1.97, 1.65) @ S(0.8), {'face': HAMSHOUT if t > R1 else HAM, 'arms': 0.8}, t=t)
    puff(o, (0, 4.6, -5), t, R1, 18, 2.2, 0.8)
    c = cam((0.8, 3.0, 15.5), (0.8, 3.6, -4.0), (0.8, 3.4, 16.5), (0.8, 4.2, -4.0), ease((t - 21.25) / 2.2), fov=46, t=t, shake=0.12 * pulse(t, R1, 0.4))
    return o, c, ENV_DAY, {'flash': 0.12 * pulse(t, R1, 0.3)}

NB = [('kid1', -2.4, 2.4), ('adult2', -0.9, 3.0), ('kid3', 0.8, 2.6), ('adult1', 2.3, 3.1), ('girl', -1.6, 4.0), ('kid2', 1.5, 4.2)]
def s09(t):  # The whole street came out to stare 23.42-25.23
    o = []; street(o, roof_lift=40, mbox=2.4)
    for i, (nm, x, z) in enumerate(NB):
        k = ramp(t, 23.5 + i * 0.12, 23.9 + i * 0.12)
        person(o, nm, nm, T(x * 0.6, 0, z + 2.6 + 1.5 * (1 - k)) @ RY(math.pi), {**(walk(t + i, 8, 0.5) if k < 1 else idle(t, i)), 'face': VSHOCK if k > 0.5 else SHOCK, 'nod': -0.35 * k}, t)
    c = cam((0.0, 1.7, -2.0), (0.0, 1.9, 5.5), (0.0, 1.6, -2.4), (0.0, 2.0, 5.5), ease((t - 23.42) / 1.8), fov=50, t=t)
    return o, c, ENV_DAY, {}

def s10(t):  # grumpy neighbor stomped over. Mister Grumbleton. (LOW ANGLE) 25.23-28.39
    o = []; street(o, roof_lift=40, mbox=2.4, far=False)
    z = -0.8 + 2.6 * ramp(t, 25.7, 27.3)
    st = 25.7 < t < 27.3
    grum(o, T(0.2, 0, z), {**(walk(t, 5.5, 0.5) if st else idle(t)), 'face': ANGRY, 'bounce': 0.0}, t)
    c = cam((0.4, 0.55, 7.2), (0.1, 3.0, -0.5), (0.3, 0.5, 6.6), (0.1, 3.2, -0.2), ease((t - 25.23) / 3.1), fov=52, t=t, roll=-0.04,
            shake=0.05 * sum(pulse(t, 25.75 + i * 0.57, 0.2) for i in range(3)))
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.45), {'vig': 1.3}

def s11(t):  # "Nobody's present is bigger than my house! Cut it down!" 28.39-31.80
    o = []; street(o, roof_lift=40, mbox=2.4)
    up = ramp(t, 29.5, 29.8) * (1 - ramp(t, 30.7, 30.9))
    fist = ramp(t, 30.75, 30.95)
    grum(o, T(0, 0, 1.8), {**idle(t), 'face': ANGRY, 'aR': -2.9 * up - 2.2 * fist + 0.3 * fist * math.sin(t * 16), 'sR': 0.2, 'aL': -0.6 * fist, 'lean': -0.05 * up}, t)
    c = cam((0.0, 2.5, 9.8), (0.0, 2.5, 1.8), (0.0, 2.55, 8.8), (0.0, 2.55, 1.8), ease((t - 28.39) / 3.4), fov=42, t=t, shake=0.04 * pulse(t, 30.9, 0.3))
    return o, c, ENV_DAY, {}

def s12(t):  # His own presents were always the size of a pea. 31.80-34.59
    o = []; street(o, roof_lift=40, mbox=2.4, far=False)
    grum(o, T(-0.3, 0, 1.4) @ RY(0.35), {**idle(t), 'face': SMUG if t < 33.4 else ANGRY, 'nod': 0.25}, t)
    cyl(o, T(0.65, 0.65, 2.0) @ S(0.05, 0.65, 0.05), C('#5A4A3A'), 0.3)
    box(o, T(0.65, 1.38, 2.0), 0.3, 0.08, 0.2, C('#5A6475'), 0.04, 0.5)
    present(o, T(0.62, 1.46, 2.05), 0.035, col=GREEN, rib=RED)
    present(o, T(0.78, 1.46, 1.95), 0.025, col=C('#4F7FD8'), rib=GOLD)
    if t > 33.9: sparkle(o, (0.66, 1.56, 2.05), t, 4, 0.18, s=0.02)
    k = ease((t - 31.8) / 2.7)
    c = cam((0.2, 2.1, 7.0), (0.1, 1.95, 1.7), (0.2, 2.0, 6.0), (0.15, 1.95, 1.9), k, fov=42, t=t)
    return o, c, ENV_DAY, {}

def s13(t):  # he never loved anybody... not even a little 34.59-37.73
    o = []; street(o, roof_lift=40, mbox=2.4)
    grum(o, T(0, 0, 2.2), {**idle(t), 'face': ANGRY if t < 36.6 else SAD, 'nod': 0.2 * ramp(t, 36.6, 37.0), 'sL': 0.05, 'sR': 0.05}, t)
    for i, (a, b, x) in enumerate((('adult1', 'adult2', -2.7), ('kid1', 'kid2', 2.6))):
        person(o, a, a, T(x - 0.45, 0, -0.6) @ RY(1.2), {**idle(t, i), 'face': BLUSH, 'aL': -1.4, 'aR': -1.4, 'sL': -0.4, 'sR': -0.4}, t)
        person(o, b, b, T(x + 0.45, 0, -0.6) @ RY(-1.2), {**idle(t, i + 1), 'face': BLUSH, 'aL': -1.4, 'aR': -1.4, 'sL': -0.4, 'sR': -0.4}, t)
        present(o, T(x, 0, 0.4), 0.45 + 0.04 * math.sin(t * 3 + i), col=C(PRES[i + 2][0]), rib=C(PRES[i + 2][1]))
        hearts(o, (x, 2.8, 0.0), t, 34.7 + i * 0.4, 4, 1.8, 0.18, 0.4)
    k = ease((t - 34.59) / 3.1)
    c = cam((0.0, 2.4, 8.6), (0.0, 2.2, 2.2), (0.0, 3.8, 15.0), (0.0, 2.2, 1.5), k, fov=44, t=t)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.3 + 0.4 * ramp(t, 36.6, 37.4)), {}

SC_T = 38.87
def s14(t):  # pulled out giant scissors and climbed up the box 37.73-40.64
    o = []
    if t < 39.35:
        street(o, roof_lift=40, mbox=2.4)
        up = ramp(t, SC_T - 0.15, SC_T + 0.1)
        grum(o, T(0, 0, 1.8), {**idle(t), 'face': SMUG if t > SC_T else ANGRY, 'aR': -2.7 * up, 'sR': 0.25 * up}, t)
        if t > SC_T - 0.1:
            scissors(o, T(0.85, 3.5, 2.0) @ RZ(1.25) @ S(back((t - SC_T + 0.1) / 0.3)), 0.25 + 0.2 * math.sin(t * 14))
        puff(o, (0.9, 3.4, 2.0), t, SC_T - 0.1, 10, 0.6, 0.4)
        c = cam((0.0, 2.9, 10.4), (0.2, 2.8, 1.8), (0.0, 2.9, 9.8), (0.2, 2.9, 1.8), ease((t - 37.73) / 1.6), fov=44, t=t)
        return o, c, ENV_DAY, {}
    street(o, roof_lift=40, mbox=2.4, far=False)
    y = 0.4 + 2.0 * ramp(t, 39.4, 40.6)
    cl_ = math.sin(t * 9)
    grum(o, T(0.7, y, -2.25) @ RY(math.pi), {'face': ANGRY, 'aL': -2.8 + 0.4 * cl_, 'aR': -2.8 - 0.4 * cl_, 'lL': -0.5 * cl_, 'lR': 0.5 * cl_, 'sL': 0.1, 'sR': 0.1}, t)
    scissors(o, T(0.7, y + 1.6, -1.95) @ RZ(0.6), 0.1)
    c = cam((2.4, 2.0, 5.0), (0.7, 2.8, -2.6), (2.4, 3.0, 4.6), (0.7, 3.8, -2.6), ease((t - 39.35) / 1.3), fov=46, t=t)
    return o, c, ENV_DAY, {}

TOP = 4.8; GZ = -4.4
HUG = 43.65
def s15(t):  # Noodle jumped on his head... and gave him the biggest hug 40.64-44.01
    o = []; street(o, roof_lift=40, mbox=2.4, far=False)
    snip = 0.3 + 0.3 * math.sin(t * 12) if t < 41.4 else 0.1
    grum(o, T(0, TOP, GZ), {**idle(t), 'face': ANGRY if t < 41.4 else (SHOCK if t < HUG else VSHOCK), 'aR': -2.6, 'sR': 0.3, 'nod': -0.1 * pulse(t, 41.7, 0.3)}, t)
    scissors(o, T(0.85, TOP + 3.3, GZ + 0.3) @ RZ(1.3), snip)
    hy = TOP + 2.95
    if t < 41.25:
        noodle(o, T(2.4, TOP, GZ + 0.2), {'face': HAM, 'arms': 0.3, 'squash': 1 - 0.15 * ramp(t, 40.9, 41.2)}, t=t)
    elif t < 41.8:
        k = (t - 41.25) / 0.55
        noodle(o, T(2.4 * (1 - k), TOP + (hy - TOP) * k + 1.4 * math.sin(math.pi * k), GZ + 0.2 * (1 - k)) @ RZ(k * 6.28), {'face': HAMSHOUT, 'arms': 1.0}, t=t)
    elif t < HUG - 0.25:
        noodle(o, T(0, hy, GZ), {'face': GRIN, 'arms': 0.4, 'squash': 1 - 0.2 * pulse(t, 41.8, 0.25)}, t=t)
    else:
        k = ramp(t, HUG - 0.25, HUG + 0.05)
        noodle(o, T(0, hy - 0.4 * k, GZ + 0.45 * k) @ RX(-0.5 * k), {'face': BLUSH, 'arms': 0.4 + 0.8 * k, 'squash': 1 + 0.08 * k}, t=t)
        hearts(o, (0, hy, GZ + 0.6), t, HUG, 8, 1.4, 0.22, 1.2)
    c = cam((0.4, 6.5, 4.6), (0.3, 6.6, GZ), (0.2, 6.9, 3.6), (0.1, 6.9, GZ), ease((t - 40.64) / 3.4), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s16(t):  # froze. His cheeks turned pink. 44.01-46.82
    o = []; street(o, roof_lift=40, mbox=2.4, far=False)
    tf = min(t, 45.06)
    pink = ramp(t, 46.3, 46.7)
    grum(o, T(0, TOP, GZ), {**idle(tf), 'face': SHOCK if t < 46.3 else BLUSH, 'aR': -0.3, 'sR': 0.15, 'squash': 1 + 0.02 * math.sin(t * 40) * (44.9 < t < 45.4)}, tf, cheeks=pink)
    noodle(o, T(0, TOP + 2.55, GZ + 0.45) @ RX(-0.5), {'face': BLUSH, 'arms': 1.2, 'squash': 1.08}, t=t)
    box(o, T(1.7, TOP + 0.02, GZ + 0.6) @ RY(0.4) @ RZ(0.1), 0.9, 0.04, 0.12, C('#D8DCE6'), 0.02, 0.9)
    hearts(o, (0, TOP + 3.0, GZ + 0.6), t, 46.35, 6, 1.0, 0.2, 1.4)
    c = cam((0.0, 7.2, 3.0), (0.0, 7.15, GZ), (0.0, 7.2, 2.2), (0.0, 7.2, GZ), ease((t - 44.01) / 2.8), fov=42, t=t)
    return o, c, ENV_DAY, {}

B2 = [48.06, 48.85, 49.81]
def s17(t):  # The pea in his pocket went bloop... bloop... bloop! 46.82-50.47
    o = []; street(o, roof_lift=40, mbox=2.4, far=False)
    grum(o, T(-0.5, TOP, GZ), {**idle(t), 'face': BLUSH if t < 48.0 else (SHOCK if t < 49.8 else VSHOCK), 'aL': -0.5, 'sL': 0.2, 'lean': -0.08 * ramp(t, 48.8, 49.9)}, t, cheeks=1.0)
    noodle(o, T(-0.5, TOP + 2.55, GZ + 0.45) @ RX(-0.5), {'face': BLUSH if t < 48.8 else SHOCK, 'arms': 1.2}, t=t)
    s = bloops(t, B2, [0.03, 0.1, 0.25, 0.55])
    k = ramp(t, 48.06, 48.8)
    px, py, pz = lerp((-0.25, TOP + 1.7, GZ + 0.45), (0.75, TOP, GZ + 0.9), k)
    present(o, T(px, py, pz) @ RY(0.3), s, col=GREEN, rib=RED)
    for b in B2:
        if 0 < t - b < 0.6: sparkle(o, (px, py + 2 * s + 0.2, pz), t, 4, 0.3 + s, s=0.04)
    sh = sum(pulse(t, b, 0.3) for b in B2)
    c = cam((0.3, 6.7, 2.4), (0.2, 6.3, GZ), (0.4, 6.6, 3.2), (0.3, 6.2, GZ), ease((t - 46.82) / 3.6), fov=44, t=t, shake=0.05 * sh)
    return o, c, ENV_DAY, {}

PF = 50.62
def s18(t):  # "Papa frita!" he yelled. It was a present for Noodle. 50.47-53.35
    o = []
    g = bloops(t, [PF, 51.3], [0.55, 2.2, 3.25], 0.4)
    street(o, roof_lift=40, mbox=2.4, gbox=g, far=False)
    yell = t > PF
    grum(o, T(-0.5, TOP, GZ), {**idle(t), 'face': VSHOCK if yell and t < 52.0 else (GRIN if yell else SHOCK), 'aL': -2.8 * yell, 'aR': -2.8 * yell, 'sL': 0.4, 'sR': 0.4, 'bounce': 0.2 * abs(math.sin(t * 6)) * (t > 51.4)}, t, cheeks=1.0)
    noodle(o, T(-0.5, TOP + 2.95, GZ), {'face': HAMSHOUT if yell else SHOCK, 'arms': 1.0}, t=t)
    if yell: confetti(o, (3.0, 7.5, -3.0), t - PF, n=70, seed=9, spread=6)
    # gift tag with a hamster face on Grumbleton's present
    if g > 1.5:
        box(o, T(GP[0] - 1.2, 2 * g * 0.72, GP[1] + g + 0.05) @ RZ(0.2), 0.55, 0.35, 0.02, C('#FFF6E0'), 0.02, 0.3)
        sph(o, T(GP[0] - 1.2, 2 * g * 0.72, GP[1] + g + 0.08) @ S(0.2, 0.18, 0.03), C('#E9A458'), 0.3)
    c = cam((2.2, 4.2, 18.0), (2.6, 4.4, -4.0), (2.2, 4.6, 19.5), (2.6, 4.8, -4.0), ease((t - 50.47) / 2.9), fov=46, t=t, shake=0.1 * pulse(t, PF, 0.4))
    return o, c, ENV_DAY, {'flash': 0.15 * pulse(t, PF, 0.3)}

def s19(t):  # And it was even bigger than mine. (low angle) 53.35-55.07
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25, far=False)
    person(o, 'milo', 'milo', T(-1.0, 0, 2.6) @ RY(math.pi * 0.82), {**idle(t), 'face': SHOCK, 'nod': -0.4}, t)
    k = ease((t - 53.35) / 1.7)
    c = cam((-3.2, 0.8, 8.8), (2.8, 4.5, -4.0), (-3.6, 0.7, 9.6), (2.8, 5.0, -4.0), k, fov=52, t=t)
    return o, c, ENV_DAY, {}

B3 = [57.27, 58.19, 59.16]
def s20(t):  # Now everybody hugs Mister Grumbleton. Bloop... bloop... bloop! 55.07-59.82
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25)
    grum(o, T(0, 0, 1.6), {**idle(t), 'face': BLUSH if t < 57.2 else GRIN, 'aL': -1.0, 'aR': -1.0, 'sL': -0.3, 'sR': -0.3}, t, cheeks=1.0)
    hug = ramp(t, 55.4, 56.2)
    for i, (nm, x, z, ry) in enumerate((('kid1', -1.0, 2.1, 0.9), ('adult2', 1.05, 2.0, -0.9), ('girl', -0.8, 0.9, 2.2), ('kid3', 0.85, 0.9, -2.2))):
        xx = x * (1 + 1.2 * (1 - hug))
        person(o, nm, nm, T(xx, 0, z) @ RY(ry), {**idle(t, i), 'face': BLUSH, 'aL': -1.5 * hug, 'aR': -1.5 * hug, 'sL': -0.4 * hug, 'sR': -0.4 * hug}, t)
    for i, (x, z) in enumerate(((-2.6, 2.4), (2.6, 2.4), (0.0, -0.8))):
        s = bloops(t, [B3[i]], [0.0, 0.75])
        if s > 0.01: present(o, T(x, 0, z) @ RY(0.3 * (i - 1)), s, col=C(PRES[i + 1][0]), rib=C(PRES[i + 1][1]))
    hearts(o, (0, 3.0, 1.6), t, 56.0, 8, 1.6, 0.22, 1.6)
    sh = sum(pulse(t, b, 0.3) for b in B3)
    c = cam((0.0, 2.8, 11.5), (0.0, 1.9, 1.4), (0.0, 3.1, 12.6), (0.0, 2.1, 1.4), ease((t - 55.07) / 4.7), fov=44, t=t, shake=0.04 * sh)
    return o, c, ENV_DAY, {}

def s21(t):  # Our whole street is one big pile of presents. 59.82-62.41
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25, pile=0.5 + 0.5 * ramp(t, 59.9, 61.0), far=False)
    confetti(o, (0, 8, 1), t - 59.9, n=90, seed=4, spread=12)
    c = cam((0.0, 13.0, 23.0), (1.5, 1.5, -1.0), (0.0, 11.0, 19.5), (1.5, 1.8, -1.0), ease((t - 59.82) / 2.6), fov=46, t=t)
    return o, c, ENV_DAY, {}

def s22(t):  # And Noodle? He ignored them all... and played in the empty box. 62.41-65.93
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25, pile=1.0)
    if t < 64.35:
        present(o, T(-1.6, 0, 1.6) @ RY(0.3), 0.9, col=GREEN, rib=RED)
        present(o, T(1.7, 0, 1.4) @ RY(-0.3), 1.0, col=RED, rib=GOLD)
        yaw = 0.0 if t < 63.1 else math.pi * 0.85 * ramp(t, 63.1, 63.5)
        noodle(o, T(0, 0, 2.4) @ RY(yaw), {'face': HAM if t < 62.9 else HAMSHOUT, 'arms': 0.3}, t=t)
        c = cam((0.0, 1.3, 6.4), (0.0, 0.9, 2.0), (0.0, 1.2, 5.6), (0.0, 0.85, 2.0), ease((t - 62.41) / 1.9), fov=44, t=t)
        return o, c, ENV_DAY, {}
    cardbox(o, T(0, 0, 2.4), 0.42)
    hop = abs(math.sin((t - 64.35) * 5.5))
    noodle(o, T(0, -0.2 + 0.75 * hop, 2.4), {'face': GRIN if hop > 0.4 else HAMSHOUT, 'arms': hop}, t=t)
    c = cam((0.3, 1.5, 5.4), (0.0, 0.75, 2.4), (0.3, 1.35, 4.6), (0.0, 0.7, 2.4), ease((t - 64.35) / 1.6), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s23(t):  # Who would get your biggest present? 65.93-67.87
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25, pile=1.0)
    person(o, 'milo', 'milo', T(-0.3, 0, 2.6), {**idle(t), 'face': GRIN, 'aR': -1.5, 'sR': 0.3, 'tilt': 0.1}, t)
    cardbox(o, T(0.85, 0, 3.1), 0.4)
    hop = abs(math.sin(t * 5))
    noodle(o, T(0.85, -0.2 + 0.6 * hop, 3.1), {'face': GRIN, 'arms': hop}, t=t)
    sparkle(o, (-0.3, 2.6, 2.6), t, 5, 1.0)
    c = cam((0.1, 2.4, 9.6), (0.1, 2.0, 2.6), (0.1, 2.4, 8.9), (0.1, 2.05, 2.6), ease((t - 65.93) / 1.9), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s24(t):  # end card 67.87-71.17
    o = []; street(o, roof_lift=40, mbox=2.4, gbox=3.25, pile=1.0)
    person(o, 'milo', 'milo', T(-1.0, abs(math.sin(t * 4)) * 0.12, 2.6), {**idle(t), 'face': GRIN, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, t)
    grum(o, T(1.2, 0, 2.2) @ RY(-0.3), {**idle(t, 1), 'face': BLUSH}, t, cheeks=1.0)
    cardbox(o, T(0.1, 0, 3.3), 0.4)
    noodle(o, T(0.1, -0.2 + 0.6 * abs(math.sin(t * 5)), 3.3), {'face': GRIN, 'arms': 0.8}, t=t)
    hearts(o, (0.1, 2.6, 2.6), t, 67.9, 6, 1.8, 0.2, 2.0)
    c = cam((0, 3.4, 11.0), (0, 3.8, 2.2), (0, 3.4, 10.0), (0, 3.8, 2.2), ease((t - 67.87) / 3.3), fov=44, t=t)
    return o, c, ENV_DAY, {}

SCENES = [
    (0.0, 4.15, s01), (4.15, 7.58, s02), (7.58, 9.73, s03), (9.73, 13.30, s04), (13.30, 15.85, s05),
    (15.85, 19.10, s06), (19.10, 21.25, s07), (21.25, 23.42, s08), (23.42, 25.23, s09), (25.23, 28.39, s10),
    (28.39, 31.80, s11), (31.80, 34.59, s12), (34.59, 37.73, s13), (37.73, 40.64, s14), (40.64, 44.01, s15),
    (44.01, 46.82, s16), (46.82, 50.47, s17), (50.47, 53.35, s18), (53.35, 55.07, s19), (55.07, 59.82, s20),
    (59.82, 62.41, s21), (62.41, 65.93, s22), (65.93, 67.87, s23), (67.87, 71.17, s24),
]
TOTAL = 71.17
CATCHPHRASE = ['bloop...', 'bloop...', 'bloop!']
BIG_PHRASES = [['Papa', 'frita!"'], ['Who', 'would', 'get', 'your', 'biggest', 'present?']]
EPISODE = 9
