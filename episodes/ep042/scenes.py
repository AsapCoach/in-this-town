"""Episode 42 (school morning on the snowy main street, the school with a big clock tower that has a face):
in this town, if you're late, you pay everybody one dollar. Frame 1: Milo's big face at the school gate, the whole town waiting
behind him; FIRST_HIT 0.3 s: the kid next to Milo skids in late, DING, dollar bills burst out of his pockets to everybody.
Montage: Grandma was late to her wedding and is still paying (veil, a queue of people she pays), the baker sleeps in his oven so he's
never late, the mailman was late once and now mails everybody money, nobody sleeps (eyes taped open), the town waits at the school door.
Milo (player skin): fashionably on time; Noodle: "Bro. Your alarm is me." (rings a tiny bell). One-off rival Tick Tock Tess, the
new hall monitor with a golden stopwatch, loves money: she sneaks up the tower and moves the clock one hour forward, the whole town is
late, three hundred dollars for Tess. Everybody runs, Dan dribbles so fast his ball catches fire ({huss} at 27.7 s, inside the story);
Tess moves the clock again and again, it spins so fast the tower takes off like a helicopter ({helly}). Noodle: "Bro. I fix time."
He jumps into the clock and runs in his wheel backwards; tick, tock, one hour back: everybody is early except Tess (asleep on her money);
she runs in one second late, pays every person, even the dog, and her golden scooter; the bunny yells for everybody ({patryk}), free
dollars, the potato sings ({papa_fritas}); Noodle: "Bro. I can't stop." The clock still runs backwards: now it's last week and Milo is
late, because... -> line 1. No mayor (ep41 had him); one-off rival loses by her own rule, Noodle saves the day, then it backfires on Milo."""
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
STEEL = C('#C9CED8'); WOOD = C('#8B5A2B'); PAPER = C('#FFFFFF'); CREAM = C('#F2E3C6'); TAPE = C('#F4F0E0'); BRICK = C('#C0553A')
CASH = C('#7BC96F'); CASHD = C('#3E8E3A'); BROWN = C('#A0673A'); FIRE = [C('#FFE07A'), C('#FF9A3C'), C('#FF4A1E')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#FFFFFF'), pants=C('#F2F2F6'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['tess'] = dict(CHARS['crush'], shirt=C('#FF8A1E'), pants=C('#24345A'), shoes=C('#1E1E22'), hair=C('#C7652C'), hairstyle='pony', face=SMUG, scale=0.98)
STYLE['tess'] = dict(sleeve='long', badge=BADGE_STAR)
MORN = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_PAY = X('pay'); L2 = X('One'); W_DOL2 = X('One', L2 + .1); L3 = X('Grandma'); W_SHES = X("She's")
L4 = X('The', W_SHES); W_SO4 = X('so', L4); L5 = X('The', W_SO4); W_NOW5 = X('Now', L5); L6 = X('Nobody'); W_THE6 = X('The', L6)
L7 = X('But'); W_FASH = X('Fashionably'); N1 = X('Bro.'); W_ALARM = X('alarm'); L9 = X('Then'); W_TICK = X('Tick')
L10 = X('She', W_TICK); L11 = X('She', L10 + .1); W_MOVED = X('moved', L11); L12 = X('The', W_MOVED); W_THREE = X('Three')
L13 = X('Everybody', W_THREE); W_DAN = X('Dan'); HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1)
L14 = X('Tess', HU3); W_AND14 = X('And', L14); L15 = X('It', L14); W_TOOK = X('took', L15); HEL = X('What'); N2 = X('Bro.', HEL)
W_FIX = X('fix', N2); L17 = X('Noodle', W_FIX); W_RAN = X('ran', L17); W_BACKW = X('Backwards.', L17); L18 = X('Tick...', L17)
W_ONE18 = X('one', L18); L19 = X('Now', L18); W_EXCEPT = X('Except', L19); L20 = X('She', X('money.', L19)); L21 = X('She', L20 + .1)
W_EVEN = X('Even', L21); L22 = X('She', W_EVEN); W_GOLDEN = X('golden', L22); L23 = X('The', L22); W_YELLED = X('yelled', L23)
PAT = X('Patryk!'); L24 = X('Free'); W_POT = X('potato', L24); PAPA = X('Papa'); N3 = X('Bro.', PAPA); L26 = X('The', N3)
W_NOW26 = X('Now', L26); W_LATE26 = X('late.', W_NOW26); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)
def zee(o, M, s=0.3, col=None):
    col = col or C('#CFE4FF'); M = M @ S(s)
    box(o, M @ T(0, 0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ T(0, -0.5, 0), 0.5, 0.1, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
    box(o, M @ RZ(0.9), 0.62, 0.09, 0.06, col, 0.04, 0.3, emis=0.8, shadow=False)
def zzz(o, p, t, s=1.0, seed=0):
    for i in range(3):
        u = (t * 0.7 + i / 3.0 + seed * 0.13) % 1.0
        x = p[0] + 0.35 * s * math.sin(u * 6 + i) + 0.25 * s * u * 3; y = p[1] + 1.4 * s * u
        sc = 0.18 * s * (0.6 + u) * (1 - max(0, u - 0.85) / 0.15)
        zee(o, T(x, y, p[2]) @ RZ(0.2 * math.sin(u * 5)), max(sc, 0.001))
def lids(o, H, col=None):
    for q in (-1, 1):
        box(o, H @ T(q * 0.145, 0.035, 0.347), 0.095, 0.075, 0.006, col or SKIN, 0.005, 0.3, shadow=False)
        box(o, H @ T(q * 0.145, 0.01, 0.355), 0.08, 0.012, 0.004, INK, 0.004, 0.3, shadow=False)
def tape(o, H):
    for q in (-1, 1): box(o, H @ T(q * 0.15, 0.2, 0.352) @ RZ(q * 0.25), 0.11, 0.035, 0.008, TAPE, 0.005, 0.3, shadow=False)
def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, sleep=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': NEUTRAL if sleep else face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'baker': cyl(o, Hd @ T(0, 0.45, 0) @ S(0.3, 0.1, 0.3), C('#FFFFFF'), 0.3); sph(o, Hd @ T(0, 0.68, 0) @ S(0.38, 0.22, 0.38), C('#FFFFFF'), 0.3)
    if who == 'granny':                                  # wedding veil
        box(o, Hd @ T(0, 0.42, -0.05), 0.36, 0.05, 0.3, SNOW, 0.04, 0.3); box(o, Hd @ T(0, -0.2, -0.42), 0.44, 0.65, 0.03, C('#F4F4FF'), 0.02, 0.2, 0.15)
        for i in range(5): sph(o, Hd @ T(-0.24 + 0.12 * i, 0.47, 0.12) @ S(0.06), C('#FF9FC0'), 0.4)
    if who == 'tess':                                    # glasses + yellow hall-monitor sash
        for q in (-1, 1): ring(o, Hd @ T(q * 0.15, 0.03, 0.36), 0.1, INK, 0.014)
        box(o, M @ T(0, 1.37, 0.0) @ RZ(0.75), 0.07, 0.62, 0.3, YEL, 0.03, 0.4)
    if sleep: lids(o, Hd); zzz(o, pt(Hd, (0.3, 0.6, 0)), t, 1.0, 3)
    return Hd, M, P
def stopwatch(o, M, s=1.0, t=0.0):
    cyl(o, M @ RX(math.pi / 2) @ S(0.2 * s, 0.06 * s, 0.2 * s), GOLD, 0.95, 0.2); cyl(o, M @ T(0, 0, 0.065 * s) @ RX(math.pi / 2) @ S(0.16 * s, 0.01, 0.16 * s), SNOW, 0.4, 0.3)
    box(o, M @ T(0, 0.25 * s, 0), 0.04 * s, 0.05 * s, 0.04 * s, GOLD, 0.02, 0.9); box(o, M @ T(0, 0, 0.08 * s) @ RZ(-t * 6) @ T(0, 0.06 * s, 0), 0.01 * s, 0.07 * s, 0.005, RED, 0.005, 0.3, shadow=False)
def tess(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0, watch=True, sleep=False):
    P = {**idle(t, 2), 'face': face, 'aR': -1.5, 'eR': 1.2, 'sR': 0.1, **(pose or {})}
    Hd, M, P = body(o, 'tess', x, z, t, face, P, yaw, y, sleep)
    if watch: stopwatch(o, hand_mat(M, 'tess', P, 1) @ T(0, -0.08, 0.12), 1.0, t)
    return Hd, M, P
def ballp(o, p, s=0.27, fire=0.0, t=0.0):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1); sph(o, T(p[0] + 0.12 * math.sin(i * 2.3), p[1] + s * 0.6 + 0.7 * u * s * 3, p[2] - 0.2 * u) @ S(s * 0.7 * (1 - u) * fire + 0.01), FIRE[i % 3], 0.2, 2.4, shadow=False)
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
def dog(o, M, t, col=BROWN, face=HAM, cash=False):
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.15, 0.3, sz * 0.3) @ T(0, -0.12, 0), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45); box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face)
    box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3); sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1): box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226'), 0.04, 0.3)
    box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
    if cash: dollar(o, H @ T(0, -0.12, 0.32) @ RX(-1.2), 1.1)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- props
def dollar(o, M, s=1.0):
    box(o, M, 0.3 * s, 0.14 * s, 0.006, CASH, 0.005, 0.3); box(o, M @ T(0, 0, 0.007), 0.24 * s, 0.1 * s, 0.002, CASHD, 0.002, 0.3, shadow=False)
    cyl(o, M @ T(0, 0, 0.01) @ RX(math.pi / 2) @ S(0.07 * s, 0.003, 0.07 * s), CASH, 0.3)
def cash_fly(o, p, t, t0, targets, dur=0.7, s=1.0):
    """dollars fly from p to every target point (arc)"""
    d = t - t0
    if d < 0: return
    for i, q in enumerate(targets):
        u = cl((d - 0.02 * i) / dur)
        if u <= 0: continue
        if u >= 1: dollar(o, T(q[0], q[1], q[2]) @ RZ(0.3 * math.sin(i)), s); continue
        x = p[0] + (q[0] - p[0]) * u; z = p[2] + (q[2] - p[2]) * u; y = p[1] + (q[1] - p[1]) * u + 1.6 * math.sin(math.pi * u)
        dollar(o, T(x, y, z) @ RZ(u * 9 + i) @ RX(u * 4), s)
def cash_rain(o, t, n=60, x=(-5, 5), z=(-9, 4), top=7.0, speed=1.4, seed=3, s=1.0):
    r = random.Random(seed)
    for i in range(n):
        fx = r.uniform(*x); fz = r.uniform(*z); ph = r.random(); h = top * ((ph - t * speed / top) % 1.0)
        dollar(o, T(fx + 0.3 * math.sin(t * 2 + i), h + 0.1, fz) @ RZ(math.sin(t * 3 + i) * 0.8) @ RY(i) @ RX(0.6 * math.sin(t * 4 + i)), s)
def cash_pile(o, p, h=1.0, s=1.0, seed=4):
    cone(o, T(*p) @ S(1.6 * s, 1.2 * s * h, 1.6 * s), CASH, 0.3)
    r = random.Random(seed)
    for i in range(int(26 * h)):
        a = r.uniform(0, 6.28); rr = r.uniform(0.2, 1.4) * s
        dollar(o, T(p[0] + math.cos(a) * rr, p[1] + 0.06 + (1 - rr / (1.6 * s)) * 1.2 * s * h, p[2] + math.sin(a) * rr) @ RX(-1.3 + r.uniform(-0.3, 0.3)) @ RZ(a), s)
def bell(o, M, t, ring=0.0):
    R = M @ RZ(0.4 * ring * math.sin(t * 40))
    cone(o, R @ S(0.12, 0.16, 0.12), GOLD, 0.95); sph(o, R @ T(0, -0.02, 0) @ S(0.04), C('#8B6A1A'), 0.6)
def dingfx(o, p, t, t0, s=1.0): rayburst(o, p, t, t0, YEL, s, 0.35)
def wheel(o, M, t, spin=0.0):
    """Noodle's hamster wheel (in the clock)"""
    R = M @ RZ(spin)
    for i in range(20):
        a = i * math.pi / 10; box(o, R @ T(0.7 * math.cos(a), 0.7 * math.sin(a), 0) @ RZ(a), 0.035, 0.13, 0.25, STEEL, 0.03, 0.9)
    for i in range(6): box(o, R @ RZ(i * math.pi / 3), 0.68, 0.02, 0.02, STEEL, 0.01, 0.9, shadow=False)
    box(o, M @ T(0, -0.85, 0), 0.08, 0.15, 0.3, STEEL, 0.03, 0.9)
def gear(o, M, r=0.6, spin=0.0, col=GOLD):
    R = M @ RZ(spin); cyl(o, R @ RX(math.pi / 2) @ S(r, 0.06, r), col, 0.9)
    for i in range(10): box(o, R @ RZ(i * math.pi / 5) @ T(0, r + 0.08, 0), 0.08, 0.1, 0.06, col, 0.02, 0.9)

# ---------- the school: brick wings + the clock tower with a face, at z = TZ facing +z, on the snowy main street
TZ = -12.0
def tower(o, t, h=7.9, mood=0, x=0.0, y=0.0, z=TZ, tilt=0.0, rotor=0.0, sweat=False, open_=False):
    """h = clock time in hours (hands); mood 0 calm, 1 shocked, 2 dizzy; rotor > 0: the hands spin flat on the roof like a helicopter"""
    M = T(x, y, z) @ RZ(tilt)
    box(o, M @ T(0, 2.4, 0), 2.6, 2.4, 2.4, CREAM, 0.06, 0.2)
    box(o, M @ T(0, 1.3, 2.42), 0.8, 1.3, 0.05, C('#8B4A2B'), 0.04, 0.4); box(o, M @ T(0, 2.75, 2.44), 1.0, 0.12, 0.05, YEL, 0.03, 0.4)
    box(o, M @ T(0, 8.0, 0), 1.9, 3.2, 1.9, C('#F7EBD2'), 0.06, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 1.95, 8.0, 1.95), 0.12, 3.2, 0.12, C('#C0392B'), 0.03, 0.3)
    cone(o, M @ T(0, 12.6, 0) @ S(2.7, 2.6, 2.7), C('#C0392B'), 0.3); box(o, M @ T(0, 11.3, 0), 2.1, 0.12, 2.1, SNOW, 0.08, 0.2)
    bell(o, M @ T(0, 11.0, 2.0), t, 1.0)
    D = M @ T(0, 7.6, 1.92)
    cyl(o, D @ RX(math.pi / 2) @ S(1.45, 0.06, 1.45), C('#FFFFFF'), 0.4, 0.55); cyl(o, D @ T(0, 0, -0.02) @ RX(math.pi / 2) @ S(1.6, 0.05, 1.6), GOLD, 0.9)
    if open_:                                        # the dial swung open: gears + Noodle's wheel inside
        box(o, D @ T(0, 0, 0.05), 1.3, 1.3, 0.02, C('#3A2A1E'), 0.02, 0.2, shadow=False)
    for k in range(12): a = k * math.pi / 6; box(o, D @ T(1.25 * math.sin(a), 1.25 * math.cos(a), 0.07) @ RZ(-a), 0.04, 0.12 if k % 3 else 0.2, 0.01, INK, 0.01, 0.2, shadow=False)
    if rotor <= 0 and not open_:
        ah = (h % 12) / 12 * 2 * math.pi; am = (h % 1) * 2 * math.pi
        box(o, D @ T(0, 0, 0.09) @ RZ(-ah) @ T(0, 0.38, 0), 0.07, 0.42, 0.012, INK, 0.02, 0.3, shadow=False)
        box(o, D @ T(0, 0, 0.11) @ RZ(-am) @ T(0, 0.55, 0), 0.045, 0.62, 0.012, INK, 0.02, 0.3, shadow=False)
    sph(o, D @ T(0, 0, 0.12) @ S(0.1, 0.1, 0.03), GOLD, 0.9)
    if rotor > 0:                                    # the clock hands as rotor blades
        Rr = M @ T(0, 15.4, 0) @ RY(t * 25 * rotor); cyl(o, Rr @ S(0.15, 0.3, 0.15), INK, 0.4)
        for q in range(2): box(o, Rr @ RY(q * math.pi / 2) @ T(0, 0.3, 0), 4.5, 0.05, 0.2, INK, 0.03, 0.3)
    for q in (-1, 1):                                # eyes
        E = M @ T(q * 0.8, 10.0, 1.93)
        if mood == 2:
            ring(o, E @ T(0, 0, 0.04), 0.28, INK, 0.03); ring(o, E @ T(0, 0, 0.05), 0.13, INK, 0.03)
            box(o, E, 0.38, 0.4, 0.03, C('#FFFFFF'), 0.15, 0.3)
        else:
            box(o, E, 0.38, 0.4 + 0.08 * (mood == 1), 0.03, C('#FFFFFF'), 0.15, 0.3); sph(o, E @ T(0, -0.05, 0.05) @ S(0.17 * (0.7 if mood else 1), 0.2 * (0.7 if mood else 1), 0.03), INK, 0.5)
    mo = 0.12 + (0.3 if mood else 0.0)
    box(o, M @ T(0, 5.55, 1.94), 0.6 if not mood else 0.4, mo, 0.03, C('#3A1E1E'), 0.08, 0.3)
    if sweat:
        for i in range(3): sph(o, M @ T(1.5 - 0.3 * i, 10.6 - ((t * 1.5 + i / 3) % 1) * 1.5, 1.98) @ S(0.1, 0.16, 0.05), C('#8FD0FF'), 0.8)
    return D
def dial(t, h, x=0.0, y=0.0, z=TZ, tilt=0.0): return T(x, y, z) @ RZ(tilt) @ T(0, 7.6, 1.92)
def school(o, t, tw=None, wings=True):
    bright_town(o, depth=2, near=2)
    for s in (-1, 1):
        for k in range(-2, 3): sph(o, T(s * 5.0, 0, k * 5.6 + 1.0) @ S(1.1, 0.45, 0.9), SNOW, 0.2)
    if wings:
        for s in (-1, 1):
            W = T(s * 4.4, 0, TZ - 0.4)
            box(o, W @ T(0, 2.2, 0), 1.8, 2.2, 1.6, BRICK, 0.03, 0.2, checker=0.4)
            box(o, W @ T(0, 4.5, 0), 1.95, 0.12, 1.7, SNOW, 0.05, 0.2)
            for y in (1.4, 3.2):
                for xx in (-0.9, 0.9): box(o, W @ T(xx, y, 1.62), 0.42, 0.5, 0.04, C('#9FD8FF'), 0.03, 0.8, 0.25, shadow=False)
    tower(o, t, **(tw or {}))
def spots(n=30, seed=2, x0=-4.0, x1=4.0, z0=3.0, z1=-8.0, keep=None):
    r = random.Random(seed); out = []
    while len(out) < n:
        p = (r.uniform(x0, x1), r.uniform(z1, z0))
        if keep is None or keep(*p): out.append(p)
    return out
def towncrowd(o, t, n=30, seed=1, fn=None, face=VSHOCK, keep=None, z0=1.0, z1=-8.5, taped=False, x0=-4.0, x1=4.0, **kw):
    sp = spots(n, seed, x0=x0, x1=x1, z0=z0, z1=z1, keep=keep)
    for i, (x, z) in enumerate(sp):
        d = dict(face=face, yaw=kw.get('yaw', 0.0) + 0.15 * math.sin(i * 1.7), **{k: v for k, v in kw.items() if k != 'yaw'})
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed * 50, t, **d)
        if taped: tape(o, mhead(x, z, i + seed * 50, d['yaw'], d.get('jump', 0), d.get('nod', 0), d.get('lean', 0), d.get('tilt', 0), d.get('y', 0)))
    return sp
def heads_of(sp, seed, h=2.4): return [(x, h, z) for x, z in sp]
def run(t, sp=11.0, amp=0.9): return dict(walk(t, sp, amp), lean=0.25)

# ================= shots
GATE = lambda x, z: not (abs(x) < 1.8 and z > -0.8)
def s01(t):   # FRAME 1: Milo's big face at the school gate, the whole town waiting; 0.3 s: the kid next to him skids in LATE, DING, cash bursts out
    o = []; school(o, t, dict(h=8.0 + 0.002 * t)); hit = t > FIRST_HIT
    sp = towncrowd(o, t, 30, 1, fn=lambda i, x, z: dict(face=GRIN if hit else [SIDEEYE, VSHOCK, HAPPY][i % 3], arms=0.8 if hit and i % 2 else 0.0), keep=GATE)
    kx = 1.35 + 1.4 * (1 - eout(k_(t, -0.1, FIRST_HIT))); kz = 2.4
    mini(o, kx, kz, 7, t, face=CRY if hit else WINCE, yaw=-0.3, lean=0.25 * (not hit), arms=0.6 if hit else 0.0)
    cash_fly(o, (kx, 1.6, kz), t, FIRST_HIT, [(x, 2.6 + 0.2 * (i % 3), z) for i, (x, z) in enumerate(sp[:14])], 0.6)
    milo(o, -0.05, 3.3, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.35, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, (kx, 3.0, kz + 0.2), t, FIRST_HIT, 1.2)
    return o, cam((0.45, 2.35, 7.6), (0.45, 2.6, 0.0), (0.45, 2.3, 7.2), (0.45, 2.6, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), MORN, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...you pay everybody one dollar: close on the late kid, dollars stream out of his pockets into grinning hands
    o = []; school(o, t, dict(h=8.02)); sp = towncrowd(o, t, 22, 3, z0=-0.5, fn=lambda i, x, z: dict(face=GRIN, arms=0.7))
    mini(o, 0.0, 1.8, 7, t, face=CRY, arms=0.5)
    for k in range(3): cash_fly(o, (0.0, 1.5, 2.0), t, W_PAY - .1 + 0.3 * k, [(x, 2.6, z) for x, z in sp[k * 6:(k + 1) * 6]], 0.6)
    return o, close((0.0, 1.8), 5.0, 4.4, k_(t, W_PAY - .2, L2), t, h=2.0), MORN, {}
def s03(t):   # one second late?: extreme close on the clock dial, the second hand ticks past, DING
    o = []; school(o, t, dict(h=8.0 + 0.017 * k_(t, L2, L2 + .3), mood=1)); D = dial(t, 8)
    towncrowd(o, t, 16, 41, z0=TZ + 9.0, z1=TZ + 4.0, face=VSHOCK, nod=-0.4)
    box(o, D @ T(0, 0, 0.13) @ RZ(-(t - L2) * 3.0) @ T(0, 0.6, 0), 0.02, 0.68, 0.01, RED, 0.01, 0.3, shadow=False)
    dingfx(o, pt(D, (0, 0, 0.3)), t, X('late?', L2), 2.0)
    return o, cam((0.3, 4.2, TZ + 13.5), (0, 6.6, TZ + 1.9), (0.2, 4.6, TZ + 12.0), (0, 6.8, TZ + 1.9), k_(t, L2, W_DOL2), fov=50, t=t, shake=0.03 * pulse(t, X('late?', L2), .3)), MORN, {}
def s04(t):   # one dollar each: overhead, a fan of dollars flies from the kid to every single person
    o = []; school(o, t, dict(h=8.03)); sp = towncrowd(o, t, 34, 5, z0=2.0, fn=lambda i, x, z: dict(face=GRIN, arms=0.6), keep=lambda x, z: (x * x + (z + 2) ** 2) > 2)
    mini(o, 0.0, -2.0, 7, t, face=CRY, arms=1.0)
    cash_fly(o, (0.0, 1.6, -2.0), t, W_DOL2 - .1, heads_of(sp, 5, 2.7), 0.55)
    return o, cam((0.5, 11.0, 6.0), (0, 0.5, -2.5), (0.4, 10.0, 5.0), (0, 0.5, -2.5), k_(t, W_DOL2, L3), fov=52, t=t), MORN, {}
def s05(t):   # Grandma was late to her wedding: Grandma in a wedding veil runs down the street, the groom waits at the church... with a clock
    o = []; bright_town(o, depth=3, near=1); z = -1.0 + 2.0 * k_(t, L3 - .1, W_SHES)
    body(o, 'granny', 0.0, z, t, VSHOCK, run(t, 9, 0.7), yaw=0.0)
    for i in range(4): mini(o, -1.6 + 1.05 * i, -4.5, 70 + i, t, face=SIDEEYE, yaw=0.0, arms=0.6 * (i % 2))
    return o, cam((0.6, 2.2, z + 4.4), (0, 1.9, z - 0.5), (0.5, 2.2, z + 4.0), (0, 1.9, z - 0.5), k_(t, L3, W_SHES), fov=48, t=t), MORN, {}
def s06(t):   # she's still paying: old Grandma in her veil hands a dollar to a queue that goes down the whole street
    o = []; bright_town(o, depth=3, near=1); Hd, M, P = body(o, 'granny', -1.0, 1.0, t, SAD, dict(aR=-1.5, eR=0.3, sR=-0.2), yaw=0.6)
    for i in range(10): mini(o, 0.6 + 0.25 * (i % 2), 0.6 - 1.3 * i, 80 + i, t, face=GRIN, yaw=-0.3, arms=0.5 if i == 0 else 0.0)
    u = ((t - W_SHES) * 2.2) % 1; dollar(o, T(-0.4 + 0.9 * u, 1.8 + 0.3 * math.sin(math.pi * u), 0.9) @ RZ(u * 3), 1.2)
    return o, cam((-0.5, 2.3, 6.0), (0.0, 1.7, -2.0), (-0.4, 2.2, 5.4), (0.0, 1.7, -2.0), k_(t, W_SHES, L4), fov=50, t=t), MORN, {}
def oven(o, M, door=0.0):
    sph(o, M @ T(0, 1.4, 0) @ S(1.6, 1.4, 1.2), C('#B5523B'), 0.2); box(o, M @ T(0, 0.3, 0), 1.7, 0.3, 1.2, C('#7E3426'), 0.05, 0.2)
    box(o, M @ T(0, 1.2, 1.1), 0.7, 0.55, 0.05, C('#2A140C'), 0.03, 0.2); box(o, M @ T(0, 0.95, 1.12), 0.6, 0.2, 0.04, C('#FF8A1E'), 0.02, 0.4, 1.6, shadow=False)
def s07(t):   # the baker sleeps in his oven: the baker asleep with his head poking out of a brick oven, zzz
    o = []; bright_town(o, depth=3, near=1); oven(o, T(0, 0, -0.5))
    body(o, 'baker', 0.0, 0.2, t, NEUTRAL, dict(nod=0.25, lean=0.1), y=-1.1, sleep=True)
    return o, close((0.0, 0.2), 4.6, 4.0, k_(t, L4, W_SO4), t, h=1.2), MORN, {}
def s08(t):   # ...so he's never late: the oven is AT the school door, he pops out first in line, STAR
    o = []; school(o, t, dict(h=6.0)); oven(o, T(-1.4, 0, TZ + 3.6) @ S(0.7)); up = back(k_(t, W_SO4 - .05, W_SO4 + .35))
    body(o, 'baker', 0.0, TZ + 3.6, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), y=-1.2 + 1.2 * up)
    return o, cam((0.3, 2.4, TZ + 8.4), (-0.3, 2.0, TZ + 3.4), (0.2, 2.4, TZ + 7.8), (-0.3, 2.0, TZ + 3.4), k_(t, W_SO4, L5), fov=48, t=t), MORN, {}
def s09(t):   # the mailman was late once: the mailman runs to the school door, DING above him
    o = []; school(o, t, dict(h=8.02)); Hd, M, P = body(o, 'mail', 0.3, TZ + 7.5, t, VSHOCK, run(t, 10, 0.7), yaw=math.pi)
    dingfx(o, (0.3, 3.4, TZ + 7.3), t, X('once.', L5), 1.2)
    return o, cam((1.3, 2.3, TZ + 3.3), (0.3, 1.9, TZ + 7.5), (1.2, 2.3, TZ + 3.6), (0.3, 1.9, TZ + 7.5), k_(t, L5, W_NOW5), fov=50, t=t), MORN, {}
def s10(t):   # now he mails everybody money: the mailman stuffs dollars into envelopes, envelopes fly into every mailbox
    o = []; bright_town(o, depth=3, near=1); Hd, M, P = body(o, 'mail', 0.0, 0.0, t, CRY, dict(aR=-1.4 - 0.3 * math.sin(t * 12), eR=0.8, aL=-1.0, eL=1.0))
    box(o, M @ T(0.55, 0.95, 0.15), 0.3, 0.32, 0.18, C('#8B5A2B'), 0.05, 0.3)
    for i in range(6):
        u = ((t * 1.6 + i / 6) % 1); x = 0.3 + (i - 2.5) * 1.4 * u; y = 2.0 + 2.0 * math.sin(math.pi * u)
        box(o, T(x, y, -0.5 - 3 * u) @ RZ(u * 6), 0.22, 0.14, 0.01, PAPER, 0.01, 0.2); dollar(o, T(x, y + 0.1, -0.48 - 3 * u) @ RZ(u * 6), 0.6)
    return o, close((0.0, 0), 5.0, 4.4, k_(t, W_NOW5, L6), t, h=2.0), MORN, {}
def s11(t):   # nobody sleeps: close on tired faces with eyes taped wide open
    o = []; school(o, t, dict(h=5.0)); towncrowd(o, t, 16, 7, z0=2.5, z1=-3.0, face=VSHOCK, taped=True, fn=lambda i, x, z: dict(nod=0.15 * math.sin(t * 2 + i)))
    return o, cam((0.2, 2.3, 6.5), (0.0, 2.2, 0.0), (0.2, 2.25, 5.8), (0.0, 2.2, 0.0), k_(t, L6, W_THE6), fov=46, t=t), MORN, {}
def s12(t):   # the whole town waits at the school door: wide, a giant crowd pressed against the door, the clock says five
    o = []; school(o, t, dict(h=5.0)); towncrowd(o, t, 50, 9, x0=-4.5, x1=4.5, z0=-2.0, z1=TZ + 3.0, face=SIDEEYE, taped=True) if False else None
    sp = spots(48, 9, x0=-4.5, x1=4.5, z0=-1.0, z1=TZ + 3.0)
    for i, (x, z) in enumerate(sp): mini(o, x, z, 900 + i, t, face=[SIDEEYE, WINCE, VSHOCK][i % 3], yaw=math.pi + 0.2 * math.sin(i))
    return o, cam((0.6, 6.0, 6.0), (0, 3.0, TZ + 1.0), (0.5, 5.6, 5.0), (0, 3.2, TZ + 1.0), k_(t, W_THE6, L7), fov=52, t=t), MORN, {}
def s13(t):   # but me? I'm a player: low angle, Milo leans on a lamp post, arm behind his head
    o = []; bright_town(o, depth=3, near=1); box(o, T(-0.85, 2.0, -0.2), 0.08, 2.0, 0.08, C('#3A3A48'), 0.04, 0.4)
    milo(o, 0.0, 0.0, t, SMUG, dict(aL=-2.6, eL=2.0, sL=0.5, aR=-0.9, eR=1.2, roll=0.08), yaw=-0.15, nood=HAM)
    return o, cam((0.4, 0.9, 4.2), (0.0, 2.0, 0), (0.3, 1.0, 3.7), (0.0, 2.05, 0), k_(t, L7, W_FASH), fov=50, t=t), MORN, {}
def s14(t):   # fashionably on time: Milo strolls up to the door in slow motion, finger guns, DING exactly at eight
    o = []; school(o, t, dict(h=8.0 * k_(t, W_FASH, X('time.', W_FASH)) + 7.9 * (1 - k_(t, W_FASH, X('time.', W_FASH)))))
    towncrowd(o, t, 20, 11, z0=-2.0, z1=TZ + 3.0, face=SIDEEYE, fn=lambda i, x, z: dict(yaw=0.2 * math.sin(i)), keep=lambda x, z: abs(x) > 1.5)
    z = 2.0 - 2.5 * k_(t, W_FASH - .1, N1); milo(o, 0.0, z, t, SMUG, {**walk(t, 3.5, 0.3), 'aR': -1.6, 'eR': 0.2, 'sR': 0.2}, yaw=0.15, nood=GRIN)
    dingfx(o, (0, 3.4, z), t, X('time.', W_FASH), 1.5)
    return o, cam((0.6, 2.0, z + 5.0), (0, 2.0, z), (0.5, 2.0, z + 4.4), (0, 2.0, z), k_(t, W_FASH, N1), fov=48, t=t), MORN, {}
def s15(t):   # Noodle: "Bro."
    o = []; bright_town(o, depth=2, near=1); return ncu(o, t, N1, N1 + .4, MORN, flat=True)
def s16(t):   # ...your alarm is me: Milo asleep in bed, Noodle on his head bangs a tiny bell, Milo bolts awake
    o = []; set_bedroom(o); B = T(0, 0, 0)
    box(o, B @ T(0, 0.45, 0), 1.0, 0.25, 1.8, C('#3B7BE2'), 0.1, 0.3); box(o, B @ T(0, 0.75, -1.4), 0.7, 0.12, 0.35, SNOW, 0.1, 0.2)
    up = k_(t, X('me.', W_ALARM) - .1, X('me.', W_ALARM) + .2)
    Hd, M, P = milo(o, 0.0, -1.0 + 0.3 * up, t, NEUTRAL if up < .5 else VSHOCK, dict(lL=-1.5, lR=-1.5, kL=0.0, kR=0.0), nood=None, y=0.5)
    if up < .5: lids(o, Hd)
    nm = Hd @ T(0, 0.38, 0) @ S(0.55); noodle(o, nm, {'face': HAMSHOUT if talking(t, W_ALARM, X('me.', W_ALARM) + .3) else HAM, 'arms': 1.2}, t=t)
    bell(o, nm @ T(0.45, 0.9, 0.2) @ S(1.6), t, 1.0); dingfx(o, pt(nm, (0.5, 1.2, 0.3)), t, X('me.', W_ALARM), 0.9)
    return o, cam((0.6, 3.2, 2.8), (0, 1.8, -1.0), (0.5, 3.0, 2.4), (0, 1.8, -1.0), k_(t, W_ALARM, L9), fov=50, t=t, shake=0.03 * abs(math.sin(t * 30))), dict(ENV_ROOM), {}
def s17(t):   # then the new hall monitor showed up: low angle, Tess marches in, sash, golden stopwatch, flash
    o = []; school(o, t, dict(h=7.5)); z = 0.5 + 1.0 * k_(t, L9, W_TICK)
    towncrowd(o, t, 14, 13, z0=-1.5, z1=-6.0, face=VSHOCK, keep=lambda x, z: abs(x) > 1.4)
    tess(o, 0.0, z, t, SMUG, {**walk(t, 6, 0.35), 'aR': -1.5, 'eR': 1.2})
    return o, cam((0.3, 0.7, z + 4.2), (0.0, 2.2, z), (0.2, 0.8, z + 3.8), (0.0, 2.3, z), k_(t, L9, W_TICK), fov=52, t=t), MORN, {'flash': .06 * pulse(t, L9, .1)}
def s18(t):   # Tick Tock Tess: close, she holds up the golden stopwatch, click
    o = []; school(o, t, dict(h=7.5)); Hd, M, P = tess(o, 0.0, 0.0, t, SIDEEYE if t < X('Tess.', W_TICK) else SMUG, dict(aR=-2.2, eR=1.6, sR=0.3))
    rayburst(o, pt(hand_mat(M, 'tess', P, 1), (0, 0, 0.2)), t, X('Tess.', W_TICK), GOLD, 0.7, 0.3)
    return o, close((0.0, 0), 3.9, 3.4, k_(t, W_TICK, L10), t, h=2.05), MORN, {}
def s19(t):   # she loves money: Tess hugs a fat stack of dollars, STAR eyes, dollars rain on her
    o = []; school(o, t, dict(h=7.5)); Hd, M, P = tess(o, 0.0, 0.0, t, STAR, dict(aL=-1.2, eL=1.6, aR=-1.2, eR=1.6, sL=-0.2, sR=-0.2), watch=False)
    for i in range(12): dollar(o, T(0.0, 1.35 + 0.025 * i, 0.4) @ RX(-0.2), 1.0)
    cash_rain(o, t, 30, (-1.5, 1.5), (-0.5, 1.5), 4.0, 1.2, 5, 1.0)
    return o, close((0.0, 0), 4.3, 3.8, k_(t, L10, L11), t, h=1.95), MORN, {}
def s20(t):   # she sneaked up the tower: Tess tiptoes along the ledge under the giant clock
    o = []; school(o, t, dict(h=7.5)); u = k_(t, L11 - .1, W_MOVED)
    tess(o, -1.5 + 1.0 * u, TZ + 2.3, t, SIDEEYE, {**walk(t, 3, 0.25), 'lean': 0.2}, y=4.8, yaw=0.5)
    box(o, T(0, 4.8, TZ + 2.4), 2.0, 0.08, 0.35, CREAM, 0.03, 0.2)
    return o, cam((2.2, 4.5, TZ + 9.0), (-0.3, 6.6, TZ + 2.0), (2.0, 4.6, TZ + 8.4), (-0.3, 6.6, TZ + 2.0), k_(t, L11, W_MOVED), fov=50, t=t), MORN, {}
def s21(t):   # ...and moved the clock one hour forward: close, Tess shoves the big hand round, the hour hand jumps 8 -> 9
    o = []; u = k_(t, W_MOVED, X('forward.', W_MOVED) + .1); school(o, t, dict(h=7.9 + 1.0 * u), wings=False)
    Hd, M, P = tess(o, 0.9, TZ + 2.6, t, GRIN, dict(aL=-2.6, eL=0.3, sL=0.6, lean=0.1), y=4.8, yaw=-0.3)
    box(o, T(0, 4.8, TZ + 2.4), 2.0, 0.08, 0.35, CREAM, 0.03, 0.2)
    return o, cam((0.8, 6.6, TZ + 7.5), (0.2, 7.0, TZ + 2.0), (0.7, 6.8, TZ + 6.8), (0.2, 7.1, TZ + 2.0), k_(t, W_MOVED, L12), fov=48, t=t), MORN, {}
def s22(t):   # the whole town was late!: the crowd at the gate, DING, every pocket bursts, dollars fly to the tower
    o = []; school(o, t, dict(h=8.9)); sp = towncrowd(o, t, 36, 15, z0=2.5, z1=-6.0, fn=lambda i, x, z: dict(face=CRY if t > X('late!', L12) else VSHOCK, arms=0.8))
    tess(o, 0.0, TZ + 2.6, t, STAR, dict(aL=-2.6, sL=0.4), y=4.8)
    box(o, T(0, 4.8, TZ + 2.4), 2.0, 0.08, 0.35, CREAM, 0.03, 0.2)
    for i, (x, z) in enumerate(sp[:12]): cash_fly(o, (x, 2.2, z), t, X('late!', L12) + 0.05 * i, [(0.0, 6.4, TZ + 2.7)], 0.7)
    dingfx(o, (0, 11.0, TZ + 2.2), t, X('late!', L12), 2.5)
    return o, cam((0.5, 3.0, 9.0), (0, 3.6, -3.0), (0.4, 3.2, 8.2), (0, 3.8, -3.0), k_(t, L12, W_THREE), fov=54, t=t, shake=0.04 * pulse(t, X('late!', L12), .3)), MORN, {'flash': .1 * pulse(t, X('late!', L12), .1)}
def s23(t):   # three hundred dollars for Tess: Tess on a mountain of dollars, arms up, cash rain
    o = []; school(o, t, dict(h=8.9)); h = 0.4 + 0.6 * k_(t, W_THREE - .1, L13 - .3)
    cash_pile(o, (0, 0, 0), h, 1.3); tess(o, 0.0, 0.0, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), y=1.5 * h * 1.0)
    cash_rain(o, t, 40, (-3, 3), (-2, 2), 6.0, 1.4, 8)
    return o, cam((0.4, 1.4, 6.5), (0, 2.8, 0), (0.3, 1.5, 5.9), (0, 2.9, 0), k_(t, W_THREE, L13), fov=52, t=t), MORN, {}
def s24(t):   # everybody ran: the whole town sprints down the street towards the school
    o = []; school(o, t, dict(h=8.95)); sh = (t * 3.0) % 1.4
    sp = spots(34, 17, z0=4.0, z1=-6.0)
    for i, (x, z) in enumerate(sp): mini(o, x, z - 2.5 * (t - L13), 1700 + i, t, face=[VSHOCK, CRY, YELL][i % 3], yaw=math.pi, lean=0.3, jump=0.15 * abs(math.sin(t * 10 + i)))
    return o, cam((0.5, 3.5, 9.0 - 2.5 * (t - L13)), (0, 1.5, -2.0 - 2.5 * (t - L13)), None, None, 0, fov=52, t=t), MORN, {}
def s25(t):   # ...and Dan dribbled so fast his ball caught fire: Dan sprints, dribbling, the ball bursts into flames
    o = []; bright_town(o, depth=3, near=1); per = 0.3; z = 1.0 - 3.0 * (t - W_DAN)
    body(o, 'dan', 0.0, z, t, GRIN, {**run(t, 12, 0.8), 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per)}, yaw=0.0)
    ballp(o, (0.75, drib(t, per), z + 0.45), 0.27, k_(t, X('caught', W_DAN) - .3, X('fire.', W_DAN)), t)
    return o, cam((1.6, 1.6, z + 4.6), (0.3, 1.4, z), (1.5, 1.6, z + 4.2), (0.3, 1.4, z), k_(t, W_DAN, HU), fov=50, t=t), MORN, {}
def huss_street(o, t, per=0.45, h=8.95):
    school(o, t, dict(h=h))
    sp = spots(30, 19, z0=3.0, z1=-7.0, keep=lambda x, z: abs(x) > 1.2 or z < -1.5)
    for i, (x, z) in enumerate(sp):
        mini(o, x, z, 1900 + i, t, face=GRIN if i % 2 else STAR, arms=0.4, jump=0.25 * abs(math.sin(t * math.pi / per + i)))
        if i % 3 == 0: ballp(o, (x + 0.55, drib(t + 0.05 * i, per), z + 0.3), 0.22, 1.0, t)
def s26(t):   # HUSS 1: low angle, Dan dribbles the flaming ball on the beat
    o = []; per = 0.45; huss_street(o, t, per)
    body(o, 'dan', 0, 0.8, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.75, drib(t, per), 1.25), 0.27, 1.0, t)
    return o, cam((-0.6, 0.6, 5.0), (0.1, 2.2, 0.8), (0.5, 0.7, 4.5), (0.1, 2.3, 0.8), k_(t, HU, HU2), fov=52, t=t), MORN, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s27(t):   # HUSS 2: overhead, the whole street dribbles flaming balls
    o = []; huss_street(o, t)
    body(o, 'dan', 0, 0.8, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / 0.45)}); ballp(o, (0.75, drib(t), 1.25), 0.27, 1.0, t)
    return o, cam((2.5, 10.0, 8.0), (0, 1.0, -2.5), (2.2, 9.4, 7.0), (0, 1.0, -2.5), k_(t, HU2, HU3), fov=54, t=t), MORN, {}
def s28(t):   # HUSS 3: Milo dribbles too, smooth, Noodle bounces on his shoulder
    o = []; huss_street(o, t); per = 0.45
    milo(o, 0, 1.6, t, STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.05 * abs(math.sin(t * math.pi / per))}, nood=HAMSHOUT, narms=1.0)
    ballp(o, (0.75, drib(t, per), 2.05), 0.27, 1.0, t)
    return o, close((0, 1.6), 5.4, 4.8, k_(t, HU3, L14), t, h=2.1), MORN, {}
def ledge(o): box(o, T(0, 4.8, TZ + 2.4), 2.0, 0.08, 0.35, CREAM, 0.03, 0.2)
def s29(t):   # Tess moved the clock again: close, Tess cranks the hands, they whirl
    o = []; u = k_(t, L14, W_AND14); school(o, t, dict(h=9.0 + 3.0 * u, mood=1), wings=False); ledge(o)
    tess(o, 0.9, TZ + 2.6, t, GRIN, dict(aL=-2.6 + 0.3 * math.sin(t * 14), eL=0.3, sL=0.6), y=4.8, yaw=-0.3)
    return o, cam((0.8, 6.6, TZ + 7.5), (0.2, 7.0, TZ + 2.0), (0.7, 6.8, TZ + 6.8), (0.2, 7.1, TZ + 2.0), k_(t, L14, W_AND14), fov=48, t=t), MORN, {}
def s30(t):   # ...and again: wider, the hands spin faster, the crowd below screams, dollars fly up
    o = []; school(o, t, dict(h=12 + 20 * (t - W_AND14), mood=1)); ledge(o)
    sp = towncrowd(o, t, 26, 21, z0=2.0, z1=-6.0, face=CRY, arms=1.0)
    tess(o, 0.9, TZ + 2.6, t, STAR, dict(aL=-2.6, sL=0.6), y=4.8, yaw=-0.3)
    for i, (x, z) in enumerate(sp[:10]): cash_fly(o, (x, 2.2, z), t, W_AND14 + 0.04 * i, [(0.9, 6.4, TZ + 2.8)], 0.6)
    return o, cam((0.5, 3.2, 8.0), (0, 5.0, -3.0), (0.4, 3.4, 7.4), (0, 5.2, -3.0), k_(t, W_AND14, L15), fov=54, t=t), MORN, {}
def s31(t):   # it spun so fast: extreme close, the hands are a blur, the tower's eyes spin, it shakes
    o = []; school(o, t, dict(h=40 * t, mood=2, sweat=True), wings=False)
    for k in range(4): box(o, dial(t, 0) @ T(0, 0, 0.12) @ RZ(-t * 30 - k * 0.4) @ T(0, 0.5, 0), 0.05, 0.6, 0.01, INK, 0.02, 0.3, 0.0, shadow=False)
    return o, cam((0.3, 8.0, TZ + 8.5), (0, 8.6, TZ + 1.9), (0.2, 8.2, TZ + 7.8), (0, 8.7, TZ + 1.9), k_(t, L15, W_TOOK), fov=50, t=t, shake=0.06 * abs(math.sin(t * 25))), MORN, {}
def s32(t):   # ...the tower took off like a helicopter: the hands whirl on the roof, the tower lifts out of the school and flies over town
    o = []; u = k_(t, W_TOOK - .1, HEL - .1); y = 14.0 * eout(u)
    bright_town(o, depth=2, near=2)
    for s in (-1, 1):
        W = T(s * 4.4, 0, TZ - 0.4); box(o, W @ T(0, 2.2, 0), 1.8, 2.2, 1.6, BRICK, 0.03, 0.2, checker=0.4)
    tower(o, t, mood=2, y=y, tilt=0.12 * math.sin(t * 3), rotor=1.0)
    tess(o, 0.6, TZ + 2.0, t, VSHOCK, dict(aL=-2.9, aR=-2.9, sL=0.2, sR=0.2, lL=0.4 * math.sin(t * 9), lR=-0.4 * math.sin(t * 9)), y=y + 2.2)
    towncrowd(o, t, 22, 23, z0=3.0, z1=-6.0, face=VSHOCK, nod=-0.5, arms=1.0)
    return o, cam((0.4, 1.8, 10.5), (0, 6.0 + y * 0.6, TZ + 2.0), (0.3, 1.7, 9.8), (0, 7.0 + y * 0.7, TZ + 2.0), k_(t, W_TOOK, HEL), fov=60, t=t, shake=0.04), MORN, {}
def s33(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; bright_town(o, depth=2, near=1); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, N2), fov=44, t=t, sway=0), MORN, HELLY
def s34(t):   # Noodle: "Bro."
    o = []; bright_town(o, depth=2, near=1); return ncu(o, t, N2, W_FIX - .1, MORN, flat=True)
def s35(t):   # ...I fix time: Noodle on Milo's shoulder puts on tiny goggles, cracks his paws, STAR
    o = []; bright_town(o, depth=2, near=1); Hd, M, P = milo(o, 0, 0, t, VSHOCK, dict(nod=-0.3), nood=HAMSHOUT if talking(t, W_FIX, W_FIX + .6) else STAR, narms=1.2, nscale=0.75)
    for q in (-1, 1): ring(o, M @ T(0.72 + q * 0.12, 1.92 + 0.75 * 0.62, 0.06 + 0.26), 0.07, C('#3B7BE2'), 0.02)
    return o, cam((0.5, 2.6, 2.9), (0.6, 2.4, 0), (0.45, 2.6, 2.4), (0.62, 2.4, 0), k_(t, W_FIX, L17), fov=46, t=t), MORN, {}
def s36(t):   # Noodle jumped in the clock: the tower hovers above the street, Noodle leaps from Milo's shoulder up into the open dial
    o = []; bright_town(o, depth=2, near=2); y = 3.0 + 0.4 * math.sin(t * 2); D = tower(o, t, mood=2, y=y, z=TZ + 4.0, rotor=0.6, open_=t > X('clock', L17) + .1)
    milo(o, 0.0, 1.5, t, VSHOCK, dict(aR=-2.6, sR=0.3), nood=None, yaw=math.pi)
    u = k_(t, L17, X('clock', L17) + .1); p0 = (0.72, 2.6, 1.5); p1 = pt(D, (0, 0, 0.2))
    if u < 1: noodle(o, T(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + 3 * math.sin(math.pi * u), p0[2] + (p1[2] - p0[2]) * u) @ RX(-u * 6) @ S(0.8), {'face': HAMSHOUT, 'arms': 1.2}, t=t)
    return o, cam((1.4, 1.2, 7.0), (0, 6.0, TZ + 5.0), (1.3, 1.3, 6.4), (0, 7.0, TZ + 5.0), k_(t, L17, W_RAN), fov=58, t=t), MORN, {}
def clockroom(o, t, spin, face=HAMSHOUT):
    """inside the clock: wooden walls, golden gears turning backwards, Noodle running in his wheel"""
    ground(o, T(0, -0.5, 0) @ S(10, 0.5, 10), C('#6B4226'))
    box(o, T(0, 3, -1.2), 4, 3, 0.1, C('#8B5A2B'), 0.03, 0.2, shadow=False)
    for (x, y, r, sg) in ((-1.6, 2.6, 0.9, 1), (1.5, 3.0, 0.7, -1), (-0.9, 4.2, 0.5, -1), (1.2, 1.4, 0.55, 1), (0.2, 4.5, 0.6, 1)):
        gear(o, T(x, y, -1.0), r, sg * spin * 0.7 / r)
    W = T(0, 1.0, 0.3); wheel(o, W, t, spin)
    noodle(o, W @ T(0, -0.62, 0) @ RY(-0.45), {'face': face, 'arms': 0.8, 'bounce': 0.05 * abs(math.sin(t * 20)), 'squash': 1 + 0.06 * math.sin(t * 20)}, t=t)
    for i in range(3): box(o, W @ T(0.5 + 0.25 * i, -0.4 + 0.08 * i, 0.0), 0.1, 0.01, 0.01, C('#FFFFFF'), 0.01, 0.3, 0.8, shadow=False)
def s37(t):   # ...and ran in his wheel: inside the clock, Noodle sprints in the wheel, gears turn
    o = []; clockroom(o, t, -(t - W_RAN) * 8)
    return o, cam((0.3, 1.4, 3.6), (0, 1.3, 0), (0.25, 1.4, 3.0), (0, 1.3, 0), k_(t, W_RAN, W_BACKW), fov=48, t=t), ROOMW, {}
ROOMW = dict(ENV_ROOM, sunc=hexc('#FFE2B8', 2.1))
def s38(t):   # backwards: the clock face from outside, the hands sweep backwards, rays, the tower comes down
    o = []; y = 3.0 * (1 - k_(t, W_BACKW, L18 + .6)); school(o, t, dict(h=12.0 - 2.5 * (t - W_BACKW), mood=1, y=y, rotor=0.0), wings=False)
    rayburst(o, pt(dial(t, 0, y=y), (0, 0, 0.3)), t, W_BACKW + .1, C('#8FD0FF'), 2.2, 0.4)
    return o, cam((0.3, 7.4 + y, TZ + 6.5), (0, 7.6 + y, TZ + 1.9), (0.2, 7.5 + y, TZ + 5.8), (0, 7.6 + y, TZ + 1.9), k_(t, W_BACKW, L18), fov=46, t=t), MORN, {}
def s39(t):   # tick... tock...: extreme close on the dial, the big hand clunks back one step per word
    o = []; st = (t >= X('tock...', L18)) * 1 + (t >= W_ONE18) * 1
    school(o, t, dict(h=8.9 - 0.25 * st - 0.05 * (1 - k_(t % 1, 0, 0.1)), mood=0), wings=False)
    for w in ('Tick...', 'tock...'): dingfx(o, pt(dial(t, 0), (0, 0, 0.3)), t, X(w, L18), 1.6)
    return o, cam((0.2, 7.6, TZ + 5.0), (0, 7.6, TZ + 1.9), (0.15, 7.6, TZ + 4.4), (0, 7.6, TZ + 1.9), k_(t, L18, W_ONE18), fov=46, t=t, shake=0.02 * pulse(t, X('tock...', L18), .25)), MORN, {}
def s40(t):   # ...one hour back: wide, the tower lands back on the school, the clock says seven, the crowd cheers
    o = []; school(o, t, dict(h=7.0 + 0.4 * (1 - k_(t, W_ONE18, L19)))); towncrowd(o, t, 30, 25, z0=2.5, z1=-6.0, face=STAR, arms=1.0, fn=lambda i, x, z: dict(jump=0.2 * abs(math.sin(t * 8 + i))))
    return o, cam((0.5, 3.0, 9.0), (0, 4.0, -3.0), (0.4, 3.2, 8.3), (0, 4.2, -3.0), k_(t, W_ONE18, L19), fov=54, t=t), MORN, {}
def s41(t):   # now everybody was early: Milo first in line at the door, the whole town behind him, STAR
    o = []; school(o, t, dict(h=7.0)); towncrowd(o, t, 24, 27, x0=-3.5, x1=3.5, z0=TZ + 8.6, z1=TZ + 4.0, face=STAR, yaw=0.2, arms=0.8)
    milo(o, 0.0, TZ + 10.0, t, STAR, dict(aR=-2.6, sR=0.3), yaw=0.3, nood=STAR, narms=1.0)
    return o, cam((0.8, 2.7, TZ + 15.2), (0, 2.3, TZ + 8.0), (0.7, 2.6, TZ + 14.6), (0, 2.3, TZ + 8.0), k_(t, L19, W_EXCEPT), fov=50, t=t), MORN, {}
def s42(t):   # except Tess. She fell asleep on her money: Tess snoring on her dollar mountain, zzz
    o = []; bright_town(o, depth=3, near=1); cash_pile(o, (0, 0, 0), 1.0, 1.3)
    tess(o, 0.0, 0.2, t, NEUTRAL, dict(lean=-0.2, aL=-2.6, aR=-2.6, eL=2.0, eR=2.0), y=1.3, watch=False, sleep=True)
    return o, cam((0.5, 2.4, 6.0), (0, 2.4, 0), (0.4, 2.4, 5.3), (0, 2.4, 0), k_(t, W_EXCEPT, L20), fov=50, t=t), MORN, {}
def s43(t):   # she ran in, one second late: Tess sprints to the gate, the clock DINGs one second too early, she freezes
    o = []; school(o, t, dict(h=8.0 + 0.002 * (t - L20))); towncrowd(o, t, 24, 29, z0=2.5, z1=-6.0, face=GRIN, keep=GATE)
    z = 4.5 - 3.0 * k_(t, L20 - .1, X('late.', L20)); hit = t > X('late.', L20)
    tess(o, 0.3, z, t, CRY if hit else VSHOCK, run(t, 12, 0.8) if not hit else dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), yaw=math.pi)
    dingfx(o, (0.3, 3.4, z), t, X('late.', L20), 1.6)
    return o, cam((0.8, 2.0, z - 4.6), (0.3, 2.0, z), (0.7, 2.0, z - 4.2), (0.3, 2.0, z), k_(t, L20, L21), fov=50, t=t, shake=0.05 * pulse(t, X('late.', L20), .3)), MORN, {'flash': .1 * pulse(t, X('late.', L20), .1)}
def s44(t):   # she paid every person: dollars explode out of Tess to the whole crowd, they grin
    o = []; school(o, t, dict(h=8.0)); sp = towncrowd(o, t, 30, 31, z0=3.0, z1=-6.0, face=GRIN, arms=0.7, keep=lambda x, z: (x * x + (z - 1.0) ** 2) > 2)
    tess(o, 0.0, 1.0, t, CRY, dict(aL=-1.0, aR=-1.0, sL=0.5, sR=0.5), watch=True)
    cash_fly(o, (0.0, 1.5, 1.0), t, L21, heads_of(sp, 31, 2.6), 0.55)
    return o, cam((0.4, 6.0, 8.5), (0, 1.5, -1.0), (0.3, 5.5, 7.8), (0, 1.5, -1.0), k_(t, L21, W_EVEN), fov=52, t=t), MORN, {}
def s45(t):   # even the dog: close, a little dog trots off with a dollar in its mouth, tail wagging
    o = []; bright_town(o, depth=3, near=1); dog(o, T(0.0, 0, 0.0) @ RY(0.5) @ S(1.6), t, face=HAPPY, cash=t > W_EVEN + .1)
    tess(o, -1.6, -0.6, t, CRY, dict(aR=-1.2, eR=0.3), watch=False)
    u = k_(t, W_EVEN - .1, W_EVEN + .2)
    if u < 1: dollar(o, T(-1.0 + 1.1 * u, 1.6 - 0.2 * u + 0.4 * math.sin(math.pi * u), 0.4) @ RZ(u * 5), 1.3)
    return o, cam((0.6, 1.2, 4.2), (0.1, 1.0, 0.0), (0.5, 1.2, 3.8), (0.1, 1.0, 0.0), k_(t, W_EVEN, L22), fov=48, t=t), MORN, {}
def gscooter(o, M):
    box(o, M @ T(0, 0.15, 0), 0.18, 0.04, 0.6, GOLD, 0.03, 0.95, 0.15); box(o, M @ T(0, 0.65, 0.55) @ RX(0.15), 0.03, 0.5, 0.03, GOLD, 0.02, 0.95, 0.15)
    box(o, M @ T(0, 1.15, 0.62), 0.32, 0.03, 0.03, GOLD, 0.02, 0.95, 0.15)
    for z in (-0.55, 0.55): cyl(o, M @ T(0, 0.1, z) @ RZ(math.pi / 2) @ S(0.1, 0.05, 0.1), INK, 0.4)
def s46(t):   # she paid with her golden scooter: Tess hands it over, Milo rolls off on it, smooth
    o = []; bright_town(o, depth=3, near=1); u = k_(t, W_GOLDEN, L23)
    tess(o, -1.2, 0.0, t, CRY, dict(aR=-1.0, eR=0.3), watch=False, yaw=0.4)
    x = -0.2 + 2.5 * u; gscooter(o, T(x, 0, 0.3) @ RY(math.pi / 2))
    milo(o, x, 0.3, t, SMUG, dict(aR=-1.3, eR=0.6, aL=-1.3, eL=0.6), yaw=math.pi / 2 - 0.6, y=0.2, nood=GRIN)
    rayburst(o, (x, 1.0, 0.6), t, W_GOLDEN + .1, GOLD, 1.0, 0.3)
    return o, cam((0.2, 2.2, 7.2), (0.0, 1.3, 0.0), (0.6, 2.2, 6.8), (0.6, 1.3, 0.0), k_(t, L22, L23), fov=54, t=t), MORN, {}
def s47(t):   # the bunny saw it: the bunny on top of the lamp post, eyes wide
    o = []; school(o, t, dict(h=8.0)); box(o, T(0.0, 1.6, 0.0), 0.08, 1.6, 0.08, C('#3A3A48'), 0.04, 0.4)
    bunny(o, T(0.0, 3.2, 0.0) @ S(1.6), t, VSHOCK)
    return o, cam((0.3, 3.4, 4.6), (0.0, 4.2, 0.0), (0.25, 3.5, 4.0), (0.0, 4.2, 0.0), k_(t, L23, W_YELLED), fov=48, t=t), MORN, {}
def s48(t):   # ...and yelled for everybody: the bunny cups his paws, fills his lungs
    o = []; school(o, t, dict(h=8.0)); box(o, T(0.0, 1.6, 0.0), 0.08, 1.6, 0.08, C('#3A3A48'), 0.04, 0.4)
    bunny(o, T(0.0, 3.2, 0.0) @ S(1.6 + 0.1 * k_(t, W_YELLED, PAT)), t, YELL, 1.0)
    return o, cam((0.1, 3.6, 3.8), (0.0, 4.3, 0.0), (0.05, 3.6, 3.2), (0.0, 4.3, 0.0), k_(t, W_YELLED, PAT), fov=48, t=t), MORN, {}
def s49(t):   # PATRYK!: the bunny screams, the whole street jumps
    o = []; school(o, t, dict(h=8.0)); towncrowd(o, t, 26, 33, z0=-1.0, z1=-7.0, face=VSHOCK, fn=lambda i, x, z: dict(jump=0.3 * abs(math.sin(t * 9 + i))))
    box(o, T(0.0, 1.6, 1.0), 0.08, 1.6, 0.08, C('#3A3A48'), 0.04, 0.4)
    bunny(o, T(0.0, 3.2, 1.0) @ S(1.8 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT); rayburst(o, (0.0, 4.6, 1.0), t, PAT, YEL, 2.2, .5)
    return o, cam((0.0, 3.6, 6.2), (0.0, 4.0, 1.0), (0.0, 3.6, 5.2), (0.0, 4.0, 1.0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), MORN, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=True, rain=True):
    school(o, t, dict(h=8.0))
    sp = spots(30, 35, z0=2.5, z1=-7.0, keep=lambda x, z: not (abs(x) < 1.6 and z > -0.5))
    for i, (x, z) in enumerate(sp): mini(o, x, z, 3500 + i, t, face=GRIN if i % 2 else STAR, arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i)))
    milo(o, -0.9, 1.0, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), nood=STAR, narms=1.0)
    if pot: potato(o, T(1.0, 0, 0.6) @ S(0.8), t, 1.)
    if rain: cash_rain(o, t, 50, (-4, 4), (-5, 3), 7.0, 1.4, 11)
def s50(t):   # free dollars for everybody: dollars rain over the whole street, STAR faces
    o = []; party(o, t, pot=False)
    return o, cam((0.5, 3.0, 9.0), (0, 2.2, -2.0), (0.4, 3.2, 8.2), (0, 2.4, -2.0), k_(t, L24, W_POT), fov=52, t=t), MORN, {}
def s51(t):   # ...and the potato sang: Papa Frita pops up out of the dollar pile
    o = []; bright_town(o, depth=3, near=1); cash_pile(o, (0, 0, -0.5), 0.8, 1.5); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(0, -2.6 * (1 - up) + 0.4, -0.5) @ S(0.9), t, .5)
    for i, x in enumerate((-2.6, -1.6, 1.6, 2.6)): mini(o, x, 0.8, 380 + i, t, face=STAR, arms=1.0)
    return o, cam((0.2, 2.4, 6.8), (0, 2.4, -0.5), (0.2, 2.4, 6.0), (0, 2.5, -0.5), k_(t, W_POT - .1, PAPA), fov=50, t=t), MORN, {}
def s52(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0.4, 2.6, 7.5), (0, 2.0, -1.0), (0.3, 2.5, 6.8), (0, 2.0, -1.0), k_(t, PAPA, PAPA + 1.5), fov=52, t=t), MORN, {}
def s53(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 10.0, 8.0), (0, 1.2, -2.5), (0, 8.8, 7.0), (0, 1.4, -2.5), k_(t, PAPA + 1.5, N3), fov=52, t=t), MORN, {}
def s54(t):   # Noodle: "Bro. I can't stop.": still running in the wheel, sweating, gears blur
    o = []; clockroom(o, t, -(t - N3) * 14, HAMSHOUT if talking(t, N3, X('stop.', N3) + .3) else HAMFLAT)
    for i in range(3): sph(o, T(0.25 - 0.1 * i, 1.0 + 0.4 - ((t * 2 + i / 3) % 1) * 0.6, 0.6) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.8)
    return o, cam((0.2, 1.1, 2.0), (0, 0.95, 0.3), (0.15, 1.05, 1.6), (0, 0.95, 0.3), k_(t, N3, L26), fov=46, t=t), ROOMW, {}
def s55(t):   # the clock still runs backwards: the hands whirl backwards, the sun races backwards across the sky
    o = []; school(o, t, dict(h=20 - 30 * (t - L26), mood=2), wings=True); towncrowd(o, t, 24, 43, z0=2.0, z1=-6.0, face=VSHOCK, nod=-0.4)
    a = (t - L26) * 3.0; sph(o, T(-14 * math.cos(a), 16 + 6 * math.sin(a), TZ - 20) @ S(2.0), C('#FFE07A'), 0.2, 2.5, shadow=False)
    return o, cam((0.6, 3.0, 9.0), (0, 7.0, TZ + 1.0), (0.5, 3.4, 8.2), (0, 7.4, TZ + 1.0), k_(t, L26, W_NOW26), fov=56, t=t, shake=0.03 * abs(math.sin(t * 20))), MORN, {}
def s56(t):   # now it's last week, and I'm late: Milo skids into the gate, DING, his dollars burst out to everybody, CRY
    o = []; school(o, t, dict(h=8.02)); sp = towncrowd(o, t, 26, 37, z0=-0.5, z1=-7.0, face=GRIN, arms=0.7)
    hit = t > W_LATE26; Hd, M, P = milo(o, 0.0, 1.5, t, CRY if hit else VSHOCK, dict(aL=-1.2, aR=-1.2, sL=0.4, sR=0.4) if hit else run(t, 12, 0.8), nood=HAMFLAT, narms=0.8)
    cash_fly(o, (0.0, 1.6, 1.5), t, W_LATE26, heads_of(sp, 37, 2.6), 0.5)
    dingfx(o, (0.0, 3.5, 1.5), t, W_LATE26, 1.5)
    return o, close((0.0, 1.5), 5.2, 4.5, k_(t, W_NOW26, W_BEC), t, h=2.0, shake=0.05 * pulse(t, W_LATE26, .3)), MORN, {'flash': .12 * pulse(t, W_LATE26, .12)}
def s57(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PAY - .2, s02), (L2 - .08, s03), (W_DOL2 - .08, s04), (L3 - .1, s05), (W_SHES - .08, s06), (L4 - .1, s07),
        (W_SO4 - .08, s08), (L5 - .1, s09), (W_NOW5 - .08, s10), (L6 - .1, s11), (W_THE6 - .08, s12), (L7 - .1, s13), (W_FASH - .08, s14),
        (N1 - .1, s15), (W_ALARM - .08, s16), (L9 - .1, s17), (W_TICK - .08, s18), (L10 - .1, s19), (L11 - .1, s20), (W_MOVED - .08, s21),
        (L12 - .1, s22), (W_THREE - .08, s23), (L13 - .1, s24), (W_DAN - .08, s25), (HU - .08, s26), (HU2 - .08, s27), (HU3 - .08, s28),
        (L14 - .1, s29), (W_AND14 - .08, s30), (L15 - .1, s31), (W_TOOK - .08, s32), (HEL - .1, s33), (N2 - .1, s34), (W_FIX - .08, s35),
        (L17 - .1, s36), (W_RAN - .08, s37), (W_BACKW - .08, s38), (L18 - .1, s39), (W_ONE18 - .08, s40), (L19 - .1, s41),
        (W_EXCEPT - .08, s42), (L20 - .1, s43), (L21 - .1, s44), (W_EVEN - .08, s45), (L22 - .1, s46), (L23 - .1, s47),
        (W_YELLED - .08, s48), (PAT - .08, s49), (L24 - .1, s50), (W_POT - .1, s51), (PAPA - .08, s52), (PAPA + 1.5, s53),
        (N3 - .1, s54), (L26 - .1, s55), (W_NOW26 - .08, s56), (W_BEC - .1, s57)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['BE LATE ONCE', '= PAY EVERYBODY']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['late,'], ['everybody'], ['one', 'dollar.'], ['dollar', 'each.'], ['wedding.'], ['still', 'paying.'], ['oven,'], ['mailman'],
               ['money.'], ['Nobody', 'sleeps.'], ['player.'], ['Fashionably'], ['alarm'], ['Tick', 'Tock', 'Tess.'], ['loves', 'money.'],
               ['one', 'hour', 'forward.'], ['late!'], ['Three', 'hundred'], ['caught', 'fire.'], ['again.'], ['helicopter.'], ['fix', 'time.'],
               ['Backwards.'], ['Tick...'], ['tock...'], ['early.'], ['asleep'], ['second', 'late.'], ['Even', 'the', 'dog.'], ['golden', 'scooter.'],
               ['sang.'], ["can't", 'stop.'], ['last', 'week,'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 42
