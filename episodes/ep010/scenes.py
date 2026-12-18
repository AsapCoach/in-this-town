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
# Episode 10: "In this town, every time you hiccup... you teleport."
# Shape: new setting (the supermarket on Christmas Eve). Mayor Hush returns (ep9 had none) and snatches
# the last Christmas pudding; Noodle catches Milo's hiccups ("Papa frita!"), teleports away with the
# pudding and makes the mayor look silly; ending: Noodle wins and eats the whole pudding at home
# (Milo loses his errand).

CHARS['lady'] = dict(CHARS['adult2'], shirt=C('#4FA3FF'), pants=C('#5A3A6A'), hair=C('#E8C25A'), hairstyle='long')
CHARS['cashier'] = dict(CHARS['adult1'], shirt=C('#35B862'), pants=C('#2E2E3A'), hair=C('#1E1E26'), hairstyle='short', face=HAPPY)
GOLD = C('#FFD23F'); RED = C('#E23B3B'); WHITE = C('#F4F4F8')
PRODS = ['#E23B3B', '#FFD23F', '#4F7FD8', '#35B862', '#FF8A3C', '#B45CFF', '#3BCEAC', '#FF5D8F', '#FFFFFF', '#8A5A3A']

LS = (-3.6, -4.0); RS = (3.6, -4.0); SHX = 2.0          # shelf units (left = cereal, right = pudding)
FZ = (0.0, -6.8)                                        # chest freezer
CK = (5.2, 2.2)                                         # checkout counter (runs along z)
CASH = (6.5, 2.2)
FISH = (-5.0, 1.5)
LEVELS = (0.12, 0.85, 1.6, 2.35)
TOPY = 2.39                                             # top board surface
PUD = (3.6, TOPY, -4.15)                                # the last pudding

def _mk_items(seed, cereal=False, empty_top=False):
    rnd = random.Random(seed); out = []
    for li, y in enumerate(LEVELS):
        if li == 3 and empty_top: continue
        x = -SHX + 0.22
        while x < SHX - 0.2:
            w = rnd.uniform(0.2, 0.3) if not (cereal and li == 3) else 0.3
            h = rnd.uniform(0.18, 0.3) if not (cereal and li == 3) else 0.25
            out.append((x + w / 2, y + 0.03, w, h, C(rnd.choice(PRODS))))
            x += w + 0.05
    return out
ITEMS_L = _mk_items(3, cereal=True)
ITEMS_R = _mk_items(8, empty_top=True)

def shelf(o, c, panel, items):
    cx, cz = c
    box(o, T(cx, 1.3, cz - 0.42), SHX, 1.3, 0.04, panel, 0.02, 0.3)
    for y in LEVELS:
        box(o, T(cx, y, cz), SHX, 0.04, 0.42, WHITE, 0.02, 0.4)
    for s in (-1, 1):
        box(o, T(cx + s * SHX, 1.3, cz), 0.05, 1.3, 0.42, WHITE, 0.02, 0.4)
    for x, y, w, h, col in items:
        box(o, T(cx + x, y + h, cz - 0.05), w / 2 * 0.95, h, 0.26, col, 0.03, 0.5)
        box(o, T(cx + x, y + h * 1.1, cz + 0.215), w / 2 * 0.7, h * 0.35, 0.005, C('#FFFFFF'), 0.01, 0.2, shadow=False)

def freezer(o, x, z, items=True):
    hx, hz, h = 1.3, 0.7, 1.0
    for s in (-1, 1):
        box(o, T(x, h / 2, z + s * hz), hx, h / 2, 0.06, WHITE, 0.04, 0.5)
        box(o, T(x + s * hx, h / 2, z), 0.06, h / 2, hz, WHITE, 0.04, 0.5)
    box(o, T(x, 0.55, z + hz + 0.065), hx, 0.08, 0.01, C('#3BA8E0'), 0.01, 0.5, shadow=False)
    box(o, T(x, 0.45, z), hx - 0.05, 0.45, hz - 0.05, C('#CFF4FF'), 0.04, 0.6, emis=0.35)
    if items:
        rnd = random.Random(2)
        for i in range(7):
            box(o, T(x - 1.0 + i * 0.33, 0.97, z + rnd.uniform(-0.3, 0.3)) @ RY(rnd.uniform(-0.4, 0.4)), 0.13, 0.06, 0.18, C(rnd.choice(PRODS)), 0.02, 0.5)

def cart(o, M):
    mt = C('#B8C0CC')
    B = M @ T(0, 1.2, 0)
    box(o, B @ T(0, -0.3, 0), 0.45, 0.02, 0.62, mt, 0.01, 0.9)
    for s in (-1, 1):
        box(o, B @ T(s * 0.45, 0, 0), 0.02, 0.3, 0.62, mt, 0.01, 0.9)
        box(o, B @ T(0, 0, s * 0.62), 0.45, 0.3, 0.02, mt, 0.01, 0.9)
    cyl(o, M @ T(0, 1.62, -0.75) @ RZ(math.pi / 2) @ S(0.05, 0.47, 0.05), C('#E23B3B'), 0.6)
    for s in (-1, 1):
        box(o, M @ T(s * 0.4, 1.45, -0.7), 0.02, 0.2, 0.02, mt, 0.01, 0.9)
        for zz in (-0.5, 0.5):
            box(o, M @ T(s * 0.38, 0.5, zz), 0.02, 0.4, 0.02, mt, 0.01, 0.9)
            cyl(o, M @ T(s * 0.38, 0.08, zz) @ RZ(math.pi / 2) @ S(0.08, 0.03, 0.08), C('#2A2A2A'), 0.4)

def fish(o, M, col):
    sph(o, M @ S(0.26, 0.1, 0.09), col, 0.7)
    cone(o, M @ T(-0.32, 0, 0) @ RZ(math.pi / 2) @ S(0.12, 0.1, 0.05), col, 0.7)
    sph(o, M @ T(0.17, 0.03, 0.07) @ S(0.025), C('#111111'), 0.8)

def fish_counter(o):
    x, z = FISH
    box(o, T(x, 0.5, z), 1.6, 0.5, 0.55, WHITE, 0.04, 0.4)
    box(o, T(x, 0.5, z + 0.56), 1.6, 0.18, 0.01, C('#3BA8E0'), 0.01, 0.5, shadow=False)
    box(o, T(x, 1.03, z), 1.55, 0.04, 0.5, C('#E8FAFF'), 0.04, 0.7, emis=0.25)
    for i, col in enumerate(('#FF8A5C', '#9FB4C8', '#FF6F7F', '#9FB4C8', '#FF8A5C', '#C8D4DC')):
        fish(o, T(x - 1.25 + i * 0.5, 1.15, z + (0.15 if i % 2 else -0.15)) @ RY(0.3 * (i % 3 - 1)), C(col))

def seg_digit3(o, M, col):
    for y in (0.5, 0.0, -0.5):
        box(o, M @ T(0, y, 0), 0.22, 0.06, 0.02, col, 0.02, 0.3, emis=0.8, shadow=False)
    for y in (0.25, -0.25):
        box(o, M @ T(0.25, y, 0), 0.06, 0.22, 0.02, col, 0.02, 0.3, emis=0.8, shadow=False)

def aisle_sign(o):
    box(o, T(0, 3.95, -4.0), 0.55, 0.6, 0.04, C('#2E5E8E'), 0.04, 0.4)
    for s in (-1, 1): box(o, T(s * 0.4, 5.0, -4.0), 0.015, 0.45, 0.015, C('#555555'), 0.01, 0.5)
    seg_digit3(o, T(0, 3.95, -3.95), C('#FFFFFF'))

def checkout(o, t=0.0):
    x, z = CK
    box(o, T(x, 0.5, z), 0.55, 0.5, 1.6, C('#3A3A48'), 0.04, 0.4)
    box(o, T(x, 1.01, z - 0.2), 0.45, 0.02, 1.3, C('#1A1A1E'), 0.02, 0.3)
    for i in range(9):
        zz = z - 1.45 + ((i * 0.32 + t * 0.4) % 2.6)
        box(o, T(x, 1.035, zz), 0.44, 0.004, 0.02, C('#40404A'), 0.002, 0.3, shadow=False)
    box(o, T(x + 0.1, 1.3, z + 1.3), 0.35, 0.28, 0.25, C('#D8DCE6'), 0.04, 0.6)
    box(o, T(x + 0.1, 1.75, z + 1.3) @ RY(-0.6) @ RX(-0.3), 0.22, 0.15, 0.02, C('#1A1A2E'), 0.02, 0.8)
    box(o, T(x + 0.1, 1.75, z + 1.3) @ RY(-0.6) @ RX(-0.3) @ T(0, 0, 0.025), 0.18, 0.11, 0.005, C('#5CFF9D'), 0.01, 0.8, emis=0.6, shadow=False)
    cyl(o, T(x, 2.6, z + 1.5) @ S(0.04, 0.9, 0.04), C('#555555'), 0.5)
    box(o, T(x, 3.6, z + 1.5), 0.32, 0.22, 0.05, C('#E23B3B'), 0.04, 0.5, emis=0.3)
    sph(o, T(x, 3.6, z + 1.56) @ S(0.1), C('#FFFFFF'), 0.5, 0.6, shadow=False)

def xmas_tree(o, tx, tz, s=1.0):
    cyl(o, T(tx, 0.3 * s, tz) @ S(0.15 * s, 0.3 * s, 0.15 * s), C('#7A4E2D'), 0.3)
    for y, r in ((1.0, 1.0), (1.9, 0.78), (2.7, 0.52)):
        cone(o, T(tx, y * s, tz) @ S(r * s, 0.9 * s, r * s), C('#2F9E44'), 0.3)
    for i in range(10):
        a = i * 2.3; y = 0.9 + (i % 5) * 0.45
        rr = 0.95 - (y - 0.9) * 0.33
        sph(o, T(tx + math.cos(a) * rr * s, y * s, tz + math.sin(a) * rr * s) @ S(0.1 * s), C(PRODS[i % 8]), 0.9, 0.4)
    sph(o, T(tx, 3.7 * s, tz) @ S(0.18 * s), GOLD, 0.8, 1.2)

def store(o, t=0.0, pud=True, fz_items=True):
    ground(o, T(0, -0.1, 0) @ S(30, 0.1, 30), C('#E9E9F0'), checker=1.2, gloss=0.5)
    box(o, T(0, 4, -9.6), 12, 4, 0.2, C('#CDEFE4'), 0.02, 0.1)
    for s in (-1, 1): box(o, T(s * 10, 4, -1), 0.2, 4, 9, C('#F2E3C6'), 0.02, 0.1)
    box(o, T(0, 5.6, -9.35), 11, 0.3, 0.05, C('#E23B3B'), 0.03, 0.4, emis=0.25)
    for i in range(23):
        x = -11 + i
        sph(o, T(x, 5.2 + 0.25 * math.cos(i * 1.3), -9.25) @ S(0.16), GOLD if i % 2 else RED, 0.9, 0.5, shadow=False)
    shelf(o, LS, C('#E0505A'), ITEMS_L)
    shelf(o, RS, C('#3BA8E0'), ITEMS_R)
    if pud: pudding(o, PUD, 0.75)
    freezer(o, FZ[0], FZ[1], fz_items)
    aisle_sign(o)
    checkout(o, t)
    fish_counter(o)
    xmas_tree(o, -7.5, -7.0, 1.2)
    xmas_tree(o, 7.8, -7.0, 1.0)

def pudding(o, p, s=1.0, plate=True, glow=0.0):
    x, y, z = p
    if plate: cyl(o, T(x, y + 0.02 * s, z) @ S(0.34 * s, 0.02 * s, 0.34 * s), C('#FFFFFF'), 0.6)
    sph(o, T(x, y + 0.26 * s, z) @ S(0.27 * s, 0.24 * s, 0.27 * s), C('#6B3A1E'), 0.6, glow)
    sph(o, T(x, y + 0.43 * s, z) @ S(0.21 * s, 0.09 * s, 0.21 * s), C('#FFF6E0'), 0.5, glow)
    for k in (-1, 1):
        box(o, T(x + k * 0.07 * s, y + 0.53 * s, z) @ RZ(-k * 0.5), 0.08 * s, 0.02 * s, 0.04 * s, C('#2F9E44'), 0.01, 0.5)
    for dx in (-0.03, 0.03, 0.0):
        sph(o, T(x + dx * s, y + 0.55 * s, z + (0.03 if dx == 0 else 0.0) * s) @ S(0.035 * s), C('#E2263B'), 0.8, 0.3)

def hand_pos(root, body, side=1, a=0.0, s=0.05):
    sc = CHARS[body].get('scale', 1.0)
    M = root @ S(sc) @ T(0, 0.92, 0) @ T(side * 0.63, 0.88, 0) @ RZ(side * s) @ RX(a) @ T(0, -0.92, 0)
    return tuple(M[:3, 3])

def hic(t, times, amp=0.16):
    return sum(pulse(t, tm, 0.22) for tm in times) * amp

def poof(o, p, t, at, r=0.8):
    puff(o, p, t, at, 14, r, 0.55)
    if 0 < t - at < 0.6: sparkle(o, p, t, 5, r * 0.9, s=0.06)

def milo(o, root, pose, t, nood=True, nface=HAM, narms=0.3, nb=0.0, nsq=1.0, belly=0.0):
    Hd = person(o, 'milo', 'milo', root, pose, t)
    if nood:
        R = root @ T(0.68, 1.86 + pose.get('bounce', 0.0) + nb, -0.02) @ S(0.56)
        noodle(o, R, {'face': nface, 'arms': narms, 'squash': nsq}, t=t)
        if belly > 0: sph(o, R @ T(0, 0.12, 0.22) @ S(0.27 * belly, 0.17 * belly, 0.13 * belly), CREAM, 0.3)
    return Hd

def nood_pud(o, root, t, face=GRIN, arms=1.0, sc=1.0, jolt=0.0):
    R = root @ T(0, jolt, 0) @ S(sc)
    noodle(o, R, {'face': face, 'arms': arms}, t=t)
    p = R @ T(0, 0.66, 0.05)
    pudding(o, tuple(p[:3, 3]), 0.42 * sc, plate=False)

def kitchen(o):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), C('#C9915A'), checker=1.0, gloss=0.35)
    box(o, T(0, 4, -4.5), 9, 4, 0.2, C('#F7E3A8'), 0.02, 0.1)
    box(o, T(-7, 4, 0), 0.2, 4, 6, C('#F7E3A8'), 0.02, 0.1)
    box(o, T(2.6, 3.6, -4.35), 1.3, 1.0, 0.05, C('#FFFFFF'), 0.02, 0.2)
    box(o, T(2.6, 3.6, -4.3), 1.15, 0.85, 0.05, C('#2A3A7A'), 0.02, 0.9, emis=0.5)
    for i in range(6):
        sph(o, T(1.8 + i * 0.3, 3.2 + 0.5 * math.sin(i * 2.1), -4.24) @ S(0.04), C('#FFFFFF'), 0.3, 1.2, shadow=False)
    # counter + fridge
    box(o, T(-3.6, 0.5, -3.7), 2.4, 0.5, 0.6, C('#FFFFFF'), 0.04, 0.4)
    box(o, T(-3.6, 1.03, -3.7), 2.45, 0.04, 0.65, C('#5A6475'), 0.02, 0.6)
    box(o, T(-6.0, 1.5, -3.6), 0.6, 1.5, 0.6, C('#E8EEF2'), 0.08, 0.7)
    xmas_tree(o, 4.8, -3.0)
    # table
    box(o, T(0.6, 1.0, 0.2), 1.4, 0.05, 0.85, C('#A0673A'), 0.03, 0.5)
    box(o, T(0.6, 1.06, 0.2), 1.2, 0.01, 0.7, C('#E23B3B'), 0.01, 0.3, checker=0.0)
    for sx in (-1.25, 1.25):
        for sz in (-0.7, 0.7):
            box(o, T(0.6 + sx, 0.5, 0.2 + sz), 0.06, 0.5, 0.06, C('#7A4E2D'), 0.02, 0.4)
TBL = 1.075

def room(o):
    kitchen(o)

# ---------------------------------------------------------------- scenes
def s01(t):  # hook: every time you hiccup... you teleport. 0-3.33
    o = []; set_street(o)
    jolt = hic(t, [1.43], 0.2)
    if t < 1.58:
        person(o, 'kid1', 'kid1', T(0.9, 0, 3.0), {**idle(t), 'face': HAPPY if t < 1.4 else SHOCK, 'bounce': jolt, 'aR': -0.4 * pulse(t, 1.43, 0.3)}, t)
    poof(o, (0.9, 1.3, 3.0), t, 1.52, 0.9)
    poof(o, (-1.6, 2.4, -6.0), t, 2.45, 0.9)
    if t > 2.5:
        k = back((t - 2.5) / 0.25)
        person(o, 'kid1', 'kid1', T(-1.6, 1.28, -6.0) @ S(max(0.01, k)), {**idle(t), 'face': VSHOCK, 'aL': -2.6, 'aR': -2.6 + 0.4 * math.sin(t * 14), 'sL': 0.4, 'sR': 0.4}, t)
    c = cam((0.8, 2.1, 10.2), (0.9, 1.8, 3.0), (-0.2, 2.8, 10.5), (-0.6, 1.6, -2.0), ramp(t, 1.6, 2.45), fov=42, t=t)
    return o, c, ENV_DAY, {}

def s02(t):  # One little hic, and pop! You're somewhere else. 3.33-5.44
    o = []; set_park(o)
    if t < 3.98:
        person(o, 'adult1', 'adult1', T(-0.5, 0, 2.0) @ RY(0.2), {**idle(t), 'face': HAPPY if t < 3.84 else SHOCK, 'bounce': hic(t, [3.86], 0.2)}, t)
    poof(o, (-0.5, 1.4, 2.0), t, 3.95, 0.9)
    if t < 4.21:
        c = cam((-0.3, 2.3, 9.4), (-0.4, 1.9, 2.0), (-0.3, 2.2, 8.8), (-0.4, 1.9, 2.0), ease((t - 3.33) / 0.9), fov=42, t=t)
        return o, c, ENV_DAY, {}
    poof(o, (6.0, 2.4, -4.0), t, 4.15, 0.9)
    person(o, 'adult1', 'adult1', T(6.0, 1.28, -4.0) @ RY(-0.4), {**idle(t), 'face': VSHOCK, 'aL': -2.4 + 0.5 * math.sin(t * 13), 'aR': -2.4 - 0.5 * math.sin(t * 13), 'sL': 0.5, 'sR': 0.5}, t)
    c = cam((3.6, 2.9, 4.6), (6.0, 2.5, -4.0), (3.9, 2.8, 4.0), (6.0, 2.5, -4.0), ease((t - 4.21) / 1.2), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s03(t):  # And I always get the hiccups on Christmas Eve. 5.44-7.86
    o = []; kitchen(o)
    if t < 6.6:
        milo(o, T(-0.6, 0, 1.2) @ RY(0.15), {**idle(t), 'face': BLUSH, 'bounce': hic(t, [6.53], 0.18)}, t)
    poof(o, (-0.6, 1.4, 1.2), t, 6.6, 0.8)
    poof(o, (1.3, 1.4, 0.4), t, 6.9, 0.8)
    if t > 6.95:
        milo(o, T(1.3, 0, 0.4) @ RY(-0.3), {**idle(t), 'face': SHOCK, 'aL': -1.2, 'sL': 0.4}, t, nface=HAMSHOUT, narms=0.8)
    c = cam((0.3, 2.4, 8.6), (0.3, 1.9, 0.8), (0.3, 2.3, 7.6), (0.3, 1.9, 0.8), ease((t - 5.44) / 2.4), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s04(t):  # Mom sent me to the supermarket for the very last Christmas pudding. 7.86-11.55
    o = []; kitchen(o)
    person(o, 'mom', 'mom', T(-0.95, 0, 1.6) @ RY(0.45), {**idle(t), 'face': HAPPY, 'aR': -1.5 * ramp(t, 8.1, 8.4), 'sR': 0.3}, t)
    sal = ramp(t, 9.4, 9.6)
    milo(o, T(1.05, 0, 1.8) @ RY(-0.45), {**idle(t, 1), 'face': DETER if t < 10.4 else GRIN, 'aR': -2.7 * sal, 'sR': 0.6 * sal, 'tilt': 0.1 * sal}, t)
    if t > 10.4:
        k = back((t - 10.4) / 0.35)
        pudding(o, (0.05, 3.2 + 0.08 * math.sin(t * 3), 1.4), 1.4 * k, plate=True, glow=0.25)
        sparkle(o, (0.05, 3.8, 1.4), t, 6, 0.9)
    c = cam((0.0, 2.7, 10.2), (0.0, 2.5, 1.4), (0.0, 2.8, 9.4), (0.0, 2.6, 1.4), ease((t - 7.86) / 3.7), fov=44, t=t)
    return o, c, ENV_ROOM, {}

def s05(t):  # My hamster Noodle rode along in my hood. 11.55-13.94
    o = []; store(o, t)
    z = -2.6 + 3.2 * ramp(t, 11.55, 13.9)
    wv = t > 12.2
    milo(o, T(0, 0, z), {**walk(t, 7, 0.45), 'face': HAPPY}, t, nface=GRIN if wv else HAM, narms=0.5 + 0.5 * math.sin(t * 12) * wv)
    c = cam((0.0, 2.35, z + 6.9), (0.25, 1.95, z), (0.0, 2.3, z + 6.6), (0.25, 2.0, z), ease((t - 11.55) / 2.4), fov=42, t=t)
    return o, c, ENV_ROOM, {}

H1 = [14.81, 15.57, 16.49]
def s06(t):  # Then it started. Hic... hic... hic! 13.94-17.17
    o = []; store(o, t)
    if t < 16.56:
        face = HAPPY if t < 14.8 else (SHOCK if t < 16.4 else VSHOCK)
        milo(o, T(0, 0, 0.5), {**idle(t), 'face': face, 'bounce': hic(t, H1, 0.2), 'aL': -0.4 * hic(t, H1, 5), 'sL': 0.1}, t, nface=HAM if t < 15.5 else HAMSHOUT, nb=hic(t, H1, 0.4))
    poof(o, (0, 1.5, 0.5), t, 16.55, 1.0)
    c = cam((0.0, 2.15, 7.4), (0.0, 2.05, 0.5), (0.0, 2.1, 6.7), (0.0, 2.05, 0.5), ease((t - 13.94) / 3.2), fov=42, t=t, shake=0.03 * sum(pulse(t, h, 0.25) for h in H1))
    return o, c, ENV_ROOM, {}

def s07(t):  # I popped into the freezer. Then on top of the cereal. 17.17-20.26
    o = []; store(o, t, fz_items=(t >= 18.64))
    if t < 18.64:
        poof(o, (0, 1.3, FZ[1]), t, 17.3, 1.0)
        if t > 17.35:
            sh = 0.03 * math.sin(t * 40)
            milo(o, T(sh, 0.45, FZ[1]), {**idle(t), 'face': SCARED, 'aL': -0.9, 'aR': -0.9, 'sL': -0.35, 'sR': -0.35}, t, nface=HAMSHOUT, narms=0.9)
        for i in range(14):
            rnd = random.Random(i)
            y = 3.2 - ((t * 0.8 + rnd.random() * 3) % 3)
            sph(o, T(rnd.uniform(-1.5, 1.5), y, FZ[1] + rnd.uniform(-0.6, 0.8)) @ S(0.04), C('#FFFFFF'), 0.3, 0.8, shadow=False)
        c = cam((0.0, 2.6, -0.4), (0.0, 1.75, FZ[1]), (0.0, 2.5, -1.0), (0.0, 1.75, FZ[1]), ease((t - 17.17) / 1.5), fov=42, t=t)
        return o, c, env_mix(ENV_ROOM, ENV_NIGHT, 0.25), {}
    poof(o, (LS[0], 3.9, LS[1]), t, 18.8, 1.0)
    if t > 18.85:
        k = back((t - 18.85) / 0.25)
        wob = math.sin(t * 9)
        milo(o, T(LS[0], 2.89, LS[1] - 0.05) @ S(max(0.01, k)) @ RZ(0.08 * wob), {**idle(t), 'face': VSHOCK, 'aL': -1.4, 'aR': -1.4, 'sL': 1.2 + 0.2 * wob, 'sR': 1.2 - 0.2 * wob}, t, nface=HAMSHOUT, narms=1.0)
    c = cam((-2.5, 1.0, 2.6), (-3.6, 3.4, -4.1), (-2.7, 1.1, 2.1), (-3.6, 3.5, -4.1), ease((t - 18.64) / 1.6), fov=46, t=t)
    return o, c, ENV_ROOM, {}

def s08(t):  # Then right into a stranger's shopping cart. Sorry! 20.26-23.19
    o = []; store(o, t)
    stop = 21.3
    x = -1.9 + 0.9 * (min(t, stop) - 20.26)
    lady_walk = t < stop
    person(o, 'lady', 'lady', T(x - 1.15, 0, 1.4) @ RY(math.pi / 2), {**(walk(t, 6, 0.4) if lady_walk else idle(t)), 'face': HAPPY if t < 20.95 else VSHOCK, 'aL': -1.3, 'aR': -1.3, 'yaw': -0.9 * ramp(t, 21.0, 21.3)}, t)
    cart(o, T(x, 0, 1.4) @ RY(math.pi / 2))
    poof(o, (x, 1.8, 1.4), t, 20.85, 0.9)
    if t > 20.9:
        k = back((t - 20.9) / 0.25)
        sorry = t > 22.6
        milo(o, T(x, 0.62, 1.4) @ S(max(0.01, k)), {**idle(t), 'face': VSHOCK if not sorry else BLUSH, 'aR': (-2.6 + 0.35 * math.sin(t * 14)) if sorry else -0.3, 'sR': 0.3, 'tilt': 0.12 * sorry}, t, nface=HAMSHOUT if not sorry else BLUSH, narms=0.8)
    c = cam((-1.4, 2.5, 9.6), (-1.4, 1.7, 1.4), (-1.1, 2.4, 8.8), (-1.1, 1.75, 1.4), ease((t - 20.26) / 2.9), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s09(t):  # Finally, there it was. The last pudding, on the top shelf. 23.19-26.35
    o = []; store(o, t, pud=False)
    pudding(o, PUD, 0.75, glow=0.25 + 0.15 * math.sin(t * 5))
    sparkle(o, (PUD[0], PUD[1] + 0.35, PUD[2] + 0.1), t, 6, 0.55, s=0.05)
    if t < 24.8:
        milo(o, T(2.5, 0, -2.0) @ RY(math.pi * 0.85), {**idle(t), 'face': HAPPY, 'nod': -0.4}, t)
        c = cam((4.4, 1.5, 2.8), (3.3, 2.1, -4.0), (4.3, 1.6, 2.2), (3.4, 2.2, -4.0), ease((t - 23.19) / 1.6), fov=44, t=t)
    else:
        c = cam((3.5, 2.2, -1.1), (3.6, 2.6, -4.15), (3.55, 2.4, -2.0), (3.6, 2.65, -4.15), ease((t - 24.8) / 1.5), fov=42, t=t)
    return o, c, ENV_ROOM, {}

MZ = 27.75
def s10(t):  # I reached for it... and a giant shadow fell over me. 26.35-29.60
    o = []; store(o, t)
    reach = ramp(t, 26.5, 26.9)
    turn = ramp(t, 29.1, 29.35)
    milo(o, T(3.45, 0, -3.05) @ RY(math.pi), {**idle(t), 'face': DETER if t < 28.7 else SCARED, 'bounce': 0.1 * reach + 0.03 * math.sin(t * 10) * reach, 'aR': -3.0 * reach * (1 - 0.6 * turn), 'sR': 0.1, 'yaw': -1.3 * turn}, t, nface=HAM if t < 28.6 else HAMSHOUT, narms=0.8 * (t > 28.6))
    if t > MZ - 0.6:
        zz = -0.9 + 2.2 * (1 - ramp(t, MZ - 0.6, MZ + 0.5))
        person(o, 'mayor', 'mayor', T(3.6, 0, zz) @ RY(math.pi), {**(walk(t, 5, 0.4) if t < MZ + 0.5 else idle(t)), 'face': ANGRY}, t, wig=1.0)
    c = cam((-1.6, 2.7, 3.4), (3.2, 2.2, -2.2), (-1.3, 2.8, 3.0), (3.2, 2.3, -2.0), ease((t - 26.35) / 3.2), fov=46, t=t)
    g = ramp(t, MZ + 0.2, MZ + 0.8)
    return o, c, env_mix(ENV_ROOM, ENV_GLOOM, 0.55 * g), {'vig': 1.0 + 0.4 * g}

def s11(t):  # Mayor Hush. "That pudding belongs to the mayor!" (LOW ANGLE) 29.60-32.02
    o = []; store(o, t)
    up = ramp(t, 31.1, 31.35)
    person(o, 'mayor', 'mayor', T(3.6, 0, -0.6), {**idle(t), 'face': ANGRY, 'aR': -2.9 * up + 0.2 * math.sin(t * 15) * up, 'sR': 0.2, 'aL': -0.5 * ramp(t, 30.2, 30.5), 'sL': 0.3}, t, wig=1.0)
    c = cam((3.3, 0.6, 6.4), (3.6, 3.3, -0.6), (3.3, 0.55, 5.9), (3.6, 3.4, -0.6), ease((t - 29.6) / 2.4), fov=50, t=t, roll=0.04, shake=0.04 * pulse(t, 31.49, 0.3))
    return o, c, env_mix(ENV_ROOM, ENV_GLOOM, 0.45), {'vig': 1.3}

GRAB = 32.27
def s12(t):  # He snatched it and marched to the checkout. 32.02-34.14
    o = []; store(o, t, pud=t < GRAB)
    ry = math.pi * (1 - ramp(t, 32.6, 32.95))
    z = -3.0 + 3.0 * ramp(t, 32.9, 34.1)
    x = 3.6 + 0.7 * ramp(t, 32.9, 34.1)
    a = -2.7 * ramp(t, 32.05, 32.25) if t < 32.6 else -1.3
    if t < 32.6: a = -2.7 * ramp(t, 32.05, 32.25)
    root = T(x, 0, z) @ RY(ry)
    person(o, 'mayor', 'mayor', root, {**(walk(t, 6.5, 0.5) if t > 32.9 else idle(t)), 'face': SMUG if t > GRAB else ANGRY, 'aR': a, 'sR': 0.05}, t, wig=1.0)
    if t >= GRAB:
        hp_ = hand_pos(root, 'mayor', 1, a, 0.05)
        pudding(o, (hp_[0], hp_[1] + 0.05, hp_[2]), 0.75)
    milo(o, T(2.3, 0, -2.2) @ RY(0.6), {**idle(t), 'face': SAD}, t, nface=ANGRY)
    c = cam((0.6, 3.2, 8.6), (3.6, 1.9, -1.4), (0.8, 3.0, 8.2), (3.9, 1.9, -0.8), ease((t - 32.02) / 2.1), fov=46, t=t)
    return o, c, ENV_ROOM, {}

PF = 34.99; NH = 36.15
def s13(t):  # Then Noodle went "Papa frita!"... hic! 34.14-36.82
    o = []; store(o, t)
    yell = PF - 0.05 < t < 35.9
    gone = t > NH + 0.1
    milo(o, T(0, 0, 0.4), {**idle(t), 'face': SAD if t < PF else (SHOCK if t < NH else VSHOCK)}, t, nood=not gone,
         nface=HAMSHOUT if yell or t > NH - 0.05 else HAM, narms=1.0 if yell else 0.3, nb=0.3 * pulse(t, PF, 0.4) + hic(t, [NH], 0.35))
    poof(o, (0.6, 2.05, 0.35), t, NH + 0.1, 0.5)
    if yell: confetti(o, (0.6, 3.2, 0.0), t - PF, n=40, seed=5, spread=2.5)
    c = cam((0.55, 2.3, 4.6), (0.45, 2.15, 0.4), (0.55, 2.25, 4.1), (0.45, 2.15, 0.4), ease((t - 34.14) / 2.7), fov=42, t=t, shake=0.06 * pulse(t, PF, 0.35) + 0.04 * pulse(t, NH, 0.25))
    return o, c, ENV_ROOM, {'flash': 0.12 * pulse(t, PF, 0.3)}

def s14(t):  # Uh oh. Noodle had caught my hiccups. 36.82-38.81
    o = []; store(o, t)
    h = ramp(t, 37.0, 37.25)
    milo(o, T(0, 0, 0.6), {**idle(t), 'face': SHOCK if t < 37.7 else VSHOCK, 'aL': -2.3 * h, 'aR': -2.3 * h, 'sL': -0.45 * h, 'sR': -0.45 * h, 'yaw': 0.35 * math.sin(t * 3) * (t < 37.6)}, t, nood=False)
    sparkle(o, (0.6, 2.1, 0.6), t, 5, 0.35, s=0.04)
    c = cam((0.0, 2.15, 7.1), (0.0, 2.05, 0.6), (0.0, 2.15, 6.5), (0.0, 2.05, 0.6), ease((t - 36.82) / 2.0), fov=42, t=t)
    return o, c, ENV_ROOM, {}

MX = 4.4
def mayor_walk(o, t, z, pud_on, face, hold=-1.3, wig=1.0, pose_extra=None):
    root = T(MX, 0, z)
    p = {**idle(t), 'face': face, 'aR': hold, 'sR': 0.05}
    if pose_extra: p.update(pose_extra)
    Hd = person(o, 'mayor', 'mayor', root, p, t, wig=wig)
    if pud_on:
        hp_ = hand_pos(root, 'mayor', 1, hold, 0.05)
        pudding(o, (hp_[0], hp_[1] + 0.05, hp_[2]), 0.75)
    return Hd

def s15(t):  # Hic! He popped onto the mayor's top hat. 38.81-40.99
    o = []; store(o, t)
    z = 0.4 + 1.0 * ramp(t, 38.81, 40.9)
    Hd = mayor_walk(o, t, z, True, SMUG, pose_extra={'bounce': abs(math.sin(t * 6)) * 0.04})
    top = (Hd @ T(0, 1.12, 0))[:3, 3]
    poof(o, tuple(top + np.array([0, 0.25, 0], 'f4')), t, 38.85, 0.6)
    if t > 38.9:
        k = back((t - 38.9) / 0.25)
        noodle(o, T(*top) @ S(0.5 * max(0.01, k)), {'face': GRIN if t > 39.5 else HAMSHOUT, 'arms': 0.6 + 0.4 * math.sin(t * 10)}, t=t)
    c = cam((2.4, 3.7, z + 7.6), (4.6, 3.5, z), (2.6, 3.7, z + 7.2), (4.7, 3.55, z), ease((t - 38.81) / 2.2), fov=44, t=t)
    return o, c, ENV_ROOM, {}

NG = 41.09
def s16(t):  # Hic! He popped away... with the pudding. 40.99-43.52
    o = []; store(o, t)
    has = t < NG + 0.08
    look = ramp(t, 42.7, 42.95)
    Hd = mayor_walk(o, t, 1.4, has, SMUG if t < 42.9 else SHOCK, pose_extra={'nod': 0.35 * look, 'yaw': 0.25 * look})
    top = (Hd @ T(0, 1.12, 0))[:3, 3]
    if has:
        noodle(o, T(*top) @ T(0, hic(t, [NG], 0.3), 0) @ S(0.5), {'face': HAMSHOUT if t > NG - 0.05 else GRIN, 'arms': 0.8}, t=t)
    poof(o, tuple(top + np.array([0, 0.25, 0], 'f4')), t, NG + 0.08, 0.6)
    hp_ = hand_pos(T(MX, 0, 1.4), 'mayor', 1, -1.3, 0.05)
    poof(o, (hp_[0], hp_[1] + 0.3, hp_[2]), t, NG + 0.08, 0.5)
    c = cam((4.7, 3.3, 7.4), (4.5, 3.05, 1.4), (4.7, 3.3, 6.8), (4.5, 3.05, 1.4), ease((t - 40.99) / 2.5), fov=44, t=t)
    return o, c, ENV_ROOM, {}

def s17(t):  # "Where is my pudding?" the mayor yelled. (LOW ANGLE) 43.52-45.47
    o = []; store(o, t)
    up = ramp(t, 43.6, 43.85)
    person(o, 'mayor', 'mayor', T(MX, 0, 1.4) @ RY(0.5 * math.sin((t - 43.5) * 4) * ramp(t, 44.6, 44.9)),
           {**idle(t), 'face': VSHOCK if t < 44.5 else ANGRY, 'aL': -2.9 * up, 'aR': -2.9 * up, 'sL': 1.1, 'sR': 1.1, 'bounce': 0.08 * pulse(t, 44.17, 0.3)}, t, wig=1.0)
    person(o, 'cashier', 'cashier', T(CASH[0], 0, CASH[1]) @ RY(-1.2), {**idle(t), 'face': SHOCK}, t)
    c = cam((3.8, 0.7, 7.4), (4.6, 3.2, 1.4), (3.7, 0.65, 6.9), (4.6, 3.3, 1.4), ease((t - 43.52) / 1.9), fov=50, t=t, shake=0.05 * pulse(t, 44.17, 0.35), roll=-0.03)
    return o, c, ENV_ROOM, {}

H2 = [45.57, 46.50, 47.43]; EV = 47.65
SPOTS = [(-1.9, 2.89, -4.05), (0.0, 1.02, FZ[1] + 0.45), (-1.5, 0.75, 1.6), (2.2, TOPY, -4.05), (0.6, 0.0, 3.2)]
def s18(t):  # Hic... hic... hic! Noodle was everywhere at once. 45.47-49.20
    o = []; store(o, t)
    cart(o, T(-1.5, 0, 1.6) @ RY(0.3))
    tgt = 0
    for i, h in enumerate(H2):
        if t >= h: tgt = i
    yaw = [1.0, 0.0, 0.9][tgt] if t < EV else 1.2 * math.sin(t * 9)
    person(o, 'mayor', 'mayor', T(1.6, 0, 0.6) @ RY(math.pi + yaw * 0.6), {**idle(t), 'face': VSHOCK if t > 45.6 else ANGRY, 'aL': -1.0, 'aR': -1.0, 'sL': 0.4, 'sR': 0.4}, t, wig=1.0)
    if t < EV:
        for i, h in enumerate(H2):
            nxt = H2[i + 1] if i + 1 < len(H2) else EV
            if h <= t < nxt:
                k = back((t - h) / 0.2)
                nood_pud(o, T(*SPOTS[i]) @ RY(0.3), t, HAMSHOUT, sc=1.0 * max(0.01, k))
            poof(o, (SPOTS[i][0], SPOTS[i][1] + 0.4, SPOTS[i][2]), t, h - 0.05, 0.6)
    else:
        for i, p in enumerate(SPOTS):
            if (int(t * 10) + i) % 3 != 0:
                nood_pud(o, T(*p) @ RY(0.3 * math.sin(t * 5 + i)), t, GRIN if i % 2 else HAMSHOUT, sc=1.0)
            if (int(t * 10) + i) % 3 == 0 and (t * 10) % 1 < 0.5:
                poof(o, (p[0], p[1] + 0.4, p[2]), t, math.floor(t * 10) / 10, 0.4)
    c = cam((0.5, 3.8, 10.6), (0.9, 1.7, -1.6), (0.5, 3.6, 9.9), (0.9, 1.7, -1.6), ease((t - 45.47) / 3.7), fov=48, t=t)
    return o, c, ENV_ROOM, {}

def s19(t):  # Aisle three. The fish counter. The mayor's coat pocket. 49.20-52.18
    o = []; store(o, t)
    if t < 49.85:
        nood_pud(o, T(0, 0, -3.2), t, GRIN, sc=0.9, jolt=0.15 * abs(math.sin(t * 8)))
        poof(o, (0, 0.5, -3.2), t, 49.22, 0.5)
        c = cam((0.0, 2.1, 3.6), (0.0, 2.15, -4.0), (0.0, 2.0, 3.2), (0.0, 2.2, -4.0), ease((t - 49.2) / 0.65), fov=46, t=t)
        return o, c, ENV_ROOM, {}
    if t < 50.72:
        x, z = FISH
        nood_pud(o, T(x + 0.1, 1.07, z + 0.15), t, GRIN, sc=0.8)
        fish(o, T(x + 0.1, 1.07 + 0.66 * 0.8 + 0.42 * 0.8 * 0.62, z + 0.15) @ RZ(0.2), C('#9FB4C8'))
        poof(o, (x + 0.1, 1.5, z + 0.15), t, 49.86, 0.5)
        c = cam((-4.9, 2.3, 6.2), (-4.9, 1.45, 1.5), (-4.9, 2.2, 5.6), (-4.9, 1.45, 1.5), ease((t - 49.85) / 0.85), fov=44, t=t)
        return o, c, ENV_ROOM, {}
    look = ramp(t, 51.3, 51.6)
    person(o, 'mayor', 'mayor', T(MX, 0, 1.4), {**idle(t), 'face': ANGRY if t < 51.4 else VSHOCK, 'nod': 0.45 * look}, t, wig=1.0)
    px, py, pz = MX + 0.31, 2.0, 1.4 + 0.36
    noodle(o, T(px, py + 0.12 + 0.05 * math.sin(t * 9), pz + 0.02) @ S(0.42), {'face': GRIN, 'arms': 0.9}, t=t)
    box(o, T(px, py - 0.06, pz + 0.04), 0.19, 0.13, 0.03, C('#4A5060'), 0.02, 0.4)
    poof(o, (px, py + 0.1, pz), t, 50.73, 0.4)
    c = cam((4.7, 2.85, 6.8), (4.65, 2.7, 1.4), (4.7, 2.8, 6.2), (4.65, 2.65, 1.4), ease((t - 50.72) / 1.4), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def laugh(t, ph=0.0):
    return {'face': GRIN, 'bounce': abs(math.sin(t * 11 + ph)) * 0.07, 'lean': 0.12 + 0.08 * math.sin(t * 11 + ph), 'aL': -0.6, 'aR': -0.6, 'sL': -0.3, 'sR': -0.3}

def s20(t):  # The whole store was laughing. Even the cashier. 52.18-54.70
    o = []; store(o, t)
    person(o, 'mayor', 'mayor', T(2.5, 0, -0.6), {**idle(t), 'face': ANGRY, 'aL': -0.3, 'aR': -0.3}, t, wig=0.5)
    for i, (nm, x, z, ry) in enumerate((('kid1', -0.4, 2.5, 0.4), ('lady', 0.0, 1.4, 0.2), ('girl', 3.4, 2.4, -0.4), ('kid3', 1.7, 3.3, -0.1), ('adult1', -1.2, 0.8, 0.5))):
        person(o, nm, nm, T(x, 0, z) @ RY(ry), laugh(t, i * 1.3), t)
    person(o, 'cashier', 'cashier', T(CASH[0], 0, CASH[1]) @ RY(-0.7), laugh(t, 2.0) if t > 53.6 else {**idle(t), 'face': NEUTRAL}, t)
    if t < 53.6:
        c = cam((1.2, 2.8, 10.6), (1.4, 1.8, 1.2), (1.2, 2.7, 9.8), (1.4, 1.8, 1.2), ease((t - 52.18) / 1.4), fov=44, t=t)
    else:
        c = cam((5.3, 2.4, 8.4), (6.3, 2.2, 2.2), (5.4, 2.4, 7.8), (6.3, 2.25, 2.2), ease((t - 53.6) / 1.1), fov=42, t=t)
    return o, c, ENV_ROOM, {}

LH = 55.45; DV = 56.33
def s21(t):  # Then one last hiccup... and Noodle was gone. 54.70-57.51
    o = []; store(o, t)
    bx, by, bz = CK[0], 1.04, 1.7
    if t < LH + 0.12:
        nood_pud(o, T(bx, by, bz) @ RY(-0.9), t, GRIN if t < LH - 0.05 else HAMSHOUT, sc=0.75, jolt=hic(t, [LH], 0.25))
    poof(o, (bx, by + 0.45, bz), t, LH + 0.12, 0.6)
    if t < DV:
        person(o, 'mayor', 'mayor', T(3.75, 0, 1.55) @ RY(math.pi / 2), {**idle(t), 'face': ANGRY if t < LH else SHOCK, 'aL': -1.5, 'aR': -1.5, 'lean': 0.1 + 0.15 * ramp(t, 56.0, DV)}, t, wig=0.6)
    else:
        k = ramp(t, DV, DV + 0.35)
        person(o, 'mayor', 'mayor', T(3.75 - 0.45 * k, 0.6 * math.sin(math.pi * k) + 0.3 * k, 1.55) @ RY(math.pi / 2) @ RX(1.25 * k), {'face': VSHOCK if k < 1 else SAD, 'aL': -2.9, 'aR': -2.9, 'lL': 0.3, 'lR': -0.3}, t, wig=1.0)
    c = cam((3.0, 2.2, 6.8), (4.8, 1.5, 1.7), (3.1, 2.2, 6.4), (4.8, 1.5, 1.7), ease((t - 54.7) / 1.6), fov=44, t=t) if t < DV else cam((4.6, 2.6, 8.8), (4.9, 1.4, 1.6), (4.6, 2.5, 8.4), (4.9, 1.4, 1.6), ease((t - DV) / 1.2), fov=50, t=t, shake=0.08 * pulse(t, DV + 0.35, 0.3))
    return o, c, ENV_ROOM, {}

def s22(t):  # When I got home, he was already on the kitchen table. 57.51-60.25
    o = []; kitchen(o)
    x = -3.2 + 2.3 * ramp(t, 57.51, 58.7)
    milo(o, T(x, 0, 1.6) @ RY(0.9 if t < 58.7 else 0.4), {**(walk(t, 7, 0.45) if t < 58.7 else idle(t)), 'face': HAPPY if t < 58.4 else VSHOCK}, t, nood=False)
    noodle(o, T(0.9, TBL, 0.35) @ RY(-0.3) @ S(0.8), {'face': GRIN, 'arms': 0.6 + 0.4 * math.sin(t * 8) * (t > 58.4)}, t=t)
    pudding(o, (0.9, TBL, -0.15), 0.5)  # hidden behind Noodle for now
    c = cam((0.0, 2.5, 9.0), (-0.1, 1.6, 0.6), (0.0, 2.4, 8.4), (-0.1, 1.6, 0.6), ease((t - 57.51) / 2.7), fov=44, t=t)
    return o, c, ENV_ROOM, {}

RB = 61.96
def s23(t):  # Next to an empty plate... with a very round belly. 60.25-63.32
    o = []; kitchen(o)
    px, pz = 0.25, 0.45
    cyl(o, T(px, TBL + 0.02, pz) @ S(0.34, 0.02, 0.34), C('#FFFFFF'), 0.6)
    rnd = random.Random(4)
    for i in range(7):
        sph(o, T(px + rnd.uniform(-0.18, 0.18), TBL + 0.05, pz + rnd.uniform(-0.18, 0.18)) @ S(0.025), C('#6B3A1E'), 0.4)
    sph(o, T(px + 0.05, TBL + 0.06, pz - 0.05) @ S(0.03), C('#E2263B'), 0.8, 0.3)
    b = 0.55 + 0.5 * back((t - RB) / 0.5) if t > RB else 0.55
    R = T(0.95, TBL, 0.4) @ RY(-0.35) @ S(0.8)
    noodle(o, R, {'face': BLUSH if t > RB + 0.3 else HAPPY, 'arms': 0.2, 'squash': 1 - 0.12 * (b - 0.6)}, t=t)
    sph(o, R @ T(0, 0.12, 0.22) @ S(0.3 * b, 0.19 * b, 0.15 * b), CREAM, 0.3)
    c = cam((0.4, 1.95, 4.4), (0.55, 1.35, 0.4), (0.45, 1.85, 3.8), (0.6, 1.35, 0.4), ease((t - 60.25) / 3.0), fov=42, t=t)
    return o, c, ENV_ROOM, {}

def s24(t):  # Where would your hiccups send you? 63.32-65.13
    o = []; kitchen(o)
    milo(o, T(-0.2, 0, 1.8), {**idle(t), 'face': GRIN, 'aR': -1.55, 'sR': 0.15, 'tilt': 0.08}, t, nface=GRIN, nsq=0.88, belly=1.0)
    sparkle(o, (-0.2, 2.6, 1.8), t, 5, 1.0)
    c = cam((0.0, 2.25, 8.4), (0.0, 2.1, 1.8), (0.0, 2.2, 7.9), (0.0, 2.1, 1.8), ease((t - 63.32) / 1.8), fov=42, t=t)
    return o, c, ENV_ROOM, {}

EH = 65.9
def s25(t):  # end card 65.13-68.43
    o = []; kitchen(o)
    if t < EH + 0.05:
        milo(o, T(-1.2, 0, 1.9), {**idle(t), 'face': GRIN if t < EH - 0.1 else SHOCK, 'bounce': hic(t, [EH], 0.2)}, t, nood=False)
    poof(o, (-1.2, 1.4, 1.9), t, EH + 0.05, 0.8)
    poof(o, (0.3, TBL + 1.3, 0.2), t, EH + 0.3, 0.8)
    if t > EH + 0.35:
        k = back((t - EH - 0.35) / 0.25)
        milo(o, T(0.3, TBL, 0.2) @ S(max(0.01, k)), {**idle(t), 'face': GRIN, 'aL': -2.6, 'aR': -2.6, 'sL': 0.3, 'sR': 0.3}, t, nood=False)
    R = T(1.4, TBL, 0.5) @ RY(-0.3) @ S(0.8)
    noodle(o, R, {'face': GRIN, 'arms': 0.5, 'squash': 0.88}, t=t)
    sph(o, R @ T(0, 0.12, 0.22) @ S(0.32, 0.2, 0.16), CREAM, 0.3)
    c = cam((0, 3.4, 11.0), (0, 3.6, 1.0), (0, 3.4, 10.2), (0, 3.6, 1.0), ease((t - 65.13) / 3.3), fov=44, t=t)
    return o, c, ENV_ROOM, {}

SCENES = [
    (0.0, 3.33, s01), (3.33, 5.44, s02), (5.44, 7.86, s03), (7.86, 11.55, s04), (11.55, 13.94, s05),
    (13.94, 17.17, s06), (17.17, 20.26, s07), (20.26, 23.19, s08), (23.19, 26.35, s09), (26.35, 29.60, s10),
    (29.60, 32.02, s11), (32.02, 34.14, s12), (34.14, 36.82, s13), (36.82, 38.81, s14), (38.81, 40.99, s15),
    (40.99, 43.52, s16), (43.52, 45.47, s17), (45.47, 49.20, s18), (49.20, 52.18, s19), (52.18, 54.70, s20),
    (54.70, 57.51, s21), (57.51, 60.25, s22), (60.25, 63.32, s23), (63.32, 65.13, s24), (65.13, 68.43, s25),
]
TOTAL = 68.43
CATCHPHRASE = ['Hic...', 'hic...', 'hic!']
BIG_PHRASES = [['Papa', 'frita!'], ['Where', 'would', 'your', 'hiccups', 'send', 'you?']]
EPISODE = 10
