"""Episode 46 (the town talent show in the new town theater; new theater set: rows of red velvet seats full of people, a wooden stage
with red curtains, gold trim, footlights and a spotlight circle, a giant cake at the side of the stage; plus a street with Grandma's
house, the baker's shop, the mailman's bedroom, the theater roof with a money pile up to the moon, and a backstage mirror with bulbs):
in this town, if you laugh, you pay whoever made you laugh one dollar.
Frame 1: Milo's big face in the packed theater; FIRST_HIT 0.3 s: the kid next to him wears a clown nose, the girl on the other side
bursts out laughing and a dollar flies out of her pocket into the clown kid's hand.
Montage: one giggle, one dollar; Grandma laughed at a duck, now the duck owns her house; the baker laughed at his own cake, now he owes
himself money (passes a dollar from hand to hand); the mailman laughed in his sleep, woke up broke (pockets out, a moth); nobody laughs.
Talent show, zero smiles. Milo (player skin): players don't laugh, we smirk; Noodle: "Bro. You laugh at everything." (flash: Milo
cracking up at a rubber duck). Mayor Hush walks on stage with a rubber chicken, wants every dollar and never laughs; he slips on a
banana, the room holds it in; Dan snorts so hard his basketball bounces by itself ({huss} at 27.3 s, inside the story); everybody
laughs, dollars fly to the mayor; Milo holds it in (face red, then blue); the mayor's money pile pokes the moon and the moon laughs
too ({helly}). Milo does the one thing a player never does; Noodle: "Bro. Do the cake."; Milo slips on the banana and falls face first
into a giant cake; the mayor shakes, lips wiggle, he laughs a million times: a million dollars fly back to Milo, he throws it to the
crowd; the bunny yells for everybody ({patryk}); everybody laughs for free, the potato sings ({papa_fritas}). Backfire: Milo sees
himself in the backstage mirror covered in cake, Noodle: "Bro. Your face.", Milo laughs at himself and pays himself, forever,
because... -> line 1.
Mayor episode (ep44 had him, ep45 not); the mayor loses to Milo's self-sacrifice slapstick (hero saves the day, not Noodle), then a
backfire where Milo pays himself in a loop (nobody takes anything from him)."""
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
WOOD = C('#B9824A'); DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINK = C('#FF6FA8'); CYAN = C('#3FE0F0')
VELV = C('#B8202E'); DVELV = C('#7A1420'); CARPET = C('#5A1A2A'); WALLC = C('#6A3A6A'); CREAM = C('#FFF1D6')
CASH = C('#4FB548'); CASH2 = C('#BFF0A8'); DUCKC = C('#FFD23A'); BEAK = C('#FF8A1A'); STEEL = C('#C9CED8')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A7A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15)); DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3))
STAGEL = dict(ENV_ROOM, sunc=hexc('#FFE8C8', 2.25))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_PAY = X('pay'); L2 = X('One'); W_ONE2 = X('One', L2 + .1); L3 = X('Grandma'); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_HE5 = X('He', L5); L6 = X('So'); W_EVER = X('Ever', L6)
L7 = X('Tonight'); W_ZERO = X('Zero'); L8 = X('Me?'); W_PLAYERS = X('Players'); N1 = X('Bro.'); W_YOU9 = X('You', N1)
W_EVERYTHING = X('everything.'); L10 = X('Then'); W_WITH = X('with', L10); L11 = X('He', W_WITH); W_AND11 = X('And', L11)
L12 = X('He', W_AND11); W_SLIP = X('slipped', L12); W_BANANA = X('banana.', L12); W_THE12 = X('The', L12); L13 = X('But', W_THE12)
W_SNORT = X('snorted'); W_BB = X('basketball'); HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1)
L14 = X('Everybody', HU3); W_DOLL = X('Dollars'); L15 = X('I', W_DOLL); W_MY15 = X('My', L15); W_THEN15 = X('Then', W_MY15)
L16 = X('The', W_THEN15); W_HIS16 = X('his', L16); W_AND16 = X('And', L16); HEL = X('What'); L17 = X('So', HEL)
W_PLAYER17 = X('player', L17); N2 = X('Bro.', L17); W_DO = X('Do', N2); L19 = X('I', W_DO); W_FELL = X('fell', L19)
W_CAKE19 = X('cake.', W_FELL); L20 = X('The', W_CAKE19); W_HIS20 = X('His', L20); W_ANDTHEN = X('And', W_HIS20)
L21 = X('He', W_ANDTHEN); W_A21 = X('A', L21); L22 = X('I', W_A21); W_THE22 = X('The', L22); PAT = X('Patryk!')
L23 = X('Everybody', PAT); W_POT = X('potato'); PAPA = X('Papa'); L24 = X('Then', PAPA); N3 = X('Bro.', L24)
W_YOUR = X('Your', N3); L26 = X('I', W_YOUR); W_SO26 = X('So', L26); W_FOREVER = X('Forever.'); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
_SKIN0 = _cast.SKIN
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, skin=None, cake=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    if skin is not None: _cast.SKIN = skin
    Hd = person(o, 'milo', 'milo', M, P, t); _cast.SKIN = _SKIN0
    if cake > 0: frosting(o, Hd, cake)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, nose=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t, nose=nose)
    if who.startswith('mail'): mailcap(o, Hd)
    if who == 'baker': cyl(o, Hd @ T(0, 0.5, 0) @ S(0.3, 0.12, 0.3), PAPER, 0.2); sph(o, Hd @ T(0, 0.72, 0) @ S(0.4, 0.22, 0.4), PAPER, 0.2)
    return Hd, M, P
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0, hat=True, stage=True):
    M = T(x, y, z) @ RY(yaw + (math.pi if stage else 0.0)); P = {**idle(t, 2.0), 'face': face, **(pose or {})}
    if hat: Hd = person(o, 'mayor', 'mayor', M, P, t)
    else:
        n0 = len(o); Hd = person(o, 'mayor', 'mayor', M, P, t)
        hp = Hd[:3, 3]; o[n0:] = [ob for ob in o[n0:] if not (ob.M[1, 3] > hp[1] + 0.3 and abs(ob.M[0, 3] - hp[0]) < 0.8 and abs(ob.M[2, 3] - hp[2]) < 0.8)]
    return Hd, M, P
def tophat(o, M):
    cyl(o, M @ S(0.55, 0.035, 0.55), C('#1C1C22'), 0.6); cyl(o, M @ T(0, 0.37, 0) @ S(0.36, 0.36, 0.36), C('#1C1C22'), 0.6)
    cyl(o, M @ T(0, 0.12, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
def mailcap(o, Hd, s=1.0):
    box(o, Hd @ T(0, 0.4 * s, 0), 0.41 * s, 0.09 * s, 0.39 * s, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33 * s, 0.45 * s), 0.36 * s, 0.03 * s, 0.14 * s, C('#1A2440'), 0.03, 0.4)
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
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, extra=None, cake=False):
    B = noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if extra: extra(B)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- props
def dollar(o, M, s=1.0):
    box(o, M, 0.3 * s, 0.14 * s, 0.012 * s, CASH, 0.01, 0.3)
    box(o, M @ T(0, 0, 0.013 * s), 0.1 * s, 0.09 * s, 0.003 * s, CASH2, 0.005, 0.2, shadow=False)
    box(o, M @ T(0, 0, -0.013 * s), 0.1 * s, 0.09 * s, 0.003 * s, CASH2, 0.005, 0.2, shadow=False)
def fly_bill(o, p, q, t, t0, dur=0.5, s=1.0, h=1.0, seed=0):
    u = k_(t, t0, t0 + dur)
    if 0 < u < 1: dollar(o, T(*arc_p(p, q, u, h)) @ RY(u * 7 + seed) @ RX(0.6 * math.sin(u * 9 + seed)) @ RZ(u * 4), s)
    return u
def bills_stream(o, p, q, t, t0, t1, n=10, s=1.0, h=1.0, dur=0.55, seed=0):
    """a steady stream of dollars from p to q between t0 and t1"""
    if t < t0 or t > t1 + dur: return
    for k in range(n):
        st = t0 + (t1 - t0) * k / n
        r = random.Random(seed * 100 + k); j = (r.uniform(-.4, .4), r.uniform(-.2, .3), r.uniform(-.3, .3))
        fly_bill(o, (p[0] + j[0], p[1] + j[1], p[2] + j[2]), q, t, st, dur, s, h * r.uniform(.6, 1.3), k)
def stack(o, M, n, s=1.0):
    for i in range(n): box(o, M @ T(0.02 * math.sin(i * 2.3), 0.04 * s * i + 0.02 * s, 0) @ RY(0.15 * math.sin(i * 1.7)), 0.3 * s, 0.02 * s, 0.14 * s, CASH, 0.01, 0.3)
def cashpile(o, M, h, seed=3):
    """mound of dollar bundles, height h"""
    if h <= 0.02: return
    cone(o, M @ T(0, h * 0.5, 0) @ S(h * 0.55 + 0.4, h * 0.5, h * 0.55 + 0.4), CASH, 0.3)
    r = random.Random(seed)
    for i in range(int(min(26, 6 + h * 3))):
        yy = r.uniform(0.05, 0.95); rr = (h * 0.55 + 0.4) * (1 - yy) * 0.95; a = r.uniform(0, 6.28)
        box(o, M @ T(math.cos(a) * rr, yy * h, math.sin(a) * rr) @ RY(a) @ RZ(0.5), 0.34, 0.06, 0.16, CASH2 if i % 3 == 0 else CASH, 0.02, 0.3)
def cashtower(o, M, h, seed=5):
    if h <= 0.02: return
    cyl(o, M @ T(0, h / 2, 0) @ S(1.5, h / 2, 1.5), CASH, 0.3)
    r = random.Random(seed)
    for i in range(int(min(40, 4 + h))):
        yy = r.uniform(0.02, 0.98) * h; a = r.uniform(0, 6.28)
        box(o, M @ T(math.cos(a) * 1.5, yy, math.sin(a) * 1.5) @ RY(-a) @ RZ(0.4 * r.uniform(-1, 1)), 0.34, 0.08, 0.16, CASH2 if i % 3 == 0 else CASH, 0.02, 0.3)
    cone(o, M @ T(0, h + 0.4, 0) @ S(1.6, 0.4, 1.6), CASH, 0.3)
def duck(o, M, t, face=SMUG, crown=False):
    box(o, M @ T(0, 0.35, 0), 0.32, 0.25, 0.42, DUCKC, 0.15, 0.4)
    box(o, M @ T(0, 0.45, -0.42) @ RX(0.6), 0.14, 0.12, 0.08, DUCKC, 0.06, 0.4)
    H = M @ T(0, 0.86 + 0.03 * math.sin(t * 6), 0.25); box(o, H, 0.2, 0.2, 0.2, DUCKC, 0.1, 0.4, face=face)
    box(o, H @ T(0, -0.06, 0.24), 0.12, 0.04, 0.1, BEAK, 0.03, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.14, 0.04, 0.05), 0.09, 0.04, 0.14, BEAK, 0.03, 0.4)
    if crown:
        for i in range(5): cone(o, H @ T(-0.14 + 0.07 * i, 0.3, 0) @ S(0.04, 0.12, 0.04), GOLD, 0.9)
        cyl(o, H @ T(0, 0.22, 0) @ S(0.18, 0.04, 0.18), GOLD, 0.9)
def rubber_chicken(o, M, sq=0.0):
    sph(o, M @ S(0.12, 0.5 * (1 - 0.3 * sq), 0.12), C('#FFE36A'), 0.5)
    H = M @ T(0, 0.55 * (1 - 0.3 * sq), 0); sph(o, H @ S(0.13), C('#FFE36A'), 0.5)
    box(o, H @ T(0, 0.14, 0), 0.03, 0.06, 0.09, RED, 0.02, 0.4); cone(o, H @ T(0, 0, 0.16) @ RX(1.57) @ S(0.04, 0.09, 0.04), BEAK, 0.4)
    for q in (-1, 1): sph(o, H @ T(q * 0.07, 0.03, 0.1) @ S(0.03), INK, 0.6)
def banana(o, M, s=1.0, peel=False):
    for i in range(5):
        a = -0.6 + 0.3 * i; box(o, M @ T(math.sin(a) * 0.35 * s, (1 - math.cos(a)) * 0.35 * s + 0.06 * s, 0) @ RZ(a), 0.09 * s, 0.06 * s, 0.07 * s, C('#FFE135'), 0.04, 0.5)
    if peel:
        for q in (-1, 1): box(o, M @ T(q * 0.3 * s, 0.03 * s, 0.15 * s) @ RY(q * 0.6), 0.16 * s, 0.015 * s, 0.05 * s, C('#FFE135'), 0.01, 0.5)
def cake(o, M, splat=0.0, face=None):
    cols = (C('#FF9FC0'), PAPER, C('#FF9FC0'))
    for i, (r, h) in enumerate(((1.4, 0.55), (1.05, 0.5), (0.7, 0.45))):
        y = sum(hh * 2 for _, hh in ((1.4, 0.55), (1.05, 0.5), (0.7, 0.45))[:i]) + h
        cyl(o, M @ T(0, y, 0) @ S(r, h, r), cols[i], 0.4)
        for k in range(10): sph(o, M @ T(math.cos(k * 0.628) * r, y + h, math.sin(k * 0.628) * r) @ S(0.12), PAPER, 0.3)
    if splat < 0.5: sph(o, M @ T(0, 3.2, 0) @ S(0.22), RED, 0.7)
    if splat > 0:
        r = random.Random(8)
        for k in range(16):
            u = cl(splat * 1.5); a = r.uniform(0, 6.28); d = 1.2 + 2.2 * u * r.uniform(.4, 1)
            sph(o, M @ T(math.cos(a) * d, 2.2 + 2.0 * math.sin(math.pi * u) * r.uniform(.3, 1), math.sin(a) * d * 0.6 + 0.5) @ S(0.22 * (1 - 0.4 * u) + 0.05), PAPER, 0.3)
def frosting(o, Hd, k=1.0):
    sph(o, Hd @ T(0, 0.38, 0.02) @ S(0.46 * k, 0.22 * k, 0.42 * k), PAPER, 0.3)
    for q in (-1, 1): sph(o, Hd @ T(q * 0.25, 0.1, 0.33) @ S(0.11 * k), PAPER, 0.3); sph(o, Hd @ T(q * 0.1, -0.22, 0.34) @ S(0.08 * k), C('#FF9FC0'), 0.3)
    sph(o, Hd @ T(0.05, 0.62, 0) @ S(0.12 * k), RED, 0.7)
def moth(o, p, t):
    box(o, T(*p), 0.03, 0.03, 0.08, C('#8A7A6A'), 0.02, 0.3)
    for q in (-1, 1): box(o, T(p[0] + q * 0.1, p[1], p[2]) @ RZ(q * (0.4 + 0.6 * math.sin(t * 30))), 0.1, 0.01, 0.07, C('#CFC2B0'), 0.01, 0.2)
def zzz(o, p, t, n=3):
    for i in range(n):
        u = ((t * 0.8 + i / n) % 1.0); s = 0.12 + 0.12 * u
        q = (p[0] + 0.4 * u, p[1] + 1.2 * u, p[2])
        box(o, T(q[0], q[1] + s, q[2]), s, 0.025, 0.02, INK, 0.01, 0.2, shadow=False); box(o, T(q[0], q[1] - s, q[2]), s, 0.025, 0.02, INK, 0.01, 0.2, shadow=False)
        box(o, T(*q) @ RZ(-0.785), s * 1.3, 0.025, 0.02, INK, 0.01, 0.2, shadow=False)
def bed(o, M, cover=C('#6FA8E8')):
    box(o, M @ T(0, 0.35, 0), 1.0, 0.35, 1.8, DWOOD, 0.05, 0.3); box(o, M @ T(0, 0.8, 0.0), 0.95, 0.12, 1.75, PAPER, 0.08, 0.2)
    box(o, M @ T(0, 0.95, 0.35), 0.98, 0.1, 1.35, cover, 0.08, 0.2); box(o, M @ T(0, 0.98, -1.45), 0.6, 0.12, 0.25, PAPER, 0.1, 0.2)
    box(o, M @ T(0, 1.0, -1.85), 1.0, 1.0, 0.08, DWOOD, 0.05, 0.3)
def moon(o, M, face=HAPPY, shake=0.0, t=0.0):
    R = M @ RZ(0.12 * shake * math.sin(t * 30))
    sph(o, R @ S(1.0), C('#FFF4C2'), 0.2, 0.9)
    box(o, R @ T(0, 0, 0.9), 0.52, 0.46, 0.12, C('#FFF4C2'), 0.1, 0.2, 0.9, face=face)
    for a, b, r in ((0.5, 0.55, 0.14), (-0.55, -0.35, 0.1), (0.2, -0.6, 0.08)): sph(o, R @ T(a, b, 0.86) @ S(r, r, 0.08), C('#EFE0A8'), 0.2, 0.6)

# ---------- the theater: audience rows face +z, the stage is at +z (z 5.4..12), the back wall at z = -7.6
STAGE_Y = 1.1; SZ = 8.2
def theater(o, t, seats=True, spot=1.0, shake=0.0):
    ground(o, T(0, -0.1, 0) @ S(20, 0.1, 20), CARPET, checker=0.0, gloss=0.1)
    for x in (-1.0, 1.0): ground(o, T(x * 0.0, 0.01, -1.0) @ S(0.55, 0.01, 6.5), C('#7A2A3A'))
    box(o, T(0, 3.8, -7.7), 8.0, 3.8, 0.15, WALLC, 0.02, 0.1)
    for y in (6.2, 0.7): box(o, T(0, y, -7.53), 7.9, 0.06, 0.03, GOLD, 0.01, 0.6, 0.6, shadow=False)
    box(o, T(0, 2.2, -7.5), 0.9, 1.3, 0.05, C('#8B4A2B'), 0.03, 0.3); box(o, T(0, 3.85, -7.48), 0.5, 0.18, 0.03, C('#3BE07A'), 0.02, 0.3, 1.5, shadow=False)
    for q in (-1, 1):
        box(o, T(q * 7.6, 3.8, 1.5), 0.15, 3.8, 9.5, C('#7E4A7E'), 0.02, 0.1, shadow=False)
        for z in (-5.0, -1.0, 3.0): sph(o, T(q * 7.4, 3.4, z) @ S(0.18, 0.26, 0.12), C('#FFE6A8'), 0.3, 1.8, shadow=False)
    # stage
    box(o, T(0, STAGE_Y / 2, SZ + 0.6), 7.4, STAGE_Y / 2, 3.4, WOOD, 0.04, 0.4)
    box(o, T(0, STAGE_Y - 0.04, SZ - 2.8), 7.4, 0.05, 0.08, GOLD, 0.02, 0.6, 0.3)
    for i in range(12): sph(o, T(-6.0 + 12.0 * i / 11, STAGE_Y + 0.08, SZ - 2.75) @ S(0.12, 0.07, 0.1), C('#FFE27A'), 0.3, 2.0, shadow=False)
    if spot > 0: cyl(o, T(0, STAGE_Y + 0.012, SZ) @ S(1.6, 0.01, 1.6), C('#FFF6D8'), 0.1, 0.8 * spot, shadow=False)
    box(o, T(0, 4.6, SZ + 4.0), 7.5, 4.6, 0.12, VELV, 0.02, 0.2)
    for i in range(14): box(o, T(-6.9 + 1.06 * i, 4.6, SZ + 3.85), 0.12, 4.5, 0.08, DVELV, 0.06, 0.2)
    for q in (-1, 1):
        box(o, T(q * 6.6, 4.6, SZ - 1.6), 1.1, 4.6, 0.4, VELV, 0.25, 0.2)
        box(o, T(q * 7.75, 5.0, SZ - 2.0), 0.35, 5.0, 0.35, GOLD, 0.05, 0.6, 0.2)
    box(o, T(0, 8.7, SZ - 1.8), 7.6, 0.75, 0.3, VELV, 0.2, 0.2, shadow=False)
    for i in range(10): sph(o, T(-6.3 + 1.4 * i, 7.9, SZ - 1.65) @ S(0.42, 0.3, 0.2), DVELV, 0.2, shadow=False)
    box(o, T(0, 9.5, SZ - 2.0), 7.9, 0.12, 0.4, GOLD, 0.03, 0.6, 0.3, shadow=False)
    for i in range(7): tor(o, T(-3.6 + 1.2 * i, 7.0, SZ + 3.8) @ RX(math.pi / 2) @ S(0.32), (YEL, PINK, CYAN)[i % 3], 0.3, 1.8)
ROWZ = (3.4, 1.8, 0.2, -1.4, -3.0, -4.6)
def SEATS(rows=ROWZ, x0=-5.2, x1=5.2, dx=1.3, seed=1, aisle=True):
    r = random.Random(seed); sp = []
    for j, z in enumerate(rows):
        n = int((x1 - x0) / dx) + 1
        for i in range(n):
            x = x0 + i * dx + r.uniform(-.08, .08)
            if aisle and abs(x) < 0.5: continue
            sp.append((x, z))
    return sp
def audience(o, t, spots, fn=None, face=None, seed=0, keep=None, camx=0.4, camz=9.0, seats=True, faceaway=False):
    for i, (x, z) in enumerate(spots):
        if keep and not keep(x, z): continue
        if seats:
            box(o, T(x, 0.62, z - 0.5), 0.55, 0.62, 0.1, VELV, 0.06, 0.3); box(o, T(x, 0.35, z - 0.15), 0.55, 0.08, 0.3, DVELV, 0.05, 0.3)
        yaw = 0.0 if faceaway else 0.5 * math.atan2(camx - x, camz - z)
        d = dict(face=face if face is not None else [WINCE, NEUTRAL, SIDEEYE, SAD][i % 4], yaw=yaw, nod=0.04 * math.sin(t * 2 + i))
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, seed + i, t, **d)
SP_ALL = SEATS(seed=1)
FRONT = lambda x, z: not (abs(x) < 2.6 and z > 2.5)

# ================= shots
CLN = (-1.0, 3.0); GIG = (1.0, 3.0)      # shot 1: the clown kid, the giggling girl, Milo between them in front
def s01(t):   # FRAME 1: Milo's big face in the packed theater; 0.3 s: the girl next to him cracks up at the clown kid, a dollar flies to him
    o = []; theater(o, t); hit = t > FIRST_HIT
    audience(o, t, SP_ALL, keep=FRONT, fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 3 == 0 else [WINCE, SIDEEYE, NEUTRAL][i % 3]))
    body(o, 'kid1', CLN[0], CLN[1], t, GRIN if not hit else STAR, dict(aR=-2.6, eR=1.2, sR=0.3) if hit else dict(aL=-1.4, eL=1.6, aR=-1.4, eR=1.6), yaw=0.6, nose=True)
    body(o, 'kid2', GIG[0], GIG[1], t, GIRLLAUGH if hit else WINCE, dict(lean=-0.15 * hit, aL=-0.8, eL=1.2), yaw=-0.6)
    fly_bill(o, (GIG[0], 1.3, GIG[1] + 0.3), (CLN[0] - 0.4, 3.1, CLN[1] + 0.3), t, FIRST_HIT + .02, 0.5, 1.6, 1.2)
    if t > FIRST_HIT + .52: dollar(o, T(CLN[0] - 0.45, 3.15, CLN[1] + 0.3) @ RZ(0.3), 1.6)
    milo(o, 0.0, 4.4, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.0, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, (CLN[0] - 0.4, 3.4, CLN[1] + 0.5), t, FIRST_HIT + .5, 1.2)
    return o, cam((0.2, 2.5, 8.3), (0.0, 2.55, 0.0), (0.2, 2.5, 8.0), (0.0, 2.55, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...you pay whoever made you laugh one dollar: close on the clown kid, STAR, waving the dollar, the stack in his hand grows
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2), seed=2), face=WINCE)
    Hd, M, P = body(o, 'kid1', 0.0, 3.4, t, STAR, dict(aL=-2.7, eL=0.3, aR=-2.7, eR=0.3, sL=0.3, sR=0.3), nose=True)
    for q in (-1, 1): dollar(o, M @ T(q * 0.72, 3.15, 0.15) @ RZ(0.4 * q + 0.2 * math.sin(t * 9)), 1.5)
    dingfx(o, pt(Hd, (0, 0.6, 0.3)), t, X('dollar.') + .05, 1.4, CASH2)
    return o, close((0.0, 3.4), 4.4, 3.8, k_(t, W_PAY - .1, L2), t, h=2.3), ROOM, {}
def s03(t):   # one giggle: close on a kid who giggles (GRIN), ZIP, a dollar shoots out of his pocket
    o = []; theater(o, t); g = X('giggle.') + .05; audience(o, t, SEATS(rows=(1.8,), seed=3), face=WINCE)
    Hd, M, P = body(o, 'kid3', 0.0, 3.4, t, GRIN if t > g - .2 else WINCE, dict(aL=-0.9, eL=1.4, lean=-0.1 * (t > g)))
    fly_bill(o, pt(M, (0.4, 1.0, 0.3)), (3.0, 4.0, 3.0), t, g, 0.5, 1.4, 0.8)
    return o, close((0.0, 3.4), 3.6, 3.1, k_(t, L2 - .1, W_ONE2), t, h=2.2), ROOM, {}
def s04(t):   # one dollar: the clown kid's stack of dollars pops up one bill at a time, ding
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2), seed=4), fn=lambda i, x, z: dict(face=GRIN if i % 4 == 0 else WINCE))
    Hd, M, P = body(o, 'kid1', 0.0, 3.4, t, STAR, dict(aL=-1.4, eL=1.4, aR=-1.4, eR=1.4), nose=True)
    n = 3 + int(14 * k_(t, W_ONE2, L3)); stack(o, M @ T(0, 1.65, 0.75), n, 1.2)
    bills_stream(o, (2.5, 2.0, 1.8), pt(M, (0, 2.0, 0.75)), t, W_ONE2 - .1, L3, 6, 1.1, 0.8, 0.35, 4)
    return o, cam((0.4, 2.9, 7.6), (0, 2.1, 3.4), (0.35, 2.8, 7.1), (0, 2.1, 3.4), k_(t, W_ONE2 - .1, L3), fov=48, t=t), ROOM, {}
def street(o, t): bright_town(o, depth=3, near=1)
def s05(t):   # Grandma laughed at a duck: on the street the duck quacks, Grandma cracks up, a dollar flies to the duck
    o = []; street(o, t); g = X('duck.') + .05
    body(o, 'granny', -1.0, 1.0, t, GIRLLAUGH if t > g - .2 else HAPPY, dict(lean=-0.15, aL=-0.7, eL=1.3, aR=-0.7, eR=1.3), yaw=0.6)
    duck(o, T(1.1, 0.25 * pulse(t, g, .4), 1.2) @ RY(-0.7) @ S(1.4), t, SMUG)
    fly_bill(o, (-0.8, 1.4, 1.3), (1.1, 1.8, 1.4), t, g + .1, 0.5, 1.4, 1.0); dingfx(o, (1.2, 2.4, 1.4), t, g + .6, 1.0)
    return o, cam((0.3, 2.3, 7.2), (0, 1.4, 0.8), (0.3, 2.3, 6.6), (0, 1.4, 0.8), k_(t, L3 - .1, W_NOW3), fov=50, t=t, shake=0.02 * pulse(t, g, .3)), DAY, {}
def s06(t):   # now the duck owns her house: the duck in a crown on the porch with the key, Grandma sad outside with her suitcase
    o = []; street(o, t); house(o, 0.0, -3.0, C('#FFD27A'), C('#C0392B'), w=3.6, h=3.0, d=3.0)
    duck(o, T(0.2, 0.0, -0.9) @ S(1.6), t, SMUG, crown=True)
    tor(o, T(0.95, 1.35, -0.6) @ RX(1.57) @ RZ(t * 2) @ S(0.12), GOLD, 0.95)
    body(o, 'granny', -1.8, 1.3, t, CRY, dict(aL=-0.4, aR=-0.4), yaw=0.4); box(o, T(-1.3, 0.35, 1.5), 0.32, 0.3, 0.14, C('#8B5A2B'), 0.05, 0.3)
    dingfx(o, (0.2, 3.0, -0.6), t, X('owns') - .05, 1.2, GOLD)
    return o, cam((0.6, 2.4, 8.0), (0, 1.6, -0.5), (0.5, 2.5, 7.3), (0, 1.7, -0.5), k_(t, W_NOW3 - .1, L4), fov=52, t=t), DAY, {}
def bakery(o, t):
    street(o, t); box(o, T(0, 0.55, 0.9), 1.9, 0.55, 0.45, C('#FF9FC0'), 0.06, 0.4); box(o, T(0, 1.12, 0.9), 2.0, 0.04, 0.5, PAPER, 0.02, 0.4)
    box(o, T(0, 2.4, -1.6), 2.8, 2.4, 0.15, C('#FFE3C6'), 0.03, 0.2)
    for i in range(5): sph(o, T(-1.6 + 0.8 * i, 4.2, -1.4) @ S(0.32, 0.18, 0.18), C('#C98A4A'), 0.4)
def s07(t):   # the baker laughed at his own cake: a cake with a goofy face on the counter, the baker cracks up
    o = []; bakery(o, t); g = X('cake.', L4)
    cyl(o, T(0.8, 1.45, 0.9) @ S(0.55, 0.3, 0.55), C('#FF9FC0'), 0.4); box(o, T(0.8, 1.48, 1.42), 0.34, 0.24, 0.04, C('#FF9FC0'), 0.04, 0.3, face=GRIN)
    sph(o, T(0.8, 1.85, 0.9) @ S(0.12), RED, 0.7)
    body(o, 'baker', -0.6, -0.2, t, GRIN if t > g - .3 else HAPPY, dict(lean=-0.2 * (t > g - .3), aL=-0.7, eL=1.3, aR=-0.7, eR=1.3), yaw=0.3)
    return o, cam((0.3, 2.6, 6.6), (0.1, 1.9, 0.3), (0.3, 2.6, 6.0), (0.1, 1.9, 0.3), k_(t, L4 - .1, W_NOW4), fov=50, t=t, shake=0.02 * pulse(t, g, .3)), DAY, {}
def s08(t):   # now he owes himself money: close, he passes one dollar from his left hand to his right, round and round, CONFUSED
    o = []; bakery(o, t)
    Hd, M, P = body(o, 'baker', 0.0, 0.0, t, SIDEEYE if math.sin(t * 5) > 0 else WINCE, dict(aL=-1.4, eL=0.9, aR=-1.4, eR=0.9))
    u = (t * 1.6) % 1.0; p = arc_p(pt(M, (-0.6, 1.55, 0.6)), pt(M, (0.6, 1.55, 0.6)), u, 0.6) if int(t * 1.6) % 2 == 0 else arc_p(pt(M, (0.6, 1.55, 0.6)), pt(M, (-0.6, 1.55, 0.6)), u, 0.6)
    dollar(o, T(*p) @ RY(u * 6), 1.2); dingfx(o, pt(Hd, (0, 0.8, 0.3)), t, X('money.') - .05, 1.0, CASH2)
    return o, close((0.0, 0.0), 4.0, 3.5, k_(t, W_NOW4 - .1, L5), t, h=2.3), DAY, {}
NIGHT = dict(ENV_ROOM, sunc=hexc('#DCE4FF', 2.2))
def s09(t):   # the mailman laughed in his sleep: in bed, Zzz, he giggles in his sleep, dollars float out of his pajama pocket
    o = []; set_bedroom(o); bed(o, T(0, 0, 0.0))
    Hd = person(o, 'mail', 'mail', T(0, 1.2, 1.0) @ RX(-math.pi / 2), {'face': GRIN if math.sin(t * 7) > 0 else HAPPY, 'aL': -0.2, 'aR': -0.2}, t); mailcap(o, Hd)
    box(o, T(0, 1.32, 0.6), 0.96, 0.14, 1.15, C('#6FA8E8'), 0.1, 0.2)
    zzz(o, (0.5, 2.4, -0.4), t)
    bills_stream(o, (0.2, 1.4, 0.0), (2.6, 3.4, 1.0), t, L5 - .1, W_HE5, 6, 1.1, 0.4, 0.6, 9)
    return o, cam((1.8, 3.6, 4.6), (0, 1.2, -0.4), (1.6, 3.4, 4.2), (0, 1.2, -0.4), k_(t, L5 - .1, W_HE5), fov=52, t=t), NIGHT, {}
def s10(t):   # he woke up broke: he sits up, pulls his empty pockets out, a moth flies out
    o = []; set_bedroom(o); bed(o, T(0, 0, 0.0)); g = X('broke.')
    Hd, M, P = body(o, 'mail', 0.0, 0.2, t, VSHOCK if t > g - .1 else WINCE, dict(aL=-0.5, aR=-0.5, sL=0.4, sR=0.4), y=0.2)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.0, 0.2), 0.1, 0.14, 0.04, PAPER, 0.03, 0.3)
    u = k_(t, g - .2, g + .6); moth(o, (0.5 + 0.6 * u, 1.1 + 1.6 * u + 0.1 * math.sin(t * 20), 0.6), t)
    return o, cam((0.5, 2.7, 5.2), (0, 1.9, 0.2), (0.45, 2.6, 4.7), (0, 1.9, 0.2), k_(t, W_HE5 - .1, L6), fov=50, t=t), NIGHT, {}
def s11(t):   # so nobody laughs: the main street, a crowd with their hands clamped over their mouths, holding it in
    o = []; street(o, t)
    crowd(o, grid(6, 3, 1.5, 1.5, 0.0, 0.8, seed=11), t, fn=lambda i, x, z: dict(face=[WINCE, SIDEEYE, SAD][i % 3], arms=0.0, nod=0.05 * math.sin(t * 8 + i)), yaw=0.0)
    return o, cam((0.5, 3.0, 8.4), (0, 1.6, -0.5), (0.4, 2.9, 7.6), (0, 1.6, -0.5), k_(t, L6 - .1, W_EVER), fov=52, t=t), DAY, {}
def s12(t):   # Ever.: close, a kid's cheeks shake, he holds it in, gulp
    o = []; street(o, t)
    body(o, 'kid3', 0.0, 0.0, t, WINCE, dict(aL=-1.3, eL=1.6, aR=-1.3, eR=1.6, squash=1 + 0.03 * math.sin(t * 40)))
    return o, close((0.0, 0.0), 3.2, 2.8, k_(t, W_EVER - .1, L7), t, h=1.9, shake=0.01), DAY, {}
def s13(t):   # tonight was the talent show: wide from the stage over the packed theater, lights, confetti
    o = []; theater(o, t); audience(o, t, SP_ALL, seed=200)
    confetti(o, (0, 6.5, 0.0), t - L7, n=60, seed=3, spread=7)
    return o, cam((0.5, 5.0, 10.4), (0, 1.6, -0.5), (0.4, 4.6, 9.6), (0, 1.6, -0.5), k_(t, L7 - .1, W_ZERO), fov=56, t=t), STAGEL, {}
def s14(t):   # zero smiles: slow pan along a front row, every face flat or sad
    o = []; theater(o, t); audience(o, t, SEATS(rows=(3.4, 1.8), seed=14), fn=lambda i, x, z: dict(face=[NEUTRAL, SAD, SIDEEYE][i % 3]))
    x = -2.0 + 4.0 * k_(t, W_ZERO - .1, L8)
    return o, cam((x, 2.4, 7.4), (x, 2.0, 2.4), (x + 0.4, 2.4, 7.2), (x + 0.4, 2.0, 2.4), k_(t, W_ZERO, L8), fov=48, t=t), ROOM, {}
def s15(t):   # me? I'm a player: low angle, Milo leans back in his seat, arms behind his head, cool
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2), seed=15), face=SIDEEYE)
    box(o, T(0, 0.62, 3.4 - 0.5), 0.55, 0.62, 0.1, VELV, 0.06, 0.3)
    milo(o, 0.0, 3.4, t, SMUG, dict(aL=-2.8, eL=2.2, aR=-2.8, eR=2.2, lean=-0.18), nood=HAM)
    return o, cam((0.5, 1.0, 5.25), (0.0, 2.3, 3.4), (0.45, 1.05, 5.15), (0.0, 2.35, 3.4), k_(t, L8 - .1, W_PLAYERS), fov=66, t=t), ROOM, {}
def s16(t):   # players don't laugh. we smirk.: close, finger guns, smirk
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=16), face=SIDEEYE)
    milo(o, 0.0, 3.4, t, SMUG if math.sin(t * 3) > -0.6 else GRIN, dict(aL=-1.5, eL=0.3, sL=0.2, aR=-1.5, eR=0.3, sR=0.2), nood=HAM)
    return o, close((0.0, 3.4), 3.5, 3.0, k_(t, W_PLAYERS - .1, N1), t, h=2.2), ROOM, {}
def s17(t):   # Noodle: "Bro."
    o = []; theater(o, t, seats=False); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s18(t):   # you laugh at everything: Noodle on Milo's shoulder talks, Milo side-eye
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=18), face=GRIN)
    milo(o, 0.0, 3.4, t, SIDEEYE, dict(tilt=0.05), nood=HAMSHOUT if talking(t, W_YOU9, W_EVERYTHING + .4) else HAM, narms=1.2, nscale=0.78)
    return o, close((0.0, 3.4), 3.0, 2.5, k_(t, W_YOU9 - .1, W_EVERYTHING), t, h=2.3), ROOM, {}
def s19(t):   # flash: Milo cracks up at a tiny rubber duck, his dollars fly away
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=19), face=VSHOCK)
    Hd, M, P = milo(o, 0.0, 3.4, t, GRIN, dict(lean=-0.2, aL=-0.8, eL=1.4, aR=-0.8, eR=1.4, nod=0.1 * math.sin(t * 20)), nood=HAMFLAT)
    duck(o, T(-0.9, 1.45, 4.3) @ RY(0.5) @ S(0.45), t, HAPPY)
    bills_stream(o, pt(M, (0.3, 1.2, 0.4)), (-3.0, 4.0, 6.0), t, W_EVERYTHING - .1, L10, 6, 1.2, 0.8, 0.5, 19)
    return o, close((0.0, 3.4), 3.8, 3.4, k_(t, W_EVERYTHING - .1, L10), t, h=2.2, shake=0.02), ROOM, {}
MZ = SZ - 0.4
def stage_cam(t, a, b, x=0.0, h=1.6, d0=5.4, d1=4.8, ty=3.4, fov=52, shake=0.0):
    return cam((x + 0.4, h, MZ - d0), (x, ty, MZ), (x + 0.35, h + 0.1, MZ - d1), (x, ty + 0.05, MZ), k_(t, a, b), fov=fov, t=t, shake=shake)
def s20(t):   # then Mayor Hush walked on stage: low angle from the front row, the mayor strides out into the spotlight
    o = []; theater(o, t); audience(o, t, SEATS(rows=(3.4,), seed=20), faceaway=True, keep=lambda x, z: abs(x) > 1.6)
    x = -3.5 + 3.5 * k_(t, L10 - .1, W_WITH); mayor(o, x, MZ, t, SMUG, dict(walk(t, 6, 0.3), aR=-2.9, eR=0.6, sR=0.3), yaw=0.6 * (x < -0.1), y=STAGE_Y)
    return o, cam((0.5, 1.5, 2.2), (-0.6, 3.6, MZ), (0.4, 1.6, 2.7), (-0.3, 3.6, MZ), k_(t, L10 - .1, W_WITH), fov=54, t=t), STAGEL, {}
def s21(t):   # with a rubber chicken: close, the mayor squeezes a rubber chicken, it squeaks
    o = []; theater(o, t, seats=False)
    Hd, M, P = mayor(o, 0.0, MZ, t, SMUG, dict(aR=-1.6, eR=0.8, sR=0.1), y=STAGE_Y)
    rubber_chicken(o, M @ T(0.45, 2.75, 0.7) @ RZ(0.4), pulse(t, X('chicken.') + .05, .3))
    dingfx(o, pt(M, (0.5, 3.6, 0.8)), t, X('chicken.') + .05, 1.0)
    return o, close((0.0, MZ), 4.6, 4.0, k_(t, W_WITH - .1, L11), t, h=STAGE_Y + 2.3 * 1.25 - 0.3, yaw=math.pi), STAGEL, {}
def s22(t):   # he wanted every dollar: the mayor rubs his hands, STAR eyes, a golden glow
    o = []; theater(o, t, seats=False)
    Hd, M, P = mayor(o, 0.0, MZ, t, STAR, dict(aL=-1.3, eL=1.0, aR=-1.3, eR=1.0, sL=-0.15 * math.sin(t * 20), sR=0.15 * math.sin(t * 20)), y=STAGE_Y)
    for k in range(4): dollar(o, T(-1.6 + 1.05 * k, STAGE_Y + 3.6 + 0.2 * math.sin(t * 4 + k), MZ + 0.4) @ RZ(0.3 * math.sin(t * 3 + k)), 1.5)
    rayburst(o, pt(Hd, (0, 0.2, 0.6)), t, X('dollar.', L11), GOLD, 1.6, 0.4)
    return o, stage_cam(t, L11 - .1, W_AND11, h=2.4, ty=3.3, d0=5.6, d1=5.0), STAGEL, {}
def s23(t):   # and he never laughs: extreme close on the mayor's stony face, the chicken squeaks right in his face, nothing
    o = []; theater(o, t, seats=False)
    Hd, M, P = mayor(o, 0.0, MZ, t, NEUTRAL, dict(aR=-1.9, eR=0.8), y=STAGE_Y)
    rubber_chicken(o, M @ T(0.4, 3.1, 0.9) @ RZ(0.9), pulse(t, X('laughs.', L11), .3))
    return o, close((0.0, MZ), 3.2, 2.8, k_(t, W_AND11 - .1, L12), t, h=STAGE_Y + 2.7, yaw=math.pi), STAGEL, {}
def slip_pose(u):   # 0 standing .. 1 feet up in the air, on the back
    return dict(lean=-1.3 * ease(u), lL=-1.4 * ease(u), lR=-1.1 * ease(u), aL=-2.4 * u, aR=-2.4 * u, sL=0.6 * u, sR=0.6 * u)
def s24(t):   # he slipped on a banana: the mayor steps on the peel, his feet fly up, the hat pops up
    o = []; theater(o, t); audience(o, t, SEATS(rows=(3.4,), seed=24), faceaway=True, keep=lambda x, z: abs(x) > 1.6)
    u = k_(t, W_SLIP, W_BANANA + .1); y = STAGE_Y + 1.3 * math.sin(math.pi * cl(u)) * (u < 1)
    banana(o, T(0.2 + 2.0 * u, STAGE_Y, MZ + 0.4) @ RY(u * 8), 1.0, peel=True)
    mayor(o, 0.0, MZ, t, VSHOCK if u > 0.1 else SMUG, slip_pose(u), y=y)
    return o, cam((0.5, 1.8, 2.6), (0, 2.8, MZ), (0.4, 1.9, 3.1), (0, 2.8, MZ), k_(t, L12 - .1, W_THE12), fov=54, t=t, shake=0.05 * pulse(t, W_BANANA + .1, .3)), STAGEL, {}
def s25(t):   # the whole room held it in: from the stage, the audience shakes with puffed red cheeks, hands over mouths
    o = []; theater(o, t); audience(o, t, SP_ALL, seed=25, fn=lambda i, x, z: dict(face=WINCE, nod=0.06 * math.sin(t * 30 + i), tilt=0.05 * math.sin(t * 25 + i)))
    return o, cam((0.5, 3.4, 10.2), (0, 1.8, 0.0), (0.4, 3.2, 9.6), (0, 1.8, 0.0), k_(t, W_THE12 - .1, L13), fov=54, t=t, shake=0.03), STAGEL, {}
DANP = (2.6, 1.8)
def s26(t):   # but Dan snorted so hard: close on Dan in his seat, SNORT, his head jerks
    o = []; theater(o, t); audience(o, t, SEATS(rows=(0.2,), seed=26), face=WINCE)
    g = W_SNORT + .1
    Hd, M, P = body(o, 'dan', DANP[0], DANP[1], t, YELL if pulse(t, g, .5) > 0 else WINCE, dict(nod=-0.25 * pulse(t, g, .4), aL=-0.9, eL=1.6), yaw=-0.2)
    ballp(o, pt(M, (0.0, 1.25, 0.55)), 0.3)
    poof(o, pt(Hd, (0.3, -0.35, 0.6)), t, g, 0.22)
    return o, close(DANP, 3.4, 3.0, k_(t, L13 - .1, W_BB), t, h=2.3, shake=0.04 * pulse(t, g, .3)), ROOM, {}
def s27(t):   # his basketball started bouncing: the ball jumps out of his lap and dribbles by itself, higher and higher
    o = []; theater(o, t); audience(o, t, SEATS(rows=(0.2, -1.4), seed=27), face=VSHOCK)
    Hd, M, P = body(o, 'dan', DANP[0], DANP[1], t, VSHOCK, dict(aL=-2.0, aR=-2.0), yaw=-0.2)
    a = k_(t, W_BB, HU); ballp(o, (DANP[0] + 0.1, drib(t, 0.35, 0.3) * (0.6 + 1.4 * a), DANP[1] + 0.75), 0.3)
    return o, cam((DANP[0] + 0.6, 1.8, DANP[1] + 5.6), (DANP[0], 1.6, DANP[1]), (DANP[0] + 0.5, 1.9, DANP[1] + 5.0), (DANP[0], 1.7, DANP[1]), k_(t, W_BB - .1, HU), fov=52, t=t), ROOM, {}
def huss_room(o, t, per=0.45, laugh=0.0):
    theater(o, t)
    audience(o, t, SP_ALL, keep=lambda x, z: not (abs(x - 0.0) < 1.0 and z > 2.5) and not (abs(x - DANP[0]) < 0.9 and abs(z - DANP[1]) < 0.6),
             fn=lambda i, x, z: dict(face=GRIN if i % 2 else (STAR if laugh else WINCE), nod=0.2 * math.sin(t * math.pi / per + i), jump=0.15 * abs(math.sin(t * math.pi / per + i))))
def s28(t):   # HUSS 1: low angle, Dan up in the aisle dribbling on the beat, the theater bobs
    o = []; per = 0.45; huss_room(o, t, per)
    body(o, 'dan', 0.0, 2.8, t, GRIN if (t / per) % 2 < 1 else SMUG, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'aL': -0.6 + 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per))})
    ballp(o, (0.75, drib(t, per), 3.3))
    return o, cam((-0.8, 0.8, 5.3), (0.1, 2.3, 2.8), (0.4, 0.9, 5.2), (0.1, 2.4, 2.8), k_(t, HU, HU2), fov=68, t=t), ROOM, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s29(t):   # HUSS 2: overhead, the whole theater bobs, the chicken and the banana fly through the air
    o = []; huss_room(o, t); body(o, 'dan', 0.0, 2.8, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 14)}); ballp(o, (0.75, drib(t, 0.45), 3.3))
    for k in range(2):
        u = ((t - HU2) * 1.2 + k / 2) % 1.0
        if k == 0: rubber_chicken(o, T(*arc_p((-4, 2.5, 0), (4, 2.5, 2), u, 3.0)) @ RZ(u * 9))
        else: banana(o, T(*arc_p((4, 2.5, -2), (-4, 2.5, 1), u, 3.0)) @ RZ(u * 9), 1.5)
    return o, cam((1.5, 8.5, 9.0), (0, 0.8, -0.5), (1.3, 8.2, 8.2), (0, 0.8, -0.5), k_(t, HU2, HU3), fov=56, t=t), ROOM, {}
def s30(t):   # HUSS 3: Milo bobs his head, still holding his face, Noodle bounces
    o = []; huss_room(o, t); per = 0.45
    milo(o, 0.0, 3.4, t, WINCE, dict(nod=0.15 * math.sin(t * 2 * math.pi / per), aR=-2.4, eR=1.9, sR=-0.2, aL=-1.4, eL=0.3), nood=HAMSHOUT, narms=1.0)
    return o, close((0.0, 3.4), 4.6, 4.0, k_(t, HU3, L14), t, h=2.2), ROOM, {}
def s31(t):   # then everybody laughed!: wide from the stage, the whole theater bursts out laughing, leaning back, jumping
    o = []; theater(o, t); g = X('laughed!', L14)
    audience(o, t, SP_ALL, seed=31, fn=lambda i, x, z: dict(face=(GRIN if i % 2 else GIRLLAUGH) if t > g - .1 else WINCE, lean=-0.25 * k_(t, g - .1, g + .2), arms=0.5, jump=0.2 * abs(math.sin(t * 12 + i)) * (t > g)))
    return o, cam((0.5, 3.4, 10.2), (0, 1.9, 0.0), (0.4, 3.2, 9.6), (0, 1.9, 0.0), k_(t, L14 - .1, W_DOLL), fov=56, t=t, shake=0.03 * pulse(t, g, .3)), STAGEL, {'flash': .1 * pulse(t, g, .1)}
def s32(t):   # dollars flew to the mayor: from behind the audience, streams of dollars fly from every seat onto the stage to the mayor
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2, -1.4), seed=32), faceaway=True, fn=lambda i, x, z: dict(face=GRIN, arms=0.6))
    Hd, M, P = mayor(o, 0.0, MZ, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), y=STAGE_Y)
    for j, (x, z) in enumerate(SEATS(rows=(1.8, 0.2, -1.4), seed=32)[::2]):
        bills_stream(o, (x, 2.2, z), pt(Hd, (0, 0.6, 0.3)), t, W_DOLL - .1, L15 + .2, 3, 1.3, 1.5, 0.6, j)
    return o, cam((0.6, 4.2, -4.6), (0, 2.8, MZ), (0.5, 4.0, -3.6), (0, 3.0, MZ), k_(t, W_DOLL - .1, L15), fov=54, t=t), STAGEL, {}
RED_SKIN = C('#FF5A4A'); BLUE_SKIN = C('#5A8BFF')
def s33(t):   # I held it in: close, Milo's cheeks puff, hands clamped on his mouth
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=33), fn=lambda i, x, z: dict(face=GRIN, arms=0.5))
    milo(o, 0.0, 3.4, t, WINCE, dict(aL=-1.3, eL=1.75, aR=-1.3, eR=1.75, squash=1 + 0.02 * math.sin(t * 40)), nood=VSHOCK)
    return o, close((0.0, 3.4), 3.2, 2.8, k_(t, L15 - .1, W_MY15), t, h=2.2, shake=0.01), ROOM, {}
def s34(t):   # my face went red: his face goes red, shaking
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=34), fn=lambda i, x, z: dict(face=GRIN, arms=0.5))
    milo(o, 0.0, 3.4, t, WINCE, dict(aL=-1.3, eL=1.75, aR=-1.3, eR=1.75, squash=1 + 0.03 * math.sin(t * 50)), nood=VSHOCK, skin=RED_SKIN if t > X('red.') - .15 else None)
    return o, close((0.0, 3.4), 2.9, 2.6, k_(t, W_MY15 - .1, W_THEN15), t, h=2.2, shake=0.015), ROOM, {}
def s35(t):   # then blue.: hard cut, his face is blue, eyes bulging
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=35), fn=lambda i, x, z: dict(face=VSHOCK, arms=0.0))
    milo(o, 0.0, 3.4, t, VSHOCK if t > X('blue.') - .1 else WINCE, dict(aL=-1.3, eL=1.75, aR=-1.3, eR=1.75, squash=1 + 0.04 * math.sin(t * 60)), nood=SCARED, skin=BLUE_SKIN if t > X('blue.') - .15 else RED_SKIN)
    return o, close((0.0, 3.4), 2.7, 2.4, k_(t, W_THEN15 - .1, L16), t, h=2.2, shake=0.02), ROOM, {}
def s36(t):   # the mayor got so rich: on the stage the mayor sits on a growing mountain of dollars, STAR
    o = []; theater(o, t, seats=False); h = 1.0 + 2.5 * k_(t, L16 - .1, W_HIS16)
    cashpile(o, T(0, STAGE_Y, MZ + 0.5), h); mayor(o, 0.0, MZ + 0.5, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), y=STAGE_Y + h)
    bills_stream(o, (0, 2.0, 0.0), (0, STAGE_Y + h + 1.0, MZ), t, L16 - .3, W_HIS16, 8, 1.3, 1.4, 0.5, 36)
    return o, cam((0.5, 1.8, MZ - 7.5), (0, STAGE_Y + h + 0.3, MZ), (0.4, 1.9, MZ - 7.0), (0, STAGE_Y + h + 0.8, MZ), k_(t, L16 - .1, W_HIS16), fov=58, t=t), STAGEL, {}
def theater_ext(o, t):
    street(o, t)
    box(o, T(0, 3.0, -6.0), 5.5, 3.0, 3.5, C('#F2D2A8'), 0.06, 0.2)
    box(o, T(0, 6.4, -6.0), 5.7, 0.4, 3.7, C('#C0392B'), 0.06, 0.3)
    box(o, T(0, 4.4, -2.45), 3.0, 0.55, 0.12, C('#2A2A36'), 0.05, 0.3)
    for i in range(14): sph(o, T(-2.8 + 5.6 * i / 13, 4.95, -2.35) @ S(0.09), YEL, 0.3, 2.0, shadow=False)
    for q in (-1, 1): box(o, T(q * 1.0, 1.3, -2.45), 0.7, 1.3, 0.06, VELV, 0.03, 0.3)
def s37(t):   # his money pile poked the moon: outside, a tower of dollars bursts out through the theater roof up into the sky, the mayor on top
    o = []; theater_ext(o, t); u = k_(t, W_HIS16 - .1, W_AND16 - .1); h = 3 + 33 * ease(u)
    cashtower(o, T(0, 6.0, -6.0), h)
    mayor(o, 0.0, -6.0, t, STAR, dict(aL=-2.8, aR=-2.8, sL=0.3, sR=0.3), y=6.8 + h, stage=False)
    moon(o, T(0.0, 39.5, -6.0) @ S(3.0), VSHOCK if u > 0.85 else HAPPY, t=t)
    camy = 2.0 + 30 * ease(k_(t, W_HIS16 + .2, W_AND16 - .1))
    return o, cam((0.6, camy, 12.0), (0, camy + 6.0, -6.0), (0.5, camy + 1.0, 11.5), (0, camy + 7.0, -6.0), 0.5, fov=62, t=t, shake=0.05 * pulse(t, X('moon.', L16) - .1, .4)), DAY, {}
def s38(t):   # and the moon laughed too: close on the moon, it cracks up, dollars rain off it onto the mayor below
    o = []; theater_ext(o, t)
    cashtower(o, T(0, 6.0, -6.0), 36)
    Hd, M, P = mayor(o, 0.0, -6.0, t, STAR, dict(aL=-2.8, aR=-2.8, sL=0.3, sR=0.3), y=42.8, stage=False)
    g = X('laughed', W_AND16); moon(o, T(0.0, 39.5 + 6.0, -6.0) @ S(3.0), GRIN if t > g - .1 else VSHOCK, shake=float(t > g - .1), t=t)
    bills_stream(o, (0, 43.0, -3.8), pt(Hd, (0, 0.6, 0.3)), t, g, HEL + .3, 10, 2.0, 0.5, 0.45, 38)
    return o, cam((0.6, 41.0, 8.0), (0, 44.0, -6.0), (0.5, 41.2, 7.0), (0, 44.2, -6.0), k_(t, W_AND16 - .1, HEL), fov=56, t=t, shake=0.04 * (t > g)), DAY, {}
def s39(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; theater(o, t, seats=False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L17), fov=44, t=t, sway=0), ROOM, HELLY
def s40(t):   # so I did the one thing...: Milo stands up from his seat, slow, shades slide down, the crowd turns
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2), seed=40), face=GRIN)
    u = k_(t, L17 - .1, L17 + .5); box(o, T(0, 0.62, 3.4 - 0.5), 0.55, 0.62, 0.1, VELV, 0.06, 0.3)
    milo(o, 0.0, 3.4, t, DETER, dict(kL=1.2 * (1 - u), kR=1.2 * (1 - u), lL=-1.2 * (1 - u), lR=-1.2 * (1 - u), aL=-0.2, aR=-0.2), nood=HAM, y=-0.55 * (1 - u))
    return o, cam((0.5, 1.0, 5.25), (0, 2.4, 3.4), (0.45, 1.05, 5.15), (0, 2.5, 3.4), k_(t, L17 - .1, W_PLAYER17), fov=66, t=t), ROOM, {}
def s41(t):   # ...a player never does: close, Milo takes off his gold chain and hands it to Noodle, serious
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8,), seed=41), face=VSHOCK)
    milo(o, 0.0, 3.4, t, DETER, dict(aR=-1.6, eR=0.6, sR=0.1), nood=VSHOCK, narms=1.0)
    rayburst(o, (0.0, 2.9, 3.8), t, X('never', L17), C('#FFF6C8'), 1.2, 0.4)
    return o, close((0.0, 3.4), 3.4, 2.9, k_(t, W_PLAYER17 - .1, N2), t, h=2.25), ROOM, {}
def s42(t):   # Noodle: "Bro."
    o = []; theater(o, t, seats=False); return ncu(o, t, N2, X('cake.', N2) + .4, ROOM, flat=True)
CAKEP = (3.4, SZ + 0.6)
def s43(t):   # do the cake.: Noodle on Milo's shoulder points; whip-pan reveal of a GIANT cake on the side of the stage
    o = []; theater(o, t); audience(o, t, SEATS(rows=(3.4,), seed=43), faceaway=True, keep=lambda x, z: abs(x) > 1.6)
    cake(o, T(CAKEP[0], STAGE_Y, CAKEP[1]) @ S(1.1))
    Hd, M, P = milo(o, 0.0, 3.4, t, SMUG, dict(aR=-0.3), yaw=math.pi + 0.3, nood=STAR, narms=1.6, nscale=0.75)
    dingfx(o, (CAKEP[0], STAGE_Y + 4.2, CAKEP[1] - 1.0), t, X('cake.', W_DO), 1.6)
    return o, cam((-0.5, 3.2, -1.2), (1.6, 3.0, CAKEP[1]), (-0.3, 3.2, -0.6), (2.2, 3.0, CAKEP[1]), k_(t, X('cake.', N2) - .1, L19), fov=56, t=t), STAGEL, {}
def s44(t):   # I slipped on the banana: Milo runs up onto the stage, steps on the peel, flies into the air toward the cake
    o = []; theater(o, t, seats=False); cake(o, T(CAKEP[0], STAGE_Y, CAKEP[1]) @ S(1.1))
    mayor(o, -2.0, MZ + 1.0, t, NEUTRAL, dict(aL=-0.2, aR=-0.2), yaw=0.5, y=STAGE_Y)
    s = X('slipped', L19); u = k_(t, s, W_FELL + .1); x = -0.6 + 2.6 * u; y = STAGE_Y + 1.6 * math.sin(math.pi * cl(u * 0.9))
    banana(o, T(-0.4 + 1.5 * k_(t, s, s + .5), STAGE_Y, MZ + 0.3) @ RY(t * 9), 1.0, peel=True)
    milo(o, x, MZ + 0.3, t, VSHOCK, dict(lean=1.0 * u, lL=-0.9 * u, lR=0.8 * u, aL=-2.8, aR=-2.8), yaw=1.2 * u, nood=None, y=y)
    return o, cam((0.9, 2.0, MZ - 6.6), (0.8, 3.0, MZ), (1.0, 2.0, MZ - 6.0), (1.2, 3.1, MZ), k_(t, L19 - .1, W_FELL), fov=56, t=t), STAGEL, {}
def s45(t):   # ...and fell face first into a giant cake: SPLAT, frosting everywhere, Milo's legs and red-soled sneakers stick out kicking
    o = []; theater(o, t, seats=False); g = X('first', W_FELL) - .05; sp = k_(t, g, g + .5)
    cake(o, T(CAKEP[0], STAGE_Y, CAKEP[1]) @ S(1.1), splat=sp)
    if t < g:
        u = k_(t, W_FELL - .1, g); milo(o, CAKEP[0] - 1.4 * (1 - u), CAKEP[1] - 0.2, t, VSHOCK, dict(lean=1.4, aL=-2.9, aR=-2.9), yaw=1.57, nood=None, y=STAGE_Y + 3.0 + 1.0 * (1 - u))
    else:
        M = T(CAKEP[0], STAGE_Y + 3.4, CAKEP[1] - 0.2) @ RX(math.pi)
        for q, ph in ((-1, 0.0), (1, 1.5)):
            L = M @ T(q * 0.22, 0, 0) @ RX(0.4 * math.sin(t * 14 + ph))
            box(o, L @ T(0, -0.45, 0), 0.2, 0.45, 0.22, C('#3B5BA8'), 0.08, 0.3)
            box(o, L @ T(0, -0.95, 0.05), 0.22, 0.09, 0.27, PAPER, 0.07, 0.4); box(o, L @ T(0, -1.05, 0.05), 0.22, 0.02, 0.27, RED, 0.02, 0.4)
    dingfx(o, (CAKEP[0], STAGE_Y + 4.0, CAKEP[1] - 1.0), t, g, 2.2, PAPER)
    return o, cam((CAKEP[0] - 0.5, 3.0, CAKEP[1] - 7.6), (CAKEP[0], 3.4, CAKEP[1]), (CAKEP[0] - 0.4, 3.0, CAKEP[1] - 7.0), (CAKEP[0], 3.5, CAKEP[1]), k_(t, W_FELL - .1, L20), fov=54, t=t, shake=0.08 * pulse(t, g, .4)), STAGEL, {'flash': .12 * pulse(t, g, .12)}
def s46(t):   # the mayor shook: close, the mayor trembles, fighting the laugh, the rubber chicken squeaks in his shaking hand
    o = []; theater(o, t, seats=False)
    Hd, M, P = mayor(o, 0.0, MZ, t, WINCE, dict(aR=-1.5, eR=0.8, squash=1 + 0.03 * math.sin(t * 50), tilt=0.05 * math.sin(t * 40)), y=STAGE_Y)
    rubber_chicken(o, M @ T(0.45, 2.75, 0.7) @ RZ(0.4 + 0.2 * math.sin(t * 40)), abs(math.sin(t * 20)))
    return o, close((0.0, MZ), 3.6, 3.2, k_(t, L20 - .1, W_HIS20), t, h=STAGE_Y + 2.6, shake=0.02, yaw=math.pi), STAGEL, {}
def s47(t):   # his lips wiggled: extreme close on the mayor's face flicking between WINCE and GRIN
    o = []; theater(o, t, seats=False)
    mayor(o, 0.0, MZ, t, GRIN if math.sin(t * 22) > 0.2 else WINCE, dict(aR=-0.3, squash=1 + 0.03 * math.sin(t * 50)), y=STAGE_Y)
    return o, close((0.0, MZ), 2.6, 2.3, k_(t, W_HIS20 - .1, W_ANDTHEN), t, h=STAGE_Y + 2.75, shake=0.02, yaw=math.pi), STAGEL, {}
def s48(t):   # and then...: Milo's head pops out of the cake covered in frosting, cherry on top, deadpan
    o = []; theater(o, t, seats=False); cake(o, T(CAKEP[0], STAGE_Y, CAKEP[1]) @ S(1.1), splat=1.0)
    up = back(k_(t, W_ANDTHEN - .05, W_ANDTHEN + .35))
    milo(o, CAKEP[0], CAKEP[1] - 0.3, t, SIDEEYE, dict(aL=-0.2, aR=-0.2), yaw=math.pi, nood=None, y=STAGE_Y + 1.1 + 1.4 * up, cake=1.0)
    return o, cam((CAKEP[0] - 0.3, STAGE_Y + 4.4, CAKEP[1] - 5.2), (CAKEP[0], STAGE_Y + 4.3, CAKEP[1]), (CAKEP[0] - 0.25, STAGE_Y + 4.4, CAKEP[1] - 4.7), (CAKEP[0], STAGE_Y + 4.4, CAKEP[1]), k_(t, W_ANDTHEN - .1, L21), fov=46, t=t), STAGEL, {}
def s49(t):   # he laughed a million times!: the mayor EXPLODES laughing, his top hat shoots off, he rolls on the money pile
    o = []; theater(o, t, seats=False); g = X('laughed', L21) - .05
    cashpile(o, T(-1.5, STAGE_Y, MZ + 1.5), 2.5)
    Hd, M, P = mayor(o, 0.0, MZ, t, GRIN, dict(lean=-0.4, aL=-2.4, aR=-2.4, sL=0.5, sR=0.5, nod=-0.2 + 0.15 * math.sin(t * 30)), y=STAGE_Y, hat=t < g)
    if t >= g: tophat(o, T(0.0 + 0.4 * (t - g), pt(Hd)[1] + 0.4 + 6 * (t - g), MZ) @ RZ(5 * (t - g)) @ RX(3 * (t - g)))
    rayburst(o, pt(Hd, (0, 0.2, 0.6)), t, g, YEL, 2.0, 0.5)
    return o, stage_cam(t, L21 - .1, W_A21, h=2.0, ty=3.6, d0=6.6, d1=5.8, fov=56, shake=0.05), STAGEL, {'flash': .15 * pulse(t, g, .12)}
def s50(t):   # a million dollars flew back to me: a dollar tornado from the mayor's pile into cake-covered Milo, STAR
    o = []; theater(o, t, seats=False)
    h = 2.5 * (1 - k_(t, W_A21, L22)); cashpile(o, T(-1.5, STAGE_Y, MZ + 1.5), h)
    mayor(o, -2.6, MZ + 0.6, t, GRIN, dict(lean=-0.4, aL=-2.4, aR=-2.4), yaw=0.6, y=STAGE_Y, hat=False)
    Hd, M, P = milo(o, 1.3, MZ - 0.6, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), yaw=math.pi - 0.4, nood=None, y=STAGE_Y, cake=1.0)
    bills_stream(o, (-1.5, STAGE_Y + h + 0.5, MZ + 1.5), pt(Hd, (0, 0.3, -0.4)), t, W_A21 - .1, L22, 14, 1.4, 1.2, 0.45, 50)
    stack(o, M @ T(0, 0.0, 0.9), int(20 * k_(t, W_A21, L22)), 2.0)
    return o, cam((1.0, 2.4, MZ - 6.4), (0.0, 3.2, MZ), (0.9, 2.5, MZ - 5.8), (0.2, 3.3, MZ), k_(t, W_A21 - .1, L22), fov=56, t=t), STAGEL, {}
def s51(t):   # I threw it to the crowd: from the stage, Milo flings armfuls of dollars, the audience jumps to catch them
    o = []; theater(o, t); audience(o, t, SEATS(rows=(1.8, 0.2, -1.4, -3.0), seed=51), fn=lambda i, x, z: dict(face=STAR, arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i))))
    Hd, M, P = milo(o, 0.0, 5.6, t, STAR, dict(aL=-2.7 + 0.6 * math.sin(t * 12), aR=-2.7 - 0.6 * math.sin(t * 12)), yaw=math.pi, nood=None, y=STAGE_Y, cake=1.0)
    r = random.Random(51)
    for k in range(18):
        st = L22 - .1 + 0.05 * k; fly_bill(o, pt(M, (0, 3.0, 0)), (r.uniform(-5, 5), 2.8, r.uniform(-3, 2)), t, st, 0.7, 1.6, 1.5, k)
    return o, cam((0.6, 4.2, 11.0), (0, 2.2, 1.0), (0.5, 4.0, 10.4), (0, 2.2, 1.0), k_(t, L22 - .1, W_THE22), fov=56, t=t), STAGEL, {}
def s52(t):   # the bunny yelled for everybody: the bunny hops onto a seat back and takes a big breath
    o = []; theater(o, t); audience(o, t, SEATS(rows=(0.2, -1.4), seed=52), face=GRIN)
    box(o, T(0, 0.62, 1.8 - 0.5), 0.55, 0.62, 0.1, VELV, 0.06, 0.3)
    bunny(o, T(0, 1.25, 1.3) @ S(1.5 + 0.15 * k_(t, W_THE22, PAT)), t, HAM, 0.5)
    return o, cam((0.3, 2.4, 5.6), (0, 2.1, 1.3), (0.25, 2.4, 5.0), (0, 2.2, 1.3), k_(t, W_THE22 - .1, PAT), fov=50, t=t), ROOM, {}
def s53(t):   # PATRYK!: the bunny screams, everybody jumps
    o = []; theater(o, t); audience(o, t, SEATS(rows=(0.2, -1.4, -3.0), seed=53), fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 9 + i))))
    box(o, T(0, 0.62, 1.8 - 0.5), 0.55, 0.62, 0.1, VELV, 0.06, 0.3)
    bunny(o, T(0, 1.25, 1.3) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (0.0, 2.6, 1.8), t, PAT, YEL, 2.4, .5)
    return o, cam((0.0, 2.6, 6.6), (0.0, 2.3, 1.3), (0.0, 2.6, 6.0), (0.0, 2.4, 1.3), k_(t, PAT, PAT + .8), fov=50, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False, keepc=None):
    theater(o, t)
    audience(o, t, SP_ALL, seed=54, keep=keepc or (lambda x, z: not (abs(x) < 1.5 and z > 2.5)),
             fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH)[i % 3], arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i)), tilt=0.12 * math.sin(t * 4.5 + i)))
    r = random.Random(int(t * 3))
    for k in range(10): dollar(o, T(-4 + 0.9 * k, 5.5 - ((t * 1.5 + k * 0.37) % 1.0) * 5.0, -2 + (k % 4)) @ RY(t * 3 + k) @ RX(t * 2 + k), 1.4)
    if pot: potato(o, T(2.8, STAGE_Y, MZ + 1.0) @ RY(math.pi) @ S(1.1), t, 1.0)
def s54(t):   # everybody laughed for free: the whole theater cracks up, dollars rain
    o = []; party(o, t); milo(o, 0.0, 3.4, t, GIRLLAUGH if math.sin(t * 4) > 0 else STAR, dance(t, 0.0, STAR), nood=STAR, narms=1.0, cake=1.0)
    return o, cam((0.5, 3.4, 10.2), (0, 2.0, 0.0), (0.4, 3.2, 9.6), (0, 2.0, 0.0), k_(t, L23 - .1, W_POT), fov=56, t=t), STAGEL, {}
def s55(t):   # ...and the potato sang: Papa Frita pops up out of the stage floor
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(2.8, STAGE_Y - 3.0 * (1 - up), MZ + 1.0) @ RY(math.pi) @ S(1.1), t, .5)
    return o, cam((2.4, 3.4, MZ - 6.0), (2.8, 3.6, MZ + 1.0), (2.4, 3.4, MZ - 5.4), (2.8, 3.7, MZ + 1.0), k_(t, W_POT, PAPA), fov=52, t=t), STAGEL, {}
def s56(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 6.0, 3.0), t - PAPA, n=90, seed=6, spread=7)
    milo(o, 1.6, 3.4, t, STAR, dance(t, 1.0, STAR), yaw=math.pi, nood=STAR, narms=1.0, cake=1.0)
    return o, cam((0.4, 3.0, -1.6), (0, 3.4, MZ), (0.3, 3.0, -1.0), (0, 3.5, MZ), k_(t, PAPA, PAPA + 1.1), fov=56, t=t), STAGEL, {}
def s57(t):
    o = []; party(o, t, pot=True); confetti(o, (0, 6.0, 1.0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 13.0, -6.0), (0, 1.2, 3.0), (0, 12.0, -5.0), (0, 1.4, 3.0), k_(t, PAPA + 1.1, PAPA + 2.2), fov=56, t=t), STAGEL, {}
def s58(t):   # Milo and Noodle dance, cake on his head, the crowd behind
    o = []; party(o, t, pot=True); confetti(o, (0, 5.0, 3.0), t - PAPA - 1, n=60, seed=8, spread=6)
    milo(o, 0.0, 3.4, t, STAR, dance(t, 0.5, STAR), nood=STAR, narms=1.0, cake=1.0)
    return o, close((0.0, 3.4), 4.4, 3.8, k_(t, PAPA + 2.2, L24), t, h=2.4), STAGEL, {}
# ---------- backstage: a dressing table with a bulb mirror; the "reflection" is a second Milo behind the glass, facing us
WALLP = C('#E8C8D8')
def backstage(o, t, hole=False, z0=0.0):
    ground(o, T(0, -0.1, z0) @ S(12, 0.1, 12), C('#8A6A4A'), checker=0.8, gloss=0.2)
    if not hole: box(o, T(0, 3.2, -2.6 + z0), 6.0, 3.2, 0.12, WALLP, 0.02, 0.1)
    else:
        box(o, T(0, 5.1, -2.6), 6.0, 1.3, 0.12, WALLP, 0.02, 0.1); box(o, T(0, 0.62, -2.6), 6.0, 0.62, 0.12, WALLP, 0.02, 0.1)
        for q in (-1, 1): box(o, T(q * 3.8, 2.55, -2.6), 2.25, 1.35, 0.12, WALLP, 0.02, 0.1)
    box(o, T(0, 1.0, -1.2 + z0), 2.4, 0.06, 0.7, WOOD, 0.03, 0.4); box(o, T(0, 0.5, -1.2 + z0), 2.3, 0.45, 0.65, DWOOD, 0.03, 0.4)
    for i in range(4): cyl(o, T(-1.6 + 0.4 * i, 1.2, -1.0 + z0) @ S(0.08, 0.15, 0.08), (PINK, CYAN, YEL, RED)[i], 0.6)
    if not hole: box(o, T(0, 2.55, -2.45 + z0), 1.55, 1.3, 0.03, C('#CFE8FF'), 0.03, 0.9, 0.15)
    for q in (-1, 1): box(o, T(q * 1.6, 2.55, -2.42 + z0), 0.08, 1.38, 0.07, GOLD, 0.03, 0.6)
    for y in (1.22, 3.88): box(o, T(0, y, -2.42 + z0), 1.68, 0.08, 0.07, GOLD, 0.03, 0.6)
    for k in range(10):
        a = k / 9
        for q in (-1, 1): sph(o, T(q * 1.5, 1.4 + 2.3 * a, -2.3 + z0) @ S(0.09), C('#FFF4C2'), 0.3, 2.2, shadow=False)
        sph(o, T(-1.35 + 2.7 * a, 3.75, -2.3 + z0) @ S(0.09), C('#FFF4C2'), 0.3, 2.2, shadow=False)
def mirror_room(o, t, mface=SMUG, rface=SMUG, mpose=None, nood=HAM, rnood=None, real=True):
    """Milo at the table (back to camera) and his 'reflection' in a mirrored copy of the room behind the open frame (facing camera)."""
    backstage(o, t, hole=True)
    box(o, T(0, 3.2, -8.6), 6.0, 3.2, 0.12, WALLP, 0.02, 0.1)
    box(o, T(0, 1.0, -4.0), 2.4, 0.06, 0.7, WOOD, 0.03, 0.4); box(o, T(0, 0.5, -4.0), 2.3, 0.45, 0.65, DWOOD, 0.03, 0.4)
    for i in range(4): cyl(o, T(-1.6 + 0.4 * i, 1.2, -4.2) @ S(0.08, 0.15, 0.08), (PINK, CYAN, YEL, RED)[i], 0.6)
    Hr, Mr, Pr = milo(o, 0.0, -5.5, t, rface, mpose, yaw=0.0, nood=rnood, cake=1.0)
    Hd, M = (milo(o, 0.0, 0.3, t, mface, mpose, yaw=math.pi, nood=nood, cake=1.0)[:2]) if real else (None, None)
    return Hd, M, Hr, Mr
def s59(t):   # then I saw myself in the mirror: backstage, Milo walks up to the bulb mirror; his cake-covered face stares back
    o = []; Hd, M, Hr, Mr = mirror_room(o, t, SMUG, VSHOCK if t > X('mirror.') - .1 else SMUG, nood=HAM)
    return o, cam((0.9, 2.6, 4.6), (0, 2.4, -3.5), (0.8, 2.6, 4.0), (0, 2.4, -3.5), k_(t, L24 - .1, N3), fov=50, t=t), ROOM, {}
def s60(t):   # Noodle: "Bro." (on the dressing table)
    o = []; backstage(o, t); return ncu(o, t, N3, N3 + .4, ROOM, flat=True)
def s61(t):   # your face.: close on the mirror: the cake face, cherry on top, frosting beard, Noodle points at it
    o = []; Hd, M, Hr, Mr = mirror_room(o, t, SIDEEYE, SIDEEYE, nood=None, real=False, rnood=HAMSHOUT if talking(t, W_YOUR, X('face.', W_YOUR) + .4) else HAM)
    return o, cam((0.3, 2.5, -1.0), (0.2, 2.4, -5.5), (0.25, 2.5, -1.4), (0.2, 2.4, -5.5), k_(t, W_YOUR - .1, L26), fov=44, t=t), ROOM, {}
def s62(t):   # I laughed at myself: the reflection cracks up, then Milo does, a dollar jumps out of one pocket
    o = []; g = X('laughed', L26)
    Hd, M, Hr, Mr = mirror_room(o, t, GIRLLAUGH if t > g else SIDEEYE, GIRLLAUGH if t > g - .15 else SIDEEYE, dict(lean=-0.2 * (t > g), aL=-0.8, eL=1.4, aR=-0.8, eR=1.4), nood=None, real=False)
    fly_bill(o, pt(Mr, (0.4, 1.0, 0.4)), pt(Mr, (-0.4, 1.0, 0.4)), t, g + .2, 0.5, 1.2, 0.8)
    return o, cam((0.3, 2.5, -0.8), (0, 2.3, -5.5), (0.25, 2.5, -1.2), (0, 2.3, -5.5), k_(t, L26 - .1, W_SO26), fov=44, t=t, shake=0.02 * pulse(t, g, .3)), ROOM, {}
def s63(t):   # so I paid myself. forever.: front close on real Milo laughing, one dollar loops round and round his head from pocket to pocket
    o = []; backstage(o, t)
    Hd, M, P = milo(o, 0.0, 1.2, t, GIRLLAUGH if math.sin(t * 6) > -0.5 else STAR, dict(lean=-0.2, aL=-0.8, eL=1.4, aR=-0.8, eR=1.4, nod=0.1 * math.sin(t * 20)), nood=None, cake=1.0)
    for k in range(1 + int(4 * k_(t, W_SO26, W_FOREVER + .2))):
        a = t * 5 + k * 1.26; dollar(o, M @ T(math.cos(a) * 0.9, 2.3 + 0.2 * math.sin(a * 2), math.sin(a) * 0.9) @ RY(-a), 1.3)
    dingfx(o, pt(Hd, (0, 0.8, 0.3)), t, X('myself.', W_SO26), 1.2, CASH2)
    return o, close((0.0, 1.2), 3.6, 3.0, k_(t, W_SO26 - .1, W_BEC), t, h=2.3), ROOM, {}
def s64(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PAY - .1, s02), (L2 - .1, s03), (W_ONE2 - .08, s04), (L3 - .1, s05), (W_NOW3 - .08, s06), (L4 - .1, s07),
        (W_NOW4 - .08, s08), (L5 - .1, s09), (W_HE5 - .08, s10), (L6 - .1, s11), (W_EVER - .08, s12), (L7 - .1, s13), (W_ZERO - .08, s14),
        (L8 - .1, s15), (W_PLAYERS - .08, s16), (N1 - .1, s17), (W_YOU9 - .1, s18), (W_EVERYTHING - .1, s19), (L10 - .1, s20),
        (W_WITH - .08, s21), (L11 - .1, s22), (W_AND11 - .08, s23), (L12 - .1, s24), (W_THE12 - .08, s25), (L13 - .1, s26),
        (W_BB - .08, s27), (HU - .08, s28), (HU2 - .08, s29), (HU3 - .08, s30), (L14 - .1, s31), (W_DOLL - .08, s32), (L15 - .1, s33),
        (W_MY15 - .08, s34), (W_THEN15 - .08, s35), (L16 - .1, s36), (W_HIS16 - .08, s37), (W_AND16 - .08, s38), (HEL - .1, s39),
        (L17 - .1, s40), (W_PLAYER17 - .08, s41), (N2 - .1, s42), (X('cake.', N2) - .05, s43), (L19 - .1, s44), (W_FELL - .08, s45),
        (L20 - .1, s46), (W_HIS20 - .08, s47), (W_ANDTHEN - .08, s48), (L21 - .1, s49), (W_A21 - .08, s50), (L22 - .1, s51),
        (W_THE22 - .08, s52), (PAT - .08, s53), (L23 - .1, s54), (W_POT - .08, s55), (PAPA - .08, s56), (PAPA + 1.1, s57),
        (PAPA + 2.2, s58), (L24 - .1, s59), (N3 - .1, s60), (W_YOUR - .1, s61), (L26 - .1, s62), (W_SO26 - .08, s63), (W_BEC - .1, s64)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['LAUGH ONCE', '= PAY A DOLLAR']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['laugh,'], ['one', 'dollar.'], ['giggle.'], ['duck'], ['house.'], ['himself'], ['money.'], ['broke.'], ['Ever.'],
               ['talent', 'show.'], ['Zero', 'smiles.'], ['player.'], ['smirk.'], ['everything.'], ['Mayor', 'Hush'], ['rubber', 'chicken.'],
               ['every', 'dollar.'], ['never', 'laughs.'], ['banana.'], ['held', 'it', 'in.'], ['snorted'], ['bouncing.'], ['laughed!'],
               ['red.'], ['blue.'], ['moon.'], ['cake.'], ['wiggled.'], ['million'], ['crowd.'], ['free,'], ['potato'], ['mirror.'],
               ['face.'], ['myself.'], ['Forever.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 46
