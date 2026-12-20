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


# =====================================================================================
# Episode 14: "In this town, everybody bounces like a basketball... except me."
# Shape: @synelite1-style "...except me" loop. Snowy town square with a clock tower, no Mayor Hush. One-off rival
# Dribble Dan (best bouncer, LOW ANGLE, the huss kid). Bounce Race to ring the tower bell; all the bouncing shakes the
# tower and a bunny (Patryk) hangs by one ear; Milo just walks up the stairs and saves him. Judge = Papa Frita (a giant
# potato with a fry-bag hat) sings. Ending flips: the whole town walks, Milo bounces alone (loops to line 1).

WHITE = C('#FFFFFF'); INK = C('#1E1E22'); RED = C('#E23B3B'); GOLD = C('#F5C242'); YEL = C('#FFC21A')
SNOW = C('#F4F8FF'); BRICK = C('#C9744E'); CREAMW = C('#F2E3C6'); BALL = C('#F07A1A'); POT = C('#C99A5B')
ENV_SQ = env_mix(ENV_DAY, ENV_GOLD, 0.2)
ENV_RACE = env_mix(ENV_SQ, ENV_GOLD, 0.35)
ENV_TENSE = env_mix(ENV_SQ, ENV_GLOOM, 0.45)
ENV_IN = env_mix(ENV_ROOM, ENV_GOLD, 0.4)
ENV_WIN = env_mix(ENV_SQ, ENV_GOLD, 0.6)

CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=C('#E23B3B'), pants=C('#E23B3B'), shoes=WHITE, hair=INK, hairstyle='short', face=GRIN, scale=1.08)
CHARS['baker'] = dict(CHARS['adult1'], shirt=WHITE, pants=C('#3A3A48'), face=HAPPY)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['lil'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), hair=C('#3B2416'), hairstyle='pony', face=GIRL, scale=0.85)
CROWD_N = ['kid1', 'kid2', 'kid3', 'friend', 'girl', 'adult1', 'adult2', 'sis', 'baker', 'mail']
HATS = [C('#E23B3B'), C('#2E7D4A'), C('#4F8BFF'), C('#FFC21A'), C('#B45CFF'), C('#FF7A2C')]
DOGC = [C('#B5793F'), C('#F2F2F2'), C('#3A3A3A')]

TX, TZ = 0.0, -9.0          # clock tower
CLK_Y = 7.0                 # clock centre height
TOP_Y = 9.15                # bell-house floor (bunny sits on its front edge)

# ------------------------------------------------------------------ props / set
def winter_hat(o, Hd, col):
    sph(o, Hd @ T(0, 0.36, -0.02) @ S(0.42, 0.26, 0.4), col, 0.3)
    box(o, Hd @ T(0, 0.24, 0), 0.43, 0.07, 0.41, WHITE, 0.05, 0.3)
    sph(o, Hd @ T(0, 0.66, -0.02) @ S(0.11), WHITE, 0.3)

def chef_hat(o, Hd):
    cyl(o, Hd @ T(0, 0.52, 0) @ S(0.36, 0.2, 0.36), WHITE, 0.3)
    sph(o, Hd @ T(0, 0.78, 0) @ S(0.46, 0.22, 0.46), WHITE, 0.3)

def mail_cap(o, Hd):
    box(o, Hd @ T(0, 0.4, -0.02), 0.4, 0.1, 0.38, C('#24345A'), 0.08, 0.4)
    box(o, Hd @ T(0, 0.33, 0.42), 0.3, 0.03, 0.14, C('#24345A'), 0.03, 0.4)

def headband(o, Hd):
    box(o, Hd @ T(0, 0.2, 0), 0.39, 0.05, 0.36, WHITE, 0.03, 0.3)

def ball(o, p, s=0.27, spin=0.0):
    M = T(*p) @ RY(spin) @ RX(spin * 0.7)
    sph(o, M @ S(s), BALL, 0.45)
    box(o, M, s * 1.01, 0.012, 0.012, INK, 0.005, 0.2, shadow=False)
    box(o, M, 0.012, s * 1.01, 0.012, INK, 0.005, 0.2, shadow=False)
    box(o, M, 0.012, 0.012, s * 1.01, INK, 0.005, 0.2, shadow=False)

def bread_tray(o, M):
    box(o, M, 0.55, 0.03, 0.3, C('#B0B0B8'), 0.02, 0.8)
    for i in range(3):
        sph(o, M @ T(-0.32 + 0.32 * i, 0.12, 0) @ S(0.15, 0.1, 0.24), C('#D9963F'), 0.5)

def letter(o, M):
    box(o, M, 0.16, 0.11, 0.01, WHITE, 0.01, 0.2)
    box(o, M @ T(0.09, 0.05, 0.012), 0.03, 0.03, 0.003, RED, 0.005, 0.2, shadow=False)

def pine2(o, x, z, s=1.0):
    pine(o, x, z, s)

def tower(o, t, wob=0.0, spin=0.0, bell=0.0, door=0.0, glow=0.0):
    M = T(TX, 0, TZ) @ RZ(wob)
    box(o, M @ T(0, 4.5, 0), 1.6, 4.5, 1.6, BRICK, 0.05, 0.25)
    for y in (0.15, 3.0, 5.6, 8.9):
        box(o, M @ T(0, y, 0), 1.72, 0.12, 1.72, CREAMW, 0.04, 0.3)
    # windows
    for y in (3.9, ):
        for x in (-0.7, 0.7):
            box(o, M @ T(x, y, 1.61), 0.28, 0.45, 0.02, C('#3A4A7A'), 0.05, 0.9, 0.15)
    # clock
    cyl(o, M @ T(0, CLK_Y, 1.6) @ RX(math.pi / 2) @ S(1.3, 0.06, 1.3), C('#3A2A1A'), 0.5)
    cyl(o, M @ T(0, CLK_Y, 1.66) @ RX(math.pi / 2) @ S(1.15, 0.05, 1.15), C('#FFF8E8'), 0.4, 0.15 + glow)
    for i in range(12):
        a = i * math.pi / 6
        box(o, M @ T(math.sin(a) * 0.95, CLK_Y + math.cos(a) * 0.95, 1.72), 0.04, 0.09 if i % 3 else 0.14, 0.01, INK, 0.01, 0.2, shadow=False)
    hm = -(0.5 + spin * 6.0); mm = -(2.1 + spin * 30.0)
    box(o, M @ T(0, CLK_Y, 1.74) @ RZ(hm) @ T(0, 0.3, 0), 0.05, 0.32, 0.015, INK, 0.02, 0.3, shadow=False)
    box(o, M @ T(0, CLK_Y, 1.76) @ RZ(mm) @ T(0, 0.42, 0), 0.035, 0.46, 0.015, INK, 0.02, 0.3, shadow=False)
    sph(o, M @ T(0, CLK_Y, 1.78) @ S(0.08), GOLD, 0.8, shadow=False)
    # door
    box(o, M @ T(0, 1.15, 1.6), 0.72, 1.2, 0.03, C('#3A2A1A'), 0.03, 0.2)
    Dm = M @ T(-0.6, 1.1, 1.64) @ RY(-1.6 * door) @ T(0.6, 0, 0)
    box(o, Dm, 0.6, 1.1, 0.05, C('#8B5A2B'), 0.04, 0.4)
    sph(o, Dm @ T(0.42, 0, 0.07) @ S(0.06), GOLD, 0.8)
    # bell house
    box(o, M @ T(0, TOP_Y - 0.1, 0), 1.85, 0.12, 1.85, CREAMW, 0.04, 0.3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(o, M @ T(sx * 1.45, TOP_Y + 1.6, sz * 1.45), 0.16, 1.6, 0.16, CREAMW, 0.04, 0.3)
    box(o, M @ T(0, TOP_Y + 3.25, 0), 1.85, 0.12, 1.85, CREAMW, 0.04, 0.3)
    cone(o, M @ T(0, TOP_Y + 3.35, 0) @ S(2.3, 1.9, 2.3), RED, 0.4)
    cone(o, M @ T(0, TOP_Y + 3.38, 0) @ S(2.0, 0.25, 2.0), SNOW, 0.3)
    sph(o, M @ T(0, TOP_Y + 5.35, 0) @ S(0.16), GOLD, 0.9, 0.3)
    Bm = M @ T(0, TOP_Y + 3.15, 0) @ RZ(0.45 * math.sin(bell * 9) * min(1, bell * 3) * math.exp(-bell * 0.8) if bell > 0 else 0.0)
    cone(o, Bm @ T(0, -1.05, 0) @ S(0.62, 0.95, 0.62), GOLD, 0.95, 0.2)
    sph(o, Bm @ T(0, -1.1, 0) @ S(0.14), C('#8B6A20'), 0.8)
    return M

def tower_pt(x, y, z, wob):
    """world position of a point given in tower-local coords (pivot at base)"""
    c, s = math.cos(wob), math.sin(wob)
    return (TX + c * x - s * y, s * x + c * y, TZ + z)

def square(o, t, wob=0.0, spin=0.0, bell=0.0, door=0.0, snow=True, banner=False):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), SNOW, gloss=0.25)
    ground(o, T(0, 0.03, -1) @ S(13, 0.05, 13), C('#D9D4DE'), checker=1.0)
    for i, (wc, rc) in enumerate(HOUSE_COLS):
        a = -0.9 + i * 0.36
        house(o, math.sin(a) * 20, -math.cos(a) * 20, C(wc), C(rc), ry=-a, w=4.0, h=3.6)
    for x in (-9, 9):
        house(o, x * 1.6, 4, C('#F2E3C6'), C('#8E3B2E'), ry=-math.copysign(math.pi / 2, x), w=4, h=3.4)
    for i, x in enumerate((-10.5, -6.5, 6.5, 10.5)):
        pine(o, x, -10.5 + abs(x) * 0.3, 1.3 + 0.2 * (i % 2))
    for x, z in ((-7, -3), (7, -3), (-7, 5), (7, 5)): lamp(o, x, z, 0.4)
    tower(o, t, wob, spin, bell, door)
    if banner:
        for s in (-1, 1): box(o, T(s * 4.2, 1.8, -3.2), 0.1, 1.8, 0.1, C('#8B5A2B'), 0.03, 0.3)
        for i in range(9):
            box(o, T(-3.6 + 0.9 * i, 3.35, -3.2), 0.45, 0.3, 0.04, RED if i % 2 == 0 else WHITE, 0.02, 0.4)
    if snow: snowfall(o, t, 0, 0, 9, 6)

def dog(o, M, t, col, face=HAM, run=0.0, tail=True):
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
        box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226') if col != C('#6B4226') else INK, 0.04, 0.3)
    if tail:
        box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)

def bunny(o, M, t, face=HAM, shiver=0.0, hang=0.0):
    """white bunny, root at feet; hang>0: hanging from the tip of its right ear (M = that ear tip)"""
    if hang > 0:
        M = M @ RZ(0.25 * math.sin(t * 3.2)) @ T(-0.08, -1.18, 0)
    sh = 0.03 * math.sin(t * 40) * shiver
    R = M @ T(sh, 0, 0)
    sph(o, R @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), WHITE, 0.35)
    box(o, R @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, WHITE, 0.12, 0.35, face=face)
    sph(o, R @ T(0, 0.2, -0.22) @ S(0.09), WHITE, 0.3)
    for sx in (-1, 1):
        sph(o, R @ T(sx * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), WHITE, 0.3)
        sph(o, R @ T(sx * 0.17, 0.33, 0.17) @ S(0.06), WHITE, 0.3)
    # ears: left droops a little, right straight up (holds when hanging)
    for sx, a in ((-1, 0.35 + 0.6 * hang), (1, 0.08)):
        E = R @ T(sx * 0.09, 0.84, 0) @ RZ(-sx * a) @ T(0, 0.22, 0)
        box(o, E, 0.055, 0.22, 0.035, WHITE, 0.04, 0.3)
        box(o, E @ T(0, 0, 0.03), 0.03, 0.17, 0.01, C('#FF9FB0'), 0.01, 0.3, shadow=False)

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

# ------------------------------------------------------------------ characters
def bnc(t, ph=0.0, f=1.4, h=1.0):
    """bouncing ball motion: returns (height, squash)"""
    u = (t * f + ph) % 1
    y = h * 4 * u * (1 - u)
    sq = 1 - 0.2 * max(0.0, 1 - min(u, 1 - u) / 0.07)
    return y, sq

def bounce_pose(t, ph=0.0, f=1.4, face=HAPPY):
    u = (t * f + ph) % 1
    up = math.sin(math.pi * u)
    return dict(lL=-0.15 * up, lR=-0.15 * up, aL=-0.6 * up, aR=-0.6 * up, sL=0.25 + 0.5 * up, sR=0.25 + 0.5 * up, face=face)

def acc(o, name, Hd, hat=None):
    if name == 'baker': chef_hat(o, Hd)
    elif name == 'mail': mail_cap(o, Hd)
    elif name == 'dan': headband(o, Hd)
    elif hat is not None: winter_hat(o, Hd, hat)

def bouncer(o, name, x, z, t, ph=0.0, f=1.4, h=1.0, yaw=0.0, face=HAPPY, hat=None, pose=None):
    y, sq = bnc(t, ph, f, h)
    p = {**bounce_pose(t, ph, f, face), 'squash': sq, **(pose or {})}
    Hd = person(o, name, name, T(x, y, z) @ RY(yaw), p, t)
    acc(o, name, Hd, hat)
    return Hd, y

def walker(o, name, x, z, t, yaw=0.0, face=HAPPY, hat=None, ph=0.0, sp=6.0):
    Hd = person(o, name, name, T(x, 0, z) @ RY(yaw), {**walk(t + ph, sp, 0.45), 'face': face}, t)
    acc(o, name, Hd, hat)
    return Hd

def milo(o, root, pose, t, nood=None, snowface=0.0):
    Hd = person(o, 'milo', 'milo', root, pose, t)
    if nood is not None:
        noodle(o, Hd @ T(0, 0.5 + nood.get('hop', 0.0), 0) @ S(0.55), nood, t=t)
    if snowface > 0:
        for x, y in ((-0.15, 0.05), (0.12, -0.08), (0.0, 0.15), (0.2, 0.12), (-0.2, -0.12)):
            sph(o, Hd @ T(x, y, 0.36) @ S(0.11 * snowface), SNOW, 0.3, shadow=False)
    return Hd

def dribble(t, beat0=0.0, per=0.5, hand=1.0):
    """ball height above ground when dribbling at the side (period per)"""
    u = ((t - beat0) / per) % 1
    return 0.27 + (hand - 0.27) * (1 - abs(1 - 2 * u)) ** 0.8

def crowd_bounce(o, t, n=9, z0=-2.5, spread=5.0, f=1.4, h=1.0, seed=3, faces=None, skip=()):
    rnd = random.Random(seed)
    for i in range(n):
        x = -spread + 2 * spread * i / max(1, n - 1) + rnd.uniform(-0.5, 0.5)
        z = z0 + rnd.uniform(-2.0, 1.0)
        if i in skip: continue
        nm = CROWD_N[i % len(CROWD_N)]
        bouncer(o, nm, x, z, t, ph=rnd.random(), f=f * (0.9 + 0.2 * rnd.random()), h=h, face=(faces[i % len(faces)] if faces else HAPPY),
                hat=HATS[i % 6] if nm not in ('baker', 'mail') else None, yaw=rnd.uniform(-0.3, 0.3))

def stars(o, p, t, n=5, r=0.6):
    for i in range(n):
        a = t * 5 + i * 6.28 / n
        sph(o, T(p[0] + math.cos(a) * r, p[1] + 0.15 * math.sin(a * 2), p[2] + math.sin(a) * r * 0.6) @ S(0.09), YEL, 0.6, 1.5, shadow=False)

# ---------------------------------------------------------------- scenes
def s01(t):  # In this town, everybody bounces like a basketball... except me. 0-4.22
    o = []; square(o, t)
    crowd_bounce(o, t, 9, -1.5, 5.0, 1.5, 1.4, seed=3)
    dog(o, T(3.2, bnc(t, 0.3, 1.7, 0.9)[0], 1.6) @ RY(-0.5), t, DOGC[0])
    if t < 3.2:
        milo(o, T(0, 0, 3.0 - 0.0) , {**walk(t, 5.5, 0.35), 'face': HAPPY}, t)
        c = cam((0.0, 4.6, 15.0), (0.0, 2.0, 0.0), (0.0, 3.6, 13.0), (0.0, 1.8, 0.5), ease(t / 3.2), fov=46, t=t)
    else:
        milo(o, T(0, 0, 3.0), {'face': NEUTRAL, 'sL': 0.1, 'sR': 0.1}, t)
        c = cam((0.0, 2.5, 9.8), (0.0, 2.0, 3.0), (0.0, 2.4, 9.2), (0.0, 2.0, 3.0), ease((t - 3.2) / 1.0), fov=42, t=t)
    return o, c, ENV_SQ, {}

HB = (4.37, 5.27, 6.17)
def dan_hop(t, beats=HB, h=1.5, d=0.8):
    y = 0.0
    for a in beats:
        y = max(y, h * math.sin(math.pi * cl((t - a + 0.12) / d)))
    return y

def dan(o, x, z, t, y=0.0, yaw=0.0, face=GRIN, pose=None, ball_p=None, spin=0.0):
    Hd = person(o, 'dan', 'dan', T(x, y, z) @ RY(yaw), {'face': face, **(pose or {})}, t)
    headband(o, Hd)
    if ball_p is not None: ball(o, ball_p, spin=spin)
    return Hd

def s02(t):  # {huss} 4.22-7.22  Dribble Dan + the whole square chanting
    o = []; square(o, t)
    y = dan_hop(t)
    air = y > 0.05
    if not air:
        bp_ = (0.75, dribble(t, 4.0, 0.42, 1.1), 0.35)
    else:
        bp_ = (0.0, y + 2.75, 0.1)
    pose = {'aR': -3.0 if air else -0.4, 'aL': -3.0 if air else 0.2, 'sR': 0.1 if air else 0.25, 'sL': 0.1, 'lL': -0.3 * air, 'lR': -0.5 * air, 'squash': 1 - 0.12 * pulse(t, 4.37 + 0.65, 0.2)}
    for i in range(10):
        a = math.pi * (0.15 + 0.7 * i / 9)
        x = math.cos(a) * 4.5; z = -math.sin(a) * 3.0 - 0.5
        nm = CROWD_N[i]
        hop = dan_hop(t, HB, 0.5, 0.6)
        Hd = person(o, nm, nm, T(x, hop, z) @ RY(faceto(x, z, 0, 0.5)), {'face': GRIN, 'aL': -2.9, 'aR': -2.9, 'sL': 0.3, 'sR': 0.3}, t)
        acc(o, nm, Hd, HATS[i % 6])
    dan(o, 0, 0.5, t, y, 0.0, HAPPY if not air else GRIN, pose, bp_, t * 8)
    if t < 5.12:
        c = cam((0.6, 0.6, 5.6), (0.0, 2.4, 0.5), (0.7, 0.55, 5.2), (0.0, 2.6, 0.5), ease((t - 4.22) / 0.9), fov=56, t=t, roll=0.05)
    elif t < 6.02:
        c = cam((5.0, 2.4, 7.0), (0.0, 2.2, 0.0), (4.6, 2.4, 6.4), (0.0, 2.4, 0.0), ease((t - 5.12) / 0.9), fov=48, t=t)
    else:
        c = cam((-0.8, 0.5, 6.2), (0.0, 3.4, 0.5), (-0.9, 0.5, 5.6), (0.0, 3.6, 0.5), ease((t - 6.02) / 1.2), fov=58, t=t, roll=-0.06)
    return o, c, ENV_SQ, {'flash': sum(flashk(t, a, 0.2) for a in HB) * 0.25}

def s03(t):  # The baker bounces. 7.22-8.26
    o = []; square(o, t)
    Hd, y = bouncer(o, 'baker', -1.5, 1.0, t, ph=0.2, f=1.7, h=1.2, pose={'aL': -1.3, 'aR': -1.3, 'sL': 0.15, 'sR': 0.15})
    Tor = T(-1.5, y, 1.0) @ S(CHARS['baker']['scale'])
    bread_tray(o, Tor @ T(0, 1.95, 0.75))
    c = cam((-0.6, 2.8, 8.6), (-1.5, 2.3, 1.0), (-0.8, 2.6, 7.8), (-1.5, 2.4, 1.0), ease((t - 7.22) / 1.0), fov=44, t=t)
    return o, c, ENV_SQ, {}

def s04(t):  # The mailman bounces. 8.26-9.40
    o = []; square(o, t)
    Hd, y = bouncer(o, 'mail', 1.5, 1.0, t, ph=0.5, f=1.7, h=1.2, yaw=-0.3)
    box(o, T(1.85, y + 1.35, 1.0) @ RY(-0.3), 0.18, 0.28, 0.32, C('#8B5A2B'), 0.05, 0.3)
    rnd = random.Random(4)
    for i in range(7):
        d = t - 8.4 - i * 0.12
        if d > 0:
            letter(o, T(1.5 + rnd.uniform(-1.4, 1.4) * d * 1.3, 1.9 + 2.2 * d - 1.5 * d * d, 1.0 + rnd.uniform(0, 1) * d) @ RZ(d * 6 + i) @ RY(d * 4))
    c = cam((0.8, 2.8, 8.6), (1.5, 2.4, 1.0), (1.0, 2.6, 7.8), (1.5, 2.5, 1.0), ease((t - 8.26) / 1.1), fov=44, t=t)
    return o, c, ENV_SQ, {}

def s05(t):  # Even the dogs bounce. 9.40-10.92
    o = []; square(o, t)
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        y, sq = bnc(t, 0.15 * i, 1.8, 1.1)
        dog(o, T(x, y, 1.5) @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq)) @ RY(0.2 * (1 - i)), t, DOGC[i], HAMSHOUT if y > 0.6 else HAM)
    c = cam((0.0, 2.2, 9.6), (0.0, 1.4, 1.5), (0.0, 2.0, 8.8), (0.0, 1.4, 1.5), ease((t - 9.4) / 1.5), fov=44, t=t)
    return o, c, ENV_SQ, {}

def s06(t):  # Me? I just walk. 10.92-12.18
    o = []; square(o, t)
    crowd_bounce(o, t, 7, -2.0, 4.0, 1.5, 1.3, seed=8)
    shrug = pulse(t, 11.7, 0.5)
    milo(o, T(0, 0, 2.2 + 0.6 * (t - 10.92)), {**walk(t, 5.0, 0.35), 'face': NEUTRAL if t < 11.6 else DETER, 'sL': 0.1 + 0.6 * shrug, 'sR': 0.1 + 0.6 * shrug}, t, nood={'face': HAM})
    z = 2.2 + 0.6 * (t - 10.92)
    c = cam((0.0, 2.7, z + 7.2), (0.0, 2.1, z), (0.0, 2.7, z + 6.8), (0.0, 2.1, z), 0.0, fov=42, t=t)
    return o, c, ENV_SQ, {}

NB1 = (14.86, 15.28, 15.64)
def nood_hop(t, beats, h=0.45):
    return sum(h * math.sin(math.pi * cl((t - b + 0.08) / 0.32)) for b in beats)

def s07(t):  # My hamster Noodle bounces on my head, singing, "Boing, boing, bop!" 12.18-16.12
    o = []; square(o, t)
    hop = nood_hop(t, NB1) + (0.25 * abs(math.sin(t * 5)) if t < 14.7 else 0.0)
    sing = any(b - 0.08 < t < b + 0.25 for b in NB1)
    milo(o, T(0, 0, 3.0), {**idle(t), 'face': HAPPY if t < 14.7 else GRIN, 'nod': -0.1 * (t > 14.7)}, t, nood={'face': HAMSHOUT if sing else HAM, 'hop': hop, 'arms': 0.8 if sing else 0.2})
    if t > 14.7: notes(o, (0.2, 3.5, 3.0), t, NB1)
    if t < 14.7:
        c = cam((0.0, 3.0, 10.0), (0.0, 2.5, 3.0), (0.0, 3.0, 9.0), (0.0, 2.6, 3.0), ease((t - 12.18) / 2.5), fov=42, t=t)
    else:
        c = cam((0.4, 3.4, 7.8), (0.0, 2.95, 3.0), (0.5, 3.4, 7.3), (0.0, 3.0, 3.0), ease((t - 14.7) / 1.4), fov=42, t=t)
    return o, c, ENV_SQ, {}

def notes(o, p, t, times, col=None):
    for j, wa in enumerate(times):
        d = t - wa
        if 0 <= d < 1.2:
            note(o, T(p[0] + 0.25 + 0.35 * d + 0.15 * j, p[1] + 0.3 + 0.9 * d, p[2] + 0.1) @ S(0.55 * (1 - d / 1.4)), col or [YEL, C('#FF6FA8'), C('#4FA3FF')][j % 3])

def s08(t):  # The best bouncer is Dribble Dan. 16.12-18.00  (LOW ANGLE)
    o = []; square(o, t)
    k = cl((t - 16.3) / 1.3)
    y = 3.2 * math.sin(math.pi * k)
    air = y > 0.1
    dan(o, 0, 0.0, t, y, 4 * math.pi * eout(k), GRIN, {'aR': -3.0, 'aL': -0.6 * air, 'lL': -0.4 * air, 'lR': -0.2 * air, 'squash': 1 - 0.15 * pulse(t, 17.6, 0.2)},
        (0.12, y + 3.05, 0.1) if air else (0.75, dribble(t, 16.12, 0.42, 1.1), 0.35), t * 10)
    sparkle(o, (0, y + 1.8, 0), t, 8, 1.3, C('#FFF2B0'), 0.08)
    c = cam((0.9, 0.5 + 0.5 * y, 7.4), (0.0, 2.2 + 0.8 * y, 0.0), (1.0, 0.5 + 0.5 * y, 7.0), (0.0, 2.4 + 0.8 * y, 0.0), ease((t - 16.12) / 1.9), fov=58, t=t, roll=0.05)
    return o, c, ENV_RACE, {'flash': flashk(t, 17.36) * 0.3}

def s09(t):  # He laughed at me. "Walking? So last year." 18.00-20.50
    o = []; square(o, t)
    if t < 18.95:
        k = cl((t - 18.0) / 0.95)
        x = -2.4 + 4.8 * k; y = 3.0 * math.sin(math.pi * k)
        dan(o, x, 2.6, t, y, 1.57, GRIN, {'aL': -2.5, 'aR': -0.5, 'lL': -0.5, 'lR': -0.2}, (x + 0.2, y + 2.9, 2.6), t * 9)
        milo(o, T(0, 0, 3.0), {'face': SHOCK, 'nod': -0.4 * math.sin(math.pi * k), 'yaw': -0.5 + 1.0 * k}, t, nood={'face': HAMSHOUT})
        c = cam((0.0, 2.4, 11.0), (0.0, 2.6, 3.0), (0.0, 2.4, 10.5), (0.0, 2.6, 3.0), ease(k), fov=46, t=t)
        return o, c, ENV_SQ, {}
    y, sq = bnc(t, 0.0, 1.6, 0.9)
    pose = {**laugh(t, 0, 1.0), 'face': GRIN, 'aL': -0.4, 'aR': 0.3, 'sR': 0.6, 'squash': sq, 'tilt': 0.12}
    dan(o, 0, 0.5, t, y, 0.0, GRIN, pose, (0.85, dribble(t, 18.95, 0.42, 1.1) + y * 0.0, 0.85), t * 6)
    if t > 19.6: sph(o, T(0, 1.0, -0.6), WHITE, 0.0, 0.0)  # (dummy)
    c = cam((0.6, 0.55, 5.6), (0.0, 2.8, 0.5), (0.7, 0.5, 5.2), (0.0, 2.9, 0.5), ease((t - 18.95) / 1.6), fov=56, t=t, roll=0.05)
    return o, c, ENV_SQ, {}

def laugh(t, ph=0.0, k=1.0):
    return dict(bounce=abs(math.sin(t * 9 + ph)) * 0.08 * k, nod=(-0.15 + 0.1 * math.sin(t * 18 + ph)) * k)

LINEUP = [('kid1', -3.6), ('baker', -2.4), ('dan', -1.2), ('milo', 0.0), ('girl', 1.2), ('mail', 2.4), ('kid3', 3.6)]
def lineup(o, t, jump=None, wob=0.0, faces=None):
    for i, (nm, x) in enumerate(LINEUP):
        z = 0.0
        if jump is None:
            y = 0.0; sq = 1 - 0.06 * (0.5 + 0.5 * math.sin(t * 6 + i)) * (nm != 'milo')
            pose = {'face': (faces or {}).get(nm, DETER), 'lL': 0.25, 'lR': 0.25, 'lean': 0.25 * (nm != 'milo'), 'sL': 0.3, 'sR': 0.3, 'squash': sq, 'yaw': math.pi}
        else:
            if nm == 'milo':
                y = 0.0; pose = {'face': SCARED, 'sL': 0.6 + 0.1 * math.sin(t * 25), 'sR': 0.6, 'yaw': math.pi, 'roll': 0.05 * math.sin(t * 20) * (t > jump + 1)}
            else:
                yy, sq = bnc(max(0.0, t - jump), 0.0, 0.8, 3.0)
                y = yy; pose = {**bounce_pose(max(0.0, t - jump), 0.0, 0.8, GRIN), 'squash': sq, 'yaw': math.pi}
        root = T(x, y, z) @ RY(math.pi)
        if nm == 'milo':
            Hd = person(o, 'milo', 'milo', root, {**pose, 'yaw': 0.0}, t); noodle(o, Hd @ T(0, 0.5, 0) @ S(0.55), {'face': HAM}, t=t)
        elif nm == 'dan':
            dan(o, x, z, t, y, math.pi, pose['face'], {**pose, 'yaw': 0.0}, (x - 0.6, y + 1.1, z - 0.3))
        else:
            Hd = person(o, nm, nm, root, {**pose, 'yaw': 0.0}, t); acc(o, nm, Hd, HATS[i % 6])

def s10(t):  # Today was the Bounce Race. First to ring the clock tower bell wins. 20.50-24.40
    o = []; square(o, t, banner=True, bell=max(0.0, t - 23.7) * 0.6)
    lineup(o, t)
    if t < 22.75:
        c = cam((0.0, 3.6, 10.0), (0.0, 2.4, -3.0), (0.0, 3.4, 8.6), (0.0, 2.6, -3.0), ease((t - 20.5) / 2.2), fov=50, t=t)
    else:
        k = ease((t - 22.75) / 1.5)
        c = cam((0.0, 3.0, 5.0), (0.0, 4.0, TZ), (0.0, 4.0, 4.0), (0.0, TOP_Y + 2.2, TZ), k, fov=50, t=t)
    return o, c, ENV_RACE, {'flash': flashk(t, 23.7) * 0.3}

JUMP = 25.87
def s11(t):  # Three, two, one... The whole town jumped, and the ground shook. 24.40-27.96
    o = []
    if t < 25.78:
        square(o, t, banner=True)
        lineup(o, t, faces={'dan': GRIN, 'milo': SCARED})
        cx = [-1.2, 0.0, 1.2][min(2, int((t - 24.4) / 0.4))] if t < 25.6 else 0.0
        c = cam((cx + 0.4, 2.4, -4.2), (cx, 2.2, 0.0), (cx + 0.4, 2.4, -3.8), (cx, 2.2, 0.0), ease((t - 24.4) / 1.4), fov=46, t=t)
        return o, c, ENV_RACE, {}
    wob = 0.03 * math.sin(t * 9) * ramp(t, 27.0, 27.4)
    square(o, t, wob=wob, banner=True)
    lineup(o, t, jump=JUMP)
    sh = 0.12 * ramp(t, 27.1, 27.4)
    c = cam((7.5, 3.6, 8.5), (0.0, 3.2, -1.0), (8.2, 4.0, 9.4), (0.0, 3.6, -1.0), ease((t - 25.78) / 2.2), fov=50, t=t, shake=sh)
    return o, c, ENV_RACE, {'flash': flashk(t, JUMP) * 0.3}

def tower_bunny_pos(wob, slip=0.0):
    return tower_pt(0.3, TOP_Y, 1.55, wob)

def s12(t):  # Then we saw a tiny bunny, stuck on top of the tower. 27.96-30.83
    o = []; wob = 0.02 * math.sin(t * 7)
    square(o, t, wob=wob)
    bp_ = tower_bunny_pos(wob)
    bunny(o, T(*bp_) @ RZ(wob), t, HAMSHOUT if t > 29.07 else HAM, shiver=1.0)
    k = ease((t - 27.96) / 1.3)
    if t < 29.0:
        c = cam((0.0, 1.8, 6.0), (0.0, 3.0, TZ), (0.0, 1.8, 5.0), (0.0, 7.5, TZ), k, fov=52, t=t)
    else:
        c = cam((0.9, TOP_Y + 1.2, TZ + 4.6), (0.3, TOP_Y + 0.6, TZ + 1.5), (0.8, TOP_Y + 1.1, TZ + 4.1), (0.3, TOP_Y + 0.6, TZ + 1.5), ease((t - 29.0) / 1.8), fov=44, t=t)
    return o, c, ENV_TENSE, {}

def s13(t):  # A little girl screamed his name. 30.83-32.57
    o = []; square(o, t, wob=0.02 * math.sin(t * 7))
    sc = t > 31.55
    person(o, 'lil', 'lil', T(0, 0, 3.0), {'face': SHOCK if sc else SCARED, 'aR': -2.6 if not sc else -1.5, 'sR': 0.2, 'aL': -1.5 * sc, 'nod': -0.35, 'bounce': 0.04 * sc * abs(math.sin(t * 20))}, t)
    c = cam((0.0, 2.0, 7.4), (0.0, 1.9, 3.0), (0.0, 2.0, 6.8), (0.0, 1.95, 3.0), ease((t - 30.83) / 1.7), fov=42, t=t)
    return o, c, ENV_TENSE, {}

def s14(t):  # {patryk} 32.57-34.23
    o = []; wob = 0.02 * math.sin(t * 7)
    square(o, t, wob=wob)
    if t < 33.45:
        person(o, 'lil', 'lil', T(0, 0, 3.0), {'face': VSHOCK, 'aL': -1.9, 'aR': -1.9, 'sL': -0.35, 'sR': -0.35, 'nod': -0.4, 'lean': -0.15}, t)
        c = cam((0.4, 0.55, 5.4), (0.0, 2.4, 2.0), (0.4, 0.5, 5.2), (0.0, 2.5, 2.0), ease((t - 32.57) / 0.9), fov=56, t=t, shake=0.04)
        return o, c, ENV_TENSE, {'flash': flashk(t, 32.73) * 0.3}
    bp_ = tower_bunny_pos(wob)
    bunny(o, T(*bp_) @ RZ(wob) @ RY(0.5 * ramp(t, 33.5, 33.8)), t, HAMSHOUT, shiver=0.6)
    c = cam((0.3, TOP_Y + 0.9, TZ + 3.7), (0.3, TOP_Y + 0.6, TZ + 1.5), (0.3, TOP_Y + 0.85, TZ + 3.4), (0.3, TOP_Y + 0.6, TZ + 1.5), ease((t - 33.45) / 0.8), fov=42, t=t)
    return o, c, ENV_TENSE, {}

def s15(t):  # Everybody bounced to save him. The tower shook harder. 34.23-37.28
    o = []
    wob = 0.02 * math.sin(t * 7) + 0.07 * math.sin(t * 10) * ramp(t, 35.8, 36.3)
    square(o, t, wob=wob)
    bp_ = tower_bunny_pos(wob)
    bunny(o, T(*bp_) @ RZ(wob), t, HAMSHOUT, shiver=1.0)
    if t < 35.85:
        crowd_bounce(o, t, 10, -4.0 + 0.6 * (t - 34.23), 4.5, 1.2, 2.6, seed=11, faces=[GRIN, DETER])
        c = cam((0.0, 3.2, 8.5), (0.0, 3.0, -3.0), (0.0, 3.3, 8.0), (0.0, 3.3, -3.0), ease((t - 34.23) / 1.6), fov=50, t=t, shake=0.04)
    else:
        crowd_bounce(o, t, 10, -3.2, 4.5, 1.2, 2.6, seed=11, faces=[SHOCK])
        c = cam((5.5, 4.0, 6.0), (0.0, 6.0, TZ), (5.0, 4.3, 5.4), (0.0, 6.2, TZ), ease((t - 35.85) / 1.4), fov=52, t=t, shake=0.08)
    return o, c, ENV_TENSE, {}

BONK = 39.22
def s16(t):  # Dan bounced the highest... and bonked right into the clock. 37.28-40.63
    o = []
    hit = t > BONK
    wob = 0.03 * math.sin(t * 7) + (0.09 * math.sin((t - BONK) * 12) * math.exp(-(t - BONK) * 1.2) if hit else 0.0)
    square(o, t, wob=wob, spin=max(0.0, t - BONK))
    bp_ = tower_bunny_pos(wob)
    bunny(o, T(*bp_) @ RZ(wob), t, HAMSHOUT, shiver=1.0)
    k = cl((t - 37.4) / (BONK - 37.4))
    if not hit:
        x = 0.0; z = -3.0 + (TZ + 2.4 + 3.0) * k; y = (CLK_Y - 2.6) * math.sin(math.pi / 2 * k)
        face = DETER
    else:
        d = t - BONK
        x = 0.0; z = TZ + 2.4 + 1.5 * d; y = max(0.0, CLK_Y - 2.6 + 1.0 * d - 6.0 * d * d)
        face = VSHOCK
    dan(o, x, z, t, y, math.pi if not hit else 0.0, face, {'aL': -3.0, 'aR': -3.0, 'sL': 0.2, 'sR': 0.2, 'lL': -0.5, 'lR': -0.3})
    if hit: stars(o, (0, y + 2.9, z), t, 5, 0.5)
    if t < 38.6:
        c = cam((0.8, 0.6, 3.5), (0.0, 2.5, -4.0), (0.6, 1.5, 1.0), (0.0, 5.5, TZ), ease((t - 37.28) / 1.3), fov=56, t=t, roll=0.04)
    else:
        c = cam((2.2, CLK_Y - 0.5, TZ + 9.0), (0.0, CLK_Y - 0.3, TZ + 1.6), (2.0, CLK_Y - 0.6, TZ + 8.4), (0.0, CLK_Y - 0.5, TZ + 1.6), ease((t - 38.6) / 2.0), fov=48, t=t, shake=0.15 * pulse(t, BONK, 0.5))
    return o, c, ENV_TENSE, {'flash': flashk(t, BONK) * 0.45}

SLIP = 41.29; HANG = 42.27
def s17(t):  # The bunny slipped. He hung by one ear. 40.63-42.85
    o = []; wob = 0.03 * math.sin(t * 6)
    square(o, t, wob=wob)
    bp_ = tower_bunny_pos(wob)
    if t < SLIP:
        bunny(o, T(*bp_) @ RZ(wob + 0.15 * math.sin(t * 15)), t, VSHOCK, shiver=1.0)
    else:
        k = ramp(t, SLIP, SLIP + 0.4)
        tip = (bp_[0] + 0.1, bp_[1] - 0.02, TZ + 1.97)
        if t < SLIP + 0.4:
            bunny(o, T(bp_[0], bp_[1] - 1.1 * k, bp_[2] + 0.15 * k) @ RZ(2.5 * k), t, VSHOCK, shiver=0.5)
        else:
            bunny(o, T(*tip), t, VSHOCK, shiver=0.3, hang=1.0)
    c = cam((0.6, TOP_Y + 0.4, TZ + 4.6), (0.3, TOP_Y - 0.1, TZ + 1.5), (0.5, TOP_Y + 0.2, TZ + 4.0), (0.3, TOP_Y - 0.4, TZ + 1.5), ease((t - 40.63) / 2.1), fov=46, t=t, shake=0.05 * pulse(t, SLIP + 0.35, 0.4))
    return o, c, ENV_TENSE, {}

def s18(t):  # So I did what nobody here can do. I walked. 42.85-45.50
    o = []
    if t < 44.75:
        square(o, t, wob=0.02 * math.sin(t * 6))
        crowd_bounce(o, t, 7, -3.5, 4.0, 1.2, 1.8, seed=11, faces=[SHOCK])
        milo(o, T(0, 0, 3.0), {'face': DETER, 'nod': 0.08, 'tilt': 0.0}, t, nood={'face': HAM})
        c = cam((0.0, 2.5, 9.6), (0.0, 2.05, 3.0), (0.0, 2.4, 8.4), (0.0, 2.05, 3.0), ease((t - 42.85) / 1.9), fov=42, t=t)
        return o, c, ENV_TENSE, {}
    door = ramp(t, 45.0, 45.4)
    square(o, t, wob=0.0, door=door)
    z = TZ + 6.0 - 1.6 * (t - 44.75)
    milo(o, T(0.0, 0, z) @ RY(math.pi), {**walk(t, 5.0, 0.4), 'face': DETER}, t, nood={'face': HAM})
    c = cam((1.2, 2.6, z + 6.5), (0.0, 1.9, TZ + 1.6), (1.0, 2.6, z + 6.2), (0.0, 1.9, TZ + 1.6), 0.0, fov=46, t=t)
    return o, c, ENV_SQ, {}

def stairs(o, t):
    ground(o, T(0, -0.1, 0) @ S(12, 0.1, 12), C('#8B6A4A'))
    box(o, T(0, 6, -1.6), 8, 7, 0.2, BRICK, 0.02, 0.15)
    for i in range(16):
        box(o, T(-4.5 + 0.6 * i, 0.15 * (i + 1), -0.2), 0.3, 0.15 * (i + 1), 1.2, C('#B07A4F'), 0.02, 0.35)
    for x, y in ((-2.0, 3.5), (2.5, 6.0)):
        box(o, T(x, y, -1.35), 0.35, 0.55, 0.05, C('#FFE8A8'), 0.05, 0.6, 1.2)
    for i in range(0, 16, 3):
        box(o, T(-4.5 + 0.6 * i, 0.3 * i + 1.6, 0.9), 0.04, 1.2, 0.04, C('#6B4226'), 0.02, 0.4)
    box(o, T(0, 4.6, 0.9) @ RZ(math.atan2(0.3, 0.6)), 6.0, 0.05, 0.05, C('#6B4226'), 0.02, 0.4)

NB2 = (48.17, 48.62, 49.02)
def s19(t):  # Up the stairs. One quiet step at a time. "Boing, boing, bop!" 45.50-49.50
    o = []; stairs(o, t)
    u = (t - 45.5) * 1.55
    i = min(14.0, u)
    x = -4.5 + 0.6 * i; y = 0.3 * (math.floor(i) + 1) + 0.05 * (i % 1)
    hop = nood_hop(t, NB2, 0.25)
    sing = any(b - 0.08 < t < b + 0.25 for b in NB2)
    milo(o, T(x, y, 0.55) @ RY(math.pi / 2), {**walk(t, 4.0, 0.35), 'face': DETER if t < 47.9 else HAPPY, 'yaw': -0.4 if t > 47.9 else 0.0}, t, nood={'face': HAMSHOUT if sing else HAM, 'hop': hop, 'arms': 0.7 if sing else 0.2})
    if t > 47.9: notes(o, (x, y + 3.2, -0.2), t, NB2)
    c = cam((x + 0.5, y + 2.4, 9.0), (x + 0.3, y + 1.9, 0.55), (x + 0.5, y + 2.4, 9.0), (x + 0.3, y + 1.9, 0.55), 0.0, fov=44, t=t)
    return o, c, ENV_IN, {}

HUG = 50.24; RING = 51.61
def s20(t):  # At the top, I hugged the bunny... and rang the bell. 49.50-52.40
    o = []; square(o, t, bell=max(0.0, t - RING))
    tp = tower_bunny_pos(0.0)
    if t < 51.35:
        mx, mz = 0.3, TZ + 1.15
        hug = ramp(t, HUG - 0.25, HUG)
        Hd = milo(o, T(mx, TOP_Y, mz), {'face': HAPPY if t > HUG else DETER, 'aL': -1.4 * hug, 'aR': -1.4 * hug, 'sL': 0.1 - 0.35 * hug, 'sR': 0.1 - 0.35 * hug}, t, nood={'face': GRIN})
        if t < HUG - 0.2:
            bunny(o, T(tp[0] + 0.1, tp[1] - 0.02, TZ + 1.97), t, VSHOCK, shiver=0.3, hang=1.0)
        else:
            bunny(o, T(mx, TOP_Y + 1.15, mz + 0.45) @ S(0.9), t, GRIN if t > HUG + 0.2 else HAM)
        if t > HUG: sparkle(o, (mx, TOP_Y + 1.8, mz + 0.4), t, 6, 0.8, C('#FF9FB0'), 0.07)
        c = cam((0.9, TOP_Y + 2.2, TZ + 8.6), (0.3, TOP_Y + 1.9, mz), (0.8, TOP_Y + 2.2, TZ + 7.8), (0.3, TOP_Y + 1.95, mz), ease((t - 49.5) / 1.8), fov=42, t=t)
        return o, c, ENV_RACE, {}
    for i in range(6):
        d = t - RING - i * 0.25
        if 0 < d < 1.2:
            tor(o, T(TX, TOP_Y + 2.4, TZ + 0.3) @ RX(math.pi / 2) @ S(1.0 + 2.5 * d, 0.25, 1.0 + 2.5 * d), C('#FFE27A'), 0.3, 1.0 * (1 - d / 1.2))
    c = cam((0.0, TOP_Y + 1.6, TZ + 8.0), (0.0, TOP_Y + 2.2, TZ), (0.0, TOP_Y + 1.4, TZ + 9.0), (0.0, TOP_Y + 2.3, TZ), ease((t - 51.35) / 1.0), fov=50, t=t, shake=0.06 * pulse(t, RING, 0.4))
    return o, c, ENV_RACE, {'flash': flashk(t, RING) * 0.5}

PX, PZ = 0.0, 0.5
def s21(t):  # The judge, a giant potato in a fry hat, sang. 52.40-55.30
    o = []; square(o, t)
    if t < 53.5:
        crowd_bounce(o, t, 8, -2.5, 5.0, 1.0, 0.4, seed=5, faces=[SHOCK])
        potato(o, T(PX, 0, PZ - 3.0 + 2.0 * ease((t - 52.4) / 1.0)), t, HAPPY)
        c = cam((0.0, 2.8, 9.0), (0.0, 1.9, -1.0), (0.0, 2.6, 8.2), (0.0, 1.9, -1.0), ease((t - 52.4) / 1.1), fov=46, t=t)
    elif t < 54.25:
        potato(o, T(PX, 0, PZ - 1.0), t, GRIN)
        c = cam((0.0, 1.8, PZ + 4.0), (0.0, 1.7, PZ - 1.0), (0.0, 1.8, PZ + 3.6), (0.0, 1.7, PZ - 1.0), ease((t - 53.5) / 0.75), fov=44, t=t)
    else:
        potato(o, T(PX, 0, PZ - 1.0), t, GRIN)
        c = cam((0.0, 2.0, PZ + 4.6), (0.0, 1.9, PZ - 1.0), (0.0, 3.2, PZ + 3.8), (0.0, 3.0, PZ - 1.0), ease((t - 54.25) / 1.0), fov=44, t=t)
    return o, c, ENV_WIN, {}

def s22(t):  # {papa_fritas} 55.30-58.70  the potato sings, the town parties
    o = []; square(o, t)
    sing = 0.5 + 0.5 * math.sin(t * 11)
    if t < 56.95:
        potato(o, T(PX, 0.15 * abs(math.sin(t * 6)), PZ - 1.0), t, GRIN, sing, 0.15 * math.sin(t * 6))
        sparkle(o, (PX, 2.0, PZ - 1.0), t, 8, 1.6, C('#FFE27A'), 0.09)
        notes(o, (PX + 0.6, 2.8, PZ - 0.6), t, (55.46, 55.9, 56.35))
        c = cam((0.0, 2.2, PZ + 5.4), (0.0, 2.0, PZ - 1.0), (0.0, 2.1, PZ + 4.8), (0.0, 2.0, PZ - 1.0), ease((t - 55.3) / 1.6), fov=46, t=t)
        return o, c, ENV_WIN, {'flash': flashk(t, 55.46) * 0.35}
    potato(o, T(2.4, 0.15 * abs(math.sin(t * 6)), -2.0), t, GRIN, sing, 0.15 * math.sin(t * 6))
    crowd_bounce(o, t, 9, -3.0, 5.0, 1.6, 1.0, seed=6, faces=[GRIN])
    Hd = milo(o, T(-0.6, 0.0, 1.5), {'face': GRIN, 'aL': -2.8, 'aR': -2.8, 'sL': 0.15, 'sR': 0.15, 'bounce': 0.06 * abs(math.sin(t * 8))}, t, nood={'face': GRIN, 'hop': 0.2 * abs(math.sin(t * 8))})
    bunny(o, Hd @ T(0.0, 1.35, 0.0) @ S(0.8), t, GRIN)
    person(o, 'lil', 'lil', T(0.8, 0, 1.8), {'face': GIRLLAUGH, 'aL': -2.6, 'aR': -2.6, 'bounce': 0.08 * abs(math.sin(t * 9))}, t)
    confetti(o, (0, 7, 0), t - 56.95, n=90, seed=5, spread=7)
    c = cam((0.0, 3.6, 10.5), (0.0, 2.2, 0.0), (0.0, 3.4, 9.6), (0.0, 2.3, 0.0), ease((t - 56.95) / 1.8), fov=46, t=t)
    return o, c, ENV_WIN, {}

def s23(t):  # Now the whole town walks. Even Dan. Even the dogs. 58.70-61.88
    o = []; square(o, t)
    if t < 60.2:
        for i in range(8):
            x = -4.5 + 1.3 * i; z = -2.0 + 1.6 * (i % 2)
            nm = CROWD_N[i]
            walker(o, nm, x + 0.8 * (t - 58.7) * (1 if i % 2 else -1), z, t, 1.57 if i % 2 else -1.57, HAPPY, HATS[i % 6] if nm not in ('baker', 'mail') else None, i * 0.3)
        c = cam((0.0, 3.4, 10.0), (0.0, 1.9, -1.0), (0.0, 3.2, 9.2), (0.0, 1.9, -1.0), ease((t - 58.7) / 1.5), fov=46, t=t)
        return o, c, ENV_SQ, {}
    if t < 60.8:
        x = -0.6 + 0.9 * (t - 60.2)
        Hd = person(o, 'dan', 'dan', T(x, 0, 2.0) @ RY(1.2), {**walk(t, 5.0, 0.4), 'face': HAPPY, 'aR': -0.3, 'sR': 0.35}, t)
        headband(o, Hd)
        ball(o, (x + 0.35, 1.2, 2.3), spin=0.0)
        c = cam((0.0, 2.4, 8.4), (0.0, 1.9, 2.0), (0.0, 2.4, 8.0), (0.0, 1.9, 2.0), ease((t - 60.2) / 0.6), fov=42, t=t)
        return o, c, ENV_SQ, {}
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        dog(o, T(x - 0.6 + 0.8 * (t - 60.8), 0, 1.5 - 0.3 * i) @ RY(1.57), t, DOGC[i], HAM, run=1.0)
    c = cam((0.0, 1.8, 6.6), (0.0, 0.9, 1.2), (0.0, 1.7, 6.0), (0.0, 0.9, 1.2), ease((t - 60.8) / 1.1), fov=44, t=t)
    return o, c, ENV_SQ, {}

JMP2 = 62.62; FACE = 63.14
def s24(t):  # So I tried bouncing. Face first into the snow. 61.88-64.65
    o = []; square(o, t)
    for i in range(5):
        x = -4 + 2 * i
        walker(o, CROWD_N[i], x + 0.5 * (t - 61.88), -3.0 - (i % 2), t, 1.57, HAPPY, HATS[i % 6], i * 0.4)
    if t < JMP2:
        k = 0.0; y = 0.0; R = T(0, 0, 2.5)
        pose = {'face': DETER, 'lL': 0.3 * ramp(t, 62.2, 62.5), 'lR': 0.3 * ramp(t, 62.2, 62.5), 'squash': 1 - 0.1 * ramp(t, 62.2, 62.5)}
    else:
        d = t - JMP2
        k = ramp(t, JMP2 + 0.2, FACE + 0.1)
        y = max(0.0, 1.0 * math.sin(math.pi * cl(d / 0.6)))
        R = T(0, y + 0.15 * k, 2.5 + 0.9 * k) @ RX(1.5 * k)
        pose = {'face': SHOCK if t < FACE else VSHOCK, 'aL': -2.6 * (1 - k) - 0.5, 'aR': -2.6 * (1 - k) - 0.5, 'lL': 0.2, 'lR': 0.2}
    milo(o, R, pose, t, nood=None if t > FACE else {'face': HAMSHOUT})
    if t > FACE:
        puff(o, (0, 0.4, 3.6), t, FACE + 0.05, 14, 1.0, 0.7)
        noodle(o, T(0.9, max(0.0, 1.6 - 5 * (t - FACE) ** 2) + 0.0, 3.6) @ RY(-0.6) @ S(0.6), {'face': HAMSHOUT, 'arms': 1.0}, t=t)
    c = cam((2.8, 2.4, 9.0), (0.0, 1.4, 2.8), (2.6, 2.2, 8.2), (0.0, 1.0, 3.0), ease((t - 61.88) / 2.6), fov=44, t=t, shake=0.08 * pulse(t, FACE + 0.05, 0.4))
    return o, c, ENV_SQ, {}

def s25(t):  # What would your town rule be? 64.65-66.18
    o = []; square(o, t)
    Hd = milo(o, T(0, -0.62, 3.0), {'face': GRIN, 'lL': -1.45, 'lR': -1.45, 'aR': -2.6 + 0.3 * math.sin(t * 9), 'sR': 0.3, 'tilt': 0.1}, t, snowface=1.0)
    noodle(o, T(0.85, 0, 3.4) @ RY(-0.4) @ S(0.6), {**laugh(t), 'face': HAMSHOUT, 'arms': 0.8}, t=t)
    c = cam((0.0, 2.0, 8.8), (0.0, 1.5, 3.0), (0.0, 2.0, 8.0), (0.0, 1.55, 3.0), ease((t - 64.65) / 1.5), fov=42, t=t)
    return o, c, ENV_SQ, {}

def s26(t):  # In this town, everybody walks... except me. 66.18-69.17
    o = []; square(o, t)
    for i in range(8):
        x = -4.5 + 1.3 * i; z = -1.5 + 1.4 * (i % 2)
        nm = CROWD_N[i]
        walker(o, nm, x + 0.7 * (t - 66.18) * (1 if i % 2 else -1), z, t, 1.57 if i % 2 else -1.57, NEUTRAL, HATS[i % 6] if nm not in ('baker', 'mail') else None, i * 0.3)
    y, sq = bnc(t, 0.0, 1.5, 1.2 if t < 68.1 else 0.9)
    Hd = person(o, 'milo', 'milo', T(0, y, 3.0), {**bounce_pose(t, 0.0, 1.5, GRIN), 'squash': sq}, t)
    noodle(o, Hd @ T(0, 0.5 + 0.2 * abs(math.sin(t * 9.4)), 0) @ S(0.55), {'face': GRIN, 'arms': 0.8}, t=t)
    if t < 68.1:
        c = cam((0.0, 3.8, 12.5), (0.0, 2.0, 0.5), (0.0, 3.6, 11.5), (0.0, 2.0, 0.8), ease((t - 66.18) / 1.9), fov=46, t=t)
    else:
        c = cam((0.0, 2.6, 9.8), (0.0, 2.3, 3.0), (0.0, 2.6, 9.3), (0.0, 2.3, 3.0), ease((t - 68.1) / 1.1), fov=44, t=t)
    return o, c, ENV_SQ, {}

HB2 = (69.32, 70.22, 71.12)
def s27(t):  # {huss} 69.17-72.39  Milo and Dan jump on every huss, the town chants
    o = []; square(o, t)
    y = dan_hop(t, HB2, 1.4, 0.8)
    for i in range(10):
        a = math.pi * (0.15 + 0.7 * i / 9)
        x = math.cos(a) * 4.8; z = -math.sin(a) * 3.0 - 0.8
        nm = CROWD_N[i]
        hop = dan_hop(t, HB2, 0.5, 0.6)
        Hd = person(o, nm, nm, T(x, hop, z) @ RY(faceto(x, z, 0, 0.5)), {'face': GRIN, 'aL': -2.9, 'aR': -2.9, 'sL': 0.3, 'sR': 0.3}, t)
        acc(o, nm, Hd, HATS[i % 6])
    pose = {'aL': -3.0, 'aR': -3.0, 'sL': 0.15, 'sR': 0.15, 'lL': -0.3 * (y > 0.05), 'lR': -0.5 * (y > 0.05)}
    Hd = person(o, 'milo', 'milo', T(-0.8, y, 0.8), {**pose, 'face': GRIN}, t)
    noodle(o, Hd @ T(0, 0.5 + 0.3 * (y > 0.3), 0) @ S(0.55), {'face': HAMSHOUT, 'arms': 1.0}, t=t)
    dan(o, 0.8, 0.8, t, y, 0.0, GRIN, pose, (0.8, y + 2.85, 0.9), t * 8)
    if t < 70.1:
        c = cam((0.0, 0.6, 6.6), (0.0, 2.6, 0.8), (0.0, 0.55, 6.2), (0.0, 2.8, 0.8), ease((t - 69.17) / 0.9), fov=58, t=t, roll=0.05)
    elif t < 71.0:
        c = cam((4.6, 2.4, 7.2), (0.0, 2.3, 0.6), (4.2, 2.4, 6.6), (0.0, 2.5, 0.6), ease((t - 70.1) / 0.9), fov=48, t=t)
    else:
        c = cam((0.0, 2.8, 10.0), (0.0, 2.6, 0.6), (0.0, 3.0, 9.0), (0.0, 2.8, 0.6), ease((t - 71.0) / 1.4), fov=50, t=t)
    return o, c, ENV_WIN, {'flash': sum(flashk(t, a, 0.2) for a in HB2) * 0.25}

def s28(t):  # end card 72.39-75.69: everyone bouncing, confetti
    o = []; square(o, t)
    crowd_bounce(o, t, 9, -2.0, 5.0, 1.5, 1.3, seed=3, faces=[GRIN])
    y, sq = bnc(t, 0.3, 1.5, 1.0)
    Hd = person(o, 'milo', 'milo', T(0, y, 2.0), {**bounce_pose(t, 0.3, 1.5, GRIN), 'squash': sq}, t)
    noodle(o, Hd @ T(0, 0.5, 0) @ S(0.55), {'face': GRIN, 'arms': 0.8}, t=t)
    potato(o, T(3.2, 0, -1.0) @ RY(-0.4), t, GRIN, 0.5 + 0.5 * math.sin(t * 8), 0.1 * math.sin(t * 5))
    confetti(o, (0, 7, 0), t - 72.39, n=70, seed=4, spread=6)
    c = cam((0, 3.8, 11.5), (0, 2.2, 0.0), (0, 3.6, 10.5), (0, 2.2, 0.0), ease((t - 72.39) / 3.3), fov=46, t=t)
    return o, c, ENV_SQ, {}

B = [0.0, 4.22, 7.22, 8.26, 9.40, 10.92, 12.18, 16.12, 18.00, 20.50, 24.40, 27.96, 30.83, 32.57, 34.23, 37.28, 40.63,
     42.85, 45.50, 49.50, 52.40, 55.30, 58.70, 61.88, 64.65, 66.18, 69.17, 72.39, 75.69]
FNS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24,
       s25, s26, s27, s28]
SCENES = [(B[i], B[i + 1], FNS[i]) for i in range(len(FNS))]
TOTAL = 75.69
CATCHPHRASE = ['"Boing,', 'boing,', 'bop!"']
BIG_PHRASES = [['What', 'would', 'your', 'town', 'rule', 'be?']]
EPISODE = 14
