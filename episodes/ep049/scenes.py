"""Episode 49 (sale day in the new Furniture Store set: big carpeted showroom with islands of beds, sofas, lamps, tables,
wardrobes and fridges, a red SALE banner on the back wall, a ceiling fan over the middle; plus a snowy street where houses lift
off and fly away): in this town, if your foot touches the floor, you lose your house.
Frame 1: Milo's big face standing on a bed in the crowd of shoppers who all stand on furniture; FIRST_HIT 0.3 s: the kid next to
him hops off a footstool, his sneaker touches the carpet (red ring + motif) and a little house shoots out of his back pocket and
flies off. Short roll call with townsfolk from THIS setting only (the couch guy who has lived on a sofa for nine years, the lamp
lady with a lampshade hat whose house now belongs to a rug), everybody shops by jumping from bed to bed.
Milo (player skin) never touches the floor; Noodle: "Bro. Your shoe's untied." (setup). Milo's gold chain slips off and lands in
the middle of the empty carpet. No villain: he builds a bridge (chair, table, fridge, a staircase of ten couches) and crawls
across; Dan comes bouncing across the beds dribbling ({huss} at 28.3 s, his ball catches fire, every bed bounces), the bridge
falls apart, Milo grabs the ceiling fan, it spins so fast every pillow explodes and it snows feathers inside -> {helly}.
The fan lets go, Milo falls straight at the floor (his house shakes), but the townsfolk throw their furniture under him (the
couch guy his sofa, the lamp lady a bed): the town saves the hero. He lands on a mountain of furniture right on top of his chain;
the bunny yells ({patryk}), pillow fight, the potato sings ({papa_fritas}). Backfire: Milo's player pose shakes off his untied
shoe, Noodle: "Bro. Told you.", his sock touches the floor, because... -> loops into line 1.
No mayor (ep48 had him); the town saves the hero, then Noodle's setup pays off as the backfire."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END
import kit as _kit
import cast as _cast

def X(word, after=0.0):
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF'); WOOD = C('#B9824A')
DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINKC = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A'); FIRE = C('#FF7A1A')
FIRE2 = C('#FFD23A'); CARPET = C('#4E9FC4'); WALL = C('#F4E6CC'); GREEN = C('#7BE07A'); PURP = C('#8A5CF0'); MINT = C('#9FE3C8')
SOFAC = [C('#E8453C'), C('#3B7BE2'), C('#35B862'), C('#8A5CF0'), C('#FF8A1A'), C('#FF6FA8'), C('#2CC4C4')]
BEDC = [C('#FF6FA8'), C('#3B7BE2'), C('#FFC21A'), C('#35B862'), C('#8A5CF0'), C('#E8453C')]
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['couchg'] = dict(CHARS['adult1'], shirt=C('#C99A5B'), pants=C('#7A4D2E'), shoes=C('#FF9FC8'), hair=C('#4A2E1A'), hairstyle='messy', face=HAPPY, stripe=C('#FFFFFF'))
CHARS['lampl'] = dict(CHARS['adult2'], shirt=C('#35B862'), pants=C('#24242E'), hair=C('#E8457F'), hairstyle='bun', face=GIRL)
CHARS['stepper'] = dict(CHARS['kid1'], shirt=C('#FF8A1A'), hairstyle='short', face=GRIN)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_FLOOR1 = X('floor'); W_LOSE = X('lose'); L2 = X('And'); W_FURN = X('furniture'); L3 = X('The', 4.0)
W_HE3 = X('He', L3); L4 = X('The', W_HE3); W_STEPPED = X('stepped'); W_ONCE = X('once'); W_NOW4 = X('Now', L4); W_RUG = X('rug')
L5 = X('So'); W_JUMP = X('jumping'); L6 = X('But'); W_PLAYERS = X('Players'); N1 = X('Bro'); W_YOUR = X('Your')
L8 = X('Then'); W_SLIPPED = X('slipped'); W_AND8 = X('and', L8); W_FLOOR8 = X('floor', W_AND8); L9 = X('Nothing'); W_JUST = X('Just')
L10 = X('So', L9); W_A10 = X('A', L10); W_CHAIR = X('chair'); W_TABLE = X('table'); W_FRIDGE = X('fridge'); W_TEN = X('ten')
L11 = X('I', W_TEN); W_ALMOST = X('Almost'); L12 = X('Then', W_ALMOST); W_DAN = X('Dan'); W_DRIB = X('dribbling')
HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1); L13 = X('The', HU3); W_SHOOK = X('shook'); W_MY13 = X('My', L13)
W_FELL13 = X('fell', L13); L14 = X('I', W_FELL13); W_GRAB = X('grabbed'); W_FAN14 = X('fan', L14); W_IT14 = X('It', L14)
W_EVERY = X('every', L14); W_EXPL = X('exploded'); L15 = X('It', W_EXPL); W_FEATH = X('feathers'); HEL = X('What')
L16 = X('Then', HEL); W_GO16 = X('go', L16); W_I16 = X('I', L16); L17 = X('My', W_I16); W_GONE = X('Gone'); L18 = X('But', W_GONE)
W_THREW = X('threw', L18); W_THE18 = X('The', L18); W_BED18 = X('bed', W_THE18); L19 = X('I', W_THE18); W_MOUNT = X('mountain')
W_RIGHT = X('right', L19); W_CHAIN19 = X('chain', L19); L20 = X('The', W_CHAIN19); W_BUNNY = X('bunny'); PAT = X('Patryk')
L21 = X('We'); W_PILLOW21 = X('pillow', L21); W_POT = X('potato'); PAPA = X('Papa'); L22 = X('I', PAPA); W_POSE = X('pose')
W_AND22 = X('and', L22); W_SHOE22 = X('shoe', L22); N2 = X('Bro', L22); W_TOLD = X('Told'); L24 = X('My', W_TOLD)
W_SOCK = X('sock'); W_FLOOR24 = X('floor', L24); W_BEC = X('Because')
SLIP_T = W_SLIPPED + .25            # Milo's chain is off his neck from here until he grabs it on the pile
CHAIN_BACK = W_RIGHT + .5

# ---------- Milo without his chain (it slipped off): same player torso, no chain links / pendant
NOCH = [False]
_orig_torso = _cast.player_torso
def _torso_nochain(objs, Tor):
    box(objs, Tor @ T(0, 0.5, 0.245), 0.2, 0.44, 0.03, C('#F8F8F6'), 0.02, 0.2)
    box(objs, Tor @ T(0, 0.3, 0.27), 0.192, 0.192, 0.01, C('#F8F8F6'), 0.01, 0.2, face=ASAP_COACH)
    box(objs, Tor @ RY(math.pi) @ T(0, 0.56, 0.265), 0.38, 0.38, 0.01, C('#1C1C22'), 0.01, 0.5, face=ASAP_COACH)
    for sd in (-1, 1):
        box(objs, Tor @ T(sd * 0.3, 0.48, 0.262), 0.105, 0.45, 0.025, C('#1F1F26'), 0.022, 0.75)
        box(objs, Tor @ T(sd * 0.205, 0.44, 0.285), 0.011, 0.38, 0.008, C('#C9CDD6'), 0.006, 0.95)
        box(objs, Tor @ T(sd * 0.25, 0.9, 0.23) @ RZ(sd * 0.5), 0.15, 0.085, 0.07, C('#2A2A32'), 0.04, 0.75)
    box(objs, Tor @ T(0, 0.045, 0), 0.462, 0.055, 0.275, C('#26262E'), 0.045, 0.6)
def _torso_sw(objs, Tor): return (_torso_nochain if NOCH[0] else _orig_torso)(objs, Tor)
_cast.player_torso = _torso_sw

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, laces=True, M=None):
    NOCH[0] = SLIP_T < t < CHAIN_BACK
    M = M if M is not None else T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    NOCH[0] = False
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    if laces and t < W_AND22 + .2:       # the untied lace of his right shoe (Noodle's warning)
        for q, ph in ((-1, 0.0), (1, 1.3)):
            box(o, M @ T(0.22 + q * 0.12, 0.07, 0.3 + 0.08 * q) @ RY(q * 0.6 + 0.2 * math.sin(t * 6 + ph)), 0.02, 0.012, 0.2, C('#F4F4F4'), 0.01, 0.3, shadow=False)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'lampl': lampshade(o, Hd)
    if who == 'couchg': beard(o, Hd)
    return Hd, M, P
def lampshade(o, Hd):
    cone(o, Hd @ T(0, 0.62, 0) @ S(0.55, 0.42, 0.55), C('#FFE9A8'), 0.3, 0.5)
    cyl(o, Hd @ T(0, 0.43, 0) @ S(0.56, 0.02, 0.56), C('#E8B84A'), 0.4)
def beard(o, Hd):
    box(o, Hd @ T(0, -0.3, 0.2), 0.3, 0.14, 0.17, C('#4A2E1A'), 0.1, 0.2)
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def redring(o, p, t, t0, s=1.0, dur=0.6):
    """the rule hits: a red shock ring on the carpet"""
    d = t - t0
    if d < 0 or d > dur: return
    k = eout(d / dur)
    for j in range(16):
        a = j * math.pi / 8; r = (0.3 + 1.2 * k) * s
        box(o, T(p[0] + math.cos(a) * r, 0.06, p[2] + math.sin(a) * r) @ RY(-a), 0.06 * s, 0.01, 0.22 * s * (1 - 0.5 * k), RED, 0.01, 0.2, 2.0 * (1 - k), shadow=False)
def mhouse(o, M, wc=None, rc=None, face=None):
    """a little house (scale it with M); base on y=0, about 2 wide, 2.6 high"""
    wc = wc or C('#FFE3A0'); rc = rc or RED
    box(o, M @ T(0, 0.8, 0), 1.0, 0.8, 0.9, wc, 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.95, 0) @ RZ(-q * 0.72), 0.78, 0.09, 1.0, rc, 0.05, 0.35)
    box(o, M @ T(0.5, 2.2, -0.3), 0.14, 0.4, 0.14, C('#8B4A2B'), 0.04, 0.3)
    box(o, M @ T(0, 0.5, 0.91), 0.22, 0.5, 0.03, C('#8B4A2B'), 0.03, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.58, 1.0, 0.91), 0.2, 0.2, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.4)
    if face is not None: box(o, M @ T(0, 1.15, 0.92), 0.4, 0.4, 0.02, wc, 0.01, 0.3, face=face)
def flyhouse(o, p0, t, t0, s=0.32, dur=0.9, up=7.0, col=None, spin=6.0, dx=1.2):
    u = (t - t0) / dur
    if u < 0: return
    u = min(u, 1.0) if dur > 0 else 1.0
    p = (p0[0] + dx * u, p0[1] + up * eout(u), p0[2] - 1.0 * u)
    mhouse(o, T(*p) @ RY(spin * u) @ RZ(0.3 * math.sin(u * 9)) @ S(s * (1 - 0.3 * u)), col)
    if u < 0.6:
        for k in range(4): sph(o, T(p[0] - 0.15 * k, p[1] - 0.25 * k * s * 3, p[2] + 0.1 * k) @ S(0.1 * s * 3 * (1 - 0.2 * k)), PAPER, 0.2, 0.6, shadow=False)
# ---------- furniture
def bed(o, M, col, pil=True, blank=True):
    box(o, M @ T(0, 0.22, 0), 1.1, 0.22, 1.6, WOOD, 0.08, 0.4)
    box(o, M @ T(0, 0.56, 0), 1.06, 0.14, 1.55, PAPER, 0.12, 0.3)
    if blank: box(o, M @ T(0, 0.64, 0.35), 1.09, 0.11, 1.22, col, 0.1, 0.3)
    if pil:
        for q in (-1, 1): box(o, M @ T(q * 0.5, 0.78, -1.2), 0.42, 0.1, 0.24, PAPER, 0.09, 0.2)
    box(o, M @ T(0, 0.95, -1.62), 1.12, 0.95, 0.09, DWOOD, 0.06, 0.4)
    box(o, M @ T(0.8, 1.0, 1.6), 0.16, 0.12, 0.02, YEL, 0.02, 0.3, 0.4)                  # price tag
def sofa(o, M, col, cush=True):
    lt = tuple(min(1, c * 1.15 + 0.05) for c in col)
    box(o, M @ T(0, 0.3, 0), 1.4, 0.3, 0.55, col, 0.12, 0.35)
    if cush:
        for q in (-1, 1): box(o, M @ T(q * 0.66, 0.66, 0.06), 0.64, 0.09, 0.5, lt, 0.08, 0.3)
    box(o, M @ T(0, 0.98, -0.45), 1.4, 0.42, 0.14, col, 0.1, 0.35)
    for q in (-1, 1): box(o, M @ T(q * 1.42, 0.62, 0), 0.16, 0.32, 0.56, col, 0.1, 0.35)
def flamp(o, M, on=1.0):
    cyl(o, M @ T(0, 0.05, 0) @ S(0.3, 0.05, 0.3), INK, 0.6); cyl(o, M @ T(0, 1.0, 0) @ S(0.04, 1.0, 0.04), C('#C9CDD6'), 0.8)
    cone(o, M @ T(0, 2.15, 0) @ S(0.5, 0.45, 0.5), C('#FFE9A8'), 0.3, 0.9 * on, shadow=False)
def ftable(o, M, col=None):
    col = col or WOOD
    box(o, M @ T(0, 0.8, 0), 0.75, 0.05, 0.55, col, 0.03, 0.5)
    for a in (-1, 1):
        for b in (-1, 1): box(o, M @ T(a * 0.65, 0.4, b * 0.45), 0.05, 0.4, 0.05, DWOOD, 0.02, 0.4)
def chair(o, M, col=None):
    col = col or C('#E8453C')
    box(o, M @ T(0, 0.48, 0), 0.32, 0.05, 0.32, col, 0.03, 0.4); box(o, M @ T(0, 0.85, -0.3), 0.32, 0.35, 0.04, col, 0.03, 0.4)
    for a in (-1, 1):
        for b in (-1, 1): box(o, M @ T(a * 0.27, 0.23, b * 0.27), 0.03, 0.23, 0.03, DWOOD, 0.02, 0.4)
def fridge(o, M):
    box(o, M @ T(0, 1.0, 0), 0.45, 1.0, 0.42, C('#EEF2F6'), 0.06, 0.6)
    box(o, M @ T(0, 1.32, 0.425), 0.44, 0.01, 0.01, C('#B8C0CC'), 0.005, 0.4, shadow=False)
    box(o, M @ T(0.33, 1.6, 0.44), 0.03, 0.18, 0.03, C('#B8C0CC'), 0.02, 0.8); box(o, M @ T(0.33, 0.9, 0.44), 0.03, 0.25, 0.03, C('#B8C0CC'), 0.02, 0.8)
def wardrobe(o, M, col):
    box(o, M @ T(0, 1.4, 0), 0.9, 1.4, 0.45, col, 0.06, 0.35)
    box(o, M @ T(0, 1.4, 0.455), 0.01, 1.3, 0.01, DWOOD, 0.005, 0.3, shadow=False)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 1.4, 0.47) @ S(0.05), GOLD, 0.9)
def pillow(o, M, col=PAPER): box(o, M, 0.36, 0.1, 0.24, col, 0.09, 0.2)
CH = (1.6, 0.03, -2.0)                                    # where the chain lands
def chain_obj(o, M, glint=0.0):
    for j in range(16):
        a = j * math.pi / 8
        sph(o, M @ T(0.32 * math.cos(a), 0.0, 0.26 * math.sin(a)) @ S(0.045), GOLD, 0.95, 0.25 + glint)
    box(o, M @ T(0, 0.0, 0.33) @ RY(0.785), 0.08, 0.03, 0.08, GOLD, 0.02, 0.95, 0.3 + glint)
# islands of furniture: (kind, x, z, ry, colour index)
FURN = [('bed', -5.0, -2.0, 0.0, 0), ('bed', 5.0, -2.0, 0.0, 1), ('bed', -4.6, 3.4, 0.0, 2), ('bed', 4.6, 3.4, 0.0, 3),
        ('bed', -2.6, -9.0, 0.0, 4), ('bed', 2.6, -9.0, 0.0, 5),
        ('sofa', -8.4, -1.0, math.pi / 2, 0), ('sofa', 8.4, -1.0, -math.pi / 2, 1), ('sofa', 0.0, -6.2, 0.0, 2),
        ('sofa', -7.2, -8.6, 0.5, 3), ('sofa', 7.2, -8.6, -0.5, 4), ('sofa', -8.2, 5.0, math.pi / 2, 5), ('sofa', 8.2, 5.0, -math.pi / 2, 6),
        ('lamp', -8.6, 1.6, 0, 0), ('lamp', 8.6, 1.6, 0, 0), ('lamp', -1.9, -6.6, 0, 0), ('lamp', 1.9, -6.6, 0, 0),
        ('ward', -8.0, -12.6, 0.0, 0), ('ward', 8.0, -12.6, 0.0, 3), ('fridge', 5.4, -12.8, 0, 0), ('fridge', 4.3, -12.8, 0, 0),
        ('table', -4.6, -12.4, 0, 0), ('table', 0.0, -11.8, 0, 0)]
def spots_on(kinds=('bed', 'sofa'), skip=()):
    sp = []
    for i, (k, x, z, ry, c) in enumerate(FURN):
        if k not in kinds or i in skip: continue
        if k == 'bed': sp += [(x - 0.5, z + 0.7, 0.72), (x + 0.5, z + 0.2, 0.72), (x, z - 0.6, 0.72)]
        if k == 'sofa':
            for q in (-0.7, 0.7): sp.append((x + q * math.cos(ry), z - q * math.sin(ry), 0.72))
    return sp
SHOP = spots_on()
def store(o, t, skip=(), bounce=0.0, ceiling=True, fan=None, shake=0.0):
    """the showroom. bounce: furniture hops (huss); fan: blade angle (None = slow spin)"""
    ground(o, T(0, -0.5, 0) @ S(60, 0.5, 60), CARPET, checker=1.3)
    for x, z, w, d, col in ((-5.0, 6.5, 2.0, 1.2, C('#FFC21A')), (3.0, -5.0, 1.6, 1.0, C('#E8453C')), (-1.0, -11.0, 2.2, 1.0, C('#8A5CF0'))):
        ground(o, T(x, 0.02, z) @ S(w, 0.03, d), col, checker=0.6)                                          # rugs
    box(o, T(0, 3.8, -14.2), 11.5, 3.8, 0.3, WALL, 0.05, 0.3)
    box(o, T(0, 5.9, -13.85), 4.2, 0.85, 0.06, RED, 0.04, 0.3, 0.5)                                        # SALE banner
    for i in range(4): box(o, T(-2.7 + 1.8 * i, 5.9, -13.78), 0.55, 0.55, 0.02, YEL, 0.02, 0.3, 0.8, shadow=False)
    for i in range(9): box(o, T(-3.6 + 0.9 * i, 4.85, -13.8) @ RZ(0.78), 0.13, 0.13, 0.02, (YEL, PAPER)[i % 2], 0.01, 0.2, 1.0, shadow=False)
    for x in (-7.5, 7.5):
        box(o, T(x, 3.4, -13.86), 1.8, 1.6, 0.05, PAPER, 0.03, 0.3); box(o, T(x, 3.4, -13.82), 1.6, 1.4, 0.04, C('#BFE6FF'), 0.02, 0.8, 0.6)
    for q in (-1, 1):
        box(o, T(q * 11.3, 3.8, -2), 0.3, 3.8, 13, MINT if q < 0 else C('#FFD0E0'), 0.05, 0.3)
        for k in range(4): box(o, T(q * 10.95, 4.2, 4 - k * 5), 0.03, 0.9, 1.2, (YEL, PINKC, CYAN, GREEN)[k], 0.02, 0.3, 0.6, shadow=False)
    if ceiling:
        box(o, T(0, 7.7, -2), 11.5, 0.2, 13, C('#F8F4EC'), 0.05, 0.2, shadow=False)
        for k in range(5): box(o, T(0, 7.48, 6 - k * 4.4), 6.5, 0.03, 0.25, C('#FFF8E4'), 0.02, 0.2, 1.4, shadow=False)
        ceiling_fan(o, t if fan is None else None, fan)
    r = random.Random(5)
    for i, (k, x, z, ry, c) in enumerate(FURN):
        if i in skip: continue
        hop = bounce * abs(math.sin(t * math.pi / 0.45 + i * 0.7)) * (k in ('bed', 'sofa', 'table', 'lamp'))
        jx = shake * r.uniform(-1, 1) * math.sin(t * 40 + i)
        M = T(x + jx, hop, z) @ RY(ry)
        if k == 'bed': bed(o, M, BEDC[c % 6])
        elif k == 'sofa': sofa(o, M, SOFAC[c % 7])
        elif k == 'lamp': flamp(o, M)
        elif k == 'ward': wardrobe(o, M, (C('#C99A5B'), C('#8A5CF0'), C('#2CC4C4'), C('#E8453C'))[c % 4])
        elif k == 'fridge': fridge(o, M)
        elif k == 'table':
            ftable(o, M)
            for q in (-1, 1): chair(o, M @ T(q * 1.1, 0, 0) @ RY(-q * math.pi / 2))
FAN = (0.0, 6.7, -2.0)
def fan_ang(t): return t * 2.2
def ceiling_fan(o, t=None, ang=None):
    a = fan_ang(t) if ang is None else ang
    cyl(o, T(FAN[0], 7.2, FAN[2]) @ S(0.05, 0.5, 0.05), C('#C9CDD6'), 0.8, shadow=False)
    cyl(o, T(*FAN) @ S(0.3, 0.12, 0.3), GOLD, 0.8, shadow=False)
    sph(o, T(FAN[0], FAN[1] - 0.18, FAN[2]) @ S(0.22, 0.14, 0.22), C('#FFF1A8'), 0.3, 1.6, shadow=False)
    for k in range(4):
        b = a + k * math.pi / 2
        box(o, T(*FAN) @ RY(b) @ T(0.95, 0, 0) @ RX(0.12), 0.8, 0.02, 0.17, WOOD, 0.02, 0.4, shadow=False)
def blade_tip(a, r=1.45): return (FAN[0] + r * math.cos(a), FAN[1] - 0.05, FAN[2] - r * math.sin(a))
def shoppers(o, t, spots=None, fn=None, face=HAPPY, seed=0, hop=0.0):
    sp = SHOP if spots is None else spots
    for i, (x, z, y) in enumerate(sp):
        d = dict(face=[GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face, yaw=0.0, y=y + hop * abs(math.sin(t * 7 + i)))
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t, **d)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bball(o, p, col=BLUE, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, ORANGE if col is None else col, 0.6)
    for a in (0.0, 1.57): cyl(o, R @ RY(a) @ RZ(1.57) @ S(1.01, 0.02, 1.01), INK, 0.3)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.8 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.24): return y0 + 0.8 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def dan(o, x, z, t, face=GRIN, per=0.45, fire=0.0, y=0.0, pose=None):
    Hd, M, P = body(o, 'dan', x, z, t, face, {**dict(aR=-0.6 - 0.5 * abs(math.sin(t * math.pi / per)), eR=0.4, sR=0.15), **(pose or {})}, y=y)
    bball(o, (x + 0.55, y + drib(t, per), z + 0.35), ORANGE, 0.26, t * 6, fire, t)
    return Hd
def feathers(o, t, t0, n=90, seed=3, top=7.4, x0=0.0, z0=-2.0, w=8.0, d=6.0, burst=None):
    if t < t0: return
    r = random.Random(seed); age = t - t0
    for i in range(n):
        x = x0 + r.uniform(-w, w); z = z0 + r.uniform(-d, d); ph = r.random()
        y = top - ((age * 0.9 + ph * top) % top)
        if burst is not None and age < 0.6:                                   # first they blast out of the pillows
            bx, by, bz = burst[i % len(burst)]; k = eout(age / 0.6)
            x, y, z = bx + (x - bx) * k, by + (y - by) * k, bz + (z - bz) * k
        box(o, T(x + 0.2 * math.sin(t * 2 + i), y, z) @ RZ(0.6 * math.sin(t * 3 + i)) @ RY(i), 0.11, 0.015, 0.045, PAPER, 0.02, 0.2, 0.35, shadow=False)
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
def speedlines(o, p, t, n=10, L=1.6, vert=False):
    for i in range(n):
        off = (p[0] + 0.7 * math.sin(i * 2.4), p[1] + 0.35 * (i % 5) - 0.7, p[2] + 0.3 * math.cos(i * 1.3))
        box(o, T(*off), 0.012, L * 0.4 if vert else 0.012, 0.012 if vert else L * 0.4, PAPER, 0.01, 0.2, 1.5, shadow=False)
# ---------- the bridge (chair, table, fridge, a staircase of ten couches) and the furniture mountain
BR = [('chair', -3.3, 0.0), ('table', -2.4, 0.0), ('fridge', -1.4, 0.0)] + [('couch', -0.5 + 0.72 * c, 0.46 * h) for c, n in enumerate((4, 3, 2, 1)) for h in range(n)][:9]
def bridge_items(t):
    tms = [W_CHAIR, W_TABLE, W_FRIDGE] + [W_TEN + 0.12 * i for i in range(9)]
    return [(it, tm) for it, tm in zip(BR, tms)]
def bridge(o, t, fall=None, wob=0.0):
    """fall: time the bridge falls apart (pieces fly)"""
    for i, ((k, x, y), tm) in enumerate(bridge_items(t)):
        if t < tm - 0.05: continue
        s = back(k_(t, tm - .05, tm + .2)); rr = random.Random(i)
        M = T(x, y, -2.0) @ RZ(wob * math.sin(t * 9 + i) * (y + 0.5) * 0.05)
        if fall is not None and t > fall:
            d = t - fall; M = T(x + rr.uniform(-3, 3) * d, max(0.0, y + rr.uniform(2, 5) * d - 6 * d * d), -2.0 + rr.uniform(-2, 2) * d) @ RZ(rr.uniform(-4, 4) * d) @ RX(rr.uniform(-3, 3) * d)
        M = M @ S(max(0.01, s))
        if k == 'chair': chair(o, M @ RY(math.pi / 2), C('#E8453C'))
        elif k == 'table': ftable(o, M @ RY(math.pi / 2), WOOD)
        elif k == 'fridge': fridge(o, M)
        else: sofa(o, M @ T(0, -0.02, 0) @ RY(math.pi / 2) @ S(0.75, 0.75, 0.62), SOFAC[i % 7], cush=False)
def bridge_top(): return (0.94, 0.46 * 1 + 0.6, -2.0)     # top of the last little couch, right next to the chain
def mountain(o, t, t0, top=2.6):
    """the townsfolk's thrown furniture piles up on the chain spot"""
    r = random.Random(9); n = 14
    for i in range(n):
        tm = t0 + 0.05 * i
        if t < tm: continue
        land = back(k_(t, tm, tm + .25)); h = top * (i / n) * 0.9
        M = T(CH[0] + r.uniform(-1.4, 1.4) * (1 - i / n), h * land, CH[2] + r.uniform(-1.2, 1.2) * (1 - i / n)) @ RY(r.uniform(-3, 3)) @ RZ(r.uniform(-0.3, 0.3))
        k = i % 4
        if k == 0: sofa(o, M @ S(0.7), SOFAC[i % 7])
        elif k == 1: bed(o, M @ S(0.55), BEDC[i % 6])
        elif k == 2: chair(o, M)
        else: pillow(o, M @ T(0, 0.2, 0), (PAPER, PINKC, YEL)[i % 3])
MTOP = (CH[0], 2.45, CH[2])

# ================= shots
KID = (-0.95, 3.1)
def s01(t):   # FRAME 1: Milo's big face standing on a bed among shoppers on furniture; 0.3 s: the kid hops off a stool, touches the carpet, his house flies
    o = []; hit = t > FIRST_HIT; store(o, t)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < 1.0 or abs(x) > 3.3], fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 3 == 0 else [GRIN, HAPPY, STAR][i % 3], arms=0.5 * (hit and i % 4 == 0)), seed=10)
    bed(o, T(0.35, 0, 4.3), BEDC[2]); sofa(o, T(-2.4, 0, 2.6) @ RY(0.4), SOFAC[1])
    u = k_(t, 0.0, FIRST_HIT); y = 0.45 * (1 - u) + 0.25 * math.sin(math.pi * u)
    box(o, T(-1.45, 0.22, 3.4), 0.3, 0.22, 0.3, C('#FFC21A'), 0.1, 0.3)                                   # footstool
    Hd, M, P = body(o, 'stepper', KID[0] + 0.4 * u, KID[1], t, VSHOCK if hit else GRIN, dict(aL=-2.4, eL=1.0, aR=-2.4, eR=1.0, sR=0.3, sL=0.3) if hit else dict(lR=-0.5, aR=-1.2, eR=0.6), yaw=0.45, y=y)
    redring(o, (KID[0] + 0.4, 0, KID[1]), t, FIRST_HIT, 1.0)
    flyhouse(o, (KID[0] + 0.1, 1.5, KID[1] + 0.6), t, FIRST_HIT + .05, 0.34, 1.6, 3.0, dx=0.2)
    milo(o, 0.35, 4.5, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3, y=0.72)
    dingfx(o, (KID[0] + 0.4, 0.3, KID[1]), t, FIRST_HIT, 1.0, RED)
    return o, cam((0.2, 3.25, 8.5), (-0.25, 3.0, 0.0), (0.2, 3.25, 8.2), (-0.25, 3.0, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the floor,: low on the carpet: the kid's sneaker on the carpet, red ring, he stares up at his house flying off
    o = []; store(o, t)
    Hd, M, P = body(o, 'stepper', 0.0, 0.0, t, VSHOCK, dict(aL=-2.6, eL=0.6, aR=-2.6, eR=0.6, sL=0.3, sR=0.3, nod=-0.4))
    redring(o, (0.0, 0, 0.1), t, W_FLOOR1 - .2, 1.2, 0.8)
    flyhouse(o, (0.9, 2.2, -0.6), t, W_FLOOR1 - .5, 0.4, 1.4, 2.4)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < -1], face=VSHOCK, seed=20)
    return o, cam((0.5, 0.9, 4.4), (0, 2.4, -0.5), (0.45, 0.95, 4.0), (0, 2.6, -0.5), k_(t, W_FLOOR1 - .1, W_LOSE), fov=58, t=t), ROOM, {}
def street(o, t, lift=None, t0=0.0, shakeh=0.0, wc=None):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 0) @ S(2.4, 0.05, 80), C('#59606E'))
    for k in range(-6, 6): ground(o, T(0, 0.08, k * 3.2) @ S(0.1, 0.01, 0.8), C('#F4F4F4'))
    for k in range(-5, 2):
        for sd in (-1, 1):
            wcol, rc = HOUSE_COLS[(k * 3 + (sd > 0) * 2) % 6]
            M = T(sd * 5.6, 0, k * 5.0) @ RY(-sd * math.pi / 2) @ S(1.5)
            if lift is not None and (k, sd) == lift:
                u = k_(t, t0, t0 + 1.4); M = T(sd * 5.6 + 0.08 * shakeh * math.sin(t * 50), 9.0 * ease(u) + 0.05 * shakeh, k * 5.0) @ RY(-sd * math.pi / 2 + 1.5 * u) @ RZ(0.2 * math.sin(u * 7)) @ S(1.5)
                if u > 0: poof(o, (sd * 5.6, 0.5, k * 5.0), t, t0, 2.0, 0.7)
            mhouse(o, M, C(wcol) if lift is None or (k, sd) != lift or wc is None else wc, C(rc))
            pine_tree(o, sd * 4.2, k * 5.0 + 2.4, 0.8)
            for q in (-1, 1): box(o, M @ T(q * 0.55, 2.0 + 0.78 * 0.6, 0) @ RZ(-q * 0.72) @ T(0, 0.1, 0), 0.7, 0.04, 0.95, PAPER, 0.04, 0.2)
def s03(t):   # ...you lose your house.: outside on the snowy street, a house pops off its lot and flies into the sky
    o = []; street(o, t, (-1, -1), W_LOSE)
    return o, cam((1.5, 8.5, 5.5), (-4.6, 0.8, -5.0), (1.4, 8.3, 5.0), (-4.8, 2.6, -5.0), k_(t, W_LOSE - .1, L2), fov=54, t=t), ENV_DAY, {}
def s04(t):   # And today is the big sale: wide, the whole showroom, everybody standing on furniture
    o = []; store(o, t)
    shoppers(o, t, fn=lambda i, x, z: dict(arms=0.7 * (i % 3 == 0), jump=0.1 * abs(math.sin(t * 7 + i))), face=None, seed=40)
    return o, cam((0.5, 5.6, 13.5), (0, 1.8, -4.0), (0.4, 5.2, 12.6), (0, 1.8, -4.0), k_(t, L2 - .1, W_FURN), fov=60, t=t), ROOM, {}
def s05(t):   # ...at the furniture store.: the SALE banner, shoppers leap onto a new bed, price tags spin
    o = []; store(o, t)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < -5], face=None, hop=0.2, seed=50)
    return o, cam((0.3, 4.4, -1.0), (0, 4.6, -14.0), (0.3, 4.3, -1.8), (0, 4.8, -14.0), k_(t, W_FURN - .1, L3), fov=54, t=t), ROOM, {}
def couchguy(o, x, z, t, face=HAPPY, pose=None, yaw=0.0, lying=False):
    if lying:
        M = T(x, 0.72, z) @ RY(yaw) @ RZ(1.45) @ T(-0.9, 0, 0)
        return body(o, 'couchg', 0, 0, t, face, pose, 0.0) if False else (person(o, 'couchg', 'couchg', M, {**idle(t), 'face': face, **(pose or {})}, t), M, None)
    return body(o, 'couchg', x, z, t, face, pose, yaw, y=0.72)
def s06(t):   # The couch guy hasn't touched the floor in nine years.: on his sofa island, slippers, beard, a calendar with tally marks
    o = []; store(o, t); sofa(o, T(0, 0, 0), SOFAC[0])
    Hd, M, P = body(o, 'couchg', 0.0, 0.1, t, HAPPY, dict(aR=-2.4 + 0.3 * math.sin(t * 9), eR=0.6, sR=0.3), y=0.6)
    beard(o, Hd)
    box(o, T(1.9, 1.4, -0.6), 0.45, 0.55, 0.03, PAPER, 0.02, 0.3)                                    # tally-mark calendar on a pole
    cyl(o, T(1.9, 0.45, -0.6) @ S(0.03, 0.45, 0.03), INK, 0.4)
    for i in range(9): box(o, T(1.62 + 0.065 * i, 1.4, -0.56), 0.012, 0.3, 0.01, INK, 0.005, 0.2, shadow=False)
    box(o, T(1.9, 1.4, -0.55) @ RZ(-0.9), 0.012, 0.38, 0.01, RED, 0.005, 0.2, shadow=False)
    return o, cam((0.6, 2.4, 5.6), (0.3, 1.8, 0.0), (0.55, 2.4, 5.0), (0.3, 1.9, 0.0), k_(t, L3 - .1, W_HE3), fov=50, t=t), ROOM, {}
def s07(t):   # He lives on a sofa.: close, he lounges with a pizza box, a tiny TV and a toothbrush, all on the sofa
    o = []; store(o, t); sofa(o, T(0, 0, 0), SOFAC[0])
    Hd, M, P = body(o, 'couchg', -0.6, 0.0, t, GRIN, dict(lean=-0.25, aL=-0.4, aR=-1.6, eR=1.5, sR=0.2, kL=1.4, kR=1.4, lL=-1.4, lR=-1.4), y=0.45)
    box(o, T(0.75, 0.82, 0.1), 0.42, 0.05, 0.42, C('#F2E3C6'), 0.03, 0.3); box(o, T(0.75, 0.89, 0.1), 0.3, 0.02, 0.3, C('#E8453C'), 0.02, 0.3)   # pizza
    box(o, T(1.0, 1.65, -0.45), 0.38, 0.27, 0.06, INK, 0.03, 0.5); box(o, T(1.0, 1.65, -0.38), 0.33, 0.22, 0.01, C('#6FC8FF'), 0.01, 0.6, 1.2, shadow=False)
    return o, close((-0.3, 0.0), 3.5, 3.0, k_(t, W_HE3 - .1, L4), t, h=2.2, yaw=0.15), ROOM, {}
def s08(t):   # The lamp lady stepped down once.: she stands on a table, dips one toe down... touch, red ring
    o = []; store(o, t); ftable(o, T(0, 0, 0))
    g = W_ONCE - .1; u = k_(t, W_STEPPED, g)
    Hd, M, P = body(o, 'lampl', -0.45 * u, 0.0, t, SCARED if t < g else VSHOCK, dict(lL=-0.7 * u, kL=0.0, aL=-1.2, aR=-1.0, sL=0.5, sR=0.5, lean=0.1 * u), y=0.85 - 0.5 * ease(k_(t, g - .15, g)))
    redring(o, (-0.75, 0, 0.3), t, g, 1.0)
    dingfx(o, (-0.75, 0.3, 0.3), t, g, 0.9, RED)
    return o, cam((0.3, 1.9, 5.4), (-0.2, 1.7, 0.0), (0.3, 1.9, 4.9), (-0.2, 1.7, 0.0), k_(t, L4 - .1, W_NOW4), fov=54, t=t, shake=0.04 * pulse(t, g, .3)), ROOM, {'flash': .1 * pulse(t, g, .12)}
def rug_guy(o, x, z, t, face=SMUG):
    M = T(x, 0, z) @ RZ(0.05 * math.sin(t * 3))
    box(o, M @ T(0, 1.35, 0), 0.75, 1.35, 0.05, C('#8A5CF0'), 0.04, 0.3, checker=0.0)
    for i in range(5): box(o, M @ T(0, 0.35 + 0.5 * i, 0.052), 0.72, 0.06, 0.01, (YEL, PINKC)[i % 2], 0.01, 0.3, shadow=False)
    for q in (-1, 1):
        for i in range(6): box(o, M @ T(-0.6 + 0.24 * i, 1.35 + q * 1.42, 0), 0.03, 0.08, 0.03, YEL, 0.01, 0.3)
    box(o, M @ T(0, 2.05, 0.07), 0.4, 0.38, 0.02, C('#8A5CF0'), 0.01, 0.3, face=face)
    cone(o, M @ T(0, 2.95, 0) @ S(0.28, 0.25, 0.28), GOLD, 0.9, 0.2)
def s09(t):   # Now a rug owns her house.: a rug with a face and a gold crown stands next to her little house, she cries
    o = []; store(o, t)
    rug_guy(o, -0.4, 0.0, t, SMUG); mhouse(o, T(1.2, 0, 0.2) @ RY(-0.4) @ S(0.5))
    body(o, 'lampl', 1.9, 1.3, t, CRY, dict(aL=-0.4, aR=-0.4), yaw=-0.5)
    rayburst(o, (-0.4, 2.95, 0.3), t, W_RUG + .1, GOLD, 0.6, 0.4)
    return o, cam((0.6, 2.2, 6.4), (0.4, 1.7, 0.0), (0.55, 2.2, 5.8), (0.4, 1.8, 0.0), k_(t, W_NOW4 - .1, L5), fov=52, t=t), ROOM, {}
def jumpers(o, t, n=10, seed=0, t0=0.0):
    beds = [(x, z) for k, x, z, ry, c in FURN if k == 'bed']
    for i in range(n):
        a = beds[i % len(beds)]; b = beds[(i * 3 + 1) % len(beds)]
        if a == b: b = beds[(i + 1) % len(beds)]
        u = ((t - t0) * 0.9 + i * 0.37) % 1.0
        p = arc_p((a[0], 0.72, a[1]), (b[0], 0.72, b[1]), u, 2.2)
        mini(o, p[0], p[2], i + seed, t, yaw=math.atan2(b[0] - a[0], b[1] - a[1]), face=STAR, arms=1.0, y=p[1] - 0.0)
def s10(t):   # So everybody shops by jumping from bed to bed.: high wide, shoppers arc between the beds
    o = []; store(o, t)
    jumpers(o, t, 10, 100, L5); shoppers(o, t, [s for i, s in enumerate(SHOP) if i % 2], face=GRIN, seed=101)
    return o, cam((0.0, 9.0, 9.5), (0, 0.5, -3.0), (0.0, 8.6, 8.8), (0, 0.5, -3.0), k_(t, L5 - .1, W_JUMP), fov=62, t=t), ROOM, {}
def s11(t):   # ...from bed to bed.: close, a shopper mid-air between two beds with a shopping bag, another lands BOING
    o = []; store(o, t); bed(o, T(-2.2, 0, 0), BEDC[0]); bed(o, T(2.2, 0, 0), BEDC[3])
    u = k_(t, W_JUMP - .2, W_JUMP + .9); p = arc_p((-2.2, 0.72, 0.2), (2.2, 0.72, 0.2), u, 1.8)
    Hd, M, P = body(o, 'kid2', p[0], p[2], t, STAR, dict(aL=-2.7, aR=-1.0, eR=0.5, lL=-0.6, lR=0.5), yaw=1.2, y=p[1])
    box(o, M @ T(0.75, 1.0, 0.15), 0.22, 0.25, 0.1, PINKC, 0.04, 0.3)
    body(o, 'kid1', 2.4, -0.6, t, GRIN, dict(squash=1 - 0.15 * pulse(t, W_JUMP + .3, .3), aL=-2.6, aR=-2.6), y=0.72)
    return o, cam((0.3, 2.6, 7.6), (0, 1.8, 0.0), (0.3, 2.6, 7.0), (0, 1.8, 0.0), k_(t, W_JUMP - .1, L6), fov=56, t=t), ROOM, {}
def s12(t):   # But me? I'm a player.: low angle, Milo standing on the back of a sofa, arms crossed, SMUG
    o = []; store(o, t); sofa(o, T(0, 0, 0.3), SOFAC[3])
    milo(o, 0.0, -0.1, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, lean=-0.06), nood=HAM, y=1.4)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < -1], face=SIDEEYE, seed=120)
    return o, cam((0.5, 0.9, 6.4), (0.0, 3.4, -0.1), (0.45, 0.95, 6.0), (0.0, 3.5, -0.1), k_(t, L6 - .1, W_PLAYERS), fov=60, t=t), ROOM, {}
def s13(t):   # Players never touch the floor.: close, finger guns, GRIN, a glint
    o = []; store(o, t); sofa(o, T(0, 0, 0.3), SOFAC[3])
    Hd, M, P = milo(o, 0.0, -0.1, t, GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2, lean=-0.08), nood=SIDEEYE, y=1.4)
    rayburst(o, pt(Hd, (0.2, 0.25, 0.4)), t, X('never') + .1, C('#FFFFFF'), 0.7, 0.4)
    return o, close((0.0, -0.1), 3.4, 2.9, k_(t, W_PLAYERS - .1, N1), t, h=3.6), ROOM, {}
def s14(t):   # Noodle: "Bro."
    o = []; store(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s15(t):   # Your shoe's untied.: Noodle on Milo's shoulder points down at the dangling shoelace; Milo waves it off
    o = []; store(o, t); sofa(o, T(0, 0, 0.3), SOFAC[3])
    Hd, M, P = milo(o, 0.0, -0.1, t, SMUG, dict(aL=-0.8, eL=1.2, sL=0.4), nood=HAMSHOUT if talking(t, W_YOUR, L8 - .5) else HAM, narms=1.4, nscale=0.78, y=1.4)
    sph(o, pt(M, (0.25, 0.1, 0.45)), C('#FFF6C8'), 0.2, 0) if False else rayburst(o, pt(M, (0.22, 0.12, 0.45)), t, X("shoe's") + .1, YEL, 0.5, 0.4)
    return o, cam((0.9, 2.0, 4.8), (0.1, 2.2, -0.1), (0.8, 2.0, 4.3), (0.1, 2.1, -0.1), k_(t, W_YOUR - .1, L8), fov=58, t=t), ROOM, {}
def s16(t):   # Then my gold chain slipped off...: on a bed, Milo leans and waves to the crowd, the chain slides off over his head
    o = []; store(o, t); bed(o, T(0, 0, 0), BEDC[1])
    Hd, M, P = milo(o, 0.0, 0.0, t, SMUG if t < W_SLIPPED + .3 else VSHOCK, dict(aR=-2.6 + 0.3 * math.sin(t * 9), eR=0.6, sR=0.3, lean=0.25 * k_(t, L8, W_SLIPPED)), nood=SIDEEYE if t < W_SLIPPED + .3 else VSHOCK, y=0.72)
    u = k_(t, SLIP_T, W_AND8 + .2)
    if t > SLIP_T: chain_obj(o, T(*lerp3(pt(M, (0, 1.65, 0.35)), pt(M, (0.4, 0.2, 1.6)), u * u)) @ RX(0.6 + 3 * u) @ S(1.3), 0.6)
    return o, close((0.0, 0.0), 3.5, 3.1, k_(t, L8 - .1, W_AND8), t, h=2.6), ROOM, {}
def s17(t):   # ...and landed on the floor.: low on the carpet, the chain drops, CLINK, sparkles
    o = []; store(o, t); g = W_FLOOR8
    y = max(0.03, 2.5 * (1 - k_(t, W_AND8 - .1, g)) ** 1.5); chain_obj(o, T(CH[0], y, CH[2]) @ RX(0.8 * (1 - k_(t, W_AND8, g))) @ S(1.3), 0.6 + 1.0 * pulse(t, g, .5))
    dingfx(o, (CH[0], 0.3, CH[2]), t, g, 1.0)
    return o, cam((CH[0] + 0.4, 0.75, CH[2] + 2.6), (CH[0], 0.4, CH[2]), (CH[0] + 0.35, 0.7, CH[2] + 2.3), (CH[0], 0.35, CH[2]), k_(t, W_AND8 - .1, L9), fov=50, t=t, shake=0.03 * pulse(t, g, .3)), ROOM, {}
def s18(t):   # Nothing near it. Just carpet.: high overhead, the tiny chain alone in the middle of the carpet, everybody stares from their islands
    o = []; store(o, t, ceiling=False)
    chain_obj(o, T(*CH) @ S(1.3), 0.6 + 0.5 * math.sin(t * 6))
    shoppers(o, t, fn=lambda i, x, z: dict(yaw=math.atan2(CH[0] - x, CH[2] - z), face=VSHOCK if i % 2 else SCARED), seed=180)
    return o, cam((0.6, 15.0, 3.0), (CH[0], 0, CH[2]), (0.6, 13.5, 2.5), (CH[0], 0, CH[2]), k_(t, L9 - .1, L10), fov=56, t=t), ROOM, {}
def s19(t):   # So I built a bridge.: close, Milo on the bed, DETER face, rolls up his sleeves; a chair pops in front of him
    o = []; store(o, t); bed(o, T(-5.0, 0, -2.0), BEDC[0]); bridge(o, t)
    milo(o, -4.4, -2.0, t, DETER, dict(aL=-1.4, eL=1.4, aR=-1.4, eR=1.4, sL=0.2, sR=0.2), yaw=1.2, nood=DETER, y=0.72)
    return o, close((-4.4, -2.0), 3.6, 3.1, k_(t, L10 - .1, W_A10), t, h=2.75, yaw=0.5), ROOM, {}
def s20(t):   # A chair, a table, a fridge,: side view, each piece pops into place on its word
    o = []; store(o, t); chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t)
    milo(o, -4.4, -2.0, t, GRIN, dict(aR=-1.6, eR=0.4, sR=0.3), yaw=1.57, nood=GRIN, y=0.72)
    for tm, x in ((W_CHAIR, -3.3), (W_TABLE, -2.4), (W_FRIDGE, -1.4)): poof(o, (x, 0.8, -1.8), t, tm, 0.8)
    return o, cam((-1.4, 2.4, 6.5), (-1.6, 1.2, -2.0), (-1.3, 2.4, 6.0), (-1.4, 1.2, -2.0), k_(t, W_A10 - .1, W_TEN), fov=56, t=t), ROOM, {}
def s21(t):   # ...ten couches.: low angle, the couches stack into a wobbly staircase down to the chain
    o = []; store(o, t); chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t, wob=0.5)
    for i in range(9): poof(o, (BR[3 + i][1], BR[3 + i][2] + 0.4, -1.8), t, W_TEN + 0.12 * i, 0.5)
    return o, cam((1.2, 0.5, 4.6), (-0.4, 1.5, -2.0), (1.1, 0.55, 4.2), (-0.4, 1.6, -2.0), k_(t, W_TEN - .1, L11), fov=60, t=t), ROOM, {}
def crawl_pos(t):
    path = [(-4.4, 0.72), (-3.3, 0.55), (-2.4, 0.86), (-1.4, 2.0), (-0.5, 1.84), (0.22, 1.38), (0.94, 0.92)]
    u = k_(t, L11, W_ALMOST + .2) * (len(path) - 1); i = min(int(u), len(path) - 2); f = u - i
    return path[i][0] + (path[i + 1][0] - path[i][0]) * f, path[i][1] + (path[i + 1][1] - path[i][1]) * f
def crawler(o, t, face=DETER, reach=0.0, nood=SCARED):
    x, y = crawl_pos(t); M = T(x, y + 0.05, -2.0) @ RY(math.pi / 2) @ T(0, 0.55, -0.6) @ RX(1.25)
    c = math.sin(t * 10)
    return milo(o, 0, 0, t, face, dict(aL=-1.4 + 0.3 * c, aR=-1.4 - 0.3 * c - 0.6 * reach, eL=0.2, eR=0.2 - 0.2 * reach, lL=0.25 * c, lR=-0.25 * c, kL=0.9, kR=0.9, nod=-0.9), nood=nood, M=M)
def s22(t):   # I crawled across it, super slow.: Milo crawls along the top of the bridge, sweat drops, everybody holds their breath
    o = []; store(o, t); chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t, wob=0.4)
    Hd, M, P = crawler(o, t)
    sph(o, Hd @ T(0.32, 0.15 - 0.2 * ((t * 1.5) % 1), 0.33) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < -1 and abs(x) > 3], face=SCARED, seed=220)
    x, y = crawl_pos(t)
    return o, cam((x + 0.6, y + 2.3, 4.2), (x + 0.4, y + 0.8, -2.0), (x + 0.6, y + 2.2, 3.8), (x + 0.4, y + 0.8, -2.0), 0.5, fov=54, t=t), ROOM, {}
def s23(t):   # Almost there.: close, Milo's hand stretches down from the last couch, fingers just above the shining chain
    o = []; store(o, t); chain_obj(o, T(*CH) @ S(1.3), 0.8 + 0.4 * math.sin(t * 8)); bridge(o, t)
    Hd, M, P = crawler(o, t, DETER, reach=k_(t, W_ALMOST, L12))
    return o, cam((CH[0] + 1.2, 1.4, CH[2] + 2.8), (CH[0] - 0.4, 0.9, CH[2]), (CH[0] + 1.0, 1.3, CH[2] + 2.4), (CH[0] - 0.4, 0.8, CH[2]), k_(t, W_ALMOST - .1, L12), fov=52, t=t), ROOM, {}
FRONT = [(-3.0, 6.0), (0.0, 6.6), (3.0, 6.0)]
def dan_hop(t, t0):
    u = (t - t0) * 0.7; i = int(u) % 2; f = u % 1.0
    a = FRONT[0] if i == 0 else FRONT[2]; b = FRONT[2] if i == 0 else FRONT[0]
    seg = f * 2; j = min(int(seg), 1); g = seg - j
    p0 = a if j == 0 else FRONT[1]; p1 = FRONT[1] if j == 0 else b
    return arc_p((p0[0], 0.72, p0[1]), (p1[0], 0.72, p1[1]), g, 1.2)
def s24(t):   # Then Dan came bouncing across the beds, dribbling.: wide, Dan boings bed to bed in the front row, dribbling
    o = []; store(o, t)
    for i, (x, z) in enumerate(FRONT): bed(o, T(x, 0, z) @ S(1, 1 - 0.1 * pulse((t * 1.4 + i * 0.5) % 1, 0.0, 0.3), 1), BEDC[i + 2])
    p = dan_hop(t, L12 - .3); dan(o, p[0], p[2], t, GRIN, 0.45, y=p[1] - 0.72 + 0.72)
    shoppers(o, t, [(x, z, y) for x, z, y in SHOP if z < 0], face=SCARED, seed=240)
    return o, cam((0.4, 4.0, 16.0), (0, 1.8, 3.0), (0.4, 3.8, 15.0), (0, 1.8, 3.0), k_(t, L12 - .1, W_DRIB), fov=56, t=t), ROOM, {}
def s25(t):   # dribbling.: close, Dan dribbles on the mattress, the bed boings with every bounce
    o = []; store(o, t); bed(o, T(0, 0, 0), BEDC[2])
    dan(o, 0.0, -0.3, t, STAR, 0.4, y=0.72)
    return o, close((0.0, -0.3), 3.8, 3.3, k_(t, W_DRIB - .1, HU), t, h=2.9, yaw=-0.2, shake=0.02), ROOM, {}
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def s26(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the bed and the floor shake
    o = []; store(o, t, bounce=0.15); bed(o, T(0, 0.12 * abs(math.sin(t * math.pi / 0.45)), 0), BEDC[2])
    dan(o, 0.0, -0.3, t, STAR, 0.45, fire=1.0, y=0.72 + 0.12 * abs(math.sin(t * math.pi / 0.45)))
    return o, cam((0.6, 0.8, 4.4), (0.2, 2.6, -0.3), (0.55, 0.85, 4.0), (0.2, 2.6, -0.3), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s27(t):   # HUSS 2: overhead, every bed and sofa in the store hops to the beat, shoppers bounce
    o = []; store(o, t, bounce=0.35, ceiling=False); b = 0.35 * abs(math.sin(t * math.pi / 0.45))
    shoppers(o, t, fn=lambda i, x, z: dict(face=GRIN, tilt=0.1 * math.sin(t * 7 + i)), seed=270, hop=0.0)
    for i, (x, z, y) in enumerate(SHOP[:0]): pass
    chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t, wob=1.5)
    return o, cam((0.0, 14.0, 6.0), (0, 0.5, -2.0), (0.0, 13.5, 5.4), (0, 0.5, -2.0), k_(t, HU2 - .1, HU3), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s28(t):   # HUSS 3: on top of the wobbling couch staircase Milo clings on, Noodle hangs on to his braids
    o = []; store(o, t, bounce=0.2); chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t, wob=2.5)
    Hd, M, P = crawler(o, t, SCARED, nood=VSHOCK)
    x, y = crawl_pos(t)
    return o, cam((x + 0.9, y + 1.6, 3.4), (x + 0.2, y + 0.9, -2.0), (x + 0.8, y + 1.5, 3.0), (x + 0.2, y + 0.9, -2.0), k_(t, HU3 - .1, L13), fov=52, t=t, shake=huss_shake(t) * 0.7), ROOM, {}
def s29(t):   # The whole store shook.: wide, lamps swing, everything rattles, shoppers wobble on their islands
    o = []; store(o, t, shake=0.15, bounce=0.1); chain_obj(o, T(*CH) @ S(1.3), 0.6); bridge(o, t, wob=2.0)
    shoppers(o, t, fn=lambda i, x, z: dict(face=SCARED, tilt=0.25 * math.sin(t * 13 + i), arms=0.7), seed=290)
    return o, cam((0.4, 5.0, 12.5), (0, 1.8, -3.0), (0.4, 4.8, 11.8), (0, 1.8, -3.0), k_(t, L13 - .1, W_MY13), fov=60, t=t, shake=0.08), ROOM, {}
def s30(t):   # My bridge fell apart.: the bridge flies apart piece by piece, Milo flips into the air
    o = []; store(o, t); chain_obj(o, T(*CH) @ S(1.3), 0.6); g = W_FELL13 - .1; bridge(o, t, fall=g)
    u = k_(t, g, L14 + .1)
    milo(o, 0.6, -2.0, t, YELL, dict(aL=-2.8, aR=-2.8, lL=0.6, lR=-0.6, kL=0.5, kR=0.5), nood=YELL, y=1.2 + 2.6 * eout(u), yaw=0.3)
    return o, cam((0.8, 2.4, 7.4), (0.2, 2.2, -2.0), (0.8, 2.6, 6.8), (0.2, 3.0, -2.0), k_(t, W_MY13 - .1, L14), fov=58, t=t, shake=0.07 * pulse(t, g, .5)), ROOM, {}
def fan_milo(o, t, face=YELL, spin=1.0, t0=None, hang=0.0):
    a = fan_ang(t) * (1 + 6 * spin) if t0 is None else fan_ang(t0) + (t - t0) * (2.2 + 14 * spin)
    tip = blade_tip(a, 1.35); yaw = a + math.pi
    M = T(tip[0], tip[1] - 2.72 - hang, tip[2]) @ RY(yaw) @ RZ(0.5 * spin)
    Hd, M, P = milo(o, 0, 0, t, face, dict(aL=-3.05, aR=-3.05, sL=0.12, sR=0.12, eL=0.0, eR=0.0, lL=0.5 * spin, lR=0.3 * spin), nood=VSHOCK, narms=1.0, M=M)
    return a, Hd, M
def s31(t):   # I jumped and grabbed the ceiling fan.: low angle, Milo leaps up and catches a fan blade, SMUG grin
    o = []; g = W_GRAB + .05; u = k_(t, L14, g)
    if t < g:
        store(o, t); milo(o, 0.6, -2.0, t, DETER, dict(aL=-3.0, aR=-3.0), nood=VSHOCK, y=3.5 + 0.2 * u, yaw=1.57 * u)
    else:
        store(o, t, fan=fan_ang(g) + (t - g) * 2.6); fan_milo(o, t, GRIN, 0.15, g)
    dingfx(o, blade_tip(fan_ang(g)), t, g, 0.9)
    return o, cam((0.6, 1.0, 5.2), (0, 5.2, -2.0), (0.55, 1.05, 4.8), (0, 5.4, -2.0), k_(t, L14 - .1, W_IT14), fov=64, t=t, shake=0.04 * pulse(t, g, .3)), ROOM, {}
def s32(t):   # It spun me so fast,: from below, the fan whips Milo round and round, speed lines, his braids fly
    o = []; g = W_GRAB + .05; sp = k_(t, W_IT14, X('fast', W_IT14))
    a = fan_ang(g) + (t - g) * (2.6 + 18 * sp)
    store(o, t, fan=a); fan_milo(o, t, YELL, sp, g) if False else None
    tip = blade_tip(a, 1.35); M = T(tip[0], tip[1] - 2.72, tip[2]) @ RY(a + math.pi) @ RZ(0.6 * sp)
    milo(o, 0, 0, t, YELL if sp > .3 else GRIN, dict(aL=-3.05, aR=-3.05, sL=0.12, sR=0.12, lL=0.6 * sp, lR=0.4 * sp), nood=VSHOCK, narms=1.0, M=M)
    for k in range(6): box(o, T(*FAN) @ RY(a - 0.25 * k) @ T(1.35, -1.5, 0), 0.012, 0.9, 0.08, PAPER, 0.01, 0.2, 0.6 * sp * (1 - k / 6), shadow=False)
    return o, cam((0.3, 1.4, 4.2), (0, 4.2, -2.0), (0.3, 1.4, 3.9), (0, 4.2, -2.0), 0.5, fov=62, t=t, shake=0.05 * sp), ROOM, {}
PILLOWS = [(x + q * 0.5, 0.82, z - 1.2) for k, x, z, ry, c in FURN if k == 'bed' for q in (-1, 1)]
def s33(t):   # ...every pillow exploded.: the wind from the fan bursts every pillow on every bed, POOF POOF, feathers blast out
    o = []; store(o, t, fan=t * 25)
    for i, p in enumerate(PILLOWS): poof(o, p, t, W_EXPL - .15 + 0.04 * i, 1.0, 0.5)
    feathers(o, t, W_EXPL - .15, 90, 3, burst=PILLOWS)
    shoppers(o, t, [s for i, s in enumerate(SHOP) if i % 3 == 0], face=VSHOCK, seed=330)
    return o, cam((0.4, 4.8, 11.0), (0, 1.6, -3.5), (0.4, 4.6, 10.4), (0, 1.6, -3.5), k_(t, W_EVERY - .1, L15), fov=60, t=t, shake=0.05), ROOM, {'flash': .15 * pulse(t, W_EXPL, .15)}
def s34(t):   # It snowed feathers... inside.: feathers drift down like snow, shoppers look up amazed, catch them on their tongues
    o = []; store(o, t, fan=t * 25); feathers(o, t, W_EXPL - .15, 140, 3)
    shoppers(o, t, fn=lambda i, x, z: dict(face=(STAR, VSHOCK, GRIN)[i % 3], nod=-0.4, arms=0.6 * (i % 2)), seed=340)
    return o, cam((0.3, 2.0, 9.5), (0, 3.4, -3.0), (0.3, 2.0, 8.8), (0, 3.8, -3.0), k_(t, L15 - .1, HEL), fov=60, t=t), ROOM, {}
def s35(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle, feathers on his head
    o = []; store(o, t, fan=t * 25)
    for i in range(3): box(o, T(-0.1 + 0.12 * i, 2.18 + 0.02 * i, 0.05) @ RZ(0.4 * i - 0.4), 0.1, 0.012, 0.04, PAPER, 0.02, 0.2)
    return ncu(o, t, HEL, L16 - .3, ROOM, HELLY, flat=True, d0=1.6, d1=1.35)
def s36(t):   # Then the fan let go.: the blade snaps loose, Milo flies off across the store, YELL
    o = []; g = W_GO16; store(o, t, fan=t * 20)
    u = k_(t, g - .3, W_I16 + .1)
    p = (1.2 + 0.6 * u, 3.8 - 0.6 * u * u, -2.0)
    milo(o, p[0], p[2], t, YELL, dict(aL=-3.0, aR=-2.6, lL=0.6, lR=-0.5, kL=0.6, kR=0.4, lean=0.4 * u), nood=YELL, narms=1.0, y=p[1], yaw=0.4)
    if t > g - .3: box(o, T(1.6 + 0.8 * u, 6.5 - 2 * u * u, -2.0) @ RZ(3 * u), 0.8, 0.02, 0.17, WOOD, 0.02, 0.4)
    return o, cam((1.0, 3.0, 7.0), (1.2, 4.0, -2.0), (1.0, 3.0, 6.6), (1.4, 3.7, -2.0), k_(t, L16 - .1, W_I16), fov=60, t=t, shake=0.06 * pulse(t, g, .4)), ROOM, {}
def fall_y(t): return 3.2 - 2.2 * ease(k_(t, W_I16 - .1, L18 + .3))
def s37(t):   # I fell straight at the floor.: camera on the carpet looking straight up: Milo falls at us, the chain gleams below
    o = []; store(o, t, fan=t * 20); chain_obj(o, T(*CH) @ S(1.3), 0.8)
    y = fall_y(t)
    milo(o, CH[0], CH[2], t, YELL, dict(aL=-2.8, aR=-2.8, sL=0.6, sR=0.6, lL=0.5, lR=-0.5), nood=YELL, narms=1.0, y=y, M=T(CH[0], y + 2.0, CH[2]) @ RX(-1.4) @ T(0, -0.9, 0))
    speedlines(o, (CH[0], y + 3.4, CH[2]), t, 12, 1.4, vert=True)
    return o, cam((CH[0] + 0.3, 0.35, CH[2] + 0.6), (CH[0], 6.0, CH[2] - 0.3), (CH[0] + 0.3, 0.35, CH[2] + 0.55), (CH[0], 6.0, CH[2] - 0.3), 0.5, fov=66, t=t, shake=0.03), ROOM, {}
def s38(t):   # My whole house.: close, Milo mid-air, CRY, wind in his braids; far below, the carpet
    o = []; store(o, t, fan=t * 20)
    y = fall_y(t); Hd, M, P = milo(o, CH[0], CH[2], t, CRY, dict(aL=-2.6, aR=-2.6, sL=0.6, sR=0.6, lL=0.4, lR=-0.4), nood=CRY, narms=1.0, y=y)
    speedlines(o, pt(Hd, (0, 0.3, 0)), t, 10, 1.6, vert=True)
    return o, cam((CH[0] + 0.2, y + 2.4, CH[2] + 3.2), (CH[0], y + 2.2, CH[2]), (CH[0] + 0.2, y + 2.3, CH[2] + 2.9), (CH[0], y + 2.1, CH[2]), k_(t, L17 - .1, W_GONE), fov=48, t=t, shake=0.03), ROOM, {}
def s39(t):   # Gone.: outside, Milo's house (gold door) shakes on its lot, ready to take off
    o = []; street(o, t, (-1, 1), 99.0, shakeh=1.0, wc=C('#26262E'))
    box(o, T(5.6 - 1.38, 0.75, -5.0) @ RY(-math.pi / 2), 0.33, 0.75, 0.05, GOLD, 0.03, 0.9, 0.2)
    return o, cam((-2.5, 3.0, 4.0), (5.0, 2.4, -5.0), (-2.2, 3.0, 3.4), (5.0, 2.4, -5.0), k_(t, W_GONE - .1, L18), fov=52, t=t, shake=0.02), ENV_DAY, {}
def s40(t):   # But the couch guy threw his sofa.: the couch guy heaves his whole sofa over his head and throws it
    o = []; store(o, t, skip=(6,))
    g = W_THREW + .1; u = k_(t, g, g + .9)
    Hd, M, P = body(o, 'couchg', -6.4, -1.0, t, YELL, dict(aL=-3.0, aR=-3.0, sL=0.3, sR=0.3) if t < g + .2 else dict(aL=-1.4, aR=-1.4), yaw=1.2, y=0.0)
    beard(o, Hd)
    p = arc_p((-6.4, 3.3, -1.0), (CH[0], 0.2, CH[2]), u, 2.0)
    sofa(o, T(*p) @ RY(math.pi / 2 + 3 * u) @ RZ(2 * u), SOFAC[0])
    return o, cam((-3.2, 3.4, 2.8), (-6.4, 2.4, -1.0), (-3.1, 3.4, 2.6), (-3.0, 2.6, -1.6), k_(t, W_THREW, W_THE18), fov=60, t=t), ROOM, {}
def s41(t):   # The lamp lady threw a bed.: the lamp lady flings a bed; the whole town throws furniture, it all flies at the chain spot
    o = []; store(o, t)
    g = W_BED18 - .2; u = k_(t, g, g + .8)
    body(o, 'lampl', 0.0, -6.2, t, YELL, dict(aL=-3.0, aR=-3.0, sL=0.3, sR=0.3) if t < g + .1 else dict(aL=-1.2, aR=-1.2), yaw=0.36, y=0.72)
    p = arc_p((0.0, 4.0, -6.2), (CH[0], 0.5, CH[2]), u, 2.0); bed(o, T(*p) @ RY(2 * u) @ RX(1.2 * u), BEDC[2])
    r = random.Random(4)
    for i in range(6):
        s0 = (r.uniform(-8, 8), 2.0, r.uniform(-9, 4)); v = k_(t, g + 0.1 * i, g + 0.8 + 0.1 * i)
        if 0 < v < 1: chair(o, T(*arc_p(s0, (CH[0], 0.4, CH[2]), v, 2.0)) @ RZ(6 * v) @ RX(4 * v), SOFAC[i % 7])
    return o, cam((1.2, 2.9, -0.6), (0.0, 2.6, -6.2), (1.2, 2.9, -0.9), (0.0, 2.8, -6.2), k_(t, W_THE18 - .1, L19), fov=58, t=t), ROOM, {}
def s42(t):   # I landed on a mountain of furniture,: wide low, furniture piles up just in time, Milo lands on top, BOING, poof
    o = []; store(o, t); t0 = L19 - .6; mountain(o, t, t0)
    g = W_MOUNT; y = MTOP[1] + max(0.0, 2.4 * (1 - k_(t, L19 - .1, g)))
    milo(o, MTOP[0], MTOP[2], t, YELL if t < g else STAR, dict(squash=1 - 0.2 * pulse(t, g, .3), aL=-2.6, aR=-2.6), nood=VSHOCK if t < g else STAR, narms=1.0, y=y)
    poof(o, (MTOP[0], MTOP[1], MTOP[2] + 0.5), t, g, 2.0, 0.6)
    shoppers(o, t, [(x, z, yy) for x, z, yy in SHOP if z < 0], face=VSHOCK, seed=420)
    return o, cam((0.6, 1.4, 8.6), (CH[0], 2.6, CH[2]), (0.6, 1.5, 8.0), (CH[0], 2.7, CH[2]), k_(t, L19 - .1, W_RIGHT), fov=58, t=t, shake=0.06 * pulse(t, g, .4)), ROOM, {}
def s43(t):   # ...right on top of my chain!: close, Milo on the pile holds the chain up high, STAR, gold rays
    o = []; store(o, t); mountain(o, 99.0, 0.0)
    Hd, M, P = milo(o, MTOP[0], MTOP[2], t, STAR, dict(aR=-3.0, eR=0.1, sR=0.3, aL=-1.0), nood=STAR, narms=1.0, y=MTOP[1])
    hand = pt(M, (0.75, 3.1, 0.1))
    if t < CHAIN_BACK: chain_obj(o, T(*hand) @ RX(1.4) @ S(1.1), 1.0)
    rayburst(o, hand, t, W_CHAIN19, GOLD, 1.2, 0.5)
    return o, close((MTOP[0], MTOP[2]), 4.2, 3.7, k_(t, W_RIGHT - .1, L20), t, h=MTOP[1] + 2.5), ROOM, {}
def s44(t):   # The bunny yelled the loudest.: the bunny on a lamp-top takes a giant breath
    o = []; store(o, t); mountain(o, 99.0, 0.0); flamp(o, T(0, 0, 0.5))
    sc = 1.4 + 0.25 * k_(t, W_BUNNY, PAT); bunny(o, T(0, 2.45, 0.5) @ S(sc), t, HAM, 0.5)
    return o, cam((0.3, 3.2, 5.0), (0, 3.0, 0.5), (0.25, 3.2, 4.5), (0, 3.1, 0.5), k_(t, L20 - .1, PAT), fov=50, t=t), ROOM, {}
def s45(t):   # PATRYK!: the bunny screams, the whole store jumps, pillows pop into the air
    o = []; store(o, t, bounce=0.3); mountain(o, 99.0, 0.0)
    shoppers(o, t, fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))), seed=450)
    flamp(o, T(0, 0, 3.0)); bunny(o, T(0, 2.45, 3.0) @ S(1.7 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 3.4, 3.4), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 3.6, 9.0), (0.0, 3.0, 2.0), (0.0, 3.6, 8.4), (0.0, 3.1, 2.0), k_(t, PAT, PAT + .8), fov=54, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def pillow_fight(o, t, t0, n=14, seed=7):
    r = random.Random(seed)
    for i in range(n):
        a = SHOP[r.randrange(len(SHOP))]; b = SHOP[r.randrange(len(SHOP))]; ph = r.random()
        u = ((t - t0) * 0.8 + ph) % 1.0
        p = arc_p((a[0], a[2] + 1.6, a[1]), (b[0], b[2] + 1.6, b[1]), u, 1.5)
        pillow(o, T(*p) @ RY(5 * u + i) @ RX(3 * u), (PAPER, PINKC, YEL, CYAN)[i % 4])
def party(o, t, pot=False):
    store(o, t); mountain(o, 99.0, 0.0); feathers(o, t, 0.0, 60, 5)
    shoppers(o, t, fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH, YELL)[i % 4], arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i)), seed=540)
    pillow_fight(o, t, L21)
    if pot: potato(o, T(-1.6, 0.72, 3.4) @ S(1.0), t, 1.0)
def s46(t):   # We had a pillow fight on the beds,: wide, pillows fly from island to island, feathers everywhere
    o = []; party(o, t)
    milo(o, MTOP[0], MTOP[2], t, STAR, dance(t, 0.0, GRIN), nood=STAR, narms=1.0, y=MTOP[1])
    return o, cam((0.5, 5.0, 13.0), (0, 2.0, -2.5), (0.4, 4.8, 12.2), (0, 2.0, -2.5), k_(t, L21 - .1, W_POT), fov=60, t=t), ROOM, {}
def s47(t):   # ...and the potato sang.: Papa Frita pops up out of a pile of pillows on a bed
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25)); bed(o, T(-1.6, 0, 3.4), BEDC[4])
    potato(o, T(-1.6, 0.72 - 2.4 * (1 - up), 3.4) @ S(1.0), t, .5)
    for i in range(6): pillow(o, T(-1.6 + 0.5 * math.cos(i), 0.85 + 1.5 * pulse(t, W_POT + .05, .5) * (i % 2 + 0.5), 3.4 + 0.5 * math.sin(i)) @ RY(i), (PAPER, PINKC, YEL)[i % 3])
    return o, cam((-1.0, 3.8, 8.6), (-1.6, 2.9, 3.4), (-1.0, 3.8, 9.1), (-1.6, 3.0, 3.4), k_(t, W_POT, PAPA), fov=54, t=t), ROOM, {}
def s48(t):   # PAPA FRITAS: party, Milo dances on the furniture mountain, the potato sings on a bed
    o = []; party(o, t, pot=True); bed(o, T(-1.6, 0, 3.4), BEDC[4]); confetti(o, (0, 6.0, 0.0), t - PAPA, n=80, seed=6, spread=7)
    milo(o, MTOP[0], MTOP[2], t, STAR, dance(t, 1.0, GRIN), nood=STAR, narms=1.0, y=MTOP[1])
    return o, cam((0.4, 3.4, 10.6), (0.2, 3.0, 0.0), (0.3, 3.4, 10.0), (0.2, 3.1, 0.0), k_(t, PAPA, PAPA + 1.1), fov=58, t=t), ROOM, {}
def s49(t):   # overhead party
    o = []; store(o, t, ceiling=False); mountain(o, 99.0, 0.0); feathers(o, t, 0.0, 60, 5)
    shoppers(o, t, fn=lambda i, x, z: dict(face=GRIN, arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i))), seed=540)
    pillow_fight(o, t, L21); bed(o, T(-1.6, 0, 3.4), BEDC[4]); potato(o, T(-1.6, 0.72, 3.4) @ S(1.0), t, 1.0)
    milo(o, MTOP[0], MTOP[2], t, STAR, dance(t, 0.5, GRIN), nood=STAR, narms=1.0, y=MTOP[1])
    return o, cam((0, 14.0, 7.0), (0, 1.0, -1.5), (0, 13.4, 6.4), (0, 1.2, -1.5), k_(t, PAPA + 1.1, L22), fov=58, t=t), ROOM, {}
def s50(t):   # I did my player pose...: low angle, Milo on the summit leans back, finger guns, chain shining
    o = []; party(o, t)
    lk = k_(t, L22, W_POSE + .2); kick = pulse(t, W_AND22 + .05, .35)
    milo(o, MTOP[0], MTOP[2], t, SMUG, dict(lean=-0.2 * lk, aL=-1.5 * lk, aR=-1.5 * lk, eL=0.3, eR=0.3, sL=0.2, sR=0.2, lR=-0.7 * kick), nood=SIDEEYE, y=MTOP[1])
    rayburst(o, (MTOP[0], MTOP[1] + 1.6, MTOP[2] + 0.4), t, W_POSE, GOLD, 0.8, 0.4)
    return o, cam((CH[0] + 0.3, MTOP[1] + 1.2, CH[2] + 4.3), (CH[0], MTOP[1] + 1.9, CH[2]), (CH[0] + 0.3, MTOP[1] + 1.25, CH[2] + 3.9), (CH[0], MTOP[1] + 1.95, CH[2]), k_(t, L22 - .1, W_AND22), fov=56, t=t), ROOM, {}
def shoe(o, M):
    box(o, M @ T(0, 0.03, 0.03), 0.232, 0.032, 0.284, C('#E0202F'), 0.024, 0.5); box(o, M @ T(0, 0.075, 0.03), 0.222, 0.03, 0.272, PAPER, 0.024, 0.4)
    box(o, M @ T(0, 0.21, -0.02), 0.205, 0.12, 0.215, C('#F6F6F6'), 0.06, 0.45)
    for q in (-1, 1): box(o, M @ T(q * 0.1, 0.25, 0.3) @ RY(q * 0.5), 0.02, 0.012, 0.18, C('#F4F4F4'), 0.01, 0.3, shadow=False)
def s51(t):   # ...and my shoe fell off.: the white high-top tumbles down the furniture mountain, bounce, bounce, onto the carpet
    o = []; party(o, t)
    u = k_(t, W_AND22, N2 - .1); x = CH[0] + 0.3 + 1.6 * u; y = max(0.0, MTOP[1] * (1 - u) + 0.6 * abs(math.sin(u * 9)) * (1 - u))
    sp_ = (x, y, CH[2] + 0.9 + 1.0 * u); shoe(o, T(*sp_) @ RY(4 * u) @ RX(6 * u) @ S(2.0))
    return o, cam((sp_[0] + 0.5, sp_[1] + 0.9, sp_[2] + 2.6), (sp_[0], sp_[1] + 0.2, sp_[2]), None, None, 0.0, fov=52, t=t), ROOM, {}
def s52(t):   # Noodle: "Bro."
    o = []; store(o, t); return ncu(o, t, N2, N2 + .4, ROOM, flat=True)
def s53(t):   # Told you.: Noodle on Milo's shoulder crosses his arms, deadpan; Milo SCARED, one sock showing
    o = []; party(o, t)
    milo(o, MTOP[0], MTOP[2], t, SCARED, dict(aL=-0.6, aR=-0.6), nood=HAMSHOUT if talking(t, W_TOLD, L24 - .2) else HAMFLAT, narms=-0.4, nscale=0.78, y=MTOP[1])
    return o, close((MTOP[0] + 0.4, MTOP[2]), 3.3, 3.0, k_(t, W_TOLD - .1, L24), t, h=MTOP[1] + 2.4), ROOM, {}
def s54(t):   # My sock touched the floor.: low close, Milo's white-socked foot slides down the pile and touches the carpet: red ring, house flies
    o = []; store(o, t); mountain(o, 99.0, 0.0)
    g = W_FLOOR24 - .15; yb = 0.6 * (1 - k_(t, L24, g))
    F = T(CH[0] + 1.9, yb, CH[2] + 1.2) @ RY(-0.3)
    box(o, F @ T(0, 0.75, -0.05), 0.24, 0.6, 0.25, C('#6E8FBF'), 0.08, 0.25)                    # baggy denim
    box(o, F @ T(0, 0.12, 0.02), 0.2, 0.14, 0.2, PAPER, 0.08, 0.2); box(o, F @ T(0, 0.08, 0.2), 0.19, 0.08, 0.14, PAPER, 0.07, 0.2)   # white sock
    redring(o, (CH[0] + 1.9, 0, CH[2] + 1.3), t, g, 1.3, 0.7)
    flyhouse(o, (CH[0] + 1.9, 1.6, CH[2] + 1.0), t, g + .1, 0.35, 1.0, 5.0, C('#26262E'))
    dingfx(o, (CH[0] + 1.9, 0.2, CH[2] + 1.3), t, g, 1.0, RED)
    return o, cam((CH[0] + 2.6, 0.6, CH[2] + 3.6), (CH[0] + 1.8, 0.8, CH[2] + 1.0), (CH[0] + 2.5, 0.65, CH[2] + 3.3), (CH[0] + 1.8, 1.2, CH[2] + 1.0), k_(t, L24 - .1, W_BEC), fov=56, t=t, shake=0.05 * pulse(t, g, .35)), ROOM, {'flash': .12 * pulse(t, g, .12)}
def s55(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_FLOOR1 - .1, s02), (W_LOSE - .1, s03), (L2 - .1, s04), (W_FURN - .1, s05), (L3 - .1, s06), (W_HE3 - .1, s07),
        (L4 - .1, s08), (W_NOW4 - .1, s09), (L5 - .1, s10), (W_JUMP - .1, s11), (L6 - .1, s12), (W_PLAYERS - .1, s13), (N1 - .1, s14),
        (W_YOUR - .1, s15), (L8 - .1, s16), (W_AND8 - .1, s17), (L9 - .1, s18), (L10 - .1, s19), (W_A10 - .1, s20), (W_TEN - .1, s21),
        (L11 - .1, s22), (W_ALMOST - .1, s23), (L12 - .1, s24), (W_DRIB - .1, s25), (HU - .08, s26), (HU2 - .08, s27), (HU3 - .08, s28),
        (L13 - .1, s29), (W_MY13 - .1, s30), (L14 - .1, s31), (W_IT14 - .1, s32), (W_EVERY - .1, s33), (L15 - .1, s34), (HEL - .1, s35),
        (L16 - .1, s36), (W_I16 - .1, s37), (L17 - .1, s38), (W_GONE - .1, s39), (L18 - .1, s40), (W_THE18 - .1, s41), (L19 - .1, s42),
        (W_RIGHT - .1, s43), (L20 - .1, s44), (PAT - .08, s45), (L21 - .1, s46), (W_POT - .1, s47), (PAPA - .08, s48), (PAPA + 1.1, s49),
        (L22 - .1, s50), (W_AND22 - .1, s51), (N2 - .1, s52), (W_TOLD - .1, s53), (L24 - .1, s54), (W_BEC - .1, s55)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['TOUCH THE FLOOR', '= LOSE YOUR HOUSE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['floor,'], ['lose', 'your', 'house.'], ['big', 'sale'], ['furniture', 'store.'], ['nine', 'years.'], ['sofa.'], ['once.'],
               ['rug'], ['bed', 'to', 'bed.'], ['player.'], ['never', 'touch'], ["shoe's", 'untied.'], ['gold', 'chain'], ['floor.'],
               ['Just', 'carpet.'], ['bridge.'], ['chair,'], ['table,'], ['fridge,'], ['ten', 'couches.'], ['Almost', 'there.'],
               ['bouncing'], ['shook.'], ['fell', 'apart.'], ['ceiling', 'fan.'], ['so', 'fast,'], ['exploded.'], ['feathers...'], ['inside.'],
               ['let', 'go.'], ['Gone.'], ['threw'], ['sofa.'], ['bed.'], ['mountain'], ['chain!'], ['bunny'], ['loudest.'], ['pillow', 'fight'],
               ['potato'], ['player', 'pose...'], ['shoe', 'fell', 'off.'], ['Told', 'you.'], ['sock'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 49
