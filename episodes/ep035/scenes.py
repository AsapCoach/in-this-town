"""Episode 35 (the snowy main street): in this town, every step you take costs one coin.
ep022/ep034 model: frame 1 = Milo big face + street crowd frozen on the spot + HOOK; FIRST_HIT 0.3 s: the kid behind Milo takes one
step and a coin pops out of his pocket. Montage: walk to school = three hundred coins; Grandma has not left her chair since July (snow on
her head); the baker hops on one foot (half coins); the mailman throws letters from his window; Dan never walks, he dribbles ({huss}).
One-off rival Penny Pockets (green visor, step clicker) and her giant piggy bank. Milo (player skin) glides in his socks: zero coins;
Noodle: "Bro is ice skating." The town copies; Penny: gliding costs ten! She takes Milo's last coins and his gold chain. The piggy bank
grows bigger than the clock tower, blocks the sun: dark at noon ({helly}). Nobody can move. Noodle saves the day: he rolls up in his
hamster ball ("Bro. Balls don't have feet."), smashes the piggy bank, coins rain. The bunny gets a coin on his nose ({patryk}). Penny
must walk to pick her coins up: every step costs her a coin, she pays everybody back. Party, potato sings ({papa_fritas}). Noodle rents
the ball out for ten coins: Noodle is rich, Milo is still broke, because... -> line 1. No mayor, one-off rival loses by her own rule."""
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

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); SNOW = C('#FFFFFF'); GOLD = C('#FFC93A')
BLUE = C('#3B7BE2'); BROWN = C('#6B4226'); PIG = C('#FF9EC4'); PIG2 = C('#FF7FB0'); GLASS = C('#BFE9FF'); STEEL = C('#C9CED8')
VISOR = C('#2FD27A'); WALLC = C('#F6D365'); CHAIRC = C('#C0392B')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
CHARS['penny'] = dict(CHARS['kid2'], shirt=C('#2FAE5A'), pants=C('#1E3A2A'), shoes=GOLD, hair=C('#E8457F'), hairstyle='pony', face=GIRL, scale=1.0)
STYLE['kidb'] = dict(stripe=C('#FFFFFF')); STYLE['penny'] = dict(badge=BADGE_STAR); STYLE['friend'] = dict(badge=BADGE_STAR, pack=C('#F2A33A'))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
DARK = dict(ENV_NIGHT, sunc=hexc('#A8B4FF', 2.3), sky=hexc('#5A6CC0', 1.0), top=hexc('#1B2A6A', 1.0), fog=hexc('#2A3A7A', 1.0))
GOLDY = dict(ENV_GOLD)
FIRST_HIT = 0.3

# ---------- word times
L1 = X('In'); W_STEP = X('step'); W_COIN = X('coin.'); L2 = X('Walk'); W_THREE = X('Three')
L3 = X('Grandma'); W_JULY = X('July.'); L4 = X('The', W_JULY); W_HE4 = X('He', L4); L5 = X('The', W_HE4); W_LET = X('letters')
L6 = X('And', W_LET); W_HE6 = X('he', L6); HU = X('Huss!'); L7 = X('Every', HU); W_PENNY = X('Penny'); W_PIGGY = X('piggy')
L8 = X('She'); CL1 = X('Click.'); CL2 = X('Click.', CL1 + .1); CL3 = X('Click.', CL2 + .1)
L9 = X('But', CL3); W_PLAYERS = X('Players'); W_WE = X('we'); L10 = X('I', W_WE); W_ZERO = X('Zero')
N1 = X('Bro', W_ZERO); L12 = X('Then', N1); L13 = X('Penny', L12); W_GLIDE = X('Gliding'); L14 = X('I', W_GLIDE); W_SHE14 = X('She', L14)
L15 = X('Her', W_SHE14); W_CLOCK = X('clock'); L16 = X('It', W_CLOCK); W_THE16 = X('The', L16); W_NOON = X('noon.')
HEL = X('What'); L17 = X('Nobody', HEL); L18 = X('Then', L17); W_HAM = X('hamster'); N2 = X('Bro.', W_HAM); W_FEET = X('feet.')
L20 = X('He', W_FEET); W_SMASH = X('smashed'); L21 = X('Coins', W_SMASH); L22 = X('The', L21); W_COIN22 = X('coin', L22)
PAT = X('Patryk!'); L23 = X('Penny', PAT); W_BUT23 = X('but', L23); L24 = X('Every', W_BUT23); W_SO = X('So', L24)
L25 = X('The', W_SO); W_EVEN = X('even', L25); PAPA = X('Papa'); N3 = X('Bro.', PAPA); W_TEN = X('Ten', N3); L27 = X('Now', W_TEN)
W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)
def hp_(M, who, P, side=1): return tuple((hand_mat(M, who, P, side) @ np.array([0, 0, 0, 1.0]))[:3])
def arcp(a, b, k, h=1.5):
    a = np.array(a, float); b = np.array(b, float); p = a + (b - a) * k; p[1] += h * 4 * k * (1 - k); return tuple(p)

import cast as _cast, world as _wd
NOCHAIN = [False]
_pt = _cast.player_torso
def _player_torso(o, Tor):
    if not NOCHAIN[0]: return _pt(o, Tor)
    n0 = len(o); _pt(o, Tor); g = tuple(_wd.GOLD)
    o[n0:] = [ob for ob in o[n0:] if tuple(ob.col) != g]      # no gold chain + pendant
_cast.player_torso = _player_torso

def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, chain=True, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    NOCHAIN[0] = not chain; Hd = person(o, 'milo', 'milo', M, P, t); NOCHAIN[0] = False
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    return Hd, M, P
def coin(o, p, a=0.0, s=1.0, half=False):
    cyl(o, T(*p) @ RY(a) @ RX(math.pi / 2) @ S(0.13 * s, 0.025 * s, 0.13 * s * (0.5 if half else 1.0)), GOLD, 0.9, 0.25)
def cpop(o, p0, t, t0, dst=None, dur=0.6, h=1.3, s=1.0, half=False):
    """the rule: a coin pops out of somebody and flies away"""
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; dst = dst or (p0[0] + 1.0, p0[1] + 0.6, p0[2] + 0.4)
    coin(o, arcp(p0, dst, eout(k), h), d * 16, s, half)
    if d < 0.2: rayburst(o, (p0[0], p0[1] + 0.1, p0[2] + 0.2), t, t0, YEL, 0.45 * s, 0.2)
def coins(o, x, z, n=30, r0=0.9, seed=4, h=0.6):
    r = random.Random(seed)
    for i in range(n):
        k = r.random(); a = r.random() * 6.28; R = (1 - k) * r0
        cyl(o, T(x + math.cos(a) * R, 0.03 + k * h, z + math.sin(a) * R) @ RX(r.uniform(-.4, .4)) @ RZ(r.uniform(-.4, .4)) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
def coinrain(o, t, t0, n=70, cx=0.0, cz=-1.0, sx=7.0, sz=6.0, top=9.0, seed=5):
    if t < t0: return
    r = random.Random(seed)
    for i in range(n):
        x = cx + r.uniform(-sx, sx); z = cz + r.uniform(-sz, sz * 0.6); y0 = top + r.uniform(0, 6); v = r.uniform(7, 11)
        y = y0 - v * (t - t0)
        if y < 0.04: cyl(o, T(x, 0.04, z) @ RY(i) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
        else: coin(o, (x, y, z), t * 9 + i)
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
def bunny(o, M, t, face=HAM):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33, 0.17) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def hball(o, c, t, roll=0.0, face=HAM, r=0.58, arms=0.5, hop=0.0, nood=True, scale=1.0):
    """Noodle in his hamster ball, ball center c (ball bottom = c.y - r)"""
    x, y, z = c; y += hop
    if nood:
        run = abs(roll) > 0.01
        noodle(o, T(x, y - r * 0.95, z) @ S(scale), {'face': face, 'arms': arms, 'bounce': 0.04 * abs(math.sin(t * 14)) if run else 0.0}, t=t)
    Bm = T(x, y, z) @ RZ(-roll)
    for ring_, Rm in enumerate((RY(0.0), RY(math.pi / 2), RX(math.pi / 2))):
        for i in range(20):
            a = 2 * math.pi * i / 20
            box(o, Bm @ Rm @ T(r * math.cos(a), r * math.sin(a), 0) @ RZ(a), 0.025 * r / 0.58, 0.1 * r / 0.58, 0.025 * r / 0.58, GLASS, 0.02, 0.95, 0.35, shadow=False)
    sph(o, T(x - r * 0.45, y + r * 0.5, z + r * 0.6) @ S(0.09 * r / 0.58, 0.06 * r / 0.58, 0.02), WHITE, 0.9, 1.4, shadow=False)
def letter(o, M):
    box(o, M, 0.22, 0.15, 0.015, WHITE, 0.01, 0.3)
    cone(o, M @ T(0, 0.05, 0.02) @ RX(math.pi / 2) @ S(0.2, 0.01, 0.1), C('#E5E5E5'), 0.3, shadow=False)
    box(o, M @ T(0.12, 0.07, 0.02), 0.04, 0.04, 0.005, RED, 0.005, 0.3, shadow=False)
def speed(o, p, t, n=10, L=1.6, dirx=1.0, seed=3, w=1.4):
    r = random.Random(seed)
    for i in range(n):
        y = p[1] + r.uniform(-w * 0.6, w * 0.8); z = p[2] + r.uniform(-0.5, 0.5); u = (t * 3 + r.random()) % 1
        box(o, T(p[0] - dirx * (0.8 + u * 2.4), y, z), L * 0.3, 0.012, 0.012, SNOW, 0.01, 0.3, 1.6, shadow=False)
def piggy(o, x, z, g, t, crack=0.0, y=0.0, yaw=0.0):
    """Penny's giant pink piggy bank (height ~2 g)"""
    P = T(x, y, z) @ RY(yaw) @ S(g) @ RZ(0.03 * math.sin(t * 2))
    sph(o, P @ T(0, 1.05, 0) @ S(1.1, 0.85, 0.82), PIG, 0.75, 0.05)
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(o, P @ T(sx * 0.55, 0.22, sz * 0.4) @ S(0.18, 0.22, 0.18), PIG2, 0.6)
        cone(o, P @ T(sx * 0.45, 1.78, 0.25) @ RZ(-sx * 0.3) @ S(0.2, 0.3, 0.12), PIG2, 0.6)
        sph(o, P @ T(sx * 0.3, 1.38, 0.68) @ S(0.075), INK, 0.8); sph(o, P @ T(sx * 0.32, 1.42, 0.735) @ S(0.025), WHITE, 0.6, 1.0, shadow=False)
        sph(o, P @ T(sx * 0.08, 1.02, 0.95) @ S(0.045, 0.07, 0.02), C('#B8406E'), 0.5)
    cyl(o, P @ T(0, 1.02, 0.86) @ RX(math.pi / 2) @ S(0.3, 0.09, 0.24), PIG2, 0.6)
    box(o, P @ T(0, 1.9, -0.05), 0.32, 0.03, 0.06, INK, 0.02, 0.3)
    tor(o, P @ T(0, 1.15, -0.85) @ RY(math.pi / 2) @ S(0.12), PIG2, 0.6)
    if crack > 0:
        for i in range(6): box(o, P @ T(-0.4 + 0.16 * i, 1.05 + 0.25 * math.sin(i * 2.1), 0.84) @ RZ(0.8 * (-1) ** i), 0.012, 0.18 * crack, 0.01, INK, 0.005, 0.2, shadow=False)
def shards(o, x, z, g, t, t0, n=26, seed=3):
    """the piggy bank bursts: pink shards fly out"""
    d = max(0.0, t - t0); r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); b = r.uniform(0.2, 1.2); v = r.uniform(3, 7) * g / 3
        px = x + math.cos(a) * v * d; pz = z + math.sin(a) * v * d * 0.6; py = max(0.08, g * (1 + b * 0.6) + v * b * d - 4.9 * d * d)
        box(o, T(px, py, pz) @ RY(i + d * 7) @ RX(d * 9 + i), 0.22 * g / 3, 0.18 * g / 3, 0.05 * g / 3, PIG if i % 2 else PIG2, 0.04, 0.6)
def penny(o, x, z, t, face=GIRL, pose=None, yaw=0.0, click=None, y=0.0, g=1.0):
    P0 = dict(aR=-1.25, eR=0.7, sR=0.05)
    M = T(x, y, z) @ RY(yaw) @ S(g); P = {**idle(t, x), 'face': face, **P0, **(pose or {})}; Hd = person(o, 'penny', 'penny', M, P, t)
    box(o, Hd @ T(0, 0.3, 0.2), 0.43, 0.025, 0.32, VISOR, 0.03, 0.8, 0.25)                    # green dealer visor
    box(o, Hd @ T(0, 0.3, -0.02), 0.41, 0.04, 0.38, C('#1E7A46'), 0.03, 0.4)
    Hm = hand_mat(M, 'penny', P, 1); pr = pulse(t, click, 0.15) if click is not None else 0.0
    box(o, Hm @ T(0, -0.02, 0.12), 0.08, 0.11, 0.06, STEEL, 0.03, 0.9)                       # step clicker
    sph(o, Hm @ T(0, 0.1 - 0.03 * pr, 0.12) @ S(0.045), RED, 0.6)
    return Hd, M, P
def armchair(o, M):
    box(o, M @ T(0, 0.35, 0), 0.75, 0.35, 0.6, CHAIRC, 0.12, 0.3); box(o, M @ T(0, 1.15, -0.5), 0.75, 0.6, 0.15, CHAIRC, 0.12, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.7, 0.75, 0), 0.12, 0.25, 0.6, CHAIRC, 0.1, 0.3)
SEAT = dict(lL=-1.5, lR=-1.5, kL=1.5, kR=1.5)
def winwall(o, M, col=WALLC):
    """a house front with an open window (opening x -0.75..0.75, y 1.55..2.85)"""
    for q in (-1, 1): box(o, M @ T(q * 2.3, 2.0, 0), 1.55, 2.0, 0.12, col, 0.03, 0.2)
    box(o, M @ T(0, 0.78, 0), 0.76, 0.78, 0.12, col, 0.03, 0.2); box(o, M @ T(0, 3.43, 0), 0.76, 0.58, 0.12, col, 0.03, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 0.8, 2.2, 0.08), 0.06, 0.72, 0.06, WHITE, 0.02, 0.3)
    box(o, M @ T(0, 1.5, 0.14), 0.95, 0.06, 0.16, WHITE, 0.02, 0.3); box(o, M @ T(0, 2.9, 0.08), 0.86, 0.06, 0.06, WHITE, 0.02, 0.3)
    box(o, M @ T(0, 0.0, 0.0), 4.0, 0.02, 2.0, C('#C49A6C'), 0.01, 0.1)
def queue(o, t, n=6, x0=2.0, z0=-0.6, dx=0.95, face=GRIN, seed=0):
    for i in range(n):
        mini(o, x0 + i * dx, z0 - 0.35 * i, i + seed, t, yaw=-1.2, face=face, arms=0.3)
P1 = grid(7, 4, 1.45, 1.4, z0=-2.6, seed=3)
KID = (-1.3, -0.9)
def frozen(o, t, spots=P1, face=SCARED, seed=0):
    crowd(o, spots, t, lambda i, x, z: dict(face=[SCARED, SIDEEYE, WINCE, SAD][(i + seed) % 4], tilt=0.06 * math.sin(i * 3), arms=0.15), seed=seed)
def kid_step(o, t, x, z, t0, who='kidb', yaw=0.3):
    """the kid takes one step; at t0 a coin pops out of his pocket"""
    k = k_(t, t0 - 0.25, t0); P = dict(lL=-0.5 * math.sin(math.pi * k), lR=0.3 * math.sin(math.pi * k), aL=0.4 * k, aR=-0.4 * k)
    Hd, M, P2 = body(o, who, x, z + 0.35 * k, t, GRIN if t < t0 - 0.05 else (VSHOCK if t < t0 + 0.8 else CRY), P, yaw)
    cpop(o, (x + 0.3, 1.0, z + 0.4), t, t0, (x + 0.9, 3.3, z + 1.8), 0.8, 0.8, 1.9)
    return Hd

# ================= shots
def s01(t):   # FRAME 1: Milo's big face; the whole street frozen on the spot; the kid behind him takes one step -> a coin pops out at 0.3 s
    o = []; bright_town(o); frozen(o, t, P1[3:])
    kid_step(o, t, KID[0], KID[1], FIRST_HIT)
    milo(o, 0.45, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.3, 2.75, 5.2), (0.05, 2.25, 0), (0.3, 2.7, 4.6), (0.05, 2.2, 0), k_(t, -0.2, 1.0), fov=50, t=t, shake=0.04 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # every step you take: three people walk toward us, a coin pops out on every step
    o = []; bright_town(o); frozen(o, t, grid(6, 2, 1.6, 1.5, z0=-4.2, seed=2))
    for i, (who, x, ph) in enumerate((('kid1', -1.5, 0.0), ('kid2', 0.0, 0.12), ('kid3', 1.5, 0.24))):
        z = -0.8 + 0.9 * (t - W_STEP); body(o, who, x, z, t, WINCE if t > W_STEP + ph else HAPPY, walk(t + ph, 8, 0.55))
        for k in range(3): cpop(o, (x + 0.3, 1.0, z + 0.35), t, W_STEP - 0.12 + ph + 0.39 * k, (x + 0.5, 3.0, z + 1.2), 0.6, 0.6, 1.6)
    return o, cam((0.2, 2.0, 6.4), (0, 1.5, -0.5), (0.1, 1.9, 5.6), (0, 1.5, -0.5), k_(t, W_STEP, W_COIN), fov=48, t=t), DAY, {}
def s03(t):   # costs one coin: one big shiny coin spins toward camera
    o = []; bright_town(o); frozen(o, t, grid(6, 2, 1.5, 1.4, z0=-3, seed=4))
    k = eout((t - W_COIN + 0.15) / 0.4); coin(o, (0.2 * (1 - k), 1.6 + 0.5 * k, -1.0 + 2.6 * k), t * 7, 3.0); rayburst(o, (0, 2.1, 1.0), t, W_COIN + .05, YEL, 1.4)
    return o, cam((0, 2.1, 4.6), (0, 2.0, 0), (0, 2.1, 4.2), (0, 2.0, 0), k_(t, W_COIN, L2), fov=46, t=t), DAY, {'flash': .15 * pulse(t, W_COIN + .05, .12)}
def s04(t):   # walk to school?: a kid with a backpack takes his first step to school, a coin pops
    o = []; bright_town(o); z = 0.4 * (t - L2)
    Hd, M, P = body(o, 'friend', 0, z, t, SHOCK if t > L2 + .45 else HAPPY, walk(t, 7, 0.45))
    for k in range(4): cpop(o, (0.3, 1.0, z + 0.4), t, L2 + 0.25 + 0.42 * k, (1.4, 2.6, z - 0.4), 0.55)
    return o, close((0, z), 4.8, 4.0, k_(t, L2, W_THREE), t, h=2.0, up=0.3, yaw=0.3), DAY, {}
def s05(t):   # three hundred coins: wide, a river of coins pours out of the kid walking down the long street, he cries
    o = []; bright_town(o); z = 0.5 - 0.8 * (t - W_THREE)
    body(o, 'friend', 0.3, z, t, CRY, {**walk(t, 7, 0.45), 'yaw': 0.0}, yaw=math.pi)
    for k in range(24): cpop(o, (0.3, 1.0, z), t, W_THREE - 0.4 + 0.045 * k, (0.3 + 2.4 * math.sin(k * 1.7), 0.05, z + 1.2 + 0.25 * k), 0.7, 1.2)
    coins(o, 0.3, z + 2.6, 50, 1.2, 4, 0.5)
    return o, cam((2.4, 3.0, 7.6), (0.3, 1.2, -2), (2.0, 3.6, 8.8), (0.3, 1.2, -3), k_(t, W_THREE, L3), fov=46, t=t), DAY, {}
def granny_chair(o, t, face, snow=1.0):
    M = T(0, 0, 0); armchair(o, M)
    Hd, _, _ = body(o, 'granny', 0, 0.05, t, face, {**SEAT, 'aL': -0.6, 'eL': 0.9, 'aR': -0.6, 'eR': 0.9}, y=-0.28)
    if snow > 0:
        for i in range(9): sph(o, Hd @ T(-0.3 + 0.075 * i, 0.42 + 0.12 * math.sin(i * 1.3) * snow, 0.05 * math.cos(i)) @ S(0.16 * snow), SNOW, 0.2)
        sph(o, T(0, 0.82, 0.35) @ S(0.55 * snow, 0.14 * snow, 0.4 * snow), SNOW, 0.2)
        for q in (-1, 1): sph(o, T(q * 0.7, 1.04, 0) @ S(0.16, 0.08 * snow, 0.55), SNOW, 0.2)
    return Hd
def s06(t):   # Grandma hasn't left her chair: close on Grandma in her armchair on the lawn
    o = []; bright_town(o); granny_chair(o, t, SIDEEYE)
    return o, close((0, 0.05), 4.0, 3.3, k_(t, L3, W_JULY), t, h=1.85, up=0.2), DAY, {}
def s07(t):   # since July: snow piled on her head, she blinks; a dusty calendar page flips
    o = []; bright_town(o); granny_chair(o, t, NEUTRAL if (t * 0.7) % 1 > 0.1 else WINCE, 1.4)
    for q in range(3): pine_tree(o, -2.2 + q * 4.4, -1.8 - q * 0.3, 0.9)
    return o, cam((1.6, 2.4, 6.0), (0, 1.4, 0), (1.3, 2.3, 5.2), (0, 1.5, 0), k_(t, W_JULY - .3, L4), fov=44, t=t), DAY, {}
def baker_hop(o, x, z, t, face=GRIN, t0=0.0):
    per = 0.42; ph = ((t - t0) / per) % 1; b = 0.32 * math.sin(math.pi * ph)
    Hd, M, P = body(o, 'baker', x, z, t, face, {'lR': -0.9, 'kR': 1.7, 'aL': -2.4, 'sL': 0.4, 'aR': 0.2, 'sR': 0.6, 'bounce': b, 'squash': 1 - 0.1 * (ph < 0.12)})
    for k in range(8): cpop(o, (x + 0.2, 1.0, z + 0.3), t, t0 + per * k, (x + 1.0, 2.2, z + 0.8), 0.5, 0.7, 1.0, True)
    return Hd
def s08(t):   # the baker hops on one foot: wide, he hops down the street, half coins pop
    o = []; bright_town(o); baker_hop(o, 0, -0.3 + 0.5 * (t - L4), t, GRIN, L4 + .1); frozen(o, t, grid(5, 2, 1.6, 1.5, z0=-3, seed=8))
    return o, cam((0.3, 2.3, 7.0), (0, 1.8, 0), (0.2, 2.3, 6.2), (0, 1.9, 0), k_(t, L4, W_HE4), fov=44, t=t), DAY, {}
def s09(t):   # he thinks it's half price: close, smug wink, a HALF coin pops
    o = []; bright_town(o); baker_hop(o, 0, 0, t, SMUG if t < X('half') else STAR, W_HE4)
    return o, close((0, 0), 4.6, 3.8, k_(t, W_HE4, L5), t, h=2.3, up=0.3), DAY, {}
def s10(t):   # the mailman throws letters from his window: the mailman leans out of his window, flinging letters
    o = []; ground(o, T(0, -0.5, 0) @ S(40, .5, 40), C(LAWN), checker=2.0); winwall(o, T(0, 0, 0))
    sw = math.sin(t * 9); Hd, M, P = body(o, 'mail', 0, -0.55, t, GRIN, {'aR': -1.6 + 0.9 * sw, 'eR': 0.6, 'aL': -1.0, 'eL': 1.4, 'lean': 0.18}, y=0.2)
    for k in range(10):
        d = (t - L5 + 0.12 * k) % 1.2; p = arcp((0.4, 2.4, -0.2), (2.6 - 0.5 * (k % 4), 1.0 + 0.3 * (k % 3), 4.0), d / 1.2, 1.2)
        letter(o, T(*p) @ RY(d * 6 + k) @ RX(0.8 * d))
    return o, cam((0.6, 2.4, 4.8), (0.1, 2.25, 0), (0.5, 2.35, 4.1), (0.1, 2.25, 0), k_(t, L5, W_LET), fov=44, t=t), DAY, {}
def s11(t):   # ...from his window: wide street, letters fly across, one hits a guy in the face
    o = []; bright_town(o); hit = W_LET + 0.55
    for k in range(14):
        d = (t - W_LET + 0.09 * k) % 1.0; p = arcp((-5.2, 3.0, -2.0), (1.5 + 2.2 * math.sin(k * 2.3), 0.4, -1.0 + 1.5 * math.cos(k)), d, 2.0)
        letter(o, T(*p) @ RY(d * 6 + k) @ RX(0.8 * d) @ S(1.4))
    Hd, M, P = body(o, 'kidb', 1.3, 0.2, t, VSHOCK if t > hit else HAPPY, {'lean': -0.25 * pulse(t, hit, .4)}, yaw=-0.5)
    if t > hit: letter(o, Hd @ T(0, 0, 0.37) @ S(1.4))
    body(o, 'mail', -5.0, -2.0, t, GRIN, {'aR': -2.6, 'sR': 0.4}, yaw=1.2, y=0.0)
    return o, cam((1.0, 3.2, 7.6), (-0.8, 1.8, -1), (0.8, 3.0, 7.0), (-0.6, 1.8, -1), k_(t, W_LET, L6), fov=48, t=t, shake=0.04 * pulse(t, hit, .25)), DAY, {}
def s12(t):   # and Dan never walks...: Dan stands on the spot, dribbling
    o = []; bright_town(o); body(o, 'dan', 0, 0, t, SIDEEYE, {'aR': -0.5 - 0.5 * math.sin(t * 12.5)}); ballp(o, (0.78, drib(t), 0.4))
    frozen(o, t, grid(5, 2, 1.6, 1.5, z0=-3, seed=8))
    return o, close((0, 0), 6.0, 5.0, k_(t, L6, W_HE6), t, up=0.4), DAY, {}
def s13(t):   # ...he just dribbles: Dan dribbles himself forward like a ball, bouncing, no steps
    o = []; bright_town(o); b = 0.6 * abs(math.sin(t * 6.3)); z = 0.6 * (t - W_HE6)
    body(o, 'dan', 0, z, t, GRIN, {'aR': -0.5 - 0.5 * math.sin(t * 12.5), 'bounce': b, 'kL': 0.5, 'kR': 0.5}); ballp(o, (0.78, drib(t) + b * 0.3, z + 0.4))
    return o, cam((0.5, 1.4, 5.6), (0, 2.0, 0), (0.4, 1.5, 5.0), (0, 2.1, 0.3), k_(t, W_HE6, HU), fov=48, t=t), DAY, {}
def s14(t):   # huss huss huss: Dan low angle, the crowd dribbles on the beat
    o = []; bright_town(o); per = 0.45
    body(o, 'dan', 0, 0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3})
    ballp(o, (0.8, drib(t, per), 0.5), 0.3); sp = grid(5, 2, 1.7, 1.6, z0=-2.6, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0), (0.6, 1.3, 4.9), (0.1, 2.0, 0), k_(t, HU, HU + 1.3), fov=48, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s15(t):   # huss from above
    o = []; bright_town(o); per = 0.45; sp = grid(6, 5, 1.8, 1.7, z0=1, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 9, 7.5), (0, 0.8, -1.8), (0, 7.5, 6.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L7), fov=50, t=t), DAY, {}
PZ = -6.0
def s16(t):   # every coin goes to...: coins stream down the street through the air toward the far end
    o = []; bright_town(o); frozen(o, t, grid(6, 3, 1.7, 1.6, z0=1.0, seed=2))
    for k in range(30):
        u = ((t - L7) * 0.9 + k / 30) % 1.0; p = arcp((-4 + 8 * ((k * 0.37) % 1), 1.2, 2.5 - 2 * (k % 3)), (0, 3.6, PZ - 2), u, 2.0); coin(o, p, t * 9 + k, 1.2)
    piggy(o, 0, PZ - 3, 1.6, t)
    return o, cam((0, 4.2, 9.0), (0, 2.4, -3), (0, 3.8, 8.0), (0, 2.6, -3), k_(t, L7, W_PENNY), fov=46, t=t), DAY, {}
def s17(t):   # Penny Pockets: low angle reveal, she grins with her clicker, the piggy bank behind her
    o = []; bright_town(o); piggy(o, 0, -2.4, 1.5, t)
    penny(o, 0, 0, t, GIRLLAUGH if t > W_PENNY + .3 else GIRL, dict(aL=-0.2, sL=0.5, lean=-0.05))
    return o, cam((0.6, 0.9, 4.6), (0, 2.1, -0.4), (0.4, 1.0, 3.9), (0, 2.2, -0.3), k_(t, W_PENNY, W_PIGGY), fov=50, t=t), DAY, {}
def s18(t):   # ...and her giant piggy bank: wide, the pig towers over Penny, coins drop into the slot
    o = []; bright_town(o); piggy(o, 0, -1.2, 2.0, t); penny(o, 1.6, 1.2, t, GIRLLAUGH, dict(aL=-2.6, sL=0.3), yaw=-0.4)
    for k in range(6):
        u = ((t - W_PIGGY) * 1.4 + k / 6) % 1.0; coin(o, arcp((-3 + k, 5.5, 2.0), (0, 3.9, -1.3), u, 0.8), t * 10 + k, 1.3)
    return o, cam((0.8, 2.2, 8.2), (0, 2.4, -1), (0.6, 2.0, 7.4), (0, 2.6, -1), k_(t, W_PIGGY, L8), fov=48, t=t), DAY, {}
def s19(t):   # she counts every step: close on Penny's eyes and the clicker
    o = []; bright_town(o); frozen(o, t, grid(5, 2, 1.6, 1.5, z0=-3, seed=6)); penny(o, 0, 0, t, SIDEEYE, click=X('step.', L8))
    return o, close((0, 0), 3.8, 3.2, k_(t, L8, CL1), t, h=2.0, up=0.1), DAY, {}
def s20(t):   # click. click. click.: three people take a step each, one coin per click flies to the pig
    o = []; bright_town(o); piggy(o, 0, -6, 1.6, t)
    cs = [CL1, X('Click.', CL1 + .1), CL3]
    for i, (x, tc) in enumerate(zip((-1.7, 0.0, 1.7), cs)):
        k = k_(t, tc - .2, tc); mini(o, x, 0.3 * k - 0.4 * i % 2, i + 20, t, face=WINCE if t > tc else SCARED, jump=0.1 * pulse(t, tc, .3))
        cpop(o, (x + 0.25, 1.0, 0.3), t, tc, (0, 3.6, -6), 0.8, 2.0, 1.2)
    penny(o, 2.6, 1.6, t, GIRLLAUGH, click=None, yaw=-0.6, pose=dict(aR=-1.25, eR=0.7))
    return o, cam((0.6, 2.6, 7.4), (0, 1.8, -1), (0.4, 2.5, 6.8), (0, 1.9, -1), k_(t, CL1 - .1, L9), fov=46, t=t, shake=0.03 * sum(pulse(t, c, .2) for c in cs)), DAY, {}
def s21(t):   # but I'm a player: low angle, Milo leans back, smooth
    o = []; bright_town(o); milo(o, 0, 0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), nood=HAM)
    return o, cam((-0.6, 1.6, 5.0), (0.15, 2.1, 0), (0.5, 1.8, 4.4), (0.15, 2.15, 0), k_(t, L9, W_PLAYERS), fov=44, t=t), DAY, {}
def s22(t):   # players don't walk...: finger guns, kicks off his shoes
    o = []; bright_town(o); milo(o, 0, 0, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1, tilt=0.12), nood=GRIN)
    return o, close((0, 0), 4.2, 3.4, k_(t, W_PLAYERS, W_WE), t, h=2.25), DAY, {}
SLIDE = dict(lL=0.5, lR=-0.35, kL=0.2, kR=0.1, aL=-0.6, sL=1.1, aR=-0.3, sR=1.0, lean=-0.12, roll=0.08)
def s23(t):   # ...we glide.: Milo pushes off and starts to slide, arms out
    o = []; bright_town(o); k = k_(t, W_WE, W_WE + .4); x = -1.6 * k ** 2
    milo(o, x, 0, t, SMUG, {**SLIDE, 'roll': 0.08 * k} if k > 0 else {}, nood=HAMSHOUT)
    return o, cam((0.4, 2.4, 6.0), (x * 0.5, 2.0, 0), (0.2, 2.4, 5.6), (x * 0.7, 2.0, 0), k, fov=44, t=t), DAY, {}
def s24(t):   # I slid down the street in my socks: tracking shot, Milo slides down the whole street, speed lines, the crowd stares
    o = []; bright_town(o); z = 3 - 6.5 * (t - L10)
    milo(o, 0.4 * math.sin(t * 2), z, t, SMUG, SLIDE, yaw=math.pi * 0.0, nood=GRIN)
    speed(o, (0.0, 1.6, z), t, 12, 1.6, -1.0)
    for i in range(8): mini(o, (-3.0 if i % 2 else 3.0), -12 + 3.0 * i, i + 30, t, yaw=(1.4 if i % 2 else -1.4), face=VSHOCK)
    return o, cam((2.2, 2.6, z - 5.5), (0, 1.8, z), (2.0, 2.4, z - 5.0), (0, 1.8, z), 0.0, fov=48, t=t), DAY, {}
def s25(t):   # zero coins: Penny clicks and clicks, nothing happens, her jaw drops
    o = []; bright_town(o); penny(o, 0, 0, t, SHOCK if t > W_ZERO + .1 else SIDEEYE, click=W_ZERO + 0.1 + 0.25 * int(max(0, t - W_ZERO) / 0.25))
    return o, close((0, 0), 3.6, 3.0, k_(t, W_ZERO - .3, N1), t, h=2.0, up=0.0), DAY, {}
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def s26(t):   # Noodle: "Bro is ice skating."
    o = []; bright_town(o); return ncu(o, t, N1, L12 - .3, DAY, flat=True)
def s27(t):   # then the whole town copied me: from above, the whole street slides past with arms out
    o = []; bright_town(o); sp = grid(6, 6, 1.6, 1.8, z0=4, seed=7)
    crowd(o, [(x + 0.3 * math.sin(i + t * 2), z - 5.0 * ((t - L12) % 3.0) + 4) for i, (x, z) in enumerate(sp)], t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=0.45, lean=-0.1, tilt=0.15 * math.sin(i)))
    milo(o, 0, 2.5 - 5.0 * (t - L12), t, SMUG, SLIDE, nood=HAMSHOUT)
    return o, cam((0, 7.5, 9.0), (0, 1.0, -2), (0, 6.5, 7.0), (0, 1.0, -3), k_(t, L12, L13), fov=52, t=t), DAY, {}
def s28(t):   # Penny got mad: she stomps, red face, steam
    o = []; bright_town(o); Hd, M, P = penny(o, 0, 0, t, YELL, dict(aL=-0.5, sL=0.4, bounce=0.12 * abs(math.sin(t * 14))), click=t - (t % 0.2))
    for q in (-1, 1):
        for k in range(3): sph(o, Hd @ T(q * (0.45 + 0.1 * k), 0.3 + 0.25 * ((t * 2 + k / 3) % 1), 0) @ S(0.08 + 0.03 * k), SNOW, 0.1, 0.4, shadow=False)
    return o, close((0, 0), 4.2, 3.4, k_(t, L13, W_GLIDE), t, h=2.0, up=0.1, shake=0.03), GLOOM, {}
def s29(t):   # gliding costs ten!: low angle, Penny points, ten coins rip out of every glider
    o = []; bright_town(o); penny(o, 0, 0, t, YELL, dict(aL=-1.57, eL=0.0, sL=-0.1, lean=0.08))
    for i, x in enumerate((-2.4, 2.4)):
        mini(o, x, -1.6, i + 40, t, face=VSHOCK, arms=0.45, yaw=math.pi * 0.15 * (-1) ** i)
        for k in range(10): cpop(o, (x, 1.3, -1.4), t, X('ten!') + 0.03 * k, (0.3 * k - 1.5, 3.5, -4.5), 0.6, 1.0)
    return o, cam((0.6, 0.9, 4.6), (0, 2.2, -0.6), (0.4, 1.0, 4.0), (0, 2.3, -0.4), k_(t, W_GLIDE, L14), fov=52, t=t, shake=0.05 * pulse(t, X('ten!'), .3)), GLOOM, {}
def s30(t):   # I had four coins.: four coins in Milo's open hand, he looks at them sadly
    o = []; bright_town(o); P = dict(aR=-1.3, eR=0.6, sR=0.0); Hd = milo(o, 0, 0, t, SAD, P, nood=HAMFLAT)
    Hm = hand_mat(T(0, 0, 0), 'milo', {**idle(t), **P}, 1)
    for k in range(4): coin(o, tuple((Hm @ np.array([0.05 * (k - 1.5), -0.05 + 0.05 * k, 0.15, 1.0]))[:3]), 0.0, 0.9)
    return o, cam((0.4, 2.3, 3.6), (0.3, 1.9, 0.3), (0.35, 2.2, 3.1), (0.3, 1.9, 0.3), k_(t, L14, W_SHE14), fov=44, t=t), GLOOM, {'sat': 0.85}
def s31(t):   # she took my gold chain too: Penny yanks the chain off Milo's neck
    o = []; bright_town(o); yk = X('chain', W_SHE14) - 0.1; gone = t > yk
    milo(o, -0.9, 0, t, VSHOCK if gone else SAD, dict(lean=0.15 * pulse(t, yk, .3)), yaw=0.4, nood=HAMSHOUT if gone else HAM, chain=not gone)
    Hd, M, P = penny(o, 1.0, 0, t, GIRLLAUGH if gone else SIDEEYE, dict(aL=-1.6 + 0.6 * k_(t, yk, yk + .3), eL=0.2), yaw=-0.45)
    hp = hp_(M, 'penny', P, -1); k = eout((t - yk) / 0.3)
    p = np.array((-0.85, 2.45, 0.35)) * (1 - k) + np.array(hp) * k
    for j in range(12): sph(o, T(p[0] + 0.15 * math.cos(j * 0.52), p[1] - 0.3 + 0.15 * math.sin(j * 0.52) - 0.15 * (j % 2), p[2]) @ S(0.04), GOLD, 0.95, 0.15)
    for c in range(4): cpop(o, (-0.4, 1.5, 0.3), t, W_SHE14 - 0.4 + 0.1 * c, hp, 0.4, 0.4)
    return o, cam((0, 2.6, 6.0), (0, 2.0, 0), (0, 2.5, 5.2), (0, 2.05, 0), k_(t, W_SHE14, L15), fov=44, t=t, shake=0.04 * pulse(t, yk, .3)), GLOOM, {}
def s32(t):   # her piggy bank got bigger...: the pig swells over the houses
    o = []; bright_town(o); g = 1.6 + 2.2 * eout((t - L15) / 0.9); piggy(o, 0, -6, g, t)
    frozen(o, t, grid(6, 2, 1.7, 1.5, z0=1.5, seed=3))
    return o, cam((0, 2.0, 9.5), (0, 3.4, -3), (0, 1.8, 10.5), (0, 4.2, -3), k_(t, L15, W_CLOCK), fov=50, t=t, shake=0.03), DAY, {}
def s33(t):   # ...bigger than the clock tower: wide from far, the pig is taller than the clock tower at the end of the street
    o = []; bright_town(o); g = 3.8 + 2.4 * eout((t - W_CLOCK + .2) / 0.6); piggy(o, 0, -22, g, t)
    return o, cam((0, 3.0, 14.0), (0, 6.5, -14), (0, 2.6, 15.0), (0, 7.5, -14), k_(t, W_CLOCK - .2, L16), fov=52, t=t, shake=0.05 * pulse(t, W_CLOCK, .4)), DAY, {}
def s34(t):   # it blocked the sun: the town goes dark, the pig's shadow sweeps over Milo
    o = []; bright_town(o); piggy(o, 0, -22, 6.2, t); frozen(o, t, grid(6, 2, 1.7, 1.5, z0=0.5, seed=3))
    milo(o, 0, 2.2, t, SCARED, nood=HAMSHOUT, yaw=math.pi)
    dk = k_(t, X('sun.') - .2, X('sun.') + .2); env = DAY if dk < 0.5 else DARK
    return o, cam((0.5, 2.2, 7.6), (0, 4.5, -8), (0.4, 2.0, 7.2), (0, 5.0, -8), k_(t, L16, W_THE16), fov=54, t=t), env, {'expo': 1.0 - 0.25 * dk}
def s35(t):   # the whole town went dark at noon: faces in the dark, a clock at twelve
    o = []; bright_town(o); crowd(o, P1, t, lambda i, x, z: dict(face=[SCARED, VSHOCK, CRY][i % 3], arms=0.3 if i % 4 == 0 else 0.0))
    milo(o, 0.3, 0.9, t, VSHOCK, nood=HAMSHOUT, narms=1.0)
    return o, cam((0.35, 2.9, 5.9), (0.1, 2.3, 0), (0.3, 2.8, 5.0), (0.1, 2.25, 0), k_(t, W_THE16, HEL), fov=50, t=t), DARK, {}
def s36(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle in the dark
    o = []; bright_town(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L17), fov=44, t=t, sway=0), DARK, HELLY
def s37(t):   # nobody could move: the dark street, everybody stuck, empty pockets turned out
    o = []; bright_town(o); piggy(o, 0, -22, 6.2, t); frozen(o, t, grid(7, 4, 1.5, 1.4, z0=0.5, seed=5), seed=1)
    for x, z in grid(7, 4, 1.5, 1.4, z0=0.5, seed=5):
        for q in (-1, 1): box(o, T(x + q * 0.42, 0.98, z + 0.05), 0.07, 0.1, 0.09, SNOW, 0.03, 0.2)
    return o, cam((0, 3.4, 8.6), (0, 2.0, -2), (0, 3.2, 8.0), (0, 2.1, -2), k_(t, L17, L18), fov=46, t=t), DARK, {'sat': 0.8}
def s38(t):   # then Noodle rolled up in his hamster ball: a glint at the far end, the ball rolls in
    o = []; bright_town(o); frozen(o, t, grid(6, 2, 1.7, 1.5, z0=-1.0, seed=5))
    x = 4.5 - 3.5 * eout((t - L18) / 1.0); hball(o, (x, 0.58, 1.8), t, roll=x / 0.58, face=HAM)
    return o, cam((0.5, 1.2, 6.0), (0.8, 0.8, 1.5), (0.4, 1.1, 5.4), (0.8, 0.8, 1.5), k_(t, L18, W_HAM), fov=46, t=t), DARK, {}
def s39(t):   # ...hamster ball: close on Noodle in the ball, he stops and looks up, cool
    o = []; bright_town(o); hball(o, (0, 0.58, 0), t, face=HAM, arms=0.2)
    return o, cam((0.2, 0.95, 2.4), (0, 0.62, 0), (0.15, 0.9, 2.0), (0, 0.62, 0), k_(t, W_HAM, N2), fov=46, t=t), DARK, {}
def s40(t):   # Noodle: "Bro. Balls don't have feet."
    o = []; bright_town(o); hball(o, (0, 0.58, 0), t, face=HAMSHOUT if talking(t, N2, W_FEET + .4, 3.0) else HAMFLAT, arms=0.6)
    return o, cam((0.1, 0.85, 2.0), (0, 0.62, 0), (0.05, 0.8, 1.6), (0, 0.62, 0), k_(t, N2, L20), fov=46, t=t), DARK, {}
def s40b(t):   # ...don't have feet: low side angle, the ball spins on the spot, Noodle points down at the empty floor
    o = []; bright_town(o); frozen(o, t, grid(5, 2, 1.6, 1.5, z0=-2.6, seed=5))
    hball(o, (0, 0.58, 0.6), t, roll=0.4 * math.sin(t * 6), face=HAMSHOUT if talking(t, X("don't", N2), W_FEET + .4, 3.0) else HAMFLAT, arms=1.0)
    return o, cam((1.6, 0.5, 3.4), (0, 0.7, 0.4), (1.3, 0.55, 3.0), (0, 0.7, 0.4), k_(t, X("don't", N2), L20), fov=48, t=t), DARK, {}
def s41(t):   # he rolled faster and faster...: tracking low, the ball rockets toward the pig, speed lines
    o = []; bright_town(o); z = 2 - 9 * max(0.0, t - L20) ** 1.3
    hball(o, (0, 0.58, z), t, roll=-z / 0.58 * 3, face=HAMSHOUT, arms=1.0); speed(o, (0, 0.6, z + 0.6), t, 14, 1.4, 1.0, w=0.6)
    piggy(o, 0, -22, 6.2, t)
    return o, cam((0.6, 1.0, z + 3.2), (0, 0.9, z - 2), (0.6, 1.0, z + 3.0), (0, 1.2, z - 4), 0.0, fov=52, t=t, shake=0.03), DARK, {}
def s42(t):   # ...and smashed the piggy bank: the pig bursts, flash, the sun comes back
    o = []; bright_town(o); hit = W_SMASH + 0.1; d = t - hit
    if d < 0: piggy(o, 0, -22, 6.2, t, crack=k_(t, hit - .3, hit)); hball(o, (0, 0.58, -16 + 12 * (d + 0.5)), t, roll=t * 9, face=HAMSHOUT)
    else:
        shards(o, 0, -22, 6.2, t, hit, 40); coinrain(o, t, hit, 120, 0, -20, 10, 8, 14); hball(o, (0, 0.58 + 3 * math.sin(min(math.pi, d * 3)), -18 + 2 * d), t, roll=t * 9, face=STAR)
    env = DARK if d < 0 else DAY
    return o, cam((0, 3.0, 2.0), (0, 6.0, -20), (0, 2.8, 2.5), (0, 6.5, -20), k_(t, W_SMASH - .2, L21), fov=56, t=t, shake=0.18 * max(0, 1 - max(0, d) * 2) * (d > 0)), env, {'flash': 0.8 * max(0, 1 - max(0, d) * 5) * (d > 0)}
def s43(t):   # coins rained on the whole town: the crowd cheers under a gold rain
    o = []; bright_town(o); coinrain(o, t, L21 - 0.6, 110, 0, -1, 7, 5, 9)
    crowd(o, grid(7, 4, 1.5, 1.4, z0=-1.0, seed=3), t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, arms=1.0, jump=0.2 * abs(math.sin(t * 9 + i))))
    milo(o, 0, 1.6, t, STAR, dict(aL=-2.8, aR=-2.8, sL=.3, sR=.3), nood=None)
    return o, cam((0, 4.0, 9.4), (0, 2.4, -.5), (0, 3.5, 8.6), (0, 2.4, -.5), k_(t, L21, L22), fov=48, t=t), DAY, {}
def s44(t):   # the bunny got a coin stuck on his nose: close on the bunny, a coin drops onto his nose, he goes cross-eyed
    o = []; bright_town(o); coins(o, 0, 0, 40, 1.6, 5, 0.1); M = T(0, 0, 0.6) @ S(1.6); bunny(o, M, t, face=VSHOCK if t > W_COIN22 else HAM)
    y = 4 * (1 - k_(t, W_COIN22 - .5, W_COIN22)); coin(o, tuple((M @ np.array([0, 0.66, 0.24, 1.0]))[:3] + np.array([0, y, 0])), 0.0, 1.1)
    return o, cam((0, 1.6, 4.4), (0, 1.15, 0.6), (0, 1.5, 3.6), (0, 1.15, 0.6), k_(t, L22, PAT), fov=46, t=t), DAY, {}
def s45(t):   # PATRYK!: the bunny screams, the coin pings off, the crowd turns
    o = []; bright_town(o); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.5, seed=6), t, face=VSHOCK)
    bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    coin(o, (0.8 * (t - PAT), 1.75 + 3 * (t - PAT), 0.6), t * 20, 1.1)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s46(t):   # Penny wanted her coins back...: Penny in front of a sea of coins, eyes like stars
    o = []; bright_town(o); coins(o, 0, -2.5, 120, 3.2, 7, 0.6); coins(o, -3, -0.5, 50, 1.4, 8, 0.4)
    penny(o, 0, 0.8, t, STAR, dict(aL=-2.4, aR=-2.4, sL=0.3, sR=0.3), yaw=math.pi * 0.0)
    return o, cam((0.4, 2.4, 6.0), (0, 1.7, -1), (0.3, 2.3, 5.2), (0, 1.8, -1), k_(t, L23, W_BUT23), fov=46, t=t), DAY, {}
def s47(t):   # ...but picking them up takes steps: she freezes mid-step, foot up, horror
    o = []; bright_town(o); coins(o, 0, -2.5, 120, 3.2, 7, 0.6)
    penny(o, 0, 0, t, SCARED, dict(lL=-0.7, kL=0.6, aL=-0.4, lean=0.1))
    return o, cam((-0.5, 0.9, 4.4), (0, 1.2, 0), (-0.4, 1.3, 3.8), (0, 1.8, 0), k_(t, W_BUT23, L24), fov=48, t=t), DAY, {}
def s48(t):   # every step cost her one coin: she walks, a coin pops out of her with every step, the crowd catches them
    o = []; bright_town(o); z = -0.2 + 0.45 * (t - L24); penny(o, 0, z, t, CRY, {**walk(t, 7, 0.45), 'aR': -1.25}, yaw=0.0)
    for k in range(4): cpop(o, (0.25, 1.0, z + 0.3), t, L24 + 0.12 + 0.3 * k, ((-2.2, 2.2)[k % 2], 2.0, z + 0.5), 0.5, 0.8)
    for i, x in enumerate((-2.4, 2.4)): mini(o, x, z + 0.4, i + 50, t, face=GRIN, arms=1.0, yaw=-x * 0.3)
    return o, cam((0.3, 2.3, z + 5.0), (0, 1.8, z), (0.2, 2.2, z + 4.4), (0, 1.85, z), k_(t, L24, W_SO), fov=46, t=t), DAY, {}
def s49(t):   # so she paid everybody back: wide, a fountain of coins from Penny into every hand, her pockets empty
    o = []; bright_town(o); sp = grid(7, 3, 1.5, 1.5, z0=-1.2, seed=4)
    crowd(o, sp, t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, arms=1.0, jump=0.12 * abs(math.sin(t * 8 + i))))
    penny(o, 0, 1.8, t, CRY, dict(aL=-0.2, aR=-0.2, sL=0.4, sR=0.4), yaw=math.pi)
    for k, (x, z) in enumerate(sp): cpop(o, (0, 1.2, 1.8), t, W_SO - 0.2 + 0.05 * k, (x, 2.9, z), 0.6, 1.2)
    return o, cam((0, 5.0, 9.0), (0, 1.6, -0.5), (0, 4.4, 8.2), (0, 1.6, -0.5), k_(t, W_SO, L25), fov=48, t=t), DAY, {}
def dance_p(t, ph=0.0, face=GRIN): return dance(t, ph, face)
def party(o, t):
    bright_town(o); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); milo(o, -1.9, .7, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.)
    body(o, 'granny', 1.9, .7, t, GRIN, dance(t, 1.5))
    crowd(o, grid(7, 4, 1.5, 1.4, z0=-2.8, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    coins(o, 0, 1.5, 40, 3.0, 9, 0.1)
def s50(t):   # the whole town partied: dancing on the coins
    o = []; bright_town(o); coins(o, 0, -1, 80, 4.0, 9, 0.15)
    crowd(o, grid(7, 4, 1.5, 1.4, z0=-0.8, seed=3), t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=1., jump=.3 * abs(math.sin(t * 9 + i))))
    milo(o, 0, 1.4, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.)
    return o, cam((0, 3.2, 8.2), (0, 2.0, -.5), (0, 3.0, 7.4), (0, 2.0, -.5), k_(t, L25, W_EVEN), fov=46, t=t), DAY, {}
def s51(t):   # and even the potato sang: Papa Frita steps up
    o = []; bright_town(o); potato(o, T(0, 0, 0), t, .4); crowd(o, grid(5, 2, 1.5, 1.4, z0=-2.4, seed=3), t, face=GRIN, arms=1.)
    return o, cam((0, 2.0, 6.4), (0, 1.9, 0), (0, 2.0, 5.4), (0, 2.0, 0), k_(t, W_EVEN, PAPA), fov=46, t=t), DAY, {}
def s52(t):
    o = []; party(o, t); return o, cam((-.6, 2.4, 7.2), (0, 2.0, -.5), (.6, 2.4, 6.4), (0, 2.1, -.5), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), DAY, {}
def s53(t):
    o = []; party(o, t); return o, cam((0, 7.0, 9.5), (0, 1.4, -1.5), (0, 5.2, 8), (0, 1.6, -1.5), k_(t, PAPA + 1.5, N3), fov=52, t=t), DAY, {}
def s54(t):   # Noodle: "Bro. Rent the ball. Ten coins.": Noodle in his ball on a coin pile, deadpan businessman
    o = []; bright_town(o); coins(o, 0, -0.2, 60, 1.0, 3, 0.5)
    hball(o, (0, 0.58 + 0.5, 0), t, face=HAMSHOUT if talking(t, N3, W_TEN + .5, 3.0) else HAMFLAT, arms=0.6)
    return o, cam((0.1, 1.4, 2.4), (0, 1.12, 0), (0.05, 1.35, 2.0), (0, 1.12, 0), k_(t, N3, W_TEN), fov=46, t=t), DAY, {}
def s55(t):   # ten coins.: wide, a long line of townsfolk queues to pay Noodle, coins drop into his pile
    o = []; bright_town(o); coins(o, 0, 0, 90, 1.3, 3, 0.9); hball(o, (0, 0.58 + 0.9, 0), t, face=GRIN, arms=1.0)
    queue(o, t, 7, 1.6, 0.4, 0.95, GRIN)
    for k in range(5): cpop(o, (1.4, 1.6, 0.4), t, W_TEN - 0.1 + 0.25 * k, (0.2, 1.2, 0.2), 0.4, 0.6)
    return o, cam((-1.2, 2.6, 7.6), (1.6, 1.4, -1), (-1.0, 2.5, 7.0), (1.8, 1.4, -1), k_(t, W_TEN, L27), fov=46, t=t), DAY, {}
def s56(t):   # now Noodle is rich, and I'm still broke. because...: Milo with empty pockets; Noodle on a mountain of coins behind him
    o = []; bright_town(o); coins(o, 1.6, -2.0, 120, 1.6, 3, 1.8); hball(o, (1.6, 1.8 + 0.58, -2.0), t, face=GRIN, arms=1.0)
    milo(o, -0.4, 0.4, t, SAD, dict(aL=-0.2, aR=-0.2, sL=0.3, sR=0.3), nood=None, chain=False)
    for q in (-1, 1): box(o, T(-0.4 + q * 0.44, 0.98, 0.45), 0.08, 0.11, 0.1, SNOW, 0.03, 0.2)
    return o, cam((0.2, 2.6, 5.6), (0.3, 2.0, -0.6), (0.15, 2.5, 4.8), (0.3, 2.05, -0.6), k_(t, L27, W_BEC), fov=46, t=t), DAY, {'sat': 0.9}
def s57(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_STEP - .12, s02), (W_COIN - .1, s03), (L2 - .08, s04), (W_THREE - .1, s05), (L3 - .1, s06), (W_JULY - .3, s07), (L4 - .08, s08), (W_HE4 - .08, s09),
        (L5 - .08, s10), (W_LET - .06, s11), (L6 - .08, s12), (W_HE6 - .08, s13), (HU - .08, s14), (HU + 1.3, s15), (L7 - .1, s16), (W_PENNY - .08, s17), (W_PIGGY - .1, s18),
        (L8 - .08, s19), (CL1 - .12, s20), (L9 - .1, s21), (W_PLAYERS - .08, s22), (W_WE - .1, s23), (L10 - .08, s24), (W_ZERO - .1, s25), (N1 - .1, s26), (L12 - .1, s27),
        (L13 - .08, s28), (W_GLIDE - .08, s29), (L14 - .08, s30), (W_SHE14 - .08, s31), (L15 - .08, s32), (W_CLOCK - .2, s33), (L16 - .08, s34), (W_THE16 - .08, s35),
        (HEL - .1, s36), (L17 - .1, s37), (L18 - .08, s38), (W_HAM - .1, s39), (N2 - .1, s40), (X("don't", N2) - .1, s40b), (L20 - .08, s41), (W_SMASH - .2, s42), (L21 - .06, s43), (L22 - .08, s44),
        (PAT - .08, s45), (L23 - .1, s46), (W_BUT23 - .08, s47), (L24 - .08, s48), (W_SO - .08, s49), (L25 - .08, s50), (W_EVEN - .1, s51), (PAPA - .08, s52), (PAPA + 1.5, s53),
        (N3 - .1, s54), (W_TEN - .1, s55), (L27 - .08, s56), (W_BEC - .1, s57)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['ONE STEP', '= ONE COIN']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['coin.'], ['coins.'], ['July.'], ['price.'], ['window.'], ['dribbles.'], ['bank.'], ['Click.'], ['glide.'], ['ten!'], ['chain'], ['tower.'], ['noon.'],
               ['feet.'], ['smashed'], ['nose.'], ['steps.'], ['back.'], ['sang.'], ['broke.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 35
