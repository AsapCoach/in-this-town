"""Episode 27: in this town, whatever you complain about disappears.
Built on the ep022/ep026 model: faces + crowd + hook text and the rule already happening in frame 1 (FIRST_HIT: the kid behind Milo
frowns at his present and it goes POOF at 0.3 s), ~1.2 s shots, no end card, last shot = first shot (loop).
No villain: Milo the player causes the trouble himself. Everybody fakes a smile (Grandma's itchy sweater, burnt cookies, the dog on the
mailman's pants, Dan's fake smile + {huss}); Milo complains: his hot chocolate, his scarf, then the whole winter, then the whole town
(every house gone, everybody in pajamas in an empty field holding forks, {helly}); Noodle: "Complain about the rule."; Milo: "I hate this
rule." -> the rule is gone, the bunny sees it first ({patryk}), everything pops back, the town complains at once, Papa Frita sings.
Ending: now everybody complains... about Milo, so Noodle brought the old rule back, because... -> line 1."""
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
L1 = X('In'); W_COMP1 = X('complain'); W_DIS = X('disappears.'); L2 = X('Say'); W_UGLY = X('ugly,'); W_POOF0 = X('poof...'); W_GONE0 = X('gone', W_POOF0)
L3 = X('So'); W_GR = X('Grandma'); L4 = X('The', W_GR); W_TASTE = X('taste'); L5 = X('The', W_TASTE); W_CHEWS = X('chews'); L6 = X('And', W_CHEWS)
HU = X('Huss!'); L8 = X('But', HU); W_ITS = X("It's", L8); L9 = X('I', W_ITS); W_TOOHOT = X('Too', L9); W_POOF1 = X('Poof.', L9)
N1 = X('Bro.', W_POOF1); W_TALK = X('talking.', N1); L11 = X('This', W_TALK); W_POOF2 = X('Poof.', L11); L12 = X('And', W_POOF2); W_COLD = X('cold!', L12)
W_POOF3 = X('Poof.', W_COLD); L13 = X('The', W_POOF3 + .3); W_SNOWMEN = X('snowmen'); W_SLEDS = X('sleds'); L14 = X('The', W_SLEDS); L15 = X('Then', L14)
W_SMALL = X('small.', L15); W_POOF4 = X('Poof.', W_SMALL); W_GONE4 = X('gone.', W_POOF4); L16 = X('Everybody', W_GONE4); W_HOLD = X('holding', L16)
HEL = X('What', L16); L18 = X('Christmas', HEL); W_AND18 = X('And', L18); N2 = X('Bro.', W_AND18); W_ABOUT = X('about', N2); L20 = X('So', W_ABOUT)
W_I20 = X('I', X('said...', L20)); L21 = X('Poof.', W_I20); L22 = X('The', L21 + .3); PAT = X('Patryk!'); L24 = X('The', PAT); W_EVEN = X('even', L24)
L25 = X('And', W_EVEN); W_TOO25 = X('Too', L25); L26 = X('Even', W_TOO25); PAPA = X('Papa'); L28 = X('But', PAPA); W_ABOUT28 = X('about', L28)
L29 = X('So', W_ABOUT28); W_BEC = X('Because...', L29)
FIRST_HIT = 0.3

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
def gmini(o, x, z, i, t, g=1.0, yaw=0.0, face=HAPPY, arms=0.0, jump=0.0, nod=0.0, lean=0.0, y=0.0, cap=False, fork=False, gift=None, scratch=0.0):
    """kit.mini + nightcap / fork / held present"""
    r = random.Random(i * 31 + 7); sh = C(r.choice(['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38', '#F4F4F6', '#6BD15A']))
    pa = C(r.choice(['#2E3A5A', '#4A4A55', '#7A4D2E', '#24242E', '#3F6FB0'])); ha = C(r.choice(['#4A2E1A', '#1E1E26', '#C7652C', '#F2D16B', '#6B3E1F', '#E4E4EA', '#8E2E4C']))
    if cap: pa = sh = C(r.choice(['#9FC8FF', '#FFB3C8', '#C9F2B0', '#FFE08A', '#D8C2FF']))        # pajamas
    s = r.uniform(0.94, 1.1) * g
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, pa, 0.08, 0.25)
        a = -2.75 * arms + sw * (1 - arms)
        if gift is not None: a = -1.1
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
WINTER_OFF = W_POOF3 + .12; HOUSES_OFF = W_POOF4 + .12; BACK_ON = L24 + .1
def field(o):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
def town(o, t, mk=False, sp=True):
    """the town in its current state: winter until Milo complains about the cold, houses until he complains about the town"""
    if HOUSES_OFF <= t < BACK_ON: field(o); return
    winter = not (WINTER_OFF <= t < BACK_ON)
    bright_town(o, winter=winter)
    if winter and sp: snowpiles(o)
    if mk: market(o)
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

# ================= shots
P1 = grid(7, 4, 1.6, 1.6, z0=-3.0, seed=3)
def s01(t):   # FRAME 1: Milo's big face, a smiling crowd holding presents; at 0.3 s the kid behind him frowns and his present goes POOF
    o = []; town(o, t); folks(o, P1[2:], t, gift=1)
    face = WINCE if t < FIRST_HIT else SHOCK
    P = dict(aL=-1.1, aR=-1.1, eL=0.4, eR=0.4) if t < FIRST_HIT else dict(aL=-1.3, aR=-1.3, sL=0.3, sR=0.3)
    guy(o, 'kidb', -1.1, -1.2, t, face, P, yaw=0.3)
    if t < FIRST_HIT: present(o, T(-0.95, 1.05, -0.65), 0.26, C('#8A8A50'), C('#6B4A2A'))
    poof(o, (-0.95, 1.3, -0.6), t, FIRST_HIT, 1.2)
    milo(o, 0.35, 0.8, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0, sc=True)
    return o, cam((0.4, 3.0, 5.9), (0.25, 2.55, 0), (0.35, 2.85, 5.1), (0.25, 2.5, 0), k_(t, -0.2, 1.0), fov=48, t=t), DAY, {}
def s02(t):   # whatever you complain about: a girl frowns at her present... POOF at "disappears"
    o = []; town(o, t); folks(o, grid(6, 2, 1.7, 1.6, z0=-3.2, seed=5), t, seed=5, gift=1)
    tp = W_DIS + .1; P = dict(aL=-1.1, aR=-1.1, eL=0.4, eR=0.4) if t < tp else dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4)
    guy(o, 'kidg', 0, 0, t, SIDEEYE if t < tp else VSHOCK if False else SHOCK, P)
    if t < tp: present(o, T(0.0, 1.0, 0.6), 0.28, C('#8A8A50'), C('#6B4A2A'))
    poof(o, (0, 1.3, 0.65), t, tp, 1.2)
    return o, cam((0.3, 2.4, 5.0), (0, 1.75, 0), (0.2, 2.3, 4.3), (0, 1.8, 0), k_(t, W_COMP1, L2), fov=46, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s03(t):   # say your present is ugly: Milo looks at an ugly green-brown box
    o = []; town(o, t); folks(o, grid(5, 2, 1.8, 1.6, z0=-3.0, seed=7), t, seed=7, gift=1)
    milo(o, 0, 0, t, SIDEEYE if t < W_UGLY else WINCE, dict(aL=-1.1, aR=-1.1, eL=0.4, eR=0.4), nood=HAM, sc=True)
    if t < W_POOF0 + .1: present(o, T(0.0, 1.0, 0.62), 0.28, C('#8A8A50'), C('#6B4A2A'))
    return o, close((0, 0), 4.2, 3.4, k_(t, L2, W_POOF0), t, h=1.9), DAY, {}
def s04(t):   # ...and POOF: the present is gone, Milo's empty hands
    o = []; town(o, t); folks(o, grid(5, 2, 1.8, 1.6, z0=-3.0, seed=7), t, seed=7, gift=1)
    tp = W_POOF0 + .05; milo(o, 0, 0, t, SHOCK, dict(aL=-1.1, aR=-1.1, eL=0.4, eR=0.4) if t < tp + .3 else dict(aL=-2.5, aR=-2.5, sL=.35, sR=.35), nood=SCARED, sc=True)
    if t < tp: present(o, T(0.0, 1.0, 0.62), 0.28, C('#8A8A50'), C('#6B4A2A'))
    poof(o, (0, 1.3, 0.65), t, tp, 1.4)
    return o, cam((0.2, 1.9, 3.4), (0, 1.5, 0.3), (0.1, 1.9, 3.0), (0, 1.5, 0.3), k_(t, W_POOF0, W_GONE0), fov=50, t=t, shake=0.06 * pulse(t, tp, .3)), DAY, {'flash': .25 * pulse(t, tp, .12)}
def s05(t):   # ...gone forever: overhead, the whole street hugs its presents
    o = []; town(o, t); folks(o, grid(8, 5, 1.6, 1.55, z0=1.5, seed=9), t, seed=9, gift=1)
    return o, cam((0, 10.0, 9.5), (0, 1.0, -2.0), (0, 8.6, 8.0), (0, 1.0, -2.0), k_(t, W_GONE0 - .2, L3), fov=50, t=t), DAY, {}
def s06(t):   # so nobody complains: a row of huge fake smiles
    o = []; town(o, t)
    for i, x in enumerate((-1.3, 0.0, 1.3)): gmini(o, x, -0.4 * abs(x), i + 120, t, face=[GRIN, STAR, GIRLLAUGH][i], nod=0.05 * math.sin(t * 8 + i))
    return o, cam((0, 2.3, 4.6), (0, 2.15, 0), (0, 2.3, 4.0), (0, 2.15, 0), k_(t, L3, W_GR), fov=48, t=t), DAY, {}
def s07(t):   # Grandma loves her itchy sweater: she scratches like crazy but grins
    o = []; town(o, t); s = math.sin(t * 22)
    P = dict(aR=-2.4 + 0.3 * s, eR=1.6, sR=-0.3, aL=-0.9 - 0.3 * s, eL=1.4, sL=-0.35, tilt=0.06 * s)
    guy(o, 'granny', 0, 0, t, GRIN, P); sweater(o, T(0, 0, 0))
    return o, cam((0.2, 2.2, 4.6), (0, 1.9, 0), (0.1, 2.2, 3.9), (0, 1.95, 0), k_(t, W_GR, L4), fov=48, t=t, shake=0.02), DAY, {}
def s08(t):   # the baker eats his burnt cookies, smoke rises
    o = []; town(o, t, mk=True); P = dict(aL=-1.2, eL=0.6, aR=-1.9 * (0.5 + 0.5 * math.sin(t * 7)), eR=1.8)
    Hd = guy(o, 'baker', 0, 0, t, GRIN if t < W_TASTE else STAR, P); chefhat(o, Hd)
    box(o, T(-0.55, 1.25, 0.55), 0.45, 0.03, 0.3, C('#C9CED8'), 0.02, 0.8)
    for k in range(5): cyl(o, T(-0.8 + 0.13 * k, 1.3, 0.5 + 0.12 * (k % 2)) @ S(0.1, 0.03, 0.1), BURNT, 0.2)
    for k in range(4): sph(o, T(-0.55 + 0.1 * math.sin(t * 3 + k), 1.5 + ((t * 0.6 + k * 0.25) % 1.0), 0.55) @ S(0.09 + 0.05 * k), C('#55555E'), 0.1, shadow=False)
    return o, cam((0.2, 2.2, 4.8), (-0.2, 1.9, 0), (0.1, 2.2, 4.1), (-0.2, 1.95, 0), k_(t, L4, L5), fov=48, t=t), DAY, {}
def s09(t):   # the mailman smiles while the dog chews his pants
    o = []; town(o, t); Hd = guy(o, 'mail', 0, 0, t, GRIN, dict(lL=0.3 * math.sin(t * 9), aL=-0.3)); mailcap(o, Hd)
    dog(o, T(0.25, 0, 1.05) @ RY(math.pi), t, C('#C68642'), ANGRY, tug=1.0 if t > W_CHEWS else 0.0)
    return o, cam((1.6, 2.0, 5.2), (0, 1.4, 0.3), (1.3, 2.0, 4.5), (0, 1.45, 0.3), k_(t, L5, W_CHEWS), fov=48, t=t), DAY, {}
def s10(t):   # ...chews his pants: low close on the dog tugging the trouser leg
    o = []; town(o, t); guy(o, 'mail', 0, 0, t, GRIN, dict(lL=0.35 * math.sin(t * 9)))
    dog(o, T(0.25, 0, 1.05) @ RY(math.pi), t, C('#C68642'), ANGRY, tug=1.0)
    return o, cam((1.7, 0.8, 2.8), (0.1, 0.8, 0.6), (1.5, 0.85, 2.4), (0.1, 0.85, 0.6), k_(t, W_CHEWS, L6), fov=50, t=t, shake=0.02), DAY, {}
def s11(t):   # Dan dribbles through the snow with a big fake smile
    o = []; town(o, t); per = 0.45; x = -1.0 + 0.9 * (t - L6)
    guy(o, 'dan', x, 0, t, GRIN, {**walk(t, 7, .3), 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'lean': 0.1}, yaw=0.5)
    ballp(o, (x + 0.85, drib(t, per), 0.4))
    return o, cam((x + 0.6, 2.1, 4.6), (x, 1.8, 0), (x + 0.4, 2.1, 4.0), (x, 1.85, 0), k_(t, L6, HU), fov=48, t=t), DAY, {}
def s12(t):   # huss: low angle Dan dribbling, the crowd bounces with fake smiles
    o = []; town(o, t); per = 0.45
    guy(o, 'dan', 0, 0, t, GRIN if (t / per) % 2 < 1 else STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3})
    ballp(o, (0.8, drib(t, per), 0.5))
    folks(o, grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9), t, seed=9, arms=1.0, jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 4.8), (0.1, 1.9, 0), (0.6, 0.8, 4.3), (0.1, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s13(t):   # huss from above: the whole street dribbles, grinning
    o = []; town(o, t); per = 0.45; sp = grid(6, 5, 1.9, 1.8, z0=1, seed=9)
    for i, (x, z) in enumerate(sp):
        gmini(o, x, z, i, t, face=SMILE[i % 4], arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.4)
        ballp(o, (x + 0.75, drib(t, per), z + 0.4))
    return o, cam((0, 11, 8.5), (0, 0.8, -1.8), (0, 9.5, 7.5), (0, 0.8, -1.8), k_(t, HU + 1.3, L8), fov=52, t=t), DAY, {}
def s14(t):   # but players complain: Milo struts through the market already (moving shot, no pause)
    o = []; town(o, t, mk=True); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), **CUPP}, nood=HAM, sc=True, cup=True)
    folks(o, [(-1.8, z - 1.5), (1.9, z - 2.6), (-1.6, z - 4.0)], t, seed=30, yaw=0.0)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_ITS), fov=50, t=t), DAY, {}
def s15(t):   # it's part of the drip: low angle, finger gun, shades, chain
    o = []; town(o, t, mk=True); milo(o, 0, 0, t, SMUG, dict(aL=-1.5, eL=0.1, sL=-0.2, lean=-0.06, **CUPP), nood=HAM, sc=True, cup=True)
    return o, cam((-0.4, 1.0, 4.6), (0.1, 2.2, 0), (0.3, 1.1, 4.0), (0.1, 2.25, 0), k_(t, W_ITS, L9), fov=48, t=t), DUSK, {}
def s16(t):   # I walked into the market with my hot chocolate (stalls, lights, the big tree)
    o = []; town(o, t, mk=True); z = 2.5 - 1.4 * (t - L9)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .4), **CUPP}, nood=HAM, sc=True, cup=True, yaw=math.pi)
    folks(o, [(-1.6, -3.0), (1.5, -4.2), (-1.2, -7.2), (1.4, -8.4)], t, seed=40)
    return o, cam((1.2, 3.0, z + 5.4), (0, 1.6, z - 4), (1.0, 3.2, z + 5.0), (0, 1.8, z - 4), k_(t, L9, W_TOOHOT), fov=52, t=t), DAY, {}
def s17(t):   # too hot: close, Milo sips and makes a face
    o = []; town(o, t, mk=True); sip = k_(t, W_TOOHOT - .3, W_TOOHOT)
    milo(o, 0, 0, t, YELL if t > W_TOOHOT else SMUG, dict(aR=-0.9 - 0.9 * sip, eR=1.1 + 0.8 * sip, sR=0.05), nood=HAM, sc=True, cup=True)
    return o, close((0, 0), 3.4, 3.0, k_(t, W_TOOHOT - .2, W_POOF1), t, h=2.05, shake=0.04 * pulse(t, W_TOOHOT, .3)), DAY, {}
def s18(t):   # POOF: the mug vanishes from his hand
    o = []; town(o, t, mk=True); tp = W_POOF1 + .03; P = dict(aR=-1.5, eR=1.6, sR=0.05)
    milo(o, 0, 0, t, SHOCK, P, nood=SCARED if t > tp else HAM, sc=True, cup=t < tp)
    poof(o, (0.45, 1.65, 0.55), t, tp, 0.9)
    return o, close((0, 0), 3.0, 2.7, k_(t, W_POOF1, N1), t, h=1.9, yaw=0.2), DAY, {'flash': .2 * pulse(t, tp, .12)}
def s19(t):   # Noodle: Bro. Stop talking.
    o = []; town(o, t, mk=True); return ncu(o, t, N1, W_TALK + .3, DAY)
def s20(t):   # ...Noodle on his shoulder shushes him, Milo ignores it
    o = []; town(o, t, mk=True); milo(o, 0, 0, t, SMUG, dict(aL=-0.2), nood=HAMSHOUT if talking(t, W_TALK, W_TALK + .4) else HAMFLAT, narms=1.0, sc=True)
    return o, cam((0.9, 2.2, 3.4), (0.4, 2.1, 0), (0.6, 2.3, 4.0), (0.4, 2.1, 0), k_(t, W_TALK, L11), fov=46, t=t), DAY, {}
def s21(t):   # this scarf is itchy: Milo scratches at the scarf
    o = []; town(o, t, mk=True); s = math.sin(t * 22)
    milo(o, 0, 0, t, WINCE, dict(aR=-2.3 + 0.2 * s, eR=1.8, sR=-0.35), nood=HAM, sc=t < W_POOF2 + .03)
    poof(o, (0, 1.95, 0.3), t, W_POOF2 + .03, 0.9)
    return o, close((0, 0), 3.3, 2.9, k_(t, L11, W_POOF2 + .4), t, h=2.0, shake=0.04 * pulse(t, W_POOF2, .3)), DAY, {'flash': .2 * pulse(t, W_POOF2 + .03, .12)}
def s22(t):   # my scarf was gone: Milo feels his bare neck, it starts to snow
    o = []; town(o, t, mk=True); milo(o, 0, 0, t, SHOCK, dict(aL=-2.0, eL=1.9, sL=-0.35, aR=-2.0, eR=1.9, sR=-0.35), nood=SCARED)
    for i in range(30): sph(o, T(math.sin(i * 7.1) * 2.5, 0.3 + ((i * 0.4 - t * 0.8) % 4.0), math.cos(i * 3.3) * 1.5) @ S(0.035), SNOW, 0.2, 0.5, shadow=False)
    return o, close((0, 0), 4.0, 3.4, k_(t, W_POOF2 + .2, L12), t, h=2.0), DAY, {}
def s23(t):   # and it's way too cold! Milo shivers and yells at the sky
    o = []; town(o, t, mk=True); sh = 0.03 * math.sin(t * 50)
    milo(o, 0, 0, t, YELL if t > W_COLD - .1 else WINCE, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3, tilt=sh, nod=-0.25), nood=SCARED)
    for i in range(40): sph(o, T(math.sin(i * 7.1) * 3.0, 0.3 + ((i * 0.4 - t * 0.9) % 5.0), math.cos(i * 3.3) * 2.0) @ S(0.04), SNOW, 0.2, 0.5, shadow=False)
    return o, cam((0.3, 1.3, 4.2), (0, 2.3, 0), (0.2, 1.2, 3.6), (0, 2.4, 0), k_(t, L12, W_POOF3), fov=50, t=t, shake=0.04), DAY, {}
def s24(t):   # POOF: the whole winter is gone (wide street; snow, roofs and pines change in one flash)
    o = []; town(o, t, mk=True); milo(o, 0, 2.0, t, SHOCK, dict(aL=-0.5, aR=-0.5), nood=SCARED)
    if t < WINTER_OFF + .5:
        for i, (x, z) in enumerate(((-5, -3), (5, -6), (-5, -9), (5, -1), (-5, 2), (5, -12), (0, -8))): poof(o, (x, 1.5, z), t, WINTER_OFF - .05 + 0.03 * i, 2.5)
    return o, cam((0.4, 4.2, 12.5), (0, 1.8, -3), (0.3, 4.6, 11.5), (0, 1.8, -3), k_(t, W_POOF3, L13), fov=52, t=t, shake=0.06 * pulse(t, WINTER_OFF, .4)), GREENDAY, {'flash': .35 * pulse(t, WINTER_OFF, .15)}
def s25(t):   # the snow vanished: green lawns, kids in winter coats sweating
    o = []; town(o, t); folks(o, grid(6, 3, 1.7, 1.6, z0=0.0, seed=11), t, MAD, seed=11)
    return o, cam((0, 7.5, 9.0), (0, 1.0, -2.0), (0, 6.5, 8.0), (0, 1.0, -2.0), k_(t, L13, W_SNOWMEN), fov=50, t=t), GREENDAY, {}
def s26(t):   # the snowmen melted: a snowman sinks into a puddle, a kid cries
    o = []; town(o, t); snowman(o, T(-0.7, 0, 0), cl((t - W_SNOWMEN) / 0.6), t); gmini(o, 1.2, 0.3, 77, t, face=CRY, yaw=-0.5, nod=0.2)
    return o, cam((0.6, 2.0, 5.2), (0, 1.2, 0), (0.5, 1.8, 4.6), (0, 1.0, 0), k_(t, W_SNOWMEN, W_SLEDS), fov=48, t=t), GREENDAY, {}
def s27(t):   # the sleds sat on grass: two kids on sleds, stuck on the green lawn
    o = []; town(o, t)
    for i, x in enumerate((-0.9, 0.9)):
        sled(o, T(x, 0, 0), [RED, BLUE][i]); gmini(o, x, 0.0, 80 + i, t, face=SIDEEYE if i else WINCE, y=-0.3, lean=0.2 * math.sin(t * 6 + i), arms=0.3)
    return o, cam((0.4, 2.3, 5.0), (0, 1.0, 0), (0.3, 2.1, 4.4), (0, 1.0, 0), k_(t, W_SLEDS, L14), fov=48, t=t), GREENDAY, {}
def s28(t):   # the whole town stared at me: everybody turns their head, the camera pushes in on the angry stares
    o = []; town(o, t); turn = k_(t, L14, L14 + .4)
    for i, (x, z) in enumerate(grid(7, 4, 1.4, 1.5, z0=-1.0, seed=13)):
        gmini(o, x, z, i + 130, t, face=MAD[i % 2 * 2] if turn > .5 else HAPPY, yaw=(1 - turn) * (1.4 if i % 2 else -1.4) + 0.15 * math.sin(i))
    return o, cam((0, 2.6, 6.0), (0, 2.1, -1.0), (0, 2.4, 4.4), (0, 2.1, -1.0), k_(t, L14, L15), fov=48, t=t), GREENDAY, {}
def s29(t):   # then I said this town is too small: Milo shrugs, too smooth
    o = []; town(o, t); milo(o, 0, 0, t, SMUG if t < W_SMALL else GRIN, dict(sL=0.5, sR=0.5, eL=1.4, eR=1.4, aL=-0.4, aR=-0.4, tilt=0.08), nood=SCARED)
    folks(o, grid(5, 2, 1.7, 1.5, z0=-2.5, seed=14), t, MAD, seed=14)
    return o, close((0, 0), 4.0, 3.2, k_(t, L15, W_POOF4), t, h=2.0), GREENDAY, {}
HOUSES = [(s * 7.3, k * 5.6) for k in range(-5, 2) for s in (-1, 1)]
def s30(t):   # POOF: every house is gone, one by one, too fast to follow
    o = []; town(o, t)
    folks(o, grid(6, 3, 1.6, 1.6, z0=2.0, seed=15), t, MAD if t < HOUSES_OFF else [SHOCK, VSHOCK if False else SHOCK, SCARED, WINCE], seed=15)
    for i, (x, z) in enumerate(HOUSES): poof(o, (x, 2.2, z), t, HOUSES_OFF - .05 + 0.025 * i, 3.2, 0.55)
    return o, cam((0.3, 6.0, 15.0), (0, 2.0, -5), (0.2, 6.6, 14.0), (0, 2.0, -5), k_(t, W_POOF4, W_GONE4), fov=54, t=t, shake=0.07 * pulse(t, HOUSES_OFF, .5)), DAY, {'flash': .35 * pulse(t, HOUSES_OFF, .15)}
def s31(t):   # ...gone: overhead, an empty green field, the townsfolk in a lost little group
    o = []; town(o, t); folks(o, grid(6, 4, 1.6, 1.6, z0=2.0, seed=15), t, [SHOCK, SCARED, WINCE, SIDEEYE], seed=15, cap=True)
    milo(o, 0, 5.0, t, SHOCK, {}, nood=SCARED)
    return o, cam((0, 16, 14), (0, 0, -1), (0, 18, 15), (0, 0, -1), k_(t, W_GONE4 - .3, L16), fov=50, t=t), DAY, {}
def s32(t):   # everybody stood in an empty field in pajamas
    o = []; town(o, t); folks(o, grid(7, 3, 1.5, 1.6, z0=0.0, seed=16), t, [SIDEEYE, WINCE, SHOCK, SCARED], seed=16, cap=True, fork=True)
    return o, cam((0.0, 2.4, 6.5), (0, 1.9, -1.2), (0, 2.3, 5.6), (0, 1.9, -1.2), k_(t, L16, W_HOLD), fov=48, t=t), DAY, {}
def s33(t):   # ...holding forks: Grandma in a nightcap with a fork, blinking
    o = []; town(o, t); P = dict(aR=-1.2, eR=1.0)
    Hd = guy(o, 'granny', 0, 0, t, SIDEEYE, P)
    cone(o, Hd @ T(0, 0.55, -0.05) @ RX(-0.35) @ S(0.38, 0.6, 0.38), C('#B45CFF'), 0.3); sph(o, Hd @ T(0, 1.0, -0.34) @ S(0.1), SNOW, 0.3)
    M = hand_mat(T(0, 0, 0), 'granny', {**idle(t, 0), **P}, 1)
    box(o, M @ T(0, 0.12, 0.1) @ RX(-1.2) @ T(0, 0.25, 0), 0.03, 0.28, 0.03, C('#C9CED8'), 0.01, 0.9)
    return o, close((0, 0), 3.6, 3.1, k_(t, W_HOLD, HEL), t, h=2.0, yaw=-0.25), DAY, {}
def s34(t):   # {helly}
    o = []; field(o); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L18), fov=44, t=t, sway=0), DAY, HELLY
def s35(t):   # Christmas Eve. No houses. No snow. Milo alone in the empty field at dusk
    o = []; field(o); milo(o, 0, 0, t, SAD, dict(aL=-0.2, aR=-0.2, nod=0.25), nood=HAMFLAT)
    return o, cam((0.5, 1.6, 7.5), (0, 1.6, 0), (0.3, 1.6, 6.2), (0, 1.5, 0), k_(t, L18, W_AND18), fov=48, t=t), GLOOM, {'sat': 0.75}
def s36(t):   # and everybody was mad at me: low, the angry pajama crowd closes in
    o = []; field(o); m = k_(t, W_AND18, N2)
    for i, (x, z) in enumerate(grid(6, 3, 1.4, 1.5, z0=-1.5 + 1.0 * m, seed=17)): gmini(o, x, z, i + 150, t, face=[ANGRY, YELL][i % 2], cap=True, fork=True, arms=0.15)
    milo(o, 1.5, 3.4, t, SAD, {}, yaw=math.pi + 0.4, nood=None)
    return o, cam((0.4, 0.9, 7.5), (0, 2.0, 0), (0.3, 0.9, 6.8), (0, 2.1, 0), k_(t, W_AND18, N2), fov=52, t=t), GLOOM, {'sat': 0.8}
def s37(t):   # Noodle: Bro. Complain about...
    o = []; field(o); return ncu(o, t, N2, W_ABOUT, GLOOM, d0=2.2, d1=1.75)
def s38(t):   # ...the rule: Noodle on Milo's shoulder points at a big rule scroll in the sky
    o = []; field(o); milo(o, 0, 0, t, SIDEEYE, dict(aL=-0.2), nood=HAMSHOUT if talking(t, W_ABOUT, L20 - .2) else HAM, narms=1.0, sc=False)
    scroll(o, T(-1.6, 4.0, -2.5) @ RZ(0.05 * math.sin(t * 2)), 1.0)
    return o, cam((1.4, 2.0, 4.8), (-0.3, 2.6, -0.5), (1.2, 2.1, 4.2), (-0.4, 2.8, -0.8), k_(t, W_ABOUT, L20), fov=50, t=t), GLOOM, {}
def s39(t):   # so I took a deep breath...: Milo's chest puffs up, eyes shut
    o = []; field(o); br = k_(t, X('breath', L20) - .2, X('said...', L20))
    milo(o, 0, 0, t, SIDEEYE if br < .5 else DETER, dict(aL=-0.3 - 0.4 * br, aR=-0.3 - 0.4 * br, sL=0.2 * br, sR=0.2 * br, nod=-0.15 * br, squash=1 + 0.05 * br), nood=SCARED)
    return o, close((0, 0), 3.8, 3.0, k_(t, L20, W_I20), t, h=2.05), GLOOM, {}
def s40(t):   # I hate this rule. (the scroll behind him; low, push in)
    o = []; field(o); milo(o, 0, 0, t, YELL, dict(aR=-2.7, eR=0.2, aL=-0.4), nood=SCARED)
    scroll(o, T(0.5, 4.6, -3.0), 1.0)
    return o, cam((-0.6, 1.0, 5.0), (0.1, 2.6, 0), (-0.4, 1.1, 4.0), (0.1, 2.7, 0), k_(t, W_I20, L21), fov=52, t=t, shake=0.05 * pulse(t, X('rule.', W_I20), .3)), GLOOM, {}
def s41(t):   # POOF: the rule scroll is gone in a golden burst
    o = []; field(o); tp = L21 + .03
    if t < tp: scroll(o, T(0, 3.2, 0), 1.0)
    poof(o, (0, 3.2, 0), t, tp, 3.0, 0.6); rayburst(o, (0, 3.2, 0.2), t, tp, GOLD, 4.0, 0.5)
    folks(o, grid(6, 1, 1.6, 1.5, z0=-1.5, seed=18), t, [SHOCK, SCARED], seed=18, cap=True, arms=0.2)
    return o, cam((0, 2.2, 8.0), (0, 2.7, 0), (0, 2.2, 7.0), (0, 2.8, 0), k_(t, L21, L22), fov=50, t=t, shake=0.07 * pulse(t, tp, .4)), DUSK, {'flash': .45 * pulse(t, tp, .15)}
def s42(t):   # the bunny saw it first: ears shoot up
    o = []; field(o); ear = k_(t, L22 + .2, L22 + .5)
    bunny(o, T(0, 0, 0) @ S(1.6 + 0.2 * ear), t, face=HAM if ear < .5 else SHOCK)
    return o, cam((0.2, 1.4, 4.2), (0, 1.3, 0), (0.1, 1.4, 3.6), (0, 1.4, 0), k_(t, L22, PAT), fov=46, t=t), DUSK, {}
def s43(t):   # PATRYK: the bunny screams, rays
    o = []; field(o); j = 0.3 * abs(math.sin(t * 11))
    bunny(o, T(0, j, 0) @ S(1.8 + 0.1 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.5 + j, 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.6, 3.8), (0, 1.5, 0), (0, 1.6, 3.2), (0, 1.5, 0), k_(t, PAT, L24), fov=48, t=t, shake=0.05), DUSK, {'flash': .4 * pulse(t, PAT, .15)}
def s44(t):   # the houses, the snow, the market popped back: wide, every house pops in with a puff
    o = []; town(o, t, mk=True)
    for i, (x, z) in enumerate(HOUSES): poof(o, (x, 2.2, z), t, BACK_ON - .05 + 0.02 * i, 3.0, 0.5)
    folks(o, grid(6, 3, 1.6, 1.6, z0=2.0, seed=15), t, [STAR, GRIN, SHOCK], seed=15, cap=True, arms=1.0, jump=0.15 * abs(math.sin(t * 9)))
    return o, cam((0.3, 6.0, 15.0), (0, 2.0, -5), (0.2, 5.4, 13.5), (0, 2.0, -5), k_(t, L24, W_EVEN), fov=54, t=t, shake=0.05 * pulse(t, BACK_ON, .4)), DAY, {'flash': .3 * pulse(t, BACK_ON, .15)}
def s45(t):   # ...even my scarf popped back
    o = []; town(o, t, mk=True); tp = X('popped', W_EVEN) + .05
    milo(o, 0, 0, t, STAR if t > tp else SHOCK, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3) if t > tp else {}, nood=STAR if t > tp else HAM, narms=1.0, sc=t > tp)
    poof(o, (0, 1.95, 0.3), t, tp, 0.9)
    return o, close((0, 0), 3.6, 3.0, k_(t, W_EVEN, L25), t, h=2.05), DAY, {'flash': .15 * pulse(t, tp, .12)}
def s46(t):   # and the whole town complained at once: everybody yells, arms up
    o = []; town(o, t, mk=True)
    folks(o, grid(7, 4, 1.5, 1.5, z0=0.5, seed=19), t, [YELL, ANGRY, WINCE, YELL], seed=19, arms=1.0, jump=0.08 * abs(math.sin(t * 12)))
    return o, cam((0, 3.4, 8.6), (0, 2.0, -1.5), (0, 3.0, 7.4), (0, 2.0, -1.5), k_(t, L25, W_TOO25), fov=50, t=t, shake=0.04), DAY, {}
def s47(t):   # too cold! my sweater itches! Grandma yells and scratches, happy to complain
    o = []; town(o, t, mk=True); s = math.sin(t * 22)
    P = dict(aR=-2.4 + 0.3 * s, eR=1.6, sR=-0.3, aL=-2.6, eL=0.2, sL=0.3)
    guy(o, 'granny', 0, 0, t, YELL, P); sweater(o, T(0, 0, 0))
    return o, close((0, 0), 3.8, 3.1, k_(t, W_TOO25, L26), t, h=2.0, shake=0.03), DAY, {}
def s48(t):   # even the potato started singing (in the middle of the market)
    o = []; town(o, t, mk=True); potato(o, T(0, 0, 0), t, 1.0 * (t > X('started', L26)))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, L26, PAPA), fov=48, t=t), DAY, {}
def s49(t):   # papa fritas: the potato sings, the market dances, confetti
    o = []; town(o, t, mk=True); potato(o, T(0, 0, -1.0), t, 1.0)
    folks(o, [(-2.0, 0.6), (2.0, 0.6), (-1.2, 1.8), (1.3, 1.9)], t, [STAR, GRIN], seed=60, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.6, 7.6), (0, 2.2, 0), (-0.8, 2.6, 6.8), (0, 2.2, 0), k_(t, PAPA, PAPA + 1.45), fov=50, t=t), DAY, {}
def s50(t):   # wide: the whole market dances around the potato, Milo and Noodle in front
    o = []; town(o, t, mk=True); potato(o, T(0, 0, -3.0), t, 1.0)
    folks(o, grid(7, 3, 1.6, 1.6, z0=0.5, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    milo(o, 0, 3.2, t, STAR, dance(t, 0, STAR), nood=STAR, narms=1.0, sc=True)
    confetti(o, (0, 6.0, -1), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0, 4.0, 10.5), (0, 2.0, 0), (0, 4.4, 9.5), (0, 2.2, 0), k_(t, PAPA + 1.45, L28), fov=52, t=t), DAY, {}
def s51(t):   # but now everybody complains... about me: the crowd surrounds Milo, pointing and yelling
    o = []; town(o, t, mk=True); sp = [(math.cos(a) * 2.1, math.sin(a) * 2.1 - 0.4) for a in [math.pi * (0.95 + 0.11 * i) for i in range(10)]]
    for i, (x, z) in enumerate(sp): gmini(o, x, z, i + 170, t, face=[YELL, ANGRY][i % 2], yaw=math.atan2(-x, -(z + 0.4)), arms=0.45, jump=0.05 * abs(math.sin(t * 12 + i)))
    milo(o, 0, -0.4, t, SHOCK if t < W_ABOUT28 else WINCE, dict(aL=-0.4, aR=-0.4), nood=SCARED, sc=True)
    return o, cam((0, 3.2, 5.2), (0, 1.9, -0.6), (0, 3.6, 4.6), (0, 1.9, -0.6), k_(t, L28, W_ABOUT28), fov=52, t=t), DAY, {}
def s52(t):   # ...about me: Milo close, everyone yells at him from all sides
    o = []; town(o, t, mk=True); milo(o, 0, 0, t, WINCE, dict(aL=-2.0, eL=1.9, sL=-0.35, aR=-2.0, eR=1.9, sR=-0.35), nood=SCARED, sc=True)
    for i, x in enumerate((-1.4, 1.4)): gmini(o, x, -0.6, 180 + i, t, face=YELL, yaw=-0.6 * (1 if x > 0 else -1), arms=0.45)
    return o, close((0, 0), 3.8, 3.2, k_(t, W_ABOUT28, L29), t, h=2.05, shake=0.04), DAY, {}
def s53(t):   # so Noodle brought the old rule back: Noodle holds the scroll up, smug
    o = []; town(o, t, mk=True); noodle(o, T(0, 0, 0.3) @ S(1.4), {'face': SMUG if False else HAMFLAT, 'arms': 1.0}, t=t)
    k = back(cl((t - X('brought', L29)) / 0.5)); scroll(o, T(0, 1.4 + 0.6 * k, 0.6) @ S(0.25 + 0.3 * k), 1.0)
    milo(o, 1.4, -0.8, t, SHOCK, dict(aL=-0.4), nood=None, yaw=-0.5, sc=True)
    return o, cam((-0.3, 1.6, 5.4), (0.3, 1.7, 0), (-0.2, 1.5, 4.6), (0.3, 1.7, 0), k_(t, L29, W_BEC), fov=48, t=t), DUSK, {}
def s54(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_COMP1 - .1, s02), (L2 - .08, s03), (W_POOF0 - .1, s04), (W_GONE0 - .1, s05), (L3 - .08, s06), (W_GR - .08, s07), (L4 - .08, s08),
        (L5 - .08, s09), (W_CHEWS - .08, s10), (L6 - .08, s11), (HU - .08, s12), (HU + 1.3, s13), (L8 - .1, s14), (W_ITS - .08, s15), (L9 - .08, s16),
        (W_TOOHOT - .25, s17), (W_POOF1 - .05, s18), (N1 - .1, s19), (W_TALK - .05, s20), (L11 - .08, s21), (W_POOF2 + .35, s22), (L12 - .08, s23),
        (W_POOF3 - .05, s24), (L13 - .08, s25), (W_SNOWMEN - .08, s26), (W_SLEDS - .08, s27), (L14 - .08, s28), (L15 - .08, s29), (W_POOF4 - .05, s30),
        (W_GONE4 - .1, s31), (L16 - .08, s32), (W_HOLD - .08, s33), (HEL - .1, s34), (L18 - .1, s35), (W_AND18 - .08, s36), (N2 - .1, s37), (W_ABOUT - .08, s38),
        (L20 - .08, s39), (W_I20 - .08, s40), (L21 - .05, s41), (L22 - .08, s42), (PAT - .08, s43), (L24 - .08, s44), (W_EVEN - .08, s45), (L25 - .08, s46),
        (W_TOO25 - .08, s47), (L26 - .08, s48), (PAPA - .08, s49), (PAPA + 1.45, s50), (L28 - .08, s51), (W_ABOUT28 - .08, s52), (L29 - .08, s53), (W_BEC - .1, s54)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['COMPLAIN ONCE', "IT'S GONE"]
CATCHPHRASE = ['Bro.']
BIG_PHRASES = [['disappears.'], ['poof...'], ['Poof.'], ['sweater.'], ['amazing.'], ['pants.'], ['smile.'], ['drip.'], ['Gone.'], ['itchy.'], ['cold!'], ['winter'],
               ['melted.'], ['grass.'], ['small.'], ['gone.'], ['forks.'], ['mad'], ['rule.'], ['back.'], ['itches!'], ['singing.'], ['me.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 27
