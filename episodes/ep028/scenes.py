"""Episode 28: in this town, if you yawn, you swap houses with whoever sees it.
Built on the ep022/ep027 model: big face + crowd + hook text and the rule already happening in frame 1 (FIRST_HIT: the kid behind Milo
yawns, the dog sees it, POOF at 0.3 s: the kid is crammed in the doghouse), ~1.2 s shots, no end card, last shot = first shot (loop).
Nobody yawns (Grandma's nine coffees, the baker's taped eyes, the mailman in the snow, Dan dribbles all night + {huss}); Milo the player
never gets tired. Mayor Hush's endless speech makes everybody yawn: houses swap all over town, the baker gets the doghouse, Grandma the
treehouse, the mayor yawns at Noodle and ends up in the hamster cage ({helly}); Noodle: "I'm the mayor now." Milo keeps the biggest house,
the mayor restarts his speech from the cage, Noodle: "Don't yawn." Too late: the mayor sees Milo yawn, gets the mansion, Milo gets the cage.
The bunny finds him ({patryk}), Mayor Noodle parties in the town hall, Papa Frita sings. Ending: Milo yawns at everybody who walks by his
cage, because... -> line 1. Mayor wins, hero loses, Noodle gets promoted."""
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
BLUE = C('#3B7BE2'); GREEN = C('#2F9E57'); BROWN = C('#6B4226'); CHOC = C('#5A3220'); WOOD = C('#B9814E'); BURNT = C('#2A1A12')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#2FAE5A'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['kidb'] = dict(CHARS['kid1'], shirt=C('#35B862'), hair=C('#1E1E26'), hairstyle='messy', face=GRIN)
CHARS['kidg'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), hair=C('#C7652C'), hairstyle='pony', face=HAPPY)
STYLE['kidb'] = dict(stripe=C('#FFFFFF'))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
DUSK = dict(ENV_GOLD); GREENDAY = dict(ENV_DAY, sunc=hexc('#FFF4DE', 2.4))


# ---------- word times
L1 = X('In'); W_YAWN = X('yawn,'); W_SWAP = X('swap'); W_SEES = X('sees'); L2 = X('Yawn'); W_DOG = X('dog'); W_HOUSE = X('house...'); W_YOU2 = X('you', W_HOUSE)
L3 = X('So'); W_GR = X('Grandma'); W_COF = X('coffees.'); L4 = X('The', W_COF); W_TAPED = X('taped'); L5 = X('The', W_TAPED); W_SNOW = X('snow', L5); L6 = X('And', W_SNOW)
HU = X('Huss!'); L8 = X('But', HU); W_I8 = X('I', L8); L9 = X('Then', W_I8); W_LONG = X('longest'); L10 = X('Two'); W_EVERY = X("Everybody's")
L11 = X('Grandma', W_EVERY); W_BSAW = X('The', L11); P1 = X('Poof.', L11); W_SHE = X('She', P1); L12 = X('He', W_SHE); W_DSAW = X('The', L12); P2 = X('Poof.', L12)
W_THEN = X('Then', P2); L13 = X('Houses', W_THEN); W_BAK2 = X('The', L13); W_GR3 = X('Grandma', W_BAK2); L14 = X('And', W_GR3); W_NOW = X('Now', L14)
HEL = X('What', W_NOW); N1 = X('Bro.', HEL); L17 = X('But', N1); W_KEPT = X('I', X('fresh.', L17)); L18 = X('The', W_KEPT); W_TINY = X('tiny', L18)
L19 = X('Then', W_TINY); W_FROM19 = X('from', L19); N2 = X('Bro.', W_FROM19); L21 = X('Too', N2); W_I21 = X('I', L21); W_MSAW = X('The', W_I21); P3 = X('Poof.', W_MSAW)
L22 = X('He', P3); W_AND22 = X('And', L22); L23 = X('The', W_AND22); PAT = X('Patryk!'); L25 = X('Mayor', PAT); W_EVEN = X('Even', L25); PAPA = X('Papa')
L27 = X('So', PAPA); W_EVB = X('everybody', L27); W_BEC = X('Because...', L27)
FIRST_HIT = 0.3
NIGHT = dict(ENV_GOLD, sunc=hexc('#FFD0A0', 2.3), sky=hexc('#9FA8E8', 1.0))

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def guy(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, g=1.0):
    return person(o, who, who, T(x, 0, z) @ RY(yaw) @ S(g), {**idle(t, x), 'face': face, **(pose or {})}, t)
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)
def scarf(o, Hd):
    box(o, Hd @ T(0, -0.46, 0), 0.36, 0.08, 0.3, RED, 0.06, 0.3); box(o, Hd @ T(0.18, -0.72, 0.3) @ RX(0.15), 0.09, 0.22, 0.04, RED, 0.04, 0.3)
    for k in range(3): box(o, Hd @ T(0.18, -0.6 - 0.1 * k, 0.345), 0.092, 0.018, 0.01, SNOW, 0.005, 0.3, shadow=False)
def mug(o, M, steam=True, t=0.0):
    cyl(o, M @ T(0, 0.02, 0.12) @ S(0.13, 0.17, 0.13), C('#FFFFFF'), 0.5); cyl(o, M @ T(0, 0.19, 0.12) @ S(0.11, 0.01, 0.11), CHOC, 0.6)
    tor(o, M @ T(0.15, 0.03, 0.12) @ RZ(math.pi / 2) @ S(0.07), C('#FFFFFF'), 0.5)
    if steam:
        for i in range(3): sph(o, M @ T(0.03 * math.sin(t * 5 + i), 0.32 + 0.13 * i + 0.05 * ((t * 2 + i * .3) % 1), 0.12) @ S(0.05 + 0.015 * i), SNOW, 0.1, 0.3, shadow=False)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, root=None, g=1.0, sc=False, cup=False):
    M = root if root is not None else T(x, 0, z) @ RY(yaw) @ S(g); P = {**idle(t), 'face': face, **(pose or {})}; Hd = person(o, 'milo', 'milo', M, P, t)
    if sc: scarf(o, Hd)
    if cup: mug(o, hand_mat(M, 'milo', P, 1) @ RX(P.get('eR', 0.16) - P.get('aR', 0.0)) @ T(0, -0.08, -0.12), True, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
CUPP = dict(aR=-0.9, eR=1.1, sR=0.05)
def present(o, M, s=0.3, col=None, rib=None):
    col = col or RED; rib = rib or GOLD
    box(o, M @ T(0, s, 0), s, s, s, col, 0.04, 0.4); box(o, M @ T(0, s, 0), s * 1.02, s * 1.02, s * 0.18, rib, 0.02, 0.6); box(o, M @ T(0, s, 0), s * 0.18, s * 1.02, s * 1.02, rib, 0.02, 0.6)
    for q in (-1, 1): sph(o, M @ T(q * s * 0.3, s * 2.08, 0) @ S(s * 0.3, s * 0.18, s * 0.18), rib, 0.5)
PCOL = [RED, BLUE, C('#35B862'), C('#B45CFF'), C('#FF8A3D'), C('#2CC4C4')]
def poof(o, p, t, t0, s=1.0, dur=0.45):
    """the rule's POOF: a white cloud burst + sparkle rays"""
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = random.Random(int(t0 * 100) + int(p[0] * 7))
    for i in range(12):
        a = r.random() * 6.28; b = r.uniform(-1, 1)
        sph(o, T(p[0] + math.cos(a) * 0.75 * eout(k) * s, p[1] + b * 0.55 * eout(k) * s, p[2] + math.sin(a) * 0.45 * k * s) @ S(0.13 * s * (1 - k * 0.7)), SNOW, 0.2, 0.4 * (1 - k), shadow=False)
    rayburst(o, p, t, t0, YEL, 1.3 * s, dur * 0.8)
def gmini(o, x, z, i, t, g=1.0, yaw=0.0, face=HAPPY, arms=0.0, jump=0.0, nod=0.0, lean=0.0, y=0.0, cap=False, fork=False, gift=None, scratch=0.0, yawn=False, mugh=False):
    """kit.mini + nightcap / fork / held present"""
    r = random.Random(i * 31 + 7); sh = C(r.choice(['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38', '#F4F4F6', '#6BD15A']))
    pa = C(r.choice(['#2E3A5A', '#4A4A55', '#7A4D2E', '#24242E', '#3F6FB0'])); ha = C(r.choice(['#4A2E1A', '#1E1E26', '#C7652C', '#F2D16B', '#6B3E1F', '#E4E4EA', '#8E2E4C']))
    if cap: pa = sh = C(r.choice(['#9FC8FF', '#FFB3C8', '#C9F2B0', '#FFE08A', '#D8C2FF']))        # pajamas
    s = r.uniform(0.94, 1.1) * g
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, pa, 0.08, 0.25)
        a = -2.75 * arms + sw * (1 - arms)
        if gift is not None or (mugh and q > 0): a = -1.1
        if yawn: a = -2.9
        if scratch and q > 0: a = -2.2 + 0.3 * math.sin(t * 20)
        A = R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a)
        box(o, A @ T(0, -0.28, 0), 0.178, 0.3, 0.2, sh, 0.09, 0.3); box(o, A @ T(0, -0.7, 0), 0.155, 0.18, 0.17, SKIN, 0.085, 0.3)
        if fork and q > 0:
            box(o, A @ T(0, -0.95, 0), 0.025, 0.25, 0.025, C('#C9CED8'), 0.01, 0.9)
            for f in (-1, 0, 1): box(o, A @ T(f * 0.04, -1.25, 0), 0.012, 0.07, 0.012, C('#C9CED8'), 0.005, 0.9)
    To = R @ T(0, 0.92, 0) @ RX(lean)
    box(o, To @ T(0, 0.48, 0), 0.45, 0.48, 0.26, sh, 0.1, 0.3)
    if gift is not None: present(o, To @ T(0, 0.38, 0.62), 0.24, PCOL[i % 6])
    H = To @ T(0, 0.98, 0) @ RX(nod) @ T(0, 0.34, 0)
    box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, ha, 0.11, 0.3); box(o, H @ T(0, 0.05, -0.315), 0.398, 0.3, 0.085, ha, 0.08, 0.3)
    if i % 3 == 0: box(o, H @ T(0, -0.2, -0.31), 0.42, 0.5, 0.1, ha, 0.095, 0.35)
    if yawn: sleepy(o, H)
    if mugh: mug(o, To @ T(0.32, 0.25, 0.38), False)
    if cap:
        cone(o, H @ T(0, 0.55, -0.05) @ RX(-0.35) @ S(0.36, 0.55, 0.36), sh, 0.3); sph(o, H @ T(0, 0.98, -0.32) @ S(0.09), SNOW, 0.3)
SMILE = [GRIN, HAPPY, STAR, GIRLLAUGH]
MAD = [ANGRY, YELL, SIDEEYE, WINCE]
def folks(o, spots, t, faces=SMILE, seed=0, yaw=0.0, **kw):
    for i, (x, z) in enumerate(spots):
        d = dict(yaw=yaw + 0.25 * math.sin(i * 2.1), face=faces[(i + seed) % len(faces)]); d.update(kw)
        gmini(o, x, z, i + seed, t, **d)
def snowpiles(o):
    for s in (-1, 1):
        for k in range(-6, 3): sph(o, T(s * (5.0 + 0.6 * math.sin(k * 3.1)), 0.02, k * 5.6 + 1.3) @ S(1.2, 0.22, 1.5), SNOW, 0.2)
def snowman(o, M, melt=0.0, t=0.0):
    h = 1 - melt
    if h > 0.05:
        for (y, r) in ((0.55, 0.6), (1.4, 0.45), (2.05, 0.32)): sph(o, M @ T(0, y * h, 0) @ S(r, r * h, r), SNOW, 0.3)
        box(o, M @ T(0, 2.05 * h, 0.3), 0.035, 0.035, 0.18, C('#FF8A3D'), 0.02, 0.4)
        for q in (-1, 1): sph(o, M @ T(q * 0.11, 2.15 * h, 0.27) @ S(0.04), INK, 0.6)
    ground(o, M @ T(0, 0.04, 0) @ S(0.6 + 0.9 * melt, 0.02, 0.5 + 0.8 * melt), C('#9FD6FF'), gloss=0.9)
    if melt > 0.5: box(o, M @ T(0, 0.08, 0.3), 0.035, 0.035, 0.18, C('#FF8A3D'), 0.02, 0.4)
def sled(o, M, col=None):
    col = col or RED; box(o, M @ T(0, 0.22, 0), 0.45, 0.05, 0.9, col, 0.05, 0.7)
    for s in (-1, 1): box(o, M @ T(s * 0.38, 0.08, 0), 0.03, 0.06, 0.95, C('#C9CED8'), 0.02, 0.9)
def stall(o, x, z, col, ry=0.0):
    M = T(x, 0, z) @ RY(ry)
    box(o, M @ T(0, 0.55, 0), 1.2, 0.55, 0.6, WOOD, 0.05, 0.3); box(o, M @ T(0, 1.12, 0.05), 1.25, 0.05, 0.65, C('#E9D2B0'), 0.03, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 1.15, 1.6, -0.45), 0.06, 1.6, 0.06, WOOD, 0.03, 0.3)
    for k in range(6): box(o, M @ T(-1.05 + 0.42 * k, 2.95, 0.15) @ RX(0.35), 0.21, 0.05, 0.8, col if k % 2 else SNOW, 0.04, 0.3)
    for k in range(5): sph(o, M @ T(-0.9 + 0.45 * k, 2.6, 0.95) @ S(0.08), [RED, YEL, BLUE, C('#3BE07A'), C('#FF6FD8')][k], 0.5, 1.4, shadow=False)
    for k in range(3): mug(o, M @ T(-0.6 + 0.6 * k, 1.17, 0.2), False)
def market(o):
    for i, z in enumerate((-1.0, -5.5, -10.0)):
        stall(o, -2.9, z, [RED, GREEN, BLUE][i], math.pi / 2); stall(o, 2.9, z - 2.2, [GREEN, BLUE, RED][i], -math.pi / 2)
    pine_tree(o, 0, -14.0, 2.2)
    for i in range(14): sph(o, T(math.sin(i * 2.4) * 2.0, 1.4 + i * 0.32, -14.0 + math.cos(i * 2.4) * 0.6) @ S(0.13), [RED, YEL, BLUE][i % 3], 0.5, 1.5, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def dog(o, M, t, col, face=HAM, run=0.0, tug=0.0):
    M = M @ T(0, 0, -0.1 * tug * abs(math.sin(t * 9)))
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.15, 0.3, sz * 0.3) @ RX(math.sin(t * 12 + sx * sz * 1.5) * 0.5 * run) @ T(0, -0.12, 0), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45) @ RZ(0.25 * math.sin(t * 14) * tug)
    box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face); box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3); sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1): box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, BROWN, 0.04, 0.3)
    box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5, h=1.0): return (0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8) * h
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
def chefhat(o, Hd):
    cyl(o, Hd @ T(0, 0.42, 0) @ S(0.36, 0.12, 0.36), SNOW, 0.3); sph(o, Hd @ T(0, 0.72, 0) @ S(0.5, 0.32, 0.5), SNOW, 0.3)
def mailcap(o, Hd):
    box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
def sweater(o, root, g=1.0):
    """ugly Christmas-sweater pattern on Grandma's chest (zigzag + snowflake dots)"""
    M = root @ S(g) @ T(0, 0.92, 0)
    for k in range(7): box(o, M @ T(-0.36 + 0.12 * k, 0.62 + 0.06 * (k % 2), 0.275), 0.05, 0.03, 0.01, RED, 0.01, 0.3, shadow=False)
    for k in range(3): box(o, M @ T(-0.25 + 0.25 * k, 0.35, 0.275), 0.04, 0.04, 0.01, SNOW, 0.01, 0.3, shadow=False)
def scroll(o, M, k=1.0):
    """the rule scroll"""
    box(o, M @ S(1, k, 1), 0.9, 1.2, 0.02, C('#FFF1C9'), 0.02, 0.2, 0.15)
    for q in (-1, 1): cyl(o, M @ T(0, q * 1.22 * k, 0) @ RZ(math.pi / 2) @ S(0.09, 1.0, 0.09), C('#C99A5B'), 0.4)
    for r in range(5): box(o, M @ T(0, (0.75 - 0.35 * r) * k, 0.03), 0.65 - 0.12 * (r % 2), 0.04 * k, 0.005, C('#6B4A2A'), 0.004, 0.2, shadow=False)
    box(o, M @ T(0.45, -0.85 * k, 0.03), 0.18, 0.18 * k, 0.01, RED, 0.02, 0.5, shadow=False)


# ---------- episode props
PINK = C('#F7A6B8'); SKY = C('#9AD3F5'); TAPE = C('#F2EAD0')
def sleepy(o, H, z=0.346):
    """closed, heavy eyes over any head (person or mini)"""
    box(o, H @ T(0, 0.065, z), 0.31, 0.105, 0.004, SKIN, 0.003, 0.3, shadow=False)
    for sx in (-1, 1): box(o, H @ T(sx * 0.13, 0.045, z + 0.006) @ RZ(sx * 0.12), 0.085, 0.014, 0.003, INK, 0.004, 0.2, shadow=False)
YAWNP = dict(aL=-2.9, aR=-2.9, sL=0.35, sR=0.35, eL=0.5, eR=0.5, nod=-0.18)
def yawner(o, who, x, z, t, yaw=0.0, g=1.0, root=None):
    M = root if root is not None else T(x, 0, z) @ RY(yaw) @ S(g)
    Hd = person(o, who, who, M, {**idle(t), 'face': YELL, **YAWNP}, t); sleepy(o, Hd); return Hd
def mayor(o, x, z, t, face=ANGRY, pose=None, yaw=0.0, g=1.0, yawn=False):
    R = T(x, 0, z) @ RY(yaw) @ S(g)
    if yawn: return yawner(o, 'mayor', 0, 0, t, root=R), R
    return person(o, 'mayor', 'mayor', R, {**idle(t), 'face': face, **(pose or {})}, t), R
def doghouse(o, M, col=None):
    col = col or RED; rc = C('#7A3B1F')
    box(o, M @ T(0, 0.04, 0), 1.0, 0.04, 0.85, WOOD, 0.02, 0.3)
    box(o, M @ T(0, 0.95, -0.8), 1.0, 0.95, 0.06, col, 0.04, 0.3)
    for q in (-1, 1):
        box(o, M @ T(q * 0.96, 0.95, 0), 0.06, 0.95, 0.85, col, 0.04, 0.3)
        box(o, M @ T(q * 0.62, 2.25, 0) @ RZ(-q * 0.62), 0.78, 0.07, 0.95, rc, 0.04, 0.3)
        box(o, M @ T(q * 0.82, 0.95, 0.83), 0.16, 0.95, 0.05, col, 0.03, 0.3)
    box(o, M @ T(0, 1.83, 0.83), 1.0, 0.12, 0.05, col, 0.03, 0.3)
    box(o, M @ T(0, 2.05, 0.86), 0.32, 0.09, 0.02, YEL, 0.02, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.18, 2.13, 0.84) @ RZ(q * 0.55), 0.14, 0.04, 0.02, C('#FFFFFF'), 0.01, 0.3)    # bone sign
def in_doghouse(o, who, M, t, face=SAD, col=None):
    doghouse(o, M, col); return guy(o, who, 0, 0, t, face, dict(kL=0.4, kR=0.4, aL=-0.3, aR=-0.3), g=0.62) if False else \
        person(o, who, who, M @ T(0, 0, 0.1) @ S(0.62), {**idle(t), 'face': face, 'kL': 0.3, 'kR': 0.3, 'sL': 0.25, 'sR': 0.25, 'nod': 0.1}, t)
def treehouse(o, M, t=0.0):
    cyl(o, M @ T(0, 1.6, -0.2) @ S(0.38, 1.6, 0.38), BROWN, 0.2)
    sph(o, M @ T(0, 5.6, -2.2) @ S(2.6, 1.6, 1.4), GREEN, 0.3); sph(o, M @ T(1.9, 4.6, -1.6) @ S(1.2, 1.0, 1.0), GREEN, 0.3); sph(o, M @ T(-1.9, 4.7, -1.6) @ S(1.2, 1.0, 1.0), GREEN, 0.3)
    for q in (-1, 1): sph(o, M @ T(q * 1.2, 6.2, -0.8) @ S(1.0, 0.35, 0.9), SNOW, 0.3)
    box(o, M @ T(0, 3.2, 0), 1.6, 0.1, 1.2, WOOD, 0.03, 0.3)
    box(o, M @ T(0, 4.05, -0.6), 1.15, 0.75, 0.5, C('#FFB570'), 0.04, 0.3); box(o, M @ T(0.55, 4.1, -0.08), 0.3, 0.3, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.75, 5.0, -0.6) @ RZ(-q * 0.6), 0.85, 0.06, 0.6, C('#C0392B'), 0.03, 0.3)
    for k in range(4): box(o, M @ T(-0.9, 0.6 + 0.7 * k, 1.1), 0.35, 0.04, 0.04, WOOD, 0.02, 0.3)
    for q in (-1, 1): box(o, M @ T(-0.9 + q * 0.35, 1.6, 1.1), 0.04, 1.6, 0.04, WOOD, 0.02, 0.3)
    for x in (-1.5, 1.5): box(o, M @ T(x, 3.55, 1.1), 0.04, 0.3, 0.04, WOOD, 0.02, 0.3)
    box(o, M @ T(0, 3.8, 1.1), 1.55, 0.04, 0.04, WOOD, 0.02, 0.3)
def bakery(o, M):
    box(o, M @ T(0, 1.6, -0.8), 2.6, 1.6, 0.8, C('#FFE6C4'), 0.05, 0.3)
    box(o, M @ T(0, 0.55, 0.6), 2.0, 0.55, 0.45, WOOD, 0.04, 0.3); box(o, M @ T(0, 1.12, 0.6), 2.05, 0.05, 0.5, C('#E9D2B0'), 0.03, 0.3)
    for k in range(5): sph(o, M @ T(-1.4 + 0.7 * k, 1.3, 0.65) @ S(0.3, 0.15, 0.17), C('#C98A3E'), 0.4)
    for k in range(8): box(o, M @ T(-2.27 + 0.65 * k, 3.35, 0.35) @ RX(0.4), 0.33, 0.05, 0.9, RED if k % 2 else SNOW, 0.04, 0.3)
    box(o, M @ T(0, 4.0, 0.05), 1.3, 0.4, 0.06, C('#FFFFFF'), 0.04, 0.3); sph(o, M @ T(0, 4.0, 0.15) @ S(0.75, 0.28, 0.2), C('#C98A3E'), 0.4)
def mansion(o, x, z, col=None):
    col = col or C('#FFE08A'); house(o, x, z, col, C('#C0392B'), 0.0, w=7.0, h=5.0, d=4.0)
    for q in (-2.6, -0.9, 0.9, 2.6): cyl(o, T(x + q, 2.4, z + 2.25) @ S(0.22, 2.4, 0.22), C('#FFFFFF'), 0.4)
    box(o, T(x, 4.95, z + 2.25), 3.3, 0.12, 0.3, GOLD, 0.04, 0.8)
    for q in (-1, 1):
        for y in (1.5, 3.6): box(o, T(x + q * 1.9, y, z + 2.02), 0.45, 0.55, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.3)
    box(o, T(x, 1.15, z + 2.03), 0.6, 1.15, 0.04, C('#8B4A2B'), 0.03, 0.4); sph(o, T(x + 0.4, 1.15, z + 2.08) @ S(0.06), GOLD, 0.9)
    box(o, T(x, 0.12, z + 2.9), 2.2, 0.12, 0.7, C('#E9E2D0'), 0.03, 0.3)
def podium(o, M, mic=True):
    box(o, M @ T(0, 0.65, 0), 0.55, 0.65, 0.4, WOOD, 0.04, 0.3); box(o, M @ T(0, 0.7, 0.41), 0.4, 0.35, 0.01, RED, 0.02, 0.4)
    sph(o, M @ T(0, 0.75, 0.43) @ S(0.15), GOLD, 0.8)
    if mic: box(o, M @ T(0, 1.45, 0.2) @ RX(-0.4), 0.015, 0.18, 0.015, INK, 0.01, 0.6); sph(o, M @ T(0, 1.62, 0.28) @ S(0.06), C('#444450'), 0.6)
def tophat(o, B, s=1.0):
    cyl(o, B @ T(0, 0.3 * s, 0) @ S(0.34 * s, 0.02 * s, 0.34 * s), INK, 0.5); cyl(o, B @ T(0, 0.52 * s, 0) @ S(0.21 * s, 0.22 * s, 0.21 * s), INK, 0.5)
    cyl(o, B @ T(0, 0.36 * s, 0) @ S(0.215 * s, 0.05 * s, 0.215 * s), RED, 0.5)
def mnood(o, M, t, face=HAM, arms=0.3, hat=True, talk=None):
    """Noodle; with the mayor's top hat once he is Mayor Noodle"""
    f = HAMSHOUT if (talk and talking(t, *talk)) else face
    B = noodle(o, M, {'face': f, 'arms': arms}, t=t)
    if hat: tophat(o, B)
    return B
def cage(o, M, t, spin=0.0):
    box(o, M @ T(0, 0.05, 0), 1.0, 0.05, 0.6, C('#4FA3FF'), 0.04, 0.5)
    for i in range(11): box(o, M @ T(-1.0 + 0.2 * i, 0.6, 0.6), 0.012, 0.55, 0.012, C('#D9DEE8'), 0.01, 0.9)
    for i in range(7): box(o, M @ T(-1.0 + 0.333 * i, 0.6, -0.6), 0.012, 0.55, 0.012, C('#D9DEE8'), 0.01, 0.9)
    box(o, M @ T(0, 1.15, 0), 1.0, 0.02, 0.6, C('#D9DEE8'), 0.01, 0.9)
    W_ = M @ T(-0.5, 0.6, -0.2) @ RZ(-spin)
    tor(o, W_ @ RX(math.pi / 2) @ S(0.5, 0.5, 0.5), C('#FF6FA8'), 0.5)
    for i in range(8): box(o, W_ @ RZ(i * 0.785) @ T(0, 0.25, 0), 0.012, 0.25, 0.012, C('#FF6FA8'), 0.01, 0.5)
    sph(o, M @ T(0.7, 0.14, 0.2) @ S(0.16, 0.08, 0.12), C('#FFE08A'), 0.3)                    # seed bowl
CG = 1.6          # cage scale
def ctable(o, x=0.0, z=0.0):
    box(o, T(x, 0.62, z), 1.75, 0.62, 1.05, WOOD, 0.04, 0.3); box(o, T(x, 1.26, z), 1.8, 0.04, 1.1, C('#E9D2B0'), 0.02, 0.3)
def caged(o, t, who='mayor', face=ANGRY, pose=None, at=(0, 0, 0), spin=0.0, yawn=False, run=False):
    M = T(*at) @ S(CG); cage(o, M, t, spin)
    R = M @ T(0.25, 0.1, 0.05) @ S(0.27)
    P = {**idle(t), 'face': face, **(walk(t, 12, .7) if run else {}), **(pose or {})}
    if yawn: return yawner(o, who, 0, 0, t, root=R)
    return person(o, who, who, R, P, t)
def tmini_houses(o):
    """the town's tiny new homes: doghouses and a birdhouse on the lawns"""
    for i, (x, z) in enumerate(((-2.4, -1.0), (2.4, -1.4), (-2.0, -4.6), (2.2, -5.2))): doghouse(o, T(x, 0, z), [RED, BLUE, C('#35B862'), C('#B45CFF')][i])
def clockface(o, M, t, h=4.0, m=0.0):
    cyl(o, M @ RX(math.pi / 2) @ S(0.5, 0.06, 0.5), C('#FFFFFF'), 0.5); tor(o, M @ RX(math.pi / 2) @ S(0.5, 0.5, 0.5), RED, 0.5)
    for i in range(12): box(o, M @ RZ(i * 0.5236) @ T(0, 0.4, 0.07), 0.015, 0.04, 0.01, INK, 0.005, 0.2)
    box(o, M @ T(0, 0, 0.08) @ RZ(-m * 6.283) @ T(0, 0.17, 0), 0.02, 0.19, 0.01, INK, 0.005, 0.3); box(o, M @ T(0, 0, 0.09) @ RZ(-h * 0.5236) @ T(0, 0.11, 0), 0.03, 0.12, 0.01, RED, 0.005, 0.3)
def street(o, snow=True):
    bright_town(o, winter=True)
    if snow: snowpiles(o)
AWAKE = [VSHOCK, SHOCK, GRIN, VSHOCK]
def swapfx(o, p, t, t0, s=1.2): poof(o, p, t, t0, s)

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.2, seed=3)
DH1 = T(-1.75, 0, -2.4) @ RY(0.35)
def s01(t):   # FRAME 1: Milo's big face, a wide-awake crowd; the kid behind him yawns, the dog sees it: POOF, the kid is crammed in the doghouse
    o = []; street(o); folks(o, P1S[3:], t, AWAKE, mugh=True)
    sw = t >= FIRST_HIT
    if not sw:
        yawner(o, 'kidb', -0.95, -1.0, t, yaw=0.3); dog(o, T(0.75, 0, -1.6) @ RY(-1.1), t, C('#C68642'), SHOCK)
        doghouse(o, DH1)
    else:
        in_doghouse(o, 'kidb', DH1, t, SHOCK if t < .8 else CRY); dog(o, T(-0.95, 0, -1.0) @ RY(0.3), t, C('#C68642'), GRIN)
    swapfx(o, (-0.95, 1.4, -0.8), t, FIRST_HIT, 1.1); swapfx(o, (-1.75, 1.3, -2.0), t, FIRST_HIT + .04, 1.1)
    milo(o, 0.4, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.4, 3.0, 5.9), (0.15, 2.5, 0), (0.35, 2.85, 5.1), (0.15, 2.45, 0), k_(t, -0.2, 1.0), fov=48, t=t), DAY, {'flash': .15 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # you swap houses with whoever sees it: she yawns at her pink house, he sees it at his blue house, POOF, they swap
    o = []; street(o); house(o, -2.3, -3.2, PINK, C('#8E2E4C'), 0.0, w=2.8, h=2.8, d=2.4); house(o, 2.3, -3.2, SKY, C('#34495E'), 0.0, w=2.8, h=2.8, d=2.4)
    folks(o, grid(5, 2, 1.5, 1.4, z0=-1.9, seed=4), t, AWAKE, seed=4, mugh=True)
    tp = W_SEES + .12; pa, pb = (-1.6, -1.0), (1.6, -1.0)
    if t < tp:
        yawner(o, 'adult2', *pa, t, yaw=0.3)
        guy(o, 'adult1', *pb, t, SHOCK if t > W_SEES - .3 else NEUTRAL, dict(aR=-1.6, eR=0.1, sR=0.1) if t > W_SEES - .3 else {}, yaw=-0.5)
    else:
        guy(o, 'adult2', *pb, t, SHOCK, dict(aL=-0.6, aR=-0.6), yaw=-0.3); guy(o, 'adult1', *pa, t, WINCE, dict(aL=-0.6, aR=-0.6), yaw=0.3)
    swapfx(o, (pa[0], 1.6, pa[1] + .3), t, tp); swapfx(o, (pb[0], 1.6, pb[1] + .3), t, tp + .03)
    return o, cam((0, 2.5, 6.2), (0, 2.0, -1.2), (0, 2.4, 5.4), (0, 2.0, -1.2), k_(t, W_SWAP, L2), fov=50, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s03(t):   # yawn once, and the dog...: a kid yawns, the dog beside him stares, ears up
    o = []; street(o); yawner(o, 'kidg', -0.45, 0, t, yaw=0.2)
    dog(o, T(0.8, 0, 0.3) @ RY(-1.2), t, C('#C68642'), SHOCK if t > W_DOG - .1 else HAM)
    return o, cam((0.3, 1.9, 4.6), (0.1, 1.5, 0), (0.2, 1.9, 4.0), (0.1, 1.55, 0), k_(t, L2, W_HOUSE), fov=48, t=t), DAY, {}
def s04(t):   # ...gets your house, you get his: POOF; the dog waves from the kid's window, the kid is stuck in the doghouse
    o = []; street(o); tp = W_HOUSE + .05; house(o, 1.6, -3.0, PINK, C('#8E2E4C'), 0.0, w=2.8, h=2.8, d=2.4)
    if t < tp: yawner(o, 'kidg', -0.45, 0, t, yaw=0.2); dog(o, T(0.8, 0, 0.3) @ RY(-1.2), t, C('#C68642'), SHOCK); doghouse(o, T(-1.6, 0, -1.2) @ RY(0.3))
    else:
        in_doghouse(o, 'kidg', T(-1.6, 0, -1.2) @ RY(0.3), t, CRY if t > W_YOU2 else SHOCK)
        dog(o, T(1.6, 0.0, -1.55) @ RY(-0.2), t, C('#C68642'), GRIN)
        box(o, T(1.6, 0.08, -1.3), 0.6, 0.08, 0.4, C('#C0392B'), 0.02, 0.3)    # welcome mat
    swapfx(o, (-0.3, 1.3, 0.3), t, tp); swapfx(o, (1.6, 1.2, -1.4), t, tp + .03)
    return o, cam((0.1, 2.5, 6.6), (0, 1.4, -1.0), (0.1, 2.4, 5.9), (0, 1.4, -1.0), k_(t, W_HOUSE, L3), fov=50, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s05(t):   # so nobody yawns: overhead, the whole street wide awake with coffee
    o = []; street(o); folks(o, grid(8, 5, 1.6, 1.55, z0=1.5, seed=9), t, AWAKE, seed=9, mugh=True)
    return o, cam((0, 10.0, 9.5), (0, 1.0, -2.0), (0, 8.6, 8.0), (0, 1.0, -2.0), k_(t, L3 - .2, W_GR), fov=50, t=t), DAY, {}
def s06(t):   # Grandma drinks nine coffees: she gulps, nine empty cups on a table, her eyes huge
    o = []; street(o); sip = 0.5 + 0.5 * math.sin(t * 9); P = dict(aR=-1.0 - 0.9 * sip, eR=1.2 + 0.7 * sip, sR=0.05, tilt=0.03 * math.sin(t * 40))
    guy(o, 'granny', 0, 0, t, VSHOCK, P); mug(o, hand_mat(T(0, 0, 0), 'granny', {**idle(t, 0), **P}, 1) @ RX(P['eR'] - P['aR']) @ T(0, -0.08, -0.12), True, t)
    box(o, T(-1.15, 0.5, 0.4), 0.55, 0.5, 0.45, WOOD, 0.04, 0.3)
    n = 1 + int(8 * cl((t - W_GR) / (W_COF - W_GR + .2)))
    for k in range(n): mug(o, T(-1.45 + 0.3 * (k % 3), 1.0 + 0.4 * (k // 3), 0.25), False)
    return o, cam((0.1, 2.2, 4.8), (-0.3, 1.8, 0), (0.0, 2.2, 4.2), (-0.3, 1.85, 0), k_(t, W_GR, L4), fov=48, t=t, shake=0.015), DAY, {}
def tape(o, Hd):
    for q in (-1, 1):
        box(o, Hd @ T(q * 0.15, 0.2, 0.352) @ RZ(q * 1.2), 0.11, 0.032, 0.004, TAPE, 0.003, 0.3, shadow=False)
def s07(t):   # the baker sleeps with his eyes taped open: standing at his bakery, snoring, head nodding, eyes taped wide
    o = []; street(o); bakery(o, T(0, 0, -2.6)); nod = 0.15 + 0.12 * math.sin(t * 3)
    Hd = guy(o, 'baker', 0, 0, t, VSHOCK, dict(nod=nod, aL=-0.1, aR=-0.1)); chefhat(o, Hd)
    if t > W_TAPED - .1: tape(o, Hd)
    for i in range(3): sph(o, T(0.5 + 0.25 * i, 3.0 + 0.3 * i + 0.1 * math.sin(t * 3 + i), 0.3) @ S(0.06 + 0.03 * i), C('#BFE8FF'), 0.6, 0.4, shadow=False)
    return o, cam((0.2, 2.3, 4.8), (0, 2.0, 0), (0.1, 2.3, 4.0), (0, 2.05, 0), k_(t, L4, L5), fov=48, t=t), DAY, {}
def s08(t):   # ...taped open: extreme close-up of the taped eyes
    o = []; street(o); bakery(o, T(0, 0, -2.6)); Hd = guy(o, 'baker', 0, 0, t, VSHOCK, dict(nod=0.05 * math.sin(t * 3))); chefhat(o, Hd); tape(o, Hd)
    return o, close((0, 0), 2.6, 2.2, k_(t, W_TAPED, L5), t, h=2.45, up=0.0), DAY, {}
def s09(t):   # the mailman stands in the snow to stay awake: up to his knees in a snow pile, snowing
    o = []; street(o); sh = 0.03 * math.sin(t * 45)
    Hd = guy(o, 'mail', 0, 0, t, WINCE, dict(aL=-0.2, aR=-0.2, sL=-0.05, sR=-0.05, tilt=sh)); mailcap(o, Hd)
    sph(o, T(0, 0.15, 0) @ S(1.3, 0.75, 1.1), SNOW, 0.2); sph(o, T(0, 2.85, 0) @ S(0.42, 0.12, 0.4), SNOW, 0.2)
    for i in range(40): sph(o, T(math.sin(i * 7.1) * 2.6, 0.3 + ((i * 0.4 - t * 0.9) % 4.5), math.cos(i * 3.3) * 1.6) @ S(0.04), SNOW, 0.2, 0.5, shadow=False)
    return o, cam((0.4, 2.3, 5.0), (0, 1.7, 0), (0.3, 2.3, 4.3), (0, 1.75, 0), k_(t, L5, W_SNOW), fov=48, t=t), GLOOM, {}
def s10(t):   # ...to stay awake: close, teeth chattering, icicles
    o = []; street(o); sh = 0.03 * math.sin(t * 50)
    Hd = guy(o, 'mail', 0, 0, t, WINCE if (t * 6) % 2 < 1 else VSHOCK, dict(aL=-0.2, aR=-0.2, tilt=sh)); mailcap(o, Hd)
    sph(o, T(0, 0.15, 0) @ S(1.3, 0.75, 1.1), SNOW, 0.2); sph(o, T(0, 2.85, 0) @ S(0.42, 0.12, 0.4), SNOW, 0.2)
    for i in range(30): sph(o, T(math.sin(i * 7.1) * 2.0, 0.3 + ((i * 0.4 - t * 0.9) % 4.0), math.cos(i * 3.3) * 1.2 + 0.5) @ S(0.035), SNOW, 0.2, 0.5, shadow=False)
    return o, close((0, 0), 3.3, 2.9, k_(t, W_SNOW, L6), t, h=2.0, shake=0.02), GLOOM, {}
def s11(t):   # and Dan dribbles all night long: dusk, under a lamp, the moon up
    o = []; street(o); per = 0.42; x = -1.0 + 0.9 * (t - L6)
    guy(o, 'dan', x, 0, t, VSHOCK, {**walk(t, 7, .3), 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'lean': 0.1}, yaw=0.5)
    ballp(o, (x + 0.85, drib(t, per), 0.4)); sph(o, T(2.5, 7.5, -12) @ S(0.9), C('#FFF4C8'), 0.2, 1.5, shadow=False)
    return o, cam((x + 0.6, 2.1, 4.6), (x, 1.8, 0), (x + 0.4, 2.1, 4.0), (x, 1.85, 0), k_(t, L6, HU), fov=48, t=t), NIGHT, {}
def s12(t):   # huss: low angle Dan, the wide-awake crowd bounces
    o = []; street(o); per = 0.45
    guy(o, 'dan', 0, 0, t, VSHOCK if (t / per) % 2 < 1 else STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3})
    ballp(o, (0.8, drib(t, per), 0.5))
    folks(o, grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9), t, AWAKE, seed=9, arms=1.0, jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 4.8), (0.1, 1.9, 0), (0.6, 0.8, 4.3), (0.1, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), NIGHT, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s13(t):   # huss from above: the whole street dribbles all night
    o = []; street(o); per = 0.45; sp = grid(6, 5, 1.9, 1.8, z0=1, seed=9)
    for i, (x, z) in enumerate(sp):
        gmini(o, x, z, i, t, face=AWAKE[i % 4], arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.4)
        ballp(o, (x + 0.75, drib(t, per), z + 0.4))
    return o, cam((0, 11, 8.5), (0, 0.8, -1.8), (0, 9.5, 7.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=52, t=t), NIGHT, {}
def s14(t):   # but players never get tired: Milo struts down the street at sunrise (moving shot, no pause)
    o = []; street(o); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    folks(o, [(-1.8, z - 1.5), (1.9, z - 2.6), (-1.6, z - 4.0)], t, [SAD, WINCE], seed=30, yawn=False, nod=0.3)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_I8), fov=50, t=t), DUSK, {}
def s15(t):   # I stayed up all night, fresh: low angle, finger gun, the chain shines
    o = []; street(o); milo(o, 0, 0, t, SMUG if t < X('fresh.', L8) else GRIN, dict(aL=-1.5, eL=0.1, sL=-0.2, lean=-0.06), nood=HAM)
    rayburst(o, (0.0, 2.9, 0.6), t, X('fresh.', L8), GOLD, 1.2, .35)
    return o, cam((-0.4, 1.0, 4.6), (0.1, 2.2, 0), (0.3, 1.1, 4.0), (0.1, 2.25, 0), k_(t, W_I8, L9), fov=48, t=t), DUSK, {}
POD = T(0, 0, -1.0)
def s16(t):   # then Mayor Hush gave the longest speech: low angle, mayor at his podium yelling into the mic
    o = []; street(o); podium(o, POD @ T(0, 0, 0.7)); mayor(o, 0, -1.0, t, YELL if talking(t, L9, L10) else GRIN, dict(aR=-2.0, eR=0.6, sR=0.1))
    return o, cam((0.6, 0.9, 4.6), (0, 2.6, -1.0), (0.4, 1.0, 3.9), (0, 2.7, -1.0), k_(t, L9, W_LONG), fov=52, t=t), DAY, {}
def s17(t):   # ...in history: wide, the whole town in rows facing the podium
    o = []; street(o); podium(o, T(0, 0, -5.3)); mayor(o, 0, -6.0, t, YELL if talking(t, W_LONG, L10) else GRIN, dict(aR=-2.0, eR=0.6), yaw=0.0)
    folks(o, grid(7, 4, 1.4, 1.4, z0=1.5, seed=12), t, [NEUTRAL, SAD, WINCE], seed=12, yaw=math.pi)
    return o, cam((0.6, 3.4, 6.8), (0, 2.0, -4.0), (0.4, 3.2, 6.0), (0, 2.0, -4.0), k_(t, W_LONG, L10), fov=48, t=t), DAY, {}
def s18(t):   # two hours about snow: the mayor holds a snowball, a big clock spins two hours
    o = []; street(o); podium(o, POD @ T(0, 0, 0.7)); mayor(o, 0, -1.0, t, YELL if talking(t, L10, W_EVERY) else HAPPY, dict(aR=-2.4, eR=0.3, sR=0.2))
    sph(o, T(0.85, 3.6, -0.7) @ S(0.22), SNOW, 0.3)
    k = cl((t - L10) / (W_EVERY - L10)); clockface(o, T(-1.3, 3.6, 0.4) @ S(1.1), t, 4 + 2 * k, 24 * k)
    return o, cam((0.2, 2.8, 4.8), (0, 2.8, -0.6), (0.1, 2.8, 4.2), (0, 2.8, -0.6), k_(t, L10, W_EVERY), fov=50, t=t), DAY, {}
def s19(t):   # everybody's eyes got heavy: a row of heads drooping, eyes closing
    o = []; street(o); k = k_(t, W_EVERY, L11 - .2)
    for i, x in enumerate((-1.3, 0.0, 1.3)):
        gmini(o, x, -0.4 * abs(x), i + 120, t, face=[NEUTRAL, SAD, NEUTRAL][i], nod=0.25 * k + 0.05 * math.sin(t * 3 + i), yawn=k > 0.4 + 0.15 * i)
    return o, cam((0, 2.3, 4.6), (0, 2.1, 0), (0, 2.25, 4.0), (0, 2.05, 0), k_(t, W_EVERY, L11), fov=48, t=t), DAY, {'sat': 0.85}
def s20(t):   # Grandma yawned: big yawn
    o = []; street(o); yawner(o, 'granny', 0, 0, t)
    return o, close((0, 0), 3.5, 3.0, k_(t, L11, W_BSAW), t, h=2.05), DAY, {}
def s21(t):   # the baker saw it: points at her, shocked
    o = []; street(o); bakery(o, T(0.4, 0, -3.4)); Hd = guy(o, 'baker', 0, 0, t, VSHOCK, dict(aR=-1.6, eR=0.05, sR=0.1), yaw=-0.3); chefhat(o, Hd)
    return o, close((0, 0), 3.6, 3.1, k_(t, W_BSAW, P1), t, h=2.05, yaw=-0.25), DAY, {}
def s22(t):   # POOF: Grandma behind the bakery counter, the baker gone
    o = []; street(o); tp = P1 + .03; bakery(o, T(0, 0, -1.2))
    if t > tp: guy(o, 'granny', 0, -0.6, t, SHOCK if t < W_SHE + .2 else SIDEEYE, dict(aL=-0.6, aR=-0.6))
    else: Hd = guy(o, 'baker', 0, -0.6, t, VSHOCK, {}); chefhat(o, Hd)
    swapfx(o, (0, 2.0, 0.0), t, tp, 1.3)
    return o, cam((0.4, 2.4, 5.4), (0, 1.9, -0.6), (0.3, 2.3, 4.6), (0, 1.9, -0.6), k_(t, P1, L12), fov=48, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s23(t):   # he yawned. the dog saw it.
    o = []; street(o); Hd = yawner(o, 'baker', -0.4, 0, t, yaw=0.2); chefhat(o, Hd)
    dog(o, T(0.9, 0, 0.4) @ RY(-1.2), t, C('#C68642'), SHOCK if t > W_DSAW else HAM)
    return o, cam((0.3, 1.9, 4.8), (0.1, 1.55, 0), (0.2, 1.9, 4.1), (0.1, 1.6, 0), k_(t, L12, P2), fov=48, t=t), DAY, {}
def s24(t):   # POOF: the baker crammed in the doghouse, chef hat and all
    o = []; street(o); tp = P2 + .03; M = T(0, 0, -0.2)
    if t > tp: Hd = in_doghouse(o, 'baker', M, t, SHOCK); chefhat(o, Hd)
    else: doghouse(o, M); dog(o, T(0, 0, 0.6), t, C('#C68642'), HAM)
    swapfx(o, (0, 1.3, 0.6), t, tp, 1.2)
    return o, cam((0.3, 2.1, 4.4), (0, 1.3, 0), (0.2, 2.0, 3.8), (0, 1.3, 0), k_(t, P2, W_THEN + .3), fov=48, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s25(t):   # then everybody yawned at once: wide, the whole crowd stretches and yawns
    o = []; street(o); folks(o, grid(7, 4, 1.5, 1.5, z0=0.5, seed=19), t, [YELL], seed=19, yawn=True)
    return o, cam((0, 3.4, 8.6), (0, 2.0, -1.5), (0, 3.0, 7.4), (0, 2.0, -1.5), k_(t, W_THEN + .3, L13), fov=50, t=t), DAY, {}
HOUSES = [(s * 7.3, k * 5.6) for k in range(-5, 2) for s in (-1, 1)]
def s26(t):   # houses swapped everywhere: poofs all down the street, people popping from door to door
    o = []; street(o); folks(o, grid(6, 3, 1.6, 1.6, z0=2.0, seed=15), t, [SHOCK, SCARED, WINCE], seed=15, arms=0.6)
    for i, (x, z) in enumerate(HOUSES): poof(o, (x, 2.0, z), t, L13 + 0.06 * (i % 7) + 0.25 * (i // 7) + .05, 2.4, 0.5)
    return o, cam((0.3, 6.0, 15.0), (0, 2.0, -5), (0.2, 6.6, 14.0), (0, 2.0, -5), k_(t, L13, W_BAK2), fov=54, t=t, shake=0.04), DAY, {}
def s27(t):   # the baker got the doghouse
    o = []; street(o); Hd = in_doghouse(o, 'baker', T(0, 0, 0), t, CRY); chefhat(o, Hd)
    dog(o, T(1.4, 0, -2.6), t, C('#C68642'), GRIN); bakery(o, T(1.0, 0, -5.0))
    return o, cam((0.2, 1.9, 4.2), (0, 1.3, 0), (0.1, 1.8, 3.5), (0, 1.3, 0), k_(t, W_BAK2, W_GR3), fov=48, t=t), DAY, {}
def s28(t):   # Grandma got the treehouse: up on the platform, coffee in hand
    o = []; street(o); treehouse(o, T(0, 0, 0)); P = dict(aR=-1.0, eR=1.2, sR=0.05)
    guy(o, 'granny', 0.2, 0.3, t, SIDEEYE, P, g=1.0) if False else person(o, 'granny', 'granny', T(0.3, 3.3, 0.6), {**idle(t), 'face': SIDEEYE, **P}, t)
    return o, cam((0.6, 5.2, 7.4), (0.1, 4.6, 0), (0.4, 5.2, 6.6), (0.1, 4.7, 0), k_(t, W_GR3, L14), fov=50, t=t), DAY, {}
def s29(t):   # and the mayor yawned at Noodle: the mayor yawns at the podium, Noodle on it stares
    o = []; street(o); podium(o, POD @ T(0, 0, 0.7), mic=False); mayor(o, -0.3, -1.0, t, yawn=True)
    mnood(o, T(0.25, 1.3, -0.05) @ S(1.1), t, VSHOCK if t > X('Noodle.', L14) - .1 else HAM, 0.3, hat=False)
    return o, cam((0.5, 2.6, 5.0), (0, 2.3, -0.6), (0.4, 2.5, 4.2), (0, 2.3, -0.6), k_(t, L14, W_NOW), fov=50, t=t), DAY, {}
CAGE_AT = (0, 1.3, 0)
def s30(t):   # now he lived in a hamster cage: POOF, a tiny mayor in Noodle's cage on the podium
    o = []; street(o); tp = W_NOW + .03; ctable(o)
    if t > tp: caged(o, t, 'mayor', ANGRY if t < X('cage.', W_NOW) else YELL, at=CAGE_AT, run=True, spin=t * 10)
    else: mayor(o, 0, -1.0, t, yawn=True)
    swapfx(o, (0, 2.2, 0.5), t, tp, 1.4)
    return o, cam((0.3, 2.4, 4.4), (0, 1.9, 0), (0.2, 2.3, 3.4), (0, 1.9, 0), k_(t, W_NOW, HEL), fov=48, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s31(t):   # {helly}: deadpan extreme close-up of Noodle
    o = []; street(o, False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, N1), fov=44, t=t, sway=0), DAY, HELLY
def s32(t):   # Noodle: Bro. I'm the mayor now. (puts on the mayor's top hat)
    o = []; street(o); hat = t > X('mayor', N1) - .2
    mnood(o, T(0, 1.8, 0), t, GRIN if hat else HAM, 0.6, hat=hat, talk=(N1, L17 - .2))
    return o, cam((0.1, 2.3, 2.3), (0, 2.2, 0), (0.05, 2.3, 1.9), (0, 2.2, 0), k_(t, N1 - .1, L17), fov=46, t=t), DAY, {}
MANS = (0, -4.5)
def s33(t):   # but I stayed fresh: Milo smirks, the only one awake
    o = []; street(o); milo(o, 0, 0, t, SMUG, dict(aL=-0.4, sL=0.3, lean=-0.05), nood=None)
    return o, close((0, 0), 3.5, 3.0, k_(t, L17, W_KEPT), t, h=2.05), DUSK, {}
def s34(t):   # I kept the biggest house in town: Milo in front of his mansion, arms wide
    o = []; street(o); mansion(o, *MANS); milo(o, 0, 0.5, t, GRIN, dict(aL=-2.3, aR=-2.3, sL=0.5, sR=0.5), nood=None)
    return o, cam((0.3, 1.8, 8.6), (0, 3.0, -2.5), (0.2, 1.8, 7.6), (0, 3.0, -2.5), k_(t, W_KEPT, L18), fov=52, t=t), DUSK, {}
def s35(t):   # the whole town glared at me: angry tired faces turn to the camera
    o = []; street(o); turn = k_(t, L18, L18 + .4)
    for i, (x, z) in enumerate(grid(7, 4, 1.4, 1.5, z0=-1.0, seed=13)):
        gmini(o, x, z, i + 130, t, face=[ANGRY, SIDEEYE][i % 2] if turn > .5 else NEUTRAL, yaw=(1 - turn) * (1.4 if i % 2 else -1.4) + 0.15 * math.sin(i))
    return o, cam((0, 2.6, 6.0), (0, 2.1, -1.0), (0, 2.4, 4.4), (0, 2.1, -1.0), k_(t, L18, W_TINY), fov=48, t=t), DAY, {}
def s36(t):   # ...from their tiny houses: people crammed in doghouses glare from the lawns
    o = []; street(o)
    for i, (x, z) in enumerate(((-1.3, 0.0), (1.3, -0.6), (-0.2, -2.6))):
        in_doghouse(o, ['adult1', 'kidg', 'adult2'][i], T(x, 0, z) @ RY(-0.2 * x), t, [ANGRY, SIDEEYE, YELL][i], [RED, BLUE, C('#35B862')][i])
    return o, cam((0.2, 2.6, 6.2), (0, 1.3, -1.0), (0.1, 2.4, 5.4), (0, 1.3, -1.0), k_(t, W_TINY, L19), fov=48, t=t), DAY, {}
def s37(t):   # then the mayor started his speech again: tiny mayor yells through the bars
    o = []; street(o); ctable(o); caged(o, t, 'mayor', YELL if talking(t, L19, W_FROM19 + .5) else ANGRY, dict(aR=-2.2, eR=0.5), at=CAGE_AT)
    return o, cam((0.3, 2.3, 2.6), (0.4, 1.95, 0), (0.2, 2.25, 2.1), (0.5, 1.95, 0), k_(t, L19, W_FROM19), fov=46, t=t), DAY, {}
def s38(t):   # ...from his cage: Milo in front, eyelids heavy, the cage on the podium behind
    o = []; street(o); ctable(o, 0, -2.5); caged(o, t, 'mayor', YELL, dict(aR=-2.2, eR=0.5), at=(0, 1.3, -2.5))
    Hd = milo(o, 0.3, 0.4, t, NEUTRAL, dict(nod=0.15 + 0.08 * math.sin(t * 4)), nood=HAM)
    if t > W_FROM19 + .3: sleepy(o, Hd)
    return o, cam((0.6, 2.4, 4.6), (0.1, 2.0, -0.6), (0.5, 2.3, 4.0), (0.1, 2.0, -0.6), k_(t, W_FROM19, N2), fov=48, t=t), DUSK, {}
def s39(t):   # Noodle (top hat): Bro. Don't yawn.
    o = []; street(o); mnood(o, T(0, 1.8, 0), t, HAMFLAT, 0.4, talk=(N2, L21 - .2))
    return o, cam((0.1, 2.3, 2.3), (0, 2.2, 0), (0.05, 2.25, 1.85), (0, 2.2, 0), k_(t, N2 - .1, L21), fov=46, t=t), DUSK, {}
def s40(t):   # too late. I yawned.: Milo's huge yawn
    o = []; street(o); Hd = yawner(o, 'milo', 0, 0, t) if t > W_I21 - .2 else milo(o, 0, 0, t, WINCE, dict(nod=0.15), nood=None)
    return o, close((0, 0), 3.3, 2.8, k_(t, L21, W_MSAW), t, h=2.1), DUSK, {}
def s41(t):   # the mayor saw it: tiny mayor in the cage, evil grin, points
    o = []; street(o); ctable(o); caged(o, t, 'mayor', GRIN, dict(aR=-1.6, eR=0.05, sR=0.1), at=CAGE_AT)
    return o, cam((0.5, 2.1, 2.4), (0.5, 1.95, 0), (0.45, 2.05, 1.9), (0.5, 1.95, 0), k_(t, W_MSAW, P3), fov=46, t=t), DUSK, {}
def s42(t):   # POOF: flash, the swap
    o = []; street(o); tp = P3 + .03; ctable(o)
    if t < tp: caged(o, t, 'mayor', GRIN, at=CAGE_AT)
    else: caged(o, t, 'milo', SHOCK, dict(aL=-2.5, aR=-2.5, sL=.35, sR=.35), at=CAGE_AT)
    swapfx(o, (0.4, 1.9, 0.6), t, tp, 1.4); rayburst(o, (0.4, 1.9, 0.7), t, tp, GOLD, 2.4, .4)
    return o, cam((0.4, 2.2, 3.4), (0.4, 1.9, 0), (0.4, 2.15, 3.0), (0.4, 1.9, 0), k_(t, P3, L22), fov=48, t=t, shake=0.07 * pulse(t, tp, .4)), DUSK, {'flash': .35 * pulse(t, tp, .15)}
def s43(t):   # he got my big house: the mayor dances in front of the mansion
    o = []; street(o); mansion(o, *MANS); mayor(o, 0, 0.5, t, STAR, dance(t, 0, STAR))
    return o, cam((0.3, 1.6, 8.6), (0, 3.0, -2.5), (0.2, 1.7, 7.8), (0, 3.0, -2.5), k_(t, L22, W_AND22), fov=52, t=t), DUSK, {}
def s44(t):   # and I got the hamster cage: tiny Milo in the cage, sad, the wheel creaking
    o = []; street(o); ctable(o); caged(o, t, 'milo', SAD, dict(nod=0.2, aL=-0.1, aR=-0.1), at=CAGE_AT, spin=t * 0.6)
    return o, cam((0.5, 2.3, 2.8), (0.45, 1.85, 0), (0.45, 2.15, 2.1), (0.45, 1.85, 0), k_(t, W_AND22, L23), fov=46, t=t), GLOOM, {'sat': 0.8}
def s45(t):   # the bunny found me first: bunny peeks into the cage
    o = []; street(o); ctable(o); caged(o, t, 'milo', SHOCK, {}, at=CAGE_AT)
    ear = k_(t, L23 + .2, L23 + .5); bunny(o, T(-1.0, 1.3, 1.6) @ RY(0.5) @ S(1.4 + 0.2 * ear), t, face=HAM if ear < .5 else SHOCK)
    return o, cam((0.2, 2.3, 4.4), (-0.1, 1.9, 0.6), (0.1, 2.3, 3.8), (-0.1, 1.9, 0.6), k_(t, L23, PAT), fov=46, t=t), DAY, {}
def s46(t):   # PATRYK: the bunny screams
    o = []; field(o) if False else street(o); j = 0.3 * abs(math.sin(t * 11))
    bunny(o, T(0, j, 0) @ S(1.8 + 0.1 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.5 + j, 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.6, 3.8), (0, 1.5, 0), (0, 1.6, 3.2), (0, 1.5, 0), k_(t, PAT, L25), fov=48, t=t, shake=0.05), DAY, {'flash': .4 * pulse(t, PAT, .15)}
HALLZ = -34.0
def s47(t):   # Mayor Noodle threw a party in the town hall: big Noodle in the top hat on the steps, the town dances
    o = []; street(o); box(o, T(0, 1.2, HALLZ + 3.2), 1.6, 1.2, 1.2, C('#E9E2D0'), 0.04, 0.3); mnood(o, T(0, 2.4 + 0.15 * abs(math.sin(t * 8)), HALLZ + 3.4) @ S(2.6), t, STAR, 1.0)
    folks(o, grid(7, 2, 1.6, 1.5, z0=HALLZ + 8.0, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 6.0, HALLZ + 5), t - L25, n=80, seed=6, spread=8)
    return o, cam((0.4, 4.6, HALLZ + 13.5), (0, 3.6, HALLZ + 2), (0.3, 4.4, HALLZ + 12.0), (0, 3.6, HALLZ + 2), k_(t, L25, W_EVEN), fov=50, t=t), DAY, {}
def s48(t):   # even the potato sang (at the party)
    o = []; street(o); potato(o, T(0, 0, 0), t, 1.0 * (t > X('sang.', L25) - .1))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, W_EVEN, PAPA), fov=48, t=t), DAY, {}
def s49(t):   # papa fritas: the potato sings, Mayor Noodle dances on his head
    o = []; street(o); potato(o, T(0, 0, -1.0), t, 1.0); mnood(o, T(0, 3.55 + 0.1 * abs(math.sin(t * 9)), -1.0) @ S(0.8), t, STAR, 1.0)
    folks(o, [(-2.0, 0.6), (2.0, 0.6), (-1.2, 1.8), (1.3, 1.9)], t, [STAR, GRIN], seed=60, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.8, 7.8), (0, 2.5, 0), (-0.8, 2.8, 7.0), (0, 2.5, 0), k_(t, PAPA, PAPA + 1.6), fov=50, t=t), DAY, {}
def s50(t):   # wide: the party goes on, the mayor dances at the mansion, Milo alone in the cage in front
    o = []; street(o); potato(o, T(-1.5, 0, -5.0), t, 1.0)
    folks(o, grid(7, 3, 1.6, 1.6, z0=-3.0, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    ctable(o, 0.3, 2.0); caged(o, t, 'milo', SAD, dict(nod=0.2), at=(0.3, 1.3, 2.0))
    confetti(o, (0, 6.0, -3), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0.6, 3.0, 7.6), (0.2, 1.9, 0), (0.5, 3.0, 6.9), (0.2, 1.9, 0), k_(t, PAPA + 1.6, L27), fov=52, t=t), DAY, {}
def s51(t):   # so now I yawn at everybody: Milo in the cage yawns at a passing kid
    o = []; street(o); ctable(o); caged(o, t, 'milo', YELL, {}, at=CAGE_AT, yawn=True)
    x = 2.4 - 1.6 * (t - L27); gmini(o, x, 1.4, 201, t, face=VSHOCK, yaw=-1.4, lean=0.05)
    return o, cam((0.5, 2.3, 3.4), (0.4, 1.9, 0.4), (0.45, 2.2, 2.8), (0.4, 1.9, 0.4), k_(t, L27, W_EVB), fov=48, t=t), DAY, {}
def s52(t):   # ...who walks by my cage: the kid covers his eyes and runs, Milo keeps yawning, Noodle's top hat on the podium
    o = []; street(o); ctable(o); caged(o, t, 'milo', YELL, {}, at=CAGE_AT, yawn=(t * 1.2) % 2 < 1.3)
    x = 1.0 - 2.4 * (t - W_EVB); gmini(o, x, 1.6, 202, t, face=WINCE, yaw=-1.4, arms=0.8, jump=0.08 * abs(math.sin(t * 12)))
    return o, cam((0.2, 2.6, 4.6), (0.3, 1.8, 0.4), (0.15, 2.5, 4.0), (0.3, 1.8, 0.4), k_(t, W_EVB, W_BEC), fov=50, t=t), DUSK, {}
def s53(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_SWAP - .1, s02), (L2 - .08, s03), (W_HOUSE - .1, s04), (L3 - .08, s05), (W_GR - .08, s06), (L4 - .08, s07), (W_TAPED - .08, s08),
        (L5 - .08, s09), (W_SNOW - .08, s10), (L6 - .08, s11), (HU - .08, s12), (HU + 1.3, s13), (L8 - .1, s14), (W_I8 - .08, s15), (L9 - .08, s16),
        (W_LONG - .08, s17), (L10 - .08, s18), (W_EVERY - .08, s19), (L11 - .08, s20), (W_BSAW - .06, s21), (P1 - .05, s22), (L12 - .08, s23), (P2 - .05, s24),
        (W_THEN + .3, s25), (L13 - .08, s26), (W_BAK2 - .08, s27), (W_GR3 - .08, s28), (L14 - .08, s29), (W_NOW - .08, s30), (HEL - .1, s31), (N1 - .1, s32),
        (L17 - .1, s33), (W_KEPT - .1, s34), (L18 - .08, s35), (W_TINY - .1, s36), (L19 - .08, s37), (W_FROM19 - .08, s38), (N2 - .1, s39), (L21 - .1, s40),
        (W_MSAW - .1, s41), (P3 - .05, s42), (L22 - .08, s43), (W_AND22 - .08, s44), (L23 - .08, s45), (PAT - .08, s46), (L25 - .08, s47), (W_EVEN - .08, s48),
        (PAPA - .08, s49), (PAPA + 1.6, s50), (L27 - .08, s51), (W_EVB - .08, s52), (W_BEC - .1, s53)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['YAWN ONCE', 'LOSE YOUR HOUSE']
CATCHPHRASE = ['Bro.']
BIG_PHRASES = [['yawn,'], ['swap'], ['house...'], ['coffees.'], ['taped'], ['awake.'], ['long.'], ['fresh.'], ['longest'], ['heavy.'], ['Poof.'], ['bakery.'],
               ['once.'], ['doghouse.'], ['treehouse.'], ['cage.'], ['mayor'], ['biggest'], ['tiny'], ["yawn."], ['party'], ['sang.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 28
