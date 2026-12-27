"""Episode 37 (the big line in front of the supermarket): in this town, if you cut in line, you go to the back of every line forever.
ep022/ep036 model: frame 1 = Milo's big face + a long line of townsfolk behind him + HOOK; FIRST_HIT 0.3 s: the kid right behind Milo steps
into the line and a giant golden hook yanks him away to the back. Montage: Grandma cut once in 1990 and still waits for her bread (cobwebs);
the baker cut at the post office and lives in line in a tent; the mailman is always last, never gets mail; Dan cut at the gym and dribbles
while he waits ({huss}). The supermarket gives free ice cream to the first one in line; the line started at midnight and goes around the
block. Milo (player skin) glides past everybody to the front ("Smooth."), Noodle: "Bro. Everybody saw that." Zap! the hook yanks him to the
back: behind the bus stop, the river, the mountains, around the whole world, until the back touches the front ({helly}). Noodle: "Bro. The
back is the front." Milo is first and grabs the ice cream; the whole town cuts to get to the back, the line spins around the world like a
hula hoop, the dizzy bunny calls for help ({patryk}); when it stops the first one is Grandma (36 years of waiting), she gets all the ice
cream, the potato sings ({papa_fritas}). Noodle: "Bro. You're last again." Milo waits at the back of every line, because... -> line 1.
No villain, no mayor, the hero wins by a loophole and loses it again, Grandma wins."""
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
PINKH = C('#FF5FB0'); STEEL = C('#C9CED8'); WATER = C('#3FA9F5'); ROCK = C('#8C8F9C'); WEB = C('#F4F4F8')
CREAMS = [C('#FFB6D9'), C('#FFF1C2'), C('#8FE0B8'), C('#7A4A2A'), C('#BFD9FF')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
STYLE['kidb'] = dict(stripe=C('#FFFFFF'))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#A8B8FF', 2.3), sky=hexc('#4A62B0', 1.0), top=hexc('#22306A', 1.0), fog=hexc('#33447E', 1.0), fogn=30, fogf=110)
SPACE = dict(ENV_DAY, sunc=hexc('#FFF4E0', 2.4), sky=hexc('#1E2A66', 1.0), top=hexc('#0B1030', 1.0), fog=hexc('#1E2A66', 1.0), fogn=200, fogf=400, gnd=hexc('#1E2A66', 0.6))
FIRST_HIT = 0.3

# ---------- word times
L1 = X('In'); W_BACK1 = X('back'); L2 = X('And'); W_FAR = X('far.'); L3 = X('Grandma'); W_SHE3 = X("She's"); L4 = X('The', W_SHE3); W_NOW4 = X('Now', L4)
L5 = X('The', W_NOW4); W_HES = X("He's"); L6 = X('And', W_HES); W_HE6 = X('He', L6); HU = X('Huss!'); L7 = X('Today'); W_FREE = X('free', L7)
W_FIRST7 = X('first', L7); L8 = X('The', W_FIRST7); W_IT8 = X('It', L8); L9 = X('But', W_IT8); W_WAIT9 = X('wait...'); W_WE9 = X('we', W_WAIT9)
L10 = X('I', W_WE9); W_SMOOTH = X('Smooth.'); N1 = X('Bro.', W_SMOOTH); W_SAW = X('saw', N1); ZAP = X('Zap!'); W_YANK = X('yanked')
L13 = X('Behind'); W_RIVER = X('river,'); W_MOUNT = X('mountains.'); L14 = X('The', W_MOUNT); W_UNTIL = X('until', L14); HEL = X('What')
N2 = X('Bro.', HEL); W_IS = X('is', N2); L16 = X('So', W_IS); W_GRAB = X('grabbed', L16); L17 = X('Then', W_GRAB); W_CUT17 = X('cut', L17)
L18 = X('Everybody', W_CUT17); W_THE18 = X('The', L18); W_LIKE = X('like', W_THE18); L19 = X('The', W_LIKE); PAT = X('Patryk!'); L20 = X('When', PAT)
W_FIRST20 = X('first', L20); W_GRANNY = X('Grandma.', L20); L21 = X('Thirty-six'); W_SHE21 = X('She', L21); W_POT = X('potato', L21); PAPA = X('Papa')
N3 = X('Bro.', PAPA); W_LAST = X('last', N3); L23 = X('So', W_LAST); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple((M @ np.array([v[0], v[1], v[2], 1.0]))[:3])

def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, R=None, cone_k=0.0):
    M = T(x, y, z) @ RY(yaw) @ (R if R is not None else np.eye(4, dtype='f4')); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    if cone_k > 0: icecream(o, M @ T(-0.62, 1.55, 0.55) @ S(0.9 * cone_k))
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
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
def speed(o, p, t, n=10, L=1.6, dirz=1.0, seed=3, w=1.4, axis='z'):
    r = random.Random(seed)
    for i in range(n):
        y = p[1] + r.uniform(-w * 0.6, w * 0.8); s2 = r.uniform(-0.6, 0.6); u = (t * 3 + r.random()) % 1
        if axis == 'z': box(o, T(p[0] + s2, y, p[2] - dirz * (0.8 + u * 2.4)), 0.012, 0.012, L * 0.3, SNOW, 0.01, 0.3, 1.6, shadow=False)
        else: box(o, T(p[0] - dirz * (0.8 + u * 2.4), y, p[2] + s2), L * 0.3, 0.012, 0.012, SNOW, 0.01, 0.3, 1.6, shadow=False)
def stars(o, p, t, n=6, s=1.0):
    for i in range(n):
        a = t * 3 + i * 6.28 / n; box(o, T(p[0] + math.cos(a) * 0.45 * s, p[1] + 0.15 * math.sin(t * 5 + i), p[2] + math.sin(a) * 0.3 * s) @ RZ(a), 0.05 * s, 0.05 * s, 0.02, YEL, 0.02, 0.4, 1.2, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- props
def hook(o, p, s=1.0, top=14.0):
    """giant golden show hook; p = inside of the crook (where a collar sits). The crook opens towards +x."""
    x, y, z = p; R = 0.42 * s
    cyl(o, T(x - R, (y + top) / 2, z) @ S(0.075 * s, (top - y) / 2, 0.075 * s), GOLD, 0.9)
    arc(o, T(x, y, z) @ RZ(math.pi) @ S(s * 1.7, s * 1.7, s * 1.2), R / 1.7, GOLD, 11)
    sph(o, T(x + R, y + 0.08 * s, z) @ S(0.1 * s), RED, 0.8)
def icecream(o, M, scoops=3):
    cone(o, M @ RX(math.pi) @ S(0.17, 0.42, 0.17), C('#E0A456'), 0.3)
    for k in range(scoops): sph(o, M @ T(0.02 * (k % 2), 0.08 + 0.22 * k, 0) @ S(0.2 - 0.015 * k), CREAMS[k % 5], 0.5)
    sph(o, M @ T(0, 0.12 + 0.22 * scoops, 0) @ S(0.06), RED, 0.8)
def cobweb(o, Hd, k=1.0):
    if k <= 0: return
    for i in range(6): box(o, Hd @ T(0.12 * math.cos(i), 0.36, 0.1 * math.sin(i)) @ RY(i * 0.52) @ S(k), 0.42, 0.006, 0.006, WEB, 0.004, 0.3, shadow=False)
    for r in (0.15, 0.3): ring(o, Hd @ T(0, 0.37, 0) @ RX(math.pi / 2) @ S(k), r, WEB, 0.006)
    sph(o, Hd @ T(0.25, 0.4, 0.1) @ S(0.05 * k), INK, 0.4)
def ticket(o, M):
    box(o, M, 0.1, 0.06, 0.004, C('#FFE07A'), 0.005, 0.3); box(o, M @ T(0, 0, 0.006), 0.05, 0.03, 0.003, RED, 0.003, 0.3, shadow=False)
def stand(o, x, z, kind, col, yaw=0.0):
    """a little booth with an awning and a sign icon: bread / mail / ball. Faces +z."""
    M = T(x, 0, z) @ RY(yaw)
    box(o, M @ T(0, 1.4, -0.6), 1.6, 1.4, 0.6, col, 0.06, 0.2); box(o, M @ T(0, 0.55, 0.15), 1.6, 0.55, 0.25, C('#FFFFFF'), 0.05, 0.3)
    for i in range(6): box(o, M @ T(-1.35 + 0.54 * i, 2.75, 0.35) @ RX(0.45), 0.27, 0.03, 0.5, RED if i % 2 else C('#FFFFFF'), 0.02, 0.3)
    box(o, M @ T(0, 3.35, 0.0), 0.9, 0.45, 0.06, C('#FFFFFF'), 0.04, 0.3)
    S_ = M @ T(0, 3.35, 0.08)
    if kind == 'bread':
        sph(o, S_ @ S(0.45, 0.22, 0.12), C('#D9963A'), 0.4)
        for q in (-1, 0, 1): box(o, S_ @ T(q * 0.18, 0.15, 0.08) @ RZ(0.5), 0.03, 0.08, 0.02, C('#A86A22'), 0.01, 0.3, shadow=False)
        for q in (-1, 1): sph(o, M @ T(q * 0.6, 1.22, 0.25) @ S(0.3, 0.14, 0.16), C('#D9963A'), 0.4)
    elif kind == 'mail':
        box(o, S_, 0.42, 0.27, 0.04, C('#F4F4F4'), 0.02, 0.3)
        for q in (-1, 1): box(o, S_ @ T(q * 0.2, 0.08, 0.045) @ RZ(q * 0.55), 0.24, 0.02, 0.01, INK, 0.005, 0.3, shadow=False)
        box(o, M @ T(1.2, 0.7, 0.4), 0.3, 0.7, 0.3, C('#2E5EC8'), 0.08, 0.4)
    elif kind == 'ball':
        ballp(o, pt(S_, (0, 0, 0.1)), 0.34)
def storefront(o, z=-3.0, t=0.0, open_=0.0, sign=True):
    """the supermarket, camera looks at it from +z; a giant ice cream cone on the roof"""
    box(o, T(0, 3.0, z - 1.5), 5.0, 3.0, 1.5, C('#8FD3F5'), 0.06, 0.2)
    box(o, T(0, 6.15, z - 1.5), 5.2, 0.15, 1.7, C('#FFFFFF'), 0.05, 0.2)
    for i in range(8): box(o, T(-4.4 + 1.26 * i, 4.2, z + 0.25) @ RX(0.5), 0.63, 0.04, 0.6, RED if i % 2 else C('#FFFFFF'), 0.02, 0.3)
    box(o, T(0, 5.3, z + 0.02), 2.4, 0.45, 0.05, C('#E23B6A'), 0.03, 0.4)
    for i in range(5): icecream(o, T(-1.6 + 0.8 * i, 5.05, z + 0.12) @ S(0.55))
    if sign: icecream(o, T(0, 7.6, z - 1.5) @ S(3.2) @ RY(t * 0.6))
    for q in (-1, 1):
        box(o, T(q * 3.0, 2.0, z + 0.02), 1.3, 1.2, 0.04, C('#C8ECFF'), 0.02, 0.9, 0.35)
        for j in range(3): icecream(o, T(q * 3.0 + (j - 1) * 0.7, 1.1, z + 0.15) @ S(0.8))
    for s in (-1, 1): box(o, T(s * (0.55 + 0.5 * open_), 1.5, z + 0.03), 0.5, 1.5, 0.04, C('#9FD8FF'), 0.02, 0.9, 0.3)
def cart(o, x, z, t, glow=1.0, scoops=3):
    """the free ice cream stand next to the door"""
    box(o, T(x, 0.75, z), 0.9, 0.45, 0.5, C('#FFFFFF'), 0.08, 0.4); box(o, T(x, 1.22, z), 0.92, 0.04, 0.52, C('#FF8FC8'), 0.03, 0.4)
    for q in (-1, 1): cyl(o, T(x + q * 0.6, 0.2, z + 0.3) @ RX(math.pi / 2) @ S(0.2, 0.06, 0.2), INK, 0.3)
    cyl(o, T(x, 2.0, z) @ S(0.03, 0.8, 0.03), STEEL, 0.6); cone(o, T(x, 2.85, z) @ S(1.0, 0.35, 1.0), C('#FF8FC8'), 0.3)
    icecream(o, T(x, 1.55, z + 0.1) @ S(1.3), scoops)
    if glow > 0: stars(o, (x, 2.2, z + 0.4), t, 6, 1.2)
def spot1(o, x, z, t, glow=1.0):
    """a golden 'first in line' spot on the ground"""
    cyl(o, T(x, 0.06, z) @ S(0.55, 0.03, 0.55), GOLD, 0.9, 0.4 + 0.4 * glow)
    for i in range(5):
        a = i * 1.2566 + math.pi / 2; box(o, T(x + 0.28 * math.cos(a), 0.1, z - 0.28 * math.sin(a)) @ RY(-a), 0.14, 0.012, 0.04, C('#FFFFFF'), 0.01, 0.3, 0.8, shadow=False)
    box(o, T(x - 1.0, 0.5, z), 0.04, 0.5, 0.04, GOLD, 0.02, 0.9); box(o, T(x + 1.0, 0.5, z), 0.04, 0.5, 0.04, GOLD, 0.02, 0.9)
    box(o, T(x, 0.85, z), 1.0, 0.03, 0.03, C('#C0392B'), 0.02, 0.4)
def bulb(o, p, k=1.0):
    if k <= 0: return
    sph(o, T(*p) @ S(0.25 * k, 0.3 * k, 0.25 * k), C('#FFF1A8'), 0.9, 2.2, shadow=False); cyl(o, T(p[0], p[1] - 0.33 * k, p[2]) @ S(0.11 * k, 0.08 * k, 0.11 * k), STEEL, 0.9)

# ---------- the line
LZ0 = 2.0
def line_spots(n, z0=LZ0, dz=1.0, x0=0.4, seed=0):
    r = random.Random(seed)
    return [(x0 + 0.35 * math.sin(i * 1.3 + seed) + r.uniform(-0.1, 0.1), z0 + i * dz) for i in range(n)]
def queue(o, t, spots, face=HAPPY, fn=None, yaw=math.pi, seed=0, skip=()):
    for i, (x, z) in enumerate(spots):
        if i in skip: continue
        d = dict(face=face, yaw=yaw)
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t, **d)
def street(o, t, store=True, near=6, depth=2):
    bright_town(o, depth=depth, near=near)
    if store: storefront(o, -3.0, t); cart(o, 2.6, -1.4, t)
def yank_k(t, t0, dur=0.7): return 0.0 if t < t0 else eout((t - t0) / dur)

KID = (-1.15, 4.3)
def first_kid(o, t, t0):
    """the kid right behind Milo steps sideways into the line; at t0 a giant hook drops and yanks him away (up and back)"""
    k = yank_k(t, t0 + 0.08, 0.7); x = KID[0] + 0.75 * k_(t, -0.3, t0) ; y = 3.0 * k; z = KID[1] + 9 * k
    hy = 3.15 + y if t >= t0 else 3.15 + 8 * (1 - eout((t + 0.05) / (t0 + 0.05)))
    Hd, M, P = body(o, 'kidb', x, z, t, YELL if t > t0 else SMUG, dict(aL=-2.6 * min(1, 2 * k + (t > t0)), aR=-2.6 * min(1, 2 * k + (t > t0)), lL=0.5 * k, lR=-0.5 * k, sL=0.3, sR=0.3) if t > t0 else walk(t, 9, 0.5), yaw=math.pi + 0.3)
    hook(o, (x + 0.05, hy, z - 0.12), 1.0)
    rayburst(o, (x, 3.0, z), t, t0, YEL, 0.8, 0.25)
    if t > t0 + 0.1: speed(o, (x, 2.0 + y, z), t, 10, 1.6, 1.0, 5)
    return Hd

# ================= shots
def s01(t):   # FRAME 1: Milo's big face; a long line of townsfolk behind him; the kid behind him cuts in -> a giant hook yanks him away at 0.3 s
    o = []; street(o, t, store=False); sp = [(-1.25 + 0.06 * i + 0.25 * math.sin(i * 1.3), 3.6 + 0.85 * i) for i in range(34)]
    queue(o, t, sp, face=GRIN, fn=lambda i, x, z: dict(face=VSHOCK if t > FIRST_HIT + 0.1 and i < 10 else [GRIN, HAPPY, SIDEEYE][i % 3], yaw=math.pi + 0.35))
    crowd(o, [(x + 2.6, z + 1.0) for x, z in sp[3:20:2]], t, lambda i, x, z: dict(face=[SIDEEYE, GRIN, WINCE][i % 3], yaw=math.pi - 0.3), seed=40)
    first_kid(o, t, FIRST_HIT)
    milo(o, 1.05, 2.5, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), yaw=math.pi, nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.75, 3.0, -2.0), (0.1, 1.9, 4.0), (0.75, 2.95, -1.5), (0.1, 1.85, 4.0), k_(t, -0.2, 1.2), fov=50, t=t, shake=0.04 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...you go to the back: side view, the kid flies along the line backwards on the hook, speed lines
    o = []; street(o, t, store=False, near=8); sp = line_spots(40, z0=-4, seed=2)
    k = k_(t, L1 + 1.0, W_BACK1 + 0.6); z = -2 + 30 * k
    queue(o, t, sp, fn=lambda i, x, zz: dict(face=VSHOCK if abs(zz - z) < 3 else GRIN, yaw=math.pi - 0.9 * (abs(zz - z) < 3)))
    body(o, 'kidb', 0.4, z, t, YELL, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3, lL=0.5, lR=-0.5), y=2.6, yaw=-math.pi / 2)
    hook(o, (0.45, 5.75, z - 0.1), 1.0); speed(o, (0.4, 4.0, z), t, 14, 2.0, 1.0, 6)
    return o, cam((-5.0, 3.6, z - 6.0), (0.4, 2.8, z), (-5.0, 3.6, z - 5.0), (0.4, 2.8, z), 0.0, fov=52, t=t), DAY, {}
def s03(t):   # forever: the kid lands at the very back of the line, the line in front of him goes on and on
    o = []; street(o, t, store=False, near=8); sp = line_spots(40, z0=-12, seed=3)
    queue(o, t, sp, face=HAPPY); land = k_(t, W_BACK1 + 0.5, W_BACK1 + 0.8)
    Hd, M, P = body(o, 'kidb', 0.3, 29.2, t, CRY if land >= 1 else YELL, dict(lean=0.2 * (1 - land)), y=3 * (1 - land), yaw=math.pi)
    return o, cam((2.2, 2.6, 33.6), (0.3, 2.0, 28.0), (2.0, 2.5, 33.0), (0.3, 2.0, 27.0), k_(t, W_BACK1, L2), fov=46, t=t, shake=0.05 * pulse(t, W_BACK1 + 0.8, .3)), DAY, {}
def s04(t):   # and the back is really far: high crane up from the back, the line goes all the way to the horizon
    o = []; street(o, t, near=10, depth=2); sp = line_spots(62, z0=LZ0, seed=4)
    queue(o, t, sp, fn=lambda i, x, z: dict(face=[HAPPY, SIDEEYE, WINCE][i % 3]))
    mini(o, 0.4, 64, 99, t, face=CRY)
    return o, cam((3.0, 2.5, 70.0), (0.0, 2.0, 50.0), (3.5, 12.0, 74.0), (0.0, 1.0, 20.0), eout(k_(t, L2, W_FAR + 0.2)), fov=52, t=t), DAY, {}
def granny(o, x, z, t, face, web=1.0, yaw=0.0, pose=None):
    Hd, M, P = body(o, 'granny', x, z, t, face, pose, yaw=yaw); cobweb(o, Hd, web)
    return Hd, M, P
def s05(t):   # Grandma cut once in nineteen ninety: Grandma at the very back of the bakery line, covered in cobwebs
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); ground(o, T(0, 0.02, 0) @ S(2.2, 0.05, 40), C('#DDD6C8'))
    stand(o, 0, -3.0, 'bread', C('#F7C86A')); queue(o, t, line_spots(9, z0=-1.6, dz=0.95, x0=0.0, seed=5), face=GRIN)
    granny(o, 0.15, 7.2, t, SAD, web=1.0, yaw=0.5)
    return o, cam((3.0, 2.7, 11.5), (0.1, 1.8, 5.0), (2.7, 2.6, 10.8), (0.1, 1.8, 5.0), k_(t, L3, W_SHE3), fov=46, t=t), DAY, {}
def s06(t):   # she's still waiting for her bread: close, Grandma sad and dusty, a spider drops down, the bread far away
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); stand(o, 0.6, -8.0, 'bread', C('#F7C86A'))
    queue(o, t, line_spots(9, z0=-9.5, dz=0.95, x0=0.6, seed=5), face=GRIN)
    Hd, M, P = granny(o, 0, 0, t, CRY if t > X('bread.') else SAD, web=1.0, yaw=0.15)
    y = 0.35 - 0.25 * k_(t, W_SHE3 + .2, W_SHE3 + .8); box(o, Hd @ T(0.32, y + 0.5, 0.2), 0.004, 0.5, 0.004, WEB, 0.002, 0.3, shadow=False); sph(o, Hd @ T(0.32, y, 0.2) @ S(0.06), INK, 0.4)
    return o, close((0, 0), 3.6, 3.0, k_(t, W_SHE3, L4), t, h=2.25, up=0.15, yaw=0.15), DAY, {'sat': 0.85}
def s07(t):   # the baker cut at the post office: the baker trudges to the back of the post office line
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); ground(o, T(0, 0.02, 0) @ S(2.2, 0.05, 40), C('#DDD6C8'))
    stand(o, 0, -3.0, 'mail', C('#9AD3F5')); queue(o, t, line_spots(8, z0=-1.6, dz=0.95, x0=0.0, seed=6), face=SIDEEYE)
    z = 9.0 - 1.5 * k_(t, L4, W_NOW4); body(o, 'baker', 0.2, z, t, SAD, walk(t, 6, 0.4), yaw=math.pi)
    return o, cam((-3.2, 2.6, 12.5), (0.0, 1.8, 3.0), (-2.8, 2.5, 11.8), (0.0, 1.8, 3.0), k_(t, L4, W_NOW4), fov=46, t=t), DAY, {}
def tent(o, x, z, k=1.0):
    cone(o, T(x, 0, z) @ S(1.3 * k, 2.0 * k, 1.3 * k), C('#F28C38'), 0.3); cone(o, T(x, 0.02, z + 0.3) @ S(0.55 * k, 1.2 * k, 0.4 * k), C('#5A2E14'), 0.2, shadow=False)
    cyl(o, T(x, 2.05 * k, z) @ S(0.03, 0.25, 0.03), C('#8B5A2B'), 0.3)
def fire(o, x, z, t):
    for i in range(3): box(o, T(x + 0.15 * (i - 1), 0.08, z) @ RY(i * 1.1), 0.3, 0.05, 0.05, C('#6B3E1F'), 0.03, 0.3)
    cone(o, T(x, 0.1, z) @ S(0.22, 0.55 + 0.08 * math.sin(t * 20), 0.22), C('#FF9A2A'), 0.2, 1.8, shadow=False)
    cone(o, T(x, 0.1, z) @ S(0.12, 0.35 + 0.05 * math.sin(t * 27), 0.12), C('#FFE07A'), 0.2, 2.2, shadow=False)
def s08(t):   # now he lives in line, in a tent: the baker sits in front of his tent in the line, campfire, toasting bread
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); queue(o, t, line_spots(6, z0=-5.0, dz=0.95, x0=-0.3, seed=6), face=SIDEEYE)
    tent(o, -0.6, -0.6, k_(t, X('tent.') - .3, X('tent.')) * 0.0 + 1.0); fire(o, 0.7, 1.0, t)
    body(o, 'baker', 0.0, 0.7, t, GRIN, dict(aR=-1.4, eR=0.3, sR=-0.2, lL=-1.4, lR=-1.4, kL=1.5, kR=1.5), y=-0.55, yaw=0.5)
    for i in range(3): sph(o, T(0.9 + 0.1 * i, 1.6 + 0.6 * ((t * 0.7 + i / 3) % 1), 1.0) @ S(0.12 + 0.05 * i), C('#DDDDDD'), 0.1, 0.4, shadow=False)
    return o, cam((1.4, 2.0, 5.2), (0.0, 1.3, 0.2), (1.2, 1.9, 4.6), (0.0, 1.3, 0.2), k_(t, W_NOW4, L5), fov=46, t=t), DAY, {}
def letter(o, M):
    box(o, M, 0.2, 0.13, 0.01, C('#FFFFFF'), 0.01, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.1, 0.04, 0.012) @ RZ(q * 0.55), 0.11, 0.008, 0.004, RED, 0.003, 0.3, shadow=False)
def s09(t):   # the mailman never gets his own mail: letters fly to everybody in the line, he's at the back, empty-handed
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); ground(o, T(0, 0.02, 0) @ S(2.2, 0.05, 40), C('#DDD6C8'))
    stand(o, 0, -3.0, 'mail', C('#9AD3F5')); sp = line_spots(7, z0=-1.6, dz=0.95, x0=0.0, seed=7)
    queue(o, t, sp, face=GRIN, fn=lambda i, x, z: dict(arms=1.0 if t > L5 + 0.15 * i else 0.0, face=STAR if t > L5 + 0.15 * i else HAPPY))
    for i, (x, z) in enumerate(sp):
        u = (t - L5 - 0.15 * i + 0.4) / 0.4
        if 0 < u < 1: letter(o, T(0.6 * (1 - u) + x * u, 1.8 + 1.0 * math.sin(math.pi * u), -2.5 * (1 - u) + z * u) @ RZ(u * 9))
    body(o, 'mail', 0.1, 5.4, t, SIDEEYE, dict(aL=-0.3, aR=-0.3), yaw=math.pi + 0.3)
    return o, cam((-3.4, 3.0, 10.5), (0.0, 1.8, 2.0), (-3.0, 2.9, 9.8), (0.0, 1.8, 2.0), k_(t, L5, W_HES), fov=46, t=t), DAY, {}
def s10(t):   # he's always last: close, the mailman with his empty bag, a sad flutter
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); queue(o, t, line_spots(5, z0=-6.0, dz=0.95, x0=0.6, seed=7), face=GRIN)
    Hd, M, P = body(o, 'mail', 0, 0, t, CRY, dict(aR=-1.6, eR=0.5, sR=-0.2))
    box(o, M @ T(0.55, 1.2, 0.3), 0.18, 0.28, 0.32, C('#8B5A2B'), 0.05, 0.3)
    return o, close((0, 0), 3.6, 3.0, k_(t, W_HES, L6), t, h=2.3, up=0.12), DAY, {'sat': 0.85}
def s11(t):   # and Dan cut at the gym: Dan at the back of the gym line, dribbling
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); ground(o, T(0, 0.02, 0) @ S(2.2, 0.05, 40), C('#DDD6C8'))
    stand(o, 0, -3.0, 'ball', C('#FFB570')); queue(o, t, line_spots(8, z0=-1.6, dz=0.95, x0=0.0, seed=8), face=SIDEEYE)
    body(o, 'dan', 0.3, 7.0, t, GRIN, {'aR': -0.5 - 0.5 * math.sin(t * 12.5)}, yaw=math.pi + 0.4); ballp(o, (-0.35, drib(t), 7.3))
    return o, cam((3.2, 2.7, 12.0), (0.0, 1.8, 3.5), (2.8, 2.6, 11.4), (0.0, 1.8, 3.5), k_(t, L6, W_HE6), fov=46, t=t), DAY, {}
def s12(t):   # he dribbles while he waits: close Dan, tapping his foot, dribbling faster
    o = []; ground(o, T(0, -0.1, 0) @ S(40, 0.1, 40), C(LAWN), checker=2.0); queue(o, t, line_spots(5, z0=-6.0, dz=0.95, x0=0.6, seed=8), face=GRIN)
    Hd, M, P = body(o, 'dan', 0, 0, t, SIDEEYE, {'aR': -0.5 - 0.5 * math.sin(t * 14), 'lL': 0.15 * abs(math.sin(t * 9))}); ballp(o, (0.78, drib(t, 0.45), 0.4))
    return o, close((0, 0), 3.8, 3.2, k_(t, W_HE6, HU), t, h=2.2, up=0.15), DAY, {}
def s13(t):   # huss huss huss: Dan low angle, the whole line dribbles on the beat
    o = []; street(o, t, store=False); per = 0.45
    Hd, M, P = body(o, 'dan', 0, 0.0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.8, drib(t, per), 0.5), 0.3)
    sp = line_spots(14, z0=-2.0, dz=-1.0, x0=-0.6, seed=9); queue(o, t, sp, fn=lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, yaw=0.0, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0.0), (0.6, 1.3, 4.9), (0.1, 2.0, 0.0), k_(t, HU, HU + 1.3), fov=48, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s14(t):   # huss from above: the whole line down the street dribbles
    o = []; street(o, t); per = 0.45; sp = line_spots(30, seed=10)
    queue(o, t, sp, fn=lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per + i)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t + 0.1 * x, per), z - 0.4), 0.27)
    return o, cam((5, 14, 26), (0, 0.8, 8), (4, 12, 23), (0, 0.8, 6), k_(t, HU + 1.3, L7), fov=50, t=t), DAY, {}
def s15(t):   # today the supermarket gives free ice cream: the supermarket front, giant spinning ice cream on the roof
    o = []; street(o, t, store=True)
    return o, cam((0.6, 1.6, 10.5), (0, 4.8, -3), (0.5, 1.8, 8.5), (0, 5.2, -3), k_(t, L7, W_FREE), fov=52, t=t), DAY, {}
def s16(t):   # ...free ice cream: close on the ice cream stand, the cone sparkles
    o = []; street(o, t, store=True)
    return o, cam((3.2, 2.2, 1.6), (2.6, 1.9, -1.3), (3.0, 2.1, 1.0), (2.6, 2.0, -1.3), k_(t, W_FREE, W_FIRST7), fov=44, t=t), DAY, {'flash': .1 * pulse(t, W_FREE + .15, .12)}
def s17(t):   # ...to the first one in line: the golden first spot in front of the door glows, the line waits behind the rope
    o = []; street(o, t, store=True); spot1(o, 0.4, 0.6, t)
    queue(o, t, line_spots(20, z0=LZ0 + 0.4, seed=11), face=STAR)
    return o, cam((1.6, 3.0, -2.4), (0.4, 0.9, 2.0), (1.4, 2.8, -2.0), (0.4, 1.0, 2.0), k_(t, W_FIRST7, L8), fov=46, t=t), DAY, {}
def moon(o, p, s=2.0): sph(o, T(*p) @ S(s), C('#FFF6D0'), 0.3, 1.6, shadow=False)
def s18(t):   # the line started at midnight: night, a big moon, people line up with flashlights and pillows
    o = []; street(o, t, store=True); moon(o, (6.0, 16.0, -30.0), 3.0)
    sp = line_spots(24, seed=12); queue(o, t, sp, fn=lambda i, x, z: dict(face=[WINCE, SIDEEYE, NEUTRAL][i % 3], nod=-0.15))
    for i, (x, z) in enumerate(sp[:12]):
        if i % 2 == 0: cyl(o, T(x + 0.6, 1.25, z - 0.3) @ RX(math.pi / 2) @ S(0.07, 0.15, 0.07), C('#FFF4B0'), 0.6, 2.4, shadow=False)
    return o, cam((3.0, 2.6, 16.0), (0.0, 2.6, 0.0), (2.6, 2.5, 14.5), (0.0, 2.7, 0.0), k_(t, L8, W_IT8), fov=50, t=t), NIGHT, {}
def block_spots(n=110):
    """a U around the block: down the right sidewalk, across the far end, back up the left sidewalk"""
    pts = []
    for i in range(45): pts.append((1.6, LZ0 + i * 0.9))
    for i in range(10): pts.append((1.6 - 0.36 * i, LZ0 + 44 * 0.9 + 0.3))
    for i in range(45): pts.append((-1.8, LZ0 + 44 * 0.9 - i * 0.9))
    return pts[:n]
def s19(t):   # it goes around the whole block: high overhead, the line runs down the street and back up the other side
    o = []; street(o, t, store=True, near=7); sp = block_spots(); n = int(len(sp) * min(1.0, 0.35 + k_(t, W_IT8, X('block.') + .2)))
    for i, (x, z) in enumerate(sp[:n]): mini(o, x, z, i, t, face=HAPPY, yaw=math.pi)
    return o, cam((0, 30, 34), (0, 0, 18), (0, 34, 38), (0, 0, 20), k_(t, W_IT8, L9), fov=56, t=t), DAY, {}
def s20(t):   # but I'm a player: low angle, Milo leans back cool beside the long line
    o = []; street(o, t); queue(o, t, line_spots(30, seed=13), face=SIDEEYE)
    milo(o, 2.3, 9.0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), yaw=-0.5, nood=HAM)
    return o, cam((3.8, 1.2, 14.0), (2.3, 2.3, 9.0), (3.4, 1.3, 13.2), (2.3, 2.35, 9.0), k_(t, L9, W_WAIT9), fov=46, t=t), DAY, {}
def s21(t):   # players don't wait...: close, finger guns
    o = []; street(o, t); queue(o, t, line_spots(20, z0=-2, x0=-1.5, seed=13), face=SIDEEYE)
    milo(o, 0, 2.0, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1, tilt=0.12), nood=GRIN)
    return o, close((0, 2.0), 4.2, 3.4, k_(t, W_WAIT9, W_WE9), t, h=2.25), DAY, {}
def s22(t):   # ...we glide: Milo glides past the whole line on one sneaker, speed lines, the line stares
    o = []; street(o, t, near=7); sp = line_spots(30, seed=14); k = k_(t, W_WE9, X('front.') + .2); z = 22 - 20 * k
    queue(o, t, sp, fn=lambda i, x, zz: dict(face=VSHOCK if abs(zz - z) < 2.5 else SIDEEYE, yaw=math.pi + (1.2 if abs(zz - z) < 2.5 else 0)))
    milo(o, 1.6, z, t, SMUG, dict(lL=-0.3, lR=0.5, kR=0.6, aL=-0.4, sL=0.6, aR=0.6, sR=0.6, lean=-0.12), yaw=math.pi + 0.15, nood=HAMSHOUT)
    speed(o, (1.6, 1.5, z), t, 12, 2.0, -1.0, 7)
    return o, cam((3.9, 2.1, z + 4.0), (1.2, 1.9, z - 0.5), (3.9, 2.1, z + 4.0), (1.4, 1.9, z - 0.5), 0.0, fov=50, t=t), DAY, {}
def s23(t):   # I slid right to the front. Smooth.: Milo lands on the golden spot at the door, cool pose, sparkles
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); queue(o, t, line_spots(20, z0=LZ0 + 0.4, seed=11), face=SIDEEYE)
    land = k_(t, X('front.') - .1, X('front.') + .15); x = 0.4 + 1.6 * (1 - land)
    milo(o, x, 0.6, t, SMUG, dict(aL=-1.5, eL=0.1, aR=-2.6, eR=1.7, sR=0.4, lean=-0.06) if land >= 1 else dict(lean=-0.15), yaw=math.pi - 0.4, nood=HAM)
    if t > W_SMOOTH: stars(o, (0.4, 2.8, 0.3), t, 7, 1.4)
    return o, cam((1.2, 2.5, -2.4), (0.5, 1.95, 0.8), (1.1, 2.45, -2.0), (0.5, 2.0, 0.8), k_(t, X('front.') - .2, N1), fov=46, t=t, shake=0.03 * pulse(t, X('front.') + .15, .25)), DAY, {}
def s24(t):   # Noodle: "Bro. Everybody saw that."
    o = []; street(o, t); return ncu(o, t, N1, W_SAW + .5, DAY, flat=True)
def s25(t):   # ...saw that: the whole line turns its heads and glares at Milo, he freezes with a sweat drop
    o = []; street(o, t); sp = line_spots(26, z0=LZ0 + 0.4, seed=11)
    queue(o, t, sp, fn=lambda i, x, z: dict(face=ANGRY if t > W_SAW + 0.05 * i else SIDEEYE, yaw=math.pi + (0.5 * math.sin(i) if t > W_SAW + 0.05 * i else 0)))
    milo(o, 0.95, 0.6, t, WINCE, dict(aL=-1.5, eL=0.1), yaw=math.pi - 0.3, nood=HAMFLAT)
    return o, cam((-0.2, 2.7, -2.5), (0.6, 1.8, 6.0), (-0.1, 2.6, -2.1), (0.6, 1.8, 6.0), k_(t, W_SAW, ZAP), fov=50, t=t), DAY, {}
def s26(t):   # Zap! the golden hook drops from the sky and hooks Milo's jacket collar
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); queue(o, t, line_spots(16, z0=LZ0 + 0.4, seed=11), face=ANGRY)
    hy = 3.25 + 8 * (1 - eout(k_(t, ZAP - .15, ZAP + .1))); hit = t > ZAP + .1
    milo(o, 0.4, 0.6, t, VSHOCK if hit else WINCE, dict(aL=-2.4 * hit, aR=-2.4 * hit, sL=0.3, sR=0.3), yaw=math.pi, nood=HAMSHOUT)
    hook(o, (0.42, hy, 0.72), 1.0); rayburst(o, (0.4, 3.2, 0.3), t, ZAP + .1, YEL, 1.2, 0.3)
    return o, cam((0.9, 2.9, -2.4), (0.4, 2.55, 0.6), (0.8, 2.85, -2.1), (0.4, 2.6, 0.6), k_(t, ZAP - .1, W_YANK), fov=48, t=t, shake=0.06 * pulse(t, ZAP + .1, .35)), DAY, {'flash': .3 * pulse(t, ZAP + .1, .12)}
def flier(o, x, y, z, t, face=YELL, nood=HAMSHOUT):
    """Milo hanging from the hook by his collar, legs flapping"""
    Hd, M, P = milo(o, x, z, t, face, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3, lL=0.6 * math.sin(t * 18), lR=-0.6 * math.sin(t * 18)), y=y, yaw=-math.pi / 2, nood=nood, narms=1.0)
    hook(o, (x + 0.02, y + 3.25, z - 0.0), 1.0)
    return Hd
def s27(t):   # ...yanked me to the back of the line: side view, Milo flies backwards along the line, everybody waves bye
    o = []; street(o, t, near=8); k = k_(t, W_YANK, L13 + .2); z = 1 + 30 * k
    queue(o, t, line_spots(40, seed=15), fn=lambda i, x, zz: dict(face=GRIN, arms=1.0 if abs(zz - z) < 4 else 0.0))
    flier(o, 0.4, 2.6, z, t); speed(o, (0.4, 4.0, z), t, 14, 2.0, 1.0, 6)
    return o, cam((-5.0, 3.8, z - 6.0), (0.4, 3.2, z), (-5.0, 3.8, z - 5.0), (0.4, 3.2, z), 0.0, fov=52, t=t), DAY, {}
def outskirts(o, river=False):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0); ground(o, T(0, 0.02, 0) @ S(3.0, 0.05, 80), C('#59606E'))
    for i in range(10):
        for s in (-1, 1): pine_tree(o, s * (6 + 2 * (i % 2)), -20 + 6 * i, 1.0)
    if river:
        box(o, T(0, -0.25, 0), 40, 0.32, 3.0, WATER, 0.05, 0.9, 0.1)
        for i in range(12): box(o, T(-8 + 1.5 * i, 0.09, 0.8 * math.sin(i * 2.3)), 0.4, 0.015, 0.05, C('#FFFFFF'), 0.01, 0.5, 0.4, shadow=False)
def busstop(o, x, z):
    box(o, T(x, 2.6, z), 1.6, 0.08, 0.7, C('#3B7BE2'), 0.04, 0.4)
    for q in (-1, 1): box(o, T(x + q * 1.5, 1.3, z - 0.55), 0.05, 1.3, 0.05, STEEL, 0.02, 0.6)
    box(o, T(x, 1.4, z - 0.6), 1.5, 1.0, 0.03, C('#C8ECFF'), 0.02, 0.9, 0.3); box(o, T(x, 0.55, z - 0.3), 1.2, 0.05, 0.25, C('#8B5A2B'), 0.03, 0.3)
    cyl(o, T(x + 1.9, 1.6, z) @ S(0.05, 1.6, 0.05), STEEL, 0.6); cyl(o, T(x + 1.9, 3.3, z) @ RX(math.pi / 2) @ S(0.35, 0.04, 0.35), YEL, 0.4)
def s28(t):   # behind the bus stop: the line goes past the bus stop, Milo flies over it
    o = []; outskirts(o); busstop(o, -2.4, 0.0); k = k_(t, L13 - .1, W_RIVER); z = -6 + 12 * k
    queue(o, t, line_spots(30, z0=-14, x0=0.3, seed=16), face=SIDEEYE)
    for i in range(3): mini(o, -3.0 + 0.9 * i, -0.2, 50 + i, t, face=SIDEEYE, yaw=0.0)
    flier(o, 0.4, 3.4, z, t, WINCE); speed(o, (0.4, 4.8, z), t, 12, 2.0, 1.0, 8)
    return o, cam((5.5, 3.0, 7.0), (0.0, 2.5, 0.0), (5.0, 3.0, 6.0), (0.0, 2.5, 0.0), k, fov=52, t=t), DAY, {}
def s29(t):   # behind the river: the line wades through a river, Milo skims over the water
    o = []; outskirts(o, river=True); k = k_(t, W_RIVER - .1, W_MOUNT); z = -5 + 10 * k
    queue(o, t, line_spots(26, z0=-12, x0=0.3, seed=17), fn=lambda i, x, zz: dict(face=WINCE if abs(zz) < 3.2 else SIDEEYE, arms=1.0 if abs(zz) < 3.2 else 0.0, y=-0.9 if abs(zz) < 3.2 else 0.0))
    flier(o, 0.4, 1.8, z, t, VSHOCK)
    return o, cam((-8.0, 4.2, 0.8), (0.3, 1.4, 0.0), (-7.4, 4.0, 0.4), (0.3, 1.4, 0.0), k, fov=52, t=t), DAY, {}
def mountains(o):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    for x, z, s in ((-9, -18, 1.4), (0, -16, 1.8), (10, -20, 1.5), (-4, -30, 2.2), (7, -32, 2.0)):
        cone(o, T(x, 0, z) @ S(6 * s, 7 * s, 6 * s), ROCK, 0.2); cone(o, T(x, 4.9 * s, z) @ S(1.8 * s, 2.1 * s, 1.8 * s), SNOW, 0.2)
def s30(t):   # behind the mountains: tiny line goes up and over the big mountain, Milo flies over the peak
    o = []; mountains(o); k = k_(t, W_MOUNT - .1, L14 + .1)
    for i in range(40):
        u = i / 39; x = -6 + 12 * u; y = 12.6 * (1 - abs(2 * u - 1)) * 0.98; mini(o, x, -16 + 6.8 * (1 - 1.0 * (1 - abs(2 * u - 1))) * 0.0 + 0.0, i, t, face=SIDEEYE, yaw=-math.pi / 2, y=y - 0.2)
    x = -9 + 18 * k; flier(o, x, 13.2 + 1.5 * math.sin(math.pi * k), -16, t, YELL)
    return o, cam((0.0, 10.0, 6.0), (0.0, 9.5, -16.0), (0.0, 10.5, 5.0), (0.0, 10.0, -16.0), k, fov=56, t=t), DAY, {}
GR = 4.0
def globe(o, t, spin=0.0, ring_k=1.0, ring_rot=0.0, tilt=0.35, wob=0.0, milo_at=None, dots=150):
    """planet in space with the line of tiny people around its middle"""
    G = RY(t * 0.15) @ S(GR); sph(o, G, C('#3B8FE2'), 0.5)
    r = random.Random(4)
    for i in range(14):
        a = r.uniform(0, 6.28); b = r.uniform(-1.0, 1.0); p = (math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
        sph(o, RY(t * 0.15) @ T(*(GR * 0.86 * np.array(p))) @ S(r.uniform(0.9, 1.6), 0.7, r.uniform(0.9, 1.6)), C('#4FC26A'), 0.3)
    for q in (-1, 1): sph(o, T(0, q * GR * 0.93, 0) @ S(1.4, 0.5, 1.4), SNOW, 0.3)
    Rg = RX(tilt + wob) @ RZ(0.3 * wob) @ RY(ring_rot); n = int(dots * ring_k)
    for i in range(n):
        a = 6.2832 * i / dots; col = C(_kit._SH[i % 10])
        box(o, Rg @ T(math.cos(a) * GR * 1.06, 0, math.sin(a) * GR * 1.06) @ RY(-a), 0.07, 0.16, 0.07, col, 0.03, 0.3, shadow=False)
    if milo_at is not None:
        a = 6.2832 * milo_at; sph(o, Rg @ T(math.cos(a) * GR * 1.12, 0.1, math.sin(a) * GR * 1.12) @ S(0.16), C('#17171C'), 0.5, 0.0)
        box(o, Rg @ T(math.cos(a) * GR * 1.12, 0.35, math.sin(a) * GR * 1.12), 0.04, 0.25, 0.04, GOLD, 0.02, 0.9, 0.6, shadow=False)
    sr = random.Random(9)
    for i in range(60): box(o, T(sr.uniform(-40, 40), sr.uniform(-30, 40), -40 + sr.uniform(-5, 5)), 0.08, 0.08, 0.08, C('#FFFFFF'), 0.02, 0.2, 2.0, shadow=False)
def s31(t):   # the line went all the way around the world...: the planet, the ring of people grows around it, Milo dot races ahead
    o = []; k = k_(t, L14 - .1, W_UNTIL + .3); globe(o, t, ring_k=0.25 + 0.75 * k, milo_at=0.25 + 0.75 * k - 0.004)
    return o, cam((0, 4.5, 16.0), (0, 0, 0), (0, 3.2, 13.5), (0, 0, 0), k, fov=50, t=t), SPACE, {}
def s32(t):   # until the back touched the front: back at the door, Milo swings in on the hook from the other side and bumps into the first spot
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); sp = line_spots(16, z0=LZ0 + 0.4, seed=11)
    queue(o, t, sp, fn=lambda i, x, z: dict(face=VSHOCK if t > X('front.', W_UNTIL) else SIDEEYE))
    k = k_(t, W_UNTIL, X('touched') + .2); x = -6.0 + 6.4 * k; hit = k >= 1
    if not hit: flier(o, x, 0.6 * (1 - k), 0.6, t, YELL)
    else: milo(o, 0.4, 0.6, t, VSHOCK, dict(lean=0.1 * pulse(t, X('touched') + .2, .3)), yaw=math.pi - 0.3, nood=HAMFLAT); hook(o, (0.42, 3.25 + 6 * k_(t, X('touched') + .3, X('front.', W_UNTIL) + .4), 0.72), 1.0)
    rayburst(o, (0.4, 2.0, 0.3), t, X('touched') + .2, YEL, 1.4, 0.3)
    return o, cam((0.2, 2.7, -2.5), (0.0, 1.9, 1.5), (0.2, 2.65, -2.2), (0.1, 1.9, 1.5), k_(t, W_UNTIL, HEL), fov=48, t=t, shake=0.06 * pulse(t, X('touched') + .2, .3)), DAY, {'flash': .15 * pulse(t, X('touched') + .2, .12)}
def s33(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; street(o, t); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, N2), fov=44, t=t, sway=0), DAY, HELLY
def s34(t):   # Noodle: "Bro. The back is the front."
    o = []; street(o, t); return ncu(o, t, N2, X('front.', N2) + .3, DAY, flat=True)
def s35(t):   # ...is the front: the planet seen from above, the ring is closed, back and front meet at a glowing gold spot
    o = []; globe(o, t, ring_k=1.0, tilt=1.25, milo_at=0.0)
    a = 0.0; Rg = RX(1.25); p = pt(Rg @ T(GR * 1.12, 0.4, 0)); sph(o, T(*p) @ S(0.35 + 0.1 * math.sin(t * 10)), GOLD, 0.9, 1.5, shadow=False)
    rayburst(o, p, t, W_IS + .2, YEL, 1.2, 0.35)
    return o, cam((0, 15.0, 6.0), (0, 0, 0), (0, 13.0, 5.0), (0, 0, 0), k_(t, W_IS - .1, L16), fov=50, t=t), SPACE, {}
def s36(t):   # so I was first!: Milo on the golden spot, light bulb over his head, the stand hands him the ice cream
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); queue(o, t, line_spots(16, z0=LZ0 + 0.4, seed=11), face=VSHOCK)
    Hd, M, P = milo(o, 0.4, 0.6, t, STAR, dict(aL=-2.0, eL=0.8, sL=0.3), yaw=math.pi - 0.3, nood=GRIN, cone_k=k_(t, X('grabbed') - .2, X('grabbed')))
    bulb(o, pt(Hd, (0, 0.9, 0)), back(k_(t, L16, L16 + .25)))
    return o, cam((0.9, 2.6, -2.5), (0.4, 2.2, 0.8), (0.8, 2.55, -2.1), (0.4, 2.2, 0.8), k_(t, L16, W_GRAB), fov=46, t=t), DAY, {'flash': .12 * pulse(t, X('first!', L16), .12)}
def s37(t):   # I grabbed the free ice cream: close, Milo licks a giant cone, smooth wink
    o = []; street(o, t); queue(o, t, line_spots(10, z0=4.0, x0=-1.0, seed=11), face=ANGRY)
    milo(o, 0, 2.0, t, SMUG, dict(aL=-2.2, eL=1.4, sL=0.1), nood=GRIN, cone_k=1.0)
    return o, close((0, 2.0), 3.8, 3.2, k_(t, W_GRAB, L17), t, h=2.25), DAY, {}
def s38(t):   # then the whole town cut in line: everybody in the line jumps out sideways at once, angry
    o = []; street(o, t, near=8); sp = line_spots(30, seed=18); out = k_(t, X('cut', L17) - .1, X('cut', L17) + .3)
    queue(o, t, sp, fn=lambda i, x, z: dict(face=ANGRY, jump=0.6 * math.sin(math.pi * out), yaw=math.pi + 1.2 * out * (1 if i % 2 else -1)))
    return o, cam((4.5, 4.0, 22.0), (0.0, 1.6, 6.0), (4.2, 3.8, 21.0), (0.0, 1.6, 6.0), k_(t, L17, W_CUT17), fov=50, t=t), DAY, {}
def s39(t):   # ...to get to the back: overhead, the whole town sprints away from the store to the back, speed lines
    o = []; street(o, t, near=9); k = k_(t, W_CUT17, L18 + .2)
    for i, (x, z) in enumerate(grid(5, 10, 1.3, 1.6, z0=20, seed=5)): mini(o, x, z + 2 + 14 * k * (0.7 + 0.3 * (i % 3)), i, t, face=ANGRY, yaw=0.0)
    for i in range(4): speed(o, (-2 + 1.4 * i, 1.3, 20 + 14 * k), t, 6, 2.0, -1.0, 20 + i)
    return o, cam((0, 13, -3), (0, 0.8, 16), (0, 12, -1), (0, 0.8, 22), k, fov=54, t=t), DAY, {}
def s40(t):   # everybody pushed: close chaos, people shove each other, Grandma swings her purse, shake
    o = []; street(o, t, store=False); sh = math.sin(t * 22)
    for i, (x, z) in enumerate(grid(5, 3, 1.1, 1.0, z0=0.5, seed=7)): mini(o, x + 0.2 * math.sin(t * 18 + i), z, i, t, face=[ANGRY, YELL, WINCE][i % 3], lean=0.25 * math.sin(t * 16 + i), arms=0.5 + 0.5 * math.sin(t * 14 + i))
    granny(o, 0.0, 1.4, t, ANGRY, web=1.0, pose=dict(aR=-2.4 + 0.6 * sh, eR=0.4, sR=0.3))
    return o, cam((0.2, 2.4, 6.6), (0, 1.8, 0.5), (0.2, 2.3, 6.0), (0, 1.8, 0.5), k_(t, L18, W_THE18), fov=48, t=t, shake=0.05), DAY, {}
def s41(t):   # the line spun around the world: the ring of people whirls around the planet
    o = []; sp = k_(t, W_THE18, W_LIKE) * 3.0; globe(o, t, ring_rot=(t - W_THE18) * sp * 2.5, tilt=0.35, milo_at=0.0)
    return o, cam((0, 4.5, 15.0), (0, 0, 0), (0, 4.0, 13.5), (0, 0, 0), k_(t, W_THE18, W_LIKE), fov=50, t=t, shake=0.03), SPACE, {}
def s42(t):   # ...like a hula hoop: the ring wobbles up and down around the planet like a hula hoop
    o = []; globe(o, t, ring_rot=(t - W_THE18) * 7.0, tilt=0.35, wob=0.45 * math.sin(t * 9), milo_at=0.0)
    return o, cam((5, 2.5, 12.5), (0, 0, 0), (4.5, 2.2, 11.5), (0, 0, 0), k_(t, W_LIKE, L19), fov=50, t=t, shake=0.04), SPACE, {}
def s43(t):   # the bunny got so dizzy: the bunny spins on the street, swirly stars around his head
    o = []; street(o, t, store=False); a = (t - L19) * 14
    bunny(o, T(0, 0, 0) @ RY(a) @ RZ(0.15 * math.sin(t * 7)) @ S(1.8), t, face=WINCE)
    stars(o, (0, 2.3, 0), t * 2, 6, 1.4)
    return o, cam((0.2, 1.6, 4.4), (0, 1.25, 0), (0.15, 1.55, 3.7), (0, 1.25, 0), k_(t, L19, PAT), fov=48, t=t, roll=0.1 * math.sin(t * 5)), DAY, {}
def s44(t):   # PATRYK!: the bunny screams, the crowd jumps
    o = []; street(o, t, store=False); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.5, seed=6), t, face=VSHOCK, jump=0.15 * abs(math.sin(t * 9)))
    bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s45(t):   # when it stopped: the ring slows down and stops with a wobble
    o = []; s = 1 - k_(t, L20 - .1, X('stopped,') + .3); wob = 0.3 * math.sin(t * 12) * (1 - k_(t, X('stopped,'), X('stopped,') + .5))
    globe(o, t, ring_rot=2.0 * s, tilt=0.35, wob=wob, milo_at=None)
    return o, cam((0, 4.0, 14.0), (0, 0, 0), (0, 3.6, 13.0), (0, 0, 0), k_(t, L20, W_FIRST20), fov=50, t=t), SPACE, {}
def s46(t):   # the first one in line was...: slow suspense push in on the golden spot, someone stands there in a dust cloud
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); queue(o, t, line_spots(14, z0=LZ0 + 0.6, seed=19), face=VSHOCK)
    for i in range(10): sph(o, T(0.4 + 0.9 * math.sin(i * 2.1), 0.3 + 0.2 * math.cos(i * 1.3), 0.6 + 0.5 * math.sin(i)) @ S(0.28 + 0.06 * math.sin(t * 3 + i)), C('#E8E0D0'), 0.1, 0.3, shadow=False)
    return o, cam((0.6, 1.9, -2.6), (0.4, 1.4, 1.6), (0.5, 1.95, -1.9), (0.4, 1.6, 1.6), k_(t, W_FIRST20 - .1, W_GRANNY), fov=46, t=t), DAY, {'sat': 0.8}
def s47(t):   # Grandma!: Grandma stands on the golden spot, cobwebs, STAR face, ray burst
    o = []; street(o, t); spot1(o, 0.4, 0.6, t); queue(o, t, line_spots(14, z0=LZ0 + 0.6, seed=19), face=VSHOCK)
    Hd, M, P = granny(o, 0.4, 0.6, t, STAR, web=1.0, yaw=math.pi + 0.2, pose=dict(aR=-2.6, eR=0.3, sR=0.3))
    rayburst(o, pt(Hd, (0, 0.2, 0.5)), t, W_GRANNY, YEL, 1.4, 0.35)
    return o, close((0.4, 0.6), 3.1, 2.7, k_(t, W_GRANNY - .1, L21), t, h=2.2, up=0.15, yaw=math.pi + 0.2), DAY, {'flash': .2 * pulse(t, W_GRANNY, .12)}
def s48(t):   # thirty-six years of waiting!: close, Grandma happy-cries, the cobwebs blow off her head
    o = []; street(o, t); Hd, M, P = granny(o, 0, 0, t, CRY if t < X('waiting!', L21) else STAR, web=1.0 - k_(t, X('waiting!', L21), W_SHE21))
    for i in range(6):
        u = k_(t, X('waiting!', L21), W_SHE21 + .2); box(o, Hd @ T(0.1 * i - 0.25 + 1.2 * u * (i - 2.5) * 0.4, 0.45 + 1.0 * u, 0.1), 0.2, 0.006, 0.006, WEB, 0.004, 0.3, shadow=False)
    return o, close((0, 0), 3.4, 2.9, k_(t, L21, W_SHE21), t, h=2.25, up=0.1), DAY, {}
def scoop_pile(o, x, z, n, seed=3, h=2.6):
    r = random.Random(seed)
    for i in range(n):
        u = i / max(1, n); y = 0.2 + h * u * (1 - 0.3 * u); rr = 1.6 * (1 - u) + 0.2
        a = r.uniform(0, 6.28); sph(o, T(x + rr * math.cos(a), y, z + rr * 0.6 * math.sin(a)) @ S(0.28 + 0.06 * r.random()), CREAMS[i % 5], 0.5)
def s49(t):   # she got all the ice cream: Grandma on top of a mountain of scoops, the line cheers
    o = []; street(o, t); n = int(80 * k_(t, W_SHE21, W_SHE21 + .6)) + 5; scoop_pile(o, 0.4, 0.2, n)
    Hd, M, P = body(o, 'granny', 0.4, 0.6, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), y=2.0 * k_(t, W_SHE21, W_SHE21 + .6))
    icecream(o, M @ T(0.68, 2.9, 0.2) @ S(1.0)); icecream(o, M @ T(-0.68, 2.9, 0.2) @ S(1.0))
    crowd(o, grid(7, 2, 1.5, 1.2, z0=-1.2, seed=8), t, face=GRIN, yaw=0.0, arms=1.0)
    return o, cam((0.8, 3.0, 9.6), (0.4, 3.0, 0.4), (0.7, 3.0, 8.8), (0.4, 3.1, 0.4), k_(t, W_SHE21, W_POT), fov=50, t=t), DAY, {}
def s50(t):   # ...and the potato sang: Papa Frita pops up next to the ice cream mountain
    o = []; street(o, t); scoop_pile(o, -1.2, 0.2, 60); up = back(k_(t, W_POT - .1, W_POT + .25))
    potato(o, T(1.5, -2.6 * (1 - up), 1.2) @ RY(-0.3), t, .5)
    return o, cam((0.4, 2.4, 8.0), (0.8, 2.2, 0.6), (0.4, 2.4, 7.2), (0.8, 2.3, 0.6), k_(t, W_POT - .1, PAPA), fov=46, t=t), DAY, {}
def party(o, t):
    street(o, t, store=False); scoop_pile(o, -2.6, -0.6, 50, h=2.0); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.)
    milo(o, -1.9, 1.2, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.)
    body(o, 'granny', 1.9, 1.0, t, STAR, dance(t, 1.5))
    crowd(o, grid(7, 3, 1.5, 1.4, z0=-2.2, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
def s51(t):
    o = []; party(o, t); return o, cam((-.6, 2.5, 8.2), (0, 2.0, .6), (.6, 2.5, 7.4), (0, 2.1, .6), k_(t, PAPA, PAPA + 1.5), fov=54, t=t), DAY, {}
def s52(t):
    o = []; party(o, t); return o, cam((0, 9.0, 9.0), (0, 1.4, 0.4), (0, 7.6, 8.4), (0, 1.6, 0.4), k_(t, PAPA + 1.5, N3), fov=52, t=t), DAY, {}
def s53(t):   # Noodle: "Bro. You're last again."
    o = []; street(o, t); return ncu(o, t, N3, X('again.', N3) + .3, DAY, flat=True)
def s54(t):   # ...last again: crane up, Milo tiny at the very end of the endless line, the store far away
    o = []; street(o, t, near=10); queue(o, t, line_spots(62, seed=20), face=HAPPY)
    milo(o, 0.4, 64.2, t, CRY, yaw=math.pi + 0.5, nood=HAMFLAT, cone_k=0.0)
    return o, cam((2.0, 2.4, 68.5), (0.4, 2.0, 64.0), (3.5, 11.0, 74.0), (0.0, 1.0, 30.0), eout(k_(t, W_LAST - .2, L23 + .1)), fov=50, t=t), DAY, {'sat': 0.85}
def s55(t):   # so now I wait at the back of every line. because...: close, Milo at the back of the line, sad, looks back over his shoulder
    o = []; street(o, t, store=False); queue(o, t, line_spots(20, z0=-20, x0=0.2, seed=21), face=HAPPY)
    milo(o, 0.2, 0.0, t, SAD if t < W_BEC else SIDEEYE, dict(nod=0.1), yaw=0.2, nood=HAMFLAT)
    return o, close((0.2, 0.0), 3.9, 3.3, k_(t, L23, W_BEC), t, h=2.25, yaw=0.2), DAY, {'sat': 0.9}
def s56(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (L1 + 1.18, s02), (W_BACK1 + 0.5, s03), (L2 + 0.2, s04), (L3 - .1, s05), (W_SHE3 - .08, s06), (L4 - .08, s07), (W_NOW4 - .08, s08), (L5 - .08, s09),
        (W_HES - .08, s10), (L6 - .08, s11), (W_HE6 - .08, s12), (HU - .08, s13), (HU + 1.3, s14), (L7 - .1, s15), (W_FREE - .08, s16), (W_FIRST7 - .08, s17),
        (L8 - .08, s18), (W_IT8 - .08, s19), (L9 - .1, s20), (W_WAIT9 - .1, s21), (W_WE9 - .1, s22), (X('front.') - .2, s23), (N1 - .1, s24), (W_SAW - .08, s25),
        (ZAP - .15, s26), (W_YANK - .08, s27), (L13 - .1, s28), (W_RIVER - .1, s29), (W_MOUNT - .1, s30), (L14 - .1, s31), (W_UNTIL - .1, s32),
        (HEL - .1, s33), (N2 - .1, s34), (W_IS - .1, s35), (L16 - .1, s36), (W_GRAB - .08, s37), (L17 - .08, s38), (W_CUT17 - .08, s39), (L18 - .08, s40),
        (W_THE18 - .08, s41), (W_LIKE - .08, s42), (L19 - .1, s43), (PAT - .08, s44), (L20 - .1, s45), (W_FIRST20 - .1, s46), (W_GRANNY - .1, s47),
        (L21 - .08, s48), (W_SHE21 - .08, s49), (W_POT - .1, s50), (PAPA - .08, s51), (PAPA + 1.5, s52), (N3 - .1, s53), (W_LAST - .1, s54), (L23 - .08, s55),
        (W_BEC - .1, s56)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['CUT IN LINE', '= BACK FOREVER']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['forever.'], ['far.'], ['bread.'], ['tent.'], ['last.'], ['waits.'], ['ice', 'cream'], ['midnight.'], ['block.'], ['glide.'], ['Smooth.'],
               ['Zap!'], ['hook'], ['mountains.'], ['world...'], ['front.'], ['first!'], ['back.'], ['hula', 'hoop.'], ['help.'], ['Grandma.'], ['sang.'],
               ['again.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 37
