"""Episode 40 (the open-air movie night on the snowy main street, red cinema seats, a giant screen): in this town, stand up, and
whoever takes your seat gets your life. Frame 1: Milo's big face in the front row, the whole street seated behind him facing us;
FIRST_HIT 0.3 s: the kid next to Milo pops up, another kid slides into his seat, ZAP, their clothes and hair swap.
Montage: Grandma stood up to sneeze, a baby sat down, now the baby owns her house; the baker stood up, a pigeon sat down and now runs
the bakery; the mailman never stands, he rides a chair with wheels; at the movies nobody stands, not even to pee. Milo (player skin):
middle seat, best seat; Noodle: "Bro. You drank three sodas." One-off rival Sneaky Sid crawls under the seats and waits for somebody
to jump; the monster on the screen roars, Milo jumps, ZAP: Sid gets Milo's jacket, chain and house (Sid's head on the player body),
Milo gets Sid's bow tie and broken bike. Dan dribbles down the aisle so loud everybody jumps ({huss} at 30.9 s, inside the story):
three hundred people sit down in the wrong seats, Grandma gets the pigeon's life, the baker gets a baby bottle; the monster climbs out
of the screen and takes a seat ({helly}). Noodle: "Bro. Sit in the movie." Milo dives into the screen, sits on the monster's throne,
ZAP: he is the monster; he roars, Sid jumps and drops his popcorn, Noodle hops in, ZAP: Noodle gets the jacket and chain. The bunny
calls everybody ({patryk}), everybody sits back down, the potato sings ({papa_fritas}); Noodle: "Bro. I'm the player now."
Milo is still the monster in the movie, because... -> line 1. One-off rival, Noodle wins, the hero loses (stuck in the movie)."""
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
VELVET = C('#C8283C'); VELD = C('#8E1B2B'); STEEL = C('#9AA0AC'); WOOD = C('#8B5A2B'); PURP = C('#7B4BD8'); PURPL = C('#B69BFF')
GREY = C('#8E95A3'); GREYL = C('#C9CED8'); ORANGE = C('#F29A2E'); BLACK = C('#17171C'); BOLT = C('#FFF27A')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['sid'] = dict(CHARS['kid1'], shirt=C('#7FA83A'), pants=C('#8B6A3E'), shoes=C('#5A3A20'), hair=C('#D9552B'), hairstyle='messy', face=SIDEEYE, sleeve='long')
CHARS['baby'] = dict(CHARS['kid1'], shirt=C('#9FD8FF'), pants=C('#9FD8FF'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='none', face=GRIN, scale=0.55)
CHARS['babygran'] = dict(CHARS['granny'], scale=0.55)
DUSK = dict(ENV_GOLD)
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_SEAT = X('seat'); L2 = X('Your'); W_HAM = X('hamster.'); L3 = X('Grandma'); W_A3 = X('A', L3); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_A4 = X('A', L4); W_NOW4 = X('Now', W_A4); L5 = X('The', W_NOW4 + .3); W_HE5 = X('He', L5); L6 = X('At')
W_NOT6 = X('Not', L6); L7 = X('But'); W_MID = X('Middle'); N1 = X('Bro.'); W_THREE = X('three', N1); L9 = X('Then'); L10 = X('He', L9)
L11 = X('The', L10); W_I11 = X('I', L11); ZAP1 = X('Zap!'); W_HE12 = X('He', ZAP1); L13 = X('I', W_HE12); W_BIKE = X('broken', L13)
L14 = X('So', L13); W_EVB14 = X('everybody', L14); HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1)
L15 = X('Three', HU3); W_WRONG = X('wrong', L15); L16 = X('Grandma', L15); W_THE16 = X('The', L16); L17 = X('Then', W_THE16); W_TOOK = X('took', L17)
HEL = X('What'); N2 = X('Bro.', HEL); W_MOVIE2 = X('movie.', N2); L19 = X('I', N2); W_SAT19 = X('sat', L19); ZAP2 = X('Zap!', L19)
L20 = X('I', ZAP2 + .3); W_SID20 = X('Sid', L20); L21 = X('Noodle', L20); ZAP3 = X('Zap!', L21); W_HE21 = X('He', ZAP3)
L22 = X('The', W_HE21); W_CALLED = X('called', L22); PAT = X('Patryk!'); L23 = X('Everybody', PAT); W_POT = X('potato', L23); PAPA = X('Papa')
N3 = X('Bro.', PAPA); L24 = X('And', N3); W_STILL = X('still', L24); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
SIT = dict(lL=-1.45, lR=-1.45, kL=1.45, kR=1.45)
SY = -0.45                                          # root height of a seated person (hips on the seat)

def seat(o, x, z, crushed=0.0, glow=0.0):
    """red cinema seat facing +z (the camera side)"""
    M = T(x, 0, z) @ S(1, 1 - 0.7 * crushed, 1)
    box(o, M @ T(0, 0.42, 0.02), 0.42, 0.07, 0.38, VELVET, 0.08, 0.35)
    box(o, M @ T(0, 0.92, -0.38), 0.42, 0.52, 0.08, VELVET, 0.1, 0.35); box(o, M @ T(0, 0.92, -0.47), 0.44, 0.54, 0.03, VELD, 0.03, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.47, 0.6, -0.02), 0.05, 0.05, 0.36, VELD, 0.04, 0.4); box(o, M @ T(q * 0.47, 0.3, -0.02), 0.04, 0.3, 0.04, STEEL, 0.03, 0.6)
    if glow > 0: box(o, M @ T(0, 0.5, 0.02), 0.44, 0.02, 0.4, GOLD, 0.02, 0.9, 1.5 * glow, shadow=False)
ROWS = [0.0, -1.7, -3.4, -5.1, -6.8, -8.5]
COLS = [-4.6, -3.65, -2.7, -1.75, -0.85, 0.85, 1.75, 2.7, 3.65, 4.6]
MILO_X, MILO_Z = -0.85, 0.0
def seats_all(o, skip=(), crushed=None):
    for z in ROWS:
        for x in COLS:
            if (x, z) in skip: continue
            seat(o, x, z, crushed=(crushed or {}).get((x, z), 0.0))
def sitters(o, t, seed=0, skip=(), fn=None, rows=None, face=HAPPY):
    """townsfolk sitting in every seat (mini people, legs straight down), facing +z"""
    for j, z in enumerate(rows or ROWS):
        for i, x in enumerate(COLS):
            if (x, z) in skip: continue
            k = j * 10 + i; d = dict(face=face, yaw=0.0, y=SY)
            if fn: d.update(fn(k, x, z) or {})
            if d.pop('gone', False): continue
            mini(o, x, z, k + seed, t, **d)
def popcorn(o, M, s=1.0):
    cyl(o, M @ T(0, 0.22 * s, 0) @ S(0.16 * s, 0.22 * s, 0.16 * s), C('#FFFFFF'), 0.4)
    for q in range(4): box(o, M @ RY(q * math.pi / 4) @ T(0, 0.22 * s, 0), 0.165 * s, 0.22 * s, 0.025 * s, RED, 0.01, 0.4, shadow=False)
    for i in range(7): sph(o, M @ T(0.09 * s * math.cos(i * 0.9), (0.46 + 0.04 * (i % 3)) * s, 0.09 * s * math.sin(i * 0.9)) @ S(0.07 * s), C('#FFF1A8'), 0.2)
def popcorn_burst(o, p, t, t0, n=24):
    d = t - t0
    if d < 0: return
    for i in range(n):
        a = i * 2.4; v = 1.5 + (i % 5) * 0.4
        x = p[0] + math.cos(a) * v * d; z = p[2] + math.sin(a) * v * d * 0.6; y = p[1] + 4 * d - 6 * d * d + 0.1 * (i % 3)
        if y > 0.05: sph(o, T(x, y, z) @ S(0.07), C('#FFF1A8'), 0.2)
def soda(o, M, s=1.0):
    cyl(o, M @ T(0, 0.5 * s, 0) @ S(0.22 * s, 0.5 * s, 0.22 * s), C('#3BA8FF'), 0.5); cyl(o, M @ T(0, 1.02 * s, 0) @ S(0.24 * s, 0.03 * s, 0.24 * s), C('#FFFFFF'), 0.4)
    box(o, M @ T(0.06 * s, 1.3 * s, 0) @ RZ(-0.2), 0.025 * s, 0.3 * s, 0.025 * s, RED, 0.02, 0.4)
    box(o, M @ T(0, 0.5 * s, 0.215 * s), 0.16 * s, 0.1 * s, 0.01, C('#FFFFFF'), 0.01, 0.3, shadow=False)
def bolt(o, p0, p1, seed=0, w=0.06):
    r = random.Random(seed); n = 6; pts = [p0]
    for i in range(1, n):
        u = i / n; pts.append(tuple(p0[k] + (p1[k] - p0[k]) * u + (r.uniform(-0.35, 0.35) if k != 1 else 0) for k in range(3)))
    pts.append(p1)
    for a, b in zip(pts, pts[1:]):
        m = [(a[k] + b[k]) / 2 for k in range(3)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
        box(o, T(*m) @ RZ(math.atan2(dy, dx)), L / 2 + w, w, w, BOLT, w, 0.2, 3.0, shadow=False)
def zapfx(o, p, t, t0, s=1.0, dur=0.45):
    d = t - t0
    if d < 0 or d > dur: return
    for i in range(3): bolt(o, (p[0] + 0.6 * (i - 1) * s, p[1] + 2.6 * s, p[2]), p, seed=int(t * 30) + i, w=0.05 * s)
    rayburst(o, p, t, t0, BOLT, 1.3 * s, dur)
def sitp(extra=None): return {**SIT, **(extra or {})}
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, head=None, sit=False):
    M = T(x, (SY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, who, head or who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'sid': bowtie(o, M @ S(CHARS['sid'].get('scale', 1.0)) @ T(0, 0.92 + 0.86, 0.27) if not sit else M @ T(0, 0.92 + 0.86, 0.27))
    return Hd, M, P
def bowtie(o, M):
    for q in (-1, 1): box(o, M @ T(q * 0.09, 0, 0) @ RZ(q * 0.25), 0.08, 0.06, 0.03, RED, 0.03, 0.4, shadow=False)
    sph(o, M @ S(0.04), C('#A01E2A'), 0.4, shadow=False)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, sit=True, sidbody=False):
    """Milo (player skin); sit=True puts him in a seat; sidbody=True: Sid's green sweater + bow tie with Milo's head"""
    M = T(x, (SY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, 'sid' if sidbody else 'milo', 'milo', M, P, t)
    if sidbody: bowtie(o, M @ T(0, 0.92 + 0.86, 0.27))
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def sid(o, x, z, t, face=SIDEEYE, pose=None, yaw=0.0, sit=False, player=False, y=0.0):
    """Sneaky Sid; player=True: Sid's head on Milo's player body (he took Milo's life)"""
    M = T(x, (SY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t, 2), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, 'milo' if player else 'sid', 'sid', M, P, t)
    if not player: bowtie(o, M @ T(0, 0.92 + 0.86, 0.27))
    return Hd, M, P
def nplayer(o, root):
    """Noodle in Milo's player look: little black jacket, gold chain, shades"""
    B = root @ T(0, 0.33, 0)
    for q in (-1, 1): box(o, B @ T(q * 0.27, -0.2, 0.0), 0.1, 0.11, 0.315, BLACK, 0.05, 0.5)
    box(o, B @ T(0, -0.2, -0.06), 0.37, 0.11, 0.26, BLACK, 0.05, 0.5)
    for i in range(9): a = math.pi * (0.15 + 0.7 * i / 8); sph(o, B @ T(0.17 * math.cos(a), -0.12 - 0.1 * math.sin(a), 0.31) @ S(0.028), GOLD, 0.95, 0.3)
    box(o, B @ T(0, 0.27, 0.2), 0.27, 0.04, 0.09, BLACK, 0.03, 0.8, shadow=False)
    for q in (-1, 1): box(o, B @ T(q * 0.13, 0.27, 0.29), 0.1, 0.035, 0.01, C('#3A3A46'), 0.01, 0.9, shadow=False)
def noodle_p(o, M, t, face=HAM, arms=0.3, player=False):
    noodle(o, M, {'face': face, 'arms': arms}, t=t)
    if player: nplayer(o, M)
def pigeon(o, M, t, hat=False, flap=0.0, face_r=0.0):
    sph(o, M @ T(0, 0.45, 0) @ S(0.35, 0.3, 0.45), GREY, 0.3); sph(o, M @ T(0, 0.4, 0.12) @ S(0.25, 0.22, 0.3), C('#9AA8C8'), 0.3)
    H = M @ T(0, 0.85, 0.28) @ RY(face_r); sph(o, H @ S(0.19), GREYL, 0.3); sph(o, M @ T(0, 0.68, 0.24) @ S(0.16, 0.12, 0.14), C('#5FB89A'), 0.5)
    cone(o, H @ T(0, -0.02, 0.2) @ RX(math.pi / 2) @ S(0.06, 0.13, 0.06), ORANGE, 0.4)
    for q in (-1, 1):
        sph(o, H @ T(q * 0.11, 0.05, 0.13) @ S(0.045), C('#FFFFFF'), 0.3); sph(o, H @ T(q * 0.12, 0.05, 0.16) @ S(0.025), INK, 0.6)
        box(o, M @ T(q * 0.33, 0.5, -0.05) @ RZ(q * (0.2 + 1.0 * flap * abs(math.sin(t * 18)))) @ T(q * 0.18, 0, 0), 0.22, 0.04, 0.3, C('#7A8294'), 0.04, 0.3)
        box(o, M @ T(q * 0.12, 0.08, 0.05), 0.025, 0.1, 0.025, ORANGE, 0.02, 0.3)
    box(o, M @ T(0, 0.45, -0.5) @ RX(-0.4), 0.18, 0.04, 0.18, C('#5A6070'), 0.04, 0.3)
    if hat: cyl(o, H @ T(0, 0.2, 0) @ S(0.16, 0.08, 0.16), SNOW, 0.2); sph(o, H @ T(0, 0.36, 0) @ S(0.24, 0.15, 0.24), SNOW, 0.2)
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
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, player=False, arms=0.4):
    noodle_p(o, T(0, 1.8, 0), t, (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), arms, player)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bike(o, M, broken=True):
    for q, dz in ((-1, -0.55), (1, 0.55)):
        W_ = M @ T(0, 0.38, dz) @ (RZ(0.5) @ T(0.3, -0.1, 0) if (broken and q > 0) else np.eye(4))
        cyl(o, W_ @ RZ(math.pi / 2) @ S(0.38, 0.03, 0.38), INK, 0.3); cyl(o, W_ @ RZ(math.pi / 2) @ S(0.28, 0.035, 0.28), GREYL, 0.6)
    box(o, M @ T(0, 0.6, 0) @ RX(0.3 if broken else 0), 0.03, 0.03, 0.55, C('#2EA36B'), 0.03, 0.5); box(o, M @ T(0, 0.95, -0.25), 0.12, 0.04, 0.16, INK, 0.04, 0.3)
    box(o, M @ T(0, 1.0, 0.45) @ RZ(0.6 if broken else 0), 0.3, 0.025, 0.025, STEEL, 0.02, 0.6)
def throne(o, M):
    box(o, M @ T(0, 0.55, 0), 0.75, 0.12, 0.6, GOLD, 0.06, 0.9, 0.2); box(o, M @ T(0, 1.6, -0.55), 0.75, 1.1, 0.1, GOLD, 0.06, 0.9, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 0.8, 0.85, 0), 0.08, 0.35, 0.6, GOLD, 0.05, 0.9); sph(o, M @ T(q * 0.6, 2.75, -0.55) @ S(0.16), RED, 0.9)
    box(o, M @ T(0, 0.25, 0), 0.7, 0.25, 0.55, C('#C8283C'), 0.06, 0.4); cone(o, M @ T(0, 2.85, -0.55) @ S(0.25, 0.35, 0.1), GOLD, 0.9)
def monster(o, M, t, face=YELL, roar=0.0, arms=0.0, milo_=False, walk_=0.0):
    """big purple blocky movie monster (faces +z of M)"""
    sw = 0.4 * math.sin(t * 6) * walk_
    for q in (-1, 1):
        box(o, M @ T(q * 0.5, 0.6, 0) @ RX(q * sw) @ T(0, 0, 0), 0.32, 0.6, 0.38, PURP, 0.12, 0.3)
        for c in (-1, 0, 1): cone(o, M @ T(q * 0.5 + c * 0.14, 0.08, 0.42) @ RX(math.pi / 2) @ S(0.06, 0.14, 0.06), SNOW, 0.5)
    R = M @ RX(-0.15 * roar)
    box(o, R @ T(0, 2.0, 0), 1.0, 0.95, 0.7, PURP, 0.2, 0.3); box(o, R @ T(0, 1.85, 0.62), 0.65, 0.65, 0.12, PURPL, 0.15, 0.3)
    for q in (-1, 1):
        A = R @ T(q * 1.15, 2.6, 0) @ RZ(q * (0.3 + 1.6 * arms + 0.2 * math.sin(t * 5))) @ T(0, -0.65, 0)
        box(o, A, 0.26, 0.7, 0.3, PURP, 0.12, 0.3)
        for c in (-1, 0, 1): cone(o, A @ T(c * 0.12, -0.8, 0.12) @ RX(math.pi) @ S(0.06, 0.18, 0.06), SNOW, 0.5)
    Hd = R @ T(0, 3.55 + 0.05 * roar, 0) @ S(1 + 0.08 * roar)
    box(o, Hd, 0.75, 0.62, 0.62, PURP, 0.25, 0.3, face=face)
    for q in (-1, 1): cone(o, Hd @ T(q * 0.5, 0.75, 0) @ RZ(-q * 0.4) @ S(0.15, 0.4, 0.15), C('#FFF1C2'), 0.5)
    if milo_:
        box(o, Hd @ T(0, 0.45, 0.6), 0.62, 0.08, 0.04, BLACK, 0.03, 0.8)                     # shades pushed up
        for i in range(10): a = math.pi * (0.1 + 0.8 * i / 9); sph(o, R @ T(0.8 * math.cos(a), 2.75 - 0.55 * math.sin(a), 0.72) @ S(0.09), GOLD, 0.95, 0.3)
        for k in range(6): box(o, Hd @ T(-0.55 + 0.22 * k, 0.4, -0.3) @ RX(0.5), 0.06, 0.45, 0.06, C('#1E140E'), 0.04, 0.3)   # braids
    return Hd

# ---------- the set: open-air cinema on the snowy main street. Screen at z = +14 (facing -z), seats face +z (towards it)
SZ = 14.0
def screen(o, t, movie=True, empty=False, mon_kw=None, inside=None):
    for q in (-1, 1): box(o, T(q * 6.3, 3.0, SZ + 0.6), 0.25, 3.0, 0.25, C('#3A3A48'), 0.05, 0.4)
    box(o, T(0, 5.4, SZ + 0.3), 6.8, 3.8, 0.15, C('#22222A'), 0.08, 0.4)
    box(o, T(0, 5.4, SZ), 6.4, 3.45, 0.05, C('#2A1A5A'), 0.03, 0.2, 0.9, shadow=False)
    if not movie: return
    sph(o, T(3.6, 7.4, SZ - 0.1) @ S(0.8, 0.8, 0.05), C('#FFF6C8'), 0.2, 2.0, shadow=False)
    for i, (x, h) in enumerate(((-4.8, 2.6), (-3.6, 3.6), (-2.4, 2.2), (4.6, 3.0), (5.6, 1.8))):
        box(o, T(x, 2.0 + h / 2, SZ - 0.15), 0.55, h / 2, 0.04, C('#140C30'), 0.03, 0.2, shadow=False)
        cone(o, T(x, 2.0 + h + 0.4, SZ - 0.15) @ S(0.6, 0.6, 0.05), C('#140C30'), 0.2, shadow=False)
    box(o, T(0, 2.2, SZ - 0.2), 6.3, 0.25, 0.1, C('#3A2A6A'), 0.03, 0.2, 0.5, shadow=False)
    if inside: inside(o)
    if not empty: monster(o, T(-0.6, 2.2, SZ - 1.0) @ RY(math.pi) @ S(0.95), t, **(mon_kw or {}))
def cinema(o, t, movie=True, empty=False, mon_kw=None, seats=True, skip=(), inside=None, crushed=None):
    bright_town(o, depth=3, near=2)
    screen(o, t, movie, empty, mon_kw, inside)
    if seats: seats_all(o, skip, crushed)
    for q in (-1, 1):
        for i in range(8): sph(o, T(q * 5.4, 4.2 - 0.4 * math.sin(math.pi * i / 7), 2.0 - 1.6 * i) @ S(0.1), [C('#FFD23F'), C('#FF6FA8'), C('#3BA8FF')][i % 3], 0.6, 2.0, shadow=False)
def back_cam(t, a, b, fov=50, h=3.2, z0=8.5):
    """from the screen side: look at the audience (faces) with the town behind them"""
    return cam((0.5, h, z0), (0, 1.6, -3.0), (0.4, h - 0.2, z0 - 0.8), (0, 1.6, -3.0), k_(t, a, b), fov=fov, t=t)
def scr_cam(t, a, b, fov=56):
    """from the audience: look at the screen"""
    return cam((0.3, 2.8, -1.0), (0, 5.0, SZ), (0.2, 3.0, 0.5), (0, 5.2, SZ), k_(t, a, b), fov=fov, t=t)
def sitcrowd(o, t, seed=0, skip=(), face_fn=None, face=HAPPY):
    sitters(o, t, seed, skip=skip, fn=face_fn, face=face)

# ================= shots
SKIPM = ((MILO_X, MILO_Z), (0.85, 0.0))
def s01(t):   # FRAME 1: Milo's big face in the front row, the whole street seated behind; 0.3 s: the kid next to him pops up, ZAP swap
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); hit = t > FIRST_HIT
    sitcrowd(o, t, 10, skip=SKIPM, face_fn=lambda k, x, z: dict(face=VSHOCK if hit else [HAPPY, GRIN, SIDEEYE][k % 3]))
    up = k_(t, 0.0, 0.18)
    mini(o, 1.55, 0.35, 7 if not hit else 8, t, face=VSHOCK if hit else GRIN, y=0.25 * up, arms=0.8 * hit, yaw=-0.3)       # the one who stood up
    if hit: mini(o, 0.85, 0.0, 7, t, face=GRIN, y=SY, arms=0.6)                                                # the one who sat down (gets his clothes)
    else: mini(o, 0.55, 0.9, 8, t, face=SMUG, y=0.0, yaw=-0.2)
    milo(o, MILO_X, MILO_Z, t, VSHOCK if hit else SMUG, dict(aR=-1.3, eR=0.6, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.3, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    zapfx(o, (0.85, 1.6, 0.1), t, FIRST_HIT, 1.0)
    return o, cam((-0.35, 2.1, 5.4), (-0.25, 1.85, -1.0), (-0.35, 2.05, 5.0), (-0.25, 1.85, -1.0), k_(t, -0.2, 1.8), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), DUSK, {'flash': .16 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...whoever takes your seat gets your life: close on the winner grinning in the seat, the loser in his old shirt, zap again
    o = []; cinema(o, t)
    sitters(o, t, 30, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    mini(o, 0.0, 0.0, 7, t, face=STAR, y=SY, arms=1.0); mini(o, 1.2, 0.5, 8, t, face=CRY, arms=0.2, yaw=-0.4)
    zapfx(o, (0.0, 1.6, 0.1), t, W_SEAT - .05, 1.0)
    return o, close((0.5, 0), 5.2, 4.6, k_(t, W_SEAT - .2, L2), t, h=1.9), DUSK, {'flash': .12 * pulse(t, W_SEAT, .12)}
def house_door(o, t, x=0.0, z=-2.0, open_=1.0):
    M = T(x, 0, z); box(o, M @ T(0, 1.8, 0), 2.4, 1.8, 1.5, C('#FFB86B'), 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 1.25, 4.15, 0) @ RZ(-q * 0.62), 1.55, 0.12, 1.7, C('#C0392B'), 0.08, 0.3); box(o, M @ T(q * 1.25, 4.27, 0) @ RZ(-q * 0.62), 1.4, 0.06, 1.6, SNOW, 0.05, 0.2)
    box(o, M @ T(-0.55 + 0.5 * (1 - open_), 1.05, 1.52) @ RY(-1.3 * open_) @ T(0.5, 0, 0), 0.5, 1.05, 0.05, C('#8B4A2B'), 0.04, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 1.5, 2.4, 1.52), 0.4, 0.4, 0.04, C('#8FD0FF'), 0.03, 0.8, 0.3)
def s03(t):   # your house.: the winner walks into the loser's house and slams the door, the loser outside
    o = []; bright_town(o, depth=3, near=1); house_door(o, t, 0, -2.0, 1 - k_(t, L2 + .4, L2 + .6))
    if t < L2 + .45: mini(o, 0.0, -0.2, 7, t, face=STAR, arms=1.0)
    mini(o, 1.6, 0.8, 8, t, face=CRY, yaw=-0.5, arms=0.4 * abs(math.sin(t * 6)))
    return o, cam((1.0, 2.0, 7.6), (0.2, 1.8, -1.0), (0.9, 2.0, 6.8), (0.2, 1.9, -1.0), k_(t, L2, W_HAM), fov=48, t=t, shake=0.05 * pulse(t, L2 + .6, .3)), DUSK, {}
def s04(t):   # your hamster.: a hamster hops off the loser's shoulder onto the winner's
    o = []; bright_town(o, depth=3, near=1); u = k_(t, W_HAM - .05, W_HAM + .35)
    mini(o, -0.8, 0, 8, t, face=CRY, yaw=0.3); mini(o, 0.8, 0, 7, t, face=STAR, yaw=-0.3, arms=0.6)
    p0 = (-0.8 + 0.5, 2.0, 0.1); p1 = (0.8 - 0.5, 2.0, 0.1)
    noodle_p(o, T(p0[0] + (p1[0] - p0[0]) * u, 2.0 + 0.9 * math.sin(math.pi * u), 0.1) @ S(0.5), t, HAMSHOUT, 1.0)
    return o, close((0, 0), 5.6, 5.0, k_(t, W_HAM - .2, L3), t, h=2.1), DUSK, {}
def s05(t):   # Grandma stood up to sneeze: Grandma rises out of her seat, head back, ACHOO
    o = []; cinema(o, t); sn = X('sneeze.', L3)
    sitters(o, t, 40, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    Hd, M, P = body(o, 'granny', 0, 0.0, t, WINCE if t < sn else YELL, dict(nod=-0.4 if t < sn else 0.4, aL=-1.5, aR=-1.5, eL=1.2, eR=1.2), y=0.0)
    if t > sn: rayburst(o, pt(Hd, (0, 0, 0.6)), t, sn, C('#BFE9FF'), 1.0, 0.4)
    return o, close((0, 0), 5.6, 5.0, k_(t, L3, W_A3), t, h=2.3), DUSK, {'flash': .05 * pulse(t, sn, .1)}
def s06(t):   # a baby sat down: a baby crawls up into her seat, ZAP
    o = []; cinema(o, t, skip=((0.85, 0.0),)); u = k_(t, W_A3, W_A3 + .4)
    seat(o, 0.85, 0.0)
    body(o, 'granny', -0.9, 0.6, t, VSHOCK, dict(aL=-1.0, aR=-1.0), yaw=0.5)
    body(o, 'baby', 0.85, 0.0 + 0.6 * (1 - u), t, GRIN, sit=True, y=0.47 * (1 - u) * 0 + 0.25)
    zapfx(o, (0.85, 1.2, 0.1), t, X('sat', W_A3), 0.8)
    return o, close((0.1, 0.3), 5.4, 4.8, k_(t, W_A3, W_NOW3), t, h=1.7), DUSK, {'flash': .1 * pulse(t, X('sat', W_A3), .12)}
def s07(t):   # now the baby owns her house: the baby in Grandma's clothes and glasses waves from her porch, Grandma outside with a pacifier
    o = []; bright_town(o, depth=3, near=1); house_door(o, t, 0, -2.4, 1.0)
    Hd, M, P = body(o, 'babygran', 0.0, -0.6, t, STAR, dict(aR=-2.6, sR=0.4))
    for sx in (-1, 1): ring(o, Hd @ T(sx * 0.145, 0.03, 0.352), 0.095, C('#8A5AC8'), 0.013)
    Hg, Mg, _ = body(o, 'baby', 1.6, 0.8, t, CRY, yaw=-0.4)
    Hd2, _, _ = body(o, 'granny', -1.6, 0.9, t, CRY, dict(aL=-0.5), yaw=0.4)
    sph(o, Hd2 @ T(0, -0.12, 0.36) @ S(0.09, 0.07, 0.04), C('#FF9FB0'), 0.4)
    return o, cam((0.2, 1.6, 7.6), (0, 1.2, -0.6), (0.2, 1.5, 7.0), (0, 1.2, -0.6), k_(t, W_NOW3, L4), fov=44, t=t), DUSK, {}
def s08(t):   # the baker stood up: the baker rises with a loaf under his arm
    o = []; cinema(o, t); u = k_(t, X('stood', L4), X('up.', L4))
    sitters(o, t, 50, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    Hd, M, P = body(o, 'baker', 0, 0.3, t, GRIN, dict(aR=-0.6, eR=1.4), y=SY * (1 - u), sit=False)
    sph(o, M @ T(0.5, 1.5, 0.3) @ RZ(0.6) @ S(0.15, 0.4, 0.15), C('#E0A050'), 0.3)
    return o, close((0, 0.3), 5.6, 5.0, k_(t, L4, W_A4), t, h=2.3), DUSK, {}
def s09(t):   # a pigeon sat down: a pigeon flutters into the baker's seat, ZAP
    o = []; cinema(o, t); u = eout(k_(t, W_A4, X('sat', W_A4)))
    body(o, 'baker', -1.0, 0.9, t, VSHOCK, dict(aL=-2.4, aR=-2.4, sL=0.3, sR=0.3), yaw=0.5)
    pigeon(o, T(0.85, 0.5 + 2.5 * (1 - u), 0.0 + 1.5 * (1 - u)) @ S(1.2), t, flap=1.0 - 0.8 * u)
    zapfx(o, (0.85, 1.2, 0.1), t, X('sat', W_A4), 0.8)
    return o, close((0.0, 0.3), 5.2, 4.6, k_(t, W_A4, W_NOW4), t, h=1.7), DUSK, {'flash': .1 * pulse(t, X('sat', W_A4), .12)}
def bakery(o):
    box(o, T(0, 0.6, 0), 1.8, 0.6, 0.5, C('#C98B5A'), 0.06, 0.3); box(o, T(0, 1.24, 0), 1.9, 0.05, 0.6, C('#F2E3C6'), 0.03, 0.3)
    for i in range(5): sph(o, T(-1.4 + 0.7 * i, 1.42, 0.1) @ RZ(0.2 * i) @ S(0.28, 0.16, 0.18), C('#E0A050'), 0.3)
    box(o, T(0, 2.4, -1.4), 2.6, 2.4, 0.1, C('#FFE2B8'), 0.05, 0.2)
    for i in range(6): sph(o, T(-2.0 + 0.8 * i, 2.8, -1.25) @ S(0.25, 0.25, 0.08), C('#C98B5A'), 0.3)
def s10(t):   # now the pigeon runs the bakery: the pigeon in a chef hat behind the counter, the baker presses his face on the window
    o = []; bakery(o); pigeon(o, T(0, 1.3, -0.4) @ S(1.3), t, hat=True, flap=0.3, face_r=0.2 * math.sin(t * 4))
    Hd, M, P = body(o, 'baker', 1.9, 1.1, t, CRY, dict(aL=-1.6, eL=1.2), yaw=-0.6)
    return o, cam((0.5, 2.0, 5.6), (0.3, 1.7, 0), (0.4, 2.0, 5.0), (0.3, 1.7, 0), k_(t, W_NOW4, L5), fov=52, t=t), ENV_ROOM, {}
def office(o, M, wheels=True):
    box(o, M @ T(0, 0.55, 0), 0.4, 0.06, 0.4, BLACK, 0.06, 0.4); box(o, M @ T(0, 1.1, -0.38), 0.38, 0.5, 0.06, BLACK, 0.08, 0.4)
    cyl(o, M @ T(0, 0.3, 0) @ S(0.05, 0.25, 0.05), STEEL, 0.7)
    for i in range(5):
        a = i * 1.2566; box(o, M @ T(0.22 * math.cos(a), 0.06, 0.22 * math.sin(a)) @ RY(-a), 0.22, 0.03, 0.03, STEEL, 0.02, 0.7)
        if wheels: sph(o, M @ T(0.4 * math.cos(a), 0.05, 0.4 * math.sin(a)) @ S(0.06), INK, 0.4)
def s11(t):   # the mailman never stands: the mailman glued to his office chair at the cinema, mailbag on his lap
    o = []; cinema(o, t, skip=((0.85, 0.0),)); office(o, T(0.85, 0, 0.0))
    sitters(o, t, 60, rows=ROWS[1:], skip=(), fn=lambda k, x, z: dict(face=HAPPY))
    Hd, M, P = body(o, 'mail', 0.85, 0.0, t, SMUG, dict(aL=-0.6, aR=-0.6), sit=True, y=0.12)
    box(o, M @ T(0, 0.75, 0.55), 0.3, 0.2, 0.15, C('#7A4D2E'), 0.06, 0.3)
    return o, close((0.85, 0), 5.2, 4.6, k_(t, L5, W_HE5), t, h=1.9), DUSK, {}
def s12(t):   # he rides a chair with wheels: he zooms down the street on it, letters flying into mailboxes
    o = []; bright_town(o, depth=3, near=1); x = -3.0 + 6.0 * k_(t, W_HE5 - .1, L6)
    office(o, T(x, 0, 0) @ RY(0.0)); Hd, M, P = body(o, 'mail', x, 0.0, t, STAR, dict(aR=-2.4, sR=0.4, aL=-0.6, lean=-0.1), sit=True, y=0.12)
    for i in range(5):
        u = ((t * 1.6 + i / 5) % 1); box(o, T(x + 0.4 - 2.5 * u, 2.2 + 1.2 * math.sin(math.pi * u), 0.3 - 0.8 * u) @ RZ(u * 6), 0.2, 0.13, 0.01, SNOW, 0.01, 0.3)
    for i in range(3): box(o, T(-4.5 + 0.6 * i, 0.6 + 0.4 * i, 0.4), 0.03, 0.4, 0.03, STEEL, 0.02, 0.5)
    return o, cam((x * 0.6, 1.4, 6.0), (x, 1.5, 0), (x * 0.6, 1.4, 5.6), (x, 1.5, 0), k_(t, W_HE5, L6), fov=50, t=t), DUSK, {}
def s13(t):   # at the movies, nobody stands: wide, every seat full, everybody stiff and staring, screen glow on their faces
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitcrowd(o, t, 70, skip=((MILO_X, MILO_Z),), face_fn=lambda k, x, z: dict(face=VSHOCK if k % 2 else SIDEEYE))
    milo(o, MILO_X, MILO_Z, t, SMUG, yaw=0.0, nood=HAM)
    return o, back_cam(t, L6, W_NOT6, 52), DUSK, {}
def s14(t):   # not even to pee: close, a kid squirms in his seat, knees together, sweating
    o = []; cinema(o, t); sitters(o, t, 80, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    j = 0.05 * math.sin(t * 30)
    mini(o, 0.85 + j, 0.0, 9, t, face=WINCE, y=SY, arms=0.15, tilt=0.15 * math.sin(t * 8))
    for i in range(3): u = ((t * 2 + i / 3) % 1); sph(o, T(0.85 + 0.3 * (i - 1), 2.2 - 0.6 * u, 0.4) @ S(0.05, 0.08, 0.05), C('#8FD0FF'), 0.8, 0.4)
    return o, close((0.85, 0), 4.4, 3.9, k_(t, W_NOT6, L7), t, h=1.8), DUSK, {}
def s15(t):   # but me? I'm a player: low angle, Milo leans back in his seat, arm behind his head, popcorn
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitters(o, t, 90, rows=ROWS[1:])
    P = dict(aL=-2.6, eL=2.0, sL=0.5, aR=-0.9, eR=1.2, lean=-0.12)
    Hd, M, _ = milo(o, MILO_X, MILO_Z, t, SMUG, P, yaw=-0.1, nood=HAM)
    popcorn(o, M @ T(0.45, 0.95, 0.55), 1.0)
    return o, cam((MILO_X + 0.4, 0.8, 3.8), (MILO_X, 1.8, 0), (MILO_X + 0.3, 0.9, 3.3), (MILO_X, 1.85, 0), k_(t, L7, W_MID), fov=50, t=t), DUSK, {}
def s16(t):   # middle seat, best seat: overhead, a gold spotlight on Milo's seat in the middle of the crowd
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitcrowd(o, t, 100, skip=((MILO_X, MILO_Z),), face_fn=lambda k, x, z: dict(face=HAPPY))
    seat(o, MILO_X, MILO_Z, glow=1.0); milo(o, MILO_X, MILO_Z, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1), nood=HAM)
    for i in range(10): a = i * 0.628 + t; box(o, T(MILO_X + 0.9 * math.cos(a), 2.9 + 0.1 * math.sin(t * 5 + i), 0.9 * math.sin(a)) @ RZ(a), 0.06, 0.06, 0.02, YEL, 0.02, 0.4, 1.4, shadow=False)
    return o, cam((MILO_X + 0.5, 7.5, 6.0), (MILO_X, 1.2, -1.0), (MILO_X + 0.4, 6.6, 5.0), (MILO_X, 1.2, -1.0), k_(t, W_MID, N1), fov=50, t=t), DUSK, {}
def s17(t):   # Noodle: "Bro. You drank..."
    o = []; cinema(o, t, seats=False); return ncu(o, t, N1, W_THREE, DUSK, flat=True)
def s18(t):   # ...three sodas: three giant sodas lined up next to Milo, he squirms
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitters(o, t, 110, rows=ROWS[1:])
    Hd, M, _ = milo(o, MILO_X, MILO_Z, t, WINCE, dict(tilt=0.1 * math.sin(t * 10), aL=-0.4, aR=-0.4), nood=HAMFLAT)
    n = 1 + int(3 * k_(t, W_THREE - .1, W_THREE + .5)); n = min(n, 3)
    for i in range(n): soda(o, T(MILO_X + 0.75 + 0.45 * i, 0.0, 0.5 + 0.1 * i), 1.0)
    return o, close((MILO_X + 0.5, 0), 4.6, 4.0, k_(t, W_THREE - .2, L9), t, h=1.75), DUSK, {}
def s19(t):   # then Sneaky Sid crawled under the seats: floor-level camera, Sid crawls between the seat legs
    o = []; cinema(o, t); x = -3.2 + 3.4 * k_(t, L9, L10)
    sitters(o, t, 120, rows=ROWS[:3], fn=lambda k, x_, z: dict(face=HAPPY))
    Hd, M, P = sid(o, x, 1.0, t, SIDEEYE, dict(lean=0.9, aL=-1.5 + 0.4 * math.sin(t * 10), aR=-1.5 - 0.4 * math.sin(t * 10), lL=-1.2, lR=-1.2, kL=2.4, kR=2.4, nod=-0.6), yaw=0.5, y=-0.55)
    return o, cam((x + 0.6, 0.9, 4.8), (x, 0.9, 0.6), (x + 0.5, 0.9, 4.4), (x, 0.9, 0.6), k_(t, L9, L10), fov=52, t=t), DUSK, {}
def s20(t):   # he waits for you to jump: Sid peeks up behind Milo's seat, rubbing his hands, SIDEEYE
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitters(o, t, 130, rows=ROWS[1:], skip=((MILO_X, -1.7),))
    milo(o, MILO_X, MILO_Z, t, SMUG, dict(aL=-0.8, aR=-0.8), nood=HAM, yaw=0.0)
    Hd, M, P = sid(o, MILO_X + 0.15, -0.75, t, SIDEEYE if (t * 3) % 2 < 1 else SMUG, dict(aL=-1.3, eL=1.5, aR=-1.3, eR=1.5, sL=-0.25, sR=-0.25), y=-0.05)
    return o, close((MILO_X + 0.3, -0.3), 4.8, 4.2, k_(t, L10, L11), t, h=2.05, yaw=-0.15), DUSK, {}
def s21(t):   # the monster roared: on the screen, the monster ROARS, the audience hair flies back
    o = []; cinema(o, t, mon_kw=dict(face=YELL, roar=pulse(t, X('roared.', L11), .5) + 0.3, arms=0.6))
    return o, cam((0.2, 3.4, 5.5), (-0.6, 5.2, SZ), (0.2, 3.6, 7.0), (-0.6, 5.4, SZ), k_(t, L11, W_I11), fov=50, t=t, shake=0.06 * pulse(t, X('roared.', L11), .5)), DUSK, {'flash': .1 * pulse(t, X('roared.', L11), .1)}
def s22(t):   # I jumped up: Milo shoots out of his seat, popcorn everywhere
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); sitters(o, t, 140, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    seat(o, MILO_X, MILO_Z); u = k_(t, W_I11, W_I11 + .2)
    milo(o, MILO_X, MILO_Z + 0.3, t, VSHOCK, dict(aL=-2.8, aR=-2.8, sL=0.4, sR=0.4), y=0.9 * math.sin(math.pi * min(1, u * 1.2)) * (u < 0.95) + 0.0, sit=False, nood=VSHOCK, narms=1.0)
    popcorn_burst(o, (MILO_X + 0.4, 1.4, 0.5), t, W_I11 + .05)
    return o, close((MILO_X, 0.2), 5.8, 5.2, k_(t, W_I11, ZAP1), t, h=2.4, shake=0.04 * pulse(t, W_I11, .3)), DUSK, {}
def s23(t):   # ZAP! Sid sat in my seat: Sid slides into the seat, lightning
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); seat(o, MILO_X, MILO_Z); u = eout(k_(t, ZAP1 - .1, ZAP1 + .1))
    sitters(o, t, 150, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    hit = t > X('sat', ZAP1)
    sid(o, MILO_X + 0.9 * (1 - u), MILO_Z, t, GRIN, sit=True, player=hit)
    milo(o, MILO_X - 1.0, MILO_Z + 0.9, t, VSHOCK, dict(aL=-2.0, aR=-2.0), sit=False, sidbody=hit, nood=VSHOCK, narms=1.0, yaw=0.5)
    zapfx(o, (MILO_X, 1.6, 0.1), t, ZAP1, 1.2); zapfx(o, (MILO_X - 1.0, 2.0, 1.0), t, X('sat', ZAP1), 1.0)
    return o, close((MILO_X - 0.5, 0.3), 6.0, 5.4, k_(t, ZAP1 - .1, W_HE12), t, h=2.0, shake=0.06 * pulse(t, ZAP1, .3)), DUSK, {'flash': .3 * pulse(t, ZAP1, .15)}
def s24(t):   # he got my jacket, my chain, my house: Sid in the player look, shades, chain flashing, a house key on his finger
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); seat(o, MILO_X, MILO_Z); sitters(o, t, 160, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    Hd, M, P = sid(o, MILO_X, MILO_Z, t, STAR, dict(aR=-1.6, eR=1.0, sR=0.2, aL=-0.5), sit=True, player=True)
    for kk, w in enumerate(('jacket,', 'chain,', 'house.')):
        tw = X(w, W_HE12); rayburst(o, pt(M, (0.0, 1.5 + 0.35 * kk, 0.4)), t, tw, YEL, 0.8, 0.3)
    hp = pt(M, (0.75, 1.9, 0.5)); box(o, T(*hp) @ RZ(t * 6), 0.06, 0.18, 0.02, GOLD, 0.03, 0.9, 0.5)
    return o, close((MILO_X, 0), 4.4, 3.8, k_(t, W_HE12, L13), t, h=1.75), DUSK, {}
def s25(t):   # I got his bow tie and broken bike: Milo in Sid's green sweater + bow tie, CRY, the broken bike falls apart
    o = []; bright_town(o, depth=3, near=1)
    milo(o, 0, 0, t, CRY, dict(aL=-0.3, aR=-0.3), sit=False, sidbody=True, nood=SAD)
    bike(o, T(1.3, 0, 0.4) @ RY(0.4), broken=t > W_BIKE + .1)
    return o, close((0.5, 0.2), 5.4, 4.8, k_(t, L13, L14), t, h=1.9), DUSK, {'sat': 0.7}
def aisle_folks(o, t, seed=170, face=VSHOCK, jump=0.0, standing=False):
    sitters(o, t, seed, fn=lambda k, x, z: dict(face=face, y=(0.0 if standing else SY) + jump * abs(math.sin(t * 9 + k)), arms=0.8 if standing else 0.0))
def s26(t):   # so Dan dribbled down the aisle: Dan comes down the middle between the seats
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); per = 0.45; z = -7.0 + 6.0 * k_(t, L14, W_EVB14)
    aisle_folks(o, t, 170, SIDEEYE)
    body(o, 'dan', 0, z, t, GRIN, {**walk(t, 6, 0.3), 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per)}); ballp(o, (0.65, drib(t, per), z + 0.4))
    return o, cam((0.2, 3.4, 4.6), (0, 1.5, z), (0.2, 3.2, 4.0), (0, 1.5, z), k_(t, L14, W_EVB14), fov=50, t=t), DUSK, {}
def s27(t):   # everybody jumped: the whole cinema leaps out of the seats at once
    o = []; cinema(o, t); j = t > W_EVB14 + .15
    aisle_folks(o, t, 180, VSHOCK, jump=0.5 if j else 0.0, standing=j)
    return o, back_cam(t, W_EVB14, HU, 54), DUSK, {'flash': .1 * pulse(t, W_EVB14 + .15, .1)}
def huss_room(o, t, per=0.45):
    cinema(o, t, mon_kw=dict(face=GRIN, arms=0.8))
    sitters(o, t, 200, fn=lambda k, x, z: dict(face=GRIN if k % 2 else STAR, y=0.3 * abs(math.sin(t * math.pi / per + k)), arms=0.5, gone=(k % 4 == 0)))
    for k, z in enumerate(ROWS):
        for i, x in enumerate(COLS):
            if (k * 10 + i) % 3 == 0: ballp(o, (x + 0.4, drib(t + 0.05 * i, per), z + 0.4), 0.22)
def s28(t):   # HUSS 1: Dan low angle in the aisle, dribbling on the beat
    o = []; per = 0.45; huss_room(o, t, per)
    body(o, 'dan', 0, 0.8, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.8, drib(t, per), 1.3), 0.3)
    return o, cam((-0.6, 0.9, 5.8), (0.1, 2.2, 0.8), (0.5, 1.0, 5.3), (0.1, 2.3, 0.8), k_(t, HU, HU2), fov=52, t=t), DUSK, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s29(t):   # HUSS 2: the whole cinema dribbles, overhead
    o = []; huss_room(o, t)
    body(o, 'dan', 0, 0.8, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / 0.45)}); ballp(o, (0.8, drib(t, .45), 1.3), 0.3)
    return o, cam((2.5, 9.0, 7.5), (0, 1.0, -3.0), (2.2, 8.4, 6.5), (0, 1.0, -3.0), k_(t, HU2, HU3), fov=54, t=t), DUSK, {}
def s30(t):   # HUSS 3: Milo (still in Sid's sweater) dribbles too, Noodle bounces
    o = []; huss_room(o, t); per = 0.45
    milo(o, 0, 0.9, t, STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.05 * abs(math.sin(t * math.pi / per))}, sit=False, sidbody=True, nood=HAMSHOUT, narms=1.0)
    ballp(o, (0.8, drib(t, per), 1.4), 0.3)
    return o, close((0, 0.9), 5.4, 4.8, k_(t, HU3, L15), t, h=2.1), DUSK, {}
def s31(t):   # three hundred people jumped up and sat in the wrong seats: everybody drops into a seat, zaps everywhere
    o = []; cinema(o, t); d = k_(t, L15 + .3, W_WRONG)
    sitters(o, t, 210, fn=lambda k, x, z: dict(face=VSHOCK, y=SY + (0.45 - SY) * (1 - d) * (1 if (k % 3) / 3 >= d else 0.0) + 0.0))
    for k in range(8):
        tz = L15 + 0.4 + 0.15 * k; x = COLS[(k * 3) % 10]; z = ROWS[k % 6]; zapfx(o, (x, 1.5, z + 0.1), t, tz, 0.9)
    return o, back_cam(t, L15, W_WRONG, 54), DUSK, {'flash': .06 * pulse(t, W_WRONG, .1)}
def s32(t):   # ...the wrong seats: closer, zaps jump from seat to seat, people with swapped clothes and hair look at each other
    o = []; cinema(o, t); sitters(o, t, 230, rows=ROWS[:3], fn=lambda k, x, z: dict(face=[VSHOCK, CRY, SIDEEYE, WINCE][k % 4], tilt=0.2 * math.sin(k)))
    for k in range(6): zapfx(o, (COLS[2 + k], 1.5, ROWS[k % 3] + 0.1), t, W_WRONG + 0.12 * k, 0.9)
    return o, cam((0.6, 2.4, 5.6), (0, 1.6, -1.5), (0.5, 2.3, 5.0), (0, 1.6, -1.5), k_(t, W_WRONG, L16), fov=52, t=t), DUSK, {}
def s33(t):   # Grandma got the pigeon's life: Grandma perched on top of a street lamp, flapping, pecking crumbs
    o = []; bright_town(o, depth=3, near=1); cyl(o, T(0, 1.4, 0) @ S(0.08, 1.4, 0.08), C('#3A3A48'), 0.5); box(o, T(0, 2.85, 0), 0.6, 0.06, 0.6, C('#3A3A48'), 0.05, 0.5)
    Hd, M, P = body(o, 'granny', 0, 0, t, SIDEEYE, dict(aL=-0.2, aR=-0.2, sL=1.2 + 0.6 * math.sin(t * 16), sR=1.2 + 0.6 * math.sin(t * 16), nod=0.3 * abs(math.sin(t * 5)), lL=-1.2, lR=-1.2, kL=2.2, kR=2.2), y=2.6)
    for i in range(4): pigeon(o, T(-1.6 + 1.1 * i, 0, 1.0) @ RY(math.pi * (i % 2)) @ S(0.8), t + i, flap=0.0)
    return o, cam((0.4, 3.0, 6.0), (0, 3.6, 0), (0.3, 3.1, 5.4), (0, 3.7, 0), k_(t, L16, W_THE16), fov=52, t=t), DUSK, {}
def s34(t):   # the baker got a baby bottle: the baker in a bonnet sucking a giant baby bottle, CRY
    o = []; cinema(o, t, skip=((0.85, 0.0),)); seat(o, 0.85, 0.0); sitters(o, t, 240, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    Hd, M, P = body(o, 'baker', 0.85, 0.0, t, CRY, dict(aL=-1.4, eL=1.4, aR=-1.4, eR=1.4, sL=-0.2, sR=-0.2), sit=True)
    B = Hd @ T(0, -0.12, 0.42) @ RX(-1.2)
    cyl(o, B @ T(0, 0.25, 0) @ S(0.11, 0.25, 0.11), C('#FFFFFF'), 0.8, 0.1); cone(o, B @ T(0, -0.05, 0) @ RX(math.pi) @ S(0.06, 0.12, 0.06), C('#FFB088'), 0.4)
    cyl(o, B @ T(0, 0.3, 0) @ S(0.105, 0.17, 0.105), C('#FFFFFF'), 0.2, 0.5)
    return o, close((0.85, 0), 3.6, 3.0, k_(t, W_THE16, L17), t, h=1.8), DUSK, {}
def s35(t):   # then the monster climbed out of the screen: a giant purple leg steps out of the screen into the street
    o = []; u = k_(t, L17, W_TOOK); cinema(o, t, empty=True)
    monster(o, T(-0.6, 2.2 * (1 - u), SZ - 1.0 - 4.0 * u) @ RY(math.pi) @ S(0.95 + 0.4 * u), t, face=GRIN, walk_=1.0, arms=0.3)
    sitters(o, t, 250, rows=ROWS[:2], fn=lambda k, x, z: dict(face=VSHOCK, yaw=math.pi))
    return o, cam((0.3, 4.2, -10.0), (0, 3.8, SZ - 4), (0.3, 4.0, -9.0), (0, 4.0, SZ - 5), k_(t, L17, W_TOOK), fov=50, t=t, shake=0.04 * abs(math.sin(t * 6))), DUSK, {}
def s36(t):   # ...and took a seat: the monster squeezes into two seats in the front row, crushing them, popcorn in his claw
    o = []; cinema(o, t, empty=True, skip=((0.85, 0.0), (1.75, 0.0))); sq = k_(t, W_TOOK, W_TOOK + .3)
    seat(o, 0.85, 0.0, crushed=sq); seat(o, 1.75, 0.0, crushed=sq)
    sitters(o, t, 260, skip=((0.85, 0.0), (1.75, 0.0), (MILO_X, MILO_Z)), fn=lambda k, x, z: dict(face=VSHOCK))
    milo(o, MILO_X - 0.3, MILO_Z + 0.5, t, VSHOCK, dict(aL=-1.8, aR=-1.8), sit=False, sidbody=True, nood=VSHOCK, narms=1.0, yaw=0.4)
    monster(o, T(1.3, -0.5 * sq, 0.3) @ S(1.05), t, face=HAPPY, arms=0.2)
    popcorn(o, T(2.6, 2.0, 1.2), 1.8)
    return o, cam((0.4, 2.6, 8.6), (0.5, 2.8, 0.0), (0.4, 2.5, 8.0), (0.5, 2.9, 0.0), k_(t, W_TOOK, HEL), fov=54, t=t, shake=0.07 * pulse(t, W_TOOK + .25, .3)), DUSK, {}
def s37(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; cinema(o, t, seats=False, movie=False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, N2), fov=44, t=t, sway=0), DUSK, HELLY
def s38(t):   # Noodle: "Bro. Sit in the movie." (points at the screen)
    o = []; cinema(o, t, seats=False, empty=True); return ncu(o, t, N2, W_MOVIE2 + .3, DUSK, flat=True, arms=1.0)
def s39(t):   # I jumped into the screen: Milo (in Sid's sweater) runs and dives into the glowing screen
    o = []; cinema(o, t, empty=True); u = k_(t, L19, W_SAT19)
    z = 2.0 + (SZ - 2.0) * u; y = 2.5 * math.sin(math.pi * min(1, u * 1.1))
    milo(o, -0.6, z, t, STAR, {**walk(t, 8, 0.6), 'aL': -2.9, 'aR': -2.9, 'lean': 0.6 * u}, y=y, sit=False, sidbody=True, yaw=math.pi, nood=HAMSHOUT, narms=1.0)
    rayburst(o, (-0.6, 3.5, SZ - 0.2), t, W_SAT19 - .25, C('#FFFFFF'), 2.0, 0.3)
    return o, scr_cam(t, L19, W_SAT19, 56), DUSK, {'flash': .15 * pulse(t, W_SAT19 - .2, .12)}
def in_movie(o):
    throne(o, T(-0.6, 2.2, SZ - 1.2) @ RY(math.pi) @ S(1.3))
def s40(t):   # ...and sat on the monster's throne: inside the movie, Milo sits on the gold throne
    o = []; cinema(o, t, empty=True, inside=in_movie)
    milo(o, -0.6, SZ - 1.0, t, SMUG, dict(aL=-0.5, aR=-0.5), y=2.2 + 0.85 * 1.3 - 0.47 + 0.0, sit=True, sidbody=True, yaw=math.pi, nood=HAM)
    return o, cam((-0.4, 3.6, 7.5), (-0.6, 4.2, SZ), (-0.5, 3.8, 9.0), (-0.6, 4.2, SZ), k_(t, W_SAT19, ZAP2), fov=46, t=t), DUSK, {}
def s41(t):   # ZAP! I was the monster!: lightning, Milo becomes the purple monster (braids, shades and chain on), roars
    o = []; hit = t > ZAP2 + .08; cinema(o, t, empty=True, inside=in_movie)
    if hit: monster(o, T(-0.6, 2.2, SZ - 1.0) @ RY(math.pi) @ S(0.95), t, face=YELL if t > X('monster!', ZAP2) else VSHOCK, roar=0.6, arms=0.7, milo_=True)
    else: milo(o, -0.6, SZ - 1.0, t, VSHOCK, None, y=2.75, sit=True, sidbody=True, yaw=math.pi, nood=VSHOCK)
    zapfx(o, (-0.6, 4.5, SZ - 1.2), t, ZAP2, 2.2)
    return o, cam((-0.4, 3.4, 6.0), (-0.6, 4.8, SZ), (-0.5, 3.6, 7.0), (-0.6, 5.0, SZ), k_(t, ZAP2, L20), fov=50, t=t, shake=0.06 * pulse(t, ZAP2, .3)), DUSK, {'flash': .35 * pulse(t, ZAP2, .15)}
def s42(t):   # I roared: the monster-Milo roars out of the screen at the audience, their hair blows back
    o = []; cinema(o, t, mon_kw=dict(face=YELL, roar=1.0, arms=0.9, milo_=True)); sitters(o, t, 270, rows=ROWS[:3], fn=lambda k, x, z: dict(face=VSHOCK, yaw=math.pi, nod=-0.3))
    return o, cam((0.3, 2.6, 2.5), (-0.6, 5.0, SZ), (0.3, 2.8, 4.5), (-0.6, 5.2, SZ), k_(t, L20, W_SID20), fov=54, t=t, shake=0.07), DUSK, {'flash': .1 * pulse(t, L20 + .1, .1)}
def s43(t):   # Sid jumped and dropped his popcorn: Sid (player body) leaps out of the seat, popcorn explodes
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); seat(o, MILO_X, MILO_Z); sitters(o, t, 280, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    u = k_(t, W_SID20, W_SID20 + .25); j = math.sin(math.pi * min(1, u * 1.1)) * (u < 0.98)
    sid(o, MILO_X + 0.2, MILO_Z + 0.4 * u, t, VSHOCK, dict(aL=-2.8, aR=-2.8, sL=0.4, sR=0.4), y=1.0 * j, player=True)
    popcorn_burst(o, (MILO_X + 0.4, 1.5, 0.5), t, X('dropped', W_SID20))
    return o, close((MILO_X, 0.2), 4.4, 3.9, k_(t, W_SID20, L21), t, h=2.0), DUSK, {}
def s44(t):   # Noodle hopped in. ZAP!: Noodle bounces into the empty seat, lightning
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); seat(o, MILO_X, MILO_Z); sitters(o, t, 290, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    u = k_(t, L21, X('in.', L21) + .1); hit = t > ZAP3
    noodle_p(o, T(MILO_X + 1.2 * (1 - u), 0.5 + 1.2 * math.sin(math.pi * u), 0.1 + 0.8 * (1 - u)) @ S(0.9), t, STAR if hit else HAMSHOUT, 1.0, player=hit)
    sid(o, MILO_X + 1.5, MILO_Z + 1.0, t, CRY if hit else VSHOCK, dict(aL=-1.0), player=not hit, yaw=-0.5)
    zapfx(o, (MILO_X, 1.2, 0.1), t, ZAP3, 1.0)
    return o, close((MILO_X + 0.4, 0.3), 4.2, 3.6, k_(t, L21, W_HE21), t, h=1.5), DUSK, {'flash': .3 * pulse(t, ZAP3, .15)}
def s45(t):   # he got my jacket and chain: low angle, Noodle in the seat in a tiny jacket, gold chain, shades, STAR
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),)); seat(o, MILO_X, MILO_Z); sitters(o, t, 300, rows=ROWS[1:], fn=lambda k, x, z: dict(face=STAR))
    noodle_p(o, T(MILO_X, 0.5, 0.05) @ S(1.0), t, GRIN, 0.6 + 0.4 * math.sin(t * 6), player=True)
    for kk, w in enumerate(('jacket', 'chain.')): rayburst(o, (MILO_X, 0.9 + 0.3 * kk, 0.5), t, X(w, W_HE21), YEL, 0.7, 0.3)
    return o, cam((MILO_X + 0.3, 0.5, 2.6), (MILO_X, 0.95, 0), (MILO_X + 0.25, 0.55, 2.2), (MILO_X, 0.95, 0), k_(t, W_HE21, L22), fov=48, t=t), DUSK, {}
def s46(t):   # the bunny saw it all: the bunny in a seat, eyes wide
    o = []; cinema(o, t, skip=((0.85, 0.0),)); seat(o, 0.85, 0.0); sitters(o, t, 310, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    bunny(o, T(0.85, 0.5, 0.05) @ S(1.6), t, face=VSHOCK)
    return o, cam((1.0, 1.6, 4.2), (0.85, 1.3, 0), (0.95, 1.6, 3.7), (0.85, 1.3, 0), k_(t, L22, W_CALLED), fov=48, t=t), DUSK, {}
def s47(t):   # ...and called everybody: the bunny stands on the seat, paws cupped
    o = []; cinema(o, t, skip=((0.85, 0.0),)); seat(o, 0.85, 0.0); bunny(o, T(0.85, 0.5, 0.05) @ S(1.8), t, face=YELL, arm=1.0)
    return o, cam((0.95, 1.5, 3.8), (0.85, 1.4, 0), (0.9, 1.5, 3.3), (0.85, 1.4, 0), k_(t, W_CALLED, PAT), fov=48, t=t), DUSK, {}
def s48(t):   # PATRYK!: the bunny screams, the whole cinema jumps
    o = []; cinema(o, t, skip=((0.85, 0.0),)); seat(o, 0.85, 0.0)
    sitters(o, t, 320, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK, y=SY + 0.25 * abs(math.sin(t * 9 + k))))
    bunny(o, T(0.85, 0.5, 0.4) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0.85, 1.9, 0.0), t, PAT, YEL, 2.2, .5)
    return o, cam((0.85, 1.5, 4.4), (0.85, 1.6, 0.3), (0.85, 1.55, 3.4), (0.85, 1.6, 0.3), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DUSK, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=True):
    cinema(o, t, skip=((MILO_X, MILO_Z),), mon_kw=dict(face=CRY, arms=0.2, milo_=True))
    sitters(o, t, 340, skip=((MILO_X, MILO_Z), (0.85, 0.0)), fn=lambda k, x, z: dict(face=GRIN if k % 2 else STAR, arms=1., y=SY + .25 * abs(math.sin(t * 9 + k))))
    seat(o, MILO_X, MILO_Z); noodle_p(o, T(MILO_X, 0.5, 0.05), t, STAR, 1.0, player=True)
    if pot: potato(o, T(0.85, 0, 0.6) @ S(0.8), t, 1.)
def s49(t):   # everybody sat back down: zaps fly back, the right clothes come back on everybody
    o = []; cinema(o, t, skip=((MILO_X, MILO_Z),), mon_kw=dict(face=CRY, arms=0.2, milo_=True)); seat(o, MILO_X, MILO_Z)
    sitters(o, t, 10, skip=((MILO_X, MILO_Z),), fn=lambda k, x, z: dict(face=GRIN))
    noodle_p(o, T(MILO_X, 0.5, 0.05), t, STAR, 0.5, player=True)
    for k in range(8): zapfx(o, (COLS[(k * 7) % 10], 1.5, ROWS[k % 6] + 0.1), t, L23 + 0.12 * k, 0.9)
    return o, back_cam(t, L23, W_POT, 52), DUSK, {}
def s50(t):   # ...and the potato sang: Papa Frita pops up out of a seat
    o = []; cinema(o, t, skip=((0.85, 0.0),)); seat(o, 0.85, 0.0); sitters(o, t, 350, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    up = back(k_(t, W_POT - .15, W_POT + .25)); potato(o, T(0.85, -2.6 * (1 - up) + 0.3, 0.3) @ S(0.8), t, .5)
    return o, cam((0.9, 2.2, 6.0), (0.85, 2.0, 0.3), (0.9, 2.2, 5.4), (0.85, 2.1, 0.3), k_(t, W_POT - .1, PAPA), fov=46, t=t), DUSK, {}
def s51(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, back_cam(t, PAPA, PAPA + 1.5, 52, h=2.6, z0=7.0), DUSK, {}
def s52(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 9.0, 8.0), (0, 1.2, -3.0), (0, 7.6, 7.0), (0, 1.4, -3.0), k_(t, PAPA + 1.5, N3), fov=52, t=t), DUSK, {}
def s53(t):   # Noodle: "Bro. I'm the player now." (jacket, chain, shades)
    o = []; cinema(o, t, seats=False, mon_kw=dict(face=CRY, milo_=True)); return ncu(o, t, N3, X('now.', N3) + .4, DUSK, face0=GRIN, player=True)
def s54(t):   # and me? I'm still the monster in the movie: the screen, monster-Milo sits on his throne and cries, the town eats popcorn
    o = []; cinema(o, t, inside=in_movie, mon_kw=dict(face=CRY, arms=0.1, milo_=True)); sitters(o, t, 360, rows=ROWS[:1], fn=lambda k, x, z: dict(face=GRIN, yaw=math.pi))
    for i in range(4): u = ((t * 0.8 + i / 4) % 1); sph(o, T(-0.9 + 0.2 * i, 5.5 - 2.0 * u, SZ - 1.6) @ S(0.08, 0.12, 0.08), C('#8FD0FF'), 0.8, 0.5)
    return o, cam((0.2, 3.4, 4.0), (-0.6, 4.6, SZ), (0.1, 3.6, 6.5), (-0.6, 4.7, SZ), k_(t, L24, W_BEC), fov=52, t=t), DUSK, {'sat': 0.8}
def s55(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_SEAT - .2, s02), (L2 - .08, s03), (W_HAM - .08, s04), (L3 - .1, s05), (W_A3 - .08, s06), (W_NOW3 - .08, s07),
        (L4 - .1, s08), (W_A4 - .08, s09), (W_NOW4 - .08, s10), (L5 - .1, s11), (W_HE5 - .08, s12), (L6 - .1, s13), (W_NOT6 - .08, s14),
        (L7 - .1, s15), (W_MID - .08, s16), (N1 - .1, s17), (W_THREE - .1, s18), (L9 - .1, s19), (L10 - .1, s20), (L11 - .1, s21),
        (W_I11 - .08, s22), (ZAP1 - .08, s23), (W_HE12 - .08, s24), (L13 - .1, s25), (L14 - .1, s26), (W_EVB14 - .08, s27),
        (HU - .08, s28), (HU2 - .08, s29), (HU3 - .08, s30), (L15 - .1, s31), (W_WRONG - .08, s32), (L16 - .1, s33), (W_THE16 - .08, s34),
        (L17 - .1, s35), (W_TOOK - .08, s36), (HEL - .1, s37), (N2 - .1, s38), (L19 - .1, s39), (W_SAT19 - .08, s40), (ZAP2 - .08, s41),
        (L20 - .1, s42), (W_SID20 - .08, s43), (L21 - .1, s44), (W_HE21 - .08, s45), (L22 - .1, s46), (W_CALLED - .08, s47),
        (PAT - .08, s48), (L23 - .1, s49), (W_POT - .1, s50), (PAPA - .08, s51), (PAPA + 1.5, s52), (N3 - .1, s53), (L24 - .1, s54),
        (W_BEC - .1, s55)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['STAND UP', '= LOSE YOUR LIFE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['seat'], ['life.'], ['house.'], ['hamster.'], ['sneeze.'], ['baby'], ['pigeon'], ['bakery.'], ['wheels.'], ['pee.'], ['player.'],
               ['best', 'seat.'], ['sodas.'], ['Sneaky', 'Sid'], ['jump.'], ['roared.'], ['Zap!'], ['jacket,'], ['chain,'], ['bike.'], ['jumped.'],
               ['wrong', 'seats.'], ['bottle.'], ['screen'], ['throne.'], ['monster!'], ['popcorn.'], ['everybody.'], ['sang.'], ['player', 'now.'],
               ['movie.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 40
