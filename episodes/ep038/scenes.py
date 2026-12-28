"""Episode 38 (Milo's house and yard on a snowy street): in this town, if you say mine, it belongs to everybody.
FLASH_FORWARD test (LEARNINGS Next 3 #2): frame 1 = the climax image: Milo's big face in front of his own house, stuffed with 300 people,
the crowd on his lawn; FIRST_HIT 0.3 s: the roof pops off and people pop out of the top. Then the story from the start: Grandma said my cat
(the whole town walks her cat), the baker said my cake (everybody eats it), the mailman said my bike (thirty people ride it), so nobody
says it, not even the dog. Milo gets a golden sled, stays smooth; Noodle: "Bro. Don't say it." Dan's ball smashes Milo's snowman, Milo yells
"get off my lawn! It's mine!" Zap: lawn, house, bed belong to everybody; 300 people move in, Dan dribbles on his bed ({huss} at 29 s),
Grandma cooks in his kitchen, the baker bathes in his tub, the walls bulge, the roof pops off ({helly}); somebody rides off on the golden
sled. Noodle: "Bro. Say your homework." Milo: my homework / my dishes / my snow is mine! Zap: the whole town does them; the bunny gets the
hardest homework ({patryk}); by night everybody is tired and moves out, the sled comes back, the potato sings ({papa_fritas}).
Noodle: "Bro. Smooth." Milo only says mine about homework, because... -> line 1.
No villain, no mayor; the hero's own slip causes it, Noodle's idea fixes it, the hero wins and keeps his house."""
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
STEEL = C('#C9CED8'); WOOD = C('#8B5A2B'); GRAYC = C('#9A9AA8'); BROWN = C('#B5773E'); WEB = C('#F4F4F8'); PAPER = C('#FFFFFF')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#A8B8FF', 2.3), sky=hexc('#4A62B0', 1.0), top=hexc('#22306A', 1.0), fog=hexc('#33447E', 1.0), fogn=30, fogf=110)
FIRST_HIT = 0.3
FLASH_FORWARD = True

# ---------- word times
L1 = X('In'); W_BEL = X('belongs'); L2 = X('Forever.'); L3 = X('Grandma'); W_NOW3 = X('Now', L3); L4 = X('The', W_NOW3); W_NOW4 = X('Now', L4)
L5 = X('The', W_NOW4); W_NOW5 = X('Now', L5); L6 = X('So'); W_NOT6 = X('Not', L6); L7 = X('But'); W_A7 = X('A', L7); L8 = X("I'm")
W_I8 = X('I', X('smooth.')); N1 = X('Bro.'); L10 = X('Then'); W_SMASH = X('smashed'); L11 = X('I', W_SMASH); W_ITS = X("It's"); ZAP1 = X('Zap!')
W_THEN12 = X('Then', ZAP1); W_THEN12B = X('Then', W_THEN12 + .1); L13 = X('Three'); W_DAN13 = X('Dan', L13); HU = X('Huss!'); HU2 = X('Huss!', HU + .1)
L15 = X('Grandma', HU); W_THE15 = X('The', L15); L16 = X('The', W_THE15 + .1); W_ROOF = X('roof', L16); HEL = X('What'); L18 = X('And', HEL)
W_GOLD18 = X('golden', L18); N2 = X('Bro.', L18); W_HW19 = X('homework.', N2); L20 = X('So', N2); W_MY20B = X('My', L20); W_MY20C = X('My', W_MY20B + .1)
ZAP2 = X('Zap!', L20); L22 = X('Three', ZAP2); W_WASH = X('washed', L22); W_AND22 = X('and', W_WASH); L23 = X('The', W_AND22); W_CALLED = X('called', L23)
PAT = X('Patryk!'); L25 = X('By'); W_THEY25 = X('they', X('tired,')); W_MY25 = X('My', L25); W_AND25 = X('and', W_MY25); PAPA = X('Papa')
N3 = X('Bro.', PAPA); L28 = X('So', N3); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def seg(o, a, b, col, w=0.018, emis=0.0):
    a = np.array(a, 'f4'); b = np.array(b, 'f4'); d = b - a; L = float(np.linalg.norm(d)) + 1e-6
    M = T(*((a + b) / 2)) @ RY(math.atan2(d[0], d[2])) @ RX(-math.asin(max(-1, min(1, d[1] / L))))
    box(o, M, w, w, L / 2, col, w * 0.6, 0.3, emis, shadow=False)
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)

def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'baker': cyl(o, Hd @ T(0, 0.45, 0) @ S(0.3, 0.1, 0.3), C('#FFFFFF'), 0.3); sph(o, Hd @ T(0, 0.68, 0) @ S(0.38, 0.22, 0.38), C('#FFFFFF'), 0.3)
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
def bunny(o, M, t, face=HAM, arm=0.0):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.2 * arm * (q > 0), 0.17 + 0.1 * arm * (q > 0)) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def stars(o, p, t, n=6, s=1.0):
    for i in range(n):
        a = t * 3 + i * 6.28 / n; box(o, T(p[0] + math.cos(a) * 0.45 * s, p[1] + 0.15 * math.sin(t * 5 + i), p[2] + math.sin(a) * 0.3 * s) @ RZ(a), 0.05 * s, 0.05 * s, 0.02, YEL, 0.02, 0.4, 1.2, shadow=False)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    noodle(o, T(0, 1.8, 0) @ S(1.0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': 0.4}, t=t)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bulb(o, p, k=1.0):
    if k <= 0: return
    sph(o, T(*p) @ S(0.25 * k, 0.3 * k, 0.25 * k), C('#FFF1A8'), 0.9, 2.2, shadow=False); cyl(o, T(p[0], p[1] - 0.33 * k, p[2]) @ S(0.11 * k, 0.08 * k, 0.11 * k), STEEL, 0.9)
def zapfx(o, p, t, t0, s=1.0):
    """the 'mine' zap: a gold flash ring + ray burst around something that just became everybody's"""
    rayburst(o, p, t, t0, YEL, 1.3 * s, 0.35)
    d = t - t0
    if 0 <= d <= 0.4: ring(o, T(*p) @ S(0.6 + 2.5 * d), 0.5 * s, GOLD, 0.03, 24, 1.5)

# ---------- props
def cat(o, M, t, col=GRAYC, face=HAM):
    box(o, M @ T(0, 0.4, 0), 0.2, 0.17, 0.36, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.12, 0.2 + 0.04 * math.sin(t * 12 + sx * sz), sz * 0.25), 0.06, 0.13, 0.06, col, 0.04, 0.3)
    H = M @ T(0, 0.68, 0.36); box(o, H, 0.22, 0.19, 0.18, col, 0.12, 0.35, face=face)
    for sx in (-1, 1):
        cone(o, H @ T(sx * 0.13, 0.24, 0) @ RZ(-sx * 0.25) @ S(0.08, 0.13, 0.05), col, 0.3)
        for k in (-1, 1): box(o, H @ T(sx * 0.27, -0.04 + 0.04 * k, 0.17), 0.09, 0.006, 0.006, C('#FFFFFF'), 0.003, 0.2, shadow=False)
    box(o, M @ T(0, 0.75, -0.42) @ RX(-0.3 + 0.2 * math.sin(t * 3)) @ T(0, 0.22, 0), 0.035, 0.24, 0.035, col, 0.03, 0.3)
    box(o, M @ T(0, 0.55, 0.3), 0.21, 0.04, 0.12, RED, 0.03, 0.4)
    return pt(M, (0, 0.6, 0.36))
def dog(o, M, t, col=BROWN, face=HAM, bone=True):
    box(o, M @ T(0, 0.48, 0), 0.24, 0.2, 0.42, col, 0.12, 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1): box(o, M @ T(sx * 0.15, 0.3, sz * 0.3) @ T(0, -0.12, 0), 0.07, 0.16, 0.07, col, 0.05, 0.3)
    H = M @ T(0, 0.78, 0.45); box(o, H, 0.24, 0.21, 0.2, col, 0.12, 0.35, face=face)
    box(o, H @ T(0, -0.08, 0.2), 0.1, 0.07, 0.07, col, 0.05, 0.3); sph(o, H @ T(0, -0.04, 0.28) @ S(0.045), INK, 0.8)
    for sx in (-1, 1): box(o, H @ T(sx * 0.27, 0.0, -0.02) @ RZ(sx * 0.25), 0.05, 0.16, 0.1, C('#6B4226'), 0.04, 0.3)
    box(o, M @ T(0, 0.66, -0.45) @ RX(-0.8 + 0.3 * math.sin(t * 16)) @ T(0, 0.12, 0), 0.04, 0.14, 0.04, col, 0.03, 0.3)
    if bone:
        B = M @ T(0, 0.5, 0.75); box(o, B, 0.26, 0.05, 0.05, C('#FFFFFF'), 0.04, 0.3)
        for q in (-1, 1):
            for r in (-1, 1): sph(o, B @ T(q * 0.28, r * 0.05, 0) @ S(0.07), C('#FFFFFF'), 0.3)
def present(o, M, col=RED, rib=YEL, s=1.0):
    box(o, M @ T(0, 0.4 * s, 0), 0.45 * s, 0.4 * s, 0.45 * s, col, 0.05, 0.4)
    box(o, M @ T(0, 0.4 * s, 0), 0.47 * s, 0.41 * s, 0.08 * s, rib, 0.03, 0.5); box(o, M @ T(0, 0.4 * s, 0), 0.08 * s, 0.41 * s, 0.47 * s, rib, 0.03, 0.5)
    for q in (-1, 1): sph(o, M @ T(q * 0.14 * s, 0.86 * s, 0) @ S(0.16 * s, 0.1 * s, 0.08 * s), rib, 0.5)
def gsled(o, M, t, glow=1.0):
    """the golden sled"""
    box(o, M @ T(0, 0.38, 0), 0.5, 0.06, 1.0, GOLD, 0.05, 0.95, 0.25 * glow)
    box(o, M @ T(0, 0.6, -0.95), 0.5, 0.25, 0.05, GOLD, 0.04, 0.95, 0.25 * glow)
    for s in (-1, 1):
        box(o, M @ T(s * 0.42, 0.12, 0), 0.035, 0.035, 1.05, STEEL, 0.02, 0.95)
        box(o, M @ T(s * 0.42, 0.27, 1.07) @ RX(0.9), 0.035, 0.18, 0.035, STEEL, 0.02, 0.95)
        for z in (-0.6, 0.0, 0.6): box(o, M @ T(s * 0.42, 0.25, z), 0.03, 0.12, 0.03, STEEL, 0.02, 0.9)
    if glow > 0: stars(o, pt(M, (0, 1.0, 0)), t, 6, 1.6 * glow)
def cake(o, M, bites=0.0):
    k = 1 - 0.75 * bites
    cyl(o, M @ T(0, 0.5, 0) @ S(1.6 * k + 0.2, 0.5, 1.6 * k + 0.2), C('#FFB6D9'), 0.4); cyl(o, M @ T(0, 1.0, 0) @ S(1.65 * k + 0.2, 0.06, 1.65 * k + 0.2), C('#FFFFFF'), 0.5)
    cyl(o, M @ T(0, 1.45, 0) @ S(1.1 * k + 0.1, 0.4, 1.1 * k + 0.1), C('#FFF1C2'), 0.4); cyl(o, M @ T(0, 1.85, 0) @ S(1.15 * k + 0.1, 0.05, 1.15 * k + 0.1), C('#FF6FA8'), 0.5)
    for i in range(6):
        a = i * 1.047; x = 0.7 * k * math.cos(a); z = 0.7 * k * math.sin(a)
        cyl(o, M @ T(x, 2.1, z) @ S(0.05, 0.22, 0.05), [RED, YEL, C('#4FA3FF')][i % 3], 0.4); sph(o, M @ T(x, 2.4, z) @ S(0.05, 0.08, 0.05), C('#FFE07A'), 0.3, 2.0, shadow=False)
def fork(o, p): box(o, T(*p) @ RZ(0.5), 0.025, 0.25, 0.015, STEEL, 0.01, 0.9)
def bike(o, M, col=C('#3B7BE2')):
    for q in (-1, 1):
        cyl(o, M @ T(q * 0.9, 0.55, 0) @ RX(math.pi / 2) @ S(0.55, 0.05, 0.55), INK, 0.3); cyl(o, M @ T(q * 0.9, 0.55, 0) @ RX(math.pi / 2) @ S(0.15, 0.07, 0.15), STEEL, 0.8)
    seg(o, pt(M, (-0.9, 0.55, 0)), pt(M, (0, 1.2, 0)), col, 0.06); seg(o, pt(M, (0.9, 0.55, 0)), pt(M, (0.6, 1.5, 0)), col, 0.06)
    seg(o, pt(M, (0, 1.2, 0)), pt(M, (0.6, 1.3, 0)), col, 0.06); seg(o, pt(M, (0, 0.6, 0)), pt(M, (0, 1.2, 0)), col, 0.06)
    box(o, M @ T(0.6, 1.55, 0), 0.04, 0.04, 0.35, INK, 0.02, 0.4); box(o, M @ T(0, 1.28, 0), 0.22, 0.05, 0.1, INK, 0.04, 0.3)
def snowman(o, M, smash=0.0, t=0.0):
    if smash <= 0:
        for (y, r) in ((0.55, 0.6), (1.4, 0.45), (2.05, 0.32)): sph(o, M @ T(0, y, 0) @ S(r), SNOW, 0.3)
        box(o, M @ T(0, 2.05, 0.3), 0.035, 0.035, 0.18, C('#FF8A3D'), 0.02, 0.4)
        for q in (-1, 1): sph(o, M @ T(q * 0.11, 2.15, 0.27) @ S(0.04), INK, 0.6)
        cyl(o, M @ T(0, 2.4, 0) @ S(0.22, 0.2, 0.22), INK, 0.5); box(o, M @ T(0, 1.75, 0.0), 0.36, 0.06, 0.36, RED, 0.04, 0.3)
    else:
        r = random.Random(3)
        for i in range(22):
            a = r.uniform(0, 6.28); v = r.uniform(1.5, 4.0); up = r.uniform(1.5, 4.0); d = min(smash, 0.8)
            sph(o, M @ T(math.cos(a) * v * d, max(0.12, 1.4 + up * d - 6 * d * d), math.sin(a) * v * d * 0.6 + 0.4 * d) @ S(r.uniform(0.12, 0.3)), SNOW, 0.3)
        cyl(o, M @ T(1.5 * min(smash, .8), max(0.2, 2.4 + 3 * min(smash, .8) - 7 * min(smash, .8) ** 2), 0.6) @ RZ(smash * 6) @ S(0.22, 0.2, 0.22), INK, 0.5)
def homework(o, M, s=1.0, sweat=False):
    box(o, M, 0.3 * s, 0.4 * s, 0.03 * s, PAPER, 0.01, 0.2)
    for i in range(6): box(o, M @ T(-0.04 * s, (0.28 - 0.1 * i) * s, 0.032 * s), 0.22 * s, 0.008 * s, 0.003, INK, 0.003, 0.2, shadow=False)
    box(o, M @ T(0.1 * s, 0.33 * s, 0.035 * s), 0.12 * s, 0.03 * s, 0.003, RED, 0.003, 0.3, shadow=False)
def plates(o, M, n=6, dirty=True):
    for i in range(n):
        cyl(o, M @ T(0.03 * math.sin(i * 1.7), 0.03 + 0.06 * i, 0.02 * math.cos(i)) @ S(0.32, 0.025, 0.32), C('#FFFFFF'), 0.6)
        if dirty: sph(o, M @ T(0.1 * math.sin(i * 2.3), 0.06 + 0.06 * i, 0.08 * math.cos(i * 2.1)) @ S(0.09, 0.02, 0.07), [C('#B5773E'), C('#E23B3B'), C('#35B862')][i % 3], 0.4, shadow=False)
def shovel(o, M, col=RED):
    box(o, M @ T(0, 0.55, 0), 0.025, 0.55, 0.025, WOOD, 0.01, 0.3); box(o, M @ T(0, 1.12, 0), 0.1, 0.025, 0.025, INK, 0.01, 0.3)
    box(o, M @ T(0, -0.12, 0.03) @ RX(0.2), 0.2, 0.15, 0.02, col, 0.02, 0.5)
def suitcase(o, M, col):
    box(o, M, 0.25, 0.2, 0.09, col, 0.05, 0.4); box(o, M @ T(0, 0.25, 0), 0.08, 0.04, 0.02, INK, 0.02, 0.3)

# ---------- Milo's house + yard (house at z=-4.5 facing +z, street along x at z=7.5)
HZ = -4.5; HW = 3.0; HH = 3.8; HD = 2.2
WINS = [(-1.6, 1.25), (1.6, 1.25), (-1.6, 2.95), (1.6, 2.95), (0.0, 2.95)]
def peeker(o, p, i, t, face=GRIN, arms=True):
    r = random.Random(i * 13 + 5); sh = C(r.choice(_kit._SH)); ha = C(r.choice(_kit._HA)); jig = 0.06 * math.sin(t * 9 + i)
    H = T(p[0], p[1] + jig, p[2]); box(o, H, 0.3, 0.28, 0.28, SKIN, 0.13, 0.35, face=face); box(o, H @ T(0, 0.25, -0.03), 0.32, 0.09, 0.3, ha, 0.08, 0.3)
    box(o, H @ T(0, -0.5, -0.05), 0.34, 0.24, 0.22, sh, 0.08, 0.3)
    if arms:
        for q in (-1, 1): box(o, H @ T(q * 0.45, -0.2 + 0.1 * math.sin(t * 11 + i + q), 0.05) @ RZ(q * 0.9), 0.1, 0.25, 0.1, sh, 0.06, 0.3)
def milo_house(o, t, bulge=0.0, roof=0.0, packed=0.0, x=0.0, z=HZ, faces=None):
    w = 1 + 0.16 * bulge * (1 + 0.25 * math.sin(t * 13)); hgt = 1 + 0.1 * bulge * (1 + 0.25 * math.sin(t * 13 + 1))
    M = T(x, 0, z) @ S(w, hgt, w)
    box(o, M @ T(0, HH / 2, 0), HW, HH / 2, HD, C('#7FC8F8'), 0.06, 0.2)
    box(o, M @ T(0, 0.15, 0), HW + 0.05, 0.15, HD + 0.05, C('#E9E1D2'), 0.04, 0.2)
    for i, (wx, wy) in enumerate(WINS):
        box(o, M @ T(wx, wy, HD + 0.02), 0.55, 0.5, 0.04, C('#FFFFFF'), 0.03, 0.3)
        box(o, M @ T(wx, wy, HD + 0.05), 0.45, 0.4, 0.03, C('#2A3550') if packed > 0 else C('#9FD8FF'), 0.02, 0.9, 0.25)
        for q in (-1, 1): box(o, M @ T(wx + q * 0.78, wy, HD + 0.05), 0.2, 0.5, 0.03, RED, 0.02, 0.4)
    box(o, M @ T(-0.0, 0.95, HD + 0.03), 0.5, 0.95, 0.05, C('#B5462E'), 0.04, 0.5) if packed <= 0 else box(o, M @ T(0, 0.95, HD + 0.03), 0.5, 0.95, 0.03, C('#2A3550'), 0.03, 0.3)
    box(o, M @ T(0, 2.05, HD + 0.5), 0.9, 0.06, 0.55, C('#FFFFFF'), 0.04, 0.3)
    box(o, M @ T(0, 0.08, HD + 0.9), 0.7, 0.08, 0.5, C('#D9D2C3'), 0.03, 0.1)
    # roof (lifts off with roof=1)
    R = M @ T(0, HH + 9 * eout(roof), 0.6 * roof) @ RZ(0.5 * roof) @ RX(-0.4 * roof)
    rw = HW + 0.35
    for s in (-1, 1):
        box(o, R @ T(s * rw * 0.5, 0.85, 0) @ RZ(-s * 0.62), rw * 0.6, 0.12, HD + 0.35, C('#D94A3A'), 0.05, 0.4)
        box(o, R @ T(s * rw * 0.5, 0.99, 0) @ RZ(-s * 0.62), rw * 0.58, 0.06, HD + 0.3, SNOW, 0.05, 0.2)
    box(o, R @ T(0, 0.55, 0), HW - 0.25, 0.6, HD - 0.05, C('#7FC8F8'), 0.05, 0.2)
    box(o, R @ T(1.6, 1.6, -0.4), 0.3, 0.6, 0.3, C('#B5462E'), 0.04, 0.3)
    if packed > 0:
        for i, (wx, wy) in enumerate(WINS):
            for j in range(2 if wx else 1):
                peeker(o, pt(M, (wx + (j - 0.5) * 0.45 * (wx != 0), wy + 0.05, HD + 0.32)), i * 3 + j, t, (faces or [GRIN, WINCE, VSHOCK, STAR])[(i + j) % 4])
        for j in range(3): peeker(o, pt(M, (-0.35 + 0.35 * j, 1.3 - 0.4 * (j % 2), HD + 0.4)), 40 + j, t, [YELL, GRIN, WINCE][j])
    if roof > 0:
        n = int(16 * min(1, roof * 2)); up = eout(min(1, roof * 1.6))
        for i in range(n):
            a = i * 2.4; rr = 0.6 + 2.0 * ((i * 0.37) % 1)
            mini(o, x + rr * math.cos(a) * 0.9, z + rr * math.sin(a) * 0.55, 60 + i, t, face=[STAR, GRIN, VSHOCK][i % 3], arms=1.0, y=HH * hgt - 1.2 + 1.8 * up + 0.4 * abs(math.sin(t * 9 + i)))
def yard(o, t, snow_k=0.0, smash=-1.0, man=True, night=False):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 7.5) @ S(80, 0.05, 1.7), C('#59606E'))
    for k in range(-12, 13): ground(o, T(k * 3.2, 0.08, 7.5) @ S(0.8, 0.01, 0.12), C('#F4F4F4'))
    ground(o, T(0, 0.08, 5.3) @ S(80, 0.1, 0.6), C('#DDD6C8')); ground(o, T(0, 0.05, 0.8) @ S(0.75, 0.05, 4.2), C('#DDD6C8'))
    for xx in list(range(-7, -1)) + list(range(2, 8)):
        box(o, T(xx * 0.62 + (0.3 if xx > 0 else -0.3), 0.45, 4.5), 0.05, 0.45, 0.05, C('#FFFFFF'), 0.02, 0.3)
    for s in (-1, 1):
        box(o, T(s * 3.0, 0.68, 4.5), 2.0, 0.04, 0.03, C('#FFFFFF'), 0.02, 0.3); box(o, T(s * 3.0, 0.3, 4.5), 2.0, 0.04, 0.03, C('#FFFFFF'), 0.02, 0.3)
        for k, xx in enumerate((10.5, 18.0)):
            wc, rc = HOUSE_COLS[(k * 2 + (s > 0) * 3) % 6]; house(o, s * xx, -4.0, C(wc), C(rc), 0.0, w=5.0, h=3.4, d=4.0)
            M = T(s * xx, 0, -4.0)
            for q in (-1, 1): box(o, M @ T(q * 1.45, 3.4 + 0.86, 0) @ RZ(-q * 0.6), 1.5, 0.07, 2.2, SNOW, 0.06, 0.2)
        pine_tree(o, s * 6.2, -1.0, 1.1); pine_tree(o, s * 7.0, 2.5, 0.9); lamp(o, s * 5.0, 6.0, 1.0 if night else 0.0)
    for k in range(-3, 4):
        if k: house(o, k * 7.5, 15.0, C(HOUSE_COLS[(k + 6) % 6][0]), C(HOUSE_COLS[(k + 6) % 6][1]), math.pi, w=4.5, h=3.2, d=3.2)
    if man: snowman(o, T(2.7, 0, 1.6) @ RY(-0.3), smash, t)
    if snow_k > 0:
        for i, (sx, sz) in enumerate(((-2.6, 2.6), (-3.2, 0.6), (3.4, 3.2), (2.0, -0.6))): sph(o, T(sx, 0, sz) @ S(0.9 * snow_k, 0.55 * snow_k, 0.8 * snow_k), SNOW, 0.2)
def lawn_spots(n=40, seed=2, z0=3.6, z1=-1.5):
    r = random.Random(seed); return [(r.uniform(-4.0, 4.0), r.uniform(z1, z0)) for _ in range(n) if True]

# ---------- interiors
def room(o, wall='#FFD9A8', floor='#C98A56', tiles=False):
    ground(o, T(0, -0.1, 0) @ S(9, 0.1, 9), C(floor), checker=1.0 if tiles else 0.0)
    box(o, T(0, 3.2, -3.2), 7, 3.3, 0.15, C(wall), 0.02, 0.1)
    for s in (-1, 1): box(o, T(s * 5.2, 3.2, 0), 0.15, 3.3, 6, C(wall), 0.02, 0.1)
    box(o, T(-1.7, 3.6, -3.02), 0.95, 0.85, 0.05, C('#FFFFFF'), 0.03, 0.2); box(o, T(-1.7, 3.6, -2.97), 0.8, 0.7, 0.04, C('#9FD8FF'), 0.03, 0.8, 0.35)
    box(o, T(1.7, 3.5, -3.02), 0.7, 0.55, 0.05, C('#8B5A2B'), 0.03, 0.4); box(o, T(1.7, 3.5, -2.96), 0.6, 0.45, 0.03, C('#FFC21A'), 0.02, 0.2)
    for i in range(9): sph(o, T(-3 + 0.75 * i, 5.6 - 0.12 * math.sin(i * 1.3), -3.0) @ S(0.1), [RED, YEL, C('#4FA3FF')][i % 3], 0.6, 1.0, shadow=False)
def bed(o, M, col='#3B7BE2'):
    box(o, M @ T(0, 0.38, 0), 1.0, 0.38, 1.6, WOOD, 0.06, 0.3); box(o, M @ T(0, 0.8, 0), 0.95, 0.1, 1.55, C('#FFFFFF'), 0.08, 0.2)
    box(o, M @ T(0, 1.25, -1.6), 1.05, 0.85, 0.09, WOOD, 0.05, 0.3); box(o, M @ T(0, 1.0, -1.2), 0.6, 0.12, 0.28, C('#FFFFFF'), 0.1, 0.2)
    box(o, M @ T(0, 1.12, 0.25), 0.99, 0.2, 1.0, C(col), 0.15, 0.25)
def bedroom(o, t, n=22, per=0.45, jump=0.0, face=GRIN):
    room(o, '#BFE3FF', '#C98A56'); bed(o, T(0, 0, -1.3))
    sp = [(x, z) for x, z in grid(6, 4, 1.4, 1.2, z0=1.8, seed=4) if abs(x) > 1.2][:n]
    crowd(o, sp, t, lambda i, x, z: dict(face=[face, WINCE, STAR][i % 3], arms=0.6 * (i % 2), jump=jump * abs(math.sin(t * math.pi / per + i))))
    for i, (x, z) in enumerate(((-2.8, -2.6), (-1.6, -2.7), (2.4, -2.6), (3.6, -2.4))): mini(o, x, z, 90 + i, t, face=GRIN, arms=1.0, y=0.4 * abs(math.sin(t * 7 + i)))
def kitchen(o, t):
    room(o, '#C9F2D6', '#E9E1D2', tiles=True)
    box(o, T(0, 0.85, -2.5), 4.0, 0.85, 0.6, C('#E23B3B'), 0.05, 0.4); box(o, T(0, 1.72, -2.5), 4.05, 0.05, 0.65, C('#FFFFFF'), 0.03, 0.4)
    box(o, T(-0.8, 1.8, -2.4), 0.7, 0.04, 0.5, INK, 0.03, 0.5)
    for q in (-1, 1): cyl(o, T(-0.8 + q * 0.35, 1.82, -2.4) @ S(0.18, 0.02, 0.18), C('#FF6A3A'), 0.4, 1.2, shadow=False)
    cyl(o, T(-0.8, 2.1, -2.4) @ S(0.45, 0.3, 0.45), STEEL, 0.9)
    for i in range(5): sph(o, T(-0.8 + 0.2 * math.sin(i * 2 + t), 2.6 + 0.8 * ((t * 0.8 + i / 5) % 1), -2.3) @ S(0.18 + 0.06 * i), C('#F2F2F2'), 0.1, 0.4, shadow=False)
def bathroom(o, t):
    room(o, '#BDEBF2', '#F4F4F8', tiles=True)
def tub(o, M, t, face=HAPPY):
    box(o, M @ T(0, 0.75, 0), 1.75, 0.6, 0.95, C('#FFFFFF'), 0.3, 0.8)
    r = random.Random(4)
    for i in range(34): sph(o, M @ T(r.uniform(-1.5, 1.5), 1.38 + 0.12 * r.random() + 0.03 * math.sin(t * 3 + i), r.uniform(-0.75, 0.75)) @ S(r.uniform(0.18, 0.32)), C('#F2FBFF'), 0.6, 0.15)
    Hd = person(o, 'baker', 'baker', M @ T(0.2, -0.1, -0.1), {**idle(t), 'face': face, 'aR': -2.6, 'sR': 0.3, 'eR': 0.4}, t)
    cyl(o, Hd @ T(0, 0.45, 0) @ S(0.3, 0.1, 0.3), C('#FFFFFF'), 0.3); sph(o, Hd @ T(0, 0.68, 0) @ S(0.38, 0.22, 0.38), C('#FFFFFF'), 0.3)
    sph(o, M @ T(-1.2, 1.65, 0.3) @ S(0.24, 0.2, 0.2), YEL, 0.6); sph(o, M @ T(-1.2, 1.9, 0.38) @ S(0.15), YEL, 0.6); box(o, M @ T(-1.2, 1.88, 0.55), 0.07, 0.03, 0.06, C('#F28C38'), 0.02, 0.4)

# ================= shots
def s01(t):   # FRAME 1 (flash-forward): Milo's big face, his house stuffed with people behind him, the town on his lawn; 0.3 s: the roof pops off
    o = []; yard(o, t, man=False); rk = eout(k_(t, FIRST_HIT, FIRST_HIT + 0.6))
    milo_house(o, t, bulge=1.0, roof=rk, packed=1.0)
    crowd(o, [(x, z) for x, z in lawn_spots(40, seed=1, z0=3.0, z1=-1.6) if not (z > 1.6 and abs(x - 0.4) < 1.6)], t, lambda i, x, z: dict(face=VSHOCK if t > FIRST_HIT + .1 else [GRIN, STAR, WINCE][i % 3], arms=1.0 if i % 2 else 0.3, jump=0.15 * abs(math.sin(t * 8 + i))), seed=10)
    milo(o, 0.45, 3.7, t, YELL if t > FIRST_HIT else WINCE, dict(aL=-1.0, eL=1.4, sL=0.3, aR=-1.0, eR=1.4, sR=0.3), yaw=0.15, nood=HAMSHOUT if t > FIRST_HIT else HAMFLAT, narms=1.0)
    zapfx(o, (0, HH + 1.2, HZ + 1.0), t, FIRST_HIT, 2.0)
    return o, cam((0.3, 2.05, 7.7), (0.1, 3.0, -2.0), (0.3, 2.0, 7.3), (0.1, 3.0, -2.0), k_(t, -0.2, 1.2), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), DAY, {'flash': .14 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...it belongs to everybody: a kid on the street holds up a present, ZAP, twenty hands grab it
    o = []; bright_town(o, near=2); zt = W_BEL - .05
    sp = [(1.6 * math.cos(a), 1.6 * math.sin(a) + 0.2) for a in [i * 0.52 for i in range(12)]]
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if t > zt else SIDEEYE, arms=k_(t, zt, zt + .25), yaw=math.atan2(-x, -z + 0.2)), seed=3)
    crowd(o, grid(6, 2, 1.5, 1.3, z0=-3.0, seed=4), t, face=VSHOCK if t > zt else HAPPY, arms=1.0 * (t > zt), seed=20)
    py = 2.2 + 1.3 * eout(k_(t, zt, zt + .3)); present(o, T(0, py, 0.2) @ RY(t * 2) @ S(0.7))
    zapfx(o, (0, py + 0.4, 0.2), t, zt, 1.2)
    return o, cam((0.3, 3.2, 7.0), (0, 2.4, 0), (0.3, 3.4, 6.2), (0, 2.6, 0), k_(t, L1 + 1.0, L2), fov=50, t=t, shake=0.04 * pulse(t, zt, .3)), DAY, {'flash': .1 * pulse(t, zt, .12)}
def s03(t):   # forever. no take backs: the kid cries, the present is passed hand to hand down the street
    o = []; bright_town(o, near=2); sp = [(0.5 * math.sin(i), -1.5 - 1.2 * i) for i in range(14)]
    crowd(o, sp, t, face=GRIN, arms=1.0, yaw=0.0, seed=5); u = (t - L2) * 6.0
    present(o, T(0.4 * math.sin(u * 0.3), 2.85, -1.5 - u) @ RY(t * 3) @ S(0.5))
    mini(o, 0.3, 1.2, 33, t, face=CRY, arms=0.5, yaw=0.2)
    return o, cam((0.9, 2.6, 4.4), (0.2, 2.0, -2.0), (0.8, 2.6, 3.8), (0.2, 2.0, -3.0), k_(t, L2, L3), fov=48, t=t), DAY, {}
def s04(t):   # Grandma said my cat once: Grandma hugs her cat on the sidewalk, ZAP
    o = []; bright_town(o, near=2); zt = X('my', L3)
    Hd, M, P = body(o, 'granny', 0, 0, t, HAPPY if t < zt else VSHOCK, dict(aL=-1.2, eL=1.4, aR=-1.2, eR=1.4, sL=-0.1, sR=-0.1), yaw=0.15)
    cat(o, M @ T(0, 0.95, 0.42) @ S(0.9), t); zapfx(o, pt(M, (0, 1.6, 0.6)), t, zt + .1, 1.0)
    crowd(o, grid(5, 1, 1.5, 1, z0=-3.5, seed=6), t, face=GRIN if t > zt else HAPPY, arms=1.0 * (t > zt + .2), seed=30)
    return o, close((0, 0), 3.8, 3.2, k_(t, L3, W_NOW3), t, h=2.1, up=0.2, yaw=0.15, shake=0.03 * pulse(t, zt + .1, .3)), DAY, {'flash': .1 * pulse(t, zt + .1, .12)}
def s05(t):   # now the whole town walks her cat: one cat, thirty leashes, the whole town walks it down the street; Grandma alone at the back
    o = []; bright_town(o, near=3); z = -3.0 * (t - W_NOW3); c = cat(o, T(0.3, 0, z) @ RY(math.pi), t, face=HAMSHOUT)
    sp = [(-2.6 + 1.3 * (i % 5) + 0.3 * (i // 5 % 2), z + 1.6 + 1.2 * (i // 5)) for i in range(25)]
    crowd(o, sp, t, lambda i, x, zz: dict(face=[GRIN, STAR, HAPPY][i % 3], yaw=math.pi, jump=0.06 * abs(math.sin(t * 9 + i))), seed=40)
    for i, (x, zz) in enumerate(sp): seg(o, c, (x + 0.6, 1.1, zz - 0.1), RED, 0.012)
    body(o, 'granny', 0.2, z + 9.0, t, CRY, walk(t, 7, 0.4), yaw=math.pi)
    return o, cam((5.5, 5.0, z + 13.0), (0.0, 1.0, z + 3.0), (5.2, 4.8, z + 12.4), (0.0, 1.0, z + 3.0), 0.0, fov=52, t=t), DAY, {}
def s06(t):   # the baker said my cake: the baker proudly with a giant cake, ZAP
    o = []; bright_town(o, near=2); zt = X('my', L4); cake(o, T(1.5, 0, -0.6))
    body(o, 'baker', -1.0, 0.4, t, GRIN if t < zt else VSHOCK, dict(aR=-1.6, eR=0.4, sR=0.5), yaw=0.4)
    zapfx(o, (1.5, 2.6, -0.2), t, zt + .1, 1.6)
    return o, cam((-0.6, 2.4, 6.0), (0.3, 1.8, -0.2), (-0.5, 2.4, 5.2), (0.3, 1.8, -0.2), k_(t, L4, W_NOW4), fov=48, t=t, shake=0.03 * pulse(t, zt + .1, .3)), DAY, {'flash': .1 * pulse(t, zt + .1, .12)}
def s07(t):   # now everybody eats it, every day: a ring of people with forks eats the cake down, the baker crying in the middle
    o = []; bright_town(o, near=2); b = k_(t, W_NOW4, L5 + .1); cake(o, T(0, 0, -0.6), b)
    sp = [(2.4 * math.cos(a), -0.6 + 2.0 * math.sin(a)) for a in [i * 0.57 + 0.3 for i in range(11)]]
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if (t * 4 + i) % 2 < 1 else STAR, yaw=math.atan2(-x, -(z + 0.6)), arms=0.4 + 0.3 * math.sin(t * 12 + i)), seed=50)
    for x, z in sp: fork(o, (x * 0.8, 1.6 + 0.2 * math.sin(t * 12 + x), z * 0.8 - 0.1))
    body(o, 'baker', 0.2, 2.2, t, CRY, yaw=0.0)
    return o, cam((0.4, 6.5, 8.0), (0, 1.0, 0), (0.4, 6.0, 7.2), (0, 1.0, 0), k_(t, W_NOW4, L5), fov=50, t=t), DAY, {}
def s08(t):   # the mailman said my bike: the mailman next to his shiny bike, ZAP
    o = []; bright_town(o, near=2); zt = X('my', L5); bike(o, T(1.0, 0, 0.3) @ RY(0.3))
    body(o, 'mail', -0.6, 0.6, t, GRIN if t < zt else VSHOCK, dict(aR=-1.4, eR=0.2, sR=0.4), yaw=0.35)
    zapfx(o, (1.0, 1.6, 0.6), t, zt + .1, 1.3)
    return o, cam((0.0, 2.2, 6.0), (0.3, 1.6, 0.2), (0.0, 2.2, 5.2), (0.3, 1.6, 0.2), k_(t, L5, W_NOW5), fov=48, t=t, shake=0.03 * pulse(t, zt + .1, .3)), DAY, {'flash': .1 * pulse(t, zt + .1, .12)}
def s09(t):   # now thirty people ride it: a wobbling tower of thirty people on one bike rolls down the street
    o = []; bright_town(o, near=3); x = -6 + 4.5 * (t - W_NOW5); wob = 0.06 * math.sin(t * 6)
    B = T(x, 0, 0) @ RY(math.pi / 2) @ RZ(wob); bike(o, T(x, 0, 0) @ RY(-math.pi / 2) @ RX(wob))
    rows = [5, 5, 4, 4, 3, 3, 2, 2, 1, 1]; n = 0
    for r, k in enumerate(rows):
        for j in range(k):
            P = T(x, 1.25 + 1.75 * r, 0) @ RZ(wob * (1 + r * 0.3)); pp = pt(P, ((j - (k - 1) / 2) * 0.95, 0, 0))
            mini(o, pp[0] + r * wob * 0.6, pp[2], 70 + n, t, face=[GRIN, WINCE, STAR, VSHOCK][n % 4], arms=1.0 if r == len(rows) - 1 else 0.4, yaw=math.pi / 2, y=pp[1]); n += 1
    mini(o, x - 4.0, 1.5, 99, t, face=CRY, yaw=math.pi / 2)
    return o, cam((x + 1.0, 6.0, 16.0), (x, 8.0, 0), (x + 1.5, 6.0, 15.0), (x, 8.0, 0), k_(t, W_NOW5, L6), fov=54, t=t), DAY, {}
def s10(t):   # so nobody says it: the whole street, everybody presses their lips together, hands behind backs
    o = []; bright_town(o, near=2); crowd(o, grid(6, 4, 1.4, 1.6, z0=1.0, seed=7), t, lambda i, x, z: dict(face=[SIDEEYE, WINCE, NEUTRAL][i % 3], nod=0.1), seed=60)
    return o, cam((0.5, 3.0, 7.5), (0, 1.9, -1.0), (0.4, 2.9, 6.6), (0, 1.9, -1.0), k_(t, L6, W_NOT6), fov=50, t=t), DAY, {'sat': 0.9}
def s11(t):   # not even the dog: close, the dog hugs his bone, lips shut, side-eye
    o = []; bright_town(o, near=2); dog(o, T(0, 0, 0) @ RY(0.2) @ S(1.6), t, face=SIDEEYE if t < X('dog.') + .3 else HAMFLAT)
    crowd(o, grid(4, 1, 1.5, 1, z0=-3.5, seed=8), t, face=SIDEEYE, seed=70)
    return o, cam((0.8, 1.6, 4.2), (0, 1.0, 0.3), (0.7, 1.5, 3.6), (0, 1.0, 0.3), k_(t, W_NOT6, L7), fov=46, t=t), DAY, {}
def s12(t):   # but today I got the best present ever: Milo in his yard, a giant present, the lid pops
    o = []; yard(o, t); milo_house(o, t)
    pop = back(k_(t, X('ever.', L7) - .2, X('ever.', L7) + .15)); present(o, T(-1.3, 0, 1.8) @ S(1.3), C('#3B7BE2'), GOLD)
    if pop > 0: box(o, T(-1.3, 1.15 + 1.5 * pop, 1.8) @ RZ(0.5 * pop), 0.62, 0.06, 0.62, C('#3B7BE2'), 0.04, 0.4)
    milo(o, 0.4, 2.3, t, GRIN, dict(aL=-1.4, eL=0.4, sL=0.3), yaw=-0.4, nood=GRIN)
    return o, cam((0.6, 2.6, 8.4), (-0.3, 1.6, 1.6), (0.5, 2.5, 7.4), (-0.3, 1.6, 1.6), k_(t, L7, W_A7), fov=48, t=t), DAY, {}
def s13(t):   # a golden sled: the golden sled rises out of the present, sparkles, Milo star eyes
    o = []; yard(o, t); milo_house(o, t); up = back(k_(t, W_A7 - .1, W_A7 + .4))
    gsled(o, T(-0.4, 0.3 + 1.2 * up, 1.6) @ RY(0.6 + 0.4 * up) @ RX(-0.25), t, 1.0)
    milo(o, 1.1, 2.6, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.4, sR=0.4), yaw=-0.5, nood=STAR)
    rayburst(o, (-0.4, 1.8, 1.8), t, W_A7 + .2, YEL, 1.5, 0.35)
    return o, cam((0.6, 2.2, 6.6), (0.0, 1.8, 1.6), (0.5, 2.2, 6.0), (0.0, 1.9, 1.6), k_(t, W_A7, L8), fov=46, t=t), DAY, {'flash': .12 * pulse(t, W_A7 + .2, .12)}
def s14(t):   # I'm a player. I stay smooth.: low angle, Milo leans back on the golden sled, cool
    o = []; yard(o, t); milo_house(o, t); gsled(o, T(0.2, 0, 2.2) @ RY(0.3), t, 0.5)
    milo(o, -0.4, 2.6, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, roll=0.06, lean=-0.08), yaw=0.4, nood=HAM)
    return o, cam((0.6, 1.0, 7.0), (-0.3, 2.3, 2.6), (0.4, 1.1, 6.4), (-0.3, 2.35, 2.6), k_(t, L8, W_I8), fov=46, t=t), DAY, {}
def s15(t):   # I never slip: close, finger guns
    o = []; yard(o, t); milo_house(o, t)
    milo(o, 0, 2.4, t, GRIN, dict(aL=-1.5, eL=0.1, aR=-1.5, eR=0.1, sL=-0.1, sR=-0.1, tilt=0.12), nood=HAMFLAT)
    return o, close((0, 2.4), 4.2, 3.4, k_(t, W_I8, N1), t, h=2.25), DAY, {}
def s16(t):   # Noodle: "Bro. Don't say it."
    o = []; yard(o, t); milo_house(o, t); return ncu(o, t, N1, X('it.', N1) + .3, DAY, flat=True)
def s17(t):   # then Dan's basketball bounced into my yard: Dan on the street, his ball bounces over the fence
    o = []; yard(o, t); milo_house(o, t); u = k_(t, X('bounced', L10) - .2, W_SMASH + .1)
    body(o, 'dan', 2.4, 6.6, t, GRIN if u < 0.3 else WINCE, {'aR': -0.5 - 0.5 * math.sin(t * 12.5)} if u <= 0 else dict(aR=-2.4, aL=-2.4, sL=0.3, sR=0.3), yaw=-0.6)
    bx = 3.1 - 0.4 * u; bz = 6.9 - 5.3 * u; by = (drib(t) if u <= 0 else 0.3 + 2.6 * abs(math.sin(math.pi * u * 2)) * (1 - 0.3 * u)); ballp(o, (bx, by, bz))
    milo(o, -1.2, 2.0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.6, nood=HAM)
    return o, cam((-0.8, 3.0, 12.5), (2.6, 1.3, 5.0), (-0.6, 2.9, 11.8), (2.6, 1.3, 4.4), k_(t, L10, W_SMASH), fov=50, t=t), DAY, {}
def s18(t):   # ...and smashed my snowman: BOOM, the snowman explodes, the hat flies
    o = []; yard(o, t, smash=max(0.001, k_(t, W_SMASH, W_SMASH + .6)) if t > W_SMASH else -1); milo_house(o, t)
    if t < W_SMASH: ballp(o, (2.7 - 0.6 * (W_SMASH - t), 1.6, 1.6 + 4 * (W_SMASH - t)))
    else: ballp(o, (2.7 - 3 * (t - W_SMASH), 0.3 + 1.5 * abs(math.sin((t - W_SMASH) * 6)), 1.6 - 1.5 * (t - W_SMASH)))
    rayburst(o, (2.7, 1.6, 1.8), t, W_SMASH, SNOW, 1.6, 0.35)
    return o, cam((1.6, 2.0, 6.2), (2.6, 1.4, 1.6), (1.6, 2.0, 5.6), (2.6, 1.4, 1.6), k_(t, W_SMASH - .2, L11), fov=46, t=t, shake=0.07 * pulse(t, W_SMASH, .4)), DAY, {'flash': .15 * pulse(t, W_SMASH, .12)}
def s19(t):   # I yelled, hey, get off my lawn!: close, Milo shouting, finger pointing, the street stops
    o = []; yard(o, t, smash=1.0); milo_house(o, t); crowd(o, [(x, 7.0 + 1.2 * (i % 2)) for i, x in enumerate(range(-5, 6, 2))], t, face=SIDEEYE, yaw=math.pi, seed=80)
    milo(o, 0, 2.4, t, YELL, dict(aR=-1.6, eR=0.0, sR=0.0, lean=0.08), yaw=math.pi + 0.1, nood=VSHOCK)
    return o, cam((0.6, 2.5, -1.2), (0.0, 2.15, 2.4), (0.5, 2.45, -0.6), (0.0, 2.15, 2.4), k_(t, L11, W_ITS), fov=44, t=t, shake=0.03), DAY, {}
def s20(t):   # it's mine!: low angle, Milo screams it, shout rings, Noodle covers his eyes
    o = []; yard(o, t, smash=1.0); milo_house(o, t)
    milo(o, 0, 2.4, t, YELL, dict(aL=-2.6, aR=-2.6, sL=0.35, sR=0.35, lean=-0.06), yaw=0.0, nood=VSHOCK, narms=1.0)
    for i in range(3):
        d = (t - W_ITS - 0.12 * i)
        if 0 < d < 0.6: ring(o, T(0, 2.3, 2.9) @ S(0.5 + 3 * d), 0.5, C('#FFFFFF'), 0.03, 24, 1.0)
    return o, cam((0.3, 1.1, 6.4), (0, 2.3, 2.4), (0.25, 1.2, 5.8), (0, 2.35, 2.4), k_(t, W_ITS, ZAP1), fov=48, t=t, shake=0.05), DAY, {}
def s21(t):   # Zap! the lawn belonged to everybody: gold flash on the lawn, the whole street runs onto it
    o = []; yard(o, t, smash=1.0); milo_house(o, t); k = eout(k_(t, ZAP1 + .1, W_THEN12))
    sp = lawn_spots(34, seed=3, z0=3.8, z1=-1.2)
    crowd(o, [(x, z + (1 - k) * 6.5) for x, z in sp], t, lambda i, x, z: dict(face=STAR if k > 0.9 else GRIN, arms=1.0 if i % 2 else 0.0, jump=0.25 * abs(math.sin(t * 9 + i)), yaw=math.pi * (1 - k)), seed=90)
    zapfx(o, (0, 0.8, 1.5), t, ZAP1, 3.0)
    milo(o, -3.8, 3.2, t, VSHOCK, dict(aL=-2.0, aR=-2.0), yaw=0.6, nood=HAMSHOUT)
    return o, cam((0.4, 5.5, 13.0), (0, 1.2, 1.0), (0.3, 5.0, 12.0), (0, 1.2, 1.0), k_(t, ZAP1, W_THEN12), fov=52, t=t, shake=0.04 * pulse(t, ZAP1, .35)), DAY, {'flash': .2 * pulse(t, ZAP1, .12)}
def s22(t):   # then my house: a stream of people runs into the front door
    o = []; yard(o, t, smash=1.0); milo_house(o, t); r = (t - W_THEN12) * 5.0
    for i in range(16):
        u = ((r + i * 0.55) % 9.0); z = HZ + HD + 0.3 + (8.0 - u); x = 0.25 * math.sin(i * 1.7) * (u > 1)
        if z > HZ + HD + 0.6: mini(o, x, z, 120 + i, t, face=STAR, yaw=math.pi, jump=0.15 * abs(math.sin(t * 10 + i)))
    zapfx(o, (0, 2.0, HZ + HD + 0.5), t, W_THEN12, 2.0)
    return o, cam((3.2, 3.0, 8.0), (0, 1.6, -2.0), (2.9, 2.9, 7.4), (0, 1.6, -2.0), k_(t, W_THEN12, W_THEN12B), fov=48, t=t), DAY, {}
def s23(t):   # then my bed: inside, people dive into Milo's bed
    o = []; bedroom(o, t, n=14, jump=0.2)
    for i in range(4):
        u = k_(t, W_THEN12B + 0.12 * i, W_THEN12B + 0.12 * i + .35); mini(o, -0.6 + 0.4 * i, -1.0 + 3 * (1 - u), 140 + i, t, face=STAR, arms=1.0, lean=1.2 * u, y=0.9 + 0.8 * math.sin(math.pi * u))
    zapfx(o, (0, 1.6, -1.0), t, W_THEN12B + .1, 1.5)
    return o, cam((0.4, 4.4, 5.6), (0, 1.3, -1.0), (0.3, 4.2, 4.9), (0, 1.3, -1.0), k_(t, W_THEN12B, L13), fov=50, t=t), DAY, {}
def s24(t):   # three hundred people moved in: the house from outside, faces in every window, a line still going in
    o = []; yard(o, t, smash=1.0); milo_house(o, t, bulge=0.3 * k_(t, L13, W_DAN13), packed=1.0)
    crowd(o, [(0.3 * math.sin(i), HZ + HD + 1.2 + 0.85 * i) for i in range(10)], t, face=GRIN, yaw=math.pi, seed=150)
    crowd(o, lawn_spots(16, seed=5, z0=4.0, z1=0.5), t, face=STAR, arms=1.0, seed=160)
    return o, cam((0.6, 2.6, 10.5), (0, 2.6, -2.5), (0.5, 2.6, 9.6), (0, 2.7, -2.5), k_(t, L13, W_DAN13), fov=52, t=t), DAY, {}
def s25(t):   # Dan dribbled on my bed: Dan standing on Milo's bed, dribbling
    o = []; bedroom(o, t, n=12, face=VSHOCK)
    body(o, 'dan', 0, -1.1, t, GRIN, {'aR': -0.5 - 0.5 * math.sin(t * 12.5), 'bounce': 0.2 * abs(math.sin(t * 6))}, y=1.0); ballp(o, (0.75, 1.0 + drib(t), -0.7))
    return o, cam((0.6, 2.6, 4.2), (0, 2.4, -1.1), (0.5, 2.6, 3.6), (0, 2.5, -1.1), k_(t, W_DAN13, HU), fov=48, t=t), DAY, {}
def s26(t):   # huss huss huss: Dan low angle on the bed, the whole room dribbles on the beat
    o = []; per = 0.45; bedroom(o, t, n=16, per=per, jump=0.15, face=GRIN)
    body(o, 'dan', 0, -1.1, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12}, y=1.0)
    ballp(o, (0.8, 1.0 + drib(t, per), -0.6), 0.3)
    for i, (x, z) in enumerate(grid(6, 4, 1.4, 1.2, z0=1.8, seed=4)[:16]):
        if abs(x) > 1.2: ballp(o, (x + 0.7, drib(t + 0.07 * i, per), z + 0.45), 0.24)
    return o, cam((-0.6, 1.4, 3.6), (0.1, 2.9, -1.1), (0.5, 1.5, 3.1), (0.1, 3.0, -1.1), k_(t, HU, HU2), fov=50, t=t), DAY, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s27(t):   # huss from above: the whole house is a bouncing basketball party, the roof jumps on the beat
    o = []; yard(o, t, smash=1.0); per = 0.45; b = abs(math.sin(t * math.pi / per))
    milo_house(o, t, bulge=0.5 * b, packed=1.0)
    crowd(o, lawn_spots(26, seed=6, z0=4.0, z1=0.5), t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.3 * abs(math.sin(t * math.pi / per + i))), seed=170)
    for i, (x, z) in enumerate(lawn_spots(26, seed=6, z0=4.0, z1=0.5)): ballp(o, (x + 0.7, drib(t + 0.05 * i, per), z + 0.4), 0.25)
    return o, cam((3.0, 8.0, 13.0), (0, 2.0, -0.5), (2.6, 7.4, 12.0), (0, 2.0, -0.5), k_(t, HU2, L15), fov=50, t=t), DAY, {}
def s28(t):   # Grandma cooked in my kitchen: Grandma stirring a giant pot, steam, people queue with bowls
    o = []; kitchen(o, t); body(o, 'granny', -0.8, -1.3, t, GRIN, dict(aR=-1.3 + 0.3 * math.sin(t * 8), eR=0.8, sR=-0.2), yaw=math.pi * 0.0 + 0.2)
    crowd(o, [(x, z) for x, z in grid(6, 2, 1.3, 1.3, z0=1.0, seed=9) if abs(x) > 1.6], t, face=STAR, arms=0.5, seed=180)
    return o, cam((1.4, 2.8, 5.0), (-0.6, 1.9, -1.6), (1.2, 2.7, 4.4), (-0.6, 1.9, -1.6), k_(t, L15, W_THE15), fov=48, t=t), DAY, {}
def s29(t):   # the baker took a bath in my tub: the baker in Milo's bubble bath with a rubber duck, waving
    o = []; bathroom(o, t); tub(o, T(0, 0, -1.4), t, GRIN)
    crowd(o, [(-3.2, -1.8), (3.2, -1.8), (-3.6, 0.2), (3.6, 0.2)], t, face=WINCE, yaw=0.0, seed=190)
    return o, cam((0.8, 2.6, 4.8), (0, 1.6, -1.4), (0.7, 2.5, 4.2), (0, 1.6, -1.4), k_(t, W_THE15, L16), fov=48, t=t), DAY, {}
def s30(t):   # the house got so full, the walls bulged: outside, the house swells and wobbles, windows full of faces
    o = []; yard(o, t, smash=1.0); milo_house(o, t, bulge=0.4 + 1.2 * k_(t, L16, W_ROOF), packed=1.0, faces=[WINCE, VSHOCK, YELL, SCARED])
    crowd(o, lawn_spots(14, seed=7, z0=4.0, z1=1.5), t, face=VSHOCK, seed=200)
    return o, cam((0.5, 2.4, 11.5), (0, 3.0, -3.0), (0.4, 2.5, 10.0), (0, 3.2, -3.0), k_(t, L16, W_ROOF), fov=52, t=t, shake=0.02 + 0.04 * k_(t, L16, W_ROOF)), DAY, {}
def s31(t):   # ...and the roof popped off: BANG, the roof flies into the sky, people pop up out of the top
    o = []; yard(o, t, smash=1.0); rk = eout(k_(t, X('popped', L16) - .05, HEL - .1))
    milo_house(o, t, bulge=1.4, roof=rk, packed=1.0)
    crowd(o, lawn_spots(14, seed=7, z0=4.0, z1=1.5), t, face=VSHOCK, arms=1.0, seed=200)
    rayburst(o, (0, HH + 1.5, HZ + 1.0), t, X('popped', L16), YEL, 3.0, 0.4)
    return o, cam((0.5, 3.0, 13.5), (0, 4.4, -3.0), (0.4, 3.0, 12.5), (0, 5.2, -3.0), k_(t, W_ROOF - .1, HEL), fov=54, t=t, shake=0.08 * pulse(t, X('popped', L16), .45)), DAY, {'flash': .25 * pulse(t, X('popped', L16), .12)}
def s32(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; yard(o, t, smash=1.0); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, L18), fov=44, t=t, sway=0), DAY, HELLY
def s33(t):   # and somebody rode away on my golden sled: a stranger zooms down the street on it
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0); x = -1.5 + 9.0 * k_(t, X('rode', L18) - .1, W_GOLD18 + .4)
    M = T(x, 0, 7.5) @ RY(math.pi / 2); gsled(o, M, t, 0.6); mini(o, x - 0.2, 7.5, 210, t, face=STAR, arms=1.0, yaw=math.pi / 2, y=0.15)
    for i in range(6): box(o, T(x - 1.5 - 0.6 * i, 0.4 + 0.2 * (i % 3), 7.5 + 0.3 * math.sin(i)), 0.4, 0.012, 0.012, SNOW, 0.01, 0.3, 1.4, shadow=False)
    milo(o, -1.0, 3.3, t, VSHOCK, dict(aR=-1.6, eR=0.0, sR=0.2), yaw=0.9, nood=HAMFLAT)
    return o, cam((x + 2.5, 2.4, 12.5), (x, 1.1, 7.5), (x + 2.5, 2.4, 12.5), (x, 1.1, 7.5), 0.0, fov=50, t=t), DAY, {}
def s34(t):   # ...my golden sled: close, Milo cries, the house roofless behind him
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    milo(o, 0, 2.4, t, CRY, dict(nod=0.1), yaw=0.0, nood=SAD)
    return o, close((0, 2.4), 3.9, 3.3, k_(t, W_GOLD18, N2), t, h=2.25), DAY, {'sat': 0.8}
def s35(t):   # Noodle: "Bro. Say your homework."
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    nood = ncu(o, t, N2, W_HW19 + .5, DAY, flat=True)
    if t > W_HW19 - .1: homework(o, T(0.75, 2.25, 0.25) @ RZ(-0.2) @ S(0.5))
    return nood
def s36(t):   # so I yelled, my homework is mine!: Milo on the porch holds his homework up high, light bulb
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    P = dict(aR=-2.7, eR=0.2, sR=0.2, aL=-0.4); Hd, M, _ = milo(o, 0, 2.6, t, YELL, P, yaw=0.0, nood=GRIN, narms=1.0)
    homework(o, hand_mat(M, 'milo', {**idle(t), **P}, 1) @ T(0, -0.25, 0.1) @ S(1.0))
    bulb(o, pt(Hd, (-0.5, 0.9, 0)), back(k_(t, L20, L20 + .25))); zapfx(o, (0.6, 3.6, 2.7), t, X('mine!', L20), 1.2)
    return o, cam((0.4, 1.6, 7.2), (0, 2.6, 2.6), (0.35, 1.7, 6.4), (0, 2.65, 2.6), k_(t, L20, W_MY20B), fov=46, t=t), DAY, {'flash': .1 * pulse(t, X('mine!', L20), .12)}
def s37(t):   # my dishes are mine!: Milo holds up a tower of dirty plates
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    milo(o, 0, 2.6, t, YELL, dict(aL=-1.3, eL=1.3, aR=-1.3, eR=1.3, sL=-0.1, sR=-0.1), nood=GRIN)
    plates(o, T(0, 1.55, 3.25), 14); zapfx(o, (0, 2.6, 3.3), t, X('mine!', W_MY20B), 1.2)
    return o, close((0, 2.6), 4.2, 3.6, k_(t, W_MY20B, W_MY20C), t, h=2.25), DAY, {'flash': .1 * pulse(t, X('mine!', W_MY20B), .12)}
def s38(t):   # my snow is mine!: Milo points at a whole mountain of snow on his lawn
    o = []; yard(o, t, snow_k=1.6, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    milo(o, -1.4, 3.0, t, YELL, dict(aR=-1.6, eR=0.0, sR=0.5), yaw=0.8, nood=GRIN)
    zapfx(o, (2.0, 1.3, 1.5), t, X('mine!', W_MY20C), 2.0)
    return o, cam((-2.6, 2.4, 8.2), (0.6, 1.6, 1.8), (-2.4, 2.4, 7.4), (0.6, 1.6, 1.8), k_(t, W_MY20C, ZAP2), fov=48, t=t), DAY, {'flash': .1 * pulse(t, X('mine!', W_MY20C), .12)}
def s39(t):   # Zap! now the whole town had to do it: gold flash, every face in the town drops, VSHOCK
    o = []; yard(o, t, snow_k=1.6, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0, faces=[VSHOCK, WINCE, VSHOCK, YELL])
    crowd(o, lawn_spots(30, seed=8, z0=4.2, z1=-1.0), t, lambda i, x, z: dict(face=VSHOCK if t > ZAP2 + .1 else STAR, arms=0.0 if t > ZAP2 + .1 else 1.0), seed=220)
    zapfx(o, (0, 2.5, 1.5), t, ZAP2, 3.2)
    milo(o, 0.0, 5.0, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4), yaw=math.pi, nood=GRIN)
    return o, cam((0.5, 3.4, 10.5), (0, 1.8, 1.0), (0.4, 3.3, 9.6), (0, 1.8, 1.0), k_(t, ZAP2, L22), fov=52, t=t, shake=0.05 * pulse(t, ZAP2, .35)), DAY, {'flash': .2 * pulse(t, ZAP2, .12)}
def s40(t):   # three hundred people did my math: rows of desks on the lawn, everybody scribbling Milo's homework
    o = []; yard(o, t, snow_k=1.6, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0, faces=[WINCE, SAD, WINCE, CRY])
    for i, (x, z) in enumerate(grid(5, 4, 1.6, 1.5, z0=3.5, seed=11)):
        box(o, T(x, 0.74, z + 0.6), 0.55, 0.04, 0.32, C('#F2C27A'), 0.03, 0.4); homework(o, T(x, 0.79, z + 0.6) @ RX(-math.pi / 2) @ S(0.8))
        mini(o, x, z, 230 + i, t, face=[WINCE, SAD, CRY][i % 3], nod=0.35, arms=0.25 + 0.06 * math.sin(t * 20 + i))
    milo(o, 3.4, 4.4, t, SMUG, dict(aR=-2.5, eR=1.7, sR=0.4, lean=-0.1), yaw=-0.5, nood=GRIN)
    return o, cam((2.0, 5.2, 10.5), (0, 0.8, 1.5), (1.8, 4.9, 9.6), (0, 0.8, 1.5), k_(t, L22, W_WASH), fov=50, t=t), DAY, {}
def s41(t):   # washed my plates: a line of people washing plates in buckets, plates flying from hand to hand
    o = []; yard(o, t, snow_k=1.6, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    for i in range(6):
        x = -3.2 + 1.3 * i; mini(o, x, 1.5, 260 + i, t, face=[WINCE, SAD][i % 2], arms=0.5 + 0.2 * math.sin(t * 14 + i))
        cyl(o, T(x, 0.35, 2.15) @ S(0.4, 0.35, 0.4), C('#4FA3FF'), 0.6); cyl(o, T(x, 0.71, 2.15) @ S(0.36, 0.02, 0.36), C('#BFE9FF'), 0.9, 0.2)
        plates(o, T(x + 0.5, 0, 2.9), 4 + (i * 3) % 6, dirty=i % 2 == 0)
        u = ((t * 2.0 + i * 0.33) % 1); cyl(o, T(x + 1.3 * u, 1.6 + 0.7 * math.sin(math.pi * u), 1.9) @ RZ(u * 6) @ S(0.3, 0.025, 0.3), C('#FFFFFF'), 0.6)
    return o, cam((0.2, 2.6, 8.0), (0, 1.3, 1.8), (0.2, 2.5, 7.2), (0, 1.3, 1.8), k_(t, W_WASH, W_AND22), fov=48, t=t), DAY, {}
def s42(t):   # and shoveled my street: the whole town shovels, snow flies everywhere
    o = []; yard(o, t, snow_k=1.6 * (1 - k_(t, W_AND22, L23)), smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    r = random.Random(12)
    for i, (x, z) in enumerate(grid(7, 2, 1.4, 1.5, z0=8.2, seed=12)):
        mini(o, x, z, 290 + i, t, face=[WINCE, SAD, YELL][i % 3], arms=0.45 + 0.25 * math.sin(t * 10 + i), lean=0.25, yaw=math.pi)
        shovel(o, T(x, 0.1, z - 0.6) @ RX(-0.5 - 0.3 * math.sin(t * 10 + i)) @ S(1.3))
        for j in range(3):
            u = ((t * 1.5 + i * 0.17 + j * 0.33) % 1); sph(o, T(x + 0.6 * u, 0.6 + 2.0 * math.sin(math.pi * u), z - 0.6 - 1.4 * u) @ S(0.13), SNOW, 0.3)
    return o, cam((0.5, 3.8, 1.0), (0, 1.0, 8.0), (0.5, 3.6, 1.8), (0, 1.0, 8.0), k_(t, W_AND22, L23), fov=50, t=t), DAY, {}
def s43(t):   # the bunny got the hardest homework: tiny bunny under a towering stack of homework, sweating
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    bunny(o, T(0, 0, 1.5) @ S(1.7), t, face=CRY if t > X('hardest', L23) else WINCE)
    for i in range(int(4 + 26 * k_(t, L23, X('homework', L23) + .2))): homework(o, T(0.05 * math.sin(i * 2.1), 1.85 + 0.07 * i, 1.6) @ RX(-math.pi / 2) @ RZ(0.3 * math.sin(i * 1.3)) @ S(1.0))
    crowd(o, grid(5, 1, 1.5, 1, z0=-0.5, seed=13), t, face=VSHOCK, seed=310)
    return o, cam((0.5, 2.5, 6.5), (0, 2.6, 1.5), (0.4, 2.6, 5.8), (0, 2.8, 1.5), k_(t, L23, W_CALLED), fov=48, t=t), DAY, {}
def s44(t):   # ...and called for help: the bunny drops the stack, cups his paws to yell
    o = []; yard(o, t, smash=1.0); milo_house(o, t, roof=1.0, packed=1.0)
    bunny(o, T(0, 0, 1.5) @ S(1.8), t, face=YELL, arm=1.0)
    for i in range(14):
        u = k_(t, W_CALLED - .1, PAT); homework(o, T(1.2 * math.sin(i * 2.1) * u * 2, max(0.05, 1.85 + 0.07 * i - 2.0 * u), 1.6 + 1.0 * math.cos(i * 1.7) * u) @ RX(-math.pi / 2 + 2 * u * (i % 3)) @ S(1.0))
    return o, cam((0.2, 1.8, 5.0), (0, 1.5, 1.5), (0.2, 1.7, 4.4), (0, 1.5, 1.5), k_(t, W_CALLED, PAT), fov=48, t=t), DAY, {}
def s45(t):   # PATRYK!: the bunny screams, the crowd jumps
    o = []; yard(o, t, smash=1.0); crowd(o, grid(6, 2, 1.5, 1.4, z0=-1.0, seed=6), t, face=VSHOCK, jump=0.15 * abs(math.sin(t * 9)), seed=320)
    bunny(o, T(0, 0.4, 0.5) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.1), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.7), (0, 1.75, 0.5), (0, 1.55, 3.6), (0, 1.75, 0.5), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s46(t):   # by night they were so tired: night, the whole town slumps on Milo's lawn, yawning, nodding off
    o = []; yard(o, t, smash=1.0, night=True); milo_house(o, t, roof=1.0, packed=1.0, faces=[SAD, WINCE, SAD, NEUTRAL])
    crowd(o, lawn_spots(30, seed=9, z0=4.0, z1=-1.0), t, lambda i, x, z: dict(face=[SAD, WINCE, NEUTRAL][i % 3], nod=0.45 + 0.1 * math.sin(t * 2 + i), lean=0.2), seed=330)
    sph(o, T(6.0, 16.0, -30.0) @ S(3.0), C('#FFF6D0'), 0.3, 1.6, shadow=False)
    return o, cam((0.5, 3.4, 11.0), (0, 2.2, -0.5), (0.4, 3.2, 10.0), (0, 2.2, -0.5), k_(t, L25, W_THEY25), fov=52, t=t), NIGHT, {}
def s47(t):   # ...they all moved out: everybody drags a suitcase out of the gate and down the street
    o = []; yard(o, t, smash=1.0, night=True); milo_house(o, t, roof=1.0); r = (t - W_THEY25) * 4.0
    for i in range(18):
        u = r + i * 0.7; z = 1.0 + u; x = 0.3 * math.sin(i) if z < 7.0 else (z - 7.0) * (1 if i % 2 else -1)
        if z < 16: mini(o, x, min(z, 7.5), 340 + i, t, face=[SAD, WINCE][i % 2], yaw=0.0 if z < 7 else (math.pi / 2 if i % 2 else -math.pi / 2)); suitcase(o, T(x + 0.75, 0.5, min(z, 7.5)), C(_kit._SH[i % 10]))
    sph(o, T(6.0, 16.0, -30.0) @ S(3.0), C('#FFF6D0'), 0.3, 1.6, shadow=False)
    return o, cam((0.2, 4.0, -1.0), (0, 0.8, 7.0), (0.2, 3.8, -0.4), (0, 0.8, 7.5), k_(t, W_THEY25, W_MY25), fov=52, t=t), NIGHT, {}
def s48(t):   # my sled came back: the golden sled flies back over the street and lands in Milo's arms, STAR
    o = []; yard(o, t, smash=1.0, night=True); milo_house(o, t, roof=0.0); u = k_(t, W_MY25 - .1, W_AND25)
    gsled(o, T(-5 + 5.2 * u, 0.4 + 2.8 * math.sin(math.pi * u) + 0.3 * u, 2.6 + 0.2 * u) @ RY(1.2 * (1 - u)), t, 1.0)
    milo(o, 0.3, 2.9, t, STAR if u > 0.85 else VSHOCK, dict(aL=-1.2, aR=-1.2, eL=0.6, eR=0.6, sL=-0.1, sR=-0.1), yaw=-0.3, nood=STAR)
    rayburst(o, (0.2, 1.4, 3.2), t, W_AND25 - .05, YEL, 1.6, 0.35)
    return o, cam((0.8, 2.6, 8.4), (-0.5, 1.8, 2.6), (0.7, 2.5, 7.6), (-0.3, 1.8, 2.6), k_(t, W_MY25 - .1, W_AND25), fov=50, t=t), NIGHT, {'flash': .12 * pulse(t, W_AND25 - .05, .12)}
def s49(t):   # ...and the potato sang: Papa Frita pops up out of the snow mountain
    o = []; yard(o, t, smash=1.0, night=True, snow_k=1.0); milo_house(o, t); up = back(k_(t, X('potato', W_AND25) - .15, X('potato', W_AND25) + .25))
    potato(o, T(0.5, -2.6 * (1 - up), 2.0) @ RY(-0.2), t, .5)
    return o, cam((0.4, 2.4, 9.0), (0.5, 2.2, 1.8), (0.4, 2.4, 8.2), (0.5, 2.3, 1.8), k_(t, W_AND25, PAPA), fov=46, t=t), NIGHT, {}
def party(o, t):
    yard(o, t, smash=1.0, night=True); milo_house(o, t); potato(o, T(1.4, 0, 1.0) @ S(1.1), t, 1.)
    gsled(o, T(-1.6, 0, 2.8) @ RY(0.4), t, 0.6); milo(o, -1.6, 2.8, t, GRIN, dance(t), nood=HAMSHOUT, narms=1., y=0.42)
    bunny(o, T(0.0, 0, 3.4) @ S(1.4), t, face=GRIN)
    crowd(o, grid(7, 2, 1.5, 1.4, z0=0.6, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1., jump=.3 * abs(math.sin(t * 9 + i))), seed=360)
    confetti(o, (0, 4.5, 2), t - PAPA, n=90, seed=6, spread=7)
def s50(t):
    o = []; party(o, t); return o, cam((-.6, 2.5, 8.6), (-0.2, 2.0, 2.0), (.6, 2.5, 7.8), (-0.2, 2.1, 2.0), k_(t, PAPA, PAPA + 1.5), fov=54, t=t), NIGHT, {}
def s51(t):
    o = []; party(o, t); return o, cam((0, 9.0, 11.0), (0, 1.4, 2.4), (0, 7.6, 10.2), (0, 1.6, 2.4), k_(t, PAPA + 1.5, N3), fov=52, t=t), NIGHT, {}
def s52(t):   # Noodle: "Bro. Smooth."
    o = []; yard(o, t, smash=1.0, night=True); milo_house(o, t); return ncu(o, t, N3, X('Smooth.', N3) + .4, NIGHT, face0=GRIN)
def s53(t):   # so now I only say mine about homework. because...: close, Milo chills on the golden sled with his homework, smug
    o = []; yard(o, t, smash=1.0); milo_house(o, t); gsled(o, T(0, 0, 2.4), t, 0.4)
    P = dict(aR=-1.2, eR=1.2, sR=0.1, aL=-2.5, eL=1.7, sL=0.4, lean=-0.1); Hd, M, _ = milo(o, 0, 2.4, t, SMUG if t < W_BEC else SIDEEYE, P, y=0.42, nood=GRIN)
    homework(o, hand_mat(M, 'milo', {**idle(t), **P}, 1) @ T(0, -0.2, 0.15) @ S(0.8))
    return o, close((0, 2.4), 3.9, 3.3, k_(t, L28, W_BEC), t, h=2.6), DAY, {}
def s54(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_BEL - .2, s02), (L2 - .05, s03), (L3 - .1, s04), (W_NOW3 - .08, s05), (L4 - .1, s06), (W_NOW4 - .08, s07), (L5 - .1, s08),
        (W_NOW5 - .08, s09), (L6 - .1, s10), (W_NOT6 - .1, s11), (L7 - .1, s12), (W_A7 - .1, s13), (L8 - .1, s14), (W_I8 - .1, s15), (N1 - .1, s16),
        (L10 - .1, s17), (W_SMASH - .2, s18), (L11 - .1, s19), (W_ITS - .08, s20), (ZAP1 - .05, s21), (W_THEN12 - .08, s22), (W_THEN12B - .08, s23),
        (L13 - .1, s24), (W_DAN13 - .08, s25), (HU - .08, s26), (HU2 - .08, s27), (L15 - .1, s28), (W_THE15 - .08, s29), (L16 - .1, s30),
        (W_ROOF - .1, s31), (HEL - .1, s32), (L18 - .1, s33), (W_GOLD18 - .08, s34), (N2 - .1, s35), (L20 - .1, s36), (W_MY20B - .08, s37),
        (W_MY20C - .08, s38), (ZAP2 - .05, s39), (L22 - .08, s40), (W_WASH - .08, s41), (W_AND22 - .08, s42), (L23 - .1, s43), (W_CALLED - .08, s44),
        (PAT - .08, s45), (L25 - .1, s46), (W_THEY25 - .08, s47), (W_MY25 - .1, s48), (W_AND25 - .08, s49), (PAPA - .08, s50), (PAPA + 1.5, s51),
        (N3 - .1, s52), (L28 - .1, s53), (W_BEC - .1, s54)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SAY MINE', '= LOSE IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['mine,'], ['everybody.'], ['cat.'], ['cake.'], ['bike.'], ['dog.'], ['golden', 'sled.'], ['smooth.'], ['snowman.'], ['mine!'], ['Zap!'],
               ['bed.'], ['kitchen.'], ['tub.'], ['off.'], ['homework.'], ['math,'], ['plates'], ['street.'], ['help.'], ['back,'], ['sang.'],
               ['Smooth.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 38
