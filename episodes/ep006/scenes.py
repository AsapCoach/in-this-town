import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import numpy as np
from engine import *
from world import *
import world as Wd
from faces import *

# Episode 6: "In this town, the louder you sing... the higher you float."
# Shape: Noodle saves the day. Mayor Hush bans singing at the Christmas concert; Noodle's yell pops his earmuffs,
# his scream counts as opera and he floats into a cloud; Milo puts the star on the tree.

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

YEL = C('#FFC21A'); RED = C('#E8283C'); CLOUD = C('#C9CEDC'); WHITE = C('#FFFFFF')
ENV_EVE = env_mix(ENV_GOLD, ENV_NIGHT, 0.5)
ENV_LIT = env_mix(ENV_GOLD, ENV_NIGHT, 0.22)
NOTE_COLS = [C('#FF4D8D'), C('#FFC21A'), C('#4F8BFF'), C('#3BCEAC'), C('#B45CFF')]

CHARS['girl'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony')
CHARS['opera'] = dict(CHARS['adult2'], shirt=C('#C0264A'), pants=C('#5A1A2E'), scale=1.2)
CHARS['hush'] = dict(CHARS['mayor'], mayor=False)

TREE = (0.0, 0.0, -3.0); TS = 1.7
STAR_TOP = (0.0, 4.75 * TS + 0.15, -3.0)

# ---------------------------------------------------------------- props
def float_pose(t, ph=0.0, sing=True):
    return dict(lL=0.25 + 0.1 * math.sin(t * 3 + ph), lR=-0.1 + 0.1 * math.sin(t * 3 + ph + 1), aL=-0.4, aR=-0.4, sL=0.5, sR=0.5,
                tilt=0.06 * math.sin(t * 2 + ph), face=GRIN if sing else HAPPY)

def bob(t, ph=0.0, a=0.08):
    return a * math.sin(t * 2.2 + ph)

def notes(o, p, t, n=5, seed=0, r=0.9, s=0.6, speed=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        u = (t * 0.6 * speed + rnd.random()) % 1.0
        a = rnd.random() * 6.28 + t * 0.8
        x = p[0] + math.cos(a) * r * (0.6 + u * 0.6)
        y = p[1] + u * 1.6
        z = p[2] + math.sin(a) * r * 0.4
        sc = s * math.sin(math.pi * u)
        if sc > 0.02: note(o, T(x, y, z) @ RY(-0.2) @ S(sc), NOTE_COLS[i % 5], 1.2)

def burst_notes(o, p, t, at, n=12, seed=0, s=0.7, spread=3.0):
    d = t - at
    if d < 0 or d > 1.4: return
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.random() * 6.28; el = rnd.random() * 1.0 - 0.2
        r = eout(d / 1.0) * spread * (0.6 + rnd.random() * 0.5)
        sc = s * (1 - d / 1.4)
        note(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(el) * r + 0.4, p[2] + math.sin(a) * r * 0.4) @ S(sc), NOTE_COLS[i % 5], 1.4)

def ring(o, p, t, at, maxr=4.0, col=None):
    d = t - at
    if d < 0 or d > 0.6: return
    r = 0.3 + maxr * eout(d / 0.6)
    n = 22
    for i in range(n):
        a = i * 2 * math.pi / n
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]) @ S(0.07 * (1 - d / 0.6) + 0.02), col or C('#FFF2B0'), 0.5, 1.0, shadow=False)

def star(o, M, glow=1.0):
    for i in range(5):
        a = i * 2 * math.pi / 5
        cone(o, M @ RZ(a) @ T(0, 0.3, 0) @ S(0.16, 0.3, 0.07), YEL, 0.8, 0.6 + 1.6 * glow, shadow=False)
    sph(o, M @ S(0.22, 0.22, 0.1), YEL, 0.8, 0.8 + 1.6 * glow, shadow=False)

def xmas_tree(o, lit=0.0, t=0.0, star_on=False):
    M = T(*TREE) @ S(TS)
    cyl(o, M @ T(0, 0.4, 0) @ S(0.3, 0.4, 0.3), C('#7A4E2D'), 0.2)
    for i, (y, r) in enumerate(((1.4, 1.6), (2.5, 1.25), (3.5, 0.9))):
        cone(o, M @ T(0, y, 0) @ S(r, 1.1, r), C('#2E8B4A'), 0.3)
        cone(o, M @ T(0, y + 0.6, 0) @ S(r * 0.5, 0.45, r * 0.5), WHITE, 0.3)
    cols = [RED, YEL, C('#4F8BFF'), C('#FF6FB5')]
    for i in range(16):
        a = i * 2.1; y = 0.9 + i * 0.19; r = 1.5 - i * 0.075
        tw = 0.5 + 0.5 * math.sin(t * 5 + i)
        sph(o, M @ T(math.cos(a) * r, y, math.sin(a) * r) @ S(0.12), cols[i % 4] if lit > 0.05 else C('#6A6A78'), 0.8, (1.2 + 0.8 * tw) * lit)
    if star_on: star(o, T(*STAR_TOP) @ S(1.3), lit)

def riser(o, x=0.0, z=1.0):
    box(o, T(x, 0.2, z), 3.2, 0.2, 0.7, C('#8B5A2B'), 0.04, 0.4)
    box(o, T(x, 0.55, z - 1.0), 3.2, 0.55, 0.6, C('#7A4E2D'), 0.04, 0.4)

def string_lights(o, t, lit=0.3):
    for s in (-1, 1):
        for i in range(12):
            x = s * (1.5 + i * 0.6); y = 4.6 - 0.6 * math.sin(math.pi * i / 11)
            sph(o, T(x, y, -1.0 - i * 0.35) @ S(0.1), NOTE_COLS[i % 5], 0.8, lit * (1.0 + 0.5 * math.sin(t * 4 + i)), shadow=False)

def bird(o, M, t):
    fl = math.sin(t * 18) * 0.7
    sph(o, M @ S(0.3, 0.24, 0.24), C('#4FA3FF'), 0.5)
    sph(o, M @ T(0.28, 0.16, 0) @ S(0.17), C('#4FA3FF'), 0.5)
    cone(o, M @ T(0.47, 0.15, 0) @ RZ(-math.pi / 2) @ S(0.06, 0.1, 0.06), C('#FF9F1C'), 0.5)
    sph(o, M @ T(0.36, 0.22, 0.12) @ S(0.04), C('#1E1E22'), 0.6, shadow=False)
    for s in (-1, 1):
        box(o, M @ T(0, 0.1, s * 0.2) @ RX(s * fl) @ T(0, 0, s * 0.25), 0.16, 0.03, 0.25, C('#2F7FD9'), 0.03, 0.4)

def dizzy(o, p, t, n=3):
    for i in range(n):
        a = t * 6 + i * 2.1
        star(o, T(p[0] + math.cos(a) * 0.55, p[1], p[2] + math.sin(a) * 0.55) @ S(0.35), 0.5)

def cloud(o, p, s=1.0):
    for dx, dy, dz, r in ((0, 0, 0, 0.62), (-0.55, -0.1, 0.05, 0.46), (0.55, -0.08, 0, 0.5), (0.22, 0.28, -0.05, 0.44), (-0.25, 0.22, 0.1, 0.4)):
        sph(o, T(p[0] + dx * s, p[1] + dy * s, p[2] + dz * s) @ S(r * s, r * s * 0.8, r * s), CLOUD, 0.2, shadow=False)

def mug(o, M):
    cyl(o, M @ S(0.14, 0.16, 0.14), WHITE, 0.6)
    cyl(o, M @ T(0, 0.15, 0) @ S(0.12, 0.02, 0.12), C('#6B3A1E'), 0.4)
    tor(o, M @ T(0.17, 0, 0) @ S(0.08, 0.08, 0.08), WHITE, 0.6)
    for i in range(3):
        sph(o, M @ T(-0.04 + i * 0.04, 0.28 + i * 0.09, 0) @ S(0.05), C('#F4F4F4'), 0.2, 0.3, shadow=False)

def mayor(o, M, pose, muffs=0.0, muff_k=None, t=0.0):
    """Mayor Hush without the default earmuffs; giant earmuffs that can pop off (muff_k 0..1 = flying away)"""
    Hd = character(o, 'hush', M, pose)
    sc = 1.25
    Tor = M @ T(0, pose.get('bounce', 0.0), 0) @ S(sc) @ T(0, 0.92, 0)
    box(o, Tor @ T(0, 0.55, 0.255), 0.09, 0.32, 0.02, C('#F2F2F2'), 0.02, 0.2)
    box(o, Tor @ T(0, 0.62, 0.28), 0.06, 0.22, 0.02, C('#B3202A'), 0.02, 0.5)
    box(o, Tor @ T(0, 0.08, 0), 0.46, 0.06, 0.27, C('#222226'), 0.03, 0.6)
    cyl(o, Hd @ T(0, 0.38, 0) @ S(0.55, 0.035, 0.55), C('#18181C'), 0.7)
    cyl(o, Hd @ T(0, 0.75, 0) @ S(0.36, 0.36, 0.36), C('#18181C'), 0.7)
    cyl(o, Hd @ T(0, 0.5, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
    if muffs > 0:
        k = 0.0 if muff_k is None else muff_k
        for s in (-1, 1):
            off = T(s * 2.2 * k, 1.8 * k - 2.5 * k * k * 0.3, 0.8 * k) @ RZ(s * 6 * k)
            sph(o, Hd @ off @ T(s * 0.5, 0.0, 0) @ S(0.2 * muffs, 0.36 * muffs, 0.36 * muffs), C('#D7263D'), 0.2)
        if k < 0.05: arc(o, Hd @ T(0, 0.0, -0.05), 0.55, C('#3A3A3A'))
    return Hd

def milo(o, x, y, z, pose, ry=0.0):
    return character(o, 'milo', T(x, y, z) @ RY(ry), pose)

CHOIR = [('kid1', -2.2, 1.0, 0.4), ('kid2', -0.7, 1.0, 0.4), ('kid3', 0.8, 1.0, 0.4), ('girl', 2.3, 1.0, 0.4),
         ('friend', -1.5, 0.0, 1.1), ('sis', 0.0, 0.0, 1.1), ('adult1', 1.5, 0.0, 1.1)]

def choir(o, t, h=0.0, face=NEUTRAL, sing=True, ph_scale=1.0):
    for i, (nm, x, z, y) in enumerate(CHOIR):
        hh = h * (1 + 0.25 * (i % 3)) if callable(h) is False else h(i)
        character(o, nm, T(x, y + hh + bob(t, i, 0.04 if hh > 0.05 else 0.0), z), {**(float_pose(t, i, sing) if hh > 0.3 else idle(t, i)), 'face': face})

# ---------------------------------------------------------------- scenes
def s01(t):  # hook: louder you sing, higher you float 0-3.2
    o = []; set_street(o, cars=False)
    singers = [('kid1', -1.6, 1.5, 0.25, NEUTRAL), ('adult1', 1.4, 0.5, 1.6, GRIN), ('teacher', -0.2, -1.5, 4.0, SHOCK)]
    for i, (nm, x, z, h, f) in enumerate(singers):
        hh = h * (0.6 + 0.4 * ramp(t, 0.9 + i * 0.4, 1.6 + i * 0.4))
        character(o, nm, T(x, 0.1 + hh + bob(t, i), z), {**float_pose(t, i), 'face': f})
        notes(o, (x, 0.1 + hh + 2.4, z), t, 2 + 2 * i, i, 0.7, 0.35 + 0.2 * i)
    k = ease((t - 1.9) / 1.2)
    c = cam((0.0, 1.6, 10.0), (0.0, 2.2, 0.0), (0.0, 2.6, 11.0), (0.0, 4.8, -0.5), k, fov=48, t=t)
    return o, c, ENV_DAY, {}

def s02(t):  # hummers hover; opera singer bonks a bird 3.2-7.0
    o = []; set_street(o, cars=False)
    if t < 5.0:
        for i, x in enumerate((-4.4, -3.6)):
            character(o, ['kid2', 'friend'][i], T(x, 0.45 + bob(t, i, 0.05), 1.0 - i * 2.2), {**idle(t, i), 'face': NEUTRAL, 'lL': 0.15, 'lR': -0.1})
            notes(o, (x, 2.8, 1.0 - i * 2.2), t, 2, i + 5, 0.4, 0.25)
        c = cam((-1.0, 0.45, 9.0), (-4.0, 1.4, 0.0), (-1.2, 0.4, 8.2), (-4.0, 1.4, -0.5), ease((t - 3.2) / 1.8), fov=46, t=t)
        return o, c, ENV_DAY, {}
    hit = 5.88
    y = 7.0
    dz = 0.12 * pulse(t, hit, 0.35)
    character(o, 'opera', T(0.0, y - 0.3 * pulse(t, hit, 0.4), 0.0) @ RZ(dz), {**float_pose(t), 'face': SHOCK if t < hit else VSHOCK, 'aL': -2.2, 'aR': -2.2, 'sL': 0.6, 'sR': 0.6})
    notes(o, (0, y + 3.0, 0), t, 6, 9, 1.0, 0.6)
    hp = (y + 3.25)
    if t < hit:
        bird(o, T(-4.0 + 4.0 * ramp(t, 5.0, hit), hp, 0.1), t)
    else:
        d = t - hit
        bird(o, T(0.2 - 1.2 * d, hp - 2.0 * d * d, 0.3) @ RZ(2.0 * d) @ RX(d * 3), t * 0.3)
        dizzy(o, (0, hp + 0.3, 0), t)
    c = cam((0.0, 4.5, 7.0), (0.0, 8.8, 0.0), (0.4, 4.8, 6.4), (0.0, 9.1, 0.0), ease((t - 5.0) / 2.0), fov=48, t=t, shake=0.12 * pulse(t, hit, 0.35), roll=0.03)
    return o, c, ENV_DAY, {}

ZING1 = (9.92, 10.23, 10.55)
def s03(t):  # Noodle can't sing, he yells: Zing, zing, zoom! 7.0-11.05
    o = []; set_street(o, cars=False)
    hp = sum(pulse(t, a, 0.3) for a in ZING1)
    shout = t > 9.85
    milo(o, 0, 0.1, 3, {**idle(t), 'face': GRIN if t < 8.0 else (SHOCK if shout else NEUTRAL), 'yaw': 0.35 * ramp(t, 7.6, 8.0)})
    hamster(o, T(0.62, 2.02 + 0.35 * hp, 3.05) @ RY(-0.3) @ S(0.9), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.3 * math.sin(t * 8), 'squash': 1 + 0.2 * hp})
    for k, a in enumerate(ZING1):
        ring(o, (0.62, 2.4, 3.1), t, a, 0.7 + 0.4 * k)
    c = cam((1.4, 2.3, 10.4), (0.4, 2.2, 3), (1.0, 2.3, 9.6), (0.5, 2.3, 3), ease((t - 7.0) / 3.0), fov=42, t=t, shake=0.05 * hp)
    return o, c, ENV_DAY, {}

def concert_set(o, t, lit=0.0, star_on=False, lights=0.4):
    set_square(o)
    xmas_tree(o, lit, t, star_on)
    string_lights(o, t, lights)

def s04(t):  # Christmas concert in the square 11.05-13.63
    o = []; concert_set(o, t)
    riser(o, -4.5, 1.5)
    for i, (nm, x) in enumerate([('kid1', -5.5), ('kid2', -4.5), ('kid3', -3.5)]):
        character(o, nm, T(x, 0.4, 1.5), {**idle(t, i), 'face': HAPPY})
    for i, (nm, x, z) in enumerate([('adult1', 3.6, 3.0), ('teacher', 4.8, 1.4), ('friend', 2.6, 4.4)]):
        character(o, nm, T(x, 0.1, z) @ RY(math.pi * 0.9), {**idle(t, i), 'face': HAPPY})
    c = cam((0.0, 3.4, 15.0), (0.0, 3.5, -2.0), (0.0, 3.0, 13.0), (0.0, 3.8, -2.0), ease((t - 11.05) / 2.6), fov=48, t=t)
    return o, c, ENV_EVE, {}

def s05(t):  # giant tree ready, except the star 13.63-16.73
    o = []; concert_set(o, t)
    if t < 15.45:
        c = cam((0.0, 1.5, 9.0), (0.0, 2.0, -3.0), (0.0, 3.5, 9.5), (0.0, 7.8, -3.0), ease((t - 13.63) / 1.8), fov=50, t=t)
        return o, c, ENV_EVE, {}
    milo(o, 0, 0.1, 3, {**idle(t), 'face': HAPPY, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    star(o, T(0, 1.45, 3.6) @ S(0.6), 0.6 + 0.4 * pulse(t, 15.80, 0.5))
    c = cam((0.0, 2.2, 10.0), (0.0, 2.05, 3.0), (0.0, 2.1, 9.3), (0.0, 2.05, 3.0), ease((t - 15.45) / 1.3), fov=42, t=t)
    return o, c, ENV_EVE, {}

def s06(t):  # sing loud, float up, done 16.73-19.32
    o = []; concert_set(o, t)
    up = ramp(t, 18.3, 18.9)
    y = 0.1 + 1.6 * up
    sing = t > 17.7
    milo(o, 0, y + bob(t) * up, 2.5, {**(float_pose(t) if up > 0.1 else idle(t)), 'face': GRIN if sing else HAPPY, 'aL': -1.2, 'aR': -1.2 if t < 18.8 else -2.6, 'sL': -0.25, 'sR': -0.25 if t < 18.8 else 0.3})
    star(o, T(0, y + 1.35, 3.1) @ S(0.6), 0.8)
    if sing: notes(o, (0, y + 2.9, 2.5), t, 5, 3, 0.8, 0.45)
    c = cam((0.0, 2.6, 9.0), (0.0, 2.4, 2.5), (0.0, 3.4, 8.6), (0.0, 3.4, 2.5), ease((t - 17.6) / 1.4), fov=44, t=t)
    return o, c, ENV_EVE, {}

def mayor_walk_pose(t, arrive):
    if t < arrive: return {**walk(t, 6.0, 0.45), 'face': ANGRY}
    return {**idle(t), 'face': ANGRY}

def s07(t):  # Mayor Hush showed up, giant earmuffs 19.32-21.9  LOW ANGLE
    o = []; concert_set(o, t)
    arrive = 20.58
    z = 1.5 - 3.0 * (1 - ramp(t, 19.32, arrive))
    mp = 1 + 0.25 * pulse(t, 21.26, 0.4)
    mayor(o, T(0.0, 0.1, z), mayor_walk_pose(t, arrive), muffs=mp)
    c = cam((0.3, 0.55, 6.4), (0.0, 3.0, 0.5), (0.2, 0.5, 5.8), (0.0, 3.3, 0.5), ease((t - 19.32) / 2.6), fov=50, t=t, roll=-0.04, shake=0.03 * pulse(t, 21.26, 0.3))
    return o, c, env_mix(ENV_EVE, ENV_GLOOM, 0.3), {'vig': 1.3}

def s08(t):  # "No singing," he whispered. "Singing is noise." 21.9-24.6
    o = []; concert_set(o, t)
    if t < 23.35:
        mayor(o, T(0.0, 0.1, 1.5), {**idle(t), 'face': ANGRY, 'aR': -2.0 * ramp(t, 22.0, 22.3), 'sR': -0.35, 'nod': 0.1}, muffs=1.0)
        c = cam((0.0, 2.8, 9.0), (0.0, 2.75, 1.5), (0.0, 2.8, 8.3), (0.0, 2.8, 1.5), ease((t - 21.9) / 1.5), fov=42, t=t)
        return o, c, env_mix(ENV_EVE, ENV_GLOOM, 0.3), {'vig': 1.2}
    milo(o, -0.4, 0.1, 3.0, {**idle(t), 'face': SHOCK, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    star(o, T(-0.4, 1.45, 3.6) @ S(0.6), 0.4)
    hamster(o, T(0.25, 2.02, 3.05) @ S(0.9), {'face': HAM, 'arms': 0.2})
    c = cam((0.0, 2.15, 10.0), (-0.1, 2.1, 3.0), (0.0, 2.1, 9.3), (-0.1, 2.1, 3.0), ease((t - 23.35) / 1.2), fov=42, t=t)
    return o, c, ENV_EVE, {}

def s09(t):  # whole choir had to whisper-sing 24.6-26.68
    o = []; concert_set(o, t)
    riser(o, 0.0, 1.0)
    choir(o, t, 0.06, NEUTRAL)
    for i, (nm, x, z, y) in enumerate(CHOIR):
        notes(o, (x, y + 2.8, z), t, 1, i + 20, 0.3, 0.15)
    mayor(o, T(4.2, 0.1, 3.0) @ RY(-0.9), {**idle(t), 'face': SMUG, 'aR': -2.0, 'sR': -0.35}, muffs=1.0)
    c = cam((0.0, 3.0, 11.0), (0.6, 2.0, 1.0), (0.0, 2.8, 10.0), (0.8, 2.0, 1.0), ease((t - 24.6) / 2.1), fov=46, t=t)
    return o, c, ENV_EVE, {}

def s10(t):  # I floated... about one inch 26.68-29.0
    o = []; concert_set(o, t)
    lift = 0.08 * ramp(t, 26.94, 27.4)
    strain = 0.02 * math.sin(t * 45) * (t > 26.9)
    milo(o, 0, 0.1 + lift, 3.0, {**idle(t), 'face': DETER if t < 27.9 else SAD, 'squash': 1 + strain, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    star(o, T(0, 1.45 + lift, 3.6) @ S(0.6), 0.3)
    if t < 27.9:
        c = cam((0.0, 2.15, 9.8), (0.0, 2.1, 3.0), (0.0, 2.15, 9.1), (0.0, 2.1, 3.0), ease((t - 26.68) / 1.2), fov=42, t=t)
    else:
        c = cam((0.9, 0.15, 9.5), (0.0, 0.8, 3.0), (0.8, 0.15, 9.0), (0.0, 0.75, 3.0), ease((t - 27.9) / 1.1), fov=34, t=t, sway=0.3)
    return o, c, ENV_EVE, {}

def s11(t):  # star stayed in my hands, tree stayed dark 29.0-31.88
    o = []; concert_set(o, t, lights=0.15)
    if t < 30.5:
        milo(o, 0, 0.1, 3.0, {**idle(t), 'face': SAD, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25, 'nod': 0.25})
        star(o, T(0, 1.45, 3.6) @ S(0.6), 0.15)
        c = cam((0.3, 2.3, 9.4), (0.0, 2.0, 3.0), (0.2, 2.25, 8.8), (0.0, 2.05, 3.0), ease((t - 29.0) / 1.5), fov=42, t=t)
        return o, c, env_mix(ENV_EVE, ENV_GLOOM, 0.3), {}
    for i, (nm, x, z) in enumerate([('kid1', -3.4, 3.0), ('kid2', -2.2, 3.8), ('kid3', 2.2, 3.6), ('adult1', 3.4, 3.0)]):
        character(o, nm, T(x, 0.1, z) @ RY(math.pi), {**idle(t, i), 'nod': -0.2})
    c = cam((0.0, 2.2, 11.5), (0.0, 4.0, -3.0), (0.0, 2.4, 10.5), (0.0, 4.2, -3.0), ease((t - 30.5) / 1.4), fov=48, t=t)
    return o, c, env_mix(ENV_EVE, ENV_NIGHT, 0.3), {'vig': 1.2}

def s12(t):  # Noodle climbed onto my head 31.88-33.7
    o = []; concert_set(o, t)
    k = ramp(t, 32.54, 33.26)
    hx = 0.62 * (1 - k); hy = 2.02 + 0.92 * k + 0.25 * math.sin(math.pi * k)
    milo(o, 0, 0.1, 3.0, {**idle(t), 'face': SHOCK if k > 0.5 else SAD, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25, 'nod': -0.1 * k})
    star(o, T(0, 1.45, 3.6) @ S(0.6), 0.15)
    hamster(o, T(hx, hy, 3.0) @ S(0.9), {'face': HAM, 'arms': 0.8 * math.sin(t * 12) if k < 1 else 0.6})
    c = cam((0.0, 2.7, 10.4), (0.0, 2.5, 3.0), (0.0, 2.8, 9.6), (0.0, 2.7, 3.0), ease((t - 31.88) / 1.8), fov=42, t=t)
    return o, c, ENV_EVE, {}

ZING2 = (35.36, 35.68, 35.99)
def s13(t):  # deep breath... Zing, zing, zoom! 33.7-36.5  (huge)
    o = []; concert_set(o, t)
    breath = ramp(t, 34.3, 35.2)
    hp = sum(pulse(t, a, 0.3) for a in ZING2)
    shout = t > 35.3
    milo(o, 0, 0.1, 3.0, {**idle(t), 'face': VSHOCK if shout else NEUTRAL, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    star(o, T(0, 1.45, 3.6) @ S(0.6), 0.3)
    hs = 0.9 * (1 + 0.45 * breath * (not shout))
    hamster(o, T(0, 2.94 + 0.3 * hp, 3.0) @ S(hs), {'face': HAMSHOUT if shout else HAM, 'arms': 1.0 if shout else 0.5 * breath, 'squash': 1 + 0.25 * hp})
    for k, a in enumerate(ZING2):
        ring(o, (0, 3.3, 3.2), t, a, 2.5 + 2.0 * k)
        burst_notes(o, (0, 3.3, 3.0), t, a, 8, k + 30, 0.5, 2.5 + k)
    if t < 35.3:
        c = cam((0.0, 3.2, 9.0), (0.0, 3.0, 3.0), (0.0, 3.2, 8.0), (0.0, 3.1, 3.0), ease((t - 33.7) / 1.6), fov=42, t=t)
    else:
        c = cam((0.0, 3.0, 11.0), (0.0, 2.8, 3.0), (0.0, 3.0, 12.0), (0.0, 2.8, 3.0), ease((t - 35.3) / 1.0), fov=44, t=t, shake=0.12 * hp)
    return o, c, ENV_EVE, {'flash': 0.15 * hp}

def s14(t):  # mayor's earmuffs popped right off 36.5-39.3
    o = []; concert_set(o, t)
    pop = 38.31
    k = eout((t - pop) / 1.0) if t > pop else 0.0
    face = ANGRY if t < 37.1 else (SHOCK if t < pop else VSHOCK)
    mayor(o, T(0.0, 0.1, 1.5), {**idle(t), 'face': face, 'squash': 1 + 0.05 * math.sin(t * 40) * (37.1 < t < pop)}, muffs=1.0, muff_k=k)
    for i in range(3):
        ring(o, (0, 3.0, 1.0), t, 36.6 + i * 0.32, 3.0)
    c = cam((0.0, 2.2, 10.0), (0.0, 3.0, 1.5), (0.0, 2.2, 9.2), (0.0, 3.1, 1.5), ease((t - 36.5) / 2.8), fov=46, t=t, shake=0.05 * (t < 37.6) + 0.1 * pulse(t, pop, 0.3))
    return o, c, env_mix(ENV_EVE, ENV_GLOOM, 0.2), {'flash': 0.12 * pulse(t, pop, 0.25)}

def s15(t):  # mayor screamed so high... it counted as opera 39.3-42.4
    o = []; concert_set(o, t)
    scr = t > 39.85
    lift = 0.5 * ramp(t, 41.3, 42.3)
    mayor(o, T(0.0, 0.1 + lift + 0.03 * math.sin(t * 40) * scr, 1.5), {**(float_pose(t) if lift > 0.1 else idle(t)), 'face': VSHOCK if scr else SHOCK, 'aL': -2.6 * scr, 'aR': -2.6 * scr, 'sL': 0.5 + 0.9 * scr, 'sR': 0.5 + 0.9 * scr}, muffs=0.0)
    if scr:
        notes(o, (0, 3.6 + lift, 1.5), t, 8, 40, 1.2, 0.6, 1.6)
        ring(o, (0, 3.0, 1.8), t, 39.9 + ((t - 39.9) // 0.35) * 0.35, 1.8, C('#FFB0D0'))
    if t < 41.0:
        c = cam((0.0, 3.1, 9.2), (0.0, 3.0, 1.5), (0.0, 3.1, 8.4), (0.0, 3.1, 1.5), ease((t - 39.3) / 1.7), fov=42, t=t, shake=0.04 * scr)
    else:
        c = cam((0.0, 2.4, 10.0), (0.0, 3.2, 1.0), (0.0, 2.4, 9.4), (0.0, 3.4, 1.0), ease((t - 41.0) / 1.4), fov=46, t=t)
    return o, c, ENV_EVE, {}

def s16(t):  # shot straight up, past the tree, into a cloud 42.4-44.9
    o = []; concert_set(o, t)
    k = ramp(t, 42.67, 44.43)
    y = 0.6 + 13.0 * k * k
    if t >= 44.43:
        mayor(o, T(1.8, 11.9, -0.5), {'face': VSHOCK, 'lL': 0.5 * math.sin(t * 14), 'lR': -0.5 * math.sin(t * 14), 'aL': -2.8, 'aR': -2.8}, muffs=0.0)
    if t < 44.43:
        mayor(o, T(1.8, y, 0.0), {**float_pose(t), 'face': VSHOCK, 'aL': -2.8, 'aR': -2.8, 'sL': 0.3, 'sR': 0.3}, muffs=0.0)
        notes(o, (1.8, y + 3.0, 0.0), t, 5, 41, 0.9, 0.5, 2.0)
    cloud(o, (1.8, 15.5, -0.5), 3.0 + 0.5 * pulse(t, 44.43, 0.4))
    if t > 44.43:
        for s in (-1, 1): sph(o, T(1.8 + s * 1.2, 15.0, 1.0) @ S(0.6 * (1 - (t - 44.43) * 1.5) + 0.01), CLOUD, 0.2, shadow=False)
    ty = 3.0 + 10.5 * ease((t - 42.6) / 1.9)
    c = cam((0.0, 1.5, 13.0), (0.8, ty, -1.0), (0.0, 2.0, 13.5), (0.8, ty, -1.0), ease((t - 42.4) / 2.5), fov=50, t=t, shake=0.08 * pulse(t, 44.43, 0.4))
    return o, c, ENV_EVE, {}

def s17(t):  # little girl yelled: Papa frita! 44.9-47.4
    o = []; concert_set(o, t)
    yell = t > 46.35
    hp = pulse(t, 46.41, 0.5) + pulse(t, 46.76, 0.5)
    character(o, 'girl', T(0.0, 0.1 + 0.25 * hp, 3.0) @ S(0.85), {**idle(t), 'face': VSHOCK if yell else HAPPY, 'aL': -2.8 * yell, 'aR': -2.8 * yell, 'sL': 0.4 + 0.8 * yell, 'sR': 0.4 + 0.8 * yell, 'squash': 1 + 0.08 * hp})
    if yell: confetti(o, (0, 3.5, 2.0), t - 46.4, n=50, seed=11, spread=4)
    c = cam((-0.6, 1.9, 7.4), (0.2, 1.8, 2.0), (-0.4, 1.85, 6.4), (0.1, 1.85, 2.2), ease((t - 44.9) / 2.5), fov=42, t=t, shake=0.06 * hp)
    return o, c, ENV_EVE, {'flash': 0.12 * pulse(t, 46.41, 0.25)}

def s18(t):  # nobody could stop us; I sang my loudest song 47.4-50.63  (hero low angle)
    o = []; concert_set(o, t)
    sing = t > 49.15
    up = 0.8 * ramp(t, 49.6, 50.6)
    milo(o, 0, 0.1 + up, 2.5, {**(float_pose(t) if up > 0.1 else idle(t)), 'face': GRIN if sing else DETER, 'aL': -1.2, 'aR': -1.2, 'sL': -0.25, 'sR': -0.25})
    star(o, T(0, 1.45 + up, 3.1) @ S(0.6), 0.6 + 0.6 * sing)
    hamster(o, T(0, 2.94 + up, 2.5) @ S(0.9), {'face': HAMSHOUT if sing else HAM, 'arms': 1.0 if sing else 0.4})
    if sing:
        notes(o, (0, 3.6 + up, 2.5), t, 8, 50, 1.1, 0.6, 1.4)
        burst_notes(o, (0, 3.2, 2.5), t, 49.19, 12, 51, 0.6, 3.0)
    c = cam((0.4, 0.9, 10.0), (0.0, 2.8, 2.5), (0.3, 0.8, 9.2), (0.0, 3.2, 2.5), ease((t - 47.4) / 3.2), fov=46, t=t, roll=0.03, shake=0.05 * pulse(t, 49.19, 0.4))
    return o, c, ENV_EVE, {}

UPS = (50.75, 50.96, 51.17)
def s19(t):  # Up, up, up... and I put the star on top 50.63-53.4
    o = []; concert_set(o, t, lit=0.0, star_on=t > 53.0)
    k = sum(back((t - a) / 0.25) for a in UPS) / 3 if t > UPS[0] else 0.0
    k = ramp(t, 50.63, 51.4) * 0.3 + 0.7 * ramp(t, 51.1, 52.0)
    y = 0.9 + (STAR_TOP[1] - 3.0 - 0.9) * k
    zz = 2.5 - 4.2 * ramp(t, 51.4, 52.4)
    xx = -1.2 * ramp(t, 51.4, 52.4)
    place = ramp(t, 52.2, 53.0)
    milo(o, xx, y + bob(t, 0, 0.05), zz, {**float_pose(t), 'face': GRIN, 'aL': -1.2 - 1.6 * place, 'aR': -1.2 - 1.6 * place, 'sL': -0.25, 'sR': -0.25})
    if t <= 53.0:
        sp = lerp((xx, y + 1.35, zz + 0.6), (STAR_TOP[0], STAR_TOP[1], STAR_TOP[2]), place)
        star(o, T(*sp) @ S(0.8 + 0.5 * place), 1.0)
    hamster(o, T(xx, y + 2.84, zz) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0})
    notes(o, (xx, y + 3.5, zz), t, 6, 60, 1.0, 0.5, 1.4)
    ty = y + 2.3
    c = cam((0.0, ty - 0.4, zz + 9.5), (xx * 0.5, ty, zz), (0.0, ty - 0.2, zz + 8.8), (xx * 0.5, ty, zz), 0.5, fov=46, t=t)
    return o, c, ENV_EVE, {'flash': 0.3 * pulse(t, 53.0, 0.3)}

def s20(t):  # whole tree lit up; whole town sang and floated 53.4-56.38
    o = []
    lit = ramp(t, 54.2, 54.5)
    concert_set(o, t, lit=lit, star_on=True, lights=0.4 + 1.2 * lit)
    milo(o, -1.2, STAR_TOP[1] - 3.0, -1.7, {**float_pose(t), 'face': GRIN, 'aL': -2.6, 'aR': -2.6, 'sL': 0.4, 'sR': 0.4})
    hamster(o, T(-1.2, STAR_TOP[1] - 3.0 + 2.84, -1.7) @ S(0.9), {'face': HAMSHOUT, 'arms': 1.0})
    fl = ramp(t, 55.3, 56.2)
    for i, (nm, x, z, y) in enumerate(CHOIR + [('teacher', -4.0, 4.0, 0.1), ('adult2', 4.0, 4.0, 0.1)]):
        hh = fl * (1.0 + (i % 4) * 0.9)
        character(o, nm, T(x * 1.3, 0.1 + hh + bob(t, i, 0.05 * fl), z + 2.0), {**(float_pose(t, i) if hh > 0.2 else idle(t, i)), 'face': GRIN})
    if t > 54.25: confetti(o, STAR_TOP, t - 54.25, n=70, seed=4, spread=6)
    if t < 54.9:
        c = cam((0.0, 6.5, 8.0), (0.0, 6.8, -3.0), (0.0, 6.0, 10.0), (0.0, 5.5, -3.0), ease((t - 53.4) / 1.5), fov=50, t=t)
    else:
        c = cam((0.0, 4.0, 16.0), (0.0, 4.5, -1.0), (0.0, 4.5, 15.0), (0.0, 4.8, -1.0), ease((t - 54.9) / 1.5), fov=50, t=t)
    return o, c, ENV_LIT, {'flash': 0.25 * pulse(t, 54.25, 0.3)}

ZING3 = (59.53, 59.84, 60.16)
def s21(t):  # mayor still up there; Noodle brings cocoa... Zing, zing, zoom! 56.38-60.66
    o = []; set_square(o)
    cy = 14.0
    cloud(o, (0.0, cy, 0.0), 2.4)
    mayor(o, T(0.0, cy + 0.2, 0.6), {'face': ANGRY if t < 59.4 else BLUSH, 'aL': -0.3, 'aR': -0.3, 'lL': -1.4, 'lR': -1.4}, muffs=0.0)
    hp = sum(pulse(t, a, 0.3) for a in ZING3)
    k = ramp(t, 57.9, 58.9)
    hy = cy - 2.0 + 2.6 * k + 0.25 * hp
    hamster(o, T(1.3, hy, 1.4) @ RY(-0.5) @ S(0.9), {'face': HAMSHOUT if t > 59.45 else HAM, 'arms': 1.0, 'squash': 1 + 0.2 * hp})
    mug(o, T(1.0, hy + 0.55, 1.7))
    for kk, a in enumerate(ZING3):
        ring(o, (1.3, hy + 0.4, 1.5), t, a, 1.0 + 0.6 * kk)
    if t < 57.85:
        c = cam((0.0, cy, 12.5), (0.0, cy + 1.2, 0.0), (0.0, cy, 11.5), (0.0, cy + 1.3, 0.0), ease((t - 56.38) / 1.5), fov=44, t=t)
    else:
        c = cam((0.8, cy + 1.0, 10.5), (0.6, cy + 1.0, 0.6), (0.8, cy + 1.0, 9.6), (0.6, cy + 1.1, 0.6), ease((t - 57.85) / 2.8), fov=44, t=t, shake=0.04 * hp)
    return o, c, ENV_LIT, {}

def s22(t):  # What song would you sing to float? 60.66-62.64
    o = []; concert_set(o, t, lit=1.0, star_on=True, lights=1.4)
    y = 1.2
    milo(o, 0, y + bob(t), 3.0, {**float_pose(t), 'face': HAPPY, 'aR': -1.5, 'sR': 0.3, 'tilt': 0.12})
    hamster(o, T(0.62, y + 1.92 + bob(t), 3.05) @ S(0.9), {'face': HAM, 'arms': 0.6})
    notes(o, (0, y + 3.0, 3.0), t, 4, 70, 1.0, 0.4)
    c = cam((0.0, y + 2.35, 10.2), (0.0, y + 2.3, 3.0), (0.0, y + 2.35, 9.4), (0.0, y + 2.35, 3.0), ease((t - 60.66) / 2.0), fov=42, t=t)
    return o, c, ENV_LIT, {}

def s23(t):  # end card 62.64-65.94
    o = []; concert_set(o, t, lit=1.0, star_on=True, lights=1.4)
    milo(o, -0.8, 0.9 + bob(t), 3.0, {**float_pose(t), 'face': GRIN})
    hamster(o, T(0.9, 0.9 + bob(t, 1), 3.4), {'face': SMUG, 'arms': 0.8 + 0.2 * math.sin(t * 9), 'bounce': abs(math.sin(t * 5)) * 0.25})
    notes(o, (0, 3.8, 3.0), t, 5, 80, 1.4, 0.4)
    c = cam((0, 3.2, 10.5), (0, 3.6, 3), (0, 3.2, 9.5), (0, 3.6, 3), ease((t - 62.64) / 3.3), fov=42, t=t)
    return o, c, ENV_LIT, {}

SCENES = [
    (0.0, 3.2, s01), (3.2, 7.0, s02), (7.0, 11.05, s03), (11.05, 13.63, s04), (13.63, 16.73, s05),
    (16.73, 19.32, s06), (19.32, 21.9, s07), (21.9, 24.6, s08), (24.6, 26.68, s09), (26.68, 29.0, s10),
    (29.0, 31.88, s11), (31.88, 33.7, s12), (33.7, 36.5, s13), (36.5, 39.3, s14), (39.3, 42.4, s15),
    (42.4, 44.9, s16), (44.9, 47.4, s17), (47.4, 50.63, s18), (50.63, 53.4, s19), (53.4, 56.38, s20),
    (56.38, 60.66, s21), (60.66, 62.64, s22), (62.64, 65.94, s23),
]
TOTAL = 65.94
CATCHPHRASE = ['Zing,', 'zing,', 'zoom!']
BIG_PHRASES = [['Papa', 'frita!'], ['What', 'song', 'would', 'you', 'sing', 'to', 'float?']]
EPISODE = 6
