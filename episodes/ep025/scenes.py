"""Episode 25: whoever hits you with a snowball is your boss. Built on the ep022/ep024 model: faces + crowd + hook text in frame 1,
~1.25 s shots, no end card, last shot = first shot (loop). One-off kid Lil with a snowball cannon becomes boss of the whole town;
Milo the dodging player slips, throws his first snowball ever (Noodle: "Bro... throw it."), it curves around the clock tower and hits Lil.
Backfire ending: now the whole town wants to hit the player, so he hides."""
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
    w0 = word.lower().strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.lower().strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); SNOW = C('#FFFFFF'); ICE = C('#EAF4FF')
GOLD = C('#FFC93A'); BROWN = C('#8B5A2B'); CHOC = C('#4A2A14'); BLUE = C('#3B7BE2')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['lil'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), pants=C('#7A2ED8'), shoes=C('#FFFFFF'), hair=C('#3A2416'), hairstyle='pony', face=GIRL, scale=0.8)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
STYLE['lil'] = dict(badge=BADGE_STAR, sleeve='long'); STYLE['kidb'] = dict(stripe=C('#FFFFFF'))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
GOLDY = dict(ENV_GOLD)

# ---------- word times
L1 = X('In'); W_SNOW1 = X('snowball'); L2 = X('Get'); W_AND2 = X('and', L2); L3 = X('So'); W_GR = X('Grandma'); W_DANCE = X('dance')
L4 = X('The', X('mailbox')); W_GAVE = X('gave'); L5 = X('The', W_GAVE); W_CARR = X('carries'); L6 = X('And', W_CARR); W_DRIB = X('dribble'); HU = X('Huss')
L8 = X('Me?'); W_I8 = X('I', L8); N1 = X('Bro'); L10 = X('But', N1); W_SNOW10 = X('snowball', L10); L11 = X('She', L10); W_AIM = X('aimed', L11)
BOOM = X('Boom!'); W_HIT = X('hit', BOOM); E1 = X('Even', BOOM); E2 = X('Even', E1 + .1); E3 = X('Even', E2 + .1); HEL = X('What', E3)
L15 = X('Now', HEL); W_A15 = X('A', L15); L16 = X('We', W_A15); W_WE2 = X('We', L16 + .1); W_WE3 = X('We', W_WE2 + .1); L17 = X('Then', W_WE3)
PAT = X('Patryk'); L19 = X('And', PAT); L20 = X('I', L19); W_SMOOTH = X('Smooth'); L21 = X('Then', W_SMOOTH); W_SLIP = X('slipped'); W_SPLAT = X('Splat')
L22 = X('Lil', W_SPLAT); W_THROW1 = X('throw', L22); L23 = X('But', L22); N2 = X('Bro', L23); L25 = X('I', N2 + .3); W_AROUND = X('around', L25)
W_AND25 = X('and', W_AROUND); W_FACE = X('face', W_AND25); L26 = X('Now', W_AND25); L27 = X('My', L26); W_PARTY = X('party', L27); PAPA = X('Papa')
L29 = X('But', PAPA); L30 = X('So', L29); W_BEC = X('Because', L30)

# ---------- props
def ball(o, p, s=0.17): sph(o, T(*p) @ S(s), SNOW, 0.35)
def arc_pt(a, b, k, h=1.5):
    k = cl(k); return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + h * 4 * k * (1 - k), a[2] + (b[2] - a[2]) * k)
def splat(o, Hd, s=1.0, cover=False):
    """snow on a head: hat of snow + a cheek blob, the face stays readable (cover=True hides the face)"""
    sph(o, Hd @ T(0, 0.36, 0.05) @ S(0.36 * s, 0.16 * s, 0.34 * s), SNOW, 0.3)
    sph(o, Hd @ T(0.26, -0.1, 0.33) @ S(0.11 * s, 0.1 * s, 0.06), SNOW, 0.3); sph(o, Hd @ T(-0.2, 0.22, 0.34) @ S(0.08 * s), SNOW, 0.3)
    if cover: sph(o, Hd @ T(0, -0.02, 0.36) @ S(0.34, 0.3, 0.09), SNOW, 0.3)
def puff(o, p, t, t0, s=1.0, dur=0.4):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = random.Random(int(t0 * 100))
    for i in range(10):
        a = r.random() * 6.28; b = r.uniform(-1, 1)
        sph(o, T(p[0] + math.cos(a) * 0.7 * k * s, p[1] + b * 0.5 * k * s, p[2] + math.sin(a) * 0.4 * k * s) @ S(0.13 * s * (1 - k * 0.6)), SNOW, 0.2, shadow=False)
def mailbox(o, x, z):
    box(o, T(x, 0.6, z), 0.06, 0.6, 0.06, C('#6B4226'), 0.02, 0.3); box(o, T(x, 1.38, z), 0.34, 0.2, 0.42, BLUE, 0.14, 0.6)
    box(o, T(x + 0.36, 1.48, z - 0.12), 0.02, 0.15, 0.03, RED, 0.01, 0.4)
def cake(o, M, s=1.0):
    cyl(o, M @ T(0, 0.14 * s, 0) @ S(0.32 * s, 0.14 * s, 0.32 * s), C('#FFB7D0'), 0.4); cyl(o, M @ T(0, 0.3 * s, 0) @ S(0.33 * s, 0.03 * s, 0.33 * s), SNOW, 0.5)
    sph(o, M @ T(0, 0.38 * s, 0) @ S(0.07 * s), RED, 0.7)
def cookie(o, M, s=1.0):
    cyl(o, M @ S(0.22 * s, 0.035 * s, 0.22 * s), C('#D9A05B'), 0.3)
    for i in range(4): sph(o, M @ T(0.11 * s * math.cos(i * 1.7), 0.03 * s, 0.11 * s * math.sin(i * 1.7)) @ S(0.035 * s), CHOC, 0.4)
def books(o, M, n=10):
    r = random.Random(3)
    for i in range(n): box(o, M @ T(r.uniform(-.05, .05), 0.11 + 0.22 * i, 0) @ RY(r.uniform(-.3, .3)), 0.32, 0.1, 0.24, C(r.choice(['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0'])), 0.03, 0.4)
def snowman(o, M, s=1.0, mood=1.0, hit=0.0):
    M = M @ S(s)
    sph(o, M @ T(0, 0.7, 0) @ S(0.8), SNOW, 0.3); sph(o, M @ T(0, 1.75, 0) @ S(0.58), SNOW, 0.3); sph(o, M @ T(0, 2.55, 0) @ S(0.42), SNOW, 0.3)
    for sx in (-1, 1): sph(o, M @ T(sx * 0.14, 2.65, 0.36) @ S(0.06), INK, 0.5)
    cone(o, M @ T(0, 2.55, 0.55) @ RX(math.pi / 2) @ S(0.08, 0.3, 0.08), C('#FF8A1F'), 0.4)
    for i in range(5): sph(o, M @ T((i - 2) * 0.075, 2.38 + mood * 0.025 * (i - 2) ** 2 - 0.05 * (mood < 0), 0.37) @ S(0.03), INK, 0.5)
    box(o, M @ T(0, 2.2, 0), 0.5, 0.08, 0.5, RED, 0.06, 0.3)
    cyl(o, M @ T(0, 3.0, 0) @ S(0.35, 0.03, 0.35), INK, 0.5); cyl(o, M @ T(0, 3.25, 0) @ S(0.24, 0.25, 0.24), INK, 0.5)
    if hit > 0: sph(o, M @ T(0, 2.6 + 0.7 * hit, 0.1) @ S(0.9 * hit, 0.75 * hit, 0.8 * hit), SNOW, 0.3)
def dog(o, M, t, face=HAM, run=0.0, snow=0.0):
    col = C('#B8763A')
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.15, 0.3, sz * 0.3) @ RX(math.sin(t * 12 + sx * sz * 1.5) * 0.5 * run) @ T(0, -0.12, 0), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45); box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face)
    box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3); sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1): box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226'), 0.04, 0.3)
    box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
    if snow > 0: sph(o, M @ T(0, 0.75, 0.05) @ S(0.45 * snow, 0.42 * snow, 0.7 * snow), SNOW, 0.3)
def cloud(o, x, y, z, s=1.0, hit=0.0):
    for (a, b, c, r) in ((0, 0, 0, 1.0), (1.0, -0.2, 0.1, 0.75), (-1.0, -0.25, 0, 0.7), (0.4, 0.45, -0.1, 0.7), (-0.5, 0.35, 0.1, 0.6)):
        sph(o, T(x + a * s, y + b * s, z + c * s) @ S(r * s, r * s * 0.8, r * s * 0.8), C('#FFFFFF'), 0.1, 0.35, shadow=False)
    if hit > 0:                                                                                  # a big snowball dent with a face of shock
        sph(o, T(x, y, z + 0.9 * s) @ S(0.45 * s * hit), C('#DDEBFF'), 0.2, 0.2, shadow=False)
def present(o, M, s=0.45, col=RED, rib=YEL, lid=0.0):
    box(o, M @ T(0, s, 0), s, s, s, col, 0.05, 0.45); box(o, M @ T(0, s, 0), s * 0.17, s * 1.01, s * 1.01, rib, 0.02, 0.6)
    L = M @ T(0, 2 * s + 0.05 + 2.5 * lid, 0) @ RZ(1.5 * lid); box(o, L, s * 1.08, 0.08, s * 1.08, col, 0.04, 0.45); box(o, L, s * 0.18, 0.085, s * 1.09, rib, 0.02, 0.6)
def cannon(o, M, elev=0.35, recoil=0.0, loaded=True):
    box(o, M @ T(0, 0.45, 0), 0.55, 0.3, 0.7, C('#5A6CC0'), 0.1, 0.5)
    for q in (-1, 1): tor(o, M @ T(q * 0.62, 0.42, 0) @ RY(math.pi / 2) @ S(0.42), RED, 0.5); cyl(o, M @ T(q * 0.62, 0.42, 0) @ RZ(math.pi / 2) @ S(0.12, 0.06, 0.12), YEL, 0.6)
    B = M @ T(0, 1.0, -0.25 * recoil) @ RX(-elev) @ RX(math.pi / 2)
    cyl(o, B @ T(0, 0.55, 0) @ S(0.36, 1.05, 0.36), C('#3B7BE2'), 0.6); cyl(o, B @ T(0, 1.62, 0) @ S(0.46, 0.08, 0.46), YEL, 0.7)
    for k in (0.1, 0.8): cyl(o, B @ T(0, k, 0) @ S(0.39, 0.05, 0.39), YEL, 0.7)
    if loaded: sph(o, B @ T(0, 1.62, 0) @ S(0.32), SNOW, 0.3)
    for i in range(3): box(o, M @ T(-0.3 + 0.3 * i, 0.5, 0.71), 0.08, 0.08, 0.01, C(['#FF6FA8', '#FFC21A', '#35B862'][i]), 0.02, 0.4, 0.5)
def crown(o, Hd, s=1.0):
    cyl(o, Hd @ T(0, 0.42, 0) @ S(0.3 * s, 0.07, 0.3 * s), GOLD, 0.9, 0.2)
    for i in range(5): cone(o, Hd @ T(0.24 * s * math.cos(i * 1.2566), 0.56, 0.24 * s * math.sin(i * 1.2566)) @ S(0.07 * s, 0.12, 0.07 * s), GOLD, 0.9, 0.2)
def castle(o, M, s=1.0):
    box(o, M @ T(0, 1.0 * s, 0), 1.6 * s, 1.0 * s, 1.2 * s, ICE, 0.05, 0.3)
    for q in (-1, 1):
        box(o, M @ T(q * 1.7 * s, 1.6 * s, 0), 0.45 * s, 1.6 * s, 0.45 * s, SNOW, 0.05, 0.3); cone(o, M @ T(q * 1.7 * s, 3.6 * s, 0) @ S(0.6 * s, 0.5 * s, 0.6 * s), C('#FF6FA8'), 0.4)
    for i in range(5): box(o, M @ T((-1.2 + 0.6 * i) * s, 2.15 * s, 0.9 * s), 0.18 * s, 0.15 * s, 0.18 * s, SNOW, 0.04, 0.3)
    box(o, M @ T(0, 0.6 * s, 1.21 * s), 0.4 * s, 0.6 * s, 0.02, C('#8FD0FF'), 0.05, 0.6)
def bag(o, M, col): box(o, M, 0.34, 0.4, 0.22, col, 0.08, 0.5); tor(o, M @ T(0, 0.45, 0) @ S(0.16), INK, 0.4)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5): return 0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def fry(o, M, s=1.0): box(o, M @ S(s), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3); box(o, M @ T(q * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, C('#8B5A2B'), 0.06, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): fry(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i), 1.4)
def bunny(o, M, t, face=HAM):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33, 0.17) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)

# ---------- people
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, root=None):
    M = root if root is not None else T(x, 0, z) @ RY(yaw); Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
def lil(o, x, z, t, face=GIRL, pose=None, yaw=0.0, king=False, root=None):
    M = root if root is not None else T(x, 0, z) @ RY(yaw); Hd = person(o, 'lil', 'lil', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if king: crown(o, Hd)
    return Hd
def guy(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0):
    return person(o, who, who, T(x, 0, z) @ RY(yaw), {**idle(t, x), 'face': face, **(pose or {})}, t)
def throw(t, t0, side='R'):
    """wind up and throw: arm goes from up-and-back to forward around t0"""
    k = eout((t - t0) / 0.18) if t >= t0 else 0.0
    a = -2.9 + 1.7 * k if t >= t0 - 0.35 else -0.3 - 2.6 * ramp(t, t0 - 0.7, t0 - 0.35)
    return {'a' + side: a, 'e' + side: 0.5 * (1 - k), 's' + side: 0.15}
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, snowy=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    if snowy:
        for i in range(30): sph(o, T(math.sin(i * 7.1) * 2.5, 1.2 + ((i * 0.37 - t * 0.6) % 2.4), -1.5 + math.cos(i * 3.3)) @ S(0.03), SNOW, 0.2, 0.5, shadow=False)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def k_(t, a, b): return ramp(t, a, b)
def flying(o, t, n=14, seed=1, z0=-1.0, spread=6.0):
    """snowballs arcing back and forth over the crowd"""
    r = random.Random(seed)
    for i in range(n):
        per = r.uniform(0.9, 1.4); ph = (t / per + r.random()) % 1; a = (r.uniform(-spread, spread), 2.0, z0 - r.uniform(0, 6)); b = (r.uniform(-spread, spread), 1.6, z0 - r.uniform(0, 6))
        ball(o, arc_pt(a, b, ph, 1.6), 0.16)
P1 = grid(7, 6, 1.4, 1.35, z0=-3.2, seed=3)
def thrower(i, t):
    """crowd pose for 'everybody is in a snowball fight'"""
    ph = (t * 1.2 + i * 0.37) % 1
    return dict(face=[GRIN, YELL, SHOCK, HAPPY][i % 4], arms=0.0 if ph < .5 else 0.6, yaw=0.5 * math.sin(i * 2.1), jump=0.1 * abs(math.sin(t * 6 + i)), nod=0.1 * (i % 2))
def fight_crowd(o, t, spots=P1, seed=0):
    crowd(o, spots, t, lambda i, x, z: thrower(i, t), seed=seed)
    flying(o, t, 16, 3, spots[0][1] + 0.5)

# ================= shots
def s01(t):   # FRAME 1: Milo's big face, the whole town in a snowball fight behind him
    o = []; bright_town(o); fight_crowd(o, t)
    milo(o, 0, 0.6, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    ball(o, arc_pt((-2.5, 2.6, -1), (0.6, 2.7, 0.9), (t + 0.3) / 1.2 % 1, 0.4), 0.17)
    return o, cam((0.3, 3.35, 6.6), (0.15, 2.35, 0), (0.2, 3.0, 5.3), (0.12, 2.3, 0), k_(t, -0.2, 1.0), fov=46, t=t), DAY, {}
def s02(t):   # a snowball smacks a kid: SPLAT, the thrower points
    o = []; bright_town(o); k = (t - W_SNOW1 + 0.25) / 0.3; hit = k >= 1
    Hd = guy(o, 'kidb', 0.8, 0, t, SHOCK if hit else GRIN, dict(lean=-0.15 * pulse(t, W_SNOW1 + .05, .3)), yaw=-0.3)
    if hit: splat(o, Hd)
    else: ball(o, arc_pt((-1.6, 2.6, 0.3), (0.8, 2.5, 0.2), k, 0.4))
    guy(o, 'zoe', -1.3, -0.4, t, GRIN if not hit else STAR, {'aR': -1.6, 'eR': 0.0} if hit else throw(t, W_SNOW1 - .25), yaw=0.4)
    puff(o, (0.8, 2.6, 0.4), t, W_SNOW1 + .05); crowd(o, grid(6, 2, 1.5, 1.4, z0=-3.4, seed=5), t, lambda i, x, z: thrower(i, t))
    return o, cam((0, 2.6, 6.6), (0, 2.0, 0), (0, 2.5, 5.6), (0, 2.05, 0), k_(t, W_SNOW1, L2), fov=46, t=t, shake=0.06 * pulse(t, W_SNOW1 + .05, .3)), DAY, {'flash': 0.25 * pulse(t, W_SNOW1 + .05, .12)}
def s03(t):   # get hit... close-up, snow on his head
    o = []; bright_town(o); Hd = guy(o, 'kidb', 0, 0, t, SHOCK if t < L2 + .6 else SCARED, {'nod': 0.1}); splat(o, Hd)
    crowd(o, grid(5, 2, 1.5, 1.5, z0=-3.5, seed=5), t, face=SIDEEYE)
    return o, close((0, 0), 4.2, 3.3, k_(t, L2, W_AND2), t, h=2.0), DAY, {}
def s04(t):   # ...and you do everything they say: Zoe points, he bows and carries her bag
    o = []; bright_town(o); Hd = guy(o, 'kidb', 0.9, 0.2, t, SAD, {'nod': 0.35 * abs(math.sin(t * 6)), 'aL': -1.4, 'eL': 1.0, 'aR': -1.4, 'eR': 1.0}, yaw=-0.4); splat(o, Hd)
    bag(o, T(0.9, 1.45, 0.75), C('#FF6FA8')); guy(o, 'zoe', -1.0, 0, t, SMUG if False else GRIN, {'aR': -1.6, 'eR': 0.0, 'aL': -0.4}, yaw=0.45)
    crowd(o, grid(6, 2, 1.5, 1.4, z0=-3.2, seed=6), t, lambda i, x, z: thrower(i, t))
    return o, cam((0, 2.6, 7.0), (0, 1.9, 0), (0, 2.5, 6.2), (0, 1.95, 0), k_(t, W_AND2, L3), fov=44, t=t), DAY, {}
def s05(t):   # so everybody throws: the whole street from above
    o = []; bright_town(o); fight_crowd(o, t, grid(8, 6, 1.5, 1.45, z0=1.5, seed=9))
    return o, cam((0, 9.0, 9.0), (0, 1.0, -2.0), (0, 7.6, 7.6), (0, 1.0, -2.0), k_(t, L3, W_GR), fov=50, t=t), DAY, {}
def s06(t):   # Grandma gets hit
    o = []; bright_town(o); hit = t > W_GR + .35; Hd = guy(o, 'granny', 0, 0, t, VSHOCK if hit else HAPPY, {'lean': -0.12 * pulse(t, W_GR + .35, .35)})
    if hit: splat(o, Hd)
    else: ball(o, arc_pt((-2, 2.8, 2), (0, 2.6, 0.2), (t - W_GR + .2) / .55, 0.3))
    puff(o, (0, 2.7, 0.3), t, W_GR + .35); mailbox(o, 1.4, -0.4)
    return o, close((0, 0), 4.6, 3.7, k_(t, W_GR, W_DANCE), t, h=2.1), DAY, {}
def s07(t):   # ...and had to dance on the mailbox
    o = []; bright_town(o); mailbox(o, 0, 0); Hd = person(o, 'granny', 'granny', T(0, 1.58, 0) @ S(0.8), {**dance(t, 0, WINCE)}, t); splat(o, Hd)
    guy(o, 'dan', 1.5, 0.3, t, GRIN, {'aR': -1.6, 'eR': 0.0}, yaw=-0.5); crowd(o, grid(6, 2, 1.5, 1.4, z0=-2.8, seed=4), t, face=GRIN, arms=1.0)
    return o, cam((0, 2.6, 7.4), (0, 2.4, 0), (0, 2.6, 6.4), (0, 2.5, 0), k_(t, W_DANCE, L4), fov=46, t=t), DAY, {}
def s08(t):   # the baker gets hit, holding a cake
    o = []; bright_town(o); hit = t > L4 + .35; Hd = guy(o, 'baker', 0, 0, t, SHOCK if hit else GRIN, {'aL': -1.45, 'aR': -1.45, 'eL': 0.3, 'eR': 0.3})
    cake(o, T(0, 1.55, 0.7), 1.1)
    if hit: splat(o, Hd)
    else: ball(o, arc_pt((2, 2.9, 2), (0, 2.75, 0.2), (t - L4 + .2) / .55, 0.3))
    puff(o, (0, 2.8, 0.3), t, L4 + .35)
    return o, close((0, 0), 4.8, 3.8, k_(t, L4, W_GAVE), t, h=2.1), DAY, {}
def s09(t):   # cakes fly out to everybody
    o = []; bright_town(o); Hd = guy(o, 'baker', 0, 0, t, CRY, {'aL': -2.2, 'aR': -2.2}); splat(o, Hd)
    sp = grid(6, 2, 1.5, 1.4, z0=-2.2, seed=4); crowd(o, sp, t, face=STAR, arms=1.0)
    for i, (x, z) in enumerate(sp[:8]):
        k = cl((t - W_GAVE + 0.1 - 0.08 * i) / 0.5); cake(o, T(*arc_pt((0, 2.4, 0.4), (x, 2.6, z), k, 1.2)) @ RZ(3 * k), 0.8)
    return o, cam((0, 3.2, 7.6), (0, 2.1, -1), (0, 3.0, 6.8), (0, 2.1, -1), k_(t, W_GAVE, L5), fov=46, t=t), DAY, {}
def s10(t):   # the mailman gets hit
    o = []; bright_town(o); hit = t > L5 + .35; Hd = guy(o, 'mail', 0, 0, t, VSHOCK if hit else GRIN, {'aR': -0.8, 'eR': 1.2})
    if hit: splat(o, Hd)
    else: ball(o, arc_pt((-2, 3, 2), (0, 2.8, 0.2), (t - L5 + .2) / .55, 0.3))
    puff(o, (0, 2.85, 0.3), t, L5 + .35); mailbox(o, -1.2, -0.3)
    return o, close((0, 0), 4.8, 3.8, k_(t, L5, W_CARR), t, h=2.15), DAY, {}
def s11(t):   # ...and now he carries everybody's homework
    o = []; bright_town(o); Hd = guy(o, 'mail', 0, 0, t, WINCE, {**walk(t, 5, .3), 'aL': -2.9, 'aR': -2.9, 'sL': .1, 'sR': .1}); splat(o, Hd)
    books(o, T(0, 3.0 + 0.05 * math.sin(t * 5), 0) @ RZ(0.05 * math.sin(t * 4)), 9 + int(3 * k_(t, W_CARR, L6)))
    crowd(o, grid(5, 2, 1.6, 1.4, z0=-2.6, seed=8), t, face=GRIN)
    return o, cam((0, 3.0, 7.6), (0, 3.0, 0), (0, 3.2, 7.0), (0, 3.4, 0), k_(t, W_CARR, L6), fov=48, t=t), DAY, {}
def s12(t):   # Dan gets hit
    o = []; bright_town(o); hit = t > L6 + .35; Hd = guy(o, 'dan', 0, 0, t, SHOCK if hit else GRIN, {'aR': -0.5 - 0.5 * math.sin(t * 12.5)})
    ballp(o, (0.78, drib(t), 0.4))
    if hit: splat(o, Hd)
    else: ball(o, arc_pt((2, 3, 2), (0, 2.7, 0.2), (t - L6 + .2) / .55, 0.3))
    puff(o, (0, 2.75, 0.3), t, L6 + .35)
    return o, close((0, 0), 5.6, 4.6, k_(t, L6, W_DRIB), t, up=0.3), DAY, {}
def s13(t):   # ...dribble all day long: exhausted crowd dribbles too
    o = []; bright_town(o); sp = grid(5, 4, 1.9, 1.8, z0=0, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=[WINCE, GRIN, SCARED][i % 3], nod=0.2, jump=0.05 * abs(math.sin(t * 12.5))))
    for i, (x, z) in enumerate(sp): ballp(o, (x + 0.75, drib(t + 0.03 * (i % 4)), z + 0.45), 0.25)
    return o, cam((0, 5.6, 9.0), (0, 1.3, -1.6), (0, 4.6, 7.6), (0, 1.4, -1.6), k_(t, W_DRIB, HU), fov=46, t=t), GOLDY, {}
def s14(t):   # huss: Dan low angle, snow on his head, crowd dribbles on the beat
    o = []; bright_town(o); per = 0.45
    Hd = person(o, 'dan', 'dan', T(0, 0, 0), {'face': GRIN if (t / per) % 2 < 1 else WINCE, 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3}, t); splat(o, Hd)
    ballp(o, (0.8, drib(t, per), 0.5), 0.3); sp = grid(5, 2, 1.7, 1.6, z0=-2.6, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0), (0.6, 1.3, 4.9), (0.1, 2.0, 0), k_(t, HU, HU + 1.3), fov=48, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s15(t):   # huss from above
    o = []; bright_town(o); per = 0.45; sp = grid(6, 5, 1.8, 1.7, z0=1, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 9, 7.5), (0, 0.8, -1.8), (0, 7.5, 6.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=50, t=t), DAY, {}
def s16(t):   # Me? Nobody hits a player.
    o = []; bright_town(o); milo(o, 0, 0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), nood=HAM)
    return o, cam((-0.6, 1.7, 5.2), (0.15, 2.1, 0), (0.5, 1.9, 4.5), (0.15, 2.15, 0), k_(t, L8, W_I8), fov=44, t=t), DAY, {}
def s17(t):   # I dodge everything: snowballs whizz past, he leans back like a player
    o = []; bright_town(o); lb = 0.5 * math.sin(min(math.pi, max(0, t - W_I8) * 3.2))
    milo(o, 0, 0, t, GRIN, dict(lean=-lb, aL=-1.2, aR=-1.2, sL=.6, sR=.6, kL=.4, kR=.4), nood=HAMSHOUT, narms=1.0)
    for i in range(5):
        k = (t - W_I8 - 0.12 * i) / 0.5; ball(o, (-4 + 8 * cl(k), 2.3 + 0.25 * (i % 3) - 0.15 * i, 0.3 - 0.2 * i), 0.18)
    crowd(o, grid(6, 2, 1.5, 1.4, z0=-3.0, seed=7), t, lambda i, x, z: dict(face=ANGRY, arms=0.6))
    return o, cam((0.6, 2.2, 6.4), (0, 1.9, 0), (0.3, 2.2, 5.6), (0, 1.95, 0), k_(t, W_I8, N1), fov=46, t=t), DAY, {}
def s18(t):   # Noodle: Bro is slippery.
    o = []; bright_town(o); return ncu(o, t, N1, L10 - 0.3, DAY, snowy=True)
def s19(t):   # little Lil opens a present
    o = []; bright_town(o); lid = eout((t - X('present', L10) + .05) / .35) if t > X('present', L10) - .05 else 0
    lil(o, -0.9, 0.2, t, SHOCK if lid > .3 else GIRL, {'aL': -1.2, 'aR': -1.2, 'eL': .6, 'eR': .6}, yaw=0.45)
    present(o, T(0.55, 0, 0.3), 0.55, lid=lid); rayburst(o, (0.55, 1.5, 0.4), t, X('present', L10), YEL, 1.4)
    return o, cam((0, 2.0, 5.6), (0, 1.5, 0), (0, 1.9, 4.8), (0, 1.5, 0), k_(t, L10, W_SNOW10), fov=46, t=t), DAY, {}
def s20(t):   # ...a snowball cannon (low angle, Lil standing next to it)
    o = []; bright_town(o); cannon(o, T(0.6, 0, 0) @ RY(-0.3), 0.25 + 0.1 * math.sin(t * 2))
    lil(o, -0.9, 0.4, t, STAR, {'aR': -2.7, 'sR': .3, 'aL': -0.5}, yaw=0.35); rayburst(o, (0.6, 2.0, -0.4), t, W_SNOW10 + .1, YEL, 1.8)
    return o, cam((0.2, 0.7, 5.0), (0, 1.5, 0), (0.1, 0.8, 4.2), (0, 1.6, 0), k_(t, W_SNOW10, L11), fov=50, t=t), DAY, {}
def s21(t):   # she smiled
    o = []; bright_town(o); lil(o, 0, 0, t, GIRL if t < L11 + .2 else GRIN, {'nod': -0.05, 'tilt': 0.1}); cannon(o, T(1.4, 0, -0.6) @ RY(-0.4))
    return o, close((0, 0), 3.6, 2.7, k_(t, L11, W_AIM), t, h=1.75, up=0.0), GLOOM, {}
def s22(t):   # ...and aimed it at the whole town (from behind Lil, the town in front)
    o = []; bright_town(o); kk = k_(t, W_AIM - .1, W_AIM + .6); cannon(o, T(0, 0, 3.0) @ RY(math.pi + 0.8 * (1 - kk)), 0.2)
    lil(o, -0.9, 3.4, t, GRIN, {'aR': -1.6}, yaw=math.pi); fight_crowd(o, t, grid(7, 4, 1.5, 1.4, z0=-1.5, seed=6))
    return o, cam((0.6, 2.4, 7.6), (0, 1.5, -2), (0.4, 2.2, 6.8), (0, 1.5, -2), kk, fov=48, t=t), GLOOM, {}
def s23(t):   # BOOM
    o = []; bright_town(o); d = max(0.0, t - BOOM); cannon(o, T(0, 0, 0) @ RY(0.35), 0.35, recoil=math.sin(min(math.pi, d * 9)), loaded=d < 0.02)
    lil(o, -1.2, 0.5, t, YELL if d > 0 else GRIN, {'aL': -2.8, 'aR': -2.8, 'lean': -0.2 * pulse(t, BOOM, .4)}, yaw=0.4)
    for i in range(12):
        a = i * 0.52; r = 0.4 + 2.2 * eout(d / 0.5)
        if d < 0.5: sph(o, T(0.6 + math.cos(a) * r * 0.7, 2.1 + math.sin(a) * r * 0.6, 1.3) @ S(0.25 * (1 - d * 1.6)), SNOW, 0.2, 1.0, shadow=False)
    sph(o, T(0.7 + 3 * d, 2.3 + 2 * d, 1.6 + 6 * d) @ S(0.6 + 1.5 * min(d, 0.6)), SNOW, 0.3)
    return o, cam((0.3, 1.6, 6.4), (0, 1.8, 0), (0.3, 1.6, 6.4), (0, 1.8, 0), 0, fov=50, t=t, shake=0.16 * max(0, 1 - d * 2.5)), DAY, {'flash': 0.6 * max(0, 1 - d * 6)}
def s24(t):   # one giant snowball hits everybody at once
    o = []; bright_town(o); k = cl((t - W_HIT + 0.3) / 0.35); sp = grid(7, 4, 1.4, 1.35, z0=-0.8, seed=6)
    if k < 1:
        crowd(o, sp, t, lambda i, x, z: dict(face=VSHOCK, arms=1.0)); sph(o, T(0, 7 - 4.5 * k, 8 - 10 * k) @ S(3.2), SNOW, 0.3)
    else:
        crowd(o, sp, t, lambda i, x, z: dict(face=VSHOCK, y=-0.9))
        r = random.Random(4)
        for i in range(26): sph(o, T(r.uniform(-5, 5), r.uniform(0.3, 1.6), r.uniform(-5.5, 1.2)) @ S(r.uniform(1.0, 1.8), r.uniform(0.7, 1.1), r.uniform(1.0, 1.6)), SNOW, 0.3)
    return o, cam((0, 4.6, 9.0), (0, 1.6, -1.5), (0, 4.8, 9.6), (0, 1.6, -1.5), k_(t, W_HIT, E1), fov=48, t=t, shake=0.15 * pulse(t, W_HIT + .05, .5)), DAY, {'flash': 0.4 * pulse(t, W_HIT + .05, .15)}
def s25(t):   # even the snowman
    o = []; bright_town(o); snowman(o, T(0, 0, 0), 1.0, -1.0 if t > E1 + .3 else 1.0, hit=eout((t - E1 - .25) / .2))
    return o, cam((0.3, 2.6, 5.2), (0, 2.3, 0), (0.2, 2.6, 4.6), (0, 2.4, 0), k_(t, E1, E2), fov=46, t=t, shake=.08 * pulse(t, E1 + .25, .3)), DAY, {}
def s26(t):   # even the dog
    o = []; bright_town(o); hit = t > E2 + .25; dog(o, T(0, 0, 0) @ RY(0.3), t, face=SCARED if hit else HAPPY, snow=eout((t - E2 - .25) / .2))
    return o, cam((0.4, 1.3, 3.0), (0, 0.75, 0), (0.3, 1.2, 2.6), (0, 0.75, 0), k_(t, E2, E3), fov=46, t=t, shake=.06 * pulse(t, E2 + .25, .3)), DAY, {}
def s27(t):   # even the clouds: a snowball punches a cloud
    o = []; bright_town(o); k = cl((t - E3 + .1) / .4); cloud(o, 0, 14, -10, 2.0, hit=eout((t - E3 - .3) / .2)); cloud(o, -6, 13, -14, 1.6); cloud(o, 6, 15.5, -16, 1.5)
    if k < 1: ball(o, (0.5 - 0.5 * k, 3 + 11 * k, -2 - 6.2 * k), 0.6)
    puff(o, (0, 14, -8), t, E3 + .3, 4.0, .5)
    return o, cam((0, 3.0, 6.0), (0, 11, -10), (0, 3.0, 5.5), (0, 12, -10), k_(t, E3, HEL), fov=52, t=t), DAY, {}
def s28(t):   # {helly}
    o = []; bright_town(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    sph(o, T(0, 2.62, 0) @ S(0.42, 0.18, 0.4), SNOW, 0.3)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L15), fov=44, t=t, sway=0), DAY, HELLY
def s29(t):   # the whole town bows to one tiny boss on top of the cannon (low angle)
    o = []; bright_town(o); cannon(o, T(0, 0, 0), 0.2, loaded=False); lil(o, 0, 0, t, STAR, {'aL': -2.8, 'aR': -2.8, 'sL': .4, 'sR': .4}, root=T(0, 1.45, 0.1), king=True)
    sp = [(x, z) for x, z in grid(8, 3, 1.4, 1.4, z0=2.2, seed=6)]
    crowd(o, sp, t, lambda i, x, z: dict(face=SAD, yaw=math.pi, lean=0.6 + 0.2 * math.sin(t * 4 + i), nod=0.3))
    return o, cam((0.6, 4.2, 8.6), (0, 2.4, 0), (0.3, 4.0, 7.6), (0, 2.5, 0), k_(t, L15, W_A15), fov=48, t=t), GLOOM, {}
def s30(t):   # a tiny boss
    o = []; bright_town(o); lil(o, 0, 0, t, GRIN, {'aR': -1.6, 'eR': 0.2, 'nod': -0.08}, king=True)
    return o, close((0, 0), 3.4, 2.6, k_(t, W_A15, L16), t, h=1.85, up=-0.15), GLOOM, {}
def s31(t):   # we carried her bags
    o = []; bright_town(o); lil(o, 0, 1.0, t, GRIN, {**walk(t, 6, .4), 'aR': -1.6}, king=True)
    for i, (who, x) in enumerate((('granny', -1.6), ('baker', 1.6), ('mail', -0.8), ('dan', 0.9))):
        z = -1.0 - 0.9 * (i // 2); Hd = guy(o, who, x, z, t, WINCE, {**walk(t, 6, .3), 'aL': -2.9, 'aR': -2.9})
        for j in range(3): bag(o, Hd @ T(0, 0.75 + 0.82 * j, 0), C(['#FF6FA8', '#FFC21A', '#8A5CF0'][(i + j) % 3]))
    return o, cam((0, 2.6, 7.6), (0, 2.0, -0.6), (0, 2.6, 6.6), (0, 2.1, -0.6), k_(t, L16, W_WE2), fov=48, t=t), GLOOM, {}
def s32(t):   # we built her a castle
    o = []; bright_town(o); castle(o, T(0, 0, -1.5)); lil(o, 0, 0, t, STAR, {'aL': -2.8, 'aR': -2.8}, root=T(0, 2.2, -1.2), king=True)
    crowd(o, grid(6, 1, 1.5, 1.4, z0=1.2, seed=2), t, lambda i, x, z: dict(face=WINCE, yaw=math.pi, arms=0.5))
    return o, cam((0.4, 4.4, 8.8), (0, 2.6, -1.2), (0.2, 4.2, 8.0), (0, 2.7, -1.2), k_(t, W_WE2, W_WE3), fov=48, t=t), DAY, {}
def s33(t):   # we gave her all our cookies
    o = []; bright_town(o); lil(o, 0, 0, t, STAR if int(t * 4) % 2 else GRIN, {'aR': -2.0, 'eR': 1.6}, king=True); cookie(o, T(0.25, 1.75, 0.45) @ RX(1.3), 1.0)
    r = random.Random(5)
    for i in range(40): cookie(o, T(r.uniform(-1.8, 1.8), 0.05 + 0.08 * (i % 5), r.uniform(-1.2, 0.8)) @ RX(r.uniform(-.4, .4)), 1.0)
    crowd(o, grid(5, 1, 1.6, 1.4, z0=-2.2, seed=8), t, face=CRY)
    return o, cam((0, 2.4, 5.4), (0, 1.5, 0), (0, 2.2, 4.4), (0, 1.55, 0), k_(t, W_WE3, L17), fov=46, t=t), DAY, {}
def s34(t):   # then she aimed at the bunny
    o = []; bright_town(o); bunny(o, T(0, 0, 1.6) @ S(1.5), t, face=SCARED if t > L17 + .4 else HAM); cannon(o, T(0, 0, -2.2), 0.05)
    lil(o, -1.2, -2.0, t, GRIN, {'aR': -1.6}, king=True)
    return o, cam((0, 1.2, 5.4), (0, 1.1, 0), (0, 1.15, 4.6), (0, 1.1, 0.4), k_(t, L17, PAT), fov=46, t=t), GLOOM, {}
def s35(t):   # PATRYK
    o = []; bright_town(o); bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    k = (t - PAT - 0.5) / 0.7
    if 0 < k < 1: ball(o, (-0.2, 1.8 + 0.4 * k, -5 + 6.5 * k), 0.4)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s36(t):   # and then... she aimed at me
    o = []; bright_town(o); cannon(o, T(0, 0, 0) @ RY(0.5 * (1 - k_(t, L19, X('me', L19)))), 0.15); lil(o, -1.1, 0.3, t, GRIN, {'aR': -1.6}, king=True)
    return o, cam((0.1, 1.95, 4.4), (0, 1.8, 0), (0.05, 1.9, 3.3), (0, 1.8, 0), k_(t, L19, L20), fov=48, t=t), GLOOM, {'sat': .8}
def s37(t):   # I dodged one, two, ten snowballs
    o = []; bright_town(o); ph = math.sin(t * 9)
    milo(o, 0, 0, t, GRIN, dict(lean=-0.35 * ph, roll=0.25 * math.cos(t * 9), aL=-1.2, aR=-1.2, sL=.7, sR=.7, kL=.4, kR=.4), nood=HAMSHOUT, narms=1.0)
    for i in range(9):
        k = ((t - L20) * 1.8 + i * 0.13) % 1; ball(o, (-5 + 10 * k, 1.2 + 0.25 * (i % 5), 0.6 - 0.3 * (i % 3)), 0.17)
    return o, cam((0.3, 2.2, 6.4), (0, 1.9, 0), (0.2, 2.1, 5.4), (0, 1.9, 0), k_(t, L20, W_SMOOTH), fov=46, t=t), DAY, {}
def s38(t):   # smooth like a player (low angle, finger guns)
    o = []; bright_town(o); milo(o, 0, 0, t, SMUG, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.2, sR=-0.2, lean=-0.06), nood=GRIN)
    return o, cam((-0.4, 1.0, 4.6), (0.1, 2.2, 0), (0.3, 1.1, 4.0), (0.1, 2.25, 0), k_(t, W_SMOOTH, L21), fov=48, t=t), GOLDY, {}
def s39(t):   # then I slipped on a cookie
    o = []; bright_town(o); k = eout((t - W_SLIP - .05) / .35); cookie(o, T(0.25 - 1.2 * k, 0.04, 0.5), 1.0)
    milo(o, 0, 0, t, SHOCK if k > 0 else SMUG, dict(lL=-1.3 * k, lR=-0.4 * k, aL=-2.6 * k, aR=-2.2 * k), nood=HAMSHOUT, narms=1.0,
         root=T(0, 0.55 * math.sin(math.pi * cl(k * 1.3)) + 0.1 * k, 0) @ RX(-1.3 * k))
    return o, cam((2.4, 2.0, 5.6), (0, 1.3, 0), (2.2, 1.9, 5.0), (0, 1.2, 0), k_(t, L21, W_SPLAT), fov=48, t=t), DAY, {}
def s40(t):   # Splat. Milo on his back, snow on his face
    o = []; bright_town(o); kk = t > W_SPLAT + .1
    Hd = milo(o, 0, 0, t, CRY, dict(aL=-2.9, aR=-2.9, sL=.5, sR=.5), nood=None, root=T(0, 0.35, 0) @ RX(-math.pi / 2))
    if kk: splat(o, Hd, 1.2)
    else: ball(o, (0, 5 - 4.6 * cl((t - W_SPLAT + .25) / .35), -2.1), 0.6)
    puff(o, (0, 0.6, -2.1), t, W_SPLAT + .1, 1.6); noodle(o, T(1.0, 0, -1.6) @ RY(-0.5) @ S(0.7), {'face': SCARED}, t=t)
    return o, cam((0, 3.9, -0.4), (0, 0.4, -1.9), (0, 3.4, -0.6), (0, 0.4, -1.9), k_(t, W_SPLAT, L22), fov=46, t=t, shake=.1 * pulse(t, W_SPLAT + .1, .3)), GLOOM, {'flash': .3 * pulse(t, W_SPLAT + .1, .12)}
def s41(t):   # Lil: your first order: throw one.
    o = []; bright_town(o); lil(o, 0, 0, t, YELL if talking(t, X('Your', L22), L23 - .2) else GRIN, {'aR': -1.6, 'eR': 0.0}, king=True)
    return o, close((0, 0), 3.6, 2.8, k_(t, L22, L23), t, h=1.85, up=-0.2), GLOOM, {}
def s42(t):   # I never threw a snowball in my life: Milo holds one like it's an alien
    o = []; bright_town(o); Hd = milo(o, 0, 0, t, SIDEEYE if t < X('life', L23) else SCARED, dict(aR=-1.6, eR=1.0, aL=-0.4), nood=HAM); splat(o, Hd)
    ball(o, (0.42, 2.05, 0.75), 0.2)
    return o, close((0.1, 0), 4.4, 3.6, k_(t, L23, N2), t, h=2.2), GLOOM, {}
def s43(t):   # Noodle: Bro... throw it.
    o = []; bright_town(o); return ncu(o, t, N2, L25 - .2, DAY, d0=2.2, d1=1.6, flat=True, snowy=True)
def s44(t):   # I threw it (big wind-up)
    o = []; bright_town(o); tt0 = X('threw', L25) + .15; Hd = milo(o, 0, 0, t, DETER if t < tt0 else YELL, {**throw(t, tt0), 'lean': 0.15 * (t > tt0)}, yaw=-0.4, nood=HAMSHOUT, narms=1.0); splat(o, Hd)
    if t < tt0: ball(o, (0.55, 3.2, -0.6), 0.2)
    else: ball(o, (0.4 - 6 * (t - tt0), 2.6 + 2 * (t - tt0), -1 - 10 * (t - tt0)), 0.2)
    return o, cam((1.6, 2.4, 5.4), (0, 2.1, 0), (1.4, 2.3, 4.8), (0, 2.1, 0), k_(t, L25, W_AROUND), fov=46, t=t), DAY, {}
TZ = -5 * 5.6 - 6
def s45(t):   # it flew around the clock tower...
    o = []; bright_town(o); k = cl((t - W_AROUND + .1) / (W_AND25 - W_AROUND + .1)); a = -math.pi / 2 + 2 * math.pi * k
    ball(o, (2.2 * math.cos(a), 7.3 + 0.6 * math.sin(2 * a), TZ + 2.2 * math.sin(a)), 0.25)
    for j in range(1, 6): kk = k - 0.03 * j; aa = -math.pi / 2 + 2 * math.pi * kk; sph(o, T(2.2 * math.cos(aa), 7.3 + 0.6 * math.sin(2 * aa), TZ + 2.2 * math.sin(aa)) @ S(0.2 - 0.03 * j), C('#DDEBFF'), 0.2, 0.6, shadow=False)
    crowd(o, grid(6, 2, 1.5, 1.4, z0=TZ + 9, seed=3), t, lambda i, x, z: dict(face=VSHOCK, yaw=math.pi, nod=-0.4))
    return o, cam((3.5, 5.0, TZ + 13), (0, 7.0, TZ), (2.5, 5.5, TZ + 11.5), (0, 7.2, TZ), k_(t, W_AROUND, W_AND25), fov=48, t=t), DAY, {}
def s46(t):   # ...and hit Lil right in the face
    o = []; bright_town(o); hit = t > W_FACE - .05; Hd = lil(o, 0, 0, t, VSHOCK if hit else GRIN, {'lean': -0.25 * pulse(t, W_FACE, .4), 'aL': -2.4 * hit, 'aR': -2.4 * hit}, king=True)
    if hit: splat(o, Hd, 1.1, cover=False)
    else: ball(o, arc_pt((2, 4, 3), (0, 1.9, 0.3), (t - W_AND25 + .1) / (W_FACE - W_AND25 + .05), 0.3), 0.2)
    puff(o, (0, 1.95, 0.4), t, W_FACE - .05, 1.2)
    return o, close((0, 0), 3.8, 3.0, k_(t, W_AND25, L26), t, h=1.85, up=-0.1, shake=.1 * pulse(t, W_FACE, .3)), DAY, {'flash': .35 * pulse(t, W_FACE - .05, .12)}
def s47(t):   # Now I was the boss of the boss of the whole town (low angle, Lil's crown on Milo, the town bows)
    o = []; bright_town(o); Hd = milo(o, 0, 0, t, STAR, dict(aL=-2.8, aR=-2.8, sL=.4, sR=.4), nood=HAMSHOUT, narms=1.0); crown(o, Hd @ T(0, 0.05, 0), 1.25)
    crowd(o, [(x, z) for x, z in grid(8, 3, 1.4, 1.4, z0=-1.6, seed=6)], t, lambda i, x, z: dict(face=SHOCK, lean=0.55, nod=0.3))
    return o, cam((0.5, 0.9, 6.0), (0, 2.3, 0), (0.2, 1.0, 5.2), (0, 2.4, 0), k_(t, L26, L27), fov=50, t=t), GOLDY, {}
def party(o, t):
    bright_town(o); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); Hd = milo(o, -1.9, .7, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.); crown(o, Hd @ T(0, 0.05, 0), 1.25)
    lil(o, 1.9, .7, t, GRIN, dance(t, 1.5, GRIN))
    crowd(o, grid(7, 4, 1.5, 1.4, z0=-2.8, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - W_PARTY, n=90, seed=6, spread=7)
def s48(t):   # party! even the potato sang
    o = []; bright_town(o); potato(o, T(0, 0, 0), t, .4 * (t > X('potato', L27))); crowd(o, grid(6, 2, 1.5, 1.4, z0=-2.4, seed=3), t, lambda i, x, z: dict(face=STAR, arms=1., jump=.3 * abs(math.sin(t * 9 + i)) * (t > W_PARTY)))
    confetti(o, (0, 4.5, 0), t - W_PARTY, n=60, seed=6, spread=6)
    return o, cam((0, 2.0, 6.4), (0, 1.9, 0), (0, 2.0, 5.4), (0, 2.0, 0), k_(t, L27, PAPA), fov=46, t=t), DAY, {}
def s49(t):
    o = []; party(o, t); return o, cam((-.6, 2.4, 7.2), (0, 2.0, -.5), (.6, 2.4, 6.4), (0, 2.1, -.5), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), DAY, {}
def s50(t):
    o = []; party(o, t); return o, cam((0, 7.0, 9.5), (0, 1.4, -1.5), (0, 5.2, 8), (0, 1.6, -1.5), k_(t, PAPA + 1.5, L29), fov=52, t=t), DAY, {}
def s51(t):   # but now the whole town wants to hit the player: everybody turns, snowballs up
    o = []; bright_town(o); kk = eout((t - L29) / .4)
    crowd(o, grid(8, 4, 1.4, 1.35, z0=-1.4, seed=6), t, lambda i, x, z: dict(face=GRIN if i % 3 else ANGRY, yaw=(1 - kk) * 2.8 * (1 if i % 2 else -1), arms=0.6 * kk))
    for i, (x, z) in enumerate(grid(8, 4, 1.4, 1.35, z0=-1.4, seed=6)):
        if kk > .5 and i % 2 == 0: ball(o, (x + 0.55, 2.55, z), 0.16)
    milo(o, 0, 1.6, t, SCARED, yaw=math.pi, nood=HAM)
    return o, cam((0, 3.6, 8.6), (0, 1.9, -1), (0, 3.2, 7.4), (0, 1.9, -1), k_(t, L29, L30), fov=46, t=t), GLOOM, {'sat': .8}
def s52(t):   # so I'm hiding: Milo peeks out behind a snowman
    o = []; bright_town(o); snowman(o, T(0.3, 0, 0.6), 1.05); pk = 0.35 * math.sin(min(math.pi, max(0, t - X('hiding', L30)) * 3))
    milo(o, 0, 0, t, SCARED, dict(lean=0.2, roll=-0.25 - pk), nood=HAMFLAT, root=T(-0.85 - pk, 0, -0.3))
    return o, cam((0, 2.3, 6.2), (-0.3, 2.0, 0), (0, 2.2, 5.4), (-0.3, 2.0, 0), k_(t, L30, W_BEC), fov=46, t=t), GLOOM, {}
def s53(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_SNOW1 - .12, s02), (L2 - .08, s03), (W_AND2 - .1, s04), (L3 - .08, s05), (W_GR - .08, s06), (W_DANCE - .1, s07), (L4 - .08, s08), (W_GAVE - .1, s09),
        (L5 - .08, s10), (W_CARR - .1, s11), (L6 - .08, s12), (W_DRIB - .1, s13), (HU - .08, s14), (HU + 1.3, s15), (L8 - .1, s16), (W_I8 - .08, s17), (N1 - .1, s18),
        (L10 - .08, s19), (W_SNOW10 - .1, s20), (L11 - .08, s21), (W_AIM - .1, s22), (BOOM - .08, s23), (W_HIT - .1, s24), (E1 - .08, s25), (E2 - .05, s26), (E3 - .05, s27),
        (HEL - .1, s28), (L15 - .1, s29), (W_A15 - .08, s30), (L16 - .08, s31), (W_WE2 - .08, s32), (W_WE3 - .08, s33), (L17 - .08, s34), (PAT - .08, s35), (L19 - .08, s36),
        (L20 - .08, s37), (W_SMOOTH - .08, s38), (L21 - .08, s39), (W_SPLAT - .08, s40), (L22 - .08, s41), (L23 - .08, s42), (N2 - .1, s43), (L25 - .08, s44),
        (W_AROUND - .08, s45), (W_AND25 - .08, s46), (L26 - .08, s47), (L27 - .08, s48), (PAPA - .08, s49), (PAPA + 1.5, s50), (L29 - .08, s51), (L30 - .08, s52), (W_BEC - .1, s53)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SNOWBALL HIT', '= NEW BOSS']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['snowball'], ['boss.'], ['mailbox.'], ['cakes.'], ['homework.'], ['player.'], ['slippery.'], ['cannon.'], ['Boom!'], ['clouds.'], ['tiny'], ['castle.'],
               ['cookies.'], ['ten'], ['Splat.'], ['tower...'], ['face.'], ['party!'], ['hiding.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 25
