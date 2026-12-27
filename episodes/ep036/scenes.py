"""Episode 36 (the school classroom): in this town, fall asleep in class and they draw on your face, and the marker never comes off.
ep022/ep035 model: frame 1 = Milo big face + a full classroom of doodled kids + HOOK; FIRST_HIT 0.3 s: the kid behind Milo is asleep and a
mustache pops onto his face. Montage: Grandma fell asleep in 1960 and still has a mustache; the baker napped for one second, now he is a
cat; the mailman has glasses drawn on his glasses; Dan fell asleep in gym: basketball face ({huss}). Mayor Hush is today's teacher and only
talks about taxes; kids drop like flies. Milo (player skin) draws eyes on his shades: wide awake (Noodle: "Bro is snoring."). The class
copies; the mayor grabs the giant marker, pulls off Milo's shades and draws a unicorn on his face, draws on everybody and even draws a
mustache on the school ({helly}). Noodle: "Bro. Talk about taxes." Milo reads the mayor's tax speech very slowly, the mayor falls asleep on
his own desk, thirty kids grab thirty markers, the bunny draws a carrot on his nose ({patryk}); the mayor wakes up as a clown, a pirate and
a princess; the class laughs, the potato sings ({papa_fritas}). Noodle: "Bro. You're still a unicorn." Milo now sleeps with his eyes open,
because... -> line 1. Mayor loses by his own rule, Noodle has the idea, the hero stays a unicorn."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
import kit as _kit
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); SNOW = C('#FFFFFF'); GOLD = C('#FFC93A')
INKD = C('#141418'); PINKH = C('#FF5FB0'); BLUEP = C('#3B7BE2'); STEEL = C('#C9CED8'); WOOD = C('#D9A86C'); BOARD = C('#2F5D4A')
RAIN = [C('#E8453C'), C('#F28C38'), C('#FFC21A'), C('#35B862'), C('#3B7BE2'), C('#8A5CF0')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
STYLE['kidb'] = dict(stripe=C('#FFFFFF'))
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.1)); DIM = dict(ENV_ROOM, sunc=hexc('#D8D8F0', 1.4), sky=hexc('#B8B8D8', 0.85))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
FIRST_HIT = 0.3

# ---------- word times
L1 = X('In'); W_DRAW = X('draw'); L2 = X('And'); W_OFF = X('off.'); L3 = X('Grandma'); W_SHE3 = X('She', L3); W_MUS3 = X('mustache.', L3)
L4 = X('The', W_SHE3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_GL = X('glasses', L5); W_GL2 = X('glasses.', W_GL + .1)
L6 = X('And', W_GL2); W_BALL = X('Basketball'); HU = X('Huss!'); L7 = X('Today'); W_HE7 = X('He', L7); L8 = X('Six'); W_KIDS = X('Kids')
L9 = X('But', W_KIDS); W_PLAYERS = X('Players'); W_WE = X('we', W_PLAYERS); L10 = X('I', W_WE); W_WIDE = X('Wide'); N1 = X('Bro', W_WIDE)
W_SNOR = X('snoring.'); L12 = X('Then', N1); W_THIRTY = X('Thirty', L12); L13 = X('The', W_THIRTY); W_GRAB = X('grabbed', L13)
L14 = X('He', W_GRAB); W_DREW14 = X('drew', L14); W_UNI = X('unicorn', L14); L15 = X('He', W_DREW14 + .5); W_STA = X('Mustaches,'); W_KIT = X('kittens,')
W_PIZ = X('pizza.'); L16 = X('He', W_PIZ); W_MUS16 = X('mustache', L16); HEL = X('What'); L17 = X('Now', HEL); L18 = X('Then', L17)
N2 = X('Bro.', L18); W_TAX2 = X('taxes.', N2); L20 = X('So', N2); W_VERY = X('very', L20); L21 = X('The', W_VERY); W_AND21 = X('and', L21)
L22 = X('Thirty', W_AND21); L23 = X('The', L22); W_CARROT = X('carrot'); PAT = X('Patryk!'); L24 = X('The', PAT); W_CLOWN = X('clown,')
W_PIR = X('pirate'); W_PRIN = X('princess.'); L25 = X('The', W_PRIN); W_EVEN = X('even', L25); PAPA = X('Papa'); N3 = X('Bro.', PAPA)
W_STILL = X('still', N3); L27 = X('So', W_STILL); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)
def pt(M, v=(0, 0, 0)): return tuple((M @ np.array([v[0], v[1], v[2], 1.0]))[:3])

import cast as _cast
SHADES = [True]
_ph = _cast.player_head
def _player_head(o, Hd, hc, t=0.0, shades=True): return _ph(o, Hd, hc, t, shades and SHADES[0])
_cast.player_head = _player_head

def zee(o, M, s=0.3, col=None):
    col = col or C('#CFE4FF'); M = M @ S(s)
    box(o, M @ T(0, 0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ T(0, -0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ RZ(0.9), 0.62, 0.09, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
def zzz(o, p, t, s=1.0, seed=0):
    for i in range(3):
        u = (t * 0.7 + i / 3.0 + seed * 0.13) % 1.0
        x = p[0] + 0.35 * s * math.sin(u * 6 + i) + 0.25 * s * u * 3; y = p[1] + 1.4 * s * u
        sc = 0.18 * s * (0.6 + u) * (1 - max(0, u - 0.85) / 0.15)
        zee(o, T(x, y, p[2]) @ RZ(0.2 * math.sin(u * 5)), max(sc, 0.001))
def lids(o, H):
    """closed eyes drawn over the face (asleep)"""
    for q in (-1, 1):
        box(o, H @ T(q * 0.145, 0.035, 0.347), 0.095, 0.075, 0.006, SKIN, 0.005, 0.3, shadow=False)
        box(o, H @ T(q * 0.145, 0.01, 0.355), 0.08, 0.012, 0.004, INK, 0.004, 0.3, shadow=False)

def doodle(o, H, kind, k=1.0):
    """marker drawings on a face (head matrix H, face plane z~0.35); k = pop-in scale 0..1"""
    if k <= 0.01: return
    F = H @ T(0, 0, 0.356) @ S(k, k, 1)
    def b(x, y, hx, hy, col=INKD, a=0.0): box(o, F @ T(x, y, 0) @ RZ(a), hx, hy, 0.006, col, 0.004, 0.3, shadow=False)
    def tri(x, y, sx, sy, col, a=0.0): cone(o, F @ T(x, y, 0) @ RZ(a) @ S(sx, sy, 0.006), col, 0.3, shadow=False)
    if kind == 'stache':
        for q in (-1, 1): b(q * 0.1, -0.13, 0.1, 0.035, INKD, q * 0.25); b(q * 0.205, -0.085, 0.045, 0.025, INKD, q * 1.0)
    elif kind == 'cat':
        for q in (-1, 1):
            for j in range(3): b(q * 0.25, -0.07 - 0.04 * j, 0.1, 0.008, INKD, q * (0.25 - 0.25 * j))
            tri(q * 0.2, 0.25, 0.08, 0.1, INKD)
        sph(o, F @ T(0, -0.06, 0.004) @ S(0.045, 0.032, 0.006), PINKH, 0.4, shadow=False)
    elif kind == 'glasses':
        for q in (-1, 1): ring(o, F @ T(q * 0.15, 0.035, 0.01), 0.125, INKD, 0.016)
        b(0, 0.05, 0.035, 0.012)
    elif kind == 'ball':
        ring(o, F @ T(0, 0, 0.004), 0.3, BALL, 0.03, n=24); b(0, 0, 0.012, 0.3, BALL); b(0, -0.2, 0.28, 0.012, BALL)
        for q in (-1, 1): b(q * 0.26, 0.12, 0.012, 0.13, BALL, q * 0.4)
    elif kind == 'unicorn':
        tri(0, 0.25, 0.1, 0.22, PINKH)
        for j, col in enumerate(RAIN): b(0.23, -0.17 + 0.022 * j, 0.085, 0.011, col, 0.35); b(-0.23, -0.17 + 0.022 * j, 0.085, 0.011, col, -0.35)
        for q in (-1, 1): b(q * 0.11, 0.2, 0.018, 0.018, YEL, 0.78)
    elif kind == 'clown':
        sph(o, H @ T(0, -0.05, 0.37) @ S(0.08 * k), RED, 0.7, 0.2)
        b(0, -0.19, 0.17, 0.022, RED);
        for q in (-1, 1): b(q * 0.17, -0.155, 0.05, 0.02, RED, q * 0.7); b(q * 0.145, 0.15, 0.035, 0.035, BLUEP, 0.78)
    elif kind == 'pirate':
        b(0.145, 0.035, 0.1, 0.085, INKD); b(0, 0.12, 0.38, 0.012, INKD, -0.35)
    elif kind == 'crown':
        b(0, 0.21, 0.16, 0.025, YEL)
        for q in (-1, 0, 1): tri(q * 0.11, 0.29, 0.045, 0.07, YEL)
        sph(o, F @ T(0, 0.21, 0.006) @ S(0.02, 0.02, 0.004), RED, 0.6, shadow=False)
    elif kind == 'pizza':
        tri(-0.22, -0.12, 0.08, 0.11, YEL, math.pi); b(-0.22, -0.02, 0.08, 0.015, C('#C98A3A'))
        for d in ((-0.24, -0.06), (-0.2, -0.13)): sph(o, F @ T(d[0], d[1], 0.006) @ S(0.018, 0.018, 0.004), RED, 0.4, shadow=False)
    elif kind == 'heart':
        for q in (-1, 1): sph(o, F @ T(0.2 + q * 0.025, -0.1, 0) @ S(0.03, 0.03, 0.006), RED, 0.4, shadow=False)
        tri(0.2, -0.135, 0.05, 0.045, RED, math.pi)
    elif kind in ('shades', 'eyes'):
        b(0, 0.035, 0.34, 0.095, INKD); b(0, 0.12, 0.36, 0.018, INKD)
        if kind == 'eyes':
            for q in (-1, 1):
                sph(o, F @ T(q * 0.15, 0.035, 0.009) @ S(0.075, 0.075, 0.004), WHITE, 0.5, shadow=False)
                sph(o, F @ T(q * 0.15 + 0.01, 0.03, 0.014) @ S(0.035, 0.035, 0.004), INKD, 0.5, shadow=False)
    elif kind == 'carrot':
        cone(o, H @ T(0, -0.05, 0.37) @ RX(math.pi / 2) @ S(0.05 * k, 0.16 * k, 0.05 * k), BALL, 0.4)
        for q in (-1, 1): box(o, H @ T(q * 0.02, 0.0, 0.37) @ RZ(q * 0.5), 0.01, 0.04, 0.01, C('#35B862'), 0.005, 0.3, shadow=False)
def doodles(o, H, kinds):
    for kd, k in kinds: doodle(o, H, kd, k)
def pop_k(t, t0, dur=0.18): return 0.0 if t < t0 else back(min(1.0, (t - t0) / dur))

def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    """head matrix of kit.mini() (same random draws)"""
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
def marker(o, M, s=1.0, cap=INKD):
    """felt marker along local y (tip at +y)"""
    cyl(o, M @ S(0.05 * s, 0.26 * s, 0.05 * s), WHITE, 0.5); cyl(o, M @ T(0, -0.2 * s, 0) @ S(0.055 * s, 0.08 * s, 0.055 * s), cap, 0.5)
    cone(o, M @ T(0, 0.3 * s, 0) @ S(0.035 * s, 0.08 * s, 0.035 * s), cap, 0.5)
def desk(o, x, z, col=C('#F2C27A')):
    box(o, T(x, 0.74, z + 0.62), 0.62, 0.04, 0.36, col, 0.03, 0.4)
    box(o, T(x, 0.4, z + 0.95), 0.6, 0.32, 0.03, C('#4F8BFF'), 0.02, 0.4)
    for q in (-1, 1): box(o, T(x + q * 0.56, 0.36, z + 0.62), 0.03, 0.36, 0.3, C('#5A5A66'), 0.02, 0.5)
SEATY = -0.5
DOOD = ['stache', 'cat', 'glasses', 'pizza', 'heart', 'stache', 'unicorn', 'cat', 'ball', 'glasses']
def pupil(o, x, z, i, t, face=HAPPY, kinds=(), sleep=False, nod=0.0, arms=0.0, jump=0.0, has_desk=True, yaw=0.0, tilt=0.0):
    """a seated kid at a desk (legs hidden below the floor / behind the desk)"""
    n = -0.42 if sleep else nod
    mini(o, x, z, i, t, yaw=yaw, face=NEUTRAL if sleep else face, arms=arms, jump=jump, nod=n, tilt=tilt, y=SEATY)
    H = mhead(x, z, i, yaw, jump, n, 0, tilt, SEATY)
    if sleep: lids(o, H); zzz(o, (x + 0.35, 1.95, z + 0.4), t, 0.55, i)
    doodles(o, H, kinds)
    if has_desk: desk(o, x, z)
    return H
SPOTS = [(x + (0.0 if r % 2 == 0 else 0.0), -0.6 - 2.1 * r) for r in range(3) for x in (-4.2, -2.1, 0.0, 2.1, 4.2)]
def room(o, t, board=True, clock_k=0.0):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), WOOD, checker=0.9, gloss=0.35)
    box(o, T(0, 3.6, -7.2), 7.6, 3.6, 0.15, C('#BFE3D9'), 0.02, 0.1)
    for x in (-4.6, 0.0, 4.6):
        box(o, T(x, 3.3, -7.02), 1.15, 1.0, 0.04, WHITE, 0.02, 0.2); box(o, T(x, 3.3, -6.98), 1.0, 0.86, 0.03, C('#9FDCFF'), 0.02, 0.8, 0.7, shadow=False)
        box(o, T(x, 3.3, -6.95), 0.04, 0.86, 0.02, WHITE, 0.01, 0.2, shadow=False)
    for x, col in ((-2.3, '#FF6FA8'), (2.3, '#FFC21A'), (-6.4, '#35B862'), (6.4, '#8A5CF0')):
        box(o, T(x, 3.0, -7.0), 0.55, 0.75, 0.03, C(col), 0.02, 0.3); box(o, T(x, 3.15, -6.96), 0.35, 0.2, 0.02, WHITE, 0.01, 0.3, shadow=False)
    box(o, T(0, 0.55, -6.7), 6.8, 0.55, 0.35, C('#E8A54B'), 0.04, 0.3)
    for i in range(14): box(o, T(-6.2 + 0.95 * i, 1.25, -6.7), 0.12 + 0.05 * (i % 3), 0.18 + 0.06 * (i % 2), 0.2, C(_kit._SH[i % 10]), 0.03, 0.3)
    for q in (-1, 1): box(o, T(q * 7.4, 3.6, -0.5), 0.15, 3.6, 7.0, C('#F2D9A6'), 0.02, 0.1, shadow=False)
    box(o, T(0, 3.6, 6.2), 7.6, 3.6, 0.15, C('#BFE3D9'), 0.02, 0.1, shadow=False)
    if board:
        box(o, T(0, 2.7, 6.0), 3.4, 1.35, 0.08, C('#7A4E2D'), 0.05, 0.3, shadow=False); box(o, T(0, 2.7, 5.93), 3.2, 1.2, 0.05, BOARD, 0.03, 0.2, shadow=False)
        for i, h in enumerate((0.4, 0.7, 1.0, 1.4)): box(o, T(-2.2 + 0.55 * i, 1.75 + h / 2, 5.86), 0.18, h / 2, 0.01, C('#EEEEEE'), 0.01, 0.1, 0.25, shadow=False)
        for i in range(4): box(o, T(1.0 + 0.4 * i, 3.4 - 0.12 * i, 5.86) @ RZ(-0.3), 0.18, 0.025, 0.01, C('#FFB0B0'), 0.01, 0.1, 0.25, shadow=False)
        for i in range(3): box(o, T(0.7 + 0.6 * i, 2.3 - 0.4 * (i % 2), 5.86), 0.22, 0.03, 0.01, C('#EEEEEE'), 0.01, 0.1, 0.25, shadow=False)
        cyl(o, T(0, 5.0, 6.02) @ RX(math.pi / 2) @ S(0.55, 0.05, 0.55), WHITE, 0.4, shadow=False)
        a1 = t * 0.5 + clock_k * 60; a2 = t * 0.05 + clock_k * 5
        box(o, T(0, 5.0, 5.95) @ RZ(-a1) @ T(0, 0.2, 0), 0.025, 0.22, 0.02, INK, 0.01, 0.3, shadow=False)
        box(o, T(0, 5.0, 5.94) @ RZ(-a2) @ T(0, 0.13, 0), 0.035, 0.15, 0.02, INK, 0.01, 0.3, shadow=False)
        box(o, T(3.6, 0.85, 4.4), 1.4, 0.08, 0.7, C('#8B5A2B'), 0.04, 0.5); box(o, T(3.6, 0.42, 4.4), 1.3, 0.42, 0.6, C('#7A4E2D'), 0.04, 0.4)
def classroom(o, t, fn=None, skip=(), spots=SPOTS, seed=0):
    """all pupils; fn(i) -> dict(pupil options)"""
    for i, (x, z) in enumerate(spots):
        if i in skip: continue
        d = dict(face=[GRIN, HAPPY, SIDEEYE, WINCE][(i + seed) % 4], kinds=((DOOD[(i + seed) % 10], 1.0),), sleep=(i + seed) % 3 == 0)
        if fn: d.update(fn(i) or {})
        pupil(o, x, z, i + seed, t, **d)

def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, uni=0.0, shades=None, sleep=False):
    """shades: None = pushed up (default look), 'shades' / 'eyes' = pulled down over the eyes (drawn eyes)"""
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': NEUTRAL if sleep else face, **(pose or {})}
    SHADES[0] = shades is None and uni <= 0; Hd = person(o, 'milo', 'milo', M, P, t); SHADES[0] = True
    if sleep: lids(o, Hd)
    if uni > 0: doodle(o, Hd, 'unicorn', uni)
    if shades: doodle(o, Hd, shades, 1.0)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    return Hd, M, P
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, mk=0.0, mks=1.0, y=0.0, kinds=(), sleep=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': NEUTRAL if sleep else face, **(pose or {})}; Hd = person(o, 'mayor', 'mayor', M, P, t)
    sph(o, M @ T(0, 1.55, 0.3) @ S(0.6, 0.55, 0.45), C('#5D6475'), 0.35)
    for k in range(3): sph(o, M @ T(0, 1.8 - 0.25 * k, 0.74) @ S(0.04), GOLD, 0.9)
    if sleep: lids(o, Hd)
    doodles(o, Hd, kinds)
    if mk > 0: marker(o, hand_mat(M, 'mayor', P, 1) @ T(0, -0.1, 0.1) @ RX(math.pi) @ T(0, 0.12 * mks, 0), mks * mk)
    return Hd, M, P
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5): return 0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3); box(o, M @ T(q * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, C('#8B5A2B'), 0.06, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def bunny(o, M, t, face=HAM, arm=0.0):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.2 * arm * (q > 0), 0.17 + 0.1 * arm * (q > 0)) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def speed(o, p, t, n=10, L=1.6, dirx=1.0, seed=3, w=1.4):
    r = random.Random(seed)
    for i in range(n):
        y = p[1] + r.uniform(-w * 0.6, w * 0.8); z = p[2] + r.uniform(-0.5, 0.5); u = (t * 3 + r.random()) % 1
        box(o, T(p[0] - dirx * (0.8 + u * 2.4), y, z), L * 0.3, 0.012, 0.012, SNOW, 0.01, 0.3, 1.6, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def school(o, must=0.0):
    """the school building at the end of the street, optional giant drawn mustache"""
    Z = -9.0; box(o, T(0, 2.6, Z), 5.0, 2.6, 1.6, C('#E0604A'), 0.05, 0.25); box(o, T(0, 5.35, Z), 5.3, 0.18, 1.8, C('#F4F4F4'), 0.05, 0.3)
    box(o, T(0, 6.2, Z), 1.4, 0.9, 1.2, C('#E0604A'), 0.05, 0.25); cone(o, T(0, 7.6, Z) @ S(1.6, 0.9, 1.4), C('#3B7BE2'), 0.3)
    cyl(o, T(0, 6.25, Z + 1.22) @ RX(math.pi / 2) @ S(0.6, 0.05, 0.6), WHITE, 0.4); box(o, T(0, 6.4, Z + 1.28), 0.04, 0.2, 0.02, INK, 0.02)
    for x in (-3.6, -2.0, 2.0, 3.6):
        for y in (1.5, 3.7): box(o, T(x, y, Z + 1.62), 0.55, 0.62, 0.04, WHITE, 0.03, 0.3); box(o, T(x, y, Z + 1.66), 0.45, 0.52, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.3)
    box(o, T(0, 1.1, Z + 1.64), 0.9, 1.1, 0.05, C('#8B4A2B'), 0.04, 0.4); box(o, T(0, 2.75, Z + 1.66), 1.5, 0.25, 0.03, C('#FFC21A'), 0.02, 0.4)
    cyl(o, T(4.6, 4.5, Z + 1.8) @ S(0.05, 4.5, 0.05), STEEL, 0.8); box(o, T(5.2, 8.4, Z + 1.8), 0.6, 0.38, 0.02, C('#FFC21A'), 0.02, 0.3)
    if must > 0:
        F = T(0, 3.5, Z + 1.75) @ S(must, must, 1)
        for q in (-1, 1):
            box(o, F @ T(q * 1.3, 0, 0) @ RZ(q * 0.22), 1.35, 0.42, 0.06, INKD, 0.2, 0.3, shadow=False)
            box(o, F @ T(q * 2.65, 0.45, 0) @ RZ(q * 1.0), 0.55, 0.3, 0.06, INKD, 0.15, 0.3, shadow=False)

def stars(o, p, t, n=6, s=1.0, seed=2):
    r = random.Random(seed)
    for i in range(n):
        a = t * 3 + i * 6.28 / n; box(o, T(p[0] + math.cos(a) * 0.45 * s, p[1] + 0.15 * math.sin(t * 5 + i), p[2] + math.sin(a) * 0.3 * s) @ RZ(a), 0.05 * s, 0.05 * s, 0.02, YEL, 0.02, 0.4, 1.2, shadow=False)

KID = (-0.8, -0.5)
def first_kid(o, t, t0):
    """the kid right behind Milo, asleep; a marker scribbles and a mustache pops at t0"""
    H = pupil(o, KID[0], KID[1], 3, t, NEUTRAL, (), sleep=t < t0 + 0.35, has_desk=True)
    if t >= t0 + 0.35: doodle(o, H, 'stache', 1.0)
    else: doodle(o, H, 'stache', pop_k(t, t0, 0.16))
    if t < t0 + 0.35:
        sc = math.sin(t * 40) * 0.08; marker(o, T(KID[0] + 0.35 + sc, 1.55 - 0.05 * math.cos(t * 40), KID[1] + 0.75) @ RZ(0.6) @ RX(-0.5), 1.0)
    rayburst(o, pt(H, (0, -0.1, 0.4)), t, t0, YEL, 0.5, 0.22)
    if t > t0 + 0.35: zzz(o, (KID[0] + 0.3, 1.95, KID[1] + 0.4), t, 0.5, 3)
    return H

# ================= shots
def s01(t):   # FRAME 1: Milo's big face; a whole class of doodled kids; the kid behind him sleeps and a mustache pops on him at 0.3 s
    o = []; room(o, t); classroom(o, t, skip=(2, 3), spots=SPOTS)
    first_kid(o, t, FIRST_HIT)
    milo(o, 0.45, 1.3, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.3, 2.75, 5.6), (0.05, 2.2, 0.4), (0.3, 2.7, 5.0), (0.05, 2.15, 0.4), k_(t, -0.2, 1.2), fov=50, t=t, shake=0.04 * pulse(t, FIRST_HIT, .3)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...they draw on your face: close on a sleeping kid, three markers scribble, a cat face appears
    o = []; room(o, t); H = pupil(o, 0, 0, 7, t, NEUTRAL, (('cat', pop_k(t, W_DRAW + 0.15, 0.3)),), sleep=True)
    for j, a in enumerate((-0.9, 0.0, 0.9)):
        sc = math.sin(t * 38 + j * 2) * 0.07; marker(o, T(0.75 * math.sin(a) + sc, 1.75 + 0.05 * math.cos(t * 40 + j), 0.9) @ RZ(a + 0.4) @ RX(-0.6), 1.1, [INKD, RED, BLUEP][j])
    return o, cam((0.2, 1.95, 3.3), (0, 1.7, 0), (0.15, 1.9, 2.8), (0, 1.7, 0), k_(t, W_DRAW - .2, L2), fov=44, t=t), ROOM, {}
def s03(t):   # and the marker never comes off: a kid scrubs his face with a big sponge, bubbles, the mustache stays
    o = []; room(o, t); sw = math.sin(t * 16)
    Hd, M, P = body(o, 'kidb', 0, 0.8, t, WINCE if sw > 0 else SAD, dict(aR=-2.2 + 0.25 * sw, eR=1.5, sR=0.3, aL=-2.0 - 0.25 * sw, eL=1.5, sL=0.3))
    doodle(o, Hd, 'stache', 1.0); doodle(o, Hd, 'glasses', 1.0)
    box(o, Hd @ T(0.3 + 0.12 * sw, -0.1, 0.45), 0.16, 0.11, 0.08, C('#FFD84A'), 0.06, 0.2)
    for k in range(8): sph(o, Hd @ T(0.5 * math.sin(k * 2.1 + t), 0.3 * math.cos(k * 1.7 + t * 2) + 0.2 * ((t * 1.5 + k / 8) % 1), 0.45) @ S(0.05 + 0.02 * (k % 3)), WHITE, 0.9, 0.3, shadow=False)
    return o, close((0, 0.8), 3.8, 3.2, k_(t, L2, W_OFF + .3), t, h=2.25, up=0.15), ROOM, {}
def granny(o, x, z, t, face, sleep=False, must=1.0, twirl=0.0):
    Hd, M, P = body(o, 'granny', x, z, t, face, {'aR': -2.4 * twirl, 'eR': 1.9 * twirl, 'sR': 0.25 * twirl}, y=SEATY)
    if sleep: lids(o, Hd); zzz(o, (x + 0.35, 2.0, z + 0.4), t, 0.6, 2)
    doodle(o, Hd, 'stache', must); desk(o, x, z, C('#B98B5A'))
    return Hd
def s04(t):   # Grandma fell asleep in nineteen sixty: an old dusty school desk, Grandma asleep at it, cobwebs
    o = []; room(o, t); granny(o, 0, 0, t, NEUTRAL, sleep=True)
    for k in range(5): box(o, T(-0.9 + 0.45 * k, 0.8 + 0.05 * (k % 2), 0.95), 0.2, 0.004, 0.18, C('#EEEEEE'), 0.004, 0.2, 0.2, shadow=False)
    return o, cam((1.0, 2.2, 4.4), (0, 1.5, 0), (0.8, 2.1, 3.8), (0, 1.55, 0), k_(t, L3, W_SHE3), fov=44, t=t), ROOM, {'sat': 0.85}
def s05(t):   # she still has a mustache: close, Grandma proudly twirls the drawn mustache, stars
    o = []; room(o, t); Hd = granny(o, 0, 0, t, STAR if t > W_MUS3 else GRIN, twirl=k_(t, W_SHE3, W_SHE3 + .3))
    stars(o, pt(Hd, (0, 0.5, 0)), t, 6, 1.0)
    return o, close((0, 0), 3.4, 2.8, k_(t, W_SHE3, L4), t, h=1.75, up=0.1), ROOM, {}
def s06(t):   # the baker napped for one second: the baker at a kid desk, his head drops, snaps back up, markers fly
    o = []; room(o, t); nap = L4 + 0.35 < t < X('second.', L4)
    Hd, M, P = body(o, 'baker', 0, 0, t, NEUTRAL if nap else (VSHOCK if t > X('second.', L4) else GRIN), {'nod': -0.45 if nap else 0.0}, y=SEATY)
    if nap: lids(o, Hd)
    desk(o, 0, 0)
    for j in range(3):
        if nap: marker(o, pt(Hd, (-0.5 + 0.5 * j, 0.0, 0.6)) and T(*pt(Hd, (-0.5 + 0.5 * j + 0.05 * math.sin(t * 40 + j), -0.1, 0.6))) @ RZ(0.5 - 0.5 * j), 1.0, [INKD, RED, BLUEP][j])
    doodle(o, Hd, 'cat', k_(t, L4 + 0.5, X('second.', L4)))
    return o, cam((0.6, 2.3, 4.6), (0, 1.6, 0), (0.5, 2.2, 4.0), (0, 1.6, 0), k_(t, L4, W_NOW4), fov=44, t=t), ROOM, {}
def s07(t):   # now he's a cat: close, the baker makes cat paws and meows
    o = []; room(o, t); Hd, M, P = body(o, 'baker', 0, 0, t, GRIN, dict(aL=-2.3, eL=1.7, sL=0.1, aR=-2.3, eR=1.7, sR=0.1, tilt=0.1 * math.sin(t * 6)), y=SEATY)
    doodle(o, Hd, 'cat', 1.0); desk(o, 0, 0)
    return o, close((0, 0), 3.4, 2.8, k_(t, W_NOW4, L5), t, h=1.85, up=0.1), ROOM, {}
def s08(t):   # the mailman has glasses...: the mailman walks between the desks with his bag, letters
    o = []; room(o, t); classroom(o, t, skip=(7, 12), seed=4); z = -2.4 + 0.5 * (t - L5)
    Hd, M, P = body(o, 'mail', 1.05, z, t, GRIN, walk(t, 6, 0.4)); doodle(o, Hd, 'glasses', 1.0)
    for q in (-1, 1): ring(o, Hd @ T(q * 0.145, 0.03, 0.352), 0.09, C('#8A5AC8'), 0.013)
    box(o, M @ T(0.5, 1.3, 0.1), 0.15, 0.3, 0.3, C('#8B5A2B'), 0.05, 0.3)
    return o, cam((1.5, 2.8, 4.6), (0.9, 2.0, z), (1.3, 2.6, 4.0), (0.9, 2.1, z), k_(t, L5, W_GL), fov=46, t=t), ROOM, {}
def s09(t):   # ...drawn on his glasses: close, real purple glasses + big drawn black glasses pop on top
    o = []; room(o, t); Hd, M, P = body(o, 'mail', 0, 0, t, SIDEEYE if t < W_GL2 else WINCE)
    for q in (-1, 1): ring(o, Hd @ T(q * 0.145, 0.03, 0.352), 0.09, C('#8A5AC8'), 0.013)
    doodle(o, Hd, 'glasses', pop_k(t, W_GL2 - 0.15, 0.2)); rayburst(o, pt(Hd, (0, 0.05, 0.4)), t, W_GL2 - .1, YEL, 0.6)
    return o, close((0, 0), 3.0, 2.5, k_(t, W_GL, L6), t, h=2.25, up=0.05), ROOM, {}
def s10(t):   # and Dan fell asleep in gym: Dan asleep standing up, still dribbling with his eyes closed
    o = []; room(o, t); classroom(o, t, skip=(7,), seed=2)
    Hd, M, P = body(o, 'dan', 0, 1.6, t, NEUTRAL, {'aR': -0.5 - 0.5 * math.sin(t * 12.5), 'nod': -0.3}); lids(o, Hd); ballp(o, (0.78, drib(t), 2.0))
    zzz(o, (0.4, 2.6, 1.9), t, 0.7, 1)
    return o, close((0, 1.6), 5.4, 4.6, k_(t, L6, W_BALL), t, up=0.35), ROOM, {}
def s11(t):   # basketball face: close, a basketball is drawn over Dan's face, he grins
    o = []; room(o, t); Hd, M, P = body(o, 'dan', 0, 0, t, GRIN if t > W_BALL + .2 else NEUTRAL, {'aR': -0.5 - 0.5 * math.sin(t * 12.5)})
    doodle(o, Hd, 'ball', pop_k(t, W_BALL - 0.05, 0.22)); ballp(o, (0.78, drib(t), 0.4)); rayburst(o, pt(Hd, (0, 0, 0.4)), t, W_BALL, BALL, 0.9)
    return o, close((0, 0), 3.4, 2.8, k_(t, W_BALL - .2, HU), t, h=2.3, up=0.1), ROOM, {'flash': .1 * pulse(t, W_BALL, .1)}
def s12(t):   # huss huss huss: Dan low angle, the class jumps up and dribbles on the beat
    o = []; room(o, t); per = 0.45
    Hd, M, P = body(o, 'dan', 0, 0.0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    doodle(o, Hd, 'ball', 1.0); ballp(o, (0.8, drib(t, per), 0.5), 0.3)
    sp = grid(5, 2, 1.8, 1.7, z0=-2.5, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0.0), (0.6, 1.3, 4.9), (0.1, 2.0, 0.0), k_(t, HU, HU + 1.3), fov=48, t=t), ROOM, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s13(t):   # huss from above: the whole class dribbles between the desks
    o = []; room(o, t, board=False); per = 0.45; sp = grid(6, 4, 1.9, 1.8, z0=2.5, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 10, 5.5), (0, 0.8, -1.5), (0, 8.5, 5.0), (0, 0.8, -1.5), k_(t, HU + 1.3, L7), fov=50, t=t), ROOM, {}
def s14(t):   # today our teacher is Mayor Hush: low angle, the mayor strides in front of the blackboard
    o = []; room(o, t); x = 2.2 - 2.0 * eout((t - L7) / 0.8)
    mayor(o, x, 4.2, t, SMUG, walk(t, 6, 0.3) if t < L7 + 0.8 else dict(aL=-0.4, aR=-0.4, sL=0.4, sR=0.4), yaw=math.pi)
    return o, cam((0.3, 0.9, 0.2), (0.2, 2.7, 4.5), (0.2, 1.0, 0.8), (0.1, 2.8, 4.5), k_(t, L7, W_HE7), fov=52, t=t), ROOM, {}
def s15(t):   # he only talks taxes: the mayor points at a tax chart on the board, the kids from behind
    o = []; room(o, t); mayor(o, -1.6, 4.4, t, GRIN if talking(t, W_HE7, L8, 3) else SMUG, dict(aR=-1.9, eR=0.2, sR=-0.2), yaw=math.pi * 0.85)
    for i, (x, z) in enumerate(SPOTS[:5]): mini(o, x, z, i, t, yaw=0.0, nod=-0.15, y=SEATY); desk(o, x, z)
    return o, cam((0.6, 3.2, -2.2), (-0.6, 2.5, 4.5), (0.5, 3.1, -1.5), (-0.6, 2.6, 4.5), k_(t, W_HE7, L8), fov=46, t=t), ROOM, {}
def s16(t):   # six hours of taxes: the wall clock spins, the front-row kids sag lower and lower
    o = []; room(o, t, clock_k=(t - L8)); k = k_(t, L8, W_KIDS)
    for i, x in enumerate((-2.1, 0.0, 2.1)): pupil(o, x, 3.0, 20 + i, t, [WINCE, SAD, SIDEEYE][i], nod=-0.35 * k, tilt=0.15 * k * (i - 1), yaw=math.pi)
    return o, cam((0, 4.2, -1.8), (0, 4.0, 6.0), (0, 3.4, -1.2), (0, 2.6, 4.0), eout(k), fov=48, t=t), ROOM, {}
def s17(t):   # kids drop like flies: overhead-ish, kids flop asleep one after another, Zs
    o = []; room(o, t, board=False)
    classroom(o, t, lambda i: dict(kinds=(), face=WINCE, sleep=t > W_KIDS + 0.07 * i, nod=-0.1))
    return o, cam((0, 7.0, 5.0), (0, 1.0, -2.5), (0, 6.4, 4.4), (0, 1.0, -2.5), k_(t, W_KIDS, L9), fov=52, t=t), ROOM, {}
def s18(t):   # but I'm a player: low angle, Milo leans back cool in the middle of the sleeping class
    o = []; room(o, t); classroom(o, t, lambda i: dict(kinds=(), sleep=True), skip=(2,))
    milo(o, 0, 1.2, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), nood=HAM)
    return o, cam((-0.6, 1.4, 5.7), (0.15, 2.1, 1.2), (0.5, 1.6, 5.2), (0.15, 2.15, 1.2), k_(t, L9, W_PLAYERS), fov=46, t=t), ROOM, {}
def s19(t):   # players don't sleep...: close, finger guns
    o = []; room(o, t); milo(o, 0, 0, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1, tilt=0.12), nood=GRIN)
    return o, close((0, 0), 4.2, 3.4, k_(t, W_PLAYERS, W_WE), t, h=2.25), ROOM, {}
def s20(t):   # ...we stay fresh: Milo flips the shades down over his eyes
    o = []; room(o, t); fl = t > W_WE + 0.25
    Hd, M, P = milo(o, 0, 0, t, SMUG, dict(aR=-2.6 + 0.5 * fl, eR=1.6, sR=0.3), nood=HAM, shades='shades' if fl else None)
    return o, close((0, 0), 3.6, 3.0, k_(t, W_WE, L10), t, h=2.25), ROOM, {'flash': .1 * pulse(t, W_WE + .25, .1)}
def s21(t):   # I drew big eyes on my shades: close, Milo draws with a marker; two big eyes appear on the black lenses
    o = []; room(o, t); P = dict(aR=-2.3, eR=1.7, sR=0.15); Hd, M, P2 = milo(o, 0, 0, t, SMUG, P, nood=HAMFLAT, shades='shades')
    k = k_(t, L10 + 0.25, W_WIDE - 0.1)
    for q, kk in ((-1, min(1, k * 2)), (1, max(0, k * 2 - 1))):
        if kk > 0: sph(o, Hd @ T(q * 0.15, 0.035, 0.365) @ S(0.075 * kk, 0.075 * kk, 0.004), WHITE, 0.5, shadow=False)
        if kk > 0.6: sph(o, Hd @ T(q * 0.15 + 0.01, 0.03, 0.37) @ S(0.035, 0.035, 0.004), INKD, 0.5, shadow=False)
    sc = math.sin(t * 36) * 0.05; marker(o, Hd @ T((-0.15 if k < 0.5 else 0.15) + sc, -0.1, 0.55) @ RZ(0.5) @ RX(-0.4), 0.9)
    return o, close((0, 0), 3.0, 2.6, k_(t, L10, W_WIDE), t, h=2.25, up=0.05), ROOM, {}
def s22(t):   # wide awake: Milo, big drawn eyes staring, leans back smooth, push in
    o = []; room(o, t); classroom(o, t, lambda i: dict(kinds=(), sleep=True), skip=(2,))
    milo(o, 0, 1.2, t, GRIN, dict(aL=-0.3, sL=0.5, aR=-0.3, sR=0.5, lean=-0.1), nood=HAMFLAT, shades='eyes')
    return o, cam((0.2, 2.5, 5.4), (0, 2.25, 1.2), (0.1, 2.4, 4.4), (0, 2.25, 1.2), k_(t, W_WIDE - .1, N1), fov=46, t=t), ROOM, {}
def s23(t):   # Noodle: "Bro is snoring."
    o = []; room(o, t); return ncu(o, t, N1, W_SNOR + .3, ROOM, flat=True)
def s24(t):   # ...snoring: Milo behind the fake eyes, head tipping, Zs, drool bubble
    o = []; room(o, t); Hd, M, P = milo(o, 0, 0, t, NEUTRAL, dict(nod=-0.12, tilt=0.15, aL=-0.1, aR=-0.1), nood=HAMFLAT, shades='eyes')
    zzz(o, pt(Hd, (0.4, 0.2, 0.2)), t, 0.8, 0); sph(o, Hd @ T(0.1, -0.2, 0.4) @ S(0.05 + 0.04 * abs(math.sin(t * 3))), C('#CFEFFF'), 0.9, 0.3, shadow=False)
    return o, close((0, 0), 3.6, 3.1, k_(t, W_SNOR, L12), t, h=2.2), ROOM, {}
def s25(t):   # then the whole class copied me: overhead, every kid with fake-eye shades
    o = []; room(o, t, board=False)
    classroom(o, t, lambda i: dict(kinds=(('eyes', pop_k(t, L12 + 0.05 * i, 0.15)),), face=GRIN, sleep=False))
    return o, cam((0, 7.2, 5.2), (0, 1.0, -2.5), (0, 6.4, 4.6), (0, 1.0, -2.5), k_(t, L12, W_THIRTY), fov=52, t=t), ROOM, {}
def s26(t):   # thirty kids with fake eyes: front row close, three kids with drawn-eye shades, snoring
    o = []; room(o, t)
    for i, (x, z) in enumerate(((-1.3, -0.6), (0.0, -0.6), (1.3, -0.6), (-1.95, -2.6), (-0.65, -2.6), (0.65, -2.6), (1.95, -2.6))):
        H = pupil(o, x, z, 30 + i, t, NEUTRAL, (('eyes', 1.0),), nod=-0.1, tilt=0.1 * ((i % 3) - 1)); zzz(o, (x + 0.35, 2.0, z + 0.6), t, 0.55, i)
    return o, cam((0, 2.4, 5.6), (0, 1.7, -1.2), (0, 2.3, 4.8), (0, 1.7, -1.2), k_(t, W_THIRTY, L13), fov=48, t=t), ROOM, {}
def s27(t):   # the mayor got mad: close, yelling, steam
    o = []; room(o, t); Hd, M, P = mayor(o, 0, 4.2, t, YELL, dict(bounce=0.08 * abs(math.sin(t * 14))), yaw=math.pi)
    for q in (-1, 1):
        for k in range(3): sph(o, Hd @ T(q * (0.5 + 0.1 * k), 0.4 + 0.25 * ((t * 2 + k / 3) % 1), 0) @ S(0.09 + 0.03 * k), SNOW, 0.1, 0.4, shadow=False)
    return o, close((0, 4.2), 4.4, 3.6, k_(t, L13, W_GRAB), t, h=2.75, yaw=math.pi, up=0.1, shake=0.03), ROOM, {}
def s28(t):   # ...and grabbed the giant marker: low angle, he raises a huge marker, ray burst
    o = []; room(o, t); up = k_(t, W_GRAB, W_GRAB + .35)
    mayor(o, 0, 4.0, t, GRIN, dict(aR=-0.5 - 2.4 * up, eR=0.1, sR=0.2), yaw=math.pi, mk=1.0, mks=3.0)
    rayburst(o, (0, 4.2, 3.6), t, W_GRAB + .35, YEL, 1.6, 0.4)
    return o, cam((0.5, 0.9, -0.2), (0, 3.0, 4.0), (0.3, 1.0, 0.4), (0, 3.2, 4.0), k_(t, W_GRAB, L14), fov=56, t=t, shake=0.05 * pulse(t, W_GRAB + .35, .3)), ROOM, {}
def s29(t):   # he pulled off my shades: the mayor yanks the drawn-eye shades off sleeping Milo, they fly away
    o = []; room(o, t); yk = X('off', L14); gone = t > yk
    Hd, M, P = milo(o, -0.9, 0, t, VSHOCK if t > yk + 0.25 else NEUTRAL, dict(lean=0.15 * pulse(t, yk, .3)), yaw=0.4, nood=HAMSHOUT if gone else HAMFLAT, shades=None if gone else 'eyes', sleep=t < yk + 0.25)
    mayor(o, 1.1, 0.2, t, GRIN, dict(aR=-1.6 + 1.2 * k_(t, yk, yk + .3), eR=0.2, aL=-0.4), yaw=-0.5, mk=1.0, mks=1.6)
    if gone:
        d = t - yk; doodle(o, T(-0.6 + 1.5 * d, 2.4 + 2.0 * d - 3 * d * d, 0.4 + 1.0 * d) @ RZ(d * 9) @ T(0, -0.035, -0.356), 'eyes', 1.0)
    return o, cam((0.1, 2.6, 5.8), (0, 2.1, 0), (0.1, 2.5, 5.2), (0, 2.1, 0), k_(t, L14, W_DREW14), fov=44, t=t, shake=0.04 * pulse(t, yk, .3)), ROOM, {}
def s30(t):   # ...and drew a unicorn on my face: close, the giant marker scribbles, a unicorn horn + rainbows appear
    o = []; room(o, t); k = k_(t, W_DREW14, X('face.', W_UNI) - .1)
    Hd, M, P = milo(o, 0, 0, t, CRY if k >= 1 else VSHOCK, nood=HAMSHOUT, uni=k)
    sc = math.sin(t * 30) * 0.12
    if k < 1: marker(o, Hd @ T(0.3 + sc, 0.1 + 0.1 * math.cos(t * 30), 0.9) @ RZ(0.7) @ RX(-0.5), 2.0)
    rayburst(o, pt(Hd, (0, 0.25, 0.4)), t, X('face.', W_UNI) - .1, PINKH, 0.8)
    return o, close((0, 0), 3.2, 2.7, k_(t, W_DREW14, L15), t, h=2.25, up=0.05), ROOM, {}
def s31(t):   # he drew on everybody: the mayor sprints between the desks with the giant marker, speed lines
    o = []; room(o, t, board=False); x = 4 - 7 * k_(t, L15, W_STA + .1)
    classroom(o, t, lambda i: dict(kinds=((DOOD[i % 10], 1.0),) if SPOTS[i][0] > x else (), sleep=False, face=VSHOCK), seed=0)
    mayor(o, x, -1.6, t, GRIN, {**walk(t, 12, 0.6), 'aR': -2.0}, yaw=-math.pi / 2, mk=1.0, mks=2.2); speed(o, (x, 2.0, -1.6), t, 12, 1.6, -1.0)
    return o, cam((0, 3.4, 5.6), (0, 1.6, -1.8), (0, 3.2, 5.0), (0, 1.6, -1.8), k_(t, L15, W_STA), fov=50, t=t), ROOM, {}
def s32(t):   # mustaches, kittens, pizza: the class, doodles pop on faces on each word
    o = []; room(o, t)
    sets = [('stache', W_STA), ('cat', W_KIT), ('pizza', W_PIZ)]
    classroom(o, t, lambda i: dict(kinds=((sets[i % 3][0], pop_k(t, sets[i % 3][1], 0.15)),), face=[VSHOCK, CRY, WINCE][i % 3], sleep=False))
    for tt_ in (W_STA, W_KIT, W_PIZ): rayburst(o, (0, 2.6, 0.5), t, tt_, YEL, 1.3, 0.2)
    return o, cam((0, 2.8, 4.8), (0, 1.6, -2), (0, 2.6, 4.2), (0, 1.6, -2), k_(t, W_STA, L16), fov=50, t=t, shake=0.03 * (pulse(t, W_STA) + pulse(t, W_KIT) + pulse(t, W_PIZ))), ROOM, {}
def s33(t):   # he even drew a mustache on the school: outside, the mayor in front of the school with the marker raised high
    o = []; bright_town(o); school(o, 0.0)
    mayor(o, 0.6, -4.8, t, GRIN, dict(aR=-2.9, eR=0.1, sR=0.2, bounce=0.1 * abs(math.sin(t * 8))), yaw=math.pi, mk=1.0, mks=3.0)
    return o, cam((0.8, 1.2, 4.0), (0, 3.6, -8), (0.6, 1.4, 3.0), (0, 4.0, -8), k_(t, L16, W_MUS16), fov=52, t=t), DAY, {}
def s34(t):   # ...mustache on the school: wide, a giant mustache pops on the school front, shake, flash
    o = []; bright_town(o); school(o, pop_k(t, W_MUS16 + .05, 0.25))
    crowd(o, grid(6, 2, 1.7, 1.5, z0=2.0, seed=3), t, face=VSHOCK, yaw=math.pi)
    return o, cam((0, 3.0, 10.0), (0, 3.8, -8), (0, 2.8, 9.0), (0, 3.9, -8), k_(t, W_MUS16, HEL), fov=52, t=t, shake=0.08 * pulse(t, W_MUS16 + .05, .4)), DAY, {'flash': .3 * pulse(t, W_MUS16 + .05, .15)}
def s35(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; room(o, t); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L17), fov=44, t=t, sway=0), DIM, HELLY
def s36(t):   # now I was a unicorn: close, Milo crying with the unicorn on his face, a single tear
    o = []; room(o, t); Hd, M, P = milo(o, 0, 0, t, CRY, dict(nod=0.1), nood=SAD if False else HAMFLAT, uni=1.0)
    y = (t * 0.8) % 1; sph(o, Hd @ T(-0.15, -0.05 - 0.3 * y, 0.37) @ S(0.03, 0.045, 0.02), C('#8FD8FF'), 0.9, 0.3, shadow=False)
    return o, close((0, 0), 3.4, 3.0, k_(t, L17, L18), t, h=2.25), DIM, {'sat': 0.75}
def s37(t):   # then Noodle climbed onto my desk: Noodle hops up from the chair to the desk top
    o = []; room(o, t); desk(o, 0, 0); k = eout((t - L18 - 0.3) / 0.6); y = 0.55 + 0.25 * k + 0.4 * math.sin(math.pi * k)
    noodle(o, T(0.2 * (1 - k), y, 0.3 + 0.3 * k) @ S(0.8), {'face': DETER if False else HAM, 'arms': 0.9 * (1 - k)}, t=t)
    return o, cam((0.6, 1.6, 3.0), (0, 1.0, 0.5), (0.5, 1.5, 2.6), (0, 1.05, 0.5), k_(t, L18, N2), fov=46, t=t), ROOM, {}
def s38(t):   # Noodle: "Bro. Talk about taxes."
    o = []; room(o, t); return ncu(o, t, N2, W_TAX2 + .5, ROOM, flat=True)
def taxbook(o, M):
    box(o, M, 0.5, 0.07, 0.38, C('#2E7D46'), 0.03, 0.4); box(o, M @ T(0, 0.075, 0), 0.4, 0.01, 0.3, GOLD, 0.01, 0.6, 0.2, shadow=False)
    box(o, M @ T(0, 0.0, 0.0), 0.47, 0.06, 0.4, WHITE, 0.02, 0.2)
def s39(t):   # ...about taxes: Noodle on the desk pats the mayor's fat tax book, Milo (unicorn) leans in, sly smile
    o = []; room(o, t); desk(o, 0.6, -0.6); taxbook(o, T(0.6, 0.85, 0.05))
    noodle(o, T(1.05, 0.78, 0.0) @ S(0.75), {'face': HAMSHOUT if talking(t, N2, W_TAX2 + .5, 3.0) else HAMFLAT, 'arms': 0.8}, t=t)
    milo(o, -0.6, 0.6, t, SMUG if t > W_TAX2 + .3 else SIDEEYE, dict(lean=0.15), yaw=0.5, nood=None, uni=1.0)
    return o, cam((0.6, 2.2, 4.4), (0.2, 1.4, 0), (0.5, 2.1, 3.8), (0.2, 1.4, 0), k_(t, W_TAX2 - .2, L20), fov=44, t=t), ROOM, {}
def s40(t):   # so I read his tax speech...: Milo at the blackboard reads from the book, the mayor sits in the front row listening
    o = []; room(o, t); P = dict(aL=-1.4, eL=0.6, aR=-1.4, eR=0.6, sL=-0.1, sR=-0.1)
    Hd, M, P2 = milo(o, 0.4, 4.2, t, SMUG, P, yaw=math.pi, nood=HAMFLAT, uni=1.0); taxbook(o, pt(M, (0, 1.45, 0.55)) and T(*pt(M, (0, 1.45, 0.55))) @ RY(math.pi) @ RX(-0.9) @ S(0.7))
    mayor(o, -1.5, 1.6, t, SMUG, dict(nod=-0.05), y=SEATY); desk(o, -1.5, 1.6)
    for i, x in enumerate((1.2, 2.8)): mini(o, x, 1.6, i, t, nod=-0.1, y=SEATY); desk(o, x, 1.6)
    return o, cam((0.2, 2.6, -1.4), (0.0, 2.1, 3.5), (0.2, 2.5, -0.6), (0.0, 2.1, 3.5), k_(t, L20, W_VERY), fov=46, t=t), ROOM, {}
def s41(t):   # ...very slowly: close on Milo reading slowly, one eyebrow up, Noodle yawns on his shoulder
    o = []; room(o, t); P = dict(aL=-1.4, eL=0.6, aR=-1.4, eR=0.6, sL=-0.1, sR=-0.1)
    Hd, M, P2 = milo(o, 0, 0, t, SIDEEYE, P, nood=HAMFLAT, uni=1.0); taxbook(o, T(*pt(M, (0, 1.45, 0.55))) @ RX(0.9) @ S(0.7))
    return o, close((0, 0), 3.4, 2.9, k_(t, W_VERY, L21), t, h=2.2), ROOM, {}
def s42(t):   # the mayor yawned...: close, a huge yawn, arms stretch
    o = []; room(o, t); y = k_(t, L21 + .1, L21 + .4)
    mayor(o, 0, 0, t, SHOCK if y > 0.3 else SMUG, dict(aL=-2.8 * y, aR=-2.8 * y, sL=0.4 * y, sR=0.4 * y), y=SEATY); desk(o, 0, 0, C('#8B5A2B'))
    return o, close((0, 0), 4.2, 3.6, k_(t, L21, W_AND21), t, h=2.25, up=0.05), ROOM, {}
def s43(t):   # ...and fell asleep on his own desk: his head drops onto the desk, Zs
    o = []; room(o, t); d = k_(t, W_AND21 + .1, W_AND21 + .45)
    Hd, M, P = mayor(o, 0, 0, t, NEUTRAL, dict(lean=0.55 * d, nod=-0.4 * d), y=SEATY, sleep=d > 0.5); desk(o, 0, 0, C('#8B5A2B')); taxbook(o, T(0.7, 0.85, 0.7))
    if d >= 1: zzz(o, (0.5, 1.6, 0.8), t, 0.8, 4)
    return o, cam((1.2, 2.3, 4.2), (0, 1.3, 0.3), (1.0, 2.2, 3.6), (0, 1.3, 0.3), k_(t, W_AND21, L22), fov=44, t=t, shake=0.04 * pulse(t, W_AND21 + .45, .3)), ROOM, {}
def s44(t):   # thirty kids grabbed thirty markers: the class stands up at once, every kid raises a marker
    o = []; room(o, t, board=False); up = k_(t, L22 + .1, L22 + .4)
    for i, (x, z) in enumerate(SPOTS):
        j = 0.5 * up + 0.06 * abs(math.sin(t * 7 + i)); mini(o, x, z, i, t, face=GRIN if i % 2 else SMUG, arms=0.0, jump=j - 0.5 + 0.5 * up * 0, y=SEATY + 0.5 * up)
        desk(o, x, z); marker(o, T(x + 0.62, 1.95 * up + 0.9 * (1 - up) + 0.5 * up, z + 0.2) @ RZ(-0.2), 1.3, C(_kit._SH[i % 10]))
    return o, cam((0, 3.6, 5.2), (0, 1.6, -2.0), (0, 3.4, 4.6), (0, 1.7, -2.0), k_(t, L22, L23), fov=50, t=t), ROOM, {}
def mayor_desk_sleep(o, t, kinds=()):
    Hd, M, P = mayor(o, 0, 0, t, NEUTRAL, dict(lean=0.55, nod=-0.4), y=SEATY, sleep=True, kinds=kinds); desk(o, 0, 0, C('#8B5A2B'))
    return Hd
def s45(t):   # the bunny drew a carrot on his nose: the bunny stands on the desk next to the sleeping mayor and draws
    o = []; room(o, t); Hd = mayor_desk_sleep(o, t, (('clown', 1.0), ('carrot', pop_k(t, W_CARROT, 0.2))))
    bunny(o, T(0.75, 0.78, 0.75) @ RY(-0.6) @ S(1.1), t, face=GRIN, arm=1.0)
    if t < W_CARROT + .2: marker(o, T(0.45 + 0.04 * math.sin(t * 40), 1.35, 0.95) @ RZ(0.9), 0.8, BALL)
    zzz(o, (0.5, 1.7, 0.8), t, 0.6, 4)
    return o, cam((0.6, 1.9, 3.2), (0.1, 1.3, 0.5), (0.5, 1.8, 2.7), (0.1, 1.3, 0.5), k_(t, L23, PAT), fov=46, t=t), ROOM, {}
def s46(t):   # PATRYK!: the bunny screams, the class around jumps
    o = []; room(o, t); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.5, seed=6), t, face=VSHOCK, jump=0.15 * abs(math.sin(t * 9)))
    bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
DONE = (('clown', 1.0), ('carrot', 1.0))
def s47(t):   # the mayor woke up as a clown...: he jerks up from the desk, kids with markers all around grin
    o = []; room(o, t); u = k_(t, L24 + .15, L24 + .4)
    mayor(o, 0, 0, t, VSHOCK if u > 0.5 else NEUTRAL, dict(lean=0.55 * (1 - u), nod=-0.4 * (1 - u)), y=SEATY, sleep=u < 0.5, kinds=DONE); desk(o, 0, 0, C('#8B5A2B'))
    for i, (x, z) in enumerate(((-1.8, -0.8), (-1.2, -1.9), (1.7, -1.0), (0.6, -2.0), (-0.2, -2.3))): mini(o, x, z, 40 + i, t, face=GRIN, arms=0.6)
    return o, cam((0.3, 2.3, 4.6), (0, 1.6, 0), (0.2, 2.2, 4.0), (0, 1.7, 0), k_(t, L24, W_CLOWN), fov=46, t=t, shake=0.04 * pulse(t, L24 + .3, .3)), ROOM, {}
def s48(t):   # ...a pirate and a princess: close on the mayor's face, eyepatch pops, then a crown
    o = []; room(o, t)
    Hd, M, P = mayor(o, 0, 0, t, VSHOCK if t < W_PRIN else SHOCK, y=SEATY, kinds=DONE + (('pirate', pop_k(t, W_PIR, .18)), ('crown', pop_k(t, W_PRIN, .18))))
    for tt_ in (W_PIR, W_PRIN): rayburst(o, pt(Hd, (0, 0.1, 0.5)), t, tt_, YEL, 0.9, 0.2)
    return o, close((0, 0), 3.6, 3.1, k_(t, W_CLOWN, L25), t, h=2.3, up=0.05), ROOM, {'flash': .1 * (pulse(t, W_PIR, .1) + pulse(t, W_PRIN, .1))}
def s49(t):   # the whole class laughed: kids around the doodled mayor laugh and jump
    o = []; room(o, t); mayor(o, 0, 0.6, t, SAD, kinds=DONE + (('pirate', 1.0), ('crown', 1.0)))
    crowd(o, grid(6, 3, 1.6, 1.5, z0=-0.8, seed=5), t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=1.0 * (i % 2), jump=0.2 * abs(math.sin(t * 9 + i))))
    return o, cam((0, 3.0, 5.8), (0, 2.0, -0.8), (0, 2.8, 5.2), (0, 2.0, -0.8), k_(t, L25, W_EVEN), fov=48, t=t), ROOM, {}
def s50(t):   # and even the potato sang: Papa Frita steps up in front of the blackboard
    o = []; room(o, t); potato(o, T(0, 0, 3.6) @ RY(math.pi), t, .4)
    for i, (x, z) in enumerate(SPOTS[:5]): mini(o, x, z + 1.0, i, t, face=GRIN, arms=1.0)
    return o, cam((0, 2.0, -2.6), (0, 1.9, 3.6), (0, 2.0, -1.6), (0, 2.0, 3.6), k_(t, W_EVEN, PAPA), fov=46, t=t), ROOM, {}
def party(o, t):
    room(o, t); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); milo(o, -1.9, .9, t, GRIN, dance(t), nood=HAMSHOUT, narms=1., uni=1.0)
    Hd, M, P = mayor(o, 1.9, .9, t, GRIN, dance(t, 1.5), kinds=DONE + (('pirate', 1.0), ('crown', 1.0)))
    crowd(o, grid(7, 3, 1.5, 1.4, z0=-2.4, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
def s51(t):
    o = []; party(o, t); return o, cam((-.6, 2.5, 5.9), (0, 2.0, -.6), (.6, 2.5, 5.3), (0, 2.1, -.6), k_(t, PAPA, PAPA + 1.5), fov=54, t=t), ROOM, {}
def s52(t):
    o = []; party(o, t); return o, cam((0, 7.5, 5.6), (0, 1.4, -1.6), (0, 6.2, 5.2), (0, 1.6, -1.6), k_(t, PAPA + 1.5, N3), fov=52, t=t), ROOM, {}
def s53(t):   # Noodle: "Bro. You're still a unicorn."
    o = []; room(o, t); return ncu(o, t, N3, W_STILL + .3, ROOM, flat=True)
def s54(t):   # ...still a unicorn: Milo close, sad, Noodle on his shoulder still talking
    o = []; room(o, t); milo(o, 0, 0, t, SAD, nood=HAMSHOUT if talking(t, N3, X('unicorn.', W_STILL) + .4, 3.0) else HAMFLAT, narms=0.6, uni=1.0)
    return o, close((0.2, 0), 3.8, 3.3, k_(t, W_STILL - .2, L27), t, h=2.3), ROOM, {}
def s55(t):   # so now I sleep with my eyes open. because...: Milo at his desk, eyes wide open, twitching, unicorn face, the class asleep
    o = []; room(o, t); classroom(o, t, lambda i: dict(sleep=True), skip=(2,))
    Hd, M, P = milo(o, 0, 1.0, t, VSHOCK, dict(tilt=0.04 * math.sin(t * 25)), nood=None, uni=1.0, y=SEATY + 0.22); desk(o, 0, 1.0)
    return o, cam((0.2, 2.4, 5.2), (0, 1.95, 1.0), (0.15, 2.3, 4.4), (0, 1.95, 1.0), k_(t, L27, W_BEC), fov=46, t=t), ROOM, {'sat': 0.9}
def s56(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_DRAW - .12, s02), (L2 - .1, s03), (L3 - .1, s04), (W_SHE3 - .08, s05), (L4 - .08, s06), (W_NOW4 - .08, s07), (L5 - .08, s08), (W_GL - .08, s09),
        (L6 - .08, s10), (W_BALL - .1, s11), (HU - .08, s12), (HU + 1.3, s13), (L7 - .1, s14), (W_HE7 - .08, s15), (L8 - .08, s16), (W_KIDS - .08, s17),
        (L9 - .1, s18), (W_PLAYERS - .08, s19), (W_WE - .1, s20), (L10 - .08, s21), (W_WIDE - .1, s22), (N1 - .1, s23), (W_SNOR - .05, s24), (L12 - .1, s25),
        (W_THIRTY - .08, s26), (L13 - .08, s27), (W_GRAB - .08, s28), (L14 - .08, s29), (W_DREW14 - .08, s30), (L15 - .08, s31), (W_STA - .1, s32), (L16 - .08, s33),
        (W_MUS16 - .08, s34), (HEL - .1, s35), (L17 - .1, s36), (L18 - .08, s37), (N2 - .1, s38), (W_TAX2 - .1, s39), (L20 - .08, s40), (W_VERY - .1, s41),
        (L21 - .08, s42), (W_AND21 - .08, s43), (L22 - .08, s44), (L23 - .08, s45), (PAT - .08, s46), (L24 - .1, s47), (W_CLOWN - .1, s48), (L25 - .08, s49),
        (W_EVEN - .1, s50), (PAPA - .08, s51), (PAPA + 1.5, s52), (N3 - .1, s53), (W_STILL - .1, s54), (L27 - .08, s55), (W_BEC - .1, s56)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['FALL ASLEEP', '= GET DRAWN ON']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['face.'], ['off.'], ['mustache.'], ['cat.'], ['glasses.'], ['face.'], ['taxes.'], ['flies.'], ['fresh.'], ['awake.'], ['snoring.'], ['eyes.'],
               ['marker.'], ['unicorn'], ['pizza.'], ['school.'], ['desk.'], ['markers.'], ['nose.'], ['princess.'], ['sang.'], ['open.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 36
