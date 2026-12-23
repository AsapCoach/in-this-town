"""Episode 23: whoever wakes up first gets every present. Built on the ep022 model: faces + crowd + hook text in frame 1,
~1.35 s shots, no end card, last shot = first shot (loop). Noodle (nocturnal) wins, Milo loses."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
import cast as _cast
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped) at or after `after`"""
    w0 = word.lower().strip('.,!?"\'')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.lower().strip('.,!?"\'') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); WOOD = C('#8B5A2B')
CHARS['mom'] = dict(CHARS['adult2'], shirt=C('#FF8A5C'), pants=C('#3A4A7A'), hair=C('#5A3218'), hairstyle='long', face=HAPPY, scale=1.06)
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
STYLE['mom'] = dict(badge=BADGE_HEART)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#A8B4FF', 2.3), sky=hexc('#5A6CC0', 1.0), top=hexc('#1B2A6A', 1.0), fog=hexc('#2A3A7A', 1.0))
NROOM = dict(ENV_ROOM, sunc=hexc('#B8C4FF', 1.75), sky=hexc('#C8D0FF', 0.9))
MORN = dict(ENV_ROOM, sunc=hexc('#FFE8C8', 2.0))

# Milo without his shades (Noodle takes them, 47.7 s onwards)
NOSH = [False]
_ph = _cast.player_head
def _player_head(o, Hd, hc, t=0.0, shades=True): return _ph(o, Hd, hc, t, shades and not NOSH[0])
_cast.player_head = _player_head

# ---------- word times
L1 = X('In'); W_EVERY = X('every'); L2 = X('Sleep'); W_AND2 = X('and', L2); W_EMPTY = X('empty.')
L3 = X('So'); W_GR = X('Grandma'); W_PAN = X('frying'); L4 = X('The', W_PAN); W_CLOCKS = X('clocks.'); L5 = X('The', W_CLOCKS); W_CHIM = X('chimney.')
N1 = X('He', W_CHIM); W_SANTA = X('Santa.'); L7 = X('And', W_SANTA); W_BALL = X('basketball.'); HU = X('Huss!'); L9 = X('Me?')
W_ALARM = X('Alarm', L9); L10 = X('But', L9); W_MID = X('midnight...'); W_WHOLE = X('the', W_MID); W_ASLEEP = X('asleep')
L11 = X('Everybody.'); W_EXC = X('Except'); L12 = X('Noodle.'); L13 = X('He', L12); W_TOOK = X('and', L13); W_TOWN13 = X('town.', W_TOOK)
L14 = X('All'); W_CHEEKS = X('cheeks.'); HEL = X('What'); L16 = X('By'); W_GR2 = X('Grandma', L16); L17 = X('Then', W_GR2); PAT = X('Patryk!')
L19 = X('The', PAT); W_WHO = X('Who'); L20 = X('His', W_WHO); L21 = X('But', L20); W_SO = X('so', L21); W_MINE = X('mine!'); W_RICH = X('rich!')
N2 = X('No,'); W_MINE2 = X('Mine.'); L23 = X('He', W_MINE2); L24 = X('Then', L23); W_SUN = X('Sunflower'); W_KEPT = X('kept', W_SUN)
L25 = X('He', W_KEPT); W_EVB = X('Everybody', L25); L26 = X('The', W_EVB); W_POT = X('potato'); PAPA = X('Papa')
L28 = X('Well...'); W_NSAYS = X('Noodle', L28); L29 = X('So', W_NSAYS); W_BEC = X('Because...')

# ---------- props
PCOL = ['#E23B3B', '#3B7BE2', '#35B862', '#FF6FA8', '#8A5CF0', '#FFC21A', '#2CC4C4']
RCOL = ['#FFD23F', '#FFFFFF', '#E23B3B', '#FFFFFF', '#FFD23F', '#E23B3B', '#FFFFFF']
def present(o, M, sx, sy=None, sz=None, i=0, bow=True):
    sy = sx if sy is None else sy; sz = sx if sz is None else sz; m = min(sx, sy, sz)
    col, rib = C(PCOL[i % 7]), C(RCOL[i % 7]); B = M @ T(0, sy, 0)
    box(o, B, sx, sy, sz, col, 0.06 * m + 0.004, 0.45)
    box(o, B, sx * 0.17, sy * 1.012, sz * 1.012, rib, 0.02 * m + 0.002, 0.6); box(o, B, sx * 1.012, sy * 1.012, sz * 0.17, rib, 0.02 * m + 0.002, 0.6)
    if bow:
        for s in (-1, 1): sph(o, M @ T(s * 0.3 * m, 2 * sy + 0.16 * m, 0) @ RZ(-s * 0.5) @ S(0.3 * m, 0.16 * m, 0.13 * m), rib, 0.6)
def pile(o, x, z, n=24, r0=1.8, seed=2, s=1.0):
    r = random.Random(seed)
    for i in range(n):
        k = r.random(); a = r.random() * 6.28; R = (1 - k) * r0
        present(o, T(x + math.cos(a) * R, k * 1.4 * s, z + math.sin(a) * R) @ RY(r.random() * 3), r.uniform(.22, .42) * s, i=i)
def xtree(o, x, z, s=1.0, t=0.0, gifts=0, star=True):
    cyl(o, T(x, 0.3 * s, z) @ S(0.15 * s, 0.3 * s, 0.15 * s), C('#6B4226'), 0.2)
    for h, r in ((0.9, 0.9), (1.6, 0.7), (2.2, 0.45)): cone(o, T(x, h * s, z) @ S(r * s, 0.8 * s, r * s), C('#2E8B57'), 0.35)
    cols = [RED, YEL, C('#4FA3FF'), C('#FF6FA8')]
    for i in range(12):
        a = i * 2.4; hh = 0.6 + 0.15 * i; r = (0.95 - 0.065 * i) * s
        sph(o, T(x + math.cos(a) * r * 0.75, hh * s, z + math.sin(a) * r * 0.75) @ S(0.07 * s), cols[i % 4], 0.6, 0.8 + 0.6 * (math.sin(t * 4 + i) > 0))
    if star: sph(o, T(x, 2.75 * s, z) @ S(0.14 * s), YEL, 0.6, 1.2)
    rr = random.Random(5)
    for i in range(gifts):
        a = -2.4 + i * 0.75; R = 1.0 * s + 0.25 * (i % 2)
        present(o, T(x + math.cos(a) * R, 0, z + 0.5 + math.sin(a) * R * 0.5) @ RY(rr.random()), (0.22 + 0.1 * (i % 3)) * s, i=i)
def room(o, wall='#FFD9A8', floor='#C98A56'):
    ground(o, T(0, -0.1, 0) @ S(9, 0.1, 9), C(floor))
    box(o, T(0, 3.2, -3.2), 7, 3.3, 0.15, C(wall), 0.02, 0.1)
    box(o, T(-1.7, 3.6, -3.02), 0.95, 0.85, 0.05, C('#FFFFFF'), 0.03, 0.2); box(o, T(-1.7, 3.6, -2.97), 0.8, 0.7, 0.04, C('#9FD8FF'), 0.03, 0.8, 0.35)
    for i in range(9): sph(o, T(-3 + 0.75 * i, 5.6 - 0.12 * math.sin(i * 1.3), -3.0) @ S(0.1), [RED, YEL, C('#4FA3FF')][i % 3], 0.6, 1.0, shadow=False)
def bed(o, M, col='#3B7BE2'):
    box(o, M @ T(0, 0.38, 0), 1.0, 0.38, 1.6, WOOD, 0.06, 0.3); box(o, M @ T(0, 0.8, 0), 0.95, 0.1, 1.55, C('#FFFFFF'), 0.08, 0.2)
    box(o, M @ T(0, 1.25, -1.6), 1.05, 0.85, 0.09, WOOD, 0.05, 0.3); box(o, M @ T(0, 1.0, -1.2), 0.6, 0.12, 0.28, C('#FFFFFF'), 0.1, 0.2)
    box(o, M @ T(0, 1.12, 0.25), 0.99, 0.2, 1.0, C(col), 0.15, 0.25)
def sleepy(o, H, z=0.346, t=0.0, bubble=True):
    box(o, H @ T(0, 0.065, z), 0.31, 0.105, 0.004, SKIN, 0.003, 0.3, shadow=False)
    for sx in (-1, 1): box(o, H @ T(sx * 0.13, 0.045, z + 0.006) @ RZ(sx * 0.12), 0.085, 0.014, 0.003, INK, 0.004, 0.2, shadow=False)
    if bubble: sph(o, H @ T(0.1, -0.07, z + 0.06) @ S(0.05 + 0.035 * (0.5 + 0.5 * math.sin(t * 3))), C('#BFE8FF'), 0.9, 0.4, shadow=False)
def sleeper(o, name, M, t, face=NEUTRAL, asleep=True, pose=None):
    """lying in bed M (bed()), head on the pillow, face up"""
    R = M @ T(0, 1.12, 1.05) @ RX(-math.pi / 2)
    Hd = person(o, name, name, R, {'face': face, 'aL': 0.05, 'aR': 0.05, **(pose or {})}, t)
    if asleep: sleepy(o, Hd, t=t)
    return Hd
def hand(root, body, side, a, e=0.16, s_=0.05):
    sc = CHARS[body].get('scale', 1.0)
    return root @ S(sc) @ T(0, 0.92, 0) @ T(side * 0.63, 0.88, 0) @ RZ(side * s_) @ RX(a) @ T(0, -0.46, 0) @ RX(-e) @ T(0, -0.45, 0)
def pan(o, M):
    box(o, M @ T(0, -0.05, 0), 0.04, 0.3, 0.04, INK, 0.03, 0.4); cyl(o, M @ T(0, -0.62, 0.0) @ RX(math.pi / 2) @ S(0.36, 0.04, 0.36), C('#2A2A30'), 0.7)
def granny(o, x, z, t, face=NEUTRAL, asleep=True, a=-1.35, yaw=0.0, crying=False):
    R = T(x, 0, z) @ RY(yaw); Hd = person(o, 'granny', 'granny', R, {**idle(t), 'face': face, 'aR': a, 'eR': 0.16, 'sR': 0.05, 'nod': 0.25 if asleep else 0.0}, t)
    P = hand(R, 'granny', 1, a)[:3, 3]
    if not crying: cyl(o, T(P[0], P[1] + 0.62, P[2] + 0.06) @ RX(math.pi / 2) @ S(0.34, 0.04, 0.34), C('#2A2A30'), 0.7); box(o, T(P[0], P[1] + 0.12, P[2]), 0.035, 0.2, 0.035, INK, 0.03, 0.4)
    else: cyl(o, R @ T(0.0, 1.66, 0.62) @ RX(0.25) @ S(0.36, 0.04, 0.36), C('#2A2A30'), 0.7); box(o, R @ T(0.5, 1.66, 0.62), 0.2, 0.03, 0.035, INK, 0.03, 0.4)
    if asleep: sleepy(o, Hd, t=t)
    if crying:
        for i in range(4):
            k = ((t * 1.6 + i * 0.25) % 1); sph(o, Hd @ T(-0.13 + 0.26 * (i % 2), 0.0 - 0.6 * k, 0.4) @ S(0.04, 0.06, 0.04), C('#6FC3FF'), 0.9, 0.6, shadow=False)
    return Hd
def alarm(o, M, t, ring=0.0):
    R = M @ RZ(0.22 * ring * math.sin(t * 70)) @ T(0, 0.04 * ring * abs(math.sin(t * 35)), 0)
    cyl(o, R @ T(0, 0.42, 0) @ RX(math.pi / 2) @ S(0.36, 0.12, 0.36), RED, 0.6); cyl(o, R @ T(0, 0.42, 0.11) @ RX(math.pi / 2) @ S(0.3, 0.02, 0.3), C('#FFFFFF'), 0.4)
    box(o, R @ T(0, 0.5, 0.14), 0.02, 0.12, 0.01, INK, 0.01, 0.3); box(o, R @ T(0.07, 0.42, 0.14), 0.09, 0.02, 0.01, INK, 0.01, 0.3)
    for q in (-1, 1): sph(o, R @ T(q * 0.2, 0.8, 0) @ S(0.13, 0.09, 0.13), YEL, 0.8); box(o, R @ T(q * 0.18, 0.08, 0), 0.03, 0.08, 0.03, INK, 0.02, 0.3)
def clockface(o, M, t, h=4.0, m=0.0):
    cyl(o, M @ RX(math.pi / 2) @ S(0.5, 0.06, 0.5), C('#FFFFFF'), 0.5); tor(o, M @ RX(math.pi / 2) @ S(0.5, 0.5, 0.5), RED, 0.5)
    for i in range(12): box(o, M @ RZ(i * 0.5236) @ T(0, 0.4, 0.07), 0.015, 0.04, 0.01, INK, 0.005, 0.2)
    box(o, M @ T(0, 0, 0.08) @ RZ(-m * 6.283) @ T(0, 0.17, 0), 0.02, 0.19, 0.01, INK, 0.005, 0.3); box(o, M @ T(0, 0, 0.09) @ RZ(-h * 0.5236) @ T(0, 0.11, 0), 0.03, 0.12, 0.01, RED, 0.005, 0.3)
def santa(o, Hd):
    cone(o, Hd @ T(0, 0.62, -0.05) @ RX(-0.25) @ S(0.36, 0.5, 0.36), RED, 0.3); cyl(o, Hd @ T(0, 0.4, 0) @ S(0.4, 0.07, 0.4), C('#FFFFFF'), 0.2)
    sph(o, Hd @ T(0, 0.98, -0.22) @ S(0.1), C('#FFFFFF'), 0.2)
    sph(o, Hd @ T(0, -0.3, 0.3) @ S(0.3, 0.22, 0.1), C('#FFFFFF'), 0.2)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def drib(t, per=0.5): return 0.27 + 0.75 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3); box(o, M @ T(q * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, WOOD, 0.06, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def bunny(o, M, t, face=HAM):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33, 0.17) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def seeds(o, M, n=14, seed=3, spread=0.5):
    r = random.Random(seed)
    for i in range(n):
        S_ = M @ T(r.uniform(-spread, spread), 0.04, r.uniform(-spread, spread) * 0.6) @ RY(r.random() * 3) @ RZ(1.4)
        sph(o, S_ @ S(0.035, 0.07, 0.025), C('#3A3A40'), 0.5); box(o, S_ @ T(0, 0, 0.022), 0.008, 0.06, 0.004, C('#F2F2F2'), 0.003, 0.3, shadow=False)

# ---------- Noodle with cheeks / shades
def cheeks(o, B, k, gifts=False, t=0.0):
    if k <= 0.01: return
    for q in (-1, 1): sph(o, B @ T(q * (0.3 + 0.5 * k), -0.08 - 0.06 * k, 0.05) @ S(0.12 + 0.4 * k, 0.11 + 0.34 * k, 0.1 + 0.3 * k), FUR, 0.3)
    if gifts:
        for i, (x, a) in enumerate(((-0.12, 0.3), (0.05, -0.2), (0.16, 0.5))): present(o, B @ T(x, -0.2, 0.3) @ RZ(a) @ RX(-0.4), 0.06, i=i + 1, bow=False)
def nshades(o, B):
    for q in (-1, 1): box(o, B @ T(q * 0.13, 0.08, 0.31), 0.11, 0.065, 0.02, C('#0E0E12'), 0.03, 1.0); box(o, B @ T(q * 0.11, 0.1, 0.335) @ RZ(0.5), 0.04, 0.008, 0.005, C('#9FB4D8'), 0.004, 0.9, 0.5, shadow=False)
    box(o, B @ T(0, 0.11, 0.31), 0.06, 0.012, 0.02, GOLD, 0.01, 0.95)
def nood(o, M, t, face=HAM, arms=0.3, k=0.0, gifts=False, shades=False, bounce=0.0):
    B = noodle(o, M, {'face': face, 'arms': arms, 'bounce': bounce}, t=t); cheeks(o, B, k, gifts, t)
    if shades: nshades(o, B)
    return B
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, k=0.0, shades=False, gifts=False):
    nood(o, T(0, 1.8, 0), t, HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0), 0.4, k, gifts, shades)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nf=HAM, narms=0.3, nscale=0.62, nk=0.0, nsh=False):
    M = T(x, 0, z) @ RY(yaw); Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if nf is not None: nood(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), t, nf, narms, nk, False, nsh)
    return Hd
def k_(t, a, b): return ramp(t, a, b)
def mini_head(x, z, i, yaw=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0, jump=0.0):
    r = random.Random(i * 31 + 7); r.choice(_SH_); r.choice(_PA_); r.choice(_HA_); s = r.uniform(0.94, 1.1)
    return T(x, y + jump, z) @ RY(yaw) @ S(s) @ T(0, 0.92, 0) @ RX(lean) @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0), s
import kit as _kit
_SH_, _PA_, _HA_ = _kit._SH, _kit._PA, _kit._HA
def gift_crowd(o, spots, t, fn, seed=0, hold=True):
    for i, (x, z) in enumerate(spots):
        d = dict(face=HAPPY); d.update(fn(i, x, z) or {}); mini(o, x, z, i + seed, t, **d)
        if hold:
            H, s = mini_head(x, z, i + seed, d.get('yaw', 0.0), y=d.get('y', 0.0), jump=d.get('jump', 0.0))
            present(o, T(x, d.get('y', 0.0) + d.get('jump', 0.0), z) @ RY(d.get('yaw', 0.0)) @ T(0, 0.95, 0.42), 0.26, 0.2, 0.18, i=i + seed)
def sleep_crowd(o, spots, t, k, seed=0, face=VSHOCK):
    """k 0 -> 1: wide awake -> heads drop, everybody asleep standing"""
    for i, (x, z) in enumerate(spots):
        kk = cl(k * 1.6 - (i % 5) * 0.12); nod = 0.55 * kk; lean = 0.18 * kk * (1 if i % 2 else -0.6); tilt = 0.3 * kk * (1 if i % 3 else -1)
        mini(o, x, z, i + seed, t, face=face if kk < 0.3 else NEUTRAL, nod=nod, lean=lean, tilt=tilt)
        if kk >= 0.3: sleepy(o, mini_head(x, z, i + seed, 0.0, nod, lean, tilt)[0], t=t + i, bubble=i % 3 == 0)
P1 = grid(7, 6, 1.35, 1.35, z0=-3.0, seed=3)

# ================= shots
def s01(t):   # FRAME 1: Milo's face, the whole town behind him grabbing presents
    o = []; bright_town(o); pile(o, 0, -6.5, 30, 2.2, s=1.3)
    gift_crowd(o, P1, t, lambda i, x, z: dict(face=STAR if i % 3 == 0 else GRIN, arms=0.0, jump=0.14 * abs(math.sin(t * 7 + i))))
    milo(o, 0, 0.6, t, SHOCK, dict(aL=-1.5, eL=1.9, sL=-0.1), nf=HAMSHOUT, narms=1.0)
    return o, cam((0.3, 3.35, 6.6), (0.15, 2.35, 0), (0.2, 3.0, 5.3), (0.12, 2.3, 0), k_(t, -0.2, 1.0), fov=46, t=t), DAY, {}
def s02(t):   # ...every present: the crowd rushes the pile
    o = []; bright_town(o); kk = eout((t - W_EVERY) / 0.5); pile(o, 0, -1.0, 34, 2.0, s=1.2)
    gift_crowd(o, [(x * (1 - 0.25 * kk), z + 1.5 * kk) for x, z in grid(7, 3, 1.5, 1.3, z0=-3.0, seed=4)], t, lambda i, x, z: dict(face=STAR, arms=1.0, jump=0.25 * abs(math.sin(t * 9 + i))), hold=False)
    rayburst(o, (0, 2.6, -0.4), t, W_EVERY + 0.15, YEL, 2.2, .4)
    return o, cam((0, 2.9, 7.4), (0, 1.6, -1), (0, 2.6, 6.0), (0, 1.6, -1), kk, fov=48, t=t, shake=0.05 * pulse(t, W_EVERY + .2, .3)), DAY, {'flash': 0.25 * pulse(t, W_EVERY + .1, .12)}
def s03(t):   # sleep in...
    o = []; room(o, '#BFE3FF'); bed(o, T(0, 0, 0), '#FF6FA8'); sleeper(o, 'zoe', T(0, 0, 0), t, GIRL); xtree(o, 1.9, -1.6, 1.3, t, 5)
    for i in range(4): present(o, T(-1.6 + 0.2 * i, 0, 0.6 - 0.6 * i), 0.3, i=i + 2)
    return o, cam((0.6, 4.2, 2.9), (0.1, 1.1, -0.9), (0.45, 3.8, 2.3), (0.05, 1.1, -0.95), k_(t, L2, W_AND2), fov=44, t=t), MORN, {}
def s04(t):   # ...and your tree is empty
    o = []; room(o, '#FFD9A8'); xtree(o, 0.6, -1.6, 1.6, t, 0)
    person(o, 'zoe', 'zoe', T(-0.9, 0, 0.3) @ RY(0.4), {**idle(t), 'face': SHOCK if t < W_EMPTY else CRY, 'aL': -0.4, 'aR': -0.4, 'nod': 0.1}, t)
    return o, cam((-0.2, 2.7, 6.0), (0, 2.0, -0.6), (-0.1, 2.5, 4.8), (-0.3, 1.9, -0.4), k_(t, W_AND2, L3), fov=46, t=t), MORN, {'sat': 0.75 if t > W_EMPTY else 1.0}
def s05(t):   # so nobody sleeps: night street full of wide-awake people
    o = []; bright_town(o); crowd(o, grid(6, 4, 1.5, 1.45, z0=-0.6, seed=7), t, lambda i, x, z: dict(face=VSHOCK if i % 2 else SCARED, tilt=0.04 * math.sin(t * 23 + i)))
    return o, cam((0, 3.0, 7.4), (0, 1.9, -1.5), (0, 2.7, 6.2), (0, 1.9, -1.5), k_(t, L3, W_GR), fov=46, t=t, shake=0.015), NIGHT, {}
def s06(t):   # Grandma asleep standing, frying pan
    o = []; bright_town(o); granny(o, 0, 0, t); crowd(o, grid(5, 2, 1.6, 1.5, z0=-3.2, seed=9), t, face=VSHOCK)
    return o, close((0, 0), 4.4, 3.4, k_(t, W_GR, L4), t, h=2.25), NIGHT, {}
def s07(t):   # the baker and nineteen alarm clocks
    o = []; room(o, '#C8B8FF', '#8A6A4A'); bed(o, T(0, 0, 0), '#E8453C'); r = random.Random(4); ring = 1.0 if t > W_CLOCKS - .05 else 0.0
    Hd = sleeper(o, 'baker', T(0, 0, 0), t, VSHOCK if ring else NEUTRAL, asleep=not ring, pose={'bounce': 0.0})
    for i in range(19):
        x = r.uniform(-1.6, 1.6); z = r.uniform(-1.3, 1.6); y = 1.3 if abs(x) < 0.9 else 0.0
        if abs(x) < 0.75 and z < 0.2: x = 1.25 * (1 if x > 0 else -1); y = 0.0
        alarm(o, T(x, y, z) @ RY(r.uniform(-.5, .5)) @ S(0.75), t + i, ring)
    return o, cam((0.2, 4.2, 3.3), (0, 1.1, -0.4), (0.1, 3.9, 2.8), (0, 1.1, -0.5), k_(t, L4, L5), fov=46, t=t, shake=0.06 * ring), NROOM, {'flash': 0.25 * pulse(t, W_CLOCKS, .12)}
def roof(o, t, hat=0.0):
    bright_town(o); box(o, T(0, 1.6, -1.2), 3.2, 1.6, 2.0, C('#9AD3F5'), 0.05, 0.2)
    R = T(0, 3.25, -1.2) @ RX(0.22); box(o, R, 3.4, 0.14, 2.3, C('#34495E'), 0.06, 0.3); box(o, R @ T(0, 0.16, 0), 3.4, 0.05, 2.3, C('#FFFFFF'), 0.04, 0.2)
    box(o, T(1.9, 4.2, -1.8), 0.4, 0.9, 0.4, C('#B5523B'), 0.04, 0.2); box(o, T(1.9, 5.12, -1.8), 0.46, 0.08, 0.46, C('#FFFFFF'), 0.04, 0.2)
    return R
def s08(t):   # mailman asleep on the roof next to the chimney
    o = []; R = roof(o, t); Hd = person(o, 'mail', 'mail', T(1.05, 3.55, -1.25) @ RY(-0.5) @ RZ(0.12), {'face': NEUTRAL, 'aR': -1.4, 'eR': 0.9, 'sR': -0.3, 'nod': 0.3, 'tilt': -0.25, 'kL': 0.5, 'kR': 0.5}, t); sleepy(o, Hd, t=t)
    cyl(o, Hd @ T(0, 0.38, 0) @ S(0.4, 0.06, 0.4), C('#24345A'), 0.4); cyl(o, Hd @ T(0, 0.5, 0) @ S(0.33, 0.12, 0.33), C('#3B6FD8'), 0.4)
    return o, cam((0.2, 5.6, 4.6), (1.0, 4.9, -1.3), (0.4, 5.5, 3.6), (1.1, 5.0, -1.3), k_(t, L5, N1), fov=46, t=t), NIGHT, {}
def s09(t):   # Noodle: He thinks he is Santa.
    o = []; room(o, '#A8B8E8', '#6A5A8A'); box(o, T(0, 1.7, 0), 1.2, 0.1, 0.8, WOOD, 0.08, 0.4)
    return ncu(o, t, N1, W_SANTA - .45, NROOM, flat=True)
def s10(t):   # mailman sleepwalks on the roof in a Santa hat, waving
    o = []; R = roof(o, t); M = R @ T(0.2, 0.15, 0.3)
    Hd = person(o, 'mail', 'mail', M, {**walk(t, 4, 0.3), 'face': GRIN, 'aR': -2.7 + 0.3 * math.sin(t * 9), 'sR': 0.3, 'nod': 0.15}, t); santa(o, Hd); sleepy(o, Hd, t=t)
    return o, cam((0.3, 4.4, 6.2), (0.2, 4.6, -1), (0.3, 4.3, 5.2), (0.2, 4.7, -1), k_(t, W_SANTA - .45, L7), fov=46, t=t), NIGHT, {}
def s11(t):   # Dan dribbles all night
    o = []; bright_town(o); person(o, 'dan', 'dan', T(0, 0, 0), {**idle(t), 'face': GRIN, 'aR': -0.5 - 0.5 * math.sin(t * 12.5)}, t); ballp(o, (0.78, drib(t), 0.4))
    crowd(o, grid(5, 2, 1.6, 1.5, z0=-3, seed=8), t, face=WINCE)
    return o, close((0, 0), 6.0, 4.8, k_(t, L7, W_BALL), t, up=0.4), NIGHT, {}
def s12(t):   # the whole street awake, dribbling in pyjamas
    o = []; bright_town(o); sp = grid(5, 4, 1.9, 1.8, z0=0, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=[WINCE, VSHOCK, SCARED][i % 3], nod=0.1, jump=0.05 * abs(math.sin(t * 12.5))))
    for i, (x, z) in enumerate(sp): ballp(o, (x + 0.75, drib(t + 0.03 * (i % 4)), z + 0.45), 0.25)
    return o, cam((0, 5.6, 9.0), (0, 1.3, -1.6), (0, 4.6, 7.6), (0, 1.4, -1.6), k_(t, W_BALL - .5, HU), fov=46, t=t), NIGHT, {}
def s13(t):   # huss: Dan low angle
    o = []; bright_town(o); per = 0.45
    person(o, 'dan', 'dan', T(0, 0, 0), {'face': GRIN if (t / per) % 2 < 1 else WINCE, 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3}, t)
    ballp(o, (0.8, drib(t, per), 0.5), 0.3); sp = grid(5, 2, 1.7, 1.6, z0=-2.6, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0), (0.6, 1.3, 4.9), (0.1, 2.0, 0), k_(t, HU, HU + 1.2), fov=48, t=t), NIGHT, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s14(t):   # huss from above
    o = []; bright_town(o); per = 0.45; sp = grid(6, 5, 1.8, 1.7, z0=1, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.75, drib(t, per), z + 0.4), 0.27)
    return o, cam((0, 9, 7.5), (0, 0.8, -1.8), (0, 7.5, 6.5), (0, 0.8, -1.8), k_(t, HU + 1.2, L9), fov=50, t=t), NIGHT, {}
def s15(t):   # Milo: I had a plan (finger guns at the alarm clock)
    o = []; room(o, '#2E3A5A', '#5A4A6A'); bed(o, T(1.6, 0, -1.2) @ RY(-0.3), '#3B7BE2'); milo(o, -0.2, 0, t, SMUG, dict(aR=-1.6, eR=0.2, aL=-1.5, eL=0.2, lean=-0.06), nf=None)
    alarm(o, T(0.95, 1.15, 1.0) @ RY(-0.3) @ S(0.6), t)
    return o, cam((-0.6, 2.2, 5.2), (0.1, 2.0, 0), (0.3, 2.3, 4.4), (0.1, 2.05, 0), k_(t, L9, W_ALARM), fov=44, t=t), NROOM, {}
def s16(t):   # alarm at four, presents at five
    o = []; room(o, '#2E3A5A', '#5A4A6A'); alarm(o, T(0, 1.4, 0) @ S(1.4), t, 0.0); box(o, T(0, 1.35, 0), 0.8, 0.05, 0.6, WOOD, 0.03, 0.3)
    clockface(o, T(0, 1.4 + 0.42 * 1.4, 0.2) @ S(0.84), t, 4.0 + 1.0 * k_(t, W_ALARM + .6, L10 - .1), 0.0)
    return o, cam((0.1, 2.15, 2.4), (0, 1.95, 0), (0.05, 2.1, 1.9), (0, 1.95, 0), k_(t, W_ALARM, L10), fov=44, t=t), NROOM, {}
def s17(t):   # midnight: the clock tower strikes twelve
    o = []; bright_town(o); Z = -5 * 5.6 - 6
    box(o, T(0, 7.42, Z + 1.24), 0.07, 0.24, 0.03, C('#1E1E22'), 0.02); crowd(o, grid(6, 2, 1.6, 1.5, z0=Z + 8, seed=6), t, face=VSHOCK, nod=-0.3)
    return o, cam((0, 4.2, Z + 15), (0, 6.8, Z), (0, 5.4, Z + 10.5), (0, 7.1, Z), k_(t, L10, W_WHOLE), fov=44, t=t, shake=0.05 * pulse(t, W_MID, .3)), NIGHT, {'flash': 0.2 * pulse(t, W_MID, .15)}
def s18(t):   # the whole town falls asleep at the same time
    o = []; bright_town(o); sleep_crowd(o, grid(7, 4, 1.45, 1.4, z0=-0.8, seed=2), t, k_(t, W_ASLEEP - .3, W_ASLEEP + .3), 2)
    return o, cam((0, 3.4, 7.8), (0, 2.0, -1.0), (0, 3.0, 6.6), (0, 1.9, -1.0), k_(t, W_WHOLE, L11), fov=46, t=t), NIGHT, {}
def s19(t):   # everybody: Milo asleep too
    o = []; room(o, '#2E3A5A', '#5A4A6A'); bed(o, T(0, 0, 0), '#3B7BE2'); sleeper(o, 'milo', T(0, 0, 0), t, NEUTRAL)
    return o, cam((0.3, 3.4, 1.9), (0, 1.15, -1.1), (0.2, 3.1, 1.3), (0, 1.15, -1.1), k_(t, L11, W_EXC), fov=44, t=t), NROOM, {}
def cage(o, M, t, spin=0.0):
    box(o, M @ T(0, 0.05, 0), 1.0, 0.05, 0.6, C('#4FA3FF'), 0.04, 0.5)
    for i in range(11): box(o, M @ T(-1.0 + 0.2 * i, 0.6, 0.6), 0.012, 0.55, 0.012, C('#D9DEE8'), 0.01, 0.9)
    box(o, M @ T(0, 1.15, 0), 1.0, 0.02, 0.6, C('#D9DEE8'), 0.01, 0.9)
    W_ = M @ T(-0.45, 0.6, -0.1) @ RZ(-spin)
    tor(o, W_ @ RX(math.pi / 2) @ S(0.5, 0.5, 0.5), C('#FF6FA8'), 0.5)
    for i in range(8): box(o, W_ @ RZ(i * 0.785) @ T(0, 0.25, 0), 0.012, 0.25, 0.012, C('#FF6FA8'), 0.01, 0.5)
def s20(t):   # except one tiny guy: Noodle's cage in the dark, eyes wide open
    o = []; room(o, '#2E3A5A', '#5A4A6A'); box(o, T(0, 0.85, 0), 1.6, 0.85, 0.9, WOOD, 0.04, 0.3); cage(o, T(0, 1.7, 0), t)
    nood(o, T(0.35, 1.8, 0.1) @ S(0.9), t, VSHOCK if t > W_EXC + .5 else HAM, 0.2)
    return o, cam((0.3, 2.7, 4.0), (0.2, 2.15, 0), (0.3, 2.35, 2.4), (0.3, 2.1, 0), k_(t, W_EXC - .1, L12), fov=44, t=t), NROOM, {}
def s21(t):   # hamsters don't sleep at night: Noodle sprinting in his wheel
    o = []; room(o, '#2E3A5A', '#5A4A6A'); box(o, T(0, 0.85, 0), 1.6, 0.85, 0.9, WOOD, 0.04, 0.3); cage(o, T(0.45, 1.7, 0), t, t * 14)
    nood(o, T(0, 1.75 + 0.05 * abs(math.sin(t * 30)), -0.1), t, HAMSHOUT, 1.0)
    return o, cam((0.2, 2.5, 3.0), (0, 2.1, 0), (0.1, 2.35, 2.3), (0, 2.1, 0), k_(t, L12, L13), fov=44, t=t, shake=0.02), NROOM, {}
def s22(t):   # he ran from house to house, a present over his head
    o = []; bright_town(o); z = 2.5 - 5.0 * k_(t, L13 - .1, W_TOOK); x = 0.6 * math.sin(t * 3)
    M = T(x, 0.06 * abs(math.sin(t * 22)), -z) @ RY(math.pi) @ S(1.5); nood(o, T(x, 0.06 * abs(math.sin(t * 22)), z) @ S(1.5), t, HAMSHOUT, 1.0)
    present(o, T(x, 1.55, z), 0.35, i=2)
    for i in range(6): box(o, T(x + (i - 2.5) * 0.25, 0.6 + 0.12 * (i % 3), z - 0.9 - 0.3 * (i % 2)), 0.015, 0.015, 0.35, C('#FFFFFF'), 0.01, 0.2, 1.4, shadow=False)
    return o, cam((0, 1.2, z + 4.4), (x * 0.5, 1.05, z), fov=48, t=t), NIGHT, {}
def s23(t):   # ...and took every present: they vanish into his cheeks
    o = []; room(o, '#2E3A5A', '#5A4A6A'); n = 9; k = k_(t, W_TOOK, W_TOWN13 + .25); left = int(round(n * (1 - k)))
    xtree(o, 0.5, -1.6, 1.6, t, left); nood(o, T(-1.0, 0, 0.6) @ RY(0.35) @ S(1.4), t, GRIN if left else STAR, 0.8, 0.9 * k)
    fl = (t * 3) % 1; present(o, T(0.5 - 1.3 * fl, 0.3 + 0.4 * math.sin(math.pi * fl), -0.6 + 1.0 * fl) @ S(1 - 0.8 * fl), 0.25, i=int(t * 3)) if left else None
    return o, cam((-0.2, 2.6, 5.4), (-0.2, 1.3, -0.4), (-0.4, 2.3, 4.6), (-0.4, 1.2, -0.2), k_(t, W_TOOK, L14), fov=46, t=t), NROOM, {}
def s24(t):   # All of them. In his cheeks.
    o = []; bright_town(o); k = 1.6 + 0.6 * k_(t, W_CHEEKS - .1, W_CHEEKS + .3)
    nood(o, T(0, 0, 0.8) @ S(1.6), t, HAMFLAT, 0.0, k * 0.8, True); sp = grid(5, 1, 1.8, 1.5, z0=-3.0, seed=4); crowd(o, sp, t, face=NEUTRAL)
    for i, (x, z) in enumerate(sp): sleepy(o, mini_head(x, z, i)[0], t=t + i, bubble=False)
    return o, cam((0.2, 1.45, 7.4), (0, 0.8, 0.8), (0.1, 1.35, 6.4), (0, 0.8, 0.8), k_(t, L14, HEL), fov=46, t=t, shake=0.05 * pulse(t, W_CHEEKS, .3)), NIGHT, {}
def s25(t):   # {helly}
    o = []; bright_town(o); nood(o, T(0, 1.8, 0), t, HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 0.0, 1.2, True)
    return o, cam((0, 2.15, 3.3), (0, 2.05, 0), (0, 2.12, 2.6), (0, 2.05, 0), k_(t, HEL, L16), fov=44, t=t, sway=0), NIGHT, HELLY
def s26(t):   # by morning every tree was empty
    o = []; room(o, '#FFD9A8'); xtree(o, 0, -1.8, 1.7, t, 0)
    person(o, 'mom', 'mom', T(-1.2, 0, 0.2) @ RY(0.35), {**idle(t), 'face': CRY, 'nod': 0.15}, t); person(o, 'zoe', 'zoe', T(1.1, 0, 0.4) @ RY(-0.35), {**idle(t), 'face': CRY, 'aL': -0.6, 'aR': -0.6}, t)
    return o, cam((0, 2.9, 7.0), (0, 2.0, -0.6), (0, 2.6, 5.8), (0, 2.0, -0.6), k_(t, L16, W_GR2), fov=46, t=t), MORN, {'sat': 0.7}
def s27(t):   # Grandma cried into her pan
    o = []; room(o, '#FFE4F0'); xtree(o, 1.8, -1.8, 1.5, t, 0); granny(o, 0, 0, t, CRY, asleep=False, a=-0.9, crying=True)
    return o, close((0, 0), 4.2, 3.3, k_(t, W_GR2, L17), t, h=2.25), MORN, {'sat': 0.7}
def s28(t):   # the bunny wakes up to nothing
    o = []; room(o, '#FFD9A8'); xtree(o, 0, -1.4, 1.5, t, 0); bunny(o, T(0.3, 0, 0.6) @ S(1.6) @ RZ(0.1 * math.sin(t * 2)), t, HAM if t < L17 + .5 else SAD)
    return o, cam((0.4, 1.4, 4.4), (0.2, 1.1, 0), (0.4, 1.3, 3.6), (0.2, 1.1, 0), k_(t, L17, PAT), fov=46, t=t), MORN, {'sat': 0.75}
def s29(t):   # PATRYK
    o = []; room(o, '#FFD9A8'); xtree(o, 0, -1.8, 1.5, t, 0); bunny(o, T(0, 0.4, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT); rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), MORN, {'flash': .4 * pulse(t, PAT, .15)}
def s30(t):   # the whole town marches to my house
    o = []; bright_town(o); d = (t - L19) * 1.6
    crowd(o, [(x, z + d) for x, z in grid(7, 4, 1.45, 1.4, z0=-3.2, seed=5)], t, lambda i, x, z: dict(face=ANGRY if i % 3 else YELL, jump=0.1 * abs(math.sin(t * 9 + i)), arms=1.0 if i % 4 == 0 else 0.0))
    return o, cam((0, 2.6, 7.2), (0, 1.9, -1.0), (0, 2.4, 6.6), (0, 1.9, -0.6), k_(t, L19, W_WHO), fov=46, t=t, shake=0.03), GLOOM, {}
def s31(t):   # "Who has the presents?" low angle
    o = []; bright_town(o); person(o, 'baker', 'baker', T(0, 0, 0), {**idle(t), 'face': YELL if talking(t, W_WHO, L20 - .1) else ANGRY, 'aR': -2.0, 'eR': 0.2, 'aL': -0.6}, t)
    crowd(o, grid(5, 2, 1.5, 1.4, z0=-2.4, seed=5), t, face=ANGRY, arms=1.0)
    return o, cam((0.6, 1.0, 4.8), (0, 2.3, 0), (0.4, 1.1, 4.0), (0, 2.4, 0), k_(t, W_WHO, L20), fov=50, t=t, shake=0.02), GLOOM, {}
def s32(t):   # his cheeks were the size of a car
    o = []; bright_town(o); car(o, T(2.2, 0, -0.6) @ RY(0.4), RED); nood(o, T(-0.6, 0, 0.2) @ S(1.4), t, HAMFLAT, 0.0, 2.6, True)
    return o, cam((0.3, 2.4, 8.2), (0.5, 1.4, -0.4), (0.2, 2.2, 7.2), (0.5, 1.4, -0.4), k_(t, L20, L21), fov=48, t=t), DAY, {}
def s33(t):   # but Noodle is MY hamster...
    o = []; bright_town(o); milo(o, 0, 0, t, SIDEEYE if t < X('so', L21) - .3 else SMUG, dict(aR=-2.4, eR=1.8, sR=0.3, lean=-0.06), nf=HAMFLAT, nk=0.6)
    return o, close((0.2, 0), 4.6, 3.6, k_(t, L21, W_SO), t, h=2.3), DAY, {}
def s34(t):   # ...it's all mine! I'm rich!
    o = []; bright_town(o); pile(o, 0, -2.5, 36, 2.6, s=1.4); milo(o, 0, 0.4, t, STAR, dict(aL=-2.8, aR=-2.8, sL=.3, sR=.3, bounce=0.15 * abs(math.sin(t * 8))), nf=None)
    rayburst(o, (0, 2.6, -0.2), t, W_MINE, YEL, 1.8, .4); rayburst(o, (0, 2.6, -0.2), t, W_RICH, YEL, 2.4, .4)
    return o, cam((0.4, 1.4, 6.0), (0, 2.4, 0), (0.3, 1.5, 5.0), (0, 2.5, 0), k_(t, W_SO, N2), fov=50, t=t), GOLDY, {}
GOLDY = dict(ENV_GOLD)
def s35(t):   # Noodle: No, bro. Mine.
    o = []; bright_town(o); return ncu(o, t, N2, W_MINE2 + .5, DAY, d0=2.4, d1=1.8, flat=True, k=1.2)
def s36(t):   # he even took my shades
    NOSH[0] = True
    try:
        o = []; bright_town(o); milo(o, 0, 0, t, CRY, dict(nod=0.12), nf=GRIN, narms=1.0, nscale=0.75, nsh=True)
    finally: NOSH[0] = False
    return o, cam((0.35, 2.6, 4.0), (0.3, 2.25, 0), (0.4, 2.5, 3.3), (0.38, 2.3, 0), k_(t, L23, L24), fov=44, t=t), DAY, {'sat': 0.8}
def tinybox(o, M, t, open_=0.0):
    present(o, M, 0.15, i=3, bow=open_ < 0.05)
    if open_ > 0: box(o, M @ T(0.1 * open_, 0.32 + 0.6 * open_, 0) @ RZ(-2.5 * open_), 0.17, 0.03, 0.17, C(PCOL[3]), 0.02, 0.4)
def s37(t):   # Noodle opens one tiny box
    o = []; bright_town(o); nood(o, T(0, 1.2, 0) @ S(1.0), t, HAM, 1.0, 0.8, False, True); box(o, T(0, 1.1, 0), 1.0, 0.1, 0.7, WOOD, 0.05, 0.3)
    tinybox(o, T(0.05, 1.2, 0.55), t, k_(t, X('box.', L24) - .3, X('box.', L24)))
    return o, cam((0.1, 2.2, 3.4), (0, 1.55, 0.2), (0.1, 2.0, 2.6), (0, 1.5, 0.3), k_(t, L24, W_SUN), fov=44, t=t), DAY, {}
def s38(t):   # sunflower seeds! he keeps only that
    o = []; bright_town(o); nood(o, T(0, 1.2, 0) @ S(1.0), t, STAR, 1.0, 0.8, False, True); box(o, T(0, 1.1, 0), 1.0, 0.1, 0.7, WOOD, 0.05, 0.3)
    tinybox(o, T(0.05, 1.2, 0.55), t, 1.0); seeds(o, T(0, 1.2, 0.6), 16); rayburst(o, (0, 1.6, 0.3), t, W_SUN + .1, YEL, 1.0, .4)
    return o, cam((0.1, 1.95, 2.4), (0, 1.55, 0.3), (0.05, 1.9, 2.0), (0, 1.55, 0.3), k_(t, W_SUN, L25), fov=44, t=t), DAY, {}
def s39(t):   # he spat the rest back out
    o = []; bright_town(o); d = t - L25; k = 1.4 * (1 - k_(t, L25, W_EVB + .3))
    nood(o, T(0, 0, 0) @ S(1.6), t, HAMSHOUT, 1.0, k, False, True)
    r = random.Random(9)
    for i in range(16):
        ph = ((d * 1.3 + i / 16.0) % 1); a = r.uniform(-1.3, 1.3); v = r.uniform(4, 7)
        if d < 0: continue
        present(o, T(math.sin(a) * v * ph, 1.4 + 4.5 * ph - 5.5 * ph * ph, 0.8 + math.cos(a) * 2.5 * ph) @ RY(ph * 9) @ RX(ph * 7), 0.25, i=i)
    crowd(o, grid(6, 2, 1.7, 1.5, z0=-3.0, seed=8), t, face=VSHOCK, arms=1.0)
    return o, cam((0, 2.4, 7.0), (0, 1.9, -0.5), (0, 2.6, 7.6), (0, 2.2, -0.5), k_(t, L25, W_EVB), fov=50, t=t, shake=0.04), DAY, {}
def s40(t):   # everybody got their presents back
    o = []; bright_town(o); gift_crowd(o, grid(6, 4, 1.5, 1.4, z0=-0.8, seed=3), t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, jump=0.25 * abs(math.sin(t * 9 + i))))
    granny(o, -1.6, 1.4, t, GRIN, asleep=False, a=-2.6); person(o, 'baker', 'baker', T(1.6, 0, 1.4), dance(t, 1.2, STAR), t)
    return o, cam((0, 3.0, 8.0), (0, 2.0, -0.4), (0, 2.6, 6.8), (0, 2.0, -0.4), k_(t, W_EVB, L26), fov=48, t=t), DAY, {}
def party(o, t):
    bright_town(o); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); nood(o, T(-1.9, 0, .7) @ S(1.3), t, STAR, 1.0, 0.0, False, True, 0.25 * abs(math.sin(t * 9)))
    person(o, 'granny', 'granny', T(1.9, 0, .7), dance(t, 1.5), t)
    gift_crowd(o, grid(7, 4, 1.5, 1.4, z0=-2.8, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=0.0, jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
def s41(t):
    o = []; party(o, t); return o, cam((0, 2.0, 6.4), (0, 1.9, 0), (0, 2.0, 5.4), (0, 2.0, 0), k_(t, L26, PAPA), fov=48, t=t), DAY, {}
def s42(t):
    o = []; party(o, t); return o, cam((-.6, 2.4, 7.2), (0, 2.0, -.5), (.6, 2.4, 6.4), (0, 2.1, -.5), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), DAY, {}
def s43(t):
    o = []; party(o, t); return o, cam((0, 7.0, 9.5), (0, 1.4, -1.5), (0, 5.2, 8), (0, 1.6, -1.5), k_(t, PAPA + 1.5, L28), fov=52, t=t), DAY, {}
def s44(t):   # everybody except me: Milo under his empty tree, no shades
    NOSH[0] = True
    try:
        o = []; room(o, '#FFD9A8'); xtree(o, 0.9, -1.6, 1.6, t, 0); milo(o, -0.5, 0.4, t, CRY, dict(nod=0.2, aL=-0.3, aR=-0.3), yaw=0.2, nf=None)
    finally: NOSH[0] = False
    return o, cam((-0.1, 2.6, 5.6), (-0.3, 2.0, 0), (-0.2, 2.45, 4.4), (-0.4, 2.05, 0.2), k_(t, L28, W_NSAYS), fov=44, t=t), MORN, {'sat': 0.75}
def s45(t):   # Noodle on his seed pile, shades on, wagging a finger
    o = []; bright_town(o); seeds(o, T(0, 0, 0.6), 60, 5, 1.2); pile(o, 0, -2.4, 20, 1.6)
    nood(o, T(0, 0, 0.6) @ S(1.7), t, GRIN, 0.6 + 0.4 * math.sin(t * 10), 0.0, False, True)
    return o, cam((0.2, 1.4, 5.0), (0, 1.0, 0.4), (0.1, 1.3, 4.0), (0, 1.0, 0.4), k_(t, W_NSAYS, L29), fov=46, t=t), DAY, {}
def s46(t):   # so tonight nobody is sleeping: Milo in bed, eyes wide open, alarm in hand
    o = []; room(o, '#2E3A5A', '#5A4A6A'); bed(o, T(0, 0, 0), '#3B7BE2'); sleeper(o, 'milo', T(0, 0, 0), t, VSHOCK, asleep=False)
    alarm(o, T(0.85, 1.25, -0.6) @ RX(-0.6) @ S(0.55), t)
    return o, cam((0.3, 3.4, 1.9), (0, 1.15, -1.1), (0.2, 3.0, 1.2), (0, 1.15, -1.1), k_(t, L29, W_BEC), fov=44, t=t), NROOM, {}
def s47(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_EVERY - .1, s02), (L2 - .08, s03), (W_AND2 - .1, s04), (L3 - .08, s05), (W_GR - .08, s06), (L4 - .08, s07), (L5 - .08, s08), (N1 - .1, s09), (W_SANTA - .45, s10),
        (L7 - .08, s11), (W_BALL - .5, s12), (HU - .08, s13), (HU + 1.2, s14), (L9 - .1, s15), (W_ALARM - .05, s16), (L10 - .08, s17), (W_WHOLE - .1, s18), (L11 - .08, s19), (W_EXC - .05, s20),
        (L12 - .08, s21), (L13 - .08, s22), (W_TOOK - .08, s23), (L14 - .08, s24), (HEL - .1, s25), (L16 - .1, s26), (W_GR2 - .08, s27), (L17 - .08, s28), (PAT - .08, s29), (L19 - .1, s30),
        (W_WHO - .08, s31), (L20 - .08, s32), (L21 - .08, s33), (W_SO - .05, s34), (N2 - .1, s35), (L23 - .1, s36), (L24 - .1, s37), (W_SUN - .08, s38), (L25 - .08, s39), (W_EVB - .08, s40),
        (L26 - .1, s41), (PAPA - .08, s42), (PAPA + 1.5, s43), (L28 - .1, s44), (W_NSAYS - .1, s45), (L29 - .08, s46), (W_BEC - .1, s47)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['WAKE UP LAST', 'LOSE IT ALL']
CATCHPHRASE = ['presents?']
BIG_PHRASES = [['present.'], ['empty.'], ['nineteen'], ['Santa.'], ['midnight...'], ['cheeks.'], ['car.'], ['rich!'], ['Mine.'], ['seeds.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 23
