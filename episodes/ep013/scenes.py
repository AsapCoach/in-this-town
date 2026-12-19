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
# Episode 13: "In this town, when you fall down, everybody near you falls too."
# Shape: new setting (the frozen lake at the Christmas skating show), no Mayor Hush. One-off rival Lady Twirl (never
# fallen, LOW ANGLE). Milo in five pillows; Noodle smells fries, "Papa frita!", Milo falls and fifty skaters fall in a
# spinning snowflake circle; a fry trips Lady Twirl. Ending: nobody wins but Noodle, who never fell (he was eating fries).

WHITE = C('#FFFFFF'); INK = C('#1E1E22'); RED = C('#E23B3B'); GOLD = C('#F5C242'); YEL = C('#FFC21A')
CHROME = C('#D8DCE6'); SNOW = C('#F4F8FF'); ICE = C('#8FD0EE')
ENV_LAKE = env_mix(ENV_DAY, ENV_GOLD, 0.25)
ENV_SHOW = env_mix(ENV_LAKE, ENV_NIGHT, 0.3)
ENV_WIN = env_mix(ENV_LAKE, ENV_GOLD, 0.6)

CHARS['twirl'] = dict(CHARS['crush'], shirt=C('#B45CFF'), pants=C('#F4F0FF'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='bun', face=GIRL, scale=1.12)
CHARS['grandma'] = dict(CHARS['teacher'], shirt=C('#C25BA0'), hair=C('#EDEDED'), face=HAPPY, scale=1.0)
PIL = [C('#BFE3FF'), C('#FFC4DD'), C('#C8F2D4'), C('#FFF0A8'), C('#FFFFFF')]
HATS = [C('#E23B3B'), C('#2E7D4A'), C('#4F8BFF'), C('#FFC21A'), C('#B45CFF'), C('#FF7A2C')]
CROWD_N = ['kid1', 'kid2', 'kid3', 'friend', 'girl', 'adult1', 'adult2', 'sis', 'grandma', 'teacher']

LX, LZ = 0.0, -3.0          # lake centre
IY = 0.17                   # skater root height on the ice
SX, SZ = 6.5, -6.0          # snack stand

# ------------------------------------------------------------------ props / set
def pine(o, x, z, s=1.0):
    cyl(o, T(x, 0.4 * s, z) @ S(0.22 * s, 0.4 * s, 0.22 * s), C('#6B4226'), 0.2)
    for h, r in ((1.2, 1.3), (2.1, 1.0), (2.9, 0.7)):
        cone(o, T(x, h * s, z) @ S(r * s, 0.95 * s, r * s), C('#2E7D4A'), 0.3)
        cone(o, T(x, (h + 0.45) * s, z) @ S(r * 0.55 * s, 0.5 * s, r * 0.55 * s), SNOW, 0.3)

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

def stand(o, t, glow=0.0):
    M = T(SX, 0, SZ)
    box(o, M @ T(0, 0.55, 0), 1.6, 0.55, 0.6, WHITE, 0.05, 0.3)
    for i in range(4): box(o, M @ T(-1.2 + 0.8 * i, 0.55, 0.61), 0.2, 0.5, 0.01, RED, 0.01, 0.4)
    box(o, M @ T(0, 1.14, 0.05), 1.7, 0.05, 0.7, C('#B07A4F'), 0.03, 0.4)
    for s in (-1, 1): box(o, M @ T(s * 1.55, 1.9, 0.5), 0.06, 0.75, 0.06, C('#8B5A2B'), 0.02, 0.3)
    box(o, M @ T(0, 1.6, -0.55), 1.6, 0.5, 0.05, C('#F2D9A6'), 0.03, 0.2)
    for i in range(8):   # striped awning
        box(o, M @ T(-1.575 + 0.45 * i, 2.75, 0.25) @ RX(0.35), 0.225, 0.05, 0.75, RED if i % 2 == 0 else WHITE, 0.02, 0.4)
    # sign with a big fry box
    box(o, M @ T(0, 3.35, 0.05), 1.0, 0.35, 0.06, YEL, 0.05, 0.5, emis=0.3 + glow)
    frybox(o, M @ T(0, 3.05, 0.15), 1.1)
    for x in (-0.9, 0.3, 1.0): frybox(o, M @ T(x, 1.19, 0.3), 0.8)
    rnd = random.Random(2)
    for i in range(6):   # steam
        u = (t * 0.6 + i / 6) % 1
        sph(o, M @ T(-0.9 + 0.35 * (i % 3) + 0.1 * math.sin(t * 2 + i), 1.6 + 1.2 * u, 0.3) @ S(0.12 * (1 - u) + 0.04), WHITE, 0.2, 0.4, shadow=False)

def snowfall(o, t, cx=0.0, cz=0.0, w=9.0, d=6.0, n=40, top=7.0):
    rnd = random.Random(11)
    for i in range(n):
        x0 = rnd.uniform(-w, w); z0 = rnd.uniform(-d, d); ph = rnd.random(); sp = 0.25 + 0.15 * rnd.random()
        u = (ph + t * sp / top * 1.6) % 1
        sph(o, T(cx + x0 + 0.3 * math.sin(t + i), top * (1 - u), cz + z0) @ S(0.045), WHITE, 0.2, 0.6, shadow=False)

def lake(o, t, stand_on=True, snow=True, glow=0.0, scx=0.0, scz=2.0):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), SNOW, gloss=0.25)
    cyl(o, T(LX, 0.0, LZ) @ S(12, 0.04, 12), ICE, 0.95, 0.06 + glow)
    for i in range(15):
        a = math.pi * (-0.12 + 1.24 * i / 14)
        r = 16.5 + 2.0 * (i % 2)
        pine(o, LX + math.cos(a) * r, LZ - math.sin(a) * r, 1.4 + 0.25 * (i % 3))
    for x, z in ((-14, 7), (14, 8), (-17, 2), (17, 1)): pine(o, x, z, 1.5)
    xtree(o, LX, LZ - 13.5, 2.6, t)
    for x in (-7.0, 7.0): lamp(o, x, LZ - 10.5, 0.8)
    if stand_on: stand(o, t)
    if snow: snowfall(o, t, scx, scz)

# ------------------------------------------------------------------ characters
def skater(o, body, root, pose=None, t=0.0, head=None, pill=None, tutu=False, blades=True, hat=None, nood=None):
    """character on skates; pill = 5 scales (front, back, left, right, head); nood = Noodle pose dict (in the hood)"""
    d = CHARS[body]; p = pose or {}; head = head or body
    sc = d.get('scale', 1.0)
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    for side, key in ((-1, 'lL'), (1, 'lR')):
        M = R @ T(side * 0.22, 0.92, 0) @ RX(p.get(key, 0.0)) @ T(0, -0.46, 0)
        box(o, M, 0.2, 0.46, 0.22, d['pants'], 0.08, 0.3)
        box(o, M @ T(0, -0.38, 0.03), 0.21, 0.09, 0.25, d['shoes'], 0.07, 0.5)
        if blades:
            box(o, M @ T(0, -0.53, 0.03), 0.04, 0.06, 0.3, CHROME, 0.02, 0.95)
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(o, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, d['shirt'], 0.1, 0.35)
    if d.get('hood'):
        box(o, Tor @ T(0, 0.96, -0.2), 0.36, 0.12, 0.12, d['shirt'], 0.1, 0.3)
        box(o, Tor @ T(0, 0.3, 0.265), 0.22, 0.1, 0.02, hexc('#E5651E'), 0.03, 0.3)
    if tutu:
        cyl(o, Tor @ T(0, 0.06, 0) @ S(0.82, 0.07, 0.62), C('#FF9FD6'), 0.5)
        cyl(o, Tor @ T(0, -0.02, 0) @ S(0.74, 0.06, 0.56), C('#FFD1EC'), 0.5)
        for i in range(5): sph(o, Tor @ T(-0.28 + 0.14 * i, 0.7 - 0.08 * abs(i - 2), 0.27) @ S(0.04), C('#FFF2B0'), 0.8, 1.0, shadow=False)
    for side, ka, ks in ((-1, 'aL', 'sL'), (1, 'aR', 'sR')):
        M = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)) @ T(0, -0.42, 0)
        box(o, M, 0.17, 0.44, 0.19, d['shirt'], 0.08, 0.35)
        box(o, M @ T(0, -0.46, 0), 0.15, 0.12, 0.16, SKIN, 0.08, 0.5)
    Hd = Tor @ T(0, 0.98, 0) @ RY(p.get('yaw', 0.0)) @ RX(p.get('nod', 0.0)) @ RZ(p.get('tilt', 0.0)) @ T(0, 0.34, 0)
    draw_head(o, Hd, head, p.get('face', CHARS[head]['face']), t)
    if tutu:
        for i, x in enumerate((-0.14, 0.0, 0.14)):
            cone(o, Hd @ T(x, 0.47 + 0.05 * (i == 1), 0.2) @ S(0.06, 0.1 + 0.05 * (i == 1), 0.04), GOLD, 0.9, 0.5)
    if hat is not None:
        sph(o, Hd @ T(0, 0.36, -0.02) @ S(0.42, 0.26, 0.4), hat, 0.3)
        box(o, Hd @ T(0, 0.24, 0), 0.43, 0.07, 0.41, WHITE, 0.05, 0.3)
        sph(o, Hd @ T(0, 0.66, -0.02) @ S(0.11), WHITE, 0.3)
    if pill:
        f, b, l, r, h = pill
        if f > 0.01: box(o, Tor @ T(0, 0.5, 0.38) @ S(f), 0.42, 0.38, 0.14, PIL[0], 0.13, 0.25)
        if b > 0.01: box(o, Tor @ T(0, 0.5, -0.38) @ S(b), 0.46, 0.4, 0.14, PIL[1], 0.13, 0.25)
        if l > 0.01: box(o, Tor @ T(-0.98, 0.55, 0) @ S(l), 0.15, 0.38, 0.33, PIL[2], 0.13, 0.25)
        if r > 0.01: box(o, Tor @ T(0.98, 0.55, 0) @ S(r), 0.15, 0.38, 0.33, PIL[3], 0.13, 0.25)
        if h > 0.01: box(o, Hd @ T(0, 0.56, -0.02) @ S(h), 0.46, 0.14, 0.42, PIL[4], 0.13, 0.25)
    if nood is not None:
        noodle(o, Tor @ T(0.46, 1.02, -0.28) @ S(0.55), nood, t=t)
    return Tor, Hd

FULL = (1, 1, 1, 1, 1)
def milo(o, root, pose, t, pill=FULL, nood=None):
    return skater(o, 'milo', root, pose, t, pill=pill, nood=nood)

def hood_pos(x, z, y=IY):
    return (x + 0.46, y + 0.92 + 1.02 + 0.18, z - 0.28)

def fall_back(root, k, lift=0.32):
    return root @ T(0, lift * k, 0) @ RX(-1.5 * k)

def fall_side(root, k, lift=0.3):
    return root @ T(0, lift * k, 0) @ RZ(-1.5 * k)

def glide(t, ph=0.0, amp=0.3):
    s = math.sin(t * 2.6 + ph)
    return dict(lL=s * amp, lR=-s * amp, aL=-s * 0.3, aR=s * 0.3, sL=0.35, sR=0.35, lean=0.12, roll=0.05 * s)

def falling_pose(k, face_air=SHOCK, face_down=VSHOCK):
    return dict(lL=-0.9 * k, lR=-0.6 * k, sL=0.3 + 2.0 * k, sR=0.3 + 2.0 * k, face=face_air if k < 0.95 else face_down)

def faceto(px, pz, cx, cz):
    return math.atan2(cx - px, cz - pz)

def ring_pos(i, n, r, phi):
    a = phi + i * 2 * math.pi / n + math.pi / 2
    x = LX + math.cos(a) * r; z = LZ + math.sin(a) * r
    return x, z, faceto(x, z, LX, LZ)

def notes(o, p, t, times, col=None):
    for j, wa in enumerate(times):
        d = t - wa
        if 0 <= d < 1.2:
            note(o, T(p[0] + 0.25 + 0.35 * d + 0.15 * j, p[1] + 0.3 + 0.9 * d, p[2] + 0.1) @ S(0.55 * (1 - d / 1.4)), col or [YEL, C('#FF6FA8'), C('#4FA3FF')][j % 3])

def trophy(o, M, s=1.0, t=0.0):
    G = M @ S(s)
    cyl(o, G @ T(0, 0.08, 0) @ S(0.32, 0.08, 0.32), C('#6B4226'), 0.5)
    box(o, G @ T(0, 0.55, -0.05), 0.15, 0.32, 0.14, GOLD, 0.07, 0.95, 0.35)
    box(o, G @ T(0, 0.32, 0.12), 0.15, 0.1, 0.25, GOLD, 0.07, 0.95, 0.35)
    box(o, G @ T(0, 0.17, 0.05), 0.03, 0.04, 0.36, CHROME, 0.02, 0.95, 0.2)
    sph(o, G @ T(0, 0.85, -0.05) @ S(0.08), C('#FF4D6D'), 0.9, 0.6)

def laugh(t, ph=0.0, k=1.0):
    return dict(bounce=abs(math.sin(t * 9 + ph)) * 0.08 * k, nod=(-0.15 + 0.1 * math.sin(t * 18 + ph)) * k)

def flashk(t, at, d=0.35):
    x = t - at
    return 0.0 if x < 0 or x > d else (1 - x / d) * 0.9

def splash(o, p, t, at):
    puff(o, (p[0], 0.25, p[2]), t, at, 12, 0.9, 0.6)

# ---------------------------------------------------------------- scenes
def s01(t):  # In this town, when you fall down, everybody near you falls too. 0-3.65
    o = []; lake(o, t)
    folks = [('adult1', -1.3, 1.8, 1.40, 'b'), ('kid2', 0.1, 0.9, 2.00, 's'), ('adult2', 1.5, 2.1, 2.40, 'b'), ('kid1', 2.6, 0.6, 2.85, 's')]
    for i, (nm, x, z, ta, mode) in enumerate(folks):
        k = ramp(t, ta, ta + 0.35)
        x += 0.25 * min(t, ta)
        R = T(x, IY, z)
        R = fall_back(R, k) if mode == 'b' else fall_side(R, k)
        pose = {**glide(t, i), **(falling_pose(k) if t > ta - 0.1 else {'face': HAPPY})}
        skater(o, nm, R, pose, t, hat=HATS[i])
        splash(o, (x, 0, z), t, ta + 0.35)
    c = cam((0.7, 3.6, 13.5), (0.7, 1.4, 1.4), (0.7, 3.2, 12.5), (0.7, 1.2, 1.4), ease(t / 3.65), fov=44, t=t, shake=0.05 * sum(pulse(t, f[3] + 0.35, 0.3) for f in folks))
    return o, c, ENV_LAKE, {}

def s02(t):  # One slip... and the whole street goes down like dominoes. 3.65-7.15
    o = []; set_street(o, cars=False)
    snowfall(o, t, 0, 0, 10, 5)
    for i in range(7):
        x = -6.0 + 2.0 * i
        ta = 3.94 + 0.36 * i
        k = ramp(t, ta, ta + 0.38)
        nm = CROWD_N[i % len(CROWD_N)]
        pose = {**idle(t, i), **walk(t, 5, 0.25 * (t < ta)), **(falling_pose(k) if t > ta - 0.12 else {'face': HAPPY}), 'sL': 0.3 + 2.2 * k, 'sR': 0.3 + 2.2 * k}
        skater(o, nm, fall_side(T(x, 0, 0.5), k, 0.28), pose, t, blades=False, hat=HATS[i % 6])
        puff(o, (x + 1.3, 0.3, 0.5), t, ta + 0.38, 8, 0.6, 0.5)
    cx = -4.0 + 8.5 * ramp(t, 3.8, 6.6)
    c = cam((cx, 4.0, 10.5), (cx, 1.0, 0.5), (cx, 4.0, 10.5), (cx, 1.0, 0.5), 0.0, fov=48, t=t, shake=0.03 * (4 < t < 6.6))
    return o, c, ENV_DAY, {}

def s03(t):  # Today was the big Christmas skating show on the frozen lake. 7.15-10.40
    o = []; lake(o, t, scx=0, scz=-3)
    for i in range(8):
        a = i * 2 * math.pi / 8 + t * 0.35
        x = LX + math.cos(a) * 5.5; z = LZ + math.sin(a) * 5.5
        yaw = math.atan2(-math.sin(a), math.cos(a))
        skater(o, CROWD_N[i], T(x, IY, z) @ RY(yaw), {**glide(t, i), 'face': HAPPY}, t, hat=HATS[i % 6])
    k = ease((t - 7.15) / 3.25)
    c = cam((0.0, 7.5, 15.0), (0.0, 1.2, -4.0), (0.0, 5.0, 12.5), (0.0, 1.6, -4.0), k, fov=50, t=t)
    return o, c, ENV_LAKE, {'flash': flashk(t, 8.15) * 0.3}

def s04(t):  # And I had never skated in my life. 10.40-12.40
    o = []; lake(o, t)
    shk = 1 if t > 10.9 else 0.3
    pose = {'face': SCARED, 'sL': 0.6 + 0.1 * math.sin(t * 25), 'sR': 0.6 + 0.1 * math.sin(t * 27), 'aL': -0.3, 'aR': -0.3,
            'roll': 0.06 * math.sin(t * 14) * shk, 'lL': 0.12 * math.sin(t * 16) * shk, 'lR': -0.12 * math.sin(t * 16) * shk, 'squash': 1 + 0.015 * math.sin(t * 30)}
    milo(o, T(0, IY, 3.0), pose, t, pill=None, nood={'face': SCARED if False else HAM, 'arms': 0.2})
    skater(o, 'kid3', T(-3.0 + 1.2 * (t - 10.4), IY, -1.5) @ RY(1.57), {**glide(t), 'face': HAPPY}, t, hat=HATS[2])
    c = cam((0.0, 2.5, 9.6), (0.0, 2.0, 3.0), (0.0, 2.4, 8.8), (0.0, 2.0, 3.0), ease((t - 10.4) / 2.0), fov=42, t=t)
    return o, c, ENV_LAKE, {}

P5 = (13.0, 13.2, 13.4, 13.6, 14.41)
def s05(t):  # So I wore five pillows. One was on my head. 12.40-14.90
    o = []; lake(o, t)
    pill = tuple(back((t - a) / 0.25) if t > a else 0.0 for a in P5)
    pose = {'face': DETER if t > 13.0 else SCARED, 'sL': 0.35, 'sR': 0.35, 'squash': 1 - 0.06 * pulse(t, 14.41, 0.3) - 0.03 * sum(pulse(t, a, 0.2) for a in P5[:4])}
    milo(o, T(0, IY, 3.0), pose, t, pill=pill, nood={'face': HAM, 'arms': 0.2})
    for a, p in zip(P5, ((0, 1.9, 3.5), (0, 1.9, 2.5), (-1.0, 1.7, 3.0), (1.0, 1.7, 3.0), (0, 3.0, 3.0))):
        puff(o, p, t, a, 8, 0.5, 0.45)
    c = cam((0.0, 2.7, 10.4), (0.0, 1.9, 3.0), (0.0, 2.8, 9.4), (0.0, 2.1, 3.0), ease((t - 12.4) / 2.5), fov=44, t=t)
    return o, c, ENV_LAKE, {}

CH1 = (17.34, 17.79, 18.20)
def s06(t):  # My hamster Noodle rode in my hood, singing, "Wobble, wobble, whee!" 14.90-18.75
    o = []; lake(o, t)
    sing = sum(pulse(t, a, 0.3) for a in CH1)
    nface = HAMSHOUT if any(a - 0.05 < t < a + 0.3 for a in CH1) else HAM
    milo(o, T(0, IY, 3.0), {'face': HAPPY if t < 17.2 else GRIN, 'sL': 0.35, 'sR': 0.35, 'roll': 0.12 * math.sin(t * 6) * (t > 17.2)}, t,
         nood={'face': nface, 'arms': 0.3 + 0.7 * sing, 'bounce': 0.25 * sing})
    hp_ = hood_pos(0, 3.0)
    notes(o, hp_, t, CH1)
    if t < 16.3:
        c = cam((0.0, 2.8, 9.4), (0.0, 2.1, 3.0), (0.2, 2.8, 8.4), (0.2, 2.2, 3.0), ease((t - 14.9) / 1.4), fov=44, t=t)
    else:
        c = cam((0.7, 3.0, 8.8), (0.4, 2.45, 3.0), (0.8, 3.0, 8.2), (0.5, 2.5, 3.0), ease((t - 16.3) / 2.4), fov=42, t=t)
    return o, c, ENV_LAKE, {}

def twirl_spin(t):
    return 8 * math.pi * eout((t - 18.75) / 2.7)

def s07(t):  # The star of the show was Lady Twirl. She has never fallen. 18.75-22.17
    o = []; lake(o, t)
    spinning = t < 21.2
    ang = twirl_spin(t)
    if spinning:
        pose = {'face': GIRL, 'aL': -2.4, 'aR': -2.4, 'sL': 0.7, 'sR': 0.7, 'lR': 0.9, 'lean': 0.05}
    else:
        pose = {'face': GIRL, 'sL': 1.1 + 0.1 * math.sin(t * 3), 'sR': 1.1, 'aL': -0.2, 'aR': -0.2, 'nod': -0.15 * ramp(t, 21.5, 21.8), 'tilt': 0.1}
    skater(o, 'twirl', T(0, IY, -2.0) @ RY(ang), pose, t, tutu=True)
    sparkle(o, (0, 2.0, -2.0), t, 9, 1.4, C('#FFF2B0'), 0.07)
    for i, x in enumerate((-3.4, 3.4)):
        skater(o, CROWD_N[i + 4], T(x, IY, -4.0) @ RY(-0.4 * math.copysign(1, x) + math.pi * 0), {'face': GRIN, 'aL': -1.4 + 0.3 * math.sin(t * 14), 'aR': -1.4 - 0.3 * math.sin(t * 14), 'sL': -0.3, 'sR': -0.3}, t, hat=HATS[i])
    c = cam((0.0, 2.7, 6.8), (0.0, 2.1, -2.0), (0.0, 2.9, 5.6), (0.0, 2.3, -2.0), ease((t - 18.75) / 3.4), fov=44, t=t)
    return o, c, ENV_SHOW, {'flash': flashk(t, 20.22) * 0.35}

def s08(t):  # Then she pointed at me. "Pillow boy. Stay off my ice." 22.17-25.43  (LOW ANGLE)
    o = []; lake(o, t)
    if 23.5 < t < 24.2:   # Milo reacts
        milo(o, T(0, IY, 3.0), {'face': SHOCK, 'sL': 0.35, 'sR': 0.35, 'squash': 1 - 0.05 * pulse(t, 23.6, 0.3)}, t, nood={'face': HAMSHOUT, 'arms': 0.8})
        c = cam((0.0, 2.6, 8.6), (0.0, 2.2, 3.0), (0.0, 2.6, 8.2), (0.0, 2.2, 3.0), ease((t - 23.5) / 0.7), fov=42, t=t)
        return o, c, ENV_LAKE, {}
    R = T(0, IY, -1.0) @ RY(0.15)
    if t < 23.5:
        pr = ramp(t, 22.6, 22.85)
        pose = {'face': ANGRY, 'aR': -1.55 * pr, 'sR': 0.05, 'sL': 0.6, 'aL': 0.3, 'nod': 0.12 * pulse(t, 23.35, 0.3)}
        c = cam((0.8, 0.5, 3.4), (0.0, 3.2, -1.0), (0.85, 0.45, 3.1), (0.0, 3.3, -1.0), ease((t - 22.17) / 1.3), fov=54, t=t, roll=0.06)
    else:
        pose = {'face': ANGRY, 'sL': 0.7, 'sR': 0.7, 'aL': 0.35, 'aR': 0.35, 'nod': 0.15 * pulse(t, 24.92, 0.3), 'lean': -0.05}
        c = cam((-0.7, 0.5, 3.3), (0.0, 3.2, -1.0), (-0.75, 0.45, 3.0), (0.0, 3.3, -1.0), ease((t - 24.2) / 1.2), fov=54, t=t, roll=-0.06)
    skater(o, 'twirl', R, pose, t, tutu=True)
    return o, c, ENV_SHOW, {}

def wob(t, times, amp=0.32, dur=0.5):
    v = 0.0
    for a in times:
        d = t - a
        if 0 <= d < dur: v += amp * math.sin(d * 18) * (1 - d / dur)
    return v

W9 = (26.50, 27.51, 27.92)
def s09(t):  # I took one step. Wobble. Two steps. Wobble, wobble. 25.43-28.54
    o = []; lake(o, t)
    z = 3.0 - 0.4 * ramp(t, 25.9, 26.25) - 0.4 * ramp(t, 26.95, 27.25)
    w = wob(t, W9)
    st1 = pulse(t, 26.05, 0.35) + pulse(t, 27.05, 0.35)
    pose = {'face': SCARED if abs(w) > 0.05 else DETER, 'roll': w, 'sL': 0.6 + 2.0 * abs(w), 'sR': 0.6 + 2.0 * abs(w), 'aL': -2 * w, 'aR': 2 * w,
            'lL': -0.5 * st1 + 0.6 * w, 'lR': -0.6 * w, 'lean': 0.1}
    milo(o, T(0, IY, z), pose, t, nood={'face': GRIN, 'arms': 0.5})
    c = cam((0.0, 2.6, 10.4), (0.0, 1.9, 2.5), (0.0, 2.5, 9.4), (0.0, 1.9, 2.4), ease((t - 25.43) / 3.1), fov=44, t=t)
    return o, c, ENV_LAKE, {}

MZ = 2.2
CH2 = (29.35, 29.74, 30.10)
def s10(t):  # Noodle cheered, "Wobble, wobble, whee!" 28.54-30.61
    o = []; lake(o, t)
    sing = sum(pulse(t, a, 0.3) for a in CH2)
    nface = HAMSHOUT if any(a - 0.05 < t < a + 0.3 for a in CH2) else GRIN
    milo(o, T(0, IY, MZ), {'face': BLUSH, 'roll': 0.1 * math.sin(t * 7), 'sL': 0.6, 'sR': 0.6}, t, nood={'face': nface, 'arms': 0.4 + 0.6 * sing, 'bounce': 0.3 * sing})
    for i, (x, z) in enumerate(((-2.4, -1.5), (2.6, -1.8), (-0.6, -3.5))):
        skater(o, CROWD_N[i + 1], T(x, IY, z), {**laugh(t, i), 'face': GRIN, 'aL': -0.4, 'aR': -0.4}, t, hat=HATS[i + 2])
    notes(o, hood_pos(0, MZ), t, CH2)
    c = cam((0.9, 3.0, 9.2), (0.4, 2.45, MZ), (1.0, 3.0, 8.6), (0.5, 2.5, MZ), ease((t - 28.54) / 2.1), fov=42, t=t)
    return o, c, ENV_LAKE, {}

def s11(t):  # Then Noodle smelled hot fries from the snack stand. 30.61-33.48
    o = []; lake(o, t)
    hx, hy, hz = hood_pos(0, MZ)
    if t < 31.85:
        sn = abs(math.sin(t * 22)) * (t > 31.0)
        milo(o, T(0, IY, MZ), {'face': HAPPY, 'sL': 0.6, 'sR': 0.6}, t, nood={'face': HAM, 'arms': 0.2, 'squash': 1 + 0.08 * sn, 'bounce': 0.05 * sn})
        for i in range(9):   # smell trail
            u = (i / 9 + t * 0.45) % 1
            x = 4.5 + (hx + 0.2 - 4.5) * u; y = 2.8 + (hy + 0.1 - 2.8) * u + 0.25 * math.sin(u * 12 + t * 3); z = -0.5 + (hz - -0.5) * u
            sph(o, T(x, y, z) @ S(0.07 + 0.04 * math.sin(i)), GOLD, 0.3, 0.9, shadow=False)
        c = cam((1.6, 3.0, 9.0), (0.5, 2.45, MZ), (1.5, 3.0, 8.4), (0.5, 2.5, MZ), ease((t - 30.61) / 1.2), fov=40, t=t)
        return o, c, ENV_LAKE, {}
    sparkle(o, (SX, 1.7, SZ + 0.5), t, 7, 1.3, C('#FFE27A'), 0.07)
    c = cam((4.4, 2.6, 2.6), (SX, 2.0, SZ), (4.7, 2.5, 1.8), (SX, 2.0, SZ), ease((t - 31.85) / 1.6), fov=42, t=t)
    return o, c, ENV_LAKE, {'flash': flashk(t, 31.89) * 0.3}

PF = 35.27
def noodle_flight(t):
    hx, hy, hz = hood_pos(0, MZ)
    u = ramp(t, 33.73, 34.9)
    if t < 34.9:
        return (hx + (3.0 - hx) * u, hy + (2.6 - hy) * u + 1.0 * math.sin(math.pi * u), hz + (0.5 - hz) * u)
    v = (t - 34.9) / 1.2
    return (3.0 + 0.6 * v, 2.6 + 0.1 * math.sin(math.pi * v), 0.5 - 0.4 * v)

def s12(t):  # He jumped out of my hood and yelled, "Papa frita!" 33.48-36.07
    o = []; lake(o, t)
    pf = pulse(t, PF, 0.5) + pulse(t, PF + 0.26, 0.5)
    if t < 33.73:
        milo(o, T(0, IY, MZ), {'face': HAPPY, 'sL': 0.6, 'sR': 0.6}, t, nood={'face': HAMSHOUT, 'arms': 1.0, 'squash': 0.85})
    else:
        milo(o, T(0, IY, MZ), {'face': SHOCK, 'sL': 0.6, 'sR': 0.6, 'yaw': 0.4 * ramp(t, 33.8, 34.1)}, t)
        x, y, z = noodle_flight(t)
        noodle(o, T(x, y, z) @ RY(0.6) @ RZ(-0.3) @ S(0.7), {'face': HAMSHOUT, 'arms': 1.0, 'squash': 1 + 0.2 * pf}, t=t)
        if t > PF - 0.1: sparkle(o, (x, y + 0.3, z), t, 8, 0.8, C('#FFD23F'), 0.08)
    if t < 34.9:
        c = cam((1.0, 2.8, 9.4), (1.0, 2.1, 1.5), (1.6, 2.9, 8.8), (1.6, 2.2, 1.3), ease((t - 33.48) / 1.4), fov=44, t=t)
    else:
        c = cam((2.3, 2.75, 3.6), (3.3, 2.55, 0.3), (2.4, 2.75, 3.2), (3.5, 2.6, 0.1), ease((t - 34.9) / 1.2), fov=42, t=t, shake=0.05 * pf)
    return o, c, ENV_LAKE, {}

def milo_x(t): return 0.9 * ramp(t, 36.3, 37.6)
def milo_air(t): return 1.2 * eout((t - 37.95) / 0.45) if t < 39.28 else max(0.0, 1.2 * (1 - (t - 39.28) / 0.1))

def s13(t):  # I grabbed for him... and my skates flew up in the air. 36.07-39.28
    o = []; lake(o, t)
    x = milo_x(t)
    k = ramp(t, 37.9, 38.4)
    reach = ramp(t, 36.2, 36.45)
    R = fall_back(T(x, IY + milo_air(t), MZ), k)
    fl = math.sin(t * 20) * k
    pose = {'face': SHOCK if t < 37.9 else VSHOCK, 'aR': -1.6 * reach * (1 - k) - 2.6 * k + 0.4 * fl, 'sR': 0.5, 'aL': -2.6 * k - 0.4 * fl, 'sL': 0.5 + 0.3 * (1 - k),
            'lean': 0.25 * reach * (1 - k), 'yaw': 0.3 * (1 - k), 'lL': -0.5 * k + 0.2 * fl, 'lR': -0.8 * k - 0.2 * fl}
    milo(o, R, pose, t)
    if t > 37.9: sparkle(o, (x, IY + 1.6, MZ), t, 5, 1.0, WHITE, 0.06)
    if t < 37.9:
        c = cam((0.6, 2.6, 9.6), (0.6, 1.7, MZ), (0.9, 2.5, 8.8), (0.9, 2.0, MZ), ease((t - 36.07) / 1.8), fov=44, t=t)
    else:
        c = cam((x + 7.0, 2.4, MZ + 2.0), (x, 1.7, MZ - 0.4), (x + 6.6, 2.5, MZ + 1.8), (x, 1.9, MZ - 0.4), ease((t - 37.9) / 1.4), fov=44, t=t)
    return o, c, ENV_LAKE, {}

LINE = [('kid1', -1.2, 40.62), ('girl', 0.6, 41.28), ('adult1', 2.4, 41.62), ('kid3', 4.2, 41.95), ('adult2', 6.0, 42.2)]
def s14(t):  # Bonk. I fell. The kid next to me fell. And the next... 39.28-42.30
    o = []; lake(o, t)
    mx = -3.0
    milo(o, fall_back(T(mx, IY + milo_air(t), 2.0), 1.0), {'face': VSHOCK if t < 40.0 else DETER, 'lL': -0.5 + 0.5 * ramp(t, 39.4, 39.7), 'lR': -0.8 + 0.8 * ramp(t, 39.4, 39.7), 'sL': 2.4, 'sR': 2.4, 'aL': -0.3, 'aR': -0.3}, t)
    splash(o, (mx, 0, 1.6), t, 39.36)
    if t > 39.4: sparkle(o, (mx, 0.9, 1.5), t, 5, 0.6, YEL, 0.08)
    for i, (nm, x, ta) in enumerate(LINE):
        k = ramp(t, ta - 0.32, ta)
        pose = {**glide(t, i, 0.1), **(falling_pose(k) if t > ta - 0.45 else {'face': SHOCK if t > 39.5 else HAPPY}), 'sL': 0.4 + 2.2 * k, 'sR': 0.4 + 2.2 * k}
        skater(o, nm, fall_side(T(x, IY, 2.0), k), pose, t, hat=HATS[i])
        puff(o, (x + 1.3, 0.3, 2.0), t, ta, 8, 0.6, 0.5)
    cx = -2.6 + 2.8 * ramp(t, 40.2, 41.0) + 3.0 * ramp(t, 41.1, 42.2)
    c = cam((cx, 3.0, 9.2), (cx, 1.2, 2.0), (cx, 3.0, 9.2), (cx, 1.2, 2.0), 0.0, fov=46, t=t, shake=0.12 * pulse(t, 39.36, 0.35))
    return o, c, ENV_LAKE, {}

RN = 12; RR = 2.7
def ring(o, t, phi, fall_t0=None, kfix=None, sit=0.0, arms_up=0.0, faces=None, twirl=None):
    for i in range(RN):
        x, z, yaw = ring_pos(i, RN, RR, phi)
        if kfix is not None: k = kfix
        else: k = ramp(t, fall_t0 + i * 0.11, fall_t0 + i * 0.11 + 0.35)
        nm = 'milo' if i == 0 else CROWD_N[i % len(CROWD_N)]
        if sit > 0:
            R = T(x, IY - 0.75 * sit, z) @ RY(yaw)
            pose = {'face': (faces[i] if faces else GRIN), 'lL': -1.45, 'lR': -1.45, 'aL': -2.8 * arms_up + 0.3 * math.sin(t * 12 + i) * arms_up, 'aR': -2.8 * arms_up - 0.3 * math.sin(t * 12 + i) * arms_up,
                    'sL': 0.3, 'sR': 0.3, 'bounce': 0.08 * abs(math.sin(t * 8 + i)) * arms_up}
        else:
            R = fall_back(T(x, IY, z) @ RY(yaw), k)
            pose = {**(falling_pose(k) if k > 0 else {'face': HAPPY}), 'sL': 0.4 + 1.1 * k, 'sR': 0.4 + 1.1 * k, 'lL': -0.2 * k, 'lR': 0.2 * k}
            if faces and k >= 0.95: pose['face'] = faces[i]
        if i == 0: skater(o, 'milo', R, pose, t, pill=FULL)
        else: skater(o, nm, R, pose, t, hat=HATS[i % 6])

def s15(t):  # Fifty people fell in a perfect circle. 42.30-44.49
    o = []; lake(o, t, scx=0, scz=-3)
    ring(o, t, 0.0, 42.45)
    skater(o, 'twirl', T(LX, IY, LZ), {'face': GIRL, 'sL': 1.1, 'sR': 1.1, 'aL': -0.2, 'aR': -0.2}, t, tutu=True)
    k = ease((t - 42.3) / 1.9)
    c = cam((0.0, 6.0, 7.0), (0.0, 1.0, -3.0), (0.0, 19.0, 0.8), (0.0, 0.0, -3.0), k, fov=50, t=t, sway=0.3)
    return o, c, ENV_LAKE, {}

def spin_phi(t):
    if t < 45.3: return 0.0
    if t < 47.75: return 1.0 * (t - 45.3) ** 2
    return 6.0 + 4.9 * (1 - math.exp(-(t - 47.75) * 0.6)) / 0.6 * 0.6

def flake(o, phi, k):
    if k <= 0.01: return
    for j in range(6):
        a = phi + j * math.pi / 3 + math.pi / 2 + math.pi / 12
        M = T(LX, 0.06, LZ) @ RY(-a)
        box(o, M @ T(0, 0, 3.5 * k), 0.07, 0.01, 3.2 * k, WHITE, 0.01, 0.3, emis=1.6, shadow=False)
        for s in (-1, 1):
            box(o, M @ T(s * 0.5, 0, 4.4 * k) @ RY(s * 0.7), 0.05, 0.01, 0.8 * k, WHITE, 0.01, 0.3, emis=1.6, shadow=False)

def s16(t):  # And the circle started spinning. Like a giant snowflake. 44.49-47.75
    o = []; lake(o, t, scx=0, scz=-3, glow=0.25 * ramp(t, 46.9, 47.2))
    phi = spin_phi(t)
    ring(o, t, phi, kfix=1.0, faces=[GRIN if i % 2 else VSHOCK for i in range(RN)])
    skater(o, 'twirl', T(LX, IY, LZ) @ RY(phi * 0.5), {'face': GIRL, 'sL': 1.1, 'sR': 1.1, 'aL': -0.2, 'aR': -0.2}, t, tutu=True)
    flake(o, phi, eout((t - 46.95) / 0.4) if t > 46.95 else 0.0)
    if t > 45.6: sparkle(o, (LX, 0.6, LZ), t, 10, 4.0, WHITE, 0.08)
    c = cam((0.0, 19.0, 0.8), (0.0, 0.0, -3.0), (0.0, 17.5, 0.3), (0.0, 0.0, -3.0), ease((t - 44.49) / 3.2), fov=50, t=t, sway=0.3, roll=0.25 * math.sin(t * 0.8))
    return o, c, ENV_LAKE, {'flash': flashk(t, 47.0) * 0.4}

def s17(t):  # Only one skater was still standing. Lady Twirl, right in the middle. 47.75-51.70
    o = []; lake(o, t, scx=0, scz=-3)
    phi = spin_phi(t)
    ring(o, t, phi, kfix=1.0, faces=[DETER] * RN)
    up = t > 49.7
    pose = {'face': GIRL, 'aL': -2.7 * up, 'aR': -2.7 * up, 'sL': 0.9 - 0.6 * up, 'sR': 0.9 - 0.6 * up, 'lR': 0.7 * up, 'tilt': 0.1}
    skater(o, 'twirl', T(LX, IY, LZ) @ RY(0.4 * math.sin(t * 0.7)), pose, t, tutu=True)
    if t > 49.7: sparkle(o, (LX, 2.4, LZ), t, 9, 1.2, C('#FFF2B0'), 0.08)
    c = cam((0.0, 3.6, 6.0), (0.0, 1.8, LZ), (0.0, 3.0, 4.6), (0.0, 2.2, LZ), ease((t - 47.75) / 3.9), fov=46, t=t)
    return o, c, ENV_SHOW, {'flash': flashk(t, 49.74) * 0.3}

def s18(t):  # She bowed. "See? I never fall." 51.70-53.49
    o = []; lake(o, t, scx=0, scz=-3)
    ring(o, t, spin_phi(t), kfix=1.0, faces=[DETER] * RN)
    bw = pulse(t, 52.0, 0.7)
    pose = {'face': GIRL if t < 52.3 else GIRLLAUGH, 'lean': 0.7 * bw, 'sL': 0.6 + 0.4 * bw, 'sR': 0.6 + 0.4 * bw, 'aL': 0.5 * bw, 'aR': 0.5 * bw, 'nod': 0.2 * bw, 'tilt': -0.12 * (t > 52.3)}
    skater(o, 'twirl', T(LX, IY, LZ), pose, t, tutu=True)
    c = cam((0.0, 3.0, 4.2), (0.0, 2.75, LZ), (0.0, 3.0, 3.8), (0.0, 2.8, LZ), ease((t - 51.7) / 1.8), fov=42, t=t)
    return o, c, ENV_SHOW, {}

def fry_pos(t):
    u = ramp(t, 53.6, 54.99)
    return (2.2 + (0.12 - 2.2) * u, 0.12, LZ + 0.7 + (0.1 - 0.7) * u)

def s19(t):  # Then a fry rolled under her skate. Swoosh. Down she went. 53.49-56.64
    o = []; lake(o, t, scx=0, scz=-3)
    if t >= 55.0: ring(o, t, spin_phi(t), kfix=1.0, faces=[DETER] * RN)
    if t < 55.0:
        skater(o, 'twirl', T(LX, IY, LZ), {'face': GIRLLAUGH, 'sL': 0.6, 'sR': 0.6, 'tilt': -0.12}, t, tutu=True)
        x, y, z = fry_pos(t)
        rot = (2.2 - x) / 0.06
        fry(o, T(x, y + 0.04, z) @ RX(math.pi / 2) @ RY(rot), s=2.4)
        if t > 54.9: sparkle(o, (0.1, 0.4, LZ + 0.2), t, 5, 0.3, YEL, 0.05)
        c = cam((2.6, 0.9, LZ + 3.8), (0.5, 0.8, LZ), (2.3, 0.85, LZ + 3.3), (0.3, 0.8, LZ), ease((t - 53.49) / 1.5), fov=46, t=t, sway=0.3)
        return o, c, ENV_SHOW, {}
    k = ramp(t, 55.3, 55.75)
    air = 0.9 * math.sin(math.pi * ramp(t, 55.3, 56.0))
    R = fall_back(T(LX, IY + air, LZ), k)
    fl = math.sin(t * 22) * k
    skater(o, 'twirl', R, {'face': SHOCK if k < 0.5 else VSHOCK, 'lL': -0.9 * k + 0.2 * fl, 'lR': -0.5 * k - 0.2 * fl, 'sL': 0.6 + 1.6 * k, 'sR': 0.6 + 1.6 * k, 'aL': -0.6 * fl, 'aR': 0.6 * fl}, t, tutu=True)
    fry(o, T(0.5 + 1.5 * ramp(t, 55.3, 55.8), 0.12 + 1.0 * math.sin(math.pi * ramp(t, 55.3, 55.8)), LZ + 0.6) @ RZ(t * 9), s=1.8)
    splash(o, (LX, 0, LZ - 0.6), t, 56.0)
    c = cam((0.0, 4.2, 4.4), (0.0, 1.2, LZ), (0.0, 3.8, 3.8), (0.0, 0.9, LZ), ease((t - 55.0) / 1.6), fov=44, t=t, shake=0.12 * pulse(t, 56.0, 0.35))
    return o, c, ENV_SHOW, {}

def s20(t):  # The crowd went wild. "Best show ever!" 56.64-58.93
    o = []; lake(o, t, scx=0, scz=-3)
    wild = ramp(t, 57.3, 57.6)
    sit = ramp(t, 56.7, 57.3)
    ring(o, t, spin_phi(t), kfix=1.0, sit=sit, arms_up=wild, faces=[GRIN] * RN)
    skater(o, 'twirl', fall_back(T(LX, IY, LZ), 1.0 - 0.5 * sit), {'face': VSHOCK, 'lL': -0.8, 'lR': -0.5, 'sL': 1.6, 'sR': 1.6}, t, tutu=True)
    if t > 57.52: confetti(o, (LX, 6.5, LZ), t - 57.52, n=90, seed=5, spread=7)
    c = cam((0.0, 5.6, 8.0), (0.0, 1.2, LZ), (0.0, 5.0, 7.0), (0.0, 1.3, LZ), ease((t - 56.64) / 2.3), fov=48, t=t, shake=0.05 * wild)
    return o, c, ENV_LAKE, {'flash': flashk(t, 57.52) * 0.3}

def s21(t):  # Who won the golden skate? The only one who never fell. 58.93-61.92
    o = []; lake(o, t, scx=0, scz=-3)
    if t < 60.3:
        trophy(o, T(0, 0.9, 1.0) @ RY(t * 1.3), 1.6, t)
        cyl(o, T(0, 0.45, 1.0) @ S(0.55, 0.45, 0.55), WHITE, 0.5)
        sparkle(o, (0, 2.0, 1.0), t, 8, 0.9, C('#FFF2B0'), 0.08)
        c = cam((0.0, 2.4, 6.6), (0.0, 1.6, 1.0), (0.0, 2.4, 5.8), (0.0, 1.7, 1.0), ease((t - 58.93) / 1.4), fov=42, t=t)
        return o, c, ENV_WIN, {'flash': flashk(t, 59.64) * 0.3}
    turn = ramp(t, 61.1, 61.5)
    ring(o, t, spin_phi(t), kfix=1.0, sit=1.0, arms_up=0.0, faces=[SHOCK if turn > 0.5 else DETER] * RN)
    skater(o, 'twirl', T(LX, IY - 0.75, LZ), {'face': DETER, 'lL': -1.45, 'lR': -1.45, 'sL': 0.3, 'sR': 0.3, 'yaw': 0.9 * turn}, t, tutu=True)
    c = cam((0.0, 4.6, 6.5), (0.0, 1.0, LZ), (1.0, 4.2, 5.6), (1.4, 1.0, LZ), ease((t - 60.3) / 1.6), fov=46, t=t)
    return o, c, ENV_LAKE, {}

NX, NY, NZ = SX, 1.19, SZ + 0.35
CH3 = (64.40, 64.81, 65.22)
def s22(t):  # Noodle. He was eating fries the whole time. Wobble, wobble, whee! 61.92-65.75
    o = []; lake(o, t, scx=SX, scz=SZ + 3)
    frypile(o, T(NX - 0.15, NY, NZ), 0.6, 0.25, 26, 3)
    sing = sum(pulse(t, a, 0.3) for a in CH3)
    w = wob(t, CH3, 0.35, 0.4)
    chew = (62.6 < t < 64.3)
    nface = HAMSHOUT if any(a - 0.05 < t < a + 0.3 for a in CH3) else (GRIN if t < 62.5 or t > 65.4 else HAM)
    B = noodle(o, T(NX, NY + 0.15, NZ) @ RZ(w) @ S(0.95), {'face': nface, 'arms': 0.6 + 0.4 * sing + 0.15 * abs(math.sin(t * 8)) * chew, 'squash': 0.86 + 0.04 * abs(math.sin(t * 10)) * chew, 'bounce': 0.12 * sing}, t=t)
    fry(o, B @ T(0.46, -0.05 + 0.05 * math.sin(t * 10) * chew, 0.3) @ RZ(0.5), s=1.2)
    trophy(o, T(NX + 0.75, NY, NZ - 0.05) @ RY(-0.4), 0.7, t)
    sparkle(o, (NX + 0.75, NY + 0.8, NZ), t, 5, 0.4, C('#FFF2B0'), 0.06)
    notes(o, (NX, NY + 0.6, NZ), t, CH3)
    c = cam((NX + 0.3, 2.3, NZ + 5.2), (NX + 0.3, 1.6, NZ), (NX + 0.3, 2.2, NZ + 4.4), (NX + 0.3, 1.6, NZ), ease((t - 61.92) / 2.0), fov=42, t=t)
    return o, c, ENV_WIN, {'flash': flashk(t, 62.02) * 0.4}

def s23(t):  # What would your town rule be? 65.75-67.56
    o = []; lake(o, t)
    milo(o, T(0, IY, 3.0), {'face': GRIN, 'aR': -2.6 + 0.3 * math.sin(t * 8), 'sR': 0.35, 'sL': 0.6, 'roll': 0.06 * math.sin(t * 5), 'tilt': 0.1}, t,
         nood={'face': GRIN, 'arms': 0.5})
    fry(o, T(0.46 + 0.32, IY + 2.25, 2.95) @ RZ(0.5), s=1.0)
    c = cam((0.0, 2.7, 10.0), (0.0, 2.15, 3.0), (0.0, 2.7, 9.2), (0.0, 2.15, 3.0), ease((t - 65.75) / 1.8), fov=42, t=t)
    return o, c, ENV_LAKE, {}

def s24(t):  # end card 67.56-70.86: everyone skating round, confetti
    o = []; lake(o, t, scx=0, scz=-3)
    for i in range(8):
        a = i * 2 * math.pi / 8 + t * 0.5
        x = LX + math.cos(a) * 4.5; z = LZ + 1.5 + math.sin(a) * 3.5
        yaw = math.atan2(-math.sin(a), math.cos(a))
        skater(o, CROWD_N[i], T(x, IY, z) @ RY(yaw), {**glide(t, i), 'face': GRIN}, t, hat=HATS[i % 6])
    milo(o, T(-0.9, IY, 0.8), {'face': GRIN, 'sL': 0.6, 'sR': 0.6, 'roll': 0.1 * math.sin(t * 5)}, t, nood={'face': GRIN, 'arms': 0.8})
    skater(o, 'twirl', T(0.9, IY, 0.5), {'face': GIRLLAUGH, 'sL': 0.6, 'sR': 0.6}, t, tutu=True, pill=(0, 0, 0, 0, 1))
    confetti(o, (0, 7, 0), t - 67.56, n=70, seed=4, spread=6)
    c = cam((0, 3.8, 10.5), (0, 2.0, 0.0), (0, 3.6, 9.5), (0, 2.0, 0.0), ease((t - 67.56) / 3.3), fov=46, t=t)
    return o, c, ENV_LAKE, {}

B = [0.0, 3.65, 7.15, 10.40, 12.40, 14.90, 18.75, 22.17, 25.43, 28.54, 30.61, 33.48, 36.07, 39.28, 42.30, 44.49, 47.75,
     51.70, 53.49, 56.64, 58.93, 61.92, 65.75, 67.56, 70.86]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 70.86
CATCHPHRASE = ['Wobble,', 'wobble,', 'whee!']
BIG_PHRASES = [['Papa', 'frita!'], ['What', 'would', 'your', 'town', 'rule', 'be?']]
EPISODE = 13
