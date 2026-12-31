"""Episode 47 (New Year's Day on Milo's snowy street; new set pieces: houses that fly whole across the street, a tower of houses on
Pip's lawn up to the clouds, a gym with a glass elevator, a doghouse, a frozen pond, a snowman with an igloo, a sun with a face):
in this town, break your New Year's resolution, and whoever catches you gets your house.
Frame 1: Milo's big face (shades DOWN) in the New Year's crowd; FIRST_HIT 0.3 s: the kid next to him bites a cookie (no-sweets
resolution), the girl on the other side points + whistles, and his house lifts off and flies onto her lawn.
No roll call (LEARNINGS 2026-12-31 #1): line 2 drops straight into the story. Milo's resolution: never take off his shades;
Noodle: "Bro. Big mistake." One-off rival Pip, a new kid with a whistle, resolution "catch everybody by sunset": she catches the
jogger eating a donut (house flies), the gym guy in the elevator (house flies), by lunch half the street, even the dog's house.
Dan promised to dribble forever, can't stop, not even in his sleep ({huss} at 25.1 s, ball on fire); she can't catch him, so she
catches a snowman who promised not to melt, the sun comes out ({helly}). Pip's tower of houses up to the clouds; she comes for
Milo, who can't see in his shades: walks into a pole, a lake; Noodle: "Bro. Take them off." Never! Pip forgot the smallest one:
Noodle: "Bro. Catch me.", runs circles round her, sunset, she missed one hamster: Pip broke her own resolution, Noodle caught her,
every house flies home, the bunny yells ({patryk}), street party at sunset, the potato sings ({papa_fritas}). Backfire: Milo
takes his shades off once to see the party, Noodle: "Bro. Pip saw.", tweet, Pip has his house, because... -> line 1.
No mayor (ep46 had him). One-off rival loses to her own rule, Noodle saves the day, the hero loses at the end."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
import cast as _cast
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF')
WOOD = C('#B9824A'); DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINK = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A')
DIRT = C('#8A6A4A'); ICE = C('#BFE8FF'); BROWN = C('#A0673A'); FIRE = C('#FF7A1A'); FIRE2 = C('#FFD23A')
CHARS['pip'] = dict(CHARS['kid2'], shirt=C('#FF8A1A'), pants=C('#24345A'), shoes=C('#FFFFFF'), hair=C('#6B3E1F'), hairstyle='long', face=GIRL, scale=0.98, badge=BADGE_STAR)
CHARS['jog'] = dict(CHARS['adult2'], shirt=C('#2CC4C4'), pants=C('#24242E'), shoes=C('#FF6FA8'), hair=C('#C7652C'), hairstyle='short', face=HAPPY)
CHARS['gym'] = dict(CHARS['adult1'], shirt=C('#E23B3B'), pants=C('#2E2E3A'), hair=C('#1E1E26'), hairstyle='short', face=GRIN, scale=1.2)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3)); GOLDL = dict(ENV_GOLD, sunc=hexc('#FFC890', 2.45)); ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- Milo's shades: 'up' (pushed up, the usual look), 'down' (over his eyes: his resolution), 'off'
SH = ['down']
_ph = _cast.player_head
def _player_head(o, Hd, hc, t=0.0, shades=True):
    _ph(o, Hd, hc, t, shades and SH[0] == 'up')
    if shades and SH[0] == 'down':
        for sd in (-1, 1):
            box(o, Hd @ T(sd * 0.155, 0.05, 0.352), 0.14, 0.08, 0.022, C('#0E0E12'), 0.03, 1.0)
            box(o, Hd @ T(sd * 0.155 - 0.05, 0.08, 0.376) @ RZ(0.5), 0.05, 0.009, 0.006, C('#9FB4D8'), 0.004, 0.9, 0.6, shadow=False)
            box(o, Hd @ T(sd * 0.37, 0.07, 0.15), 0.015, 0.02, 0.2, C('#0E0E12'), 0.01, 0.9)
        box(o, Hd @ T(0, 0.09, 0.36), 0.04, 0.014, 0.02, GOLD, 0.01, 0.95)
        sph(o, Hd @ T(0.385, -0.05, 0.02) @ S(0.045), C('#E8F4FF'), 0.95, 0.4)
_cast.player_head = _player_head

# ---------- word times
L1 = X('In'); W_RES = X('resolution'); W_CATCH = X('catches'); L2 = X("It's"); W_WORST = X('worst'); L3 = X('I', W_WORST)
W_NOT = X('Not', L3); N1 = X('Bro'); W_BIG = X('Big'); L5 = X('Then'); W_PIP5 = X('Pip', L5); L6 = X('Her'); W_CATCH6 = X('Catch')
L7 = X('She', W_CATCH6); TW1 = X('Tweet', L7); W_HIS7 = X('His'); L8 = X('She', W_HIS7); TW2 = X('Tweet', L8); L9 = X('By', TW2)
W_EVEN = X('Even'); L10 = X('Dan'); W_SO10 = X('So', L10); W_NOT10 = X('Not', W_SO10)
HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1); L12 = X('She', HU3); W_SO12 = X('So', L12)
L13 = X('He', W_SO12); W_AND13 = X('and', L13); W_SUN = X('sun', L13); HEL = X('What'); L15 = X('Pip', HEL); W_UP = X('Up')
L16 = X('Then', W_UP); W_BUT16 = X('But', L16); L17 = X('I', X('see', W_BUT16) + .05); W_POLE = X('pole', L17); W_LAKE = X('A', L17)
N2 = X('Bro', W_LAKE); W_TAKE = X('Take'); L19 = X('Never'); W_A19 = X('A', L19); L20 = X('But', L19); W_SMALL = X('smallest')
N3 = X('Bro', L20); W_CATCHME = X('Catch', N3); L22 = X('Noodle', N3); L23 = X('Sunset'); W_MISSED = X('missed')
L24 = X('Pip', L23); W_AND24 = X('And', L24); L25 = X('Every', W_AND24); W_THE25 = X('The', L25); PAT = X('Patryk')
L26 = X('Everybody', PAT); W_POT = X('potato'); PAPA = X('Papa'); L28 = X('Then', PAPA); W_JUST = X('Just'); N4 = X('Bro', L28)
W_PIPSAW = X('Pip', N4); L29 = X('Tweet', N4); W_NOW29 = X('Now', L29); W_BEC = X('Because')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, sh='down'):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    SH[0] = sh
    try: Hd = person(o, 'milo', 'milo', M, P, t)
    finally: SH[0] = 'down'
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'jog': headband(o, Hd)
    return Hd, M, P
def whistle(o, Hd, blow=False, s=1.0):
    if blow:
        W_ = Hd @ T(0.05, -0.17, 0.42) @ RY(0.3) @ S(s)
        box(o, W_, 0.06, 0.045, 0.1, GOLD, 0.03, 0.95, 0.15); cyl(o, W_ @ T(0.0, 0.0, -0.05) @ RX(1.57) @ S(0.06, 0.06, 0.06), GOLD, 0.95, 0.15)
    else:
        box(o, Hd @ T(0.0, -0.75, 0.33), 0.06, 0.04, 0.08, GOLD, 0.03, 0.95, 0.15)
    for q in (-1, 1): box(o, Hd @ T(q * 0.18, -0.5, 0.3) @ RZ(q * 0.4), 0.015, 0.2, 0.015, RED, 0.01, 0.3, shadow=False)
def pip(o, x, z, t, face=SIDEEYE, pose=None, yaw=0.0, y=0.0, blow=False, book=False):
    Hd, M, P = body(o, 'pip', x, z, t, face, pose, yaw, y)
    whistle(o, Hd, blow)
    if book: notebook(o, M @ T(-0.55, 1.35, 0.6) @ RX(-0.4))
    return Hd, M, P
def notebook(o, M, checks=6, missing=0):
    box(o, M, 0.32, 0.42, 0.03, PAPER, 0.02, 0.2); box(o, M @ T(0, 0.43, 0.01), 0.33, 0.04, 0.035, RED, 0.02, 0.3)
    for i in range(checks):
        y = 0.3 - i * 0.12
        box(o, M @ T(-0.2, y, 0.035), 0.04, 0.04, 0.005, INK, 0.005, 0.2, shadow=False)
        if i < checks - missing: box(o, M @ T(-0.2, y + 0.01, 0.042) @ RZ(0.7), 0.05, 0.012, 0.004, C('#2FAE4A'), 0.004, 0.2, shadow=False)
        box(o, M @ T(0.07, y, 0.035), 0.17, 0.012, 0.004, C('#8A8AA0'), 0.004, 0.2, shadow=False)
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def ballp(o, p, s=0.27, fire=0.0, t=0.0):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.7 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.27): return y0 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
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
def cookie(o, M, bite=0.0):
    cyl(o, M @ RX(1.57) @ S(0.17, 0.035, 0.17), C('#C98A4A'), 0.3)
    for a, b in ((0.06, 0.05), (-0.07, 0.02), (0.0, -0.08), (0.08, -0.05)): sph(o, M @ T(a, b, 0.035) @ S(0.025), C('#4A2A14'), 0.4)
    if bite > 0: sph(o, M @ T(0.15, 0.1, 0) @ S(0.09 * bite), C('#FFF4E0'), 0.1)
def donut(o, M):
    tor(o, M @ RX(1.57) @ S(0.14), C('#E8B070'), 0.3); tor(o, M @ T(0, 0, 0.02) @ RX(1.57) @ S(0.142, 0.1, 0.142), PINK, 0.5)
def partyhat(o, p, col):
    cone(o, T(p[0], p[1] + 0.28, p[2]) @ S(0.17, 0.32, 0.17), col, 0.4); sph(o, T(p[0], p[1] + 0.62, p[2]) @ S(0.06), YEL, 0.3)
HATC = [C('#E8453C'), C('#3B7BE2'), C('#FFC21A'), C('#35B862'), C('#FF6FA8'), C('#8A5CF0')]

# ---------- houses as objects (they fly, stack and come home)
HC = [(C(w), C(r)) for w, r in HOUSE_COLS]
def hz(o, M, i=0, w=3.0, h=2.4, d=2.6):
    wall, roof = HC[i % 6]
    box(o, M @ T(0, h / 2, 0), w / 2, h / 2, d / 2, wall, 0.06, 0.2)
    rw = w / 2 + 0.25
    for s in (-1, 1): box(o, M @ T(s * rw * 0.5, h + 0.62, 0) @ RZ(-s * 0.6), rw * 0.62, 0.1, d / 2 + 0.25, roof, 0.05, 0.4)
    box(o, M @ T(0, h + 0.4, 0), w / 2 - 0.2, 0.45, d / 2 - 0.05, wall, 0.05, 0.2)
    for s in (-1, 1):
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.02), 0.34, 0.34, 0.04, PAPER, 0.03, 0.3)
        box(o, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.05), 0.27, 0.27, 0.03, C('#9FD8FF'), 0.02, 0.9, emis=0.25)
    box(o, M @ T(0, 0.7, d / 2 + 0.03), 0.34, 0.7, 0.05, C('#B5462E'), 0.04, 0.5)
    for s in (-1, 1): box(o, M @ T(s * 0.7, h + 0.98, 0) @ RZ(-s * 0.6), 0.75, 0.06, d / 2 + 0.3, PAPER, 0.05, 0.2)       # snow on the roof
def fly_house(o, p, q, t, t0, dur=0.8, i=0, h=4.0, s=1.0, spin=1.0, keep_end=True, keep_start=True):
    u = k_(t, t0, t0 + dur)
    if u <= 0:
        if keep_start: hz(o, T(*p) @ S(s), i)
    elif u >= 1:
        if keep_end: hz(o, T(*q) @ S(s), i)
    else:
        hz(o, T(*arc_p(p, q, u, h)) @ RY(spin * 2.5 * u) @ RZ(0.35 * math.sin(math.pi * u) * spin) @ S(s), i)
    return u
def stack(o, base, n, i0=0, sway=0.0, t=0.0):
    """tower of n houses, slightly twisted; returns the top height"""
    y = 0.0
    for k in range(n):
        a = 0.25 * math.sin(k * 1.9) + sway * math.sin(t * 2 + k * 0.4) * 0.03 * k
        hz(o, T(base[0] + sway * 0.05 * k * math.sin(t * 2), y, base[1]) @ RY(a), i0 + k, 2.8, 2.2, 2.4); y += 3.25
    return y
def lot(o, x, z):   # an empty lot where a house used to be
    ground(o, T(x, 0.03, z) @ S(2.2, 0.04, 2.0), DIRT)
    for q in (-1, 1): box(o, T(x + q * 1.9, 0.12, z + 1.7), 0.08, 0.12, 0.08, C('#8B5A2B'), 0.03, 0.3)
def town(o, t, gone=(), winter=True):
    """bright_town (depth 3) with removable houses: gone = list of (k, side)"""
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 0) @ S(3.4, 0.05, 80), C('#59606E'))
    for k in range(-9, 8): ground(o, T(0, 0.08, k * 3.2) @ S(0.12, 0.01, 0.8), C('#F4F4F4'))
    for s in (-1, 1): ground(o, T(s * 4.2, 0.08, 0) @ S(0.85, 0.1, 80), C('#DDD6C8'))
    for k in range(-3, 2):
        for s in (-1, 1):
            if (k, s) in gone: lot(o, s * 7.3, k * 5.6)
            else:
                wc, rc = HOUSE_COLS[(k * 3 + (s > 0) * 2) % 6]
                house(o, s * 7.3, k * 5.6, C(wc), C(rc), ry=-s * math.pi / 2, w=4.0, h=3.4, d=3.4)
                M = T(s * 7.3, 0, k * 5.6) @ RY(-s * math.pi / 2)
                for q in (-1, 1): box(o, M @ T(q * 1.15, 3.4 + 0.78, 0) @ RZ(-q * 0.6), 1.2, 0.07, 1.98, PAPER, 0.06, 0.2)
            pine_tree(o, s * 5.7, k * 5.6 + 2.8, 0.95)
            if k % 2 == 0: lamp(o, s * 4.75, k * 5.6 - 1.2)
    Z = -3 * 5.6 - 6
    box(o, T(0, 2.6, Z), 5.5, 2.6, 1.5, C('#F2E3C6'), 0.06, 0.2)
    box(o, T(0, 5.6, Z), 2.6, 0.7, 1.4, C('#F2E3C6'), 0.06, 0.2)
    box(o, T(0, 7.0, Z), 1.15, 1.5, 1.1, C('#F7EBD2'), 0.06, 0.2); cone(o, T(0, 8.5, Z) @ S(1.75, 2.0, 1.75), C('#C0392B'), 0.3)
    for i in range(16): sph(o, T(-3.2 + 0.43 * i, 4.6 - 0.25 * math.sin(i / 15 * math.pi), Z + 1.6) @ S(0.1), HATC[i % 6], 0.3, 1.5, shadow=False)   # New Year bunting
HALF = [(1, -1), (0, 1), (-1, -1), (-2, 1), (-3, -1)]
def party_crowd(o, t, spots, fn=None, hats=True, seed=0, face=GRIN):
    crowd(o, spots, t, fn=fn, face=face, seed=seed)
    if hats:
        for i, (x, z) in enumerate(spots): partyhat(o, (x, 2.36 * random.Random(i + seed).uniform(1.0, 1.04), z), HATC[i % 6])
def sky_sun(o, M, face=HAPPY, glow=1.0):
    sph(o, M @ S(1.0), C('#FFD23A'), 0.2, 2.2 * glow, shadow=False)
    box(o, M @ T(0, 0, 0.9), 0.55, 0.5, 0.12, C('#FFD23A'), 0.1, 0.2, 1.4 * glow, face=face, shadow=False)
    for i in range(12):
        a = i * math.pi / 6; box(o, M @ T(math.cos(a) * 1.45, math.sin(a) * 1.45, 0) @ RZ(a), 0.3, 0.08, 0.05, C('#FFB21A'), 0.03, 0.2, 2.0 * glow, shadow=False)
def cloud(o, p, s=1.0):
    for a, b, r in ((0, 0, 1.0), (1.1, -0.2, 0.75), (-1.1, -0.25, 0.7), (0.5, 0.45, 0.7)): sph(o, T(p[0] + a * s, p[1] + b * s, p[2]) @ S(r * s, r * s * 0.8, r * s * 0.7), PAPER, 0.1, 0.4, shadow=False)
def snowman(o, M, t, melt=0.0, face=HAPPY):
    m = cl(melt); sy = 1 - 0.85 * m
    if m > 0.02: cyl(o, M @ T(0, 0.02, 0) @ S(0.8 + 0.9 * m, 0.02, 0.8 + 0.9 * m), ICE, 0.9, 0.1)
    for i, (y, r) in enumerate(((0.55, 0.6), (1.4, 0.45), (2.05, 0.32))):
        R = M @ T(0, y * sy, 0) @ S(r * (1 + 0.3 * m), r * sy, r * (1 + 0.3 * m))
        if i < 2: sph(o, R, PAPER, 0.25)
        else: box(o, M @ T(0, y * sy, 0), 0.3 * (1 + 0.3 * m), 0.3 * sy, 0.3, PAPER, 0.25, 0.25, face=face)
    H = M @ T(0, 2.05 * sy, 0)
    cone(o, H @ T(0, -0.02, 0.32 + 0.2 * m) @ RX(math.pi / 2 + 0.8 * m) @ S(0.06, 0.25, 0.06), ORANGE, 0.4)
    cyl(o, H @ T(0, 0.38 * sy + 0.02, 0) @ S(0.24, 0.16 * max(sy, 0.3), 0.24), INK, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.45 * sy, 0) @ RZ(q * (0.9 - 0.6 * m)), 0.03, 0.35 * sy + 0.05, 0.03, DWOOD, 0.02, 0.3)
    if 0.05 < m < 0.95:
        for k in range(4): sph(o, M @ T(0.25 * math.sin(k * 2), (2.0 - ((t * 2 + k / 4) % 1.0) * 1.8) * sy, 0.32) @ S(0.05), ICE, 0.9, 0.2, shadow=False)
def igloo(o, M):
    sph(o, M @ S(1.4, 1.2, 1.4), C('#EAF6FF'), 0.3)
    box(o, M @ T(0, 0.45, 1.3), 0.45, 0.45, 0.4, C('#EAF6FF'), 0.2, 0.3); box(o, M @ T(0, 0.4, 1.72), 0.3, 0.38, 0.02, C('#4A5A7A'), 0.05, 0.3)
    for y in (0.4, 0.8): box(o, M @ T(0, y, 1.35), 1.42, 0.015, 0.02, C('#BFD8EA'), 0.01, 0.2, shadow=False)
def dog(o, M, t, col=BROWN, face=HAM):
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.15, 0.18, sz * 0.3), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45); box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face)
    box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3); sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1): box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226'), 0.04, 0.3)
    box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
def doghouse(o, M):
    box(o, M @ T(0, 0.55, 0), 0.7, 0.55, 0.8, RED, 0.05, 0.3)
    for s in (-1, 1): box(o, M @ T(s * 0.42, 1.35, 0) @ RZ(-s * 0.75), 0.6, 0.06, 0.9, C('#5A3A2A'), 0.03, 0.3)
    box(o, M @ T(0, 0.4, 0.81), 0.3, 0.38, 0.02, INK, 0.05, 0.2)
def bed(o, M, cover=C('#6FA8E8')):
    box(o, M @ T(0, 0.35, 0), 1.0, 0.35, 1.8, DWOOD, 0.05, 0.3); box(o, M @ T(0, 0.8, 0.0), 0.95, 0.12, 1.75, PAPER, 0.08, 0.2)
    box(o, M @ T(0, 0.95, 0.35), 0.98, 0.1, 1.35, cover, 0.08, 0.2); box(o, M @ T(0, 0.98, -1.45), 0.6, 0.12, 0.25, PAPER, 0.1, 0.2)
    box(o, M @ T(0, 1.0, -1.85), 1.0, 1.0, 0.08, DWOOD, 0.05, 0.3)
def zzz(o, p, t, n=3):
    for i in range(n):
        u = ((t * 0.8 + i / n) % 1.0); s = 0.12 + 0.12 * u; q = (p[0] + 0.4 * u, p[1] + 1.2 * u, p[2])
        box(o, T(q[0], q[1] + s, q[2]), s, 0.025, 0.02, INK, 0.01, 0.2, shadow=False); box(o, T(q[0], q[1] - s, q[2]), s, 0.025, 0.02, INK, 0.01, 0.2, shadow=False)
        box(o, T(*q) @ RZ(-0.785), s * 1.3, 0.025, 0.02, INK, 0.01, 0.2, shadow=False)
def stars(o, p, t, n=5, r=0.5):
    for i in range(n):
        a = t * 6 + i * 6.28 / n; q = (p[0] + math.cos(a) * r, p[1] + 0.12 * math.sin(a * 2), p[2] + math.sin(a) * r)
        box(o, T(*q) @ RZ(a), 0.09, 0.09, 0.02, YEL, 0.02, 0.4, 1.6, shadow=False); box(o, T(*q) @ RZ(a + 0.785), 0.09, 0.09, 0.02, YEL, 0.02, 0.4, 1.6, shadow=False)
def gym(o, M, lift=0.0):
    box(o, M @ T(0, 2.4, 0), 2.2, 2.4, 2.0, C('#FF9FC0'), 0.06, 0.2)
    box(o, M @ T(0, 5.0, 0), 2.35, 0.2, 2.15, C('#C0392B'), 0.05, 0.3)
    box(o, M @ T(0, 3.9, 2.03), 1.0, 0.18, 0.04, INK, 0.03, 0.3); box(o, M @ T(0, 3.9, 2.06), 0.6, 0.05, 0.02, C('#C9CED8'), 0.02, 0.8)
    for q in (-1, 1): box(o, M @ T(q * 0.65, 3.9, 2.06), 0.08, 0.2, 0.03, C('#C9CED8'), 0.03, 0.8)
    for x in (-1.3, 1.3): box(o, M @ T(x, 1.6, 2.03), 0.4, 0.5, 0.04, C('#9FD8FF'), 0.02, 0.9, 0.25)
    E = M @ T(3.2, 0, 0.4)                                     # glass elevator shaft on the side
    for q in (-1, 1): box(o, E @ T(q * 0.85, 2.8, 0.85), 0.06, 2.8, 0.06, C('#C9CED8'), 0.03, 0.8)
    box(o, E @ T(0, 5.6, 0), 0.95, 0.08, 0.95, C('#C9CED8'), 0.03, 0.8)
    y = 0.1 + 3.0 * lift; box(o, E @ T(0, y, 0), 0.8, 0.08, 0.8, C('#8A8AA0'), 0.03, 0.6); box(o, E @ T(0, y + 2.6, 0), 0.8, 0.06, 0.8, C('#8A8AA0'), 0.03, 0.6)
    return E @ T(0, y + 0.08, 0)
def pond(o, x, z, crack=0.0):
    cyl(o, T(x, 0.02, z) @ S(2.6, 0.03, 1.8), ICE, 0.95, 0.15)
    if crack > 0: cyl(o, T(x, 0.035, z) @ S(1.0 * crack, 0.02, 0.8 * crack), C('#2A6AB8'), 0.9, 0.1, shadow=False)
def splash(o, p, t, t0, s=1.0):
    d = t - t0
    if d < 0 or d > 0.8: return
    for i in range(12):
        a = i * 0.523; v = 2.4 + (i % 3) * 0.6
        sph(o, T(p[0] + math.cos(a) * d * 1.6 * s, p[1] + v * d - 5 * d * d, p[2] + math.sin(a) * d * 1.2 * s) @ S(0.12 * s), ICE, 0.9, 0.3, shadow=False)
def trail(o, pts, t):
    for k, p in enumerate(pts):
        u = k / max(1, len(pts) - 1)
        sph(o, T(p[0], 0.15 + 0.3 * u, p[1]) @ S(0.22 * (1 - u) + 0.04), FIRE if k % 2 else FIRE2, 0.2, 2.2, shadow=False)
def street_cam(e, g, e1=None, g1=None, k=0.0, fov=50, t=0.0, shake=0.0): return cam(e, g, e1, g1, k, fov=fov, t=t, shake=shake)
PILE = (0.0, -12.0)

# ================= shots
KID = (-1.05, 3.2); GIRL_ = (1.05, 3.2); KH0 = (-2.3, 0, -6.0); KH1 = (2.4, 0, -6.4)
def frame1(o, t, hit, crowd_face=None):
    town(o, t)
    sp = [(x, z) for x, z in grid(7, 3, 1.5, 1.6, 0.0, 0.8, seed=3)]
    party_crowd(o, t, sp, fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 3 == 0 else (crowd_face or [GRIN, HAPPY, STAR][i % 3]), arms=0.5 * (hit and i % 4 == 0)), seed=10)
def s01(t):   # FRAME 1: Milo's big face (shades down) in the New Year crowd; 0.3 s: the kid bites a cookie, the girl whistles, his house flies
    o = []; hit = t > FIRST_HIT; frame1(o, t, hit)
    Hd, M, P = body(o, 'kid1', KID[0], KID[1], t, GRIN if not hit else VSHOCK, dict(aR=-1.6, eR=1.3, sR=0.2), yaw=0.5)
    cookie(o, M @ T(0.35, 2.05, 0.55) @ RY(-0.3), bite=float(t > FIRST_HIT - .05))
    Hg, Mg, Pg = pip(o, GIRL_[0], GIRL_[1], t, STAR if hit else SIDEEYE, dict(aL=-1.6, eL=0.2, sL=-0.3) if hit else None, yaw=-0.5, blow=hit)
    fly_house(o, KH0, KH1, t, FIRST_HIT + .05, 0.9, 0, 3.5, 0.8)
    poof(o, (KH0[0], 0.5, KH0[2] + 1.0), t, FIRST_HIT + .05, 1.6)
    milo(o, 0.0, 4.4, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, pt(Hg, (0.1, -0.1, 0.5)), t, FIRST_HIT, 1.0)
    return o, cam((0.2, 2.5, 8.3), (0.0, 2.45, 0.0), (0.2, 2.5, 8.0), (0.0, 2.45, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), DAY, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...whoever catches you: close on the girl blowing the whistle, pointing, STAR
    o = []; frame1(o, t, True)
    Hg, Mg, Pg = pip(o, 0.0, 3.2, t, STAR, dict(aL=-1.6, eL=0.2, sL=-0.3), blow=True)
    dingfx(o, pt(Hg, (0.1, -0.1, 0.5)), t, W_CATCH, 1.2)
    return o, close((0.0, 3.2), 4.0, 3.5, k_(t, W_RES - .1, W_CATCH), t, h=2.2), DAY, {}
def s03(t):   # ...gets your house: the house lands on her lawn, thud; the cookie kid cries in front of his empty lot
    o = []; town(o, t); lot(o, KH0[0], KH0[2])
    g = X('house', W_CATCH) - .1; fly_house(o, (KH1[0] - 3.0, 6.0, KH1[2]), KH1, t, W_CATCH - .3, g - W_CATCH + .3, 0, 1.0, 0.8, 0.4)
    poof(o, (KH1[0], 0.4, KH1[2] + 1.2), t, g, 1.8)
    Hd, M, P = body(o, 'kid1', -1.0, 1.0, t, CRY, dict(aL=-0.4, aR=-1.4, eR=1.2), yaw=0.3); cookie(o, M @ T(0.35, 1.5, 0.55), 1.0)
    pip(o, 1.6, 0.4, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), yaw=-0.4)
    party_crowd(o, t, [(x, z) for x, z in grid(6, 2, 1.5, 1.5, 0.0, -2.2, seed=31) if abs(x - KH1[0]) > 1.8], fn=lambda i, x, z: dict(face=VSHOCK), hats=True, seed=31)
    return o, cam((0.4, 4.2, 8.0), (0.2, 1.4, -2.0), (0.4, 4.0, 7.4), (0.2, 1.4, -2.0), k_(t, W_CATCH - .1, L2), fov=52, t=t, shake=0.06 * pulse(t, g, .35)), DAY, {}
def s04(t):   # It's New Year's morning: wide, the street full of people in party hats, confetti, bunting
    o = []; town(o, t)
    party_crowd(o, t, grid(7, 5, 1.6, 1.6, 0.0, 2.0, seed=4), fn=lambda i, x, z: dict(face=[GRIN, STAR, HAPPY][i % 3], arms=0.8 * (i % 2), jump=0.15 * abs(math.sin(t * 8 + i))), seed=40)
    confetti(o, (0, 6.5, -2.0), t - L2 + 0.3, n=70, seed=3, spread=7)
    return o, cam((0.5, 5.0, 10.4), (0, 1.6, -3.0), (0.4, 4.6, 9.6), (0, 1.6, -3.0), k_(t, L2 - .1, W_WORST), fov=56, t=t), DAY, {}
def s05(t):   # ...and I made the worst one: low angle, Milo slides his shades down over his eyes
    o = []; town(o, t); party_crowd(o, t, grid(5, 2, 1.6, 1.6, 0.0, -1.5, seed=5), face=HAPPY, seed=50)
    sh = 'down' if t > W_WORST else 'up'
    milo(o, 0.0, 2.0, t, SMUG, dict(aR=-2.8, eR=1.9, sR=0.3) if t < W_WORST + .3 else dict(aR=-0.3), nood=HAM, sh=sh)
    dingfx(o, (0.0, 2.4, 2.5), t, W_WORST, 1.2, C('#FFF6C8'))
    return o, cam((0.5, 1.0, 5.6), (0.0, 2.4, 2.0), (0.45, 1.05, 5.4), (0.0, 2.45, 2.0), k_(t, W_WORST - .5, L3), fov=62, t=t), DAY, {}
def s06(t):   # I will never take off my shades: close, he taps the shades, smirks
    o = []; town(o, t); party_crowd(o, t, grid(4, 1, 1.6, 1.6, 0.0, -2.5, seed=6), face=SIDEEYE, seed=60)
    milo(o, 0.0, 0.0, t, SMUG, dict(aR=-2.6, eR=2.1, sR=0.25), nood=HAM)
    return o, close((0.0, 0.0), 3.5, 3.0, k_(t, L3 - .1, W_NOT), t, h=2.2), DAY, {}
def s07(t):   # Not once.: finger guns, a glint runs over the shades
    o = []; town(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2, lean=-0.08), nood=HAMFLAT)
    rayburst(o, pt(Hd, (-0.15, 0.05, 0.4)), t, X('once', W_NOT), C('#FFFFFF'), 0.7, 0.4)
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, W_NOT - .1, N1), t, h=2.2), DAY, {}
def s08(t):   # Noodle: "Bro."
    o = []; town(o, t); return ncu(o, t, N1, N1 + .4, DAY, flat=True)
def s09(t):   # Big mistake.: Noodle on Milo's shoulder talks; Milo walks right into a lamp post behind... (tease) bumps the crowd
    o = []; town(o, t)
    milo(o, 0.0, 0.0, t, SMUG, dict(tilt=0.05), nood=HAMSHOUT if talking(t, W_BIG, X('mistake') + .5) else HAM, narms=1.2, nscale=0.78)
    return o, close((0.0, 0.0), 3.0, 2.5, k_(t, W_BIG - .1, L5), t, h=2.3), DAY, {}
def s10(t):   # Then a new kid moved in.: a little house drops from the sky onto an empty lot, POOF, the door opens
    o = []; town(o, t); g = X('in', L5) - .05
    fly_house(o, (2.0, 14.0, -4.0), (2.0, 0.0, -4.0), t, L5 - .3, g - L5 + .3, 3, 0.3, 1.0, 0.2)
    poof(o, (2.0, 0.4, -2.4), t, g, 2.2)
    if t > g + .1: pip(o, 2.0, -2.2, t, SIDEEYE, dict(walk(t, 7, 0.3)), yaw=-0.4)
    party_crowd(o, t, grid(4, 1, 1.4, 1.4, -2.2, 1.0, seed=10), fn=lambda i, x, z: dict(face=VSHOCK if t > g else HAPPY, yaw=0.6), seed=100)
    return o, cam((0.0, 3.0, 8.0), (0.8, 2.0, -3.0), (0.0, 2.9, 7.4), (1.0, 2.0, -3.0), k_(t, L5 - .1, W_PIP5), fov=54, t=t, shake=0.05 * pulse(t, g, .35)), DAY, {}
def s11(t):   # Pip. With a whistle.: low angle on Pip, she pulls up the whistle, glint
    o = []; town(o, t); g = X('whistle')
    Hd, M, P = pip(o, 0.0, 0.0, t, DETER, dict(aR=-2.2, eR=1.6, sR=0.2) if t > g - .2 else None, blow=t > g - .2)
    dingfx(o, pt(Hd, (0.1, -0.15, 0.6)), t, g, 0.9, GOLD)
    return o, cam((0.4, 1.1, 4.4), (0, 2.3, 0), (0.35, 1.15, 4.0), (0, 2.35, 0), k_(t, W_PIP5 - .1, L6), fov=60, t=t), DAY, {}
def s12(t):   # Her resolution?: she flips open a notebook: a list of every name in town
    o = []; town(o, t)
    Hd, M, P = pip(o, 0.0, 0.0, t, SIDEEYE, dict(aL=-1.4, eL=0.6, sL=0.1))
    notebook(o, M @ T(-0.35, 1.45, 0.75) @ RX(-0.3) @ S(1.3), 6, 6)
    return o, close((0.0, 0.0), 3.4, 3.0, k_(t, L6 - .1, W_CATCH6), t, h=2.0), DAY, {}
def s13(t):   # Catch everybody by sunset.: overhead, Pip points at the crowd, everybody flinches; the sun high in the sky
    o = []; town(o, t)
    party_crowd(o, t, grid(7, 4, 1.6, 1.6, 0.0, -1.0, seed=13), fn=lambda i, x, z: dict(face=SCARED if i % 2 else VSHOCK, arms=0.7, yaw=0.0), hats=False, seed=130)
    pip(o, 0.0, 3.6, t, STAR, dict(aR=-1.6, eR=0.2, sR=0.3, aL=-1.6, eL=0.2, sL=0.3), yaw=math.pi, blow=True)
    return o, cam((1.0, 8.0, 9.0), (0, 0.6, -0.5), (0.9, 7.6, 8.4), (0, 0.6, -0.5), k_(t, W_CATCH6 - .1, L7), fov=56, t=t), DAY, {}
def s14(t):   # She caught the jogger eating a donut: the jogger jogs past, sneaks a donut bite; Pip pops up from a hedge behind
    o = []; town(o, t); g = X('donut') - .05
    Hd, M, P = body(o, 'jog', 0.0, 1.0, t, GRIN if t > g else HAPPY, dict(walk(t, 9, 0.5), aR=-1.9, eR=1.6), yaw=0.3)
    donut(o, M @ T(0.4, 2.15, 0.55), )
    bush(o, 1.8, -0.6, 1.2); up = back(k_(t, g, g + .3)); pip(o, 1.8, -0.6, t, STAR, dict(aL=-2.0), y=-1.6 * (1 - up), yaw=-0.5)
    return o, cam((0.4, 2.4, 6.6), (0.5, 1.8, 0.3), (0.4, 2.4, 6.0), (0.5, 1.8, 0.3), k_(t, L7 - .1, TW1), fov=52, t=t), DAY, {}
def s15(t):   # Tweet!: hard close on Pip blowing the whistle, jogger frozen mid-bite
    o = []; town(o, t)
    Hd, M, P = pip(o, 0.0, 0.0, t, STAR, dict(aL=-1.6, eL=0.2, sL=-0.3), blow=True)
    dingfx(o, pt(Hd, (0.1, -0.15, 0.6)), t, TW1 + .02, 1.3)
    return o, close((0.0, 0.0), 3.1, 2.7, k_(t, TW1 - .1, W_HIS7), t, h=2.15, shake=0.04 * pulse(t, TW1, .3)), DAY, {'flash': .1 * pulse(t, TW1, .1)}
def s16(t):   # His house flew to her lawn.: the jogger's house rips off its lot and arcs across the street onto Pip's lawn
    o = []; town(o, t, gone=[(0, -1)]); g = X('flew', W_HIS7)
    fly_house(o, (-7.3, 0, 0.0), (1.5, 0, -6.0), t, g - .2, 0.75, 4, 5.0, 1.0)
    poof(o, (1.5, 0.4, -4.6), t, g + .55, 2.0)
    body(o, 'jog', -2.6, 2.0, t, VSHOCK, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), yaw=0.7); donut(o, T(-2.2, 2.3, 2.5))
    return o, cam((0.5, 3.4, 10.0), (-1.0, 3.0, -2.0), (0.4, 3.4, 9.4), (0.0, 2.6, -3.0), k_(t, W_HIS7 - .1, L8), fov=56, t=t, shake=0.05 * pulse(t, g + .55, .35)), DAY, {}
GYM = T(-1.6, 0, -3.0)
def s17(t):   # She caught the gym guy taking the elevator: the big gym guy rides a glass elevator up one floor, Pip below
    o = []; town(o, t); E = gym(o, GYM, k_(t, L8, X('elevator', L8) + .2))
    body(o, 'gym', 0, 0, t, SMUG, dict(aL=-0.3, aR=-0.3, sL=0.5, sR=0.5), y=0) if False else person(o, 'gym', 'gym', E @ RY(0.3), {'face': SMUG, 'sL': 0.5, 'sR': 0.5}, t)
    pip(o, 2.6, 1.5, t, SIDEEYE, dict(aL=-1.4, eL=0.4), yaw=-0.6, book=True)
    return o, cam((2.0, 3.0, 9.0), (0.8, 2.6, -2.4), (1.9, 3.3, 8.4), (0.8, 3.2, -2.4), k_(t, L8 - .1, TW2), fov=54, t=t), DAY, {}
def s18(t):   # Tweet! Another house.: tweet, the gym guy's house flies onto Pip's lawn, landing on top of the jogger's house
    o = []; town(o, t, gone=[(0, -1), (0, 1)])
    hz(o, T(1.5, 0, -6.0), 4)
    g = X('Another') - .1; fly_house(o, (7.3, 0, 0.0), (1.5, 3.25, -6.0), t, g - .1, 0.65, 0, 4.0, 1.0)
    poof(o, (1.5, 3.4, -4.6), t, g + .55, 1.6)
    Hd, M, P = pip(o, -1.0, 2.6, t, STAR, dict(aL=-1.6, eL=0.2, sL=-0.3), yaw=0.2, blow=t < g + .2)
    dingfx(o, pt(Hd, (0.1, -0.15, 0.6)), t, TW2 + .02, 1.1)
    return o, cam((-0.4, 3.0, 9.4), (0.2, 3.2, -3.0), (-0.3, 3.1, 8.8), (0.5, 3.4, -3.0), k_(t, TW2 - .1, L9), fov=56, t=t, shake=0.05 * pulse(t, g + .55, .3)), DAY, {}
def s19(t):   # By lunch, she owned half the street.: wide, empty lots down one side, Pip on top of a pile of 5 houses, STAR
    o = []; town(o, t, gone=HALF); top = stack(o, PILE, 5)
    pip(o, PILE[0], PILE[1], t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), y=top - 0.05)
    party_crowd(o, t, grid(5, 2, 1.6, 1.6, 0.0, 1.5, seed=19), fn=lambda i, x, z: dict(face=SAD, yaw=0.0), hats=False, seed=190)
    return o, cam((0.6, 6.0, 12.0), (0, 6.0, -8.0), (0.5, 6.4, 11.0), (0, 7.0, -8.0), k_(t, L9 - .1, W_EVEN), fov=60, t=t), DAY, {}
def s20(t):   # Even the dog's house.: the doghouse flies off, the sad little dog sits alone in the snow
    o = []; town(o, t, gone=HALF); g = W_EVEN + .1
    u = k_(t, g, g + .7)
    if u < 1: doghouse(o, T(*arc_p((0.4, 0, -0.2), (3.5, 6.0, -8.0), u, 2.0)) @ RY(u * 6))
    dog(o, T(-0.4, 0, 0.5) @ RY(0.3), t, face=SAD if t > g + .3 else HAM)
    return o, cam((0.2, 1.8, 5.0), (0, 1.0, 0.0), (0.2, 1.8, 4.4), (0, 1.2, 0.0), k_(t, W_EVEN - .1, L10), fov=54, t=t), DAY, {'sat': 0.95}
DANP = (0.0, 0.0)
def s21(t):   # Dan promised to dribble forever.: Dan dribbling on his lot, GRIN, Pip watching, ready
    o = []; town(o, t, gone=HALF)
    body(o, 'dan', 0.0, 0.0, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 14), 'bounce': 0.05 * abs(math.sin(t * 7))}); ballp(o, (0.75, drib(t), 0.5))
    pip(o, -2.2, -1.0, t, SIDEEYE, dict(aL=-1.4, eL=0.4), yaw=0.6, book=True)
    return o, cam((0.3, 2.4, 6.8), (-0.6, 1.8, 0.0), (0.3, 2.4, 6.2), (-0.6, 1.8, 0.0), k_(t, L10 - .1, W_SO10), fov=54, t=t), DAY, {}
def s22(t):   # So he couldn't stop.: close, Dan sweating, arm dribbling by itself, he looks at it in panic
    o = []; town(o, t, gone=HALF)
    Hd, M, P = body(o, 'dan', 0.0, 0.0, t, VSHOCK, {'aR': -0.6 - 0.6 * math.sin(t * 16), 'nod': 0.1, 'yaw': -0.3})
    ballp(o, (0.75, drib(t, 0.35), 0.5))
    for k in range(3): sph(o, pt(Hd, (0.3 - 0.3 * k, 0.3 - ((t * 2 + k / 3) % 1.0) * 0.6, 0.35)), C('#9FD8FF'), 0.9, 0.2) if False else sph(o, Hd @ T(0.32 - 0.3 * k, 0.3 - ((t * 2 + k / 3) % 1.0) * 0.6, 0.36) @ S(0.05), C('#9FD8FF'), 0.9, 0.2, shadow=False)
    return o, close((0.0, 0.0), 3.4, 3.0, k_(t, W_SO10 - .1, W_NOT10), t, h=2.1), DAY, {}
def s23(t):   # Not even in his sleep.: Dan asleep in bed, Zzz, his arm still dribbling the ball beside the bed
    o = []; set_bedroom(o); bed(o, T(0, 0, 0.0))
    Hd = person(o, 'dan', 'dan', T(0, 1.2, 1.0) @ RX(-math.pi / 2), {'face': NEUTRAL, 'aL': -0.2, 'aR': -0.2}, t)
    box(o, T(0, 1.32, 0.6), 0.96, 0.14, 1.15, C('#6FA8E8'), 0.1, 0.2)
    box(o, T(1.05, 1.0, 0.6) @ RZ(-1.2 - 0.3 * math.sin(t * 14)) @ T(0, -0.3, 0), 0.12, 0.35, 0.12, RED, 0.06, 0.3)
    ballp(o, (1.6, drib(t, 0.45), 0.6), 0.27)
    zzz(o, (0.3, 2.4, -0.2), t)
    return o, cam((2.4, 3.4, 4.8), (0.4, 1.2, 0.0), (2.2, 3.2, 4.4), (0.4, 1.2, 0.0), k_(t, W_NOT10 - .1, HU), fov=52, t=t), ROOM, {}
def huss_street(o, t, per=0.45):
    town(o, t, gone=HALF)
    sp = [(x, z) for x, z in grid(7, 4, 1.5, 1.6, 0.0, -1.5, seed=24) if not (abs(x) < 1.2 and z > -2.0)]
    party_crowd(o, t, sp, fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, nod=0.2 * math.sin(t * math.pi / per + i), jump=0.15 * abs(math.sin(t * math.pi / per + i))), hats=False, seed=240)
def s24(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the street shakes
    o = []; per = 0.45; huss_street(o, t, per)
    body(o, 'dan', 0.0, 1.0, t, GRIN if (t / per) % 2 < 1 else SMUG, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'aL': -0.6 + 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per))})
    ballp(o, (0.75, drib(t, per), 1.5), fire=1.0, t=t)
    return o, cam((-0.8, 0.8, 4.5), (0.1, 2.3, 1.0), (0.4, 0.9, 4.4), (0.1, 2.4, 1.0), k_(t, HU, HU2), fov=68, t=t, shake=0.05 * abs(math.sin(t * math.pi / per))), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s25(t):   # HUSS 2: overhead, the street bobs; Pip whistles at Dan but nothing happens (he kept his resolution)
    o = []; huss_street(o, t); body(o, 'dan', 0.0, 1.0, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 14)}); ballp(o, (0.75, drib(t, 0.45), 1.5), fire=1.0, t=t)
    pip(o, 1.6, 2.4, t, ANGRY if math.sin(t * 6) > 0 else YELL, dict(aL=-1.6, eL=0.2), yaw=-2.4, blow=True)
    return o, cam((1.5, 8.5, 9.0), (0, 0.8, -0.5), (1.3, 8.2, 8.2), (0, 0.8, -0.5), k_(t, HU2, HU3), fov=56, t=t, shake=0.03), DAY, {}
def s26(t):   # HUSS 3: Milo (shades down) bobs his head, Noodle bounces on his shoulder
    o = []; huss_street(o, t); per = 0.45
    milo(o, 0.0, 2.2, t, GRIN, dict(nod=0.15 * math.sin(t * 2 * math.pi / per), aL=-1.5, eL=0.3, aR=-1.5, eR=0.3, bounce=0.05 * abs(math.sin(t * math.pi / per))), nood=HAMSHOUT, narms=1.0)
    return o, close((0.0, 2.2), 4.6, 4.0, k_(t, HU3, L12), t, h=2.2), DAY, {}
def s27(t):   # She couldn't catch him.: Pip stomps, blows so hard her cheeks puff; nothing
    o = []; town(o, t, gone=HALF)
    Hd, M, P = pip(o, 0.0, 0.0, t, ANGRY, dict(bounce=0.08 * abs(math.sin(t * 10)), aL=-0.3, aR=-0.3, sL=0.4, sR=0.4))
    return o, close((0.0, 0.0), 3.4, 3.0, k_(t, L12 - .1, W_SO12), t, h=2.15, shake=0.02), DAY, {}
SNOW = (1.6, -1.0)
def s28(t):   # So she caught a snowman instead.: Pip spins round and points at a snowman with his little igloo
    o = []; town(o, t, gone=HALF); igloo(o, T(SNOW[0] + 1.2, 0, SNOW[1] - 3.0))
    snowman(o, T(SNOW[0], 0, SNOW[1]) @ RY(-0.4), t, 0.0, HAPPY)
    pip(o, -1.2, 1.2, t, STAR, dict(aR=-1.6, eR=0.2, sR=0.3), yaw=0.8, book=False)
    return o, cam((-0.5, 2.6, 7.6), (0.6, 1.6, -1.0), (-0.4, 2.6, 7.0), (0.7, 1.6, -1.0), k_(t, W_SO12 - .1, L13), fov=52, t=t), DAY, {}
def s29(t):   # He promised not to melt...: close on the snowman, sweating nervously, SCARED
    o = []; town(o, t, gone=HALF)
    snowman(o, T(0, 0, 0), t, 0.05 * k_(t, L13, W_AND13), SCARED)
    return o, cam((0.2, 2.3, 3.4), (0, 1.9, 0), (0.2, 2.25, 3.0), (0, 1.9, 0), k_(t, L13 - .1, W_AND13), fov=46, t=t, shake=0.01), DAY, {}
def s30(t):   # ...and then the sun came out.: the sun with a face bursts out of the clouds, the snowman melts into a puddle
    o = []; town(o, t, gone=HALF); g = W_SUN
    up = back(k_(t, g - .2, g + .2)); sky_sun(o, T(0.0, 6.5 + 2.0 * up, -14.0) @ S(1.6 + 0.4 * up), GRIN, 0.6 + 0.6 * up)
    for x in (-3.5, 3.0): cloud(o, (x - 2.0 * up * (1 if x > 0 else -1) * -1, 8.0, -13.0), 1.4)
    snowman(o, T(0, 0, 0), t, k_(t, g + .1, HEL - .1), SAD)
    igloo(o, T(2.0, 0, -3.5)) if t < HEL - .3 else None
    return o, cam((0.3, 2.0, 6.6), (0, 3.0, -2.0), (0.3, 2.0, 6.2), (0, 3.2, -2.0), k_(t, W_AND13 - .1, HEL), fov=56, t=t, shake=0.04 * pulse(t, g, .35)), DAY, {'flash': .15 * pulse(t, g, .15)}
def s31(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; town(o, t, gone=HALF); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L15), fov=44, t=t, sway=0), DAY, HELLY
NTOP = 11
def s32(t):   # Pip got every house.: houses rain in onto the stack, it grows; Pip on top, STAR
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)])
    n = 5 + int(6 * k_(t, L15 - .1, W_UP)); top = stack(o, PILE, n)
    fly_house(o, (-8, 0, 2), (PILE[0], top, PILE[1]), t, L15, 0.5, 7, 6.0, 1.0, keep_end=False, keep_start=False)
    pip(o, PILE[0], PILE[1], t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), y=top - 0.05)
    return o, cam((0.6, 4.0, 14.0), (0, 9.0, -9.0), (0.5, 4.5, 13.0), (0, 11.0, -9.0), k_(t, L15 - .1, W_UP), fov=62, t=t), DAY, {}
def s33(t):   # Up to the clouds.: the camera rides up the tower to the clouds; Pip on top waves
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); top = stack(o, PILE, NTOP, sway=1.0, t=t)
    pip(o, PILE[0], PILE[1], t, STAR, dict(aL=-2.7 + 0.4 * math.sin(t * 9), aR=-0.4), y=top - 0.05, yaw=0.0)
    for x, y in ((-4, top - 2.0), (3.5, top - 1.0), (-1.5, top - 3.5), (5, top + 1.5)): cloud(o, (x, y, PILE[1] + 1.5), 1.4)
    cy = 3 + (top - 2) * ease(k_(t, W_UP - .1, L16))
    return o, cam((0.6, cy, 4.0), (0, cy + 2.0, PILE[1]), (0.5, cy + 0.5, 3.0), (0, cy + 2.0, PILE[1]), 0.5, fov=58, t=t), DAY, {}
def s34(t):   # Then she came for me.: low angle, Pip marches straight at the camera, whistle up, ANGRY
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); stack(o, PILE, NTOP)
    z = -1.5 + 1.8 * k_(t, L16 - .1, W_BUT16); pip(o, 0.0, z, t, DETER, dict(walk(t, 7, 0.4), aR=-2.2, eR=1.6, sR=0.2), blow=False)
    return o, cam((0.4, 1.0, 4.6), (0, 2.4, 0.0), (0.35, 1.05, 4.6), (0, 2.5, 0.0), 0.0, fov=62, t=t), DAY, {}
def s35(t):   # But I couldn't see.: Milo in his shades feels around with both arms out, blind, CONFUSED
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)])
    milo(o, 0.0, 0.0, t, WINCE, dict(aL=-1.5, aR=-1.5, sL=0.25 + 0.2 * math.sin(t * 6), sR=0.25 - 0.2 * math.sin(t * 6), yaw=0.4 * math.sin(t * 3)), nood=SIDEEYE)
    return o, close((0.0, 0.0), 3.6, 3.1, k_(t, W_BUT16 - .1, L17), t, h=2.15), DAY, {}
POLE = (-4.75, -1.2)
def s36(t):   # I walked into a pole.: BONK, Milo walks face first into a street lamp, stars circle his head
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); g = W_POLE
    z = POLE[1] + 1.6 - 1.25 * k_(t, L17 - .1, g)
    Hd, M, P = milo(o, POLE[0], z, t, WINCE if t < g else VSHOCK, dict(walk(t, 6, 0.4) if t < g else dict(lean=-0.25 * pulse(t, g, .5)), aL=-1.5, aR=-1.5), yaw=math.pi, nood=None)
    if t > g: stars(o, pt(Hd, (0, 0.55, 0)), t, 5, 0.5)
    return o, cam((POLE[0] + 3.2, 2.6, POLE[1] + 3.4), (POLE[0], 2.1, POLE[1] + 0.4), (POLE[0] + 3.0, 2.6, POLE[1] + 3.0), (POLE[0], 2.1, POLE[1] + 0.4), k_(t, L17 - .1, W_LAKE), fov=48, t=t, shake=0.06 * pulse(t, g, .3)), DAY, {}
POND = (0.0, -1.0)
def s37(t):   # A lake.: he wobbles onto the frozen pond, CRACK, SPLASH, only his head sticks out
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); g = W_LAKE + .05
    pond(o, POND[0], POND[1], 1.0 if t > g else 0.0)
    y = -1.6 * ease(k_(t, g, g + .2))
    milo(o, POND[0], POND[1], t, WINCE if t < g else VSHOCK, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), nood=None, y=y)
    splash(o, (POND[0], 0.2, POND[1]), t, g, 1.2)
    return o, cam((0.3, 2.4, 5.4), (0, 1.0, POND[1]), (0.3, 2.3, 5.0), (0, 0.9, POND[1]), k_(t, W_LAKE - .1, N2), fov=52, t=t, shake=0.06 * pulse(t, g, .3)), DAY, {}
def s38(t):   # Noodle: "Bro." (soaked)
    o = []; town(o, t, gone=HALF); return ncu(o, t, N2, N2 + .4, DAY, flat=True)
def s39(t):   # Take them off.: Milo's head sticks out of the pond, Noodle on his head points at the shades; Pip waits behind with the whistle
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); pond(o, POND[0], POND[1], 1.0)
    Hd, M, P = milo(o, POND[0], POND[1], t, SIDEEYE, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), nood=None, y=-1.6)
    noodle(o, Hd @ T(0, 0.42, 0) @ S(0.7), {'face': HAMSHOUT if talking(t, W_TAKE, X('off', W_TAKE) + .4) else HAM, 'arms': 1.4}, t=t)
    pip(o, 2.2, POND[1] - 2.0, t, SIDEEYE, dict(aR=-2.2, eR=1.6, sR=0.2), yaw=-0.5)
    return o, cam((0.3, 1.8, 4.6), (0.4, 1.2, POND[1]), (0.3, 1.8, 4.2), (0.5, 1.2, POND[1]), k_(t, W_TAKE - .1, L19), fov=52, t=t), DAY, {}
def s40(t):   # Never!: close, Milo YELLS, shades firmly on
    o = []; town(o, t, gone=HALF)
    milo(o, 0.0, 0.0, t, YELL, dict(aL=-0.3, aR=-1.9, eR=1.9, sR=0.3), nood=VSHOCK, narms=1.0)
    return o, close((0.0, 0.0), 3.0, 2.6, k_(t, L19 - .1, W_A19), t, h=2.2, shake=0.04 * pulse(t, L19, .3)), DAY, {}
def s41(t):   # A player keeps his word.: Milo strikes a cool pose, dripping, Pip groans behind him
    o = []; town(o, t, gone=HALF)
    Hd, M, P = milo(o, 0.0, 0.0, t, SMUG, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2, lean=-0.1), nood=HAMFLAT)
    for k in range(4): sph(o, M @ T(-0.6 + 0.4 * k, 2.0 - ((t * 1.5 + k / 4) % 1.0) * 2.0, 0.3) @ S(0.05), ICE, 0.9, 0.3, shadow=False)
    pip(o, 1.6, -2.4, t, ANGRY, dict(aL=-0.3, aR=-0.3), yaw=-0.3)
    return o, cam((-0.2, 2.6, 5.4), (0.3, 2.1, -0.6), (-0.15, 2.5, 4.9), (0.3, 2.1, -0.6), k_(t, W_A19 - .1, L20), fov=52, t=t), DAY, {}
def s42(t):   # But Pip forgot the smallest one.: close on Pip's notebook, every box ticked... but one tiny name at the bottom
    o = []; town(o, t, gone=HALF)
    Hd, M, P = pip(o, 0.0, 0.0, t, SIDEEYE, dict(aL=-1.4, eL=0.6, sL=0.1))
    notebook(o, M @ T(-0.5, 1.2, 0.7) @ RX(-0.3) @ S(0.9), 6, 1)
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, L20 - .1, W_SMALL), t, h=2.0), DAY, {}
def s43(t):   # ...the smallest one: tilt down to tiny Noodle on the snow at Pip's feet, looking up, smug
    o = []; town(o, t, gone=HALF)
    pip(o, 0.0, -0.6, t, SIDEEYE, dict(aL=-1.4, eL=0.6), yaw=0.0)
    noodle(o, T(0.2, 0, 0.9) @ S(1.1), {'face': GRIN, 'arms': 0.8}, t=t)
    return o, cam((0.3, 1.2, 3.6), (0.1, 1.2, 0.0), (0.3, 0.9, 3.0), (0.2, 0.6, 0.6), k_(t, W_SMALL - .1, N3), fov=52, t=t), DAY, {}
def s44(t):   # Noodle: "Bro."
    o = []; town(o, t, gone=HALF); return ncu(o, t, N3, N3 + .4, DAY, face0=GRIN)
def s45(t):   # Catch me.: Noodle wiggles his bum, Pip lunges with both hands, grabs nothing (he's gone)
    o = []; town(o, t, gone=HALF); g = X('me', W_CATCHME)
    gone = t > g + .2
    if not gone: noodle(o, T(0.0, 0, 0.6) @ RY(0.3 * math.sin(t * 12)) @ S(1.2), {'face': HAMSHOUT if talking(t, W_CATCHME, g + .5) else GRIN, 'arms': 1.2, 'bounce': 0.08 * abs(math.sin(t * 10))}, t=t)
    else: poof(o, (0.0, 0.4, 0.6), t, g + .2, 0.8)
    u = k_(t, g, g + .3); pip(o, 0.0, -1.4 + 0.8 * u, t, YELL if u > 0 else DETER, dict(lean=0.6 * u, aL=-1.5 * u, aR=-1.5 * u), y=0)
    return o, cam((0.5, 1.8, 5.0), (0, 1.0, 0.0), (0.4, 1.7, 4.6), (0, 1.0, 0.0), k_(t, W_CATCHME - .1, L22), fov=52, t=t), DAY, {}
def s46(t):   # Noodle ran circles around her.: overhead, Noodle runs rings around Pip leaving a fire trail; she spins, dizzy
    o = []; town(o, t, gone=HALF)
    pip(o, 0.0, 0.0, t, WINCE, dict(aL=-1.5, aR=-1.5, sL=0.5, sR=0.5), yaw=t * 7.0)
    a = (t - L22) * 9.0; R = 1.7
    noodle(o, T(math.cos(a) * R, 0, math.sin(a) * R) @ RY(-a) @ S(1.0), {'face': GRIN, 'arms': 1.0, 'bounce': 0.1 * abs(math.sin(t * 20))}, t=t)
    trail(o, [(math.cos(a - 0.12 * k) * R, math.sin(a - 0.12 * k) * R) for k in range(14)], t)
    if t > L22 + .4: stars(o, (0, 3.0, 0), t, 5, 0.5)
    return o, cam((0.6, 7.5, 5.5), (0, 0.6, 0), (0.5, 7.0, 5.0), (0, 0.6, 0), k_(t, L22 - .1, L23), fov=54, t=t), DAY, {}
def s47(t):   # Sunset.: the big sun sinks behind the end of the street, everything goes gold
    o = []; town(o, t, gone=[(k, s) for k in range(-3, 2) for s in (-1, 1)]); stack(o, PILE, NTOP)
    sky_sun(o, T(0.0, 16.0 - 5.0 * k_(t, L23 - .1, W_MISSED + .3), -40.0) @ S(4.0), SAD, 1.2)
    pip(o, 0.0, 2.0, t, SCARED, dict(aL=-0.3, aR=-0.3), yaw=math.pi)
    return o, cam((0.3, 2.0, 6.6), (0, 5.5, -10.0), (0.3, 2.0, 6.4), (0, 5.5, -10.0), 0.0, fov=58, t=t), GOLDL, {}
def s48(t):   # She missed one hamster.: Pip falls to her knees, CRY, the notebook with one empty box; Noodle waves from behind
    o = []; town(o, t, gone=HALF)
    Hd, M, P = pip(o, 0.0, 0.0, t, CRY, dict(kL=1.5, kR=1.5, lL=-0.3, lR=-0.3, aL=-1.4, eL=0.6), y=-0.55)
    notebook(o, M @ T(-0.35, 1.45, 0.75) @ RX(-0.3) @ S(1.3), 6, 1)
    noodle(o, T(1.2, 0, -1.0) @ S(1.0), {'face': GRIN, 'arms': 1.6}, t=t)
    return o, close((0.0, 0.0), 3.6, 3.1, k_(t, W_MISSED - .1, L24), t, h=1.6), GOLDL, {}
def s49(t):   # Pip broke her resolution!: CRACK, her whistle snaps in two, a giant motif ding, Pip VSHOCK
    o = []; town(o, t, gone=HALF); g = X('broke', L24)
    Hd, M, P = pip(o, 0.0, 0.0, t, VSHOCK if t > g else CRY, dict(aR=-2.2, eR=1.6, sR=0.2), blow=t < g)
    if t >= g:
        for q in (-1, 1): box(o, Hd @ T(q * (0.15 + 0.6 * (t - g)), -0.17 - 1.5 * (t - g) ** 2, 0.5) @ RZ(q * 4 * (t - g)), 0.04, 0.045, 0.06, GOLD, 0.02, 0.95, 0.15)
    dingfx(o, pt(Hd, (0, 0.3, 0.5)), t, g, 1.8, RED)
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, L24 - .1, W_AND24), t, h=2.15, shake=0.05 * pulse(t, g, .3)), GOLDL, {'flash': .15 * pulse(t, g, .12)}
def s50(t):   # And Noodle caught her.: low angle, Noodle with a tiny whistle in his mouth points at Pip, STAR
    o = []; town(o, t, gone=HALF)
    B = noodle(o, T(0, 0, 0.6) @ S(1.4), {'face': STAR, 'arms': 1.4}, t=t)
    box(o, B @ T(0.0, -0.02, 0.36), 0.05, 0.035, 0.07, GOLD, 0.02, 0.95, 0.15)
    pip(o, 0.0, -2.2, t, CRY, dict(aL=-0.3, aR=-0.3), y=0)
    dingfx(o, pt(B, (0, 0.2, 0.5)), t, X('caught', W_AND24), 1.2)
    return o, cam((0.3, 0.6, 3.2), (0, 1.5, -0.6), (0.3, 0.65, 2.9), (0, 1.6, -0.6), k_(t, W_AND24 - .1, L25), fov=60, t=t), GOLDL, {}
HOMES = [((k, s), (s * 7.3, 0, k * 5.6)) for k in range(-3, 2) for s in (-1, 1)]
def s51(t):   # Every house flew home.: the tower bursts, houses fly through the gold sky back to their lots
    o = []; town(o, t, gone=[ks for ks, _ in HOMES]); u0 = L25 - .1
    for j, (ks, q) in enumerate(HOMES):
        p = (PILE[0], 3.25 * j, PILE[1]); st = u0 + 0.05 * j
        u = k_(t, st, st + 0.55)
        if u >= 1: house(o, q[0], q[2], C(HOUSE_COLS[(ks[0] * 3 + (ks[1] > 0) * 2) % 6][0]), C(HOUSE_COLS[(ks[0] * 3 + (ks[1] > 0) * 2) % 6][1]), ry=-ks[1] * math.pi / 2, w=4.0, h=3.4, d=3.4)
        else: hz(o, T(*arc_p(p, q, u, 5.0)) @ RY(u * 3 + j) @ RZ(0.4 * math.sin(math.pi * u)), j)
    party_crowd(o, t, grid(5, 2, 1.6, 1.6, 0.0, 3.0, seed=51), fn=lambda i, x, z: dict(face=STAR, arms=1.0, yaw=math.pi * 0.0), hats=False, seed=510)
    return o, cam((0.6, 3.0, 12.0), (0, 6.0, -6.0), (0.5, 3.2, 11.0), (0, 5.0, -6.0), k_(t, L25 - .1, W_THE25), fov=62, t=t), GOLDL, {}
def s52(t):   # The bunny yelled.: the bunny hops up on a mailbox and takes a big breath
    o = []; town(o, t)
    box(o, T(0, 0.6, 0.0), 0.08, 0.6, 0.08, C('#5A5A66'), 0.03, 0.4); box(o, T(0, 1.35, 0.0), 0.3, 0.18, 0.4, BLUE, 0.12, 0.4)
    bunny(o, T(0, 1.53, 0.0) @ S(1.5 + 0.15 * k_(t, W_THE25, PAT)), t, HAM, 0.5)
    return o, cam((0.3, 2.4, 4.6), (0, 2.1, 0.0), (0.25, 2.4, 4.1), (0, 2.2, 0.0), k_(t, W_THE25 - .1, PAT), fov=50, t=t), GOLDL, {}
def s53(t):   # PATRYK!: the bunny screams, the whole street jumps
    o = []; town(o, t)
    party_crowd(o, t, grid(7, 3, 1.5, 1.5, 0.0, -2.2, seed=53), fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))), seed=530)
    box(o, T(0, 0.6, 0.0), 0.08, 0.6, 0.08, C('#5A5A66'), 0.03, 0.4); box(o, T(0, 1.35, 0.0), 0.3, 0.18, 0.4, BLUE, 0.12, 0.4)
    bunny(o, T(0, 1.53, 0.0) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 2.8, 0.5), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 2.6, 5.6), (0.0, 2.3, 0.0), (0.0, 2.6, 5.0), (0.0, 2.4, 0.0), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), GOLDL, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False, hole=True):
    town(o, t)
    sp = [(x, z) for x, z in grid(7, 4, 1.5, 1.6, 0.0, 1.0, seed=54) if not (hole and abs(x) < 1.3 and z > -1.0)]
    party_crowd(o, t, sp, fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH)[i % 3], arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i)), seed=540)
    box(o, T(2.6, 0.75, -4.5), 1.3, 0.75, 1.1, WOOD, 0.05, 0.4)
    if pot: potato(o, T(2.6, 1.5, -4.5) @ S(1.3), t, 1.0)
def s54(t):   # Everybody danced: the street party at sunset, confetti, Milo dancing (shades down), Noodle on his shoulder
    o = []; party(o, t); confetti(o, (0, 6.5, 0.0), t - L26 + .2, n=70, seed=5, spread=7)
    milo(o, 0.0, 1.2, t, STAR, dance(t, 0.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((0.5, 3.4, 9.6), (0, 2.0, -0.5), (0.4, 3.2, 9.0), (0, 2.0, -0.5), k_(t, L26 - .1, W_POT), fov=56, t=t), GOLDL, {}
def s55(t):   # ...and the potato sang: Papa Frita pops up out of the snow
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(2.6, 1.5 - 3.0 * (1 - up), -4.5) @ S(1.3), t, .5)
    return o, cam((1.9, 5.0, 2.2), (2.6, 4.6, -4.5), (1.9, 5.0, 2.8), (2.6, 4.7, -4.5), k_(t, W_POT, PAPA), fov=54, t=t), GOLDL, {}
def s56(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 6.0, -2.0), t - PAPA, n=90, seed=6, spread=7)
    milo(o, -1.0, -1.5, t, STAR, dance(t, 1.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((0.4, 2.8, 5.6), (0.5, 2.6, -3.0), (0.3, 2.8, 5.0), (0.5, 2.7, -3.0), k_(t, PAPA, PAPA + 1.1), fov=56, t=t), GOLDL, {}
def s57(t):
    o = []; party(o, t, pot=True, hole=False); confetti(o, (0, 6.0, 0.0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 13.0, 8.0), (0, 1.2, -1.5), (0, 12.0, 7.0), (0, 1.4, -1.5), k_(t, PAPA + 1.1, PAPA + 2.2), fov=56, t=t), GOLDL, {}
def s58(t):   # Milo and Noodle dance
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, 1.0), t - PAPA - 1, n=60, seed=8, spread=6)
    milo(o, 0.0, 1.2, t, STAR, dance(t, 0.5, GRIN), nood=STAR, narms=1.0)
    return o, close((0.0, 1.2), 4.4, 3.8, k_(t, PAPA + 2.2, L28), t, h=2.4), GOLDL, {}
def s59(t):   # Then I took my shades off. Just once.: close, Milo slides the shades off, STAR eyes at the party
    o = []; party(o, t); g = X('off', L28) - .1
    Hd, M, P = milo(o, 0.0, 1.2, t, STAR if t > g else SMUG, dict(aR=-2.7, eR=1.9, sR=0.3) if t < g + .3 else dict(aR=-1.3, eR=0.5, sR=0.3), nood=HAM, sh='off' if t > g else 'down')
    if t > g:
        Sg = M @ T(0.75, 2.05, 0.45) @ RY(0.3)
        for sd in (-1, 1): box(o, Sg @ T(sd * 0.155, 0, 0), 0.14, 0.08, 0.022, C('#0E0E12'), 0.03, 1.0)
    return o, close((0.0, 1.2), 3.4, 2.9, k_(t, L28 - .1, W_JUST), t, h=2.2), GOLDL, {}
def s60(t):   # Just once.: behind a hedge, Pip's head pops up, eyes wide, she raises the spare whistle
    o = []; party(o, t); bush(o, 0.0, 0.0, 1.4); up = back(k_(t, W_JUST - .2, W_JUST + .15))
    Hd, M, P = pip(o, 0.0, -0.4, t, SIDEEYE, dict(aR=-2.2, eR=1.6, sR=0.2), y=-1.3 * (1 - up))
    dingfx(o, pt(Hd, (0, 0.3, 0.5)), t, W_JUST + .1, 1.0)
    return o, cam((0.3, 2.0, 4.6), (0, 1.6, -0.4), (0.3, 2.0, 4.2), (0, 1.7, -0.4), k_(t, W_JUST - .1, N4), fov=50, t=t), GOLDL, {}
def s61(t):   # Noodle: "Bro."
    o = []; town(o, t); return ncu(o, t, N4, N4 + .4, GOLDL, flat=True)
def s62(t):   # Pip saw.: Noodle on Milo's shoulder points behind them; over Milo's shoulder Pip with the whistle in her mouth
    o = []; party(o, t)
    milo(o, 0.0, 1.2, t, VSHOCK, dict(aR=-0.3), nood=HAMSHOUT if talking(t, W_PIPSAW, X('saw', W_PIPSAW) + .4) else HAMFLAT, narms=1.4, nscale=0.78, sh='off')
    pip(o, 1.1, -2.8, t, STAR, dict(aR=-2.2, eR=1.6, sR=0.2), yaw=-0.3, blow=True)
    return o, cam((-1.4, 2.6, 5.2), (0.9, 2.2, -0.6), (-1.3, 2.6, 4.7), (0.9, 2.2, -0.6), k_(t, W_PIPSAW - .1, L29), fov=50, t=t), GOLDL, {}
def s63(t):   # Tweet. Now Pip has my house.: tweet, Milo's house flies off his lot to Pip's lawn, Milo cries, shades in his hand
    o = []; town(o, t, gone=[(0, 1)]); g = L29 + .1
    fly_house(o, (7.3, 0, 0.0), (-1.5, 0, -7.0), t, W_NOW29, 0.7, 2, 4.5, 1.0)
    poof(o, (-1.5, 0.4, -5.6), t, W_NOW29 + .7, 2.0)
    Hd, M, P = milo(o, 0.4, 2.0, t, CRY, dict(aL=-0.3, aR=-1.3, eR=0.5), yaw=0.4, nood=HAMFLAT, sh='off')
    pip(o, -1.6, 1.4, t, STAR, dict(aL=-1.6, eL=0.2, sL=-0.3), yaw=0.5, blow=t < W_NOW29 + .3)
    dingfx(o, (-1.6, 2.4, 2.0), t, g, 1.0)
    return o, cam((1.2, 3.4, 11.0), (2.6, 3.4, -2.0), (1.0, 3.4, 10.4), (0.6, 2.8, -3.0), k_(t, L29 - .1, W_BEC), fov=62, t=t, shake=0.05 * pulse(t, W_NOW29 + .7, .3)), GOLDL, {}
def s64(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_RES - .1, s02), (W_CATCH - .1, s03), (L2 - .1, s04), (W_WORST - .55, s05), (L3 - .1, s06), (W_NOT - .1, s07),
        (N1 - .1, s08), (W_BIG - .1, s09), (L5 - .1, s10), (W_PIP5 - .1, s11), (L6 - .1, s12), (W_CATCH6 - .1, s13), (L7 - .1, s14),
        (TW1 - .1, s15), (W_HIS7 - .1, s16), (L8 - .1, s17), (TW2 - .1, s18), (L9 - .1, s19), (W_EVEN - .1, s20), (L10 - .1, s21),
        (W_SO10 - .1, s22), (W_NOT10 - .1, s23), (HU - .08, s24), (HU2 - .08, s25), (HU3 - .08, s26), (L12 - .1, s27), (W_SO12 - .1, s28),
        (L13 - .1, s29), (W_AND13 - .1, s30), (HEL - .1, s31), (L15 - .1, s32), (W_UP - .1, s33), (L16 - .1, s34), (W_BUT16 - .1, s35),
        (L17 - .1, s36), (W_LAKE - .1, s37), (N2 - .1, s38), (W_TAKE - .1, s39), (L19 - .1, s40), (W_A19 - .1, s41), (L20 - .1, s42),
        (W_SMALL - .1, s43), (N3 - .1, s44), (W_CATCHME - .1, s45), (L22 - .1, s46), (L23 - .1, s47), (W_MISSED - .1, s48),
        (L24 - .1, s49), (W_AND24 - .1, s50), (L25 - .1, s51), (W_THE25 - .1, s52), (PAT - .08, s53), (L26 - .1, s54), (W_POT - .1, s55),
        (PAPA - .08, s56), (PAPA + 1.1, s57), (PAPA + 2.2, s58), (L28 - .1, s59), (W_JUST - .1, s60), (N4 - .1, s61), (W_PIPSAW - .1, s62),
        (L29 - .1, s63), (W_BEC - .1, s64)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['BREAK IT ONCE', '= LOSE YOUR HOUSE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['resolution,'], ['house.'], ['worst', 'one.'], ['shades.'], ['Big', 'mistake.'], ['whistle.'], ['Catch', 'everybody'],
               ['sunset.'], ['donut.'], ['Tweet!'], ['lawn.'], ['elevator.'], ['Another', 'house.'], ['half', 'the', 'street.'],
               ["dog's", 'house.'], ['forever.'], ['sleep.'], ['snowman'], ['melt...'], ['sun'], ['every', 'house.'], ['clouds.'],
               ['pole.'], ['lake.'], ['Take', 'them', 'off.'], ['Never!'], ['smallest'], ['Catch', 'me.'], ['circles'], ['Sunset.'],
               ['one', 'hamster.'], ['broke'], ['caught', 'her.'], ['flew', 'home.'], ['danced,'], ['potato'], ['Just', 'once.'],
               ['Pip', 'saw.'], ['Tweet.'], ['my', 'house.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 47
