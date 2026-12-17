import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 5: "In this town, it only snows on you... when you're grumpy."
# Shape: underdog payoff, no villain. Hero's grumpy "mistake" saves Christmas and the whole town copies him.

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

SNOW = C('#F4F8FF'); CLOUD = C('#8E95A8'); CLOUD2 = C('#A9AFC0'); RED = C('#E8283C'); YEL = C('#FFC21A')
ENV_SNOW = env_mix(ENV_DAY, ENV_GLOOM, 0.25)

# extra cast (local copies, our own designs)
CHARS['grandma'] = dict(CHARS['teacher'], shirt=C('#C25BA0'), hair=C('#EDEDED'), face=HAPPY, scale=1.0)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#FFFFFF'), pants=C('#7A7A88'))
CHARS['mailman'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#2A3A5A'), hairstyle='short')
CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony')

# ---------------------------------------------------------------- helpers
def cloud(o, p, s=1.0, dark=0.0):
    col = CLOUD if dark > 0.5 else CLOUD2
    for dx, dy, dz, r in ((0, 0, 0, 0.62), (-0.55, -0.1, 0.05, 0.46), (0.55, -0.08, 0, 0.5), (0.22, 0.28, -0.05, 0.44), (-0.25, 0.22, 0.1, 0.4)):
        sph(o, T(p[0] + dx * s, p[1] + dy * s, p[2] + dz * s) @ S(r * s, r * s * 0.8, r * s), col, 0.2, shadow=False)

def flakes(o, p, t, s=1.0, n=14, seed=0, floor=0.0):
    """snow falling from a cloud at p down to floor"""
    if t <= 0: return
    rnd = random.Random(seed)
    h = p[1] - floor
    for i in range(n):
        ox = (rnd.random() - 0.5) * 1.4 * s; oz = (rnd.random() - 0.5) * 0.9 * s
        u = (t * 0.55 + rnd.random()) % 1.0
        if t * 0.55 < u and t < 2.0: continue   # first flakes still on their way
        y = p[1] - 0.3 * s - u * h
        x = p[0] + ox + 0.12 * math.sin(t * 2 + i)
        sph(o, T(x, y, p[2] + oz) @ S(0.055 * (0.7 + s * 0.3)), SNOW, 0.2, 0.35, shadow=False)

def grumpy_cloud(o, head, t, at, s=1.0, seed=0, floor=0.0, snow_at=None):
    """a cloud pops over a head at time `at` and snows"""
    if t < at: return
    k = back((t - at) / 0.35) if t < at + 0.35 else 1.0
    p = (head[0], head[1] + 0.9 * s, head[2])
    cloud(o, p, s * k)
    sa = at + 0.3 if snow_at is None else snow_at
    flakes(o, p, t - sa, s, int(10 + 6 * s), seed, floor)

def puff(o, p, t, at, n=12, seed=0, s=1.0):
    """a burst of snow puffs at time at"""
    d = t - at
    if d < 0 or d > 1.0: return
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.random() * 6.28; el = rnd.random() * 1.2
        r = eout(d / 0.6) * (0.6 + rnd.random() * 0.6) * s
        sc = 0.12 * s * (1 - d) + 0.001
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(el) * r, p[2] + math.sin(a) * r * 0.5) @ S(sc), SNOW, 0.2, 0.5, shadow=False)

def snow_layer(o, h):
    if h > 0.01:
        ground(o, T(0, h - 0.5, 0) @ S(80, 0.5, 80), SNOW, gloss=0.25)

def sky_snow(o, t, n=60, seed=5, area=(14, 10), cz=0.0, top=9.0):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.random() - 0.5) * area[0]; z = cz + (rnd.random() - 0.5) * area[1]
        u = (t * 0.3 + rnd.random()) % 1.0
        sph(o, T(x + 0.2 * math.sin(t + i), top - u * top, z) @ S(0.06), SNOW, 0.2, 0.35, shadow=False)

def milo(o, x, y, z, pose, ry=0.0, s=1.0):
    return character(o, 'milo', T(x, y, z) @ RY(ry) @ S(s), pose)

def head_of(x, y, z, sc=1.0):
    return (x, y + 2.62 * sc, z)

def sled(o, M, col=None):
    col = col or RED
    box(o, M @ T(0, 0.22, 0), 0.45, 0.05, 0.9, col, 0.05, 0.7)
    for s in (-1, 1):
        box(o, M @ T(s * 0.38, 0.08, 0), 0.03, 0.06, 0.95, C('#C9CED8'), 0.02, 0.9)
        box(o, M @ T(s * 0.38, 0.16, 0.95) @ RX(0.8), 0.03, 0.1, 0.03, C('#C9CED8'), 0.02, 0.9)

def snowman(o, M, s=1.0, hat=True):
    M = M @ S(s)
    sph(o, M @ T(0, 0.7, 0) @ S(0.8), SNOW, 0.3)
    sph(o, M @ T(0, 1.75, 0) @ S(0.58), SNOW, 0.3)
    sph(o, M @ T(0, 2.55, 0) @ S(0.42), SNOW, 0.3)
    for sx in (-1, 1): sph(o, M @ T(sx * 0.14, 2.65, 0.36) @ S(0.06), C('#1E1E22'), 0.5)
    cone(o, M @ T(0, 2.55, 0.55) @ RX(math.pi / 2) @ S(0.08, 0.3, 0.08), C('#FF8A1F'), 0.4)
    box(o, M @ T(0, 2.2, 0), 0.5, 0.08, 0.5, RED, 0.06, 0.3)
    if hat:
        cyl(o, M @ T(0, 2.95, 0) @ S(0.42, 0.03, 0.42), C('#1E1E22'), 0.6)
        cyl(o, M @ T(0, 3.2, 0) @ S(0.28, 0.25, 0.28), C('#1E1E22'), 0.6)

def xmas_tree(o, M, lit=0.0, snowy=0.0):
    cyl(o, M @ T(0, 0.4, 0) @ S(0.3, 0.4, 0.3), C('#7A4E2D'), 0.2)
    for i, (y, r) in enumerate(((1.4, 1.6), (2.5, 1.25), (3.5, 0.9))):
        cone(o, M @ T(0, y, 0) @ S(r, 1.1, r), C('#2E8B4A'), 0.3)
        if snowy > 0: cone(o, M @ T(0, y + 0.55, 0) @ S(r * 0.55 * snowy, 0.5 * snowy, r * 0.55 * snowy), SNOW, 0.3)
    cols = [RED, YEL, C('#4F8BFF'), C('#FF6FB5')]
    for i in range(10):
        a = i * 2.1; y = 1.0 + i * 0.28; r = 1.4 - i * 0.11
        sph(o, M @ T(math.cos(a) * r, y, math.sin(a) * r) @ S(0.13), cols[i % 4], 0.8, 0.3 + lit)
    sph(o, M @ T(0, 4.75, 0) @ S(0.3), YEL, 0.8, 0.8 + lit)

def washer(o, M, t=0.0, shake=0.0, sock_in=1.0):
    sh = 0.04 * shake * math.sin(t * 50)
    B = M @ T(sh, 0, 0)
    box(o, B @ T(0, 1.1, 0), 1.0, 1.1, 0.9, C('#F2F4F8'), 0.12, 0.6)
    box(o, B @ T(0, 2.05, 0.91), 0.95, 0.15, 0.02, C('#C9D2E0'), 0.02, 0.4)
    for i, c in enumerate((RED, YEL, C('#3BCEAC'))):
        sph(o, B @ T(-0.6 + i * 0.25, 2.05, 0.93) @ S(0.06, 0.06, 0.02), c, 0.6, 0.5, shadow=False)
    door = B @ T(0, 1.0, 0.92)
    tor(o, door @ RX(math.pi / 2) @ S(0.62, 0.5, 0.62), C('#B9C0CC'), 0.9)
    cyl(o, door @ RX(math.pi / 2) @ S(0.55, 0.02, 0.55), C('#4A7FC0'), 0.95, 0.15)
    # sock tumbling inside
    a = t * 5.0
    k = sock_in
    sx, sy = math.cos(a) * 0.25 * k, math.sin(a) * 0.25 * k
    sock(o, door @ T(sx, sy, 0.05 - 0.5 * (1 - k)) @ RZ(a * 1.3) @ S(0.55))
    return door

def sock(o, M):
    box(o, M @ T(0, 0.2, 0), 0.16, 0.32, 0.06, C('#FF7A2C'), 0.06, 0.3)
    box(o, M @ T(0.12, -0.12, 0), 0.26, 0.13, 0.06, C('#FF7A2C'), 0.06, 0.3)
    box(o, M @ T(0, 0.48, 0), 0.17, 0.07, 0.065, C('#FFFFFF'), 0.03, 0.3)
    for (x, y) in ((-0.06, 0.25), (0.07, 0.05), (0.2, -0.12)):
        sph(o, M @ T(x, y, 0.07) @ S(0.06, 0.075, 0.02), C('#1E1E22'), 0.4, shadow=False)
        sph(o, M @ T(x, y - 0.01, 0.085) @ S(0.035, 0.05, 0.02), C('#FFFFFF'), 0.4, shadow=False)

def chef_hat(o, Hd):
    cyl(o, Hd @ T(0, 0.48, 0) @ S(0.34, 0.16, 0.34), C('#FFFFFF'), 0.3)
    sph(o, Hd @ T(0, 0.72, 0) @ S(0.44, 0.24, 0.44), C('#FFFFFF'), 0.3)

def mail_cap(o, Hd):
    box(o, Hd @ T(0, 0.42, 0), 0.4, 0.09, 0.38, C('#2A4FA8'), 0.06, 0.4)
    box(o, Hd @ T(0, 0.36, 0.42), 0.32, 0.03, 0.12, C('#1E2A55'), 0.02, 0.4)

def bigsnowball(o, p, r):
    sph(o, T(*p) @ S(r), SNOW, 0.3)

# ---------------------------------------------------------------- scenes
CROWD = [('kid1', -3.0, 1.0), ('kid2', -1.6, -0.6), ('adult1', 1.8, -0.4), ('kid3', 3.2, 1.2), ('friend', -4.0, -2.4),
         ('adult2', 4.4, -2.6), ('teacher', 0.2, -3.2)]

def s01(t):  # hook: grumpy man under his own snow cloud 0-3.38
    o = []; set_street(o, cars=False)
    for i, (nm, x, z) in enumerate([('kid1', -2.2, 0.5), ('kid2', 2.6, 0.2), ('friend', -1.4, -3.5), ('teacher', 1.6, -4.0)]):
        character(o, nm, T(x, 0.1, z), {**walk(t + i, 6.0, 0.4), 'face': GRIN})
    character(o, 'adult1', T(0.1, 0.1, 2.6), {**idle(t), 'face': SAD, 'aL': 0.1, 'aR': 0.1, 'nod': 0.15})
    hd = head_of(0.1, 0.1, 2.6, 1.1)
    grumpy_cloud(o, hd, t, -1.0, 1.1, 1, 0.1, snow_at=-3.0)
    # snow pile on his shoulders / at his feet
    sph(o, T(0.1, 0.1, 2.6) @ S(0.9, 0.18, 0.7), SNOW, 0.3)
    sph(o, T(0.1, 3.0, 2.6) @ S(0.36, 0.1, 0.33), SNOW, 0.3)
    c = cam((0.5, 3.2, 10.5), (0.1, 2.6, 2.0), (0.3, 2.9, 7.6), (0.1, 2.8, 2.4), ease(t / 3.3), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s02(t):  # everybody smiles, even at the dentist 3.38-6.58
    o = []; set_square(o)
    u = t - 3.38
    for i, (nm, x, z) in enumerate(CROWD):
        b = abs(math.sin(u * 4 + i)) * 0.08
        character(o, nm, T(x, 0.1 + b, z), {**idle(u, i), 'face': GRIN, 'aL': -0.3, 'aR': -0.3})
    # one kid almost frowns -> cloud flickers -> forced grin
    fr = 4.7 < t < 5.5
    character(o, 'kid3', T(0.2, 0.1, 2.4), {**idle(u), 'face': SAD if fr else GRIN, 'squash': 1 + 0.03 * pulse(t, 5.5, 0.3)})
    if fr:
        cloud(o, (0.2, 3.5, 2.4), 0.5 * back((t - 4.7) / 0.3))
    c = cam((0.0, 3.0, 12.0), (0.0, 2.0, 0.0), (0.4, 2.6, 8.2), (0.2, 2.4, 1.6), ease(u / 3.2), fov=44, t=t)
    return o, c, ENV_DAY, {}

def s03(t):  # Noodle: Fluff, fluff, poof! 6.58-9.88
    o = []; set_street(o, cars=False)
    u = t - 6.58
    shout = t > 8.65
    hp = pulse(t, 8.70, 0.4) + pulse(t, 9.05, 0.4) + pulse(t, 9.39, 0.6)
    character(o, 'milo', T(0, 0.1, 3), {**idle(u), 'face': GRIN, 'yaw': 0.35 * ramp(t, 7.0, 7.4)})
    sh = (0.62, 2.02, 3.05)
    hamster(o, T(*sh) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3 * math.sin(u * 8), 'bounce': 0.2 * hp, 'squash': 1 + 0.15 * hp})
    for k, a in enumerate((8.70, 9.05, 9.39)):
        puff(o, (0.62 + 0.3 * (k - 1), 2.9, 3.1), t, a, 10, k, 0.5 + 0.3 * (k == 2))
    c = cam((1.4, 2.0, 8.2), (0.4, 2.0, 3), (1.0, 1.95, 6.6), (0.5, 2.15, 3), ease(u / 3.2), fov=42, t=t, shake=0.05 * hp)
    return o, c, ENV_DAY, {}

def s04(t):  # almost Christmas, no snow 9.88-13.0
    o = []; set_square(o, gloom=True)
    u = t - 9.88
    xmas_tree(o, T(0, 0, -1.5), lit=0.3 * math.sin(t * 4) ** 2)
    for i, (nm, x, z) in enumerate([('kid1', -2.4, 2.0), ('kid2', 2.4, 1.8)]):
        character(o, nm, T(x, 0.1, z) @ RY(math.pi), {**idle(u, i), 'face': GRIN, 'nod': -0.3 * ramp(t, 11.6, 12.0)})
    c = cam((0.0, 2.0, 11.0), (0.0, 3.0, -1.5), (0.0, 4.2, 9.5), (0.0, 4.4, -1.5), ease(u / 3.1), fov=46, t=t)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.3), {}

def s05(t):  # no sleds, no snowmen, sore smiling cheeks 13.0-16.05
    o = []; set_park(o)
    u = t - 13.0
    # sleds lying on the grass, sad carrot where a snowman should be
    sled(o, T(-1.6, 0.0, 1.0) @ RY(0.4))
    sled(o, T(1.8, 0.0, 0.4) @ RY(-0.3), C('#4F8BFF'))
    cone(o, T(0.2, 0.1, 2.2) @ RZ(math.pi / 2) @ S(0.08, 0.3, 0.08), C('#FF8A1F'), 0.4)
    for s in (-1, 1): sph(o, T(0.2 + s * 0.3, 0.08, 2.4) @ S(0.06), C('#1E1E22'), 0.5)
    # cheeks: close on a kid grinning so hard he trembles
    ch = t > 14.5
    character(o, 'kid1', T(0.4, 0.1, 3.0), {**idle(u), 'face': GRIN, 'squash': 1 + (0.025 * math.sin(t * 45) if ch else 0)})
    if t < 14.5:
        c = cam((0.0, 3.2, 9.0), (0.0, 0.6, 1.5), (0.0, 3.0, 8.2), (0.0, 0.6, 1.5), ease(u / 1.5), fov=44, t=t)
    else:
        c = cam((0.4, 2.15, 6.8), (0.4, 2.1, 3.0), (0.4, 2.15, 5.9), (0.4, 2.15, 3.0), ease((t - 14.5) / 1.5), fov=42, t=t, shake=0.01)
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.2), {}

def laundry(o):
    set_bedroom(o)
    box(o, T(0, 0.0, 0), 5.0, 0.02, 4.0, C('#D9D9E6'), 0.02, 0.3, checker=1.0)

def s06(t):  # washing machine ate my last clean sock 16.05-18.75
    o = []; laundry(o)
    u = t - 16.05
    eat = ramp(t, 17.37, 17.7)
    washer(o, T(1.6, 0, -2.6), t, shake=1.0, sock_in=1.0)
    # sock gets yanked from Milo's hand into the machine
    sp = lerp((0.2, 1.4, -0.8), (1.6, 1.0, -1.6), eat)
    if eat < 0.98: sock(o, T(*sp) @ RZ(eat * 6) @ S(0.8))
    milo(o, -0.4, 0, -0.6, {**idle(u), 'face': SHOCK if eat > 0.3 else HAPPY, 'aR': -1.4 * (1 - eat), 'sR': 0.2, 'yaw': 0.4}, 0.5)
    c = cam((-1.2, 2.6, 5.6), (0.6, 1.6, -1.6), (-0.6, 2.4, 4.6), (0.8, 1.5, -1.8), ease(u / 2.7), fov=46, t=t, shake=0.04 * pulse(t, 17.4, 0.4))
    return o, c, ENV_ROOM, {}

def s07(t):  # lucky sock with tiny penguins 18.75-21.45
    o = []; laundry(o)
    u = t - 18.75
    door = washer(o, T(0, 0, -2.0), t * 0.8, shake=0.6)
    c = cam((0.0, 1.05, 0.4), (0.0, 1.0, -1.08), (0.0, 1.0, 0.05), (0.0, 1.0, -1.08), ease(u / 2.7), fov=42, t=t, sway=0.2)
    return o, c, ENV_ROOM, {}

def s08(t):  # and I got grumpy 21.45-22.73
    o = []; laundry(o)
    u = t - 21.45
    g = t > 22.1
    milo(o, 0.0, 0, 0.0, {**idle(u), 'face': SAD if g else SHOCK, 'nod': 0.15 * g, 'aL': 0.25 * g, 'aR': 0.25 * g, 'sL': -0.3 * g, 'sR': -0.3 * g, 'squash': 1 - 0.04 * pulse(t, 22.15, 0.3)})
    c = cam((0.0, 2.15, 5.2), (0.0, 2.15, 0.0), (0.0, 2.1, 4.0), (0.0, 2.2, 0.0), ease(u / 1.2) * 0.4 + 0.6 * ramp(t, 22.1, 22.3), fov=42, t=t, shake=0.05 * pulse(t, 22.15, 0.35))
    return o, c, env_mix(ENV_ROOM, ENV_GLOOM, 0.4 * g), {'vig': 1.2}

def s09(t):  # tiny cloud pops up... and it snowed 22.73-26.03
    o = []; set_street(o, cars=False)
    u = t - 22.73
    milo(o, 0.0, 0.1, 3.0, {**idle(u), 'face': SAD if t < 23.9 else (SHOCK if t < 25.4 else SAD), 'nod': -0.35 * ramp(t, 23.6, 23.9) * (t < 25.4)})
    hd = head_of(0.0, 0.1, 3.0)
    grumpy_cloud(o, hd, t, 23.47, 0.6, 2, 0.1, snow_at=25.4)
    c = cam((0.0, 2.6, 9.0), (0.0, 2.6, 3.0), (0.0, 2.7, 8.4), (0.0, 3.1, 3.0), ease(u / 3.3), fov=42, t=t, shake=0.03 * pulse(t, 23.47, 0.3))
    return o, c, ENV_DAY, {}

def s10(t):  # everyone laughed 26.03-28.9
    o = []; set_street(o, cars=False)
    u = t - 26.03
    milo(o, 2.7, 0.1, -1.2, {**idle(u), 'face': SAD}, math.pi + 0.9)
    grumpy_cloud(o, head_of(2.7, 0.1, -1.2), t, 0, 0.6, 2, 0.1, snow_at=0)
    for i, (nm, x, z) in enumerate([('kid1', -2.6, -2.4), ('kid2', -1.0, -3.4), ('kid3', 1.2, -3.2), ('friend', 2.8, -2.2), ('adult1', -3.8, -4.6), ('teacher', 3.9, -4.8)]):
        lau = abs(math.sin(u * 9 + i))
        character(o, nm, T(x, 0.1 + 0.08 * lau, z) @ RY(-x * 0.1), {'face': GRIN, 'aL': -1.6 if i % 2 else -0.4, 'aR': -0.4 if i % 2 else -1.6, 'sL': 0.2, 'lean': -0.15 * lau, 'nod': -0.2 * lau})
    c = cam((2.6, 2.6, 5.6), (-0.4, 2.2, -3.0), (2.2, 2.4, 4.8), (-0.4, 2.2, -3.2), ease(u / 2.9), fov=48, t=t)
    return o, c, ENV_DAY, {}

def cloud_scale(t):
    return 0.6 + 0.9 * back((t - 29.79) / 0.4) * (t > 29.79) + 1.5 * back((t - 30.85) / 0.4) * (t > 30.85)

def s11(t):  # bigger... and bigger 28.9-31.62  (LOW ANGLE on the cloud)
    o = []; set_street(o, cars=False)
    u = t - 28.9
    s = cloud_scale(t)
    milo(o, 0.0, 0.1, 3.0, {**idle(u), 'face': SHOCK if t > 29.8 else SAD, 'nod': -0.4})
    p = (0.0, 3.5 + 0.6 * s, 3.0)
    cloud(o, p, s, dark=1.0)
    flakes(o, p, t + 3, s, int(14 + 8 * s), 3, 0.1)
    c = cam((0.4, 0.5, 8.5), (0.0, 3.4, 3.0), (0.3, 0.45, 8.0), (0.0, 4.4, 3.0), ease(u / 2.7), fov=50, t=t, roll=0.04,
            shake=0.05 * (pulse(t, 29.79, 0.4) + pulse(t, 30.85, 0.4)))
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.5), {'vig': 1.3}

def s12(t):  # giant snowball drops on my head 31.62-34.15
    o = []; set_street(o, cars=False)
    u = t - 31.62
    land = 33.69
    fall = ramp(t, 32.96, land)
    milo(o, 0.0, 0.1, 3.0, {**idle(u), 'face': SCARED if t > 32.5 else SHOCK, 'aL': -2.6 * (t > 32.9), 'aR': -2.6 * (t > 32.9), 'sL': 0.4, 'sR': 0.4})
    p = (0.0, 8.0, 3.0)
    cloud(o, p, 3.0, dark=1.0)
    if t < land:
        bigsnowball(o, (0.0, 7.2 - 5.0 * fall * fall, 3.0), 1.1)
    else:
        bigsnowball(o, (0.0, 1.1 - 0.15 * pulse(t, land, 0.3), 3.0), 1.25)
        puff(o, (0.0, 1.2, 3.0), t, land, 24, 7, 2.0)
    c = cam((0.0, 2.8, 11.0), (0.0, 4.0, 3.0), (0.0, 2.6, 10.0), (0.0, 2.6, 3.0), ease((t - 32.6) / 1.2), fov=46, t=t, shake=0.18 * pulse(t, land, 0.5))
    return o, c, env_mix(ENV_DAY, ENV_GLOOM, 0.5), {'flash': 0.25 * pulse(t, land, 0.25)}

def marshmallow(o, x, z, t, face=SAD):
    milo(o, x, 0.1, z, {'face': face, 'aL': 0.0, 'aR': 0.0})
    sph(o, T(x, 1.0, z) @ S(1.25, 1.05, 1.15), SNOW, 0.3)
    sph(o, T(x, 2.98, z) @ S(0.4, 0.12, 0.38), SNOW, 0.3)

def s13(t):  # giant marshmallow 34.15-36.0
    o = []; set_street(o, cars=False)
    u = t - 34.15
    marshmallow(o, 0.0, 3.0, t, SAD if t < 35.2 else BLUSH)
    sph(o, T(0, 0.1, 3.0) @ S(1.8, 0.2, 1.6), SNOW, 0.3)
    cloud(o, (0.0, 4.4, 3.0), 0.9, dark=1.0)
    flakes(o, (0.0, 4.4, 3.0), t, 0.9, 14, 9, 0.1)
    c = cam((0.0, 2.3, 8.2), (0.0, 2.0, 3.0), (0.0, 2.2, 7.0), (0.0, 2.1, 3.0), ease(u / 1.85), fov=42, t=t)
    return o, c, ENV_SNOW, {}

def s14(t):  # little girl: Papa frita! 36.0-38.5
    o = []; set_street(o, cars=False)
    u = t - 36.0
    yell = t > 37.45
    hp = pulse(t, 37.51, 0.5) + pulse(t, 37.87, 0.5)
    character(o, 'girl', T(0.0, 0.1 + 0.25 * hp, 3.0) @ S(0.85), {**idle(u), 'face': SHOCK if yell else HAPPY, 'aL': -2.8 * yell, 'aR': -2.8 * yell, 'sL': 0.4, 'sR': 0.4, 'squash': 1 + 0.08 * hp})
    marshmallow(o, 2.6, -1.0, t)
    if yell: confetti(o, (0, 3.5, 2.0), t - 37.5, n=50, seed=11, spread=4)
    c = cam((-0.6, 1.9, 7.4), (0.2, 1.8, 2.0), (-0.4, 1.85, 6.4), (0.1, 1.85, 2.2), ease(u / 2.5), fov=42, t=t, shake=0.06 * hp)
    return o, c, ENV_SNOW, {'flash': 0.12 * pulse(t, 37.51, 0.25)}

def s15(t):  # Noodle cheered: Fluff, fluff, poof! 38.5-41.05
    o = []; set_street(o, cars=False)
    u = t - 38.5
    shout = t > 39.85
    hp = pulse(t, 39.89, 0.4) + pulse(t, 40.24, 0.4) + pulse(t, 40.58, 0.6)
    marshmallow(o, 0.0, 3.0, t, GRIN if t > 40.5 else SAD)
    hamster(o, T(0.0, 3.0 + 0.3 * hp, 3.1) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.4, 'squash': 1 + 0.15 * hp})
    for k, a in enumerate((39.89, 40.24, 40.58)):
        puff(o, (0.3 * (k - 1), 3.8, 3.1), t, a, 10, k + 3, 0.6 + 0.4 * (k == 2))
    c = cam((0.0, 3.6, 7.6), (0.0, 3.1, 3.0), (0.0, 3.4, 6.4), (0.0, 3.2, 3.0), ease(u / 2.5), fov=42, t=t, shake=0.05 * hp)
    return o, c, ENV_SNOW, {}

def s16(t):  # whole street deep in snow 41.05-43.4
    o = []; set_street(o, cars=False)
    u = t - 41.05
    h = 0.05 + 0.75 * ramp(t, 41.4, 42.95)
    snow_layer(o, h)
    big = 4.0
    cloud(o, (0.0, 10.0, -6.0), big, dark=1.0)
    cloud(o, (-5.0, 9.0, -14.0), 3.0, dark=1.0); cloud(o, (5.0, 9.5, -16.0), 3.2, dark=1.0)
    sky_snow(o, t, 110, 5, (18, 26), -6.0, 9.0)
    marshmallow(o, 0.0, 2.0 + 0 * h, t, GRIN)
    c = cam((0.0, 3.0, 12.0), (0.0, 2.6, 0.0), (0.0, 7.0, 16.0), (0.0, 2.0, -4.0), ease(u / 2.35), fov=48, t=t)
    return o, c, ENV_SNOW, {}

def s17(t):  # kids stopped laughing... ran for their sleds 43.4-46.38
    o = []; set_street(o, cars=False)
    u = t - 43.4
    snow_layer(o, 0.8)
    sky_snow(o, t, 70, 6, (14, 12), 0.0, 8.0)
    run = ramp(t, 45.1, 45.4)
    for i, (nm, x, z) in enumerate([('kid1', -2.2, 1.2), ('kid2', -0.6, 0.4), ('kid3', 1.0, 1.0), ('friend', 2.6, 0.2)]):
        if t < 45.1:
            face = GRIN if t < 43.9 else SHOCK
            character(o, nm, T(x, 0.7, z), {**idle(u, i), 'face': face, 'aL': -0.3, 'aR': -0.3})
        else:
            d = (t - 45.1) * 3.0
            character(o, nm, T(x + d * (0.15 if x > 0 else -0.15), 0.7, z + d) @ RY(0.0), {**walk(u + i, 11, 0.8), 'face': GRIN})
            sled(o, T(x + d * (0.15 if x > 0 else -0.15), 0.7 + 1.3, z + d - 0.45) @ RX(-1.3) @ S(0.7), [RED, C('#4F8BFF'), YEL, C('#3BCEAC')][i])
    c = cam((0.0, 2.6, 9.6), (0.0, 2.0, 0.0), (0.0, 2.4, 9.0), (0.0, 2.0, 1.0), ease(u / 3.0), fov=46, t=t, shake=0.02 * pulse(t, 45.28, 0.3))
    return o, c, ENV_SNOW, {}

def s18(t):  # snowball fights, forts, snowman on every roof 46.38-49.6
    o = []; set_street(o, cars=False)
    u = t - 46.38
    snow_layer(o, 0.8)
    sky_snow(o, t, 60, 7, (16, 14), -2.0, 9.0)
    # forts
    for s in (-1, 1):
        box(o, T(s * 2.6, 1.2, -0.5), 1.1, 0.45, 0.35, SNOW, 0.2, 0.3)
    for i, (nm, x) in enumerate([('kid1', -2.6), ('kid3', 2.6)]):
        th = pulse(t, 46.6 + i * 0.5, 0.4) + pulse(t, 47.6 + i * 0.4, 0.4)
        character(o, nm, T(x, 0.75, -1.4) @ RY(math.pi * (0.5 if x < 0 else -0.5) * 0.6), {'face': GRIN, 'aR': -2.6 * th, 'sR': 0.2})
    for k in range(4):
        a = 46.7 + k * 0.45; d = t - a
        if 0 < d < 0.8:
            sgn = 1 if k % 2 == 0 else -1
            x = -2.4 * sgn + 4.8 * sgn * d / 0.8
            bigsnowball(o, (x, 2.2 + 1.2 * math.sin(math.pi * d / 0.8), -1.2), 0.18)
    # snowmen on the roofs (houses at x=+-9.5)
    for k in range(-2, 2):
        for s in (-1, 1):
            snowman(o, T(s * 9.5, 3.45, k * 7.5), 0.8)
    pan = ease((t - 48.0) / 1.4)
    c = cam((0.0, 3.0, 7.5), (0.0, 1.8, -1.0), (3.0, 4.0, 6.0), (9.5, 5.4, -3.0), pan, fov=48, t=t)
    return o, c, ENV_SNOW, {}

def s19(t):  # whole town tried to be grumpy 49.6-51.66
    o = []; set_square(o)
    u = t - 49.6
    snow_layer(o, 0.12)
    gt = 51.15
    for i, (nm, x, z) in enumerate(CROWD):
        sc = CHARS[nm].get('scale', 1.0)
        at = gt + (i % 4) * 0.07
        g = t > at
        character(o, nm, T(x, 0.1, z), {**idle(u, i), 'face': SAD if g else GRIN, 'aL': 0.2 * g, 'aR': 0.2 * g, 'nod': 0.1 * g, 'squash': 1 + (0.02 * math.sin(t * 40) if (t > at - 0.7 and not g) else 0)})
        grumpy_cloud(o, head_of(x, 0.1, z, sc), t, at, 0.55, i, 0.1)
    c = cam((0.0, 3.2, 11.5), (0.0, 2.2, -0.5), (0.0, 3.0, 10.0), (0.0, 2.4, -0.5), ease(u / 2.0), fov=46, t=t)
    return o, c, ENV_SNOW, {}

def s20(t):  # grandma frowned, baker pouted, mailman sulked 51.66-54.68
    o = []; set_street(o, cars=False)
    u = t - 51.66
    snow_layer(o, 0.2)
    cast = [('grandma', -3.0, 52.18), ('baker', 0.0, 53.13), ('mailman', 3.0, 54.12)]
    for i, (nm, x, at) in enumerate(cast):
        g = t > at
        sc = CHARS[nm].get('scale', 1.0)
        Hd = character(o, nm, T(x, 0.2, 2.0), {**idle(u, i), 'face': SAD if g else GRIN, 'nod': 0.15 * g, 'aL': 0.3 * g, 'aR': 0.3 * g, 'squash': 1 - 0.04 * pulse(t, at, 0.3)})
        if nm == 'baker': chef_hat(o, Hd)
        if nm == 'mailman':
            mail_cap(o, Hd)
            box(o, T(x + 0.55, 1.35, 2.25), 0.12, 0.35, 0.3, C('#8B5A2B'), 0.05, 0.4)
        hd = head_of(x, 0.2, 2.0, sc)
        grumpy_cloud(o, (hd[0], hd[1] + (0.35 if nm == 'baker' else 0.0), hd[2]), t, at, 0.6, i + 20, 0.2)
    if t < 52.85: k = 0.0
    elif t < 53.85: k = ease((t - 52.85) / 0.4) * 0.5
    else: k = 0.5 + ease((t - 53.85) / 0.4) * 0.5
    x = -3.0 + 6.0 * k
    c = cam((x, 2.4, 9.0), (x, 2.4, 2.0), (x, 2.4, 8.4), (x, 2.4, 2.0), ease(u / 3.0), fov=42, t=t)
    return o, c, ENV_SNOW, {}

def s21(t):  # clouds everywhere, biggest snow day ever 54.68-57.25
    o = []; set_square(o)
    u = t - 54.68
    snow_layer(o, 0.5)
    rnd = random.Random(3)
    for i in range(10):
        x = (rnd.random() - 0.5) * 22; z = -rnd.random() * 18; s = 1.5 + rnd.random() * 1.5
        cloud(o, (x, 8.0 + rnd.random() * 2, z), s * back((t - 54.81 - i * 0.04) / 0.4) if t > 54.81 + i * 0.04 else 0.01, dark=float(i % 2))
    sky_snow(o, t, 120, 8, (24, 22), -6.0, 10.0)
    xmas_tree(o, T(0, 0.5, -6.0), lit=0.8 * (t > 55.9), snowy=1.0)
    for i, (nm, x, z) in enumerate(CROWD):
        b = abs(math.sin(u * 7 + i)) * 0.4 * (t > 55.7)
        character(o, nm, T(x, 0.5 + b, z + 2.0), {'face': GRIN, 'aL': -2.7, 'aR': -2.7, 'sL': 0.3, 'sR': 0.3})
    if t > 55.9: confetti(o, (0, 7, -2), t - 55.9, n=80, seed=4, spread=6)
    c = cam((0.0, 6.0, 15.0), (0.0, 4.0, -3.0), (0.0, 4.0, 13.0), (0.0, 3.4, -3.0), ease(u / 2.6), fov=48, t=t)
    return o, c, ENV_SNOW, {}

def school(o, M):
    box(o, M @ T(0, 2.4, 0), 4.5, 2.4, 2.5, C('#E8A25A'), 0.06, 0.3)
    box(o, M @ T(0, 4.95, 0), 4.7, 0.15, 2.7, C('#8E3B2E'), 0.05, 0.4)
    box(o, M @ T(0, 4.2, 2.52), 1.6, 0.35, 0.04, C('#FFFFFF'), 0.03, 0.3)
    for row in (1.3, 3.2):
        for x in (-3.2, -1.6, 1.6, 3.2):
            box(o, M @ T(x, row, 2.52), 0.55, 0.5, 0.04, C('#9FD8FF'), 0.02, 0.9, emis=0.2)
    box(o, M @ T(0, 1.0, 2.53), 0.7, 1.0, 0.05, C('#B5462E'), 0.04, 0.5)
    cyl(o, M @ T(0, 5.9, 0) @ S(0.05, 0.9, 0.05), C('#CCCCCC'), 0.6)
    box(o, M @ T(0.45, 6.5, 0), 0.4, 0.25, 0.02, RED, 0.02, 0.4)

def s22(t):  # snowman taller than the school 57.25-59.7
    o = []; set_square(o)
    u = t - 57.25
    snow_layer(o, 0.5)
    sky_snow(o, t, 60, 9, (20, 14), -6.0, 12.0)
    school(o, T(-3.5, 0.5, -8.0))
    snowman(o, T(4.0, 0.5, -7.0), 3.0)
    milo(o, -1.9, 0.5, 3.0, {'face': GRIN, 'aL': -2.6, 'sL': 0.3}, math.pi * 0.85)
    hamster(o, T(-1.1, 0.5, 3.2) @ RY(math.pi * 0.85) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0})
    c = cam((0.0, 0.8, 9.0), (1.0, 4.0, -6.0), (0.4, 0.7, 7.5), (2.5, 8.0, -7.0), ease(u / 2.45), fov=52, t=t, roll=0.03)
    return o, c, ENV_SNOW, {}

def s23(t):  # practice grumpy faces every morning... Fluff, fluff, poof! 59.7-63.76
    o = []; set_street(o, cars=False)
    u = t - 59.7
    snow_layer(o, 0.4)
    line = [('kid1', -2.4), ('milo', 0.0), ('kid2', 2.4)]
    hp = pulse(t, 62.60, 0.4) + pulse(t, 62.94, 0.4) + pulse(t, 63.29, 0.6)
    for i, (nm, x) in enumerate(line):
        g = 60.6 < t < 63.29
        character(o, nm, T(x, 0.4 + 0.2 * hp * (t > 63.2), 2.0), {**idle(u, i), 'face': SAD if g else GRIN, 'nod': 0.12 * g, 'aL': -2.6 * (t > 63.29), 'aR': -2.6 * (t > 63.29), 'sL': 0.3, 'sR': 0.3})
        grumpy_cloud(o, head_of(x, 0.4, 2.0), t, 60.66 + i * 0.1, 0.55, i + 30, 0.4)
    hamster(o, T(1.0, 0.4 + 0.3 * hp, 3.0) @ S(0.9), {'face': HAMSHOUT if t > 62.5 else HAM, 'arms': 1.0 if t > 62.5 else 0.3, 'squash': 1 + 0.15 * hp})
    for k, a in enumerate((62.60, 62.94, 63.29)):
        puff(o, (1.0 + 0.3 * (k - 1), 1.6, 3.1), t, a, 10, k + 40, 0.6 + 0.4 * (k == 2))
    c = cam((0.0, 2.6, 10.5), (0.0, 2.6, 2.0), (0.0, 2.4, 8.6), (0.3, 2.4, 2.0), ease(u / 4.0), fov=44, t=t, shake=0.04 * hp)
    return o, c, env_mix(ENV_GOLD, ENV_SNOW, 0.5), {}

def s24(t):  # What would your town rule be? 63.76-65.6
    o = []; set_street(o, cars=False)
    u = t - 63.76
    snow_layer(o, 0.4)
    milo(o, 0.0, 0.4, 3.0, {**idle(u), 'face': HAPPY, 'aR': -1.5, 'sR': 0.3, 'tilt': 0.12})
    hamster(o, T(0.62, 2.32, 3.05) @ S(0.9), {'face': HAM, 'arms': 0.6})
    sky_snow(o, t, 40, 10, (8, 6), 3.0, 6.0)
    c = cam((0.0, 2.45, 7.6), (0.0, 2.4, 3.0), (0.0, 2.45, 6.6), (0.0, 2.45, 3.0), ease(u / 1.8), fov=42, t=t)
    return o, c, env_mix(ENV_GOLD, ENV_SNOW, 0.5), {}

def s25(t):  # end card 65.6-68.9
    o = []; set_street(o, cars=False)
    u = t - 65.6
    snow_layer(o, 0.4)
    milo(o, -0.8, 0.4, 3.0, {**idle(u), 'face': SAD})
    grumpy_cloud(o, head_of(-0.8, 0.4, 3.0), t, 65.8, 0.6, 50, 0.4)
    hamster(o, T(0.9, 0.4, 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(u * 9), 'bounce': abs(math.sin(u * 5)) * 0.25})
    c = cam((0, 2.8, 10.5), (0, 3.0, 3), (0, 2.8, 9.5), (0, 3.0, 3), ease(u / 3.3), fov=42, t=t)
    return o, c, ENV_GOLD, {}

SCENES = [
    (0.0, 3.38, s01), (3.38, 6.58, s02), (6.58, 9.88, s03), (9.88, 13.0, s04), (13.0, 16.05, s05),
    (16.05, 18.75, s06), (18.75, 21.45, s07), (21.45, 22.73, s08), (22.73, 26.03, s09), (26.03, 28.9, s10),
    (28.9, 31.62, s11), (31.62, 34.15, s12), (34.15, 36.0, s13), (36.0, 38.5, s14), (38.5, 41.05, s15),
    (41.05, 43.4, s16), (43.4, 46.38, s17), (46.38, 49.6, s18), (49.6, 51.66, s19), (51.66, 54.68, s20),
    (54.68, 57.25, s21), (57.25, 59.7, s22), (59.7, 63.76, s23), (63.76, 65.6, s24), (65.6, 68.9, s25),
]
TOTAL = 68.9
CATCHPHRASE = ['Fluff,', 'fluff,', 'poof!']
BIG_PHRASES = [['Papa', 'frita!'], ['What', 'would', 'your', 'town', 'rule', 'be?']]
EPISODE = 5
