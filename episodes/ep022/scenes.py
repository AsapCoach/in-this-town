"""Episode 22: saying no is illegal. MODEL EPISODE since 2026-12-22: faces + crowd in frame 1, hook text, 2 shots per line, no end card, loop."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END
A = finder(WORDS)

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); PUR = C('#8A2BE2')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#FF8A5C'), pants=C('#3A4A7A'), hair=C('#5A3218'), hairstyle='long', face=HAPPY, scale=1.06)
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['grabby'] = dict(CHARS['adult1'], shirt=PUR, pants=C('#2A1440'), shoes=YEL, hair=C('#1E1E26'), hairstyle='short', face=SMUG, scale=1.15)
STYLE['grabby'] = dict(sleeve='long'); STYLE['mom'] = dict(badge=BADGE_HEART)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#A8B4FF', 2.3), sky=hexc('#5A6CC0', 1.0), top=hexc('#1B2A6A', 1.0), fog=hexc('#2A3A7A', 1.0))
REG = ['granny', 'mail', 'baker', 'zoe', 'dan', 'mom']

# ---------- word times
L1 = A('In'); W_NO1 = A('no'); W_ILL = A('illegal.')
L2 = A('One'); W_NO2 = A('no...', L2); W_WHOLE = A('whole', L2); W_AGAIN = A('again.')
L3 = A('Mom'); Y3 = A('Yes!', L3); L4 = A('Grandma'); Y4 = A('Yes!', L4); L5 = A('The', Y4); W_TUB = A('bathtub', L5); Y5 = A('Yes?', L5)
N1 = A('He', Y5); L7 = A('Dan'); W_NINE = A('nine'); HU = A('Huss')
L8 = A('Me?'); W_NOBODY = A('Nobody', L8); L9 = A('Then', W_NOBODY); W_UND = A('understood')
B1 = A('"Can', L9); Y6 = A('Yes.', B1); B2 = A('"Can', Y6); Y7 = A('Yes.', B2); B3 = A('"Can', Y7); W_WEIRD = A('Weird'); B4 = A('"Can', W_WEIRD); Y8 = A('Yes!', B4)
L12 = A('By', Y8); W_WE = A('we', L12); W_TENT = A('tent.'); L13 = A('Even', W_TENT); W_HAT = A('hat.')
HEL = A('What', W_HAT); L14 = A('But', HEL); W_POINT = A('pointed'); Q = A('"Can', W_POINT); W_HAM = A('hamster'); QE = W_HAM + 0.4
L16 = A('Everybody', Q); W_BRE = A('Nobody', L16); L17 = A('I', W_BRE); W_CLOSED = A('closed'); L18 = A('Then', W_CLOSED); PAT = A('Patryk')
L19 = A('And', PAT); W_BIGNO = A('No!', L19); L20 = A('Silence.'); W_GR = A('Grandma', L20); W_NO20 = A('"No."', L20)
L21 = A('Then', W_NO20); W_MAIL = A('Then', L21 + .3); W_EV = A('Then', W_MAIL + .3); W_N3 = A('No!', W_EV)
Q2 = A('"Can', W_N3); W_TUB2 = A('bathtub', Q2); N2 = A('No.', Q2); L24 = A('We', N2); W_BIKES = A('bikes,'); W_EVEN = A('even', W_BIKES); W_POT = A('potato')
PAPA = A('Papa'); L26 = A('But', PAPA); W_PIZZA = A('pizza.'); L27 = A('So', W_PIZZA); W_NEW = A('brand', L27)

# ---------- props and small sets
def room(o, wall='#FFD9A8', floor='#C98A56', tiles=False):
    ground(o, T(0, -0.1, 0) @ S(9, 0.1, 9), C(floor), checker=1.0 if tiles else 0.0)
    box(o, T(0, 3.2, -3.2), 7, 3.3, 0.15, C(wall), 0.02, 0.1)
    box(o, T(-1.7, 3.6, -3.02), 0.95, 0.85, 0.05, C('#FFFFFF'), 0.03, 0.2); box(o, T(-1.7, 3.6, -2.97), 0.8, 0.7, 0.04, C('#9FD8FF'), 0.03, 0.8, 0.35)
    box(o, T(1.7, 3.5, -3.02), 0.7, 0.55, 0.05, C('#8B5A2B'), 0.03, 0.4); box(o, T(1.7, 3.5, -2.96), 0.6, 0.45, 0.03, C('#6CC24A'), 0.02, 0.2)
def fry(o, M, s=1.0): box(o, M @ S(s), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def scissors(o, M, k):
    for q in (-1, 1):
        N = M @ RZ(q * (0.12 + 0.35 * k)); box(o, N @ T(0, 0.38, 0), 0.05, 0.4, 0.02, C('#D9DEE8'), 0.02, 0.95); tor(o, N @ T(q * 0.05, -0.12, 0) @ RX(math.pi / 2) @ S(0.11), RED, 0.4)
def tub(o, M, t, face=HAPPY):
    box(o, M @ T(0, 0.75, 0), 1.75, 0.6, 0.95, C('#FFFFFF'), 0.3, 0.8)
    r = random.Random(4)
    for i in range(34): sph(o, M @ T(r.uniform(-1.5, 1.5), 1.38 + 0.12 * r.random() + 0.03 * math.sin(t * 3 + i), r.uniform(-0.75, 0.75)) @ S(r.uniform(0.18, 0.32)), C('#F2FBFF'), 0.6, 0.15)
    person(o, 'mail', 'mail', M @ T(0.2, -0.1, -0.1), {**idle(t), 'face': face, 'aR': -2.6, 'sR': 0.3, 'eR': 0.4}, t)
    cyl(o, M @ T(0.2, 2.62, -0.1) @ S(0.42, 0.07, 0.42), C('#24345A'), 0.4); cyl(o, M @ T(0.2, 2.75, -0.1) @ S(0.33, 0.12, 0.33), C('#3B6FD8'), 0.4)
    sph(o, M @ T(-1.2, 1.65, 0.3) @ S(0.24, 0.2, 0.2), YEL, 0.6); sph(o, M @ T(-1.2, 1.9, 0.38) @ S(0.15), YEL, 0.6); box(o, M @ T(-1.2, 1.88, 0.55), 0.07, 0.03, 0.06, C('#F28C38'), 0.02, 0.4)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5): return 0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def bike(o, M):
    for x in (-0.55, 0.55): tor(o, M @ T(x, 0.45, 0) @ RX(math.pi / 2) @ S(0.38), INK, 0.4)
    for (x, y, a, l) in ((0, 0.72, 1.57, 0.5), (-0.3, 0.6, 0.5, 0.32), (0.3, 0.7, -0.5, 0.4)): box(o, M @ T(x, y, 0) @ RZ(a), 0.045, l, 0.045, RED, 0.04, 0.8)
    box(o, M @ T(-0.42, 0.98, 0), 0.18, 0.05, 0.1, INK, 0.04, 0.3); box(o, M @ T(0.48, 1.08, 0), 0.04, 0.05, 0.28, C('#C8CCD6'), 0.03, 0.9)
def shoe(o, M): box(o, M, 0.2, 0.1, 0.3, C('#F6F6F6'), 0.08, 0.5); box(o, M @ T(0, 0.12, -0.12), 0.18, 0.12, 0.16, C('#F6F6F6'), 0.07, 0.5); box(o, M @ T(0, -0.1, 0), 0.21, 0.03, 0.31, RED, 0.03, 0.5)
def tophat(o, H, s=1.0):
    cyl(o, H @ S(0.56 * s, 0.035, 0.56 * s), INK, 0.6); cyl(o, H @ T(0, 0.36 * s, 0) @ S(0.36 * s, 0.36 * s, 0.36 * s), INK, 0.6); cyl(o, H @ T(0, 0.1 * s, 0) @ S(0.37 * s, 0.07, 0.37 * s), RED, 0.6)
def grabby(o, x, z, t, face=SMUG, pose=None, yaw=0.0, hat=False):
    Hd = person(o, 'grabby', 'grabby', T(x, 0, z) @ RY(yaw), {**idle(t), 'face': face, **(pose or {})}, t)
    for q in (-1, 1): box(o, Hd @ T(q * 0.12, -0.12, 0.355) @ RZ(q * 0.35), 0.11, 0.028, 0.02, INK, 0.02, 0.4)      # curly moustache
    for q in (-1, 1): sph(o, Hd @ T(q * 0.23, -0.06, 0.355) @ S(0.035), INK, 0.4)
    if hat: tophat(o, Hd @ T(0, 0.4, 0))
    return Hd
def loot(o, x, z, n=26, seed=2):
    r = random.Random(seed)
    for i in range(n):
        k = r.random(); a = r.random() * 6.28; R = (1 - k) * 2.2; y = 0.25 + k * 2.2
        box(o, T(x + math.cos(a) * R, y, z + math.sin(a) * R) @ RY(r.random() * 3) @ RZ(r.uniform(-.3, .3)), r.uniform(.25, .5), r.uniform(.2, .4), r.uniform(.25, .45), C(r.choice(['#FFC21A', '#E8453C', '#3B7BE2', '#35B862', '#FF6FA8', '#F4F4F6'])), 0.05, 0.5)
def tent(o, M):
    for q in (-1, 1): box(o, M @ T(q * 1.15, 1.35, 0) @ RZ(q * 0.7), 0.06, 1.85, 1.9, C('#F28C38'), 0.04, 0.3)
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
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62):
    M = T(x, 0, z) @ RY(yaw); Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
P1 = grid(7, 7, 1.35, 1.35, z0=-3.2, seed=3)
def folks(o, t, face, spots=((-2.9, -1.2), (-1.7, -2.2), (1.9, -2.2), (3.0, -1.1)), who=('granny', 'baker', 'mail', 'mom'), **pose):
    for (x, z), n in zip(spots, who): person(o, n, n, T(x, 0, z), {**idle(t, x), 'face': face, **pose}, t)
def k_(t, a, b): return ramp(t, a, b)

# ================= shots
def s01(t):   # FRAME 1: Milo's huge face about to say it, whole town behind him nodding
    o = []; bright_town(o)
    crowd(o, P1, t, lambda i, x, z: dict(face=GRIN, nod=0.28 * abs(math.sin(t * 7 + i % 3)), arms=1.0 if i % 2 else 0.0, jump=0.12 * abs(math.sin(t * 7 + i))))
    milo(o, 0, 0.6, t, SHOCK, dict(aL=-1.5, eL=1.9, sL=-0.1), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.3, 3.35, 6.6), (0.15, 2.35, 0), (0.2, 3.0, 5.3), (0.12, 2.3, 0), k_(t, -0.2, 1.0), fov=46, t=t), DAY, {}
def s02(t):   # ILLEGAL: the whole crowd snaps around, angry
    o = []; bright_town(o); kk = eout((t - W_NO1 + 0.05) / 0.2)
    crowd(o, P1, t, lambda i, x, z: dict(face=ANGRY, yaw=(1 - kk) * 2.6 * (1 if i % 2 else -1), lean=0.12 * kk, jump=0.2 * pulse(t, W_ILL, 0.25)), seed=0)
    folks(o, t, YELL, spots=((-1.7, -0.6), (0, -0.9), (1.7, -0.6)), who=('granny', 'baker', 'mom'), aR=-1.6, eR=0.1)
    return o, cam((0, 2.7, 5.6), (0, 2.15, 0), (0, 2.5, 4.4), (0, 2.15, 0), k_(t, W_NO1, L2), fov=46, t=t, shake=0.07 * pulse(t, W_ILL, 0.35)), DAY, {'flash': 0.35 * pulse(t, W_ILL - 0.02, 0.12)}
def s03(t):   # one little no...
    o = []; bright_town(o); f = GIRL if t < W_NO2 else SCARED
    person(o, 'zoe', 'zoe', T(0, 0, 0), {**idle(t), 'face': f, 'aR': -1.2, 'eR': 1.7}, t); crowd(o, grid(5, 2, 1.5, 1.5, z0=-3.5, seed=5), t, face=SIDEEYE)
    return o, close((0, 0), 4.6, 3.6, k_(t, L2, W_WHOLE), t), DAY, {}
def s04(t):   # ...everybody turns their back, she is alone
    o = []; bright_town(o); kk = eout((t - W_WHOLE) / 0.35)
    crowd(o, grid(7, 3, 1.5, 1.4, z0=-1.2, seed=5), t, lambda i, x, z: dict(face=ANGRY, yaw=math.pi * kk))
    person(o, 'zoe', 'zoe', T(0, 0, 1.6), {**idle(t), 'face': CRY, 'nod': 0.2}, t)
    return o, cam((0.4, 4.4, 9.4), (0, 1.7, 0), (0, 5.0, 11), (0, 1.8, 0), k_(t, W_WHOLE, L3), fov=44, t=t), GLOOM, {'sat': 0.8}
def s05(t):   # Mom grabs the last fry
    o = []; room(o); milo(o, -0.85, 0, t, SAD if t > Y3 - .1 else SHOCK, dict(aR=-1.3, eR=0.7), yaw=0.35, nood=None)
    person(o, 'mom', 'mom', T(1.0, 0, 0) @ RY(-0.35), {**idle(t), 'face': GRIN, 'aL': -1.5, 'eL': 0.2 + 0.9 * k_(t, Y3 - .3, Y3)}, t)
    kk = k_(t, Y3 - .35, Y3); fry(o, T(-0.15 + 0.75 * kk, 1.75 + 0.35 * kk, 0.75) @ RZ(0.3), 1.5)
    return o, cam((0, 2.7, 6.2), (0.05, 2.0, 0), (0, 2.5, 5.2), (0.05, 2.05, 0), k_(t, L3, L4), fov=44, t=t), ENV_ROOM, {}
def s06(t):   # Grandma with giant scissors
    o = []; room(o, '#BFE3FF', '#D9B98A'); milo(o, -0.55, 0, t, SCARED, dict(sL=0.1, sR=0.1), nood=None)
    person(o, 'granny', 'granny', T(1.0, 0, -0.2) @ RY(-0.5), {**idle(t), 'face': GRIN, 'aL': -2.3, 'eL': 0.3}, t)
    scissors(o, T(0.32, 2.75, 0.65) @ RZ(0.75) @ S(1.5), abs(math.sin(t * 11)))
    return o, cam((0.2, 2.75, 5.6), (0.15, 2.25, 0), (0.1, 2.6, 4.6), (0.1, 2.3, 0), k_(t, L4, L5), fov=43, t=t), ENV_ROOM, {}
def s07(t):   # the mailman knocks with a bath duck
    o = []; bright_town(o); person(o, 'mail', 'mail', T(0, 0, 0), {**idle(t), 'face': GRIN, 'aR': -1.4, 'eR': 1.2, 'aL': -1.0, 'eL': 1.0}, t)
    D = T(0.0, 1.62, 0.75) @ S(1.3); sph(o, D @ S(0.24, 0.2, 0.2), YEL, 0.6); sph(o, D @ T(0, 0.24, 0.08) @ S(0.15), YEL, 0.6); box(o, D @ T(0, 0.22, 0.25), 0.07, 0.03, 0.06, C('#F28C38'), 0.02, 0.4)
    return o, close((0, 0), 5.2, 4.2, k_(t, L5, W_TUB), t), DAY, {}
def s08(t):   # bathtub reveal
    o = []; room(o, '#A8E6DC', '#F4F4F6', True); tub(o, T(0, 0, 0), t); milo(o, -2.3, 0.3, t, SIDEEYE, yaw=0.5, nood=None)
    return o, cam((-0.3, 3.3, 8.2), (-0.5, 1.9, 0), (-0.3, 3.1, 7.4), (-0.4, 1.9, 0), k_(t, W_TUB, N1), fov=44, t=t), ENV_ROOM, {}
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def s09(t):   # Noodle: He is still in there.
    o = []; room(o, '#A8E6DC', '#F4F4F6', True); box(o, T(0, 1.7, 0), 1.2, 0.1, 0.8, C('#FFFFFF'), 0.08, 0.7); tub(o, T(1.5, 0.2, -2.2) @ S(0.8), t)
    return ncu(o, t, N1, L7 - 0.35, ENV_ROOM)
def s10(t):   # Dan asks
    o = []; bright_town(o); person(o, 'dan', 'dan', T(0, 0, 0), {**idle(t), 'face': GRIN, 'aR': -0.5 - 0.5 * math.sin(t * 12.5)}, t); ballp(o, (0.78, drib(t), 0.4)); crowd(o, grid(5, 2, 1.6, 1.5, z0=-3, seed=8), t, face=NEUTRAL)
    return o, close((0, 0), 6.2, 5.0, k_(t, L7, W_NINE), t, up=0.4), DAY, {}
def s11(t):   # everyone dribbling, exhausted
    o = []; bright_town(o); sp = grid(5, 4, 1.9, 1.8, z0=0, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=[WINCE, CRY, SCARED][i % 3], nod=0.2, jump=0.05 * abs(math.sin(t * 12.5))))
    for i, (x, z) in enumerate(sp): ballp(o, (x + 0.75, drib(t + 0.03 * (i % 4)), z + 0.45), 0.25)
    return o, cam((0, 5.6, 9.0), (0, 1.3, -1.6), (0, 4.6, 7.6), (0, 1.4, -1.6), k_(t, W_NINE, HU), fov=46, t=t), GOLDY, {}
GOLDY = dict(ENV_GOLD)
def s12(t):   # huss huss huss: Dan low angle, crowd dribbles on the beat
    o = []; bright_town(o); per = 0.45
    person(o, 'dan', 'dan', T(0, 0, 0), {'face': GRIN if (t / per) % 2 < 1 else WINCE, 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3}, t)
    ballp(o, (0.8, drib(t, per), 0.5), 0.3); sp = grid(5, 2, 1.7, 1.6, z0=-2.6, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0), (0.6, 1.3, 4.9), (0.1, 2.0, 0), k_(t, HU, HU + 1.3), fov=48, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s13(t):   # huss from above
    o = []; bright_town(o); per = 0.45; sp = grid(6, 5, 1.8, 1.7, z0=1, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 9, 7.5), (0, 0.8, -1.8), (0, 7.5, 6.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=50, t=t), DAY, {}
def s14(t):   # Milo: too smooth
    o = []; bright_town(o); milo(o, 0, 0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), nood=HAM)
    return o, cam((-0.6, 1.7, 5.2), (0.15, 2.1, 0), (0.5, 1.9, 4.5), (0.15, 2.15, 0), k_(t, L8, W_NOBODY), fov=44, t=t), DAY, {}
def s15(t):   # nobody ever asks: crowd walks past him
    o = []; bright_town(o); milo(o, 0, 0, t, SIDEEYE, dict(aL=-1.0, eL=1.6, aR=-1.0, eR=1.6), nood=HAMFLAT)
    crowd(o, [(((i * 2.1 + t * 2.4) % 10.5) - 5.2, -1.5 - 1.4 * (i % 2)) for i in range(6)], t, lambda i, x, z: dict(face=HAPPY, yaw=1.57, jump=0.08 * abs(math.sin(t * 8 + i))))
    return o, cam((0, 2.9, 8.6), (0.1, 1.9, 0), (0, 2.8, 7.4), (0.1, 2.0, 0), k_(t, W_NOBODY, L9), fov=42, t=t), DAY, {}
def s16(t):   # Mister Grabby arrives, low angle
    o = []; bright_town(o); d = 2.2 * (1 - k_(t, L9, L9 + 1.0)); grabby(o, 0, -d, t, SMUG, {**walk(t), 'aR': -1.2, 'eR': 1.4} if d > .05 else {'aR': -1.2, 'eR': 1.4})
    box(o, T(-1.05, 0.55, -d), 0.35, 0.42, 0.22, YEL, 0.08, 0.6)
    return o, cam((0.7, 0.9, 4.6), (0, 2.0, -0.6), (0.4, 1.0, 4.0), (0, 2.1, -0.3), k_(t, L9, W_UND), fov=50, t=t), GLOOM, {}
def s17(t):   # he gets the idea (eyes: gold stars)
    o = []; bright_town(o); grabby(o, 0, 0, t, SMUG if t < W_UND + 0.25 else STAR, {'aL': -1.6, 'aR': -1.6, 'eL': 1.5, 'eR': 1.5, 'nod': 0.08}); rayburst(o, (0, 2.6, -0.8), t, W_UND + 0.25, YEL, 1.6)
    return o, close((0, 0), 4.6, 3.3, k_(t, W_UND - .5, B1), t, h=2.55), DAY, {}
def ask(o, t, who, gave, x=-1.12, face=NEUTRAL, y=None):
    f = GRIN if t < gave else face
    person(o, who, who, T(x, 0, 0) @ RY(0.45), {**idle(t), 'face': f if t < gave else face, 'nod': 0.35 * pulse(t, gave, 0.35)}, t)
    return grabby(o, 1.08, 0, t, GRIN, {'aL': -1.6, 'eL': 0.1}, yaw=-0.4)
def s18(t):
    o = []; bright_town(o); ask(o, t, 'dan', Y6, face=SHOCK); bike(o, T(-0.5 + 2.4 * k_(t, Y6 - .1, Y6 + .25), 0, 1.4))
    return o, cam((0, 2.5, 7.2), (0, 1.75, 0), (0, 2.4, 6.4), (0.1, 1.8, 0), k_(t, B1, B2), fov=44, t=t), DAY, {}
def s19(t):
    o = []; bright_town(o); ask(o, t, 'baker', Y7, face=SAD); car(o, T(-0.6 + 6 * k_(t, Y7 - .1, Y7 + .5), 0, 2.0) @ S(1.1), RED)
    return o, cam((0, 2.8, 8.4), (0, 1.7, 0), (0, 2.7, 7.6), (0.1, 1.8, 0), k_(t, B2, B3), fov=44, t=t), DAY, {}
def s20(t):   # left shoe
    o = []; bright_town(o); milo(o, -1.15, 0, t, SIDEEYE if t < W_WEIRD else NEUTRAL, yaw=0.45, nood=HAM); grabby(o, 1.08, 0, t, STAR, {'aL': -1.6, 'eL': 0.1}, yaw=-0.4)
    kk = k_(t, W_WEIRD - .1, W_WEIRD + .5); shoe(o, T(-0.9 + 1.5 * kk, 0.3 + 1.5 * kk + 0.9 * math.sin(math.pi * kk), 0.9) @ RY(1.2 + 6 * kk) @ S(1.35))
    return o, cam((0, 2.5, 6.8), (0, 1.8, 0), (0, 2.35, 5.8), (0.05, 1.85, 0), k_(t, B3, B4), fov=44, t=t), DAY, {}
def s21(t):   # the house lifts off
    o = []; bright_town(o); kk = k_(t, Y8 - .25, L12 + .1); M = T(0, 5.5 * kk ** 2, -4) @ RZ(0.1 * math.sin(t * 9) * kk)
    h = []; house(h, 0, 0, C('#FF9EC4'), C('#7A2ED8'), w=4.6, h=3.4, d=3.4)
    for b in h: b.M = M @ b.M; o.append(b)
    person(o, 'granny', 'granny', T(-1.3, 0, 0) @ RY(0.45), {**idle(t), 'face': VSHOCK if t > Y8 else SAD, 'aL': -2.6 * kk, 'aR': -2.6 * kk}, t); grabby(o, 1.12, 0, t, GRIN, {'aL': -1.6 - kk, 'eL': 0.1}, yaw=-0.4)
    return o, cam((0, 2.7, 8.6), (0, 2.3, -1), (0, 2.5, 8.2), (0, 2.7, -1), k_(t, B4, L12), fov=48, t=t, shake=0.05 * kk), DAY, {}
def s22(t):   # Grabby on a mountain of loot
    o = []; bright_town(o); loot(o, 0, -1.5, 60); grabby(o, 0, -1.4, t, STAR, {'bounce': 2.3, 'aL': -2.8, 'aR': -2.8, 'sL': .3, 'sR': .3}); bike(o, T(-1.8, 1.0, 0) @ RZ(0.4)); car(o, T(2.0, 0.6, -0.6) @ RZ(-0.3) @ RY(0.5), RED)
    return o, cam((-1.0, 1.0, 8.4), (0, 2.9, -1.4), (0.8, 1.1, 7.6), (0, 3.0, -1.4), k_(t, L12, W_WE), fov=50, t=t), GOLDY, {}
def s23(t):   # the whole town in one tent
    o = []; ground(o, T(0, -0.5, 0) @ S(80, .5, 80), C('#3E7A4A'), checker=2.0); tent(o, T(0, 0, -1.2)); 
    for i, x in enumerate((-7, -4.6, 4.8, 7.2)): pine_tree(o, x, -6 - i % 2 * 2, 1.4)
    for i in range(24): sph(o, T(math.sin(i * 7.1) * 16, 9 + (i * 2.3) % 9, -22) @ S(0.09), C('#FFFFFF'), .2, 3.0, shadow=False)
    crowd(o, grid(4, 3, 0.72, 0.6, z0=0.2, seed=2, jitter=.05), t, lambda i, x, z: dict(face=[SAD, WINCE, SCARED, SIDEEYE][i % 4], y=-0.75 + 0.35 * (i // 4), tilt=0.15 * math.sin(i * 4)))
    noodle(o, T(0.1, 0.02, 1.25) @ S(1.1), {'face': HAMFLAT}, t=t)
    return o, cam((0, 2.4, 7.4), (0, 1.35, 0), (0, 2.1, 5.8), (0, 1.35, 0), k_(t, W_WE, L13), fov=44, t=t), NIGHT, {}
def s24(t):   # Mayor Hush hands over his hat: bald, tiny voice
    o = []; bright_town(o); kk = k_(t, W_HAT - .55, W_HAT)
    d = dict(CHARS['mayor']); CHARS['bald'] = dict(d, mayor=False, face=CRY); person(o, 'mayor', 'bald', T(-1.05, 0, 0) @ RY(0.35), {**idle(t), 'face': CRY if t > W_HAT - .3 else SAD, 'nod': 0.15}, t)
    grabby(o, 1.05, 0, t, GRIN, {'aL': -1.9, 'eL': 0.2}, yaw=-0.4); tophat(o, T(-1.05 + 2.1 * kk, 3.3 + 0.7 * math.sin(math.pi * kk), 0) @ RZ(-6.28 * kk))
    return o, cam((0, 2.9, 7.2), (0, 2.2, 0), (0, 2.7, 6.2), (0.05, 2.3, 0), k_(t, L13, HEL), fov=44, t=t), DAY, {}
def s25(t):   # {helly}
    o = []; bright_town(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L14), fov=44, t=t, sway=0), DAY, HELLY
def s26(t):   # still not done
    o = []; bright_town(o); grabby(o, 0, 0, t, SMUG, {'aL': -1.4, 'eL': 1.6, 'aR': -1.4, 'eR': 1.6, 'tilt': 0.12}, hat=True); loot(o, 0, -4, 50)
    return o, cam((0.5, 1.5, 4.6), (0, 2.5, 0), (0.2, 1.7, 4.0), (0, 2.6, 0), k_(t, L14, W_POINT), fov=48, t=t), GLOOM, {}
def s27(t):   # the finger points
    o = []; bright_town(o); kk = eout((t - W_POINT) / .2); grabby(o, 0, 0, t, GRIN, {'aR': -1.57 * kk, 'eR': 0.0, 'sR': -0.05}, hat=True)
    return o, cam((0.75, 1.75, 3.9), (0.2, 2.2, 0), (0.7, 1.75, 3.4), (0.2, 2.2, 0), k_(t, W_POINT, Q), fov=52, t=t), GLOOM, {}
def s28(t):   # "Can I have your hamster?"
    o = []; bright_town(o); grabby(o, 0, 0, t, YELL if talking(t, Q, QE) else GRIN, {'aR': -1.5, 'aL': -1.5, 'eL': .3, 'eR': .3}, hat=True)
    return o, close((0, 0), 4.0, 2.9, k_(t, Q, W_HAM), t, h=2.6, up=-0.35, shake=0.02), GLOOM, {}
def s29(t):   # Noodle's eyes go wide
    o = []; bright_town(o); milo(o, 0, 0, t, VSHOCK, nood=HAMSHOUT, narms=1.0, nscale=0.75)
    return o, cam((0.45, 2.6, 3.9), (0.35, 2.15, 0), (0.45, 2.5, 3.2), (0.38, 2.15, 0), k_(t, W_HAM, L16), fov=44, t=t), GLOOM, {'flash': 0.3 * pulse(t, W_HAM, .12)}
def s30(t):   # everybody looks at Milo
    o = []; bright_town(o); crowd(o, [(x, z) for x, z in grid(8, 5, 1.4, 1.35, z0=-1.6, seed=6)], t, lambda i, x, z: dict(face=SCARED, yaw=math.atan2(-x, 1.6 - z) * eout((t - L16) / .3)))
    milo(o, 0, 1.6, t, SCARED, yaw=math.pi, nood=HAM)
    return o, cam((0, 4.0, 8.6), (0, 1.9, -1), (0, 3.5, 7.4), (0, 1.9, -1), k_(t, L16, W_BRE), fov=46, t=t), GLOOM, {'sat': .75}
def s31(t):   # nobody breathed: faces
    o = []; bright_town(o); folks(o, t, SCARED, spots=((-1.35, 0), (0, -0.4), (1.35, 0)), who=('granny', 'baker', 'zoe'))
    return o, cam((-0.5, 2.4, 5.6), (-0.2, 2.15, 0), (0.5, 2.4, 5.2), (0.2, 2.15, 0), k_(t, W_BRE, L17), fov=42, t=t), GLOOM, {'sat': .75}
def s32(t):   # opens his mouth
    o = []; bright_town(o); milo(o, 0, 0, t, CRY, nood=None)
    return o, close((0, 0), 3.6, 2.5, k_(t, L17, W_CLOSED), t), GLOOM, {'sat': .8}
def s33(t):   # Noodle closes his eyes
    o = []; bright_town(o); noodle(o, T(0, 1.8, 0), {'face': HAM if t < W_CLOSED + .1 else WINCE, 'arms': 0.8}, t=t)
    return o, cam((0.1, 2.3, 2.4), (0, 2.12, 0), (0.05, 2.25, 1.8), (0, 2.12, 0), k_(t, W_CLOSED - .3, L18), fov=44, t=t), GLOOM, {'sat': .8}
def s34(t):   # tiny bunny in the crowd
    o = []; bright_town(o); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.5, seed=6), t, face=SCARED); bunny(o, T(0, 0, 1.2) @ S(1.5), t)
    return o, cam((0, 1.5, 5.8), (0, 1.25, 0.8), (0, 1.3, 4.6), (0, 1.15, 0.8), k_(t, L18, PAT), fov=46, t=t), GLOOM, {}
def s35(t):   # PATRYK
    o = []; bright_town(o); bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s36(t):   # And I yelled...
    o = []; bright_town(o); milo(o, 0, 0, t, DETER, dict(lean=0.1), nood=HAM)
    return o, close((0, 0), 4.6, 3.0, k_(t, L19, W_BIGNO), t, up=-0.3), GLOOM, {}
def s37(t):   # NO! shockwave, Grabby flies back
    o = []; bright_town(o); d = max(0.0, t - W_BIGNO); milo(o, -0.9, 1.4, t, YELL, dict(aL=-2.4, aR=-2.4, sL=.8, sR=.8, lean=.2), yaw=2.5, nood=HAMSHOUT, narms=1.0)
    grabby(o, 1.0, -1.2 - 7 * eout(d / .5), t, VSHOCK, {'aL': -2.2, 'aR': -2.2, 'bounce': 1.2 * math.sin(min(math.pi, d * 6)), 'lean': -.5}, yaw=-.3, hat=d < .05); tophat(o, T(1.0, 3.4 + 4 * d, -1.5) @ RZ(8 * d))
    for i in range(3): ring(o, T(-0.6, 2.1, 0.6 - 4 * d - i * .5) @ RY(.3), 0.4 + 5 * d + i * .3, C('#FFF1B0'), .05, 24, 1.8)
    return o, cam((-0.6, 3.0, 6.6), (0.1, 2.0, -1), (-0.6, 2.9, 6.2), (0.1, 2.0, -1), d * 2, fov=48, t=t, shake=.14 * max(0, 1 - d * 2)), DAY, {'flash': .7 * max(0, 1 - d * 6)}
def s38(t):   # silence, wide
    o = []; bright_town(o); crowd(o, grid(8, 4, 1.4, 1.35, z0=-1.4, seed=6), t, face=VSHOCK); milo(o, 0, 1.2, t, SCARED, nood=HAM)
    return o, cam((0, 3.2, 8.2), (0, 1.9, -.5), (0, 3.1, 7.8), (0, 1.9, -.5), k_(t, L20, W_GR), fov=44, t=t), DAY, {}
def hero(o, t, who, w, face=DETER, pose=None, yaw=0.0):
    person(o, who, who, T(0, 0, 0), {**idle(t), 'face': YELL if t > w else face, 'aR': -2.9 * eout((t - w + .1) / .2), 'sR': .2, **(pose or {})}, t); rayburst(o, (0, 2.7, -.7), t, w, YEL, 1.7)
def s39(t):
    o = []; bright_town(o); hero(o, t, 'granny', W_NO20); crowd(o, grid(5, 1, 1.6, 1.4, z0=-2.6, seed=6), t, face=SHOCK)
    return o, close((0, 0), 5.0, 3.7, k_(t, W_GR, W_NO20), t, up=-.5), DAY, {}
def s40(t):
    o = []; bright_town(o); hero(o, t, 'baker', L21 + .25); return o, close((0, 0), 4.6, 4.0, k_(t, L21, W_MAIL), t, up=-.6, roll=.05), DAY, {}
def s41(t):
    o = []; bright_town(o); hero(o, t, 'mail', W_MAIL + .25); return o, close((0, 0), 4.6, 4.0, k_(t, W_MAIL, W_EV), t, up=-.6, roll=-.05), DAY, {}
def s42(t):   # everybody: NO NO NO
    o = []; bright_town(o); crowd(o, P1, t, lambda i, x, z: dict(face=YELL, arms=1.0, jump=.35 * abs(math.sin((t - W_N3) * 21)) if t > W_N3 - .1 else 0)); milo(o, 0, .4, t, STAR, dict(aL=-2.8, aR=-2.8), nood=HAMSHOUT, narms=1.)
    return o, cam((0, 3.5, 7.8), (0, 2.1, -1), (0, 3.0, 6.0), (0, 2.1, -1), k_(t, W_EV, Q2), fov=48, t=t, shake=.05), DAY, {}
def s43(t):   # tiny Grabby: the bathtub?
    o = []; bright_town(o); grabby(o, 0, 0, t, SAD if not talking(t, Q2, W_TUB2 + .4) else SCARED, {'aL': -1.1, 'eL': 1.9, 'aR': -1.1, 'eR': 1.9, 'nod': .1}); crowd(o, [(-3, 2.6), (-1.6, 3.0), (1.6, 3.0), (3, 2.6)], t, lambda i, x, z: dict(yaw=math.pi, face=ANGRY))
    return o, cam((0, 4.3, 7.0), (0, 1.6, 0), (0, 3.9, 6.0), (0, 1.7, 0), k_(t, Q2, N2), fov=42, t=t), DAY, {}
def s44(t):   # Noodle: No.
    o = []; bright_town(o); return ncu(o, t, N2, N2 + .7, DAY, d0=2.2, d1=1.6, flat=True)
def s45(t):   # everything rains back
    o = []; bright_town(o); d = t - L24; crowd(o, grid(6, 4, 1.5, 1.4, z0=-1, seed=3), t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, arms=1., jump=.2 * abs(math.sin(t * 9 + i))))
    h = []; house(h, 0, 0, C('#FF9EC4'), C('#7A2ED8'), w=3.6, h=2.8, d=2.8); y = max(0, 7 - 7 * k_(t, L24, L24 + .55)); M = T(-2.6, y, .6) @ S(.7)
    for b in h: b.M = M @ b.M; o.append(b)
    y2 = max(0, 9 - 9 * k_(t, L24 + .2, W_BIKES)); bike(o, T(1.4, y2, 1.6)); car(o, T(3.0, y2 * .8, .6) @ RY(.4), RED)
    return o, cam((0, 4.0, 9.4), (0, 2.1, -.5), (0, 3.5, 8.6), (0, 2.1, -.5), k_(t, L24, W_BIKES), fov=46, t=t, shake=.06 * pulse(t, L24 + .5, .3)), DAY, {}
def s46(t):   # the shoe lands on Milo's head
    o = []; bright_town(o); H = milo(o, 0, 0, t, SMUG, dict(aR=-1.2, eR=1.7), nood=GRIN); y = 3 * (1 - k_(t, W_BIKES, W_BIKES + .6)); shoe(o, H @ T(0, .62 + y, 0) @ RY(.8) @ S(1.3))
    return o, close((0.1, 0), 4.9, 4.2, k_(t, W_BIKES, W_EVEN), t, h=2.35), DAY, {}
def s47(t):
    o = []; bright_town(o); potato(o, T(0, 0, 0), t, .4); crowd(o, grid(5, 2, 1.5, 1.4, z0=-2.4, seed=3), t, face=GRIN, arms=1.)
    return o, cam((0, 2.0, 6.4), (0, 1.9, 0), (0, 2.0, 5.4), (0, 2.0, 0), k_(t, W_EVEN, PAPA), fov=46, t=t), DAY, {}
def party(o, t):
    bright_town(o); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); milo(o, -1.9, .7, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.); person(o, 'granny', 'granny', T(1.9, 0, .7), dance(t, 1.5), t)
    crowd(o, grid(7, 4, 1.5, 1.4, z0=-2.8, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
def s48(t):
    o = []; party(o, t); return o, cam((-.6, 2.4, 7.2), (0, 2.0, -.5), (.6, 2.4, 6.4), (0, 2.1, -.5), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), DAY, {}
def s49(t):
    o = []; party(o, t); return o, cam((0, 7.0, 9.5), (0, 1.4, -1.5), (0, 5.2, 8), (0, 1.6, -1.5), k_(t, PAPA + 1.5, L26), fov=52, t=t), DAY, {}
def pizza(o, M):
    cyl(o, M @ S(.75, .05, .75), C('#E8A84A'), .3); cyl(o, M @ T(0, .05, 0) @ S(.65, .03, .65), C('#FFD65A'), .4)
    for i in range(7): cyl(o, M @ T(.4 * math.cos(i * .9), .09, .4 * math.sin(i * .9)) @ S(.12, .02, .12), RED, .5)
def s50(t):   # nobody says yes anymore: arms crossed crowd shakes heads
    o = []; bright_town(o); folks(o, t, ANGRY, spots=((-1.5, 0), (0, -.3), (1.5, 0)), who=('granny', 'dan', 'mom'), aL=-1.1, eL=1.7, aR=-1.1, eR=1.7, yaw=.45 * math.sin(t * 11)); crowd(o, grid(6, 2, 1.5, 1.4, z0=-2.6, seed=4), t, lambda i, x, z: dict(face=ANGRY, tilt=.15 * math.sin(t * 9 + i)))
    return o, cam((0, 2.7, 6.6), (0, 2.05, 0), (0, 2.5, 5.6), (0, 2.1, 0), k_(t, L26, W_PIZZA - .7), fov=44, t=t), DAY, {}
def s51(t):   # not even to pizza
    o = []; bright_town(o); person(o, 'baker', 'baker', T(0, 0, -.4), {**idle(t), 'face': CRY if t > W_PIZZA else SAD, 'aL': -1.45, 'aR': -1.45, 'sL': -.15, 'sR': -.15}, t); pizza(o, T(0, 1.62, .75) @ RX(.5))
    return o, cam((0, 3.0, 5.2), (0, 2.0, 0), (0, 2.8, 4.3), (0, 2.05, 0), k_(t, W_PIZZA - .7, L27), fov=46, t=t), DAY, {}
def s52(t):   # the mayor with a new law
    o = []; bright_town(o); person(o, 'mayor', 'mayor', T(0, 0, 0), {**idle(t), 'face': YELL if talking(t, L27, VO_END) else ANGRY, 'aR': -2.6, 'sR': .2}, t); box(o, T(.95, 3.7, .45) @ RZ(.1), .42, .55, .02, C('#FFF6DC'), .02, .2)
    return o, cam((.3, 1.3, 5.6), (.15, 2.5, 0), (.2, 1.5, 4.8), (.15, 2.6, 0), k_(t, L27, W_NEW), fov=48, t=t), DAY, {}
def s53(t):   # LOOP: same frame as shot 1, whole town nods again
    return s01(t - W_NEW)

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_NO1 - .12, s02), (L2 - .08, s03), (W_WHOLE - .1, s04), (L3 - .08, s05), (L4 - .08, s06), (L5 - .08, s07), (W_TUB - .25, s08), (N1 - .1, s09), (L7 - .1, s10), (W_NINE - .25, s11),
        (HU - .08, s12), (HU + 1.3, s13), (L8 - .1, s14), (W_NOBODY - .08, s15), (L9 - .1, s16), (W_UND - .3, s17), (B1 - .1, s18), (B2 - .06, s19), (B3 - .08, s20), (B4 - .1, s21), (L12 - .1, s22), (W_WE - .2, s23), (L13 - .1, s24),
        (HEL - .1, s25), (L14 - .1, s26), (W_POINT - .12, s27), (Q - .08, s28), (W_HAM - .1, s29), (L16 - .08, s30), (W_BRE - .08, s31), (L17 - .08, s32), (W_CLOSED - .4, s33), (L18 - .08, s34), (PAT - .08, s35), (L19 - .06, s36), (W_BIGNO - .06, s37),
        (L20 - .1, s38), (W_GR - .02, s39), (L21 - .08, s40), (W_MAIL - .04, s41), (W_EV - .04, s42), (Q2 - .06, s43), (N2 - .1, s44), (L24 - .1, s45), (W_BIKES - .05, s46), (W_EVEN - .15, s47), (PAPA - .08, s48), (PAPA + 1.5, s49),
        (L26 - .1, s50), (W_PIZZA - .7, s51), (L27 - .1, s52), (W_NEW - .1, s53)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SAYING NO', 'IS ILLEGAL']
CATCHPHRASE = ['No!']
BIG_PHRASES = [['illegal.'], ['Yes!'], ['Yes.'], ['Yes?'], ['No.'], ['"No."'], ['hamster?"'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 22
