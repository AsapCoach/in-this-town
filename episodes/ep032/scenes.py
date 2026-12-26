"""Episode 32 (the town election on the snowy main street): in this town, if you tell a lie, your pants fall down.
ep022/ep031 model: frame 1 = Milo big face + crowd (some in boxers, some holding their pants up) + HOOK; FIRST_HIT 0.3 s: the kid behind
Milo fibs and his pants drop. Montage of brutal honesty (Grandma: your haircut is ugly; the baker's cake is three weeks old; the mailman
reads your letters; Dan says he's the best -> pants down, still dribbling {huss}). Milo the player wears three belts and lies all day
(seven feet tall, owns a jet); Noodle: "Bro is four feet." Mayor Hush swears he never ate the town's Christmas cookies: pants drop, a
thousand cookies fall out ({helly}); fired. The town elects the only guy whose pants never fall: Mayor Milo. First speech: "can you even
be mayor?" "Of course." Snap snap snap, the pants shoot over the clock tower, heart boxers; Noodle: "Bro. Nice hearts." The town elects
the bunny, who never wears pants ({patryk}), party, Papa Frita ({papa_fritas}); Milo is the bunny's assistant, no belts allowed, so he
never lies anymore, because... -> line 1. Mayor loses by lying, Milo wins then loses, the bunny wins."""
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

def sman(o, M, s=1.0, col=None, shades=False, chain=False, frost=False, hat=None, face=True):
    """snowman of size s (height ~2.4*s)"""
    col = col or SNOW
    for (y, r) in ((0.55, 0.6), (1.4, 0.45), (2.05, 0.32)): sph(o, M @ T(0, y * s, 0) @ S(r * s), col, 0.3)
    if face:
        box(o, M @ T(0, 2.05 * s, 0.3 * s), 0.035 * s, 0.035 * s, 0.18 * s, C('#FF8A3D'), 0.02 * s, 0.4)
        for q in (-1, 1): sph(o, M @ T(q * 0.11 * s, 2.15 * s, 0.27 * s) @ S(0.045 * s), INK, 0.6)
        for k in range(3): sph(o, M @ T(0, (1.25 + 0.16 * k) * s, 0.43 * s) @ S(0.04 * s), INK, 0.6)
    if shades:
        for q in (-1, 1): box(o, M @ T(q * 0.12 * s, 2.16 * s, 0.3 * s), 0.1 * s, 0.05 * s, 0.02 * s, C('#0E0E12'), 0.02 * s, 1.0)
        box(o, M @ T(0, 2.18 * s, 0.3 * s), 0.05 * s, 0.012 * s, 0.02 * s, GOLD, 0.01 * s, 0.95)
    if chain:
        for k in range(9): a = -1.2 + 0.3 * k; sph(o, M @ T(math.sin(a) * 0.36 * s, (1.78 - 0.14 * math.cos(a)) * s, (0.2 + 0.12 * math.cos(a)) * s) @ S(0.045 * s), GOLD, 0.95)
    if frost:
        r = random.Random(3)
        for k in range(26):
            y = r.choice((0.55, 1.4, 2.05)); rr = {0.55: 0.6, 1.4: 0.45, 2.05: 0.32}[y]; a = r.uniform(-1.3, 1.3); b = r.uniform(-0.8, 0.8)
            box(o, M @ T(math.sin(a) * rr * s * math.cos(b), (y + rr * math.sin(b)) * s, math.cos(a) * rr * s * math.cos(b)) @ RZ(r.random() * 3), 0.05 * s, 0.015 * s, 0.015 * s, C(r.choice(['#FF3B6B', '#3BB8FF', '#FFE03B', '#5BE07A'])), 0.01, 0.5, shadow=False)
        cyl(o, M @ T(0, 2.4 * s, 0) @ S(0.2 * s, 0.06 * s, 0.2 * s), RED, 0.5); sph(o, M @ T(0, 2.5 * s, 0) @ S(0.08 * s), RED, 0.6)
    if hat == 'top': cyl(o, M @ T(0, 2.35 * s, 0) @ S(0.32 * s, 0.02 * s, 0.32 * s), INK, 0.5); cyl(o, M @ T(0, 2.55 * s, 0) @ S(0.2 * s, 0.2 * s, 0.2 * s), INK, 0.5)
    if hat == 'bucket': cyl(o, M @ T(0, 2.45 * s, 0) @ S(0.22 * s, 0.14 * s, 0.22 * s), BLUE, 0.5)
def flake(o, M, s=1.0, emis=0.6):
    for k in range(3):
        box(o, M @ RZ(k * 1.047), 0.5 * s, 0.05 * s, 0.03 * s, C('#DFF3FF'), 0.02 * s, 0.8, emis, shadow=False)
        for q in (-1, 1): box(o, M @ RZ(k * 1.047) @ T(q * 0.32 * s, 0, 0) @ RZ(q * 0.8), 0.13 * s, 0.035 * s, 0.03 * s, C('#DFF3FF'), 0.015 * s, 0.8, emis, shadow=False)
def cheeks(o, B, k):
    if k <= 0.01: return
    for q in (-1, 1): sph(o, B @ T(q * (0.3 + 0.5 * k), -0.08 - 0.06 * k, 0.05) @ S(0.12 + 0.4 * k, 0.11 + 0.34 * k, 0.1 + 0.3 * k), FUR, 0.3)
def nood(o, M, t, face=HAM, arms=0.3, k=0.0, flk=False, talk=None):
    f = HAMSHOUT if (talk and talking(t, *talk)) else face
    B = noodle(o, M, {'face': f, 'arms': arms}, t=t); cheeks(o, B, k)
    if flk: flake(o, M @ T(0.42, 0.95, 0.35), 0.13, 1.2)
    return B

import cast as _cast
NOSH = [False]
_ph = _cast.player_head
def _player_head(o, Hd, hc, t=0.0, shades=True): return _ph(o, Hd, hc, t, shades and not NOSH[0])
_cast.player_head = _player_head
def frame_on(p0, p1):
    """matrix at p1 whose +y points from p0 to p1"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)) + 1e-9; y = d / L
    a = np.array([1.0, 0, 0]) if abs(y[0]) < 0.9 else np.array([0, 0, 1.0])
    x = np.cross(y, a); x /= np.linalg.norm(x); z = np.cross(x, y)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = p1; return M, L
def seg(o, p0, p1, r, col, gloss=0.6):
    M, L = frame_on(p0, p1); box(o, M @ T(0, -L / 2, 0), r, L / 2, r, col, r * 0.6, gloss)
def tip(p0, p1, ext=0.22):
    M, L = frame_on(p0, p1); return tuple((M @ np.array([0, ext, 0, 1.0]))[:3])
def hand_pt(root, who, P, side=1):
    return tuple((hand_mat(root, who, P, side) @ np.array([0, 0, 0, 1.0]))[:3])
def purse(o, M, s=1.0):
    box(o, M @ T(0, 0.18 * s, 0), 0.24 * s, 0.18 * s, 0.1 * s, PURSE, 0.06 * s, 0.5); tor(o, M @ T(0, 0.38 * s, 0) @ RX(math.pi / 2) @ S(0.15 * s), GOLD, 0.8)
    box(o, M @ T(0, 0.24 * s, 0.105 * s), 0.05 * s, 0.04 * s, 0.01, GOLD, 0.01, 0.9)
def cake(o, M, s=1.0):
    for k, (r, h, col) in enumerate(((0.42, 0.2, C('#FFE6EF')), (0.32, 0.18, C('#FFC2D6')), (0.22, 0.16, C('#FFFFFF')))):
        y = sum((0.4, 0.36, 0.32)[:k]); cyl(o, M @ T(0, (y + h) * s, 0) @ S(r * s, h * s, r * s), col, 0.5)
    for k in range(3): cyl(o, M @ T((k - 1) * 0.08 * s, 1.18 * s, 0) @ S(0.02 * s, 0.1 * s, 0.02 * s), RED, 0.4); sph(o, M @ T((k - 1) * 0.08 * s, 1.33 * s, 0) @ S(0.03 * s), YEL, 0.3, 1.5, shadow=False)
    sph(o, M @ T(0, 1.02 * s, 0.1) @ S(0.07 * s), RED, 0.6)
def zz(o, p, t):
    for k in range(3):
        u = (t * 0.8 + k / 3) % 1.0; box(o, T(p[0] + 0.3 * u, p[1] + 0.9 * u, p[2]), 0.08 * (0.6 + u), 0.015, 0.01, INK, 0.01, 0.3, shadow=False)
def arcp(a, b, k, h=1.5):
    a = np.array(a, float); b = np.array(b, float); p = a + (b - a) * k; p[1] += h * 4 * k * (1 - k); return tuple(p)
def carrot(o, M, s=1.0):
    cone(o, M @ RX(math.pi) @ S(0.08 * s, 0.35 * s, 0.08 * s), CARROT, 0.4)
    for q in (-1, 0, 1): box(o, M @ T(q * 0.03 * s, 0.1 * s, 0) @ RZ(q * 0.4), 0.015 * s, 0.1 * s, 0.015 * s, C('#3BB04A'), 0.01, 0.3)

def tk(t, a, b, f0=HAPPY, f1=GIRLLAUGH): return f1 if talking(t, a, b) else f0
def granny(o, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}
    Hd = person(o, 'granny', 'granny', M, P, t); sweater(o, M); return Hd, M, P
def baker(o, x, z, t, face=GRIN, pose=None, yaw=0.0):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'baker', 'baker', M, P, t); chefhat(o, Hd); return Hd
def mailman(o, x, z, t, face=GRIN, pose=None, yaw=0.0):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'mail', 'mail', M, P, t); mailcap(o, Hd); return Hd
def heart(o, p, s=0.2, col=None):
    col = col or C('#FF4F7A')
    for q in (-1, 1): sph(o, T(p[0] + q * 0.1 * s / 0.2, p[1] + 0.05 * s / 0.2, p[2]) @ S(s * 0.6), col, 0.6, 0.6, shadow=False)
    box(o, T(p[0], p[1] - 0.08 * s / 0.2, p[2]) @ RZ(math.pi / 4), s * 0.55, s * 0.55, s * 0.4, col, s * 0.2, 0.6, 0.6, shadow=False)

def _dark(c, k=0.72): return tuple(x * k for x in c)
# ======================= episode 32
FIRST_HIT = 0.3
CARROT = C('#FF8A1E')
DENIM = CHARS['milo']['pants']; COOK = C('#D9A05B'); CHIP = C('#4A2A14'); LEATH = C('#3A2416'); MOLD = C('#7FBF4A'); PAPER = C('#FFF8EA')
WOODR = C('#B9814E'); STAGEF = C('#C0392B'); BANNER = C('#2E5ED8'); SASH = C('#E23B3B'); HEARTC = C('#FF3B6B')
CHARS['kidp'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), pants=C('#7A4D2E'), hair=C('#4A2E1A'), hairstyle='short', face=GRIN)
CHARS['kidbowl'] = dict(CHARS['kid1'], shirt=C('#FF8A3D'), hair=C('#C7652C'), hairstyle='short', face=HAPPY)
STYLE['kidp'] = dict(badge=BADGE_STAR)

# ---------- word times
L1 = X('In'); W_PANTS1 = X('pants'); L2 = X('One'); W_AND2 = X('and', L2); W_UNDER2 = X('underwear.')
L3 = X('So'); W_GR3 = X('Grandma'); W_UGLY = X('ugly.'); L4 = X('The', W_UGLY); W_THREE4 = X('three', L4); L5 = X('The', W_THREE4); W_I5 = X('I', L5)
L6 = X('And', W_I5); W_BEST = X('best.', L6); W_PANTS6 = X('Pants', L6); HU = X('Huss!')
L8 = X('But', HU); W_THREE8 = X('Three', L8); L9 = X('So', W_THREE8); W_SEVEN = X('seven', L9); W_I9 = X('I', W_SEVEN); W_JET = X('jet.'); W_PSTAY = X('Pants', W_I9)
N1 = X('Bro', W_PSTAY); W_FEET = X('feet.', N1); L11 = X('Then', N1); W_MAYOR11 = X('Mayor', L11)
L12 = X('I', W_MAYOR11); L13 = X('Whoosh.', L12); W_AND13 = X('and', L13); HEL = X('What')
L15 = X('The', HEL); W_FIRED = X('fired!'); L16 = X('They', L15); W_PANTS16 = X('pants', L16); W_ME = X('Me.')
L17 = X('Mayor', W_ME); W_THREE17 = X('three', L17); L18 = X('At', L17); W_KID = X('kid', L18); L19 = X('I', W_KID + 0.5); W_AND19 = X('and', L19)
L20 = X('Snap.', W_AND19); SN = [X('Snap.', L20), X('Snap.', L20 + .1), X('Snap.', L20 + .35)]; W_ALL20 = X('All', L20)
L21 = X('My', W_ALL20); W_SHOT = X('shot', L21); W_CLOCK = X('clock'); L22 = X('Everybody', W_CLOCK); W_WITH = X('With', L22)
N2 = X('Bro.', W_WITH); L24 = X('So', N2); W_WEARS = X('wears'); L25 = X('The', W_WEARS); PAT = X('Patryk!')
L27 = X('The', PAT); W_EVEN27 = X('Even', L27); PAPA = X('Papa'); L29 = X('And', PAPA); W_NO29 = X('No', L29); L30 = X('So', W_NO29); W_BEC = X('Because...')

# ---------- pants down
BXC = [C('#FFFFFF'), C('#7FC8FF'), C('#FFE14D'), C('#B8F28A'), C('#FFB3D1')]
def boxers(o, R, col, hearts=False, dots=False):
    box(o, R @ T(0, 0.8, 0), 0.455, 0.17, 0.245, col, 0.07, 0.3)
    box(o, R @ T(0, 0.96, 0), 0.462, 0.025, 0.25, _dark(col, 0.85), 0.02, 0.3)
    if hearts:
        for (x, y) in ((-0.28, 0.86), (0.0, 0.74), (0.27, 0.88), (-0.13, 0.66), (0.17, 0.68), (0.32, 0.72), (-0.34, 0.72)):
            heart(o, tuple((R @ np.array([x, y, 0.25, 1.0]))[:3]), 0.05 * R[1, 1] if False else 0.05, HEARTC)
    if dots:
        for (x, y) in ((-0.3, 0.85), (0.05, 0.72), (0.3, 0.88), (-0.1, 0.9), (0.2, 0.68)): sph(o, R @ T(x, y, 0.25) @ S(0.04, 0.04, 0.01), C('#FFFFFF'), 0.3, shadow=False)
def pile(o, R, col, k):
    """the pants sliding down to the ankles (k 0..1)"""
    y = 0.62 + (0.1 - 0.62) * k; h = 0.3 + (0.075 - 0.3) * k
    for q in (-1, 1): box(o, R @ T(q * 0.22, y, 0.0), 0.218 + 0.04 * k, h, 0.235 + 0.05 * k, col, 0.06, 0.25)
def pd(o, who, M, P, t, k=0.0, bc=None, hearts=False, dots=False, gone=False):
    """person whose pants drop (k 0..1); returns head matrix"""
    if k <= 0.001: return person(o, who, who, M, P, t)
    d = CHARS[who]; col = d['pants']; CHARS[who] = dict(d, pants=SKIN)
    try: Hd = person(o, who, who, M, P, t)
    finally: CHARS[who] = d
    R = M @ T(0, P.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    boxers(o, R, bc or BXC[hash(who) % 5], hearts, dots)
    if not gone: pile(o, R, col, k)
    return Hd
def dmini(o, x, z, i, t, down=0.0, hold=False, point=False, **kw):
    """crowd mini whose pants can be down / who holds his pants up / who points and laughs"""
    if down <= 0 and not hold and not point: return gmini(o, x, z, i, t, **kw)
    r = random.Random(i * 31 + 7); r.choice(range(10)); pa = C(r.choice(['#2E3A5A', '#4A4A55', '#7A4D2E', '#24242E', '#3F6FB0'])); r.choice(range(7))
    s = r.uniform(0.94, 1.1) * kw.get('g', 1.0); yaw = kw.get('yaw', 0.0)
    R = T(x, kw.get('y', 0.0) + kw.get('jump', 0.0), z) @ RY(yaw) @ S(s)
    gmini(o, x, z, i, t, **kw)
    if down > 0:
        # cover the legs with skin, boxers, pants at the ankles
        for q in (-1, 1): box(o, R @ T(q * 0.22, 0.46, 0), 0.205, 0.465, 0.225, SKIN, 0.08, 0.25)
        boxers(o, R, BXC[i % 5], dots=i % 2 == 0); pile(o, R, pa, down)
    if hold:
        for q in (-1, 1): box(o, R @ T(q * 0.32, 0.95, 0.2), 0.12, 0.1, 0.1, SKIN, 0.05, 0.3)
    if point:
        A = R @ T(0.63, 1.8, 0) @ RX(-1.55 + 0.1 * math.sin(t * 9 + i)); box(o, A @ T(0, -0.55, 0), 0.07, 0.5, 0.07, SKIN, 0.04, 0.3)
def belts(o, R, n=3, snap=(), t=0.0):
    """n gold-buckle belts around the waist; snap = times the belts break (top first)"""
    for j in range(n):
        ts = snap[j] if j < len(snap) else 1e9
        y = 0.8 + 0.085 * j; d = t - ts
        if d < 0:
            sq = 1 + 0.02 * math.sin(t * 40) * (t > ts - 2.0)
            box(o, R @ T(0, y, 0) @ S(sq, 1, sq), 0.49, 0.036, 0.3, LEATH, 0.02, 0.5)
            box(o, R @ T(0, y, 0.31), 0.1, 0.055, 0.02, GOLD, 0.015, 0.95, 0.15)
        elif d < 1.2:
            for q in (-1, 1):
                box(o, R @ T(q * (0.3 + 2.5 * d), y + 2.5 * d - 3 * d * d, 0.3 + 1.0 * d) @ RZ(q * 9 * d), 0.25, 0.03, 0.03, LEATH, 0.02, 0.5)
            box(o, R @ T(0.1, y + 3.5 * d, 0.35 + 1.5 * d) @ RX(12 * d), 0.09, 0.05, 0.02, GOLD, 0.015, 0.95, 0.15)
def sash(o, R):
    box(o, R @ T(0, 1.42, 0.27) @ RZ(0.75), 0.09, 0.62, 0.02, SASH, 0.02, 0.4); box(o, R @ T(0, 1.42, -0.27) @ RZ(-0.75), 0.09, 0.62, 0.02, SASH, 0.02, 0.4)
    sph(o, R @ T(0.18, 1.2, 0.29) @ S(0.07, 0.07, 0.02), GOLD, 0.9, 0.2)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, root=None, g=1.0, down=0.0, gone=False, nb=0, snap=(), mayor=False, hold=False):
    M = root if root is not None else T(x, 0, z) @ RY(yaw) @ S(g); P = {**idle(t), 'face': face, **(pose or {})}
    if hold: P.update(aL=-0.3, aR=-0.3, eL=1.1, eR=1.1, sL=-0.12, sR=-0.12)
    Hd = pd(o, 'milo', M, P, t, down, C('#FFFFFF'), hearts=True, gone=gone)
    R = M @ T(0, P.get('bounce', 0.0), 0)
    if nb: belts(o, R, nb, snap, t)
    if mayor: sash(o, R)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd
def mayor(o, x, z, t, face=ANGRY, pose=None, yaw=0.0, down=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}
    return pd(o, 'mayor', M, P, t, down, C('#E23B3B'), dots=True), M
def cookie(o, M, s=1.0):
    cyl(o, M @ S(0.17 * s, 0.035 * s, 0.17 * s), COOK, 0.3)
    for k in range(4): sph(o, M @ T(0.08 * s * math.cos(k * 1.7), 0.03 * s, 0.08 * s * math.sin(k * 1.7)) @ S(0.03 * s), CHIP, 0.4)
def cookie_pile(o, p, h, r0=1.0, n=60, seed=4):
    if h <= 0.02: return
    x, y0, z = p; r = random.Random(seed)
    for i in range(n):
        k = r.random() ** 0.7; R = (1 - k) * r0; a = r.random() * 6.28
        cookie(o, T(x + math.cos(a) * R, y0 + k * h, z + math.sin(a) * R * 0.8) @ RX(r.uniform(-.8, .8)) @ RZ(r.uniform(-.8, .8)), r.uniform(0.9, 1.3))
    sph(o, T(x, y0, z) @ S(r0 * 0.85, h * 0.8, r0 * 0.7), COOK, 0.2)
SZ = -2.6; SY = 0.8
def stage(o, ballot=True):
    box(o, T(0, SY / 2, SZ), 3.4, SY / 2, 1.7, WOODR, 0.04, 0.3); box(o, T(0, SY / 2, SZ + 1.71), 3.4, SY / 2, 0.02, STAGEF, 0.02, 0.4)
    for k in range(9): sph(o, T(-3.0 + 0.75 * k, SY - 0.12, SZ + 1.74) @ S(0.08), [GOLD, SNOW][k % 2], 0.6, 1.2, shadow=False)
    for q in (-1, 1): box(o, T(q * 3.2, 2.6, SZ - 1.5), 0.08, 2.6, 0.08, WOODR, 0.03, 0.3)
    box(o, T(0, 4.6, SZ - 1.5), 3.2, 0.6, 0.06, BANNER, 0.03, 0.4)
    for k in range(5): box(o, T(-2.4 + 1.2 * k, 4.6, SZ - 1.43) @ RZ(0.785), 0.16, 0.16, 0.02, SNOW if k != 2 else GOLD, 0.02, 0.5, 0.3 if k == 2 else 0.0, shadow=False)
    for k in range(12): box(o, T(-3.0 + 0.55 * k, 5.35, SZ - 1.45) @ RZ(math.pi / 4) @ S(1, 1, 1), 0.13, 0.13, 0.01, [RED, YEL, BLUE][k % 3], 0.01, 0.3, shadow=False)
    if ballot:
        box(o, T(2.6, SY + 0.45, SZ + 0.6), 0.35, 0.45, 0.35, BANNER, 0.04, 0.5); box(o, T(2.6, SY + 0.91, SZ + 0.6), 0.2, 0.01, 0.04, INK, 0.005, 0.3)
def podium(o, x=0.0, z=None):
    z = SZ + 0.9 if z is None else z
    box(o, T(x, SY + 0.6, z), 0.42, 0.6, 0.3, C('#F2E3C6'), 0.04, 0.3); box(o, T(x, SY + 0.7, z + 0.31), 0.2, 0.2, 0.01, GOLD, 0.01, 0.9, 0.2, shadow=False)
    box(o, T(x, SY + 1.23, z - 0.05) @ RX(0.3), 0.48, 0.03, 0.3, C('#E0CFA8'), 0.02, 0.3)
    cyl(o, T(x, SY + 1.45, z) @ S(0.025, 0.25, 0.025), INK, 0.5); sph(o, T(x, SY + 1.72, z + 0.03) @ S(0.06), INK, 0.6)
def street(o, st=True):
    bright_town(o, winter=True); snowpiles(o)
    if st: stage(o)
CROWD = grid(7, 3, 1.5, 1.4, z0=1.8, seed=8)
def audience(o, t, fn=None, z0=1.8, seed=8, n=None, sides=False):
    sp = grid(7, 3, 1.5, 1.4, z0=z0, seed=seed)[: n]
    if sides: sp = [(x + (0.8 if x > 0 else -0.8), z) for x, z in sp if abs(x) > 1.2]
    for i, (x, z) in enumerate(sp):
        d = dict(face=SMILE[i % 4], yaw=math.pi + 0.2 * math.sin(i * 2.1));
        if fn: d.update(fn(i, x, z) or {})
        dmini(o, x, z, i + seed, t, **d)
def thrown(o, p, t, t0, col=SNOW):
    """'whoosh' streak lines when pants fall"""
    d = t - t0
    if 0 <= d <= 0.35:
        for i in range(5): box(o, T(p[0] - 0.5 + 0.25 * i, p[1] - 0.6 * d / 0.35, p[2] + 0.3), 0.012, 0.25, 0.01, col, 0.01, 0.2, 1.5, shadow=False)
def jet(o, M, s=1.0):
    box(o, M @ S(s), 0.06, 0.06, 0.3, C('#C9CED8'), 0.05, 0.9); box(o, M @ T(0, 0, -0.02) @ S(s), 0.3, 0.012, 0.08, C('#C9CED8'), 0.01, 0.9)
    box(o, M @ T(0, 0.07 * s, -0.24 * s) @ S(s), 0.012, 0.07, 0.05, RED, 0.01, 0.6); box(o, M @ T(0, 0.03 * s, 0.18 * s) @ S(s), 0.035, 0.03, 0.06, C('#8FD0FF'), 0.02, 0.9, 0.2)
def flies(o, p, t, n=5):
    for i in range(n):
        a = t * (6 + i) + i * 1.3; sph(o, T(p[0] + 0.35 * math.cos(a), p[1] + 0.25 + 0.15 * math.sin(a * 1.7), p[2] + 0.35 * math.sin(a)) @ S(0.035), INK, 0.5)
def moldcake(o, M, s=1.0):
    cyl(o, M @ T(0, 0.2 * s, 0) @ S(0.42 * s, 0.2 * s, 0.42 * s), C('#C8B27A'), 0.3); cyl(o, M @ T(0, 0.42 * s, 0) @ S(0.43 * s, 0.03 * s, 0.43 * s), MOLD, 0.2)
    for k in range(6): sph(o, M @ T(0.3 * s * math.cos(k), 0.44 * s, 0.3 * s * math.sin(k)) @ S(0.08 * s, 0.04 * s, 0.08 * s), C('#4E8A2A'), 0.2)
    cyl(o, M @ T(0, 0.02, 0) @ S(0.55 * s, 0.02, 0.55 * s), C('#FFFFFF'), 0.6)
def letter(o, M, s=1.0, heart_=True):
    box(o, M, 0.22 * s, 0.15 * s, 0.01, PAPER, 0.01, 0.2)
    if heart_: heart(o, tuple((M @ np.array([0, 0, 0.015, 1.0]))[:3]), 0.04 * s, HEARTC)
def bowl(o, Hd): box(o, Hd @ T(0, 0.24, 0), 0.44, 0.17, 0.42, C('#C7652C'), 0.16, 0.3); box(o, Hd @ T(0, 0.16, 0.35), 0.4, 0.05, 0.06, C('#C7652C'), 0.03, 0.3)
def pants_obj(o, M, col=DENIM):
    box(o, M @ T(0, 0.12, 0), 0.45, 0.12, 0.24, col, 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.22, -0.36, 0) @ RZ(q * 0.12), 0.2, 0.42, 0.22, col, 0.07, 0.3)
def chair(o, x, z, y=SY):
    box(o, T(x, y + 0.5, z), 0.75, 0.5, 0.6, GOLD, 0.06, 0.95, 0.12); box(o, T(x, y + 2.0, z - 0.55), 0.75, 1.3, 0.12, GOLD, 0.06, 0.95, 0.12)
    box(o, T(x, y + 1.05, z + 0.05), 0.68, 0.06, 0.52, RED, 0.05, 0.3); sph(o, T(x, y + 3.45, z - 0.55) @ S(0.25), RED, 0.6, 0.4)
    for q in (-1, 1): box(o, T(x + q * 0.75, y + 1.4, z), 0.08, 0.08, 0.6, GOLD, 0.04, 0.95, 0.12)
def ballots(o, t, t0, n=30, seed=2):
    r = random.Random(seed)
    for i in range(n):
        y = 7 - ((t - t0) * 2.5 + r.random() * 7) % 7; box(o, T(r.uniform(-3.5, 3.5), y + 0.3, SZ + r.uniform(-1, 3)) @ RZ(t * 3 + i) @ RX(i), 0.12, 0.08, 0.005, PAPER, 0.005, 0.2, shadow=False)
def sign(o, M):
    cyl(o, M @ T(0, 1.0, 0) @ S(0.04, 1.0, 0.04), C('#9AA0AA'), 0.8); cyl(o, M @ T(0, 2.3, 0) @ RX(math.pi / 2) @ S(0.55, 0.03, 0.55), SNOW, 0.3)
    tor(o, M @ T(0, 2.3, 0.04) @ RX(math.pi / 2) @ S(0.5, 0.5, 0.5), RED, 0.4)
    box(o, M @ T(0, 2.3, 0.06), 0.36, 0.06, 0.02, LEATH, 0.02, 0.4); box(o, M @ T(0, 2.3, 0.08), 0.07, 0.08, 0.02, GOLD, 0.02, 0.9)
    box(o, M @ T(0, 2.3, 0.1) @ RZ(-0.785), 0.48, 0.05, 0.02, RED, 0.02, 0.4)
def umbrella(o, M):
    cyl(o, M @ S(0.02, 0.6, 0.02), INK, 0.5); cone(o, M @ T(0, 0.6, 0) @ S(0.7, 0.28, 0.7), RED, 0.4)
def tinyhat(o, M):
    cyl(o, M @ S(0.16, 0.012, 0.16), INK, 0.6); cyl(o, M @ T(0, 0.12, 0) @ S(0.1, 0.12, 0.1), INK, 0.6); cyl(o, M @ T(0, 0.03, 0) @ S(0.105, 0.025, 0.105), RED, 0.6)
def bunny_mayor(o, M, t, face=GRIN):
    bunny(o, M, t, face); tinyhat(o, M @ T(0, 0.8, 0.0) @ RZ(0.2))
    box(o, M @ T(0, 0.33, 0.21) @ RZ(0.7), 0.04, 0.24, 0.01, SASH, 0.01, 0.4)

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.2, seed=3)
KID = (-1.25, -0.9)
def s01(t):   # FRAME 1: Milo's big face; the kid behind him tells a lie -> his pants drop at 0.3 s, the crowd points and laughs
    o = []; street(o, False)
    for i, (x, z) in enumerate(P1S[3:]):
        dmini(o, x, z, i, t, down=1.0 if i % 4 == 1 else 0.0, hold=i % 4 == 2, point=i % 4 == 0 and t > FIRST_HIT + .1, face=GIRLLAUGH if (t > FIRST_HIT + .1 and i % 4 != 1) else ([SIDEEYE, CRY, SCARED, GRIN][i % 4]), yaw=0.2 * math.sin(i))
    k = k_(t, FIRST_HIT, FIRST_HIT + 0.25)
    pd(o, 'kidb', T(*KID[:1], 0, KID[1]) if False else T(KID[0], 0, KID[1]) @ RY(0.3), {**idle(t), 'face': (GRIN if talking(t, -0.3, FIRST_HIT) else SMUG) if t < FIRST_HIT else VSHOCK, 'aL': -0.4 - 1.2 * k, 'aR': -0.4 - 1.2 * k, 'eL': 1.2 * k, 'eR': 1.2 * k}, t, k, BXC[2], dots=True)
    thrown(o, (KID[0], 1.0, KID[1]), t, FIRST_HIT)
    rayburst(o, (KID[0], 0.8, KID[1] + 0.4), t, FIRST_HIT + .1, YEL, 0.9, .3)
    milo(o, 0.45, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.35, 2.9, 5.9), (0.1, 2.3, 0), (0.3, 2.8, 5.1), (0.1, 2.25, 0), k_(t, -0.2, 1.0), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...your pants fall down: the kid in polka boxers, pants at his ankles, crowd laughing behind
    o = []; street(o, False); pd(o, 'kidb', T(0, 0, 0), {**idle(t), 'face': CRY, 'aL': -0.3, 'aR': -0.3, 'eL': 1.6, 'eR': 1.6, 'sL': -0.2, 'sR': -0.2}, t, 1.0, BXC[2], dots=True)
    for i, (x, z) in enumerate(grid(5, 2, 1.5, 1.4, z0=-2.0, seed=5)): dmini(o, x, z, 20 + i, t, point=i % 2 == 0, face=GIRLLAUGH, jump=0.08 * abs(math.sin(t * 10 + i)))
    return o, cam((0.3, 1.9, 4.4), (0, 1.4, 0), (0.25, 1.85, 3.8), (0, 1.45, 0), k_(t, W_PANTS1, L2), fov=50, t=t), DAY, {}
def s03(t):   # one little lie...: a kid with crossed fingers, sweating, about to fib
    o = []; street(o, False); Hd = person(o, 'kidp', 'kidp', T(0, 0, 0), {**idle(t), 'face': tk(t, L2 + .1, W_AND2 - .1, SMUG, GRIN), 'aR': -1.6, 'eR': 1.4}, t)
    sph(o, Hd @ T(0.3, 0.2, 0.33) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3, shadow=False)
    dmini(o, -1.4, -1.2, 31, t, face=SIDEEYE, yaw=0.5); dmini(o, 1.4, -1.4, 32, t, face=SIDEEYE, yaw=-0.5)
    return o, cam((0.4, 2.1, 3.6), (0, 1.85, 0), (0.35, 2.05, 3.0), (0, 1.85, 0), k_(t, L2, W_AND2), fov=46, t=t), DAY, {}
def s04(t):   # ...and the whole town sees your underwear: his pants drop, the whole crowd spins round, points and laughs
    o = []; street(o, False); tp = W_AND2 + .1; k = k_(t, tp, tp + .25); kk = eout((t - X('whole', L2)) / .3)
    pd(o, 'kidp', T(0, 0, 1.2), {**idle(t), 'face': VSHOCK if t < W_UNDER2 else CRY, 'aL': -0.4 * k, 'aR': -0.4 * k}, t, k, BXC[3], dots=False)
    thrown(o, (0, 1.0, 1.2), t, tp)
    for i, (x, z) in enumerate(grid(7, 3, 1.5, 1.4, z0=-0.8, seed=6)):
        dmini(o, x, z, 40 + i, t, point=kk > .5, face=GIRLLAUGH if kk > .5 else NEUTRAL, yaw=(1 - kk) * math.pi + 0.15 * math.sin(i), jump=0.1 * abs(math.sin(t * 10 + i)) * kk)
    return o, cam((0.3, 3.4, 8.2), (0, 1.3, -0.5), (0.25, 3.6, 8.8), (0, 1.3, -0.5), k_(t, W_AND2, L3), fov=48, t=t, shake=0.04 * pulse(t, tp, .3)), DAY, {}
def s05(t):   # so everybody tells the truth: overhead, the whole town holding their pants up with both hands
    o = []; street(o, False)
    for i, (x, z) in enumerate(grid(6, 4, 1.7, 1.7, z0=0.5, seed=11)): dmini(o, x, z, i, t, hold=True, face=[DETER, SIDEEYE, WINCE, NEUTRAL][i % 4], yaw=0.3 * math.sin(i * 1.7 + t))
    return o, cam((0, 9.5, 8.0), (0, 0.8, -2.5), (0, 8.5, 7.2), (0, 0.8, -2.5), k_(t, L3 - .2, W_GR3), fov=52, t=t), DAY, {}
def s06(t):   # Grandma says, your haircut is ugly: she points at a kid with a bowl cut, he cries
    o = []; street(o, False); granny(o, -0.75, 0, t, tk(t, W_GR3 + .2, W_UGLY + .3, NEUTRAL, YELL), dict(aR=-1.55, eR=0.1, sR=-0.1), yaw=0.5)
    Hd = guy(o, 'kidbowl', 0.85, 0.3, t, SHOCK if t < W_UGLY else CRY, dict(), yaw=-0.6); bowl(o, Hd)
    return o, cam((0.3, 2.3, 4.6), (0, 1.9, 0), (0.25, 2.25, 4.0), (0, 1.9, 0), k_(t, W_GR3, L4), fov=48, t=t), DAY, {}
def s07(t):   # the baker says, this cake is...: holding a green moldy cake, honest face
    o = []; street(o, False); baker(o, 0, 0, t, tk(t, L4 + .2, W_THREE4, NEUTRAL, YELL), dict(aL=-1.2, aR=-1.2, eL=0.5, eR=0.5))
    moldcake(o, T(0, 1.28, 0.62), 0.8); flies(o, (0, 1.6, 0.62), t)
    return o, cam((0.4, 2.5, 4.3), (0, 2.0, 0), (0.35, 2.45, 3.7), (0, 2.0, 0), k_(t, L4, W_THREE4), fov=48, t=t), DAY, {}
def s08(t):   # ...three weeks old: extreme close on the cake, flies, a customer gags
    o = []; street(o, False); moldcake(o, T(0, 1.28, 0.62), 0.8); flies(o, (0, 1.6, 0.62), t, 7)
    dmini(o, 0.9, 0.1, 51, t, face=WINCE, yaw=-0.6, lean=-0.2 * k_(t, W_THREE4, W_THREE4 + .3))
    return o, cam((0.2, 1.9, 2.1), (0.1, 1.55, 0.5), (0.15, 1.85, 1.8), (0.1, 1.55, 0.5), k_(t, W_THREE4, L5), fov=46, t=t), DAY, {}
def s09(t):   # the mailman says...: opens your letter at the mailbox
    o = []; street(o, False); mailman(o, 0, 0, t, SIDEEYE, dict(aL=-1.3, aR=-1.3, eL=0.6, eR=0.6))
    letter(o, T(0, 1.55, 0.6) @ RX(-0.5), 1.6); box(o, T(1.2, 0.6, 0.2), 0.25, 0.6, 0.25, BLUE, 0.04, 0.5); box(o, T(1.2, 1.3, 0.2), 0.3, 0.12, 0.3, BLUE, 0.1, 0.5)
    return o, cam((0.3, 2.3, 4.0), (0, 1.9, 0), (0.25, 2.25, 3.4), (0, 1.9, 0), k_(t, L5, W_I5), fov=48, t=t), DAY, {}
def s10(t):   # I read all your letters: close, pile of opened love letters, the owner is shocked
    o = []; street(o, False); Hd = mailman(o, 0, 0, t, tk(t, W_I5, L6 - .2, GRIN, GRIN), dict(aL=-1.3, aR=-1.3, eL=0.6, eR=0.6, tilt=0.1))
    letter(o, T(0, 1.55, 0.6) @ RX(-0.5), 1.6)
    for k in range(9): letter(o, T(-0.6 + 0.15 * k, 0.1 + 0.03 * k, 0.9) @ RX(-1.4) @ RZ(k), 1.4, k % 2 == 0)
    dmini(o, -1.3, 0.3, 52, t, face=VSHOCK, yaw=0.7)
    return o, cam((0.2, 2.3, 3.3), (-0.2, 1.95, 0), (0.15, 2.25, 2.8), (-0.2, 1.95, 0), k_(t, W_I5, L6), fov=48, t=t), DAY, {}
def s11(t):   # and Dan says, I'm the best: dribbling, STAR
    o = []; street(o, False); per = 0.5
    guy(o, 'dan', 0, 0, t, tk(t, X("I'm", L6), W_BEST + .3, STAR, YELL), {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'aL': -2.6, 'eL': 0.4})
    ballp(o, (0.9, drib(t, per), 0.5))
    return o, cam((0.3, 2.2, 4.2), (0, 1.9, 0), (0.25, 2.15, 3.6), (0, 1.9, 0), k_(t, L6, W_PANTS6), fov=48, t=t), DAY, {}
def s12(t):   # pants down. still dribbling.
    o = []; street(o, False); per = 0.5; tp = W_PANTS6 + .05; k = k_(t, tp, tp + .25)
    pd(o, 'dan', T(0, 0, 0), {'face': VSHOCK if t < X('Still') else DETER, 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3}, t, k, BXC[1], dots=True)
    ballp(o, (0.9, drib(t, per), 0.5)); thrown(o, (0, 1.0, 0), t, tp)
    return o, cam((0.5, 1.8, 5.0), (0, 1.4, 0), (0.45, 1.75, 4.4), (0, 1.4, 0), k_(t, W_PANTS6, HU), fov=50, t=t, shake=0.04 * pulse(t, tp, .3)), DAY, {}
def s13(t):   # huss: low angle Dan in boxers, crowd bounces holding their pants
    o = []; street(o, False); per = 0.45
    pd(o, 'dan', T(0, 0, 0), {'face': VSHOCK if (t / per) % 2 < 1 else STAR, 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12}, t, 1.0, BXC[1], dots=True)
    ballp(o, (0.9, drib(t, per), 0.5))
    for i, (x, z) in enumerate(grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9)): dmini(o, x, z, 60 + i, t, hold=True, face=[STAR, GRIN][i % 2], jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 5.2), (0.2, 1.9, 0), (0.6, 0.8, 4.6), (0.2, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s14(t):   # huss from above: everybody in boxers dribbling
    o = []; street(o, False); per = 0.45; sp = grid(6, 4, 1.8, 1.7, z0=1, seed=9)
    for i, (x, z) in enumerate(sp):
        dmini(o, x, z, 70 + i, t, down=1.0 if i % 2 else 0.0, face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)))
        ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 9, 7.5), (0, 0.8, -1.8), (0, 7.5, 6.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=50, t=t), DAY, {}
def s15(t):   # but players have a plan: Milo struts in (moving straight out of huss)
    o = []; street(o, False); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM, nb=3)
    dmini(o, -1.9, z - 2.5, 80, t, hold=True, face=SIDEEYE); dmini(o, 1.9, z - 3.2, 81, t, hold=True, face=SIDEEYE)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_THREE8), fov=50, t=t), DAY, {}
def s16(t):   # three belts. super tight: close on the waist, belts cinch (squeeze), gold buckles glint
    o = []; street(o, False); sq = 1 - 0.06 * k_(t, X('Super'), X('tight.') + .1)
    milo(o, 0, 0, t, SMUG, dict(aL=-0.4, aR=-0.4, sL=0.25, sR=0.25, squash=1.0 / sq), nood=None, nb=3)
    for j in range(3): rayburst(o, (0, 0.8 + 0.085 * j, 0.38), t, W_THREE8 + 0.15 * j, GOLD, 0.35, .25)
    return o, cam((0.1, 1.05, 2.4), (0, 0.72, 0), (0.08, 1.0, 2.0), (0, 0.72, 0), k_(t, W_THREE8, L9), fov=46, t=t), DAY, {}
def s17(t):   # so I lie all day: finger guns, the crowd stares at his waist
    o = []; street(o, False); milo(o, 0, 0, t, tk(t, L9, W_SEVEN, SMUG, GRIN), dict(aR=-1.6, eR=0.3, sR=0.2, aL=-1.6, eL=0.3, sL=0.2, lean=-0.05), nood=SIDEEYE, nb=3)
    for i, (x, z) in enumerate([(-1.6, -1.2), (1.6, -1.3), (-0.8, -2.4), (0.9, -2.5)]): dmini(o, x, z, 90 + i, t, hold=True, face=SHOCK, lean=0.25, nod=0.35)
    return o, cam((0.3, 2.3, 4.6), (0, 1.8, 0), (0.25, 2.25, 4.0), (0, 1.8, 0), k_(t, L9, W_SEVEN), fov=48, t=t), DAY, {}
def s18(t):   # I'm seven feet tall: Milo on tiptoes stretching, belts creak and hold
    o = []; street(o, False); st = 1 + 0.25 * k_(t, W_SEVEN, W_SEVEN + .4)
    milo(o, 0, 0, t, GRIN, dict(aL=-2.9, aR=-2.9, squash=st, bounce=0.15 * (st - 1) * 4), nood=HAMSHOUT, nb=3)
    dmini(o, 1.3, -0.4, 95, t, hold=True, face=VSHOCK, yaw=-0.4)
    return o, cam((0.3, 1.2, 5.2), (0, 2.3, 0), (0.25, 1.3, 4.7), (0, 2.5, 0), k_(t, W_SEVEN, W_I9), fov=52, t=t, shake=0.02), DAY, {}
def s19(t):   # I own a jet: holds up a tiny toy jet
    o = []; street(o, False); P = dict(aR=-2.4, eR=0.4, sR=0.1)
    milo(o, 0, 0, t, tk(t, W_I9, W_JET + .2, SMUG, GRIN), P, nood=SIDEEYE, nb=3)
    jet(o, hand_mat(T(0, 0, 0), 'milo', {**idle(t), **P}, 1) @ T(0, -0.05, 0.1) @ RX(-0.8), 1.4)
    return o, cam((0.2, 2.6, 4.0), (0.2, 2.5, 0), (0.15, 2.6, 3.5), (0.25, 2.6, 0), k_(t, W_I9, W_PSTAY), fov=48, t=t), DAY, {}
def s20(t):   # pants stay up: low on the belts, gold rays, Milo STAR
    o = []; street(o, False); milo(o, 0, 0, t, STAR, dict(aL=-0.4, aR=-0.4, sL=0.3, sR=0.3), nood=None, nb=3)
    rayburst(o, (0, 1.05, 0.4), t, W_PSTAY + .2, GOLD, 0.9, .4)
    return o, cam((0.3, 0.9, 3.0), (0, 1.6, 0), (0.25, 0.95, 2.6), (0, 1.7, 0), k_(t, W_PSTAY, N1), fov=56, t=t), DAY, {}
def s21(t):   # Noodle: "Bro is four feet."
    o = []; street(o, False); return ncu(o, t, N1, W_FEET + .4, DAY, flat=True)
def s22(t):   # Milo next to a measuring stick: tiny. Noodle deadpan on his shoulder
    o = []; street(o, False); milo(o, 0.35, 0, t, SIDEEYE, dict(aR=-0.3), nood=HAMFLAT, nb=3)
    box(o, T(-0.55, 1.6, -0.1), 0.06, 1.6, 0.03, SNOW, 0.02, 0.3)
    for k in range(13): box(o, T(-0.47, 0.25 * k + 0.1, -0.07), 0.07 if k % 4 else 0.14, 0.012, 0.01, RED, 0.005, 0.3, shadow=False)
    box(o, T(-0.4, 1.27, -0.07), 0.12, 0.02, 0.01, YEL, 0.005, 0.3, 1.0, shadow=False)
    return o, cam((0.1, 2.0, 5.2), (0, 1.65, 0), (0.08, 1.95, 4.7), (0, 1.65, 0), k_(t, W_FEET, L11), fov=48, t=t), DAY, {}
def s23(t):   # then came the big election: wide, the stage in the street, the crowd in front
    o = []; street(o); podium(o)
    audience(o, t, lambda i, x, z: dict(hold=i % 3 == 0, face=[GRIN, HAPPY, STAR][i % 3], jump=0.05 * abs(math.sin(t * 6 + i))))
    return o, cam((0.5, 4.2, 10.5), (0, 2.0, SZ), (0.4, 3.8, 9.6), (0, 2.0, SZ), k_(t, L11, W_MAYOR11), fov=50, t=t), DAY, {}
def s24(t):   # Mayor Hush climbed on stage: low angle, he steps up onto the stage
    o = []; street(o); podium(o); k = k_(t, W_MAYOR11, L12 - .2)
    mayor(o, -1.6 + 1.6 * k, SZ + 0.6 + 1.0 * (1 - k), t, SMUG, {**walk(t, 6, .3 * (1 - k))}, y=SY * min(1, k * 1.6))
    return o, cam((0.6, 0.9, 4.6), (0, 2.6, SZ), (0.4, 1.0, 4.1), (0, 2.8, SZ), k, fov=54, t=t), GLOOM, {}
def s25(t):   # "I never ate the town's Christmas cookies!": hand on heart, crumbs on his face
    o = []; street(o); podium(o, z=SZ + 1.15); Hd, M = mayor(o, 0, SZ + 0.6, t, tk(t, L12, L13 - .1, SMUG, YELL), dict(aR=-1.4, eR=1.9, sR=-0.35), y=SY)
    for k in range(6): sph(o, Hd @ T(-0.25 + 0.1 * k, -0.2 - 0.03 * (k % 2), 0.36) @ S(0.025), COOK, 0.3)
    cookie(o, Hd @ T(0.2, -0.32, 0.37) @ RX(1.4), 0.4)
    return o, cam((0.3, SY + 2.6, SZ + 4.2), (0, SY + 2.5, SZ), (0.25, SY + 2.6, SZ + 3.6), (0, SY + 2.5, SZ), k_(t, L12, L13), fov=46, t=t), DAY, {}
def s26(t):   # whoosh. his pants dropped: low angle, red polka boxers
    o = []; street(o); tp = L13 + .05; k = k_(t, tp, tp + .25)
    mayor(o, 0, SZ + 0.6, t, VSHOCK, dict(aL=-0.6, aR=-0.6), down=k, y=SY); thrown(o, (0, SY + 1.2, SZ + 0.6), t, tp)
    return o, cam((0.5, 0.8, SZ + 5.0), (0, SY + 1.4, SZ), (0.4, 0.85, SZ + 4.5), (0, SY + 1.5, SZ), k_(t, L13, W_AND13), fov=54, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .15 * pulse(t, tp, .12)}
def s27(t):   # ...and a thousand cookies fell out: cookies pour out of his boxers into a mountain on the stage, the crowd gasps
    o = []; street(o); d = t - W_AND13; h = 1.6 * k_(t, W_AND13, HEL - .1)
    mayor(o, 0, SZ + 0.2, t, WINCE, dict(aL=-2.4, aR=-2.4), down=1.0, y=SY)
    cookie_pile(o, (0, SY, SZ + 0.9), h, 1.2 * min(1, 0.4 + h), 70)
    r = random.Random(1)
    for i in range(22):
        u = (d * 1.6 + r.random()) % 1; cookie(o, T(r.uniform(-0.4, 0.4), SY + 0.75 - 0.9 * u, SZ + 0.45 + 0.5 * u) @ RX(u * 8 + i), 0.9)
    audience(o, t, lambda i, x, z: dict(face=VSHOCK, yaw=math.pi + (0.7 if x < 0 else -0.7)), sides=True)
    return o, cam((0.4, 2.9, 4.6), (0, 1.7, SZ + 0.5), (0.35, 2.8, 4.0), (0, 1.7, SZ + 0.5), k_(t, W_AND13, HEL), fov=50, t=t), DAY, {}
def s28(t):   # {helly}: deadpan extreme close-up of Noodle
    o = []; street(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L15), fov=44, t=t, sway=0), DAY, HELLY
def s29(t):   # the whole town yelled, you're fired!: angry crowd, fists up
    o = []; street(o); mayor(o, 0, SZ + 0.2, t, CRY, dict(aL=-0.3, aR=-0.3), down=1.0, y=SY); cookie_pile(o, (0, SY, SZ + 0.9), 1.6, 1.2, 70)
    audience(o, t, lambda i, x, z: dict(face=[YELL, ANGRY][i % 2], arms=1.0 if t > W_FIRED - .1 else 0.4, jump=0.15 * abs(math.sin(t * 12 + i)) * (t > W_FIRED - .1)))
    return o, cam((0.4, 2.2, 7.6), (0, 1.9, 0), (0.35, 2.1, 6.8), (0, 1.9, 0), k_(t, L15, L16), fov=52, t=t, shake=0.05 * pulse(t, W_FIRED, .3)), GLOOM, {}
def s30(t):   # they wanted a mayor whose pants...: the crowd looks around at everybody's pants
    o = []; street(o, False)
    for i, (x, z) in enumerate(grid(6, 3, 1.6, 1.5, z0=0.5, seed=13)): dmini(o, x, z, 100 + i, t, down=1.0 if i % 3 == 0 else 0.0, hold=i % 3 == 1, face=SIDEEYE, yaw=0.9 * math.sin(t * 3 + i), nod=0.3)
    return o, cam((0.3, 4.0, 7.4), (0, 1.2, -1.0), (0.25, 3.8, 6.8), (0, 1.2, -1.0), k_(t, L16, W_PANTS16), fov=50, t=t), DAY, {}
def s31(t):   # ...never fall down. Me.: everybody turns to Milo, spotlight, gold belts glint
    o = []; street(o, False); kk = eout((t - W_PANTS16) / .35)
    for i, (x, z) in enumerate(grid(6, 2, 1.6, 1.5, z0=-1.2, seed=14)): dmini(o, x, z, 110 + i, t, point=kk > .6, face=STAR if t > W_ME else SHOCK, yaw=0.15 * math.sin(i))
    milo(o, 0, 1.4, t, SMUG if t < W_ME else STAR, dict(aL=-0.5, aR=-2.6, sR=0.3), nood=STAR, nb=3, yaw=math.pi * 0 + 0.0)
    cone(o, T(0, 4.5, 1.4) @ S(1.4, 4.5, 1.4), C('#FFF6C8'), 0.1, 0.25, shadow=False) if t > W_ME - .1 else None
    rayburst(o, (0, 1.0, 1.8), t, W_ME, GOLD, 1.0, .35)
    return o, cam((0.3, 2.5, 6.4), (0, 1.8, 0.6), (0.25, 2.4, 5.6), (0, 1.9, 0.8), k_(t, W_PANTS16, L17), fov=50, t=t), DAY, {}
def s32(t):   # Mayor Milo: on the stage with the sash, confetti
    o = []; street(o); podium(o, x=0.9, z=SZ + 1.1)
    milo(o, 0, 0, t, STAR, dict(aL=-2.7, aR=-2.7, sL=0.3, sR=0.3), nood=STAR, narms=1.0, nb=3, mayor=True, root=T(-0.3, SY, SZ + 0.6))
    confetti(o, (0, 5.0, SZ), t - L17, n=60, seed=4, spread=5)
    return o, cam((0.3, SY + 2.3, SZ + 5.0), (-0.2, SY + 1.9, SZ), (0.25, SY + 2.2, SZ + 4.3), (-0.2, SY + 1.9, SZ), k_(t, L17, W_THREE17), fov=50, t=t), DAY, {}
def s33(t):   # three belts, big chair: Milo in a giant golden throne, feet dangling
    o = []; street(o); chair(o, 0, SZ + 0.2)
    milo(o, 0, 0, t, SMUG, dict(kL=1.5, kR=1.5, lL=-1.5, lR=-1.5, aL=-0.3, aR=-0.3, eL=0.6, eR=0.6, lean=-0.05), nood=HAM, nb=3, mayor=True, root=T(0, SY + 0.8, SZ + 0.45))
    return o, cam((0.6, SY + 2.0, SZ + 5.5), (0, SY + 1.7, SZ), (0.5, SY + 2.0, SZ + 4.8), (0, SY + 1.8, SZ), k_(t, W_THREE17, L18), fov=50, t=t), DAY, {}
def s34(t):   # at my first speech: wide from behind the crowd, Milo at the podium
    o = []; street(o); podium(o)
    milo(o, 0, 0, t, tk(t, L18, W_KID, SMUG, GRIN), dict(aR=-1.8, eR=0.5), nood=HAM, nb=3, mayor=True, root=T(0, SY, SZ + 0.4))
    audience(o, t, lambda i, x, z: dict(face=HAPPY))
    return o, cam((0.4, 3.4, 9.0), (0, 2.2, SZ), (0.35, 3.2, 8.2), (0, 2.2, SZ), k_(t, L18, W_KID), fov=48, t=t), DAY, {}
def s35(t):   # a kid asked... can you even be mayor?: kid in the front row, hand up
    o = []; street(o); podium(o)
    guy(o, 'kidg', 0, 1.6, t, tk(t, X('can', W_KID), L19 - .1, SIDEEYE, YELL) if t > X('can', W_KID) - .1 else SIDEEYE, dict(aR=-2.9, eR=0.1, sR=0.2), yaw=math.pi + 0.2)
    milo(o, 0, 0, t, SHOCK if t > X('can', W_KID) + .3 else SMUG, dict(aR=-1.8, eR=0.5), nood=HAM, nb=3, mayor=True, root=T(0, SY, SZ + 0.4))
    return o, cam((-1.2, 2.1, 4.4), (0, 2.0, 0.5), (-1.0, 2.1, 3.9), (0, 2.0, 0.5), k_(t, W_KID, L19), fov=52, t=t), DAY, {}
def s36(t):   # I took a deep breath...: close on Milo, chest puffs up, a sweat drop
    o = []; street(o); podium(o); br = 1 + 0.08 * k_(t, X('took', L19), X('breath...', L19) + .3)
    Hd = milo(o, 0, 0, t, WINCE, dict(aL=-0.5, aR=-0.5, squash=br, nod=-0.1 * (br - 1) * 10), nood=SHOCK, nb=3, snap=SN, mayor=True, root=T(0, SY, SZ + 0.4))
    sph(o, Hd @ T(0.3, 0.22, 0.33) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3, shadow=False)
    return o, cam((0.2, SY + 2.3, SZ + 3.4), (0, SY + 2.0, SZ + 0.4), (0.15, SY + 2.25, SZ + 2.9), (0, SY + 2.0, SZ + 0.4), k_(t, L19, W_AND19), fov=46, t=t), GLOOM, {}
def s37(t):   # ...and said, of course: finger guns, smooth grin
    o = []; street(o); podium(o)
    milo(o, 0, 0, t, tk(t, W_AND19, L20 - .1, SMUG, GRIN), dict(aR=-1.6, eR=0.3, sR=0.2, aL=-1.6, eL=0.3, sL=0.2, lean=-0.05), nood=VSHOCK, nb=3, snap=SN, mayor=True, root=T(0, SY, SZ + 0.4))
    return o, cam((0.3, SY + 2.0, SZ + 4.2), (0, SY + 1.8, SZ + 0.4), (0.25, SY + 2.0, SZ + 3.6), (0, SY + 1.8, SZ + 0.4), k_(t, W_AND19, L20), fov=48, t=t), DAY, {}
def s38(t):   # snap. snap. snap.: close on the belts, they burst one by one
    o = []; street(o, False); milo(o, 0, 0, t, VSHOCK, dict(aL=-0.4, aR=-0.4, sL=0.25, sR=0.25), nood=None, nb=3, snap=SN)
    for s_ in SN: rayburst(o, (0, 0.9, 0.4), t, s_, YEL, 0.6, .2)
    return o, cam((0.1, 1.05, 2.5), (0, 0.72, 0), (0.08, 1.0, 2.1), (0, 0.72, 0), k_(t, L20, W_ALL20), fov=48, t=t, shake=0.05 * max(pulse(t, SN[0], .2), pulse(t, SN[1], .2), pulse(t, SN[2], .2))), DAY, {}
def s39(t):   # all three belts flew off: Milo on stage, belt pieces flying into the sky
    o = []; street(o); podium(o, x=1.0, z=SZ + 1.1)
    milo(o, 0, 0, t, VSHOCK, dict(aL=-2.4, aR=-2.4), nood=HAMSHOUT, narms=1.0, nb=3, snap=SN, mayor=True, root=T(-0.3, SY, SZ + 0.6))
    d = t - W_ALL20
    for j in range(3):
        for q in (-1, 1): box(o, T(-0.3 + q * (0.5 + 1.2 * d + 0.3 * j), SY + 1.2 + 3.0 * d + 0.4 * j, SZ + 0.8) @ RZ(q * (5 * d + j)), 0.3, 0.035, 0.03, LEATH, 0.02, 0.5)
    return o, cam((0.3, SY + 1.8, SZ + 5.4), (-0.2, SY + 2.0, SZ), (0.25, SY + 1.8, SZ + 4.9), (-0.2, SY + 2.3, SZ), k_(t, W_ALL20, L21), fov=52, t=t), DAY, {}
def s40(t):   # my pants shot up...: low angle, the pants rocket straight up off Milo
    o = []; street(o); tp = W_SHOT - .05; k = k_(t, tp, tp + .6)
    milo(o, 0, 0, t, VSHOCK, dict(aL=-0.6, aR=-0.6), nood=HAMSHOUT, down=1.0 if t > tp else 0.0, gone=True, mayor=True, root=T(0, SY, SZ + 0.6))
    if t > tp: pants_obj(o, T(0, SY + 0.9 + 9 * k * k, SZ + 0.6) @ RZ(3 * k), DENIM)
    thrown(o, (0, SY + 1.2, SZ + 0.6), t, tp)
    return o, cam((0.4, 0.7, SZ + 4.4), (0, SY + 2.0, SZ), (0.3, 0.7, SZ + 4.0), (0, SY + 2.6, SZ), k_(t, L21, W_CLOCK), fov=58, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .12 * pulse(t, tp, .12)}
def s41(t):   # ...over the clock tower: wide down the street, the pants fly over the tower
    o = []; street(o); k = k_(t, W_CLOCK - .2, L22 + .1)
    p = arcp((0.5, 3.5, -17.0), (0, 10.0, -37.0), k, 3.0); pants_obj(o, T(*p) @ RZ(6 * k) @ S(2.2), DENIM)
    return o, cam((2.0, 4.0, -12.0), (0, 8.0, -34.0), (1.8, 4.2, -13.0), (0, 8.5, -34.0), k, fov=48, t=t), DAY, {}
def s42(t):   # everybody saw my underwear: wide, the crowd points and laughs at Milo in heart boxers on stage
    o = []; street(o); podium(o, x=1.1, z=SZ + 1.1)
    milo(o, 0, 0, t, CRY, dict(aL=-0.2, aR=-0.2, eL=1.5, eR=1.5, sL=-0.2, sR=-0.2), nood=HAMFLAT, down=1.0, gone=True, mayor=True, root=T(-0.3, SY, SZ + 0.6))
    audience(o, t, lambda i, x, z: dict(point=True, face=GIRLLAUGH, yaw=math.pi + (0.7 if x < 0 else -0.7), jump=0.1 * abs(math.sin(t * 10 + i))), sides=True)
    return o, cam((0.4, 2.9, 6.4), (0, 1.9, SZ + 0.3), (0.35, 2.8, 5.6), (0, 1.9, SZ + 0.3), k_(t, L22, W_WITH), fov=50, t=t), DAY, {}
def s43(t):   # with little hearts on it: close on the heart boxers, Milo blushes, hides them
    o = []; street(o, False); k = k_(t, X('hearts', W_WITH), X('it.', W_WITH))
    milo(o, 0, 0, t, BLUSH, dict(aL=-0.4 * k, aR=-0.4 * k, eL=1.2 * k, eR=1.2 * k, sL=-0.2, sR=-0.2), nood=None, down=1.0, gone=True)
    return o, cam((0.15, 1.4, 2.6), (0, 1.2, 0), (0.12, 1.5, 2.3), (0, 1.35, 0), k_(t, W_WITH, N2), fov=48, t=t), DAY, {}
def s44(t):   # Noodle: "Bro. Nice hearts."
    o = []; street(o, False); return ncu(o, t, N2, L24 - .3, DAY, flat=True)
def s45(t):   # so the town needed a mayor who never wears pants: the crowd thinks, hands on chins
    o = []; street(o); podium(o)
    audience(o, t, lambda i, x, z: dict(face=[SIDEEYE, WINCE, NEUTRAL][i % 3], hold=i % 2 == 0, nod=0.15 * math.sin(t * 3 + i), yaw=0.6 * math.sin(t * 2 + i)), z0=3.0, seed=20)
    return o, cam((0.3, 2.6, 8.4), (0, 1.5, 1.0), (0.25, 2.5, 7.8), (0, 1.5, 1.0), k_(t, L24, W_WEARS), fov=50, t=t), DAY, {}
def s46(t):   # ...never wears pants: everybody looks down at the bunny
    o = []; street(o, False); bunny(o, T(0, 0, 0.6) @ S(1.5), t, HAM)
    for i, (x, z) in enumerate([(-1.3, -0.4), (1.3, -0.5), (-0.5, -1.3), (0.6, -1.4)]): dmini(o, x, z, 130 + i, t, face=SHOCK, nod=0.6 * k_(t, W_WEARS, W_WEARS + .3), hold=True)
    return o, cam((0.2, 3.0, 4.0), (0, 0.9, 0.3), (0.15, 2.8, 3.5), (0, 0.9, 0.3), k_(t, W_WEARS, L25), fov=50, t=t), DAY, {}
def s47(t):   # the bunny. he won every vote: bunny with tiny top hat + sash on the podium, ballots raining
    o = []; street(o); podium(o)
    bunny_mayor(o, T(0, SY + 1.25, SZ + 0.85) @ S(1.3), t, GRIN if t > X('won', L25) else HAM)
    ballots(o, t, L25); audience(o, t, lambda i, x, z: dict(face=STAR, arms=1.0), n=7)
    return o, cam((0.2, SY + 2.0, SZ + 4.0), (0, SY + 1.7, SZ + 0.85), (0.15, SY + 2.0, SZ + 3.4), (0, SY + 1.7, SZ + 0.85), k_(t, L25, PAT), fov=50, t=t), DAY, {}
def s48(t):   # PATRYK: the mayor bunny screams with joy
    o = []; street(o); podium(o); j = 0.2 * abs(math.sin(t * 11))
    bunny_mayor(o, T(0, SY + 1.25 + j, SZ + 0.85) @ S(1.6 + 0.1 * abs(math.sin(t * 20))), t, HAMSHOUT); rayburst(o, (0, SY + 2.3 + j, SZ + 0.6), t, PAT, YEL, 2.0, .5)
    ballots(o, t, L25)
    return o, cam((0, SY + 2.2, SZ + 3.6), (0, SY + 2.0, SZ + 0.85), (0, SY + 2.2, SZ + 3.0), (0, SY + 2.0, SZ + 0.85), k_(t, PAT, L27), fov=50, t=t, shake=0.05), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s49(t):   # the whole town partied in the snow
    o = []; street(o); podium(o); bunny_mayor(o, T(0, SY + 1.25, SZ + 0.85) @ S(1.3), t, GRIN)
    for i, (x, z) in enumerate(grid(7, 3, 1.5, 1.4, z0=2.0, seed=21)): dmini(o, x, z, 140 + i, t, down=1.0 if i % 3 == 0 else 0.0, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i)))
    confetti(o, (0, 5.0, 0), t - L27, n=70, seed=3, spread=7)
    return o, cam((0.5, 3.4, 9.4), (0, 1.8, 0), (0.4, 3.2, 8.6), (0, 1.8, 0), k_(t, L27, W_EVEN27), fov=52, t=t), DAY, {}
def s50(t):   # even the potato sang
    o = []; street(o, False); potato(o, T(0, 0, 0), t, 1.0 * (t > X('sang.', L27) - .1))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, W_EVEN27, PAPA), fov=48, t=t), DAY, {}
def s51(t):   # papa fritas: potato sings, Noodle on top, Milo (boxers) and Grandma dance
    o = []; street(o, False); potato(o, T(0, 0, -1.0), t, 1.0); noodle(o, T(0, 3.45 + 0.1 * abs(math.sin(t * 9)), -1.0) @ S(0.8), {'face': STAR, 'arms': 1.0}, t=t)
    j = 0.2 * abs(math.sin(t * 9)); granny(o, -2.0, 0.6, t, STAR, dict(bounce=j, aL=-2.6, aR=-2.6), yaw=0.4); milo(o, 2.0, 0.6, t, GRIN, dance(t, 0, GRIN), nood=None, yaw=-0.4, down=1.0, gone=True)
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.8, 7.8), (0, 2.5, 0), (-0.8, 2.8, 7.0), (0, 2.5, 0), k_(t, PAPA, PAPA + 1.6), fov=50, t=t), DAY, {}
def s52(t):   # wide party with the mayor bunny on the stage
    o = []; street(o); podium(o); bunny_mayor(o, T(0, SY + 1.25 + 0.15 * abs(math.sin(t * 9)), SZ + 0.85) @ S(1.3), t, GRIN); potato(o, T(-2.2, SY, SZ + 0.3) @ S(0.8), t, 1.0)
    for i, (x, z) in enumerate(grid(7, 3, 1.5, 1.4, z0=2.0, seed=22)): dmini(o, x, z, 160 + i, t, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i)), down=1.0 if i % 4 == 0 else 0.0)
    confetti(o, (0, 6.0, -1), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0, 8.0, 10.0), (0, 1.4, -0.5), (0, 6.5, 9.0), (0, 1.6, -0.5), k_(t, PAPA + 1.6, L29), fov=52, t=t), DAY, {}
def s53(t):   # and me? I'm the bunny's assistant now: Milo in heart boxers holds a tiny umbrella over the mayor bunny
    o = []; street(o, False); P = dict(aR=-1.3, eR=0.6, sR=0.1)
    milo(o, 0, 0, t, SAD, P, nood=HAMFLAT, down=1.0, gone=True)
    carrot(o, hand_mat(T(0, 0, 0), 'milo', {**idle(t), **P}, 1) @ T(0, -0.1, 0.1) @ RX(1.2), 1.4)
    bunny_mayor(o, T(0.75, 0, 0.9) @ S(1.1), t, SMUG if False else GRIN)
    return o, cam((0.4, 2.0, 4.6), (0.3, 1.5, 0.3), (0.35, 2.0, 4.0), (0.3, 1.5, 0.3), k_(t, L29, W_NO29), fov=50, t=t), GLOOM, {'sat': 0.8}
def s54(t):   # no belts allowed: the sign; Milo holds his new pants up with both hands
    o = []; street(o, False); sign(o, T(-1.0, 0, -0.4) @ RY(0.2))
    milo(o, 0.5, 0.3, t, WINCE, dict(), nood=SIDEEYE, hold=True, yaw=-0.2)
    return o, cam((0.2, 2.5, 5.2), (-0.2, 2.0, 0), (0.15, 2.5, 4.6), (-0.2, 2.0, 0), k_(t, W_NO29, L30), fov=48, t=t), DAY, {}
def s55(t):   # so I never lie anymore. because...: Milo clamps his mouth shut
    o = []; street(o, False)
    milo(o, 0, 0.4, t, WINCE, dict(aR=-2.2, eR=2.0, sR=-0.35, aL=-0.3, eL=1.1, sL=-0.12), nood=SIDEEYE)
    for i, (x, z) in enumerate([(-1.9, -2.0), (1.9, -2.4), (-0.8, -3.4)]): dmini(o, x, z, 170 + i, t, hold=True, face=SIDEEYE)
    return o, cam((0.4, 2.5, 5.0), (0, 2.1, 0), (0.35, 2.45, 4.4), (0, 2.1, 0), k_(t, L30, W_BEC), fov=48, t=t), DAY, {}
def s56(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PANTS1 - .1, s02), (L2 - .08, s03), (W_AND2 - .08, s04), (L3 - .1, s05), (W_GR3 - .08, s06), (L4 - .08, s07), (W_THREE4 - .1, s08),
        (L5 - .08, s09), (W_I5 - .08, s10), (L6 - .08, s11), (W_PANTS6 - .08, s12), (HU - .08, s13), (HU + 1.3, s14), (L8 - .1, s15), (W_THREE8 - .08, s16),
        (L9 - .08, s17), (W_SEVEN - .1, s18), (W_I9 - .08, s19), (W_PSTAY - .08, s20), (N1 - .1, s21), (W_FEET - .1, s22), (L11 - .1, s23), (W_MAYOR11 - .08, s24),
        (L12 - .08, s25), (L13 - .08, s26), (W_AND13 - .08, s27), (HEL - .1, s28), (L15 - .1, s29), (L16 - .08, s30), (W_PANTS16 - .08, s31), (L17 - .08, s32),
        (W_THREE17 - .08, s33), (L18 - .08, s34), (W_KID - .1, s35), (L19 - .08, s36), (W_AND19 - .08, s37), (L20 - .08, s38), (W_ALL20 - .08, s39), (L21 - .08, s40),
        (W_CLOCK - .15, s41), (L22 - .1, s42), (W_WITH - .08, s43), (N2 - .1, s44), (L24 - .1, s45), (W_WEARS - .1, s46), (L25 - .08, s47), (PAT - .08, s48),
        (L27 - .08, s49), (W_EVEN27 - .08, s50), (PAPA - .08, s51), (PAPA + 1.6, s52), (L29 - .08, s53), (W_NO29 - .08, s54), (L30 - .08, s55), (W_BEC - .1, s56)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['ONE LIE', 'PANTS DOWN']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['lie,'], ['underwear.'], ['ugly.'], ['old.'], ['letters.'], ['best.'], ['belts.'], ['tight.'], ['jet.'], ['feet.'], ['cookies!'], ['Whoosh.'],
               ['fired!'], ['Me.'], ['course.'], ['Snap.'], ['tower.'], ['hearts.'], ['bunny.'], ['vote.'], ['sang.'], ['allowed.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 32
