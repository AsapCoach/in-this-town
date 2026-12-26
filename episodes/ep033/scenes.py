"""Episode 33 (game night in the town hall): in this town, if you cheat, you get stuck inside the game.
ep022/ep032 model: frame 1 = Milo big face + game-night crowd (some already stuck as playing cards on the tables) + HOOK; FIRST_HIT 0.3 s:
the kid behind Milo peeks at his neighbour's cards and ZAP, he is a playing card. Montage of the stuck cheaters: Grandma peeked once ->
queen of hearts; the baker moved twice -> a pawn; the mailman hid a domino -> a domino; Dan said he scored -> he lives in an arcade
machine, still dribbling ({huss}). Milo the player never cheats. Game night, a golden trophy, one-off rival Lucky Lou never loses;
Noodle: "Bro. Check his sleeves." Milo peeks up his sleeve and pulls: a thousand cards + nine dice bury the whole town hall and the dog;
ZAP, Lou is the joker ({helly}). Milo wins the trophy, the stuck ones cheer; Noodle: "Bro. You peeked." ZAP, Milo is the king of clubs
with braids and a gold chain. The bunny finds him under the table ({patryk}), card night every night, the potato sings ({papa_fritas});
Noodle keeps the trophy; Milo will never cheat again, because... -> line 1. No mayor, one-off rival, the hero wins then loses, Noodle wins."""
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
# ======================= episode 33
FIRST_HIT = 0.3
CARROT = C('#FF8A1E'); PURSE = C('#8E2E4C')
WHITE_ = C('#FFFFFF'); CARDR = C('#E2263B'); CARDK = C('#1E1E22'); FELT = C('#2E8B57'); WOODT = C('#8B5A2B'); WALL = C('#F2E3C6')
CREAMP = C('#FFF4DC'); PURP = C('#7A3FE0'); PINKN = C('#FF4FB8'); CYAN = C('#2CE0E0'); LOUG = C('#2E9E5A')
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.1)); DIM = dict(ENV_ROOM, sunc=hexc('#D8D8F0', 1.3), sky=hexc('#B8B8D8', 0.85))
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#2FAE5A'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['lou'] = dict(CHARS['kid3'], shirt=LOUG, pants=C('#24242E'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='short', face=SMUG, scale=1.02)
STYLE['lou'] = dict(sleeve='long', badge=BADGE_STAR)
CHARS['kidc'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), pants=C('#7A4D2E'), hair=C('#4A2E1A'), hairstyle='pony', face=HAPPY)

# ---------- word times
L1 = X('In'); W_STUCK = X('stuck'); L2 = X('One'); W_AND2 = X('and', L2); L3 = X('Grandma'); W_NOW3 = X('Now', L3)
L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4); L5 = X('The', W_NOW4); W_NOW5 = X('now', L5); L6 = X('And', W_NOW5); W_NOW6 = X('Now', L6); W_STILL = X('Still', L6)
HU = X('Huss!'); L8 = X('But', HU); W_PL8 = X('Players', L8); L9 = X('Tonight'); W_PRIZE = X('The', L9); L10 = X('My', L9); W_HE10 = X('He', L10)
L11 = X('Forty'); W_NOBODY = X('Nobody'); N1 = X('Bro.', L11); W_SLV = X('sleeves.'); L13 = X('So', W_SLV); W_AND13 = X('and', L13)
L14 = X('A', W_AND13); W_KINGS = X('Kings,'); L15 = X('They', W_KINGS); W_BUR = X('buried'); W_DOG = X('and', W_BUR); L16 = X('Zap!'); W_NOW16 = X('Now', L16)
HEL = X('What'); L18 = X('I', HEL); W_WHOLE18 = X('The', L18); L19 = X('Grandma', L18); W_PAWN = X('The', L19); W_DOM = X('The', W_PAWN + .1)
N2 = X('Bro.', W_DOM); L21 = X('Zap.', N2); W_KING = X('The', L21); W_WITH = X('With', L21); L22 = X('The', W_WITH); W_UNDER = X('under', L22)
PAT = X('Patryk!'); L24 = X('So', PAT); W_EVEN = X('Even', L24); PAPA = X('Papa'); L26 = X('Noodle', PAPA); W_HE26 = X('He', L26); L27 = X('And', W_HE26)
W_BEC = X('Because...')

# ---------- game pieces
def suit(o, M, kind, s=0.1, col=None):
    """small suit symbol, flat on the card face (M points +z out of the card)"""
    col = col or (CARDR if kind in ('heart', 'diamond') else CARDK)
    if kind == 'heart':
        for q in (-1, 1): sph(o, M @ T(q * 0.5 * s, 0.25 * s, 0) @ S(0.6 * s, 0.6 * s, 0.12 * s), col, 0.6, shadow=False)
        box(o, M @ T(0, -0.25 * s, 0) @ RZ(math.pi / 4), 0.62 * s, 0.62 * s, 0.1 * s, col, 0.1 * s, 0.6, shadow=False)
    elif kind == 'diamond': box(o, M @ RZ(math.pi / 4) @ S(0.8, 1.2, 1), 0.7 * s, 0.7 * s, 0.08 * s, col, 0.05 * s, 0.6, shadow=False)
    elif kind == 'club':
        for (x, y) in ((0, 0.45), (-0.45, -0.05), (0.45, -0.05)): sph(o, M @ T(x * s, y * s, 0) @ S(0.45 * s, 0.45 * s, 0.1 * s), col, 0.6, shadow=False)
        box(o, M @ T(0, -0.55 * s, 0), 0.12 * s, 0.45 * s, 0.08 * s, col, 0.04 * s, 0.6, shadow=False)
    else:   # spade
        box(o, M @ T(0, 0.05 * s, 0) @ RZ(math.pi / 4), 0.6 * s, 0.6 * s, 0.1 * s, col, 0.2 * s, 0.6, shadow=False)
        box(o, M @ T(0, -0.6 * s, 0), 0.12 * s, 0.4 * s, 0.08 * s, col, 0.04 * s, 0.6, shadow=False)
SUITS = ['heart', 'spade', 'diamond', 'club']
def pcard(o, M, s=1.0, kind='heart', back=False):
    """a loose playing card (face +z)"""
    box(o, M @ S(s), 0.16, 0.23, 0.006, WHITE_, 0.02, 0.5)
    if back:
        box(o, M @ S(s) @ T(0, 0, 0.007), 0.13, 0.2, 0.002, CARDR, 0.01, 0.5, shadow=False)
    else:
        suit(o, M @ S(s) @ T(0, 0, 0.01), kind, 0.07)
        suit(o, M @ S(s) @ T(-0.1, 0.16, 0.01), kind, 0.025); suit(o, M @ S(s) @ T(0.1, -0.16, 0.01), kind, 0.025)
def fan(o, M, n=5, s=0.9, seed=0, back=False):
    for k in range(n): pcard(o, M @ RZ((k - (n - 1) / 2) * 0.28) @ T(0, 0.14 * s, 0.004 * k), s, SUITS[(k + seed) % 4], back)
def crown(o, Hd, col=None):
    col = col or GOLD; cyl(o, Hd @ T(0, 0.43, 0) @ S(0.3, 0.07, 0.3), col, 0.95, 0.2)
    for k in range(5):
        a = k * 1.2566; cone(o, Hd @ T(0.26 * math.sin(a), 0.6, 0.26 * math.cos(a)) @ S(0.07, 0.16, 0.07), col, 0.95, 0.2)
    sph(o, Hd @ T(0, 0.48, 0.3) @ S(0.05), RED, 0.9, 0.4)
def jester(o, Hd, t):
    cyl(o, Hd @ T(0, 0.4, 0) @ S(0.4, 0.06, 0.4), YEL, 0.5)
    for k, (q, col) in enumerate(((-1, PURP), (0, RED), (1, C('#3BE07A')))):
        M = Hd @ T(q * 0.22, 0.45, 0) @ RZ(-q * 0.9 + 0.1 * math.sin(t * 6 + k)) @ RX(0.2 if q == 0 else 0)
        cone(o, M @ T(0, 0.3, 0) @ S(0.14, 0.34, 0.14), col, 0.4); sph(o, M @ T(0, 0.66, 0) @ S(0.07), GOLD, 0.9, 0.3)
def glasses(o, Hd):
    for sx in (-1, 1): ring(o, Hd @ T(sx * 0.145, 0.03, 0.352), 0.095, C('#8A5AC8'), 0.013)
    box(o, Hd @ T(0, 0.04, 0.355), 0.05, 0.011, 0.008, C('#8A5AC8'), 0.006, 0.4)
def stubs(o, R, t, arms=0.0, legs=True, col=None, y=1.05, w=0.5, ph=0.0):
    """tiny arms + legs of a person stuck as a game piece"""
    col = col or SKIN
    for q in (-1, 1):
        a = q * (0.5 + 1.6 * arms) + 0.15 * math.sin(t * 5 + q + ph)
        A = R @ T(q * w, y, 0) @ RZ(a); box(o, A @ T(q * 0.14, 0, 0), 0.14, 0.05, 0.05, col, 0.04, 0.3); sph(o, A @ T(q * 0.3, 0, 0) @ S(0.07), SKIN, 0.3)
        if legs: box(o, R @ T(q * 0.16, 0.09, 0), 0.05, 0.12, 0.05, INK, 0.03, 0.3); box(o, R @ T(q * 0.16, 0.02, 0.05), 0.08, 0.03, 0.1, WHITE_, 0.03, 0.3)
def cardp(o, M, who, face, t, kind='heart', royal=None, s=1.0, arms=0.0, lean=0.0, joker=False, chain=False, hop=0.0):
    """a person stuck as a playing card: card body, their own head on top, tiny arms and legs. Height ~2.3*s"""
    R = M @ T(0, hop, 0) @ S(s) @ RX(lean)
    box(o, R @ T(0, 0.95, 0), 0.5, 0.72, 0.035, WHITE_, 0.06, 0.5)
    col = CARDR if kind in ('heart', 'diamond') else CARDK
    if joker: col = PURP
    for (x, y, hx, hy) in ((0, 1.6, 0.42, 0.012), (0, 0.3, 0.42, 0.012), (-0.42, 0.95, 0.012, 0.65), (0.42, 0.95, 0.012, 0.65)): box(o, R @ T(x, y, 0.04), hx, hy, 0.004, col, 0.004, 0.4, shadow=False)
    if joker:
        for k in range(5): sph(o, R @ T(-0.25 + 0.125 * k, 0.95 + 0.25 * math.sin(k * 1.3), 0.045) @ S(0.07, 0.07, 0.01), [RED, YEL, BLUE, C('#3BE07A'), PURP][k], 0.6, shadow=False)
    else:
        suit(o, R @ T(0, 0.9, 0.045), kind, 0.2)
        suit(o, R @ T(-0.3, 1.42, 0.045), kind, 0.07); suit(o, R @ T(0.3, 0.48, 0.045) @ RZ(math.pi), kind, 0.07)
        box(o, R @ T(-0.3, 1.25, 0.045), 0.05, 0.07, 0.004, col, 0.01, 0.4, shadow=False); box(o, R @ T(0.3, 0.65, 0.045), 0.05, 0.07, 0.004, col, 0.01, 0.4, shadow=False)
    if chain:
        for k in range(9): a = -1.2 + 0.3 * k; sph(o, R @ T(math.sin(a) * 0.3, 1.55 - 0.18 * math.cos(a), 0.06) @ S(0.04), GOLD, 0.95, 0.1)
        box(o, R @ T(0, 1.33, 0.07), 0.07, 0.08, 0.02, GOLD, 0.02, 0.95, 0.1)
    stubs(o, R, t, arms)
    Hd = R @ T(0, 1.67 + 0.36, 0); sph(o, R @ T(0, 1.7, 0) @ S(0.16, 0.06, 0.14), _dark(SKIN, 0.9), 0.2)
    human_head(o, Hd, who, face, t)
    if who == 'granny': glasses(o, Hd)
    if royal: crown(o, Hd)
    if joker: jester(o, Hd, t)
    return Hd
def pawn(o, M, who, face, t, s=1.0, arms=0.0, hop=0.0, hat=True):
    R = M @ T(0, hop, 0) @ S(s)
    cyl(o, R @ T(0, 0.12, 0) @ S(0.62, 0.12, 0.62), CREAMP, 0.6); cyl(o, R @ T(0, 0.3, 0) @ S(0.5, 0.06, 0.5), CREAMP, 0.6)
    cone(o, R @ T(0, 0.85, 0) @ S(0.42, 0.95, 0.42), CREAMP, 0.6); tor(o, R @ T(0, 1.4, 0) @ S(0.3, 0.3, 0.3), CREAMP, 0.6)
    stubs(o, R, t, arms, legs=False, col=CREAMP, y=1.0, w=0.3)
    Hd = R @ T(0, 1.45 + 0.34, 0); human_head(o, Hd, who, face, t)
    if hat: chefhat(o, Hd)
    return Hd
def domino(o, M, who, face, t, s=1.0, fall=0.0, arms=0.0):
    R = M @ S(s) @ T(0, 0, -0.15) @ RX(-fall * 1.42) @ T(0, 0, 0.15)
    box(o, R @ T(0, 0.88, 0), 0.42, 0.85, 0.15, CARDK, 0.08, 0.6)
    box(o, R @ T(0, 0.88, 0.152), 0.34, 0.02, 0.004, WHITE_, 0.01, 0.3, shadow=False)
    for (x, y) in ((-0.2, 1.45), (0, 1.25), (0.2, 1.05), (-0.2, 0.7), (0.2, 0.7), (-0.2, 0.3), (0.2, 0.3), (0, 0.5)): sph(o, R @ T(x, y, 0.155) @ S(0.07, 0.07, 0.015), WHITE_, 0.5, shadow=False)
    stubs(o, R, t, arms, legs=True, col=CARDK, y=1.15, w=0.42)
    Hd = R @ T(0, 1.73 + 0.36, 0); human_head(o, Hd, who, face, t); mailcap(o, Hd); return Hd
def dice(o, M, s=1.0):
    box(o, M @ S(s), 0.14, 0.14, 0.14, WHITE_, 0.04, 0.6)
    for (x, y) in ((-0.06, 0.06), (0.06, -0.06), (0, 0)): sph(o, M @ S(s) @ T(x, y, 0.142) @ S(0.022, 0.022, 0.006), CARDK, 0.5, shadow=False)
    for (x, z) in ((-0.06, -0.06), (0.06, 0.06)): sph(o, M @ S(s) @ T(x, 0.142, z) @ S(0.022, 0.006, 0.022), CARDR, 0.5, shadow=False)
def trophy(o, M, s=1.0, glow=0.25):
    R = M @ S(s)
    box(o, R @ T(0, 0.12, 0), 0.3, 0.12, 0.3, C('#3A2416'), 0.03, 0.5); cyl(o, R @ T(0, 0.38, 0) @ S(0.07, 0.16, 0.07), GOLD, 0.95, glow)
    cyl(o, R @ T(0, 0.56, 0) @ S(0.18, 0.03, 0.18), GOLD, 0.95, glow); sph(o, R @ T(0, 0.8, 0) @ S(0.3, 0.28, 0.3), GOLD, 0.95, glow)
    cyl(o, R @ T(0, 1.0, 0) @ S(0.34, 0.12, 0.34), GOLD, 0.95, glow)
    for q in (-1, 1): tor(o, R @ T(q * 0.36, 0.86, 0) @ RZ(math.pi / 2) @ S(0.13), GOLD, 0.95, glow)
    sph(o, R @ T(0, 0.85, 0.3) @ S(0.07, 0.07, 0.02), RED, 0.9, 0.3)
def table(o, x, z, w=1.3, d=0.75, chess=False, cards=True, seed=0):
    box(o, T(x, 0.98, z), w, 0.05, d, FELT, 0.03, 0.15); box(o, T(x, 0.98, z), w + 0.06, 0.04, d + 0.06, WOODT, 0.03, 0.4)
    for qx in (-1, 1):
        for qz in (-1, 1): box(o, T(x + qx * (w - 0.12), 0.48, z + qz * (d - 0.1)), 0.06, 0.48, 0.06, WOODT, 0.03, 0.4)
    if chess:
        for i in range(6):
            for j in range(6): box(o, T(x - 0.55 + 0.22 * i, 1.04, z - 0.55 + 0.22 * j), 0.11, 0.008, 0.11, CREAMP if (i + j) % 2 else CARDK, 0.005, 0.4, shadow=False)
    elif cards:
        r = random.Random(seed)
        for k in range(7): pcard(o, T(x + r.uniform(-w + 0.3, w - 0.3), 1.04 + 0.002 * k, z + r.uniform(-d + 0.2, d - 0.2)) @ RX(-math.pi / 2) @ RZ(r.uniform(-1, 1)), 1.0, SUITS[k % 4], k % 3 == 0)
def arcade(o, M, t, per=0.42, dan_face=None, shake=0.0):
    R = M @ T(shake * math.sin(t * 40), 0, 0)
    for q in (-1, 1): box(o, R @ T(q * 0.78, 1.4, 0), 0.07, 1.4, 0.6, PURP, 0.04, 0.4)
    box(o, R @ T(0, 1.4, -0.56), 0.78, 1.4, 0.05, C('#241040'), 0.02, 0.3, 0.25)
    box(o, R @ T(0, 2.62, 0.05), 0.85, 0.2, 0.62, PINKN, 0.05, 0.5, 0.8)
    for k in range(8): sph(o, R @ T(-0.7 + 0.2 * k, 2.42, 0.62) @ S(0.045), [YEL, CYAN][k % 2], 0.6, 1.6 * (0.5 + 0.5 * math.sin(t * 9 + k)), shadow=False)
    box(o, R @ T(0, 0.45, 0.15), 0.78, 0.45, 0.48, PURP, 0.04, 0.4)
    box(o, R @ T(0, 0.98, 0.38) @ RX(0.35), 0.78, 0.06, 0.3, C('#1E1E26'), 0.03, 0.5)
    for k, col in enumerate((RED, YEL, CYAN)): sph(o, R @ T(-0.1 + 0.2 * k, 1.07, 0.42) @ S(0.06, 0.03, 0.06), col, 0.7, 0.4)
    cyl(o, R @ T(-0.45, 1.12, 0.4) @ S(0.02, 0.1, 0.02), INK, 0.5); sph(o, R @ T(-0.45, 1.24, 0.4) @ S(0.06), RED, 0.7)
    for y in (1.08, 2.24): box(o, R @ T(0, y, 0.55), 0.74, 0.03, 0.03, CYAN, 0.02, 0.6, 1.2, shadow=False)
    for q in (-1, 1): box(o, R @ T(q * 0.72, 1.66, 0.55), 0.03, 0.6, 0.03, CYAN, 0.02, 0.6, 1.2, shadow=False)
    box(o, R @ T(0, 1.08, 0), 0.7, 0.02, 0.5, C('#3A2A6A'), 0.02, 0.3)
    P = {'face': dan_face if dan_face is not None else (YELL if (t / per) % 2 < 1 else STAR), 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3}
    person(o, 'dan', 'dan', R @ T(-0.12, 1.1, 0.0) @ S(0.4), P, t)
    ballp(o, tuple((R @ np.array([0.24, 1.1 + 0.4 * drib(t, per), 0.2, 1.0]))[:3]), 0.11)
def zapfx(o, p, t, t0, s=1.0, dur=0.4):
    """the rule's ZAP: purple lightning + a card-shaped flash + poof"""
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = random.Random(int(t0 * 100))
    for i in range(6):
        a = i * 1.047 + 0.3; x0, y0 = p[0], p[1]
        for j in range(3):
            l = (0.25 + 0.25 * j) * s * (0.5 + eout(k)); a2 = a + r.uniform(-0.5, 0.5)
            box(o, T(x0 + math.cos(a2) * l, y0 + math.sin(a2) * l, p[2] + 0.2) @ RZ(a2), 0.13 * s, 0.025 * s, 0.01, C('#C9A6FF'), 0.01, 0.2, 2.5 * (1 - k), shadow=False)
    poof(o, p, t, t0, s * 0.9, dur)
def stream(o, p0, dirx, t, t0, t1, n=60, sp=6.0, seed=3, dice_=False):
    """cards (and dice) shooting out of a point in direction dirx (+1/-1), falling under gravity"""
    r = random.Random(seed)
    for i in range(n):
        b = t0 + (t1 - t0) * i / n; a = t - b
        v = (dirx * sp * r.uniform(0.6, 1.2), r.uniform(1.0, 4.0), r.uniform(-1.5, 2.0))
        if a < 0: continue
        x = p0[0] + v[0] * a; y = p0[1] + v[1] * a - 4.9 * a * a; z = p0[2] + v[2] * a
        if y < 0.05: y = 0.05
        M = T(x, y, z) @ RX(a * 9 + i) @ RZ(a * 7 + i)
        if dice_ and i % 7 == 3: dice(o, M, 1.2)
        else: pcard(o, M, 1.2, SUITS[i % 4], i % 3 == 0)
def cardpile(o, p, h, r0=2.0, n=70, seed=4):
    if h <= 0.02: return
    x, y0, z = p; r = random.Random(seed)
    sph(o, T(x, y0, z) @ S(r0 * 0.92, h * 0.92, r0 * 0.8), C('#F6F2EA'), 0.3)
    for i in range(n):
        a = r.random() * 6.28; b = r.random() ** 0.6 * 1.4
        px, py, pz = math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)
        M = T(x + px * r0 * 0.95, y0 + py * h * 0.96, z + pz * r0 * 0.84) @ RY(-a) @ RZ(r.uniform(-1, 1)) @ RX(-b)
        if i % 11 == 5: dice(o, M, 1.6)
        else: pcard(o, M @ RX(-math.pi / 2 + b), 1.5, SUITS[i % 4], i % 3 == 0)
def lou(o, x, z, t, face=SMUG, pose=None, yaw=0.0, bulge=1.0, cardsl=False):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'lou', 'lou', M, P, t)
    box(o, Hd @ T(0, 0.3, 0.12) @ RX(-0.25), 0.42, 0.03, 0.3, C('#3BE07A'), 0.03, 0.9, 0.2)        # dealer's green visor
    box(o, Hd @ T(0, 0.33, -0.05), 0.4, 0.05, 0.3, C('#1E7A40'), 0.03, 0.5)
    if bulge > 0:
        for side in (-1, 1):
            Hm = hand_mat(M, 'lou', P, side); sph(o, Hm @ T(0, 0.32, 0) @ S(0.26 * bulge, 0.3 * bulge, 0.26 * bulge), LOUG, 0.35)
            if cardsl: pcard(o, Hm @ T(side * 0.05, 0.05, 0.14) @ RZ(side * 0.4), 1.0, SUITS[side + 1], True)
    return Hd, M, P
def hall(o, t, tables=True, tree=True, pile_h=0.0):
    ground(o, T(0, -0.5, 0) @ S(30, 0.5, 30), C('#C98B55'), checker=1.0)
    ground(o, T(0, 0.015, -1.5) @ S(5.5, 0.01, 4.5), C('#B8323A'))
    box(o, T(0, 3.6, -9.2), 10, 3.6, 0.2, WALL, 0.02, 0.2); box(o, T(0, 0.75, -8.95), 10, 0.75, 0.06, C('#7A4D2E'), 0.02, 0.3)
    for k in range(-9, 10): box(o, T(k * 1.0, 4.0, -8.97), 0.07, 2.4, 0.02, C('#E2C99C'), 0.01, 0.2, shadow=False)
    for s in (-1, 1): box(o, T(s * 9.5, 3.6, -1), 0.2, 3.6, 10, C('#EBD8B8'), 0.02, 0.2); box(o, T(s * 9.25, 0.75, -1), 0.06, 0.75, 10, C('#7A4D2E'), 0.02, 0.3)
    for x in (-6.0, -2.2, 2.2, 6.0):
        box(o, T(x, 3.3, -8.92), 1.0, 1.25, 0.06, WHITE_, 0.03, 0.3); box(o, T(x, 3.3, -8.86), 0.86, 1.1, 0.03, C('#2A3A7A'), 0.02, 0.6, 0.55)
        box(o, T(x, 3.3, -8.82), 0.04, 1.1, 0.02, WHITE_, 0.01, 0.3, shadow=False); box(o, T(x, 3.3, -8.82), 0.86, 0.04, 0.02, WHITE_, 0.01, 0.3, shadow=False)
        for k in range(6): sph(o, T(x - 0.7 + 0.28 * k, 2.4 + 1.7 * ((k * 0.37 + t * 0.15) % 1), -8.8) @ S(0.03), WHITE_, 0.2, 1.0, shadow=False)
    for k in range(26): sph(o, T(-9 + 0.72 * k, 5.4 - 0.35 * abs(math.sin(k * 0.6)), -8.85) @ S(0.22, 0.16, 0.12), C('#2F9E57'), 0.3)
    for k in range(26): sph(o, T(-8.7 + 0.72 * k, 5.15 - 0.35 * abs(math.sin(k * 0.6 + 0.3)), -8.7) @ S(0.07), [RED, YEL, BLUE, C('#3BE07A')][k % 4], 0.6, 1.4, shadow=False)
    for k in range(18): box(o, T(-8.5 + 1.0 * k, 6.3, -8.85) @ RZ(math.pi / 4), 0.22, 0.22, 0.01, [RED, YEL, BLUE, PURP][k % 4], 0.01, 0.3, shadow=False)
    for k, (x, y) in enumerate(((-4.1, 4.5), (4.1, 4.5), (0, 6.0))):           # giant wall cards: it's game night
        pcard(o, T(x, y, -8.95) @ RZ(0.15 * (1 - k)), 2.6 if k < 2 else 2.0, SUITS[k], False)
    box(o, T(0, 0.5, -7.6), 1.6, 0.5, 0.8, C('#7A4D2E'), 0.04, 0.4); box(o, T(0, 1.02, -7.6), 1.65, 0.03, 0.85, GOLD, 0.02, 0.9, 0.1)   # prize stage
    if tree:
        pine_tree(o, -7.4, -7.0, 1.7, snow=False)
        for i in range(12): sph(o, T(-7.4 + math.sin(i * 2.4) * (1.6 - i * 0.1), 1.3 + i * 0.33, -7.0 + math.cos(i * 2.4) * 0.8) @ S(0.12), [RED, YEL, BLUE][i % 3], 0.5, 1.5, shadow=False)
    if tables:
        for i, (x, z) in enumerate(((-4.6, -4.4), (4.6, -4.6), (-5.2, 0.4), (5.2, 0.2))): table(o, x, z, chess=i == 1, seed=i)
    if pile_h > 0: cardpile(o, (0, 0, -3.0), pile_h, 9.0, 160, 7)
def stuckmini(o, x, z, i, t, y=1.03, s=0.55, face=None, kind=None):
    """a small card person standing on a game table (crowd filler)"""
    who = ['kid1', 'kid2', 'kid3', 'adult1', 'kidc'][i % 5]
    cardp(o, T(x, y, z) @ RY(0.2 * math.sin(i * 1.7)), who, face if face is not None else [CRY, SHOCK, SIDEEYE, WINCE][i % 4], t, kind or SUITS[i % 4], s=s, arms=0.5 + 0.5 * math.sin(t * 4 + i))
def gamers(o, spots, t, faces=None, seed=0, yaw=0.0, cards_=True, **kw):
    """crowd minis holding a fan of cards"""
    faces = faces or SMILE
    for i, (x, z) in enumerate(spots):
        yw = yaw + 0.25 * math.sin(i * 2.1); d = dict(yaw=yw, face=faces[(i + seed) % len(faces)]); d.update(kw)
        gmini(o, x, z, i + seed, t, gift=None, **d)
        if cards_ and i % 2 == 0: fan(o, T(x, 1.45, z) @ RY(yw) @ T(0, 0, 0.42) @ RX(-0.2), 4, 0.9, i + seed, True)

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.0, seed=3)
KID = (-1.25, -0.9)
def kid_peek(o, t, x, z, t0, who='kidb', yaw=0.3, lean_to=-1):
    """a kid who leans over to peek; at t0 ZAP -> a playing card"""
    if t < t0:
        k = k_(t, t0 - 0.6, t0 - 0.1)
        Hd = person(o, who, who, T(x, 0, z) @ RY(yaw), {**idle(t), 'face': SIDEEYE, 'lean': 0.15 * k, 'roll': lean_to * 0.25 * k, 'aL': -1.2, 'eL': 1.2}, t)
        fan(o, T(x, 1.55, z) @ RY(yaw) @ T(-0.3, 0, 0.45) @ RX(-0.3), 4, 0.9, 2, True)
    else:
        u = eout((t - t0) / 0.25)
        cardp(o, T(x, 0, z) @ RY(yaw) @ T(0, 0.3 * (1 - u), 0), who, VSHOCK if t < t0 + 0.6 else CRY, t, 'spade', s=0.9 + 0.1 * (1 - u), arms=1.0)
    zapfx(o, (x, 1.6, z + 0.3), t, t0, 1.2)
def s01(t):   # FRAME 1: Milo's big face; game night; the kid behind him peeks at his neighbour's cards -> ZAP, he's a playing card at 0.3 s
    o = []; hall(o, t)
    gamers(o, P1S[4:], t, faces=[GRIN, SIDEEYE, HAPPY, SCARED], yaw=0.0)
    table(o, 2.3, -2.4, seed=5)
    for i, x in enumerate((1.8, 2.8)): stuckmini(o, x, -2.4, i, t)
    gmini(o, -2.3, -1.3, 11, t, face=HAPPY if t < FIRST_HIT else VSHOCK, yaw=0.6); fan(o, T(-2.3, 1.45, -1.3) @ RY(0.6) @ T(0, 0, 0.42) @ RX(-0.2), 5, 0.9, 1, False)
    kid_peek(o, t, KID[0], KID[1], FIRST_HIT)
    milo(o, 0.45, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT if t > FIRST_HIT else HAM, narms=1.0)
    return o, cam((0.35, 2.9, 5.9), (0.1, 2.3, 0), (0.3, 2.8, 5.1), (0.1, 2.25, 0), k_(t, -0.2, 1.0), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), ROOM, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...stuck inside the game: the card kid on the game table, flapping his tiny arms, cards around him
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=2)
    cardp(o, T(0, 1.03, 0.1), 'kidb', CRY, t, 'spade', s=0.62, arms=0.6 + 0.4 * math.sin(t * 8))
    gamers(o, [(-1.6, -1.3), (1.6, -1.4)], t, faces=[GIRLLAUGH], yaw=0.0)
    return o, cam((0.3, 2.3, 3.6), (0, 1.75, 0), (0.25, 2.2, 3.0), (0, 1.75, 0), k_(t, W_STUCK - .1, L2), fov=46, t=t), ROOM, {}
def s03(t):   # one little peek...: a girl leans over her neighbour's shoulder, eyes on his cards
    o = []; hall(o, t, tables=False); table(o, 0, 0.9, 1.4, 0.6, seed=3)
    k = k_(t, L2, L2 + .6)
    person(o, 'kidc', 'kidc', T(-0.5, 0, 0) @ RY(0.4), {**idle(t), 'face': SIDEEYE, 'lean': 0.2 * k, 'roll': -0.28 * k, 'aL': -1.0, 'eL': 1.1}, t)
    gmini(o, 0.75, -0.1, 21, t, face=HAPPY, yaw=-0.3); fan(o, T(0.75, 1.5, -0.1) @ RY(-0.3) @ T(0, 0, 0.42) @ RX(-0.2), 5, 1.0, 0, False)
    return o, cam((0.2, 2.4, 3.9), (0.1, 2.0, 0), (0.15, 2.35, 3.4), (0.1, 2.0, 0), k_(t, L2, W_AND2), fov=46, t=t), ROOM, {}
def s04(t):   # ...and you're a playing card forever: ZAP, she drops onto the table as a card
    o = []; hall(o, t, tables=False); table(o, 0, 0.9, 1.4, 0.6, seed=3); tz = W_AND2 + .1
    if t < tz: person(o, 'kidc', 'kidc', T(-0.5, 0, 0) @ RY(0.4), {**idle(t), 'face': SIDEEYE, 'lean': 0.2, 'roll': -0.28, 'aL': -1.0, 'eL': 1.1}, t)
    else:
        u = eout((t - tz) / 0.35); x = -0.5 + 0.5 * u; z = 0.0 + 0.9 * u
        cardp(o, T(x, 1.03 * u, z) @ RY(0.3 * (1 - u)), 'kidc', VSHOCK if t < tz + .5 else CRY, t, 'heart', s=1.0 - 0.45 * u, arms=1.0)
    zapfx(o, (-0.5, 1.8, 0.3), t, tz, 1.3)
    gmini(o, 0.95, -0.1, 21, t, face=HAPPY if t < tz else VSHOCK, yaw=-0.3)
    return o, cam((0.2, 2.6, 4.4), (0.0, 1.7, 0.4), (0.15, 2.5, 3.8), (0.0, 1.6, 0.6), k_(t, W_AND2, L3), fov=48, t=t, shake=0.05 * pulse(t, tz, .3)), ROOM, {'flash': .14 * pulse(t, tz, .12)}
def s05(t):   # Grandma peeked once: she tips her glasses down and peeks at the next hand
    o = []; hall(o, t, tables=False); table(o, 0, 0.9, 1.4, 0.6, seed=4); k = k_(t, L3, L3 + .5)
    granny(o, -0.5, 0, t, SIDEEYE, dict(lean=0.18 * k, roll=-0.22 * k, aL=-1.0, eL=1.1), yaw=0.4)
    gmini(o, 0.8, -0.1, 31, t, face=GRIN, yaw=-0.3); fan(o, T(0.8, 1.5, -0.1) @ RY(-0.3) @ T(0, 0, 0.42) @ RX(-0.2), 5, 1.0, 0, False)
    return o, cam((0.2, 2.4, 3.9), (0.0, 2.0, 0), (0.15, 2.35, 3.4), (0.0, 2.0, 0), k_(t, L3, W_NOW3), fov=46, t=t), ROOM, {}
def s06(t):   # now she's the queen of hearts: Grandma as a card with a crown, proud, on the table
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=6)
    cardp(o, T(0, 1.03, 0.1), 'granny', tk(t, W_NOW3, X('hearts.') + .2, HAPPY, GIRLLAUGH), t, 'heart', royal='queen', s=0.62, arms=0.3)
    rayburst(o, (0, 2.6, 0.2), t, X('queen'), GOLD, 0.6, .35)
    return o, cam((0.2, 2.5, 2.9), (0, 2.0, 0), (0.15, 2.45, 2.4), (0, 2.05, 0), k_(t, W_NOW3, L4), fov=44, t=t), ROOM, {}
def s07(t):   # the baker moved his piece twice: his hand hops a chess piece, hop hop
    o = []; hall(o, t, tables=False); table(o, 0, 0.9, 1.0, 0.7, chess=True, cards=False)
    P = dict(aR=-1.3, eR=0.7, sR=0.1, lean=0.12); baker(o, 0, -0.2, t, tk(t, X('moved', L4), X('twice.') + .2, SIDEEYE, GRIN), P)
    h1, h2 = X('piece', L4), X('twice.'); u = min(1, max(0, (t - h1) / 0.35)) + min(1, max(0, (t - h2) / 0.35))
    hop = 0.35 * abs(math.sin(math.pi * (u % 1))) if 0 < u < 2 else 0.0
    cone(o, T(-0.33 + 0.22 * u, 1.04 + hop, 1.0) @ S(0.09, 0.2, 0.09), CREAMP, 0.6); sph(o, T(-0.33 + 0.22 * u, 1.3 + hop, 1.0) @ S(0.07), CREAMP, 0.6)
    cone(o, T(0.33, 1.04, 0.66) @ S(0.09, 0.2, 0.09), CARDK, 0.6); sph(o, T(0.33, 1.3, 0.66) @ S(0.07), CARDK, 0.6)
    return o, cam((0.3, 2.6, 4.2), (0, 1.7, 0.4), (0.25, 2.55, 3.6), (0, 1.7, 0.4), k_(t, L4, W_NOW4), fov=46, t=t), ROOM, {}
def s08(t):   # now he's a pawn: the baker as a cream pawn with his chef hat on the chessboard
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.0, 0.7, chess=True, cards=False)
    pawn(o, T(0, 1.04, 0.05), 'baker', tk(t, W_NOW4, L5 - .1, WINCE, CRY), t, 0.62, arms=0.4 + 0.4 * math.sin(t * 6))
    for (x, z) in ((-0.6, -0.4), (0.6, -0.35)): cone(o, T(x, 1.04, z) @ S(0.1, 0.25, 0.1), CARDK, 0.6); sph(o, T(x, 1.33, z) @ S(0.08), CARDK, 0.6)
    return o, cam((0.2, 2.25, 2.9), (0, 1.8, 0), (0.15, 2.2, 2.4), (0, 1.85, 0), k_(t, W_NOW4, L5), fov=44, t=t), ROOM, {}
def s09(t):   # the mailman hid a domino...: slides a domino into his cap, side-eye
    o = []; hall(o, t, tables=False); table(o, 0, 0.9, 1.2, 0.6, cards=False)
    for k in range(5): box(o, T(-0.6 + 0.3 * k, 1.12, 0.9), 0.06, 0.1, 0.03, CARDK, 0.02, 0.6)
    P = dict(aR=-2.7, eR=1.2, sR=0.2); Hd = mailman(o, 0, -0.1, t, SIDEEYE, P)
    k = k_(t, X('hid', L5), X('domino...', L5)); box(o, Hd @ T(0.25, 0.45 + 0.2 * (1 - k), 0.1) @ RZ(0.6), 0.06, 0.12, 0.03, CARDK, 0.02, 0.6)
    gmini(o, 1.4, -0.6, 41, t, face=NEUTRAL, yaw=-0.5)
    return o, cam((0.3, 2.5, 4.0), (0, 2.0, 0), (0.25, 2.45, 3.4), (0, 2.0, 0), k_(t, L5, W_NOW5), fov=46, t=t), ROOM, {}
def s10(t):   # ...now he is a domino: black domino body, mail cap, confused face
    o = []; hall(o, t, tables=False)
    domino(o, T(0, 0, 0), 'mail', tk(t, W_NOW5, L6 - .1, SIDEEYE, SHOCK), t, 1.0, arms=0.3 + 0.3 * math.sin(t * 5))
    gmini(o, -1.5, -0.9, 42, t, face=VSHOCK, yaw=0.5); gmini(o, 1.5, -1.0, 43, t, face=GIRLLAUGH, yaw=-0.5)
    return o, cam((0.3, 2.6, 4.6), (0, 2.1, 0), (0.25, 2.55, 4.0), (0, 2.15, 0), k_(t, W_NOW5, L6), fov=46, t=t), ROOM, {}
def s11(t):   # and Dan said he scored: Dan with the ball, arms up, yelling, a tiny toy hoop behind him with no ball in it
    o = []; hall(o, t, tables=False); per = 0.5
    guy(o, 'dan', 0, 0, t, tk(t, X('said', L6), X('scored.') + .3, STAR, YELL), {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'aL': -2.8, 'eL': 0.3})
    ballp(o, (0.9, drib(t, per), 0.5))
    cyl(o, T(-1.2, 1.4, -0.6) @ S(0.05, 1.4, 0.05), C('#9AA0AA'), 0.8); box(o, T(-1.2, 2.9, -0.65), 0.5, 0.35, 0.04, WHITE_, 0.03, 0.4)
    tor(o, T(-1.2, 2.6, -0.35) @ S(0.25, 0.25, 0.25), C('#FF5A1F'), 0.6)
    return o, cam((0.3, 2.3, 4.4), (-0.1, 1.95, 0), (0.25, 2.25, 3.8), (-0.1, 1.95, 0), k_(t, L6, W_NOW6), fov=48, t=t), ROOM, {}
def s12(t):   # now he lives in an arcade machine: ZAP, Dan sucked into the cabinet, tiny inside
    o = []; hall(o, t); tz = W_NOW6 + .05
    arcade(o, T(0, 0, 0), t, dan_face=VSHOCK if t < tz + .6 else STAR, shake=0.02 * pulse(t, tz, .4))
    zapfx(o, (0, 1.7, 0.5), t, tz, 1.4)
    gmini(o, -1.6, -0.4, 44, t, face=VSHOCK, yaw=0.5); gmini(o, 1.6, -0.5, 45, t, face=GIRLLAUGH, yaw=-0.5)
    return o, cam((0.3, 2.3, 5.2), (0, 1.65, 0), (0.25, 2.2, 4.6), (0, 1.65, 0), k_(t, W_NOW6, W_STILL), fov=48, t=t, shake=0.04 * pulse(t, tz, .3)), ROOM, {'flash': .12 * pulse(t, tz, .12)}
def s13(t):   # ...still dribbling: close on the screen, tiny Dan dribbling inside
    o = []; hall(o, t); arcade(o, T(0, 0, 0), t, 0.5)
    return o, cam((0.1, 1.75, 2.0), (0, 1.6, 0), (0.08, 1.72, 1.6), (0, 1.6, 0), k_(t, W_STILL, HU), fov=46, t=t), ROOM, {}
def s14(t):   # huss: low angle, the arcade cabinet bounces on the beat, Dan dribbles inside, the gamers bounce
    o = []; hall(o, t); per = 0.45; j = 0.08 * abs(math.sin(t * math.pi / per))
    arcade(o, T(0, j, 0), t, per)
    for i, (x, z) in enumerate(grid(5, 2, 1.8, 1.6, z0=-2.2, seed=9)): gmini(o, x, z, 60 + i, t, face=[STAR, GRIN][i % 2], jump=0.12 * abs(math.sin(t * math.pi / per)), arms=0.6)
    return o, cam((-0.8, 0.7, 4.6), (0.1, 1.8, 0), (0.6, 0.8, 4.1), (0.1, 1.9, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), ROOM, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s15(t):   # huss from above: the whole hall bouncing, the card people on the tables bounce too
    o = []; hall(o, t); per = 0.45; jj = abs(math.sin(t * math.pi / per))
    arcade(o, T(0, 0.08 * jj, -1.5), t, per)
    for i, (x, z) in enumerate(grid(6, 3, 1.7, 1.7, z0=2.2, seed=12)): gmini(o, x, z, 70 + i, t, face=GRIN, arms=0.5, jump=0.18 * jj)
    for i, (x, z) in enumerate(((-4.9, -4.4), (-4.2, -4.4), (-5.5, 0.4), (-4.8, 0.4), (4.9, 0.2), (5.5, 0.2))): stuckmini(o, x, z, i, t, y=1.03 + 0.15 * jj, face=STAR)
    return o, cam((0, 9.5, 8.5), (0, 0.8, -1.5), (0, 8.2, 7.4), (0, 0.8, -1.5), k_(t, HU + 1.3, L8), fov=52, t=t), ROOM, {}
def s16(t):   # but players never cheat: Milo already strutting between the tables (moving out of huss, no pause)
    o = []; hall(o, t); z = 3.0 - 1.5 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    gamers(o, [(-1.9, z - 2.5), (1.9, z - 3.2)], t, faces=[SIDEEYE], yaw=0.0)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_PL8), fov=50, t=t), ROOM, {}
def s17(t):   # players have skill: low angle, finger guns, cards spin up from his fingers (a trick shuffle)
    o = []; hall(o, t); P = dict(aR=-1.6, eR=0.3, sR=0.2, aL=-1.6, eL=0.3, sL=0.2, lean=-0.05)
    milo(o, 0, 0, t, tk(t, W_PL8, X('skill.') + .2, SMUG, GRIN), P, nood=STAR)
    for k in range(9):
        u = ((t - W_PL8) * 1.8 + k / 9) % 1; pcard(o, T(-0.9 + 1.8 * u, 1.0 + 0.45 * math.sin(u * math.pi), 0.8) @ RY(u * 6) @ RZ(u * 4), 0.9, SUITS[k % 4])
    return o, cam((0.4, 0.9, 4.4), (0, 2.0, 0), (0.3, 1.0, 3.9), (0, 2.1, 0), k_(t, W_PL8, L9), fov=54, t=t), ROOM, {}
def s18(t):   # tonight was the big game night: wide hall, all tables full, garland, crowd
    o = []; hall(o, t)
    gamers(o, grid(6, 3, 1.6, 1.5, z0=0.4, seed=15), t, faces=[GRIN, HAPPY, STAR, GIRLLAUGH], yaw=math.pi * 0, jump=0.0)
    for i, (x, z) in enumerate(((-4.9, -4.4), (-4.2, -4.4), (-5.5, 0.4), (4.8, 0.2), (5.5, 0.2))): stuckmini(o, x, z, i, t)
    return o, cam((0.5, 4.6, 10.5), (0, 2.0, -3.0), (0.4, 4.2, 9.6), (0, 2.0, -3.0), k_(t, L9, W_PRIZE), fov=50, t=t), ROOM, {}
def s19(t):   # the prize? a golden trophy: the trophy on the prize stage, rays, sparkle
    o = []; hall(o, t); trophy(o, T(0, 1.05, -7.6), 1.4, 0.35 + 0.15 * math.sin(t * 6))
    rayburst(o, (0, 2.3, -7.1), t, X('golden', L9), GOLD, 1.4, .4)
    return o, cam((0.3, 2.5, -3.6), (0, 2.0, -7.6), (0.25, 2.4, -4.4), (0, 2.0, -7.6), k_(t, W_PRIZE, L10), fov=46, t=t), ROOM, {}
def s20(t):   # my last rival was Lucky Lou: low angle, green visor, bulging sleeves, smug
    o = []; hall(o, t); lou(o, 0, 0, t, SMUG, dict(aL=-0.4, aR=-0.4, sL=0.3, sR=0.3))
    return o, cam((0.5, 0.9, 4.4), (0, 2.1, 0), (0.4, 1.0, 3.9), (0, 2.2, 0), k_(t, L10, W_HE10), fov=54, t=t), DIM, {}
def s21(t):   # he never loses. ever.: Lou shuffles a waterfall of cards between his hands, a trophy shelf behind him
    o = []; hall(o, t); P = dict(aL=-1.3, aR=-1.3, eL=0.6, eR=0.6, sL=-0.1, sR=-0.1); lou(o, 0, 0, t, tk(t, W_HE10, X('Ever.') + .2, SMUG, GRIN), P)
    for k in range(10):
        u = ((t * 2.0) + k / 10) % 1; pcard(o, T(-0.3 + 0.6 * u, 1.55 + 0.25 * math.sin(u * math.pi), 0.7) @ RX(-1.2) @ RZ(u * 3), 0.8, SUITS[k % 4], True)
    for k in range(5): trophy(o, T(-1.6 + 0.8 * k, 0, -1.6), 0.9, 0.2)
    return o, cam((0.3, 2.4, 3.7), (0, 2.0, 0), (0.25, 2.35, 3.2), (0, 2.0, 0), k_(t, W_HE10, L11), fov=46, t=t), DIM, {}
def s22(t):   # forty games in a row: Lou at a table, the losers zap into cards one after another
    o = []; hall(o, t, tables=False); table(o, 0, 0.2, 1.8, 0.7, seed=9)
    lou(o, 0, -1.2, t, GRIN, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3))
    for i, x in enumerate((-1.2, -0.4, 0.4, 1.2)):
        tz = L11 + 0.15 + 0.2 * i
        if t < tz: gmini(o, x, 1.4, 90 + i, t, face=SCARED, yaw=math.pi)
        else: stuckmini(o, x, 0.45, i, t, face=CRY)
        zapfx(o, (x, 1.6, 1.0), t, tz, 0.8)
    return o, cam((2.6, 4.6, 3.9), (0, 1.5, -0.3), (2.4, 4.4, 3.4), (0, 1.5, -0.3), k_(t, L11, W_NOBODY), fov=50, t=t), DIM, {'flash': .08 * max(pulse(t, L11 + .15 + .2 * i, .1) for i in range(4))}
def s23(t):   # nobody knew how: the crowd shrugs, confused faces
    o = []; hall(o, t)
    for i, (x, z) in enumerate(grid(5, 2, 1.5, 1.5, z0=0.2, seed=17)): gmini(o, x, z, 100 + i, t, face=[SIDEEYE, NEUTRAL, WINCE][i % 3], arms=0.25, nod=0.15 * math.sin(t * 3 + i), yaw=0.5 * math.sin(t * 2 + i))
    return o, cam((0.3, 3.0, 6.2), (0, 1.8, -0.6), (0.25, 2.9, 5.6), (0, 1.8, -0.6), k_(t, W_NOBODY, N1), fov=48, t=t), DIM, {}
def s24(t):   # Noodle: "Bro. Check his sleeves."
    o = []; hall(o, t); return ncu(o, t, N1, W_SLV + .5, ROOM, flat=True)
def s25(t):   # ...his sleeves: close on Lou's bulging sleeves, they wobble, a card corner pokes out
    o = []; hall(o, t); P = dict(aL=-0.9, aR=-0.9, eL=1.0, eR=1.0, sL=-0.05, sR=-0.05)
    lou(o, 0, 0, t, SIDEEYE, P, bulge=1.0 + 0.06 * math.sin(t * 14), cardsl=True)
    return o, cam((0.3, 2.2, 3.4), (0, 1.65, 0), (0.25, 2.15, 3.0), (0, 1.6, 0), k_(t, W_SLV - .1, L13), fov=46, t=t), DIM, {}
def s26(t):   # so I peeked up his sleeve...: Milo leans in, one eye at the cuff, suspense
    o = []; hall(o, t); P = dict(aL=-0.9, aR=-1.3, eL=1.0, eR=0.6, sL=-0.05, sR=0.2)
    lou(o, 0.75, -0.2, t, NEUTRAL, P, yaw=-0.5)
    k = k_(t, L13, L13 + .7); milo(o, -0.7, 0.2, t, SIDEEYE, dict(lean=0.25 * k, roll=0.15 * k, aR=-1.0, eR=1.2), nood=SIDEEYE, yaw=0.7)
    return o, cam((-0.1, 2.3, 3.4), (0, 1.9, 0), (-0.1, 2.25, 2.9), (0, 1.9, 0), k_(t, L13, W_AND13), fov=46, t=t), DIM, {'vig': 1.3}
def s27(t):   # ...and pulled: Milo yanks the cuff, Lou's face drops
    o = []; hall(o, t); y = k_(t, W_AND13, W_AND13 + .25)
    lou(o, 0.75, -0.2, t, VSHOCK if t > W_AND13 + .1 else NEUTRAL, dict(aL=-0.9, aR=-1.3 - 0.4 * y, eL=1.0, eR=0.6 * (1 - y), sR=0.2), yaw=-0.5)
    milo(o, -0.7, 0.2, t, DETER, dict(lean=-0.12 * y, aR=-1.3, eR=0.3, aL=-1.2, eL=0.5), nood=HAMSHOUT, yaw=0.7)
    return o, cam((0.2, 2.2, 4.4), (0, 1.8, 0), (0.15, 2.15, 3.9), (0, 1.8, 0), k_(t, W_AND13, L14), fov=48, t=t, shake=0.05 * pulse(t, W_AND13 + .15, .3)), ROOM, {}
def s28(t):   # a thousand cards shot out: a fire hose of cards from both sleeves, Lou spins
    o = []; hall(o, t); P = dict(aL=-1.5, aR=-1.5, sL=1.3, sR=1.3, eL=0.0, eR=0.0)
    Hd, M, P2 = lou(o, 0, 0, t, VSHOCK, P, yaw=0.3 * math.sin(t * 9))
    for side in (-1, 1):
        p = tuple((hand_mat(M, 'lou', P2, side) @ np.array([0, 0, 0, 1.0]))[:3]); stream(o, p, side, t, L14 - .2, W_KINGS + .8, 70, 5.0, seed=side + 5)
    return o, cam((0.3, 2.3, 5.8), (0, 1.9, 0), (0.25, 2.3, 5.2), (0, 1.9, 0), k_(t, L14, W_KINGS), fov=52, t=t, shake=0.04), ROOM, {}
def s29(t):   # kings, aces and nine dice: cards and dice fly past the camera, the crowd ducks
    o = []; hall(o, t); P = dict(aL=-1.5, aR=-1.5, sL=1.3, sR=1.3, eL=0.0, eR=0.0)
    Hd, M, P2 = lou(o, 0, -2.0, t, VSHOCK, P)
    for side in (-1, 1):
        p = tuple((hand_mat(M, 'lou', P2, side) @ np.array([0, 0, 0, 1.0]))[:3]); stream(o, p, side, t, L14 - .2, L15 + .5, 90, 6.0, seed=side + 8, dice_=True)
    for i, (x, z) in enumerate(((-2.2, 0.5), (2.2, 0.3), (-1.2, 1.6), (1.3, 1.5))): gmini(o, x, z, 110 + i, t, face=SCARED, nod=0.4, lean=0.3, arms=1.0)
    for k in range(4):
        u = ((t - W_KINGS) * 1.3 + k * 0.25) % 1; dice(o, T(-1.5 + 3 * k / 3, 2.6 - 1.4 * u, 1.5 + 3.5 * u) @ RX(u * 9) @ RY(u * 7), 1.6)
    return o, cam((0.3, 2.0, 5.4), (0, 1.9, -1.0), (0.25, 2.0, 5.0), (0, 1.9, -1.0), k_(t, W_KINGS, L15), fov=54, t=t, shake=0.05), ROOM, {}
def s30(t):   # they kept coming: the card pile grows around the tables, people wade in it
    o = []; h = 0.4 + 1.0 * k_(t, L15, W_BUR); hall(o, t, pile_h=h)
    Hd, M, P2 = lou(o, 0, -3.0, t, VSHOCK, dict(aL=-1.5, aR=-1.5, sL=1.3, sR=1.3, eL=0.0, eR=0.0))
    for side in (-1, 1):
        p = tuple((hand_mat(M, 'lou', P2, side) @ np.array([0, 0, 0, 1.0]))[:3]); stream(o, p, side, t, L15 - 1.0, W_BUR + .4, 60, 6.0, seed=side + 11)
    for i, (x, z) in enumerate(((-2.5, 0.5), (2.5, 0.2), (-1.3, -1.0), (1.4, -1.2))): gmini(o, x, z, 120 + i, t, face=SHOCK, arms=1.0, y=-0.5)
    return o, cam((0.4, 4.0, 7.5), (0, 1.8, -2.0), (0.35, 4.2, 7.0), (0, 1.8, -2.0), k_(t, L15, W_BUR), fov=50, t=t, shake=0.03), ROOM, {}
def s31(t):   # they buried the whole town hall: from above, a sea of cards up to the windows, only heads and the arcade top poke out
    o = []; h = 1.4 + 1.6 * k_(t, W_BUR, W_DOG); hall(o, t, pile_h=h)
    for i, (x, z) in enumerate(grid(5, 3, 2.0, 2.0, z0=1.5, seed=19)):
        sx = 1.0 - 0.6 * math.hypot(x / 9.0, (z + 3) / 7.2)
        gmini(o, x, z, 130 + i, t, face=[VSHOCK, SCARED, CRY][i % 3], arms=1.0, y=h * max(0.0, sx) * 0.92 - 1.6)
    return o, cam((0, 9.5, 8.0), (0, 1.5, -2.5), (0, 10.5, 8.8), (0, 1.5, -2.5), k_(t, W_BUR, W_DOG), fov=54, t=t), ROOM, {}
def s32(t):   # ...and the dog: a dog's head pops out of the card sea with a card in its mouth
    o = []; hall(o, t, tables=False); cardpile(o, (0, 0, -1.0), 1.0, 3.5, 70, 9)
    up = back((t - W_DOG - .05) / .35)
    dog(o, T(0, 0.45 + 0.55 * up - 0.4, 0.9) @ S(1.6), t, C('#C99A5B'), HAMSHOUT if t > W_DOG + .3 else HAM)
    pcard(o, T(0, 1.35 + 0.88 * up - 0.64, 1.78) @ RX(-0.3), 1.1, 'spade')
    return o, cam((0.2, 1.9, 4.2), (0, 1.3, 0.8), (0.15, 1.9, 3.6), (0, 1.35, 0.8), k_(t, W_DOG, L16), fov=46, t=t), ROOM, {}
def s33(t):   # Zap! Lou gets sucked into the game: he flies up out of the card sea, lightning, flash
    o = []; hall(o, t, pile_h=3.0); tz = L16 + .05; u = eout((t - tz) / .5)
    if t < tz + .2: lou(o, 0, -1.0, t, VSHOCK, dict(aL=-2.8, aR=-2.8), bulge=0.0); 
    else: cardp(o, T(0, 1.2 + 0.4 * u, -1.0) @ RY(6.28 * u), 'lou', VSHOCK, t, 'club', joker=True, s=1.0, arms=1.0)
    zapfx(o, (0, 2.6, -0.6), t, tz, 2.0)
    return o, cam((0.3, 4.2, 5.4), (0, 2.6, -1.0), (0.25, 4.0, 4.8), (0, 2.7, -1.0), k_(t, L16, W_NOW16), fov=50, t=t, shake=0.07 * pulse(t, tz, .4)), ROOM, {'flash': .2 * pulse(t, tz, .15)}
def s34(t):   # now he's the joker: Lou as a purple joker card with a jester hat, sad
    o = []; hall(o, t, pile_h=3.0)
    cardp(o, T(0, 2.85, -0.4), 'lou', tk(t, W_NOW16, HEL - .3, CRY, YELL), t, 'club', joker=True, s=0.75, arms=0.4 + 0.4 * math.sin(t * 6))
    return o, cam((0.2, 4.5, 2.6), (0, 4.25, -0.4), (0.15, 4.45, 2.1), (0, 4.3, -0.4), k_(t, W_NOW16, HEL), fov=44, t=t), ROOM, {}
def s35(t):   # {helly}: deadpan extreme close-up of Noodle
    o = []; hall(o, t); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L18), fov=44, t=t, sway=0), ROOM, HELLY
def s36(t):   # I won the golden trophy!: Milo on top of the card pile, trophy up, low angle, STAR
    o = []; hall(o, t, pile_h=3.0); P = dict(aR=-2.9, eR=0.2, sR=0.2, aL=-0.4); y = 2.6
    milo(o, 0, 0, t, STAR, P, nood=STAR, narms=1.0, root=T(0, y, 0.4))
    hp = tuple((hand_mat(T(0, y, 0.4), 'milo', {**idle(t), **P}, 1) @ np.array([0, 0, 0, 1.0]))[:3]); trophy(o, T(hp[0], hp[1] - 0.05, hp[2]), 0.7, 0.4)
    rayburst(o, (0.6, y + 3.0, 0.6), t, L18 + .2, GOLD, 1.2, .4)
    return o, cam((0.5, y + 0.9, 4.8), (0, y + 2.1, 0.4), (0.4, y + 1.0, 4.3), (0, y + 2.2, 0.4), k_(t, L18, W_WHOLE18), fov=54, t=t), ROOM, {}
def s37(t):   # the whole town cheered my name: the crowd on the card pile, arms up, confetti
    o = []; h = 3.0; hall(o, t, pile_h=h)
    for i, (x, z) in enumerate(grid(6, 2, 1.6, 1.6, z0=1.5, seed=21)):
        sx = 1.0 - 0.6 * math.hypot(x / 9.0, (z + 3) / 7.2); gmini(o, x, z, 140 + i, t, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0, y=h * max(0.0, sx) * 0.92 - 0.6, jump=0.2 * abs(math.sin(t * 10 + i)))
    confetti(o, (0, 7.0, -1), t - W_WHOLE18, n=70, seed=4, spread=6)
    return o, cam((0.4, 5.0, 9.0), (0, 3.0, -0.5), (0.35, 4.8, 8.2), (0, 3.0, -0.5), k_(t, W_WHOLE18, L19), fov=52, t=t), ROOM, {}
def s38(t):   # Grandma clapped: the queen card claps her tiny hands
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=6)
    cardp(o, T(0, 1.03, 0.1), 'granny', STAR, t, 'heart', royal='queen', s=0.62, arms=0.9 + 0.5 * abs(math.sin(t * 14)), hop=0.06 * abs(math.sin(t * 7)))
    return o, cam((0.2, 2.4, 2.9), (0, 1.95, 0), (0.15, 2.4, 2.5), (0, 2.0, 0), k_(t, L19, W_PAWN), fov=44, t=t), ROOM, {}
def s39(t):   # the pawn jumped: the baker pawn hops high on the chessboard
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.0, 0.7, chess=True, cards=False)
    hop = 0.7 * max(0.0, math.sin(math.pi * min(1, max(0, (t - W_PAWN - .1) / 0.55))))
    pawn(o, T(0, 1.04, 0.05), 'baker', STAR, t, 0.62, arms=1.0, hop=hop)
    return o, cam((0.2, 2.4 + 0.5 * hop, 3.4), (0, 1.9 + 0.6 * hop, 0), (0.15, 2.4 + 0.5 * hop, 3.0), (0, 2.0 + 0.6 * hop, 0), k_(t, W_PAWN, W_DOM), fov=44, t=t), ROOM, {}
def s40(t):   # the domino fell over: the mailman domino tips forward, a row of dominos behind him topples
    o = []; hall(o, t, tables=False); f = ease((t - X('fell', W_DOM)) / 0.4)
    domino(o, T(0, 0, 0), 'mail', VSHOCK if f > 0.1 else STAR, t, 0.9, fall=f, arms=1.0)
    for k in range(5):
        fk = ease((t - X('fell', W_DOM) - 0.1 - 0.1 * (k + 1)) / 0.3)
        box(o, T(0, 0, -1.0 - 0.75 * k) @ T(0, 0, -0.12) @ RX(-fk * 0.9) @ T(0, 0.75, 0.12), 0.32, 0.75, 0.12, CARDK, 0.06, 0.6)
    return o, cam((2.4, 2.3, 3.4), (0, 1.3, -0.8), (2.2, 2.2, 3.0), (0, 1.1, -0.6), k_(t, W_DOM, N2), fov=50, t=t, shake=0.03 * pulse(t, X('over.', W_DOM), .3)), ROOM, {}
def s41(t):   # Noodle: "Bro. You peeked." (deadpan, Milo's trophy glints behind him)
    o = []; hall(o, t); trophy(o, T(0.9, 1.2, -0.6), 0.8, 0.4)
    return ncu(o, t, N2, X('peeked.', N2) + .5, ROOM, flat=True)
def s42(t):   # Zap. Now I'm stuck in the game too: Milo zaps, spins, lands on the table as a card
    o = []; hall(o, t, tables=False, pile_h=0.0); table(o, 0, 0.6, 1.6, 0.9, seed=8); tz = L21 + .05; u = eout((t - tz - .15) / .5)
    if t < tz + .15: milo(o, 0, -0.6, t, VSHOCK, dict(aL=-2.6, aR=-2.6), nood=None)
    else: cardp(o, T(0, 1.03 * u, -0.6 + 1.2 * u) @ RY(6.28 * (1 - u)), 'milo', VSHOCK if t < tz + .9 else CRY, t, 'club', royal='king', s=1.0 - 0.38 * u, arms=1.0, chain=True)
    zapfx(o, (0, 1.9, -0.3), t, tz, 1.6)
    return o, cam((0.3, 2.9, 4.6), (0, 1.8, 0.2), (0.25, 2.8, 4.0), (0, 1.75, 0.4), k_(t, L21, W_KING), fov=50, t=t, shake=0.06 * pulse(t, tz, .35)), ROOM, {'flash': .2 * pulse(t, tz, .14)}
def s43(t):   # the king of clubs: the Milo card with a crown, sad
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=8)
    cardp(o, T(0, 1.03, 0.1), 'milo', tk(t, W_KING, W_WITH - .1, SAD, CRY), t, 'club', royal='king', s=0.62, arms=0.2, chain=True)
    return o, cam((0.2, 2.45, 3.0), (0, 1.95, 0), (0.15, 2.4, 2.6), (0, 2.0, 0), k_(t, W_KING, W_WITH), fov=44, t=t), DIM, {'sat': 0.85}
def s44(t):   # with braids and a gold chain: tight on the card: braids, shades, chain glint
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=8)
    cardp(o, T(0, 1.03, 0.1), 'milo', SIDEEYE, t, 'club', royal='king', s=0.62, arms=0.2, chain=True)
    rayburst(o, (0.0, 1.95, 0.25), t, X('chain.', W_WITH) - .1, GOLD, 0.4, .3)
    return o, cam((0.35, 2.3, 1.75), (0, 2.12, 0.1), (0.3, 2.25, 1.45), (0, 2.1, 0.1), k_(t, W_WITH, L22), fov=44, t=t), DIM, {'sat': 0.9}
def s45(t):   # the bunny found me on the floor: the bunny hops across the hall floor between table legs
    o = []; hall(o, t); x = -2.0 + 2.0 * k_(t, L22, W_UNDER)
    bunny(o, T(x, 0.12 * abs(math.sin(t * 9)), 0.4) @ RY(math.pi / 2) @ S(1.5), t, HAM)
    table(o, 0.6, 0.0, 1.0, 0.7, seed=3)
    cardp(o, T(1.0, 0.0, 0.3) @ RX(-1.45), 'milo', SAD, t, 'club', royal='king', s=0.62, chain=True)
    return o, cam((0.6, 1.4, 5.6), (0.2, 0.8, 0), (0.5, 1.3, 5.0), (0.4, 0.7, 0), k_(t, L22, W_UNDER), fov=48, t=t), ROOM, {}
def s46(t):   # ...under the table, and called everybody: under the table, the bunny finds the Milo card, ears up
    o = []; hall(o, t, tables=False); table(o, 0, -0.2, 1.4, 1.0, seed=3)
    cardp(o, T(0.25, 0.04, 0.2) @ RX(-1.5), 'milo', WINCE, t, 'club', royal='king', s=0.62, chain=True)
    bunny(o, T(-0.45, 0, 0.3) @ RY(0.9) @ S(1.4), t, HAMSHOUT if t > X('called', L22) else HAM)
    return o, cam((0.1, 0.65, 2.6), (0, 0.4, 0), (0.05, 0.6, 2.2), (0, 0.4, 0), k_(t, W_UNDER, PAT), fov=50, t=t), DIM, {}
def s47(t):   # {patryk}: the bunny yells, low angle, the crowd runs in
    o = []; hall(o, t); bunny(o, T(0, 0, 0.6) @ S(1.8), t, HAMSHOUT)
    for i, (x, z) in enumerate(((-2.0, -2.0), (2.1, -2.3), (-1.0, -3.2), (1.1, -3.4))):
        gmini(o, x + 0.6 * math.sin(t * 8 + i) * 0.1, z + 0.8 * (t - PAT), 150 + i, t, face=SHOCK, **walk(t + i, 9, .5) if False else {})
    return o, cam((0.3, 0.45, 3.3), (0, 1.0, 0.4), (0.25, 0.5, 2.9), (0, 1.1, 0.4), k_(t, PAT, L24), fov=54, t=t, shake=0.04 * pulse(t % .6, 0.1, .2)), ROOM, {}
def s48(t):   # so now we play cards every night: the card people sit round a table and play, happy
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.8, 1.0, seed=10)
    cardp(o, T(-1.0, 1.03, -0.3), 'granny', GIRLLAUGH, t, 'heart', royal='queen', s=0.55, arms=0.5)
    pawn(o, T(1.0, 1.03, -0.35), 'baker', GRIN, t, 0.55, arms=0.5)
    cardp(o, T(0, 1.03, -0.55), 'lou', GRIN, t, 'club', joker=True, s=0.55, arms=0.5)
    cardp(o, T(0.9, 1.03, 0.4) @ RY(math.pi - 0.9), 'milo', HAPPY, t, 'club', royal='king', s=0.55, chain=True)
    for k in range(4): pcard(o, T(-0.3 + 0.2 * k, 1.05, 0.0) @ RX(-math.pi / 2) @ RZ(0.3 * k), 1.0, SUITS[k])
    return o, cam((0.3, 2.9, 3.8), (0, 1.6, -0.1), (0.25, 2.8, 3.3), (0, 1.6, -0.1), k_(t, L24, W_EVEN), fov=46, t=t), ROOM, {}
def s49(t):   # even the potato sings: Papa Frita on the prize stage, mouth open
    o = []; hall(o, t); potato(o, T(0, 1.05, -7.4), t, 1.0)
    for i, (x, z) in enumerate(((-1.6, -5.4), (1.6, -5.5))): gmini(o, x, z, 160 + i, t, face=STAR, yaw=math.pi)
    return o, cam((0.3, 2.8, -1.4), (0, 2.4, -7.4), (0.25, 2.75, -2.0), (0, 2.4, -7.4), k_(t, W_EVEN, PAPA), fov=48, t=t), ROOM, {}
def s50(t):   # {papa_fritas}: party: card people dance on the table, Dan's arcade blinks, confetti
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.8, 1.0, seed=10); j = 0.12 * abs(math.sin(t * 9))
    cardp(o, T(-1.1, 1.03, 0), 'granny', STAR, t, 'heart', royal='queen', s=0.55, arms=1.0, hop=j)
    pawn(o, T(-0.35, 1.03, 0.1), 'baker', GIRLLAUGH, t, 0.55, arms=1.0, hop=0.12 * abs(math.sin(t * 9 + 1)))
    domino(o, T(0.4, 1.03, 0.0) @ T(0, 0.12 * abs(math.sin(t * 9 + 2)), 0), 'mail', GRIN, t, 0.5, arms=1.0)
    cardp(o, T(1.15, 1.03, 0.1), 'milo', STAR, t, 'club', royal='king', s=0.55, arms=1.0, chain=True, hop=0.12 * abs(math.sin(t * 9 + 3)))
    potato(o, T(-2.6, 0, -2.0) @ S(0.8), t, 1.0); arcade(o, T(2.6, 0, -2.2) @ RY(-0.4), t, 0.45)
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.6, 5.0), (0, 1.9, 0), (-0.8, 2.6, 4.4), (0, 1.9, 0), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), ROOM, {}
def s51(t):   # wide party from above: everybody dances among the tables
    o = []; hall(o, t); potato(o, T(0, 1.05, -7.4), t, 1.0)
    for i, (x, z) in enumerate(grid(7, 3, 1.5, 1.4, z0=1.5, seed=22)): gmini(o, x, z, 170 + i, t, face=[STAR, GRIN, GIRLLAUGH][i % 3], arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i)))
    for i, (x, z) in enumerate(((-4.9, -4.4), (-4.2, -4.4), (-5.5, 0.4), (4.8, 0.2), (5.5, 0.2))): stuckmini(o, x, z, i, t, y=1.03 + 0.15 * abs(math.sin(t * 9 + i)), face=STAR)
    confetti(o, (0, 6.0, -1), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0, 8.0, 10.0), (0, 1.4, -1.5), (0, 6.5, 9.0), (0, 1.6, -1.5), k_(t, PAPA + 1.5, L26), fov=52, t=t), ROOM, {}
def s52(t):   # Noodle holds my trophy now: Noodle on the table hugging the giant trophy, smug; the Milo card next to him
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.4, 0.8, seed=11)
    trophy(o, T(0.35, 1.03, 0.0), 0.75, 0.35); noodle(o, T(-0.15, 1.03, 0.25) @ S(0.75), {'face': GRIN if False else HAM, 'arms': 1.0}, t=t)
    cardp(o, T(-0.85, 1.03, 0.0) @ RY(0.3), 'milo', SAD, t, 'club', royal='king', s=0.5, chain=True)
    return o, cam((0.2, 2.0, 3.0), (0, 1.5, 0), (0.15, 1.95, 2.6), (0, 1.5, 0), k_(t, L26, W_HE26), fov=44, t=t), ROOM, {}
def s53(t):   # he never cheats: Noodle close, innocent, a card slides out from under him
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.4, 0.8, seed=11); trophy(o, T(0.55, 1.03, -0.2), 0.75, 0.35)
    noodle(o, T(0, 1.03, 0.2) @ S(0.75), {'face': HAM, 'arms': 0.2}, t=t)
    pcard(o, T(0.15 + 0.25 * k_(t, W_HE26 + .3, W_HE26 + .8), 1.06, 0.45) @ RX(-math.pi / 2), 1.0, 'heart')
    return o, cam((0.1, 1.9, 1.9), (0, 1.55, 0.2), (0.08, 1.85, 1.6), (0, 1.55, 0.2), k_(t, W_HE26, L27), fov=44, t=t), ROOM, {}
def s54(t):   # and I will never cheat again. because...: the Milo card hides his eyes with his tiny hands
    o = []; hall(o, t, tables=False); table(o, 0, 0, 1.6, 0.9, seed=8)
    cardp(o, T(0, 1.03, 0.1), 'milo', WINCE, t, 'club', royal='king', s=0.62, arms=1.2, chain=True)
    return o, cam((0.2, 2.4, 3.0), (0, 1.95, 0), (0.15, 2.4, 2.6), (0, 2.0, 0), k_(t, L27, W_BEC), fov=44, t=t), ROOM, {}
def s55(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))
TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_STUCK - .1, s02), (L2 - .08, s03), (W_AND2 - .08, s04), (L3 - .1, s05), (W_NOW3 - .08, s06), (L4 - .08, s07), (W_NOW4 - .08, s08),
        (L5 - .08, s09), (W_NOW5 - .1, s10), (L6 - .08, s11), (W_NOW6 - .08, s12), (W_STILL - .08, s13), (HU - .08, s14), (HU + 1.3, s15), (L8 - .1, s16),
        (W_PL8 - .08, s17), (L9 - .08, s18), (W_PRIZE - .08, s19), (L10 - .08, s20), (W_HE10 - .08, s21), (L11 - .1, s22), (W_NOBODY - .08, s23), (N1 - .1, s24),
        (W_SLV - .1, s25), (L13 - .1, s26), (W_AND13 - .08, s27), (L14 - .08, s28), (W_KINGS - .08, s29), (L15 - .08, s30), (W_BUR - .08, s31), (W_DOG - .1, s32),
        (L16 - .08, s33), (W_NOW16 - .08, s34), (HEL - .1, s35), (L18 - .1, s36), (W_WHOLE18 - .08, s37), (L19 - .08, s38), (W_PAWN - .08, s39), (W_DOM - .08, s40),
        (N2 - .1, s41), (L21 - .08, s42), (W_KING - .08, s43), (W_WITH - .08, s44), (L22 - .1, s45), (W_UNDER - .08, s46), (PAT - .08, s47), (L24 - .1, s48),
        (W_EVEN - .08, s49), (PAPA - .08, s50), (PAPA + 1.5, s51), (L26 - .1, s52), (W_HE26 - .08, s53), (L27 - .08, s54), (W_BEC - .1, s55)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['CHEAT ONCE', 'GET STUCK']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['cheat,'], ['game.'], ['forever.'], ['hearts.'], ['pawn.'], ['domino.'], ['machine.'], ['skill.'], ['trophy.'], ['Lou.'], ['sleeves.'],
               ['thousand'], ['dice.'], ['dog.'], ['Zap!'], ['joker.'], ['trophy!'], ['peeked.'], ['Zap.'], ['clubs.'], ['braids'], ['sings.'], ['again.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 33
