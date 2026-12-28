"""Episode 39 (New Year's Eve on the snowy town square at night): in this town, if you fall asleep before midnight, you pay for every firework.
Frame 1: Milo's big face, the square full of people with tape holding their eyes open, fireworks in the sky; FIRST_HIT 0.3 s: the kid next
to Milo nods off and a giant firework bill slaps onto his head. Montage: Grandma fell asleep at nine once and is still paying (coins from her
purse), the baker blinked and owes a rocket as big as a bus, the mailman sleeps standing up and pays for the sparklers; tonight everybody tapes
their eyes open. Milo (player skin): players never sleep; Noodle: "Bro. It's eight o'clock." (clock tower shows eight). Mayor Hush rolls in a
cannon as big as a house: one sleeper pays him for all of it; he plays a boring song on a tiny violin, the square yawns; Milo drinks seven
cocoas and Dan dribbles so loud nobody sleeps ({huss} at 27.8 s, inside the story). The mayor throws a giant pillow, a million feathers fall
like snow, three hundred people fall asleep, they snore so loud the clock tower falls asleep too ({helly}). Eleven fifty nine, only Milo awake;
Noodle: "Bro. The clock is snoring." The clock fell asleep first, so the clock pays: the tower coughs up a mountain of coins, the mayor gets
nothing. Milo lights the cannon, boom, fireworks, everybody wakes up; the bunny has feathers in his ears ({patryk}); dance in the feathers,
the potato sings ({papa_fritas}); Noodle: "Bro. Happy New Year." Milo falls asleep at twelve oh one, face in the cake, because... -> line 1.
Mayor plans to cash in and loses to a loophole (the clock), nobody in town pays, the hero wins but ends face down in the cake."""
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
STEEL = C('#C9CED8'); WOOD = C('#8B5A2B'); PAPER = C('#FFFFFF'); CREAM = C('#F2E3C6'); COCOA = C('#6B3E1F'); TAPE = C('#F4F0E0')
FW = [C('#FF3B5C'), C('#FFD23F'), C('#3BA8FF'), C('#3BE07A'), C('#FF6FD8'), C('#FF9A3C'), C('#B07CFF')]
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
NIGHT = dict(ENV_NIGHT, sunc=hexc('#C8D2FF', 2.4), sky=hexc('#4A62B0', 1.0), top=hexc('#22306A', 1.0), fog=hexc('#33447E', 1.0), fogn=30, fogf=110)
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_PAY = X('pay'); L2 = X('Every'); W_EV2 = X('Every', L2 + .1); L3 = X('Grandma'); W_SHE = X("She's")
L4 = X('The', W_SHE); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_HE5 = X('He', L5); L6 = X('So'); W_EVB6 = X('everybody', L6)
L7 = X('But'); W_PL7 = X('Players'); N1 = X('Bro.'); W_EIGHT = X('eight'); L9 = X('Then'); W_CAN = X('cannon')
L10 = X('One'); L11 = X('So', L10); W_TINY = X('tiny'); L12 = X('The', W_TINY); L13 = X('So', L12); W_DAN = X('Dan', L13)
HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1); L14 = X('Then', HU); W_PIL = X('pillow.', L14); W_A14 = X('A', L14)
L15 = X('Three', W_A14); W_THEY15 = X('They', L15); W_CLOCK15 = X('clock', L15); HEL = X('What'); L16 = X('Only'); W_ELE = X('Eleven')
N2 = X('Bro.', HEL); W_CLK2 = X('clock', N2); L18 = X('The', W_CLK2 + .1); W_SO18 = X('So', L18); L19 = X('The', W_SO18 + .1)
W_COUGH = X('coughed', L19); W_THE19B = X('The', L19 + .1); L20 = X('I', W_THE19B); BOOM = X('Boom!'); W_EVB20 = X('Everybody', BOOM)
L21 = X('The', BOOM); W_CALLED = X('called', L21); PAT = X('Patryk!'); L22 = X('We'); W_POT = X('potato', L22); PAPA = X('Papa')
N3 = X('Bro.', PAPA); L24 = X('And', N3); W_FELL24 = X('fell', L24); W_IN24 = X('in', X('one,', L24)); W_BEC = X('Because...')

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
    """closed eyes drawn over the face (asleep)"""
    for q in (-1, 1):
        box(o, H @ T(q * 0.145, 0.035, 0.347), 0.095, 0.075, 0.006, col or SKIN, 0.005, 0.3, shadow=False)
        box(o, H @ T(q * 0.145, 0.01, 0.355), 0.08, 0.012, 0.004, INK, 0.004, 0.3, shadow=False)
def tape(o, H):
    """tape strips holding the eyes wide open"""
    for q in (-1, 1): box(o, H @ T(q * 0.15, 0.2, 0.352) @ RZ(q * 0.25), 0.11, 0.035, 0.008, TAPE, 0.005, 0.3, shadow=False)
def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    """head matrix of a kit.mini() person (same math as kit.mini)"""
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
def folk(o, x, z, i, t, mode='tape', yaw=0.0, face=None, **kw):
    """one townsperson: mode 'tape' (eyes taped open), 'sleep' (asleep, zzz), 'yawn', or plain"""
    if mode == 'sleep':
        kw.setdefault('nod', 0.45 + 0.06 * math.sin(t * 2 + i)); kw.setdefault('lean', 0.15)
        mini(o, x, z, i, t, yaw=yaw, face=NEUTRAL, **kw); H = mhead(x, z, i, yaw, kw.get('jump', 0), kw['nod'], kw['lean'], kw.get('tilt', 0), kw.get('y', 0))
        lids(o, H)
        if i % 3 == 0: zzz(o, pt(H, (0.2, 0.5, 0)), t, 0.8, i)
        return
    if mode == 'yawn': kw.setdefault('nod', -0.35); kw.setdefault('tilt', 0.1 * math.sin(i)); face = face or SHOCK
    mini(o, x, z, i, t, yaw=yaw, face=face or VSHOCK, **kw)
    if mode == 'tape': tape(o, mhead(x, z, i, yaw, kw.get('jump', 0), kw.get('nod', 0), kw.get('lean', 0), kw.get('tilt', 0), kw.get('y', 0)))
def folks(o, spots, t, mode='tape', seed=0, fn=None, **kw):
    for i, (x, z) in enumerate(spots):
        d = dict(kw)
        if fn: d.update(fn(i, x, z) or {})
        m = d.pop('mode', mode); folk(o, x, z, i + seed, t, m, **d)

def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, sleep=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': NEUTRAL if sleep else face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if sleep: lids(o, Hd); zzz(o, pt(Hd, (0.3, 0.6, 0)), t, 1.0)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, sleep=False):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': NEUTRAL if sleep else face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'baker': cyl(o, Hd @ T(0, 0.45, 0) @ S(0.3, 0.1, 0.3), C('#FFFFFF'), 0.3); sph(o, Hd @ T(0, 0.68, 0) @ S(0.38, 0.22, 0.38), C('#FFFFFF'), 0.3)
    if sleep: lids(o, Hd); zzz(o, pt(Hd, (0.3, 0.6, 0)), t, 1.0, 3)
    return Hd, M, P
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'mayor', 'mayor', M, P, t)
    sph(o, M @ T(0, 1.55, 0.3) @ S(0.6, 0.55, 0.45), C('#5D6475'), 0.35)
    for k in range(3): sph(o, M @ T(0, 1.8 - 0.25 * k, 0.74) @ S(0.04), GOLD, 0.9)
    cyl(o, Hd @ T(0, 0.5, 0) @ S(0.3, 0.32, 0.3), INK, 0.5); cyl(o, Hd @ T(0, 0.2, 0) @ S(0.48, 0.03, 0.48), INK, 0.5)     # top hat
    return Hd, M, P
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
def bunny(o, M, t, face=HAM, arm=0.0, fea=False):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.2 * arm * (q > 0), 0.17 + 0.1 * arm * (q > 0)) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
    if fea:
        for k, (q, y) in enumerate(((-0.12, 1.0), (-0.05, 1.12), (0.12, 1.25), (0.05, 1.05), (0.15, 1.4))): feather_(o, M @ T(q, y, 0.05) @ RZ(0.6 * math.sin(k * 2 + t * 4)) @ S(1.6))
def stars(o, p, t, n=6, s=1.0):
    for i in range(n):
        a = t * 3 + i * 6.28 / n; box(o, T(p[0] + math.cos(a) * 0.45 * s, p[1] + 0.15 * math.sin(t * 5 + i), p[2] + math.sin(a) * 0.3 * s) @ RZ(a), 0.05 * s, 0.05 * s, 0.02, YEL, 0.02, 0.4, 1.2, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- props
def burst(o, p, t, t0, col, s=1.0, dur=1.4, n=16):
    """a firework: sparks fly out and fade"""
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = s * 3.0 * eout(min(1, d / 0.55))
    for i in range(n):
        a = i * 6.28 / n; b = (i % 4) * 0.5 - 0.75
        x = p[0] + math.cos(a) * r * math.cos(b * 0.6); y = p[1] + math.sin(a) * r - 1.2 * d * d; z = p[2] + math.sin(b) * r * 0.5
        sph(o, T(x, y, z) @ S(0.13 * s * (1 - k) + 0.02), col, 0.2, 2.6, shadow=False)
        sph(o, T(p[0] + (x - p[0]) * 0.7, p[1] + (y - p[1]) * 0.7, z) @ S(0.07 * s * (1 - k) + 0.01), col, 0.2, 2.0, shadow=False)
def sky_show(o, t, z=-30, n=6, s=1.6, y0=12.0, period=1.3, seed=1):
    """endless fireworks over the square"""
    r = random.Random(seed)
    spots = [(r.uniform(-9, 9), y0 + r.uniform(0, 5), z + r.uniform(-4, 4)) for _ in range(n)]
    for i, p in enumerate(spots):
        t0 = (math.floor((t + i * period / n) / period) * period) - i * period / n
        burst(o, p, t, t0, FW[(i + int(t0 / period)) % len(FW)], s)
def rocket(o, M, col=RED, s=1.0, fire=0.0):
    cyl(o, M @ T(0, 1.2 * s, 0) @ S(0.35 * s, 1.2 * s, 0.35 * s), col, 0.5)
    for k in range(3): cyl(o, M @ T(0, (0.5 + 0.7 * k) * s, 0) @ S(0.36 * s, 0.06 * s, 0.36 * s), YEL, 0.6)
    cone(o, M @ T(0, 2.75 * s, 0) @ S(0.4 * s, 0.6 * s, 0.4 * s), C('#FFFFFF'), 0.5)
    for q in range(4): box(o, M @ RY(q * math.pi / 2) @ T(0.4 * s, 0.3 * s, 0), 0.15 * s, 0.3 * s, 0.03 * s, YEL, 0.03, 0.5)
    if fire > 0:
        for k in range(4): sph(o, M @ T(0.1 * math.sin(k * 3), -(0.2 + 0.4 * k) * s * fire, 0) @ S((0.3 - 0.05 * k) * s * fire), [C('#FFE07A'), C('#FF9A3C')][k % 2], 0.2, 2.4, shadow=False)
def sparkler(o, M, t, on=1.0):
    box(o, M @ T(0, 0.35, 0), 0.012, 0.35, 0.012, STEEL, 0.01, 0.6)
    if on > 0:
        for i in range(8):
            a = i * 0.785 + t * 9; r = 0.12 + 0.1 * abs(math.sin(t * 17 + i))
            box(o, M @ T(math.cos(a) * r, 0.72 + math.sin(a) * r, 0) @ RZ(a), 0.08, 0.008, 0.008, C('#FFF1A8'), 0.01, 0.2, 2.6, shadow=False)
def bill(o, M, L=2.0, w=0.4):
    """a long firework bill: paper strip with lines and a big red total"""
    box(o, M @ T(0, -L / 2, 0), w, L / 2, 0.012, PAPER, 0.01, 0.2)
    n = max(3, int(L / 0.22))
    for i in range(n - 2): box(o, M @ T(-0.05 * w, -0.2 - 0.2 * i, 0.014), 0.7 * w, 0.012, 0.004, INK, 0.003, 0.2, shadow=False)
    box(o, M @ T(0, -L + 0.18, 0.016), 0.75 * w, 0.06, 0.005, RED, 0.004, 0.3, shadow=False)
def coin(o, p, a=0.0, s=1.0): cyl(o, T(*p) @ RX(a) @ S(0.17 * s, 0.03 * s, 0.17 * s), GOLD, 0.95, 0.35)
def coin_pile(o, p, h=1.0, s=1.0):
    if h <= 0: return
    cone(o, T(p[0], p[1], p[2]) @ S(1.6 * s * h ** 0.6, 1.4 * s * h, 1.6 * s * h ** 0.6), GOLD, 0.9, 0.3)
    r = random.Random(4)
    for i in range(int(18 * h)): a = r.uniform(0, 6.28); rr = r.uniform(0.3, 1.5) * s * h ** 0.6; coin(o, (p[0] + math.cos(a) * rr, p[1] + 0.05 + (1 - rr / (1.6 * s * h ** 0.6 + 1e-6)) * 1.3 * s * h, p[2] + math.sin(a) * rr), r.uniform(-0.6, 0.6))
def mug(o, M, full=True):
    cyl(o, M @ T(0, 0.15, 0) @ S(0.12, 0.15, 0.12), RED, 0.5); box(o, M @ T(0.14, 0.15, 0), 0.03, 0.07, 0.02, RED, 0.02, 0.5)
    if full: cyl(o, M @ T(0, 0.3, 0) @ S(0.105, 0.01, 0.105), COCOA, 0.3); sph(o, M @ T(0, 0.33, 0) @ S(0.07, 0.04, 0.07), C('#FFFFFF'), 0.2)
def feather_(o, M): box(o, M, 0.05, 0.13, 0.012, SNOW, 0.012, 0.2, 0.15, shadow=False); box(o, M, 0.006, 0.14, 0.016, C('#DDE3EE'), 0.003, 0.2, shadow=False)
def feathers(o, t, t0, n=110, x=(-6, 6), z=(-8, 4), top=9.0, speed=1.6, seed=5):
    """a million feathers falling like snow (they keep falling in a loop after t0)"""
    if t < t0: return
    r = random.Random(seed)
    for i in range(n):
        fx = r.uniform(*x); fz = r.uniform(*z); ph = r.random(); h = top * ((ph - (t - t0) * speed / top) % 1.0)
        feather_(o, T(fx + 0.3 * math.sin(t * 2 + i), h + 0.1, fz) @ RZ(math.sin(t * 3 + i) * 0.8) @ RY(i))
def feather_floor(o, n=120, x=(-6, 6), z=(-8, 4), seed=7):
    r = random.Random(seed)
    for i in range(n): feather_(o, T(r.uniform(*x), 0.1, r.uniform(*z)) @ RX(math.pi / 2) @ RZ(r.uniform(0, 6.28)) @ S(1.3))
def pillow(o, M, s=1.0): box(o, M, 1.2 * s, 0.4 * s, 0.8 * s, SNOW, 0.35 * s, 0.25); box(o, M @ T(0, 0, 0.8 * s), 1.0 * s, 0.05, 0.01, C('#C8D8FF'), 0.01, 0.2, shadow=False)
def cannon(o, M, t, fuse=0.0, fire=0.0):
    """the firework cannon as big as a house (rockets sticking out of the muzzle)"""
    B = M @ T(0, 2.3, 0) @ RX(-0.75)
    cyl(o, B @ T(0, 1.2, 0) @ S(1.25, 2.9, 1.25), C('#2E3A5A'), 0.7)
    for k in (-1.0, 1.0, 3.2): cyl(o, B @ T(0, 1.2 + k, 0) @ S(1.33, 0.12, 1.33), GOLD, 0.95, 0.15)
    cyl(o, B @ T(0, 4.1, 0) @ S(1.0, 0.05, 1.0), INK, 0.3)
    for i in range(7):
        a = i * 0.9; rocket(o, B @ T(0.55 * math.cos(a) * (i > 0), 3.4 + 1.2 * fire * (i + 1), 0.55 * math.sin(a) * (i > 0)), FW[i % len(FW)], 0.45, fire)
    for q in (-1, 1):
        cyl(o, M @ T(q * 1.5, 1.2, 0.3) @ RZ(math.pi / 2) @ S(1.2, 0.18, 1.2), WOOD, 0.4); cyl(o, M @ T(q * 1.62, 1.2, 0.3) @ RZ(math.pi / 2) @ S(0.3, 0.1, 0.3), GOLD, 0.9)
    box(o, M @ T(0, 0.6, 1.4), 0.7, 0.4, 0.9, WOOD, 0.05, 0.3)
    F = M @ T(0, 1.3, 2.25)
    box(o, F @ RX(0.4) @ T(0, 0.3, 0), 0.025, 0.3, 0.025, INK, 0.01, 0.3)
    if fuse > 0:
        for i in range(6): a = i + t * 20; box(o, F @ T(math.cos(a) * 0.12, 0.6 + math.sin(a) * 0.12, 0.1) @ RZ(a), 0.07, 0.01, 0.01, C('#FFE07A'), 0.01, 0.2, 2.6, shadow=False)
def cake(o, M):
    cyl(o, M @ T(0, 0.5, 0) @ S(0.8, 0.5, 0.8), C('#FFB6D9'), 0.4); cyl(o, M @ T(0, 1.0, 0) @ S(0.84, 0.06, 0.84), C('#FFFFFF'), 0.5)
    cyl(o, M @ T(0, 1.35, 0) @ S(0.55, 0.3, 0.55), C('#FFF1C2'), 0.4); cyl(o, M @ T(0, 1.65, 0) @ S(0.58, 0.05, 0.58), C('#FF6FA8'), 0.5)
def table(o, M):
    box(o, M @ T(0, 0.75, 0), 1.3, 0.05, 0.8, C('#FFFFFF'), 0.03, 0.3)
    for q in (-1, 1):
        for r in (-1, 1): box(o, M @ T(q * 1.15, 0.37, r * 0.65), 0.05, 0.37, 0.05, WOOD, 0.02, 0.3)
def armchair(o, M, col=C('#8E2E4C')):
    box(o, M @ T(0, 0.45, 0), 0.75, 0.25, 0.6, col, 0.12, 0.3); box(o, M @ T(0, 1.15, -0.5), 0.75, 0.75, 0.15, col, 0.12, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.75, 0.75, 0), 0.15, 0.4, 0.6, col, 0.1, 0.3)

# ---------- the town square at night: street of houses + the big clock tower at z = -14 (faces +z)
TZ = -14.0
def lights(o, t):
    for z in (-2.0, -6.0, -10.0):
        for i in range(14):
            x = -6.6 + 13.2 * i / 13; y = 4.0 - 0.9 * math.sin(math.pi * i / 13)
            sph(o, T(x, y, z) @ S(0.09), FW[i % 6], 0.6, 2.0 + 0.6 * math.sin(t * 6 + i), shadow=False)
def tower(o, t, h=11.95, sleep=0.0, snore=0.0, cough=0.0, x=0.0, z=TZ):
    """the clock tower with a face: eyes above the dial, a mouth below; h = clock time in hours"""
    br = 1 + 0.06 * snore * math.sin(t * 7)
    M = T(x, 0, z) @ S(br, 1, br)
    box(o, M @ T(0, 2.4, 0), 2.6, 2.4, 2.4, CREAM, 0.06, 0.2)
    box(o, M @ T(0, 1.3, 2.42), 0.8, 1.3, 0.05, C('#8B4A2B'), 0.04, 0.4)
    box(o, M @ T(0, 8.0, 0), 1.9, 3.2, 1.9, C('#F7EBD2'), 0.06, 0.2)
    for q in (-1, 1): box(o, M @ T(q * 1.95, 8.0, 1.95), 0.12, 3.2, 0.12, C('#C0392B'), 0.03, 0.3)
    cone(o, M @ T(0, 12.6, 0) @ S(2.7, 2.6, 2.7), C('#C0392B'), 0.3); box(o, M @ T(0, 11.3, 0), 2.1, 0.12, 2.1, SNOW, 0.08, 0.2)
    D = M @ T(0, 7.6, 1.92)
    cyl(o, D @ RX(math.pi / 2) @ S(1.45, 0.06, 1.45), C('#FFFFFF'), 0.4, 0.55); cyl(o, D @ T(0, 0, -0.02) @ RX(math.pi / 2) @ S(1.6, 0.05, 1.6), GOLD, 0.9)
    for k in range(12): a = k * math.pi / 6; box(o, D @ T(1.25 * math.sin(a), 1.25 * math.cos(a), 0.07) @ RZ(-a), 0.04, 0.12 if k % 3 else 0.2, 0.01, INK, 0.01, 0.2, shadow=False)
    ah = (h % 12) / 12 * 2 * math.pi; am = (h % 1) * 2 * math.pi
    box(o, D @ T(0, 0, 0.09) @ RZ(-ah) @ T(0, 0.38, 0), 0.07, 0.42, 0.012, INK, 0.02, 0.3, shadow=False)
    box(o, D @ T(0, 0, 0.11) @ RZ(-am) @ T(0, 0.55, 0), 0.045, 0.62, 0.012, INK, 0.02, 0.3, shadow=False)
    sph(o, D @ T(0, 0, 0.12) @ S(0.1, 0.1, 0.03), GOLD, 0.9)
    for q in (-1, 1):                      # eyes
        E = M @ T(q * 0.8, 10.0, 1.93)
        if sleep < 0.5:
            box(o, E, 0.38, 0.4, 0.03, C('#FFFFFF'), 0.15, 0.3); sph(o, E @ T(0, -0.05, 0.05) @ S(0.17, 0.2, 0.03), INK, 0.5)
        else:
            box(o, E, 0.4, 0.4, 0.03, C('#E8DAC0'), 0.15, 0.3); box(o, E @ T(0, -0.06, 0.05), 0.33, 0.04, 0.02, INK, 0.02, 0.3, shadow=False)
    mo = 0.12 + 0.35 * max(snore * abs(math.sin(t * 3.5)), cough)
    box(o, M @ T(0, 5.55, 1.94), 0.6, mo, 0.03, C('#3A1E1E'), 0.08, 0.3)
    if sleep >= 0.5: zzz(o, (x + 1.8, 10.8, z + 2.2), t, 3.0)
def square(o, t, show=True, floor=0, lights_on=True, tower_kw=None):
    bright_town(o, depth=3, near=2)
    for s in (-1, 1):
        for k in range(-3, 3): sph(o, T(s * 5.0, 0, k * 5.6 + 1.0) @ S(1.1, 0.45, 0.9), SNOW, 0.2)
    tower(o, t, **(tower_kw or {}))
    if lights_on: lights(o, t)
    if show: sky_show(o, t, z=-22)
    if floor: feather_floor(o, floor)
def spots(n=30, seed=2, x0=-4.2, x1=4.2, z0=3.0, z1=-9.0, keep=None):
    r = random.Random(seed); out = []
    while len(out) < n:
        p = (r.uniform(x0, x1), r.uniform(z1, z0))
        if keep is None or keep(*p): out.append(p)
    return out

# ================= shots
def s01(t):   # FRAME 1: Milo's big face, the square full of people with taped eyes, fireworks; 0.3 s: the kid next to him nods off, BILL
    o = []; square(o, t); hit = t > FIRST_HIT
    folks(o, spots(30, 1, z0=1.2, z1=-9.0, keep=lambda x, z: not (abs(x) < 1.6 and z > -1.0)), t, 'tape', 10, fn=lambda i, x, z: dict(face=VSHOCK if hit else [VSHOCK, WINCE, SIDEEYE][i % 3], yaw=0.2 * math.sin(i)))
    u = k_(t, FIRST_HIT, FIRST_HIT + .2); kx, kz = 1.25, 2.4
    folk(o, kx, kz, 7, t, 'sleep' if hit else 'tape', yaw=-0.25, face=WINCE)
    H = mhead(kx, kz, 7, -0.25, nod=0.45 + 0.06 * math.sin(t * 2 + 7) if hit else 0.0, lean=0.15 if hit else 0.0)
    if hit: bill(o, T(kx, 3.3 - 0.6 * u, kz + 0.3) @ RZ(0.15), 0.4 + 1.8 * u, 0.42)
    milo(o, -0.05, 3.3, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.35, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    rayburst(o, pt(H, (0, 0.6, 0.2)), t, FIRST_HIT, YEL, 1.2, 0.35)
    return o, cam((0.45, 2.35, 7.6), (0.45, 2.6, 0.0), (0.45, 2.3, 7.2), (0.45, 2.6, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), NIGHT, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...you pay for every firework: the bill unrolls down the street, a rocket shoots off over the kid
    o = []; square(o, t); u = k_(t, W_PAY - .1, L2)
    folks(o, spots(22, 3, z0=-1.0, z1=-9.0), t, 'tape', 30, fn=lambda i, x, z: dict(face=VSHOCK, yaw=0.0))
    folk(o, 0.0, 1.5, 7, t, 'sleep'); bill(o, T(0, 2.9, 1.9) @ RX(-1.2 * u), 1.0 + 4.5 * u, 0.42)
    rocket(o, T(-1.4, 0.2 + 9 * eout(k_(t, W_PAY + .2, L2 + .3)), 0.5) @ RZ(0.1), RED, 0.6, 1.0)
    burst(o, (-1.6, 9.0, -1.0), t, L2 - .3, FW[1], 1.8)
    return o, cam((0.8, 2.8, 7.0), (0, 2.6, 0.0), (0.7, 3.1, 6.2), (0, 3.2, 0.0), k_(t, W_PAY - .2, L2), fov=52, t=t), NIGHT, {}
def s03(t):   # every rocket: a wall of rockets lifts off at once over the square
    o = []; square(o, t, show=False); u = eout(k_(t, L2, W_EV2 + .2))
    for i in range(9): rocket(o, T(-6 + 1.5 * i, 0.3 + 10 * u * (0.7 + 0.3 * math.sin(i * 1.7)), -4.0 - (i % 2) * 2) @ RZ(0.08 * math.sin(i)), FW[i % len(FW)], 0.7, 1.0)
    folks(o, spots(16, 4, z0=3.0, z1=-1.0), t, 'tape', 60, fn=lambda i, x, z: dict(face=VSHOCK, yaw=math.pi, arms=0.0))
    return o, cam((0.5, 2.4, 9.5), (0, 6.5, -4.0), (0.4, 2.5, 9.0), (0, 8.0, -4.0), k_(t, L2, W_EV2), fov=56, t=t), NIGHT, {}
def s04(t):   # every boom: the sky explodes, the crowd lights up
    o = []; square(o, t, show=False)
    for i, (x, y) in enumerate(((-4, 12), (3, 13), (0, 15), (-6, 15), (5, 10), (-2, 10))): burst(o, (x, y, -8), t, W_EV2 - .1 + 0.07 * i, FW[i], 2.0)
    folks(o, spots(22, 5, z0=3.0, z1=-2.0), t, 'tape', 80, fn=lambda i, x, z: dict(face=STAR if i % 2 else VSHOCK, yaw=math.pi, arms=0.4))
    return o, cam((0.2, 0.9, 7.0), (0, 7.0, -6.0), (0.2, 1.0, 6.6), (0, 7.5, -6.0), k_(t, W_EV2, L3), fov=58, t=t, shake=0.04 * pulse(t, W_EV2, .3)), NIGHT, {'flash': .18 * pulse(t, W_EV2, .12)}
def s05(t):   # Grandma fell asleep at nine once: Grandma asleep in her armchair on her porch, a bill draped over her
    o = []; square(o, t); armchair(o, T(0, 0, 0) @ RY(0.3))
    Hd, M, P = body(o, 'granny', 0, 0.05, t, NEUTRAL, dict(aL=-1.2, eL=1.0, aR=-1.2, eR=1.0, nod=0.35), yaw=0.3, y=0.3, sleep=True)
    bill(o, T(1.05, 1.55, 0.55) @ RY(0.3) @ RX(-0.5), 1.2 + 1.4 * k_(t, L3, W_SHE), 0.4)
    return o, close((0, 0), 4.2, 3.4, k_(t, L3, W_SHE), t, h=1.8, up=0.2, yaw=0.3), NIGHT, {}
def s06(t):   # she's still paying: coins pour out of her purse into a giant jar, she's still asleep, cobwebs of bills
    o = []; square(o, t); armchair(o, T(0, 0, 0) @ RY(0.3))
    Hd, M, P = body(o, 'granny', 0, 0.05, t, NEUTRAL, dict(aR=-1.4, eR=0.2, sR=0.4, nod=0.35), yaw=0.3, y=0.3, sleep=True)
    hp = pt(hand_mat(M, 'granny', {**idle(t, 0), 'aR': -1.4, 'eR': 0.2, 'sR': 0.4}, 1))
    for i in range(10): u = ((t * 2.2 + i / 10) % 1); coin(o, (hp[0] + 0.6 * u, hp[1] - 1.5 * u * u, hp[2] + 0.9 * u), u * 9)
    cyl(o, T(hp[0] + 0.8, 0.6, hp[2] + 1.2) @ S(0.45, 0.6, 0.45), C('#BFE9FF'), 0.9, 0.1); coin_pile(o, (hp[0] + 0.8, 0.0, hp[2] + 1.2), 0.4, 0.3)
    for k in range(5): bill(o, T(-1.2 + 0.6 * k, 3.0 + 0.2 * (k % 2), -0.6) @ RZ(0.2 * math.sin(k)), 2.6, 0.3)
    return o, cam((1.8, 2.2, 4.8), (0.2, 1.5, 0.3), (1.6, 2.2, 4.2), (0.2, 1.5, 0.3), k_(t, W_SHE, L4), fov=48, t=t), NIGHT, {}
def s07(t):   # the baker blinked: close, the baker's eyes shut for one blink, BING
    o = []; square(o, t); bl = abs(t - (X('blinked.', L4) + 0.1)) < 0.18
    Hd, M, P = body(o, 'baker', 0, 0, t, NEUTRAL if bl else GRIN, dict(aR=-1.0, eR=1.4, sR=0.2), yaw=0.1)
    if bl: lids(o, Hd)
    sparkler(o, hand_mat(M, 'baker', {**idle(t, 0), 'aR': -1.0, 'eR': 1.4, 'sR': 0.2}, 1) @ T(0, -0.1, 0.1), t)
    return o, close((0, 0), 3.6, 3.1, k_(t, L4, W_NOW4), t, h=2.25), NIGHT, {'flash': .08 * pulse(t, X('blinked.', L4) + .1, .1)}
def s08(t):   # now he owes a rocket as big as a bus: a giant rocket lands next to the baker, a bill on its nose
    o = []; square(o, t); u = eout(k_(t, W_NOW4 - .1, W_NOW4 + .5))
    rocket(o, T(1.8, 14 * (1 - u), -1.0) @ RZ(-0.05), RED, 2.2, 1.0 - u)
    body(o, 'baker', -1.2, 1.2, t, VSHOCK if u > 0.8 else GRIN, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3) if u > 0.8 else None, yaw=0.4)
    if u > 0.8: bill(o, T(-0.6, 3.6, 1.4) @ RZ(0.2), 2.4, 0.4)
    crowd(o, grid(5, 1, 1.6, 1, z0=-4.5, seed=6), t, face=VSHOCK, yaw=0.0, seed=90)
    return o, cam((-0.4, 2.0, 8.4), (0.4, 3.4, -0.5), (-0.3, 2.0, 7.8), (0.4, 3.6, -0.5), k_(t, W_NOW4, L5), fov=54, t=t, shake=0.07 * pulse(t, W_NOW4 + .4, .4)), NIGHT, {'flash': .12 * pulse(t, W_NOW4 + .4, .12)}
def s09(t):   # the mailman sleeps standing up: the mailman asleep on his feet in the snow, mailbag
    o = []; square(o, t); Hd, M, P = body(o, 'mail', 0, 0, t, NEUTRAL, dict(nod=0.4, aL=-0.1, aR=-0.1), yaw=0.15, sleep=True)
    box(o, M @ T(0.55, 0.95, 0.15), 0.25, 0.3, 0.12, C('#7A4D2E'), 0.06, 0.3)
    return o, close((0, 0), 3.9, 3.3, k_(t, L5, W_HE5), t, h=2.1, yaw=0.15), NIGHT, {}
def s10(t):   # he pays for the sparklers: sparklers fizz all around him, coins fly out of his mailbag to the kids
    o = []; square(o, t); Hd, M, P = body(o, 'mail', 0, 0, t, NEUTRAL, dict(nod=0.4), yaw=0.15, sleep=True)
    box(o, M @ T(0.55, 0.95, 0.15), 0.25, 0.3, 0.12, C('#7A4D2E'), 0.06, 0.3)
    for i, a in enumerate([math.pi + j * math.pi / 6 for j in range(7)]):
        x, z = 2.2 * math.cos(a), -0.3 + 1.4 * math.sin(a); mini(o, x, z, 100 + i, t, face=STAR, arms=1.0, yaw=math.atan2(-x, -z)); sparkler(o, T(x * 0.9, 2.6, z * 0.9), t + i)
        u = ((t * 1.8 + i / 7) % 1); coin(o, (0.55 + (x * 0.8 - 0.55) * u, 1.3 + 1.8 * math.sin(math.pi * u), 0.2 + (z * 0.8 - 0.2) * u), u * 8)
    return o, cam((0.5, 4.2, 6.8), (0, 1.5, 0.6), (0.4, 4.0, 6.0), (0, 1.5, 0.6), k_(t, W_HE5, L6), fov=52, t=t), NIGHT, {}
def s11(t):   # so tonight: the whole square from above, everybody stares, nobody blinks
    o = []; square(o, t); folks(o, spots(40, 6, z0=3.0, z1=-10), t, 'tape', 120, fn=lambda i, x, z: dict(face=VSHOCK, yaw=0.3 * math.sin(i)))
    return o, cam((0.5, 6.5, 10.0), (0, 1.5, -3.0), (0.4, 6.0, 9.0), (0, 1.5, -3.0), k_(t, L6, W_EVB6), fov=52, t=t), NIGHT, {}
def s12(t):   # everybody tapes their eyes open: close, a kid sticks tape over his eyes, people behind already taped
    o = []; square(o, t); u = k_(t, W_EVB6 + .2, X('open.', L6))
    mini(o, 0, 0, 7, t, face=VSHOCK if u > 0.6 else WINCE, arms=0.9 * (1 - u) + 0.2)
    H = mhead(0, 0, 7)
    if u > 0.6: tape(o, H)
    else:
        for q in (-1, 1): box(o, H @ T(q * 0.25, 0.4 - 0.2 * u, 0.5), 0.11, 0.035, 0.008, TAPE, 0.005, 0.3, shadow=False)
    folks(o, grid(5, 2, 1.4, 1.4, z0=-2.0, seed=7), t, 'tape', 150)
    return o, close((0, 0), 3.4, 2.9, k_(t, W_EVB6, L7), t, h=2.15), NIGHT, {}
def s13(t):   # but me? I'm a player: low angle, Milo leans back cool with a sparkler, shades
    o = []; square(o, t); P = dict(aR=-1.3, eR=1.0, sR=0.2, aL=-2.5, eL=1.7, sL=0.4, lean=-0.08)
    Hd, M, _ = milo(o, 0, 0, t, SMUG, P, yaw=-0.2, nood=HAM)
    sparkler(o, hand_mat(M, 'milo', {**idle(t), **P}, 1) @ T(0, -0.1, 0.1), t)
    folks(o, grid(5, 1, 1.5, 1, z0=-4.0, seed=8), t, 'tape', 170)
    return o, cam((0.5, 0.9, 5.8), (0, 2.4, 0), (0.4, 1.0, 5.2), (0, 2.45, 0), k_(t, L7, W_PL7), fov=48, t=t), NIGHT, {}
def s14(t):   # players never sleep: close, finger guns, wink
    o = []; square(o, t); milo(o, 0, 0, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1, tilt=0.12), nood=HAMFLAT)
    return o, close((0, 0), 4.0, 3.3, k_(t, W_PL7, N1), t, h=2.25), NIGHT, {}
def s15(t):   # Noodle: "Bro. It's..."
    o = []; square(o, t); return ncu(o, t, N1, W_EIGHT + .2, NIGHT, flat=True)
def s16(t):   # ...eight o'clock.: the clock tower shows eight, the square yawns already
    o = []; square(o, t, tower_kw=dict(h=8.0))
    return o, cam((0.3, 3.0, 4.0), (0, 7.6, TZ), (0.3, 3.4, 2.5), (0, 7.6, TZ), k_(t, W_EIGHT - .2, L9), fov=44, t=t), NIGHT, {}
def s17(t):   # then Mayor Hush rolled in: low angle, the mayor pushes something huge onto the square
    o = []; square(o, t, tower_kw=dict(h=9.0)); x = -3.5 + 3.5 * k_(t, L9 - .2, W_CAN + .3)
    cannon(o, T(x + 3.0, 0, -2.5) @ RY(math.pi / 2), t)
    mayor(o, x, 0.8, t, SMUG, walk(t, 6, 0.3), yaw=math.pi / 2)
    return o, cam((x + 1.6, 1.0, 7.0), (x + 0.8, 2.6, 0.0), (x + 1.6, 1.1, 6.5), (x + 0.8, 2.7, 0.0), k_(t, L9, W_CAN), fov=52, t=t), NIGHT, {}
def s18(t):   # a cannon as big as a house: wide, the cannon dwarfs the houses, the crowd looks up
    o = []; square(o, t, tower_kw=dict(h=9.0)); cannon(o, T(0, 0, -3.0) @ S(1.4), t)
    mayor(o, 2.6, 0.2, t, GRIN, dict(aR=-2.6, sR=0.3), yaw=-0.3)
    folks(o, spots(16, 9, z0=4.0, z1=1.0), t, 'tape', 190, fn=lambda i, x, z: dict(face=VSHOCK, yaw=math.pi))
    return o, cam((0.5, 2.2, 13.0), (0, 4.0, -3.0), (0.4, 2.4, 12.0), (0, 4.4, -3.0), k_(t, W_CAN, L10), fov=56, t=t), NIGHT, {}
def s19(t):   # one sleeper pays him for all of it: close, the mayor rubs his hands, an empty money sack, gold glint
    o = []; square(o, t, tower_kw=dict(h=9.0)); cannon(o, T(-2.5, 0, -5.0), t)
    Hd, M, P = mayor(o, 0, 0, t, SMUG if (t * 4) % 2 < 1 else GRIN, dict(aL=-1.2, eL=1.4, aR=-1.2, eR=1.4, sL=-0.2, sR=-0.2))
    box(o, M @ T(-1.0, 0.45, 0.6), 0.4, 0.45, 0.35, C('#C9A36B'), 0.2, 0.3); box(o, M @ T(-1.0, 0.92, 0.6), 0.2, 0.06, 0.2, C('#8B5A2B'), 0.04, 0.3)
    stars(o, pt(Hd, (0, 0.9, 0.3)), t, 6, 1.4)
    return o, close((0, 0), 4.4, 3.6, k_(t, L10, L11), t, h=2.5, up=0.1), NIGHT, {}
def s20(t):   # so he played a boring song: the mayor on a little stage plays a tiny violin, sad notes float over the crowd
    o = []; square(o, t, tower_kw=dict(h=10.0)); box(o, T(0, 0.4, -1.0), 2.0, 0.4, 1.2, C('#8B4A2B'), 0.05, 0.3)
    Hd, M, P = mayor(o, 0, -1.0, t, NEUTRAL, dict(aL=-1.6, eL=1.6, sL=0.3, aR=-1.2, eR=1.0 + 0.4 * math.sin(t * 6), sR=-0.3), y=0.8)
    violin(o, M @ T(-0.25, 2.55, 0.4) @ RZ(0.9) @ S(0.6))
    for i in range(4): u = ((t * 0.6 + i / 4) % 1); note(o, T(-1.2 + 2.4 * u, 3.4 + 2.0 * u, -0.4) @ S(0.6), C('#9FB6FF'))
    folks(o, spots(16, 10, z0=4.0, z1=1.2), t, 'tape', 210, fn=lambda i, x, z: dict(face=WINCE, yaw=math.pi))
    return o, cam((0.4, 4.6, 8.6), (0, 2.9, -1.0), (0.3, 4.4, 7.8), (0, 2.9, -1.0), k_(t, L11, W_TINY), fov=50, t=t), NIGHT, {'sat': 0.75}
def s21(t):   # ...on a tiny violin: close on the tiny violin under his chin, the bow scraping
    o = []; square(o, t, tower_kw=dict(h=10.0))
    Hd, M, P = mayor(o, 0, 0, t, NEUTRAL, dict(aL=-1.6, eL=1.6, sL=0.3, aR=-1.2, eR=1.0 + 0.5 * math.sin(t * 6), sR=-0.3))
    violin(o, M @ T(-0.25, 2.55, 0.4) @ RZ(0.9) @ S(0.6)); box(o, hand_mat(M, 'mayor', {**idle(t, 0), 'aR': -1.2, 'eR': 1.0 + 0.5 * math.sin(t * 6), 'sR': -0.3}, 1) @ RZ(1.3), 0.012, 0.45, 0.012, WOOD, 0.01, 0.3)
    for i in range(3): u = ((t * 0.6 + i / 3) % 1); note(o, T(-0.5 + 1.2 * u, 3.0 + 1.0 * u, 0.6) @ S(0.4), C('#9FB6FF'))
    return o, close((0, 0), 3.6, 3.0, k_(t, W_TINY, L12), t, h=2.7, yaw=0.1), NIGHT, {'sat': 0.7}
def s22(t):   # the whole square started yawning: everybody's mouth opens wide, heads tip back, even through the tape
    o = []; square(o, t, tower_kw=dict(h=10.5)); k = k_(t, L12, L12 + .6)
    folks(o, spots(36, 11, z0=3.6, z1=-9), t, 'yawn', 230, fn=lambda i, x, z: dict(mode='yawn' if (i % 5) / 5 < k else 'tape', nod=-0.35 * k, arms=0.7 * k * (i % 2)))
    return o, cam((0.5, 4.5, 9.5), (0, 1.8, -2.0), (0.4, 4.2, 8.6), (0, 1.8, -2.0), k_(t, L12, L13), fov=52, t=t), NIGHT, {'sat': 0.8}
def s23(t):   # so I drank seven cocoas: Milo chugs, six empty mugs stacked beside him, eyes huge
    o = []; square(o, t, tower_kw=dict(h=10.5)); P = dict(aR=-2.4, eR=1.6, sR=0.1, lean=-0.12)
    Hd, M, _ = milo(o, 0, 0, t, VSHOCK, P, nood=STAR)
    mug(o, hand_mat(M, 'milo', {**idle(t), **P}, 1) @ T(0, -0.05, 0.15) @ RX(-1.2) @ S(1.4))
    for i in range(int(1 + 6 * k_(t, L13, W_DAN - .2))): mug(o, T(-1.1, 0.0 + 0.48 * i, 0.4) @ S(1.4), full=False)
    return o, close((0, 0), 4.2, 3.5, k_(t, L13, W_DAN), t, h=2.0, yaw=-0.1), NIGHT, {}
def s24(t):   # and Dan dribbled so loud nobody slept: Dan in the middle, the yawners jolt awake
    o = []; square(o, t, tower_kw=dict(h=10.75)); per = 0.45
    body(o, 'dan', 0, 0, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per)}, yaw=0.0); ballp(o, (0.75, drib(t, per), 0.35))
    for i in range(6):
        d = t - (W_DAN + 0.45 * i)
        if 0 < d < 0.4: ring(o, T(0.75, 0.4, 0.35) @ RX(math.pi / 2) @ S(1 + 5 * d), 0.5, C('#FFFFFF'), 0.03, 24, 1.0)
    folks(o, [(2.0 * math.cos(a), 2.0 * math.sin(a) - 1.0) for a in [math.pi + j * math.pi / 10 for j in range(11)]], t, 'tape', 260, fn=lambda i, x, z: dict(face=VSHOCK, jump=0.25 * pulse(t, W_DAN + .45 * (i % 4), .3), yaw=math.atan2(-x, -(z + 1.0))))
    return o, cam((0.5, 2.6, 7.0), (0, 1.6, 0), (0.4, 2.5, 6.2), (0, 1.6, 0), k_(t, W_DAN, HU), fov=50, t=t, shake=0.02), NIGHT, {}
def huss_room(o, t, per=0.45, n=24):
    square(o, t, tower_kw=dict(h=10.8))
    sp = spots(n, 12, z0=3.6, z1=-8, keep=lambda x, z: abs(x) > 1.2 or z < -2)
    folks(o, sp, t, 'tape', 300, fn=lambda i, x, z: dict(face=GRIN if i % 2 else STAR, jump=0.3 * abs(math.sin(t * math.pi / per + i)), arms=0.5))
    for i, (x, z) in enumerate(sp): ballp(o, (x + 0.7, drib(t + 0.05 * i, per), z + 0.4), 0.24)
def s25(t):   # HUSS 1: Dan low angle, dribbling on the beat, fireworks
    o = []; per = 0.45; huss_room(o, t, per)
    body(o, 'dan', 0, 0, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.8, drib(t, per), 0.5), 0.3)
    return o, cam((-0.6, 0.8, 4.2), (0.1, 2.4, 0), (0.5, 0.9, 3.7), (0.1, 2.5, 0), k_(t, HU, HU2), fov=52, t=t), NIGHT, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s26(t):   # HUSS 2: the whole square dribbles, overhead
    o = []; huss_room(o, t, 0.45, 30)
    body(o, 'dan', 0, 0, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / 0.45)}); ballp(o, (0.8, drib(t, .45), 0.5), 0.3)
    return o, cam((2.5, 9.0, 10.0), (0, 1.0, -2.0), (2.2, 8.4, 9.0), (0, 1.0, -2.0), k_(t, HU2, HU3), fov=52, t=t), NIGHT, {}
def s27(t):   # HUSS 3: Milo dribbles too, smooth, Noodle bounces on the ball
    o = []; huss_room(o, t, 0.45, 18); per = 0.45
    milo(o, 0, 0, t, STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.05 * abs(math.sin(t * math.pi / per))}, nood=HAMSHOUT, narms=1.0); ballp(o, (0.8, drib(t, per), 0.5), 0.3)
    return o, close((0, 0), 4.6, 3.8, k_(t, HU3, L14), t, h=2.0), NIGHT, {}
def s28(t):   # then the mayor threw a giant pillow: low angle, the mayor winds up and hurls a huge pillow
    o = []; square(o, t, tower_kw=dict(h=11.0)); u = k_(t, X('threw', L14) - .1, W_A14)
    Hd, M, P = mayor(o, 0, 0, t, YELL, dict(aL=-2.8 + 2.2 * u, aR=-2.8 + 2.2 * u, sL=0.3, sR=0.3, lean=-0.15 + 0.3 * u))
    pillow(o, T(0, 3.9 + 3.0 * u, 0.2 - 4 * u) @ RX(u * 3), 1.0)
    return o, cam((0.5, 0.9, 6.0), (0, 3.0, 0), (0.4, 1.0, 5.4), (0, 3.4, -0.5), k_(t, L14, W_A14), fov=52, t=t), NIGHT, {}
def s29(t):   # a million soft feathers fell like snow: POOF, the pillow bursts over the square, feathers drift down
    o = []; square(o, t, tower_kw=dict(h=11.5)); rayburst(o, (0, 8.0, -2.0), t, W_A14, SNOW, 4.0, 0.4)
    if t < W_A14: pillow(o, T(0, 8.0, -2.0), 1.0)
    feathers(o, t, W_A14, 150, top=9.0, speed=1.2)
    folks(o, spots(24, 13, z0=3.6, z1=-8), t, 'tape', 330, fn=lambda i, x, z: dict(face=WINCE if i % 2 else SAD, nod=-0.2, yaw=math.pi * 0.0))
    return o, cam((0.4, 2.6, 9.0), (0, 4.2, -2.0), (0.3, 2.4, 8.2), (0, 3.6, -2.0), k_(t, W_A14, L15), fov=54, t=t), NIGHT, {'flash': .15 * pulse(t, W_A14, .12)}
def s30(t):   # three hundred people fell asleep: the whole square nods off, row by row, Z's everywhere
    o = []; square(o, t, tower_kw=dict(h=11.75), floor=90); feathers(o, t, W_A14, 70, top=9.0, speed=1.2)
    k = k_(t, L15, W_THEY15)
    folks(o, spots(40, 14, z0=3.6, z1=-10), t, 'sleep', 360, fn=lambda i, x, z: dict(mode='sleep' if (i % 6) / 6 < k else 'tape'))
    return o, cam((0.5, 6.0, 9.5), (0, 1.4, -3.0), (0.4, 5.6, 8.6), (0, 1.4, -3.0), k_(t, L15, W_THEY15), fov=52, t=t), NIGHT, {'sat': 0.85}
def s31(t):   # they snored so loud: low close on a row of snoring faces, Z's flying, the ground shakes
    o = []; square(o, t, tower_kw=dict(h=11.9), floor=60); feathers(o, t, W_A14, 50)
    for i in range(5):
        x = -2.2 + 1.1 * i; folk(o, x, -0.3 * (i % 2), 400 + i, t, 'sleep', jump=0.05 * abs(math.sin(t * 7 + i)))
        zzz(o, (x + 0.2, 2.6, 0.2), t, 1.2, i)
    return o, cam((0.3, 1.9, 4.6), (0, 2.0, 0), (0.3, 1.9, 4.0), (0, 2.0, 0), k_(t, W_THEY15, W_CLOCK15), fov=50, t=t, shake=0.03), NIGHT, {}
def s32(t):   # ...the clock tower fell asleep too: the tower's eyes close, its mouth snores, giant Z's
    o = []; sl = 1.0 if t > X('asleep', W_CLOCK15) else 0.0
    square(o, t, tower_kw=dict(h=11.98, sleep=sl, snore=sl), floor=60); feathers(o, t, W_A14, 40)
    folks(o, spots(14, 15, z0=3.4, z1=0.0), t, 'sleep', 420)
    return o, cam((0.4, 2.0, 7.0), (0, 7.4, TZ), (0.4, 2.6, 5.0), (0, 8.0, TZ), k_(t, W_CLOCK15, HEL), fov=48, t=t, shake=0.02 * sl), NIGHT, {}
def s33(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; square(o, t, show=False, lights_on=False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L16), fov=44, t=t, sway=0), NIGHT, HELLY
def s34(t):   # only I was awake: Milo alone standing among the sleepers, eyes drooping
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1), floor=90)
    folks(o, spots(30, 16, z0=3.4, z1=-9, keep=lambda x, z: abs(x) > 1.0 or z < -1.5), t, 'sleep', 440)
    milo(o, 0, 1.0, t, WINCE, dict(nod=0.15 + 0.1 * math.sin(t * 3)), yaw=0.0, nood=SAD)
    return o, cam((0.5, 3.2, 8.0), (0, 2.0, 0.0), (0.4, 3.0, 7.2), (0, 2.0, 0.0), k_(t, L16, W_ELE), fov=50, t=t), NIGHT, {'sat': 0.8}
def s35(t):   # eleven fifty nine: close on the dial at 11:59, the minute hand ticks
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1), floor=40)
    return o, cam((0.3, 6.6, -6.5), (0, 8.0, TZ), (0.3, 7.0, -8.0), (0, 8.4, TZ), k_(t, W_ELE, N2), fov=46, t=t), NIGHT, {}
def s36(t):   # Noodle: "Bro. The clock..."
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1)); return ncu(o, t, N2, W_CLK2 + .5, NIGHT, flat=True)
def s37(t):   # ...is snoring.: the tower breathes in and out, its mouth snores, Z's as big as cars
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1), floor=60)
    milo(o, -1.2, 1.5, t, SIDEEYE, dict(aR=-1.6, eR=0.0, sR=0.4), yaw=math.pi, nood=HAMFLAT)
    return o, cam((0.6, 2.2, 6.5), (0, 6.4, TZ), (0.5, 2.4, 5.6), (0, 7.0, TZ), k_(t, W_CLK2, L18), fov=52, t=t, shake=0.02), NIGHT, {}
def s38(t):   # the clock fell asleep first!: Milo, STAR face, points up at the tower, light bulb moment
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1), floor=60)
    Hd, M, P = milo(o, 0, 0, t, STAR, dict(aR=-2.7, eR=0.1, sR=0.2, aL=-0.4), yaw=0.0, nood=STAR, narms=1.0)
    rayburst(o, pt(Hd, (0, 0.9, 0)), t, L18 + .2, YEL, 1.4, 0.35)
    return o, cam((0.4, 1.2, 5.4), (0, 2.6, 0), (0.35, 1.3, 4.8), (0, 2.65, 0), k_(t, L18, W_SO18), fov=48, t=t), NIGHT, {'flash': .1 * pulse(t, L18 + .2, .12)}
def s39(t):   # so the clock pays for every firework!: the giant bill flies across the square and slaps onto the tower's face
    o = []; square(o, t, tower_kw=dict(h=11.983, sleep=1, snore=1), floor=60); u = eout(k_(t, W_SO18, W_SO18 + .6))
    bill(o, T(4 * (1 - u), 2.5 + 7.8 * u, 3 - (3 - (TZ + 2.0)) * u) @ RZ(0.6 * (1 - u)), 1.5 + 2.5 * u, 0.6 + 0.6 * u)
    rayburst(o, (0, 9.5, TZ + 2.2), t, W_SO18 + .6, YEL, 2.5, 0.35)
    return o, cam((0.5, 3.2, 3.0), (0, 7.4, TZ), (0.5, 3.6, 1.6), (0, 7.6, TZ), k_(t, W_SO18, L19), fov=48, t=t, shake=0.05 * pulse(t, W_SO18 + .6, .3)), NIGHT, {'flash': .12 * pulse(t, W_SO18 + .6, .12)}
def s40(t):   # the tower coughed up a mountain of coins: COUGH, coins blast out of the tower's mouth into a gold mountain
    o = []; c = pulse(t, W_COUGH, .4); square(o, t, tower_kw=dict(h=11.983, sleep=1, cough=c), floor=40)
    bill(o, T(0, 10.3, TZ + 2.0), 4.0, 1.2); k = k_(t, W_COUGH, W_THE19B)
    for i in range(24):
        u = ((t - W_COUGH) * 1.4 + i / 24) % 1.0
        if t > W_COUGH: coin(o, (0.6 * math.sin(i * 2.3) * u * 4, 5.5 + 2.0 * u - 6.5 * u * u, TZ + 2.0 + 6.0 * u), u * 12, 1.5)
    coin_pile(o, (0, 0, TZ + 6.5), 0.2 + 1.8 * k, 1.6)
    return o, cam((2.0, 3.0, 8.0), (0, 4.0, TZ + 3.0), (1.8, 3.2, 6.8), (0, 4.0, TZ + 3.0), k_(t, L19, W_THE19B), fov=52, t=t, shake=0.06 * c), NIGHT, {}
def s41(t):   # the mayor got nothing: close, the mayor holds his empty sack upside down, CRY, one feather falls out
    o = []; square(o, t, tower_kw=dict(h=11.99, sleep=1), floor=40)
    Hd, M, P = mayor(o, 0, 0, t, CRY, dict(aL=-1.8, eL=0.6, aR=-1.8, eR=0.6, sL=-0.15, sR=-0.15))
    box(o, M @ T(0.3, 4.35, 0.7) @ RX(math.pi) @ RZ(0.3), 0.4, 0.45, 0.3, C('#C9A36B'), 0.2, 0.3)
    feather_(o, T(0.1 * math.sin(t * 3), 2.2 - 1.2 * k_(t, W_THE19B, L20), 1.0) @ RZ(math.sin(t * 4)) @ S(1.5))
    return o, close((0, 0), 4.2, 3.5, k_(t, W_THE19B, L20), t, h=2.6), NIGHT, {'sat': 0.7}
def s42(t):   # I lit the cannon: Milo holds a sparkler to the fuse, it fizzes
    o = []; square(o, t, tower_kw=dict(h=11.999, sleep=1), floor=60); cannon(o, T(0, 0, -2.5), t, fuse=1.0 if t > L20 + .3 else 0.0)
    P = dict(aR=-1.5, eR=0.3, sR=0.1); Hd, M, _ = milo(o, 1.6, 0.9, t, GRIN, P, yaw=-0.9, nood=VSHOCK)
    sparkler(o, hand_mat(M, 'milo', {**idle(t), **P}, 1) @ T(0, -0.1, 0.1) @ RX(-1.2), t)
    return o, cam((3.2, 1.6, 5.0), (0.3, 1.6, -0.6), (2.9, 1.6, 4.5), (0.3, 1.6, -0.6), k_(t, L20, BOOM), fov=50, t=t), NIGHT, {}
def s43(t):   # BOOM! everybody woke up: the cannon fires, the sky fills with fireworks, every sleeper jumps up, STAR faces
    o = []; square(o, t, show=False, tower_kw=dict(h=0.0, sleep=0.0), floor=90); cannon(o, T(0, 0, -6.0) @ S(1.2), t, fire=eout(k_(t, BOOM, BOOM + .6)))
    for i, (x, y) in enumerate(((-5, 12), (4, 13), (0, 16), (-7, 16), (6, 10), (-2, 11), (2, 18), (-4, 19))): burst(o, (x, y, -9), t, BOOM + 0.1 + 0.08 * i, FW[i % len(FW)], 2.2)
    w = t > W_EVB20
    folks(o, spots(30, 17, z0=4.0, z1=-3), t, 'sleep', 470, fn=lambda i, x, z: dict(mode='plain', face=STAR, arms=1.0, jump=0.3 * abs(math.sin(t * 8 + i)), yaw=math.pi) if w else dict(mode='sleep', yaw=math.pi))
    return o, cam((0.3, 3.0, 11.0), (0, 5.0, -6.0), (0.3, 3.1, 10.4), (0, 6.0, -6.0), k_(t, BOOM, L21), fov=58, t=t, shake=0.08 * pulse(t, BOOM, .5)), NIGHT, {'flash': .3 * pulse(t, BOOM, .15)}
def s44(t):   # the bunny had feathers in his ears: the bunny, feathers stuck in his ears, shaking his head
    o = []; square(o, t, tower_kw=dict(h=0.02), floor=60)
    bunny(o, T(0, 0, 0) @ RY(0.3 * math.sin(t * 12)) @ S(1.8), t, face=WINCE, fea=True)
    folks(o, grid(5, 1, 1.5, 1, z0=-2.5, seed=13), t, 'plain', 490, fn=lambda i, x, z: dict(face=GRIN, arms=1.0))
    return o, cam((0.4, 2.0, 5.2), (0, 1.5, 0), (0.3, 1.9, 4.6), (0, 1.5, 0), k_(t, L21, W_CALLED), fov=48, t=t), NIGHT, {}
def s45(t):   # ...and called everybody: the bunny cups his paws
    o = []; square(o, t, tower_kw=dict(h=0.03), floor=60); bunny(o, T(0, 0, 0) @ S(1.9), t, face=YELL, arm=1.0, fea=True)
    return o, cam((0.2, 1.7, 4.6), (0, 1.5, 0), (0.2, 1.6, 4.0), (0, 1.5, 0), k_(t, W_CALLED, PAT), fov=48, t=t), NIGHT, {}
def s46(t):   # PATRYK!: the bunny screams, the feathers blast off his ears, the crowd jumps
    o = []; square(o, t, tower_kw=dict(h=0.04), floor=60); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.0, seed=6), t, face=VSHOCK, jump=0.15 * abs(math.sin(t * 9)), seed=520)
    bunny(o, T(0, 0.4, 0.5) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.1), t, PAT, YEL, 2.2, .5)
    feathers(o, t, PAT, 40, x=(-2, 2), z=(-1, 2), top=4.0, speed=2.5)
    return o, cam((0, 1.5, 4.7), (0, 1.75, 0.5), (0, 1.55, 3.6), (0, 1.75, 0.5), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), NIGHT, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=True):
    square(o, t, tower_kw=dict(h=0.05), floor=120); feathers(o, t, 0.0, 60, speed=0.8)
    if pot: potato(o, T(1.4, 0, 1.0) @ S(1.1), t, 1.)
    milo(o, -1.6, 2.6, t, GRIN, dance(t), nood=HAMSHOUT, narms=1.)
    bunny(o, T(0.0, 0, 3.2) @ S(1.4), t, face=GRIN)
    crowd(o, grid(7, 2, 1.5, 1.4, z0=0.4, seed=3), t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=1., jump=.3 * abs(math.sin(t * 9 + i))), seed=560)
def s47(t):   # we danced in the feathers: the whole square dances, feathers swirl, fireworks
    o = []; party(o, t, pot=False); return o, cam((-.6, 2.8, 9.0), (-0.2, 2.2, 1.0), (.6, 2.8, 8.2), (-0.2, 2.3, 1.0), k_(t, L22, W_POT), fov=54, t=t), NIGHT, {}
def s48(t):   # ...and the potato sang: Papa Frita pops up out of the feather pile
    o = []; square(o, t, tower_kw=dict(h=0.05), floor=120); up = back(k_(t, W_POT - .15, W_POT + .25))
    potato(o, T(0.3, -2.6 * (1 - up), 0.8) @ RY(-0.2), t, .5)
    return o, cam((0.4, 2.4, 7.6), (0.3, 2.2, 0.8), (0.4, 2.4, 7.0), (0.3, 2.3, 0.8), k_(t, W_POT - .1, PAPA), fov=46, t=t), NIGHT, {}
def s49(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 2), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((-.6, 2.5, 8.6), (-0.2, 2.0, 2.0), (.6, 2.5, 7.8), (-0.2, 2.1, 2.0), k_(t, PAPA, PAPA + 1.5), fov=54, t=t), NIGHT, {}
def s50(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 2), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 9.0, 11.0), (0, 1.4, 1.0), (0, 7.6, 10.2), (0, 1.6, 1.0), k_(t, PAPA + 1.5, N3), fov=52, t=t), NIGHT, {}
def s51(t):   # Noodle: "Bro. Happy New Year." (fireworks behind)
    o = []; square(o, t, tower_kw=dict(h=0.06)); return ncu(o, t, N3, X('Year.', N3) + .4, NIGHT, face0=GRIN)
def s52(t):   # and me? I fell asleep at twelve oh one: Milo at the party table, eyelids drop, he tips forward
    o = []; square(o, t, tower_kw=dict(h=0.017), floor=60); table(o, T(0, 0, 1.25)); cake(o, T(0, 0.8, 1.45) @ S(0.45))
    sl = t > W_FELL24 + .2; tip = k_(t, W_FELL24 + .2, W_IN24 + .1)
    milo(o, 0, 0.0, t, WINCE, dict(lean=0.5 * tip, nod=0.3 * tip, aL=-0.3, aR=-0.3), nood=VSHOCK, sleep=sl)
    return o, close((0, 0.4), 4.0, 3.4, k_(t, L24, W_IN24), t, h=2.0), NIGHT, {}
def s53(t):   # ...in the cake: SPLAT, face first in the cake, Z's, Noodle sits on his head
    o = []; square(o, t, tower_kw=dict(h=0.018), floor=60)
    Hd, M, P = milo(o, 0, 0.0, t, NEUTRAL, dict(lean=0.75, nod=0.45, aL=-0.6, aR=-0.6), nood=None, sleep=True)
    hx, hy, hz = pt(Hd); base = hy - 1.15; table(o, T(hx, base - 0.8, hz)); cake(o, T(hx, base, hz) @ S(0.5))
    noodle(o, Hd @ T(0, 0.45, -0.1) @ S(0.55), {'face': HAMFLAT, 'arms': 0.2}, t=t)
    for i in range(6): sph(o, T(hx + 0.6 * math.sin(i * 2.1), hy + 0.1 + 0.3 * abs(math.cos(i)), hz + 0.3 * math.cos(i * 1.3)) @ S(0.08), C('#FFB6D9'), 0.3)
    return o, cam((hx + 0.8, hy + 0.7, hz + 3.6), (hx, hy - 0.2, hz), (hx + 0.7, hy + 0.6, hz + 3.1), (hx, hy - 0.2, hz), k_(t, W_IN24, W_BEC), fov=48, t=t, shake=0.03 * pulse(t, W_IN24 + .1, .3)), NIGHT, {}
def s54(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PAY - .2, s02), (L2 - .08, s03), (W_EV2 - .08, s04), (L3 - .1, s05), (W_SHE - .08, s06), (L4 - .1, s07), (W_NOW4 - .08, s08),
        (L5 - .1, s09), (W_HE5 - .08, s10), (L6 - .1, s11), (W_EVB6 - .08, s12), (L7 - .1, s13), (W_PL7 - .08, s14), (N1 - .1, s15), (W_EIGHT - .1, s16),
        (L9 - .1, s17), (W_CAN - .08, s18), (L10 - .1, s19), (L11 - .1, s20), (W_TINY - .08, s21), (L12 - .1, s22), (L13 - .1, s23), (W_DAN - .08, s24),
        (HU - .08, s25), (HU2 - .08, s26), (HU3 - .08, s27), (L14 - .1, s28), (W_A14 - .08, s29), (L15 - .1, s30), (W_THEY15 - .08, s31),
        (W_CLOCK15 - .1, s32), (HEL - .1, s33), (L16 - .1, s34), (W_ELE - .08, s35), (N2 - .1, s36), (W_CLK2 - .08, s37), (L18 - .1, s38),
        (W_SO18 - .08, s39), (L19 - .1, s40), (W_THE19B - .08, s41), (L20 - .1, s42), (BOOM - .08, s43), (L21 - .1, s44), (W_CALLED - .08, s45),
        (PAT - .08, s46), (L22 - .1, s47), (W_POT - .1, s48), (PAPA - .08, s49), (PAPA + 1.5, s50), (N3 - .1, s51), (L24 - .1, s52), (W_IN24 - .05, s53),
        (W_BEC - .1, s54)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['FALL ASLEEP', '= PAY IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['asleep'], ['firework.'], ['rocket.'], ['boom.'], ['paying.'], ['bus.'], ['sparklers.'], ['open.'], ['player.'], ['sleep.'], ["o'clock."],
               ['house.'], ['violin.'], ['yawning.'], ['cocoas,'], ['pillow.'], ['snow.'], ['too.'], ['nine.'], ['snoring.'], ['first!'], ['coins.'],
               ['nothing.'], ['Boom!'], ['ears'], ['sang.'], ['Happy', 'New', 'Year.'], ['cake.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 39
