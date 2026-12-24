"""Episode 26: every time you laugh you get taller, and the shortest one in town is banned from the Christmas party.
Second version of ep12's idea (an emotion makes a body part grow), built on the ep022/ep025 model: faces + crowd + hook text and the
rule already happening in frame 1 (FIRST_HIT), ~1.2 s shots, no end card, last shot = first shot (loop).
Milo the player never laughs, stays tiny, Mayor Hush measures him at the party door and throws him out; the giants laugh so hard the
party hall lifts off the ground on their heads ({helly}); Noodle: "Bro... just laugh."; the bunny slides into the mayor's pants ({patryk}),
Milo snorts, shoots up taller than the clock tower, lifts the roof like a lid and the party moves onto his shoulders (Papa Frita sings).
Ending: now the shortest one in town is Noodle, who never laughs, so Milo tells him jokes all night, because... -> line 1."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); SNOW = C('#FFFFFF'); ICE = C('#BFE6FF')
GOLD = C('#FFC93A'); BLUE = C('#3B7BE2'); GREEN = C('#2F9E57')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
STYLE['kidb'] = dict(stripe=C('#FFFFFF'))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
DUSK = dict(ENV_GOLD)

# ---------- word times
L1 = X('In'); W_TIME = X('time'); W_LAUGH1 = X('laugh,'); L2 = X('And'); W_BAN = X('banned'); L3 = X('So'); W_GR = X('Grandma'); W_GRL = X('laughed', W_GR)
W_TALL3 = X('taller', W_GR); L4 = X('The', W_TALL3); W_BL = X('laughed', L4); W_HAT = X('hat', L4); L5 = X('The', W_HAT); W_GIG = X('giggled'); W_DROPS = X('drops')
L6 = X('And', W_DROPS); W_DL = X('laughed', L6); W_DUNK = X('dunks'); HU = X('Huss!'); L8 = X('But', HU); W_TOO = X('Too', L8); W_SO8 = X('So', W_TOO)
N1 = X('Bro', W_SO8); W_FUN = X('fun', N1); L10 = X('Then', W_FUN); W_GIANT = X('giant', L10); L11 = X('Grandma,', L10); L11b = X('The', L11); L11c = X('Dan,', L11)
L12 = X('Then', L11c); W_SHORT = X('Shortest', L12); W_OUT = X('Out!'); L13 = X('I', W_OUT); W_I13 = X('I', L13 + .2); L14 = X('Inside,'); W_HOUSE14 = X('house', L14)
W_GROUND = X('ground...', L14); HEL = X('What', L14); L16 = X('Christmas.', HEL); N2 = X('Bro...', L16); L18 = X('I', N2); L19 = X('Then', L18); W_RIGHT = X('right', L19)
PAT = X('Patryk!'); L21 = X('And', PAT); W_SNORT = X('snort.'); L22 = X('I', W_SNORT); W_T1 = X('Taller', L22); W_T2 = X('Taller', W_T1 + .1); W_T3 = X('Taller', W_T2 + .1)
L23 = X('I', W_T3); W_AND23 = X('and', L23); L24 = X('The', W_AND23); W_BUT24 = X('But', L24); L25 = X('Even', W_BUT24); PAPA = X('Papa')
L27 = X('But', PAPA); L28 = X('And', L27); L29 = X('So', L28); W_BEC = X('Because...', L29)
FIRST_HIT = 0.3

# ---------- props and helpers
def grow(t, t0, g1, g0=1.0, d=0.45):
    """scale over time: g0 -> g1 with a springy overshoot starting at t0"""
    return g0 if t < t0 else g0 + (g1 - g0) * back((t - t0) / d)
def laughp(t, ph=0.0, face=GRIN):
    s = abs(math.sin(t * 17 + ph))
    return dict(nod=-0.28 + 0.1 * s, aL=-0.7, aR=-0.7, eL=1.5, eR=1.5, sL=0.1, sR=0.1, bounce=0.05 * s, lean=-0.12 - 0.05 * s, face=face)
def guy(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, g=1.0):
    return person(o, who, who, T(x, 0, z) @ RY(yaw) @ S(g), {**idle(t, x), 'face': face, **(pose or {})}, t)
def gmini(o, x, z, i, t, g=1.0, yaw=0.0, face=HAPPY, arms=0.0, jump=0.0, nod=0.0, lean=0.0, y=0.0):
    """kit.mini with a size factor g (laughing makes you taller)"""
    r = random.Random(i * 31 + 7); sh, pa, ha = C(r.choice(['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38', '#F4F4F6', '#6BD15A'])), \
        C(r.choice(['#2E3A5A', '#4A4A55', '#7A4D2E', '#24242E', '#3F6FB0'])), C(r.choice(['#4A2E1A', '#1E1E26', '#C7652C', '#F2D16B', '#6B3E1F', '#E4E4EA', '#8E2E4C']))
    s = r.uniform(0.94, 1.1) * g
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, pa, 0.08, 0.25)
        a = -2.75 * arms + sw * (1 - arms)
        box(o, R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a) @ T(0, -0.28, 0), 0.178, 0.3, 0.2, sh, 0.09, 0.3)
        box(o, R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a) @ T(0, -0.7, 0), 0.155, 0.18, 0.17, SKIN, 0.085, 0.3)
    To = R @ T(0, 0.92, 0) @ RX(lean)
    box(o, To @ T(0, 0.48, 0), 0.45, 0.48, 0.26, sh, 0.1, 0.3)
    H = To @ T(0, 0.98, 0) @ RX(nod) @ T(0, 0.34, 0)
    box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, ha, 0.11, 0.3); box(o, H @ T(0, 0.05, -0.315), 0.398, 0.3, 0.085, ha, 0.08, 0.3)
    if i % 3 == 0: box(o, H @ T(0, -0.2, -0.31), 0.42, 0.5, 0.1, ha, 0.095, 0.35)
LF = [GRIN, YELL, GIRLLAUGH, STAR]
def laughers(o, spots, t, gs=None, seed=0, yaw=0.0, arms=None):
    """a laughing crowd of different heights: gs(i) -> size"""
    for i, (x, z) in enumerate(spots):
        r = random.Random(i * 13 + seed); g = gs(i) if gs else r.choice([1.0, 1.3, 1.6, 1.9, 2.3])
        s = abs(math.sin(t * 15 + i))
        gmini(o, x, z, i + seed, t, g, yaw=yaw + 0.3 * math.sin(i * 2.1), face=LF[(i + seed) % 4], arms=(0.25 if i % 3 else 0.9) if arms is None else arms, jump=0.06 * g * s, nod=-0.3 + 0.1 * s)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, root=None, g=1.0):
    M = root if root is not None else T(x, 0, z) @ RY(yaw) @ S(g); Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
def mayor(o, x, z, t, face=ANGRY, pose=None, yaw=0.0):
    return person(o, 'mayor', 'mayor', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t)
def k_(t, a, b): return ramp(t, a, b)
def chefhat(o, Hd):
    cyl(o, Hd @ T(0, 0.42, 0) @ S(0.36, 0.12, 0.36), SNOW, 0.3); sph(o, Hd @ T(0, 0.72, 0) @ S(0.5, 0.32, 0.5), SNOW, 0.3)
def mailcap(o, Hd):
    box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
def puff(o, p, t, t0, s=1.0, dur=0.4, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = random.Random(int(t0 * 100))
    for i in range(10):
        a = r.random() * 6.28; b = r.uniform(-1, 1)
        sph(o, T(p[0] + math.cos(a) * 0.7 * k * s, p[1] + b * 0.5 * k * s, p[2] + math.sin(a) * 0.4 * k * s) @ S(0.13 * s * (1 - k * 0.6)), col or SNOW, 0.2, shadow=False)
def cloud(o, x, y, z, s=1.0):
    for (a, b, c, r) in ((0, 0, 0, 1.0), (1.0, -0.2, 0.1, 0.75), (-1.0, -0.25, 0, 0.7), (0.4, 0.45, -0.1, 0.7), (-0.5, 0.35, 0.1, 0.6)):
        sph(o, T(x + a * s, y + b * s, z + c * s) @ S(r * s, r * s * 0.8, r * s * 0.8), C('#FFFFFF'), 0.1, 0.35, shadow=False)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5, h=1.0): return (0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8) * h
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3); box(o, M @ T(q * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, C('#8B5A2B'), 0.06, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def bunny(o, M, t, face=HAM):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33, 0.17) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def snowfall(o, t, cx=0.0, cz=0.0, n=40, w=6.0, h=6.0):
    for i in range(n): sph(o, T(cx + math.sin(i * 7.1) * w, 0.3 + ((i * 0.37 * h / 2.4 - t * 0.7) % h), cz + math.cos(i * 3.3) * 2.0) @ S(0.035), SNOW, 0.2, 0.5, shadow=False)
def stick(o, M, h=7.0):
    """giant measuring stick: white with red marks every half unit"""
    box(o, M @ T(0, h / 2, 0), 0.13, h / 2, 0.06, C('#FFF6E0'), 0.03, 0.4)
    for k in range(int(h * 2)):
        w = 0.1 if k % 2 else 0.18
        box(o, M @ T(0.13 - w / 2 + 0.06, 0.25 + 0.5 * k, 0.065), w / 2, 0.025, 0.01, RED, 0.005, 0.3, shadow=False)
    box(o, M @ T(0, h + 0.05, 0), 0.18, 0.06, 0.1, GOLD, 0.03, 0.8)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, snowy=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    if snowy: snowfall(o, t, 0, -1.5, 30, 2.5, 2.4)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- the party hall (in the street, front at z = HZ + 4)
HZ = -14.0; HF = HZ + 4.0
LIGHTS = [C('#FF3B5C'), C('#FFD23F'), C('#3BA8FF'), C('#3BE07A'), C('#FF6FD8')]
def hall(o, t, lift=0.0, roof=0.0, glow=0.6):
    W2, H2, D2 = 4.6, 3.4, 4.0; y0 = lift; WC = C('#E8453C')
    box(o, T(0, y0 + 0.08, HZ), W2, 0.08, D2, C('#C99A6B'), 0.03, 0.2)                                     # floor
    for q in (-1, 1): box(o, T(q * W2, y0 + H2, HZ), 0.15, H2, D2, WC, 0.04, 0.25)                     # side walls
    box(o, T(0, y0 + H2, HZ - D2), W2, H2, 0.15, WC, 0.04, 0.25)                                         # back wall
    F = HF
    box(o, T(-2.9, y0 + H2, F), 1.7, H2, 0.15, WC, 0.04, 0.25); box(o, T(2.9, y0 + H2, F), 1.7, H2, 0.15, WC, 0.04, 0.25)
    box(o, T(0, y0 + 5.3, F), 1.2, 1.5, 0.15, WC, 0.04, 0.25)                                            # wall above the door
    box(o, T(0, y0 + 1.9, F + 0.02), 1.2, 1.9, 0.05, C('#3A2010'), 0.03, 0.3, emis=0.0)                  # dark doorway
    box(o, T(0, y0 + 1.9, F - 0.3), 1.19, 1.89, 0.02, C('#FFD58A'), 0.02, 0.2, emis=glow)               # warm light inside the door
    for q in (-1, 1):
        box(o, T(q * 3.0, y0 + 3.0, F + 0.17), 1.05, 0.95, 0.04, C('#FFFFFF'), 0.03, 0.3)
        box(o, T(q * 3.0, y0 + 3.0, F + 0.2), 0.92, 0.82, 0.03, C('#FFE7A0'), 0.02, 0.6, emis=glow)        # glowing windows
    tor(o, T(0, y0 + 4.5, F + 0.2) @ RX(math.pi / 2) @ S(0.55), GREEN, 0.3); sph(o, T(0, y0 + 4.0, F + 0.3) @ S(0.12), RED, 0.6)
    for i in range(23):                                                                                 # string lights along the roof line
        x = -W2 + i * (2 * W2 / 22); sph(o, T(x, y0 + 6.55 - 0.18 * math.sin(i * 1.37) ** 2, F + 0.25) @ S(0.11), LIGHTS[i % 5], 0.5, 1.6 * (0.6 + 0.4 * math.sin(t * 6 + i)), shadow=False)
    R = T(0, y0 + 2 * H2 + 0.2 + roof, HZ) @ RX(-0.25 * min(roof, 1.0) * 0)                              # the lid
    box(o, R, W2 + 0.35, 0.2, D2 + 0.35, C('#8E2E1F'), 0.05, 0.3, shadow=False); box(o, R @ T(0, 0.25, 0), W2 + 0.3, 0.08, D2 + 0.3, SNOW, 0.05, 0.3, shadow=False)
def hall_town(o, t, **kw): bright_town(o); hall(o, t, **kw)
def door_cam(t, a, b, d0=9.0, d1=7.8, y=2.4, ty=2.2):
    return cam((0.6, y, HF + d0), (0, ty, HF), (0.3, y, HF + d1), (0, ty, HF), k_(t, a, b), fov=46, t=t)

# ================= shots
P1 = grid(7, 5, 1.6, 1.6, z0=-3.0, seed=3)
def s01(t):   # FRAME 1: Milo's big face, a laughing crowd of giants behind him; at 0.3 s the kid behind him laughs and shoots up
    o = []; bright_town(o); laughers(o, P1[1:], t)
    g = grow(t, FIRST_HIT, 2.1); Hd = guy(o, 'kidb', -1.1, -1.4, t, YELL if t >= FIRST_HIT else GRIN, laughp(t, 0, YELL if t >= FIRST_HIT else GRIN), yaw=0.3, g=g)
    rayburst(o, (-1.1, 2.4 * g, -1.2), t, FIRST_HIT, YEL, 1.6, 0.35)
    milo(o, 0.35, 0.8, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.4, 3.0, 5.9), (0.25, 2.55, 0), (0.35, 2.85, 5.1), (0.25, 2.5, 0), k_(t, -0.2, 1.0), fov=48, t=t), DAY, {}
def s02(t):   # every time you laugh, you get taller: a kid laughs and stretches up, the camera follows the head
    o = []; bright_town(o); g = grow(t, W_LAUGH1 + .05, 2.4, d=0.55); Hd = guy(o, 'zoe' if 'zoe' in CHARS else 'kid2', 0, 0, t, GIRLLAUGH, laughp(t, 0, GIRLLAUGH), g=g)
    laughers(o, grid(6, 2, 1.7, 1.6, z0=-3.2, seed=5), t, seed=5)
    h = 2.1 * g
    return o, cam((0, h + 0.4, 3.6 + 1.6 * g), (0, h - 0.2, 0), fov=46, t=t, shake=0.05 * pulse(t, W_LAUGH1 + .1, .4)), DAY, {}
def s03(t):   # and the shortest one... Milo tiny between giant legs (low angle)
    o = []; bright_town(o); milo(o, 0, 0.6, t, SIDEEYE, dict(aL=-0.3, aR=-0.3), nood=HAM)
    for i, (x, z, g) in enumerate(((-1.6, -0.6, 2.4), (1.7, -0.4, 2.6), (-0.6, -2.4, 2.2), (1.0, -2.8, 2.5))):
        gmini(o, x, z, i + 20, t, g, face=LF[i % 4], nod=-0.3, jump=0.08 * abs(math.sin(t * 15 + i)))
    return o, cam((0.2, 1.0, 5.4), (0, 2.6, 0), (0.1, 1.0, 4.6), (0, 2.8, 0), k_(t, L2, W_BAN), fov=56, t=t), DAY, {}
def s04(t):   # ...is banned from the Christmas party: the hall door, a big red X over a small kid silhouette
    o = []; hall_town(o, t); k = eout((t - W_BAN) / 0.25)
    for i, (x, z) in enumerate(((-3.6, HF + 1.2), (3.7, HF + 1.0))): gmini(o, x, z, i + 30, t, 2.3, yaw=0.4 * (1 if x < 0 else -1), face=GRIN, nod=-0.3)
    if k > 0:
        for q in (-1, 1): box(o, T(0, 3.3, HF + 3.2) @ RZ(q * 0.785), 0.14 * k, 2.4 * k, 0.05, RED, 0.04, 0.4, 1.2, shadow=False)
    return o, door_cam(t, W_BAN, L3, 14.0, 12.5, 3.8, 3.6), DUSK, {'flash': 0.2 * pulse(t, W_BAN, .15)}
def s05(t):   # so everybody laughs: the whole street from above, people pop up taller one by one
    o = []; bright_town(o); sp = grid(8, 6, 1.6, 1.55, z0=1.5, seed=9)
    laughers(o, sp, t, gs=lambda i: grow(t, L3 + 0.06 * i, 1.0 + 0.25 * (i % 5), d=0.3), seed=2)
    return o, cam((0, 10.0, 9.5), (0, 1.0, -2.0), (0, 8.6, 8.0), (0, 1.0, -2.0), k_(t, L3, W_GR), fov=50, t=t), DAY, {}
def s06(t):   # Grandma laughs once: she shoots up, the camera rides along with her face
    o = []; bright_town(o); g = grow(t, W_GRL + .1, 2.6, d=0.5); Hd = guy(o, 'granny', 0, 0, t, GIRLLAUGH if t > W_GRL else HAPPY, laughp(t, 0, GIRLLAUGH) if t > W_GRL else {}, g=g)
    h = 2.05 * g
    return o, cam((0.2, h + 0.3, 3.0 + 1.4 * g), (0, h - 0.1, 0), fov=44, t=t), DAY, {}
def s07(t):   # ...taller than her house
    o = []; bright_town(o); house(o, 2.3, -2.0, C('#F7A6B8'), C('#8E2E4C'), w=3.4, h=2.8, d=3.0)
    for q in (-1, 1): box(o, T(2.3 + q * 0.95, 3.65, -2.0) @ RZ(-q * 0.6), 1.0, 0.07, 1.7, SNOW, 0.06, 0.2)
    guy(o, 'granny', -1.2, -1.2, t, GIRLLAUGH, laughp(t), yaw=0.35, g=2.6)
    return o, cam((0, 3.4, 13.0), (0.3, 3.4, -1.5), (0, 3.4, 11.6), (0.3, 3.5, -1.5), k_(t, W_TALL3, L4), fov=46, t=t), DAY, {}
def s08(t):   # the baker laughs so hard...
    o = []; bright_town(o); g = grow(t, W_BL + .15, 4.2, d=0.55); Hd = guy(o, 'baker', 0, 0, t, YELL if t > W_BL else GRIN, laughp(t, 0, YELL), g=g); chefhat(o, Hd)
    h = 2.1 * g
    return o, cam((0.2, h + 0.4, 3.2 + 1.4 * g), (0, h, 0), fov=46, t=t), DAY, {}
def s09(t):   # ...his hat bumps the clouds (low angle up the giant baker)
    o = []; bright_town(o); Hd = guy(o, 'baker', 0, 0, t, YELL, laughp(t), g=4.2); chefhat(o, Hd)
    bump = pulse(t, X('bumps', L4) + .05, .3)
    cloud(o, 0.4, 12.2 + 0.4 * bump, -0.6, 1.6); cloud(o, -3.5, 11.5, -3, 1.3); cloud(o, 3.8, 11.9, -2.5, 1.2)
    return o, cam((1.5, 1.2, 9.0), (0, 8.8, 0), (1.2, 1.4, 8.2), (0, 9.4, 0), k_(t, W_HAT, L5), fov=60, t=t, shake=0.06 * bump), DAY, {}
def s10(t):   # the mailman giggles
    o = []; bright_town(o); g = grow(t, W_GIG + .15, 3.0, d=0.5); Hd = guy(o, 'mail', 0, 0, t, GIRLLAUGH if t > W_GIG else HAPPY, laughp(t, 0, GRIN), g=g); mailcap(o, Hd)
    h = 2.15 * g
    return o, cam((0.2, h + 0.3, 3.2 + 1.4 * g), (0, h, 0), fov=44, t=t), DAY, {}
def s11(t):   # ...and drops letters right down the chimneys
    o = []; bright_town(o); house(o, 1.6, -1.0, C('#9AD3F5'), C('#34495E'), w=3.2, h=2.6, d=3.0)
    box(o, T(2.4, 4.2, -1.0), 0.3, 0.6, 0.3, C('#B5462E'), 0.04, 0.3)
    Hd = guy(o, 'mail', -1.6, -0.6, t, GRIN, dict(aR=-1.9, eR=0.2, sR=-0.35), yaw=0.6, g=3.0); mailcap(o, Hd)
    for i in range(4):
        k = ((t - W_DROPS) * 1.6 - i * 0.25)
        if 0 < k < 1: box(o, T(2.4 - 0.3 * (1 - k), 6.4 - 2.3 * k, -1.0) @ RZ(3 * k + i), 0.2, 0.13, 0.02, SNOW, 0.02, 0.3)
    return o, cam((1.0, 5.2, 14.5), (0.4, 4.4, -1.0), (0.8, 5.2, 13.5), (0.5, 4.4, -1.0), k_(t, W_DROPS, L6), fov=48, t=t), DAY, {}
def s12(t):   # Dan laughs so much...
    o = []; bright_town(o); g = grow(t, W_DL + .15, 3.4, d=0.5); Hd = guy(o, 'dan', 0, 0, t, YELL if t > W_DL else GRIN, laughp(t, 0, YELL), g=g)
    h = 2.1 * g
    return o, cam((0.3, h + 0.4, 3.2 + 1.4 * g), (0, h, 0), fov=46, t=t), DAY, {}
TZ = -5 * 5.6 - 6
def hoop(o, y=7.6):
    box(o, T(0, y + 0.9, TZ + 1.4), 1.0, 0.7, 0.05, SNOW, 0.03, 0.4); box(o, T(0, y + 0.75, TZ + 1.46), 0.35, 0.27, 0.02, RED, 0.01, 0.4, shadow=False)
    tor(o, T(0, y + 0.25, TZ + 2.1) @ S(0.55), C('#FF6A1A'), 0.6)
def s13(t):   # ...he dunks on the clock tower (giant Dan, the tower has a hoop)
    o = []; bright_town(o); hoop(o); k = cl((t - W_DUNK) / 0.5)
    Hd = guy(o, 'dan', -1.7, TZ + 3.4, t, YELL, dict(aR=-2.9 + 0.8 * k, eR=0.1, sR=0.1, aL=-0.5, lean=0.1 * k), yaw=-0.5, g=3.4)
    ballp(o, (0.0, 9.6 - 2.0 * k ** 2, TZ + 2.1), 0.42)
    laughers(o, grid(5, 1, 1.8, 1.6, x0=3.0, z0=TZ + 6.5, seed=8), t, gs=lambda i: 1.0, yaw=math.pi * 0.8, seed=8, arms=0.9)
    return o, cam((2.2, 4.0, TZ + 23), (0, 7.2, TZ + 1.5), (2.0, 4.3, TZ + 21.5), (0, 7.4, TZ + 1.5), k_(t, W_DUNK, HU), fov=48, t=t, shake=0.06 * pulse(t, W_DUNK + .35, .3)), DAY, {}
def s14(t):   # huss: giant Dan dribbling, low angle; the street shakes on the beat
    o = []; bright_town(o); per = 0.45; g = 3.4
    guy(o, 'dan', 0, 0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3}, g=g)
    ballp(o, (0.8 * g, drib(t, per, g), 0.5 * g), 0.3 * g)
    laughers(o, grid(5, 2, 1.8, 1.6, z0=6.5, seed=9), t, gs=lambda i: 1.0, seed=9, arms=1.0)
    return o, cam((-1.6, 1.0, 13.5), (0.2, 5.5, 0), (1.2, 1.2, 12.5), (0.2, 5.8, 0), k_(t, HU, HU + 1.25), fov=58, t=t, shake=0.08 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s15(t):   # huss from above: the giants dribble, tiny people bounce
    o = []; bright_town(o); per = 0.45; sp = grid(6, 5, 1.9, 1.8, z0=1, seed=9)
    for i, (x, z) in enumerate(sp):
        g = 1.0 + 0.4 * (i % 4); gmini(o, x, z, i, t, g, face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5)
        ballp(o, (x + 0.75 * g, drib(t, per, g), z + 0.4), 0.27 * g)
    return o, cam((0, 11, 8.5), (0, 0.8, -1.8), (0, 9.5, 7.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=52, t=t), DAY, {}
def s16(t):   # but players never laugh: Milo already strutting through the giant legs (moving shot, no pause)
    o = []; bright_town(o); z = 1.5 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3, 'lean': -0.06}, nood=HAM)
    for i, (x, zz) in enumerate(((-1.5, 0.0), (1.6, -0.8), (-1.7, -2.6), (1.5, -3.4), (-1.4, -5.0), (1.7, -5.8))):
        gmini(o, x, zz, i + 40, t, 2.4 + 0.2 * (i % 2), yaw=math.pi / 2 * (1 if x < 0 else -1), face=LF[i % 4], nod=-0.3, jump=0.08 * abs(math.sin(t * 15 + i)))
    return o, cam((0.3, 1.5, z + 5.2), (0, 1.9, z), (0.2, 1.5, z + 4.6), (0, 1.9, z), k_(t, L8, W_TOO), fov=50, t=t), DAY, {}
def s17(t):   # too cool: low angle, finger guns
    o = []; bright_town(o); milo(o, 0, 0, t, SMUG, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.2, sR=-0.2, lean=-0.06), nood=HAM)
    return o, cam((-0.4, 1.0, 4.6), (0.1, 2.2, 0), (0.3, 1.1, 4.0), (0.1, 2.25, 0), k_(t, W_TOO, W_SO8), fov=48, t=t), DUSK, {}
def s18(t):   # so I stayed tiny: pull up and back, Milo is a dot between giants
    o = []; bright_town(o); milo(o, 0, 0, t, SIDEEYE, dict(aL=-0.2, aR=-0.2), nood=HAM)
    for i, (x, z) in enumerate(grid(4, 3, 2.3, 2.2, z0=-1.0, seed=4)):
        if abs(x) < 0.8 and abs(z) < 0.8: continue
        gmini(o, x, z, i + 50, t, 2.5, face=LF[i % 4], nod=-0.3, jump=0.08 * abs(math.sin(t * 15 + i)))
    return o, cam((0, 4.0, 5.0), (0, 1.4, 0), (0, 7.5, 9.5), (0, 2.2, -0.5), k_(t, W_SO8, N1), fov=48, t=t), DAY, {}
def s19(t):   # Noodle: Bro is fun size.
    o = []; bright_town(o); return ncu(o, t, N1, W_FUN - 0.05, DAY)
def s20(t):   # ...fun size: Noodle on tiny Milo's shoulder next to a giant shoe
    o = []; bright_town(o); milo(o, 0, 0, t, WINCE, dict(aL=-0.2), nood=HAMSHOUT if talking(t, W_FUN, L10 - .5) else HAM, narms=0.8)
    gmini(o, 1.6, -0.9, 61, t, 2.6, face=GRIN, nod=-0.3)
    return o, cam((0.9, 2.2, 3.4), (0.4, 2.1, 0), (0.6, 2.4, 4.4), (0.4, 2.1, 0), k_(t, W_FUN, L10), fov=46, t=t), DAY, {}
def s21(t):   # then Mayor Hush stood at the party door (low angle)
    o = []; hall_town(o, t); mayor(o, 1.4, HF + 1.0, t, ANGRY, dict(aR=-0.3)); stick(o, T(2.3, 0, HF + 1.0), 7.0)
    return o, cam((0.2, 0.9, HF + 6.6), (0.8, 2.9, HF + 0.5), (0.1, 1.0, HF + 5.8), (0.8, 3.0, HF + 0.5), k_(t, L10, W_GIANT), fov=54, t=t), DUSK, {}
def s22(t):   # ...with a giant measuring stick: tilt up the stick
    o = []; hall_town(o, t); mayor(o, 0.9, HF + 1.0, t, SMUG, dict(aL=-1.4, eL=0.6, sL=-0.2)); stick(o, T(0, 0, HF + 1.0), 7.0)
    k = k_(t, W_GIANT, L11)
    return o, cam((0.4, 1.5 + 4 * k, HF + 5.5), (0.2, 2.0 + 4.5 * k, HF + 1.0), fov=50, t=t), DUSK, {}
def entrant(o, t, who, t0, g, hat=None):
    """a giant walks in past the stick; the mayor stamps IN"""
    k = cl((t - t0 + .1) / 0.9); Hd = guy(o, who, -1.2 - 0.3 * k, HF + 2.2 - 1.2 * k, t, GIRLLAUGH if who == 'granny' else YELL, {**laughp(t), **walk(t, 6, .2), 'nod': -0.25}, yaw=0.35, g=g)
    if hat: hat(o, Hd)
    mayor(o, 2.0, HF + 1.6, t, SMUG, dict(aR=-1.9 * pulse(t, t0 + .2, .4), eR=0.4), yaw=-0.5); stick(o, T(1.0, 0, HF + 1.2), 7.0)
def s23(t):   # Grandma, in.
    o = []; hall_town(o, t); entrant(o, t, 'granny', L11, 2.6)
    return o, door_cam(t, L11, L11b, 16, 15, 4.6, 4.4), DUSK, {}
def s24(t):   # The baker, in.
    o = []; hall_town(o, t); entrant(o, t, 'baker', L11b, 2.5, chefhat)
    return o, door_cam(t, L11b, L11c, 15.5, 14.6, 4.6, 4.4), DUSK, {}
def s25(t):   # Dan, in.
    o = []; hall_town(o, t); entrant(o, t, 'dan', L11c, 2.6)
    return o, door_cam(t, L11c, L12, 15, 14.2, 4.6, 4.4), DUSK, {}
def s26(t):   # then he measured me: the stick next to tiny Milo, the mayor bends down
    o = []; hall_town(o, t); stick(o, T(0.75, 0, HF + 1.8), 7.0); milo(o, 0, HF + 2.0, t, SIDEEYE, dict(aL=-0.2), nood=HAM)
    mayor(o, 1.8, HF + 1.5, t, SMUG, dict(lean=0.35 * k_(t, L12, L12 + .5), nod=0.3), yaw=-0.6)
    box(o, T(0.75, 2.55, HF + 1.9), 0.45, 0.04, 0.05, GOLD, 0.02, 0.6, 0.6 * pulse(t, X('me.', L12), .4), shadow=False)
    return o, cam((0.2, 2.4, HF + 7.4), (0.5, 2.3, HF + 1.6), (0.3, 2.3, HF + 6.6), (0.5, 2.3, HF + 1.6), k_(t, L12, W_SHORT), fov=46, t=t), DUSK, {}
def s27(t):   # Shortest in town. Out! (mayor close, yelling)
    o = []; hall_town(o, t); mayor(o, 0, HF + 1.2, t, ANGRY if t < W_OUT - .05 else YELL, dict(aR=-1.6 - 0.6 * (t > W_OUT - .05), eR=0.0))
    return o, close((0, HF + 1.2), 4.2, 3.4, k_(t, W_SHORT, W_OUT), t, h=2.75, up=0.0, shake=0.08 * pulse(t, W_OUT, .3)), DUSK, {}
def s28(t):   # Milo flies out into a snow pile
    o = []; hall_town(o, t); d = max(0.0, t - W_OUT); k = cl(d / 0.5)
    sph(o, T(0, 0.2, HF + 6.5) @ S(1.6, 0.7, 1.3), SNOW, 0.3)
    if k < 1: milo(o, 0, 0, t, SHOCK, dict(aL=-2.8, aR=-2.8, lL=0.6, lR=-0.4), nood=HAMSHOUT, narms=1.0, root=T(0, 1.2 + 2.4 * math.sin(math.pi * k), HF + 1.5 + 5 * k) @ RX(-2.5 * k))
    else:
        Hd = milo(o, 0, 0, t, CRY, dict(aL=-2.9, aR=-2.9), nood=None, root=T(0, 0.55, HF + 6.6) @ RX(-0.4)); sph(o, Hd @ T(0, 0.38, 0) @ S(0.35, 0.15, 0.33), SNOW, 0.3)
    puff(o, (0, 0.7, HF + 6.5), t, W_OUT + .5, 2.0)
    return o, cam((3.4, 2.6, HF + 11.5), (0, 1.2, HF + 5.0), (3.2, 2.5, HF + 11.0), (0, 1.0, HF + 5.6), k_(t, W_OUT, L13 + .4), fov=48, t=t, shake=.08 * pulse(t, W_OUT + .5, .3)), DUSK, {}
def s29(t):   # I watched the party through the window (behind tiny Milo, the glowing window above him)
    o = []; hall_town(o, t, glow=1.0); milo(o, 3.0, HF + 1.4, t, SAD, dict(aL=-0.2, nod=-0.3), yaw=math.pi, nood=HAM); snowfall(o, t, 3.0, HF + 2.5, 40, 3.0, 5.0)
    return o, cam((4.8, 2.3, HF + 7.6), (3.0, 2.7, HF), (4.5, 2.3, HF + 6.8), (3.0, 2.8, HF), k_(t, L13, W_I13), fov=48, t=t), GLOOM, {}
def knees_room(o, t, ceil=6.0, lift=0.0):
    """inside the hall: warm floor, back wall, garland, giant dancing guests"""
    box(o, T(0, 0.05, -3), 8, 0.05, 8, C('#C99A6B'), 0.03, 0.2); box(o, T(0, 4, -7), 8, 4, 0.15, C('#F2E3C6'), 0.04, 0.2)
    for i in range(16): sph(o, T(-6 + 0.8 * i, 5.2 + 0.25 * math.sin(i * 1.3), -6.8) @ S(0.13), LIGHTS[i % 5], 0.5, 1.5, shadow=False)
    box(o, T(0, ceil + 0.15, -3), 8, 0.15, 8, C('#E8D2B4'), 0.03, 0.2, shadow=False)
def s30(t):   # ...I could only see knees: through the window frame, giant legs dancing
    o = []; knees_room(o, t)
    for i, x in enumerate((-2.6, -0.9, 0.8, 2.5)):
        gmini(o, x, -2.0 - 0.6 * (i % 2), i + 70, t, 2.8, face=GRIN, arms=0.6, jump=0.25 * abs(math.sin(t * 9 + i)))
    for (x, y, w, h) in ((0, 3.55, 1.25, 0.12), (0, 0.6, 1.25, 0.12), (-1.15, 2.1, 0.12, 1.55), (1.15, 2.1, 0.12, 1.55), (0, 2.1, 0.05, 1.5)):
        box(o, T(x, y, 2.2), w, h, 0.06, C('#FFFFFF'), 0.03, 0.3, shadow=False)
    for (x, y, w, h) in ((0, 5.3, 4, 1.65), (0, -1.2, 4, 1.7), (-3.4, 2, 2.2, 3), (3.4, 2, 2.2, 3)): box(o, T(x, y, 2.3), w, h, 0.05, C('#E8453C'), 0.03, 0.25, shadow=False)
    return o, cam((0, 2.1, 6.0), (0, 2.0, 0), (0, 2.1, 5.5), (0, 2.0, 0), k_(t, W_I13, L14), fov=48, t=t), dict(ENV_ROOM, sunc=hexc('#FFE2B8', 2.1)), {}
def s31(t):   # inside, they laughed so hard: giants laughing under the ceiling
    o = []; knees_room(o, t, 6.6)
    for i, (x, z) in enumerate(((-2.4, -1.0), (0, -1.6), (2.4, -1.0), (-1.2, -3.0), (1.3, -3.2))):
        gmini(o, x, z, i + 80, t, 2.4, face=LF[i % 4], arms=0.25, nod=-0.35 + 0.12 * abs(math.sin(t * 16 + i)), jump=0.12 * abs(math.sin(t * 16 + i)))
    return o, cam((0, 3.4, 9.5), (0, 4.3, -1.5), (0, 3.6, 8.5), (0, 4.6, -1.5), k_(t, L14, W_HOUSE14), fov=50, t=t, shake=0.03), dict(ENV_ROOM, sunc=hexc('#FFE2B8', 2.1)), {}
def s32(t):   # ...the whole house lifted off the ground, on their heads (outside, giant legs under the hall)
    o = []; bright_town(o); lift = 3.2 * eout((t - W_HOUSE14) / 0.9); hall(o, t, lift=lift, glow=1.0)
    for i, (x, z) in enumerate(((-3.2, HZ + 2.5), (-1.1, HZ + 3.0), (1.1, HZ + 2.6), (3.2, HZ + 2.9), (-2.2, HZ + 0.5), (2.2, HZ + 0.2))):
        gmini(o, x, z, i + 80, t, 2.6, face=GRIN, jump=0.15 * abs(math.sin(t * 16 + i)) + max(0, lift - 1.2))
    milo(o, 2.4, HF + 4.0, t, VSHOCK if False else SHOCK, dict(aL=-0.4, aR=-0.4), yaw=math.pi * 0.9, nood=SCARED)
    return o, cam((5.0, 2.2, HF + 13.5), (0, 5.0, HZ + 1), (4.2, 2.6, HF + 12.0), (0, 5.6, HZ + 1), k_(t, W_HOUSE14, HEL), fov=52, t=t, shake=0.05 * pulse(t, W_HOUSE14 + .3, .6)), DUSK, {}
def s33(t):   # {helly}
    o = []; bright_town(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L16), fov=44, t=t, sway=0), DAY, HELLY
def s34(t):   # Christmas. Alone. Tiny. (wide, snow, the floating hall far behind)
    o = []; bright_town(o); hall(o, t, lift=3.2, glow=1.0); milo(o, 0, HF + 6.5, t, CRY, dict(aL=-0.2, aR=-0.2, nod=0.25), nood=HAM); snowfall(o, t, 0, HF + 7, 60, 4, 6)
    return o, cam((0.5, 2.4, HF + 11.5), (0, 2.2, HF + 5), (0.3, 2.0, HF + 10.0), (0, 1.8, HF + 6), k_(t, L16, N2), fov=48, t=t), GLOOM, {'sat': 0.75}
def s35(t):   # Noodle: Bro... just laugh.
    o = []; bright_town(o); return ncu(o, t, N2, L18 - .2, GLOOM, d0=2.2, d1=1.7, snowy=True)
def s36(t):   # I can't. Players don't laugh.
    o = []; bright_town(o); milo(o, 0, 0, t, SIDEEYE if t < X('Players', L18) else SAD, dict(aL=-0.2, nod=0.1), nood=HAMFLAT); snowfall(o, t, 0, 0.5, 30, 2.5, 3)
    return o, close((0, 0), 3.6, 3.0, k_(t, L18, L19), t, h=2.15), GLOOM, {}
def ice(o, z0=HF + 3.5): ground(o, T(0, 0.06, z0) @ S(5.0, 0.03, 2.2), ICE, gloss=0.9)
def s37(t):   # then the bunny slipped on the ice...
    o = []; hall_town(o, t, lift=3.2); ice(o); k = t - L19
    x = -3.5 + 3.4 * k; bunny(o, T(x, 0.05, HF + 3.6) @ RZ(-0.5 * (t > X('slipped', L19))) @ RY(0.6 * math.sin(t * 9) * (t > X('slipped', L19))) @ S(1.3), t, face=SHOCK if t > X('slipped', L19) else HAM)
    return o, cam((x * 0.5, 1.0, HF + 7.8), (x * 0.6, 0.9, HF + 3.6), fov=46, t=t), DUSK, {}
def s38(t):   # ...right into the mayor's pants
    o = []; hall_town(o, t, lift=3.2); ice(o); k = cl((t - W_RIGHT) / 0.5)
    Hd = mayor(o, 0.6, HF + 2.2, t, ANGRY if k < 0.9 else VSHOCK, dict(lean=-0.1 * k, aL=-0.4, aR=-0.4))
    if k < 1: bunny(o, T(-2.5 + 3.1 * k, 0.05 + 1.2 * k ** 2, HF + 2.6) @ RZ(-1.2 * k) @ S(1.2 * (1 - 0.5 * k)), t, face=SHOCK)
    return o, cam((0.2, 1.6, HF + 7.6), (0.4, 1.7, HF + 2.2), (0.2, 1.7, HF + 6.6), (0.5, 1.8, HF + 2.2), k_(t, W_RIGHT, PAT), fov=50, t=t, shake=0.06 * pulse(t, W_RIGHT + .45, .3)), DUSK, {}
def s39(t):   # PATRYK: the mayor jumps, the bunny screams out of his waistband
    o = []; hall_town(o, t, lift=3.2); j = 0.35 * abs(math.sin(t * 11))
    mayor(o, 0, HF + 2.2, t, VSHOCK, dict(aL=-2.8, aR=-2.8, sL=0.3, sR=0.3, bounce=j, lL=0.4 * math.sin(t * 11), lR=-0.4 * math.sin(t * 11)))
    bunny(o, T(0, 1.15 * 1.25 + j, HF + 2.2 + 0.42) @ S(0.85 + 0.08 * abs(math.sin(t * 20))), t, face=HAMSHOUT)
    rayburst(o, (0, 2.3 + j, HF + 2.8), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.9, HF + 6.6), (0, 2.1, HF + 2.2), (0, 1.9, HF + 5.6), (0, 2.1, HF + 2.2), k_(t, PAT, L21), fov=48, t=t, shake=0.05), DUSK, {'flash': .4 * pulse(t, PAT, .15)}
def s40(t):   # and I laughed. A big ugly snort.
    o = []; bright_town(o); s = abs(math.sin(t * 17))
    milo(o, 0, 0, t, SIDEEYE if t < L21 + .2 else YELL, laughp(t, 0, YELL) if t > L21 + .2 else dict(aL=-0.2), nood=STAR if t > W_SNORT else HAM, narms=1.0)
    rayburst(o, (0, 2.3, 0.5), t, W_SNORT + .05, YEL, 1.2, 0.35)
    return o, close((0, 0), 3.8, 3.0, k_(t, L21, L22), t, h=2.15, shake=0.06 * pulse(t, W_SNORT + .05, .3)), DUSK, {'flash': .25 * pulse(t, W_SNORT + .05, .12)}
def mg(t): return grow(t, X('shot', L22) + .05, 6.0, d=1.6)
def s41(t):   # I shot up! (Milo grows, the camera rides up his face)
    o = []; bright_town(o); g = mg(t); milo(o, 0, 0, t, STAR, laughp(t, 0, STAR), nood=HAMSHOUT, narms=1.0, g=g)
    h = 2.15 * g
    return o, cam((0.2, h + 0.3 * g, 3.0 + 1.5 * g), (0, h, 0), fov=46, t=t, shake=0.08), DUSK, {}
def passby(t, who, gw, t0, t1, hat=None):
    o = []; bright_town(o); g = mg(t); milo(o, 1.5, -1.8, t, STAR, laughp(t, 0, STAR), nood=HAMSHOUT, narms=1.0, g=g)
    Hd = guy(o, who, -1.4, 0.6, t, SHOCK, dict(nod=-0.45, aL=-0.4, aR=-0.4), yaw=0.35, g=gw)
    if hat: hat(o, Hd)
    h = 2.2 * gw
    return o, cam((0.3, h + 0.5, 7 + 2.6 * gw), (0.2, h + 0.8, -0.5), (0.3, h + 1.5, 6.5 + 2.6 * gw), (0.2, h + 1.8, -0.5), k_(t, t0, t1), fov=58, t=t, shake=0.05), DUSK, {}
def s42(t): return passby(t, 'granny', 2.6, W_T1, W_T2)          # taller than Grandma
def s43(t): return passby(t, 'dan', 3.4, W_T2, W_T3)             # taller than Dan
def s44(t):   # taller than the clock tower: giant Milo beside the tower, low angle
    o = []; bright_town(o); g = max(mg(t), 5.6); milo(o, 3.2, TZ + 4, t, STAR, dict(aL=-2.8, aR=-2.8, sL=.4, sR=.4), nood=HAMSHOUT, narms=1.0, g=g)
    laughers(o, grid(5, 1, 2.0, 1.8, z0=TZ + 6, x0=-5, seed=4), t, gs=lambda i: 1.0, seed=4, arms=1.0)
    return o, cam((-2.0, 1.5, TZ + 25), (1.0, 9.5, TZ), (-1.5, 1.8, TZ + 23), (1.0, 10.5, TZ), k_(t, W_T3, L23), fov=56, t=t), DUSK, {}
GM = 6.0
def s45(t):   # I lifted the house like a lid: the roof rises in giant Milo's hand, the party inside looks up
    o = []; bright_town(o); k = eout((t - X('lifted', L23)) / 0.7); hall(o, t, roof=7.5 * k, glow=1.0)
    for i, (x, z) in enumerate(grid(4, 3, 2.0, 2.0, z0=HZ + 2.0, seed=2)): gmini(o, x, z, i + 90, t, 2.3, face=LF[i % 4], arms=0.9, nod=-0.7, jump=0.15 * abs(math.sin(t * 9 + i)))
    milo(o, 0, 0, t, GRIN, dict(aL=-2.3, aR=-2.3, eL=0.6, eR=0.6, sL=0.2, sR=0.2), nood=HAMSHOUT, narms=1.0, root=T(0, 0, HZ - 9.0) @ S(GM))
    return o, cam((0, 21, HZ + 17), (0, 4, HZ - 1), (0, 22, HZ + 15), (0, 5, HZ - 1), k_(t, L23, W_AND23), fov=52, t=t), DUSK, {}
def shoulders(o, t, dancing=1.0):
    """giant Milo; the party jumps onto his shoulders (normal-size guests, giant Milo)"""
    Hd = milo(o, 0, 0, t, STAR, dict(aL=-0.4, aR=-0.4, sL=0.1, sR=0.1), nood=None, g=GM)
    sp = [(-3.4, 0.0), (-2.6, -0.4), (2.6, -0.4), (3.4, 0.0), (-3.0, -0.9), (3.0, 0.6)]
    for i, (x, z) in enumerate(sp): gmini(o, x, z, i + 100, t, 1.0, face=LF[i % 4], arms=1.0 * dancing, jump=0.3 * dancing * abs(math.sin(t * 9 + i)), y=GM * 1.88)
    return Hd
def s46(t):   # ...and the whole party jumped onto my shoulders
    o = []; bright_town(o); shoulders(o, t, 0.4 + 0.6 * (t > W_AND23 + .5))
    for i in range(4):
        k = cl((t - W_AND23 - 0.12 * i) / 0.45)
        if k < 1: gmini(o, (-3.2 if i % 2 else 3.2) * (0.6 + 0.4 * k) + (i - 1.5) * 0.3, 1.5 * (1 - k), i + 110, t, 1.0, face=YELL, arms=1.0, y=GM * 1.88 * math.sin(math.pi / 2 * k) + 2 * math.sin(math.pi * k))
    return o, cam((0.8, GM * 2.1, 19), (0, GM * 1.95, 0), (0.6, GM * 2.1, 17), (0, GM * 2.0, 0), k_(t, W_AND23, L24), fov=50, t=t), DUSK, {}
def s47(t):   # the mayor yelled too tall! tiny mayor at Milo's giant shoe (low angle)
    o = []; bright_town(o); milo(o, 0, -1.5, t, STAR, {}, nood=None, g=GM)
    mayor(o, 0.4, 2.8, t, YELL, dict(aR=-2.8, eR=0.1, aL=-2.6, bounce=0.1 * abs(math.sin(t * 9))))
    return o, cam((0.6, 1.0, 8.2), (0.2, 3.4, 0), (0.5, 1.1, 7.4), (0.2, 3.6, 0), k_(t, L24, W_BUT24), fov=56, t=t), DUSK, {}
def s48(t):   # but nobody could hear him down there: from the shoulder, looking down at the dot of a mayor
    o = []; bright_town(o); shoulders(o, t, 1.0); mayor(o, 0.4, 2.8, t, YELL, dict(aR=-2.8, aL=-2.6))
    return o, cam((2.6, GM * 2.4, 2.4), (0.4, 0.5, 3.0), (2.4, GM * 2.4, 2.8), (0.4, 0.5, 3.0), k_(t, W_BUT24, L25), fov=52, t=t), DUSK, {}
def s49(t):   # even the potato sang (on Milo's shoulder)
    o = []; bright_town(o); shoulders(o, t, 1.0); potato(o, T(-3.0, GM * 1.88, 0.9) @ S(0.55), t, 1.0 * (t > X('potato', L25)))
    return o, cam((-4.5, GM * 2.05, 9.0), (-2.8, GM * 2.0, 0), (-4.8, GM * 2.05, 8.0), (-2.8, GM * 2.02, 0), k_(t, L25, PAPA), fov=46, t=t), DUSK, {}
def s50(t):   # papa fritas: party on the shoulders, confetti
    o = []; bright_town(o); shoulders(o, t, 1.0); potato(o, T(-3.0, GM * 1.88, 0.9) @ S(0.55), t, 1.0); confetti(o, (0, GM * 2.6, 0), t - PAPA, n=80, seed=6, spread=7)
    return o, cam((0.8, GM * 2.1, 18.0), (0, GM * 2.0, 0), (-0.8, GM * 2.1, 16.5), (0, GM * 2.0, 0), k_(t, PAPA, PAPA + 1.45), fov=50, t=t), DUSK, {}
def s51(t):   # wide: the whole town dances around giant Milo
    o = []; bright_town(o); shoulders(o, t, 1.0); potato(o, T(-3.0, GM * 1.88, 0.9) @ S(0.55), t, 1.0)
    laughers(o, grid(8, 3, 1.9, 1.8, z0=5.0, seed=3), t, seed=3, arms=1.0)
    confetti(o, (0, GM * 2.6, 0), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0, 9.5, 24), (0, 7.0, 0), (0, 10.5, 21), (0, 7.5, 0), k_(t, PAPA + 1.45, L27), fov=52, t=t), DUSK, {}
def s52(t):   # but now the shortest one in town is Noodle: the stick next to Noodle, the mayor points
    o = []; bright_town(o); stick(o, T(0.6, 0, 0.3), 5.0); noodle(o, T(0, 0, 0.5) @ S(1.4), {'face': SHOCK if t > X('Noodle.', L27) else HAM, 'arms': 0.3}, t=t)
    mayor(o, 1.8, -0.2, t, SMUG, dict(aR=-1.6, eR=0.0), yaw=-0.6)
    return o, cam((-0.4, 1.4, 5.6), (0.5, 1.5, 0), (-0.3, 1.2, 4.6), (0.4, 1.0, 0), k_(t, L27, L28), fov=48, t=t), DUSK, {}
def s53(t):   # and Noodle never laughs: deadpan close-up
    o = []; bright_town(o); return ncu(o, t, 99, 99, DUSK, d0=2.1, d1=1.6, flat=True)
def s54(t):   # so I tell him jokes all night: Milo on his knees with a joke book, Noodle flat
    o = []; bright_town(o); Hd = milo(o, 0, 0, t, YELL if talking(t, L29, W_BEC) else GRIN, dict(kL=1.5, kR=1.5, lL=1.5, lR=-0.2, aR=-1.6 - 0.4 * math.sin(t * 8), eR=0.3), yaw=0.7, nood=None, root=T(-0.6, -0.55, 0) @ RY(0.7))
    noodle(o, T(0.9, 0, 0.6) @ RY(-0.6) @ S(1.2), {'face': HAMFLAT}, t=t)
    for i in range(3): sph(o, T(0.1 + 0.25 * i, 2.4 + 0.1 * math.sin(t * 6 + i), 0.5) @ S(0.06), YEL, 0.5, 1.0, shadow=False)
    return o, cam((0.6, 1.9, 5.0), (0.2, 1.3, 0.2), (0.5, 1.8, 4.2), (0.2, 1.3, 0.2), k_(t, L29, W_BEC), fov=46, t=t), dict(ENV_NIGHT, sunc=hexc('#AEB8FF', 2.3)), {}
def s55(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_LAUGH1 - .1, s02), (L2 - .08, s03), (W_BAN - .1, s04), (L3 - .08, s05), (W_GR - .08, s06), (W_TALL3 - .1, s07), (L4 - .08, s08), (W_HAT - .1, s09),
        (L5 - .08, s10), (W_DROPS - .1, s11), (L6 - .08, s12), (W_DUNK - .1, s13), (HU - .08, s14), (HU + 1.3, s15), (L8 - .1, s16), (W_TOO - .08, s17), (W_SO8 - .08, s18),
        (N1 - .1, s19), (W_FUN - .1, s20), (L10 - .08, s21), (W_GIANT - .1, s22), (L11 - .08, s23), (L11b - .08, s24), (L11c - .08, s25), (L12 - .08, s26), (W_SHORT - .08, s27),
        (W_OUT - .05, s28), (L13 + .5, s29), (W_I13 - .08, s30), (L14 - .08, s31), (W_HOUSE14 - .1, s32), (HEL - .1, s33), (L16 - .1, s34), (N2 - .1, s35), (L18 - .1, s36),
        (L19 - .08, s37), (W_RIGHT - .08, s38), (PAT - .08, s39), (L21 - .08, s40), (L22 - .08, s41), (W_T1 - .08, s42), (W_T2 - .08, s43), (W_T3 - .08, s44), (L23 - .08, s45),
        (W_AND23 - .08, s46), (L24 - .08, s47), (W_BUT24 - .08, s48), (L25 - .08, s49), (PAPA - .08, s50), (PAPA + 1.45, s51), (L27 - .08, s52), (L28 - .08, s53), (L29 - .08, s54),
        (W_BEC - .1, s55)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SHORTEST ONE', 'GETS BANNED']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['laugh,'], ['taller.'], ['banned'], ['house.'], ['clouds.'], ['chimneys.'], ['tower.'], ['tiny.'], ['size.'], ['stick.'], ['Out!'], ['knees.'], ['heads.'],
               ['Tiny.'], ['pants.'], ['snort.'], ['up!'], ['tower!'], ['lid,'], ['shoulders.'], ['tall!'], ['sang.'], ['Noodle.'], ['laughs.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 26
