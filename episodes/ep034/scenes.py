"""Episode 34 (leftover party in Grandma's kitchen): in this town, eat the last cookie and you wash every dish.
ep022/ep033 model: frame 1 = Milo big face + kitchen party crowd + HOOK; FIRST_HIT 0.3 s: the kid behind Milo eats the last cookie and
a stack of dirty plates slams onto him. Montage: Grandma did it once -> still washing; the baker ate two -> plate mountain; the mailman
only licked one -> mails clean spoons; Dan dries plates by dribbling them ({huss}). Party: fifty people, one cookie, nobody moves;
Noodle: "Bro. It's just a cookie." Mayor Hush walks in (big belly, big fork) but hates dishes. Milo's smooth player move: bake another
every time somebody grabs one -> ten, a hundred, a thousand cookies; the oven goes boom; cookies bury the kitchen and the dog ({helly}).
Milo gets tired, stops for one second: one cookie left; the mayor pushes it into Milo's mouth. Crunch. Every dirty plate in town flies
to Milo's house (bathtub, head). The bunny calls everybody ({patryk}), the whole town helps wash, the potato sings ({papa_fritas});
Noodle: "Bro. You missed a spot." The mayor: full belly, no dishes (the mayor wins). Milo will never bake again, because... -> line 1."""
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
# ======================= episode 34
FIRST_HIT = 0.3
CARROT = C('#FF8A1E'); PURSE = C('#8E2E4C')
WHITE_ = C('#FFFFFF'); COOK = C('#D9A15B'); CHIP = C('#4A2A16'); DIRT = C('#9A6B3A'); CAB = C('#E8604A'); STEEL = C('#C9CED8')
MINT = C('#BDE5DD'); TABLEC = C('#E23B3B'); WOODT = C('#8B5A2B'); SPONGE = C('#FFD23F'); TUB = C('#F4F8FB'); TILEB = C('#9FD0F0')
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.1)); DIM = dict(ENV_ROOM, sunc=hexc('#D8D8F0', 1.35), sky=hexc('#B8B8D8', 0.85))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
CHARS['kidc'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), pants=C('#7A4D2E'), hair=C('#4A2E1A'), hairstyle='pony', face=HAPPY)

# ---------- word times
L1 = X('In'); W_LAST = X('last'); W_WASH = X('wash'); L2 = X('One'); W_AND2 = X('and', L2); W_FLIES = X('flies')
L3 = X('Grandma'); W_SHE = X("She's"); L4 = X('The', W_SHE); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_NOW5 = X('Now', L5)
L6 = X('And', W_NOW5); W_BY = X('by', L6); HU = X('Huss!'); L8 = X('Today'); L9 = X('Fifty'); W_ONE9 = X('One', L9); W_NOBODY = X('Nobody')
N1 = X('Bro.'); L11 = X('Then'); W_BIG1 = X('Big', L11); W_BIG2 = X('Big', W_BIG1 + .05); L12 = X('He', W_BIG2); W_BUT12 = X('but', L12)
L13 = X('So', W_BUT12); W_PLAYER = X('player'); L14 = X('Every', L13); W_BAKED = X('baked'); L15 = X('Ten'); W_HUND = X('A', L15); W_THOU = X('A', W_HUND + .05)
L16 = X('The', W_THOU); W_AND16 = X('and', L16); W_BOOM = X('boom.'); L17 = X('Cookies', W_BOOM); W_KIT17 = X('kitchen...', L17); W_DOG = X('and', W_KIT17)
HEL = X('What'); L19 = X('The', HEL); W_CHEER = X('cheered'); L20 = X('But', L19); W_I20 = X('I', L20); L21 = X('One', W_I20); W_MAYOR21 = X('The', L21)
L22 = X('He', W_MAYOR21); W_CRUNCH = X('Crunch.'); L23 = X('Every', W_CRUNCH); W_TO23 = X('to', L23); L24 = X('Plates'); W_PL2 = X('Plates', L24 + .1)
L25 = X('The', W_PL2); W_CALLED = X('called'); PAT = X('Patryk!'); L27 = X('Now', PAT); W_EVEN = X('Even'); PAPA = X('Papa'); N2 = X('Bro.', PAPA)
W_SPOT = X('spot.'); L30 = X('And', N2); W_NO = X('No', L30); L31 = X('So', W_NO); W_BEC = X('Because...')

# ---------- props
def cookie(o, M, s=1.0, glow=0.0):
    cyl(o, M @ S(0.2 * s, 0.035 * s, 0.2 * s), COOK, 0.3, glow)
    for k in range(5):
        a = k * 1.26 + 0.4; r = 0.1 * s * (0.5 + 0.5 * (k % 2))
        sph(o, M @ T(math.cos(a) * r, 0.035 * s, math.sin(a) * r) @ S(0.035 * s, 0.018 * s, 0.035 * s), CHIP, 0.4, shadow=False)
def plate(o, M, s=1.0, dirty=True):
    cyl(o, M @ S(0.3 * s, 0.018 * s, 0.3 * s), WHITE_, 0.8)
    cyl(o, M @ T(0, 0.012 * s, 0) @ S(0.2 * s, 0.01 * s, 0.2 * s), C('#EEF2F6'), 0.8, shadow=False)
    if dirty:
        for k, (x, z, r) in enumerate(((-0.08, 0.05, 0.07), (0.1, -0.04, 0.05), (0.02, 0.12, 0.04))):
            sph(o, M @ T(x * s, 0.024 * s, z * s) @ S(r * s, 0.008 * s, r * s), DIRT if k != 1 else C('#C0392B'), 0.2, shadow=False)
def stack(o, x, y, z, n, s=1.0, wob=0.0, t=0.0, dirty=True):
    """a stack of n plates standing on (x, y, z); wob makes it sway"""
    h = 0.045 * n * s
    for k in range(0, n, 3):
        yy = y + 0.045 * k * s; dx = wob * math.sin(t * 5) * (k / max(n, 1)) ** 2
        cyl(o, T(x + dx, yy + 0.0675 * s, z) @ S(0.3 * s, 0.066 * s, 0.3 * s), WHITE_, 0.7)
        cyl(o, T(x + dx, yy + 0.135 * s, z) @ S(0.305 * s, 0.006 * s, 0.305 * s), C('#C9D3DE'), 0.5, shadow=False)
    top = y + h; plate(o, T(x + wob * math.sin(t * 5), top, z), s, dirty)
    return top
def mtn(o, p, h, r0, n=70, seed=4, kind='plate'):
    """a mountain of plates or cookies"""
    if h <= 0.02: return
    x, y0, z = p; r = random.Random(seed)
    sph(o, T(x, y0, z) @ S(r0 * 0.92, h * 0.92, r0 * 0.8), C('#EEF2F6') if kind == 'plate' else C('#C98E4E'), 0.4)
    for i in range(n):
        a = r.random() * 6.28; b = r.random() ** 0.6 * 1.4
        px, py, pz = math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)
        M = T(x + px * r0 * 0.95, y0 + py * h * 0.96, z + pz * r0 * 0.84) @ RY(-a) @ RZ(-math.pi / 2 + b + r.uniform(-.4, .4))
        if kind == 'plate': plate(o, M @ RZ(math.pi / 2), 1.4, i % 2 == 0)
        else: cookie(o, M @ RZ(math.pi / 2), 2.0)
def arcp(a, b, k, h=1.5):
    a = np.array(a, float); b = np.array(b, float); p = a + (b - a) * k; p[1] += h * 4 * k * (1 - k); return tuple(p)
def flyplates(o, srcs, dst, t, t0, t1, n=24, seed=1, h=3.0, dur=0.8, s=1.0, jit=0.6):
    r = random.Random(seed)
    for i in range(n):
        b = t0 + (t1 - t0) * i / n; a = t - b; src = srcs[i % len(srcs)]
        j = (r.uniform(-jit, jit), r.uniform(-jit, jit) * 0.5, r.uniform(-jit, jit))
        if 0 <= a <= dur:
            p = arcp(src, (dst[0] + j[0], dst[1] + j[1], dst[2] + j[2]), a / dur, h)
            plate(o, T(*p) @ RX(a * 7 + i) @ RZ(a * 5 + i), s)
def cookierain(o, c, t, t0, t1, n=60, spread=6.0, top=9.0, seed=5):
    r = random.Random(seed)
    for i in range(n):
        b = t0 + (t1 - t0) * r.random(); a = t - b
        if a < 0: continue
        y = top - 0.5 * 18 * a * a
        if y < 0.1: continue
        cookie(o, T(c[0] + r.uniform(-spread, spread), y, c[2] + r.uniform(-spread * 0.6, spread * 0.6)) @ RX(a * 6 + i) @ RZ(a * 4), 2.0)
def spoon(o, M, s=1.0):
    box(o, M @ T(0, 0.18 * s, 0), 0.025 * s, 0.18 * s, 0.012 * s, STEEL, 0.01, 0.95); sph(o, M @ T(0, 0.42 * s, 0) @ S(0.07 * s, 0.1 * s, 0.03 * s), STEEL, 0.95)
def bubbles(o, p, t, n=10, r0=0.6, seed=2, s=1.0):
    r = random.Random(seed)
    for i in range(n):
        u = (t * 0.5 + r.random()) % 1.0; a = r.random() * 6.28
        sph(o, T(p[0] + math.cos(a) * r0 * r.random(), p[1] + 0.5 * u * s, p[2] + math.sin(a) * r0 * 0.6 * r.random()) @ S((0.05 + 0.08 * r.random()) * s * (1 - 0.4 * u)), C('#E6F6FF'), 0.95, 0.35, shadow=False)
def sink(o, x, z, t, bub=1.0, w=1.0):
    """sink island facing the camera (+z): the washer stands behind it at z-0.9"""
    box(o, T(x, 0.5, z), w, 0.5, 0.55, CAB, 0.05, 0.3); box(o, T(x, 1.02, z), w + 0.05, 0.04, 0.6, WHITE_, 0.03, 0.5)
    box(o, T(x, 1.045, z), w * 0.6, 0.02, 0.36, C('#7FA9C2'), 0.03, 0.9, shadow=False)
    cyl(o, T(x, 1.3, z - 0.45) @ S(0.04, 0.28, 0.04), STEEL, 0.95); box(o, T(x, 1.56, z - 0.3), 0.035, 0.035, 0.16, STEEL, 0.02, 0.95)
    for k in range(3): box(o, T(x - 0.6 + 0.6 * k, 0.75, z + 0.56), 0.12, 0.03, 0.02, STEEL, 0.02, 0.9)
    if bub > 0: bubbles(o, (x, 1.08, z), t, int(12 * bub), 0.55 * w, seed=int(x * 10) + 3)
def oven(o, x, z, t, heat=0.0, shake=0.0, door=0.0):
    R = T(x + shake * math.sin(t * 53), 0, z) @ RZ(shake * 0.3 * math.sin(t * 41))
    col = tuple(a * (1 - heat * 0.6) + b * heat * 0.6 for a, b in zip(C('#DDE1E8'), C('#FF4A2A')))
    box(o, R @ T(0, 1.0, 0), 0.95, 1.0, 0.7, col, 0.06, 0.6, 0.3 * heat)
    box(o, R @ T(0, 2.03, 0), 0.95, 0.03, 0.7, C('#26262C'), 0.02, 0.6)
    for q in (-1, 1): cyl(o, R @ T(q * 0.45, 2.07, 0.1) @ S(0.25, 0.012, 0.25), C('#3A3A42'), 0.6, 1.2 * heat, shadow=False)
    D = R @ T(0, 0.2, 0.72) @ RX(door * 1.4)
    box(o, D @ T(0, 0.62, 0), 0.82, 0.62, 0.03, C('#B8BCC6'), 0.04, 0.7)
    box(o, D @ T(0, 0.66, 0.035), 0.55, 0.34, 0.01, C('#FF9A3C'), 0.02, 0.9, 0.5 + 2.5 * heat, shadow=False)
    box(o, D @ T(0, 1.15, 0.08), 0.6, 0.035, 0.035, STEEL, 0.02, 0.95)
    for k in range(4): cyl(o, R @ T(-0.6 + 0.4 * k, 1.82, 0.72) @ RX(math.pi / 2) @ S(0.07, 0.03, 0.07), INK, 0.5)
def fridge(o, x, z):
    box(o, T(x, 1.6, z), 0.8, 1.6, 0.6, C('#F4F6FA'), 0.08, 0.6); box(o, T(x, 2.2, z + 0.61), 0.78, 0.01, 0.01, C('#C9CED8'), 0.005, 0.5, shadow=False)
    for y in (1.4, 2.6): box(o, T(x - 0.6, y, z + 0.64), 0.03, 0.3, 0.04, STEEL, 0.02, 0.95)
    for k, col in enumerate((RED, YEL, BLUE, C('#35B862'))): box(o, T(x - 0.2 + 0.22 * k, 2.9 - 0.25 * (k % 2), z + 0.62), 0.08, 0.08, 0.02, col, 0.02, 0.4)
def ptable(o, x, z, w=1.4, d=0.8, cookies=1, seed=0):
    box(o, T(x, 0.98, z), w, 0.05, d, WOODT, 0.03, 0.4); box(o, T(x, 1.0, z), w + 0.04, 0.03, d * 0.7, TABLEC, 0.02, 0.2)
    for qx in (-1, 1):
        for qz in (-1, 1): box(o, T(x + qx * (w - 0.12), 0.48, z + qz * (d - 0.1)), 0.06, 0.48, 0.06, WOODT, 0.03, 0.4)
    if cookies is not None:
        plate(o, T(x, 1.04, z), 1.3, False)
        r = random.Random(seed)
        for k in range(min(cookies, 14)):
            a = r.random() * 6.28; rr = 0.0 if cookies == 1 else 0.22 * r.random()
            cookie(o, T(x + math.cos(a) * rr, 1.08 + 0.05 * (k // 5), z + math.sin(a) * rr) @ RY(r.random() * 6), 1.0)
def kitchen(o, t, tbl=(2.3, -2.4), cookies=1, heat=0.0, oshake=0.0, pile_h=0.0, door=0.0):
    ground(o, T(0, -0.5, 0) @ S(30, 0.5, 30), C('#F3E3C8'), checker=1.0)
    box(o, T(0, 3.6, -8.4), 10, 3.6, 0.2, MINT, 0.02, 0.2); box(o, T(0, 0.65, -8.15), 10, 0.65, 0.06, C('#F7F2E8'), 0.02, 0.3)
    for s in (-1, 1): box(o, T(s * 9.6, 3.6, -1), 0.2, 3.6, 10, C('#CFEDE6'), 0.02, 0.2)
    for x in (-1.6, 1.4):                       # windows with snow outside
        box(o, T(x, 3.6, -8.18), 0.95, 1.1, 0.06, WHITE_, 0.03, 0.3); box(o, T(x, 3.6, -8.12), 0.82, 0.97, 0.03, C('#8FC8FF'), 0.02, 0.6, 0.55)
        box(o, T(x, 3.6, -8.08), 0.03, 0.97, 0.02, WHITE_, 0.01, 0.3, shadow=False); box(o, T(x, 3.6, -8.08), 0.82, 0.03, 0.02, WHITE_, 0.01, 0.3, shadow=False)
        for k in range(5): sph(o, T(x - 0.6 + 0.3 * k, 2.8 + 1.6 * ((k * 0.37 + t * 0.15) % 1), -8.05) @ S(0.03), WHITE_, 0.2, 1.0, shadow=False)
    for k in range(26): sph(o, T(-9 + 0.72 * k, 5.6 - 0.35 * abs(math.sin(k * 0.6)), -8.15) @ S(0.22, 0.16, 0.12), C('#2F9E57'), 0.3)
    for k in range(26): sph(o, T(-8.7 + 0.72 * k, 5.35 - 0.35 * abs(math.sin(k * 0.6 + 0.3)), -8.0) @ S(0.07), [RED, YEL, BLUE, C('#3BE07A')][k % 4], 0.6, 1.4, shadow=False)
    box(o, T(-6.2, 0.5, -7.7), 2.6, 0.5, 0.55, CAB, 0.05, 0.3); box(o, T(-6.2, 1.02, -7.7), 2.65, 0.04, 0.6, WHITE_, 0.03, 0.5)        # counter
    box(o, T(-6.2, 4.4, -8.0), 2.6, 0.6, 0.3, CAB, 0.05, 0.3)
    for k in range(4): box(o, T(-8.0 + 1.25 * k, 4.4, -7.68), 0.5, 0.5, 0.02, C('#F28C78'), 0.03, 0.3, shadow=False)
    for i, x in enumerate((-8.0, -7.3, -5.2, -4.4)): stack(o, x, 1.06, -7.6, 8 + 5 * (i % 2))
    for k in range(3): mug(o, T(-6.3 + 0.45 * k, 1.06, -7.6), False)
    oven(o, 3.2, -7.5, t, heat, oshake, door); fridge(o, 6.8, -7.6)
    box(o, T(1.0, 0.5, -7.7), 1.2, 0.5, 0.55, CAB, 0.05, 0.3); box(o, T(1.0, 1.02, -7.7), 1.25, 0.04, 0.6, WHITE_, 0.03, 0.5)
    pine_tree(o, 8.2, -4.6, 1.3, snow=False)
    for i in range(10): sph(o, T(8.2 + math.sin(i * 2.4) * (1.3 - i * 0.1), 1.1 + i * 0.3, -4.6 + math.cos(i * 2.4) * 0.6) @ S(0.11), [RED, YEL, BLUE][i % 3], 0.5, 1.5, shadow=False)
    if tbl: ptable(o, tbl[0], tbl[1], cookies=cookies)
    if pile_h > 0: mtn(o, (0, 0, -3.0), pile_h, 9.0, 150, 7, 'cookie')
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    """any person + their accessories; returns head matrix, root, full pose"""
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'baker': chefhat(o, Hd)
    if who == 'mail': mailcap(o, Hd)
    if who == 'granny': sweater(o, M); glasses(o, Hd)
    return Hd, M, P
def glasses(o, Hd):
    for sx in (-1, 1): ring(o, Hd @ T(sx * 0.145, 0.03, 0.352), 0.095, C('#8A5AC8'), 0.013)
    box(o, Hd @ T(0, 0.04, 0.355), 0.05, 0.011, 0.008, C('#8A5AC8'), 0.006, 0.4)
def hp_(M, who, P, side=1): return tuple((hand_mat(M, who, P, side) @ np.array([0, 0, 0, 1.0]))[:3])
def mouth(Hd, fwd=0.42): return tuple((Hd @ np.array([0, -0.14, fwd, 1.0]))[:3])
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, belly=1.0, fork=True, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'mayor', 'mayor', M, P, t)
    if belly > 0:
        b = belly * (1 + 0.04 * math.sin(t * 6))
        sph(o, M @ T(0, 1.55, 0.3) @ S(0.68 * b, 0.62 * b, 0.5 * b), C('#5D6475'), 0.35)
        for k in range(3): sph(o, M @ T(0, 1.85 - 0.28 * k, 0.3 + 0.5 * b - 0.02) @ S(0.04), GOLD, 0.9)
    if fork:
        Hm = hand_mat(M, 'mayor', P, 1)
        box(o, Hm @ T(0, -0.6, 0.05), 0.045, 0.55, 0.03, STEEL, 0.02, 0.95)
        box(o, Hm @ T(0, -1.18, 0.05), 0.16, 0.05, 0.03, STEEL, 0.02, 0.95)
        for q in (-1.5, -0.5, 0.5, 1.5): box(o, Hm @ T(q * 0.1, -1.42, 0.05), 0.022, 0.22, 0.022, STEEL, 0.01, 0.95)
    return Hd, M, P
def tray(o, M, n=6):
    box(o, M, 0.55, 0.02, 0.4, STEEL, 0.02, 0.9)
    for k in range(n): cookie(o, M @ T(-0.36 + 0.36 * (k % 3), 0.04, -0.2 + 0.4 * (k // 3)), 1.0)
MITT = dict(mitt=True)
def baking(o, x, z, t, face=SMUG, yaw=0.0, n=6, nood=HAM, up=0.0):
    P = dict(aL=-1.2 - up, aR=-1.2 - up, eL=0.9, eR=0.9, sL=-0.12, sR=-0.12, mitt=True)
    M = T(x, 0, z) @ RY(yaw); Hd = milo(o, x, z, t, face, P, yaw=yaw, nood=nood)
    a = np.array(hp_(M, 'milo', {**idle(t), **P}, -1)); b = np.array(hp_(M, 'milo', {**idle(t), **P}, 1)); c = (a + b) / 2
    tray(o, T(*c) @ RY(yaw) @ T(0, 0.02, 0.1), n); return Hd
P1S = grid(7, 3, 1.6, 1.6, z0=-3.0, seed=3)
KID = (-1.25, -0.9)
def kid_eat(o, t, x, z, t0, who='kidb', yaw=0.3):
    """a kid eats the last cookie; at t0 a stack of dirty plates slams onto his head"""
    land = eout((t - t0 + 0.25) / 0.25)
    sq = 1.0 - 0.15 * pulse(t, t0, .25)
    P = dict(aR=-1.6, eR=1.7, sR=0.1, squash=sq) if t < t0 else dict(aL=-2.8, aR=-2.8, eL=0.5, eR=0.5, squash=sq)
    Hd, M, P2 = body(o, who, x, z, t, GRIN if t < t0 - 0.1 else (VSHOCK if t < t0 + 0.7 else CRY), P, yaw)
    if t < t0: cookie(o, Hd @ T(0.28, -0.22, 0.4) @ RZ(0.4) @ RX(1.3), 0.75)
    top = tuple((Hd @ np.array([0, 0.36, 0, 1.0]))[:3])
    stack(o, top[0], top[1] + 4.0 * (1 - land), top[2], 14, 0.9, 0.04, t)
    poof(o, (top[0], top[1] + 0.2, top[2] + 0.3), t, t0, 0.9)

# ================= shots
def s01(t):   # FRAME 1: Milo's big face; the kitchen party; the kid behind him eats the last cookie -> plates slam on his head at 0.3 s
    o = []; kitchen(o, t, cookies=None)
    folks(o, P1S[3:], t, faces=[GRIN, SIDEEYE, HAPPY, SCARED], fork=True)
    ptable(o, 2.3, -2.2, cookies=None); plate(o, T(2.3, 1.04, -2.2), 1.3, False)
    gmini(o, -2.4, -1.4, 11, t, face=HAPPY if t < FIRST_HIT else VSHOCK, yaw=0.6, fork=True)
    kid_eat(o, t, KID[0], KID[1], FIRST_HIT)
    milo(o, 0.45, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.35, 2.9, 5.9), (0.1, 2.3, 0), (0.3, 2.8, 5.1), (0.1, 2.25, 0), k_(t, -0.2, 1.0), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), ROOM, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the last cookie: empty plate, crumbs, the kid's plate stack wobbles on his head
    o = []; kitchen(o, t, tbl=None); ptable(o, 0, 0.6, 1.2, 0.6, cookies=None); plate(o, T(0, 1.04, 0.6), 1.3, False)
    for k in range(7): sph(o, T(-0.2 + 0.07 * k, 1.07, 0.55 + 0.05 * math.sin(k)) @ S(0.025), COOK, 0.3, shadow=False)
    Hd, M, P = body(o, 'kidb', 0, -0.4, t, CRY, dict(aL=-2.8, aR=-2.8, eL=0.5, eR=0.5))
    top = tuple((Hd @ np.array([0, 0.36, 0, 1.0]))[:3]); stack(o, top[0], top[1], top[2], 14, 0.9, 0.08, t)
    return o, cam((0.2, 2.5, 4.2), (0, 2.0, 0), (0.15, 2.45, 3.6), (0, 2.1, 0), k_(t, W_LAST - .1, W_WASH), fov=48, t=t), ROOM, {}
def s03(t):   # ...and you wash every dish: the kid at a sink, scrubbing, a plate tower next to him grows
    o = []; kitchen(o, t, tbl=None); sink(o, 0, 0.3, t)
    P = dict(aL=-1.0, eL=1.0, aR=-1.1 - 0.25 * math.sin(t * 14), eR=1.0); Hd, M, _ = body(o, 'kidb', 0, -0.6, t, WINCE, P)
    stack(o, 1.3, 0, 0.0, 20 + int(20 * k_(t, W_WASH, L2)), 1.0); stack(o, -1.3, 0, -0.1, 30, 1.0, 0.03, t)
    return o, cam((0.2, 2.4, 4.4), (0, 1.75, 0), (0.15, 2.35, 3.9), (0, 1.75, 0), k_(t, W_WASH, L2), fov=48, t=t), ROOM, {}
def s04(t):   # one little bite...: a girl takes a tiny nibble, suspense
    o = []; kitchen(o, t, tbl=None)
    Hd, M, P = body(o, 'kidc', 0, 0, t, SIDEEYE, dict(aR=-1.7, eR=1.8, sR=0.1)); k = k_(t, L2 + .4, X('bite...'))
    cookie(o, Hd @ T(0.3 - 0.06 * k, -0.22, 0.42) @ RZ(0.4) @ RX(1.3), 0.75)
    return o, cam((0.15, 2.3, 2.6), (0, 2.1, 0), (0.1, 2.25, 2.2), (0, 2.1, 0), k_(t, L2, W_AND2), fov=44, t=t), DIM, {'vig': 1.3}
def s05(t):   # ...and every dirty plate flies to your house: plates arc out of every house in the street toward one house
    o = []; bright_town(o)
    srcs = [(s * 7.3, 2.0, k * 5.6) for k in range(-4, 2) for s in (-1, 1) if not (s == -1 and k == 0)]
    flyplates(o, srcs, (-7.3, 3.4, 0), t, W_AND2 - .3, W_FLIES + 1.0, 60, 2, 3.5, s=1.9)
    return o, cam((-0.5, 5.0, 9.5), (-6.0, 3.2, -1.5), (-1.0, 4.6, 8.6), (-6.2, 3.2, -1.0), k_(t, W_AND2, W_FLIES), fov=54, t=t), DAY, {}
def s06(t):   # ...to your house: the plates crash in, the roof fills, a plate mountain
    o = []; bright_town(o); h = 0.5 + 1.8 * k_(t, W_FLIES, L3)
    srcs = [(s * 7.3, 2.0, k * 5.6) for k in range(-4, 2) for s in (-1, 1) if not (s == -1 and k == 0)]
    flyplates(o, srcs, (-7.3, 3.4 + h, 0), t, W_FLIES - 1.0, L3, 50, 3, 3.5)
    mtn(o, (-7.3, 3.2, 0), h, 2.2, 40, 5)
    return o, cam((-1.2, 2.8, 5.0), (-7.3, 3.4, 0), (-1.8, 2.7, 4.4), (-7.3, 3.6, 0), k_(t, W_FLIES, L3), fov=50, t=t, shake=0.04 * pulse((t * 4) % 1, .1, .2)), DAY, {}
def s07(t):   # Grandma did it once.: Grandma at her sink, a tower of plates higher than her
    o = []; kitchen(o, t, tbl=None); sink(o, 0, 0.3, t)
    P = dict(aL=-1.0, eL=1.0, aR=-1.1 - 0.25 * math.sin(t * 12), eR=1.0); body(o, 'granny', 0, -0.6, t, tk(t, L3, W_SHE, SIDEEYE, WINCE), P)
    stack(o, 1.3, 0, 0.0, 70, 1.0, 0.05, t); stack(o, -1.4, 0, -0.2, 55, 1.0, 0.04, t)
    return o, cam((0.3, 2.6, 5.4), (0, 2.2, 0), (0.25, 2.8, 4.8), (0, 2.5, 0), k_(t, L3, W_SHE), fov=50, t=t), ROOM, {}
def s08(t):   # she's still washing: close on Grandma's tired face, bubbles, sponge
    o = []; kitchen(o, t, tbl=None); sink(o, 0, 0.3, t, 1.6)
    P = dict(aL=-1.0, eL=1.0, aR=-1.1 - 0.25 * math.sin(t * 12), eR=1.0); Hd, M, P2 = body(o, 'granny', 0, -0.6, t, SAD, P)
    box(o, T(*hp_(M, 'granny', P2, 1)), 0.12, 0.07, 0.08, SPONGE, 0.04, 0.2)
    zz(o, (0.4, 2.7, -0.4), t)
    return o, cam((0.15, 2.35, 2.2), (0, 2.05, -0.5), (0.1, 2.3, 1.8), (0, 2.05, -0.5), k_(t, W_SHE, L4), fov=44, t=t), DIM, {'sat': 0.85}
def s09(t):   # the baker ate two.: a cookie in each hand, chomp chomp
    o = []; kitchen(o, t, tbl=None)
    P = dict(aL=-1.6, eL=1.7, sL=0.05, aR=-1.6, eR=1.7, sR=0.05); Hd, M, P2 = body(o, 'baker', 0, 0, t, tk(t, X('ate', L4), W_NOW4, GRIN, STAR), P)
    for side in (-1, 1):
        if t < X('two.') + .1 * (side + 1): cookie(o, T(*hp_(M, 'baker', P2, side)) @ T(0, 0.12, 0.1) @ RX(1.3), 1.4)
    return o, cam((0.2, 2.6, 3.2), (0, 2.25, 0), (0.15, 2.55, 2.7), (0, 2.3, 0), k_(t, L4, W_NOW4), fov=46, t=t), ROOM, {}
def s10(t):   # now his kitchen is a plate mountain: the baker on top of a plate mountain, chef hat
    o = []; kitchen(o, t, tbl=None); h = 2.4; mtn(o, (0, 0, -2.0), h, 4.0, 120, 9)
    body(o, 'baker', 0, -1.2, t, WINCE, dict(aL=-2.6, aR=-2.6), y=h * 0.85)
    flyplates(o, [(-6, 4, 4), (6, 4, 4)], (0, h + 0.5, -1.5), t, W_NOW4 - .5, L5, 16, 4, 2.0)
    return o, cam((0.4, 3.0, 7.6), (0, 2.6, -1.5), (0.3, 3.4, 6.8), (0, 2.9, -1.5), k_(t, W_NOW4, L5), fov=50, t=t), ROOM, {}
def s11(t):   # the mailman only licked one.: cookie at his mouth, sneaky
    o = []; kitchen(o, t, tbl=None)
    P = dict(aR=-1.7, eR=1.8, sR=0.1); Hd, M, P2 = body(o, 'mail', 0, 0, t, SIDEEYE, P)
    cookie(o, Hd @ T(0.3, -0.22, 0.42) @ RZ(0.4) @ RX(1.3), 0.8)
    box(o, Hd @ T(0, -0.22, 0.38), 0.06, 0.03, 0.05 + 0.03 * abs(math.sin(t * 12)), C('#FF6F8A'), 0.03, 0.4)
    return o, cam((0.2, 2.45, 2.7), (0, 2.2, 0), (0.15, 2.4, 2.3), (0, 2.2, 0), k_(t, L5, W_NOW5), fov=44, t=t), ROOM, {}
def s12(t):   # now he mails clean spoons: mail bag full of spoons, spoons fly into the mailboxes on the street
    o = []; bright_town(o)
    Hd, M, P = body(o, 'mail', 1.6, 2.0, t, tk(t, W_NOW5, L6 - .1, WINCE, YELL), {**walk(t, 7, .4), 'aR': -1.4}, yaw=-0.4)
    box(o, M @ T(-0.62, 1.05, 0.1), 0.18, 0.32, 0.38, C('#7A4D2E'), 0.05, 0.3)
    for k in range(7): spoon(o, M @ T(-0.62, 1.25, -0.2 + 0.07 * k) @ RZ(0.1 * k - 0.3), 1.0)
    for k in range(8):
        u = ((t - W_NOW5) * 1.4 + k / 8) % 1
        p = arcp((1.6, 1.8, 2.0), (-3.2, 1.2, -1.0 - 1.5 * (k % 3)), u, 1.5); spoon(o, T(*p) @ RZ(u * 9) @ RX(u * 5), 1.2)
    for k in range(3): box(o, T(-3.2, 0.6, -1.0 - 1.5 * k), 0.05, 0.6, 0.05, C('#5A5A62'), 0.02, 0.4); box(o, T(-3.2, 1.3, -1.0 - 1.5 * k), 0.22, 0.18, 0.3, BLUE, 0.06, 0.5)
    return o, cam((2.4, 2.6, 7.8), (0.3, 1.8, 0.8), (2.0, 2.5, 7.0), (0.2, 1.8, 0.8), k_(t, W_NOW5, L6), fov=50, t=t), DAY, {}
def s13(t):   # and Dan dries every plate...: Dan holds a dripping wet plate
    o = []; kitchen(o, t, tbl=None)
    P = dict(aR=-1.5, eR=0.6, sR=0.1); Hd, M, P2 = body(o, 'dan', 0, 0, t, tk(t, L6, W_BY, GRIN, YELL), P)
    hp = hp_(M, 'dan', P2, 1); plate(o, T(hp[0], hp[1] + 0.1, hp[2] + 0.2) @ RX(1.2), 1.1)
    for k in range(6):
        u = (t * 1.5 + k / 6) % 1; sph(o, T(hp[0] - 0.2 + 0.08 * k, hp[1] - 0.2 - 1.2 * u, hp[2] + 0.3) @ S(0.03, 0.05, 0.03), C('#6FC3FF'), 0.9, 0.3, shadow=False)
    return o, cam((0.2, 2.3, 3.5), (0, 1.9, 0), (0.15, 2.25, 3.0), (0, 1.9, 0), k_(t, L6, W_BY), fov=46, t=t), ROOM, {}
def s14(t):   # ...by dribbling it: he dribbles the plate like a ball, it shines clean
    o = []; kitchen(o, t, tbl=None); per = 0.42
    P = {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3}; body(o, 'dan', 0, 0, t, STAR, P)
    y = drib(t, per); plate(o, T(0.7, y * 1.1, 0.5) @ RZ(t * 6) @ RX(math.pi / 2 * 0.0 + 0.4), 1.2, False)
    rayburst(o, (0.7, 1.3, 0.6), t, X('dribbling'), GOLD, 0.6, .35)
    return o, cam((0.3, 1.8, 4.0), (0, 1.5, 0), (0.25, 1.7, 3.5), (0, 1.5, 0), k_(t, W_BY, HU), fov=48, t=t), ROOM, {}
def s15(t):   # huss: low angle, Dan dribbles two plates, the crowd bounces with plates
    o = []; kitchen(o, t, tbl=None); per = 0.45
    P = {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'aL': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per + 3.14), 'sR': 0.3, 'sL': 0.3}
    body(o, 'dan', 0, 0, t, YELL if (t / per) % 2 < 1 else STAR, P)
    for q in (-1, 1): plate(o, T(q * 0.75, drib(t + (q > 0) * per / 2, per) * 1.1, 0.5) @ RX(0.5), 1.2, False)
    for i, (x, z) in enumerate(grid(5, 2, 1.8, 1.6, z0=-2.2, seed=9)): gmini(o, x, z, 60 + i, t, face=[STAR, GRIN][i % 2], jump=0.12 * abs(math.sin(t * math.pi / per)), arms=0.6)
    return o, cam((-0.8, 0.7, 4.6), (0.1, 1.8, 0), (0.6, 0.8, 4.1), (0.1, 1.9, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), ROOM, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s16(t):   # huss from above: the whole kitchen bouncing, plate stacks bounce
    o = []; kitchen(o, t, tbl=None); per = 0.45; jj = abs(math.sin(t * math.pi / per))
    for i, (x, z) in enumerate(grid(6, 3, 1.7, 1.7, z0=2.2, seed=12)): gmini(o, x, z, 70 + i, t, face=GRIN, arms=0.5, jump=0.18 * jj)
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)): stack(o, x, 0.2 * jj, -3.2, 18 + 6 * (i % 2), 1.0)
    return o, cam((0, 9.5, 8.5), (0, 0.8, -1.5), (0, 8.2, 7.4), (0, 0.8, -1.5), k_(t, HU + 1.3, L8), fov=52, t=t), ROOM, {}
def s17(t):   # today was the leftover party: Milo already strutting into the full kitchen
    o = []; kitchen(o, t, tbl=(0, -3.0), cookies=1); z = 3.0 - 1.4 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    folks(o, [(-1.9, z - 2.5), (1.9, z - 3.2), (-2.8, -4.5), (2.8, -4.6)], t, faces=[GRIN, HAPPY], fork=True)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, L9), fov=50, t=t), ROOM, {}
RING = [(math.cos(a) * r, -2.0 + math.sin(a) * r * 0.8) for r in (2.0, 3.3) for a in np.linspace(0, 6.28, 14 if r > 3 else 9, endpoint=False)]
def ringfolks(o, t, faces, sweat=False, back_=0.0, front=True):
    for i, (x, z) in enumerate(RING):
        if not front and z > -1.6: continue
        dx, dz = x, z + 2.0; d = math.hypot(dx, dz) + 1e-6
        yaw = math.atan2(-dx, -dz)
        gmini(o, x + dx / d * back_, z + dz / d * back_, 200 + i, t, face=faces[i % len(faces)], yaw=yaw, fork=i % 3 == 0, nod=0.05 * math.sin(t * 3 + i))
def s18(t):   # fifty people.: from above, a ring of people round the table
    o = []; kitchen(o, t, tbl=(0, -2.0), cookies=1); ringfolks(o, t, [SIDEEYE, NEUTRAL, SCARED])
    return o, cam((0, 9.0, 5.5), (0, 0.8, -2.0), (0, 8.4, 5.0), (0, 0.8, -2.0), k_(t, L9, W_ONE9), fov=52, t=t), ROOM, {}
def s19(t):   # one cookie.: tight on the single cookie on the plate, it glows
    o = []; kitchen(o, t, tbl=(0, -2.0), cookies=None); plate(o, T(0, 1.04, -2.0), 1.3, False)
    cookie(o, T(0, 1.08 + 0.02 * math.sin(t * 4), -2.0) @ RY(t * 0.5), 1.0, 0.25)
    rayburst(o, (0, 1.3, -1.8), t, W_ONE9 + .1, GOLD, 0.5, .4)
    return o, cam((0, 1.8, -0.4), (0, 1.12, -2.0), (0, 1.65, -0.8), (0, 1.12, -2.0), k_(t, W_ONE9, W_NOBODY), fov=44, t=t), DIM, {'vig': 1.3}
def s20(t):   # nobody moved.: faces staring, sweat drops
    o = []; kitchen(o, t, tbl=(0, -2.0), cookies=1); ringfolks(o, t, [SIDEEYE, WINCE, SCARED, NEUTRAL], front=False)
    for i in range(5):
        u = (t * 0.9 + i / 5) % 1; x, z = [q for q in RING if q[1] <= -1.6][i]; sph(o, T(x + 0.25, 2.55 - 0.5 * u, z + 0.25) @ S(0.04, 0.06, 0.04), C('#7FD0FF'), 0.9, 0.4, shadow=False)
    return o, cam((0.5, 2.6, 3.6), (0, 2.0, -2.0), (0.4, 2.55, 3.1), (0, 2.0, -2.0), k_(t, W_NOBODY, N1), fov=48, t=t), DIM, {}
def s21(t):   # Noodle: "Bro. It's just a cookie."
    o = []; kitchen(o, t, tbl=None); cookie(o, T(0.75, 1.75, 0.2) @ RX(1.2), 1.0)
    return ncu(o, t, N1, L11 - .2, ROOM, flat=True)
def s22(t):   # then Mayor Hush walked in: the kitchen door bursts open, low angle, mayor strides in
    o = []; kitchen(o, t, tbl=(2.6, -3.0)); z = -1.0 + 1.1 * (t - L11)
    mayor(o, 0, z, t, SMUG, {**walk(t, 6, .35)})
    folks(o, [(-2.2, z - 1.0), (2.3, z - 1.4)], t, faces=[SHOCK, SCARED], yaw=0.0)
    return o, cam((0.4, 0.6, z + 5.0), (0, 2.3, z), (0.3, 0.7, z + 4.5), (0, 2.4, z), k_(t, L11, W_BIG1), fov=56, t=t), DIM, {}
def s23(t):   # big belly.: the belly bounces, a button pings off
    o = []; kitchen(o, t, tbl=None); mayor(o, 0, 0, t, SMUG, dict(aL=-0.4, aR=-0.4, sL=0.4, sR=0.4), belly=1.0 + 0.12 * pulse(t, W_BIG1 + .1, .3))
    u = cl((t - W_BIG1 - .15) / 0.5);
    if u > 0: sph(o, T(0.4 * u, 1.9 + 0.8 * u - 2.0 * u * u, 1.0 + 1.5 * u) @ S(0.05), GOLD, 0.9)
    return o, cam((0.3, 1.8, 3.6), (0, 1.75, 0), (0.25, 1.75, 3.1), (0, 1.75, 0), k_(t, W_BIG1, W_BIG2), fov=46, t=t, shake=0.03 * pulse(t, W_BIG1 + .1, .3)), DIM, {}
def s24(t):   # big fork.: the giant fork raised, low angle, glint
    o = []; kitchen(o, t, tbl=None); Hd, M, P = mayor(o, 0, 0, t, GRIN, dict(aR=-2.9, eR=0.1, sR=0.15))
    rayburst(o, (0.75, 4.9, 0.3), t, W_BIG2 + .1, C('#FFFFFF'), 0.7, .35)
    return o, cam((0.5, 0.8, 4.6), (0.2, 3.0, 0), (0.4, 0.9, 4.1), (0.2, 3.2, 0), k_(t, W_BIG2, L12), fov=56, t=t), DIM, {}
def s25(t):   # he wanted that cookie...: the mayor leans over the cookie, licks his lips
    o = []; kitchen(o, t, tbl=(0, 0.6), cookies=1); k = k_(t, L12, L12 + .6)
    Hd, M, P = mayor(o, 0, -0.5, t, tk(t, L12, W_BUT12, SMUG, GRIN), dict(lean=0.25 * k, aR=-1.3, eR=0.6))
    box(o, Hd @ T(0.1, -0.24, 0.37), 0.07, 0.03, 0.05, C('#FF6F8A'), 0.03, 0.4)
    return o, cam((0.2, 3.0, 3.6), (0, 2.1, 0.3), (0.15, 2.9, 3.1), (0, 2.1, 0.3), k_(t, L12, W_BUT12), fov=48, t=t), DIM, {}
def s26(t):   # ...but he hates dishes: he sees the sink with a plate tower, recoils in horror
    o = []; kitchen(o, t, tbl=None); sink(o, -1.2, 0.8, t); stack(o, -0.3, 0, 0.9, 45, 1.0, 0.06, t); stack(o, -2.1, 0, 0.7, 35, 1.0, 0.05, t)
    k = k_(t, W_BUT12, W_BUT12 + .4); mayor(o, 1.0, -0.3, t, WINCE if t > W_BUT12 + .2 else SMUG, dict(lean=-0.2 * k, aL=-1.8 * k, aR=-1.8 * k, eL=1.0, eR=1.0), yaw=-0.5)
    return o, cam((0.6, 2.5, 5.6), (0, 2.1, 0), (0.5, 2.5, 5.0), (0, 2.1, 0), k_(t, W_BUT12, L13), fov=48, t=t, shake=0.03 * pulse(t, W_BUT12 + .2, .3)), DIM, {}
def s27(t):   # so I made a smooth player move: low angle, Milo pulls on oven mitts, finger guns
    o = []; kitchen(o, t, tbl=None)
    P = dict(aR=-1.6, eR=0.3, sR=0.2, aL=-1.6, eL=0.3, sL=0.2, lean=-0.05, mitt=t > W_PLAYER)
    milo(o, 0, 0, t, tk(t, L13, X('move.') + .2, SMUG, GRIN), P, nood=STAR)
    rayburst(o, (0.0, 2.6, 0.6), t, W_PLAYER, GOLD, 1.0, .35)
    return o, cam((0.4, 0.9, 4.4), (0, 2.0, 0), (0.3, 1.0, 3.9), (0, 2.1, 0), k_(t, L13, L14), fov=54, t=t), ROOM, {}
def s28(t):   # every time somebody grabbed one: a hand snatches the cookie off the plate
    o = []; kitchen(o, t, tbl=(0, -1.0), cookies=None); plate(o, T(0, 1.04, -1.0), 1.3, False)
    g = k_(t, X('grabbed'), X('grabbed') + .25); Hd, M, P = body(o, 'kid1', 0.9, -1.7, t, GRIN, dict(aR=-1.3 + 0.2 * g, eR=0.4, sR=-0.2), yaw=-0.6)
    hp = hp_(M, 'kid1', P, 1)
    cookie(o, T(0, 1.08, -1.0) if g < 0.5 else T(*hp), 1.0)
    return o, cam((0.3, 2.2, 2.0), (0, 1.3, -1.0), (0.25, 2.1, 1.7), (0, 1.3, -1.0), k_(t, L14, W_BAKED), fov=46, t=t), ROOM, {}
def s29(t):   # I baked another: Milo yanks the oven open, a fresh tray, steam, ding
    o = []; kitchen(o, t, tbl=None, door=k_(t, W_BAKED - .2, W_BAKED + .1)); baking(o, 1.6, -5.9, t, GRIN, yaw=0.3, up=0.2 * pulse(t, W_BAKED + .1, .3))
    for i in range(5): sph(o, T(3.2 + 0.1 * math.sin(t * 5 + i), 1.6 + 0.3 * i + 0.2 * ((t * 2) % 1), -6.6) @ S(0.1 + 0.03 * i), WHITE_, 0.1, 0.3, shadow=False)
    return o, cam((1.0, 2.5, -1.8), (2.3, 1.7, -6.5), (1.1, 2.4, -2.4), (2.3, 1.7, -6.5), k_(t, W_BAKED - .2, L15), fov=48, t=t), ROOM, {}
def s30(t):   # ten cookies.: the plate fills with ten
    o = []; kitchen(o, t, tbl=(0, -1.0), cookies=10)
    for i, (x, z) in enumerate(((-1.6, -1.9), (1.6, -2.0))): gmini(o, x, z, 220 + i, t, face=STAR, fork=True, yaw=0.5 * (-1 if x > 0 else 1))
    return o, cam((0.3, 2.4, 2.4), (0, 1.3, -1.0), (0.25, 2.3, 2.0), (0, 1.3, -1.0), k_(t, L15, W_HUND), fov=46, t=t), ROOM, {}
def s31(t):   # a hundred cookies.: towers of cookies on the table, people eating
    o = []; kitchen(o, t, tbl=(0, -1.6), cookies=None)
    for i, x in enumerate((-0.9, -0.3, 0.3, 0.9)):
        for k in range(10 + 3 * (i % 2)): cookie(o, T(x, 1.06 + 0.075 * k, -1.6) @ RY(k), 1.0)
    for i, (x, z) in enumerate(((-2.0, -2.2), (2.0, -2.3), (-1.2, -3.0), (1.3, -3.1))): gmini(o, x, z, 230 + i, t, face=[STAR, GRIN][i % 2], fork=True, nod=0.1 * math.sin(t * 9 + i))
    return o, cam((0.4, 2.8, 3.6), (0, 1.6, -1.6), (0.3, 2.7, 3.1), (0, 1.6, -1.6), k_(t, W_HUND, W_THOU), fov=48, t=t), ROOM, {}
def s32(t):   # a thousand cookies.: cookies everywhere, a cookie hill, Milo baking like a machine
    o = []; kitchen(o, t, tbl=None, heat=0.4, pile_h=0.6)
    baking(o, 0, 1.2, t, STAR, n=6, up=0.4 * abs(math.sin(t * 9)))
    for k in range(10):
        u = ((t - W_THOU) * 1.6 + k / 10) % 1; cookie(o, T(-2 + 4 * (k / 9), 1.4 + 1.6 * math.sin(u * math.pi), 1.2 - 2.0 * u) @ RX(u * 8), 1.2)
    folks(o, [(-2.2, -0.5), (2.3, -0.6), (-1.0, -1.6), (1.2, -1.7)], t, faces=[STAR, GIRLLAUGH], fork=True, y=0.3)
    return o, cam((0.3, 2.6, 6.6), (0, 1.9, 0), (0.25, 2.6, 6.0), (0, 1.9, 0), k_(t, W_THOU, L16), fov=50, t=t), ROOM, {}
def s33(t):   # the oven got too hot...: the oven glows red and shakes
    o = []; h = k_(t, L16, W_AND16); kitchen(o, t, tbl=None, heat=0.5 + 0.5 * h, oshake=0.02 + 0.06 * h)
    return o, cam((2.4, 1.9, -3.6), (3.2, 1.2, -7.5), (2.6, 1.8, -4.2), (3.2, 1.2, -7.5), k_(t, L16, W_AND16), fov=48, t=t, shake=0.02 * h), DIM, {}
def s34(t):   # ...and went boom: blast, flash, cookies shoot out
    o = []; tb = W_BOOM; kitchen(o, t, tbl=None, heat=1.0, oshake=0.08 if t < tb else 0.0, door=1.0 if t > tb else 0.0)
    if t > tb:
        r = random.Random(9)
        for i in range(40):
            a = t - tb; v = (r.uniform(-4, 4), r.uniform(2, 7), r.uniform(2, 6))
            cookie(o, T(3.2 + v[0] * a, 1.0 + v[1] * a - 4.9 * a * a, -7.0 + v[2] * a) @ RX(a * 9 + i), 1.5)
        poof(o, (3.2, 1.2, -6.6), t, tb, 2.6, 0.6)
    return o, cam((1.8, 2.0, -2.2), (3.2, 1.3, -7.0), (1.6, 2.1, -1.8), (3.2, 1.3, -7.0), k_(t, W_AND16, L17), fov=52, t=t, shake=0.12 * pulse(t, tb, .5)), ROOM, {'flash': .35 * pulse(t, tb, .18)}
def s35(t):   # cookies buried the whole kitchen...: cookie rain, the pile rises, heads poke out
    o = []; h = 0.6 + 2.4 * k_(t, L17, W_DOG); kitchen(o, t, tbl=None, pile_h=h)
    cookierain(o, (0, 0, -2.5), t, L17 - .5, W_DOG + .5, 90, 6.0)
    for i, (x, z) in enumerate(grid(5, 2, 2.0, 2.0, z0=1.0, seed=19)):
        sx = 1.0 - 0.6 * math.hypot(x / 9.0, (z + 3) / 7.2)
        gmini(o, x, z, 130 + i, t, face=[VSHOCK, SCARED, STAR][i % 3], arms=1.0, y=h * max(0.0, sx) * 0.92 - 1.6)
    return o, cam((0, 9.0, 8.5), (0, 1.5, -2.5), (0, 10.0, 9.2), (0, 1.5, -2.5), k_(t, L17, W_DOG), fov=54, t=t), ROOM, {}
def s36(t):   # ...and the dog.: a dog's head pops out of the cookie sea, cookie in its mouth
    o = []; kitchen(o, t, tbl=None); mtn(o, (0, 0, -1.0), 1.0, 3.5, 60, 9, 'cookie')
    up = back((t - W_DOG - .05) / .35)
    dog(o, T(0, 0.45 + 0.55 * up - 0.4, 0.9) @ S(1.6), t, C('#C99A5B'), HAMSHOUT if t > W_DOG + .3 else HAM)
    cookie(o, T(0, 1.35 + 0.88 * up - 0.64, 1.75) @ RX(1.3), 1.2)
    return o, cam((0.2, 1.9, 4.2), (0, 1.3, 0.8), (0.15, 1.9, 3.6), (0, 1.35, 0.8), k_(t, W_DOG, HEL), fov=46, t=t), ROOM, {}
def s37(t):   # {helly}: deadpan extreme close-up of Noodle, crumbs on his face
    o = []; kitchen(o, t, tbl=None); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    for k in range(4): sph(o, T(-0.25 + 0.17 * k, 2.0 + 0.05 * (k % 2), 0.5) @ S(0.03), COOK, 0.3, shadow=False)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L19), fov=44, t=t, sway=0), ROOM, HELLY
def s38(t):   # the whole town ate and cheered my name: Milo on top of the cookie pile, crowd eating and cheering
    o = []; h = 3.0; kitchen(o, t, tbl=None, pile_h=h)
    for i, (x, z) in enumerate(grid(6, 2, 1.6, 1.6, z0=1.5, seed=21)):
        sx = 1.0 - 0.6 * math.hypot(x / 9.0, (z + 3) / 7.2); gmini(o, x, z, 140 + i, t, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0 if t > W_CHEER else 0.3, fork=True, y=h * max(0.0, sx) * 0.92 - 0.6, jump=0.2 * abs(math.sin(t * 10 + i)) * (t > W_CHEER))
    milo(o, 0, 0, t, STAR, dict(aL=-2.8, aR=-2.8, sL=0.3, sR=0.3, mitt=True), nood=STAR, narms=1.0, root=T(0, h * 0.9 - 0.2, -2.4))
    confetti(o, (0, 7.0, -1), t - W_CHEER, n=70, seed=4, spread=6)
    return o, cam((0.4, 5.0, 9.0), (0, 3.2, -1.0), (0.35, 4.8, 8.2), (0, 3.2, -1.0), k_(t, L19, L20), fov=52, t=t), ROOM, {}
def s39(t):   # but my arms got tired.: Milo's arms droop, mitts heavy, sweat
    o = []; kitchen(o, t, tbl=None, heat=0.3)
    sag = k_(t, L20, W_I20); baking(o, 0, 0, t, WINCE, n=6, up=-0.6 * sag, nood=SIDEEYE)
    for i in range(3):
        u = (t * 1.2 + i / 3) % 1; sph(o, T(0.35 - 0.3 * i, 2.5 - 0.4 * u, 0.4) @ S(0.04, 0.06, 0.04), C('#7FD0FF'), 0.9, 0.4, shadow=False)
    return o, cam((0.2, 2.4, 3.4), (0, 1.9, 0), (0.15, 2.35, 2.9), (0, 1.9, 0), k_(t, L20, W_I20), fov=46, t=t), DIM, {'sat': 0.85}
def s40(t):   # I stopped for one second: Milo flops on a stool, the oven door clicks shut, clock tick
    o = []; kitchen(o, t, tbl=None, heat=0.1)
    box(o, T(0, 0.45, 0), 0.32, 0.45, 0.32, WOODT, 0.05, 0.4)
    milo(o, 0, 0, t, SAD, dict(kL=1.5, kR=1.5, lL=-1.5, lR=-1.5, aL=0.2, aR=0.2, mitt=True), nood=HAM, root=T(0, 0.15, 0.25))
    return o, cam((0.3, 2.0, 4.0), (0, 1.5, 0), (0.25, 1.95, 3.5), (0, 1.5, 0), k_(t, W_I20, L21), fov=48, t=t), DIM, {'sat': 0.85}
def s41(t):   # one cookie left.: everybody freezes around the table, one cookie on the plate
    o = []; kitchen(o, t, tbl=(0, -2.0), cookies=1); ringfolks(o, t, [VSHOCK, SCARED, WINCE], back_=0.6 * k_(t, L21, L21 + .5))
    rayburst(o, (0, 1.3, -1.8), t, X('cookie', L21), GOLD, 0.5, .4)
    return o, cam((0, 9.0, 3.2), (0, 0.9, -2.0), (0, 8.5, 2.8), (0, 0.9, -2.0), k_(t, L21, W_MAYOR21), fov=50, t=t), DIM, {}
def s42(t):   # the mayor smiled.: low angle, slow smug smile, fork glint
    o = []; kitchen(o, t, tbl=None); mayor(o, 0, 0, t, GRIN if t > X('smiled.') else SMUG, dict(aR=-2.2, eR=0.5, sR=0.1))
    rayburst(o, (0.8, 4.0, 0.6), t, X('smiled.'), C('#FFFFFF'), 0.6, .35)
    return o, cam((0.4, 1.0, 4.2), (0, 2.6, 0), (0.3, 1.1, 3.6), (0, 2.75, 0), k_(t, W_MAYOR21, L22), fov=54, t=t), DIM, {'vig': 1.4}
def s43(t):   # he pushed the last cookie into my mouth: mayor shoves the cookie into Milo's mouth
    o = []; kitchen(o, t, tbl=None); k = k_(t, X('pushed'), X('mouth.'))
    Hm, Mm, Pm = mayor(o, 1.0, -0.2, t, GRIN, dict(aR=-1.5 + 0.1 * k, eR=0.6 * (1 - k), sR=-0.3), yaw=-0.7, fork=False)
    Hd = milo(o, -0.6, 0.3, t, SHOCK if k < 0.9 else VSHOCK, dict(lean=-0.1 * k), nood=VSHOCK, yaw=0.7)
    a = np.array(hp_(Mm, 'mayor', Pm, 1)); b = np.array(mouth(Hd, 0.36)); p = a + (b - a) * k
    cookie(o, T(*p) @ RY(0.7) @ RX(1.4), 1.0)
    return o, cam((0.1, 2.5, 4.4), (0.1, 2.2, 0), (0.1, 2.45, 3.8), (0, 2.15, 0.1), k_(t, L22, W_CRUNCH), fov=48, t=t), DIM, {}
def s44(t):   # crunch.: tight on Milo, cheeks puffed, crumbs fly
    o = []; kitchen(o, t, tbl=None); Hd = milo(o, 0, 0, t, VSHOCK, dict(squash=1.0 - 0.06 * pulse(t, W_CRUNCH, .2)), nood=None)
    sph(o, Hd @ T(0, -0.14, 0.33) @ S(0.14, 0.1, 0.06), COOK, 0.3)
    r = random.Random(3)
    for i in range(14):
        a = t - W_CRUNCH
        if a > 0: sph(o, Hd @ T(r.uniform(-1, 1) * 1.2 * a, -0.14 + r.uniform(0, 1.5) * a - 3 * a * a, 0.4 + 0.8 * a) @ S(0.03), COOK, 0.3, shadow=False)
    return o, cam((0.1, 2.3, 1.9), (0, 2.15, 0), (0.08, 2.28, 1.6), (0, 2.15, 0), k_(t, W_CRUNCH - .1, L23), fov=44, t=t, shake=0.05 * pulse(t, W_CRUNCH, .3)), ROOM, {}
def s45(t):   # every dirty plate in town flew...: plates lift out of every house in the street
    o = []; bright_town(o)
    srcs = [(s * 7.3, 2.0, k * 5.6) for k in range(-5, 2) for s in (-1, 1) if not (s == -1 and k == 0)]
    flyplates(o, srcs, (-7.3, 3.6, 0), t, L23 - .4, W_TO23 + 1.4, 90, 6, 5.0, 1.1, s=1.9)
    return o, cam((0.5, 6.5, 11.0), (-5.5, 3.2, -3.0), (-0.3, 5.8, 10.0), (-6.0, 3.2, -2.0), k_(t, L23, W_TO23), fov=56, t=t), DAY, {}
def s46(t):   # ...to my house.: the plate mountain on Milo's house, it shakes, plates spill out of the windows
    o = []; bright_town(o); h = 1.0 + 2.6 * k_(t, W_TO23, L24)
    srcs = [(s * 7.3, 2.0, k * 5.6) for k in range(-5, 2) for s in (-1, 1) if not (s == -1 and k == 0)]
    flyplates(o, srcs, (-7.3, 3.4 + h, 0), t, W_TO23 - 1.2, L24, 60, 7, 4.0)
    mtn(o, (-7.3, 3.2, 0), h, 2.6, 50, 8)
    return o, cam((-0.8, 3.2, 6.4), (-7.3, 3.8, 0), (-1.4, 3.3, 5.8), (-7.3, 4.2, 0), k_(t, W_TO23, L24), fov=52, t=t, shake=0.05 * pulse((t * 4) % 1, .1, .2)), DAY, {}
def bath(o, t, fill=1.0):
    ground(o, T(0, -0.5, 0) @ S(20, 0.5, 20), C('#DFF1FB'), checker=0.6)
    box(o, T(0, 3.0, -2.6), 6, 3.0, 0.15, C('#F4FAFF'), 0.02, 0.2, checker=0.5)
    box(o, T(0, 0.5, -1.4), 1.7, 0.5, 0.8, TUB, 0.25, 0.7); box(o, T(0, 0.98, -1.4), 1.5, 0.03, 0.6, C('#BFE3F7'), 0.05, 0.9, shadow=False)
    cyl(o, T(-1.4, 1.4, -2.3) @ S(0.04, 0.4, 0.04), STEEL, 0.95); box(o, T(-1.4, 1.8, -2.1), 0.04, 0.04, 0.2, STEEL, 0.02, 0.95)
    r = random.Random(2)
    for i in range(int(26 * fill)):
        plate(o, T(r.uniform(-1.3, 1.3), 1.0 + r.uniform(0, 0.6) * fill, -1.4 + r.uniform(-0.5, 0.5)) @ RX(r.uniform(-1.2, 1.2)) @ RZ(r.uniform(-1.2, 1.2)), 1.0)
    sph(o, T(0.9, 1.75 * fill + 0.3, -1.2) @ S(0.16, 0.13, 0.16), YEL, 0.6); sph(o, T(1.02, 1.95 * fill + 0.3, -1.15) @ S(0.1), YEL, 0.6)
def s47(t):   # plates in my bathtub.: Milo stares at a tub stuffed with plates
    o = []; bath(o, t, 0.6 + 0.4 * k_(t, L24, W_PL2))
    flyplates(o, [(-3, 4, 3), (3, 4, 3)], (0, 1.5, -1.4), t, L24 - .6, W_PL2, 10, 9, 1.5, 0.6)
    milo(o, 1.1, 0.5, t, VSHOCK, dict(aL=-1.0, aR=-1.0, sL=0.4, sR=0.4), nood=SHOCK, yaw=-0.5)
    return o, cam((0.6, 2.5, 4.6), (0.3, 1.5, -0.6), (0.5, 2.4, 4.1), (0.3, 1.5, -0.6), k_(t, L24, W_PL2), fov=50, t=t), ROOM, {}
def s48(t):   # plates on my head.: a tall wobbling stack lands on Milo's head
    o = []; kitchen(o, t, tbl=None); land = eout((t - W_PL2 - .1) / .3)
    Hd = milo(o, 0, 0, t, WINCE if land > 0.9 else SHOCK, dict(aL=-2.6, aR=-2.6, eL=0.6, eR=0.6, squash=1.0 - 0.08 * pulse(t, W_PL2 + .4, .25)), nood=None)
    top = tuple((Hd @ np.array([0, 0.45, 0, 1.0]))[:3]); stack(o, top[0], top[1] + 3.5 * (1 - land), top[2], 30, 0.9, 0.12, t)
    return o, cam((0.2, 3.0, 5.0), (0, 2.8, 0), (0.15, 3.1, 4.6), (0, 3.0, 0), k_(t, W_PL2, L25), fov=50, t=t, shake=0.04 * pulse(t, W_PL2 + .4, .3)), ROOM, {}
def s49(t):   # the bunny saw the mountain and called everybody: the bunny hops up to the plate mountain on Milo's house
    o = []; bright_town(o); mtn(o, (-7.3, 3.2, 0), 3.6, 2.6, 50, 8)
    x = -2.0 - 1.2 * k_(t, L25, W_CALLED)
    bunny(o, T(x, 0.12 * abs(math.sin(t * 9)) * (t < W_CALLED), 1.2) @ RY(-math.pi / 2 if t < W_CALLED else 0.4) @ S(1.6), t, HAMSHOUT if t > W_CALLED else HAM)
    return o, cam((0.5, 1.4, 6.5), (-3.8, 2.6, 0), (0.2, 1.3, 6.0), (-3.8, 2.6, 0), k_(t, L25, PAT), fov=52, t=t), DAY, {}
def s50(t):   # {patryk}: the bunny yells, low angle, the town runs in
    o = []; bright_town(o); bunny(o, T(0, 0, 0.6) @ S(1.8), t, HAMSHOUT)
    for i, (x, z) in enumerate(((-2.0, -2.0), (2.1, -2.3), (-1.0, -3.2), (1.1, -3.4), (0, -4.5))):
        gmini(o, x, z + 0.9 * (t - PAT), 150 + i, t, face=SHOCK, arms=0.5)
    return o, cam((0.3, 0.45, 3.3), (0, 1.0, 0.4), (0.25, 0.5, 2.9), (0, 1.1, 0.4), k_(t, PAT, L27), fov=54, t=t, shake=0.04 * pulse(t % .6, 0.1, .2)), DAY, {}
WASHERS = [('granny', -2.4), ('baker', -0.8), ('milo', 0.8), ('mail', 2.4)]
def washline(o, t, faces=None, dance_=0.0):
    for i, (who, x) in enumerate(WASHERS):
        sink(o, x, 0.3, t, 1.2, 0.75)
        P = dict(aL=-1.0, eL=1.0, aR=-1.1 - 0.25 * math.sin(t * 12 + i), eR=1.0, bounce=dance_ * 0.1 * abs(math.sin(t * 9 + i)))
        f = (faces or [GIRLLAUGH, GRIN, STAR, GRIN])[i]
        if who == 'milo': milo(o, x, -0.6, t, f, P, nood=STAR)
        else: body(o, who, x, -0.6, t, f, P)
def s51(t):   # now the whole town helps me wash.: a row of sinks, Grandma, the baker, Milo, the mailman scrubbing, bubbles
    o = []; kitchen(o, t, tbl=None); washline(o, t)
    folks(o, grid(6, 1, 1.5, 1.0, z0=-2.2, seed=31), t, faces=[GRIN, STAR], arms=0.3)
    for i, x in enumerate((-3.6, 3.6)): stack(o, x, 0, -0.3, 30, 1.0)
    return o, cam((0.3, 2.7, 6.4), (0, 1.8, -0.4), (0.25, 2.6, 5.8), (0, 1.8, -0.4), k_(t, L27, W_EVEN), fov=50, t=t), ROOM, {}
def s52(t):   # even the potato sings: Papa Frita at the last sink, mouth open, bubbles
    o = []; kitchen(o, t, tbl=None); sink(o, 0, 0.6, t, 0.6); potato(o, T(0, 0, -0.5) @ S(0.85), t, 1.0)
    return o, cam((0.3, 2.6, 4.6), (0, 2.1, -0.3), (0.25, 2.55, 4.0), (0, 2.1, -0.3), k_(t, W_EVEN, PAPA), fov=48, t=t), ROOM, {}
def s53(t):   # {papa_fritas}: washing party, everybody dances at the sinks, bubbles and confetti
    o = []; kitchen(o, t, tbl=None); washline(o, t, [STAR, GIRLLAUGH, STAR, GIRLLAUGH], 1.0)
    potato(o, T(-3.9, 0, -1.6) @ S(0.8), t, 1.0); bubbles(o, (0, 1.4, 0.5), t, 30, 3.5, 8, 2.0)
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.6, 6.0), (0, 1.9, -0.3), (-0.8, 2.6, 5.4), (0, 1.9, -0.3), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), ROOM, {}
def s54(t):   # wide party from above: the whole kitchen washes and dances, clean plate towers shine
    o = []; kitchen(o, t, tbl=None); washline(o, t, [STAR, GIRLLAUGH, STAR, GIRLLAUGH], 1.0)
    for i, (x, z) in enumerate(grid(7, 2, 1.5, 1.4, z0=-2.4, seed=22)): gmini(o, x, z, 170 + i, t, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i)))
    for i, x in enumerate((-4.2, 4.2)): stack(o, x, 0, 0.5, 40, 1.0, 0.0, t, dirty=False)
    confetti(o, (0, 6.0, -1), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0, 8.0, 9.0), (0, 1.4, -1.0), (0, 6.8, 8.2), (0, 1.6, -1.0), k_(t, PAPA + 1.5, N2), fov=52, t=t), ROOM, {}
def s55(t):   # Noodle: "Bro. You missed a spot." (on a clean plate, pointing at one dirty dot)
    o = []; kitchen(o, t, tbl=None); plate(o, T(0.0, 1.62, 0.55) @ RX(0.5), 1.2, False)
    sph(o, T(0.12, 1.66, 0.68) @ S(0.05, 0.02, 0.05), DIRT, 0.2, shadow=False)
    return ncu(o, t, N2, W_SPOT + .6, ROOM, flat=True)
def s56(t):   # and the mayor? full belly.: the mayor in the doorway, pats his huge belly, licks his fork
    o = []; kitchen(o, t, tbl=None); b = 1.25 + 0.05 * math.sin(t * 8)
    mayor(o, 0, 0, t, tk(t, L30, W_NO, STAR, GRIN), dict(aL=-0.7 - 0.15 * abs(math.sin(t * 8)), eL=1.2, sL=-0.3, aR=-1.8, eR=1.7), belly=b)
    return o, cam((0.4, 1.2, 4.8), (0, 2.3, 0), (0.3, 1.3, 4.3), (0, 2.4, 0), k_(t, L30, W_NO), fov=54, t=t), ROOM, {}
def s57(t):   # no dishes.: the mayor leans back, hands clean, a single shiny clean fork, smug
    o = []; kitchen(o, t, tbl=None); Hd, M, P = mayor(o, 0, 0, t, SMUG, dict(aL=-0.4, aR=-0.4, sL=0.5, sR=0.5, lean=-0.1), belly=1.3)
    return o, cam((0.2, 2.9, 3.2), (0, 2.75, 0), (0.15, 2.9, 2.8), (0, 2.75, 0), k_(t, W_NO, L31), fov=46, t=t), ROOM, {}
def s58(t):   # so I will never bake again. because...: Milo at the sink in front of plate towers, sad, sponge
    o = []; kitchen(o, t, tbl=None); sink(o, 0, 0.4, t)
    P = dict(aL=-1.0, eL=1.0, aR=-1.1 - 0.2 * math.sin(t * 10), eR=1.0); milo(o, 0, -0.5, t, SAD, P, nood=HAMFLAT)
    for i, (x, n) in enumerate(((-1.4, 50), (1.4, 60), (-2.4, 40), (2.4, 45))): stack(o, x, 0, -0.6 - 0.4 * (i // 2), n, 1.0, 0.04, t)
    return o, cam((0.2, 2.5, 3.6), (0, 2.0, -0.4), (0.15, 2.45, 3.1), (0, 2.0, -0.4), k_(t, L31, W_BEC), fov=46, t=t), DIM, {'sat': 0.85}
def s59(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))
TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_LAST - .1, s02), (W_WASH - .08, s03), (L2 - .08, s04), (W_AND2 - .08, s05), (W_FLIES - .08, s06), (L3 - .1, s07), (W_SHE - .08, s08),
        (L4 - .08, s09), (W_NOW4 - .08, s10), (L5 - .08, s11), (W_NOW5 - .1, s12), (L6 - .08, s13), (W_BY - .08, s14), (HU - .08, s15), (HU + 1.3, s16),
        (L8 - .1, s17), (L9 - .08, s18), (W_ONE9 - .08, s19), (W_NOBODY - .08, s20), (N1 - .1, s21), (L11 - .1, s22), (W_BIG1 - .06, s23), (W_BIG2 - .06, s24),
        (L12 - .08, s25), (W_BUT12 - .08, s26), (L13 - .08, s27), (L14 - .08, s28), (W_BAKED - .2, s29), (L15 - .08, s30), (W_HUND - .06, s31), (W_THOU - .06, s32),
        (L16 - .08, s33), (W_AND16 - .08, s34), (L17 - .08, s35), (W_DOG - .1, s36), (HEL - .1, s37), (L19 - .1, s38), (L20 - .08, s39), (W_I20 - .08, s40),
        (L21 - .1, s41), (W_MAYOR21 - .08, s42), (L22 - .08, s43), (W_CRUNCH - .1, s44), (L23 - .08, s45), (W_TO23 - .08, s46), (L24 - .08, s47), (W_PL2 - .08, s48),
        (L25 - .1, s49), (PAT - .08, s50), (L27 - .1, s51), (W_EVEN - .08, s52), (PAPA - .08, s53), (PAPA + 1.5, s54), (N2 - .1, s55), (L30 - .1, s56),
        (W_NO - .08, s57), (L31 - .08, s58), (W_BEC - .1, s59)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['EAT THE LAST', 'WASH IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['cookie'], ['dish.'], ['house.'], ['washing.'], ['mountain.'], ['spoons.'], ['dribbling'], ['cookie.'], ['fork.'], ['dishes.'], ['player'],
               ['thousand'], ['boom.'], ['dog.'], ['name.'], ['Crunch.'], ['head.'], ['sings.'], ['spot.'], ['again.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 34
