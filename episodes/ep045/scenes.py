"""Episode 45 (opening day of the new town arcade; new arcade set: neon purple walls, a row of glowing game cabinets, an air hockey
table, a basketball hoop game with a score tower, and a claw machine with a face; plus the empty main street, a GIANT claw machine
with the whole town inside its glass, and Milo's bedroom): in this town, if you lose a game, the winner takes whatever they want.
Frame 1: Milo's big face in the packed arcade; FIRST_HIT 0.3 s: the puck slides into a kid's goal at the air hockey table behind
him, ZAP, his sneakers and cap fly to the winner.
Montage: your shoes, your house, your dog; Grandma lost at air hockey, now a baby drives her car; the baker lost to the claw machine,
now it runs the bakery (chef hat); the mailman lost at bingo, now a goat is his boss; nobody plays anything, ever.
The new arcade opens, nobody touches a button. Milo (player skin): "I never lose"; Noodle: "Bro. You lost to me yesterday."
Dan rolls in: one game, basketball, the arcade gasps, Milo says yes; Dan dribbles so fast the floor shakes ({huss} at 25.9 s,
inside the story). Dan scores a hundred, Milo one, Dan takes his gold chain; Milo plays the claw machine for it, the claw drops it;
the claw machine wins and takes his shoes, his house and the town, puts the whole town inside its glass ({helly}).
Noodle is tiny, crawls in through the coin slot ("Bro. Watch this."), jumps on the button: the claw grabs the claw machine, it loses
to itself and gives everything back; houses fly home, the chain lands on Milo's neck; the bunny yells for everybody ({patryk});
everybody plays everything, the potato sings ({papa_fritas}). Backfire: Noodle wins one more game ("Bro. I'll take your bed."),
Milo sleeps in the hamster cage, because... -> line 1.
No mayor (ep44 had him); the villain is a one-off object (the claw machine), Noodle saves the day, then it backfires on Milo."""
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
STEEL = C('#C9CED8'); WOOD = C('#B9824A'); DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINK = C('#FF4FD8'); CYAN = C('#3FE0F0')
PURP = C('#8A78E0'); DPURP = C('#4A3C8A'); LIME = C('#7CF25A'); ORANGE = C('#F2A03A'); GOAT = C('#F4F1EA'); DOGC = C('#B9773A')
PRIZE = [C(h) for h in ('#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A7A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['baby'] = dict(CHARS['kid1'], shirt=C('#9FD8FF'), pants=C('#9FD8FF'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='none', face=GRIN, scale=0.55)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15)); DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_WIN = X('winner'); L2 = X('Your'); W_HOUSE = X('house.'); L3 = X('Grandma'); W_HOCK = X('hockey.'); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_NOW5 = X('Now', L5); L6 = X('So'); W_EVER = X('Ever', L6)
L7 = X('Today'); W_NOBODY7 = X('Nobody', L7); L8 = X('Me?'); W_A8 = X('A', L8); N1 = X('Bro.'); W_YOU9 = X('You', N1); W_YEST = X('yesterday.')
L10 = X('Then'); W_ONE = X('One', L10); L11 = X('The', W_ONE); W_I11 = X('I', L11); L12 = X('Dan', W_I11); W_FLOOR = X('floor')
HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1); L13 = X('He', HU3); W_I13 = X('I', L13); W_HE13 = X('He', W_I13 + .1)
W_CHAIN13 = X('chain.', W_HE13); L14 = X('So', W_HE13); L15 = X('The', L14); W_AND15 = X('and', L15); W_DROP15 = X('dropped', L15)
L16 = X('The', W_AND15); W_IT16 = X('It', L16); W_SHOES16 = X('shoes,', W_IT16); W_HOUSE16 = X('house,', W_IT16); W_THEN16 = X('then', W_IT16)
L17 = X('It', W_THEN16); W_DROP17 = X('dropped', L17); HEL = X('What'); L18 = X('But', HEL); W_HE18 = X('He', L18); W_SLOT = X('slot.')
N2 = X('Bro.', L18); L20 = X('He', N2); W_BUTTON = X('button.', L20); W_THE20 = X('The', L20); W_GRAB20 = X('grabbed...', L20); W_THE20b = X('the', W_GRAB20)
L21 = X('It', W_THE20b); W_SO21 = X('So', L21); L22 = X('Houses'); W_MY22 = X('My', L22); W_NECK = X('neck.'); L23 = X('The', W_MY22)
PAT = X('Patryk!'); L24 = X('Everybody', PAT); W_POT = X('potato'); PAPA = X('Papa'); L25 = X('But', PAPA); N3 = X('Bro.', L25)
W_TAKE = X('take', N3); W_BED = X('bed.'); L27 = X('So', N3); W_CAGE = X('cage.'); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
NOCHAIN = [False]
_pt = _cast.player_torso
def _player_torso(o, Tor):
    if not NOCHAIN[0]: return _pt(o, Tor)
    n0 = len(o); _pt(o, Tor); g = tuple(_wd.GOLD)
    o[n0:] = [ob for ob in o[n0:] if tuple(ob.col) != g]
_cast.player_torso = _player_torso
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, chain=True):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    NOCHAIN[0] = not chain; Hd = person(o, 'milo', 'milo', M, P, t); NOCHAIN[0] = False
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who.startswith('mail'): mailcap(o, Hd)
    if who == 'baker': cyl(o, Hd @ T(0, 0.5, 0) @ S(0.3, 0.12, 0.3), PAPER, 0.2); sph(o, Hd @ T(0, 0.72, 0) @ S(0.4, 0.22, 0.4), PAPER, 0.2)
    return Hd, M, P
def mailcap(o, Hd, s=1.0):
    box(o, Hd @ T(0, 0.4 * s, 0), 0.41 * s, 0.09 * s, 0.39 * s, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33 * s, 0.45 * s), 0.36 * s, 0.03 * s, 0.14 * s, C('#1A2440'), 0.03, 0.4)
def coin(o, M, s=1.0): cyl(o, M @ RX(math.pi / 2) @ S(0.13 * s, 0.025 * s, 0.13 * s), GOLD, 0.95, 0.15)
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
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
def shoe(o, M, s=1.0):
    box(o, M @ T(0, 0.09 * s, 0), 0.13 * s, 0.09 * s, 0.24 * s, PAPER, 0.06, 0.5); box(o, M @ T(0, 0.02 * s, 0), 0.14 * s, 0.03 * s, 0.25 * s, RED, 0.02, 0.5)
def shoes_fly(o, p, q, t, t0, dur=0.6, s=1.4, h=1.4):
    u = k_(t, t0, t0 + dur)
    if 0 < u < 1:
        for k in (-1, 1): shoe(o, T(*arc_p((p[0] + 0.2 * k, p[1], p[2]), (q[0] + 0.2 * k, q[1], q[2]), u, h)) @ RX(u * 8 + k) @ RZ(u * 3), s)
def cap(o, M, col=BLUE): sph(o, M @ S(0.42, 0.22, 0.42), col, 0.4); box(o, M @ T(0, -0.06, 0.42), 0.32, 0.03, 0.18, col, 0.03, 0.4)
def chain_ring(o, M): tor(o, M @ RX(math.pi / 2) @ S(0.3), GOLD, 0.95)
def chain_on(o, Hd): tor(o, Hd @ T(0, -0.62, 0.3) @ RX(math.pi / 2 - 0.3) @ S(0.34), GOLD, 0.95)

# ---------- arcade props
def cabinet(o, M, col, t=0.0, scr=1.0, ph=0.0, face=None):
    box(o, M @ T(0, 1.05, 0), 0.55, 1.05, 0.48, col, 0.05, 0.4)
    box(o, M @ T(0, 2.3, 0.08), 0.57, 0.2, 0.44, col, 0.04, 0.4)
    box(o, M @ T(0, 2.3, 0.53), 0.46, 0.14, 0.02, YEL if int(ph) % 2 else CYAN, 0.02, 0.3, 1.4 * scr, shadow=False)
    sc = PRIZE[int(t * 3 + ph) % 8]
    box(o, M @ T(0, 1.62, 0.47) @ RX(-0.18), 0.42, 0.34, 0.02, INK, 0.02, 0.6, shadow=False)
    box(o, M @ T(0, 1.62, 0.5) @ RX(-0.18), 0.36, 0.28, 0.01, sc, 0.02, 0.3, 1.5 * scr, shadow=False)
    box(o, M @ T(0, 1.08, 0.62), 0.52, 0.06, 0.18, INK, 0.03, 0.4)
    cyl(o, M @ T(-0.22, 1.22, 0.62) @ S(0.03, 0.1, 0.03), INK, 0.3); sph(o, M @ T(-0.22, 1.34, 0.62) @ S(0.06), RED, 0.6)
    for i, c in enumerate((RED, YEL, CYAN)): cyl(o, M @ T(0.05 + 0.13 * i, 1.15, 0.62) @ S(0.05, 0.02, 0.05), c, 0.6, 0.5)
def hockey(o, M, puck=None):
    """air hockey table along x (goals at x = +-1.3)"""
    box(o, M @ T(0, 0.85, 0), 1.35, 0.08, 0.65, C('#2CC4C4'), 0.05, 0.7)
    box(o, M @ T(0, 0.94, 0), 1.2, 0.01, 0.55, PAPER, 0.01, 0.8, 0.2, shadow=False)
    box(o, M @ T(0, 0.95, 0), 0.02, 0.005, 0.55, RED, 0.005, 0.3, shadow=False)
    for q in (-1, 1):
        box(o, M @ T(0, 1.0, q * 0.62), 1.35, 0.06, 0.04, PINK, 0.02, 0.4, 0.6); box(o, M @ T(q * 1.32, 1.0, 0), 0.04, 0.06, 0.62, PINK, 0.02, 0.4, 0.6)
        box(o, M @ T(q * 1.33, 0.97, 0), 0.05, 0.04, 0.2, INK, 0.01, 0.3, shadow=False)
        for z in (-0.5, 0.5): box(o, M @ T(q * 1.1, 0.4, z), 0.07, 0.4, 0.07, INK, 0.03, 0.4)
    if puck is not None: cyl(o, M @ T(puck, 0.97, 0) @ S(0.12, 0.025, 0.12), RED, 0.6, 0.3)
def bball_game(o, M, t, sd=0.0, sm=0.0):
    """basketball hoop game facing +z; score towers: Dan (left, red) sd 0..1, Milo (right, cyan) sm 0..1"""
    box(o, M @ T(0, 0.55, 0.4) @ RX(-0.12), 0.85, 0.06, 1.5, C('#2CC4C4'), 0.04, 0.5)
    for q in (-1, 1): box(o, M @ T(q * 0.88, 1.0, 0.2), 0.05, 0.55, 1.6, DPURP, 0.03, 0.4)
    box(o, M @ T(0, 0.55, 1.6), 0.85, 0.55, 0.3, DPURP, 0.04, 0.4)
    box(o, M @ T(0, 2.8, -1.3), 0.95, 0.65, 0.06, PAPER, 0.04, 0.4); box(o, M @ T(0, 2.6, -1.25), 0.3, 0.25, 0.02, RED, 0.01, 0.4, 0.4, shadow=False)
    box(o, M @ T(0, 2.6, -1.22), 0.24, 0.19, 0.02, PAPER, 0.01, 0.4, shadow=False)
    tor(o, M @ T(0, 2.3, -1.0) @ S(0.3, 0.3, 0.3), ORANGE, 0.6)
    cone(o, M @ T(0, 2.05, -1.0) @ RX(math.pi) @ S(0.26, 0.3, 0.26), PAPER, 0.2)
    for q, s, col in ((-1, sd, RED), (1, sm, CYAN)):
        h = 0.08 + 1.9 * s; box(o, M @ T(q * 0.65, 3.55 + h / 2, -1.3), 0.22, h / 2, 0.08, col, 0.04, 0.4, 1.3, shadow=False)
    box(o, M @ T(0, 3.5, -1.3), 0.95, 0.06, 0.1, INK, 0.02, 0.4)
def claw(o, p, grip=0.0, s=1.0, rope=0.0):
    """claw head at p (top of the prongs); grip 0 = open, 1 = closed"""
    if rope > 0: cyl(o, T(p[0], p[1] + rope / 2, p[2]) @ S(0.03 * s, rope / 2, 0.03 * s), STEEL, 0.8)
    sph(o, T(*p) @ S(0.16 * s), STEEL, 0.9)
    for i in range(3):
        a = i * 2.094; M = T(*p) @ RY(a) @ RX(0.9 - 0.75 * grip) @ T(0, -0.25 * s, 0)
        box(o, M, 0.035 * s, 0.25 * s, 0.035 * s, STEEL, 0.02, 0.9)
        box(o, M @ T(0, -0.25 * s, 0) @ RX(-0.9) @ T(0, -0.1 * s, 0), 0.03 * s, 0.11 * s, 0.03 * s, STEEL, 0.02, 0.9)
def clawm(o, M, t, face=SMUG, cx=0.0, cz=0.0, drop=0.0, grip=0.0, prizes=True, hat=False, held=None, body_col=RED, n_prize=26):
    """claw machine, 1.8 wide, ~4.3 tall, glass box from y 1.3 to 3.3; returns (world point of the claw head, matrix)"""
    box(o, M @ T(0, 0.65, 0), 0.9, 0.65, 0.9, body_col, 0.06, 0.5)
    box(o, M @ T(0, 1.32, 0.95), 0.9, 0.05, 0.22, YEL, 0.03, 0.5)
    cyl(o, M @ T(-0.4, 1.4, 1.0) @ S(0.15, 0.06, 0.15), LIME, 0.5, 0.9); cyl(o, M @ T(0.0, 1.45, 1.0) @ S(0.03, 0.12, 0.03), INK, 0.3)
    sph(o, M @ T(0.0, 1.58, 1.0) @ S(0.07), RED, 0.6)
    box(o, M @ T(0.5, 0.85, 0.92), 0.14, 0.2, 0.02, INK, 0.02, 0.4, shadow=False); box(o, M @ T(0.5, 0.88, 0.935), 0.03, 0.1, 0.01, YEL, 0.01, 0.3, 1.2, shadow=False)
    box(o, M @ T(-0.3, 0.45, 0.92), 0.28, 0.15, 0.02, INK, 0.02, 0.4, shadow=False)
    for qx in (-1, 1):
        for qz in (-1, 1): box(o, M @ T(qx * 0.86, 2.3, qz * 0.86), 0.05, 1.0, 0.05, PAPER, 0.02, 0.6)
    box(o, M @ T(0, 2.3, -0.88), 0.86, 1.0, 0.02, C('#BFE6FF'), 0.01, 0.9, 0.12, shadow=False)          # back glass (tinted)
    for y in (1.32, 3.28):
        for q in (-1, 1): box(o, M @ T(0, y, q * 0.86), 0.9, 0.03, 0.03, PAPER, 0.01, 0.5); box(o, M @ T(q * 0.86, y, 0), 0.03, 0.03, 0.9, PAPER, 0.01, 0.5)
    if prizes:
        r = random.Random(5)
        for i in range(n_prize):
            sph(o, M @ T(r.uniform(-0.7, 0.7), 1.45 + 0.12 * (i % 3) + r.uniform(0, 0.1), r.uniform(-0.7, 0.6)) @ S(0.16), PRIZE[i % 8], 0.5)
    box(o, M @ T(0, 3.75, 0), 0.95, 0.45, 0.95, body_col, 0.06, 0.5)
    box(o, M @ T(0, 3.75, 0.96), 0.42, 0.34, 0.06, C('#FFE27A'), 0.06, 0.4, 0.4, face=face)
    for i in range(10): sph(o, M @ T(-0.85 + 0.19 * i, 4.22, 0.95) @ S(0.05), (YEL, PINK)[(i + int(t * 6)) % 2], 0.3, 1.6, shadow=False)
    if hat: cyl(o, M @ T(0, 4.35, 0) @ S(0.5, 0.18, 0.5), PAPER, 0.2); sph(o, M @ T(0, 4.75, 0) @ S(0.7, 0.4, 0.7), PAPER, 0.2)
    box(o, M @ T(cx, 3.22, 0), 0.08, 0.04, 0.85, STEEL, 0.02, 0.8)
    top = pt(M, (cx, 3.18, cz)); hp = pt(M, (cx, 3.0 - 1.4 * drop, cz))
    sm = float(np.linalg.norm(M[:3, 0]))
    claw(o, hp, grip, sm, rope=top[1] - hp[1])
    if held: held(T(hp[0], hp[1] - 0.55 * sm, hp[2]) @ S(sm))
    return hp, sm
def mhouse(o, M, wall, roof):
    box(o, M @ T(0, 0.5, 0), 0.6, 0.5, 0.5, wall, 0.05, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 0.33, 1.18, 0) @ RZ(-q * 0.6), 0.42, 0.06, 0.58, roof, 0.04, 0.4)
    box(o, M @ T(0, 0.3, 0.51), 0.14, 0.3, 0.02, C('#B5462E'), 0.02, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.35, 0.65, 0.51), 0.12, 0.12, 0.02, C('#9FD8FF'), 0.02, 0.9, 0.3, shadow=False)
HC = [(C(w), C(r)) for w, r in (('#FFD27A', '#C0392B'), ('#9FD8FF', '#3B5BA8'), ('#FFB3C7', '#8E2E4C'), ('#B8F0A8', '#2F7A3A'), ('#F2E3C6', '#7A4D2E'), ('#D9C2FF', '#5A3A7A'))]
HOMES = [(s * 7.3, k * 5.6) for k in range(-4, 2) for s in (-1, 1)]
def empty_town(o):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#7DC86A'), checker=2.0); ground(o, T(0, 0.02, 0) @ S(3.4, 0.05, 80), C('#59606E'))
    for k in range(-9, 8): ground(o, T(0, 0.08, k * 3.2) @ S(0.12, 0.01, 0.8), C('#F4F4F4'))
    for s in (-1, 1): ground(o, T(s * 4.2, 0.08, 0) @ S(0.85, 0.1, 80), C('#DDD6C8'))
    for i, (x, z) in enumerate(HOMES): ground(o, T(x, 0.06, z) @ S(2.0, 0.03, 1.7), C('#8E7A5A'))
def town_homes(o, t, lift=0.0, skip=()):
    """the street's houses as big mhouses; lift 0..1 sends them up into the sky (staggered)"""
    for i, (x, z) in enumerate(HOMES):
        if i in skip: continue
        u = cl(lift * 1.6 - 0.05 * i); y = 22.0 * ease(u)
        w, r = HC[i % 6]; s = -1 if x < 0 else 1
        mhouse(o, T(x, y, z) @ RY(-s * math.pi / 2) @ RZ(0.3 * u * math.sin(i)) @ S(3.2), w, r)
        if u > 0.02: cyl(o, T(x, y + 4.5 + 10, z) @ S(0.04, 10, 0.04), STEEL, 0.8)
def goat(o, M, t, face=GRIN, capon=False):
    box(o, M @ T(0, 0.75, 0), 0.32, 0.26, 0.55, GOAT, 0.12, 0.3)
    for qx in (-1, 1):
        for qz in (-1, 1): box(o, M @ T(qx * 0.2, 0.28, qz * 0.38), 0.07, 0.28, 0.07, GOAT, 0.04, 0.3)
    H = M @ T(0, 1.2, 0.55) @ RX(0.1 * math.sin(t * 3)); box(o, H, 0.24, 0.24, 0.22, GOAT, 0.1, 0.3, face=face)
    for q in (-1, 1): cone(o, H @ T(q * 0.12, 0.3, -0.05) @ RX(-0.4) @ S(0.05, 0.2, 0.05), C('#8A8070'), 0.4); box(o, H @ T(q * 0.3, 0.05, -0.02) @ RZ(q * 0.5), 0.12, 0.04, 0.06, GOAT, 0.03, 0.3)
    cone(o, H @ T(0, -0.32, 0.12) @ RX(math.pi) @ S(0.06, 0.14, 0.05), C('#D8D2C4'), 0.3)
    if capon: mailcap(o, H, 0.62)
    box(o, M @ T(0, 0.95, -0.55) @ RX(-0.6), 0.05, 0.12, 0.04, GOAT, 0.03, 0.3)
    return H
def dog(o, M, t):
    box(o, M @ T(0, 0.45, 0), 0.22, 0.18, 0.38, DOGC, 0.1, 0.3)
    for qx in (-1, 1):
        for qz in (-1, 1): box(o, M @ T(qx * 0.13, 0.17, qz * 0.26 + 0.05 * math.sin(t * 20 + qx * qz)), 0.05, 0.17, 0.05, DOGC, 0.03, 0.3)
    H = M @ T(0, 0.78, 0.38); box(o, H, 0.2, 0.18, 0.18, DOGC, 0.08, 0.3, face=GRIN)
    for q in (-1, 1): box(o, H @ T(q * 0.2, 0.05, -0.02) @ RZ(q * 0.3), 0.05, 0.14, 0.08, C('#6B4226'), 0.03, 0.3)
    box(o, M @ T(0, 0.65, -0.42) @ RX(-0.7 + 0.4 * math.sin(t * 25)), 0.04, 0.16, 0.04, DOGC, 0.03, 0.3)
def tictac(o, M, cells, glow=0.0):
    """board on a table top; cells: dict (i,j) -> 'X' / 'O'"""
    box(o, M, 0.75, 0.02, 0.75, PAPER, 0.02, 0.3)
    for q in (-1, 1):
        box(o, M @ T(q * 0.25, 0.03, 0), 0.02, 0.01, 0.72, INK, 0.005, 0.2, shadow=False); box(o, M @ T(0, 0.03, q * 0.25), 0.72, 0.01, 0.02, INK, 0.005, 0.2, shadow=False)
    for (i, j), v in cells.items():
        P = M @ T((i - 1) * 0.5, 0.05, (j - 1) * 0.5)
        if v == 'O': tor(o, P @ S(0.15, 0.15, 0.15), YEL if glow > 0 else BLUE, 0.5, 1.2 * glow)
        else:
            for a in (0.785, -0.785): box(o, P @ RY(a), 0.18, 0.02, 0.035, RED, 0.01, 0.3)
def cage(o, M, t):
    box(o, M @ T(0, 0.08, 0), 1.0, 0.08, 0.8, C('#FF9FC0'), 0.04, 0.4)
    for i in range(14):
        x = -0.95 + 1.9 * i / 13
        for z in (-0.78, 0.78): cyl(o, M @ T(x, 1.4, z) @ S(0.02, 1.3, 0.02), STEEL, 0.9)
    for i in range(10):
        z = -0.78 + 1.56 * i / 9
        for x in (-0.98, 0.98): cyl(o, M @ T(x, 1.4, z) @ S(0.02, 1.3, 0.02), STEEL, 0.9)
    box(o, M @ T(0, 2.72, 0), 1.0, 0.05, 0.8, STEEL, 0.03, 0.8)
    tor(o, M @ T(0.65, 0.75, -0.3) @ RZ(t * 2) @ RX(math.pi / 2) @ S(0.55, 0.55, 0.55), C('#3FE0F0'), 0.5)
    cyl(o, M @ T(-0.7, 0.25, 0.4) @ S(0.2, 0.08, 0.2), C('#8FD0FF'), 0.6)

# ---------- the arcade: camera looks towards -z; cabinets on the back wall at z = -7.4
CAB_X = (-6.0, -4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.5, 6.0)
CLAWP = (3.6, -3.6); BBP = (-3.6, -3.4)
def arcade(o, t, wob=0.0, clawgame=True, bball=True, sd=0.0, sm=0.0, cface=SMUG, chat=False):
    ground(o, T(0, -0.1, 0) @ S(16, 0.1, 16), DPURP, checker=0.9, gloss=0.4)
    box(o, T(0, 3.4, -8.25), 8.0, 3.4, 0.15, PURP, 0.02, 0.1)
    for y, c in ((5.6, PINK), (5.25, CYAN), (0.5, PINK)): box(o, T(0, y, -8.08), 7.8, 0.05, 0.03, c, 0.01, 0.3, 2.2, shadow=False)
    for i in range(5): tor(o, T(-4.0 + 2.0 * i, 6.3, -8.05) @ RX(math.pi / 2) @ S(0.35), (YEL, PINK, CYAN)[i % 3], 0.3, 2.0)
    for q in (-1, 1):
        box(o, T(q * 7.9, 3.4, -1.0), 0.15, 3.4, 7.3, C('#6FB8E8'), 0.02, 0.1, shadow=False)
        box(o, T(q * 7.74, 5.0, -1.0), 0.03, 0.05, 7.2, (PINK, CYAN)[q > 0], 0.01, 0.3, 2.2, shadow=False)
    for i, x in enumerate(CAB_X): cabinet(o, T(x, 0.0, -7.4) @ RZ(0.03 * wob * math.sin(t * 30 + i)), PRIZE[(i * 3) % 8], t, 1.0, i)
    if bball: bball_game(o, T(BBP[0], 0, BBP[1]) @ RZ(0.02 * wob * math.sin(t * 33)), t, sd, sm)
    if clawgame: clawm(o, T(CLAWP[0], 0, CLAWP[1]) @ RY(-0.25) @ RZ(0.02 * wob * math.sin(t * 31)), t, cface, hat=chat)
def ROWS(x0=-5.4, x1=5.4, rows=(0.5, -1.9, -5.6), dx=1.2, seed=1):
    r = random.Random(seed); sp = []
    for j, z in enumerate(rows):
        n = int((x1 - x0) / dx) + 1
        for i in range(n): sp.append((x0 + i * dx + (dx / 2 if j % 2 else 0) + r.uniform(-.2, .2), z + r.uniform(-.15, .15)))
    return [p for p in sp if p[0] <= x1 + 0.3]
def acrowd(o, t, spots, fn=None, face=None, seed=0, keep=None, camz=9.0, camx=0.5):
    for i, (x, z) in enumerate(spots):
        if keep and not keep(x, z): continue
        if abs(x - CLAWP[0]) < 1.4 and abs(z - CLAWP[1]) < 1.6: continue
        if abs(x - BBP[0]) < 1.3 and -5.4 < z < -1.0: continue
        d = dict(face=face if face is not None else [VSHOCK, NEUTRAL, SIDEEYE, SCARED][i % 4], yaw=0.6 * math.atan2(camx - x, camz - z), nod=0.04 * math.sin(t * 2 + i))
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, seed + i, t, **d)
FRONT = lambda x, z: not (abs(x) < 2.9 and z > -0.2)
SP_MAIN = ROWS(rows=(0.5, -1.9, -5.6), seed=1)
def street(o, t): bright_town(o, depth=3, near=1)

# ================= shots
LOS = (-1.3, 1.5); WINP = (1.7, 1.5); HT = (0.2, 1.5)     # shot 1: the loser, the winner, the air hockey table
def s01(t):   # FRAME 1: Milo's big face in the packed arcade; 0.3 s: the puck slides into the loser's goal, his shoes and cap fly to the winner
    o = []; arcade(o, t); hit = t > FIRST_HIT
    acrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 2 else [SIDEEYE, NEUTRAL, SCARED][i % 3]))
    hockey(o, T(HT[0], 0, HT[1]), puck=-1.25 + 1.5 * (1 - k_(t, -0.4, FIRST_HIT)) if t < FIRST_HIT + .2 else None)
    Hl, Ml, Pl = body(o, 'kid1', LOS[0], LOS[1], t, CRY if hit else YELL, dict(aR=-1.3, eR=0.6), yaw=1.2)
    if not hit: cap(o, Hl @ T(0, 0.36, 0))
    Hw, Mw, Pw = body(o, 'kid2', WINP[0], WINP[1], t, STAR if hit else GRIN, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3) if hit else dict(aL=-1.3, eL=0.6), yaw=-1.0)
    if t > FIRST_HIT + .5: cap(o, Hw @ T(0, 0.36, 0))
    shoes_fly(o, (LOS[0], 0.3, LOS[1]), (WINP[0], 2.3, WINP[1] + 0.3), t, FIRST_HIT + .02, 0.55, 1.6, 1.4)
    u = k_(t, FIRST_HIT, FIRST_HIT + .5)
    if 0 < u < 1: cap(o, T(*arc_p(pt(Hl, (0, 0.36, 0)), pt(Hw, (0, 0.36, 0)), u, 1.0)) @ RY(u * 8))
    milo(o, 0.0, 3.9, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.2, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, (WINP[0], 3.0, WINP[1] + 0.4), t, FIRST_HIT + .45, 1.2)
    return o, cam((0.6, 2.45, 8.9), (0.4, 2.7, 0.0), (0.6, 2.45, 8.5), (0.4, 2.7, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the winner takes whatever they want: close on the winner, STAR, wearing both caps and holding the shoes up
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=2), face=VSHOCK)
    Hw, Mw, Pw = body(o, 'kid2', 0.0, 1.0, t, STAR, dict(aL=-2.7, eL=0.3, aR=-2.7, eR=0.3, sL=0.3, sR=0.3)); cap(o, Hw @ T(0, 0.36, 0))
    for q in (-1, 1): shoe(o, Mw @ T(q * 0.75, 3.05, 0.1) @ RX(1.2), 1.5)
    dingfx(o, pt(Hw, (0, 0.6, 0.3)), t, X('want.') + .05, 1.4)
    return o, close((0.0, 1.0), 4.4, 3.8, k_(t, W_WIN - .1, L2), t, h=2.3), ROOM, {}
def s03(t):   # your shoes: low close on a kid's feet, ZAP, the sneakers zip away, socks left
    o = []; arcade(o, t); z0 = X('shoes.') + .05
    Hd, M, P = body(o, 'kid3', 0.0, 1.0, t, VSHOCK if t > z0 else NEUTRAL)
    if t < z0: [shoe(o, M @ T(q * 0.22, 0.0, 0.05), 1.15) for q in (-1, 1)]
    shoes_fly(o, (0.0, 0.1, 1.05), (4.0, 1.5, -1.0), t, z0, 0.4, 1.15, 0.6); poof(o, (0, 0.3, 1.2), t, z0, 0.8)
    return o, cam((0.7, 0.7, 4.0), (0, 0.9, 1.0), (0.6, 0.8, 3.6), (0, 1.1, 1.0), k_(t, L2 - .1, W_HOUSE), fov=50, t=t, shake=0.03 * pulse(t, z0, .3)), ROOM, {}
def s04(t):   # your house. your dog.: on the street a house floats away on a claw, a dog trots off after it
    o = []; empty_town(o); u = k_(t, W_HOUSE - .1, W_HOUSE + .9)
    w, r = HC[0]; mhouse(o, T(-1.5, 9.0 * ease(u), -3.0) @ RZ(0.2 * u) @ S(2.4), w, r)
    claw(o, (-1.5, 4.4 + 9.0 * ease(u), -3.0), 1.0, 2.0, rope=14.0)
    xd = 0.6 + 3.5 * k_(t, X('dog.') - .1, X('dog.') + .7); dog(o, T(xd, 0, 0.8) @ RY(1.57) @ S(1.4), t)
    body(o, 'kid3', -0.6, 1.6, t, CRY, dict(aL=-2.0, aR=-2.0, sL=0.3, sR=0.3))
    return o, cam((0.4, 2.6, 8.6), (0, 2.6, -1.0), (0.4, 2.8, 8.0), (0, 3.0, -1.0), k_(t, W_HOUSE - .1, L3), fov=54, t=t), DAY, {}
def s05(t):   # Grandma lost at air hockey: the baby (standing on the table end) smashes the puck into her goal, ZAP, her car keys fly to him
    o = []; arcade(o, t); g = W_HOCK + .1; hockey(o, T(0, 0, 0.5), puck=(1.0 - 2.25 * k_(t, g - .35, g)) if t < g + .1 else None)
    body(o, 'granny', -1.65, 0.9, t, CRY if t > g else YELL, dict(aR=-1.3, eR=0.6), yaw=1.3)
    Hb, Mb, Pb = body(o, 'baby', 1.65, 0.9, t, STAR if t > g else GRIN, dict(aR=-2.7, sR=0.3) if t > g else dict(aR=-1.4), yaw=-1.3, y=0.45)
    box(o, T(1.65, 0.22, 0.9), 0.35, 0.22, 0.35, C('#FFC21A'), 0.05, 0.4)
    u = k_(t, g + .05, g + .5)
    if 0 < u < 1: P = T(*arc_p((-1.6, 1.4, 0.7), (1.8, 1.7, 0.7), u, 1.0)) @ RZ(u * 9); tor(o, P @ RX(math.pi / 2) @ S(0.1), GOLD, 0.95); box(o, P @ T(0.15, 0, 0), 0.1, 0.03, 0.02, GOLD, 0.01, 0.9)
    dingfx(o, (1.7, 2.3, 0.9), t, g + .5, 1.0)
    return o, cam((0.4, 3.2, 8.6), (0, 1.4, 0.6), (0.35, 3.1, 8.0), (0, 1.4, 0.6), k_(t, L3, W_NOW3), fov=52, t=t, shake=0.03 * pulse(t, g, .3)), ROOM, {'flash': .08 * pulse(t, g, .1)}
def s06(t):   # now a baby drives her car: on the street the baby zooms by in Grandma's purple car, Grandma runs after it
    o = []; street(o, t); x = -2.5 + 5.0 * k_(t, W_NOW3 - .1, L4)
    car(o, T(x, 0, 0.4), C('#B45CFF')); body(o, 'baby', x - 0.15, 0.4, t, STAR, dict(aR=-2.6, sR=0.3), yaw=1.57, y=0.55)
    body(o, 'granny', x - 3.0, 1.0, t, CRY, dict(walk(t, 11, 0.6), aL=-2.6, aR=-2.6), yaw=1.57)
    return o, cam((0.6, 2.2, 7.4), (0, 1.4, 0.3), (0.5, 2.2, 6.8), (0, 1.4, 0.3), k_(t, W_NOW3, L4), fov=52, t=t), DAY, {}
def s07(t):   # the baker lost to the claw machine: the claw drops his bread, the machine's face grins
    o = []; arcade(o, t, clawgame=False); g = X('machine.', L4)
    u = k_(t, L4, g - .1)
    held = (lambda P: sph(o, P @ S(0.42, 0.22, 0.22), C('#C98A4A'), 0.4)) if t < g else None
    clawm(o, T(0, 0, -0.6), t, GRIN if t > g else SMUG, drop=0.25 * (1 - u), grip=1.0, held=held, prizes=True)
    if t > g: sph(o, T(0.0, max(1.6, 2.6 - 6 * (t - g)), -0.6) @ S(0.42, 0.22, 0.22), C('#C98A4A'), 0.4)
    body(o, 'baker', 1.7, 0.9, t, CRY if t > g else WINCE, dict(aL=-1.3, eL=0.6, aR=-1.3, eR=0.6), yaw=-0.6)
    return o, cam((0.8, 3.0, 7.0), (0.3, 2.6, -0.3), (0.7, 3.0, 6.4), (0.3, 2.6, -0.3), k_(t, L4, W_NOW4), fov=50, t=t), ROOM, {}
def bakery(o, t):
    street(o, t); box(o, T(0, 0.55, 0.9), 1.9, 0.55, 0.45, C('#FF9FC0'), 0.06, 0.4); box(o, T(0, 1.12, 0.9), 2.0, 0.04, 0.5, PAPER, 0.02, 0.4)
    box(o, T(0, 2.4, -1.6), 2.8, 2.4, 0.15, C('#FFE3C6'), 0.03, 0.2)
    for i in range(5): sph(o, T(-1.6 + 0.8 * i, 4.2, -1.4) @ S(0.32, 0.18, 0.18), C('#C98A4A'), 0.4)
def s08(t):   # now it runs the bakery: the claw machine in a chef hat behind the counter hands out bread, the baker sweeps
    o = []; bakery(o, t); hb = t > W_NOW4 + .35
    clawm(o, T(0, 0, -0.6), t, SMUG, drop=0.35 + 0.15 * math.sin(t * 6), grip=1.0, hat=True, prizes=False, body_col=C('#E23B3B'),
          held=lambda P: sph(o, P @ S(0.42, 0.22, 0.22), C('#C98A4A'), 0.4))
    body(o, 'baker', -2.0, 1.9, t, SAD, dict(aL=-0.8, aR=-0.8, eL=0.4, eR=0.4, lean=0.3), yaw=0.4)
    box(o, T(-1.6, 0.6, 2.3) @ RZ(0.4 + 0.2 * math.sin(t * 8)), 0.03, 0.6, 0.03, WOOD, 0.02, 0.3)
    dingfx(o, (0.0, 4.9, 0.6), t, X('runs') - .05, 1.4)
    return o, cam((0.5, 3.2, 8.4), (0, 2.6, 0.0), (0.45, 3.2, 7.8), (0, 2.7, 0.0), k_(t, W_NOW4, L5), fov=52, t=t), DAY, {}
def s09(t):   # the mailman lost at bingo: a bingo table, the goat jumps up and yells BINGO, the mailman cries
    o = []; street(o, t); g = X('bingo.') + .05
    box(o, T(0, 0.9, 0), 1.3, 0.05, 0.6, WOOD, 0.03, 0.4)
    for q in (-1, 1): box(o, T(q * 1.1, 0.45, 0), 0.06, 0.45, 0.5, DWOOD, 0.02, 0.4)
    for q in (-1, 1): box(o, T(q * 0.6, 0.97, 0.15) @ RX(-0.2), 0.3, 0.02, 0.22, PAPER, 0.01, 0.3)
    body(o, 'mail', -1.2, 0.9, t, CRY if t > g else WINCE, dict(aL=-1.4, eL=0.5, aR=-1.4, eR=0.5), yaw=0.5)
    goat(o, T(1.2, 0.3 * pulse(t, g, .5), 0.9) @ RY(-0.5) @ S(1.3), t, YELL if t > g else SMUG)
    dingfx(o, (1.4, 2.8, 1.1), t, g, 1.2)
    return o, cam((0.4, 2.6, 6.2), (0, 1.5, 0.3), (0.35, 2.5, 5.6), (0, 1.5, 0.3), k_(t, L5, W_NOW5), fov=50, t=t, shake=0.03 * pulse(t, g, .3)), DAY, {}
def s10(t):   # now a goat is his boss: the goat in the mail cap rides on the mailman's back and points, the mailman carries the bag
    o = []; street(o, t); z = -0.4 + 0.6 * k_(t, W_NOW5, L6)
    Hd, M, P = body(o, 'mail', 0.0, z, t, SAD, dict(walk(t, 7, 0.3), lean=0.35))
    goat(o, M @ T(0, 1.95, -0.1) @ S(0.9), t, SMUG, capon=True)
    box(o, M @ T(0.55, 1.0, 0.0) @ RZ(0.2), 0.12, 0.3, 0.32, C('#8B5A2B'), 0.05, 0.3)
    dingfx(o, pt(M, (0, 3.6, 0.6)), t, X('boss.') - .05, 1.0)
    return o, cam((0.5, 2.8, z + 5.6), (0, 2.4, z), (0.45, 2.8, z + 5.0), (0, 2.5, z), k_(t, W_NOW5, L6), fov=50, t=t), DAY, {}
def s11(t):   # so nobody plays anything: a park full of games, a ball, a board game, a jump rope; the crowd stands still, hands down
    o = []; street(o, t)
    crowd(o, grid(6, 3, 1.5, 1.5, 0.0, 0.8, seed=11), t, fn=lambda i, x, z: dict(face=[SIDEEYE, SAD, NEUTRAL][i % 3], arms=0.0), yaw=0.0)
    ballp(o, (-0.5, 0.27, 2.8), 0.32); box(o, T(1.2, 0.05, 2.8), 0.45, 0.04, 0.45, C('#E8453C'), 0.02, 0.3, checker=4.0)
    return o, cam((0.5, 3.0, 8.4), (0, 1.5, -0.5), (0.4, 2.9, 7.6), (0, 1.5, -0.5), k_(t, L6, W_EVER), fov=52, t=t), DAY, {}
def s12(t):   # Ever.: close, a kid reaches for the ball... and pulls his hand back, gulp
    o = []; street(o, t); u = k_(t, W_EVER - .2, W_EVER + .25)
    body(o, 'kid3', 0.0, 0.0, t, WINCE if u < 1 else SAD, dict(aR=-1.3 * (1 - u) - 0.2, eR=0.3, lean=0.25 * (1 - u)))
    ballp(o, (0.45, 0.32, 0.9), 0.32)
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, W_EVER - .1, L7), t, h=1.9), DAY, {}
def s13(t):   # today the new arcade opened: wide over the glowing arcade, full of people standing frozen
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(1.6, 0.5, -1.9, -5.6), seed=13), fn=lambda i, x, z: dict(arms=0.0), seed=200)
    confetti(o, (0, 6.0, -2.0), t - L7, n=60, seed=3, spread=7)
    return o, cam((0.6, 4.6, 9.6), (0, 2.0, -3.0), (0.5, 4.2, 8.8), (0, 2.0, -3.0), k_(t, L7, W_NOBODY7), fov=56, t=t), ROOM, {}
def s14(t):   # nobody touches a button: close on a big glowing button, three kids stare at it, scared
    o = []; arcade(o, t, bball=False, clawgame=False)
    cabinet(o, T(0, 0, -0.4) @ S(1.4), PINK, t, 1.4)
    for i, x in enumerate((-1.3, 1.3)): body(o, ('kid1', 'kid2')[i], x, 1.0, t, SCARED, dict(aL=-0.2, aR=-0.2), yaw=-0.5 * x)
    rayburst(o, (0.2, 1.9, 0.6), t, W_NOBODY7 + .2, LIME, 0.8, 0.5)
    return o, cam((0.4, 2.7, 5.2), (0, 1.9, 0), (0.35, 2.6, 4.6), (0, 1.9, 0), k_(t, W_NOBODY7 - .1, L8), fov=50, t=t), ROOM, {}
def s15(t):   # me? I never lose: low angle, Milo leans on a cabinet, cool
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=15), face=SIDEEYE)
    cabinet(o, T(-1.0, 0, 1.2) @ RY(0.4), BLUE, t, 1.0, 3)
    milo(o, 0.0, 1.9, t, SMUG, dict(aL=-0.4, aR=-2.6, eR=2.0, sR=0.5, lean=-0.12), yaw=0.15, nood=HAM)
    return o, cam((0.7, 0.8, 6.4), (0.0, 2.2, 1.9), (0.6, 0.9, 5.8), (0.0, 2.25, 1.9), k_(t, L8, W_A8), fov=50, t=t), ROOM, {}
def s16(t):   # a player always wins: close, finger guns, the crowd behind
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=16), face=SIDEEYE)
    milo(o, 0.0, 1.9, t, SMUG if math.sin(t * 3) > -0.6 else GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2), nood=HAM)
    return o, close((0.0, 1.9), 3.5, 3.0, k_(t, W_A8, N1), t, h=2.2), ROOM, {}
def s17(t):   # Noodle: "Bro."
    o = []; arcade(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s18(t):   # ...you lost to me yesterday: close on Milo, Noodle on his shoulder talks, Milo side-eye
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=18), face=GRIN)
    milo(o, 0.0, 1.9, t, SIDEEYE, dict(tilt=0.05), nood=HAMSHOUT if talking(t, W_YOU9, W_YEST + .4) else HAM, narms=1.2, nscale=0.78)
    return o, close((0.0, 1.9), 3.0, 2.5, k_(t, W_YOU9 - .1, W_YEST), t, h=2.3), ROOM, {}
def s19(t):   # yesterday: on Milo's table a tic-tac-toe board, Noodle's three O's light up in a row, Milo blushes
    o = []; arcade(o, t, bball=False); box(o, T(0, 0.9, 0.6), 1.0, 0.05, 1.0, WOOD, 0.03, 0.4)
    for q in (-1, 1): box(o, T(q * 0.8, 0.45, 0.6), 0.06, 0.45, 0.8, DWOOD, 0.02, 0.4)
    g = k_(t, W_YEST, W_YEST + .4)
    tictac(o, T(0, 0.97, 0.6), {(0, 0): 'O', (1, 1): 'O', (2, 2): 'O', (2, 0): 'X', (0, 2): 'X'}, glow=g)
    if g > 0: box(o, T(0, 1.05, 0.6) @ RY(0.785), 0.95 * g, 0.02, 0.04, YEL, 0.01, 0.3, 2.0, shadow=False)
    milo(o, -0.4, -0.6, t, BLUSH, dict(aL=-0.6, aR=-0.6), yaw=0.2, nood=None)
    noodle(o, T(0.75, 0.97, 1.1) @ S(0.7), {'face': STAR if g > 0 else HAM, 'arms': 1.0}, t=t)
    return o, cam((0.3, 3.6, 4.8), (0, 1.2, 0.3), (0.3, 3.4, 4.3), (0, 1.2, 0.3), k_(t, W_YEST - .1, L10), fov=52, t=t), ROOM, {}
def s20(t):   # then Dan rolled in: low angle, Dan rolls in on skates, spinning the ball, the crowd parts
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=20), face=VSHOCK)
    z = -1.0 + 2.6 * k_(t, L10, W_ONE + .2); Hd, M, P = body(o, 'dan', 0.0, z, t, SMUG, dict(aR=-2.9, eR=0.4, sR=0.2, lean=-0.1))
    ballp(o, pt(M, (0.62, 3.25, 0.1))); [box(o, M @ T(q * 0.22, 0.03, 0.0), 0.12, 0.03, 0.26, LIME, 0.03, 0.5, 0.5) for q in (-1, 1)]
    return o, cam((0.6, 0.6, z + 6.0), (0.2, 2.4, z), (0.5, 0.7, z + 5.4), (0.2, 2.5, z), k_(t, L10, W_ONE), fov=52, t=t), ROOM, {}
def s21(t):   # one game. basketball.: close, Dan points straight at the camera, ball spinning on his other finger
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=21), face=VSHOCK)
    Hd, M, P = body(o, 'dan', 0.0, 1.6, t, SMUG if t < X('Basketball.') else GRIN, dict(aR=-1.55, eR=0.0, sR=0.0, aL=-2.9, eL=0.3))
    ballp(o, pt(M, (-0.62, 3.25, 0.1)))
    dingfx(o, pt(Hd, (0, 0.6, 0.3)), t, X('Basketball.'), 1.2, BALL)
    return o, close((0.0, 1.6), 4.6, 4.0, k_(t, W_ONE - .1, L11), t, h=2.3), ROOM, {}
def s22(t):   # the whole arcade gasped: wide, everybody leans back, mouths open
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(1.6, 0.5, -1.9, -5.6), seed=22), fn=lambda i, x, z: dict(face=VSHOCK, lean=-0.25 * k_(t, X('gasped.') - .1, X('gasped.') + .2), arms=0.6))
    return o, cam((0.5, 3.4, 10.0), (0, 1.9, -1.0), (0.4, 3.2, 9.4), (0, 1.9, -1.0), k_(t, L11, W_I11), fov=56, t=t, shake=0.02 * pulse(t, X('gasped.'), .3)), ROOM, {}
def s23(t):   # I said yes.: close, Milo slides his shades down, smug nod
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=23), face=VSHOCK)
    milo(o, 0.0, 1.9, t, SMUG, dict(nod=0.15 * pulse(t, X('yes.') + .05, .3), aR=-1.5, eR=0.3, sR=0.2), nood=SCARED, narms=1.0)
    return o, close((0.0, 1.9), 3.0, 2.6, k_(t, W_I11 - .1, L12), t, h=2.25), ROOM, {}
BBM = T(BBP[0], 0, BBP[1])
def s24(t):   # Dan dribbled so fast: at the hoop game, Dan dribbles in a blur, the ball is everywhere
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(0.5,), seed=24), face=VSHOCK)
    Hd, M, P = body(o, 'dan', BBP[0], BBP[1] + 2.6, t, GRIN, {'aR': -0.6 - 0.6 * math.sin(t * 30), 'aL': -0.6 + 0.6 * math.sin(t * 30)}, yaw=0.2)
    for k in range(3): ballp(o, (BBP[0] + 0.6 + 0.15 * k, drib(t + 0.07 * k, 0.16), BBP[1] + 3.1))
    return o, cam((BBP[0] + 1.6, 2.0, BBP[1] + 7.2), (BBP[0], 1.6, BBP[1] + 2.3), (BBP[0] + 1.4, 2.0, BBP[1] + 6.6), (BBP[0], 1.6, BBP[1] + 2.3), k_(t, L12, W_FLOOR), fov=50, t=t, shake=0.03), ROOM, {}
def s25(t):   # ...the floor started shaking: low wide, every cabinet wobbles, the floor tiles jump
    o = []; arcade(o, t, wob=1.0); acrowd(o, t, ROWS(rows=(0.5, -1.9), seed=25), fn=lambda i, x, z: dict(face=SCARED, jump=0.12 * abs(math.sin(t * 20 + i))))
    body(o, 'dan', BBP[0], BBP[1] + 2.6, t, GRIN, {'aR': -0.6 - 0.6 * math.sin(t * 30)}, yaw=0.3); ballp(o, (BBP[0] + 0.6, drib(t, 0.16), BBP[1] + 3.1))
    return o, cam((0.6, 0.8, 9.0), (0, 2.0, -2.0), (0.5, 0.9, 8.4), (0, 2.1, -2.0), k_(t, W_FLOOR, HU), fov=56, t=t, shake=0.08), ROOM, {}
def huss_room(o, t, per=0.45, sd=0.0):
    arcade(o, t, wob=1.0, sd=sd)
    acrowd(o, t, SP_MAIN, keep=FRONT, fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, nod=0.2 * math.sin(t * math.pi / per + i), jump=0.18 * abs(math.sin(t * math.pi / per + i))))
def s26(t):   # HUSS 1: low angle, Dan dribbles on the beat at the hoop game, the crowd bobs
    o = []; per = 0.45; huss_room(o, t, per, 0.3)
    body(o, 'dan', BBP[0], BBP[1] + 2.6, t, GRIN if (t / per) % 2 < 1 else SMUG, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'aL': -0.6 + 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per))}, yaw=0.2)
    ballp(o, (BBP[0] + 0.75, drib(t, per), BBP[1] + 3.1))
    return o, cam((BBP[0] - 0.8, 0.6, BBP[1] + 7.4), (BBP[0] + 0.1, 2.2, BBP[1] + 2.6), (BBP[0] + 0.4, 0.7, BBP[1] + 6.8), (BBP[0] + 0.1, 2.3, BBP[1] + 2.6), k_(t, HU, HU2), fov=52, t=t), ROOM, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s27(t):   # HUSS 2: overhead, the whole arcade bobs, balls swish into the hoop over and over, Dan's score tower climbs
    o = []; huss_room(o, t, sd=0.3 + 0.4 * k_(t, HU2, HU3))
    for k in range(3):
        u = ((t - HU2) * 1.6 + k / 3) % 1.0; ballp(o, arc_p((BBP[0], 1.6, BBP[1] + 2.4), (BBP[0], 2.3, BBP[1] - 1.0), u, 1.5))
    return o, cam((1.5, 7.0, 6.0), (-1.0, 0.8, -2.4), (1.3, 6.8, 5.3), (-1.0, 0.8, -2.4), k_(t, HU2, HU3), fov=56, t=t), ROOM, {}
def s28(t):   # HUSS 3: Milo bobs his head, cool, Noodle bounces
    o = []; huss_room(o, t, sd=0.7); per = 0.45
    milo(o, 0.0, 2.2, t, SMUG, dict(nod=0.15 * math.sin(t * 2 * math.pi / per), aR=-2.4, eR=1.9, sR=-0.2, aL=-1.4, eL=0.3), nood=HAMSHOUT, narms=1.0)
    return o, close((0.0, 2.2), 4.6, 4.0, k_(t, HU3, L13), t, h=2.2), ROOM, {}
def s29(t):   # he scored a hundred: Dan's red score tower shoots up, lights flash, Dan STAR
    o = []; arcade(o, t, sd=0.7 + 0.3 * k_(t, L13, X('hundred.')), sm=0.0); acrowd(o, t, ROWS(rows=(0.5,), seed=29), face=VSHOCK)
    body(o, 'dan', BBP[0] - 0.6, BBP[1] + 2.6, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), yaw=0.3)
    rayburst(o, (BBP[0] - 0.65, 5.6, BBP[1] - 1.1), t, X('hundred.'), RED, 1.6, 0.5)
    return o, cam((BBP[0] + 1.2, 3.2, BBP[1] + 7.6), (BBP[0], 3.2, BBP[1]), (BBP[0] + 1.0, 3.4, BBP[1] + 7.0), (BBP[0], 3.5, BBP[1]), k_(t, L13, W_I13), fov=54, t=t), ROOM, {}
def s30(t):   # I scored one: Milo throws, the ball bonks off the rim and hits his face, his cyan tower barely moves
    o = []; arcade(o, t, sd=1.0, sm=0.03); u = k_(t, W_I13 - .05, W_I13 + .35); b = k_(t, W_I13 + .35, W_I13 + .6)
    Hd, M, P = milo(o, BBP[0] + 0.4, BBP[1] + 2.7, t, VSHOCK if b > 0 else SMUG, dict(aR=-2.6 * (1 - u) - 0.5, aL=-1.0), yaw=0.2, nood=VSHOCK)
    p = arc_p((BBP[0] + 0.8, 2.0, BBP[1] + 2.5), (BBP[0] + 0.25, 2.4, BBP[1] - 1.0), u, 1.2) if b == 0 else arc_p((BBP[0] + 0.25, 2.4, BBP[1] - 1.0), pt(Hd, (0, 0, 0.45)), b, 0.6)
    ballp(o, p); dingfx(o, pt(Hd, (0, 0.2, 0.5)), t, W_I13 + .6, 0.9, RED)
    return o, cam((BBP[0] + 1.6, 2.6, BBP[1] + 7.0), (BBP[0] + 0.3, 2.3, BBP[1] + 1.0), (BBP[0] + 1.4, 2.6, BBP[1] + 6.4), (BBP[0] + 0.3, 2.3, BBP[1] + 1.2), k_(t, W_I13, W_HE13), fov=52, t=t, shake=0.04 * pulse(t, W_I13 + .6, .3)), ROOM, {}
def s31(t):   # he took my gold chain: ZAP, the chain flies off Milo's neck onto Dan, Dan STAR
    o = []; arcade(o, t, sd=1.0, sm=0.03); acrowd(o, t, ROWS(rows=(-1.9,), seed=31), face=VSHOCK); g = W_CHAIN13 - .2
    Hd, M, P = body(o, 'dan', 1.0, 0.9, t, STAR if t > g + .4 else SMUG, dict(aR=-1.8, eR=0.5), yaw=-0.4)
    Hm, Mm, Pm = milo(o, -1.3, 2.2, t, VSHOCK if t > g else SMUG, dict(aL=-0.6, aR=-0.6), yaw=0.5, nood=VSHOCK, chain=t < g)
    u = k_(t, g, g + .45)
    if 0 < u < 1: chain_ring(o, T(*arc_p(pt(Hm, (0, -0.6, 0.3)), pt(Hd, (0, -0.65, 0.4)), u, 1.2)) @ RX(u * 6))
    if u >= 1: chain_on(o, Hd); rayburst(o, pt(Hd, (0, -0.7, 0.6)), t, g + .45, GOLD, 1.1, 0.35)
    return o, cam((0.0, 2.6, 9.6), (-0.1, 2.4, 1.2), (0.0, 2.6, 8.8), (-0.1, 2.4, 1.2), k_(t, W_HE13, L14), fov=52, t=t), ROOM, {}
CLM = T(0, 0, -0.6)
def chain_prize(P): chain_ring(o_cur[0], P @ T(0, 0.2, 0))
o_cur = [None]
def s32(t):   # so I played the claw machine for it: Milo drops a coin in, the chain sits on top of the prize pile
    o = []; o_cur[0] = o; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-5.6,), seed=32), face=VSHOCK)
    clawm(o, CLM, t, SMUG)
    chain_ring(o, T(0.1, 1.95, -0.4) @ RX(-1.2))
    milo(o, 1.5, 1.0, t, SMUG, dict(aL=-1.4, eL=0.4), yaw=-0.7, nood=HAM)
    u = k_(t, X('played') - .1, X('played') + .3)
    if u < 1: coin(o, T(1.1 - 0.5 * u, 1.1 - 0.2 * u, 0.6 - 0.2 * u) @ RY(1.57), 1.0)
    dingfx(o, (0.5, 0.9, 0.5), t, X('played') + .3, 0.6)
    return o, cam((1.0, 2.8, 7.4), (0.3, 2.3, -0.2), (0.9, 2.8, 6.8), (0.3, 2.3, -0.2), k_(t, L14, L15), fov=50, t=t), ROOM, {}
def s33(t):   # the claw grabbed my chain...: close inside the glass, the claw drops, grips the chain, lifts it
    o = []; arcade(o, t, clawgame=False); g = X('grabbed', L15) + .1
    d = k_(t, L15 - .1, g) * (1 - 0.8 * k_(t, g + .2, W_AND15)); gr = k_(t, g - .05, g + .15)
    clawm(o, CLM, t, SMUG, drop=0.85 * d, grip=gr, held=(lambda P: chain_ring(o, P @ T(0, 0.2, 0))) if gr > 0.5 else None)
    if gr <= 0.5: chain_ring(o, T(0.0, 1.95, -0.6) @ RX(-1.2))
    return o, cam((0.2, 2.6, 3.2), (0, 2.3, -0.6), (0.2, 2.6, 2.8), (0, 2.4, -0.6), k_(t, L15, W_AND15), fov=48, t=t), ROOM, {}
def s34(t):   # ...and dropped it: the claw opens, the chain falls, the machine's face laughs
    o = []; arcade(o, t, clawgame=False); g = W_DROP15 + .1
    clawm(o, CLM, t, GRIN if t > g else SMUG, drop=0.17, grip=1.0 - k_(t, g - .1, g + .05), held=(lambda P: chain_ring(o, P @ T(0, 0.2, 0))) if t < g else None)
    if t >= g: chain_ring(o, T(0.0, max(1.95, 2.6 - 7 * (t - g)), -0.6) @ RX(-1.2 + 3 * (t - g)))
    milo(o, 1.6, 1.4, t, VSHOCK if t > g else SMUG, dict(aL=-2.6, aR=-2.6), yaw=-0.7, nood=VSHOCK)
    return o, cam((0.8, 2.9, 6.6), (0.3, 2.6, -0.2), (0.7, 3.0, 6.0), (0.3, 2.7, -0.2), k_(t, W_AND15, L16), fov=50, t=t), ROOM, {}
def s35(t):   # the claw machine won: low angle, the machine flashes, STAR face, lights blink
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-5.6,), seed=35), face=SCARED)
    clawm(o, CLM @ T(0, 0.15 * abs(math.sin(t * 12)), 0), t, STAR, drop=0.1)
    rayburst(o, (0, 3.8, 0.6), t, X('won.', L16), YEL, 2.4, 0.5)
    return o, cam((0.5, 0.7, 6.6), (0, 3.0, -0.6), (0.4, 0.8, 6.0), (0, 3.1, -0.6), k_(t, L16, W_IT16), fov=54, t=t, shake=0.04), ROOM, {'flash': .15 * pulse(t, X('won.', L16), .15)}
def s36(t):   # it took my shoes, my house: ZAP, Milo's sneakers fly off into the machine's coin slot, Milo in socks
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-5.6,), seed=36), face=SCARED)
    clawm(o, CLM, t, GRIN, drop=0.1); g = W_SHOES16
    milo(o, 1.7, 1.6, t, VSHOCK if t > g else SMUG, dict(aL=-2.6, aR=-2.6) if t > g else None, yaw=-0.6, nood=VSHOCK)
    shoes_fly(o, (1.7, 0.1, 1.7), (0.0, 3.0, -0.4), t, g, 0.5, 1.2, 1.4); poof(o, (1.7, 0.3, 1.8), t, g, 0.8)
    w, r = HC[1]; u = k_(t, W_HOUSE16 - .05, W_HOUSE16 + .5)
    if 0 < u < 1: mhouse(o, T(*arc_p((4.5, 0.5, 1.0), (0.0, 3.0, -0.4), u, 2.5)) @ RY(u * 6) @ S(0.5 * (1 - 0.6 * u)), w, r)
    return o, cam((0.9, 2.8, 7.4), (0.6, 2.2, 0.0), (0.8, 2.8, 6.8), (0.6, 2.2, 0.0), k_(t, W_IT16, W_THEN16), fov=52, t=t), ROOM, {}
def s37(t):   # then the town: outside, every house on the street lifts off into the sky on a claw rope
    o = []; empty_town(o); town_homes(o, t, k_(t, W_THEN16 - .1, L17 + .1))
    crowd(o, grid(4, 2, 1.6, 1.4, 0.0, 3.2, seed=37), t, face=VSHOCK, arms=1.0)
    return o, cam((0.5, 2.0, 12.0), (0, 6.0, -6.0), (0.4, 2.0, 11.4), (0, 8.0, -6.0), k_(t, W_THEN16, L17), fov=58, t=t), DAY, {}
GM = T(0, 0, -14.0) @ S(4.6)
def s38(t):   # it picked up the town and dropped it in the glass: a GIANT claw machine on the empty main street, the whole town inside
    o = []; empty_town(o); g = W_DROP17 + .05
    hp, sm = clawm(o, GM, t, GRIN, drop=0.55 * k_(t, L17, g) * (1 - k_(t, g + .2, HEL)), grip=1.0 - k_(t, g, g + .15), prizes=False,
                   held=(lambda P: mhouse(o, P @ T(0, -0.35, 0) @ S(0.38), *HC[2])) if t < g else None)
    r = random.Random(4)
    for i in range(10):
        lx, lz = (-0.6 + 0.4 * (i % 4), -0.5 + 0.45 * (i // 4)); mhouse(o, GM @ T(lx, 1.33, lz) @ RY(r.uniform(-0.4, 0.4)) @ S(0.5), *HC[i % 6])
    if t >= g: mhouse(o, GM @ T(0.1, max(1.33, 2.5 - 8 * (t - g)), 0.5) @ S(0.5), *HC[2])
    for i in range(12): mini(o, -2.6 + 0.48 * i, -14.0 + 3.2 + 0.3 * (i % 2), 400 + i, t, face=VSHOCK, arms=1.0, y=6.1, jump=0.2 * abs(math.sin(t * 9 + i)))
    return o, cam((0.6, 5.0, 8.0), (0, 8.5, -14.0), (0.5, 4.6, 6.8), (0, 9.0, -14.0), k_(t, L17, HEL), fov=60, t=t, shake=0.05 * pulse(t, g + .2, .4)), DAY, {}
def s39(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; arcade(o, t); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L18), fov=44, t=t, sway=0), ROOM, HELLY
def s40(t):   # but Noodle is tiny: next to the claw machine's coin slot Noodle looks up, the slot is just his size
    o = []; arcade(o, t, clawgame=False); clawm(o, CLM, t, SMUG, prizes=True)
    noodle(o, T(0.25, 0.0, 0.62) @ S(0.55), {'face': SMUG, 'arms': 0.3}, t=t)
    return o, cam((0.5, 1.0, 2.9), (0.4, 0.75, 0.3), (0.45, 0.95, 2.5), (0.4, 0.75, 0.3), k_(t, L18 - .1, W_HE18), fov=48, t=t), ROOM, {}
def s41(t):   # he crawled in through the coin slot: Noodle squeezes in, butt and feet wiggle, pop
    o = []; arcade(o, t, clawgame=False); clawm(o, CLM, t, VSHOCK if t > W_SLOT else SMUG, prizes=True)
    u = k_(t, W_HE18, W_SLOT + .1)
    noodle(o, T(0.5, 0.62, 0.32 + 0.6 * (1 - u)) @ RX(-1.4) @ RZ(0.3 * math.sin(t * 25)) @ S(0.5 * (1 - 0.6 * u)), {'face': WINCE, 'arms': 1.0}, t=t)
    poof(o, (0.5, 0.88, 0.95), t, W_SLOT + .1, 0.4)
    return o, cam((0.7, 1.1, 2.6), (0.5, 0.85, 0.3), (0.65, 1.05, 2.2), (0.5, 0.85, 0.3), k_(t, W_HE18, N2), fov=46, t=t), ROOM, {}
def s42(t):   # Noodle inside the glass among the prize balls: "Bro. Watch this."
    o = []; arcade(o, t)
    r = random.Random(7)
    for i in range(16): sph(o, T(r.uniform(-1.6, 1.6), r.uniform(0.6, 1.6), r.uniform(-2.0, -0.4)) @ S(0.3), PRIZE[i % 8], 0.5)
    return ncu(o, t, N2, X('this.', N2) + .4, ROOM, flat=True)
def s43(t):   # he jumped on the button: inside, Noodle bounces onto the big lime button, BOOP
    o = []; arcade(o, t, clawgame=False); g = W_BUTTON
    cyl(o, T(0, 1.0 - 0.06 * pulse(t, g, .25), 0) @ S(0.6, 0.15, 0.6), LIME, 0.5, 0.9); cyl(o, T(0, 0.7, 0) @ S(0.75, 0.2, 0.75), INK, 0.3)
    y = 1.15 + 1.2 * abs(math.sin(math.pi * k_(t, L20 - .1, g)))
    noodle(o, T(0, y, 0) @ S(0.7), {'face': STAR, 'arms': 1.0}, t=t)
    rayburst(o, (0, 1.4, 0.4), t, g, LIME, 1.4, 0.35)
    return o, cam((0.3, 2.3, 3.6), (0, 1.3, 0), (0.25, 2.2, 3.2), (0, 1.3, 0), k_(t, L20 - .1, W_THE20), fov=48, t=t, shake=0.03 * pulse(t, g, .3)), ROOM, {}
def s44(t):   # the claw grabbed...: the claw rises out of the top, bends round
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-5.6,), seed=44), face=VSHOCK)
    clawm(o, CLM, t, VSHOCK, drop=-0.2 * k_(t, W_THE20, W_THE20b), grip=0.0)
    noodle(o, T(-0.4, 1.55, 0.2) @ S(0.45), {'face': STAR, 'arms': 1.0}, t=t)
    return o, cam((0.6, 2.4, 7.4), (0, 2.8, -0.6), (0.5, 2.5, 6.8), (0, 3.0, -0.6), k_(t, W_THE20, W_THE20b), fov=52, t=t), ROOM, {}
def s45(t):   # ...the claw machine: a second, bigger claw from the ceiling grabs the machine by its top and lifts it, face VSHOCK
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-5.6,), seed=45), face=VSHOCK)
    u = k_(t, W_THE20b + .1, L21 + .2); M = CLM @ T(0, 1.3 * ease(u), 0) @ RZ(0.15 * math.sin(t * 9) * u)
    clawm(o, M, t, VSHOCK, drop=0.0, grip=0.0); noodle(o, M @ T(-0.4, 1.55, 0.2) @ S(0.45), {'face': STAR, 'arms': 1.0}, t=t)
    claw(o, pt(M, (0, 4.75, 0)), k_(t, W_THE20b - .05, W_THE20b + .1), 3.0, rope=8.0)
    return o, cam((0.5, 3.0, 9.0), (0, 3.6, -0.6), (0.4, 3.2, 8.4), (0, 3.9, -0.6), k_(t, W_THE20b, L21), fov=54, t=t, shake=0.03), ROOM, {}
def s46(t):   # it lost to itself!: the machine dangles in its own claw, CRY face, kicking, lights going red
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=46), fn=lambda i, x, z: dict(face=STAR, arms=1.0))
    M = CLM @ T(0, 1.3, 0) @ RZ(0.2 * math.sin(t * 7))
    clawm(o, M, t, CRY, body_col=C('#B02020')); noodle(o, M @ T(-0.4, 1.55, 0.2) @ S(0.45), {'face': STAR, 'arms': 1.0}, t=t)
    claw(o, pt(M, (0, 4.75, 0)), 1.0, 3.0, rope=8.0)
    return o, cam((0.5, 2.4, 9.4), (0, 3.3, -0.6), (0.4, 2.5, 8.8), (0, 3.5, -0.6), k_(t, L21, W_SO21), fov=54, t=t), ROOM, {}
def s47(t):   # so it gave everything back: POOF, shoes, the chain, little houses and coins burst out of the top in every direction
    o = []; arcade(o, t, clawgame=False); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=47), fn=lambda i, x, z: dict(face=STAR, arms=1.0))
    ex = X('gave') + .05; M = CLM @ T(0, 1.3 * (1 - eout(k_(t, ex, ex + .4))), 0)
    clawm(o, M, t, CRY, prizes=False); poof(o, pt(M, (0, 4.4, 0)), t, ex, 3.0, 0.5)
    r = random.Random(7)
    for i in range(22):
        u = k_(t, ex, ex + 0.9)
        if 0 < u < 1:
            a = r.uniform(0, 6.28); q = (math.cos(a) * r.uniform(3, 7), r.uniform(1, 6), -0.6 + math.sin(a) * r.uniform(2, 5)); P = T(*arc_p(pt(M, (0, 4.4, 0)), q, u, 2.5)) @ RY(u * 9 + i)
            if i % 4 == 0: mhouse(o, P @ S(0.4), *HC[i % 6])
            elif i % 4 == 1: shoe(o, P, 1.6)
            elif i % 4 == 2: chain_ring(o, P)
            else: coin(o, P, 1.6)
    return o, cam((0.5, 2.8, 9.0), (0, 3.0, -0.6), (0.4, 2.8, 8.2), (0, 3.0, -0.6), k_(t, W_SO21, L22), fov=56, t=t, shake=0.08 * pulse(t, ex, .4)), ROOM, {'flash': .15 * pulse(t, ex, .12)}
def s48(t):   # houses flew home: outside, every house drops back onto its plot, POOF, dust
    o = []; empty_town(o); lift = 1.0 - k_(t, L22 - .1, W_MY22 - .1); town_homes(o, t, lift)
    for i, (x, z) in enumerate(HOMES[:8]): poof(o, (x, 0.4, z + 1.8), t, W_MY22 - .35 + 0.03 * i, 1.6)
    crowd(o, grid(4, 2, 1.6, 1.4, 0.0, 3.2, seed=48), t, face=STAR, arms=1.0, jump=0.15)
    return o, cam((0.5, 2.6, 11.5), (0, 3.0, -6.0), (0.4, 2.4, 10.8), (0, 2.6, -6.0), k_(t, L22, W_MY22), fov=56, t=t, shake=0.04), DAY, {}
def s49(t):   # my chain landed on my neck: close, the chain drops onto Milo, bling, STAR
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=49), fn=lambda i, x, z: dict(face=STAR, arms=1.0))
    g = W_NECK - .05; Hd, M, P = milo(o, 0.0, 1.9, t, STAR if t > g else VSHOCK, dict(aL=-2.6, aR=-2.6) if t > g else None, nood=STAR, narms=1.0, chain=t > g)
    if t <= g: chain_ring(o, T(0, 5.0 - 2.4 * k_(t, W_MY22, g), 2.3) @ RX(1.2))
    rayburst(o, pt(Hd, (0, -0.7, 0.6)), t, g, GOLD, 1.3, 0.4)
    return o, close((0.0, 1.9), 3.6, 3.1, k_(t, W_MY22 - .1, L23), t, h=2.3), ROOM, {}
def s50(t):   # the bunny yelled for everybody: the bunny jumps up onto a cabinet and takes a big breath
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9,), seed=50), face=GRIN)
    cabinet(o, T(0, 0, -0.8), CYAN, t, 1.0, 2)
    bunny(o, T(0, 2.55, -0.7) @ S(1.5 + 0.15 * k_(t, L23, PAT)), t, HAM, 0.5)
    return o, cam((0.3, 3.0, 4.6), (0, 3.2, -0.7), (0.25, 3.0, 4.0), (0, 3.3, -0.7), k_(t, L23, PAT), fov=50, t=t), ROOM, {}
def s51(t):   # PATRYK!: the bunny screams, everybody jumps
    o = []; arcade(o, t); acrowd(o, t, ROWS(rows=(-1.9, -5.6), seed=51), fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))))
    cabinet(o, T(0, 0, -0.8), CYAN, t, 1.0, 2)
    bunny(o, T(0, 2.55, -0.7) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 4.0, -0.2), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 3.2, 5.6), (0.0, 3.2, -0.7), (0.0, 3.2, 5.0), (0.0, 3.3, -0.7), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False):
    arcade(o, t, sd=0.6 + 0.3 * math.sin(t * 3), sm=0.6 + 0.3 * math.cos(t * 3))
    acrowd(o, t, ROWS(rows=(1.6, 0.5, -1.9, -5.6), seed=52), keep=lambda x, z: not (abs(x) < 1.5 and 0 < z < 2.5),
           fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i)))
    for k in range(3):
        u = ((t * 1.4) + k / 3) % 1.0; ballp(o, arc_p((BBP[0], 1.6, BBP[1] + 2.4), (BBP[0], 2.3, BBP[1] - 1.0), u, 1.5))
    if pot: potato(o, T(0.0, 0.0, -0.8) @ S(0.9), t, 1.0)
def s52(t):   # everybody played everything: party in the arcade, balls swish, everybody jumps
    o = []; party(o, t); milo(o, -1.0, 2.0, t, STAR, dance(t, 0.0, STAR), nood=STAR, narms=1.0)
    hockey(o, T(1.6, 0, 2.2), puck=0.9 * math.sin(t * 8)); body(o, 'kid1', 0.3, 2.2, t, GRIN, dict(aR=-1.3), yaw=1.3); body(o, 'kid2', 2.9, 2.2, t, GRIN, dict(aL=-1.3), yaw=-1.3)
    return o, cam((0.5, 3.0, 9.6), (0, 2.0, -0.5), (0.4, 3.2, 8.8), (0, 2.1, -0.5), k_(t, L24, W_POT), fov=54, t=t), ROOM, {}
def s53(t):   # ...and the potato sang: Papa Frita pops up out of the floor in the middle of the arcade
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(0, -2.6 * (1 - up), -0.8) @ S(0.9), t, .5)
    return o, cam((0.2, 2.6, 6.8), (0, 2.6, -0.8), (0.2, 2.6, 6.2), (0, 2.7, -0.8), k_(t, W_POT, PAPA), fov=50, t=t), ROOM, {}
def s54(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, -0.5), t - PAPA, n=90, seed=6, spread=7)
    milo(o, -1.6, 2.0, t, STAR, dance(t, 1.0, STAR), nood=STAR, narms=1.0)
    return o, cam((0.4, 2.6, 8.4), (0, 2.4, -0.5), (0.3, 2.5, 7.8), (0, 2.4, -0.5), k_(t, PAPA, PAPA + 1.1), fov=52, t=t), ROOM, {}
def s55(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, -0.5), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 12.0, 8.0), (0, 1.2, -1.5), (0, 11.0, 7.2), (0, 1.4, -1.5), k_(t, PAPA + 1.1, PAPA + 2.2), fov=52, t=t), ROOM, {}
def s56(t):   # Milo and Noodle dance in front of the singing potato
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, -0.5), t - PAPA - 1, n=60, seed=8, spread=6)
    milo(o, 0.0, 2.0, t, STAR, dance(t, 0.5, STAR), nood=STAR, narms=1.0)
    return o, close((0.0, 2.0), 4.4, 3.8, k_(t, PAPA + 2.2, L25), t, h=2.4), ROOM, {}
def s57(t):   # but Noodle won one more game: tic-tac-toe again, Noodle's O's light up, Milo VSHOCK
    o = []; arcade(o, t, bball=False); box(o, T(0, 0.9, 0.6), 1.0, 0.05, 1.0, WOOD, 0.03, 0.4)
    for q in (-1, 1): box(o, T(q * 0.8, 0.45, 0.6), 0.06, 0.45, 0.8, DWOOD, 0.02, 0.4)
    g = k_(t, X('game.', L25) - .1, X('game.', L25) + .3)
    tictac(o, T(0, 0.97, 0.6), {(0, 1): 'O', (1, 1): 'O', (2, 1): 'O', (0, 0): 'X', (2, 2): 'X'}, glow=g)
    if g > 0: box(o, T(0, 1.05, 0.6), 0.95 * g, 0.02, 0.04, YEL, 0.01, 0.3, 2.0, shadow=False)
    milo(o, -0.4, -0.6, t, VSHOCK if g > 0 else SMUG, dict(aL=-2.6, aR=-2.6) if g > 0 else None, yaw=0.2, nood=None)
    noodle(o, T(0.75, 0.97 + 0.2 * abs(math.sin(t * 9)) * (g > 0), 1.1) @ S(0.7), {'face': STAR if g > 0 else SMUG, 'arms': 1.0}, t=t)
    return o, cam((0.3, 3.6, 4.8), (0, 1.2, 0.3), (0.3, 3.4, 4.3), (0, 1.2, 0.3), k_(t, L25 - .1, N3), fov=52, t=t), ROOM, {}
def s58(t):   # Noodle: "Bro. I'll..."
    o = []; arcade(o, t); return ncu(o, t, N3, W_TAKE + .3, ROOM, flat=True)
BED = (-2.6, -1.6)
NIGHT = dict(ENV_ROOM, sunc=hexc('#DCE4FF', 2.2))
def s59(t):   # ...take your bed.: Milo's bedroom, Noodle flops onto Milo's big bed, STAR, Milo shocked at the door
    o = []; set_bedroom(o); u = k_(t, W_TAKE, W_BED + .1)
    noodle(o, T(*arc_p((0.0, 1.0, 1.0), (-2.6, 1.3, -1.4), u, 1.4)) @ S(0.9), {'face': STAR, 'arms': 1.0}, t=t)
    milo(o, 0.9, 1.2, t, VSHOCK, dict(aL=-2.6, aR=-2.6), yaw=-0.5, nood=None)
    dingfx(o, (-2.6, 2.4, -1.2), t, W_BED + .1, 1.2)
    return o, cam((0.6, 3.0, 6.4), (-1.0, 1.4, -0.8), (0.5, 3.0, 5.8), (-1.0, 1.4, -0.8), k_(t, W_TAKE - .1, L27), fov=54, t=t), NIGHT, {}
def s60(t):   # so now I sleep in the cage: Milo squeezed in the hamster cage, wheel turning, SAD; Noodle snores in the big bed behind
    o = []; set_bedroom(o); cage(o, T(1.4, 0, 0.6) @ S(1.25), t)
    milo(o, 1.4, 0.6, t, SAD, dict(aL=-0.3, aR=-0.3, sL=-0.2, sR=-0.2, nod=0.25), yaw=-0.2, nood=None, y=0.2)
    noodle(o, T(-2.6, 1.3, -1.4) @ RZ(1.4) @ S(0.9), {'face': HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((1.6, 2.8, 6.6), (0.4, 1.8, 0.0), (1.5, 2.8, 6.0), (0.5, 1.9, 0.0), k_(t, L27, W_BEC), fov=52, t=t), NIGHT, {}
def s61(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_WIN - .1, s02), (L2 - .1, s03), (W_HOUSE - .08, s04), (L3 - .1, s05), (W_NOW3 - .08, s06), (L4 - .1, s07),
        (W_NOW4 - .08, s08), (L5 - .1, s09), (W_NOW5 - .08, s10), (L6 - .1, s11), (W_EVER - .08, s12), (L7 - .1, s13), (W_NOBODY7 - .08, s14),
        (L8 - .1, s15), (W_A8 - .08, s16), (N1 - .1, s17), (W_YOU9 - .1, s18), (W_YEST - .1, s19), (L10 - .1, s20), (W_ONE - .08, s21),
        (L11 - .1, s22), (W_I11 - .08, s23), (L12 - .1, s24), (W_FLOOR - .08, s25), (HU - .08, s26), (HU2 - .08, s27), (HU3 - .08, s28),
        (L13 - .1, s29), (W_I13 - .08, s30), (W_HE13 - .08, s31), (L14 - .1, s32), (L15 - .1, s33), (W_AND15 - .08, s34), (L16 - .1, s35),
        (W_IT16 - .08, s36), (W_THEN16 - .08, s37), (L17 - .1, s38), (HEL - .1, s39), (L18 - .1, s40), (W_HE18 - .08, s41), (N2 - .1, s42),
        (L20 - .1, s43), (W_THE20 - .08, s44), (W_THE20b - .08, s45), (L21 - .1, s46), (W_SO21 - .08, s47), (L22 - .1, s48), (W_MY22 - .08, s49),
        (L23 - .1, s50), (PAT - .08, s51), (L24 - .1, s52), (W_POT - .08, s53), (PAPA - .08, s54), (PAPA + 1.1, s55), (PAPA + 2.2, s56),
        (L25 - .1, s57), (N3 - .1, s58), (W_TAKE - .1, s59), (L27 - .1, s60), (W_BEC - .1, s61)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['LOSE ONE GAME', '= LOSE IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['lose', 'a', 'game,'], ['whatever'], ['shoes.'], ['house.'], ['dog.'], ['baby'], ['claw', 'machine.'], ['bakery.'], ['goat'],
               ['Ever.'], ['arcade'], ['button.'], ['player'], ['yesterday.'], ['Basketball.'], ['gasped.'], ['yes.'], ['shaking.'],
               ['hundred.'], ['one.'], ['gold', 'chain.'], ['dropped'], ['won.'], ['town.'], ['glass.'], ['tiny.'], ['coin', 'slot.'],
               ['itself!'], ['back.'], ['home.'], ['neck.'], ['potato'], ['bed.'], ['cage.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 45
