"""Episode 43 (Snow Mountain sled race; new mountain set: a long snowy slope with lanes, pines and a checkered finish arch at the
bottom, the town beyond it, plus the plateau at the top with the start gate): in this town, if you win, you lose everything; the winner
gives it all to whoever comes last. Frame 1: Milo's big face at the finish, the crowd behind him; FIRST_HIT 0.3 s: a kid on a sled
bursts through the finish tape first, POOF, he is left in a barrel and his hat, sled and coins fly to the last kid.
Montage: Grandma won bingo once, now she lives in a cardboard box; the baker won the cake contest, now he has zero cakes; the mailman
won the marathon, now he has no pants (pink boxers); nobody ever wins (racers brake before the line). The big sled race: three hundred
sleds at the top and nobody moves, for hours (snow piles on their heads). Milo (player skin) is parked in style on his golden sled;
Noodle: "Bro. Your sled has no brakes." Dan dribbles right behind him so loud the mountain shakes ({huss} at 25.3 s, inside the story);
the ball bonks Milo's sled and he shoots down the mountain, first! He brakes with his shoes, with his face; behind him the snow rolls
into a giant snowball that eats the trees, the sleds and the whole town, rolls past him and over the finish line first ({helly}).
The snowball won, so everybody inside it won (they pop out in barrels); Milo came last and gets three hundred houses, Grandma's box and
the mailman's pants; the bunny shouts it ({patryk}); no house, no chores, the town cheers, the potato sings ({papa_fritas}).
Backfire: three hundred houses = three hundred driveways of snow. Noodle: "Bro. Start shoveling." Milo shovels forever and never wins
again, because... -> line 1. No villain, no mayor (ep41 had him, ep42 a rival); hero wins by losing, then it backfires."""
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

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); SNOW = C('#F6F9FF'); GOLD = C('#FFC93A')
STEEL = C('#C9CED8'); WOOD = C('#8B5A2B'); PAPER = C('#FFFFFF'); CREAM = C('#F2E3C6'); BROWN = C('#A0673A'); CARD = C('#C89B62')
PINKB = C('#FF7FB8'); BLUE = C('#3B7BE2'); ICE = C('#DCE8F8'); PINE = C('#2F9E57'); BARREL = C('#9A6234')
SAUCER = [C('#E8453C'), C('#3B7BE2'), C('#FFC21A'), C('#35B862'), C('#FF6FA8'), C('#8A5CF0'), C('#2CC4C4'), C('#F28C38')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A7A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['mailnp'] = dict(CHARS['mail'], pants=PINKB)                     # no pants: pink boxers
STYLE['mailnp'] = STYLE.get('mail', {})
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3))
FIRST_HIT = 0.3
FLASH_FORWARD = False
SEAT = dict(lL=-1.45, lR=-1.45)

# ---------- word times
L1 = X('In'); W_LOSE = X('lose'); L2 = X('The'); W_WHO = X('whoever'); L3 = X('Grandma'); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_NOW5 = X('Now', L5); L6 = X('So'); W_EVER = X('Ever.')
L7 = X('Today'); W_SNOW = X('Snow'); L8 = X('Three'); W_AND8 = X('and', L8); W_FOR = X('For'); L9 = X('Me?'); W_APL = X('A', L9)
N1 = X('Bro.'); W_YOUR = X('Your'); W_NO10 = X('no', W_YOUR); L11 = X('Then'); W_SO11 = X('so', L11)
HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1)
L13 = X('His'); W_BONK = X('bonked'); W_SHOT = X('shot'); L14 = X('I', X('mountain!', L13)); W_MY14 = X('My', L14); W_GONE = X('gone!')
L15 = X('I', W_GONE); W_WITH = X('With'); W_FAST = X('Faster!'); L16 = X('Behind'); W_GIANT = X('giant'); L17 = X('It', L16)
W_WHOLE17 = X('whole', L17); L18 = X('And', W_WHOLE17); W_OVER = X('over'); W_FIRST = X('First!'); HEL = X('What')
L20 = X('The', HEL); W_SO20 = X('So', L20); L21 = X('And', W_SO20); W_ME21 = X('Me.', L21); L22 = X('Three', W_ME21)
W_GRAN22 = X("Grandma's"); W_MAIL22 = X("mailman's") - 0.18; W_MINE = X('Mine!'); L23 = X('The', W_MINE); W_SHOUT = X('shouted')
PAT = X('Patryk!'); L24 = X('Everybody', PAT); W_NO24 = X('No', L24); W_AND24 = X('And', W_NO24); W_POT = X('potato', L24)
PAPA = X('Papa'); L26 = X('But'); W_DRIVE = X('driveways'); N3 = X('Bro.', L26); W_START = X('Start')
L28 = X('So', W_START); W_NEVER = X('never', L28) - 0.12; W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
def lids(o, H):
    for q in (-1, 1):
        box(o, H @ T(q * 0.145, 0.035, 0.347), 0.095, 0.075, 0.006, SKIN, 0.005, 0.3, shadow=False)
        box(o, H @ T(q * 0.145, 0.01, 0.355), 0.08, 0.012, 0.004, INK, 0.004, 0.3, shadow=False)
def orient(d):
    z = np.array(d, 'f4'); z /= np.linalg.norm(z); up = np.array([0, 1, 0], 'f4') if abs(z[1]) < 0.95 else np.array([1, 0, 0], 'f4')
    x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.eye(4, dtype='f4'); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; return M
def sled(o, M, col=None, gold=False):
    col = GOLD if gold else (col or RED); g = 0.95 if gold else 0.7
    box(o, M @ T(0, 0.22, 0), 0.45, 0.05, 0.9, col, 0.05, g)
    for s in (-1, 1):
        box(o, M @ T(s * 0.38, 0.08, 0), 0.03, 0.06, 0.95, STEEL if not gold else GOLD, 0.02, 0.9)
        box(o, M @ T(s * 0.38, 0.16, 0.95) @ RX(0.8), 0.03, 0.1, 0.03, STEEL if not gold else GOLD, 0.02, 0.9)
    box(o, M @ T(0, 0.4, 0.92) @ RX(-0.3), 0.45, 0.16, 0.04, col, 0.04, g)
def saucer(o, x, y, z, i):
    cyl(o, T(x, y + 0.22, z) @ S(0.62, 0.22, 0.62), SAUCER[i % len(SAUCER)], 0.6)
def rider(o, x, z, i, t, y=0.0, face=HAPPY, arms=0.0, jump=0.0, nod=0.0, yaw=0.0, lean=0.0, cap=0.0, tilt=0.0):
    """a townsperson sitting in a colourful saucer sled (legs hidden in the saucer)"""
    saucer(o, x, y + jump, z, i)
    mini(o, x, z, i, t, yaw=yaw, face=face, arms=arms, y=y - 0.42 + jump, nod=nod, lean=lean, tilt=tilt)
    if cap > 0:                                         # snow piled on the head ("for hours")
        H = mhead(x, z, i, yaw, 0, nod, lean, tilt, y - 0.42 + jump)
        sph(o, H @ T(0, 0.38 + 0.25 * cap, 0) @ S(0.42, 0.12 + 0.35 * cap, 0.4), SNOW, 0.2)
def seated(o, who, M, t, face=GRIN, pose=None, nood=None, narms=0.4, gold=False, col=None, nscale=0.62):
    """a character on a sled at matrix M (sled front = +z)"""
    sled(o, M, col, gold); sc = CHARS[who].get('scale', 1.0)
    R = M @ T(0, 0.27 - 0.46 * sc, -0.15)
    P = {**idle(t), **SEAT, 'face': face, 'aL': -0.9, 'aR': -0.9, 'sL': 0.3, 'sR': 0.3, **(pose or {})}
    Hd = person(o, who, who, R, P, t)
    if nood is not None: noodle(o, R @ S(sc) @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, R
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who.startswith('mail'): box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'baker': cyl(o, Hd @ T(0, 0.45, 0) @ S(0.3, 0.1, 0.3), C('#FFFFFF'), 0.3); sph(o, Hd @ T(0, 0.68, 0) @ S(0.38, 0.22, 0.38), C('#FFFFFF'), 0.3)
    if who == 'granny':
        for q in (-1, 1): ring(o, Hd @ T(q * 0.15, 0.03, 0.36), 0.1, INK, 0.014)
    return Hd, M, P
def barrel(o, M, s=1.0):
    """the 'lost everything' barrel around somebody's body"""
    cyl(o, M @ T(0, 1.15 * s, 0) @ S(0.5 * s, 0.5 * s, 0.42 * s), BARREL, 0.3)
    for y in (0.78, 1.52): cyl(o, M @ T(0, y * s, 0) @ S(0.52 * s, 0.035 * s, 0.44 * s), C('#5A5A62'), 0.7)
    for q in (-1, 1): box(o, M @ T(q * 0.53 * s, 1.62 * s, 0), 0.05 * s, 0.12 * s, 0.03 * s, C('#6B4226'), 0.02, 0.3)
def coin(o, M, s=1.0): cyl(o, M @ RX(math.pi / 2) @ S(0.13 * s, 0.025 * s, 0.13 * s), GOLD, 0.95, 0.15)
def coins_fly(o, p, q, t, t0, n=8, dur=0.7, s=1.0, h=2.0):
    d = t - t0
    if d < 0: return
    for i in range(n):
        u = cl((d - 0.04 * i) / dur)
        if u <= 0 or u >= 1: continue
        x = p[0] + (q[0] - p[0]) * u + 0.3 * math.sin(i * 2.1) * math.sin(math.pi * u); z = p[2] + (q[2] - p[2]) * u
        y = p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u)
        coin(o, T(x, y, z) @ RY(u * 9 + i) @ RX(u * 5), s)
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def tophat(o, M, col=RED): cyl(o, M @ S(0.3, 0.05, 0.3), col, 0.4); cyl(o, M @ T(0, 0.22, 0) @ S(0.2, 0.22, 0.2), col, 0.4)
def trophy(o, M, s=1.0):
    cyl(o, M @ T(0, 0.08 * s, 0) @ S(0.22 * s, 0.08 * s, 0.22 * s), GOLD, 0.95, 0.15); cyl(o, M @ T(0, 0.3 * s, 0) @ S(0.06 * s, 0.16 * s, 0.06 * s), GOLD, 0.95, 0.15)
    cone(o, M @ T(0, 0.8 * s, 0) @ RX(math.pi) @ S(0.3 * s, 0.38 * s, 0.3 * s), GOLD, 0.95, 0.2)
    for q in (-1, 1): tor(o, M @ T(q * 0.3 * s, 0.62 * s, 0) @ RZ(math.pi / 2) @ S(0.12 * s), GOLD, 0.95)
def mini_house(o, M, i, s=1.0):
    wc, rc = HOUSE_COLS[i % 6]
    box(o, M @ T(0, 0.35 * s, 0), 0.4 * s, 0.35 * s, 0.35 * s, C(wc), 0.03, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 0.22 * s, 0.86 * s, 0) @ RZ(-q * 0.7), 0.3 * s, 0.04 * s, 0.4 * s, C(rc), 0.02, 0.3)
    box(o, M @ T(0, 0.25 * s, 0.36 * s), 0.09 * s, 0.2 * s, 0.01, C('#B5462E'), 0.01, 0.4)
def cardbox(o, M, s=1.0, flaps=0.3):
    box(o, M @ T(0, 0.75 * s, 0), 0.75 * s, 0.75 * s, 0.75 * s, CARD, 0.03, 0.15)
    for q in (-1, 1): box(o, M @ T(q * 0.75 * s, 1.5 * s, 0) @ RZ(-q * (1.2 + flaps)) @ T(0, 0.3 * s, 0), 0.02 * s, 0.3 * s, 0.72 * s, CARD, 0.01, 0.15)
    box(o, M @ T(0, 0.55 * s, 0.76 * s), 0.3 * s, 0.4 * s, 0.01, C('#3A2A1E'), 0.01, 0.2, shadow=False)
    box(o, M @ T(0.4 * s, 1.1 * s, 0.77 * s), 0.18 * s, 0.03 * s, 0.01, C('#8B6A3A'), 0.005, 0.2, shadow=False)
def cake(o, M, s=1.0):
    cyl(o, M @ T(0, 0.3 * s, 0) @ S(0.6 * s, 0.3 * s, 0.6 * s), C('#FFB3CF'), 0.4); cyl(o, M @ T(0, 0.85 * s, 0) @ S(0.42 * s, 0.25 * s, 0.42 * s), C('#FFFFFF'), 0.4)
    sph(o, M @ T(0, 1.22 * s, 0) @ S(0.13 * s), RED, 0.6)
def ribbon(o, M, s=1.0):
    cyl(o, M @ RX(math.pi / 2) @ S(0.16 * s, 0.02, 0.16 * s), BLUE, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.07 * s, -0.22 * s, 0) @ RZ(q * 0.25), 0.05 * s, 0.14 * s, 0.01, BLUE, 0.01, 0.4)
def medal(o, Hd):
    for q in (-1, 1): box(o, Hd @ T(q * 0.12, -0.55, 0.3) @ RZ(q * 0.4), 0.03, 0.25, 0.01, RED, 0.01, 0.3, shadow=False)
    cyl(o, Hd @ T(0, -0.8, 0.33) @ RX(math.pi / 2) @ S(0.11, 0.02, 0.11), GOLD, 0.95, 0.15)
def shovel(o, M, s=1.0):
    box(o, M @ T(0, 0.6 * s, 0), 0.03 * s, 0.6 * s, 0.03 * s, WOOD, 0.02, 0.3); box(o, M @ T(0, 0.02, 0.08 * s) @ RX(0.3), 0.22 * s, 0.03 * s, 0.25 * s, RED, 0.02, 0.6)
def snowspray(o, p, t, k=1.0, n=14, seed=1, back_=1.0):
    if k <= 0: return
    r = random.Random(seed)
    for i in range(n):
        u = (t * 2.5 + r.random()) % 1.0; a = r.uniform(-1.2, 1.2)
        sph(o, T(p[0] + math.sin(a) * 1.3 * u, p[1] + 1.2 * math.sin(math.pi * u) * min(k, 1.2), p[2] - back_ * 1.4 * u) @ S(0.07 * min(k, 1.2) * (1 - u) + 0.02), SNOW, 0.2, shadow=False)
def speedlines(o, c, t, n=16, w=3.0, seed=2):
    r = random.Random(seed)
    for i in range(n):
        x = c[0] + r.uniform(-w, w); y = c[1] + r.uniform(-0.5, 3.0); z = c[2] - ((t * 30 + r.random() * 10) % 10)
        box(o, T(x, y, z), 0.015, 0.015, 0.7, C('#FFFFFF'), 0.01, 0.2, 0.9, shadow=False)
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
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), C('#FFFFFF'), 0.2, 0.4, shadow=False)

# ---------- the mountain: slope rises towards -z from the finish line at z = FZ; the town lies beyond the finish (+z)
FZ = 2.0; KS = 0.42; ANG = math.atan(KS)
def sy(z): return max(0.0, (FZ - z) * KS)
def on_slope(x, z, yaw=0.0): return T(x, sy(z), z) @ (RX(ANG) if z < FZ else np.eye(4, dtype='f4')) @ RY(yaw)
PINES = [(-6.5, -2), (6.8, -4), (-8.0, -8), (7.5, -10), (-6.2, -14), (6.4, -17), (-7.4, -20), (8.0, -23), (-5.8, -26), (5.9, -28),
         (-10, -5), (10.5, -13), (-11, -18), (11, -24), (-9.5, -30), (9.6, -31)]
def finish_arch(o, z=FZ + 0.3, tape=True, broke=0.0):
    for q in (-1, 1):
        box(o, T(q * 3.6, 2.0, z), 0.16, 2.0, 0.16, RED, 0.04, 0.4)
    for i in range(14):
        for j in range(2):
            box(o, T(-3.25 + 0.5 * i, 3.75 + 0.3 * j, z), 0.25, 0.15, 0.06, INK if (i + j) % 2 else C('#FFFFFF'), 0.01, 0.3)
    if tape and broke <= 0: box(o, T(0, 1.0, z), 3.5, 0.04, 0.02, RED, 0.01, 0.3)
    elif tape:
        for q in (-1, 1): box(o, T(q * 3.6, 1.0, z) @ RY(q * 1.2 * broke) @ RZ(-q * 0.8 * broke) @ T(-q * 1.2, 0, 0), 1.2, 0.04, 0.02, RED, 0.01, 0.3)
def mountain(o, t, shake=0.0, town=True, arch=True, broke=0.0, trees=True, lanes=True, wob=0.0):
    ground(o, T(0, -0.5, 0) @ S(90, 0.5, 90), SNOW, gloss=0.2)
    L = 40.0; c = (0.0, L / 2 * math.sin(ANG), FZ - L / 2 * math.cos(ANG))
    box(o, T(c[0], c[1] - 0.5 * math.cos(ANG), c[2] - 0.5 * math.sin(ANG)) @ RX(ANG), 30, 0.5, L / 2, SNOW, 0.1, 0.2)
    if lanes:
        for x in (-2.4, -0.8, 0.8, 2.4):
            box(o, T(x, 0, 0) @ on_slope(0, -9.0) @ T(0, 0.02, 0), 0.05, 0.02, 11.0 / math.cos(ANG), C('#9CC4F0'), 0.02, 0.3, shadow=False)
        for z in range(-28, 2, 3):
            for q in (-1, 1): box(o, on_slope(q * 3.5, z) @ T(0, 0.55, 0), 0.06, 0.55, 0.06, [RED, BLUE, YEL][z % 3], 0.03, 0.4)
    if trees:
        for i, (x, z) in enumerate(PINES):
            y = sy(z); M = T(x, y, z) @ RZ(wob * math.sin(t * 30 + i))
            cyl(o, M @ T(0, 0.4, 0) @ S(0.25, 0.4, 0.25), C('#6B4226'), 0.2)
            for h, r in ((1.1, 1.4), (2.0, 1.1), (2.8, 0.75)):
                cone(o, M @ T(0, h, 0) @ S(r, 1.2, r), PINE, 0.3); cone(o, M @ T(0, h + 0.72, 0) @ S(r * 0.42, 0.5, r * 0.42), SNOW, 0.3)
    for x, z, s in ((-20, -42, 14), (6, -48, 18), (26, -40, 12)):    # peaks behind
        cone(o, T(x, 0, z) @ S(s * 0.9, s * 1.5, s * 0.9), C('#8FA6C8'), 0.2); cone(o, T(x, s * 1.5 * 0.62, z) @ S(s * 0.36, s * 0.6, s * 0.36), SNOW, 0.2)
    if arch: finish_arch(o, broke=broke)
    if town:
        for k in range(6):
            for s in (-1, 1):
                wc, rc = HOUSE_COLS[(k * 3 + (s > 0) * 2) % 6]; house(o, s * (5.5 + 1.5 * (k % 2)), FZ + 6 + 4.5 * k, C(wc), C(rc), ry=-s * math.pi / 2, w=3.6, h=3.0, d=3.0)
# ---------- the plateau at the top: start gate, flags, sledders waiting; the peaks behind (camera usually looks towards -z)
def plateau(o, t, wob=0.0, gate=True):
    ground(o, T(0, -0.5, 0) @ S(90, 0.5, 90), SNOW, gloss=0.2)
    for x, z, s in ((-16, -30, 12), (4, -38, 16), (22, -30, 11), (-34, -36, 15)):
        cone(o, T(x, 0, z) @ RZ(wob * 0.02 * math.sin(t * 25)) @ S(s * 0.9, s * 1.5, s * 0.9), C('#8FA6C8'), 0.2); cone(o, T(x, s * 1.5 * 0.62, z) @ S(s * 0.36, s * 0.6, s * 0.36), SNOW, 0.2)
    for i, (x, z) in enumerate(((-6.0, -3), (6.2, -5), (-7.5, -10), (7.0, -12), (-5.6, -15), (5.8, -17), (-9, 2), (9, 1))):
        M = T(x, 0, z) @ RZ(wob * 0.08 * math.sin(t * 30 + i))
        cyl(o, M @ T(0, 0.4, 0) @ S(0.25, 0.4, 0.25), C('#6B4226'), 0.2)
        for h, r in ((1.1, 1.4), (2.0, 1.1), (2.8, 0.75)):
            cone(o, M @ T(0, h, 0) @ S(r, 1.2, r), PINE, 0.3); cone(o, M @ T(0, h + 0.72, 0) @ S(r * 0.42, 0.5, r * 0.42), SNOW, 0.3)
    if gate:
        for q in (-1, 1): box(o, T(q * 4.2, 2.2, 3.0), 0.18, 2.2, 0.18, BLUE, 0.04, 0.4)
        box(o, T(0, 4.3, 3.0), 4.4, 0.45, 0.12, YEL, 0.05, 0.4)
        for i in range(9): box(o, T(-3.6 + 0.9 * i, 4.3, 3.13), 0.25, 0.25, 0.02, RED if i % 2 else BLUE, 0.02, 0.4, shadow=False)
        for i in range(12): cone(o, T(-4.0 + 0.73 * i, 3.65, 3.0) @ RX(math.pi) @ S(0.16, 0.3, 0.05), SAUCER[i % 8], 0.4)
def waiting(o, t, n=40, seed=3, cap=0.0, face=None, x0=-4.5, x1=4.5, z0=1.0, z1=-12.0, keep=None, fn=None, wob=0.0):
    r = random.Random(seed); sp = []
    while len(sp) < n:
        p = (r.uniform(x0, x1), r.uniform(z1, z0))
        if keep is None or keep(*p): sp.append(p)
    for i, (x, z) in enumerate(sp):
        d = dict(face=face if face is not None else [SIDEEYE, NEUTRAL, WINCE][i % 3], yaw=0.2 * math.sin(i * 1.7), cap=cap, nod=0.06 * math.sin(t * 2 + i) + wob * 0.15 * math.sin(t * 28 + i))
        if fn: d.update(fn(i, x, z) or {})
        rider(o, x, z, seed * 100 + i, t, **d)
    return sp
# ---------- the snowball
def snowball(o, c, R, t, roll=0.0, eaten=1.0, seed=5, faces=None):
    """giant snowball at centre c; it rolls around the x axis (towards +z); eaten 0..1 = how much of the town sticks out of it"""
    sph(o, T(*c) @ RX(roll) @ S(R), SNOW, 0.25)
    r = random.Random(seed); n = int(46 * eaten)
    for i in range(n):
        th = math.acos(1 - 2 * (i + 0.5) / 46); ph = i * 2.399
        d = np.array([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph), 0], 'f4')
        d = RX(roll) @ d; d = d[:3]
        Mo = T(c[0] + d[0] * R * 0.97, c[1] + d[1] * R * 0.97, c[2] + d[2] * R * 0.97) @ orient(d)
        kind = i % 5
        if kind == 0:                                    # a pine
            cone(o, Mo @ RX(math.pi / 2) @ T(0, 0.7, 0) @ S(0.55, 1.0, 0.55), PINE, 0.3)
        elif kind == 1:                                  # a sled
            box(o, Mo @ T(0, 0, 0.25) @ RX(0.4), 0.4, 0.05, 0.6, SAUCER[i % 8], 0.04, 0.6)
        else:                                            # a person stuck in the snow: head + arms
            col = C(_kit._SH[i % len(_kit._SH)]); hc = C(_kit._HA[i % len(_kit._HA)])
            fc = (faces or [VSHOCK, YELL, SCARED, GRIN])[i % 4]
            H = Mo @ T(0, 0, 0.42) @ RX(-math.pi / 2) @ RY(math.pi) if False else Mo @ T(0, 0, 0.42)
            box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=fc)
            box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, hc, 0.11, 0.3)
            for q in (-1, 1): box(o, Mo @ T(q * 0.55, 0.15, 0.2) @ RZ(q * 0.5 + 0.3 * math.sin(t * 8 + i)) @ RX(-0.6), 0.15, 0.32, 0.15, col, 0.08, 0.3)
def town_crowd(o, t, n=30, seed=1, fn=None, face=GRIN, x0=-4.5, x1=4.5, z0=6.0, z1=-1.0, keep=None, **kw):
    r = random.Random(seed); sp = []
    while len(sp) < n:
        p = (r.uniform(x0, x1), r.uniform(z1, z0))
        if keep is None or keep(*p): sp.append(p)
    for i, (x, z) in enumerate(sp):
        d = dict(face=face, yaw=kw.get('yaw', 0.0) + 0.15 * math.sin(i * 1.7), **{k: v for k, v in kw.items() if k != 'yaw'})
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed * 50, t, **d)
    return sp
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ================= shots
KEEPF = lambda x, z: not (abs(x) < 1.9 and z > 2.0)
def s01(t):   # FRAME 1: Milo's big face at the finish line, the crowd behind; 0.3 s: a kid on a sled bursts through the tape first, POOF -> barrel
    o = []; mountain(o, t, broke=k_(t, FIRST_HIT - .05, FIRST_HIT + .3)); hit = t > FIRST_HIT
    town_crowd(o, t, 26, 1, x0=-4.2, x1=4.2, z0=6.5, z1=2.6, keep=KEEPF, yaw=math.pi * 0 + 0.0,
               fn=lambda i, x, z: dict(face=GRIN if hit else [VSHOCK, SIDEEYE, HAPPY][i % 3], arms=0.8 if hit and i % 2 else 0.2, yaw=math.atan2(1.3 - x, 4.0 - z)))
    zk = 0.0 + 3.2 * eout(k_(t, -0.25, FIRST_HIT)); kx = 1.35
    if not hit: seated(o, 'kid1', on_slope(kx, zk), t, YELL, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4))
    else:
        mini(o, kx, 3.2, 7, t, face=CRY, yaw=-0.3, arms=0.0); barrel(o, T(kx, 0, 3.2), 1.05)
        u = k_(t, FIRST_HIT, FIRST_HIT + .9)
        if u < 1:
            p = arc_p((kx, 2.6, 3.2), (-1.0, 5.5, -9.0), u, 1.5); tophat(o, T(*p) @ RZ(u * 8))
            p2 = arc_p((kx, 1.0, 3.2), (-0.5, 5.0, -9.0), u, 2.2); sled(o, T(*p2) @ RX(u * 7) @ S(0.8), C('#FFD23F'))
        coins_fly(o, (kx, 1.6, 3.2), (-0.8, 5.0, -9.0), t, FIRST_HIT, 9, 0.8)
        poof(o, (kx, 1.6, 3.4), t, FIRST_HIT, 1.6)
    milo(o, 0.05, 4.2, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.35, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, (kx, 3.2, 3.4), t, FIRST_HIT, 1.3)
    return o, cam((0.6, 2.4, 9.3), (0.6, 2.75, 0.0), (0.6, 2.4, 8.9), (0.6, 2.75, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), DAY, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...you lose everything: close on the kid in the barrel, his shades and shoes POOF off too
    o = []; mountain(o, t, broke=1.0); town_crowd(o, t, 14, 2, z0=1.8, z1=-0.5, face=GRIN, arms=0.6)
    mini(o, 0.0, 3.0, 7, t, face=CRY, arms=0.0); barrel(o, T(0, 0, 3.0), 1.05)
    u = k_(t, W_LOSE, W_LOSE + .6)
    if u < 1: trophy(o, T(*arc_p((0.3, 2.0, 3.2), (2.5, 3.5, -2.0), u, 1.0)) @ RZ(u * 6), 0.9)
    poof(o, (0.9, 1.2, 3.3), t, W_LOSE, 0.5)
    return o, close((0.0, 3.0), 4.4, 3.8, k_(t, W_LOSE - .2, L2), t, h=2.05), DAY, {}
def s03(t):   # the winner gives it all: wide up the slope, his hat, sled, coins and trophy fly over everybody towards the top
    o = []; mountain(o, t, broke=1.0); town_crowd(o, t, 22, 3, z0=5.5, z1=2.6, keep=KEEPF, face=VSHOCK, nod=-0.4)
    mini(o, 0.0, 3.6, 7, t, face=CRY); barrel(o, T(0, 0, 3.6), 1.05)
    u = k_(t, L2 - .2, W_WHO + .2); q = (0.4, sy(-12) + 1.5, -12)
    for k, f in enumerate((lambda M: tophat(o, M), lambda M: sled(o, M @ S(0.8), C('#FFD23F')), lambda M: trophy(o, M, 0.8))):
        uu = cl(u * 1.2 - 0.1 * k)
        if 0 < uu < 1: f(T(*arc_p((0.0, 2.0, 3.6), q, uu, 3.0)) @ RX(uu * 6))
    coins_fly(o, (0.0, 1.8, 3.6), q, t, L2 - .1, 10, 1.0, h=3.0)
    rider(o, 0.4, -12.5, 9, t, y=sy(-12.5) - 0.0, face=NEUTRAL, nod=0.3)
    return o, cam((0.6, 2.2, 10.0), (0.2, 4.0, -6.0), (0.5, 2.6, 9.0), (0.2, 4.4, -7.0), k_(t, L2, W_WHO), fov=50, t=t), DAY, {}
def s04(t):   # ...to whoever comes last: the slowest kid at the very top catches the pile, STAR, hat on his head
    o = []; mountain(o, t, town=False); z = -12.0 + 0.6 * (t - W_WHO); y = sy(z)
    M = on_slope(0, z); Hd, R = seated(o, 'kid3', M, t, STAR if t > W_WHO + .3 else SCARED, dict(aL=-2.5, aR=-2.5, sL=0.4, sR=0.4))
    tophat(o, Hd @ T(0, 0.34, 0)); trophy(o, M @ T(0.7, 0.3, 0.6), 0.7)
    for i in range(10): coin(o, M @ T(-0.6 + 0.13 * i, 0.32 + 0.03 * (i % 3), 0.5) @ RX(-1.4), 1.0)
    rayburst(o, pt(Hd, (0, 0.5, 0.3)), t, W_WHO + .3, GOLD, 1.4, 0.35)
    return o, cam((0.8, y + 2.1, z + 5.4), (0, y + 1.5, z), (0.7, y + 2.1, z + 4.8), (0, y + 1.3, z), k_(t, W_WHO, L3), fov=48, t=t), DAY, {}
def street(o, t): bright_town(o, depth=3, near=1)
def s05(t):   # Grandma won bingo once: Grandma with a giant bingo card, BINGO!, ding
    o = []; street(o, t); Hd, M, P = body(o, 'granny', 0.0, 0.0, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3))
    card = M @ T(0, 3.35, 0.55); box(o, card, 0.7, 0.55, 0.02, PAPER, 0.02, 0.3)
    for i in range(5):
        for j in range(4): box(o, card @ T(-0.52 + 0.26 * i, -0.38 + 0.25 * j, 0.03), 0.09, 0.09, 0.005, RED if (i + j) % 3 == 0 else BLUE, 0.005, 0.3, shadow=False)
    dingfx(o, pt(card, (0, 0.2, 0.1)), t, X('bingo', L3), 1.4)
    return o, cam((0.4, 2.6, 5.4), (0, 2.6, 0), (0.35, 2.6, 4.9), (0, 2.7, 0), k_(t, L3, W_NOW3), fov=50, t=t), DAY, {}
def s06(t):   # now she lives in a box: Grandma peeks out of a cardboard box on the street, sad, a pigeon on top
    o = []; street(o, t); cardbox(o, T(0, 0, 0), 1.0, 0.2 * math.sin(t * 2))
    Hd, M, P = body(o, 'granny', 0.0, 0.2, t, SAD, dict(nod=0.15), y=-0.55)
    return o, close((0.0, 0.2), 4.9, 4.3, k_(t, W_NOW3, L4), t, h=1.75), DAY, {}
def s07(t):   # the baker won the cake contest: the baker holds up a giant cake with a blue ribbon
    o = []; street(o, t); Hd, M, P = body(o, 'baker', 0.0, 0.0, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.2, sR=0.2))
    cake(o, M @ T(0, 3.15, 0.1), 0.9); ribbon(o, M @ T(0, 1.55, 0.34), 1.3)
    return o, cam((0.4, 2.7, 5.4), (0, 2.7, 0), (0.35, 2.7, 4.9), (0, 2.8, 0), k_(t, L4, W_NOW4), fov=50, t=t), DAY, {}
def s08(t):   # now he has zero cakes: the cake flies away, he holds an empty plate, crumbs, CRY
    o = []; street(o, t); Hd, M, P = body(o, 'baker', 0.0, 0.0, t, CRY, dict(aL=-1.5, aR=-1.5, eL=0.4, eR=0.4, sL=-0.1, sR=-0.1))
    cyl(o, M @ T(0, 1.45, 0.7) @ S(0.45, 0.03, 0.45), PAPER, 0.5)
    u = k_(t, W_NOW4, W_NOW4 + .8)
    if u < 1: cake(o, T(*arc_p((0, 1.6, 0.7), (-3, 4, -6), u, 1.5)) @ RZ(u * 4), 0.5 * (1 - 0.5 * u))
    for i in range(6): sph(o, M @ T(-0.25 + 0.1 * i, 1.5, 0.7 + 0.05 * (i % 2)) @ S(0.03), C('#E8C08A'), 0.3)
    return o, close((0.0, 0.0), 4.4, 3.9, k_(t, W_NOW4, L5), t, h=2.0), DAY, {}
def s09(t):   # the mailman won the marathon: he bursts through a finish tape, medal, STAR
    o = []; street(o, t); z = -1.0 + 2.0 * k_(t, L5 - .1, W_NOW5); Hd, M, P = body(o, 'mail', 0.0, z, t, STAR, dict(walk(t, 11, 0.8), aL=-2.6, aR=-2.6, sL=0.3, sR=0.3))
    medal(o, Hd); br = k_(t, X('marathon.', L5) - .2, X('marathon.', L5) + .2)
    for q in (-1, 1): box(o, T(q * 1.6, 1.0, 0.5), 0.06, 1.0, 0.06, STEEL, 0.03, 0.6)
    if br <= 0: box(o, T(0, 1.4, 0.5), 1.6, 0.03, 0.02, RED, 0.01, 0.3)
    else:
        for q in (-1, 1): box(o, T(q * 1.6, 1.4, 0.5) @ RY(q * 1.3 * br) @ T(-q * 0.8, 0, 0), 0.8, 0.03, 0.02, RED, 0.01, 0.3)
    for i in range(5): mini(o, -2.6 + 1.3 * i, -3.0, 60 + i, t, face=GRIN, arms=1.0)
    return o, cam((0.6, 2.2, z + 4.8), (0, 1.9, z), (0.5, 2.2, z + 4.4), (0, 1.9, z), k_(t, L5, W_NOW5), fov=50, t=t), DAY, {}
def s10(t):   # now he has no pants: the mailman in pink boxers, BLUSH, his pants fly off to somebody else
    o = []; street(o, t); Hd, M, P = body(o, 'mailnp', 0.0, 0.0, t, BLUSH, dict(aL=-0.3, aR=-0.3, sL=-0.35, sR=-0.35, eL=0.8, eR=0.8))
    medal(o, Hd)
    for i in range(6):
        u = ((t * 0.9 + i / 6) % 1.0)
        sph(o, T(-0.6 + 0.24 * i, 0.6 + 0.3 * math.sin(i), 0.4) @ S(0.06), PINKB, 0.3, 0.3, shadow=False) if False else None
    u = k_(t, W_NOW5, W_NOW5 + .7)
    if u < 1:
        P2 = T(*arc_p((0, 0.8, 0.2), (2.6, 1.0, -2.0), u, 1.6)) @ RZ(u * 5)
        for q in (-1, 1): box(o, P2 @ T(q * 0.22, 0, 0), 0.2, 0.45, 0.2, C('#24345A'), 0.06, 0.3)
    return o, cam((0.3, 1.8, 5.2), (0, 1.5, 0), (0.25, 1.7, 4.6), (0, 1.5, 0), k_(t, W_NOW5, L6), fov=50, t=t), DAY, {}
def s11(t):   # so nobody ever wins anything: racers on sleds slam on the brakes right before the finish line, snow sprays
    o = []; mountain(o, t, town=False)
    for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
        zz = -6.0 + 7.0 * eout(k_(t, L6 - .2, X('wins', L6) + .1 * i)); zz = min(zz, 0.6 - 0.25 * i)
        seated(o, ['kid1', 'kid2', 'friend', 'sis'][i], on_slope(x, zz), t, [WINCE, VSHOCK, SIDEEYE, WINCE][i], dict(lean=-0.35, aL=-0.4, aR=-0.4))
        snowspray(o, (x, sy(zz) + 0.1, zz + 0.9), t, 1.0 - k_(t, X('anything.', L6), W_EVER), 8, i, -1.0)
    return o, cam((2.6, 2.6, 6.0), (0, 1.2, -1.0), (2.3, 2.6, 5.4), (0, 1.2, -1.0), k_(t, L6, W_EVER), fov=50, t=t), DAY, {}
def s12(t):   # Ever.: close, a girl pushes a trophy away, shakes her head, the trophy falls in the snow
    o = []; mountain(o, t, town=False); Hd, M, P = body(o, 'kid2', 0.0, 3.0, t, SIDEEYE, dict(aR=-1.5, eR=0.2, sR=0.2, tilt=0.15 * math.sin(t * 12)))
    u = k_(t, W_EVER, W_EVER + .4); trophy(o, T(0.9 + 0.5 * u, 1.6 - 1.6 * u * u, 3.5) @ RZ(-1.4 * u), 0.8)
    return o, close((0.0, 3.0), 4.0, 3.5, k_(t, W_EVER - .1, L7), t, h=2.0), DAY, {}
def s13(t):   # today is the big sled race down Snow Mountain: wide from the bottom, the whole slope, sleds at the top, banner
    o = []; mountain(o, t)
    for i in range(18): rider(o, -3.5 + 0.42 * i, -24.0 - (i % 3) * 1.2, 200 + i, t, y=sy(-24.0 - (i % 3) * 1.2), face=GRIN)
    town_crowd(o, t, 20, 13, z0=8.0, z1=3.5, keep=lambda x, z: abs(x) > 1.2, face=STAR, arms=1.0, yaw=0.0, fn=lambda i, x, z: dict(jump=0.2 * abs(math.sin(t * 8 + i))))
    return o, cam((0.8, 3.0, 13.0), (0, 6.0, -14.0), (0.6, 3.6, 12.0), (0, 6.8, -16.0), k_(t, L7, W_SNOW), fov=52, t=t), DAY, {}
def s14(t):   # ...Snow Mountain: at the top, the start gate, a crowd in colourful saucers, Milo in the middle
    o = []; plateau(o, t); waiting(o, t, 30, 4, face=GRIN, keep=lambda x, z: not (abs(x) < 1.4 and z > -2.5), fn=lambda i, x, z: dict(arms=0.6 if i % 3 == 0 else 0.0))
    seated(o, 'milo', T(0.0, 0, 0.0), t, SMUG, dict(aL=-2.6, eL=2.0, sL=0.5, aR=-2.6, eR=2.0, sR=0.5, lean=-0.2), nood=HAM, gold=True)
    return o, cam((0.5, 4.2, 9.0), (0, 1.5, -4.0), (0.4, 3.8, 8.2), (0, 1.5, -4.0), k_(t, W_SNOW, L8), fov=52, t=t), DAY, {}
def s15(t):   # three hundred sleds at the top: overhead, a sea of colourful saucers
    o = []; plateau(o, t, gate=False); waiting(o, t, 70, 5, face=SIDEEYE, x0=-6.5, x1=6.5, z0=2.5, z1=-13.0)
    return o, cam((0.5, 14.0, 6.0), (0, 0.5, -5.0), (0.4, 13.0, 5.0), (0, 0.5, -5.0), k_(t, L8, W_AND8), fov=54, t=t), DAY, {}
def s16(t):   # ...and nobody moves: close row of bored faces, a fly buzzes, one yawns
    o = []; plateau(o, t, gate=False); waiting(o, t, 26, 6, face=NEUTRAL, x0=-3.2, x1=3.2, z0=1.5, z1=-6.0, fn=lambda i, x, z: dict(face=[SIDEEYE, NEUTRAL, WINCE][i % 3]))
    return o, cam((0.3, 2.0, 5.5), (0, 1.5, -1.0), (0.25, 2.0, 4.9), (0, 1.5, -1.0), k_(t, W_AND8, W_FOR), fov=48, t=t), DAY, {}
def s17(t):   # for hours: snow piles up on everybody's head, the sun races across the sky, Grandpa snores
    o = []; plateau(o, t, gate=False); u = k_(t, W_FOR, L9)
    waiting(o, t, 26, 6, cap=0.3 + 0.7 * u, face=NEUTRAL, x0=-3.2, x1=3.2, z0=1.5, z1=-6.0, fn=lambda i, x, z: dict(face=[SAD, NEUTRAL, WINCE][i % 3]))
    a = 0.6 + 2.0 * u; sph(o, T(-18 * math.cos(a), 6 + 12 * math.sin(a), -30) @ S(2.0), C('#FFE07A'), 0.2, 2.5, shadow=False)
    return o, cam((0.3, 2.4, 5.5), (0, 2.2, -1.0), (0.25, 2.4, 4.9), (0, 2.3, -1.0), k_(t, W_FOR, L9), fov=50, t=t), DAY, {}
def s18(t):   # me? I'm parked in style: low angle, Milo leans back on his golden sled, arms behind his head
    o = []; plateau(o, t); waiting(o, t, 14, 7, face=SIDEEYE, x0=-4.0, x1=4.0, z0=-2.0, z1=-8.0)
    seated(o, 'milo', T(0.0, 0, 0.0), t, SMUG, dict(aL=-2.6, eL=2.0, sL=0.5, aR=-2.6, eR=2.0, sR=0.5, lean=-0.35), nood=HAM, gold=True)
    return o, cam((0.6, 0.8, 4.8), (0.0, 1.9, 0), (0.5, 0.9, 4.3), (0.0, 1.95, 0), k_(t, L9, W_APL), fov=50, t=t), DAY, {}
def s19(t):   # a player never rushes: close, finger guns, smooth wink
    o = []; plateau(o, t); waiting(o, t, 10, 8, face=SIDEEYE, x0=-3.0, x1=3.0, z0=-2.5, z1=-7.0)
    seated(o, 'milo', T(0.0, 0, 0.0), t, SMUG if math.sin(t * 3) > -0.6 else GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2, lean=-0.15), nood=HAM, gold=True)
    return o, close((0.0, -0.15), 3.6, 3.1, k_(t, W_APL, N1), t, h=1.75), DAY, {}
def s20(t):   # Noodle: "Bro."
    o = []; plateau(o, t, gate=False); return ncu(o, t, N1, N1 + .4, DAY, flat=True)
def s21(t):   # ...your sled has no brakes: Noodle points down at the golden sled, the brake lever pops off
    o = []; plateau(o, t); Hd, R = seated(o, 'milo', T(0.0, 0, 0.0), t, SMUG if t < W_NO10 else VSHOCK, dict(aL=-1.0, aR=-1.0, sL=0.3, sR=0.3), nood=HAMSHOUT if talking(t, W_YOUR, X('brakes.', W_YOUR) + .3) else HAM, narms=1.2, nscale=0.8, gold=True)
    u = k_(t, W_NO10, W_NO10 + .5); lev = T(0.55, 0.3, 0.75)
    if u <= 0: box(o, lev @ T(0, 0.25, 0), 0.03, 0.25, 0.03, RED, 0.02, 0.4)
    else: box(o, T(0.55 + 1.2 * u, 0.55 + 1.5 * math.sin(math.pi * u), 0.75 + 0.6 * u) @ RZ(u * 9) @ T(0, 0.25, 0), 0.03, 0.25, 0.03, RED, 0.02, 0.4)
    poof(o, (0.55, 0.5, 0.8), t, W_NO10, 0.5)
    return o, cam((1.5, 2.6, 3.4), (0.4, 1.4, 0), (1.3, 2.4, 2.9), (0.4, 1.2, 0), k_(t, W_YOUR, L11), fov=46, t=t), DAY, {}
def s21b(t):  # ...no brakes: close on the golden runner, the brake lever pops off and flies away
    o, c, e, p = s21(t)
    return o, cam((2.4, 1.3, 2.6), (0.6, 0.7, 0.5), (2.2, 1.4, 2.4), (0.8, 0.9, 0.6), k_(t, W_NO10, L11), fov=46, t=t), e, p
def s22(t):   # then Dan started dribbling right behind me: low angle, Dan stands behind Milo, dribbling
    o = []; plateau(o, t); waiting(o, t, 12, 9, face=SIDEEYE, x0=-4.0, x1=4.0, z0=-3.0, z1=-8.0)
    seated(o, 'milo', T(0.0, 0, 0.6), t, SIDEEYE, dict(aL=-1.0, aR=-1.0), nood=VSHOCK, gold=True)
    per = 0.42; body(o, 'dan', 1.5, -0.9, t, GRIN, dict(aR=-0.6 - 0.5 * math.sin(t * 2 * math.pi / per), lean=0.1))
    ballp(o, (2.25, drib(t, per), -0.45))
    return o, cam((-0.6, 1.6, 6.2), (0.7, 1.8, -0.5), (-0.4, 1.7, 5.6), (0.7, 1.9, -0.5), k_(t, L11, W_SO11), fov=50, t=t), DAY, {}
def s23(t):   # ...so loud the mountain shook: wide, the peaks wobble, snow drops off the pines, everybody bounces
    o = []; plateau(o, t, wob=1.0); waiting(o, t, 40, 10, face=VSHOCK, wob=1.0, fn=lambda i, x, z: dict(jump=0.15 * abs(math.sin(t * 14 + i))))
    for i in range(20):
        u = ((t * 1.5 + i / 20) % 1); sph(o, T(-6 + 0.6 * i, 5 - 5 * u, -4 - (i % 4)) @ S(0.2), SNOW, 0.2, shadow=False)
    return o, cam((0.5, 4.5, 10.0), (0, 2.5, -6.0), (0.4, 4.6, 9.4), (0, 2.6, -6.0), k_(t, W_SO11, HU), fov=56, t=t, shake=0.08 * abs(math.sin(t * 22))), DAY, {}
def huss_top(o, t, per=0.45):
    plateau(o, t, wob=0.6)
    waiting(o, t, 30, 11, face=GRIN, keep=lambda x, z: not (abs(x) < 1.6 and z > -2.5), fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, nod=0.2 * math.sin(t * math.pi / per + i), jump=0.18 * abs(math.sin(t * math.pi / per + i))))
def s24(t):   # HUSS 1: low angle on Dan dribbling on the beat
    o = []; per = 0.45; huss_top(o, t, per)
    body(o, 'dan', 0, 0.8, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.75, drib(t, per), 1.25))
    return o, cam((-0.6, 0.6, 5.0), (0.1, 2.2, 0.8), (0.5, 0.7, 4.5), (0.1, 2.3, 0.8), k_(t, HU, HU2), fov=52, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s25(t):   # HUSS 2: overhead, the whole top of the mountain bounces in their saucers
    o = []; huss_top(o, t); body(o, 'dan', 0, 0.8, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / 0.45)}); ballp(o, (0.75, drib(t), 1.25))
    return o, cam((2.5, 11.0, 8.0), (0, 0.8, -3.0), (2.2, 10.4, 7.0), (0, 0.8, -3.0), k_(t, HU2, HU3), fov=54, t=t), DAY, {}
def s26(t):   # HUSS 3: Milo bobs his head on his golden sled, cool, Noodle bounces
    o = []; huss_top(o, t); per = 0.45
    seated(o, 'milo', T(0.0, 0, 1.6), t, STAR, dict(nod=0.15 * math.sin(t * 2 * math.pi / per), aL=-2.6, eL=2.0, sL=0.5, aR=-1.4, eR=0.3), nood=HAMSHOUT, narms=1.0, gold=True)
    body(o, 'dan', 0.9, -0.2, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per)}); ballp(o, (1.65, drib(t, per), 0.25))
    return o, close((0.0, 1.45), 5.2, 4.6, k_(t, HU3, L13), t, h=1.85), DAY, {}
def s27(t):   # his ball bonked my sled: close, the ball bounces off the golden sled, BONK, the sled jolts forward
    o = []; plateau(o, t); hb = X('bonked', L13) + 0.15; u = k_(t, hb, hb + 0.5)
    M = T(0.0, 0, 1.6 + 1.5 * u * u); seated(o, 'milo', M, t, VSHOCK if t > hb else SIDEEYE, dict(aL=-2.4, aR=-2.4, sL=0.5, sR=0.5) if t > hb else dict(aL=-1.0, aR=-1.0), nood=VSHOCK, narms=1.0, gold=True)
    bu = k_(t, W_BONK - .25, hb); bp_ = (0.0 + 0.0, 0.3 + 1.4 * math.sin(math.pi * bu) + (1.5 * (t - hb) if t > hb else 0), 0.0 + 1.55 * bu)
    ballp(o, (bp_[0], bp_[1], bp_[2] - (0 if t < hb else 0.8 * (t - hb))))
    dingfx(o, (0, 0.8, 1.1), t, hb, 1.2)
    return o, cam((3.6, 1.9, 5.4), (0, 1.0, 1.4), (3.4, 1.9, 5.8), (0, 1.0, 1.8), k_(t, L13, W_SHOT), fov=48, t=t, shake=0.05 * pulse(t, hb, .3)), DAY, {'flash': .1 * pulse(t, hb, .1)}
# Milo's run down the slope: z from -22 at W_SHOT to FZ+1 at W_FIRST... he is overtaken by the snowball at about 39.2 s
def mz(t): return -22.0 + 18.0 * ease(k_(t, W_SHOT - .1, L18 + .4)) + 3.0 * k_(t, L18 + .4, L21 + .6)
def milo_slope(o, t, face=YELL, pose=None, nood=VSHOCK, x=0.0):
    z = mz(t); M = on_slope(x, z); Hd, R = seated(o, 'milo', M, t, face, pose or dict(aL=-2.6, aR=-2.6, sL=0.5, sR=0.5, lean=-0.3), nood=nood, narms=1.2, gold=True)
    return z, M, Hd
def s28(t):   # ...and I shot down the mountain!: from below, Milo rockets over the edge and down the slope, speed lines
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t); y = sy(z)
    snowspray(o, (0, y + 0.1, z - 0.6), t, 1.0, 12, 3); speedlines(o, (0, y, z), t, 14, 2.5)
    return o, cam((2.4, y + 1.2, z + 6.0), (0, y + 1.0, z), (2.0, y + 1.1, z + 5.2), (0, y + 1.0, z), k_(t, W_SHOT, L14), fov=52, t=t, shake=0.04), DAY, {}
def s29(t):   # I was first!: wide from behind, Milo way ahead of everybody else, who is still at the top
    o = []; mountain(o, t, town=True); z, M, Hd = milo_slope(o, t, STAR if t < X('first!', L14) + .2 else VSHOCK)
    y = sy(z)
    return o, cam((1.0, y + 4.0, z - 8.0), (0, y - 1.5, z + 6.0), (0.8, y + 3.8, z - 7.0), (0, y - 1.5, z + 6.0), k_(t, L14, W_MY14), fov=54, t=t), DAY, {}
def s30(t):   # my house, my chain, my jacket, gone!: close, Milo screams, his house / chain / jacket pop up behind him and POOF
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, CRY if t > W_GONE else YELL); y = sy(z)
    for k, (w, f) in enumerate((('house,', lambda P: mini_house(o, P, 3, 1.4)), ('chain,', lambda P: tor(o, P @ RX(math.pi / 2) @ S(0.45), GOLD, 0.95)),
                                ('jacket,', lambda P: box(o, P, 0.5, 0.55, 0.15, C('#17171C'), 0.08, 0.3)))):
        tw = X(w, W_MY14); p = (-1.8 + 1.8 * k, y + 3.4, z - 1.5)
        if tw - .05 <= t < W_GONE + .05: f(T(*p) @ S(back(k_(t, tw - .05, tw + .25)) + 0.001))
        poof(o, p, t, W_GONE + .05, 1.3)
    speedlines(o, (0, y, z), t, 12, 2.5)
    return o, cam((0.4, y + 2.6, z + 4.6), (0, y + 2.1, z), (0.35, y + 2.5, z + 4.2), (0, y + 2.1, z), k_(t, W_MY14, L15), fov=54, t=t, shake=0.03), DAY, {}
def s31(t):   # I braked with my shoes: close on the high-tops dragging in the snow, sparks of snow everywhere
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, WINCE, dict(lL=-1.1, lR=-1.1, aL=-0.6, aR=-0.6, lean=-0.5)); y = sy(z)
    snowspray(o, (0, y + 0.2, z + 1.2), t, 1.6, 22, 4, -1.0)
    return o, cam((1.8, y + 1.0, z + 3.2), (0, y + 0.6, z + 0.6), (1.6, y + 1.0, z + 2.9), (0, y + 0.6, z + 0.6), k_(t, L15, W_WITH), fov=50, t=t, shake=0.04), DAY, {}
def s32(t):   # ...with my face: Milo leans face-first into the snow, a snow plough of face, Noodle hangs on
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, WINCE, dict(lean=1.1, aL=-0.5, aR=-0.5, sL=0.6, sR=0.6), nood=SCARED); y = sy(z)
    snowspray(o, (0, y + 0.3, z + 1.4), t, 2.0, 26, 5, -1.0)
    return o, cam((2.8, y + 1.3, z + 2.4), (0, y + 0.9, z + 0.9), (2.6, y + 1.3, z + 2.2), (0, y + 0.9, z + 0.9), k_(t, W_WITH, W_FAST), fov=50, t=t, shake=0.05), DAY, {}
def s33(t):   # Faster!: low in front, Milo comes straight at the camera, face full of snow, wide fov
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, VSHOCK, dict(aL=-2.8, aR=-2.8, sL=0.6, sR=0.6, lean=-0.3)); y = sy(z)
    sph(o, Hd @ T(0, -0.26, 0.33) @ S(0.3, 0.1, 0.08), SNOW, 0.2)
    speedlines(o, (0, y, z), t, 22, 3.0)
    return o, cam((0.3, y + 0.9 - 1.5, z + 3.6), (0, y + 1.2, z), (0.2, y + 0.9 - 1.5, z + 3.0), (0, y + 1.3, z), k_(t, W_FAST, L16), fov=62, t=t, shake=0.06), DAY, {}
# the snowball: forms at the top at L16 and grows; rolls down faster than Milo, passes him at L18 ~ 39.2 s
def sbz(t): return -24.0 + 21.5 * ease(k_(t, L16 - .2, W_OVER + .3)) + 4.5 * eout(k_(t, W_OVER + .3, W_FIRST + .3))
def sbr(t): return 0.6 + 3.4 * ease(k_(t, L16, W_WHOLE17 + .5))
def sb_at(o, t, eaten=None, faces=None):
    z = sbz(t); R = sbr(t); e = eaten if eaten is not None else k_(t, L17 - .3, W_WHOLE17 + .4)
    snowball(o, (0.0, sy(z) + R * 0.95, z), R, t, roll=z / max(R, 0.5), eaten=e, faces=faces); return z, R
def s34(t):   # behind me, the snow rolled into a giant snowball: over Milo's shoulder, a small snowball grows behind him
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, VSHOCK, dict(aL=-1.0, aR=-1.0, yaw=0.0), nood=VSHOCK); zb, R = sb_at(o, t, 0.0); y = sy(z)
    return o, cam((1.3, y + 1.7, z + 3.4), (0, sy(zb) + 0.8, zb), (1.1, y + 1.8, z + 3.0), (0, sy(zb) + 1.2, zb), k_(t, L16, W_GIANT), fov=52, t=t), DAY, {}
def s35(t):   # ...a giant snowball: it swells, big as a house, rolling, the camera pulls back
    o = []; mountain(o, t, town=False); z, M, Hd = milo_slope(o, t, SCARED); zb, R = sb_at(o, t, 0.0); y = sy(zb)
    return o, cam((8.0, y + 3.0, zb + 15.0), (0, y + R, zb), (9.0, y + 3.5, zb + 17.0), (0, y + R, zb), k_(t, W_GIANT, L17), fov=54, t=t, shake=0.04), DAY, {}
def s36(t):   # it ate the trees, the sleds: pines and saucers stick out of the rolling snowball
    o = []; mountain(o, t, town=False, trees=False); zb, R = sb_at(o, t, None, [VSHOCK, YELL, SCARED, CRY]); y = sy(zb)
    for i, (x, zz) in enumerate(PINES[:8]):
        if zz < zb - R: continue
        cyl(o, T(x, sy(zz) + 0.4, zz) @ S(0.25, 0.4, 0.25), C('#6B4226'), 0.2); cone(o, T(x, sy(zz) + 1.6, zz) @ S(1.2, 1.6, 1.2), PINE, 0.3)
    return o, cam((12.0, y + 2.5, zb + 13.0), (0, y + R, zb), (11.0, y + 2.6, zb + 12.0), (0, y + R, zb), k_(t, L17, W_WHOLE17), fov=54, t=t, shake=0.05), DAY, {}
def s37(t):   # ...the whole town: close on the snowball, three hundred heads and arms stick out of it, screaming
    o = []; mountain(o, t, town=False, trees=False); zb, R = sb_at(o, t, 1.0, [YELL, VSHOCK, SCARED, GRIN]); y = sy(zb)
    for i in range(14):
        th = 0.4 + 0.18 * i; d = (math.sin(th) * 0.3, math.cos(th) * 0.0 + 0.3, 1.0)
    return o, cam((0.6, y + R * 1.0, zb + R + 7.5), (0, y + R * 1.0, zb), (0.5, y + R * 1.0, zb + R + 6.8), (0, y + R, zb), k_(t, W_WHOLE17, L18), fov=56, t=t, shake=0.05), DAY, {}
def s38(t):   # and it rolled past me: side view, the snowball thunders past Milo, wind blows his braids
    o = []; mountain(o, t, town=False, trees=False); z, M, Hd = milo_slope(o, t, VSHOCK, nood=VSHOCK, x=-5.2); zb, R = sb_at(o, t, 1.0)
    y = sy(z)
    return o, cam((-13.0, y + 3.2, z + 1.5), (-1.5, y + 2.6, z + 0.5), (-12.5, y + 3.2, z + 2.5), (-1.5, y + 2.6, z + 1.5), k_(t, L18, W_OVER), fov=58, t=t, shake=0.06), DAY, {}
def s39(t):   # ...over the finish line: from the town side, the snowball smashes through the finish tape
    o = []; zb = sbz(t); mountain(o, t, broke=k_(t, W_OVER + .15, W_OVER + .5)); zb, R = sb_at(o, t, 1.0)
    town_crowd(o, t, 16, 14, z0=9.0, z1=6.0, face=VSHOCK, yaw=math.pi, keep=KEEPF, arms=1.0)
    return o, cam((0.8, 3.0, 16.0), (0, 3.0, FZ - 2.0), (0.6, 3.2, 15.0), (0, 3.4, FZ), k_(t, W_OVER, W_FIRST), fov=56, t=t, shake=0.05 * pulse(t, W_OVER + .3, .4)), DAY, {}
def s40(t):   # First!: the snowball stops past the line, DING, confetti, a trophy pops on top
    o = []; mountain(o, t, broke=1.0); zb, R = sb_at(o, t, 1.0, [STAR, VSHOCK, GRIN, YELL])
    trophy(o, T(0, sy(zb) + 2 * R * 0.95 + 0.0, zb) @ S(2.2 * back(k_(t, W_FIRST, W_FIRST + .35)) + 0.001))
    confetti(o, (0, 2 * R + 1, zb), t - W_FIRST, n=80, seed=4, spread=7)
    dingfx(o, (0, 2 * R + 2.0, zb + 1.0), t, W_FIRST, 3.0)
    return o, cam((0.6, 3.4, zb + R + 12.0), (0, R + 1.2, zb), (0.5, 3.6, zb + R + 11.0), (0, R + 1.5, zb), k_(t, W_FIRST, HEL), fov=56, t=t, shake=0.05 * pulse(t, W_FIRST, .3)), DAY, {'flash': .14 * pulse(t, W_FIRST, .12)}
def s41(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; plateau(o, t, gate=False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L20), fov=44, t=t, sway=0), DAY, HELLY
SBZ_END = None
def s42(t):   # the snowball won!: the snowball sits on the finish podium with a golden trophy, faces cheer
    o = []; mountain(o, t, broke=1.0); zb, R = sb_at(o, t, 1.0, [STAR, GRIN, STAR, YELL])
    trophy(o, T(0, sy(zb) + 2 * R * 0.95, zb) @ S(2.2))
    return o, cam((0.6, 3.6, zb + R + 10.5), (0, R + 1.5, zb), (0.5, 3.8, zb + R + 9.6), (0, R + 1.7, zb), k_(t, L20, W_SO20), fov=56, t=t), DAY, {}
def burst_people(o, t, t0, n=26, seed=15, c=(0.0, 0.0, 7.0), keep=None):
    """the snowball bursts: everybody inside it won -> they land around it, each in a barrel"""
    r = random.Random(seed); u = k_(t, t0, t0 + .6)
    for i in range(n):
        a = r.uniform(0, 6.28); d = r.uniform(2.0, 5.5); q = (c[0] + math.cos(a) * d, 0.0, c[2] + math.sin(a) * d * 0.6 + 1.0)
        if keep and not keep(*q): continue
        p = arc_p(c, q, u, 3.0) if u < 1 else q
        face = [CRY, VSHOCK, SAD, WINCE][i % 4] if u >= 1 else VSHOCK
        mini(o, p[0], p[2], 400 + i, t, face=face, y=p[1], arms=0.7 if u < 1 else 0.2, yaw=math.atan2(-p[0], 12 - p[2]) * 0.5)
        if u >= 1: barrel(o, T(p[0], 0, p[2]), 1.0)
def s43(t):   # so everybody inside it won: the snowball cracks open, everybody pops out... in a barrel (they lost everything)
    o = []; mountain(o, t, broke=1.0); zb = sbz(t); R = sbr(t); c = (0.0, R * 0.95, zb)
    if t < W_SO20 + .35: snowball(o, c, R * (1 + 0.1 * pulse(t, W_SO20 + .2, .3)), t, 0.0, 1.0)
    else:
        poof(o, (0, R, zb), t, W_SO20 + .35, 6.0); burst_people(o, t, W_SO20 + .35, 26, 15, (0, R * 0.95, zb))
    return o, cam((0.6, 4.0, zb + 12.0), (0, 1.6, zb), (0.5, 4.2, zb + 11.0), (0, 1.6, zb), k_(t, W_SO20, L21), fov=56, t=t, shake=0.05 * pulse(t, W_SO20 + .35, .4)), DAY, {'flash': .12 * pulse(t, W_SO20 + .35, .12)}
ZB = None
def zb_end(): return sbz(1e9)
def s44(t):   # and who came last?: Milo slides in slowly on his face, past the line, everybody in barrels turns to look
    o = []; mountain(o, t, broke=1.0); burst_people(o, t, -100.0, 26, 15, (0, 3.8, zb_end()), keep=lambda x, y, z: x > -1.6)
    zz = FZ - 3.0 + 3.6 * eout(k_(t, L21 - .2, W_ME21)); seated(o, 'milo', on_slope(-4.6, zz), t, WINCE, dict(lean=0.9, aL=-0.4, aR=-0.4, sL=0.6, sR=0.6), nood=HAMFLAT, gold=True)
    return o, cam((-2.9, 2.4, FZ + 5.2), (-4.6, 1.2, FZ - 1.0), (-2.9, 2.3, FZ + 4.8), (-4.6, 1.2, FZ), k_(t, L21, W_ME21), fov=52, t=t), DAY, {}
def s45(t):   # Me.: close, Milo's face full of snow, he wipes it, VSHOCK
    o = []; mountain(o, t, broke=1.0); Hd, R = seated(o, 'milo', T(-2.6, 0, FZ + 0.6), t, VSHOCK, dict(aR=-1.6, eR=1.6, sR=0.2), nood=HAMFLAT, gold=True)
    if t < W_ME21 + .4: sph(o, Hd @ T(0, -0.25, 0.34) @ S(0.32, 0.11, 0.07), SNOW, 0.2)
    return o, close((-2.6, FZ + 0.45), 3.4, 3.0, k_(t, W_ME21, L22), t, h=1.85), DAY, {}
def loot_pile(o, M, t, h=1.0, t0=0.0):
    """Milo's winnings: little houses, Grandma's box, pink pants"""
    for i in range(int(14 * h)):
        a = i * 2.4; rr = 1.6 * (1 - i / 16.0)
        mini_house(o, M @ T(math.cos(a) * rr, 0.25 * i * 0.22, math.sin(a) * rr * 0.6) @ RY(a), i, 1.1)
def s46(t):   # three hundred houses: little houses rain down around Milo and pile up, keys jingle
    o = []; mountain(o, t, broke=1.0, arch=False); Hd, R = seated(o, 'milo', T(0, 0, FZ + 3.0), t, VSHOCK if t < L22 + .5 else STAR, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), nood=VSHOCK, gold=True)
    for i in range(16):
        tl = L22 + 0.05 * i; u = k_(t, tl, tl + 0.4); a = i * 2.4; rr = 1.2 + 0.25 * (i % 4)
        p = (math.cos(a) * rr, 8.0 * (1 - u) + 0.15 * (i // 6), FZ + 3.0 + math.sin(a) * rr * 0.7 - 0.6)
        if t > tl: mini_house(o, T(*p) @ RY(a + 2 * (1 - u)), i, 1.1)
    return o, cam((0.4, 2.8, FZ + 9.0), (0, 1.6, FZ + 2.6), (0.3, 3.0, FZ + 8.2), (0, 1.7, FZ + 2.6), k_(t, L22, W_GRAN22), fov=52, t=t), DAY, {}
def s47(t):   # Grandma's box: the cardboard box lands over Milo, he pokes his head out the top
    o = []; mountain(o, t, broke=1.0, arch=False); loot_pile(o, T(0, 0, FZ + 2.4), t)
    u = k_(t, W_GRAN22 - .05, W_GRAN22 + .3)
    seated(o, 'milo', T(0, 0, FZ + 3.0), t, VSHOCK, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), nood=None, gold=True)
    cardbox(o, T(0, 6.0 * (1 - u), FZ + 2.95), 0.68, 0.5)
    body(o, 'granny', 2.2, FZ + 3.5, t, CRY, dict(aR=-1.4, eR=0.3), yaw=-0.4); barrel(o, T(2.2, 0, FZ + 3.5), 1.0)
    return o, cam((0.6, 2.4, FZ + 7.6), (0.6, 1.6, FZ + 3.0), (0.5, 2.4, FZ + 7.0), (0.6, 1.6, FZ + 3.0), k_(t, W_GRAN22, W_MAIL22), fov=50, t=t, shake=0.04 * pulse(t, W_GRAN22 + .3, .3)), DAY, {}
def pinkpants(o, M):
    for q in (-1, 1): box(o, M @ T(q * 0.22, 0, 0), 0.2, 0.3, 0.2, PINKB, 0.06, 0.3)
    box(o, M @ T(0, 0.33, 0), 0.44, 0.06, 0.21, C('#FFFFFF'), 0.03, 0.3)
def s48(t):   # the mailman's pants: the pink boxers fly in and land on Milo's head like a hat, the mailman in the barrel blushes
    o = []; mountain(o, t, broke=1.0, arch=False); loot_pile(o, T(0, 0, FZ + 2.4), t)
    Hd, R = seated(o, 'milo', T(0, 1.2, FZ + 3.0), t, SIDEEYE, dict(aL=-1.2, aR=-1.2), nood=HAMFLAT, gold=True)
    u = k_(t, W_MAIL22, W_MAIL22 + .45); p = arc_p((3.5, 1.0, FZ + 3.5), pt(Hd, (0, 0.5, 0)), u, 2.0)
    pinkpants(o, T(*p) @ RX(math.pi) @ RZ((1 - u) * 6))
    body(o, 'mail', -2.3, FZ + 3.8, t, BLUSH, dict(aR=-0.6), yaw=0.4); barrel(o, T(-2.3, 0, FZ + 3.8), 1.0)
    return o, close((0, FZ + 3.0), 4.6, 4.0, k_(t, W_MAIL22, W_MINE), t, h=3.05), DAY, {}
def s49(t):   # Mine!: low angle, Milo on top of the house pile, arms up, golden rays, pink pants on his head
    o = []; mountain(o, t, broke=1.0, arch=False); loot_pile(o, T(0, 0, FZ + 2.4), t)
    Hd, R = seated(o, 'milo', T(0, 1.2, FZ + 3.0), t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.4, sR=0.4), nood=STAR, narms=1.2, gold=True)
    pinkpants(o, Hd @ T(0, 0.55, 0) @ RX(math.pi)); rayburst(o, pt(Hd, (0, 0.6, 0.3)), t, W_MINE, GOLD, 2.0, 0.4)
    return o, cam((0.4, 0.8, FZ + 8.0), (0, 2.8, FZ + 3.0), (0.3, 0.9, FZ + 7.2), (0, 2.9, FZ + 3.0), k_(t, W_MINE, L23), fov=52, t=t), DAY, {}
def arch_bunny(o, t, face=VSHOCK, arm=0.0, s=1.6):
    bunny(o, T(0.0, 4.05, FZ + 0.3) @ S(s), t, face, arm)
def s50(t):   # the bunny shouted it to the whole town: the bunny on top of the finish arch, cupping his paws
    o = []; mountain(o, t, broke=1.0); arch_bunny(o, t, VSHOCK if t < W_SHOUT else YELL, k_(t, W_SHOUT, PAT), 1.6 + 0.1 * k_(t, W_SHOUT, PAT))
    return o, cam((0.3, 3.6, FZ + 5.0), (0.0, 4.9, FZ + 0.3), (0.2, 3.7, FZ + 4.3), (0.0, 5.0, FZ + 0.3), k_(t, L23, PAT), fov=48, t=t), DAY, {}
def s51(t):   # PATRYK!: the bunny screams, everybody in barrels jumps
    o = []; mountain(o, t, broke=1.0); arch_bunny(o, t, HAMSHOUT, 1.0, 1.8 + 0.2 * abs(math.sin(t * 20)))
    burst_people(o, t, -100.0, 26, 15, (0, 4.75, zb_end())) if False else None
    town_crowd(o, t, 20, 16, z0=FZ - 1.0, z1=FZ - 6.0, face=VSHOCK, fn=lambda i, x, z: dict(y=sy(z), jump=0.3 * abs(math.sin(t * 9 + i))))
    rayburst(o, (0.0, 5.4, FZ + 0.6), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 4.0, FZ + 6.5), (0.0, 4.6, FZ + 0.3), (0.0, 4.0, FZ + 5.5), (0.0, 4.6, FZ + 0.3), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def barrel_party(o, t, pot=False, shov=False):
    mountain(o, t, broke=1.0)
    r = random.Random(17)
    for i in range(28):
        x = r.uniform(-4.5, 4.5); z = r.uniform(FZ + 1.5, FZ + 8.0)
        if abs(x) < 1.5 and z > FZ + 4.5: continue
        j = 0.3 * abs(math.sin(t * 9 + i)); mini(o, x, z, 500 + i, t, face=GRIN if i % 2 else STAR, arms=1.0, jump=j, yaw=0.15 * math.sin(i))
        barrel(o, T(x, j, z), 1.0)
        if shov and i % 3 == 0:
            u = ((t * 0.8 + i * 0.37) % 1.0); shovel(o, T(x, 2.6 + 3.0 * math.sin(math.pi * u), z) @ RZ(u * 9 + i), 1.0)
    if pot: potato(o, T(0.0, 0, FZ + 5.5) @ S(0.9), t, 1.0)
def s52(t):   # everybody cheered: the whole town in barrels jumps and cheers
    o = []; barrel_party(o, t)
    return o, cam((0.5, 3.0, FZ + 14.0), (0, 1.8, FZ + 3.0), (0.4, 3.2, FZ + 13.0), (0, 2.0, FZ + 3.0), k_(t, L24, W_NO24), fov=52, t=t), DAY, {}
def s53(t):   # no house, no chores!: shovels, brooms, rakes fly up into the air
    o = []; barrel_party(o, t, shov=True)
    body(o, 'granny', 0.0, FZ + 7.0, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3, bounce=0.2 * abs(math.sin(t * 9)))); barrel(o, T(0, 0.2 * abs(math.sin(t * 9)), FZ + 7.0), 1.0)
    return o, close((0.0, FZ + 7.0), 5.2, 4.6, k_(t, W_NO24, W_AND24), t, h=2.1), DAY, {}
def s54(t):   # ...and the potato sang: Papa Frita pops out of a barrel
    o = []; barrel_party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(0, -2.6 * (1 - up) + 0.3, FZ + 6.0) @ S(0.9), t, .5); barrel(o, T(0, 0, FZ + 6.0), 1.5)
    return o, cam((0.2, 2.6, FZ + 12.5), (0, 2.6, FZ + 6.0), (0.2, 2.6, FZ + 11.8), (0, 2.7, FZ + 6.0), k_(t, W_AND24, PAPA), fov=50, t=t), DAY, {}
def s55(t):
    o = []; barrel_party(o, t, pot=True); confetti(o, (0, 4.5, FZ + 5), t - PAPA, n=90, seed=6, spread=7)
    seated(o, 'milo', T(-1.6, 0, FZ + 7.5), t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), nood=STAR, narms=1.0, gold=True)
    return o, cam((0.4, 2.6, FZ + 13.5), (0, 2.0, FZ + 5.0), (0.3, 2.5, FZ + 12.8), (0, 2.0, FZ + 5.0), k_(t, PAPA, PAPA + 1.5), fov=52, t=t), DAY, {}
def s56(t):
    o = []; barrel_party(o, t, pot=True); confetti(o, (0, 4.5, FZ + 5), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 11.0, FZ + 14.0), (0, 1.2, FZ + 4.0), (0, 9.8, FZ + 13.0), (0, 1.4, FZ + 4.0), k_(t, PAPA + 1.5, L26), fov=52, t=t), DAY, {}
# ---------- the backfire: Milo's 300 houses and 300 snowed-in driveways
def snowtown(o, t, n=4, pile=1.0):
    ground(o, T(0, -0.5, 0) @ S(90, 0.5, 90), SNOW, gloss=0.2)
    ground(o, T(0, 0.02, 0) @ S(3.4, 0.05, 80), C('#59606E'))
    for k in range(-n, 2):
        for s in (-1, 1):
            wc, rc = HOUSE_COLS[(k * 3 + (s > 0) * 2) % 6]; house(o, s * 7.3, k * 5.6, C(wc), C(rc), ry=-s * math.pi / 2, w=4.0, h=3.4, d=3.4)
            sph(o, T(s * 4.6, 0, k * 5.6) @ S(1.6, 2.6 * pile, 1.8), SNOW, 0.2)           # a driveway buried in snow
            box(o, T(s * 7.3, 4.6, k * 5.6), 1.2, 0.2, 0.2, GOLD, 0.03, 0.95, 0.1)       # gold 'MILO' plate: it's his now
def s57(t):   # but three hundred houses: Milo on the street, every house has his gold plate, he grins... then looks at the snow
    o = []; snowtown(o, t); milo(o, 0.0, 2.0, t, STAR if t < X('means', L26) else VSHOCK, dict(aR=-2.4, sR=0.3), yaw=0.3, nood=HAM)
    pinkpants(o, T(0.0, 3.0, 2.0) @ RX(math.pi)) if False else None
    return o, cam((0.6, 2.3, 7.4), (0, 2.2, -2.0), (0.5, 2.3, 6.8), (0, 2.3, -2.0), k_(t, L26, W_DRIVE), fov=50, t=t), DAY, {}
def s58(t):   # ...three hundred driveways of snow: overhead, a whole town of mountainous snow piles, tiny Milo in the middle
    o = []; snowtown(o, t, 6, 1.2); milo(o, 0.0, 0.0, t, CRY, dict(aL=-0.4, aR=-0.4), nood=HAMFLAT)
    shovel(o, T(0.6, 0, 0.4) @ RZ(-0.2), 1.0)
    return o, cam((0.5, 9.0, 7.0), (0, 0.5, -5.0), (0.4, 8.4, 6.2), (0, 0.5, -5.0), k_(t, W_DRIVE, N3), fov=54, t=t), dict(DAY, sunc=hexc('#E8EEFF', 2.0)), {}
def s59(t):   # Noodle: "Bro. Start shoveling.": close, Noodle hands Milo a tiny shovel
    o = []; snowtown(o, t, 2); Hd = noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, N3, X('shoveling.', N3) + .4) else HAMFLAT, 'arms': 1.0 if t > W_START else 0.3}, t=t)
    if t > W_START - .1: shovel(o, T(0.34, 1.75, 0.3) @ RZ(-0.3) @ S(0.45), 1.0)
    return o, cam((0.1, 2.3, 2.3), (0, 2.12, 0), (0.05, 2.25, 1.9), (0, 2.12, 0), k_(t, N3 - .1, L28), fov=44, t=t), DAY, {}
def s59b(t):  # ...start shoveling: tighter, the tiny shovel held up
    o, c, e, p = s59(t)
    return o, cam((0.35, 2.15, 1.7), (0.15, 2.0, 0), (0.3, 2.15, 1.5), (0.15, 2.0, 0), k_(t, W_START, L28), fov=44, t=t), e, p
def s57b(t):  # ...means three hundred driveways: close on Milo, the grin drops
    o, c, e, p = s57(t)
    return o, close((0.0, 2.0), 3.8, 3.3, k_(t, X('means', L26), W_DRIVE), t, h=2.1, yaw=0.3), e, p
def s60(t):   # so I shovel, and shovel: Milo shovels like crazy, snow flies, the pile never shrinks, snow keeps falling
    o = []; snowtown(o, t, 2); ph = math.sin(t * 9)
    Hd, M, P = milo(o, -1.5, 0.0, t, WINCE, dict(aL=-1.2 - 0.6 * ph, aR=-1.2 - 0.6 * ph, eL=0.6, eR=0.6, lean=0.35 + 0.15 * ph), yaw=-1.2, nood=HAMFLAT)
    shovel(o, T(-2.3 - 0.3 * ph, 0.1 + 0.3 * max(0, ph), 0.2) @ RZ(0.4 + 0.5 * ph) @ RY(-1.2), 1.4)
    for i in range(10):
        u = ((t * 1.8 + i / 10) % 1); sph(o, T(-2.2 + 2.5 * u, 0.5 + 2.5 * math.sin(math.pi * u), 0.3 * math.sin(i)) @ S(0.15 + 0.1 * (i % 2)), SNOW, 0.2, shadow=False)
    for i in range(30):
        u = ((t * 0.5 + i / 30) % 1); sph(o, T(-5 + 0.35 * i, 6 - 6 * u, -2 + (i % 5)) @ S(0.06), SNOW, 0.2, shadow=False)
    return o, cam((0.6, 2.4, 4.6), (-1.7, 1.8, 0), (0.5, 2.4, 4.2), (-1.7, 1.8, 0), k_(t, L28, W_NEVER), fov=50, t=t), DAY, {}
def s61(t):   # ...and I never win again: close, Milo leans on his shovel, sad, snow on his head, he sighs
    o = []; snowtown(o, t, 2); Hd, M, P = milo(o, 0.0, 0.0, t, CRY, dict(aR=-0.9, eR=1.2, nod=0.2), nood=HAMFLAT)
    sph(o, Hd @ T(0, 0.5, 0) @ S(0.42, 0.2, 0.4), SNOW, 0.2); shovel(o, T(0.75, 0, 0.45), 1.2)
    for i in range(24):
        u = ((t * 0.5 + i / 24) % 1); sph(o, T(-2.5 + 0.22 * i, 4 - 4 * u, -0.5 + (i % 4) * 0.4) @ S(0.05), SNOW, 0.2, shadow=False)
    return o, close((0.0, 0.0), 4.6, 4.0, k_(t, W_NEVER, W_BEC), t, h=2.05), DAY, {}
def s62(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_LOSE - .1, s02), (L2 - .1, s03), (W_WHO - .08, s04), (L3 - .1, s05), (W_NOW3 - .08, s06), (L4 - .1, s07),
        (W_NOW4 - .08, s08), (L5 - .1, s09), (W_NOW5 - .08, s10), (L6 - .1, s11), (W_EVER - .08, s12), (L7 - .1, s13), (W_SNOW - .08, s14),
        (L8 - .1, s15), (W_AND8 - .08, s16), (W_FOR - .08, s17), (L9 - .1, s18), (W_APL - .08, s19), (N1 - .1, s20), (W_YOUR - .08, s21), (W_NO10 - .08, s21b),
        (L11 - .1, s22), (W_SO11 - .08, s23), (HU - .08, s24), (HU2 - .08, s25), (HU3 - .08, s26), (L13 - .1, s27), (W_SHOT - .08, s28),
        (L14 - .1, s29), (W_MY14 - .08, s30), (L15 - .1, s31), (W_WITH - .08, s32), (W_FAST - .08, s33), (L16 - .1, s34), (W_GIANT - .08, s35),
        (L17 - .1, s36), (W_WHOLE17 - .08, s37), (L18 - .1, s38), (W_OVER - .08, s39), (W_FIRST - .08, s40), (HEL - .1, s41),
        (L20 - .1, s42), (W_SO20 - .08, s43), (L21 - .1, s44), (W_ME21 - .08, s45), (L22 - .1, s46), (W_GRAN22 - .08, s47),
        (W_MAIL22 - .06, s48), (W_MINE - .08, s49), (L23 - .1, s50), (PAT - .08, s51), (L24 - .1, s52), (W_NO24 - .08, s53),
        (W_AND24 - .08, s54), (PAPA - .08, s55), (PAPA + 1.5, s56), (L26 - .1, s57), (X('means', L26) - .08, s57b), (W_DRIVE - .08, s58), (N3 - .1, s59), (W_START - .08, s59b),
        (L28 - .1, s60), (W_NEVER - .08, s61), (W_BEC - .1, s62)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['WIN THE RACE', '= LOSE IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['win,'], ['lose', 'everything.'], ['comes', 'last.'], ['bingo'], ['box.'], ['zero', 'cakes.'], ['no', 'pants.'], ['Ever.'],
               ['Snow', 'Mountain.'], ['nobody', 'moves.'], ['For', 'hours.'], ['player'], ['no', 'brakes.'], ['mountain', 'shook.'],
               ['bonked'], ['first!'], ['gone!'], ['face.'], ['Faster!'], ['giant', 'snowball.'], ['whole', 'town.'], ['First!'],
               ['snowball', 'won!'], ['Me.'], ['Three', 'hundred', 'houses,'], ['pants.'], ['Mine!'], ['no', 'chores!'], ['sang.'],
               ['driveways'], ['Start', 'shoveling.'], ['never', 'win'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 43
