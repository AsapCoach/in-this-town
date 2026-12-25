"""Episode 30 (Christmas Day, the town park): in this town, whatever you put down, anybody can take.
ep022/ep029 model: frame 1 = Milo big face + the town clutching their stuff + HOOK; FIRST_HIT 0.3 s: the kid behind Milo puts his present
down and it is snatched away. Nobody puts anything down (Grandma sleeps holding her purse, the baker carries his cake on his head,
the mailman glued the letters to his hands, Dan never stops dribbling {huss}). Milo the player wears his stuff; Noodle: "Your shoe is
untied." Milo puts his shades down for one second: Mayor Hush grabs them with a grabber claw, then everything (purse, cake, letters,
benches, snowman, ice rink, the whole park) into a giant sack ({helly}). The mayor has his hands full; Noodle: "His shoe is untied."
The mayor puts the sack down to tie it, Milo grabs it ("Rule is rule"), the park flies back out, bunny ({patryk}), Papa Frita
({papa_fritas}). Backfire: Milo puts the sack down to dance and Noodle takes it ("Mine now."), so now Milo holds everything... -> line 1.
Mayor loses by his own rule, Milo wins then loses, Noodle wins. New set: the snowy town park (benches, ice rink, pines)."""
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

# ======================= episode 30
import cast as _cast
NOSH = [False]
_ph = _cast.player_head
def _player_head(o, Hd, hc, t=0.0, shades=True): return _ph(o, Hd, hc, t, shades and not NOSH[0])
_cast.player_head = _player_head
FROSTC = C('#FFC2D6'); ICE = C('#CFEAFF'); SACK = C('#A8743E'); PURSE = C('#E0457B'); STEEL = C('#C9CED8'); CARROT = C('#FF8A1E')
FIRST_HIT = 0.3

# ---------- word times
L1 = X('In'); W_DOWN1 = X('down,'); W_TAKE = X('take.'); L2 = X('Put', W_TAKE); W_SEC2 = X('second...'); W_GONE2 = X('gone')
L3 = X('So'); W_GR = X('Grandma'); L4 = X('The', W_GR); W_HEAD = X('head.'); L5 = X('The', W_HEAD); W_HANDS = X('hands.'); L6 = X('And', W_HANDS)
HU = X('Huss!'); L8 = X('But', HU); W_WEAR = X('wear'); W_CHAIN = X('Chain,'); W_WATCH = X('watch,'); W_SHADES = X('shades.'); N1 = X('Bro.', W_SHADES)
W_SHOE1 = X('shoe', N1); L10 = X('So', W_SHOE1); W_SHDOWN = X('down.', L10); W_FOR10 = X('For', L10); L11 = X('And', W_FOR10); W_WITH = X('with', L11)
L12 = X('Then', W_WITH); W_GR12 = X('Grandma', L12); W_SNEEZE = X('sneezed', L12); W_GONE12 = X('Gone.', L12); L13 = X('The', W_GONE12); W_CAKEG = X('Cake', L13)
W_MAIL13 = X('The', W_CAKEG); W_LETG = X('Letters', W_MAIL13); L14 = X('He', W_LETG); W_SNOWM = X('snowman,', L14); W_ICE = X('ice', L14); W_AND14 = X('and', W_ICE)
HEL = X('What'); L16 = X('Now', HEL); W_JUST = X('Just', L16); L17 = X('But', W_JUST); W_HIS17 = X('His', L17); N2 = X('Bro.', W_HIS17); W_SHOE2 = X('shoe', N2)
L19 = X('The', W_SHOE2); W_HE19 = X('He', L19); L20 = X('So', W_HE19); W_FOR20 = X('For', L20); L21 = X('I', W_FOR20); W_RULE = X('Rule', L21)
L22 = X('I', W_RULE); W_AND22 = X('and', L22); L23 = X('Grandma', W_AND22); W_BAKER23 = X('The', L23); W_BUNNY = X('The', W_BAKER23 + .05); PAT = X('Patryk!')
L25 = X('We', PAT); W_EVEN = X('Even', L25); PAPA = X('Papa'); L27 = X('Then', PAPA); W_AND27 = X('and', L27); N3 = X('Bro.', W_AND27); L29 = X('So', N3)
W_BEC = X('Because...', L29)

# ---------- props
def frame_on(p0, p1):
    """matrix at p1 whose +y points from p0 to p1"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)) + 1e-9; y = d / L
    a = np.array([1.0, 0, 0]) if abs(y[0]) < 0.9 else np.array([0, 0, 1.0])
    x = np.cross(y, a); x /= np.linalg.norm(x); z = np.cross(x, y)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = p1; return M, L
def seg(o, p0, p1, r, col, gloss=0.6):
    M, L = frame_on(p0, p1); box(o, M @ T(0, -L / 2, 0), r, L / 2, r, col, r * 0.6, gloss)
def claw(o, p0, p1, grip=1.0):
    """the mayor's grabber claw: silver pole p0 -> p1, yellow head, two red pincers (grip 0 open .. 1 closed)"""
    seg(o, p0, p1, 0.035, STEEL, 0.9); M, L = frame_on(p0, p1)
    box(o, M, 0.1, 0.06, 0.1, YEL, 0.04, 0.6)
    for q in (-1, 1):
        F = M @ T(q * 0.08, 0.04, 0) @ RZ(-q * (0.15 + 0.6 * (1 - grip))); box(o, F @ T(0, 0.11, 0), 0.03, 0.11, 0.05, RED, 0.02, 0.5)
        box(o, F @ T(-q * 0.03, 0.22, 0) @ RZ(q * 0.9) @ T(0, 0.05, 0), 0.025, 0.06, 0.05, RED, 0.02, 0.5)
    box(o, M @ T(0, -0.35, 0) @ T(0, 0, 0), 0.05, 0.12, 0.05, INK, 0.03, 0.4)
def tip(p0, p1, ext=0.22):
    M, L = frame_on(p0, p1); return tuple((M @ np.array([0, ext, 0, 1.0]))[:3])
def hand_pt(root, who, P, side=1):
    return tuple((hand_mat(root, who, P, side) @ np.array([0, 0, 0, 1.0]))[:3])
def sack(o, p, s=1.0, open_=0.0, items=False):
    x, y, z = p
    sph(o, T(x, y + 1.0 * s, z) @ S(1.0 * s, 1.05 * s, 0.95 * s), SACK, 0.25)
    for k in range(5): box(o, T(x, y + 1.0 * s, z) @ RY(k * 0.63) @ T(0, 0, 0.94 * s), 0.02 * s, 0.9 * s, 0.01, C('#8A5A2C'), 0.01, 0.2, shadow=False)
    cyl(o, T(x, y + 2.05 * s, z) @ S(0.3 * s, 0.18 * s, 0.3 * s), SACK, 0.25); tor(o, T(x, y + 1.98 * s, z) @ S(0.32 * s, 0.32 * s, 0.32 * s), GOLD, 0.8)
    if open_ > 0:
        cone(o, T(x, y + 2.25 * s, z) @ S(0.55 * s * open_ + 0.3 * s, 0.25 * s, 0.55 * s * open_ + 0.3 * s), SACK, 0.25)
    if items:
        box(o, T(x - 0.3 * s, y + 2.2 * s, z) @ RZ(0.4), 0.06 * s, 0.4 * s, 0.25 * s, WOOD, 0.03, 0.3)
        sph(o, T(x + 0.25 * s, y + 2.25 * s, z) @ S(0.22 * s), SNOW, 0.3); box(o, T(x + 0.1 * s, y + 2.35 * s, z + 0.1) @ RZ(-0.5), 0.04 * s, 0.3 * s, 0.04 * s, STEEL, 0.02, 0.8)
def purse(o, M, s=1.0):
    box(o, M @ T(0, 0.18 * s, 0), 0.24 * s, 0.18 * s, 0.1 * s, PURSE, 0.06 * s, 0.5); tor(o, M @ T(0, 0.38 * s, 0) @ RX(math.pi / 2) @ S(0.15 * s), GOLD, 0.8)
    box(o, M @ T(0, 0.24 * s, 0.105 * s), 0.05 * s, 0.04 * s, 0.01, GOLD, 0.01, 0.9)
def cake(o, M, s=1.0):
    for k, (r, h, col) in enumerate(((0.42, 0.2, C('#FFE6EF')), (0.32, 0.18, C('#FFC2D6')), (0.22, 0.16, C('#FFFFFF')))):
        y = sum((0.4, 0.36, 0.32)[:k]); cyl(o, M @ T(0, (y + h) * s, 0) @ S(r * s, h * s, r * s), col, 0.5)
    for k in range(3): cyl(o, M @ T((k - 1) * 0.08 * s, 1.18 * s, 0) @ S(0.02 * s, 0.1 * s, 0.02 * s), RED, 0.4); sph(o, M @ T((k - 1) * 0.08 * s, 1.33 * s, 0) @ S(0.03 * s), YEL, 0.3, 1.5, shadow=False)
    sph(o, M @ T(0, 1.02 * s, 0.1) @ S(0.07 * s), RED, 0.6)
def letter(o, M, s=1.0):
    box(o, M, 0.16 * s, 0.11 * s, 0.01, C('#FFFFFF'), 0.01, 0.2); box(o, M @ T(0.1 * s, 0.05 * s, 0.012), 0.03 * s, 0.035 * s, 0.003, RED, 0.003, 0.3, shadow=False)
    box(o, M @ T(0, -0.01, 0.012) @ RZ(0.5), 0.12 * s, 0.006, 0.002, C('#C9CED8'), 0.002, 0.2, shadow=False); box(o, M @ T(0, -0.01, 0.012) @ RZ(-0.5), 0.12 * s, 0.006, 0.002, C('#C9CED8'), 0.002, 0.2, shadow=False)
def phone(o, M):
    box(o, M, 0.12, 0.02, 0.22, C('#1E1E26'), 0.03, 0.8); box(o, M @ T(0, 0.021, 0), 0.105, 0.002, 0.2, C('#4FA8FF'), 0.002, 0.9, 0.6, shadow=False)
def shades(o, M, s=1.0):
    for q in (-1, 1): box(o, M @ T(q * 0.17 * s, 0, 0), 0.145 * s, 0.08 * s, 0.03 * s, C('#0E0E12'), 0.03, 1.0)
    box(o, M @ T(0, 0.04 * s, 0.02), 0.34 * s, 0.013 * s, 0.02, GOLD, 0.01, 0.95)
def bench(o, M):
    box(o, M @ T(0, 0.48, 0), 1.0, 0.05, 0.3, WOOD, 0.03, 0.3); box(o, M @ T(0, 0.85, -0.28) @ RX(-0.15), 1.0, 0.22, 0.04, WOOD, 0.03, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.85, 0.24, 0), 0.05, 0.24, 0.28, INK, 0.03, 0.5)
    box(o, M @ T(0, 0.55, 0), 1.0, 0.03, 0.3, SNOW, 0.03, 0.2)
def rink(o, M, s=1.0):
    cyl(o, M @ T(0, 0.06, 0) @ S(3.0 * s, 0.06, 2.2 * s), ICE, 0.95); tor(o, M @ T(0, 0.12, 0) @ S(3.0 * s, 0.6, 2.2 * s), SNOW, 0.3)
def laces(o, M, k=1.0, col=None):
    for q in (-1, 1): box(o, M @ T(q * 0.1, 0.03, 0.3 + 0.2 * k) @ RY(q * 0.6) @ RX(0.05), 0.035, 0.02, 0.22 * k, col or C('#FFFFFF'), 0.015, 0.3)
def zz(o, p, t):
    for k in range(3):
        u = (t * 0.8 + k / 3) % 1.0; box(o, T(p[0] + 0.3 * u, p[1] + 0.9 * u, p[2]), 0.08 * (0.6 + u), 0.015, 0.01, INK, 0.01, 0.3, shadow=False)
def arcp(a, b, k, h=1.5):
    a = np.array(a, float); b = np.array(b, float); p = a + (b - a) * k; p[1] += h * 4 * k * (1 - k); return tuple(p)

BENCHES = [(-2.6, -2.5, 0.5), (2.7, -4.0, -0.5), (-2.8, -8.5, 0.4)]
SNOWMAN = (-3.4, -5.6); RINK = (3.6, -9.5)
def park(o, bare=False, keep=('bench', 'snowman', 'rink', 'trees')):
    if bare:
        ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#F4F6FB'))
        for i in range(14): sph(o, T(math.sin(i * 2.7) * 9, 0.0, -2 - i * 2.2) @ S(1.5, 0.25, 1.2), C('#E4EAF4'), 0.2)
        for i, x in enumerate((-9, -4.5, 0, 4.5, 9)): house(o, x, -26, C(HOUSE_COLS[i % 6][0]), C(HOUSE_COLS[i % 6][1]), 0.0, w=4.0, h=3.4, d=3.4)
        return
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 0) @ S(1.4, 0.04, 40), C('#E3CFA0'))
    for i in range(10): sph(o, T((-1) ** i * (4.5 + 1.3 * math.sin(i)), 0.0, 2 - i * 2.6) @ S(1.3, 0.22, 1.1), SNOW, 0.2)
    if 'trees' in keep:
        for i, (x, z, s) in enumerate([(-5.5, -1, 1.0), (5.6, -2, 1.1), (-6.0, -11, 1.3), (6.2, -14, 1.2), (-1.8, -16, 1.4), (2.6, -18, 1.2), (-7.5, -6, 1.1), (7.8, -7, 1.0)]): pine_tree(o, x, z, s)
        for i, x in enumerate((-9, -4.5, 0, 4.5, 9)): house(o, x, -26, C(HOUSE_COLS[i % 6][0]), C(HOUSE_COLS[i % 6][1]), 0.0, w=4.0, h=3.4, d=3.4)
        for x in (-1.8, 1.8):
            for z in (-3.5, -10.0): lamp(o, x, z, 1.0)
    if 'bench' in keep:
        for (x, z, ry) in BENCHES: bench(o, T(x, 0, z) @ RY(ry))
    if 'snowman' in keep: sman(o, T(SNOWMAN[0], 0, SNOWMAN[1]), 1.1, hat='top')
    if 'rink' in keep: rink(o, T(RINK[0], 0, RINK[1]))
FULL = ('bench', 'snowman', 'rink', 'trees')
CHARS['kidp'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#4A2E1A'), hairstyle='short', face=GRIN)
def granny(o, x, z, t, face=HAPPY, pose=None, yaw=0.0, bag=True, sleep=False):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, 'aR': -0.9, 'eR': 0.9, 'aL': -0.9, 'eL': 0.9, **(pose or {})}
    Hd = person(o, 'granny', 'granny', M, P, t); sweater(o, M)
    if bag: purse(o, T(x, 0, z) @ RY(yaw) @ T(0, 1.15, 0.45))
    if sleep: zz(o, (x + 0.4, 2.9, z + 0.3), t)
    return Hd
def baker(o, x, z, t, face=GRIN, pose=None, yaw=0.0, has_cake=True, cake_off=None):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'baker', 'baker', M, P, t); chefhat(o, Hd)
    if has_cake: cake(o, Hd @ T(0, 1.0, 0) if cake_off is None else T(*cake_off), 0.9)
    return Hd
def mailman(o, x, z, t, face=GRIN, pose=None, yaw=0.0, glued=True):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, 'mail', 'mail', M, P, t); mailcap(o, Hd)
    if glued:
        for side in (-1, 1):
            H = hand_mat(M, 'mail', P, side)
            for k in range(3): letter(o, H @ T(side * 0.05 * k, -0.12 - 0.03 * k, 0.12) @ RZ(0.3 * (k - 1)) @ RX(0.2), 1.2)
    return Hd
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, target=None, grip=1.0, bagp=None, bag_s=0.7):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t, x), 'face': face, 'aR': -1.4, 'eR': 0.2, **(pose or {})}; Hd = person(o, 'mayor', 'mayor', M, P, t)
    h = hand_pt(M, 'mayor', P, 1)
    if target is not None: claw(o, h, target, grip)
    if bagp is not None: sack(o, bagp, bag_s)
    return Hd, h

# ================= shots
P1S = grid(7, 4, 1.6, 1.6, z0=-3.2, seed=3)
KID = (-0.95, -1.0); THIEF = (-2.3, -2.2)
def s01(t):   # FRAME 1: Milo's big face; the park crowd clutching presents; the kid behind him puts his present down -> SNATCHED at 0.3 s
    o = []; park(o); folks(o, P1S[4:], t, [SIDEEYE, GRIN, SHOCK, HAPPY], gift=True)
    k = k_(t, FIRST_HIT, FIRST_HIT + 0.35)
    guy(o, 'kidb', *KID, t, SHOCK if t < FIRST_HIT else CRY, dict(aL=-0.5, aR=-0.5), yaw=0.3)
    gp = arcp((KID[0] + 0.3, 0.0, KID[1] + 0.5), (THIEF[0], 1.25, THIEF[1] + 0.6), k, 1.2)
    if k < 1: present(o, T(*gp) @ RY(t * 3 * (k > 0)), 0.22, BLUE)
    gmini(o, *THIEF, 9, t, face=GRIN if k < 1 else GIRLLAUGH, yaw=0.5, gift=(k >= 1) or None, arms=0.3 if k < 1 else 0.0)
    poof(o, (KID[0] + 0.3, 0.5, KID[1] + 0.5), t, FIRST_HIT, 1.0)
    milo(o, 0.4, 0.9, t, SMUG, dict(aR=-1.5, eR=1.9, sR=0.2, lean=-0.06), nood=HAMSHOUT, narms=1.0)
    return o, cam((0.4, 3.0, 5.9), (0.15, 2.5, 0), (0.35, 2.85, 5.1), (0.15, 2.45, 0), k_(t, -0.2, 1.0), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .3)), DAY, {'flash': .15 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # put your phone down for one second: close on a bench, a hand puts the phone down... it zips away
    o = []; park(o); bench(o, T(0, 0, 0)); tp = W_GONE2 - .05
    if t < tp: phone(o, T(0.1, 0.6 + 0.4 * (1 - k_(t, L2, W_SEC2)), 0.05))
    else: phone(o, T(0.1 + 6 * (t - tp), 0.6 + 3 * (t - tp), 0.05) @ RZ(t * 10))
    guy(o, 'kidp', -0.75, -0.75, t, HAPPY if t < tp else VSHOCK, dict(aR=-1.2, eR=0.5), yaw=0.5)
    rayburst(o, (0.1, 0.7, 0.1), t, tp, YEL, 0.8, .3)
    return o, cam((0.5, 2.2, 4.2), (-0.2, 1.2, -0.3), (0.4, 2.0, 3.6), (-0.2, 1.1, -0.3), k_(t, L2, W_SEC2 + .3), fov=48, t=t, shake=0.04 * pulse(t, tp, .25)), DAY, {}
def s03(t):   # ...gone forever: the kid crying with empty hands, the crowd behind giggles
    o = []; park(o); guy(o, 'kidp', 0, 0, t, CRY, dict(aL=-1.0, aR=-1.0, eL=0.4, eR=0.4))
    folks(o, [(-1.6, -1.2), (1.6, -1.1), (-0.6, -2.4), (0.9, -2.6)], t, [GIRLLAUGH, SIDEEYE], seed=20, gift=True)
    return o, cam((0.2, 2.2, 4.4), (0, 1.9, -0.5), (0.1, 2.1, 3.7), (0, 1.9, -0.5), k_(t, W_GONE2, L3), fov=48, t=t), GLOOM, {'sat': 0.8}
def s04(t):   # so nobody puts anything down: overhead, everybody hugs their stuff
    o = []; park(o); sp = grid(6, 4, 1.8, 1.8, z0=1.0, seed=11)
    for i, (x, z) in enumerate(sp): gmini(o, x, z, i, t, face=[SIDEEYE, WINCE, DETER, SHOCK][i % 4], gift=True, yaw=0.3 * math.sin(i * 1.7 + t))
    return o, cam((0, 9.5, 8.5), (0, 0.8, -2.0), (0, 8.5, 7.6), (0, 0.8, -2.0), k_(t, L3 - .2, W_GR), fov=52, t=t), DAY, {}
def s05(t):   # Grandma sleeps holding her purse: she sleeps on a bench, upright, purse clutched
    o = []; park(o); granny(o, 0, -2.6, t, WINCE, dict(nod=0.25 + 0.05 * math.sin(t * 2)), yaw=0.5, sleep=True)
    return o, cam((-0.6, 2.2, 1.8), (0, 1.9, -2.5), (-0.5, 2.15, 1.2), (0, 1.95, -2.5), k_(t, W_GR, L4), fov=46, t=t), DAY, {}
def s06(t):   # the baker carries his cake on his head: walking, wobbling
    o = []; park(o); x = -0.6 + 0.7 * (t - L4)
    baker(o, x, 0, t, GRIN, {**walk(t, 7, .35), 'roll': 0.05 * math.sin(t * 7)}, yaw=0.4)
    return o, cam((x + 0.6, 2.8, 5.6), (x, 2.4, 0), (x + 0.5, 2.9, 4.9), (x, 2.6, 0), k_(t, L4, L5), fov=50, t=t), DAY, {}
def s07(t):   # the mailman glued the letters to his hands: he waves, letters flap
    o = []; park(o); mailman(o, 0, 0, t, GRIN, dict(aL=-2.4 + 0.3 * math.sin(t * 9), aR=-2.4 + 0.3 * math.sin(t * 9 + 1), sL=0.4, sR=0.4))
    return o, cam((0.3, 2.3, 4.6), (0, 2.1, 0), (0.25, 2.25, 3.9), (0, 2.15, 0), k_(t, L5, L6), fov=48, t=t), DAY, {}
def s08(t):   # and Dan never stops dribbling
    o = []; park(o); per = 0.5; x = -0.8 + 0.6 * (t - L6)
    guy(o, 'dan', x, 0, t, VSHOCK, {**walk(t, 7, .3), 'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'lean': 0.1}, yaw=0.5)
    ballp(o, (x + 0.9, drib(t, per, 1.0), 0.5))
    return o, cam((x + 0.8, 2.2, 5.4), (x + 0.4, 1.7, 0), (x + 0.6, 2.2, 4.7), (x + 0.4, 1.75, 0), k_(t, L6, HU), fov=50, t=t, shake=0.03 * pulse(t % per, 0.0, .15)), DAY, {}
def s09(t):   # huss: low angle Dan, crowd bounces holding presents
    o = []; park(o); per = 0.45
    guy(o, 'dan', 0, 0, t, VSHOCK if (t / per) % 2 < 1 else STAR, {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'sR': 0.3, 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12})
    ballp(o, (0.9, drib(t, per), 0.5))
    folks(o, grid(5, 2, 1.7, 1.6, z0=-2.5, seed=9), t, [STAR, GRIN], seed=9, gift=True, jump=0.12 * abs(math.sin(t * math.pi / per)))
    return o, cam((-0.8, 0.7, 5.2), (0.2, 1.9, 0), (0.6, 0.8, 4.6), (0.2, 2.0, 0), k_(t, HU, HU + 1.3), fov=56, t=t, shake=0.06 * pulse(t % per, 0.2, .15)), DAY, {'flash': 0.08 * pulse(t % .9, 0, .1)}
def s10(t):   # huss from above: Grandma, baker, mailman bounce too
    o = []; park(o); per = 0.45; j = 0.15 * abs(math.sin(t * math.pi / per))
    granny(o, -1.6, -0.5, t, STAR, dict(bounce=j), yaw=0.3); baker(o, 0, -1.0, t, STAR, dict(bounce=j)); mailman(o, 1.6, -0.5, t, STAR, dict(bounce=j, aL=-2.5, aR=-2.5), yaw=-0.3)
    guy(o, 'dan', 0.0, 1.0, t, STAR, {'aR': -1.2 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': j}); ballp(o, (0.9, drib(t, per), 1.5))
    return o, cam((0, 4.5, 7.6), (0, 1.6, -0.4), (0, 4.0, 6.8), (0, 1.6, -0.4), k_(t, HU + 1.3, L8), fov=52, t=t), DAY, {}
def s11(t):   # but players don't hold stuff: Milo struts down the park path, hands free (moving, no pause)
    o = []; park(o); z = 3.0 - 1.6 * (t - L8)
    milo(o, 0, z, t, SMUG, {**walk(t, 7, .45), 'aR': -0.3}, nood=HAM)
    folks(o, [(-1.9, z - 2.5), (1.9, z - 3.2)], t, [SIDEEYE], seed=30, gift=True)
    return o, cam((0.3, 2.0, z + 5.0), (0, 1.9, z), (0.2, 2.0, z + 4.4), (0, 1.9, z), k_(t, L8, W_WEAR), fov=50, t=t), DAY, {}
def s12(t):   # I wear it. Chain, watch, shades: close flex, gold rays on each word
    o = []; park(o)
    a = W_CHAIN; b = W_WATCH; c = W_SHADES
    P = dict(aR=-1.6 if t > b - .1 else -0.3, eR=1.8 if t > b - .1 else 0.2, sR=0.2, aL=-0.4, lean=-0.05)
    milo(o, 0, 0, t, SMUG if t < c else GRIN, P, nood=HAM)
    rayburst(o, (0.0, 2.65, 0.4), t, a, GOLD, 0.7, .3); rayburst(o, (0.5, 2.9, 0.5), t, b, GOLD, 0.7, .3); rayburst(o, (0.0, 3.7, 0.5), t, c, GOLD, 0.8, .3)
    return o, cam((0.2, 2.5, 4.4), (0, 2.25, 0), (0.15, 2.5, 3.8), (0, 2.3, 0), k_(t, W_WEAR, N1), fov=46, t=t), DAY, {}
def s13(t):   # Noodle: "Bro. Your shoe..." close on Milo's shoulder
    o = []; park(o); nood(o, T(0, 1.8, 0), t, SIDEEYE, 0.4, talk=(N1, W_SHOE1 + .5))
    return o, cam((0.1, 2.3, 2.3), (0, 2.12, 0), (0.05, 2.25, 1.9), (0, 2.12, 0), k_(t, N1 - .1, L10), fov=44, t=t), DAY, {}
def s14(t):   # ...is untied: close on Milo's white high-top, laces flopping on the snow
    o = []; park(o); milo(o, 0, 0, t, SMUG, dict(), nood=None); laces(o, T(0.24, 0.0, 0.05), 1.2 + 0.1 * math.sin(t * 6), RED)
    rayburst(o, (0.25, 0.15, 0.5), t, X('untied.', N1), RED, 0.5, .3)
    return o, cam((1.0, 0.7, 2.6), (0.2, 0.6, 0.3), (0.9, 0.65, 2.2), (0.2, 0.55, 0.3), k_(t, W_SHOE1, L10), fov=46, t=t), DAY, {}
BENCH_P = (0.9, 0, -0.3)
def s15(t):   # so I put my shades down: Milo crouches by a bench, takes the shades off his head, sets them on the bench
    tp = W_SHDOWN; o = []; park(o); bench(o, T(*BENCH_P) @ RY(-0.3))
    NOSH[0] = t > tp - .3
    try: milo(o, -0.4, 0.4, t, SMUG, dict(kL=0.7, kR=0.7, bounce=-0.28, aR=-1.3, eR=0.3, lean=0.15), nood=HAM)
    finally: NOSH[0] = False
    if t > tp - .3: shades(o, T(BENCH_P[0] - 0.1, 0.62 + 0.4 * (1 - k_(t, tp - .3, tp)), BENCH_P[2] + 0.05), 1.0)
    return o, cam((0.4, 2.0, 4.2), (0.2, 1.3, 0), (0.35, 1.9, 3.6), (0.2, 1.25, 0), k_(t, L10, W_FOR10), fov=48, t=t), DAY, {}
def s16(t):   # for one second: the shades alone on the bench, close, a clock ticks
    o = []; park(o); bench(o, T(*BENCH_P) @ RY(-0.3)); shades(o, T(BENCH_P[0] - 0.1, 0.62, BENCH_P[2] + 0.05), 1.0)
    return o, cam((0.6, 1.2, 1.9), (0.8, 0.65, -0.3), (0.65, 1.1, 1.6), (0.8, 0.65, -0.3), k_(t, W_FOR10, L11), fov=44, t=t), DAY, {}
def s17(t):   # and Mayor Hush grabbed them: the claw shoots in from the side and snaps the shades
    o = []; park(o); bench(o, T(*BENCH_P) @ RY(-0.3)); tp = L11 + 0.12
    sp = (BENCH_P[0] - 0.1, 0.62, BENCH_P[2] + 0.05); k = k_(t, L11 - .05, tp); bk = k_(t, tp + .1, tp + .45)
    p1 = tuple(np.array((5.0, 1.6, 0.5)) + (np.array(sp) + np.array((0, 0.1, 0)) - np.array((5.0, 1.6, 0.5))) * k - np.array((3.0, -1.0, 0)) * bk)
    claw(o, (7.5, 2.4, 0.8), p1, 1.0 if t > tp else 0.0)
    shades(o, T(*sp) if t < tp else T(p1[0], p1[1] - 0.12, p1[2]), 1.0)
    return o, cam((0.6, 1.3, 2.4), (0.8, 0.7, -0.3), (0.65, 1.2, 2.1), (0.9, 0.8, -0.3), 0.0, fov=48, t=t, shake=0.04 * pulse(t, tp, .25)), DAY, {'flash': .12 * pulse(t, tp, .1)}
def s18(t):   # ...with a grabber claw: LOW ANGLE, the mayor wears Milo's shades, claw raised, sack on his back
    o = []; park(o); Hd, h = mayor(o, 0, 0, t, SMUG, dict(aR=-2.6, eR=0.1, sR=0.2), target=None)
    claw(o, h, (h[0] + 0.3, h[1] + 1.6, h[2] + 0.3), 1.0); shades(o, Hd @ T(0, 0.02, 0.36), 1.0)
    sack(o, (0.0, 0.5, -0.9), 0.6)
    return o, cam((-0.5, 0.6, 4.0), (0, 2.2, 0), (-0.4, 0.6, 3.5), (0, 2.3, 0), k_(t, W_WITH, L12), fov=54, t=t), DAY, {}
MAY = (0.0, 0.0, -1.0); SACKP = (1.6, 0.0, -1.6)
def grab_shot(t, a, b, what, from_p, face_vic, vic_fn, cam_e, cam_g, tag=None):
    """generic: the mayor's claw snatches `what` from the victim and drops it in the sack"""
    o = []; park(o); tp = a + 0.15
    k1 = k_(t, a - .1, tp); k2 = k_(t, tp + .05, b - .05)
    tipp = tuple(np.array(from_p) * k1 + np.array((MAY[0] + 0.8, 2.4, MAY[2] + 0.6)) * (1 - k1)) if k2 <= 0 else arcp(from_p, (SACKP[0], 2.3, SACKP[2]), k2, 1.0)
    Hd, h = mayor(o, MAY[0], MAY[2], t, GRIN, dict(aR=-1.2, eR=0.1), target=tipp, grip=1.0 if t > tp else 0.0, bagp=SACKP, bag_s=0.8)
    if k2 < 0.98: what(o, T(tipp[0], tipp[1] - 0.25, tipp[2]))
    vic_fn(o, t, t > tp)
    rayburst(o, from_p, t, tp, YEL, 0.8, .3)
    return o, cam(cam_e, cam_g, tuple(np.array(cam_e) * 0.92 + np.array(cam_g) * 0.08), cam_g, k_(t, a, b), fov=52, t=t, shake=0.04 * pulse(t, tp, .25)), DAY, {}
def s19(t):   # then he grabbed everything: wide, the mayor swings the claw, presents fly out of hands into the sack
    o = []; park(o); sw = math.sin((t - L12) * 7)
    Hd, h = mayor(o, 0, -1.0, t, YELL, dict(aR=-1.3, eR=0.1, sR=0.3 * sw), target=None, bagp=(1.6, 0, -1.8), bag_s=0.9)
    claw(o, h, (h[0] + 2.0 * sw, 1.4, 0.8), 1.0)
    for i, (x, z) in enumerate([(-2.4, -3.0), (-1.2, -3.6), (2.6, -3.4), (3.2, -2.2)]):
        gmini(o, x, z, 40 + i, t, face=SHOCK, yaw=-0.2 * x, arms=0.6)
        k = k_(t, L12 + 0.15 * i, L12 + 0.15 * i + 0.4)
        if k < 1: present(o, T(*arcp((x, 1.0, z + 0.3), (1.6, 2.3, -1.8), k, 1.5)), 0.22, PCOL[i])
    return o, cam((0.4, 3.6, 7.2), (0, 1.6, -0.6), (0.3, 3.4, 6.4), (0, 1.6, -0.6), k_(t, L12, W_GR12), fov=52, t=t), DAY, {}
def s20(t):   # Grandma sneezed and dropped her purse
    o = []; park(o); tp = X('dropped', W_GR12)
    sn = pulse(t, W_SNEEZE + .15, .3)
    granny(o, 0, 0, t, WINCE if t < W_SNEEZE + .1 else (VSHOCK if t < tp else SHOCK), dict(nod=-0.3 * sn, lean=-0.2 * sn, aR=-0.9 + 0.6 * k_(t, tp - .2, tp), aL=-0.9 + 0.6 * k_(t, tp - .2, tp)), bag=t < tp - .1)
    if t >= tp - .1: purse(o, T(0.1, 1.1 * (1 - k_(t, tp - .1, tp + .25)) ** 2, 0.5) @ RZ(0.8 * k_(t, tp - .1, tp + .25)))
    for i in range(8):
        d = t - (W_SNEEZE + .15)
        if 0 < d < .5: sph(o, T(0.2 * math.sin(i * 2.1) + 0.0, 2.25 + 0.4 * math.cos(i * 1.7) * d * 2, 0.45 + 2.5 * d) @ S(0.05), SNOW, 0.1, 0.4, shadow=False)
    return o, cam((0.3, 2.0, 4.2), (0, 1.5, 0), (0.25, 2.0, 3.6), (0, 1.5, 0), k_(t, W_GR12, W_GONE12), fov=48, t=t, shake=0.04 * pulse(t, W_SNEEZE + .15, .3)), DAY, {}
def s21(t):   # GONE: the claw snatches the purse off the snow, Grandma reaches
    def vic(o, t, after): granny(o, -1.4, 0.4, t, CRY if after else SHOCK, dict(aR=-1.6, aL=-1.6), yaw=0.6, bag=False)
    return grab_shot(t, W_GONE12, L13, purse, (-0.7, 0.1, 1.0), None, vic, (0.2, 2.6, 6.4), (0, 1.5, -0.3))
def s22(t):   # the baker tripped. Cake gone.
    o = []; park(o); tr = k_(t, X('tripped.', L13) - .1, X('tripped.', L13) + .3); tp = W_CAKEG
    cp = arcp((0.0, 3.2, 0.0), (1.2, 4.2, 1.0), k_(t, X('tripped.', L13), tp), 0.6)
    baker(o, 0, 0, t, VSHOCK, dict(lean=0.6 * tr, aL=-2.0 * tr, aR=-2.0 * tr, lL=-0.6 * tr), has_cake=True, cake_off=cp if tr > 0.05 else None)
    if t > tp: claw(o, (6.0, 4.5, 1.0), (1.2 + 3 * (t - tp), 4.5, 1.0), 1.0)
    return o, cam((0.6, 2.6, 5.8), (0.3, 2.6, 0), (0.5, 2.7, 5.2), (0.4, 2.9, 0), k_(t, L13, W_MAIL13), fov=50, t=t, shake=0.04 * pulse(t, tp, .25)), DAY, {}
def s23(t):   # the mailman waved. Letters gone: the claw rips the letters off his hands
    o = []; park(o); tp = W_LETG
    glued = t < tp
    mailman(o, 0, 0, t, GRIN if glued else CRY, dict(aR=-2.4 + 0.3 * math.sin(t * 9), sR=0.3, aL=-0.5), glued=glued)
    if not glued:
        for k in range(6): letter(o, T(0.6 + 3 * (t - tp) + 0.2 * math.sin(k), 2.8 + 1.5 * (t - tp) + 0.15 * k, 0.4) @ RZ(t * 8 + k), 1.2)
        claw(o, (6.0, 4.0, 0.6), (1.0 + 3 * (t - tp), 3.0 + 1.5 * (t - tp), 0.5), 1.0)
    return o, cam((0.3, 2.4, 4.8), (0, 2.2, 0), (0.25, 2.4, 4.2), (0, 2.25, 0), k_(t, W_MAIL13, L14), fov=48, t=t, shake=0.04 * pulse(t, tp, .25)), DAY, {}
def s24(t):   # he grabbed the benches, the snowman: wide, benches + snowman flying up into the sack
    o = []; keep = ['trees', 'rink']; park(o, keep=keep)
    sp = (0.0, 0.0, -3.0)
    for i, (x, z, ry) in enumerate(BENCHES):
        k = k_(t, L14 + 0.15 * i, L14 + 0.15 * i + 0.5)
        if k < 1: bench(o, T(*arcp((x, 0, z), (sp[0], 2.5, sp[2]), k, 2.0)) @ RY(ry + 5 * k))
    k = k_(t, W_SNOWM - .1, W_SNOWM + .4)
    if k < 1: sman(o, T(*arcp((SNOWMAN[0], 0, SNOWMAN[1]), (sp[0], 2.5, sp[2]), k, 2.5)) @ RZ(3 * k), 1.1 * (1 - 0.6 * k), hat='top')
    sack(o, sp, 1.4); mayor(o, 1.6, -2.2, t, GRIN, dict(aR=-2.4), target=None)
    return o, cam((0.5, 4.0, 8.0), (0, 1.8, -4.0), (0.4, 3.8, 7.2), (0, 1.8, -4.0), k_(t, L14, W_ICE), fov=54, t=t), DAY, {}
def s25(t):   # the ice rink: the rink peels off the ground like a pancake
    o = []; park(o, keep=['trees']); k = k_(t, W_ICE - .05, W_AND14)
    rink(o, T(RINK[0] - 3.0 * k, 4.0 * k, RINK[1] + 3.0 * k) @ RX(-1.2 * k) @ RZ(0.4 * k), 1.0 - 0.3 * k)
    claw(o, (RINK[0] - 3.0 * k + 0.1, 8.0 + 4.0 * k, RINK[1] + 3.0 * k), (RINK[0] - 3.0 * k, 0.6 + 4.0 * k, RINK[1] + 3.0 * k), 1.0)
    folks(o, [(1.0, -5.0), (5.5, -6.0), (2.0, -3.5)], t, [VSHOCK, SHOCK], seed=33, yaw=0.0)
    return o, cam((0.0, 2.4, 2.5), (3.0, 1.8, -9.0), (-0.2, 2.2, 2.0), (2.6, 3.0, -9.0), k_(t, W_ICE, W_AND14), fov=54, t=t, shake=0.05 * pulse(t, W_ICE + .15, .3)), DAY, {}
def s26(t):   # and the whole park: overhead, trees, houses, lamps get sucked into a GIANT sack; the mayor ties it
    o = []; k = k_(t, W_AND14, HEL - .1)
    if k < 0.6: park(o, keep=['trees'])
    else: park(o, bare=True)
    s = 1.6 + 3.0 * k; sack(o, (0, 0, -4.0), s)
    for i in range(10):
        kk = k_(t, W_AND14 + 0.06 * i, W_AND14 + 0.06 * i + 0.5)
        if 0 < kk < 1: pine_tree(o, *arcp(((-1) ** i * 5.0, 0, -2 - i * 1.5), (0, 2 * s, -4.0), kk, 3.0)[::2], 1.0 * (1 - kk))
    mayor(o, 3.5, -1.0, t, STAR, dict(aR=-2.6, aL=-2.6), target=None)
    return o, cam((0, 12.0, 11.0), (0, 1.5, -4.0), (0, 13.0, 12.0), (0, 2.5, -4.0), k, fov=56, t=t, shake=0.05), DAY, {}
def s27(t):   # {helly}: deadpan extreme close-up of Noodle in the empty snow
    o = []; park(o, bare=True); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L16), fov=44, t=t, sway=0), DAY, HELLY
def s28(t):   # now the town had nothing: the whole town standing in empty white snow, sad, empty hands
    o = []; park(o, bare=True)
    NOSH[0] = True
    try: milo(o, 0.0, 1.2, t, CRY, dict(aL=-0.2, aR=-0.2, nod=0.15), nood=HAMFLAT)
    finally: NOSH[0] = False
    granny(o, -1.6, 0.2, t, CRY, dict(aL=-0.2, aR=-0.2), bag=False); baker(o, 1.6, 0.1, t, CRY, dict(aL=-0.2, aR=-0.2), has_cake=False)
    folks(o, grid(6, 2, 1.6, 1.5, z0=-1.4, seed=50), t, [CRY, SAD], seed=50)
    return o, cam((0.2, 2.8, 6.8), (0, 1.9, 0), (0.15, 2.6, 6.0), (0, 1.9, 0), k_(t, L16, W_JUST), fov=50, t=t), GLOOM, {'sat': 0.7}
def s29(t):   # just the mayor's giant sack: LOW ANGLE, the mayor lounges on top of the huge sack
    o = []; park(o, bare=True); sack(o, (0, 0, -3.0), 3.0, items=True)
    Hd, h = mayor(o, 0, 0, t, SMUG, dict(aR=-2.4, aL=-0.5), target=None)
    o2 = []
    return o, cam((0.5, 0.5, 6.5), (0, 3.0, -2.0), (0.4, 0.5, 5.8), (0, 3.4, -2.0), k_(t, W_JUST, L17), fov=58, t=t), DAY, {}
def s30(t):   # but the mayor was holding the claw and the sack: he drags the sack, claw in the other hand
    o = []; park(o, bare=True); P = dict(aR=-1.0, eR=0.2, aL=-1.9, eL=0.2, sL=-0.2)
    M = T(0, 0, 0) @ RY(0.3); Hd = person(o, 'mayor', 'mayor', M, {**idle(t), 'face': WINCE, **P}, t)
    h = hand_pt(M, 'mayor', {**idle(t), **P}, 1); claw(o, h, (h[0] + 0.6, h[1] + 1.5, h[2] + 0.4), 1.0)
    hl = hand_pt(M, 'mayor', {**idle(t), **P}, -1); sack(o, (hl[0] - 0.6, 0.0, hl[2] - 1.2), 0.9)
    seg(o, hl, (hl[0] - 0.5, 1.9, hl[2] - 1.1), 0.03, GOLD)
    return o, cam((0.4, 2.3, 5.4), (0, 1.8, -0.4), (0.3, 2.2, 4.7), (0, 1.8, -0.4), k_(t, L17, W_HIS17), fov=50, t=t), DAY, {}
def s31(t):   # his hands were full: close, the mayor's two full hands, sweat
    o = []; park(o, bare=True); P = dict(aR=-1.0, eR=0.2, aL=-1.9, eL=0.2, sL=-0.2)
    M = T(0, 0, 0) @ RY(0.3); Hd = person(o, 'mayor', 'mayor', M, {**idle(t), 'face': WINCE, **P}, t)
    h = hand_pt(M, 'mayor', {**idle(t), **P}, 1); claw(o, h, (h[0] + 0.6, h[1] + 1.5, h[2] + 0.4), 1.0)
    hl = hand_pt(M, 'mayor', {**idle(t), **P}, -1); sack(o, (hl[0] - 0.6, 0.0, hl[2] - 1.2), 0.9); seg(o, hl, (hl[0] - 0.5, 1.9, hl[2] - 1.1), 0.03, GOLD)
    for i in range(3): sph(o, Hd @ T(0.3 - 0.1 * i, 0.3 - ((t * 1.5 + i * 0.3) % 1) * 0.5, 0.33) @ S(0.04, 0.06, 0.03), C('#8FD0FF'), 0.9, 0.3, shadow=False)
    return o, cam((0.6, 2.4, 3.2), (0, 2.1, 0), (0.55, 2.35, 2.8), (0, 2.1, 0), k_(t, W_HIS17, N2), fov=46, t=t), DAY, {}
def s32(t):   # Noodle: "Bro. His shoe..."
    o = []; park(o, bare=True); nood(o, T(0, 1.8, 0), t, SIDEEYE, 0.4, talk=(N2, W_SHOE2 + .5))
    return o, cam((0.1, 2.3, 2.3), (0, 2.12, 0), (0.05, 2.25, 1.9), (0, 2.12, 0), k_(t, N2 - .1, L19), fov=44, t=t), DAY, {}
def s33(t):   # ...is untied: the mayor's black shoe, laces on the snow
    o = []; park(o, bare=True); P = dict(aR=-1.0, eR=0.2, aL=-1.9, eL=0.2)
    person(o, 'mayor', 'mayor', T(0, 0, 0), {**idle(t), 'face': WINCE, **P}, t); laces(o, T(0.27, 0.0, 0.05), 1.3 + 0.1 * math.sin(t * 6), RED)
    rayburst(o, (0.25, 0.15, 0.5), t, X('untied.', N2), RED, 0.5, .3)
    return o, cam((1.2, 0.75, 3.0), (0.25, 0.5, 0.3), (1.1, 0.7, 2.6), (0.25, 0.45, 0.3), k_(t, W_SHOE2, L19), fov=46, t=t), DAY, {}
def mayor_sack(o, t, bend=0.0, drop=0.0, face=WINCE):
    P = dict(aR=-1.0 + 0.6 * bend, eR=0.2, aL=-1.9 + 1.2 * drop, eL=0.2, lean=0.7 * bend, nod=0.5 * bend, kL=0.5 * bend, kR=0.5 * bend, bounce=-0.2 * bend)
    M = T(0, 0, 0) @ RY(0.3); Hd = person(o, 'mayor', 'mayor', M, {**idle(t), 'face': face, **P}, t)
    h = hand_pt(M, 'mayor', {**idle(t), **P}, 1); claw(o, h, (h[0] + 0.6, h[1] + 1.5 - 1.0 * bend, h[2] + 0.4), 1.0)
    sp = (-1.2, 0.0, -0.9)
    sack(o, sp, 0.9)
    if drop < 0.5:
        hl = hand_pt(M, 'mayor', {**idle(t), **P}, -1); seg(o, hl, (sp[0] + 0.1, 1.9, sp[2]), 0.03, GOLD)
    return Hd
def s34(t):   # the mayor looked down
    o = []; park(o, bare=True); mayor_sack(o, t, 0.4 * k_(t, L19, L19 + .4), 0.0, VSHOCK)
    return o, cam((0.6, 2.2, 4.6), (0, 1.6, 0), (0.5, 2.1, 4.0), (0, 1.5, 0), k_(t, L19, W_HE19), fov=48, t=t), DAY, {}
def s35(t):   # he had to tie it: he bends down, claw on the snow
    o = []; park(o, bare=True); mayor_sack(o, t, 0.4 + 0.6 * k_(t, W_HE19, W_HE19 + .4), 0.0, WINCE)
    return o, cam((4.6, 1.8, 2.2), (-0.3, 1.3, -0.3), (4.2, 1.7, 2.0), (-0.3, 1.2, -0.3), k_(t, W_HE19, L20), fov=48, t=t), DAY, {}
def s36(t):   # so he put the sack down: his hand lets go of the rope
    o = []; park(o, bare=True); dr = k_(t, X('down.', L20) - .25, X('down.', L20)); mayor_sack(o, t, 1.0, dr, WINCE)
    return o, cam((-2.8, 1.9, 3.8), (-0.7, 1.0, -0.5), (-2.6, 1.8, 3.4), (-0.8, 1.0, -0.6), k_(t, L20, W_FOR20), fov=48, t=t, shake=0.03 * pulse(t, X('down.', L20), .2)), DAY, {}
def s37(t):   # for one second: the sack alone on the snow, close; Milo's eyes peek from behind a snow lump
    o = []; park(o, bare=True); sack(o, (-1.2, 0.0, -0.9), 0.9)
    sph(o, T(1.2, 0.0, 0.4) @ S(1.0, 0.9, 0.8), C('#E4EAF4'), 0.2)
    NOSH[0] = True
    try: milo(o, 1.3, -0.2, t, SIDEEYE, dict(bounce=-0.55, kL=0.8, kR=0.8), nood=None, yaw=-0.6)
    finally: NOSH[0] = False
    return o, cam((0.2, 1.6, 4.2), (0.0, 1.2, -0.4), (0.15, 1.55, 3.7), (0.0, 1.2, -0.4), k_(t, W_FOR20, L21), fov=48, t=t), DAY, {}
def s38(t):   # I grabbed it: Milo DIVES and hugs the sack, motif ding
    o = []; park(o, bare=True); tp = L21 + 0.2; k = k_(t, L21 - .05, tp)
    NOSH[0] = True
    try: milo(o, 1.3 - 2.0 * k, -0.4, t, STAR if t > tp else DETER, dict(lean=1.2 * k, aL=-2.8 * k, aR=-2.8 * k, bounce=-0.4 * k), nood=None, yaw=-1.2)
    finally: NOSH[0] = False
    sack(o, (-1.2, 0.0, -0.9), 0.9); mayor_sack(o, t, 1.0, 1.0, VSHOCK) if False else None
    poof(o, (-0.9, 1.0, -0.6), t, tp, 1.0)
    return o, cam((0.2, 1.7, 4.0), (-0.4, 1.0, -0.6), (0.15, 1.65, 3.5), (-0.5, 1.0, -0.6), k_(t, L21, W_RULE), fov=48, t=t, shake=0.05 * pulse(t, tp, .3)), DAY, {'flash': .15 * pulse(t, tp, .12)}
def s39(t):   # rule is rule: LOW ANGLE, Milo stands with the sack over his shoulder, the mayor gasps behind
    o = []; park(o, bare=True)
    NOSH[0] = True
    try: milo(o, 0, 0.6, t, SMUG, dict(aR=-2.7, eR=0.6, sR=0.1, aL=-0.4), nood=HAM)
    finally: NOSH[0] = False
    sack(o, (0.6, 2.5, 0.2), 0.55); person(o, 'mayor', 'mayor', T(-1.6, 0, -1.4) @ RY(0.5), {**idle(t), 'face': VSHOCK, 'aL': -0.6, 'aR': -0.6}, t)
    return o, cam((-0.4, 0.6, 4.6), (0, 2.3, 0), (-0.3, 0.6, 4.0), (0, 2.4, 0), k_(t, W_RULE, L22), fov=56, t=t), DAY, {}
def s40(t):   # I opened the sack: Milo unties the gold rope, a glow comes out
    o = []; park(o, bare=True); op = k_(t, L22 + .2, W_AND22)
    sack(o, (0, 0, -0.8), 1.0, open_=op)
    NOSH[0] = True
    try: milo(o, 0.9, 0.3, t, SMUG, dict(aL=-1.6, eL=0.5), nood=HAM, yaw=-0.5)
    finally: NOSH[0] = False
    rayburst(o, (0, 2.4, -0.8), t, W_AND22 - .2, GOLD, 1.4, .5)
    return o, cam((0.4, 2.4, 4.6), (0, 1.7, -0.5), (0.35, 2.3, 4.0), (0, 1.7, -0.5), k_(t, L22, W_AND22), fov=50, t=t), DAY, {}
def s41(t):   # ...and the whole park came flying back out: overhead burst, trees + benches + rink land, color returns
    o = []; k = k_(t, W_AND22, L23)
    park(o, keep=FULL if k > 0.5 else ('trees',)) if k > 0.15 else park(o, bare=True)
    sack(o, (0, 0, -4.0), 1.6, open_=1.0)
    for i in range(10):
        kk = k_(t, W_AND22 + 0.05 * i, W_AND22 + 0.05 * i + 0.5)
        if 0 < kk < 1: pine_tree(o, *arcp((0, 3.0, -4.0), ((-1) ** i * 5.0, 0, -2 - i * 1.5), kk, 3.0)[::2], 0.5 + 0.5 * kk)
    confetti(o, (0, 5.0, -4.0), t - W_AND22, n=60, seed=3, spread=8)
    return o, cam((0, 12.0, 11.0), (0, 1.5, -4.0), (0, 11.0, 10.0), (0, 1.5, -4.0), k, fov=56, t=t, shake=0.05 * pulse(t, W_AND22 + .1, .4)), DAY, {'flash': .2 * pulse(t, W_AND22 + .1, .15)}
def s42(t):   # Grandma got her purse: it lands in her arms, STAR face
    o = []; park(o); k = k_(t, L23 - .05, L23 + .3)
    granny(o, 0, 0, t, STAR if k >= 1 else SHOCK, bag=k >= 1)
    if k < 1: purse(o, T(*arcp((0.5, 4.0, 0.8), (0, 1.15, 0.45), k, 0.5)))
    return o, cam((0.3, 2.2, 4.2), (0, 1.8, 0), (0.25, 2.1, 3.6), (0, 1.8, 0), k_(t, L23, W_BAKER23), fov=48, t=t), DAY, {}
def s43(t):   # the baker got his cake: plop onto his head
    o = []; park(o); k = k_(t, W_BAKER23 - .05, W_BAKER23 + .35)
    Hd = baker(o, 0, 0, t, STAR if k >= 1 else SHOCK, has_cake=k >= 1)
    if k < 1: cake(o, T(*arcp((0.5, 6.0, 0.4), tuple((Hd @ np.array([0, 1.0, 0, 1.0]))[:3]), k, 0.3)), 0.9)
    return o, cam((0.4, 2.7, 5.4), (0, 2.6, 0), (0.35, 2.7, 4.8), (0, 2.7, 0), k_(t, W_BAKER23, W_BUNNY), fov=50, t=t), DAY, {}
def carrot(o, M, s=1.0):
    cone(o, M @ RX(math.pi) @ S(0.08 * s, 0.35 * s, 0.08 * s), CARROT, 0.4)
    for q in (-1, 0, 1): box(o, M @ T(q * 0.03 * s, 0.1 * s, 0) @ RZ(q * 0.4), 0.015 * s, 0.1 * s, 0.015 * s, C('#3BB04A'), 0.01, 0.3)
def s44(t):   # the bunny got his carrot
    o = []; park(o); k = k_(t, W_BUNNY - .05, W_BUNNY + .35)
    bunny(o, T(0, 0, 0) @ S(1.6), t, face=HAM if k < 1 else GRIN)
    carrot(o, T(*arcp((0.4, 3.0, 0.5), (0.35, 0.9, 0.45), k, 0.4)) @ RZ(0.6), 1.3)
    return o, cam((0, 1.4, 3.6), (0, 1.0, 0), (0, 1.4, 3.1), (0, 1.0, 0), k_(t, W_BUNNY, PAT), fov=48, t=t), DAY, {}
def s45(t):   # PATRYK: the bunny screams with joy
    o = []; park(o); j = 0.3 * abs(math.sin(t * 11))
    bunny(o, T(0, j, 0) @ S(1.8 + 0.1 * abs(math.sin(t * 20))), t, face=HAMSHOUT); carrot(o, T(0.4, 0.95 + j, 0.5) @ RZ(0.6), 1.4)
    rayburst(o, (0, 1.5 + j, 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((0, 1.6, 3.8), (0, 1.5, 0), (0, 1.6, 3.2), (0, 1.5, 0), k_(t, PAT, L25), fov=48, t=t, shake=0.05), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s46(t):   # we partied: Milo (shades back on) dances with the sack, the town dances holding their stuff
    o = []; park(o); milo(o, -0.6, 0.6, t, GRIN, dance(t, 0, GRIN), nood=HAM)
    sack(o, (1.0, 0.0, 0.2), 0.6)
    folks(o, grid(6, 2, 1.6, 1.5, z0=-1.5, seed=22), t, [STAR, GRIN, GIRLLAUGH], seed=22, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    confetti(o, (0, 6.0, 0), t - L25, n=80, seed=6, spread=8)
    return o, cam((0.3, 2.6, 6.6), (0, 1.8, 0), (0.2, 2.5, 5.8), (0, 1.8, 0), k_(t, L25, W_EVEN), fov=50, t=t), DAY, {}
def s47(t):   # even the potato sang
    o = []; park(o); potato(o, T(0, 0, 0), t, 1.0 * (t > X('sang.', L25) - .1))
    return o, cam((0.6, 2.4, 6.2), (0, 2.1, 0), (0.4, 2.4, 5.4), (0, 2.1, 0), k_(t, W_EVEN, PAPA), fov=48, t=t), DAY, {}
def s48(t):   # papa fritas: the potato sings, Noodle on his head, Grandma + baker dance
    o = []; park(o); potato(o, T(0, 0, -1.0), t, 1.0); noodle(o, T(0, 3.45 + 0.1 * abs(math.sin(t * 9)), -1.0) @ S(0.8), {'face': STAR, 'arms': 1.0}, t=t)
    j = 0.2 * abs(math.sin(t * 9)); granny(o, -2.0, 0.6, t, STAR, dict(bounce=j), yaw=0.4); baker(o, 2.0, 0.6, t, STAR, dict(bounce=j), yaw=-0.4)
    confetti(o, (0, 5.0, 0), t - PAPA, n=80, seed=6, spread=6)
    return o, cam((0.8, 2.8, 7.8), (0, 2.5, 0), (-0.8, 2.8, 7.0), (0, 2.5, 0), k_(t, PAPA, PAPA + 1.6), fov=50, t=t), DAY, {}
def s49(t):   # wide party in the park
    o = []; park(o); potato(o, T(-1.5, 0, -5.0), t, 1.0)
    folks(o, grid(7, 3, 1.6, 1.6, z0=-1.0, seed=21), t, [STAR, GRIN, GIRLLAUGH], seed=21, arms=1.0, jump=0.2 * abs(math.sin(t * 9)))
    milo(o, 0.3, 2.0, t, GRIN, dance(t, 1, GRIN), nood=None); sack(o, (1.4, 0, 2.2), 0.55)
    confetti(o, (0, 6.0, -3), t - PAPA, n=80, seed=6, spread=8)
    return o, cam((0.6, 3.0, 7.6), (0.2, 1.9, 0), (0.5, 3.0, 6.9), (0.2, 1.9, 0), k_(t, PAPA + 1.6, L27), fov=52, t=t), DAY, {}
def s50(t):   # then I put the sack down to dance: Milo drops the sack and busts a move
    o = []; park(o); dk = k_(t, L27 + .2, X('down', L27))
    milo(o, -0.5, 0.4, t, GRIN, dance(t, 0, GRIN) if t > X('dance...', L27) - .2 else dict(aR=-0.6 + 0.4 * dk), nood=None)
    sack(o, (0.7, 0.6 * (1 - dk), 0.3), 0.5)
    return o, cam((0.3, 2.3, 5.0), (0, 1.6, 0), (0.25, 2.2, 4.4), (0, 1.6, 0), k_(t, L27, W_AND27), fov=48, t=t), DAY, {}
def s51(t):   # ...and Noodle took it: Noodle drags the sack away behind the dancing Milo
    o = []; park(o); x = 0.8 - 0.9 * (t - W_AND27)
    milo(o, -0.9, 0.0, t, GRIN, dance(t, 0, GRIN), nood=None)
    sack(o, (x + 0.6, 0, 0.9), 0.5); nood(o, T(x, 0, 1.2) @ RY(-0.6) @ S(1.3), t, SMUG_M if False else GRIN, 0.9)
    return o, cam((0.5, 1.5, 4.6), (0, 1.0, 0.6), (0.4, 1.4, 4.0), (0, 1.0, 0.6), k_(t, W_AND27, N3), fov=48, t=t), DAY, {}
def s52(t):   # Noodle: "Bro. Mine now." close, on top of the sack
    o = []; park(o); sack(o, (0, 0.0, -0.4), 0.85); nood(o, T(0, 1.8, 0), t, GRIN, 0.9, talk=(N3, L29 - .3))
    return o, cam((0.1, 2.3, 2.4), (0, 2.12, 0), (0.05, 2.25, 2.0), (0, 2.12, 0), k_(t, N3 - .1, L29), fov=44, t=t), DAY, {}
def s53(t):   # so now I hold everything: Milo hugging a tall stack of presents, wobbling
    o = []; park(o)
    milo(o, 0, 0.4, t, WINCE, dict(aL=-1.5, aR=-1.5, eL=0.6, eR=0.6, roll=0.04 * math.sin(t * 5)), nood=None)
    for k in range(5): present(o, T(0.05 * math.sin(t * 4 + k), 0.9 + 0.5 * k, 1.0) @ RY(0.3 * k), 0.24, PCOL[k])
    return o, cam((0.4, 2.6, 5.4), (0, 2.2, 0), (0.35, 2.5, 4.7), (0, 2.2, 0), k_(t, L29, W_BEC), fov=50, t=t), DAY, {}
def s54(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (L2 - .1, s02), (W_GONE2 - .08, s03), (L3 - .1, s04), (W_GR - .08, s05), (L4 - .08, s06), (L5 - .08, s07), (L6 - .08, s08),
        (HU - .08, s09), (HU + 1.3, s10), (L8 - .1, s11), (W_WEAR - .08, s12), (N1 - .1, s13), (W_SHOE1 - .08, s14), (L10 - .1, s15), (W_FOR10 - .08, s16),
        (L11 - .08, s17), (W_WITH - .08, s18), (L12 - .08, s19), (W_GR12 - .08, s20), (W_GONE12 - .08, s21), (L13 - .08, s22), (W_MAIL13 - .08, s23), (L14 - .08, s24),
        (W_ICE - .08, s25), (W_AND14 - .05, s26), (HEL - .1, s27), (L16 - .1, s28), (W_JUST - .08, s29), (L17 - .08, s30), (W_HIS17 - .08, s31), (N2 - .1, s32),
        (W_SHOE2 - .08, s33), (L19 - .08, s34), (W_HE19 - .08, s35), (L20 - .08, s36), (W_FOR20 - .08, s37), (L21 - .08, s38), (W_RULE - .05, s39), (L22 - .05, s40),
        (W_AND22 - .05, s41), (L23 - .08, s42), (W_BAKER23 - .08, s43), (W_BUNNY - .08, s44), (PAT - .08, s45), (L25 - .08, s46), (W_EVEN - .08, s47), (PAPA - .08, s48),
        (PAPA + 1.6, s49), (L27 - .08, s50), (W_AND27 - .08, s51), (N3 - .1, s52), (L29 - .08, s53), (W_BEC - .1, s54)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['PUT IT DOWN', 'LOSE IT FOREVER']
CATCHPHRASE = ['Bro.']
BIG_PHRASES = [['take.'], ['gone'], ['purse.'], ['cake'], ['hands.'], ['dribbling.'], ['shades.'], ['untied.'], ['claw.'], ['everything.'], ['Gone.'], ['rink,'],
               ['park.'], ['nothing.'], ['sack.'], ['full.'], ['Rule'], ['flying'], ['carrot.'], ['sang.'], ['Mine'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 30
