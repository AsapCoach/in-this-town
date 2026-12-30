"""Episode 44 (flu day in the town library; new library set: tall bookshelves full of colourful books, long reading tables with green
lamps, windows, a ceiling that can blow off, plus the library building on the snowy main street and the moon): in this town, if you
sneeze, your money goes to whoever says bless you. Frame 1: Milo's big face in the packed library; FIRST_HIT 0.3 s: the kid next to
him sneezes, ACHOO, and his coins fly out of his pockets to the old man who says bless you.
Montage: Grandma sneezed once, now the bus driver has a yacht; the baker sneezed, now his cat owns the bakery (cat in a chef hat);
the mailman wears a clothespin on his nose all day; nobody ever sneezes. Flu day at the library: three hundred red runny noses.
Milo (player skin) never sneezes, "a player stays cool"; Noodle: "Bro. Your nose is twitching." Mayor Hush walks in with a giant
pepper shaker, shakes it over everybody and yells bless you, bless you! Dan sneezes so hard his basketball dribbles by itself
({huss} at 26.9 s, inside the story); every coin in town flies to the mayor, he gets so rich he gets round. Milo holds his sneeze in,
his head blows up like a balloon bigger than the library, ACHOO: the roof blows off and every book flies to the moon ({helly}).
The mayor says bless you and gets Milo's gold chain, but the sneeze blew his pepper right back in his face: ACHOO, three hundred
people yell bless you at once, his money explodes and rains on everybody; the bunny gets a coin on the nose ({patryk}); party in the
roofless library, the potato sings ({papa_fritas}). Backfire: Milo's nose still tickles every second; Noodle: "Bro. Here's a
clothespin." Milo holds his nose all day like the mailman, because... -> line 1.
Mayor episode (ep41 had him, ep42/43 not); the mayor loses by his own rule, Milo's sneeze saves the town, then the backfire."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
import kit as _kit
import cast as _cast
import world as _wd
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF')
STEEL = C('#C9CED8'); WOOD = C('#B9824A'); DWOOD = C('#6B4226'); CREAMW = C('#F2E3C6'); BLUE = C('#3B7BE2'); PEPPER = C('#3A3530')
ORANGE = C('#F2A03A'); GLASS = C('#E6EEF6'); SNEEZE = C('#E8F4FF'); NOSE = C('#FF4B4B'); MOONC = C('#F3F0DC')
BOOKC = [C(h) for h in ('#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A7A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['driver'] = dict(CHARS['adult1'], shirt=C('#FFFFFF'), pants=C('#24345A'), hair=C('#3A2A1A'), hairstyle='short', face=GRIN)
CHARS['oldman'] = dict(CHARS['adult1'], shirt=C('#7A9A4A'), pants=C('#4A4A55'), hair=C('#E4E4EA'), hairstyle='short', face=GRIN)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15)); DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_YOUR = X('your'); L2 = X('One'); W_GONE = X('gone'); L3 = X('Grandma'); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_ALL = X('All'); L6 = X('So'); W_EVER = X('Ever', L6)
L7 = X('Today'); W_THREE7 = X('Three', L7); L8 = X('Me?'); W_A8 = X('A', L8); N1 = X('Bro.'); W_NOSE9 = X('nose', N1)
L10 = X('Then'); W_GIANT = X('giant'); L11 = X('He', W_GIANT); W_BLESS11 = X('bless', L11); L12 = X('Dan'); W_BALL = X('basketball')
HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1); L13 = X('Every', HU3); W_HE13 = X('He', L13); W_ROUND = X('round')
L14 = X('Then', W_HE13); W_I14 = X('I', L14); L15 = X('My', W_I14); W_BIG = X('bigger'); A1 = X('Achoo!', W_BIG); W_EVERY16 = X('every', A1)
W_MOON = X('moon'); HEL = X('What'); L17 = X('The', HEL); W_GOLD = X('gold'); L18 = X('But', W_GOLD); W_FACE = X('face', L18)
A2 = X('Achoo!', L18); W_PEOPLE = X('people', A2); L20 = X('His', A2); W_RAIN = X('rained'); L21 = X('The', W_RAIN); W_COIN21 = X('coin', L21)
PAT = X('Patryk!'); L22 = X('Party'); W_POT = X('potato'); PAPA = X('Papa'); L23 = X('But', PAPA); W_EVERY23 = X('Every', L23)
N2 = X('Bro.', L23); W_CLOTH = X('clothespin', N2); L25 = X('So', W_CLOTH); W_ALL25 = X('all', L25); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
def pnose(o, H, s=1.0): sph(o, H @ T(0, -0.05, 0.36) @ S(0.08 * s, 0.07 * s, 0.05 * s), NOSE, 0.7, 0.25)
def person_n(o, x, z, i, t, nose=True, pin=False, tissue=False, **kw):
    """crowd person with a red runny nose"""
    mini(o, x, z, i, t, **kw)
    if nose or pin or tissue:
        H = mhead(x, z, i, kw.get('yaw', 0.0), kw.get('jump', 0.0), kw.get('nod', 0.0), kw.get('lean', 0.0), kw.get('tilt', 0.0), kw.get('y', 0.0))
        if nose: pnose(o, H)
        if pin: clothespin(o, H)
        if tissue: box(o, H @ T(0.12, -0.12, 0.4) @ RZ(0.3), 0.14, 0.12, 0.02, PAPER, 0.02, 0.2)
def clothespin(o, H, s=1.0):
    for q in (-1, 1): box(o, H @ T(q * 0.05 * s, -0.04, 0.44 * s) @ RZ(q * 0.12), 0.035 * s, 0.13 * s, 0.05 * s, C('#D9A56A'), 0.02, 0.3)
    box(o, H @ T(0, -0.06, 0.42 * s), 0.1 * s, 0.03 * s, 0.04 * s, STEEL, 0.01, 0.8)
NOCHAIN = [False]
_pt = _cast.player_torso
def _player_torso(o, Tor):
    if not NOCHAIN[0]: return _pt(o, Tor)
    n0 = len(o); _pt(o, Tor); g = tuple(_wd.GOLD)
    o[n0:] = [ob for ob in o[n0:] if tuple(ob.col) != g]
_cast.player_torso = _player_torso
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, chain=True, head=1.0, nose=False, pin=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    ho = None if head == 1.0 else T(0, 0.34 * (head - 1), 0) @ S(head)
    NOCHAIN[0] = not chain; Hd = person(o, 'milo', 'milo', M, P, t, nose=nose, head_off=ho); NOCHAIN[0] = False
    if pin: clothespin(o, Hd)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, nose=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t, nose=nose)
    if who.startswith('mail'): box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'driver':
        cyl(o, Hd @ T(0, 0.42, 0) @ S(0.42, 0.1, 0.42), PAPER, 0.4); box(o, Hd @ T(0, 0.34, 0.42), 0.3, 0.03, 0.12, INK, 0.02, 0.5)
        box(o, Hd @ T(0, 0.45, 0.4), 0.1, 0.06, 0.02, GOLD, 0.01, 0.9)
    return Hd, M, P
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0, rnd=0.0):
    M = T(x, y, z) @ RY(yaw) @ S(1 + rnd, 1 + 0.08 * rnd, 1 + rnd); P = {**idle(t, x), 'face': face, **(pose or {})}
    Hd = person(o, 'mayor', 'mayor', M, P, t)
    return Hd, M, P
def coin(o, M, s=1.0): cyl(o, M @ RX(math.pi / 2) @ S(0.13 * s, 0.025 * s, 0.13 * s), GOLD, 0.95, 0.15)
def coins_fly(o, p, q, t, t0, n=8, dur=0.7, s=1.0, h=2.0, seed=0):
    d = t - t0
    if d < 0: return
    for i in range(n):
        u = cl((d - 0.04 * i) / dur)
        if u <= 0 or u >= 1: continue
        x = p[0] + (q[0] - p[0]) * u + 0.3 * math.sin(i * 2.1 + seed) * math.sin(math.pi * u); z = p[2] + (q[2] - p[2]) * u
        y = p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u)
        coin(o, T(x, y, z) @ RY(u * 9 + i) @ RX(u * 5), s)
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def sneeze_fx(o, H, t, t0, s=1.0, dur=0.55, seed=1):
    """ACHOO: a spray cone out of the nose along the head's forward axis"""
    d = t - t0
    if d < 0 or d > dur: return
    u = d / dur; c = np.array(pt(H, (0, -0.08, 0.4))); f = np.array(H[:3, 2], 'f4'); f = f / (np.linalg.norm(f) + 1e-6)
    sd = np.cross(f, np.array([0, 1, 0], 'f4')); sd = sd / (np.linalg.norm(sd) + 1e-6); up = np.cross(sd, f)
    r = random.Random(seed)
    for i in range(16):
        a = r.uniform(0, 6.28); w = r.uniform(0.1, 0.55); l = (0.3 + 2.4 * eout(u) * r.uniform(0.6, 1.0)) * s
        p = c + f * l + (sd * math.cos(a) + up * math.sin(a)) * w * l * 0.6
        sph(o, T(*p) @ S((0.13 * (1 - u) + 0.03) * s), SNEEZE, 0.3, 0.5, shadow=False)
    rayburst(o, tuple(c + f * 0.2), t, t0, C('#FFFFFF'), 0.9 * s, 0.3)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.45): return 0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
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
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.25 * arm, 0.17 + 0.12 * arm) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, extra=None):
    B = noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if extra: extra(B)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def shaker(o, M, s=1.0, full=1.0):
    """giant pepper shaker (cap at +y)"""
    cyl(o, M @ T(0, 0.55 * s, 0) @ S(0.36 * s, 0.55 * s, 0.36 * s), GLASS, 0.9)
    cyl(o, M @ T(0, 0.5 * s * full, 0) @ S(0.3 * s, 0.48 * s * full, 0.3 * s), PEPPER, 0.3)
    cyl(o, M @ T(0, 1.15 * s, 0) @ S(0.38 * s, 0.08 * s, 0.38 * s), STEEL, 0.9)
    sph(o, M @ T(0, 1.22 * s, 0) @ S(0.37 * s, 0.25 * s, 0.37 * s), STEEL, 0.9)
    for i in range(6):
        a = i * 1.047; sph(o, M @ T(0.18 * s * math.cos(a), 1.45 * s, 0.18 * s * math.sin(a)) @ S(0.04 * s), INK, 0.3, shadow=False)
def pepper(o, c, t, w=4.0, n=40, seed=3, h=5.0, rate=0.9, k=1.0):
    if k <= 0: return
    r = random.Random(seed)
    for i in range(int(n * k)):
        u = (t * rate + r.random()) % 1.0
        sph(o, T(c[0] + r.uniform(-w, w) * (0.3 + 0.7 * u), c[1] - h * u, c[2] + r.uniform(-w, w) * 0.6 * (0.3 + 0.7 * u)) @ S(0.05 + 0.03 * (i % 2)), PEPPER, 0.2, shadow=False)
def cat(o, M, t, face=SMUG, hat=True):
    sph(o, M @ T(0, 0.35, 0) @ S(0.3, 0.33, 0.26), ORANGE, 0.35)
    H = M @ T(0, 0.86, 0.05); box(o, H, 0.27, 0.23, 0.22, ORANGE, 0.12, 0.35, face=face)
    for q in (-1, 1): cone(o, H @ T(q * 0.16, 0.26, 0) @ RZ(-q * 0.25) @ S(0.08, 0.15, 0.05), ORANGE, 0.3); sph(o, M @ T(q * 0.13, 0.05, 0.16) @ S(0.08, 0.05, 0.1), ORANGE, 0.3)
    box(o, M @ T(0.3, 0.5, -0.2) @ RZ(-0.6 + 0.2 * math.sin(t * 4)) @ T(0, 0.25, 0), 0.05, 0.28, 0.05, ORANGE, 0.04, 0.3)
    for q in (-1, 1): box(o, H @ T(q * 0.2, -0.05, 0.23) @ RZ(q * 0.15), 0.12, 0.006, 0.004, INK, 0.003, 0.2, shadow=False)
    if hat: cyl(o, H @ T(0, 0.3, 0) @ S(0.2, 0.08, 0.2), PAPER, 0.2); sph(o, H @ T(0, 0.48, 0) @ S(0.26, 0.17, 0.26), PAPER, 0.2)
def yacht(o, M, t):
    R = M @ RZ(0.03 * math.sin(t * 2))
    box(o, R @ T(0, 0.7, 0), 1.4, 0.45, 3.0, PAPER, 0.2, 0.6); box(o, R @ T(0, 0.35, 0), 1.3, 0.12, 2.9, BLUE, 0.06, 0.5)
    cone(o, R @ T(0, 0.7, 3.2) @ RX(math.pi / 2) @ S(1.4, 0.6, 0.45), PAPER, 0.6)
    box(o, R @ T(0, 1.45, -0.6), 0.9, 0.35, 1.1, PAPER, 0.12, 0.6)
    for z in (-1.1, -0.6, -0.1): box(o, R @ T(0.91, 1.5, z), 0.01, 0.12, 0.18, C('#8FD0FF'), 0.01, 0.9, shadow=False)
    cyl(o, R @ T(0, 3.2, 0.6) @ S(0.06, 2.2, 0.06), STEEL, 0.8)
    box(o, R @ T(0, 3.0, 1.3) @ RX(-0.25), 0.02, 1.7, 0.75, C('#FFF6DC'), 0.01, 0.3)
    for z in (-2.2, 2.2):
        for q in (-1, 1): cyl(o, R @ T(q * 1.2, 0.3, z) @ RZ(math.pi / 2) @ S(0.3, 0.12, 0.3), INK, 0.4)
def busstop(o, x, z):
    cyl(o, T(x, 1.4, z) @ S(0.05, 1.4, 0.05), STEEL, 0.8); box(o, T(x, 2.9, z), 0.35, 0.35, 0.04, BLUE, 0.04, 0.5)
    box(o, T(x, 2.9, z + 0.05), 0.2, 0.06, 0.01, PAPER, 0.01, 0.3, shadow=False)
    box(o, T(x + 0.9, 0.5, z - 0.1), 0.8, 0.05, 0.25, WOOD, 0.03, 0.3)
    for q in (-1, 1): box(o, T(x + 0.9 + q * 0.7, 0.25, z - 0.1), 0.04, 0.25, 0.2, STEEL, 0.02, 0.6)
def book(o, M, i, s=1.0): box(o, M, 0.28 * s, 0.38 * s, 0.07 * s, BOOKC[i % 8], 0.03, 0.4); box(o, M @ T(0, 0, 0.072 * s), 0.24 * s, 0.34 * s, 0.004, PAPER, 0.01, 0.2, shadow=False)

# ---------- the library: camera looks towards -z; tables at z = -0.8 and -3.8; shelves on the back wall at z = -7.8
TABLES = [(x, z) for z in (-0.8, -3.8) for x in (-3.9, 0.0, 3.9)]
SHELVES = (-5.6, -2.8, 0.0, 2.8, 5.6)
def library(o, t, roof=0.0, wob=0.0, books=1.0, tables=True, seed_b=0):
    ground(o, T(0, -0.1, 0) @ S(16, 0.1, 16), WOOD, checker=0.9, gloss=0.35)
    box(o, T(0, 3.4, -8.25), 8.0, 3.4, 0.15, CREAMW, 0.02, 0.1)
    for q in (-1, 1):
        box(o, T(q * 7.9, 3.4, -1.0), 0.15, 3.4, 7.3, C('#BFE3D9'), 0.02, 0.1, shadow=False)
        for z in (-5.0, -1.5, 2.0):
            box(o, T(q * 7.72, 3.6, z), 0.04, 1.3, 0.9, PAPER, 0.02, 0.2, shadow=False); box(o, T(q * 7.68, 3.6, z), 0.04, 1.15, 0.78, C('#9FDCFF'), 0.02, 0.8, 0.7, shadow=False)
    for si, x in enumerate(SHELVES):
        box(o, T(x, 2.75, -7.85), 1.32, 2.75, 0.38, DWOOD, 0.03, 0.3)
        for r in range(5):
            y = 0.55 + 1.02 * r; box(o, T(x, y - 0.06, -7.6), 1.22, 0.04, 0.3, C('#8B5A2B'), 0.02, 0.3, shadow=False)
            for b in range(5):
                j = si * 25 + r * 5 + b
                if (j * 7 + seed_b) % 11 / 11.0 >= books: continue
                hb = 0.33 + 0.08 * ((j * 3) % 3)
                box(o, T(x - 0.96 + 0.48 * b, y + hb, -7.55 + 0.02 * wob * math.sin(t * 30 + j)), 0.2, hb, 0.24, BOOKC[(j * 5) % 8], 0.03, 0.35, shadow=False)
    if tables:
        for x, z in TABLES:
            box(o, T(x, 1.0, z), 1.6, 0.06, 0.62, WOOD, 0.03, 0.4)
            for sx in (-1.4, 1.4):
                for sz in (-0.48, 0.48): box(o, T(x + sx, 0.5, z + sz), 0.05, 0.5, 0.05, DWOOD, 0.02, 0.4)
            cyl(o, T(x + 0.9, 1.35, z) @ S(0.03, 0.3, 0.03), GOLD, 0.9); sph(o, T(x + 0.9, 1.68, z) @ S(0.26, 0.12, 0.2), C('#2E8B57'), 0.7, 0.3)
            book(o, T(x - 0.6, 1.08, z) @ RX(-math.pi / 2 + 0.15) @ RZ(0.3), 3 + int(x))
    if roof < 1.0:
        ry = 30.0 * eout(roof); box(o, T(0, 6.85 + ry, -1.0) @ RZ(roof * 0.7) @ RX(roof * 0.4), 8.1, 0.15, 7.6, C('#FFF6E6'), 0.02, 0.1, shadow=False)
        for x in (-3.9, 0.0, 3.9):
            for z in (-0.8, -3.8): cyl(o, T(x, 6.45 + ry, z) @ S(0.3, 0.2, 0.3), C('#FFF1C8'), 0.3, 1.6, shadow=False)
def ROWS(x0=-5.4, x1=5.4, rows=(0.5, -1.9, -2.9, -4.9, -5.9), dx=1.2, seed=1):
    r = random.Random(seed); sp = []
    for j, z in enumerate(rows):
        n = int((x1 - x0) / dx) + 1
        for i in range(n): sp.append((x0 + i * dx + (dx / 2 if j % 2 else 0) + r.uniform(-.2, .2), z + r.uniform(-.15, .15)))
    return [p for p in sp if p[0] <= x1 + 0.3]
def libcrowd(o, t, spots, fn=None, face=None, seed=0, nose=True, keep=None, camz=9.0, camx=0.5):
    for i, (x, z) in enumerate(spots):
        if keep and not keep(x, z): continue
        d = dict(face=face if face is not None else [WINCE, NEUTRAL, SIDEEYE, SAD][i % 4], yaw=0.6 * math.atan2(camx - x, camz - z), nod=0.04 * math.sin(t * 2 + i))
        if fn: d.update(fn(i, x, z) or {})
        nz = d.pop('nose', nose); pin = d.pop('pin', False); tis = d.pop('tissue', i % 5 == 2)
        person_n(o, x, z, seed + i, t, nose=nz, pin=pin, tissue=tis, **d)
FRONT = lambda x, z: not (abs(x) < 1.8 and z > -0.5)
SP_MAIN = ROWS(seed=1)
# ---------- the library building on the main street (exterior) + the moon
LZ = -9.0
def lib_ext(o, t, roof=0.0, shake=0.0):
    bright_town(o, depth=3, near=1)
    box(o, T(0, 2.6, LZ), 4.6, 2.6, 3.0, CREAMW, 0.05, 0.2)
    for i in range(6): cyl(o, T(-3.6 + 1.44 * i, 2.2, LZ + 3.4) @ S(0.24, 2.2, 0.24), PAPER, 0.4)
    for k in range(3): box(o, T(0, 0.12 + 0.12 * k, LZ + 4.4 - 0.35 * k), 4.4, 0.12, 0.6, C('#E8E2D6'), 0.02, 0.2)
    box(o, T(0, 1.4, LZ + 3.05), 0.8, 1.3, 0.05, DWOOD, 0.04, 0.4)
    box(o, T(0, 4.55, LZ + 3.5), 4.7, 0.18, 0.5, PAPER, 0.04, 0.3)
    box(o, T(0, 4.9, LZ + 3.55), 2.4, 0.22, 0.05, BLUE, 0.03, 0.4)
    for i in range(7): box(o, T(-1.8 + 0.6 * i, 4.9, LZ + 3.61), 0.18, 0.12, 0.01, PAPER, 0.01, 0.3, shadow=False)
    ry = 40.0 * eout(roof); M = T(0, 5.2 + ry, LZ + 0.5) @ RZ(roof * 1.2) @ RX(roof * 0.6)
    for q in (-1, 1): box(o, M @ T(q * 2.4, 0.95, 0) @ RZ(-q * 0.38), 2.65, 0.16, 3.6, C('#C0392B'), 0.05, 0.3)
    for i in range(4):
        for q in (-1, 1): box(o, T(q * 4.0, 2.1 + 1.6 * (i % 2), LZ + 3.04 - 0.0), 0.3, 0.45, 0.04, C('#9FDCFF'), 0.02, 0.8, 0.5, shadow=False) if i < 2 else None
def moon(o, c=(5.0, 34.0, -70.0), R=9.0, books=0.0, face=True):
    sph(o, T(*c) @ S(R), MOONC, 0.2, 0.55, shadow=False)
    for i, (dx, dy, rr) in enumerate(((-3, 3, 1.6), (2.5, -2.5, 1.2), (4, 3.5, 0.9), (-2, -4, 1.0))):
        sph(o, T(c[0] + dx, c[1] + dy, c[2] + math.sqrt(max(0.0, R * R - dx * dx - dy * dy)) - 0.4) @ S(rr, rr, 0.3), C('#DCD6B8'), 0.2, 0.4, shadow=False)
    n = int(26 * books); r = random.Random(4)
    for i in range(n):
        a = r.uniform(-1.2, 1.2); b = r.uniform(-1.0, 1.0)
        d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)], 'f4')
        p = np.array(c) + d * R * 0.98
        book(o, T(*p) @ RY(a) @ RX(-b) @ T(0, 0, 0.3) @ RZ(r.uniform(-1, 1)), i, 4.0)

# ================= shots
SNZ = (1.15, 2.2)      # the sneezing kid next to Milo in shot 1 (x, z)
OLD = (-1.6, 1.4)      # the old man who says bless you
def s01(t):   # FRAME 1: Milo's big face in the packed library; 0.3 s: the kid next to him sneezes, ACHOO, coins fly to the old man
    o = []; library(o, t); hit = t > FIRST_HIT
    libcrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 2 else [WINCE, NEUTRAL, SIDEEYE][i % 3]))
    Hk, Mk, Pk = body(o, 'kid1', SNZ[0], SNZ[1], t, YELL if hit else WINCE, dict(nod=-0.25 if t < FIRST_HIT else 0.35 * pulse(t, FIRST_HIT, .4), lean=0.2 * pulse(t, FIRST_HIT, .4)), yaw=-0.5, nose=True)
    sneeze_fx(o, Hk, t, FIRST_HIT, 1.2)
    if hit:
        for q in (-1, 1): box(o, Mk @ T(q * 0.42, 1.0, 0.1), 0.08, 0.14, 0.12, PAPER, 0.03, 0.2)          # empty pockets turned out
    Ho, Mo, Po = body(o, 'oldman', OLD[0], OLD[1], t, STAR if t > FIRST_HIT + .35 else GRIN, dict(aL=-1.6, eL=0.5, aR=-1.6, eR=0.5), yaw=0.5)
    coins_fly(o, (SNZ[0], 1.3, SNZ[1]), (OLD[0], 1.7, OLD[1] + 0.4), t, FIRST_HIT + .05, 10, 0.6, h=1.2)
    milo(o, 0.0, 3.9, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.2, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, (OLD[0], 2.9, OLD[1] + 0.4), t, FIRST_HIT + .4, 1.2)
    return o, cam((0.6, 2.45, 8.9), (0.4, 2.7, 0.0), (0.6, 2.45, 8.5), (0.4, 2.7, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...your money goes to whoever says bless you: close on the old man, coins land in his hands, STAR
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=2), face=VSHOCK)
    Ho, Mo, Po = body(o, 'oldman', 0.0, 1.0, t, STAR, dict(aL=-1.5, eL=0.6, aR=-1.5, eR=0.6), nose=False)
    for i in range(int(10 * k_(t, W_YOUR - .1, L2 - .3))): coin(o, Mo @ T(-0.2 + 0.05 * (i % 6), 1.5 + 0.04 * (i // 6), 0.62) @ RX(-1.3), 1.0)
    coins_fly(o, (2.5, 1.5, 1.5), (0.0, 1.6, 1.6), t, W_YOUR - .2, 8, 0.5, h=0.8, seed=2)
    dingfx(o, pt(Ho, (0, 0.6, 0.3)), t, X('bless') + .1, 1.4)
    return o, close((0.0, 1.0), 4.0, 3.4, k_(t, W_YOUR - .1, L2), t, h=2.05), ROOM, {}
def s03(t):   # one tiny achoo: extreme close on the kid's tiny sneeze, a little puff
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9,), seed=3), face=SIDEEYE)
    Hk, Mk, Pk = body(o, 'kid2', 0.0, 1.0, t, WINCE if t < X('achoo,') else YELL, dict(nod=0.2 * pulse(t, X('achoo,'), .3)), nose=True)
    sneeze_fx(o, Hk, t, X('achoo,'), 0.55)
    return o, close((0.0, 1.0), 2.9, 2.5, k_(t, L2 - .1, W_GONE), t, h=2.1), ROOM, {}
def s04(t):   # ...and it's gone: her purse and coins fly away, empty pockets, CRY
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=4), face=GRIN)
    Hk, Mk, Pk = body(o, 'kid2', 0.0, 1.0, t, CRY, dict(aL=-0.6, aR=-0.6, sL=0.3, sR=0.3), nose=True)
    for q in (-1, 1): box(o, Mk @ T(q * 0.42, 1.0, 0.1), 0.08, 0.14, 0.12, PAPER, 0.03, 0.2)
    u = k_(t, W_GONE - .2, W_GONE + .5)
    if u < 1: box(o, T(*arc_p((0.3, 1.2, 1.4), (-3.0, 3.5, -2.0), u, 1.0)) @ RZ(u * 7), 0.25, 0.18, 0.08, C('#FF6FA8'), 0.06, 0.5)
    coins_fly(o, (0.3, 1.2, 1.4), (-3.0, 3.0, -2.0), t, W_GONE - .25, 10, 0.6, h=1.0, seed=4)
    return o, cam((0.5, 2.2, 5.2), (0, 1.8, 0.5), (0.45, 2.2, 4.7), (0, 1.8, 0.5), k_(t, W_GONE - .1, L3), fov=50, t=t), ROOM, {}
def street(o, t): bright_town(o, depth=3, near=1)
def s05(t):   # Grandma sneezed once: at the bus stop, ACHOO, coins fly to the bus driver
    o = []; street(o, t); busstop(o, -1.3, -0.6); sn = X('sneezed', L3) + .15
    Hd, M, P = body(o, 'granny', 0.0, 0.0, t, YELL if t > sn else WINCE, dict(nod=0.3 * pulse(t, sn, .4)), yaw=0.5, nose=True)
    sneeze_fx(o, Hd, t, sn, 1.0); body(o, 'driver', 2.0, -0.6, t, STAR if t > sn + .3 else GRIN, dict(aL=-1.5, eL=0.5, aR=-1.5, eR=0.5), yaw=-0.5)
    coins_fly(o, (0, 1.3, 0.2), (2.0, 1.7, -0.2), t, sn + .05, 10, 0.55, h=1.0)
    return o, cam((0.9, 2.4, 6.2), (0.8, 2.0, 0), (0.8, 2.4, 5.6), (0.8, 2.0, 0), k_(t, L3, W_NOW3), fov=50, t=t, shake=0.03 * pulse(t, sn, .3)), DAY, {}
def s06(t):   # now the bus driver has a yacht: on the street, the driver on a shiny yacht on wheels, waves, Grandma sad
    o = []; street(o, t); yacht(o, T(0.6, 0.0, -1.5), t)
    body(o, 'driver', 0.6, -1.0, t, STAR, dict(aR=-2.7, sR=0.3, eR=0.2 + 0.3 * math.sin(t * 9)), y=1.15)
    body(o, 'granny', -2.2, 1.6, t, SAD, dict(nod=0.2), yaw=0.5)
    dingfx(o, (0.6, 4.6, -0.6), t, X('yacht.') - .05, 1.8)
    return o, cam((5.6, 2.8, 6.4), (0.4, 1.9, -1.0), (5.0, 2.9, 5.8), (0.4, 2.0, -1.0), k_(t, W_NOW3, L4), fov=52, t=t), DAY, {}
def bakery(o, t):
    street(o, t); box(o, T(0, 0.55, 0.9), 1.7, 0.55, 0.45, C('#FF9FC0'), 0.06, 0.4); box(o, T(0, 1.12, 0.9), 1.8, 0.04, 0.5, PAPER, 0.02, 0.4)
    box(o, T(0, 2.0, -1.2), 2.6, 2.0, 0.15, C('#FFE3C6'), 0.03, 0.2)
    for i in range(5): sph(o, T(-1.6 + 0.8 * i, 2.4, -1.0) @ S(0.32, 0.18, 0.18), C('#C98A4A'), 0.4)
    box(o, T(0, 4.1, -1.0), 2.8, 0.3, 0.4, C('#FF6FA8'), 0.04, 0.4)
def s07(t):   # the baker sneezed: into the flour, a big white cloud
    o = []; bakery(o, t); sn = X('sneezed.', L4) + .1
    Hd, M, P = body(o, 'baker', 0.0, -0.1, t, YELL if t > sn else WINCE, dict(aL=-1.2, eL=0.8, aR=-1.2, eR=0.8, nod=0.3 * pulse(t, sn, .4)), nose=True)
    sneeze_fx(o, Hd, t, sn, 1.0); box(o, T(0.5, 1.35, 0.9), 0.3, 0.25, 0.25, C('#E8DCC8'), 0.08, 0.2)
    d = t - sn
    if d > 0:
        for i in range(12):
            a = i * 0.52; r = 0.2 + 1.4 * eout(cl(d / 0.8)); sph(o, T(0.4 + math.cos(a) * r, 1.6 + 0.6 * math.sin(a) * r + 0.3 * d, 0.9) @ S(0.3 + 0.2 * (i % 3)), PAPER, 0.1, 0.4, shadow=False)
    coins_fly(o, (0, 1.4, 0.3), (1.4, 1.4, 1.3), t, sn + .1, 8, 0.5, h=0.8)
    return o, cam((0.4, 2.3, 5.4), (0, 2.0, 0), (0.35, 2.3, 4.9), (0, 2.1, 0), k_(t, L4, W_NOW4), fov=50, t=t), DAY, {}
def s08(t):   # now his cat owns the bakery: the cat in a chef hat on the counter, smug, a coin pile; the baker mops the floor
    o = []; bakery(o, t); cat(o, T(0.0, 1.16, 0.9) @ S(1.3), t, SMUG)
    for i in range(9): coin(o, T(0.9 + 0.05 * (i % 3), 1.2 + 0.05 * i, 1.0) @ RX(-math.pi / 2) @ RX(math.pi / 2), 1.0)
    body(o, 'baker', -1.9, 1.6, t, SAD, dict(aL=-0.8, aR=-0.8, eL=0.4, eR=0.4, lean=0.3), yaw=0.4)
    dingfx(o, (0.0, 2.9, 1.2), t, X('owns') - .05, 1.2)
    return o, close((0.0, 0.9), 3.6, 3.1, k_(t, W_NOW4, L5), t, h=2.25), DAY, {}
def s09(t):   # the mailman wears a clothespin on his nose: walking with his mail bag, a big wooden clothespin
    o = []; street(o, t); z = -0.5 + 0.6 * k_(t, L5, W_ALL)
    Hd, M, P = body(o, 'mail', 0.0, z, t, WINCE, dict(walk(t, 7, 0.35)), nose=False); clothespin(o, Hd, 1.3)
    box(o, M @ T(0.55, 1.0, 0.0) @ RZ(0.2), 0.12, 0.3, 0.32, C('#8B5A2B'), 0.05, 0.3)
    dingfx(o, pt(Hd, (0, 0, 0.6)), t, X('clothespin') + .1, 0.9)
    return o, cam((0.5, 2.3, z + 4.6), (0, 2.0, z), (0.45, 2.3, z + 4.0), (0, 2.05, z), k_(t, L5, W_ALL), fov=50, t=t), DAY, {}
def s10(t):   # all day: close, he tries to whistle, sweat drop, side-eye
    o = []; street(o, t); Hd, M, P = body(o, 'mail', 0.0, 0.0, t, SIDEEYE, dict(tilt=0.08 * math.sin(t * 6))); clothespin(o, Hd, 1.3)
    sph(o, Hd @ T(0.3, 0.25, 0.3) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3, shadow=False)
    return o, close((0.0, 0.0), 3.1, 2.7, k_(t, W_ALL - .1, L6), t, h=2.2), DAY, {}
def s11(t):   # so nobody ever sneezes: the whole street holds its noses, cheeks puffed
    o = []; street(o, t)
    crowd(o, grid(6, 4, 1.4, 1.5, 0.0, 1.5, seed=11), t, fn=lambda i, x, z: dict(face=[WINCE, BLUSH, SIDEEYE][i % 3], arms=0.42, nod=0.05 * math.sin(t * 9 + i)), yaw=0.0)
    return o, cam((0.5, 3.2, 8.0), (0, 1.8, -1.5), (0.4, 3.0, 7.2), (0, 1.8, -1.5), k_(t, L6, W_EVER), fov=52, t=t), DAY, {}
def s12(t):   # Ever.: close, a kid shakes, almost sneezes... and swallows it, gulp
    o = []; street(o, t); u = k_(t, W_EVER - .2, W_EVER + .3)
    Hd, M, P = body(o, 'kid3', 0.0, 0.0, t, WINCE if u < 1 else BLUSH, dict(nod=-0.25 * (1 - u), tilt=0.06 * math.sin(t * 30) * (1 - u), aL=-2.4, aR=-2.4, sL=-0.2, sR=-0.2, eL=1.9, eR=1.9), nose=True)
    return o, close((0.0, 0.0), 2.8, 2.5, k_(t, W_EVER - .1, L7), t, h=2.1), DAY, {}
def s13(t):   # today is flu day at the library: wide over the packed reading room, tissues everywhere
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(1.6, 0.5, -1.9, -2.9, -4.9, -5.9), seed=13), seed=200)
    for i in range(14): box(o, T(-5 + 0.8 * i, 0.04, 3.0 + 0.5 * math.sin(i * 1.7)) @ RY(i), 0.15, 0.03, 0.15, PAPER, 0.03, 0.2)
    return o, cam((0.6, 4.6, 9.5), (0, 1.8, -3.0), (0.5, 4.2, 8.6), (0, 1.8, -3.0), k_(t, L7, W_THREE7), fov=54, t=t), ROOM, {}
def s14(t):   # three hundred runny noses: overhead, a sea of red noses, everybody sniffs
    o = []; library(o, t, tables=False); libcrowd(o, t, ROWS(x0=-6.5, x1=6.5, rows=(2.5, 1.3, 0.1, -1.1, -2.3, -3.5, -4.7, -5.9), dx=1.1, seed=14), seed=300, fn=lambda i, x, z: dict(nod=-0.35 + 0.15 * math.sin(t * 8 + i), yaw=0.0))
    return o, cam((0.4, 6.3, 5.2), (0, 0.6, -2.6), (0.3, 6.1, 4.6), (0, 0.6, -2.6), k_(t, W_THREE7, L8), fov=56, t=t), ROOM, {}
def s15(t):   # me? I never sneeze: low angle, Milo leans on a bookshelf, cool, shades on
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=15), face=SIDEEYE)
    milo(o, 0.0, 1.8, t, SMUG, dict(aL=-0.4, aR=-2.6, eR=2.0, sR=0.5, lean=-0.12), yaw=0.15, nood=HAM)
    return o, cam((0.7, 0.8, 6.4), (0.0, 2.2, 1.8), (0.6, 0.9, 5.8), (0.0, 2.25, 1.8), k_(t, L8, W_A8), fov=50, t=t), ROOM, {}
def s16(t):   # a player stays cool: close, finger guns, wink, the crowd sniffles behind
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9,), seed=16), face=SIDEEYE)
    milo(o, 0.0, 1.8, t, SMUG if math.sin(t * 3) > -0.6 else GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2), nood=HAM)
    return o, close((0.0, 1.8), 3.5, 3.0, k_(t, W_A8, N1), t, h=2.2), ROOM, {}
def s17(t):   # Noodle: "Bro."
    o = []; library(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s18(t):   # ...your nose is twitching: close on Milo, his nose twitches, Noodle points at it
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9,), seed=18), face=VSHOCK)
    tw = 0.08 * math.sin(t * 40) * k_(t, W_NOSE9, W_NOSE9 + .2)
    Hd, M, P = milo(o, 0.0, 1.8, t, SMUG if t < W_NOSE9 + .3 else SIDEEYE, dict(tilt=tw), nood=HAMSHOUT if talking(t, X('Your', N1), X('twitching.') + .3) else HAM, narms=1.2, nscale=0.75, nose=True)
    return o, close((0.0, 1.8), 3.0, 2.5, k_(t, X('Your', N1), L10), t, h=2.25), ROOM, {}
def s19(t):   # then Mayor Hush walked in: low angle, the doors swing open, the mayor strides in with a giant pepper shaker
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=19), face=VSHOCK)
    z = 0.4 + 1.2 * k_(t, L10, W_GIANT + .3); Hd, M, P = mayor(o, 0.0, z, t, SMUG, dict(walk(t, 6, 0.3), aR=-2.9, eR=0.6, sR=0.3))
    shaker(o, M @ T(0.95, 2.3, 0.1) @ RZ(-0.15), 1.4)
    return o, cam((0.6, 0.7, z + 6.2), (0.2, 2.6, z), (0.5, 0.8, z + 5.6), (0.2, 2.7, z), k_(t, L10, W_GIANT), fov=52, t=t), ROOM, {}
def s20(t):   # ...a giant pepper shaker: close on the shaker, bigger than his head, he taps it, a puff of pepper
    o = []; library(o, t); Hd, M, P = mayor(o, 0.0, 1.2, t, GRIN, dict(aR=-2.9, eR=0.6, sR=0.3))
    shaker(o, M @ T(0.95, 2.3, 0.1) @ RZ(-0.15 + 0.1 * pulse(t, W_GIANT + .4, .3)), 1.4)
    pepper(o, (1.2, 5.5, 1.4), t, 0.8, 18, 2, 2.5, k=k_(t, W_GIANT + .3, W_GIANT + .5))
    return o, cam((1.6, 3.2, 6.0), (0.8, 3.1, 1.2), (1.4, 3.3, 5.4), (0.8, 3.2, 1.2), k_(t, W_GIANT - .1, L11), fov=48, t=t), ROOM, {}
def shake_pose(t): return dict(aL=-2.9, aR=-2.9, sL=0.2, sR=0.2, eL=0.3, eR=0.3, bounce=0.05 * abs(math.sin(t * 14)))
def mayor_shaking(o, t, x=0.0, z=0.8, face=GRIN):
    Hd, M, P = mayor(o, x, z, t, face, shake_pose(t))
    shaker(o, M @ T(0, 4.6 + 0.15 * math.sin(t * 28), 0.25) @ RZ(math.pi + 0.3 * math.sin(t * 14)), 1.2)
    return Hd, M
def s21(t):   # he shook it over everybody: wide, pepper snows down on the whole reading room
    o = []; library(o, t); libcrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=[WINCE, YELL, SCARED][i % 3]))
    mayor_shaking(o, t, 0.0, 1.6); pepper(o, (0.0, 6.0, -1.5), t, 5.5, 80, 3, 6.0, 0.7)
    return o, cam((0.6, 3.4, 10.0), (0, 2.6, -1.0), (0.5, 3.5, 9.2), (0, 2.6, -1.0), k_(t, L11, W_BLESS11), fov=54, t=t, shake=0.02), ROOM, {}
def s22(t):   # ...and yelled bless you, bless you!: low angle, the mayor YELLS, sneezes go off all around him, coins fly to him
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -2.9), seed=22), fn=lambda i, x, z: dict(face=YELL if (t * 3 + i) % 2 < 1 else WINCE, nod=0.3 * abs(math.sin(t * 6 + i))))
    Hd, M = mayor_shaking(o, t, 0.0, 1.0, YELL); pepper(o, (0.0, 6.0, -0.5), t, 3.0, 40, 4, 6.0, 0.7)
    for k in range(4): coins_fly(o, (-3.0 + 2.0 * k, 1.8, -1.9), (0.0, 2.4, 1.3), t, W_BLESS11 - .2 + 0.18 * k, 5, 0.5, h=1.4, seed=k)
    return o, cam((0.5, 0.9, 7.2), (0, 3.0, 0.5), (0.4, 1.0, 6.5), (0, 3.1, 0.5), k_(t, W_BLESS11, L12), fov=54, t=t, shake=0.03), ROOM, {}
def s23(t):   # Dan sneezed so hard: Dan sneezes, ACHOO, the ball shoots out of his hands
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=23), face=VSHOCK)
    sn = X('hard,', L12) - .05; Hd, M, P = body(o, 'dan', 0.0, 1.2, t, YELL if t > sn else WINCE, dict(nod=0.4 * pulse(t, sn, .45), lean=0.2 * pulse(t, sn, .45), aR=-1.2, eR=0.6), nose=True)
    sneeze_fx(o, Hd, t, sn, 1.4); u = k_(t, sn, sn + .5)
    ballp(o, (0.7, 1.3 + 1.5 * math.sin(math.pi * u) * (u < 1), 1.6 + 2.0 * u) if u < 1 else (0.7, drib(t), 3.6))
    return o, cam((0.6, 2.3, 6.0), (0, 2.0, 1.4), (0.5, 2.3, 5.4), (0, 2.0, 1.4), k_(t, L12, W_BALL), fov=50, t=t, shake=0.04 * pulse(t, sn, .3)), ROOM, {'flash': .08 * pulse(t, sn, .1)}
def s24(t):   # ...his basketball started dribbling by itself: low, the ball bounces alone, Dan stares
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9,), seed=24), face=VSHOCK)
    body(o, 'dan', -1.0, 0.6, t, VSHOCK, dict(aL=-0.5, aR=-0.5, sL=0.4, sR=0.4), yaw=0.5, nose=True)
    ballp(o, (0.6, drib(t, 0.42), 1.8))
    return o, cam((1.6, 0.6, 5.2), (0.4, 1.3, 1.4), (1.4, 0.7, 4.7), (0.4, 1.4, 1.4), k_(t, W_BALL, HU), fov=50, t=t), ROOM, {}
def huss_room(o, t, per=0.45):
    library(o, t, wob=1.0)
    libcrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, nod=0.2 * math.sin(t * math.pi / per + i), jump=0.18 * abs(math.sin(t * math.pi / per + i))))
def s25(t):   # HUSS 1: low angle on the ball dribbling alone on the beat, Dan dances behind it
    o = []; per = 0.45; huss_room(o, t, per)
    body(o, 'dan', 0, 1.0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'aL': -0.6 + 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per))}, nose=True)
    ballp(o, (0.75, drib(t, per), 1.6))
    return o, cam((-0.6, 0.6, 5.2), (0.1, 2.2, 1.0), (0.5, 0.7, 4.7), (0.1, 2.3, 1.0), k_(t, HU, HU2), fov=52, t=t), ROOM, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s26(t):   # HUSS 2: overhead, the whole library bobs, sneezes pop like popcorn
    o = []; huss_room(o, t); ballp(o, (0.75, drib(t), 1.6))
    for k in range(5):
        tk = HU2 + 0.18 * k; sneeze_fx(o, mhead(SP_MAIN[k * 7][0], SP_MAIN[k * 7][1], k * 7, 0.6 * math.atan2(0.5 - SP_MAIN[k * 7][0], 9 - SP_MAIN[k * 7][1])), t, tk, 0.8, 0.45, k)
    return o, cam((1.5, 6.3, 6.0), (0, 0.8, -2.2), (1.3, 6.1, 5.3), (0, 0.8, -2.2), k_(t, HU2, HU3), fov=56, t=t), ROOM, {}
def s27(t):   # HUSS 3: Milo bobs his head, cool, holding his nose, Noodle bounces
    o = []; huss_room(o, t); per = 0.45
    milo(o, 0.0, 2.2, t, STAR, dict(nod=0.15 * math.sin(t * 2 * math.pi / per), aR=-2.4, eR=1.9, sR=-0.2, aL=-1.4, eL=0.3), nood=HAMSHOUT, narms=1.0, nose=True)
    ballp(o, (1.6, drib(t, per), 1.4))
    return o, close((0.0, 2.2), 4.6, 4.0, k_(t, HU3, L13), t, h=2.2), ROOM, {}
def s28(t):   # every coin in town flew to the mayor: streams of coins from every pocket into the mayor's pockets
    o = []; library(o, t); libcrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=CRY if i % 2 else VSHOCK))
    Hd, M, P = mayor(o, 0.0, 1.8, t, STAR, dict(aL=-1.4, eL=1.0, aR=-1.4, eR=1.0), rnd=0.5 * k_(t, L13, W_HE13))
    for k in range(10):
        p = SP_MAIN[(k * 5) % len(SP_MAIN)]; coins_fly(o, (p[0], 1.8, p[1]), (0.0, 1.9, 2.2), t, L13 - .1 + 0.12 * k, 5, 0.6, h=1.6, seed=k)
    return o, cam((0.6, 3.4, 9.6), (0, 2.2, -0.5), (0.5, 3.2, 8.8), (0, 2.2, -0.5), k_(t, L13, W_HE13), fov=54, t=t), ROOM, {}
def s29(t):   # he got so rich, he got round: the mayor swells into a ball, buttons pop, he rolls
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=29), face=VSHOCK)
    rnd = 0.5 + 1.0 * back(k_(t, W_HE13, W_ROUND + .2)); roll = 0.35 * math.sin(t * 5) * k_(t, W_ROUND, W_ROUND + .3)
    Hd, M, P = mayor(o, 0.0, 1.0, t, STAR if t < W_ROUND else VSHOCK, dict(aL=-0.6, aR=-0.6, sL=0.8, sR=0.8, roll=roll))
    for i in range(6): coin(o, M @ T(-0.5 + 0.2 * i, 1.4 + 0.1 * (i % 2), 0.3) @ RX(-1.4), 1.0)
    return o, cam((0.5, 2.6, 7.6), (0, 2.2, 1.0), (0.4, 2.6, 6.9), (0, 2.2, 1.0), k_(t, W_HE13, L14), fov=52, t=t), ROOM, {}
def s30(t):   # then my nose tickled: extreme close on Milo, nose twitches, eyes go wide
    o = []; library(o, t); tw = 0.1 * math.sin(t * 45) * k_(t, X('tickled.') - .1, X('tickled.') + .1)
    Hd, M, P = milo(o, 0.0, 2.0, t, VSHOCK if t > X('tickled.') else SIDEEYE, dict(tilt=tw, nod=-0.15), nood=VSHOCK, narms=1.0, nose=True)
    return o, close((0.0, 2.0), 2.5, 2.1, k_(t, L14 - .1, W_I14), t, h=2.25), ROOM, {}
def s31(t):   # I held it in: Milo pinches his nose with both hands, cheeks puff, he shakes, the crowd leans in
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-0.2, -1.9), seed=31), fn=lambda i, x, z: dict(face=GRIN, lean=0.25, yaw=0.0))
    milo(o, 0.0, 2.0, t, WINCE, dict(aL=-2.4, aR=-2.4, sL=-0.2, sR=-0.2, eL=1.9, eR=1.9, tilt=0.05 * math.sin(t * 35)), nood=SCARED, head=1.0 + 0.25 * k_(t, W_I14, L15))
    return o, close((0.0, 2.0), 3.6, 3.1, k_(t, W_I14 - .1, L15), t, h=2.3), ROOM, {}
def s32(t):   # my head blew up like a balloon: Milo's head swells huge, the crowd backs off
    o = []; library(o, t); libcrowd(o, t, ROWS(rows=(-1.9, -4.9), seed=32), face=VSHOCK)
    hk = 1.25 + 2.6 * ease(k_(t, L15 - .1, W_BIG - .2))
    milo(o, 0.0, 1.8, t, WINCE, dict(aL=-2.4, aR=-2.4, sL=-0.2, sR=-0.2, eL=1.9, eR=1.9), nood=SCARED, head=hk)
    return o, cam((0.5, 3.0, 8.6), (0, 3.4, 1.8), (0.4, 3.4, 8.4), (0, 3.9, 1.8), k_(t, L15, W_BIG), fov=54, t=t), ROOM, {}
HEADP = (0.0, 5.0, LZ + 0.3)
def big_head(o, t, k, face=WINCE):
    s = 0.5 + 5.0 * k; Hd = T(HEADP[0], HEADP[1] + 0.34 * s, HEADP[2]) @ RZ(0.05 * math.sin(t * 30)) @ S(s)
    draw_head(o, Hd, 'milo', face, t); return Hd
def s33(t):   # ...bigger than the library!: outside on the main street, Milo's giant head bursts up through the roof
    o = []; lib_ext(o, t, roof=0.0); hk = ease(k_(t, W_BIG - .1, A1 - .2)); big_head(o, t, hk)
    crowd(o, grid(5, 2, 1.6, 1.4, 0.0, 3.0, seed=33), t, face=VSHOCK, arms=1.0)
    return o, cam((0.5, 2.6, 13.0), (0, 6.5, LZ), (0.4, 2.4, 12.0), (0, 7.5, LZ), k_(t, W_BIG, A1), fov=58, t=t, shake=0.04), DAY, {}
def s34(t):   # ACHOO!: the giant head sneezes, the roof blows off, books shoot out, flash
    o = []; rk = k_(t, A1 + .05, X('off,', A1) + .4); lib_ext(o, t, roof=rk); Hd = big_head(o, t, 1.0, YELL if t > A1 else WINCE)
    sneeze_fx(o, Hd, t, A1 + .02, 6.0, 0.7)
    r = random.Random(3)
    for i in range(24):
        u = k_(t, A1 + .1 + 0.02 * i, A1 + 1.2 + 0.02 * i)
        if 0 < u < 1: book(o, T(*arc_p((r.uniform(-3, 3), 5.0, LZ + r.uniform(-1, 1)), (r.uniform(-8, 8), 22.0, LZ - 6), u, 3.0)) @ RX(u * 9 + i) @ RZ(u * 4), i, 1.8)
    return o, cam((0.5, 3.0, 15.0), (0, 7.0, LZ), (0.4, 2.8, 16.5), (0, 7.5, LZ), k_(t, A1, W_EVERY16), fov=60, t=t, shake=0.12 * pulse(t, A1 + .05, .6)), DAY, {'flash': .25 * pulse(t, A1 + .02, .15)}
def s35(t):   # ...and every book flew to the moon: looking up, a river of books streams into the sky towards a big moon
    o = []; lib_ext(o, t, roof=1.0); moon(o, books=0.4 * k_(t, W_EVERY16, W_MOON))
    r = random.Random(5)
    for i in range(36):
        u = ((t - W_EVERY16) * 0.6 + i / 36.0) % 1.0
        q0 = (r.uniform(-3, 3), 5.5, LZ); q1 = (5.0 + r.uniform(-4, 4), 34.0 + r.uniform(-4, 4), -62.0)
        book(o, T(*arc_p(q0, q1, u, 4.0)) @ RX(u * 12 + i) @ RZ(u * 5), i, 1.6 + 1.6 * u)
    return o, cam((-2.0, 1.5, 6.0), (2.0, 14.0, -40.0), (-1.8, 1.5, 5.0), (3.0, 20.0, -50.0), k_(t, W_EVERY16, W_MOON), fov=62, t=t), DAY, {}
def s36(t):   # moon: the moon fills the frame, books stuck in it like a pincushion, plop plop
    o = []; moon(o, (0.0, 0.0, 0.0), 9.0, books=0.5 + 0.5 * k_(t, W_MOON - .1, W_MOON + .4))
    for i in range(8):
        u = k_(t, W_MOON - .3 + 0.06 * i, W_MOON + .15 + 0.06 * i)
        if u < 1: book(o, T(-8 + 2 * i, -10 + 12 * u, 18 - 9 * u) @ RX(u * 8), i, 4.0)
    return o, cam((0.0, 0.0, 30.0), (0, 0, 0), (0.0, 0.0, 27.0), (0, 0, 0), k_(t, W_MOON - .1, HEL), fov=50, t=t), dict(ENV_NIGHT, sunc=hexc('#E8EEFF', 2.3)), {}
def s37(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; library(o, t, roof=1.0); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L17), fov=44, t=t, sway=0), ROOM, HELLY
# ---------- the roofless library: blue sky above, books gone, the round mayor
def roofless(o, t, crowd_fn=None, seed=40, spots=None, keep=FRONT):
    library(o, t, roof=1.0, books=0.15, seed_b=3)
    libcrowd(o, t, spots or SP_MAIN, keep=keep, fn=crowd_fn or (lambda i, x, z: dict(face=[VSHOCK, SIDEEYE, WINCE][i % 3])), seed=seed)
SKY = dict(ROOM, sky=hexc('#A8D8FF', 1.0))
def s38(t):   # the mayor said bless you: the round mayor grins, Milo's gold chain flies off Milo's neck onto him
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9, -4.9), seed=38))
    Hd, M, P = mayor(o, 1.1, 0.6, t, GRIN if t < X('bless', L17) else STAR, dict(aR=-1.7, eR=0.5), yaw=-0.4, rnd=1.0)
    Hm, Mm, Pm = milo(o, -1.5, 2.2, t, VSHOCK, dict(aL=-0.6, aR=-0.6), yaw=0.5, nood=VSHOCK, chain=t < W_GOLD - .25)
    u = k_(t, W_GOLD - .25, W_GOLD + .25)
    if 0 < u < 1: tor(o, T(*arc_p(pt(Hm, (0, -0.6, 0.3)), pt(Hd, (0, -0.65, 0.4)), u, 1.2)) @ RX(math.pi / 2 + u * 6) @ S(0.3), GOLD, 0.95)
    return o, cam((0.0, 2.6, 10.2), (-0.1, 2.4, 1.2), (0.0, 2.6, 9.4), (-0.1, 2.4, 1.2), k_(t, L17, W_GOLD), fov=52, t=t), SKY, {}
def s39(t):   # ...and got my gold chain: close on the mayor, the chain lands around his neck, bling
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9,), seed=39))
    Hd, M, P = mayor(o, 0.0, 1.0, t, STAR, dict(aR=-1.5, eR=1.0), rnd=1.0)
    tor(o, Hd @ T(0, -0.62, 0.32) @ RX(math.pi / 2 - 0.3) @ S(0.36, 0.36, 0.36), GOLD, 0.95)
    rayburst(o, pt(Hd, (0, -0.7, 0.6)), t, W_GOLD + .1, GOLD, 1.2, 0.35)
    return o, close((0.0, 1.0), 6.2, 5.6, k_(t, W_GOLD - .1, L18), t, h=2.85), SKY, {}
def s40(t):   # but my sneeze blew his pepper right back: the pepper cloud swirls up and pours back into the mayor's face
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9, -4.9), seed=40))
    Hd, M, P = mayor(o, 0.0, 1.0, t, STAR if t < W_FACE else WINCE, dict(aR=-1.5, eR=1.0), rnd=1.0)
    tor(o, Hd @ T(0, -0.62, 0.32) @ RX(math.pi / 2 - 0.3) @ S(0.36), GOLD, 0.95)
    c = np.array(pt(Hd, (0, -0.05, 0.4))); r = random.Random(9)
    for i in range(70):
        u = ((t - L18) * 0.7 + r.random()) % 1.0; a = r.uniform(0, 6.28) + u * 6; rr = 4.5 * (1 - u) + 0.1
        sph(o, T(c[0] + math.cos(a) * rr, c[1] + 2.0 * (1 - u) * math.sin(a * 0.7) + 0.4 * (1 - u), c[2] + math.sin(a) * rr * 0.6) @ S(0.06 + 0.03 * (i % 2)), PEPPER, 0.2, shadow=False)
    return o, cam((0.5, 3.2, 8.8), (0, 3.0, 1.0), (0.4, 3.2, 8.0), (0, 3.0, 1.0), k_(t, L18, W_FACE), fov=54, t=t), SKY, {}
def s41(t):   # ...in his face: extreme close, pepper all over his nose, it twitches, WINCE
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9,), seed=41))
    Hd, M, P = mayor(o, 0.0, 1.0, t, WINCE, dict(nod=-0.25, tilt=0.06 * math.sin(t * 40)), rnd=1.0)
    r = random.Random(2)
    for i in range(22): sph(o, Hd @ T(r.uniform(-0.3, 0.3), r.uniform(-0.25, 0.15), 0.35) @ S(0.03), PEPPER, 0.2, shadow=False)
    return o, close((0.0, 1.0), 5.6, 5.0, k_(t, W_FACE - .1, A2), t, h=3.0), SKY, {}
def s42(t):   # ACHOO!: the mayor's giant sneeze, flash, everybody's hair blows back
    o = []; roofless(o, t, spots=SP_MAIN, crowd_fn=lambda i, x, z: dict(face=VSHOCK, lean=-0.3 * k_(t, A2, A2 + .2)))
    Hd, M, P = mayor(o, 0.0, 1.5, t, YELL, dict(nod=0.4 * pulse(t, A2, .5), lean=0.3 * pulse(t, A2, .5), aL=-0.5, aR=-0.5, sL=0.7, sR=0.7), rnd=1.0)
    sneeze_fx(o, Hd, t, A2 + .02, 3.0, 0.6)
    return o, cam((0.5, 3.3, 9.8), (0, 3.3, 0.5), (0.5, 3.4, 10.4), (0, 3.3, 0.5), k_(t, A2, W_PEOPLE), fov=54, t=t, shake=0.1 * pulse(t, A2 + .05, .5)), SKY, {'flash': .2 * pulse(t, A2 + .02, .12)}
def s43(t):   # three hundred people yelled bless you at once!: everybody points and YELLS, arms up
    o = []; roofless(o, t, spots=ROWS(rows=(1.6, 0.5, -1.9, -2.9, -4.9, -5.9), seed=43), keep=None,
                     crowd_fn=lambda i, x, z: dict(face=YELL, arms=0.8 + 0.2 * math.sin(t * 9 + i), jump=0.12 * abs(math.sin(t * 9 + i))))
    return o, cam((0.5, 3.6, 10.0), (0, 1.8, -1.5), (0.4, 3.4, 9.2), (0, 1.9, -1.5), k_(t, W_PEOPLE, L20), fov=56, t=t, shake=0.03), SKY, {}
def s44(t):   # his money exploded: POOF, coins burst out of the mayor in every direction, he shrinks back to normal
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9, -4.9), seed=44), crowd_fn=lambda i, x, z: dict(face=STAR, arms=1.0))
    ex = X('exploded') + .05; rnd = 1.0 * (1 - eout(k_(t, ex, ex + .4)))
    Hd, M, P = mayor(o, 0.0, 1.2, t, VSHOCK if t > ex else WINCE, dict(aL=-0.4, aR=-0.4, sL=0.6, sR=0.6), rnd=rnd)
    poof(o, (0, 2.0, 1.4), t, ex, 3.0, 0.5); r = random.Random(7)
    for i in range(30):
        u = k_(t, ex, ex + 0.9)
        if 0 < u < 1:
            a = r.uniform(0, 6.28); q = (math.cos(a) * r.uniform(3, 7), r.uniform(1, 6), 1.2 + math.sin(a) * r.uniform(2, 5))
            coin(o, T(*arc_p((0, 2.0, 1.2), q, u, 2.5)) @ RY(u * 9 + i) @ RX(u * 5), 1.6)
    return o, cam((0.5, 2.8, 8.4), (0, 2.4, 1.0), (0.4, 2.8, 7.6), (0, 2.4, 1.0), k_(t, L20, W_RAIN), fov=54, t=t, shake=0.08 * pulse(t, ex, .4)), SKY, {'flash': .15 * pulse(t, ex, .12)}
def coin_rain(o, t, n=60, seed=8, w=6.0, h=7.0, rate=0.8, z0=0.0):
    r = random.Random(seed)
    for i in range(n):
        u = (t * rate + r.random()) % 1.0; coin(o, T(r.uniform(-w, w), h * (1 - u), z0 + r.uniform(-6.0, 2.5)) @ RY(t * 5 + i) @ RX(t * 3 + i), 1.3)
def s45(t):   # ...and rained on everybody: coins rain into the roofless library, everybody catches them, STAR
    o = []; roofless(o, t, spots=ROWS(rows=(1.6, 0.5, -1.9, -2.9, -4.9), seed=45), keep=None, crowd_fn=lambda i, x, z: dict(face=STAR if i % 2 else GRIN, arms=1.0, jump=0.2 * abs(math.sin(t * 8 + i))))
    coin_rain(o, t)
    return o, cam((0.5, 2.4, 8.6), (0, 2.6, -1.0), (0.4, 2.6, 7.8), (0, 2.8, -1.0), k_(t, W_RAIN, L21), fov=56, t=t), SKY, {}
def s46(t):   # the bunny got a coin right on the nose: close, BONK, a coin lands on the bunny's nose, he goes cross-eyed
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9,), seed=46), crowd_fn=lambda i, x, z: dict(face=GRIN, arms=1.0))
    bunny(o, T(0, 1.06, -0.8) @ S(1.6), t, VSHOCK if t > W_COIN21 + .2 else HAM, 0.5)
    u = k_(t, W_COIN21 - .2, W_COIN21 + .2); coin(o, T(0, 3.6 - 1.25 * u, -0.8 + 0.4) @ RX(math.pi / 2 * u + t * 4 * (1 - u)), 1.4)
    dingfx(o, (0, 2.4, -0.3), t, W_COIN21 + .2, 1.2); coin_rain(o, t, 20, 9, 3.0, 5.0)
    return o, cam((0.2, 2.3, 3.6), (0, 2.0, -0.8), (0.15, 2.25, 3.1), (0, 2.0, -0.8), k_(t, L21, PAT), fov=48, t=t, shake=0.04 * pulse(t, W_COIN21 + .2, .3)), SKY, {}
def s47(t):   # PATRYK!: the bunny screams, everybody jumps
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9, -2.9, -4.9), seed=47), crowd_fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))))
    bunny(o, T(0, 1.06, -0.8) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 2.6, -0.2), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 2.6, 4.6), (0.0, 2.3, -0.8), (0.0, 2.6, 4.0), (0.0, 2.3, -0.8), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), SKY, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False):
    roofless(o, t, spots=ROWS(rows=(1.6, 0.5, -1.9, -2.9, -4.9, -5.9), seed=48), keep=lambda x, z: not (abs(x) < 1.5 and 0 < z < 2.5),
             crowd_fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i), nose=False))
    coin_rain(o, t, 30, 10)
    if pot: potato(o, T(0.0, 1.06, -0.8) @ S(0.8), t, 1.0)
def s48(t):   # party in the library: everybody dances in the roofless library, coins and confetti
    o = []; party(o, t); milo(o, -1.0, 2.0, t, STAR, dance(t, 0.0, STAR), nood=STAR, narms=1.0)
    return o, cam((0.5, 3.0, 9.6), (0, 2.0, -0.5), (0.4, 3.2, 8.8), (0, 2.1, -0.5), k_(t, L22, W_POT), fov=54, t=t), SKY, {}
def s49(t):   # ...and the potato sang: Papa Frita pops up on the reading table
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(0, 1.06 - 2.6 * (1 - up), -0.8) @ S(0.8), t, .5)
    return o, cam((0.2, 2.6, 6.8), (0, 2.6, -0.8), (0.2, 2.6, 6.2), (0, 2.7, -0.8), k_(t, W_POT, PAPA), fov=50, t=t), SKY, {}
def s50(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, -0.5), t - PAPA, n=90, seed=6, spread=7)
    milo(o, -1.6, 2.0, t, STAR, dance(t, 1.0, STAR), nood=STAR, narms=1.0)
    return o, cam((0.4, 2.6, 8.4), (0, 2.4, -0.5), (0.3, 2.5, 7.8), (0, 2.4, -0.5), k_(t, PAPA, PAPA + 1.5), fov=52, t=t), SKY, {}
def s51(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, -0.5), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 12.0, 8.0), (0, 1.2, -1.5), (0, 11.0, 7.2), (0, 1.4, -1.5), k_(t, PAPA + 1.5, L23), fov=52, t=t), SKY, {}
def s52(t):   # but my nose still tickles: the party freezes, Milo's nose twitches, everybody turns and stares
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9, -2.9), seed=52), crowd_fn=lambda i, x, z: dict(face=GRIN, lean=0.3, yaw=0.0))
    tw = 0.08 * math.sin(t * 45)
    milo(o, 0.0, 2.0, t, VSHOCK, dict(tilt=tw, nod=-0.1), nood=VSHOCK, nose=True, chain=False)
    return o, cam((0.5, 2.5, 7.0), (0, 2.2, 0.5), (0.4, 2.5, 6.3), (0, 2.2, 0.5), k_(t, L23, W_EVERY23), fov=52, t=t), SKY, {}
def s53(t):   # every second: close, three greedy faces lean in from behind, ready to say bless you
    o = []; roofless(o, t, spots=[(-1.2, 1.0), (1.2, 1.0), (0.0, 0.3)], keep=None, crowd_fn=lambda i, x, z: dict(face=GRIN, lean=0.35, yaw=-0.3 * x))
    milo(o, 0.0, 2.0, t, WINCE, dict(tilt=0.08 * math.sin(t * 45), nod=-0.15), nood=None, nose=True, chain=False)
    return o, close((0.0, 2.0), 3.4, 3.0, k_(t, W_EVERY23 - .1, N2), t, h=2.25), SKY, {}
def s54(t):   # Noodle: "Bro. Here's a clothespin.": close, Noodle holds up a wooden clothespin
    o = []; library(o, t, roof=1.0, books=0.15, seed_b=3)
    return ncu(o, t, N2, X('clothespin.', N2) + .5, SKY, flat=True, arms=1.0 if t > X("Here's", N2) - .1 else 0.4,
               extra=(lambda B: clothespin(o, B @ T(0.28, 0.15, -0.2) @ S(1.6), 1.0)) if t > X("Here's", N2) - .1 else None)
def s55(t):   # ...clothespin: SNAP, the clothespin clamps onto Milo's nose, his eyes water
    o = []; roofless(o, t, spots=ROWS(rows=(-1.9,), seed=55), crowd_fn=lambda i, x, z: dict(face=SAD))
    pin = t > W_CLOTH + .2
    milo(o, 0.0, 2.0, t, WINCE if pin else VSHOCK, dict(nod=0.1 * pulse(t, W_CLOTH + .2, .3)), nood=HAMFLAT, narms=1.0, nose=True, pin=pin, chain=False)
    dingfx(o, (0, 2.3, 2.6), t, W_CLOTH + .2, 0.9)
    return o, close((0.0, 2.0), 2.8, 2.5, k_(t, W_CLOTH - .1, L25), t, h=2.25), SKY, {}
def s56(t):   # so I hold my nose all day now: Milo and the mailman walk down the street, both with clothespins, nodding
    o = []; street(o, t); z = 0.5 - 1.0 * k_(t, L25, W_BEC)
    milo(o, -0.7, z, t, SIDEEYE, dict(walk(t, 7, 0.3)), nood=HAMFLAT, nose=True, pin=True, chain=False)
    Hd, M, P = body(o, 'mail', 0.8, z - 0.2, t, SIDEEYE, dict(walk(t, 7, 0.3)), yaw=-0.2); clothespin(o, Hd, 1.3)
    return o, cam((0.4, 2.4, z + 6.2), (0, 2.0, z), (0.35, 2.4, z + 5.4), (0, 2.0, z), k_(t, L25, W_BEC), fov=50, t=t), DAY, {}
def s57(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_YOUR - .1, s02), (L2 - .1, s03), (W_GONE - .1, s04), (L3 - .1, s05), (W_NOW3 - .08, s06), (L4 - .1, s07),
        (W_NOW4 - .08, s08), (L5 - .1, s09), (W_ALL - .08, s10), (L6 - .1, s11), (W_EVER - .08, s12), (L7 - .1, s13), (W_THREE7 - .08, s14),
        (L8 - .1, s15), (W_A8 - .08, s16), (N1 - .1, s17), (W_NOSE9 - .1, s18), (L10 - .1, s19), (W_GIANT - .08, s20), (L11 - .1, s21),
        (W_BLESS11 - .08, s22), (L12 - .1, s23), (W_BALL - .08, s24), (HU - .08, s25), (HU2 - .08, s26), (HU3 - .08, s27), (L13 - .1, s28),
        (W_HE13 - .08, s29), (L14 - .1, s30), (W_I14 - .08, s31), (L15 - .1, s32), (W_BIG - .08, s33), (A1 - .05, s34), (W_EVERY16 - .08, s35),
        (W_MOON - .12, s36), (HEL - .1, s37), (L17 - .1, s38), (W_GOLD - .08, s39), (L18 - .1, s40), (W_FACE - .08, s41), (A2 - .05, s42),
        (W_PEOPLE - .08, s43), (L20 - .1, s44), (W_RAIN - .08, s45), (L21 - .1, s46), (PAT - .08, s47), (L22 - .1, s48), (W_POT - .08, s49),
        (PAPA - .08, s50), (PAPA + 1.5, s51), (L23 - .1, s52), (W_EVERY23 - .08, s53), (N2 - .1, s54), (W_CLOTH - .08, s55), (L25 - .1, s56),
        (W_BEC - .1, s57)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['ONE SNEEZE', '= LOSE IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['sneeze,'], ['bless', 'you.'], ['gone.'], ['yacht.'], ['cat'], ['clothespin'], ['Ever.'], ['library.'], ['runny', 'noses.'],
               ['player'], ['twitching.'], ['pepper', 'shaker.'], ['bless', 'you!'], ['dribbling'], ['round.'], ['tickled.'], ['balloon,'],
               ['bigger'], ['Achoo!'], ['roof'], ['moon.'], ['gold', 'chain.'], ['face.'], ['at', 'once!'], ['exploded'], ['nose.'],
               ['potato'], ['tickles.'], ['clothespin.'], ['all', 'day'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 44
