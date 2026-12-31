"""Episode 48 (bowling night in the new Bowling Alley set: four glossy wooden lanes with gutters, ball returns, pins with
faces, a neon back wall, hanging score screens, a ball rack, a shoe counter, a baby stroller; plus the alley outside at night
with the moon): in this town, if you make one sound, the mayor takes your voice.
Frame 1: Milo's big face in the bowling crowd; FIRST_HIT 0.3 s: the kid next to him sneezes, a glowing voice bubble pops out of
his mouth and zips into the mayor's vacuum nozzle that pokes in from the right; tape X on his mouth.
Short roll call with townsfolk from THIS setting (shoe guy, pin lady, a baby; no stock townsfolk, no "nobody ... ever").
Milo (player skin) talks smooth, Noodle: "Bro. Don't." Mayor Hush rolls in standing on a giant bowling ball, a vacuum on his back
and a belt of glowing voice jars; he takes even a pin's voice. Dan dribbles his bowling ball ({huss} at 26.5 s, the floor
cracks, the ball catches fire), Fwoop: the dribble goes in a jar. The vacuum gets hungry: it eats the music, the bowling balls and
the moon (outside shot) -> {helly}. The mayor comes for Milo, who stays cool; Noodle: "Bro. Your chain." The chain jingles, Fwoop,
Milo's voice is gone. A player needs no voice: he grabs Noodle (rolled up as the ball) and bowls him between the mayor's legs:
STRIKE on the vacuum, it blows backwards, the mayor flies, every voice flies home, the bunny first ({patryk}), everybody yells,
the potato pops out of the ball return ({papa_fritas}). Backfire: Milo got the baby's voice back, Noodle: "Bro. Say something.",
he burps, the sooty mayor pops up and hears him, because... -> loops into line 1.
Mayor in this one (ep47 had none); hero saves the day with a player move (not Noodle's plan, not the mayor's own rule), mayor wins
the last second."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END
import kit as _kit

def X(word, after=0.0):
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF'); WOOD = C('#B9824A')
DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINKC = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A'); FIRE = C('#FF7A1A')
FIRE2 = C('#FFD23A'); LANE = C('#E9BF7C'); GUT = C('#2A2A35'); HOSE = C('#4A4A58'); GLASS = C('#CFEFFF'); TAPE = C('#D9D9DE')
PURP = C('#5B3FA8'); NEONP = C('#FF4FA0'); NEONC = C('#3FF0FF'); NEONY = C('#FFE14A'); GREEN = C('#7BE07A')
BALLC = [C('#3B5BE2'), C('#E23B3B'), C('#2FAE4A'), C('#8A3CE0'), C('#FF8A1A'), C('#1E1E26'), C('#FF6FA8')]
VCOL = [C('#3FE0F0'), C('#FF6FA8'), C('#7BE07A'), C('#FFC21A'), C('#B48CFF'), C('#FF8A1A')]
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['shoe'] = dict(CHARS['adult1'], shirt=C('#2FAE4A'), pants=C('#2E2E3A'), hair=C('#C7652C'), hairstyle='messy', face=HAPPY, badge=BADGE_STAR)
CHARS['pinl'] = dict(CHARS['adult2'], shirt=C('#E23B3B'), pants=C('#24242E'), hair=C('#F2D16B'), hairstyle='bun', face=GIRL, stripe=C('#FFFFFF'))
CHARS['baby'] = dict(CHARS['kid1'], shirt=C('#FF9FC8'), pants=C('#FF9FC8'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='none', face=HAPPY, scale=0.55)
CHARS['sneezer'] = dict(CHARS['kid1'], shirt=C('#FFD23F'), hairstyle='short', face=GRIN)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#C8D2FF', 2.4), sky=hexc('#4A62B0', 1.0), top=hexc('#22306A', 1.0), fog=hexc('#33447E', 1.0), fogn=30, fogf=110)
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_MAYOR = X('mayor'); W_VOICE1 = X('voice'); L2 = X('And'); W_THE2 = X('the', L2); L3 = X('The', 4.8); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3 + .5); W_OUCH = X('ouch'); W_NOW4 = X('Now', L4); L5 = X('A', W_NOW4); W_BURP = X('burped', L5); W_GONE = X('Gone')
W_AND5 = X('And', W_GONE); L6 = X('So'); W_SUPER = X('super'); L7 = X('But'); W_PLAYERS = X('Players'); N1 = X('Bro'); W_DONT = X("Don't")
L9 = X('Then'); W_ROLLED = X('rolled'); W_GIANT = X('giant'); L10 = X('Every'); W_SOMEB = X("somebody's"); L11 = X('A', W_SOMEB)
W_CLICK = X('Click'); W_HE = X('He', L11); L12 = X('Then', W_HE); W_DRIB = X('dribbled'); W_WAY = X('Way')
HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1); FW1 = X('Fwoop'); W_DANS = X("Dan's"); W_JAR13 = X('jar', W_DANS)
L14 = X('The', W_JAR13); W_HUNGRY = X('hungry'); W_IT14 = X('it', W_HUNGRY); W_MUSIC = X('music'); W_THE14 = X('the', W_MUSIC)
W_AND14 = X('and', W_THE14); W_MOON = X('moon'); HEL = X('What'); L15 = X('Then', HEL); L16 = X('I', L15); W_NOT16 = X('Not', L16)
N2 = X('Bro', L16); W_YOUR = X('Your'); L18 = X('My', W_YOUR); W_JINGLED = X('jingled'); FW2 = X('Fwoop', L18); W_MY18 = X('My', FW2)
L19 = X('But', W_MY18); W_I19 = X('I', L19); W_GRAB = X('grabbed'); L20 = X('I', W_GRAB); W_LEGS = X('legs'); STR = X('Strike')
W_HIT = X('hit', STR); W_AND21 = X('and', STR); W_BLEW = X('blew'); L22 = X('Every', W_BLEW); W_THE22 = X('The', L22); W_BUNNY = X('bunny')
PAT = X('Patryk'); L24 = X('Everybody', PAT); W_YELLED = X('yelled'); W_POT = X('potato'); PAPA = X('Papa'); L26 = X('But', PAPA)
W_WRONG = X('wrong'); W_THE26 = X('The', L26); N3 = X('Bro', W_THE26); W_SAY = X('Say'); L28 = X('I', W_SAY); W_BURPED = X('burped', L28)
W_HEARD = X('heard'); W_BEC = X('Because')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def bez(a, b, c, u): return tuple((1 - u) ** 2 * a[i] + 2 * (1 - u) * u * b[i] + u * u * c[i] for i in range(3))
def aim(p, d):
    """matrix at p whose local +z points along d"""
    n = math.sqrt(sum(x * x for x in d)) + 1e-9; dx, dy, dz = (x / n for x in d)
    return T(*p) @ RY(math.atan2(dx, dz)) @ RX(-math.asin(max(-1, min(1, dy))))
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, taped=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    if taped: tape(o, Hd)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, taped=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if taped: tape(o, Hd)
    return Hd, M, P
def tape(o, Hd, s=1.0):
    for q in (-1, 1): box(o, Hd @ T(0, -0.17, 0.37) @ RZ(q * 0.35) @ S(s), 0.16, 0.038, 0.01, TAPE, 0.01, 0.2)
def mini_head(i, x, z, y=0.0):
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    return (x, y + 2.24 * s, z), s
def crowd_tape(o, spots, seed, pick=lambda i: True):
    for i, (x, z) in enumerate(spots):
        if pick(i):
            p, s = mini_head(i + seed, x, z)
            for q in (-1, 1): box(o, T(p[0], p[1] - 0.15 * s, z + 0.36 * s) @ RZ(q * 0.35), 0.15 * s, 0.036 * s, 0.01, TAPE, 0.01, 0.2)
def vb(o, p, col=CYAN, s=1.0, t=0.0):
    """a voice: a glowing bubble with a sound ring"""
    w = 1 + 0.08 * math.sin(t * 20)
    sph(o, T(*p) @ S(0.17 * s * w), col, 0.3, 2.2, shadow=False)
    sph(o, T(p[0] - 0.05 * s, p[1] + 0.06 * s, p[2] + 0.12 * s) @ S(0.045 * s), PAPER, 0.3, 2.0, shadow=False)
    ring(o, T(*p) @ RZ(t * 3), 0.27 * s * w, PAPER, 0.014, 14, emis=1.6)
def fly_vb(o, a, b, t, t0, dur=0.45, col=CYAN, s=1.0, h=0.6, keep=False):
    u = (t - t0) / dur
    if u < 0: return None
    if u >= 1:
        if keep: vb(o, b, col, s, t)
        return 1.0
    e = u * u
    vb(o, arc_p(a, b, e, h), col, s * (1 - 0.4 * e), t)
    for k in range(1, 4):
        e2 = max(0, e - 0.07 * k); vb(o, arc_p(a, b, e2, h), col, s * 0.35 * (1 - k * 0.2), t)
    return u
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def bball(o, p, col=BLUE, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, col, 0.95)
    for a, b in ((-0.3, 0.75), (0.3, 0.75), (0.0, 0.45)): sph(o, R @ T(a * 0.55, b, 0.62) @ S(0.13), INK, 0.3)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.8 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.24): return y0 + 0.8 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def pin(o, M, face=None):
    cyl(o, M @ T(0, 0.27, 0) @ S(0.13, 0.27, 0.13), PAPER, 0.7); sph(o, M @ T(0, 0.38, 0) @ S(0.15, 0.2, 0.15), PAPER, 0.7)
    cyl(o, M @ T(0, 0.62, 0) @ S(0.075, 0.1, 0.075), PAPER, 0.7); sph(o, M @ T(0, 0.8, 0) @ S(0.1, 0.13, 0.1), PAPER, 0.7)
    for y in (0.6, 0.66): cyl(o, M @ T(0, y, 0) @ S(0.083, 0.012, 0.083), RED, 0.6)
    if face is not None: box(o, M @ T(0, 0.8, 0.085), 0.07, 0.07, 0.015, PAPER, 0.01, 0.3, face=face)
PINXY = [((c - r / 2) * 0.32, -r * 0.28) for r in range(4) for c in range(r + 1)]
def pins(o, x, z0, t, hit=None, seed=0, faces=False):
    rr = random.Random(seed)
    for j, (dx, dz) in enumerate(PINXY):
        vx, vy, vz, sp = rr.uniform(-3, 3), rr.uniform(2, 4.5), rr.uniform(-3, -0.5), rr.uniform(6, 14)
        if hit is not None and t > hit:
            d = min(t - hit, 1.2); y = max(0.0, vy * d - 4.9 * d * d)
            M = T(x + dx + vx * d, y, z0 + dz + vz * d) @ RZ(sp * d) @ RX(sp * 0.5 * d)
        else: M = T(x + dx, 0.1, z0 + dz)
        pin(o, M, (HAPPY if j % 2 else GRIN) if faces else None)
LANES = (-4.5, -1.5, 1.5, 4.5)
def alley(o, t, pins_up=True, rack=True, hit_lane=None, hit_t=None, shake=0.0, ret0=False):
    ground(o, T(0, -0.5, 0) @ S(60, 0.5, 60), C('#3A2A6A'), checker=1.2)
    ground(o, T(0, 0.03, 6) @ S(9, 0.05, 6), C('#E3B36E'), gloss=0.5)                                       # approach
    box(o, T(0, 0.07, 0.0), 6.2, 0.02, 0.05, RED, 0.01, 0.3)                                                # foul line
    for i, x in enumerate(LANES):
        box(o, T(x, 0.05, -9), 1.1, 0.05, 9, LANE, 0.03, 0.85)
        for q in (-1, 1): box(o, T(x + q * 1.3, 0.01, -9), 0.2, 0.04, 9, GUT, 0.05, 0.6)
        for k in range(5): box(o, T(x - 0.6 + 0.3 * k, 0.105, -4.5 - abs(k - 2) * 0.35), 0.05, 0.005, 0.14, C('#C0392B'), 0.01, 0.3, shadow=False)
        if pins_up: pins(o, x, -16.6, t, hit_t if hit_lane == i else None, seed=i)
        box(o, T(x, 3.0, -17.8), 1.4, 0.45, 0.3, NEONP if i % 2 else NEONC, 0.05, 0.4, 0.9)                  # masking units
        sph(o, T(x, 3.0, -17.45) @ S(0.3), NEONY, 0.3, 1.8, shadow=False)
    box(o, T(0, 3.5, 12.5), 9.5, 3.5, 0.3, C('#5B3FA8'), 0.05, 0.3)                                                # wall behind the approach
    for i in range(7): box(o, T(-7.5 + 2.5 * i, 4.6, 12.15), 0.6, 0.6, 0.05, (NEONP, NEONC, NEONY)[i % 3], 0.05, 0.3, 1.4, shadow=False)
    for x in (-3.0, 0.0, 3.0):
        box(o, T(x, 0.25, -6), 0.18, 0.25, 6, BLUE, 0.08, 0.5)                                                 # dividers
        if x == 0.0 and not ret0: continue
        box(o, T(x, 0.55, 2.6), 0.42, 0.55, 0.9, C('#2A3A8A'), 0.15, 0.5)                                       # ball return
        sph(o, T(x, 1.15, 2.1) @ S(0.5, 0.22, 0.5), C('#1E2A6A'), 0.6)
        if rack:
            for k, dz in enumerate((-0.3, 0.1, 0.5)): bball(o, (x, 1.32, 2.6 + dz), BALLC[(k + int(x)) % 7], 0.22)
    box(o, T(0, 1.2, -18.7), 7.5, 1.2, 0.3, C('#1E1A30'), 0.05, 0.3)
    box(o, T(0, 4.6, -19.0), 9.0, 4.0, 0.3, C('#3A2A7A'), 0.05, 0.3)
    for i in range(9): box(o, T(-8 + 2 * i, 5.4, -18.6), 0.5, 0.07, 0.05, (NEONP, NEONC, NEONY)[i % 3], 0.02, 0.3, 1.6, shadow=False)
    for q in (-1, 1):
        box(o, T(q * 9.2, 3.5, -4), 0.3, 3.5, 16, C('#2CC4C4') if q < 0 else C('#FF8FC0'), 0.05, 0.3)
        box(o, T(q * 8.85, 2.6, -4), 0.03, 0.08, 16, NEONY, 0.02, 0.3, 1.8, shadow=False)
        for k in range(4): sph(o, T(q * 8.85, 4.4, 4 - k * 5) @ S(0.35), (NEONP, NEONC)[k % 2], 0.3, 1.6, shadow=False)
    box(o, T(0, 7.0, -4), 9.5, 0.2, 16, C('#232A5A'), 0.05, 0.2, shadow=False)                               # ceiling
    for k in range(6): box(o, T(0, 6.78, 6 - k * 4), 7.5, 0.03, 0.12, C('#FFF4D8'), 0.02, 0.2, 1.4, shadow=False)
    for i, x in enumerate(LANES):                                                                              # score screens
        cyl(o, T(x, 5.7, -0.6) @ S(0.03, 0.6, 0.03), INK, 0.4, shadow=False)
        box(o, T(x, 4.75, -0.6), 1.05, 0.5, 0.06, C('#14142A'), 0.05, 0.6, shadow=False)
        box(o, T(x, 4.75, -0.53), 0.95, 0.42, 0.02, C('#1B3A9A'), 0.02, 0.6, 0.9, shadow=False)
        for k in range(5): box(o, T(x - 0.72 + 0.36 * k, 4.82, -0.5), 0.14, 0.14, 0.01, (NEONY, PAPER)[k % 2], 0.01, 0.3, 1.5, shadow=False)
def counter(o, x, z, t):
    box(o, T(x, 0.6, z), 1.6, 0.6, 0.5, C('#2A3A8A'), 0.08, 0.5); box(o, T(x, 1.23, z), 1.7, 0.04, 0.6, NEONY, 0.03, 0.6, 0.4)
    box(o, T(x, 1.9, z - 1.6), 2.0, 1.9, 0.15, C('#5B3FA8'), 0.05, 0.3)
    for r in range(3):
        for c in range(5):
            box(o, T(x - 1.6 + 0.8 * c, 1.0 + 0.7 * r, z - 1.42), 0.34, 0.3, 0.06, C('#3A2A6A'), 0.03, 0.3)
            for q in (-1, 1): box(o, T(x - 1.6 + 0.8 * c + q * 0.12, 0.85 + 0.7 * r, z - 1.35), 0.1, 0.07, 0.17, (RED, BLUE, PAPER)[(r + c) % 3], 0.05, 0.4)
def jar(o, M, col, filled=True, glow=1.0, t=0.0, s=1.0):
    R = M @ S(s)
    cyl(o, R @ T(0, 0.13, 0) @ S(0.085, 0.13, 0.085), GLASS, 0.95, 0.15)
    cyl(o, R @ T(0, 0.28, 0) @ S(0.07, 0.03, 0.07), C('#A0673A'), 0.3)
    if filled: sph(o, R @ T(0, 0.13 + 0.02 * math.sin(t * 9), 0.06) @ S(0.06), col, 0.3, 2.0 * glow, shadow=False)
def stroller(o, M):
    box(o, M @ T(0, 0.75, 0), 0.38, 0.28, 0.5, PINKC, 0.18, 0.4); sph(o, M @ T(0, 1.05, -0.35) @ S(0.42, 0.4, 0.3), C('#FF9FC8'), 0.3)
    for q in (-1, 1):
        for w in (-1, 1): cyl(o, M @ T(q * 0.38, 0.18, w * 0.42) @ RZ(1.57) @ S(0.17, 0.04, 0.17), INK, 0.4)
    cyl(o, M @ T(0, 1.2, 0.75) @ RZ(1.57) @ S(0.03, 0.35, 0.03), INK, 0.5)
def baby(o, x, z, t, face=HAPPY, pose=None, yaw=0.0, taped=False):
    M = T(x, 0, z) @ RY(yaw); stroller(o, M)
    Hd, _, P = body(o, 'baby', x, z, t, face, {**dict(aL=-0.6, aR=-0.6), **(pose or {})}, yaw, y=0.55, taped=taped)
    box(o, M @ T(0, 0.98, 0.0), 0.4, 0.12, 0.46, PINKC, 0.1, 0.4)
    return Hd, M
# --- Mayor Hush with his voice vacuum
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0, tank=1.0, jars=6, nozzle=True, nz_d=None, suck=0.0, soot=False, glow=1.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(dict(aR=-1.3, eR=0.3, sR=0.15) if nozzle else {}), **(pose or {})}
    Hd = person(o, 'mayor', 'mayor', M, P, t)
    sph(o, M @ T(0, 1.55, 0.3) @ S(0.6, 0.55, 0.45), C('#5D6475'), 0.35)
    for k in range(3): sph(o, M @ T(0, 1.8 - 0.25 * k, 0.74) @ S(0.04), GOLD, 0.9)
    cyl(o, Hd @ T(0, 0.5, 0) @ S(0.3, 0.32, 0.3), INK, 0.5); cyl(o, Hd @ T(0, 0.2, 0) @ S(0.48, 0.03, 0.48), INK, 0.5)
    g = tank * (1 + 0.04 * math.sin(t * 14) * (tank > 1.05))
    Tk = M @ T(0, 1.85, -0.62) @ S(g)
    box(o, Tk, 0.45, 0.62, 0.3, YEL, 0.2, 0.5); sph(o, Tk @ T(0, 0.62, 0) @ S(0.45, 0.25, 0.3), YEL, 0.5)
    for yy in (-0.3, 0.2): box(o, Tk @ T(0, yy, 0.02), 0.46, 0.06, 0.31, RED, 0.03, 0.4)
    cyl(o, Tk @ T(0, 0.0, -0.31) @ RX(1.57) @ S(0.16, 0.02, 0.16), PAPER, 0.4); box(o, Tk @ T(0, 0.02, -0.335) @ RZ(t * 2), 0.11, 0.012, 0.005, RED, 0.005, 0.3, shadow=False)
    for q in (-1, 1): box(o, M @ T(q * 0.42, 1.95, -0.25), 0.05, 0.5, 0.05, INK, 0.03, 0.3)                     # straps
    box(o, M @ T(0, 1.08, 0.18), 0.62, 0.07, 0.5, DWOOD, 0.04, 0.4)                                          # jar belt
    for k in range(jars):
        a = -0.75 + 1.5 * k / max(1, jars - 1)
        jar(o, M @ T(0.66 * math.sin(a), 0.86, 0.18 + 0.6 * math.cos(a)) @ RY(a), VCOL[k % 6], t=t + k, glow=glow)
    if soot:
        for i in range(6): sph(o, Hd @ T(-0.3 + 0.12 * i, -0.1 + 0.15 * (i % 2), 0.33) @ S(0.06), INK, 0.1)
    nm = None
    if nozzle:
        mouth = pt(M, (0.62, 1.35, 1.05)) if nz_d is None else nz_d[0]
        d = pt(M @ T(0, 0, 0) @ RY(0), (0, 0, 1)); d = (d[0] - pt(M)[0], d[1] - pt(M)[1], d[2] - pt(M)[2]) if nz_d is None else nz_d[1]
        nm = aim(mouth, d)
        cone(o, nm @ T(0, 0, -0.22) @ RX(-1.5708) @ S(0.24, 0.26, 0.24), C('#7A7A88'), 0.6)
        cyl(o, nm @ RX(1.5708) @ S(0.25, 0.03, 0.25), C('#7A7A88'), 0.6)
        cyl(o, nm @ T(0, 0, 0.02) @ RX(1.5708) @ S(0.2, 0.02, 0.2), INK, 0.3, 0.3 + 1.6 * suck, shadow=False)
        a0 = pt(Tk, (0.4, 0.4, 0)); b0 = pt(nm, (0, 0, -0.6)); c0 = pt(M, (1.2, 2.3, -0.1))
        for i in range(16): sph(o, T(*bez(a0, c0, b0, i / 15)) @ S(0.1), HOSE, 0.4)
    return Hd, M, P, nm
def nmouth(nm): return pt(nm, (0, 0, 0.05))
def notes_fly(o, a, b, t, t0, n=6, dur=0.7):
    for i in range(n):
        u = (t - t0 - 0.08 * i) / dur
        if 0 <= u < 1: note(o, T(*arc_p((a[0] + 0.6 * math.sin(i * 2.3), a[1] + 0.4 * (i % 3), a[2]), b, u * u, 0.8)) @ S(0.9 * (1 - 0.6 * u)), VCOL[i % 6], 1.6)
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
def nball(o, p, t, roll=0.0, face=GRIN, s=0.32):
    """Noodle rolled up into a bowling ball"""
    R = T(*p) @ RX(roll) @ S(s)
    sph(o, R, FUR, 0.35); sph(o, R @ T(0, -0.2, 0.55) @ S(0.62, 0.6, 0.5), CREAM, 0.3)
    box(o, R @ T(0, 0.25, 0.86), 0.42, 0.36, 0.1, FUR, 0.1, 0.3, face=face)
    for q in (-1, 1): sph(o, R @ T(q * 0.55, 0.78, 0.2) @ S(0.22, 0.26, 0.14), C('#F2B68A'), 0.3)
def speedlines(o, p, t, n=8, L=1.4):
    for i in range(n):
        box(o, T(p[0] + 0.5 * math.sin(i * 2.4), p[1] + 0.25 * (i % 4) - 0.3, p[2] + L * 0.7 + 0.25 * i % 1.2), 0.012, 0.012, L * 0.4, PAPER, 0.01, 0.2, 1.5, shadow=False)
def burp_cloud(o, p, t, t0, s=1.0):
    d = t - t0
    if d < 0 or d > 1.0: return
    k = eout(d / 0.5)
    for i in range(6): sph(o, T(p[0] + 0.25 * math.sin(i * 1.9) * k * s, p[1] + 0.12 * i * k * s, p[2] + 0.3 * k * s) @ S((0.12 + 0.05 * i) * s * (0.4 + k)), GREEN, 0.2, 0.6, shadow=False)
def outside(o, t, suck=0.0):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#B8C8EE'), checker=1.5)
    ground(o, T(0, 0.02, 4) @ S(4, 0.04, 6), C('#4A4E62'))
    box(o, T(0, 2.6, -6), 6.0, 2.6, 4.0, PURP, 0.06, 0.2); box(o, T(0, 5.25, -6), 6.2, 0.12, 4.2, C('#2A1F5A'), 0.05, 0.3)
    for x in (-4.0, -2.0, 2.0, 4.0): box(o, T(x, 2.0, -1.97), 0.6, 0.7, 0.05, C('#FFE3A0'), 0.03, 0.3, 1.2)
    box(o, T(0, 1.2, -1.97), 0.9, 1.2, 0.06, C('#2A1F5A'), 0.04, 0.4)
    P0 = T(0, 6.6, -2.2) @ S(2.2); pin(o, P0); box(o, T(0, 6.0, -2.15), 2.4, 0.5, 0.1, NEONP, 0.05, 0.3, 1.4)          # big roof pin sign
    for x in range(-9, 10, 3):
        for zz in (-12.0, -14.5): pine_tree(o, x + (zz > -13) * 1.4, zz, 1.3)
    r = random.Random(4)
    for i in range(40): sph(o, T(r.uniform(-14, 14), r.uniform(8, 22), r.uniform(-30, -20)) @ S(0.08), PAPER, 0.2, 2.0, shadow=False)
    top = (1.4, 9.6, -6.5)
    for i in range(20): sph(o, T(*bez((1.4, 5.3, -6.5), (1.0, 7.5, -6.5), top, i / 19)) @ S(0.32), HOSE, 0.4)
    nm = aim(top, (0.25, 1, -0.2)); cone(o, nm @ T(0, 0, -0.5) @ RX(-1.5708) @ S(0.55, 0.6, 0.55), C('#7A7A88'), 0.6)
    cyl(o, nm @ RX(1.5708) @ S(0.58, 0.05, 0.58), C('#7A7A88'), 0.6); cyl(o, nm @ T(0, 0, .04) @ RX(1.5708) @ S(0.46, 0.03, 0.46), INK, 0.3, 1.0, shadow=False)
    for q in (-1, 1): box(o, T(1.4 + q * 0.6, 5.35, -6.5), 0.5, 0.15, 0.4, C('#8A6A4A'), 0.05, 0.3)              # broken roof
    mp = lerp3((4.5, 16.5, -14.0), pt(nm, (0, 0, 0.6)), ease(suck) * 0.85); st = 1 + 2.2 * ease(suck)
    Mm = aim(mp, (top[0] - mp[0], top[1] - mp[1], top[2] - mp[2])) @ S(1.6 / math.sqrt(st), 1.6 / math.sqrt(st), 1.6 * st) @ S(1 - 0.7 * ramp(suck, 0.8, 1.0))
    sph(o, Mm, C('#FFF4C8'), 0.2, 1.6, shadow=False)
    box(o, Mm @ T(0, 0, 0) @ RY(-1.2) @ T(0, 0, 0.95), 0.4, 0.4, 0.05, C('#FFF4C8'), 0.05, 0.2, 1.2, face=VSHOCK if suck > 0.1 else HAPPY, shadow=False)
    for i in range(4): sph(o, Mm @ T(0.3 * math.sin(i * 2), 0.3 * math.cos(i * 2), 0.6) @ S(0.15), C('#E8D89A'), 0.2, 1.0, shadow=False)

# ================= shots
KID = (-1.05, 3.2); NOZ0 = (1.95, 2.35, 3.45)
def fcrowd(o, t, hit, seed=10):
    sp = grid(7, 3, 1.5, 1.6, 0.0, 0.9, seed=3)
    crowd(o, sp, t, fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 3 == 0 else [GRIN, HAPPY, STAR][i % 3], arms=0.5 * (hit and i % 4 == 0)), seed=seed)
    crowd_tape(o, sp, seed, lambda i: i % 5 == 2)
    for i, (x, z) in enumerate(sp[::3]): bball(o, (x + 0.55, 1.05, z + 0.35), BALLC[i % 7], 0.2)
def s01(t):   # FRAME 1: Milo's big face in the bowling crowd; 0.3 s: the kid next to him sneezes, his voice zips into the mayor's nozzle
    o = []; hit = t > FIRST_HIT; alley(o, t); fcrowd(o, t, hit)
    Hd, M, P = body(o, 'sneezer', KID[0], KID[1], t, VSHOCK if hit else GRIN, dict(aL=-1.2, eL=1.2, aR=-1.2, eR=1.2, sR=0.2, sL=0.2) if hit else dict(aR=-1.6, eR=1.3, sR=0.2), yaw=0.5, taped=t > FIRST_HIT + .35)
    src = pt(Hd, (0, -0.15, 0.45)); burp_cloud(o, src, t, FIRST_HIT - .08, 0.6)
    fly_vb(o, src, NOZ0, t, FIRST_HIT, 0.4, CYAN, 1.0, 0.5)
    nm = aim(NOZ0, (-1.0, -0.15, 0.35))
    cone(o, nm @ T(0, 0, -0.22) @ RX(-1.5708) @ S(0.24, 0.26, 0.24), C('#7A7A88'), 0.6); cyl(o, nm @ RX(1.5708) @ S(0.25, 0.03, 0.25), C('#7A7A88'), 0.6)
    cyl(o, nm @ T(0, 0, .02) @ RX(1.5708) @ S(0.2, 0.02, 0.2), INK, 0.3, 0.3 + 1.6 * pulse(t, FIRST_HIT + .4, .5), shadow=False)
    for i in range(10): sph(o, T(*bez(pt(nm, (0, 0, -0.55)), (3.2, 2.9, 3.6), (4.6, 3.6, 5.0), i / 9)) @ S(0.1), HOSE, 0.4)
    milo(o, 0.0, 4.4, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, NOZ0, t, FIRST_HIT + .4, 0.9, CYAN)
    return o, cam((0.2, 2.5, 8.3), (0.0, 2.45, 0.0), (0.2, 2.5, 8.0), (0.0, 2.45, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the mayor: low angle on Mayor Hush, the bubble shoots into his nozzle, a jar on his belt lights up
    o = []; alley(o, t)
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, SMUG, suck=pulse(t, W_MAYOR + .2, .5))
    fly_vb(o, (-2.5, 2.5, 3.0), nmouth(nm), t, W_MAYOR - .15, 0.35, CYAN, 1.0, 0.3)
    dingfx(o, pt(M, (0.0, 0.95, 0.85)), t, W_MAYOR + .25, 0.8, CYAN)
    return o, cam((0.6, 0.9, 5.2), (0, 2.1, 0.0), (0.55, 0.95, 4.8), (0, 2.2, 0.0), k_(t, W_MAYOR - .1, W_VOICE1), fov=60, t=t), ROOM, {}
def s03(t):   # ...takes your voice.: the sneeze kid opens his mouth, nothing; tape X on his mouth; the crowd stares
    o = []; alley(o, t)
    Hd, M, P = body(o, 'sneezer', 0.0, 0.0, t, VSHOCK, dict(aL=-2.2, eL=1.6, aR=-2.2, eR=1.6, sL=0.3, sR=0.3), taped=True)
    sp = grid(5, 2, 1.5, 1.5, 0.0, -1.8, seed=33); crowd(o, sp, t, face=VSHOCK, seed=330)
    return o, close((0.0, 0.0), 3.6, 3.1, k_(t, W_VOICE1 - .1, L2), t, h=2.2), ROOM, {}
def s04(t):   # And tonight is bowling night: wide, the whole alley, neon, people with balls
    o = []; alley(o, t)
    sp = grid(8, 3, 1.6, 1.6, 0.0, 6.0, seed=4)
    crowd(o, sp, t, fn=lambda i, x, z: dict(face=[GRIN, STAR, HAPPY][i % 3], arms=0.6 * (i % 2), jump=0.12 * abs(math.sin(t * 8 + i))), seed=40)
    for i, (x, z) in enumerate(sp[::2]): bball(o, (x + 0.5, 1.05 + 0.6 * (i % 2), z + 0.35), BALLC[i % 7], 0.2)
    return o, cam((0.5, 5.2, 13.0), (0, 1.6, -4.0), (0.4, 4.8, 12.2), (0, 1.6, -4.0), k_(t, L2 - .1, W_THE2), fov=58, t=t), ROOM, {}
def s05(t):   # ...the loudest night of the year.: a ball smashes the pins: STRIKE, the crowd ducks
    o = []; g = W_THE2 + 0.45; alley(o, t, hit_lane=1, hit_t=g)
    u = k_(t, W_THE2 - .1, g); bball(o, (-1.5, 0.3, -2.0 - 14.4 * u), RED, 0.3, -u * 40)
    return o, cam((-1.5, 1.4, 0.5), (-1.5, 0.6, -16.0), (-1.5, 1.3, -1.5), (-1.5, 0.6, -16.0), k_(t, W_THE2 - .1, L3), fov=44, t=t, shake=0.08 * pulse(t, g, .4)), ROOM, {'flash': .2 * pulse(t, g, .12)}
def s06(t):   # The shoe guy sneezed.: behind the shoe counter, ACHOO, his voice pops out
    o = []; alley(o, t); counter(o, 0.0, 0.6, t); g = X('sneezed') + .15
    Hd, M, P = body(o, 'shoe', 0.0, -0.4, t, VSHOCK if t > g else WINCE, dict(aL=-1.0, aR=-1.0, eL=1.0, eR=1.0, tilt=0.2 * pulse(t, g, .3)), taped=t > g + .4)
    src = pt(Hd, (0, -0.15, 0.45)); burp_cloud(o, src, t, g - .05, 0.7); fly_vb(o, src, (3.5, 3.0, 2.0), t, g, 0.45, PINKC, 1.0, 0.4)
    for q in (-1, 1): box(o, T(q * 0.6, 1.33, 0.7), 0.2, 0.08, 0.32, (RED, BLUE)[q > 0], 0.06, 0.4)
    return o, cam((0.3, 2.6, 5.2), (0, 2.0, -0.2), (0.3, 2.6, 4.7), (0, 2.1, -0.2), k_(t, L3 - .1, W_NOW3), fov=50, t=t, shake=0.04 * pulse(t, g, .3)), ROOM, {}
def s07(t):   # Now his sneeze lives in a jar.: a jar on the counter with his pink sneeze bouncing inside, he presses his face to it
    o = []; alley(o, t); counter(o, 0.0, 0.6, t)
    jar(o, T(0.25, 1.27, 0.9), PINKC, t=t, s=2.4)
    body(o, 'shoe', -0.45, 0.4, t, CRY, dict(aL=-1.4, eL=1.0, aR=-0.5), yaw=0.5, taped=True)
    return o, cam((0.6, 2.2, 3.6), (0.1, 1.75, 0.6), (0.55, 2.1, 3.2), (0.15, 1.75, 0.6), k_(t, W_NOW3 - .1, L4), fov=46, t=t), ROOM, {}
def s08(t):   # The pin lady said ouch.: at the end of a lane, a pin bonks her foot, OUCH, her voice flies out
    o = []; alley(o, t); g = W_OUCH
    Hd, M, P = body(o, 'pinl', -1.5, -14.6, t, YELL if t > g - .2 else GIRL, dict(lR=-0.6 * pulse(t, g, .5), aL=-1.5 * (t > g - .2), aR=-1.5 * (t > g - .2), bounce=0.15 * pulse(t, g, .4)), taped=t > g + .35)
    pin(o, T(-1.2, 0.1 + 1.2 * (1 - k_(t, L4 - .1, g - .2)), -14.2) @ RZ(3 * k_(t, L4, g)))
    src = pt(Hd, (0, -0.15, 0.45)); fly_vb(o, src, (2.0, 3.5, -10.0), t, g, 0.45, GREEN, 1.0, 0.5)
    dingfx(o, (-1.2, 0.3, -14.0), t, g - .2, 0.7, YEL)
    return o, cam((-1.1, 2.5, -10.8), (-1.5, 1.9, -14.6), (-1.1, 2.5, -11.3), (-1.5, 1.9, -14.6), k_(t, L4 - .1, W_NOW4), fov=50, t=t, shake=0.04 * pulse(t, g - .2, .3)), ROOM, {}
def s09(t):   # Now she just waves.: she waves sadly with tape over her mouth
    o = []; alley(o, t)
    body(o, 'pinl', -1.5, -14.6, t, SAD, dict(aR=-2.7 + 0.35 * math.sin(t * 10), eR=0.3, sR=0.3), taped=True)
    return o, close((-1.5, -14.6), 3.3, 2.9, k_(t, W_NOW4 - .1, L5), t, h=2.15), ROOM, {}
def s10(t):   # A baby burped.: the baby in a stroller, a huge green burp, the voice pops out
    o = []; alley(o, t); g = W_BURP + .05
    Hd, M = baby(o, 0.0, 1.5, t, GRIN if t < g else VSHOCK, taped=t > g + .3)
    src = pt(Hd, (0, -0.15, 0.4)); burp_cloud(o, src, t, g, 1.0); fly_vb(o, src, (2.6, 2.6, 0.0), t, g + .1, 0.4, YEL, 0.8, 0.4)
    crowd(o, grid(5, 1, 1.5, 1.5, 0.0, -0.8, seed=10), t, face=VSHOCK, seed=100)
    return o, cam((0.3, 1.9, 4.9), (0, 1.3, 1.5), (0.3, 1.8, 4.4), (0, 1.3, 1.5), k_(t, L5 - .1, W_GONE), fov=48, t=t), ROOM, {}
def s11(t):   # Gone.: the yellow bubble zips into the nozzle, schloop
    o = []; alley(o, t)
    Hd, M, P, nm = mayor(o, 0.6, -0.5, t, SMUG, yaw=-0.5, suck=1.0)
    fly_vb(o, (-3.0, 1.6, 2.5), nmouth(nm), t, W_GONE - .15, 0.3, YEL, 0.8, 0.2)
    dingfx(o, nmouth(nm), t, W_GONE + .15, 0.8)
    return o, cam((-1.5, 1.6, 3.6), pt(nm), (-1.3, 1.6, 3.2), pt(nm), k_(t, W_GONE - .1, W_AND5), fov=50, t=t), ROOM, {}
def s12(t):   # And the baby is furious.: close on the furious baby, fists shaking, tape on its mouth
    o = []; alley(o, t)
    Hd, M = baby(o, 0.0, 0.0, t, ANGRY, dict(aL=-2.4 + 0.3 * math.sin(t * 22), aR=-2.4 - 0.3 * math.sin(t * 22), eL=1.2, eR=1.2, sL=0.4, sR=0.4), taped=True)
    return o, cam((0.1, 1.75, 2.3), (0, 1.55, 0.0), (0.1, 1.7, 2.0), (0, 1.55, 0.0), k_(t, W_AND5 - .1, L6), fov=46, t=t, shake=0.02), ROOM, {}
def s13(t):   # So everybody bowls...: overhead, everybody tiptoes and rolls balls in total silence, tape on every mouth
    o = []; alley(o, t)
    for i, x in enumerate(LANES):
        u = ((t - L6) * 0.5 + i * 0.27) % 1.0; bball(o, (x, 0.3, 0.5 - 15.0 * u), BALLC[i], 0.27, -u * 30)
    sp = grid(7, 2, 1.5, 1.5, 0.0, 3.8, seed=13)
    crowd(o, sp, t, fn=lambda i, x, z: dict(face=SIDEEYE, jump=0.06 * abs(math.sin(t * 5 + i)), lean=0.1), seed=130)
    crowd_tape(o, sp, 130)
    return o, cam((0.0, 6.2, 10.0), (0, 0.5, -3.0), (0.0, 6.0, 9.2), (0, 0.5, -3.0), k_(t, L6 - .1, W_SUPER), fov=58, t=t), ROOM, {}
def s14(t):   # ...super quietly.: a kid on tiptoe slides a ball down the lane as slow as possible, everybody holds their breath
    o = []; alley(o, t)
    Hd, M, P = body(o, 'kid2', 1.5, 1.4, t, SIDEEYE, dict(aR=0.6, eR=0.2, lean=0.35, lL=-0.4, lR=0.6), yaw=math.pi)
    bball(o, (1.6, 0.3, 0.6 - 1.0 * k_(t, W_SUPER, L7)), PINKC, 0.26)
    sp = grid(4, 1, 1.5, 1.5, -1.5, -0.8, seed=14); crowd(o, sp, t, face=SCARED, seed=140); crowd_tape(o, sp, 140)
    return o, cam((2.0, 2.3, 6.8), (1.4, 0.9, -0.6), (1.9, 2.2, 6.3), (1.4, 0.9, -0.6), k_(t, W_SUPER - .1, L7), fov=52, t=t), ROOM, {}
def s15(t):   # But me? I'm a player.: low angle, Milo leans on the ball return, cool, SMUG
    o = []; alley(o, t)
    milo(o, 0.0, 3.4, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, lean=-0.06), nood=HAM)
    crowd(o, grid(5, 1, 1.6, 1.5, 0.0, 0.8, seed=15), t, face=SIDEEYE, seed=150)
    return o, cam((0.5, 0.8, 7.6), (0.0, 2.3, 3.4), (0.45, 0.85, 7.2), (0.0, 2.35, 3.4), k_(t, L7 - .1, W_PLAYERS), fov=58, t=t), ROOM, {}
def s16(t):   # Players talk smooth.: close, finger guns, GRIN, a glint
    o = []; alley(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2, lean=-0.08), nood=SIDEEYE)
    rayburst(o, pt(Hd, (0.2, 0.25, 0.4)), t, X('smooth') + .1, C('#FFFFFF'), 0.7, 0.4)
    return o, close((0.0, 0.0), 3.4, 2.9, k_(t, W_PLAYERS - .1, N1), t, h=2.2), ROOM, {}
def s17(t):   # Noodle: "Bro."
    o = []; alley(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s18(t):   # Don't.: Noodle on Milo's shoulder slaps both paws over Milo's mouth
    o = []; alley(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, VSHOCK, dict(aR=-0.4), nood=HAMSHOUT if talking(t, W_DONT, W_DONT + .5) else HAMFLAT, narms=1.2, nscale=0.75)
    for q in (-1, 1): sph(o, Hd @ T(q * 0.1, -0.17, 0.4) @ S(0.08, 0.06, 0.05), CREAM, 0.25)
    return o, close((0.0, 0.0), 3.0, 2.6, k_(t, W_DONT - .1, L9), t, h=2.25), ROOM, {}
def s19(t):   # Then Mayor Hush rolled in: the doors swing open, the mayor rolls in standing on a giant bowling ball
    o = []; alley(o, t); u = k_(t, L9 - .1, W_GIANT); z = -6.0 + 7.0 * u
    bball(o, (0.0, 1.0, z), INK, 1.0, u * 8)
    Hd, M, P, nm = mayor(o, 0.0, z, t, SMUG, dict(lL=0.2 * math.sin(t * 8), lR=-0.2 * math.sin(t * 8), aL=-0.8), y=1.95)
    sp = grid(6, 1, 1.7, 1.5, 0.0, 3.4, seed=19); crowd(o, [(x, z_) for x, z_ in sp if abs(x) > 1.6], t, face=VSHOCK, seed=190)
    return o, cam((0.4, 0.7, 6.0), (0, 3.2, -1.0), (0.4, 0.75, 5.6), (0, 3.4, -1.0), k_(t, L9 - .1, W_GIANT), fov=62, t=t, shake=0.03), ROOM, {}
def s20(t):   # ...with a giant vacuum on his back.: from behind, the yellow tank, he revs the nozzle, VROOM, the crowd's hair blows
    o = []; alley(o, t)
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, GRIN, yaw=math.pi * 0.82, suck=pulse(t, X('back', W_GIANT), .6))
    dingfx(o, pt(M, (0, 2.4, -0.7)), t, X('vacuum') + .1, 1.4)
    return o, cam((-1.2, 3.0, -4.2), (0, 2.1, 0.0), (-1.1, 2.9, -3.7), (0, 2.1, 0.0), k_(t, W_GIANT - .1, L10), fov=56, t=t, shake=0.03 * pulse(t, X('back', W_GIANT), .5)), ROOM, {}
def s21(t):   # Every jar on his belt: close on the belt of glowing jars
    o = []; alley(o, t)
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, SMUG, glow=1.0 + 0.6 * pulse(t, X('jar') + .1, .4))
    return o, cam((0.3, 1.25, 2.9), (0, 1.0, 0.6), (0.25, 1.2, 2.4), (0, 1.0, 0.6), k_(t, L10 - .1, W_SOMEB), fov=46, t=t), ROOM, {}
def s22(t):   # ...had somebody's voice inside.: the crowd gasps; one jar rattles and squeaks
    o = []; alley(o, t)
    sp = grid(6, 2, 1.5, 1.5, 0.0, 0.0, seed=22); crowd(o, sp, t, fn=lambda i, x, z: dict(face=(VSHOCK, SCARED)[i % 2], lean=-0.1, arms=0.4 * (i % 3 == 0)), seed=220)
    crowd_tape(o, sp, 220, lambda i: i % 3 == 1)
    return o, cam((0.3, 2.6, 6.5), (0, 2.0, -0.5), (0.3, 2.6, 6.0), (0, 2.0, -0.5), k_(t, W_SOMEB - .1, L11), fov=52, t=t), ROOM, {}
def s23(t):   # A pin fell over. Click.: close at the pin deck, a single pin with a face wobbles and tips over
    o = []; alley(o, t, pins_up=False); g = W_CLICK
    for j, (dx, dz) in enumerate(PINXY):
        if j == 4: pin(o, T(1.5 + dx, 0.1, -16.6 + dz) @ RZ(0.2 * math.sin(t * 14) * (t < g - .3) + 1.5 * k_(t, g - .3, g)), VSHOCK if t > g - .3 else HAPPY)
        else: pin(o, T(1.5 + dx, 0.1, -16.6 + dz), (HAPPY, GRIN)[j % 2])
    for x in (-4.5, -1.5, 4.5): pins(o, x, -16.6, t, seed=1)
    return o, cam((1.8, 1.3, -13.6), (1.5, 0.7, -17.2), (1.75, 1.25, -14.0), (1.5, 0.7, -17.2), k_(t, L11 - .1, W_HE), fov=46, t=t, shake=0.02 * pulse(t, g, .2)), ROOM, {}
def s24(t):   # He even took the pin's voice.: the nozzle sweeps in, the pin's tiny voice zips up into it; tape on the pin
    o = []; alley(o, t, pins_up=False)
    for j, (dx, dz) in enumerate(PINXY):
        if j == 4:
            M = T(1.5 + dx, 0.1, -16.6 + dz) @ RZ(1.5); pin(o, M, SAD)
            src = pt(M, (0, 0.8, 0.1)); fly_vb(o, src, (2.4, 2.0, -14.4), t, X('took') - .05, 0.35, VCOL[4], 0.5, 0.2)
            if t > X('took') + .2:
                for q in (-1, 1): box(o, M @ T(0, 0.75, 0.1) @ RZ(q * 0.35), 0.07, 0.02, 0.01, TAPE, 0.01, 0.2)
        else: pin(o, T(1.5 + dx, 0.1, -16.6 + dz), SCARED)
    nm = aim((2.4, 2.0, -14.4), (-0.4, -0.8, -0.6))
    cone(o, nm @ T(0, 0, -0.22) @ RX(-1.5708) @ S(0.24, 0.26, 0.24), C('#7A7A88'), 0.6); cyl(o, nm @ RX(1.5708) @ S(0.25, 0.03, 0.25), C('#7A7A88'), 0.6)
    cyl(o, nm @ T(0, 0, .02) @ RX(1.5708) @ S(0.2, 0.02, 0.2), INK, 0.3, 1.5, shadow=False)
    for i in range(10): sph(o, T(*bez(pt(nm, (0, 0, -0.5)), (2.8, 3.2, -13.4), (2.5, 3.6, -11.0), i / 9)) @ S(0.1), HOSE, 0.4)
    return o, cam((1.0, 1.6, -13.2), (1.6, 1.0, -16.6), (1.1, 1.6, -13.6), (1.6, 1.0, -16.6), k_(t, W_HE - .1, L12), fov=50, t=t), ROOM, {}
def dan(o, x, z, t, face=GRIN, per=0.45, fire=0.0, ballx=0.55, cracks=0.0):
    Hd, M, P = body(o, 'dan', x, z, t, face, dict(aR=-0.6 - 0.5 * abs(math.sin(t * math.pi / per)), eR=0.4, sR=0.15, bounce=0.04 * abs(math.sin(t * math.pi / per))))
    headband(o, Hd); bball(o, (x + ballx, drib(t, per), z + 0.35), BLUE, 0.27, t * 6, fire, t)
    for i in range(int(6 * cracks)): box(o, T(x + ballx + 0.5 * math.cos(i), 0.08, z + 0.35 + 0.5 * math.sin(i)) @ RY(i), 0.4, 0.01, 0.025, INK, 0.01, 0.2, shadow=False)
    return Hd
def s25(t):   # Then Dan dribbled his bowling ball.: Dan dribbles the heavy bowling ball like a basketball, GRIN
    o = []; alley(o, t)
    dan(o, 0.0, 1.0, t, GRIN, 0.5, cracks=k_(t, W_DRIB, W_WAY))
    crowd(o, grid(5, 1, 1.6, 1.5, 0.0, -1.2, seed=25), t, face=SCARED, seed=250)
    return o, cam((0.6, 2.4, 6.0), (0.2, 1.6, 1.0), (0.5, 2.3, 5.5), (0.2, 1.6, 1.0), k_(t, L12 - .1, W_WAY), fov=52, t=t, shake=0.02), ROOM, {}
def s26(t):   # Way too loud.: close on the ball slamming the floor, the floor cracks, people cover their ears, the nozzle turns
    o = []; alley(o, t)
    dan(o, 0.0, 0.0, t, STAR, 0.35, cracks=1.0)
    sp = grid(4, 1, 1.6, 1.5, 0.0, -2.0, seed=26); crowd(o, sp, t, face=WINCE, arms=1.0, seed=260)
    return o, cam((1.4, 0.7, 3.0), (0.55, 0.6, 0.35), (1.3, 0.7, 2.7), (0.55, 0.6, 0.35), k_(t, W_WAY - .1, HU), fov=52, t=t, shake=0.05), ROOM, {}
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def s27(t):   # HUSS 1: low angle, Dan dribbles so hard the bowling ball catches fire, the alley shakes
    o = []; alley(o, t)
    dan(o, 0.0, 0.0, t, STAR, 0.45, fire=1.0, cracks=1.0)
    return o, cam((0.6, 0.6, 4.2), (0.2, 2.0, 0.0), (0.55, 0.65, 3.8), (0.2, 2.0, 0.0), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s28(t):   # HUSS 2: overhead, the whole alley bobs; every pin on every lane jumps
    o = []; alley(o, t, pins_up=False); b = 0.35 * abs(math.sin(t * math.pi / 0.45))
    for x in LANES:
        for dx, dz in PINXY: pin(o, T(x + dx, 0.1 + b, -16.6 + dz), GRIN)
    dan(o, 0.0, 1.5, t, STAR, 0.45, fire=1.0)
    sp = grid(7, 2, 1.5, 1.5, 0.0, 4.0, seed=28); crowd(o, sp, t, fn=lambda i, x, z: dict(face=GRIN, jump=b * 0.7, tilt=0.1 * math.sin(t * 7 + i)), seed=280)
    return o, cam((0.0, 6.3, 10.0), (0, 0.5, -4.0), (0.0, 6.1, 9.2), (0, 0.5, -4.0), k_(t, HU2 - .1, HU3), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s29(t):   # HUSS 3: Milo bobs his head, Noodle bounces; behind them the mayor turns his nozzle towards Dan
    o = []; alley(o, t)
    milo(o, 0.0, 2.0, t, GRIN, dict(tilt=0.15 * math.sin(t * math.pi / 0.45), bounce=0.08 * abs(math.sin(t * math.pi / 0.45))), nood=GRIN, narms=1.0)
    mayor(o, 2.3, -1.6, t, SIDEEYE, yaw=-0.6)
    return o, close((0.0, 2.0), 4.6, 4.0, k_(t, HU3 - .1, FW1), t, h=2.3, yaw=-0.15, shake=huss_shake(t) * 0.6), ROOM, {}
def s30(t):   # Fwoop.: the nozzle sucks the dribble sound off the ball, the fire goes out, the ball drops dead
    o = []; alley(o, t); g = FW1
    Hd, M, P = body(o, 'dan', 0.0, 0.0, t, VSHOCK if t > g + .1 else STAR, dict(aR=-1.0, eR=0.4))
    headband(o, Hd); bball(o, (0.55, max(0.27, drib(t, 0.45) * (1 - k_(t, g, g + .2))), 0.35), BLUE, 0.27, fire=1 - k_(t, g, g + .15), t=t)
    Hm, Mm, Pm, nm = mayor(o, 2.6, -0.6, t, GRIN, yaw=-1.2, suck=1.0)
    fly_vb(o, (0.55, 0.8, 0.35), nmouth(nm), t, g, 0.3, ORANGE, 0.9, 0.4)
    return o, cam((0.6, 2.2, 6.2), (1.2, 1.6, 0.0), (0.5, 2.2, 5.8), (1.2, 1.6, 0.0), k_(t, FW1 - .1, W_DANS), fov=54, t=t), ROOM, {}
def s31(t):   # Dan's dribble went in a jar.: close on a new jar with an orange bubble bouncing up and down; Dan cries behind
    o = []; alley(o, t)
    R = T(0.0, 1.2, 0.8) @ S(3.0)
    cyl(o, R @ T(0, 0.13, 0) @ S(0.085, 0.13, 0.085), GLASS, 0.95, 0.15); cyl(o, R @ T(0, 0.28, 0) @ S(0.07, 0.03, 0.07), C('#A0673A'), 0.3)
    sph(o, R @ T(0, 0.04 + 0.16 * (1 - abs(1 - 2 * ((t / 0.3) % 1))), 0.06) @ S(0.05), ORANGE, 0.3, 2.0, shadow=False)
    Hd, M, P = body(o, 'dan', -0.9, -0.8, t, CRY, dict(aL=-0.3, aR=-0.3), yaw=0.3, taped=True); headband(o, Hd)
    return o, cam((0.2, 2.2, 4.2), (-0.3, 1.8, 0.2), (0.2, 2.1, 3.8), (-0.3, 1.8, 0.2), k_(t, W_DANS - .1, L14), fov=48, t=t), ROOM, {}
def s32(t):   # The vacuum got so hungry,: the tank swells and growls, glowing; the mayor's eyes go wide, STAR
    o = []; alley(o, t); g = k_(t, L14, W_IT14)
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, STAR, tank=1.0 + 0.6 * g, yaw=math.pi * 0.85, suck=g)
    return o, cam((-0.8, 2.4, -4.4), (0, 2.3, 0.0), (-0.75, 2.4, -3.9), (0, 2.4, 0.0), k_(t, L14 - .1, W_IT14), fov=56, t=t, shake=0.04 * g), ROOM, {}
def s33(t):   # ...it sucked up the music,: musical notes stream out of the speakers into the nozzle
    o = []; alley(o, t)
    Hd, M, P, nm = mayor(o, 1.8, 0.0, t, GRIN, yaw=-0.9, tank=1.6, suck=1.0)
    for q in (-1, 1): box(o, T(-2.6, 1.0 + q * 0.0, -1.0 + q * 1.3), 0.5, 1.0, 0.5, INK, 0.1, 0.4); sph(o, T(-2.1, 1.3, -1.0 + q * 1.3) @ S(0.3, 0.3, 0.12), C('#4A4A55'), 0.6)
    notes_fly(o, (-2.0, 1.4, -1.0), nmouth(nm), t, W_IT14 - .1, 10, 0.6)
    return o, cam((0.0, 2.2, 6.4), (0.0, 1.6, -0.6), (0.0, 2.2, 5.8), (0.0, 1.6, -0.6), k_(t, W_IT14 - .1, W_THE14), fov=54, t=t, shake=0.03), ROOM, {}
def s34(t):   # ...the bowling balls...: every ball flies off the racks into the nozzle, the tank bulges
    o = []; alley(o, t, rack=False)
    Hd, M, P, nm = mayor(o, 1.2, 4.0, t, STAR, yaw=math.pi * 0.95, tank=1.8, suck=1.0)
    for i in range(12):
        a = ((LANES[i % 4] * 0.67) // 1 * 1.0, 1.3, 2.6 - 0.4 * (i % 3)); a = ((-3.0, 0.0, 3.0)[i % 3], 1.3, 2.6 - 0.4 * (i // 3 % 3))
        u = k_(t, W_THE14 - .1 + 0.06 * i, W_THE14 + .45 + 0.06 * i)
        if u < 1: bball(o, arc_p(a, nmouth(nm), u * u, 1.0), BALLC[i % 7], 0.22 * (1 - 0.5 * u), t * 8)
    return o, cam((-1.0, 3.4, -3.4), (0.6, 1.6, 3.0), (-0.9, 3.3, -3.0), (0.6, 1.6, 3.0), k_(t, W_THE14 - .1, W_AND14), fov=60, t=t, shake=0.04), ROOM, {}
def s35(t):   # ...and the moon.: outside at night, the hose bursts out of the roof, the moon stretches and slurps into it
    o = []; outside(o, t, k_(t, W_MOON - .2, HEL - .1))
    return o, cam((0.2, 1.5, 19.0), (2.0, 10.0, -8.0), (0.2, 1.7, 18.0), (2.2, 10.8, -8.0), k_(t, W_AND14 - .1, HEL), fov=62, t=t, shake=0.05 * k_(t, W_MOON, HEL)), NIGHT, {}
def s36(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; alley(o, t); return ncu(o, t, HEL, L15 - .3, ROOM, HELLY, flat=True, d0=1.6, d1=1.35)
def s37(t):   # Then the mayor came for me.: low angle, the mayor stomps at the camera, giant tank, nozzle first
    o = []; alley(o, t); u = k_(t, L15 - .1, L16); z = -2.0 + 2.0 * u
    mayor(o, 0.0, z, t, ANGRY, walk(t, 7, 0.4), tank=1.8, suck=0.6)
    return o, cam((0.4, 0.6, 4.8), (0, 2.6, -1.0), (0.4, 0.65, 4.4), (0, 2.7, -1.0), k_(t, L15 - .1, L16), fov=62, t=t, shake=0.03 * abs(math.sin(t * 7))), ROOM, {}
def s38(t):   # I stayed cool.: close, Milo leans back, SMUG, lips pressed, sweat drop
    o = []; alley(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, lean=-0.08), nood=SCARED)
    sph(o, Hd @ T(0.32, 0.15 - 0.2 * ((t * 1.5) % 1), 0.33) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3)
    return o, close((0.0, 0.0), 3.3, 2.9, k_(t, L16 - .1, W_NOT16), t, h=2.2), ROOM, {}
def s39(t):   # Not one sound.: Milo zips his lips with two fingers; the nozzle hovers right next to his face
    o = []; alley(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, SMUG, dict(aR=-1.9, eR=1.6, sR=-0.1), nood=SCARED)
    nm = aim(pt(Hd, (0.85, 0.0, 0.3)), (-1, 0, -0.2))
    cone(o, nm @ T(0, 0, -0.22) @ RX(-1.5708) @ S(0.24, 0.26, 0.24), C('#7A7A88'), 0.6); cyl(o, nm @ RX(1.5708) @ S(0.25, 0.03, 0.25), C('#7A7A88'), 0.6)
    cyl(o, nm @ T(0, 0, .02) @ RX(1.5708) @ S(0.2, 0.02, 0.2), INK, 0.3, 1.2, shadow=False)
    for i in range(8): sph(o, T(*bez(pt(nm, (0, 0, -0.5)), pt(Hd, (2.0, 0.4, -0.3)), pt(Hd, (2.6, -0.2, -1.4)), i / 7)) @ S(0.1), HOSE, 0.4)
    return o, close((0.0, 0.0), 3.1, 2.8, k_(t, W_NOT16 - .1, N2), t, h=2.2, yaw=0.12), ROOM, {}
def s40(t):   # Noodle: "Bro." (whispering)
    o = []; alley(o, t); return ncu(o, t, N2, N2 + .4, ROOM, face0=SCARED)
def s41(t):   # Your chain.: close on Milo's chain; Noodle points at it
    o = []; alley(o, t)
    Hd, M, P = milo(o, 0.0, 0.0, t, SMUG, nood=HAMSHOUT if talking(t, W_YOUR, W_YOUR + .9) else HAM, narms=1.4, nscale=0.75)
    return o, cam((0.25, 1.85, 2.4), (0.0, 1.65, 0.0), (0.2, 1.8, 2.1), (0.0, 1.65, 0.0), k_(t, W_YOUR - .1, L18), fov=46, t=t), ROOM, {}
def s42(t):   # My gold chain jingled.: the chain swings, sparkles, jingle; Milo's eyes go wide
    o = []; alley(o, t); g = W_JINGLED
    Hd, M, P = milo(o, 0.0, 0.0, t, VSHOCK if t > g else SMUG, dict(tilt=0.12 * math.sin(t * 18) * (t > g - .2), lean=0.05), nood=VSHOCK)
    for k in range(3): rayburst(o, pt(M, (-0.1 + 0.12 * k, 1.55, 0.4)), t, g + 0.1 * k, YEL, 0.35, 0.3)
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, L18 - .1, FW2), t, h=2.0), ROOM, {}
def s43(t):   # Fwoop.: the nozzle slurps Milo's gold voice out of his mouth
    o = []; alley(o, t)
    Hd, M, P = milo(o, -0.8, 0.0, t, VSHOCK, dict(lean=0.18 * pulse(t, FW2 + .05, .4), aL=-1.0, aR=-1.0), yaw=0.4, nood=VSHOCK)
    Hm, Mm, Pm, nm = mayor(o, 1.6, -0.6, t, STAR, yaw=-1.0, tank=1.8, suck=1.0)
    fly_vb(o, pt(Hd, (0, -0.15, 0.45)), nmouth(nm), t, FW2 - .02, 0.3, GOLD, 1.0, 0.2)
    return o, cam((0.2, 2.3, 5.6), (0.3, 2.0, -0.2), (0.2, 2.3, 5.2), (0.3, 2.0, -0.2), k_(t, FW2 - .1, W_MY18), fov=52, t=t, shake=0.04 * pulse(t, FW2, .3)), ROOM, {}
def s44(t):   # My voice was gone.: tape X on Milo's mouth, CRY; a gold jar clicks onto the mayor's belt behind
    o = []; alley(o, t)
    milo(o, 0.0, 0.0, t, CRY, dict(aL=-0.3, aR=-0.3), nood=SAD, taped=True)
    return o, close((0.0, 0.0), 3.1, 2.8, k_(t, W_MY18 - .1, L19), t, h=2.2), ROOM, {}
def s45(t):   # But a player doesn't need a voice.: low angle, Milo flips his jacket collar up, SMUG again (tape still on)
    o = []; alley(o, t)
    milo(o, 0.0, 2.0, t, SMUG, dict(aL=-2.6, eL=2.0, aR=-2.6, eR=2.0, sL=0.3, sR=0.3), nood=SIDEEYE, taped=True)
    mayor(o, 2.0, -3.5, t, SMUG, yaw=-0.3, tank=1.8)
    return o, cam((0.5, 0.8, 6.0), (0.0, 2.3, 2.0), (0.45, 0.85, 5.6), (0.0, 2.35, 2.0), k_(t, L19 - .1, W_I19), fov=60, t=t), ROOM, {}
def s46(t):   # I grabbed a ball.: no balls left... Milo grabs Noodle, who rolls up into a fuzzy ball and winks
    o = []; alley(o, t, rack=False); g = W_GRAB
    Hd, M, P = milo(o, 0.0, 0.0, t, GRIN, dict(aR=-1.3, eR=0.6, sR=0.1), nood=None, taped=True)
    if t < g + .1: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(0.7), {'face': HAM, 'arms': 0.3}, t=t)
    else: nball(o, pt(M, (0.55, 1.45, 0.62)), t, 0.0, GRIN, 0.3)
    poof(o, pt(M, (0.6, 1.6, 0.6)), t, g + .05, 0.6)
    return o, close((0.0, 0.0), 3.4, 3.0, k_(t, W_I19 - .1, L20), t, h=2.0), ROOM, {}
def s47(t):   # I rolled it right between his legs.: floor-level camera behind the mayor's legs, the Noodle ball rolls at us
    o = []; alley(o, t); u = k_(t, L20, W_LEGS + .35)
    mayor(o, 1.5, -1.0, t, SMUG, dict(lL=0.3, lR=-0.3), tank=1.8)
    nball(o, (1.5, 0.3, 4.0 - 6.0 * u), t, -u * 25, STAR, 0.3); speedlines(o, (1.5, 0.35, 4.0 - 6.0 * u), t)
    return o, cam((2.2, 0.8, 4.4), (1.5, 0.9, -0.8), (2.15, 0.75, 4.1), (1.5, 0.9, -0.8), k_(t, L20 - .1, STR), fov=56, t=t), ROOM, {}
def s48(t):   # Strike!: the Noodle ball curves up and slams the vacuum tank: KABOOM, pins of light, the tank cracks
    o = []; alley(o, t); g = STR + .05
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, VSHOCK if t > g else SMUG, yaw=math.pi * 0.9, tank=1.8 + 0.3 * pulse(t, g, .3), suck=1.0)
    u = k_(t, STR - .25, g); nball(o, lerp3((0.4, 0.3, -3.2), pt(M, (0, 1.9, -1.15)), u), t, u * 20, STAR, 0.3)
    dingfx(o, pt(M, (0, 2.0, -1.0)), t, g, 2.0); dingfx(o, pt(M, (0, 2.0, -1.0)), t, g + .12, 1.4, CYAN)
    return o, cam((-1.2, 2.2, -4.6), (0, 1.9, 0.0), (-1.1, 2.2, -4.2), (0, 2.0, 0.0), k_(t, STR - .1, W_AND21), fov=58, t=t, shake=0.09 * pulse(t, g, .4)), ROOM, {'flash': .35 * pulse(t, g, .12)}
def s49(t):   # ...and it blew backwards!: the nozzle blows, the mayor rockets up to the ceiling, every voice bursts out of the jars
    o = []; alley(o, t); u = k_(t, W_AND21, L22)
    Hd, M, P, nm = mayor(o, 0.0, 0.0, t, YELL, dict(aL=-2.6, aR=-2.6, lL=0.5, lR=-0.5), y=4.2 * eout(u), tank=1.8, nz_d=((0.6, 1.0 + 4.2 * eout(u), 0.9), (0, -1, 0.15)), soot=True)
    for i in range(10):
        a = i * 0.628; vb(o, (math.cos(a) * 3.0 * u, 1.5 + 4.2 * eout(u) * 0.6 + math.sin(a) * 2.0 * u, 0.5), VCOL[i % 6], 0.7, t)
    poof(o, (0.6, 0.6, 1.0), t, W_AND21 + .1, 2.0, col=C('#D8D8E8'))
    return o, cam((0.4, 2.0, 8.0), (0, 3.6, 0.0), (0.4, 2.0, 7.4), (0, 4.2, 0.0), k_(t, W_AND21 - .1, L22), fov=60, t=t, shake=0.05), ROOM, {}
def s50(t):   # Every voice flew home.: bubbles stream back into the mouths of the crowd, everybody's tape pops off
    o = []; alley(o, t)
    sp = grid(7, 2, 1.5, 1.6, 0.0, 1.0, seed=50); g = L22
    crowd(o, sp, t, fn=lambda i, x, z: dict(face=STAR if t > g + 0.06 * i + .4 else NEUTRAL, arms=1.0 * (t > g + 0.06 * i + .4)), seed=500)
    crowd_tape(o, sp, 500, lambda i: t < g + 0.06 * i + .4)
    for i, (x, z) in enumerate(sp):
        p, s = mini_head(i + 500, x, z); fly_vb(o, (x * 0.3, 6.0, -3.0), (p[0], p[1] - 0.1, p[2] + 0.4), t, g + 0.06 * i - .05, 0.45, VCOL[i % 6], 0.6, 0.8)
    return o, cam((0.3, 3.4, 9.0), (0, 2.2, -0.5), (0.3, 3.2, 8.4), (0, 2.2, -0.5), k_(t, L22 - .1, W_THE22), fov=56, t=t), ROOM, {}
def s51(t):   # The bunny got his back first.: the bunny on the ball return, a bubble pops into him, he takes a giant breath
    o = []; alley(o, t, ret0=True)
    sc = 1.5 + 0.2 * k_(t, W_BUNNY, PAT); bunny(o, T(0, 1.37, 2.6) @ S(sc), t, HAM, 0.5)
    fly_vb(o, (2.5, 3.5, 0.0), (0.0, 1.37 + 0.68 * sc, 2.6 + 0.3), t, W_THE22, 0.4, PINKC, 0.6, 0.5)
    return o, cam((0.3, 2.5, 6.8), (0, 2.2, 2.6), (0.25, 2.5, 6.2), (0, 2.3, 2.6), k_(t, W_THE22 - .1, PAT), fov=50, t=t), ROOM, {}
def s52(t):   # PATRYK!: the bunny screams, the whole alley jumps, pins fly on every lane
    o = []; alley(o, t, hit_lane=2, hit_t=PAT + .1, ret0=True)
    crowd(o, grid(7, 2, 1.5, 1.5, 0.0, 0.5, seed=52), t, fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))), seed=520)
    bunny(o, T(0, 1.37, 2.6) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 2.8, 3.0), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 2.6, 8.2), (0.0, 2.3, 2.0), (0.0, 2.6, 7.6), (0.0, 2.4, 2.0), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False, hole=True, keep=True):
    alley(o, t)
    sp = [(x, z) for x, z in grid(7, 4, 1.5, 1.6, 0.0, 4.5, seed=54) if not (hole and abs(x) < 1.3 and z > 3.0) and not (pot is not None and x > 1.7 and z > 1.5)]
    crowd(o, sp, t, fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH, YELL)[i % 4], arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i)), seed=540)
    if pot: potato(o, T(3.0, 1.0, 2.6) @ S(1.2), t, 1.0)
def s53(t):   # Everybody yelled at once: party, confetti, Milo dancing, voice bubbles everywhere
    o = []; party(o, t); confetti(o, (0, 6.0, 3.0), t - L24 + .2, n=70, seed=5, spread=7)
    milo(o, 0.0, 5.2, t, STAR, dance(t, 0.0, YELL), nood=STAR, narms=1.0)
    return o, cam((0.5, 3.2, 12.6), (0, 2.0, 3.5), (0.4, 3.0, 12.0), (0, 2.0, 3.5), k_(t, L24 - .1, W_POT), fov=56, t=t), ROOM, {}
def s54(t):   # ...and the potato sang: Papa Frita pops up out of the ball return
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(3.0, 1.0 - 3.0 * (1 - up), 2.6) @ S(1.2), t, .5)
    return o, cam((2.4, 4.3, 7.4), (3.0, 3.6, 2.6), (2.4, 4.3, 7.9), (3.0, 3.7, 2.6), k_(t, W_POT, PAPA), fov=54, t=t), ROOM, {}
def s55(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 6.0, 2.0), t - PAPA, n=90, seed=6, spread=7)
    milo(o, -1.0, 3.6, t, STAR, dance(t, 1.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((0.4, 2.8, 10.0), (0.8, 2.6, 2.5), (0.3, 2.8, 9.4), (0.8, 2.7, 2.5), k_(t, PAPA, PAPA + 1.1), fov=56, t=t), ROOM, {}
def s56(t):
    o = []; party(o, t, pot=True, hole=False); confetti(o, (0, 6.0, 3.0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 6.3, 11.5), (0, 1.0, 1.0), (0, 6.1, 10.8), (0, 1.2, 1.0), k_(t, PAPA + 1.2, PAPA + 2.3), fov=56, t=t), ROOM, {}
def s57(t):   # Milo and Noodle dance
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, 5.0), t - PAPA - 1, n=60, seed=8, spread=6)
    milo(o, 0.0, 5.2, t, STAR, dance(t, 0.5, GRIN), nood=STAR, narms=1.0)
    return o, close((0.0, 5.2), 4.4, 3.8, k_(t, PAPA + 2.3, L26), t, h=2.4), ROOM, {}
def s58(t):   # But I got the wrong voice back.: close, Milo opens his mouth, a tiny pink baby bubble pops in, CONFUSED
    o = []; party(o, t); g = W_WRONG
    Hd, M, P = milo(o, 0.0, 5.2, t, VSHOCK if t > g + .2 else STAR, nood=SIDEEYE)
    fly_vb(o, (-2.5, 3.0, 3.5), pt(Hd, (0, -0.15, 0.4)), t, L26 + .05, 0.5, C('#FF9FC8'), 0.5, 0.5)
    return o, close((0.0, 5.2), 3.3, 2.9, k_(t, L26 - .1, W_THE26), t, h=2.2), ROOM, {}
def s59(t):   # The baby's.: the baby in the stroller now has Milo's smooth gold voice: shades, SMUG, finger gun
    o = []; party(o, t)
    Hd, M = baby(o, 0.0, 3.2, t, SMUG, dict(aR=-1.5, eR=0.3, sR=0.2))
    for sd in (-1, 1): box(o, Hd @ T(sd * 0.155, 0.05, 0.352), 0.14, 0.08, 0.022, C('#0E0E12'), 0.03, 1.0)
    rayburst(o, pt(Hd, (0.2, 0.1, 0.4)), t, W_THE26 + .3, GOLD, 0.6, 0.4)
    return o, cam((0.2, 1.8, 6.0), (0, 1.4, 3.2), (0.2, 1.75, 5.5), (0, 1.4, 3.2), k_(t, W_THE26 - .1, N3), fov=46, t=t), ROOM, {}
def s60(t):   # Noodle: "Bro."
    o = []; alley(o, t); return ncu(o, t, N3, N3 + .4, ROOM, flat=True)
def s61(t):   # Say something.: Noodle on Milo's shoulder nudges him; Milo takes a breath, cheeks puff
    o = []; party(o, t)
    milo(o, 0.0, 5.2, t, WINCE, dict(squash=1.0 + 0.04 * k_(t, W_SAY, L28)), nood=HAMSHOUT if talking(t, W_SAY, W_SAY + 1.0) else HAMFLAT, narms=1.3, nscale=0.75)
    return o, close((0.0, 5.2), 3.0, 2.7, k_(t, W_SAY - .1, L28), t, h=2.25), ROOM, {}
def s62(t):   # I burped. The mayor heard me.: a huge green burp; behind Milo the sooty mayor pops up, nozzle aimed, SMUG
    o = []; party(o, t); g = W_BURPED; up = back(k_(t, W_HEARD - .5, W_HEARD))
    Hd, M, P = milo(o, -0.5, 5.2, t, VSHOCK, dict(aL=-1.0, aR=-1.0), yaw=0.2, nood=VSHOCK)
    burp_cloud(o, pt(Hd, (0, -0.15, 0.45)), t, g, 0.8)
    mayor(o, 1.4, 3.6, t, SMUG, y=-2.6 * (1 - up), yaw=-0.5, tank=1.0, soot=True, suck=pulse(t, W_BEC, .4))
    return o, cam((0.2, 2.5, 9.4), (0.5, 2.4, 4.0), (0.2, 2.5, 8.9), (0.5, 2.5, 4.0), k_(t, L28 - .1, W_BEC), fov=50, t=t, shake=0.03 * pulse(t, g, .3)), ROOM, {}
def s63(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_MAYOR - .1, s02), (W_VOICE1 - .1, s03), (L2 - .1, s04), (W_THE2 - .1, s05), (L3 - .1, s06), (W_NOW3 - .1, s07),
        (L4 - .1, s08), (W_NOW4 - .1, s09), (L5 - .1, s10), (W_GONE - .1, s11), (W_AND5 - .1, s12), (L6 - .1, s13), (W_SUPER - .1, s14),
        (L7 - .1, s15), (W_PLAYERS - .1, s16), (N1 - .1, s17), (W_DONT - .1, s18), (L9 - .1, s19), (W_GIANT - .1, s20), (L10 - .1, s21),
        (W_SOMEB - .1, s22), (L11 - .1, s23), (W_HE - .1, s24), (L12 - .1, s25), (W_WAY - .1, s26), (HU - .08, s27), (HU2 - .08, s28),
        (HU3 - .08, s29), (FW1 - .1, s30), (W_DANS - .1, s31), (L14 - .1, s32), (W_IT14 - .1, s33), (W_THE14 - .1, s34), (W_AND14 - .1, s35),
        (HEL - .1, s36), (L15 - .1, s37), (L16 - .1, s38), (W_NOT16 - .1, s39), (N2 - .1, s40), (W_YOUR - .1, s41), (L18 - .1, s42),
        (FW2 - .1, s43), (W_MY18 - .1, s44), (L19 - .1, s45), (W_I19 - .1, s46), (L20 - .1, s47), (STR - .1, s48), (W_AND21 - .1, s49),
        (L22 - .1, s50), (W_THE22 - .1, s51), (PAT - .08, s52), (L24 - .1, s53), (W_POT - .1, s54), (PAPA - .08, s55), (PAPA + 1.2, s56),
        (PAPA + 2.3, s57), (L26 - .1, s58), (W_THE26 - .1, s59), (N3 - .1, s60), (W_SAY - .1, s61), (L28 - .1, s62), (W_BEC - .1, s63)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['ONE SOUND', '= LOSE YOUR VOICE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['one', 'sound,'], ['voice.'], ['bowling', 'night,'], ['loudest'], ['sneezed.'], ['jar.'], ['ouch.'], ['waves.'],
               ['burped.'], ['Gone.'], ['furious.'], ['super', 'quietly.'], ['player.'], ['smooth.'], ["Don't."], ['Mayor', 'Hush'],
               ['giant', 'vacuum'], ['Click.'], ["pin's", 'voice.'], ['Way', 'too', 'loud.'], ['Fwoop.'], ['hungry,'], ['music,'],
               ['bowling', 'balls...'], ['moon.'], ['for', 'me.'], ['cool.'], ['Not', 'one', 'sound.'], ['Your', 'chain.'], ['jingled.'],
               ['gone.'], ['grabbed', 'a', 'ball.'], ['between', 'his', 'legs.'], ['Strike!'], ['backwards!'], ['flew', 'home.'],
               ['bunny'], ['yelled'], ['potato'], ['wrong', 'voice'], ["baby's."], ['Say', 'something.'], ['burped.'], ['heard', 'me.'],
               ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 48
