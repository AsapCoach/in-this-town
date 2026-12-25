"""Episode 29 (Christmas Day): in this town, whoever builds the smallest snowman has to shovel the whole town.
ep022/ep028 model: frame 1 = Milo's big face + the town building giant snowmen + hook text; FIRST_HIT 0.3 s: a snow mountain drops on the kid
with the tiny snowman behind Milo. Everybody builds huge (Grandma taller than her house, the baker's frosting snowman, the mailman's crane,
Dan dribbles his like a basketball + {huss}). Milo the player builds a tiny one with shades and a gold chain; Noodle: "That's an ice cube."
One-off judge Little Pip measures everything: Milo is the smallest, a hundred shovels. Milo pushes his snowman down the hill, it grows,
eats a fence, the frosting snowman, gets bigger than the clock tower and rolls over the whole town ({helly}). Now his is the biggest AND
the smallest; Pip's tape snaps. Noodle holds up one snowflake ("Mine's smaller."), has to shovel, and stuffs all the snow in his cheeks:
Noodle saves the day. Bunny ({patryk}), party, Papa Frita ({papa_fritas}). Ending: Noodle's cheeks are full forever, so Milo builds small
again, because... -> line 1. No mayor; one-off rival; Noodle saves the day."""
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



# ---------- word times
L1 = X('In'); W_SMALL = X('smallest'); W_SNOW1 = X('snowman', W_SMALL); W_SHOV = X('shovel'); L2 = X('Every'); W_ROOF = X('roof...'); W_ALONE = X('alone.')
L3 = X('So'); W_GR = X("Grandma's"); W_TALLER = X('taller'); L4 = X('The', W_TALLER); W_FROST = X('frosting.'); L5 = X('The', W_FROST); W_CRANE = X('crane.')
L6 = X('And', W_CRANE); W_BASK = X('basketball.'); HU = X('Huss!'); L8 = X('But', HU); W_I8 = X('I', L8); W_SHADES = X('shades.'); N1 = X('Bro.', W_SHADES); W_ICE = X('ice')
L10 = X('Then', W_ICE); W_GIANT = X('giant', L10); L11 = X('She', W_GIANT); W_POINT = X('Then', L11); W_SMALL2 = X('Smallest'); L12 = X('The', W_SMALL2); W_HUND = X('Then', L12)
L13 = X('So', W_HUND); L14 = X('It', L13); W_FENCE = X('Then', L14); W_FROST2 = X('Then', W_FENCE + .05); L15 = X('It', W_FROST2); W_ROLLED = X('and', L15)
HEL = X('What'); L17 = X('Now', HEL); L18 = X('So', L17); W_AND18 = X('and', L18); L19 = X('Pip', W_AND18); W_UNTIL = X('until', L19); L20 = X('Then', W_UNTIL)
W_FLAKE = X('one', L20); N2 = X('Bro.', W_FLAKE); L22 = X('Noodle', N2); W_SO22 = X('So', L22); L23 = X('But', W_SO22); W_STUFF = X('He', L23); L24 = X('One', W_STUFF)
W_AND24 = X('and', L24); W_BUNNY = X('The', W_AND24); PAT = X('Patryk!'); L26 = X('We', PAT); W_EVEN = X('Even', L26); PAPA = X('Papa'); L28 = X('Now', PAPA)
W_SO28 = X('so', L28); W_BEC = X('Because...', L28)
FIRST_HIT = 0.3
NIGHT = dict(ENV_GOLD, sunc=hexc('#FFD0A0', 2.3), sky=hexc('#9FA8E8', 1.0))
CHARS['pip'] = dict(CHARS['kid2'], shirt=C('#8A5CF0'), pants=C('#2E3A5A'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='pony', face=GIRL, scale=0.78)
STYLE['pip'] = dict(badge=BADGE_STAR, sleeve='long')

# ---------- episode props
PINK = C('#F7A6B8')
def street(o, snow=True):
    bright_town(o, winter=True)
    if snow: snowpiles(o)
FROSTC = C('#FFC2D6'); ICE = C('#E3EEFA'); FENCEC = C('#9A6A3A')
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
def shovel(o, M, col=None):
    col = col or RED
    box(o, M @ T(0, 0.55, 0), 0.025, 0.55, 0.025, WOOD, 0.01, 0.3); box(o, M @ T(0, 1.12, 0), 0.1, 0.025, 0.025, INK, 0.01, 0.3)
    box(o, M @ T(0, -0.12, 0.03) @ RX(0.2), 0.2, 0.15, 0.02, col, 0.02, 0.5)
def held_shovel(o, who, root, P, col=None):
    shovel(o, hand_mat(root, who, P, 1) @ RX(P.get('eR', 0.16) - P.get('aR', 0.0)) @ T(0, 0.15, 0.05) @ RX(-0.3) @ S(1.3), col)
SHOVP = dict(aR=-0.9, eR=0.9, sR=0.05, aL=-0.7, eL=0.6)
def mountain(o, z=-3.0, w=6.5, h=4.5):
    """a wall of snow filling the whole street"""
    sph(o, T(0, 0, z) @ S(w, h, 3.0), SNOW, 0.2)
    for i in range(7): sph(o, T(-w + i * w / 3, h * 0.55, z + 1.2 + 0.4 * math.sin(i)) @ S(1.6, 1.3, 1.3), SNOW, 0.2)
def buried(o, who, x, z, t, face=CRY, depth=1.15, s=1.0):
    person(o, who, who, T(x, -depth * s, z) @ S(s), {**idle(t), 'face': face, 'aL': -2.8, 'aR': -2.8, 'sL': 0.3, 'sR': 0.3}, t)
    sph(o, T(x, 0, z) @ S(1.0 * s, 1.05 * s, 0.9 * s), SNOW, 0.2)
def stick(o, M, h=7.0):
    box(o, M @ T(0, h / 2, 0), 0.13, h / 2, 0.06, C('#FFE03B'), 0.03, 0.4)
    for k in range(int(h * 2)):
        w = 0.1 if k % 2 else 0.18
        box(o, M @ T(0.13 - w / 2 + 0.06, 0.25 + 0.5 * k, 0.065), w / 2, 0.025, 0.01, INK, 0.005, 0.3, shadow=False)
def tapebox(o, M, L=0.0, snap=0.0):
    box(o, M, 0.16, 0.16, 0.08, YEL, 0.06, 0.6); cyl(o, M @ T(0, 0, 0.085) @ RX(math.pi / 2) @ S(0.08, 0.01, 0.08), C('#333340'), 0.6)
    if L > 0:
        box(o, M @ T(0.16 + L / 2, -0.1, 0), L / 2, 0.035, 0.005, C('#FFE03B'), 0.003, 0.5)
        for k in range(int(L * 6)): box(o, M @ T(0.2 + k / 6, -0.1, 0.007), 0.004, 0.025, 0.002, INK, 0.001, 0.3, shadow=False)
def crane(o, x, z, hook_y, r=0.8):
    Y = C('#FFC21A')
    box(o, T(x, 4.5, z), 0.25, 4.5, 0.25, Y, 0.04, 0.5); box(o, T(x + 1.5, 9.0, z), 3.0, 0.18, 0.18, Y, 0.04, 0.5); box(o, T(x - 0.8, 0.3, z), 1.0, 0.3, 1.0, C('#3A3A44'), 0.06, 0.4)
    cx = x + 3.6
    box(o, T(cx, (9.0 + hook_y) / 2, z), 0.025, (9.0 - hook_y) / 2, 0.025, C('#333333'), 0.01, 0.4); box(o, T(cx, hook_y, z), 0.12, 0.08, 0.12, C('#555555'), 0.03, 0.7)
    sph(o, T(cx, hook_y - r - 0.08, z) @ S(r), SNOW, 0.3)
def snowbasket(o, p, r=0.6):
    sph(o, T(*p) @ S(r), SNOW, 0.35)
    for a in ((r * 1.01, .015, .015), (.015, r * 1.01, .015), (.015, .015, r * 1.01)): box(o, T(*p), *a, BALL, 0.005, 0.3, shadow=False)
def bigball(o, c, r, roll=0.0, stage=0, t=0.0):
    """Milo's snowball: rolls, grows, picks things up (stage 1 fence planks, 2 frosting, 3 the whole town)"""
    R = T(*c) @ RX(roll); sph(o, T(*c) @ S(r), SNOW, 0.25)
    rr = random.Random(5)
    for i in range(18):
        a = rr.uniform(0, 6.28); b = rr.uniform(-1.2, 1.2); d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
        sph(o, R @ T(*(d * r * 0.93)) @ S(0.2 * r), ICE, 0.2)
    items = []
    if stage >= 1: items += [('plank', a) for a in (0.4, 1.3, 2.4, 3.6, 5.0)]
    if stage >= 2: items += [('frost', a) for a in (0.9, 2.0, 4.2)]
    if stage >= 3: items += [('head', a) for a in (0.2, 1.7, 2.9, 4.6, 5.6)] + [('legs', 3.3), ('crane', 0.7), ('ball', 5.3)]
    for k, (kind, a) in enumerate(items):
        b = 0.5 * math.sin(k * 2.3); D = R @ RY(a + k * 0.37) @ RX(-b) @ T(0, 0, r * 0.96)
        if kind == 'plank': box(o, D @ RZ(k), 0.12 * r ** .5, 0.7 * r ** .5, 0.05 * r ** .5, FENCEC, 0.03, 0.3)
        if kind == 'frost': sph(o, D @ S(0.35 * r ** .7, 0.35 * r ** .7, 0.15 * r ** .7), FROSTC, 0.4)
        if kind == 'head':
            hs = 0.32 * r * 0.25; sph(o, D @ S(hs), SNOW, 0.3); box(o, D @ T(0, 0, hs), hs * 0.12, hs * 0.12, hs * 0.5, C('#FF8A3D'), 0.02, 0.4)
            for q in (-1, 1): sph(o, D @ T(q * hs * 0.35, hs * 0.3, hs * 0.85) @ S(hs * 0.14), INK, 0.6)
        if kind == 'legs':
            for q in (-1, 1): box(o, D @ T(q * 0.25 * r * .2, 0, 0.5 * r * .2) @ RX(math.pi / 2 + 0.2 * math.sin(t * 12 + q)), 0.2 * r * .2, 0.6 * r * .2, 0.2 * r * .2, C('#5A3A6A'), 0.06, 0.3)
        if kind == 'crane': box(o, D @ T(0, 0, 1.0 * r * .2) @ RX(math.pi / 2), 0.25 * r * .2, 2.0 * r * .2, 0.25 * r * .2, C('#FFC21A'), 0.04, 0.5)
        if kind == 'ball': snowbasket(o, tuple((D @ np.array([0, 0, 0.3 * r * .2, 1.0]))[:3]), 0.5 * r * .2)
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
def snowyard(o):
    """the street on snowman day: snowpiles + giant snowmen on the lawns"""
    street(o)
    sman(o, T(-4.6, 0, -6.0), 2.0, hat='top'); sman(o, T(4.7, 0, -8.5), 2.3, hat='bucket'); sman(o, T(-4.8, 0, -13.5), 2.6)
GIANTS = [(-4.6, -6.0, 2.0, 'top'), (4.7, -8.5, 2.3, 'bucket'), (-4.8, -13.5, 2.6, None)]
BUILD = [VSHOCK, GRIN, HAPPY, STAR]

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.2, seed=3)
KID = (-0.95, -1.0)
def s01(t):   # FRAME 1: Milo's big face, the town building giant snowmen; the kid behind him with the tiny snowman: SNOW MOUNTAIN drops on him at 0.3 s
    o = []; snowyard(o); folks(o, P1S[4:], t, BUILD, arms=0.5)
    sman(o, T(1.8, 0, -3.4), 1.25, hat='top'); sman(o, T(-2.6, 0, -4.0), 1.4)
    if t < FIRST_HIT:
        guy(o, 'kidb', *KID, t, SHOCK, dict(aL=-0.4, aR=-0.4), yaw=0.3); sman(o, T(-0.2, 0, -1.2), 0.22)
        k = (t + 0.05) / (FIRST_HIT + 0.05); sph(o, T(KID[0], 7.0 - 6.6 * k * k, KID[1]) @ S(1.0, 0.9, 0.9), SNOW, 0.2)
    else:
        buried(o, 'kidb', *KID, t, SHOCK if t < .8 else CRY); shovel(o, T(KID[0] + 0.7, 0.6, KID[1] + 0.3) @ RZ(-0.25), RED)
    poof(o, (KID[0], 1.2, KID[1] + 0.4), t, FIRST_HIT, 1.2)
    milo(o, 0.4, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.4, 3.0, 5.9), (0.15, 2.5, 0), (0.35, 2.85, 5.1), (0.15, 2.45, 0), k_(t, -0.2, 1.0), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .15 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...has to shovel the whole town: the kid in front of a snow wall across the street; a shovel drops into his hands, the town smirks
    o = []; street(o); mountain(o, -6.0, 4.2, 3.2)
    got = t > W_SHOV - .05; P = {**SHOVP} if got else dict(aL=-0.3, aR=-0.3)
    R = T(0, 0, 0) @ RY(0.15); person(o, 'kidb', 'kidb', R, {**idle(t), 'face': CRY if got else SHOCK, **P}, t)
    if got: held_shovel(o, 'kidb', R, {**idle(t), **P})
    else: shovel(o, T(0.5, 4.0 - 3.0 * k_(t, W_SHOV - .4, W_SHOV - .05), 0.3) @ RZ(2.5), RED)
    folks(o, [(-1.9, -1.2), (1.9, -1.0), (-2.4, -2.6), (2.5, -2.5), (-1.2, -3.2), (1.3, -3.4)], t, [GIRLLAUGH, SIDEEYE, GRIN], seed=44)
    return o, cam((0.3, 2.3, 4.6), (0, 1.9, -1.0), (0.25, 2.2, 3.9), (0, 1.9, -1.0), k_(t, W_SNOW1, L2), fov=50, t=t, shake=0.04 * pulse(t, W_SHOV, .3)), DAY, {}
def s03(t):   # every street: from above, the whole town buried, one kid with a shovel
    o = []; street(o)
    for k in range(-6, 2): sph(o, T(0, 0, k * 5.6) @ S(3.2, 1.6, 3.0), SNOW, 0.2)
    gmini(o, 0.0, 4.0, 5, t, face=CRY, arms=0.3); shovel(o, T(0.5, 0.6, 4.3), RED)
    return o, cam((0, 13, 12), (0, 0.5, -4), (0, 12, 10.5), (0, 0.5, -4), k_(t, L2, W_ROOF), fov=52, t=t), DAY, {}
def s04(t):   # every roof: roofs piled metres high
    o = []; street(o)
    for k in range(-4, 2):
        for s in (-1, 1): sph(o, T(s * 7.3, 4.6, k * 5.6) @ S(2.0, 1.5, 1.9), SNOW, 0.2)
    return o, cam((0, 5.5, 8.0), (-4, 4.5, -6), (0, 5.8, 7.0), (-4.5, 4.6, -6), k_(t, W_ROOF, W_ALONE), fov=50, t=t), DAY, {}
def s05(t):   # alone: the kid tiny in front of the snow wall, a sad wind
    o = []; street(o); mountain(o, -3.0, 7.0, 5.5); R = T(0, 0, 0.8) @ RY(math.pi * 0.95); P = {**SHOVP, 'nod': 0.2}
    person(o, 'kidb', 'kidb', R, {**idle(t), 'face': CRY, **P}, t); held_shovel(o, 'kidb', R, {**idle(t), **P})
    return o, cam((0.2, 1.8, 6.5), (0, 2.4, -1.0), (0.2, 2.2, 7.5), (0, 2.8, -1.0), k_(t, W_ALONE - .1, L3), fov=50, t=t), GLOOM, {'sat': 0.8}
def s06(t):   # so everybody builds huge: from above, the town rolls giant snowballs
    o = []; snowyard(o); sp = grid(6, 4, 2.0, 2.0, z0=1.5, seed=9)
    for i, (x, z) in enumerate(sp):
        gmini(o, x, z, i, t, face=BUILD[i % 4], arms=0.7, lean=0.25, yaw=math.pi)
        sph(o, T(x, 0.5 + 0.1 * (i % 3), z - 0.95) @ S(0.55 + 0.1 * (i % 3)), SNOW, 0.25)
    return o, cam((0, 10.5, 9.0), (0, 0.8, -2.0), (0, 9.2, 7.8), (0, 0.8, -2.0), k_(t, L3 - .2, W_GR), fov=52, t=t), DAY, {}
GH = (2.4, -4.0)
def s07(t):   # Grandma's snowman: she pats the bottom ball, proud
    o = []; street(o); house(o, 2.4, -9.0, PINK, C('#8E2E4C'), 0.0, w=4.0, h=3.4, d=3.4)
    sman(o, T(*GH[:1], 0, GH[1]) if False else T(GH[0], 0, GH[1]), 3.0, hat='top')
    guy(o, 'granny', 0.2, -0.8, t, STAR, dict(aR=-1.3 + 0.3 * math.sin(t * 8), sR=0.2), yaw=-0.2)
    return o, cam((-0.9, 2.2, 4.4), (0.3, 2.0, -1), (-0.8, 2.2, 3.8), (0.3, 2.1, -1), k_(t, W_GR, W_TALLER), fov=50, t=t), DAY, {}
def s08(t):   # ...taller than her house: tilt up the snowman past the roof
    o = []; street(o); house(o, 2.4, -9.0, PINK, C('#8E2E4C'), 0.0, w=4.0, h=3.4, d=3.4); sman(o, T(GH[0], 0, GH[1]), 3.0, hat='top')
    guy(o, 'granny', 0.2, -0.8, t, STAR, dict(aR=-2.4, sR=0.4), yaw=-0.3)
    return o, cam((-1.5, 0.8, 6.0), (1.2, 2.5, -3.5), (-1.5, 1.0, 6.0), (1.6, 6.5, -3.5), k_(t, W_TALLER, L4), fov=56, t=t), DAY, {}
def s09(t):   # the baker made his out of frosting: piping bag, pink snowman with sprinkles
    o = []; street(o); sman(o, T(-0.9, 0, -1.2), 1.15, FROSTC, frost=True)
    P = dict(aL=-1.6, eL=0.5, aR=-1.6, eR=0.5); Hd = guy(o, 'baker', 0.9, -0.2, t, GRIN, P, yaw=-0.7); chefhat(o, Hd)
    M = hand_mat(T(0.9, 0, -0.2) @ RY(-0.7), 'baker', {**idle(t, 0.9), **P}, 1); cone(o, M @ T(0, -0.15, 0.1) @ RX(math.pi * 0.6) @ S(0.15, 0.4, 0.15), C('#FFFFFF'), 0.4)
    for i in range(6): sph(o, T(-0.4 + 0.1 * math.sin(t * 9 + i), 2.2 - 0.25 * ((t * 3 + i * 0.17) % 1), -0.9) @ S(0.06), FROSTC, 0.5, shadow=False)
    return o, cam((0.2, 2.2, 4.6), (0, 1.7, -0.6), (0.1, 2.2, 3.9), (0, 1.75, -0.6), k_(t, L4, L5), fov=48, t=t), DAY, {}
def s10(t):   # the mailman used a crane: low angle, the crane swings a huge head onto a giant snowman
    o = []; street(o); hk = 7.5 + 0.4 * math.sin(t * 2)
    crane(o, -2.6, -5.0, hk, 1.3); sman(o, T(1.0, 0, -5.0), 2.4, face=False) if False else [sph(o, T(1.0, y, -5.0) @ S(r), SNOW, 0.3) for y, r in ((1.4, 1.45), (3.6, 1.1))]
    Hd = guy(o, 'mail', -1.4, 0.3, t, STAR, dict(aR=-2.4, sR=0.3), yaw=0.3); mailcap(o, Hd)
    return o, cam((-1.0, 0.9, 6.0), (0, 4.0, -4.0), (-0.6, 1.0, 5.2), (0, 4.3, -4.0), k_(t, L5, L6), fov=58, t=t), DAY, {}
def s11(t):   # and Dan rolled his like a basketball: Dan dribbles a giant snowball
    o = []; street(o); per = 0.5; x = -0.8 + 0.6 * (t - L6)
    guy(o, 'dan', x, 0, t, VSHOCK, {**walk(t, 7, .3), 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'lean': 0.1}, yaw=0.5)
    snowbasket(o, (x + 1.2, 0.6 + 1.3 * drib(t, per, 1.0) - 0.27 * 1.3, 0.5), 0.6)
    return o, cam((x + 0.8, 2.2, 5.4), (x + 0.4, 1.7, 0), (x + 0.6, 2.2, 4.7), (x + 0.4, 1.75, 0), k_(t, L6, HU), fov=50, t=t, shake=0.03 * pulse(t % per, 0.0, .15)), DAY, {}
def s12(t):   # huss: low angle Dan, the crowd bounces
    o = []; street(o); per = 0.45
    guy(o, 'dan', 0, 0, t, VSHOCK if (t / per) % 2 < 1 else STAR, {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3})
    snowbasket(o, (1.1, 0.6 + 1.3 * drib(t, per) - 0.35, 0.5), 0.6)
    folks(o, grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9), t, BUILD, seed=9, arms=1.0, jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 5.2), (0.2, 1.9, 0), (0.6, 0.8, 4.6), (0.2, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s13(t):   # huss from above: the whole street dribbles snowballs
    o = []; snowyard(o); per = 0.45; sp = grid(6, 5, 1.9, 1.8, z0=1, seed=9)
    for i, (x, z) in enumerate(sp):
        gmini(o, x, z, i, t, face=BUILD[i % 4], arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.4)
        snowbasket(o, (x + 0.75, drib(t, per), z + 0.4), 0.3)
    return o, cam((0, 11, 8.5), (0, 0.8, -1.8), (0, 9.5, 7.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=52, t=t), DAY, {}
TINY = (0.9, 0.9)
def s14(t):   # but players don't do huge: Milo struts past the giant snowmen (moving shot, no pause)
    o = []; snowyard(o); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    folks(o, [(-1.9, z - 2.5), (1.9, z - 3.2)], t, [SIDEEYE], seed=30)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_I8), fov=50, t=t), DAY, {}
def s15(t):   # I built a tiny one with shades: low by the snow, the tiny snowman with shades + gold chain, Milo crouched behind with finger guns
    o = []; snowyard(o); sman(o, T(*TINY[:1], 0, TINY[1]) if False else T(TINY[0], 0, TINY[1]), 0.3, shades=t > W_SHADES - .15, chain=True)
    milo(o, 0.0, 0.0, t, SMUG if t < W_SHADES else GRIN, dict(kL=0.9, kR=0.9, bounce=-0.35, aL=-1.4, aR=-1.4, eL=0.1, eR=0.1, sL=-0.2, sR=-0.2, lean=0.1), nood=HAM)
    rayburst(o, (TINY[0], 0.7, TINY[1] + 0.2), t, W_SHADES, GOLD, 0.6, .35)
    return o, cam((1.3, 0.9, 4.8), (0.4, 1.2, 0.3), (1.2, 0.85, 4.2), (0.45, 1.15, 0.4), k_(t, W_I8, N1), fov=46, t=t), DAY, {}
def s16(t):   # Noodle: "Bro." close-up on Milo's shoulder
    return ncu([], t, N1, W_ICE - .3, DAY, face0=SIDEEYE) if False else _ncu(t, N1 - .05, W_ICE - .2, DAY, 'side')
def _ncu(t, a, b, env, mode=None, k=0.0, flk=False, hat=False):
    o = []; snowyard(o) if mode != 'clean' else bright_town(o, winter=False)
    nood(o, T(0, 1.8, 0), t, HAMFLAT if mode == 'flat' else (SMUG_M if False else HAM), 0.4 if not flk else 0.9, k, flk, talk=(a + .05, b + .2))
    return o, cam((0.1, 2.3, 2.3 + 0.5 * k), (0, 2.12, 0), (0.05, 2.25, 1.9 + 0.5 * k), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, {}
def s17(t):   # "That's an ice cube": Noodle next to the tiny snowman, same size, side-eye
    o = []; snowyard(o); sman(o, T(-0.35, 0, 0), 0.3, shades=True, chain=True)
    nood(o, T(0.35, 0, 0.05) @ S(1.0), t, SIDEEYE if not talking(t, N1 + .4, L10 - .3) else HAMSHOUT, 0.3)
    return o, cam((0.2, 0.95, 3.4), (0.15, 0.55, 0), (0.2, 0.9, 3.0), (0.15, 0.55, 0), k_(t, X("That's") - .1, L10), fov=46, t=t), DAY, {}
def pip(o, x, z, t, face=GIRL, pose=None, yaw=0.0, L=0.0):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'pip', 'pip', M, P, t)
    tapebox(o, hand_mat(M, 'pip', P, 1) @ RX(P.get('eR', 0.16) - P.get('aR', 0.0)) @ T(0, -0.05, 0.05) @ S(1.3), L)
    return Hd
def s18(t):   # then Little Pip came: low angle, tiny judge with the giant tape, the crowd parts
    o = []; snowyard(o); z = 1.5 - 1.2 * (t - L10)
    pip(o, 0, z, t, ANGRY, {**walk(t, 8, .4), 'aR': -1.2, 'eR': 0.4}, L=0.0)
    folks(o, [(-1.6, z - 1.0), (1.6, z - 1.3), (-1.9, z - 2.8), (1.8, z - 3.0)], t, [SHOCK, SCARED], seed=40, yaw=0.0)
    return o, cam((0.4, 0.6, z + 3.6), (0, 1.6, z), (0.3, 0.6, z + 3.2), (0, 1.6, z), k_(t, L10, W_GIANT), fov=54, t=t), DAY, {}
def s19(t):   # ...with a giant measuring tape: ZIP, the tape shoots out across the frame
    o = []; snowyard(o); P = dict(aR=-1.5, eR=0.1, sR=0.1)
    pip(o, -0.6, 0, t, YELL, P, yaw=0.8, L=6.0 * k_(t, W_GIANT, W_GIANT + .45))
    return o, cam((0.5, 1.4, 3.4), (0.2, 1.1, 0), (0.6, 1.4, 3.0), (0.4, 1.1, 0), k_(t, W_GIANT - .1, L11), fov=50, t=t), DAY, {}
def s20(t):   # she measured every snowman: Pip on a ladder? -> giant stick against Grandma's snowman, numbers flying
    o = []; snowyard(o); sman(o, T(0.8, 0, -1.5), 2.4, hat='top'); stick(o, T(-0.9, 0, -1.2), 6.2)
    pip(o, -0.3, 0.2, t, DETER, dict(aR=-2.4, eR=0.2, sR=0.2), yaw=0.2)
    return o, cam((0.2, 3.2, 7.2), (0, 3.0, -1.2), (0.1, 3.0, 6.4), (0, 2.8, -1.2), k_(t, L11, W_POINT), fov=52, t=t), DAY, {}
def s21(t):   # then she pointed at mine: low angle, Pip points
    o = []; snowyard(o); pip(o, 0, 0, t, YELL, dict(aL=-1.6, eL=0.05, sL=0.1, aR=-0.5, eR=0.6), yaw=-0.3)
    return o, cam((-0.6, 0.6, 3.0), (0, 1.5, 0), (-0.4, 0.6, 2.6), (0, 1.5, 0), k_(t, W_POINT, W_SMALL2), fov=52, t=t), DAY, {}
def s22(t):   # smallest in town: the tape on the tiny snowman, red flash; Milo's jaw drops behind it
    o = []; snowyard(o); sman(o, T(0.3, 0, 0.6), 0.3, shades=True, chain=True); stick(o, T(-0.1, 0, 0.55), 0.6)
    milo(o, -0.5, -1.2, t, VSHOCK, dict(aL=-0.6, aR=-0.6), nood=HAMFLAT)
    rayburst(o, (0.3, 0.6, 0.9), t, W_SMALL2 + .1, RED, 0.9, .4)
    return o, cam((0.4, 0.9, 3.6), (0.0, 1.2, 0), (0.35, 0.9, 3.0), (0.0, 1.25, 0), k_(t, W_SMALL2, L12), fov=50, t=t, shake=0.04 * pulse(t, W_SMALL2 + .1, .3)), DAY, {'flash': .2 * pulse(t, W_SMALL2 + .1, .12)}
def s23(t):   # the town handed me a shovel: smirking crowd holds out shovels, one lands in Milo's hands
    o = []; snowyard(o); R = T(0, 0, 0.5); P = {**SHOVP}
    Hd = person(o, 'milo', 'milo', R, {**idle(t), 'face': WINCE, **P}, t); held_shovel(o, 'milo', R, {**idle(t), **P})
    for i, (x, z) in enumerate(((-1.5, -0.6), (1.5, -0.5), (-0.8, -1.8), (0.9, -1.9))):
        gmini(o, x, z, 50 + i, t, face=[SIDEEYE, GRIN][i % 2], arms=0.5); shovel(o, T(x + 0.45, 1.0, z + 0.4) @ RZ(0.3), [RED, BLUE, GREEN, YEL][i])
    return o, cam((0.3, 2.3, 5.4), (0, 1.8, -0.4), (0.2, 2.2, 4.6), (0, 1.8, -0.4), k_(t, L12, W_HUND), fov=48, t=t), DAY, {}
def s24(t):   # then a hundred: shovels rain down, Milo vanishes under a pile of shovels
    o = []; snowyard(o); r = random.Random(4); n = int(100 * k_(t, W_HUND, W_HUND + .7))
    milo(o, 0, 0.3, t, CRY, dict(aL=-2.7, aR=-2.7, sL=0.4, sR=0.4), nood=None)
    for i in range(n):
        y = 0.2 + 0.08 * i * 0.25 + r.uniform(0, 0.6); y = min(y, 0.2 + 2.6 * (i / 100) ** 0.6)
        shovel(o, T(r.uniform(-1.2, 1.2), y, 0.3 + r.uniform(-0.6, 0.8)) @ RX(r.uniform(-1.6, 1.6)) @ RZ(r.uniform(-1.6, 1.6)), [RED, BLUE, GREEN, YEL][i % 4])
    return o, cam((0.2, 2.6, 5.6), (0, 1.6, 0), (0.1, 2.6, 5.0), (0, 1.7, 0), k_(t, W_HUND, L13), fov=50, t=t, shake=0.03), DAY, {}
def s25(t):   # so I pushed my snowman down the hill: low angle, Milo kicks the tiny snowman off, it tips into a ball
    o = []; street(o); top = 0.0
    kick = k_(t, X('pushed', L13), X('pushed', L13) + .3)
    milo(o, -0.7, -1.4, t, SMUG, dict(lR=-1.2 * kick, aL=-0.6, aR=0.4, lean=-0.1), nood=HAM, root=T(-0.7, top, -1.4) @ RY(0.4))
    if kick < 1: sman(o, T(0.0, top, -1.0) @ RZ(-1.4 * kick), 0.3, shades=True, chain=True)
    else: bigball(o, (0.4 + 1.5 * (t - X('pushed', L13) - .3), top + 0.3, -0.7 + 0.5 * (t - X('pushed', L13))), 0.32, -t * 6)
    return o, cam((2.6, 0.9, 4.4), (0, 1.8, -1.0), (2.4, 1.0, 3.8), (0.3, 1.8, -1.0), k_(t, L13, L14), fov=50, t=t), DAY, {}
def ball_on_street(t, t0, z0, v, r0, r1, t1):
    z = z0 + v * (t - t0); r = r0 + (r1 - r0) * cl((t - t0) / (t1 - t0)); return z, r
def s26(t):   # it picked up snow: the ball rolls at the camera, growing
    o = []; street(o); z, r = ball_on_street(t, L14 - .1, -8.0, 4.0, 0.5, 1.2, W_FENCE)
    bigball(o, (0, r, z), r, z / r)
    return o, cam((0.8, 1.0, z + 5.0), (0, r, z), (0.8, 1.0, z + 4.6), (0, r, z), 0.0, fov=50, t=t), DAY, {}
def s27(t):   # then a fence: SMASH, planks fly, they stick to the ball
    o = []; street(o); tp = W_FENCE + .15; z, r = ball_on_street(t, W_FENCE - .1, -4.0, 4.0, 1.2, 1.6, W_FROST2)
    if t < tp: fence(o, -3.0, 3.0, -2.2)
    bigball(o, (0, r, z), r, z / r, 1 if t >= tp else 0)
    for i in range(8):
        d = t - tp
        if 0 < d < 0.6: box(o, T(-2.5 + 0.7 * i + 2 * d * math.sin(i), 0.6 + 3 * d - 5 * d * d, -2.2 + 2 * d) @ RZ(d * 8 + i), 0.08, 0.5, 0.04, FENCEC, 0.03, 0.3)
    return o, cam((1.2, 1.4, 4.2), (0, 1.2, -2.6), (1.1, 1.5, 3.8), (0, 1.3, -2.4), k_(t, W_FENCE, W_FROST2), fov=52, t=t, shake=0.07 * pulse(t, tp, .3)), DAY, {'flash': .15 * pulse(t, tp, .12)}
def s28(t):   # then the frosting snowman: the pink snowman gets swallowed, sprinkles everywhere
    o = []; street(o); tp = X('snowman.', W_FROST2) - .05; z, r = ball_on_street(t, W_FROST2 - .1, -5.5, 4.5, 1.6, 2.2, L15)
    if t < tp: sman(o, T(0, 0, -1.8), 1.15, FROSTC, frost=True)
    bigball(o, (0, r, z), r, z / r, 2 if t >= tp else 1)
    poof(o, (0, 1.6, -1.6), t, tp, 1.6)
    return o, cam((-1.6, 1.6, 5.2), (0, 1.6, -2.0), (-1.4, 1.7, 4.8), (0, 1.7, -2.0), k_(t, W_FROST2, L15), fov=52, t=t, shake=0.06 * pulse(t, tp, .3)), DAY, {'flash': .12 * pulse(t, tp, .12)}
TOWER_Z = -34.0
def s29(t):   # it got bigger than the clock tower: low wide, the ball rises past the tower top
    o = []; street(o); r = 3.0 + 4.5 * k_(t, L15, X('tower,', L15) + .2); z = -22.0
    bigball(o, (0, r, z), r, t * 0.6, 3)
    folks(o, grid(6, 2, 1.6, 1.5, z0=-9.0, seed=17), t, [SCARED, VSHOCK], seed=17, yaw=0.0)
    return o, cam((2.0, 1.2, 9.0), (0, 6.0, -24), (1.6, 1.0, 8.0), (0, 7.0, -24), k_(t, L15, W_ROLLED), fov=56, t=t, shake=0.03), DAY, {}
def s30(t):   # ...and rolled over the whole town: overhead, the ball flattens the street, people run
    o = []; street(o); z = -26.0 + 14.0 * (t - W_ROLLED); r = 7.0
    bigball(o, (0, r, z), r, z / r, 3)
    for i, (x, zz) in enumerate(grid(7, 2, 1.5, 1.5, z0=z + 10.0, seed=18)):
        gmini(o, x, zz + 3.0 * (t - W_ROLLED), i + 70, t, face=SCARED, yaw=0.0, arms=0.9, jump=0.1 * abs(math.sin(t * 14 + i)))
    return o, cam((0.5, 12.0, z + 26.0), (0, 2.0, z + 4.0), (0.5, 11.0, z + 25.0), (0, 2.0, z + 4.0), 0.0, fov=56, t=t, shake=0.05), DAY, {}
def s31(t):   # {helly}: deadpan extreme close-up of Noodle
    o = []; street(o, False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L17), fov=44, t=t, sway=0), DAY, HELLY
BB = (0, 7.0, -14.0)
def s32(t):   # now every snowman was stuck inside mine: the giant ball at rest, snowman heads, the crane, Grandma's legs poking out
    o = []; street(o, False); bigball(o, BB, 7.0, 0.4, 3, t)
    return o, cam((3.0, 3.0, 6.0), (0, 6.0, -14), (2.4, 3.0, 4.8), (0, 6.5, -14), k_(t, L17, L18), fov=56, t=t), DAY, {}
def s33(t):   # so mine was the biggest...: low angle from the street, Milo poses on top of the giant ball, the town stares up
    o = []; street(o, False); bigball(o, BB, 7.0, 0.4, 3, t)
    milo(o, 0, 0, t, SMUG, dict(aL=-2.5, aR=-0.3, sL=0.4), nood=HAM, root=T(0, 14.0, -14.0) @ S(1.6))
    folks(o, [(-1.4, 0.8), (1.3, 1.0), (0.0, 0.2)], t, [VSHOCK, SHOCK], seed=95, yaw=math.pi, nod=-0.5)
    return o, cam((1.2, 1.2, 5.5), (0, 11.0, -14), (1.0, 1.0, 5.0), (0, 12.0, -14), k_(t, L18, W_AND18), fov=58, t=t), DAY, {}
def s34(t):   # ...and the smallest: close, Milo shrugs, confused
    o = []; street(o, False); bigball(o, BB, 7.0, 0.4, 3, t)
    milo(o, 0, 0, t, SIDEEYE, dict(aL=-0.9, aR=-0.9, sL=0.6, sR=0.6, eL=1.4, eR=1.4, tilt=0.1), nood=HAMFLAT, root=T(0, 14.0, -14.0))
    return o, cam((0.2, 16.3, -10.8), (0, 16.1, -14), (0.15, 16.25, -11.3), (0, 16.1, -14), k_(t, W_AND18, L19), fov=44, t=t), DUSK, {}
def s35(t):   # Pip measured it again and again: she runs around the ball with the tape, the tape wraps it
    o = []; street(o, False); bigball(o, BB, 7.0, 0.4, 3, t)
    a = -0.8 + 1.2 * (t - L19); x, z = 7.6 * math.sin(a), -14.0 + 7.6 * math.cos(a)
    pip(o, x, z, t, DETER, {**walk(t, 12, .7), 'aR': -1.2}, yaw=a + math.pi / 2)
    for k in range(3):
        if k_(t, L19, W_UNTIL) <= k / 3: continue
        y = 2.5 + 2.0 * k; rr = math.sqrt(max(0.0, 49.0 - (y - 7.0) ** 2)) + 0.05
        for j in range(48): aa = j * 6.283 / 48; box(o, T(rr * math.sin(aa), y, -14.0 + rr * math.cos(aa)) @ RY(aa), 0.5, 0.1, 0.02, C('#FFE03B'), 0.01, 0.5, shadow=False)
    return o, cam((0.5, 3.2, 1.5), (x, 1.6, z), (0.5, 3.2, 1.5), (x, 1.6, z), 0.0, fov=52, t=t), DAY, {}
def s36(t):   # ...until her tape snapped: TWANG, Pip flies back onto her bottom
    o = []; street(o, False); tp = X('snapped.') - .05
    sit = k_(t, tp, tp + .2)
    pip(o, 0, 0, t, WINCE if t > tp else DETER, dict(bounce=-0.5 * sit, kL=1.3 * sit, kR=1.3 * sit, aR=-1.2, lean=-0.3 * sit), yaw=0.3, L=0.0 if t > tp else 2.5)
    if t > tp: box(o, T(0.6, 0.5 + 1.2 * (t - tp), 0.3) @ RZ(t * 20), 0.4, 0.03, 0.005, C('#FFE03B'), 0.003, 0.5)
    rayburst(o, (0.4, 1.2, 0.3), t, tp, YEL, 1.0, .35)
    return o, cam((0.3, 1.3, 3.4), (0, 0.9, 0), (0.25, 1.2, 2.9), (0, 0.85, 0), k_(t, W_UNTIL, L20), fov=50, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .12 * pulse(t, tp, .12)}
def s37(t):   # then Noodle held up one tiny snowflake: the whole town looks down at him
    o = []; street(o, False)
    nood(o, T(0, 0, 0.6), t, HAM, 0.9, 0.0, True)
    folks(o, [(-1.2, -0.4), (1.2, -0.4), (-0.5, -1.4), (0.6, -1.5), (-1.9, -1.6), (1.9, -1.5)], t, [SHOCK, VSHOCK], seed=80, nod=0.35, yaw=0.0)
    pip(o, 0.0, -0.4, t, SHOCK, dict(nod=0.3, aR=-0.5))
    return o, cam((0.1, 3.2, 5.0), (0, 0.2, 0), (0.1, 2.9, 4.4), (0, 0.2, 0), k_(t, L20, W_FLAKE), fov=48, t=t), DAY, {}
def s38(t):   # ...one tiny snowflake: close, it sparkles
    o = []; street(o, False); nood(o, T(0, 1.8, 0), t, GRIN, 0.9, 0.0, True)
    rayburst(o, (0.42, 2.77, 0.5), t, X('snowflake.') - .1, C('#DFF3FF'), 0.5, .35)
    return o, cam((0.3, 2.5, 2.7), (0.2, 2.35, 0), (0.32, 2.5, 2.3), (0.25, 2.4, 0), k_(t, W_FLAKE, N2), fov=44, t=t), DAY, {}
def s39(t):   # Noodle: "Bro. Mine's smaller."
    return _ncu(t, N2 - .05, L22 - .3, DAY, None, 0.0, True)
def s40(t):   # Noodle had the smallest: the tape next to the snowflake, gold rays
    o = []; street(o, False); nood(o, T(0, 0, 0.3), t, STAR, 0.9, 0.0, True); stick(o, T(-0.5, 0, 0.4), 0.6)
    rayburst(o, (0.0, 1.0, 0.6), t, L22 + .2, GOLD, 1.2, .4)
    return o, cam((0.2, 0.9, 2.6), (0, 0.6, 0.3), (0.15, 0.9, 2.2), (0, 0.6, 0.3), k_(t, L22, W_SO22), fov=48, t=t), DAY, {}
def s41(t):   # so Noodle had to shovel: tiny Noodle with a tiny shovel facing the giant ball
    o = []; street(o, False); bigball(o, BB, 7.0, 0.4, 3, t)
    B = nood(o, T(0, 0, 2.0) @ RY(math.pi), t, HAMFLAT, 0.8); shovel(o, T(0.25, 0.3, 1.7) @ S(0.4), RED)
    folks(o, [(-2.0, 3.2), (2.0, 3.4)], t, [GIRLLAUGH, GRIN], seed=90, yaw=math.pi * 0.85)
    return o, cam((1.0, 1.0, 6.5), (0, 3.0, -8), (0.8, 1.2, 6.0), (0, 3.5, -8), k_(t, W_SO22, L23), fov=56, t=t), DAY, {}
def s42(t):   # but Noodle is a hamster: deadpan, he turns to camera
    return _ncu(t, L23 + 30, L23 + 31, DAY, 'flat', 0.15 * k_(t, L23, W_STUFF))
def s43(t):   # he stuffed all the snow in his cheeks: snow streams into his mouth, cheeks inflate
    o = []; street(o, False); k = 1.3 * k_(t, W_STUFF, L24); B = nood(o, T(0, 1.8, 0), t, HAMSHOUT, 0.6, k)
    for i in range(24):
        u = ((t * 1.8 + i / 24.0) % 1.0); a = i * 2.4
        sph(o, T(math.sin(a) * 3.5 * (1 - u), 2.0 + math.cos(a) * 1.5 * (1 - u) + 0.5 * (1 - u), 0.3 - 1.5 * (1 - u)) @ S(0.12 + 0.2 * (1 - u)), SNOW, 0.2, 0.3, shadow=False)
    return o, cam((0.1, 2.3, 2.8), (0, 2.1, 0), (0.05, 2.3, 3.4), (0, 2.1, 0), k_(t, W_STUFF, L24), fov=46, t=t, shake=0.02), DAY, {}
def s44(t):   # one giant gulp: GULP, cheeks the size of houses
    o = []; street(o, False); k = 1.3 + 0.9 * back(k_(t, L24, L24 + .35)); nood(o, T(0, 1.8, 0), t, VSHOCK, 0.2, k)
    return o, cam((0.1, 2.3, 3.6), (0, 2.1, 0), (0.05, 2.3, 4.0), (0, 2.1, 0), k_(t, L24, W_AND24), fov=48, t=t, shake=0.06 * pulse(t, L24 + .2, .3)), DAY, {'flash': .1 * pulse(t, L24 + .2, .12)}
def s45(t):   # and the whole town was clean: green lawns, the town cheers, snowmen-free
    o = []; bright_town(o, winter=False)
    folks(o, grid(7, 3, 1.6, 1.6, z0=0.5, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.15 * abs(math.sin(t * 9)))
    return o, cam((0, 7.5, 9.5), (0, 1.0, -4), (0, 6.5, 8.6), (0, 1.0, -4), k_(t, W_AND24, W_BUNNY), fov=52, t=t), DAY, {}
def s46(t):   # the bunny saw it first: bunny next to giant-cheeked Noodle, ears shoot up
    o = []; bright_town(o, winter=False); nood(o, T(0.5, 0, 0) @ S(1.3), t, HAMFLAT, 0.2, 2.0)
    ear = k_(t, W_BUNNY + .3, W_BUNNY + .6); bunny(o, T(-1.0, 0, 0.6) @ RY(0.5) @ S(1.4 + 0.2 * ear), t, face=HAM if ear < .5 else SHOCK)
    return o, cam((0.0, 1.6, 4.4), (-0.2, 1.1, 0.2), (0.0, 1.6, 3.8), (-0.2, 1.1, 0.2), k_(t, W_BUNNY, PAT), fov=48, t=t), DAY, {}
def s47(t):   # PATRYK: the bunny screams
    o = []; bright_town(o, winter=False); j = 0.3 * abs(math.sin(t * 11))
    bunny(o, T(0, j, 0) @ S(1.8 + 0.1 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.5 + j, 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.6, 3.8), (0, 1.5, 0), (0, 1.6, 3.2), (0, 1.5, 0), k_(t, PAT, L26), fov=48, t=t, shake=0.05), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s48(t):   # we partied on the clean streets: Milo dances, Noodle with giant cheeks bounces, confetti
    o = []; bright_town(o, winter=False); milo(o, -0.9, 0.4, t, GRIN, dance(t, 0, GRIN), nood=None)
    nood(o, T(1.0, 0.15 * abs(math.sin(t * 9)), 0.4) @ S(1.4), t, STAR, 1.0, 1.4)
    folks(o, grid(6, 2, 1.6, 1.5, z0=-1.5, seed=22), t, [STAR, GRIN, GIRLLAUGH], seed=22, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 6.0, 0), t - L26, n=80, seed=6, spread=8)
    return o, cam((0.3, 2.6, 6.6), (0, 1.8, 0), (0.2, 2.5, 5.8), (0, 1.8, 0), k_(t, L26, W_EVEN), fov=50, t=t), DAY, {}
def s49(t):   # even the potato sang
    o = []; bright_town(o, winter=False); potato(o, T(0, 0, 0), t, 1.0 * (t > X('sang.', L26) - .1))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, W_EVEN, PAPA), fov=48, t=t), DAY, {}
def s50(t):   # papa fritas: potato sings, Noodle (giant cheeks) on his head, crowd dances
    o = []; bright_town(o, winter=False); potato(o, T(0, 0, -1.0), t, 1.0); nood(o, T(0, 3.45 + 0.1 * abs(math.sin(t * 9)), -1.0) @ S(0.8), t, STAR, 1.0, 1.2)
    folks(o, [(-2.0, 0.6), (2.0, 0.6), (-1.2, 1.8), (1.3, 1.9)], t, [STAR, GRIN], seed=60, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.8, 7.8), (0, 2.5, 0), (-0.8, 2.8, 7.0), (0, 2.5, 0), k_(t, PAPA, PAPA + 1.6), fov=50, t=t), DAY, {}
def s51(t):   # wide party
    o = []; bright_town(o, winter=False); potato(o, T(-1.5, 0, -5.0), t, 1.0)
    folks(o, grid(7, 3, 1.6, 1.6, z0=-1.0, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    milo(o, 0.3, 2.0, t, GRIN, dance(t, 1, GRIN), nood=None)
    confetti(o, (0, 6.0, -3), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0.6, 3.0, 7.6), (0.2, 1.9, 0), (0.5, 3.0, 6.9), (0.2, 1.9, 0), k_(t, PAPA + 1.6, L28), fov=52, t=t), DAY, {}
def s52(t):   # now Noodle's cheeks are full forever: Noodle stuck, rolls like a ball, snow puffs out; it starts snowing again
    o = []; street(o); rk = math.sin(t * 3) * 0.3; nood(o, T(0, 0, 0) @ RZ(rk) @ S(1.6), t, HAMFLAT, 0.1, 1.6)
    for i in range(30): sph(o, T(math.sin(i * 7.1) * 2.4, 0.3 + ((i * 0.4 - t * 0.9) % 4.0), math.cos(i * 3.3) * 1.2) @ S(0.04), SNOW, 0.2, 0.5, shadow=False)
    return o, cam((0.2, 1.6, 4.6), (0, 1.3, 0), (0.1, 1.6, 4.0), (0, 1.3, 0), k_(t, L28, W_SO28), fov=50, t=t), DAY, {}
def s53(t):   # so I'm building small again: Milo crouched, a brand-new tiny snowman, smug
    o = []; snowyard(o); sman(o, T(TINY[0], 0, TINY[1]), 0.3 * k_(t, W_SO28, W_SO28 + .6) + 0.01, shades=True, chain=True)
    milo(o, 0.0, 0.0, t, SMUG, dict(kL=0.9, kR=0.9, bounce=-0.35, aL=-1.4, aR=-1.4, eL=0.1, eR=0.1, lean=0.1), nood=None)
    return o, cam((1.3, 0.9, 4.8), (0.4, 1.2, 0.3), (1.2, 0.85, 4.2), (0.45, 1.15, 0.4), k_(t, W_SO28, W_BEC), fov=46, t=t), DAY, {}
def s54(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_SNOW1 - .1, s02), (L2 - .1, s03), (W_ROOF - .08, s04), (W_ALONE - .1, s05), (L3 - .1, s06), (W_GR - .08, s07), (W_TALLER - .08, s08),
        (L4 - .08, s09), (L5 - .08, s10), (L6 - .08, s11), (HU - .08, s12), (HU + 1.3, s13), (L8 - .1, s14), (W_I8 - .08, s15), (N1 - .1, s16),
        (X("That's") - .1, s17), (L10 - .08, s18), (W_GIANT - .08, s19), (L11 - .08, s20), (W_POINT - .08, s21), (W_SMALL2 - .08, s22), (L12 - .08, s23), (W_HUND - .08, s24),
        (L13 - .08, s25), (L14 - .08, s26), (W_FENCE - .05, s27), (W_FROST2 - .05, s28), (L15 - .08, s29), (W_ROLLED - .08, s30), (HEL - .1, s31), (L17 - .1, s32),
        (L18 - .08, s33), (W_AND18 - .08, s34), (L19 - .08, s35), (W_UNTIL - .08, s36), (L20 - .08, s37), (W_FLAKE - .08, s38), (N2 - .1, s39), (L22 - .1, s40),
        (W_SO22 - .08, s41), (L23 - .08, s42), (W_STUFF - .08, s43), (L24 - .08, s44), (W_AND24 - .08, s45), (W_BUNNY - .08, s46), (PAT - .08, s47), (L26 - .08, s48),
        (W_EVEN - .08, s49), (PAPA - .08, s50), (PAPA + 1.6, s51), (L28 - .08, s52), (W_SO28 - .08, s53), (W_BEC - .1, s54)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SMALLEST SNOWMAN', 'SHOVELS IT ALL']
CATCHPHRASE = ['Bro.']
BIG_PHRASES = [['smallest'], ['shovel'], ['alone.'], ['huge.'], ['frosting.'], ['crane.'], ['basketball.'], ['shades.'], ['tape.'], ['Smallest'], ['hundred.'], ['fence.'],
               ['tower,'], ['biggest...'], ['snapped.'], ['snowflake.'], ['cheeks.'], ['gulp,'], ['clean.'], ['sang.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 29
