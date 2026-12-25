"""Episode 31 (Christmas Day, the town square under the giant tree): in this town, if you say thank you, all your presents go to that person.
ep022/ep030 model: frame 1 = Milo big face + the town hugging their presents + HOOK; FIRST_HIT 0.3 s: the kid behind Milo says thank you
and his whole stack of presents flies to the old lady who gave him one. Nobody says thank you (Grandma just nods, the baker says whatever,
the mailman wiggles his eyebrows, Dan just dribbles {huss}). Milo the player has manners: Noodle "Bro. Do not." Grandma gives him a golden
scooter, he says thank you: scooter, puppy, pizza fly to Grandma. Smooth idea: he gives everybody a tiny rock, everybody says thank you,
all their presents fly to Milo: bikes, puppies, a piano, a hot tub, a helicopter ({helly}). The town has only rocks; Milo alone on his
present mountain; Grandma climbs up and hugs him, he says thank you and means it: the mountain flies to Grandma, she thanks the whole
town at once, everything flies back; bunny ({patryk}), Papa Frita ({papa_fritas}). Backfire: presents fly around all day, a piano lands on
Milo; Noodle: "Bro. Thank the piano." So nobody says thank you anymore, because... -> line 1. No villain, no mayor; Grandma saves the day."""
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

# ======================= episode 31
PURSE = C('#E0457B'); STEEL = C('#C9CED8'); CARROT = C('#FF8A1E'); ROCK = C('#8E8E96'); PINE = C('#2F9E57'); PIANO = C('#15151B')
WATER = C('#5FC8FF'); CHEESE = C('#FFC94A'); PEP = C('#C8322B'); CRUST = C('#D99A4E'); HELI = C('#E23B3B')
FIRST_HIT = 0.3
CHARS['kidp'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#4A2E1A'), hairstyle='short', face=GRIN)

# ---------- word times
L1 = X('In'); W_PRES1 = X('presents'); L2 = X('One', W_PRES1); W_POOF2 = X('poof,'); W_GONE2 = X('gone.')
L3 = X('So'); W_GR3 = X('Grandma', L3); L4 = X('The', W_GR3); W_WHAT = X('whatever.'); L5 = X('The', W_WHAT); L6 = X('And', L5)
HU = X('Huss!'); L8 = X('But', HU); W_THANK8 = X('Thank', L8); N1 = X('Bro.', W_THANK8); L10 = X('Grandma', N1); W_SCOOT = X('scooter.', L10)
W_I10 = X('I', L10); W_POOF10 = X('Poof.', L10); L11 = X('My', W_POOF10); W_PUP = X('puppy,', L11); W_PIZ = X('pizza...', L11); W_ALL11 = X('all', W_PIZ)
L12 = X('Now', W_ALL11); L13 = X('Then', L12); W_SMOOTH = X('smooth', L13); L14 = X('I', W_SMOOTH + .3); W_TINY = X('tiny', L14); L15 = X('And', W_TINY)
W_GR15 = X('Grandma,', L15); W_EVEN15 = X('even', L15); L16 = X('Poof.', W_EVEN15); W_PRES16 = X('presents', L16); W_BIKES = X('Bikes,')
W_PUPS = X('puppies,', W_BIKES); W_PIANO = X('piano,'); W_HOT = X('hot'); W_HELI = X('helicopter.'); HEL = X('What'); L19 = X('Now', HEL)
W_GR19 = X('Grandma', L19); L20 = X('I', W_GR19); W_ALL20 = X('All', L20); L21 = X('Then', W_ALL20); W_UP = X('up...', L21); W_AND21 = X('and', W_UP)
L22 = X('And', W_AND21 + .2); W_THANK22 = X('Thank', L22); W_AND22 = X('And', W_THANK22); L23 = X('Poof.', W_AND22); W_FLEW23 = X('flew', L23)
L24 = X('And', W_FLEW23); W_ONCE = X('once.', L24); W_EVERY24 = X('Everything', L24); L25 = X('The', W_EVERY24); PAT = X('Patryk!')
L27 = X('Now', PAT); W_EVEN27 = X('Even', L27); PAPA = X('Papa'); L29 = X('Presents', PAPA); W_I29 = X('I', L29); W_HIT = X('hit', L29)
N3 = X('Bro.', W_HIT); L31 = X('So', N3); W_BEC = X('Because...', L31)

def tk(t, a, b, f0=HAPPY, f1=GIRLLAUGH): return f1 if talking(t, a, b) else f0

# ---------- props
def scooter(o, M, s=1.0):
    box(o, M @ T(0, 0.14 * s, 0), 0.16 * s, 0.035 * s, 0.5 * s, GOLD, 0.03, 0.95)
    for q in (-1, 1): cyl(o, M @ T(0, 0.09 * s, q * 0.48 * s) @ RZ(math.pi / 2) @ S(0.09 * s, 0.05 * s, 0.09 * s), INK, 0.6)
    seg(o, (0, 0, 0), (0, 0.001, 0), 0.001, GOLD) if False else None
    P = M @ T(0, 0.55 * s, 0.46 * s); box(o, P, 0.03 * s, 0.42 * s, 0.03 * s, GOLD, 0.02, 0.95)
    box(o, P @ T(0, 0.42 * s, 0), 0.28 * s, 0.03 * s, 0.03 * s, GOLD, 0.02, 0.95)
    for q in (-1, 1): box(o, P @ T(q * 0.28 * s, 0.42 * s, 0), 0.05 * s, 0.04 * s, 0.04 * s, RED, 0.03, 0.4)
    for q in (-1, 1): sph(o, P @ T(q * 0.08 * s, 0.5 * s, 0.03) @ S(0.08 * s, 0.05 * s, 0.05 * s), RED, 0.5)
def pizza(o, M, s=1.0):
    cyl(o, M @ S(0.42 * s, 0.03 * s, 0.42 * s), CRUST, 0.4); cyl(o, M @ T(0, 0.02 * s, 0) @ S(0.37 * s, 0.025 * s, 0.37 * s), CHEESE, 0.5)
    for k in range(6): cyl(o, M @ T(0.22 * s * math.cos(k * 1.05), 0.05 * s, 0.22 * s * math.sin(k * 1.05)) @ S(0.06 * s, 0.01 * s, 0.06 * s), PEP, 0.6)
def rock(o, M, s=1.0, bow=True):
    sph(o, M @ T(0, 0.08 * s, 0) @ S(0.13 * s, 0.09 * s, 0.11 * s), ROCK, 0.25)
    if bow:
        for q in (-1, 1): sph(o, M @ T(q * 0.05 * s, 0.19 * s, 0) @ S(0.05 * s, 0.03 * s, 0.03 * s), RED, 0.6)
        box(o, M @ T(0, 0.17 * s, 0), 0.02 * s, 0.02 * s, 0.02 * s, RED, 0.01, 0.6)
def piano(o, M, s=1.0, lid=0.4):
    box(o, M @ T(0, 0.75 * s, 0), 0.7 * s, 0.22 * s, 0.75 * s, PIANO, 0.05, 0.95)
    box(o, M @ T(0, 0.98 * s, -0.7 * s) @ RX(lid) @ T(0, 0, 0.7 * s), 0.7 * s, 0.02 * s, 0.75 * s, PIANO, 0.02, 0.95)
    box(o, M @ T(0, 0.88 * s, 0.8 * s), 0.68 * s, 0.03 * s, 0.1 * s, SNOW, 0.01, 0.6)
    for k in range(9): box(o, M @ T(-0.6 * s + 0.15 * s * k, 0.93 * s, 0.76 * s), 0.035 * s, 0.02 * s, 0.06 * s, INK, 0.005, 0.6)
    for q in (-1, 1): box(o, M @ T(q * 0.6 * s, 0.27 * s, 0.6 * s), 0.05 * s, 0.27 * s, 0.05 * s, PIANO, 0.02, 0.9)
    box(o, M @ T(0, 0.27 * s, -0.6 * s), 0.05 * s, 0.27 * s, 0.05 * s, PIANO, 0.02, 0.9)
def hottub(o, M, t, s=1.0):
    cyl(o, M @ T(0, 0.35 * s, 0) @ S(0.8 * s, 0.35 * s, 0.8 * s), WOOD, 0.3)
    cyl(o, M @ T(0, 0.71 * s, 0) @ S(0.7 * s, 0.02 * s, 0.7 * s), WATER, 0.95, 0.15)
    for k in range(6): sph(o, M @ T(0.4 * s * math.cos(k + t * 2), 0.72 * s + 0.05 * abs(math.sin(t * 6 + k)), 0.4 * s * math.sin(k + t * 2)) @ S(0.06 * s), SNOW, 0.8, 0.2, shadow=False)
def bike(o, M, s=1.0, col=None):
    col = col or BLUE
    for q in (-1, 1): tor(o, M @ T(0, 0.33 * s, q * 0.45 * s) @ RZ(math.pi / 2) @ S(0.3 * s, 0.3 * s, 0.3 * s), INK, 0.5)
    seg(o, (0, 0, 0), (0, 0, 0.001), 0.001, col) if False else None
    for a, b in (((0, 0.33, -0.45), (0, 0.75, 0.05)), ((0, 0.75, 0.05), (0, 0.33, 0.45)), ((0, 0.33, -0.45), (0, 0.4, 0.1)), ((0, 0.75, 0.05), (0, 0.75, 0.4)), ((0, 0.75, 0.4), (0, 0.33, 0.45))):
        pa = tuple((M @ np.array([a[0] * s, a[1] * s, a[2] * s, 1.0]))[:3]); pb = tuple((M @ np.array([b[0] * s, b[1] * s, b[2] * s, 1.0]))[:3])
        seg(o, pa, pb, 0.03 * s, col, 0.7)
    box(o, M @ T(0, 0.85 * s, 0.42 * s), 0.25 * s, 0.03 * s, 0.03 * s, INK, 0.02, 0.5); box(o, M @ T(0, 0.82 * s, -0.12 * s), 0.08 * s, 0.03 * s, 0.13 * s, INK, 0.02, 0.5)
def heli(o, M, t, s=1.0, spin=1.0):
    sph(o, M @ T(0, 0.8 * s, 0) @ S(0.75 * s, 0.6 * s, 1.0 * s), HELI, 0.7)
    sph(o, M @ T(0, 0.9 * s, 0.55 * s) @ S(0.55 * s, 0.4 * s, 0.5 * s), C('#9FD8FF'), 0.95, 0.2)
    box(o, M @ T(0, 0.95 * s, -1.6 * s), 0.12 * s, 0.12 * s, 0.9 * s, HELI, 0.06, 0.7); box(o, M @ T(0.12 * s, 1.15 * s, -2.4 * s), 0.02 * s, 0.3 * s, 0.1 * s, SNOW, 0.02, 0.5)
    for q in (-1, 1): box(o, M @ T(q * 0.5 * s, 0.08 * s, 0), 0.03 * s, 0.03 * s, 0.9 * s, INK, 0.02, 0.6); box(o, M @ T(q * 0.5 * s, 0.2 * s, 0), 0.025 * s, 0.12 * s, 0.025 * s, INK, 0.02, 0.6)
    cyl(o, M @ T(0, 1.45 * s, 0) @ S(0.06 * s, 0.1 * s, 0.06 * s), INK, 0.6)
    for k in range(2): box(o, M @ T(0, 1.56 * s, 0) @ RY(t * 25 * spin + k * math.pi / 2), 2.0 * s, 0.015 * s, 0.09 * s, C('#2A2A32'), 0.02, 0.6, shadow=False)
def bigtree(o, x=0.0, z=-12.0, s=2.6):
    pine_tree(o, x, z, s, snow=False)
    for i in range(30):
        h = 0.9 + (i / 30) * 2.4; r = (1.2 - 0.32 * (h - 0.9) / 0.8) * s * 0.85; a = i * 2.4
        sph(o, T(x + math.sin(a) * r, h * s, z + math.cos(a) * r) @ S(0.13 * s / 2.6 * 2.2), [RED, YEL, BLUE, C('#FF6FD8')][i % 4], 0.8, 1.2, shadow=False)
    sph(o, T(x, 3.75 * s, z) @ S(0.3 * s / 2.6 * 2.0), GOLD, 0.9, 2.0, shadow=False)
    for k in range(8): present(o, T(x + math.sin(k * 0.8) * 2.4, 0, z + 1.5 + math.cos(k * 0.8) * 1.0) @ RY(k), 0.32, PCOL[k % 6])
def square(o, tree=True):
    bright_town(o, winter=True); snowpiles(o)
    if tree: bigtree(o)
def mountain(o, p, h=4.0, r0=2.6, seed=1, n=6):
    x, y0, z = p; r = random.Random(seed)
    for j in range(n):
        f = j / n; R = r0 * (1 - f * 0.85); y = y0 + h * f; m = max(3, int(R * 4))
        for i in range(m):
            a = i * 2 * math.pi / m + j * 0.4; s = r.uniform(0.28, 0.42)
            present(o, T(x + math.cos(a) * R, y, z + math.sin(a) * R * 0.8) @ RY(a), s, PCOL[(i + j) % 6])
        box(o, T(x, y + h / n * 0.45, z), R * 0.92, h / n * 0.5, R * 0.75, PCOL[j % 6], 0.1, 0.4)
def granny(o, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}
    Hd = person(o, 'granny', 'granny', M, P, t); sweater(o, M); return Hd, M, P
def baker(o, x, z, t, face=GRIN, pose=None, yaw=0.0):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'baker', 'baker', M, P, t); chefhat(o, Hd); return Hd
def mailman(o, x, z, t, face=GRIN, pose=None, yaw=0.0):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'mail', 'mail', M, P, t); mailcap(o, Hd); return Hd
def brows(o, Hd, t, k=1.0):
    for q in (-1, 1): box(o, Hd @ T(q * 0.13, 0.18 + 0.06 * k * max(0, math.sin(t * 14)), 0.345) @ RZ(q * 0.15), 0.08, 0.02, 0.01, INK, 0.01, 0.3, shadow=False)
def held(o, root, who, P, what, off=(0, 0, 0)):
    """draw `what(o, M)` between both hands (arms forward)"""
    a = np.array(hand_pt(root, who, P, -1)); b = np.array(hand_pt(root, who, P, 1)); p = (a + b) / 2 + np.array(off)
    what(o, T(*p)); return tuple(p)
FWD = dict(aL=-1.2, aR=-1.2, eL=0.5, eR=0.5, sL=-0.15, sR=-0.15)
def stack(o, M, n=3, s=0.24, k0=0):
    for k in range(n): present(o, M @ T(0.03 * math.sin(k * 2), 2 * s * k * 1.02, 0) @ RY(0.4 * k), s * (1 - 0.08 * k), PCOL[(k + k0) % 6])
def heart(o, p, s=0.2, col=None):
    col = col or C('#FF4F7A')
    for q in (-1, 1): sph(o, T(p[0] + q * 0.1 * s / 0.2, p[1] + 0.05 * s / 0.2, p[2]) @ S(s * 0.6), col, 0.6, 0.6, shadow=False)
    box(o, T(p[0], p[1] - 0.08 * s / 0.2, p[2]) @ RZ(math.pi / 4), s * 0.55, s * 0.55, s * 0.4, col, s * 0.2, 0.6, 0.6, shadow=False)

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.2, seed=3)
KID = (-1.0, -1.0); GIVER = (-2.5, -2.4)
def s01(t):   # FRAME 1: Milo's big face; the square crowd hugging presents; the kid behind him says thank you -> stack flies to the old lady
    o = []; square(o); folks(o, P1S[4:], t, [SIDEEYE, GRIN, SHOCK, HAPPY], gift=True)
    k = k_(t, FIRST_HIT, FIRST_HIT + 0.4)
    guy(o, 'kidb', *KID, t, (GIRLLAUGH if talking(t, -0.2, FIRST_HIT) else HAPPY) if t < FIRST_HIT else CRY, dict(aL=-1.0, aR=-1.0, eL=0.5, eR=0.5) if k < 1 else dict(aL=-0.4, aR=-0.4), yaw=0.3)
    for j in range(3):
        kk = k_(t, FIRST_HIT + 0.05 * j, FIRST_HIT + 0.05 * j + 0.4)
        gp = arcp((KID[0] + 0.25, 1.0 + 0.45 * j, KID[1] + 0.55), (GIVER[0], 1.4 + 0.45 * j, GIVER[1] + 0.6), kk, 1.0)
        present(o, T(*gp) @ RY(t * 4 * (0 < kk < 1)), 0.22, PCOL[j + 1])
    gmini(o, *GIVER, 9, t, face=SHOCK if k < 1 else GIRLLAUGH, yaw=0.5, arms=0.0, g=0.95)
    poof(o, (KID[0] + 0.25, 1.3, KID[1] + 0.5), t, FIRST_HIT, 1.0)
    milo(o, 0.4, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.4, 3.0, 5.9), (0.15, 2.5, 0), (0.35, 2.85, 5.1), (0.15, 2.45, 0), k_(t, -0.2, 1.0), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .15 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...all your presents go to that person: close on the old lady, arms full, cackling; the kid cries
    o = []; square(o); gmini(o, 0, 0, 9, t, face=GIRLLAUGH, yaw=0.0, g=1.0)
    stack(o, T(0.85, 0.0, 0.35), 5, 0.24, 1)
    guy(o, 'kidb', 1.5, -0.4, t, CRY, dict(aL=-0.3, aR=-0.3), yaw=-0.5)
    return o, cam((0.6, 2.2, 4.2), (0.4, 1.7, 0), (0.55, 2.1, 3.6), (0.4, 1.7, 0), k_(t, W_PRES1, L2), fov=48, t=t), DAY, {}
def s03(t):   # one thank you...: a kid opens his mouth to thank, holding his present
    o = []; square(o); guy(o, 'kidp', 0, 0, t, tk(t, L2 + .15, W_POOF2 - .2, HAPPY), dict(FWD)); present(o, T(0, 1.05, 0.62), 0.24, BLUE)
    gmini(o, -1.3, -0.8, 12, t, face=GRIN, yaw=0.5)
    return o, cam((0.5, 2.1, 3.6), (0, 1.8, 0), (0.4, 2.0, 3.0), (0, 1.8, 0), k_(t, L2, W_POOF2), fov=46, t=t), DAY, {}
def s04(t):   # ...and poof, it's all gone: the present zips away, the kid is left with empty arms
    o = []; square(o); tp = W_POOF2 + .05; k = k_(t, tp, tp + .35)
    guy(o, 'kidp', 0, 0, t, VSHOCK if t < W_GONE2 else CRY, dict(FWD)); 
    if k < 1: present(o, T(*arcp((0, 1.05, 0.62), (-2.5, 2.4, -1.5), k, 0.8)) @ RY(t * 6), 0.24, BLUE)
    poof(o, (0, 1.3, 0.6), t, tp, 0.9)
    return o, cam((0.5, 2.1, 3.4), (0, 1.7, 0), (0.45, 2.05, 3.0), (0, 1.7, 0), k_(t, W_POOF2, L3), fov=46, t=t, shake=0.04 * pulse(t, tp, .25)), GLOOM if t > W_GONE2 else DAY, {'flash': .12 * pulse(t, tp, .1)}
def s05(t):   # so on Christmas, nobody says thank you: overhead, everybody opens presents with zipped lips
    o = []; square(o); sp = grid(6, 4, 1.8, 1.8, z0=0.5, seed=11)
    for i, (x, z) in enumerate(sp): gmini(o, x, z, i, t, face=[SIDEEYE, NEUTRAL, DETER, SIDEEYE][i % 4], gift=True, yaw=0.3 * math.sin(i * 1.7 + t))
    return o, cam((0, 9.5, 8.5), (0, 0.8, -3.0), (0, 8.5, 7.6), (0, 0.8, -3.0), k_(t, L3 - .2, W_GR3), fov=52, t=t), DAY, {}
def s06(t):   # Grandma just nods: a kid hands her a present, she nods stiffly, lips shut
    o = []; square(o); nd = 0.25 * pulse(t, W_GR3 + .35, .35) + 0.25 * pulse(t, W_GR3 + .7, .35)
    Hd, M, P = granny(o, -0.4, 0, t, NEUTRAL, dict(FWD, nod=nd), yaw=0.35); present(o, T(-0.2, 1.05, 0.55), 0.25, RED)
    guy(o, 'kidg', 0.9, 0.4, t, GRIN, dict(aR=-1.0), yaw=-0.9)
    return o, cam((0.5, 2.1, 3.9), (-0.2, 1.8, 0), (0.45, 2.05, 3.3), (-0.2, 1.85, 0), k_(t, W_GR3, L4), fov=46, t=t), DAY, {}
def s07(t):   # the baker says, whatever: shrug, eye roll, holding a cake-shaped present
    o = []; square(o); sh = k_(t, W_WHAT - .1, W_WHAT + .2)
    Hd = baker(o, 0, 0, t, SIDEEYE if t > W_WHAT - .1 else ANGRY, dict(aL=-0.6 - 0.6 * sh, aR=-0.6 - 0.6 * sh, eL=1.4 * sh, eR=1.4 * sh, sL=0.5 * sh, sR=0.5 * sh, tilt=0.15 * sh))
    present(o, T(-1.2, 0, 0.5), 0.35, C('#B45CFF'))
    return o, cam((0.4, 2.6, 4.4), (0, 2.3, 0), (0.35, 2.55, 3.8), (0, 2.35, 0), k_(t, L4, L5), fov=48, t=t), DAY, {}
def s08(t):   # the mailman wiggles his eyebrows
    o = []; square(o); Hd = mailman(o, 0, 0, t, GRIN if math.sin(t * 7) > 0 else SIDEEYE, dict(FWD, tilt=0.08 * math.sin(t * 7))); brows(o, Hd, t, 1.0)
    present(o, T(0, 1.05, 0.6), 0.24, C('#35B862'))
    return o, cam((0.2, 2.3, 3.0), (0, 2.2, 0), (0.15, 2.3, 2.5), (0, 2.25, 0), k_(t, L5, L6), fov=44, t=t), DAY, {}
def s09(t):   # and Dan just dribbles
    o = []; square(o); per = 0.5; x = -0.8 + 0.6 * (t - L6)
    guy(o, 'dan', x, 0, t, VSHOCK, {**walk(t, 7, .3), 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'lean': 0.1}, yaw=0.5)
    ballp(o, (x + 0.9, drib(t, per, 1.0), 0.5)); present(o, T(x - 0.9, 0, -0.5), 0.3, RED)
    return o, cam((x + 0.8, 2.2, 5.4), (x + 0.4, 1.7, 0), (x + 0.6, 2.2, 4.7), (x + 0.4, 1.75, 0), k_(t, L6, HU), fov=50, t=t, shake=0.03 * pulse(t % per, 0.0, .15)), DAY, {}
def s10(t):   # huss: low angle Dan, crowd bounces holding presents
    o = []; square(o); per = 0.45
    guy(o, 'dan', 0, 0, t, VSHOCK if (t / per) % 2 < 1 else STAR, {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.9, drib(t, per), 0.5))
    folks(o, grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9), t, [STAR, GRIN], seed=9, gift=True, jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 5.2), (0.2, 1.9, 0), (0.6, 0.8, 4.6), (0.2, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s11(t):   # huss from above: Grandma, baker, mailman bounce too
    o = []; square(o); per = 0.45; j = 0.15 * abs(math.sin(t * math.pi / per))
    granny(o, -1.6, -0.5, t, STAR, dict(bounce=j), yaw=0.3); baker(o, 0, -1.0, t, STAR, dict(bounce=j)); mailman(o, 1.6, -0.5, t, STAR, dict(bounce=j, aL=-2.5, aR=-2.5), yaw=-0.3)
    guy(o, 'dan', 0.0, 1.0, t, STAR, {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': j}); ballp(o, (0.9, drib(t, per), 1.5))
    return o, cam((0, 4.5, 7.6), (0, 1.6, -0.4), (0, 4.0, 6.8), (0, 1.6, -0.4), k_(t, HU + 1.3, L8), fov=52, t=t), DAY, {}
def s12(t):   # but players have manners: Milo struts down the square, bows to everybody (moving, no pause)
    o = []; square(o); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    folks(o, [(-1.9, z - 2.5), (1.9, z - 3.2)], t, [SIDEEYE], seed=30, gift=True)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_THANK8), fov=50, t=t), DAY, {}
def s13(t):   # thank you is my thing: close, finger guns, gold rays
    o = []; square(o)
    P = dict(aR=-1.6, eR=0.3, sR=0.2, aL=-1.6, eL=0.3, sL=0.2, lean=-0.05)
    milo(o, 0, 0, t, GRIN if talking(t, W_THANK8, N1 - .1) else SMUG, P, nood=HAM)
    rayburst(o, (0.0, 2.3, 0.8), t, X('thing.', W_THANK8), GOLD, 0.9, .3)
    return o, cam((0.2, 2.5, 4.4), (0, 2.25, 0), (0.15, 2.5, 3.8), (0, 2.3, 0), k_(t, W_THANK8, N1), fov=46, t=t), DAY, {}
def s14(t):   # Noodle: "Bro. Do not." close on Milo's shoulder
    o = []; square(o); nood(o, T(0, 1.8, 0), t, SIDEEYE, 0.4, talk=(N1, X('not.', N1) + .4))
    return o, cam((0.1, 2.3, 2.3), (0, 2.12, 0), (0.05, 2.25, 1.9), (0, 2.12, 0), k_(t, N1 - .1, L10), fov=44, t=t), DAY, {}
GR = (-0.9, 0.0); MI = (0.9, 0.3)
def s15(t):   # Grandma gave me a golden scooter: she rolls it over to Milo, sparkle
    o = []; square(o); Hd, M, P = granny(o, *GR, t, STAR, dict(aR=-1.0, eR=0.2), yaw=0.6)
    k = k_(t, L10, W_SCOOT); scooter(o, T(GR[0] + 0.5 + 0.9 * k, 0, GR[1] + 0.6) @ RY(1.57), 1.0)
    milo(o, *MI, t, SHOCK if t < W_SCOOT else STAR, dict(), nood=HAM, yaw=-0.6)
    rayburst(o, (0.5, 0.8, 0.8), t, W_SCOOT, GOLD, 1.0, .35)
    return o, cam((0.3, 2.2, 5.2), (0, 1.4, 0), (0.25, 2.1, 4.5), (0, 1.4, 0), k_(t, L10, W_I10), fov=48, t=t), DAY, {}
def s16(t):   # I said thank you: close Milo, polite bow, hand on chest
    o = []; square(o); scooter(o, T(0.6, 0, 0.8) @ RY(1.57), 1.0)
    milo(o, 0, 0, t, tk(t, W_I10, W_POOF10 - .1, SMUG, GRIN), dict(aR=-1.3, eR=1.6, sR=-0.3, lean=0.15 * k_(t, W_I10 + .2, W_POOF10)), nood=SHOCK if False else HAM)
    return o, cam((0.3, 2.4, 3.9), (0, 2.15, 0), (0.25, 2.35, 3.4), (0, 2.15, 0), k_(t, W_I10, W_POOF10), fov=46, t=t), DAY, {}
def s17(t):   # POOF: the scooter vanishes from Milo and zips to Grandma
    o = []; square(o); tp = W_POOF10 + .05; k = k_(t, tp, tp + .4)
    scooter(o, T(*arcp((MI[0] - 0.3, 0, MI[1] + 0.6), (GR[0] - 0.3, 0, GR[1] + 0.6), k, 1.5)) @ RY(1.57 + 6 * k), 1.0)
    milo(o, *MI, t, VSHOCK, dict(aL=-0.8, aR=-0.8), nood=HAMSHOUT, yaw=-0.6); granny(o, *GR, t, SHOCK if k < 1 else GIRLLAUGH, dict(), yaw=0.6)
    poof(o, (MI[0] - 0.3, 0.6, MI[1] + 0.6), t, tp, 1.0)
    return o, cam((0.3, 2.4, 5.6), (0, 1.5, 0), (0.25, 2.35, 5.2), (0, 1.5, 0), k_(t, W_POOF10, L11), fov=48, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .15 * pulse(t, tp, .12)}
def s18(t):   # my scooter, my puppy, my pizza: Milo's other presents fly away one by one (on the words)
    o = []; square(o); milo(o, 1.2, 0.4, t, CRY if t > W_PIZ else VSHOCK, dict(aL=-1.0, aR=-1.0), nood=HAMFLAT, yaw=-0.4)
    for j, (w, fn) in enumerate(((X('scooter,', L11), lambda o, M: scooter(o, M @ RY(1.57), 0.9)), (W_PUP, lambda o, M: dog(o, M, t, C('#C98A4A'), SHOCK)), (W_PIZ, lambda o, M: pizza(o, M @ T(0, 0.3, 0) @ RX(1.2), 1.0)))):
        k = k_(t, w, w + .5)
        if k < 1: fn(o, T(*arcp((0.6 - 0.1 * j, 0.3 + 0.2 * j, 1.0), (-4.5, 1.5, -1.5), k, 1.2)) @ RY(4 * k))
        poof(o, (0.6 - 0.1 * j, 0.6 + 0.2 * j, 1.0), t, w, 0.7)
    return o, cam((-0.3, 2.3, 5.0), (0.4, 1.5, 0), (-0.25, 2.2, 4.4), (0.4, 1.5, 0), k_(t, L11, W_ALL11), fov=50, t=t), DAY, {}
def s19(t):   # ...all flew to Grandma: Grandma juggling scooter + puppy + pizza, STAR face
    o = []; square(o); Hd, M, P = granny(o, 0, 0, t, STAR, dict(aL=-1.6, aR=-1.6, eL=0.4, eR=0.4))
    k = k_(t, W_ALL11, W_ALL11 + .4)
    scooter(o, T(*arcp((3, 3, 0), (-0.8, 0, 0.6), k, 1.0)) @ RY(1.57), 0.9); dog(o, T(*arcp((3, 3, 0), (0.8, 0, 0.6), k, 1.0)), t, C('#C98A4A'), GRIN)
    pizza(o, T(*arcp((3, 3, 0), (0, 1.35, 0.55), k, 1.0)) @ RX(1.3), 0.9)
    return o, cam((0.3, 2.0, 4.6), (0, 1.5, 0), (0.25, 2.0, 4.0), (0, 1.5, 0), k_(t, W_ALL11, L12), fov=48, t=t), DAY, {}
def s20(t):   # now I had nothing: Milo alone in the square, empty hands, gloom
    o = []; square(o); milo(o, 0, 0, t, CRY, dict(aL=-0.2, aR=-0.2, nod=0.15), nood=HAMFLAT)
    folks(o, grid(5, 2, 1.8, 1.6, z0=-3.0, seed=44), t, [GRIN, GIRLLAUGH], seed=44, gift=True)
    return o, cam((0.2, 2.6, 5.4), (0, 1.9, 0), (0.15, 2.5, 4.8), (0, 1.9, 0), k_(t, L12, L13), fov=48, t=t), GLOOM, {'sat': 0.7}
def s21(t):   # then I got a smooth idea: close, side-eye smirk, gold spark
    o = []; square(o); milo(o, 0, 0, t, SIDEEYE if t < W_SMOOTH else SMUG, dict(aR=-2.0, eR=1.8, sR=0.1), nood=SIDEEYE)
    rayburst(o, (0.3, 3.1, 0.4), t, W_SMOOTH, GOLD, 0.8, .35)
    return o, cam((0.2, 2.35, 3.0), (0, 2.25, 0), (0.15, 2.3, 2.5), (0, 2.25, 0), k_(t, L13, L14), fov=44, t=t), GLOOM if t < W_SMOOTH else DAY, {}
def s22(t):   # I gave everybody in town a...: Milo walks down the crowd line handing out little bowed rocks
    o = []; square(o); x = -2.0 + 1.6 * (t - L14)
    milo(o, x, 0.6, t, SMUG, {**walk(t, 7, .3), 'aR': -1.2}, nood=HAM, yaw=1.2)
    for i in range(6):
        px = -3.0 + 1.2 * i; got = x > px - 0.2
        gmini(o, px, -0.6, 50 + i, t, face=SHOCK if got else SIDEEYE, yaw=0.2, gift=True)
        if got: rock(o, T(px, 1.35, -0.05), 1.4)
    return o, cam((x + 0.2, 2.4, 5.8), (x, 1.5, 0), (x + 0.2, 2.4, 5.4), (x, 1.5, 0), k_(t, L14, W_TINY), fov=48, t=t), DAY, {}
def s23(t):   # ...tiny rock: extreme close, a tiny gray rock with a red bow in a palm
    o = []; square(o); box(o, T(0, 1.15, 0.3), 0.2, 0.04, 0.16, SKIN, 0.05, 0.3); rock(o, T(0, 1.19, 0.3) @ RY(t), 1.0)
    rayburst(o, (0, 1.35, 0.35), t, W_TINY, YEL, 0.35, .3)
    return o, cam((0.05, 1.55, 1.3), (0, 1.25, 0.3), (0.05, 1.5, 1.1), (0, 1.25, 0.3), k_(t, W_TINY, L15), fov=44, t=t), DAY, {}
def s24(t):   # and everybody said thank you: wide, the whole crowd talks at once, rocks raised
    o = []; square(o)
    for i, (x, z) in enumerate(P1S): gmini(o, x, z + 1.5, i, t, face=GIRLLAUGH if talking(t + i * .07, L15 + .3, W_GR15) else HAPPY, yaw=0.3 * math.sin(i), gift=True)
    milo(o, 0, 3.2, t, SMUG, dict(aR=-1.6, eR=1.9), nood=HAM, yaw=math.pi)
    return o, cam((0.5, 3.6, 8.8), (0, 1.8, -1.0), (0.4, 3.3, 8.0), (0, 1.8, -1.0), k_(t, L15, W_GR15), fov=50, t=t), DAY, {}
def s25(t):   # Grandma, the baker: two-shot, both say thank you
    o = []; square(o); granny(o, -0.8, 0, t, tk(t, W_GR15, W_EVEN15, HAPPY), dict(FWD), yaw=0.3); rock(o, T(-0.7, 1.15, 0.55), 1.3)
    baker(o, 0.9, -0.2, t, tk(t, X('baker,', W_GR15) - .1, W_EVEN15, GRIN, YELL), dict(FWD), yaw=-0.3); rock(o, T(0.8, 1.25, 0.35), 1.3)
    return o, cam((0.2, 2.4, 4.8), (0, 2.0, 0), (0.15, 2.35, 4.2), (0, 2.0, 0), k_(t, W_GR15, W_EVEN15), fov=48, t=t), DAY, {}
def s26(t):   # even Dan: Dan says thank you, ball still bouncing
    o = []; square(o); per = 0.45
    guy(o, 'dan', 0, 0, t, tk(t, W_EVEN15 + .1, L16, GRIN, YELL), {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3})
    ballp(o, (0.9, drib(t, per), 0.5))
    return o, cam((0.3, 2.1, 3.6), (0, 1.9, 0), (0.25, 2.05, 3.1), (0, 1.9, 0), k_(t, W_EVEN15, L16), fov=46, t=t), DAY, {}
def s27(t):   # POOF. all their presents flew to me: wide, presents arc out of every hand toward Milo
    o = []; square(o); tp = L16 + .05
    milo(o, 0, 3.0, t, VSHOCK if t < W_PRES16 + .3 else STAR, dict(aL=-2.6, aR=-2.6), nood=HAMSHOUT, yaw=math.pi)
    for i, (x, z) in enumerate(P1S):
        gmini(o, x, z + 1.5, i, t, face=VSHOCK, yaw=0.3 * math.sin(i))
        k = k_(t, tp + 0.02 * i, tp + 0.02 * i + 0.7)
        if k < 1: present(o, T(*arcp((x, 1.2, z + 2.0), (0.3 * math.sin(i), 1.5 + 0.2 * (i % 4), 3.0 + 0.3 * math.cos(i)), k, 2.0)) @ RY(5 * k), 0.24, PCOL[i % 6])
        poof(o, (x, 1.3, z + 1.9), t, tp + 0.02 * i, 0.6)
    if t > tp + .7: mountain(o, (0, 0, 3.0), 1.2 * k_(t, tp + .5, tp + .9), 1.2, 3, 3)
    return o, cam((0.5, 3.6, 9.4), (0, 1.8, 0.5), (0.4, 3.4, 8.6), (0, 1.8, 0.5), k_(t, L16, W_BIKES), fov=52, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .15 * pulse(t, tp, .12)}
MZ = -2.0
def drop_shot(t, a, b, what, at_, cam_e, cam_g, hbase=0.0, thing_y=0.0):
    """something falls from the sky onto the growing pile with a thud"""
    o = []; square(o, tree=False); bigtree(o, z=-14.0); h = 1.5 + 2.0 * k_(t, W_BIKES, W_HELI + .3)
    mountain(o, (0, 0, MZ), h, 2.6, 5, 5)
    k = k_(t, a - .1, a + .25); y = thing_y + 8 * (1 - k) ** 2
    what(o, T(at_[0], y, at_[2]))
    milo(o, 1.0, 1.4, t, VSHOCK if k < 1 else STAR, dict(aL=-2.5, aR=-2.5), nood=HAMSHOUT, yaw=-0.3)
    rayburst(o, (at_[0], thing_y + 0.5, at_[2] + 0.4), t, a + .25, YEL, 1.0, .3)
    return o, cam(cam_e, cam_g, tuple(np.array(cam_e) * 0.93 + np.array(cam_g) * 0.07), cam_g, k_(t, a, b), fov=52, t=t, shake=0.06 * pulse(t, a + .25, .3)), DAY, {}
def s28(t):   # bikes, puppies: bikes and puppies rain onto the pile
    o, c, e, p = drop_shot(t, W_BIKES, W_PIANO, lambda o, M: bike(o, M @ RY(t * 2), 1.0, RED), (-1.8, 0, 0.2), (0.4, 2.6, 6.8), (0, 1.6, -0.5))
    k = k_(t, W_PUPS - .1, W_PUPS + .25)
    for j in range(3): dog(o, T(-0.8 + 0.9 * j, 6 * (1 - k) ** 2, 0.6 + 0.2 * j) @ RY(0.5 * j), t, C(['#C98A4A', '#F4F4F4', '#6B4226'][j]), STAR if k >= 1 else SHOCK, run=1.0)
    return o, c, e, p
def s29(t):   # a piano: crash-lands next to Milo
    return drop_shot(t, W_PIANO, W_HOT - .1, lambda o, M: piano(o, M @ RY(0.4), 1.0), (-1.2, 0, 0.6), (0.6, 2.4, 6.0), (0, 1.5, 0))
def s30(t):   # a hot tub: lands with a splash
    o, c, e, p = drop_shot(t, W_HOT, W_HELI - .1, lambda o, M: hottub(o, M, t, 1.0), (-1.4, 0, 0.6), (0.6, 2.4, 6.0), (0, 1.5, 0))
    piano(o, T(1.9, 0, -0.2) @ RY(-0.5), 0.9)
    d = t - (W_HOT + .25)
    if 0 < d < .6:
        for i in range(14): sph(o, T(-1.4 + math.cos(i) * 2 * d, 0.8 + 4 * d - 8 * d * d, 0.6 + math.sin(i) * 2 * d) @ S(0.08), WATER, 0.9, 0.2, shadow=False)
    return o, c, e, p
def s31(t):   # a helicopter: LOW ANGLE, a helicopter lands on top of the huge pile, rotor spinning
    o = []; square(o, tree=False); bigtree(o, z=-14.0); mountain(o, (0, 0, MZ), 3.6, 2.6, 5, 5)
    k = k_(t, W_HELI - .1, W_HELI + .5); heli(o, T(0.2, 3.7 + 6 * (1 - k) ** 2, MZ) @ RY(0.7), t, 0.9)
    piano(o, T(1.9, 0, -0.2) @ RY(-0.5), 0.9); hottub(o, T(-2.2, 0, 0.0), t, 0.9)
    milo(o, 0.9, 1.6, t, STAR, dict(aL=-2.6, aR=-2.6), nood=STAR, yaw=-0.2)
    return o, cam((0.3, 0.6, 7.8), (0, 3.2, -1.0), (0.2, 0.6, 7.0), (0, 3.6, -1.0), k_(t, W_HELI, HEL), fov=58, t=t, shake=0.03), DAY, {}
def s32(t):   # {helly}: deadpan extreme close-up of Noodle, dark, presents blurred behind
    o = []; square(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L19), fov=44, t=t, sway=0), DAY, HELLY
def s33(t):   # now the town just had rocks: crowd holding tiny rocks, sad
    o = []; square(o)
    for i, (x, z) in enumerate(grid(6, 3, 1.6, 1.6, z0=0.5, seed=50)):
        gmini(o, x, z, 60 + i, t, face=[CRY, SAD][i % 2], yaw=0.2 * math.sin(i), arms=0.0); rock(o, T(x + 0.25, 1.1, z + 0.4), 1.2)
    return o, cam((0.2, 2.8, 6.4), (0, 1.6, -0.5), (0.15, 2.6, 5.6), (0, 1.6, -0.5), k_(t, L19, W_GR19), fov=50, t=t), GLOOM, {'sat': 0.7}
def s34(t):   # Grandma cried into her rock: close, tears
    o = []; square(o); Hd, M, P = granny(o, 0, 0, t, CRY, dict(aL=-1.6, aR=-1.6, eL=1.4, eR=1.4, nod=0.2)); rock(o, T(0, 2.0, 0.5), 1.4, False)
    for i in range(4):
        u = (t * 1.6 + i * .25) % 1; sph(o, Hd @ T((-1) ** i * 0.15, -0.05 - 0.6 * u, 0.36) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.4, shadow=False)
    return o, cam((0.2, 2.25, 3.0), (0, 2.15, 0), (0.15, 2.2, 2.6), (0, 2.15, 0), k_(t, W_GR19, L20), fov=44, t=t), GLOOM, {'sat': 0.7}
TOP = 3.8
def top_scene(o, t, heli_=True):
    square(o, tree=False); bigtree(o, z=-14.0); mountain(o, (0, 0, MZ), TOP, 2.6, 5, 5)
    if heli_: heli(o, T(-1.0, TOP - 0.4, MZ - 1.3) @ RY(0.7), t, 0.8, 0.0)
    piano(o, T(1.9, 0, -0.2) @ RY(-0.5), 0.9); hottub(o, T(-2.2, 0, 0.0), t, 0.9)
def s35(t):   # I sat on my present mountain: wide, tiny Milo alone on top of the huge pile, the town far below
    o = []; top_scene(o, t)
    milo(o, 0.3, MZ + 0.2, t, SAD, dict(kL=0.9, kR=0.9, bounce=-0.35, aL=-0.3, aR=-0.3), nood=HAMFLAT, root=T(0.3, TOP, MZ + 0.2))
    folks(o, [(-3.5, 3.0), (3.5, 3.2), (-2.2, 4.2), (2.4, 4.4)], t, [SAD, CRY], seed=70)
    return o, cam((0.6, 2.4, 10.5), (0, 3.2, MZ), (0.5, 2.6, 9.6), (0, 3.4, MZ), k_(t, L20, W_ALL20), fov=50, t=t), GLOOM, {'sat': 0.75}
def s36(t):   # all alone: close on Milo at the top, wind, snowflakes
    o = []; top_scene(o, t)
    milo(o, 0, 0, t, CRY, dict(kL=0.9, kR=0.9, bounce=-0.35, aL=-0.3, aR=-0.3, nod=0.15), nood=HAMFLAT, root=T(0.3, TOP, MZ + 0.2))
    for i in range(16): sph(o, T(-2 + ((t * 2 + i * .37) % 1) * 4, TOP + 0.5 + (i % 5) * 0.4, MZ + 1.0 + (i % 3) * 0.3) @ S(0.03), SNOW, 0.2, 0.6, shadow=False)
    return o, cam((0.6, TOP + 2.4, MZ + 4.2), (0.3, TOP + 1.75, MZ + 0.2), (0.5, TOP + 2.3, MZ + 3.7), (0.3, TOP + 1.75, MZ + 0.2), k_(t, W_ALL20, L21), fov=46, t=t), GLOOM, {'sat': 0.7}
def s37(t):   # then Grandma climbed all the way up: she climbs the pile step by step
    o = []; top_scene(o, t); k = k_(t, L21, W_AND21 + .1)
    gz = 2.0 - 3.3 * k + MZ * 0; gy = TOP * k
    granny(o, 0.6 * (1 - k), gz, t, DETER, {**walk(t, 6, .5), 'aL': -2.2 + 0.4 * math.sin(t * 6), 'aR': -2.2 - 0.4 * math.sin(t * 6), 'lean': 0.3}, yaw=math.pi, y=gy)
    milo(o, 0, 0, t, SAD, dict(kL=0.9, kR=0.9, bounce=-0.35), nood=HAMFLAT, root=T(0.3, TOP, MZ + 0.2) @ RY(0.3))
    return o, cam((2.2, 2.6, 7.6), (0.3, 2.6, MZ + 0.8), (2.0, 3.0, 7.0), (0.3, 3.2, MZ + 0.8), k, fov=50, t=t), GLOOM, {'sat': 0.8}
def s38(t):   # ...and hugged me: Grandma wraps Milo in a hug on top of the mountain, hearts
    o = []; top_scene(o, t); k = k_(t, W_AND21, W_AND21 + .35)
    granny(o, -0.15, MZ + 0.9, t, HAPPY, dict(aL=-1.4 * k, aR=-1.4 * k, eL=1.2 * k, eR=1.2 * k, sL=-0.3 * k, sR=-0.3 * k), yaw=0.15, y=TOP)
    milo(o, 0, 0, t, SHOCK if k < 1 else BLUSH, dict(aL=-0.5, aR=-0.5), nood=BLUSH, root=T(0.35, TOP, MZ + 0.4) @ RY(-0.3))
    if k >= 1:
        for i in range(3): heart(o, (-0.5 + 0.5 * i, TOP + 2.9 + 0.3 * ((t * 1.5 + i * .3) % 1), MZ + 0.9), 0.15)
    return o, cam((0.4, TOP + 2.3, MZ + 5.0), (0.1, TOP + 1.8, MZ + 0.5), (0.35, TOP + 2.25, MZ + 4.4), (0.1, TOP + 1.8, MZ + 0.5), k_(t, W_AND21, L22), fov=48, t=t), DAY, {}
def s39(t):   # and I said it: close Milo, eyes wet
    o = []; top_scene(o, t, False)
    milo(o, 0, 0, t, SAD, dict(aL=-0.5, aR=-0.5), nood=BLUSH, root=T(0.35, TOP, MZ + 0.4) @ RY(-0.3))
    return o, cam((0.6, TOP + 2.35, MZ + 3.3), (0.35, TOP + 2.2, MZ + 0.4), (0.55, TOP + 2.3, MZ + 2.9), (0.35, TOP + 2.2, MZ + 0.4), k_(t, L22, W_THANK22), fov=44, t=t), DAY, {}
def s40(t):   # Thank you, Grandma: Milo says it, Grandma beams
    o = []; top_scene(o, t, False)
    granny(o, -0.6, MZ + 0.6, t, STAR, dict(aL=-0.6, aR=-0.6), yaw=0.5, y=TOP)
    milo(o, 0, 0, t, tk(t, W_THANK22, W_AND22 - .1, HAPPY, GRIN), dict(aR=-1.3, eR=1.6, sR=-0.3), nood=STAR, root=T(0.6, TOP, MZ + 0.5) @ RY(-0.5))
    return o, cam((0.6, TOP + 2.3, MZ + 5.2), (0.0, TOP + 1.9, MZ + 0.5), (0.5, TOP + 2.25, MZ + 4.6), (0.0, TOP + 1.9, MZ + 0.5), k_(t, W_THANK22, W_AND22), fov=46, t=t), DAY, {}
def s41(t):   # and I meant it: they hug again, golden glow, hearts
    o = []; top_scene(o, t, False)
    granny(o, -0.15, MZ + 0.9, t, HAPPY, dict(aL=-1.4, aR=-1.4, eL=1.2, eR=1.2, sL=-0.3, sR=-0.3), yaw=0.15, y=TOP)
    milo(o, 0, 0, t, BLUSH, dict(aL=-1.2, aR=-1.2, eL=1.0, eR=1.0), nood=BLUSH, root=T(0.35, TOP, MZ + 0.4) @ RY(-0.3))
    for i in range(5): heart(o, (-0.9 + 0.45 * i, TOP + 2.8 + 0.5 * ((t * 1.2 + i * .23) % 1), MZ + 1.0), 0.13)
    rayburst(o, (0.1, TOP + 2.0, MZ + 1.2), t, X('meant', W_AND22), GOLD, 1.5, .5)
    return o, cam((0.2, TOP + 2.2, MZ + 4.4), (0.1, TOP + 1.9, MZ + 0.5), (0.15, TOP + 2.15, MZ + 3.8), (0.1, TOP + 1.9, MZ + 0.5), k_(t, W_AND22, L23), fov=46, t=t), DAY, {'expo': 1.08}
def s42(t):   # POOF. the whole mountain flew to Grandma: wide, the pile lifts into the sky; Milo and Grandma drop into the snow
    o = []; square(o, tree=False); bigtree(o, z=-14.0); tp = L23 + .05; k = k_(t, tp, W_FLEW23 + .2)
    mountain(o, (0, 8.0 * k, MZ), TOP, 2.6, 5, 5)
    if k < 0.5: heli(o, T(-1.0, TOP - 0.4 + 8 * k, MZ - 1.3) @ RY(0.7), t, 0.8, 1.0)
    piano(o, T(1.9, 9 * k, -0.2) @ RY(-0.5), 0.9); hottub(o, T(-2.2, 9 * k, 0.0), t, 0.9)
    fy = max(0.0, TOP * (1 - k_(t, tp, tp + .4)) ** 0.5 * (1 - k_(t, tp, tp + .4)))
    granny(o, -0.5, MZ + 2.6, t, VSHOCK, dict(aL=-2.6, aR=-2.6), y=fy); milo(o, 0, 0, t, VSHOCK, dict(aL=-2.6, aR=-2.6), nood=HAMSHOUT, root=T(0.7, fy, MZ + 2.8))
    poof(o, (0, TOP * 0.5 + 8 * k, MZ), t, tp, 3.0)
    return o, cam((0.5, 3.0, 9.5), (0, 3.0, MZ), (0.4, 3.6, 9.0), (0, 4.6, MZ), k_(t, L23, W_FLEW23), fov=56, t=t, shake=0.06 * pulse(t, tp, .4)), DAY, {'flash': .2 * pulse(t, tp, .15)}
def s43(t):   # ...to Grandma: the whole mountain lands around Grandma, she pops out on top laughing
    o = []; square(o); k = k_(t, W_FLEW23, W_FLEW23 + .4)
    mountain(o, (0, 6 * (1 - k) ** 2, -1.0), 1.8, 1.8, 6, 4)
    granny(o, 0, -1.0, t, GIRLLAUGH if k >= 1 else SHOCK, dict(aL=-2.6, aR=-2.6), y=1.0)
    return o, cam((0.4, 3.0, 6.4), (0, 2.4, -1.0), (0.35, 3.0, 5.8), (0, 2.5, -1.0), k_(t, W_FLEW23, L24), fov=50, t=t, shake=0.05 * pulse(t, W_FLEW23 + .4, .3)), DAY, {}
def s44(t):   # and Grandma thanked the whole town at once: on top of the pile, arms wide, yelling to the crowd
    o = []; square(o); mountain(o, (0, 0, -1.0), 1.8, 1.8, 6, 4)
    granny(o, 0, -1.0, t, tk(t, L24 + .3, W_ONCE + .2, STAR, YELL), dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), y=1.0, yaw=0.0)
    folks(o, [(-3.2, 1.5), (3.2, 1.6), (-2.0, 2.6), (2.1, 2.8)], t, [SHOCK, SAD], seed=80, yaw=math.pi)
    return o, cam((0.4, 2.2, 7.4), (0, 2.6, -1.0), (0.35, 2.2, 6.6), (0, 2.7, -1.0), k_(t, L24, W_EVERY24), fov=52, t=t), DAY, {}
def s45(t):   # everything flew back: overhead, presents arc out of the pile to every person, confetti
    o = []; square(o); tp = W_EVERY24 + .05; k = k_(t, tp, L25)
    mountain(o, (0, 0, -1.0), 1.8 * (1 - 0.85 * k), 1.8, 6, 4)
    for i, (x, z) in enumerate(grid(7, 3, 1.7, 1.7, z0=3.0, seed=12)):
        kk = k_(t, tp + 0.02 * i, tp + 0.02 * i + 0.6); gmini(o, x, z, i, t, face=STAR if kk >= 1 else SHOCK, gift=True if kk >= 1 else None, arms=0.0 if kk >= 1 else 0.6)
        if kk < 1: present(o, T(*arcp((0, 1.5, -1.0), (x, 1.3, z + 0.6), kk, 2.5)) @ RY(4 * kk), 0.24, PCOL[i % 6])
    confetti(o, (0, 5.0, 0), t - tp, n=60, seed=3, spread=8)
    return o, cam((0, 11.0, 10.0), (0, 1.0, 0.5), (0, 10.0, 9.0), (0, 1.0, 0.5), k, fov=56, t=t), DAY, {}
def s46(t):   # the bunny got his carrot back
    o = []; square(o); k = k_(t, X('carrot', L25) - .1, X('carrot', L25) + .3)
    bunny(o, T(0, 0, 0) @ S(1.6), t, face=HAM if k < 1 else GRIN)
    carrot(o, T(*arcp((0.4, 3.0, 0.5), (0.35, 0.9, 0.45), k, 0.4)) @ RZ(0.6), 1.3)
    return o, cam((0, 1.4, 3.6), (0, 1.0, 0), (0, 1.4, 3.1), (0, 1.0, 0), k_(t, L25, PAT), fov=48, t=t), DAY, {}
def s47(t):   # PATRYK: the bunny screams with joy
    o = []; square(o); j = 0.3 * abs(math.sin(t * 11))
    bunny(o, T(0, j, 0) @ S(1.8 + 0.1 * abs(math.sin(t * 20))), t, face=HAMSHOUT); carrot(o, T(0.4, 0.95 + j, 0.5) @ RZ(0.6), 1.4)
    rayburst(o, (0, 1.5 + j, 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.6, 3.8), (0, 1.5, 0), (0, 1.6, 3.2), (0, 1.5, 0), k_(t, PAT, L27), fov=48, t=t, shake=0.05), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s48(t):   # now everybody says thank you all day: presents ping-pong between people
    o = []; square(o); sp = [(-1.8, 0.0), (1.8, -0.2), (-1.2, -2.0), (1.4, -2.2), (0, -3.6)]
    for i, (x, z) in enumerate(sp): gmini(o, x, z, 90 + i, t, face=GIRLLAUGH if math.sin(t * 9 + i) > 0 else STAR, yaw=0.4 * (-1) ** i)
    for j in range(6):
        a, b = sp[j % 5], sp[(j + 2) % 5]; u = (t * 1.3 + j * 0.17) % 1
        present(o, T(*arcp((a[0], 1.3, a[1]), (b[0], 1.3, b[1]), u, 1.6)) @ RY(t * 5), 0.22, PCOL[j])
    return o, cam((0.3, 2.8, 6.6), (0, 1.6, -1.2), (0.25, 2.7, 6.0), (0, 1.6, -1.2), k_(t, L27, W_EVEN27), fov=50, t=t), DAY, {}
def s49(t):   # even the potato sang
    o = []; square(o); potato(o, T(0, 0, 0), t, 1.0 * (t > X('sang.', L27) - .1))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, W_EVEN27, PAPA), fov=48, t=t), DAY, {}
def s50(t):   # papa fritas: the potato sings, Noodle on his head, Grandma + Milo dance
    o = []; square(o); potato(o, T(0, 0, -1.0), t, 1.0); noodle(o, T(0, 3.45 + 0.1 * abs(math.sin(t * 9)), -1.0) @ S(0.8), {'face': STAR, 'arms': 1.0}, t=t)
    j = 0.2 * abs(math.sin(t * 9)); granny(o, -2.0, 0.6, t, STAR, dict(bounce=j, aL=-2.6, aR=-2.6), yaw=0.4); milo(o, 2.0, 0.6, t, GRIN, dance(t, 0, GRIN), nood=None, yaw=-0.4)
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.8, 7.8), (0, 2.5, 0), (-0.8, 2.8, 7.0), (0, 2.5, 0), k_(t, PAPA, PAPA + 1.6), fov=50, t=t), DAY, {}
def s51(t):   # wide party under the giant tree
    o = []; square(o); potato(o, T(-1.5, 0, -5.0), t, 1.0)
    folks(o, grid(7, 3, 1.6, 1.6, z0=-1.0, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, gift=None, jump=0.2 * abs(math.sin(t * 9)))
    milo(o, 0.3, 2.0, t, GRIN, dance(t, 1, GRIN), nood=None)
    confetti(o, (0, 6.0, -3), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0.6, 3.0, 7.6), (0.2, 1.9, 0), (0.5, 3.0, 6.9), (0.2, 1.9, 0), k_(t, PAPA + 1.6, L29), fov=52, t=t), DAY, {}
def s52(t):   # presents fly around all day: Milo ducks as presents whizz past
    o = []; square(o); milo(o, 0, 0.4, t, SCARED, dict(kL=0.6, kR=0.6, bounce=-0.25, aL=-2.4, aR=-2.4, eL=1.6, eR=1.6, lean=0.2), nood=VSHOCK if False else HAMSHOUT)
    for j in range(7):
        u = (t * 1.1 + j * 0.15) % 1; y = 1.4 + 0.8 * math.sin(j * 1.9)
        present(o, T(-5 + 10 * u, y, 0.8 - 2.0 * (j % 3)) @ RY(t * 6 + j), 0.24, PCOL[j % 6])
    return o, cam((0.4, 2.2, 5.2), (0, 1.7, 0), (0.35, 2.15, 4.6), (0, 1.7, 0), k_(t, L29, W_I29), fov=50, t=t), DAY, {}
PIA = (0.0, 0.0, 0.3)
def s53(t):   # I got hit by a piano: a grand piano drops onto Milo - only his legs and shades poke out
    o = []; square(o); tp = W_HIT + .1; k = k_(t, W_I29, tp)
    if t < tp: milo(o, 0, 0.3, t, SHOCK, dict(aL=-2.6, aR=-2.6), nood=None)
    else:
        for q in (-1, 1): box(o, T(q * 0.25, 0.06, 1.25), 0.14, 0.06, 0.4, C('#3F6FB0'), 0.05, 0.3); box(o, T(q * 0.25, 0.1, 1.7), 0.16, 0.1, 0.14, SNOW, 0.05, 0.4)
        shades(o, T(-0.9, 0.05, 1.0) @ RX(-1.4), 1.0)
    piano(o, T(PIA[0], 7 * (1 - k) ** 2 if t < tp else 0.0, PIA[2]) @ RY(0.2), 1.1)
    rayburst(o, (0, 0.6, 1.2), t, tp, YEL, 1.4, .3)
    for i in range(10):
        d = t - tp
        if 0 < d < .5: sph(o, T(math.cos(i) * 1.6 * d * 3, 0.2 + 2 * d - 4 * d * d, 0.3 + math.sin(i) * 1.2 * d * 3) @ S(0.1), SNOW, 0.2, 0.4, shadow=False)
    return o, cam((0.6, 2.6, 5.6), (0, 1.0, 0.3), (0.5, 2.5, 5.0), (0, 1.0, 0.3), k_(t, W_I29, N3), fov=50, t=t, shake=0.08 * pulse(t, tp, .35)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def shades(o, M, s=1.0):
    for q in (-1, 1): box(o, M @ T(q * 0.17 * s, 0, 0), 0.145 * s, 0.08 * s, 0.03 * s, C('#0E0E12'), 0.03, 1.0)
    box(o, M @ T(0, 0.04 * s, 0.02), 0.34 * s, 0.013 * s, 0.02, GOLD, 0.01, 0.95)
def s54(t):   # Noodle: "Bro. Thank the piano." on top of the piano, deadpan
    o = []; square(o); piano(o, T(0, 0, -0.6) @ RY(0.2), 1.1)
    nood(o, T(0, 1.13 * 1.0 + 0.0, 0.0) @ S(1.2), t, HAMFLAT, 0.2, talk=(N3, L31 - .3))
    return o, cam((0.2, 2.1, 3.0), (0, 1.75, 0), (0.15, 2.05, 2.5), (0, 1.75, 0), k_(t, N3 - .1, L31), fov=44, t=t), DAY, {}
def s55(t):   # so nobody says thank you anymore: Milo (flat, dizzy) clamps his hand over his mouth, hugging one present
    o = []; square(o)
    milo(o, 0, 0.4, t, WINCE, dict(aR=-2.2, eR=2.0, sR=-0.35, aL=-1.2, eL=0.6), nood=SIDEEYE)
    present(o, T(-0.25, 1.0, 1.0), 0.24, RED)
    folks(o, [(-1.9, -2.0), (1.9, -2.4), (-0.8, -3.4)], t, [SIDEEYE, NEUTRAL], seed=95, gift=True)
    return o, cam((0.4, 2.5, 5.0), (0, 2.1, 0), (0.35, 2.45, 4.4), (0, 2.1, 0), k_(t, L31, W_BEC), fov=48, t=t), DAY, {}
def s56(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PRES1 - .08, s02), (L2 - .1, s03), (W_POOF2 - .08, s04), (L3 - .1, s05), (W_GR3 - .08, s06), (L4 - .08, s07), (L5 - .08, s08),
        (L6 - .08, s09), (HU - .08, s10), (HU + 1.3, s11), (L8 - .1, s12), (W_THANK8 - .08, s13), (N1 - .1, s14), (L10 - .1, s15), (W_I10 - .08, s16),
        (W_POOF10 - .05, s17), (L11 - .08, s18), (W_ALL11 - .08, s19), (L12 - .1, s20), (L13 - .1, s21), (L14 - .08, s22), (W_TINY - .05, s23), (L15 - .08, s24),
        (W_GR15 - .08, s25), (W_EVEN15 - .08, s26), (L16 - .05, s27), (W_BIKES - .08, s28), (W_PIANO - .15, s29), (W_HOT - .12, s30), (W_HELI - .12, s31),
        (HEL - .1, s32), (L19 - .1, s33), (W_GR19 - .08, s34), (L20 - .1, s35), (W_ALL20 - .08, s36), (L21 - .08, s37), (W_AND21 - .08, s38), (L22 - .1, s39),
        (W_THANK22 - .08, s40), (W_AND22 - .08, s41), (L23 - .05, s42), (W_FLEW23 - .05, s43), (L24 - .08, s44), (W_EVERY24 - .05, s45), (L25 - .08, s46),
        (PAT - .08, s47), (L27 - .08, s48), (W_EVEN27 - .08, s49), (PAPA - .08, s50), (PAPA + 1.6, s51), (L29 - .08, s52), (W_I29 - .08, s53), (N3 - .1, s54),
        (L31 - .08, s55), (W_BEC - .1, s56)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SAY THANK YOU', 'LOSE IT ALL']
CATCHPHRASE = ['Bro.']
BIG_PHRASES = [['thank', 'you,'], ['gone.'], ['nods.'], ['whatever.'], ['eyebrows.'], ['dribbles.'], ['manners.'], ['not.'], ['scooter.'], ['Poof.'], ['Grandma.'],
               ['nothing.'], ['rock.'], ['me.'], ['piano,'], ['helicopter.'], ['rocks.'], ['alone.'], ['hugged'], ['meant'], ['back.'], ['sang.'], ['piano.'],
               ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 31
