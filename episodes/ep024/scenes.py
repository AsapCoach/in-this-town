"""Episode 24: whoever shops last pays for everybody. Built on the ep022/ep023 model: faces + crowd + hook text in frame 1,
~1.3 s shots, no end card, last shot = first shot (loop). Milo nearly pays, Mayor Hush runs in last and gets caught by the rule."""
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
    w0 = word.lower().strip('.,!?"\'')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.lower().strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); BALL = C('#F07A1A'); WOOD = C('#8B5A2B'); PAPER = C('#FBFBF4'); CASHG = C('#4CC36A')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#FF8AD0'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#8FB8FF'), pants=C('#8FB8FF'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['cashier'] = dict(CHARS['adult1'], shirt=C('#35B862'), pants=C('#2E3A5A'), hair=C('#C7652C'), hairstyle='pony', face=GIRL, scale=1.0)
CHARS['zoe'] = dict(CHARS['kid2'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='pony', face=GIRL)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
STYLE['baker'] = dict(stripe=C('#FFFFFF')); STYLE['cashier'] = dict(badge=BADGE_STAR)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35)); GLOOM = dict(ENV_GLOOM, sunc=hexc('#E4E0FF', 2.0), sky=hexc('#A4A4CC', 0.95))
NIGHT = dict(ENV_NIGHT, sunc=hexc('#A8B4FF', 2.3), sky=hexc('#5A6CC0', 1.0), top=hexc('#1B2A6A', 1.0), fog=hexc('#2A3A7A', 1.0))
SUMMER = dict(ENV_DAY, sunc=hexc('#FFE9B0', 2.5))
SHOP = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.05)); NSHOP = dict(ENV_ROOM, sunc=hexc('#B8C4FF', 1.8), sky=hexc('#C8D0FF', 0.9))
GOLDY = dict(ENV_GOLD)

# ---------- word times
L1 = X('In'); W_PAYS = X('pays'); L2 = X('Shop'); W_AND2 = X('and', L2); L3 = X('So'); W_GR = X('Grandma'); L4 = X('The', W_GR); W_THREE = X('three')
L5 = X('The', X('morning.')); W_LASTC = X('last', L5); L6 = X('And', W_LASTC); W_DRIB = X('dribbling'); HU = X('Huss!'); L8 = X('Me?'); W_PLAY = X('Players')
N1 = X('Bro'); L10 = X('So', N1); W_AND10 = X('and', L10); L11 = X('Everybody', W_AND10); W_EXC = X('Except'); L12 = X('The', W_EXC); W_SCANS = X('scans')
L13 = X('The', W_SCANS); W_AND13 = X('and', L13); L14 = X('It', X('stopped.')); W_AROUND = X('around'); HEL = X('What'); L16 = X('It', HEL); PAT = X('Patryk!')
L18 = X('Total'); W_I18 = X('I', L18); L19 = X('The', W_I18); W_PAYUP = X('Pay', L19); L20 = X('But', W_PAYUP); W_DOOR = X('door', L20)
L21 = X('Mayor', L20); W_HE21 = X('He', L21); L22 = X('He', W_HE21 + 0.5); W_NOW = X('Now', L22); N2 = X('Bro', W_NOW); L24 = X('The', N2); W_WRAP = X('wrapped', N2)
L25 = X('The', X('mummy.')); W_TOWN25 = X('The', L25 + 0.5); W_POT = X('potato'); PAPA = X('Papa'); L27 = X('And', PAPA); W_IN27 = X('In', L27); L28 = X('So', W_IN27); W_JAN = X('January.')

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
def xtree(o, x, z, s=1.0, t=0.0, gifts=0):
    cyl(o, T(x, 0.3 * s, z) @ S(0.15 * s, 0.3 * s, 0.15 * s), C('#6B4226'), 0.2)
    for h, r in ((0.9, 0.9), (1.6, 0.7), (2.2, 0.45)): cone(o, T(x, h * s, z) @ S(r * s, 0.8 * s, r * s), C('#2E8B57'), 0.35)
    cols = [RED, YEL, C('#4FA3FF'), C('#FF6FA8')]
    for i in range(12):
        a = i * 2.4; hh = 0.6 + 0.15 * i; r = (0.95 - 0.065 * i) * s
        sph(o, T(x + math.cos(a) * r * 0.75, hh * s, z + math.sin(a) * r * 0.75) @ S(0.07 * s), cols[i % 4], 0.6, 0.8 + 0.6 * (math.sin(t * 4 + i) > 0))
    sph(o, T(x, 2.75 * s, z) @ S(0.14 * s), YEL, 0.6, 1.2)
    for i in range(gifts):
        a = -2.4 + i * 0.75; R = 1.0 * s + 0.25 * (i % 2)
        present(o, T(x + math.cos(a) * R, 0, z + 0.5 + math.sin(a) * R * 0.5) @ RY(i * 0.7), (0.22 + 0.1 * (i % 3)) * s, i=i)
def hand(root, body, side, a, e=0.16, s_=0.05):
    sc = CHARS[body].get('scale', 1.0)
    return root @ S(sc) @ T(0, 0.92, 0) @ T(side * 0.63, 0.88, 0) @ RZ(side * s_) @ RX(a) @ T(0, -0.46, 0) @ RX(-e) @ T(0, -0.45, 0)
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
def coins(o, x, z, n=30, r0=0.9, seed=4, h=0.6):
    r = random.Random(seed)
    for i in range(n):
        k = r.random(); a = r.random() * 6.28; R = (1 - k) * r0
        cyl(o, T(x + math.cos(a) * R, 0.03 + k * h, z + math.sin(a) * R) @ RX(r.uniform(-.4, .4)) @ RZ(r.uniform(-.4, .4)) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
def coin(o, p, a=0.0): cyl(o, T(*p) @ RX(math.pi / 2) @ RY(a) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.2)
def bills(o, M):
    for i in range(4): box(o, M @ T(0.03 * i, 0.02 * i, 0) @ RZ(0.25 * (i - 1.5)), 0.16, 0.08, 0.005, CASHG, 0.005, 0.3)
def sock(o, M, s=1.0):
    box(o, M @ T(0, 0.12 * s, 0), 0.07 * s, 0.14 * s, 0.05 * s, RED, 0.03 * s, 0.4); box(o, M @ T(0.05 * s, -0.02 * s, 0), 0.11 * s, 0.05 * s, 0.05 * s, RED, 0.03 * s, 0.4)
    box(o, M @ T(0, 0.27 * s, 0), 0.075 * s, 0.03 * s, 0.055 * s, C('#FFFFFF'), 0.02 * s, 0.3)
def sweat(o, Hd, t):
    for i in range(3):
        k = (t * 1.4 + i * 0.33) % 1
        sph(o, Hd @ T((-0.45 if i % 2 else 0.45), 0.25 - 0.6 * k, 0.15) @ S(0.045, 0.07, 0.045), C('#7FD0FF'), 0.9, 0.5, shadow=False)
def nightcap(o, Hd):
    cone(o, Hd @ T(0.05, 0.62, -0.05) @ RZ(-0.5) @ S(0.34, 0.5, 0.34), C('#8FB8FF'), 0.3); sph(o, Hd @ T(0.42, 0.85, -0.05) @ S(0.09), C('#FFFFFF'), 0.2)
def sunglasses(o, Hd):
    for q in (-1, 1): box(o, Hd @ T(q * 0.16, 0.07, 0.36), 0.13, 0.07, 0.02, C('#0E0E12'), 0.03, 1.0)
    box(o, Hd @ T(0, 0.09, 0.36), 0.05, 0.015, 0.02, C('#0E0E12'), 0.01, 0.9)

# ---------- the store
SHELF_X = 3.4
def shelfunit(o, x, z, ry, stock=1.0, seed=1):
    M = T(x, 0, z) @ RY(ry); box(o, M @ T(0, 1.5, -0.38), 2.2, 1.5, 0.05, C('#E0505A') if seed % 2 else C('#3BA8E0'), 0.02, 0.3)
    r = random.Random(seed)
    for y in (0.15, 0.95, 1.75, 2.55):
        box(o, M @ T(0, y, 0), 2.2, 0.04, 0.38, C('#FFFFFF'), 0.02, 0.4)
        xx = -2.0
        while xx < 1.9:
            w = r.uniform(0.15, 0.24); keep = r.random() < stock
            if keep: present(o, M @ T(xx + w, y + 0.04, -0.02), w * 0.9, r.uniform(0.14, 0.26), 0.2, i=r.randrange(7), bow=False)
            xx += 2 * w + 0.08
def counter(o, t=0.0, x=0.0, z=-0.6):
    box(o, T(x, 0.5, z), 1.6, 0.5, 0.45, C('#3A3A48'), 0.04, 0.4); box(o, T(x, 1.01, z), 1.62, 0.02, 0.47, C('#1A1A1E'), 0.02, 0.5)
    for i in range(10):
        xx = x - 1.5 + ((i * 0.32 + t * 0.8) % 3.0)
        box(o, T(xx, 1.035, z), 0.02, 0.004, 0.4, C('#40404A'), 0.002, 0.3, shadow=False)
    register(o, T(x + 1.05, 1.03, z - 0.05), t)
def register(o, M, t, open_=0.0):
    box(o, M @ T(0, 0.22, 0), 0.32, 0.22, 0.3, C('#D8DCE6'), 0.04, 0.6); box(o, M @ T(0, 0.48, -0.05) @ RX(-0.4), 0.26, 0.04, 0.16, C('#5A5F6E'), 0.02, 0.5)
    for i in range(9): box(o, M @ T(-0.18 + 0.12 * (i % 3), 0.5 + 0.02 * (i // 3), -0.08 + 0.07 * (i // 3)) @ RX(-0.4), 0.04, 0.012, 0.025, C('#FFFFFF'), 0.01, 0.4)
    box(o, M @ T(0, 0.62, -0.18) @ RX(0.25), 0.22, 0.13, 0.02, C('#1A1A2E'), 0.02, 0.8); box(o, M @ T(0, 0.62, -0.155) @ RX(0.25), 0.18, 0.1, 0.005, C('#5CFF9D'), 0.01, 0.8, 0.7, shadow=False)
    box(o, M @ T(0, 0.46, 0.27), 0.2, 0.02, 0.03, INK, 0.01, 0.4)       # paper slot (front)
def shop(o, t=0.0, stock=1.0, front=False, env_night=False):
    ground(o, T(0, -0.1, 0) @ S(30, 0.1, 30), C('#EDEDF4'), checker=1.2, gloss=0.5)
    box(o, T(0, 3.5, -6.2), 9, 3.5, 0.2, C('#FFE0A8'), 0.02, 0.1)
    for s in (-1, 1): box(o, T(s * 6.6, 3.5, 0), 0.2, 3.5, 7, C('#CDEFE4'), 0.02, 0.1)
    box(o, T(0, 5.4, -5.95), 4.0, 0.45, 0.05, RED, 0.03, 0.4, 0.3); present(o, T(-3.2, 5.0, -5.9), 0.3, i=5, bow=True); present(o, T(3.2, 5.0, -5.9), 0.3, i=1)
    for i in range(19): sph(o, T(-9 + i, 6.2 - 0.25 * abs(math.cos(i * 1.1)), -5.9) @ S(0.14), GOLD if i % 2 else RED, 0.9, 0.6, shadow=False)
    for s in (-1, 1):
        for k in range(3): shelfunit(o, s * SHELF_X, -4.2 + 2.9 * k, -s * math.pi / 2, stock, seed=k * 2 + (s > 0) + 1)
    shelfunit(o, 0, -5.6, 0.0, stock, seed=9)
    xtree(o, -5.2, -4.8, 1.5, t, 6 if stock > 0.5 else 0)
    if front:
        for s in (-1, 1): box(o, T(s * 4.2, 3.5, 5.2), 2.6, 3.5, 0.15, C('#FFE0A8'), 0.02, 0.1)
        box(o, T(0, 5.6, 5.2), 1.6, 1.4, 0.15, C('#FFE0A8'), 0.02, 0.1)
def doors(o, z, k=0.0):
    for s in (-1, 1):
        x = s * (0.8 + 0.75 * k)
        box(o, T(x, 2.1, z), 0.78, 2.1, 0.04, C('#9FD8FF'), 0.02, 0.9, 0.25); box(o, T(x, 2.1, z), 0.8, 2.12, 0.03, C('#5A5F6E'), 0.02, 0.5)
        box(o, T(x, 2.1, z + 0.01), 0.72, 2.02, 0.035, C('#C8ECFF'), 0.02, 0.9, 0.35)
def storefront(o, z=-3.0, t=0.0, open_=0.0):
    """shop front across the street, camera looks at it from +z"""
    box(o, T(0, 3.0, z - 1.5), 5.0, 3.0, 1.5, C('#F7A6B8'), 0.06, 0.2)
    box(o, T(0, 6.15, z - 1.5), 5.2, 0.15, 1.7, C('#FFFFFF'), 0.05, 0.2)
    for i in range(8): box(o, T(-4.4 + 1.26 * i, 4.2, z + 0.25) @ RX(0.5), 0.63, 0.04, 0.6, RED if i % 2 else C('#FFFFFF'), 0.02, 0.3)
    box(o, T(0, 5.3, z + 0.02), 2.4, 0.45, 0.05, C('#2E5E8E'), 0.03, 0.4); present(o, T(-1.6, 5.05, z + 0.1), 0.25, i=5); present(o, T(1.6, 5.05, z + 0.1), 0.25, i=2)
    for q in (-1, 1):
        box(o, T(q * 3.0, 2.0, z + 0.02), 1.3, 1.2, 0.04, C('#C8ECFF'), 0.02, 0.9, 0.35)
        for j in range(4): present(o, T(q * 3.0 + (j - 1.5) * 0.6, 0.8, z + 0.1), 0.22, i=j + (q > 0) * 3)
    for s in (-1, 1): box(o, T(s * (0.55 + 0.5 * open_), 1.5, z + 0.03), 0.5, 1.5, 0.04, C('#9FD8FF'), 0.02, 0.9, 0.3)
    if open_ > 0: box(o, T(0, 1.5, z + 0.01), 0.5 * open_ + 0.05, 1.5, 0.02, C('#FFF6C8'), 0.02, 0.2, 1.6 * open_, shadow=False)

# ---------- the receipt
def strip(o, p0, p1, w=0.32, col=None):
    p0 = np.array(p0, 'f4'); p1 = np.array(p1, 'f4'); d = p1 - p0; L = float(np.linalg.norm(d))
    if L < 1e-3: return
    yaw = math.atan2(d[0], d[2]); pitch = -math.asin(max(-1, min(1, d[1] / L))); m = (p0 + p1) / 2
    box(o, T(*m) @ RY(yaw) @ RX(pitch), w / 2, 0.012, L / 2, col or PAPER, 0.006, 0.3)
    for k in range(int(L / 0.7)):
        q = p0 + d * (k + 0.5) / max(1, int(L / 0.7))
        box(o, T(*q) @ RY(yaw) @ RX(pitch) @ T(0, 0.014, 0), w * 0.3, 0.003, 0.012, C('#9A9AA0'), 0.002, 0.2, shadow=False)
def roll(o, p, r=0.35, w=0.32, spin=0.0, ax=0.0):
    M = T(*p) @ RY(ax) @ RZ(math.pi / 2) @ RY(spin)
    cyl(o, M @ S(r, w / 2, r), PAPER, 0.3); cyl(o, M @ S(r * 0.3, w / 2 + 0.005, r * 0.3), C('#C8C8C0'), 0.3)
def path_pts(pts, k):
    """first fraction k of a polyline (list of points), returns the points and the head"""
    L = [float(np.linalg.norm(np.array(b) - np.array(a))) for a, b in zip(pts, pts[1:])]; tot = sum(L); want = tot * cl(k); out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if want <= l:
            f = want / l if l else 0; out.append(tuple(float(a[i] + (b[i] - a[i]) * f) for i in range(3))); return out
        want -= l; out.append(b)
    return out
def receipt_path(o, pts, k, roll_r=0.35, t=0.0):
    P = path_pts(pts, k)
    for a, b in zip(P, P[1:]): strip(o, a, b)
    if k < 1.0 and len(P) > 1:
        a, b = P[-2], P[-1]; ax = math.atan2(b[0] - a[0], b[2] - a[2]) + math.pi / 2
        roll(o, (b[0], b[1] + roll_r, b[2]), roll_r, spin=t * 9, ax=ax)
def coils(o, x, z, n, seed=3):
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(-2.4, 2.4); R = 0.3 + 0.18 * i ** 0.75
        tor(o, T(x + math.sin(a) * R, 0.08 + 0.05 * (i % 3), z + math.cos(a) * R * 0.7) @ RX(r.uniform(-.3, .3)) @ S(0.35, 0.35, 0.35), PAPER, 0.3)
def wrapped(o, Hd, root, sc, k, t, flap=True):
    """mummy bands round somebody (k 0..1 bottom to top)"""
    n = 16
    for i in range(int(n * k + 0.999)):
        y = (0.15 + 0.17 * i) * sc
        if y > 2.4 * sc: break
        w = 0.62 if y > 0.95 * sc else 0.5
        box(o, root @ T(0, y, 0) @ RZ(0.12 * ((i % 2) * 2 - 1)), w * sc, 0.065 * sc, 0.33 * sc, PAPER, 0.03, 0.3)
    if k > 0.85:
        for j in range(4): box(o, Hd @ T(0, -0.25 + 0.17 * j, 0) @ RZ(0.15 * ((j % 2) * 2 - 1)), 0.43, 0.05, 0.42, PAPER, 0.03, 0.3)
    if flap and k > 0.3: box(o, root @ T(0.65 * sc, 1.4 * sc, 0.2) @ RZ(-0.8 + 0.2 * math.sin(t * 12)) @ T(0, -0.4, 0), 0.15, 0.4, 0.01, PAPER, 0.01, 0.3)

# ---------- Noodle / Milo / crowds
def nood(o, M, t, face=HAM, arms=0.3, bounce=0.0, shades=False):
    B = noodle(o, M, {'face': face, 'arms': arms, 'bounce': bounce}, t=t)
    return B
def k_(t, a, b): return ramp(t, a, b)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False):
    nood(o, T(0, 1.8, 0), t, HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0), 0.4)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nf=HAM, narms=0.3, nscale=0.62):
    M = T(x, 0, z) @ RY(yaw); Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': face, **(pose or {})}, t)
    if nf is not None: nood(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), t, nf, narms)
    return Hd
_SH_, _PA_, _HA_ = _kit._SH, _kit._PA, _kit._HA
def gift_crowd(o, spots, t, fn, seed=0, hold=True):
    for i, (x, z) in enumerate(spots):
        d = dict(face=HAPPY); d.update(fn(i, x, z) or {}); mini(o, x, z, i + seed, t, **d)
        if hold: present(o, T(x, d.get('y', 0.0) + d.get('jump', 0.0), z) @ RY(d.get('yaw', 0.0)) @ T(0, 0.95, 0.42), 0.26, 0.2, 0.18, i=i + seed)
def mayor(o, x, z, t, face=ANGRY, pose=None, yaw=0.0, sweaty=False):
    R = T(x, 0, z) @ RY(yaw); Hd = person(o, 'mayor', 'mayor', R, {**idle(t), 'face': face, **(pose or {})}, t)
    if sweaty: sweat(o, Hd, t)
    return Hd, R
P1 = grid(7, 5, 1.35, 1.35, z0=-3.0, seed=3)

# ================= shots
def s01(t):   # FRAME 1: Milo's face, the whole town behind him racing home with presents
    o = []; bright_town(o); storefront(o, -9.5)
    gift_crowd(o, P1, t, lambda i, x, z: dict(face=STAR if i % 3 == 0 else (YELL if i % 3 == 1 else GRIN), jump=0.14 * abs(math.sin(t * 7 + i))))
    milo(o, 0, 0.6, t, SHOCK, dict(aL=-1.5, eL=1.9, sL=-0.1), nf=HAMSHOUT, narms=1.0)
    return o, cam((0.3, 3.35, 6.6), (0.15, 2.35, 0), (0.2, 3.0, 5.3), (0.12, 2.3, 0), k_(t, -0.2, 1.0), fov=46, t=t), DAY, {}
def s02(t):   # ...pays for everybody: crowd sprinting out of the store with presents
    o = []; bright_town(o); storefront(o, -5.0, t, 1.0); d = (t - W_PAYS) * 2.2
    gift_crowd(o, [(x, z + d) for x, z in grid(6, 3, 1.5, 1.4, z0=-2.0, seed=4)], t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, jump=0.2 * abs(math.sin(t * 10 + i))))
    return o, cam((0, 2.6, 7.6), (0, 2.0, -2), (0, 2.4, 6.6), (0, 2.0, -2), k_(t, W_PAYS, L2), fov=48, t=t, shake=0.03), DAY, {}
def s03(t):   # shop last...: Zoe alone at the checkout
    o = []; shop(o, t, 0.15); counter(o, t); person(o, 'cashier', 'cashier', T(0, 0, -1.5), {**idle(t), 'face': GRIN}, t)
    person(o, 'zoe', 'zoe', T(-0.3, 0, 0.6) @ RY(0.25), {**idle(t), 'face': SHOCK, 'aL': -0.4}, t)
    return o, cam((0.2, 2.6, 5.4), (0, 1.8, -0.4), (0.1, 2.4, 4.4), (0, 1.8, -0.4), k_(t, L2, W_AND2), fov=46, t=t), SHOP, {}
def s04(t):   # ...and you pay for every present in town: a receipt down to her shoes
    o = []; shop(o, t, 0.15); counter(o, t); k = k_(t, W_AND2, W_AND2 + 1.0)
    Hd = person(o, 'zoe', 'zoe', T(-0.3, 0, 0.6) @ RY(0.25), {**idle(t), 'face': CRY, 'aL': -1.2, 'eL': 0.4, 'aR': -1.2, 'eR': 0.4}, t)
    strip(o, (-0.3, 1.5, 1.05), (-0.3, 1.5 - 1.45 * k, 1.1)); coils(o, -0.3, 1.6, int(8 * k))
    return o, close((-0.3, 0.6), 4.4, 3.5, k, t, h=2.0, up=0.3), SHOP, {'sat': 0.85}
def s05(t):   # so everybody shops early: shoppers run with full carts
    o = []; bright_town(o); d = (t - L3) * 2.0
    gift_crowd(o, [(x, z + d) for x, z in grid(7, 4, 1.45, 1.45, z0=-1.0, seed=7)], t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, jump=0.14 * abs(math.sin(t * 11 + i))))
    return o, cam((0, 3.4, 8.0), (0, 1.7, -1.5), (0, 3.0, 7.0), (0, 1.7, -1.5), k_(t, L3, W_GR), fov=46, t=t), DAY, {}
def s06(t):   # Grandma bought her presents in July: summer, sunglasses, a pile of presents
    o = []; bright_town(o, winter=False); pile(o, 1.2, -1.2, 20, 1.2, seed=3); sph(o, T(-3.0, 8.5, -12) @ S(1.3), C('#FFE34A'), 0.2, 2.2, shadow=False)
    R = T(-0.6, 0, 0.3) @ RY(0.2); Hd = person(o, 'granny', 'granny', R, {**idle(t), 'face': GRIN, 'aR': -2.6, 'sR': 0.2, 'eR': 0.3}, t); sunglasses(o, Hd)
    present(o, hand(R, 'granny', 1, -2.6, 0.3, 0.2) @ T(0, -0.2, 0), 0.25, i=4)
    return o, close((-0.6, 0.3), 5.2, 4.2, k_(t, W_GR, L4), t, h=2.2, yaw=0.2, up=0.3), SUMMER, {}
def s07(t):   # the baker shops in his pajamas
    o = []; shop(o, t); cart_ = T(0.6, 0, 0.9) @ RY(0.15)
    R = T(-0.3, 0, 0.1) @ RY(0.2); Hd = person(o, 'baker', 'baker', R, {**walk(t, 4, 0.3), 'face': GRIN if t < W_THREE - 0.3 else WINCE, 'aR': -1.2, 'aL': -1.2, 'nod': 0.1}, t); nightcap(o, Hd)
    box(o, cart_ @ T(0, 1.0, 0), 0.5, 0.35, 0.6, C('#B8C0CC'), 0.02, 0.8); pile(o, 0.65, 0.9, 8, 0.4, seed=5, s=0.6)
    return o, cam((0.8, 2.6, 6.0), (0, 1.9, 0), (0.6, 2.5, 5.0), (0, 1.9, 0), k_(t, L4, W_THREE), fov=46, t=t), NSHOP, {}
def s08(t):   # ...at three in the morning: wall clock, the baker yawning
    o = []; shop(o, t); R = T(0, 0, 0.3); Hd = person(o, 'baker', 'baker', R, {**idle(t), 'face': WINCE, 'aR': -2.6, 'sR': 0.2, 'nod': -0.15}, t); nightcap(o, Hd)
    M = T(1.3, 3.3, -0.6); cyl(o, M @ RX(math.pi / 2) @ S(0.55, 0.06, 0.55), C('#FFFFFF'), 0.5, 0.3); tor(o, M @ RX(math.pi / 2) @ S(0.55, 0.55, 0.55), RED, 0.5)
    box(o, M @ T(0, 0.2, 0.08), 0.025, 0.22, 0.01, INK, 0.005, 0.3); box(o, M @ T(0.15, 0, 0.09), 0.15, 0.03, 0.01, RED, 0.005, 0.3)
    return o, cam((0.5, 2.6, 4.6), (0.4, 2.6, 0), (0.6, 2.7, 3.8), (0.5, 2.7, 0), k_(t, W_THREE, L5), fov=46, t=t), NSHOP, {}
def s09(t):   # the mailman wrapped his presents last Christmas: dusty pile, cobweb
    o = []; room_ = shop(o, t); pile(o, 0.4, -1.0, 26, 1.4, seed=8, s=1.1)
    for i in range(6): box(o, T(-0.6 + 0.4 * i, 2.3, -1.0) @ RZ(0.7 * (i % 2 - 0.5)), 0.2, 0.004, 0.004, C('#DDDDDD'), 0.002, 0.2, shadow=False)
    person(o, 'mail', 'mail', T(-1.0, 0, 0.6) @ RY(0.35), {**idle(t), 'face': SMUG if False else GRIN, 'aR': -2.4, 'sR': 0.3, 'eR': 1.4}, t)
    return o, cam((-0.4, 2.7, 6.4), (-0.3, 1.8, -0.4), (-0.5, 2.5, 5.4), (-0.5, 1.9, -0.2), k_(t, L5, W_LASTC), fov=46, t=t), SHOP, {}
def s10(t):   # ...last Christmas: close-up, proud
    o = []; shop(o, t); pile(o, 0.8, -1.2, 18, 1.2, seed=8); Hd = person(o, 'mail', 'mail', T(0, 0, 0), {**idle(t), 'face': STAR, 'aR': -2.7, 'aL': -2.7, 'sR': 0.3, 'sL': 0.3}, t)
    return o, close((0, 0), 4.6, 3.8, k_(t, W_LASTC, L6), t, h=2.2, up=0.25), SHOP, {}
def s11(t):   # Dan sprints through the store, dribbling
    o = []; shop(o, t); z = 2.0 - 5.0 * k_(t, L6 - .1, W_DRIB + .3)
    person(o, 'dan', 'dan', T(0, 0, z), {**walk(t, 11, 0.8), 'face': GRIN, 'aR': -0.5 - 0.5 * math.sin(t * 12.5)}, t); ballp(o, (0.78, drib(t, 0.4), z + 0.4))
    crowd(o, [(-2.2, -1.0), (2.2, -2.0), (-2.0, -3.5), (2.3, 0.5)], t, face=VSHOCK, yaw=0.0)
    return o, cam((0.4, 2.0, z + 5.6), (0, 1.6, z), fov=48, t=t, shake=0.02), SHOP, {}
def s12(t):   # ...dribbling: shoppers jump out of the way
    o = []; shop(o, t); person(o, 'dan', 'dan', T(0, 0, 0.5), {**walk(t, 11, 0.8), 'face': GRIN, 'aR': -0.5 - 0.5 * math.sin(t * 12.5), 'lean': 0.15}, t); ballp(o, (0.78, drib(t, 0.4), 0.9))
    crowd(o, [(-1.6, -0.6), (1.6, -0.6), (-1.0, -2.2), (1.2, -2.4)], t, lambda i, x, z: dict(face=SCARED, arms=1.0, jump=0.35 * abs(math.sin(t * 8 + i))))
    return o, cam((-0.6, 1.3, 5.6), (0, 1.9, 0), (0.4, 1.3, 5.0), (0, 1.9, 0), k_(t, W_DRIB, HU), fov=48, t=t), SHOP, {}
def s13(t):   # huss: Dan low angle in the toy aisle, shoppers dribble too
    o = []; shop(o, t); per = 0.45
    person(o, 'dan', 'dan', T(0, 0, 0), {'face': GRIN if (t / per) % 2 < 1 else WINCE, 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12, 'kL': .3, 'kR': .3}, t)
    ballp(o, (0.8, drib(t, per), 0.5), 0.3); sp = grid(4, 2, 1.6, 1.5, z0=-2.2, seed=9); crowd(o, sp, t, lambda i, x, z: dict(face=GRIN if i % 2 else WINCE, jump=0.12 * abs(math.sin(t * math.pi / per))))
    for x, z in sp: ballp(o, (x + 0.7, drib(t, per), z + 0.45), 0.25)
    return o, cam((-0.8, 1.2, 5.6), (0.1, 1.95, 0), (0.6, 1.3, 4.9), (0.1, 2.0, 0), k_(t, HU, HU + 1.2), fov=48, t=t), SHOP, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s14(t):   # huss from above: the whole store dribbling
    o = []; shop(o, t); per = 0.45; sp = grid(5, 4, 1.3, 1.5, z0=1.5, seed=9)
    crowd(o, sp, t, lambda i, x, z: dict(face=GRIN, arms=0.4, jump=0.18 * abs(math.sin(t * math.pi / per)), nod=-0.5))
    for x, z in sp: ballp(o, (x + 0.6, drib(t, per), z + 0.4), 0.25)
    return o, cam((0, 8.5, 7.0), (0, 0.8, -1.2), (0, 7.2, 6.2), (0, 0.8, -1.2), k_(t, HU + 1.2, L8), fov=50, t=t), SHOP, {}
def s15(t):   # Me? I'm way too smooth to rush: Milo leaning on a lamp post, crowd rushing past
    o = []; bright_town(o); d = (t - L8) * 3.0
    crowd(o, [(x + 0.0, z + d) for x, z in grid(5, 3, 1.6, 1.6, z0=-2.5, seed=11)], t, lambda i, x, z: dict(face=SCARED if i % 2 else YELL, jump=0.12 * abs(math.sin(t * 11 + i))))
    milo(o, 0.3, 0.8, t, SMUG, dict(aR=-0.3, eR=1.9, sR=0.5, lean=-0.08, tilt=0.08), yaw=-0.2, nf=HAM)
    return o, close((0.3, 0.8), 4.6, 3.8, k_(t, L8, W_PLAY), t, h=2.25, up=0.2), DAY, {}
def s16(t):   # players shop on the last day: finger guns, low angle
    o = []; bright_town(o); milo(o, 0, 0, t, GRIN, dict(aR=-1.6, eR=0.1, aL=-1.6, eL=0.1, lean=-0.06), nf=None)
    return o, cam((0.6, 1.0, 4.6), (0, 2.2, 0), (0.4, 1.1, 3.9), (0, 2.3, 0), k_(t, W_PLAY, N1), fov=50, t=t), GOLDY, {}
def s17(t):   # Noodle: Bro is broke.
    o = []; bright_town(o); return ncu(o, t, N1, L10 - .4, DAY, flat=True)
def s18(t):   # So on the last day, I walk into the store...
    o = []; bright_town(o); storefront(o, -3.0, t, k_(t, L10 + .6, W_AND10)); z = 3.0 - 2.4 * k_(t, L10, W_AND10)
    milo(o, 0, z, t, SMUG, {**walk(t, 6, 0.4)}, yaw=math.pi, nf=None)
    return o, cam((0.8, 2.6, z + 6.0), (0, 2.0, z - 1.0), fov=46, t=t), DAY, {}
def s19(t):   # ...and it's empty
    o = []; shop(o, t, 0.25); counter(o, t); milo(o, 0, 2.6, t, SHOCK, {'aL': -0.3, 'aR': -0.3}, yaw=math.pi, nf=HAM)
    return o, cam((0, 4.2, 7.2), (0, 1.6, -1.5), (0, 3.8, 6.5), (0, 1.6, -1.5), k_(t, W_AND10, L11), fov=48, t=t), SHOP, {}
def s20(t):   # Everybody is done: the town at home, waving through windows with presents
    o = []; bright_town(o)
    gift_crowd(o, grid(6, 3, 1.5, 1.5, z0=-1.0, seed=12), t, lambda i, x, z: dict(face=GRIN if i % 2 else STAR, arms=0.0))
    return o, cam((0, 2.8, 7.4), (0, 1.9, -1.2), (0, 2.6, 6.4), (0, 1.9, -1.2), k_(t, L11, W_EXC), fov=46, t=t), DAY, {}
def s21(t):   # ...except me
    o = []; shop(o, t, 0.25); milo(o, 0, 0, t, SHOCK if t < W_EXC + .3 else CRY, dict(nod=0.08), nf=VSHOCK if False else HAM)
    return o, close((0, 0), 4.4, 3.6, k_(t, W_EXC, L12), t, h=2.25, up=0.15), SHOP, {}
def s22(t):   # the cashier smiles...
    o = []; shop(o, t, 0.25); counter(o, t, 0, 0.2); person(o, 'cashier', 'cashier', T(0, 0, -0.6), {**idle(t), 'face': GRIN, 'aR': -1.0, 'eR': 0.6}, t)
    return o, close((0, -0.6), 4.4, 3.5, k_(t, L12, W_SCANS), t, h=2.2, up=0.3), SHOP, {}
def s23(t):   # ...and scans every present in town: presents fly over the belt, beep beep beep
    o = []; shop(o, t, 0.25); counter(o, t * 3, 0, 0.2); person(o, 'cashier', 'cashier', T(0, 0, -0.6), {**idle(t), 'face': STAR, 'aR': -1.4 + 0.4 * math.sin(t * 18), 'eR': 0.5}, t)
    for i in range(10):
        k = ((t - W_SCANS) * 2.2 + i / 10) % 1
        present(o, T(-2.5 + 5.5 * k, 1.1 + 1.2 * math.sin(math.pi * k), 0.25 + 0.3 * math.sin(i)) @ RY(k * 6), 0.2, i=i)
    rayburst(o, (1.05, 1.9, 0.2), t, W_SCANS + 0.3, C('#5CFF9D'), 0.6, .25); rayburst(o, (1.05, 1.9, 0.2), t, W_SCANS + 0.9, C('#5CFF9D'), 0.6, .25)
    return o, cam((0.2, 2.5, 5.6), (0, 1.5, 0), (0.3, 2.3, 4.8), (0, 1.5, 0), k_(t, W_SCANS, L13), fov=48, t=t), SHOP, {}
def s24(t):   # the receipt came out of the register...
    o = []; shop(o, t, 0.25); counter(o, t, 0, 0.2); k = k_(t, L13, W_AND13)
    strip(o, (1.05, 1.5, 0.48), (1.05, 1.5 + 0.1 * k, 0.48 + 0.8 * k)); strip(o, (1.05, 1.5 + 0.1 * k, 0.48 + 0.8 * k), (1.05, 0.02, 0.9 + 0.9 * k))
    return o, cam((2.0, 2.0, 2.6), (1.05, 1.55, 0.3), (1.8, 1.9, 2.1), (1.05, 1.5, 0.4), k, fov=44, t=t), SHOP, {}
def s25(t):   # ...and it never stopped: coils fill the floor, Milo buried to the knees
    o = []; shop(o, t, 0.25); counter(o, t, 0, -1.0); k = k_(t, W_AND13 - .2, L14 + .2)
    strip(o, (1.05, 1.5, -0.72), (1.05, 0.02, 0.0)); coils(o, 0.6, 1.0, int(10 + 30 * k), 5)
    milo(o, -0.5, 1.4, t, VSHOCK if False else SHOCK, dict(aL=-2.6, aR=-2.6, sL=.3, sR=.3), nf=HAMSHOUT, narms=1.0)
    return o, cam((0, 2.8, 7.4), (0, 1.6, 0.4), (0, 2.6, 6.4), (0, 1.6, 0.4), k, fov=46, t=t, shake=0.02), SHOP, {}
ST = [(-0.6, 0.06, 2.0), (-0.6, 0.06, 6.0), (-0.9, 0.06, 6.0), (-0.9, 0.06, -10.0), (-1.2, 0.06, -26.0)]
def s26(t):   # it rolled out the door, down the street...
    o = []; bright_town(o); k = k_(t, L14, W_AROUND + 0.2)
    receipt_path(o, [(x, y, z + 8) for x, y, z in ST[1:]], k * 0.9, 0.45, t)
    crowd(o, [(2.0, 4.0), (2.6, 1.5), (-2.8, 0.0), (2.2, -2.0), (-2.6, -4.0), (2.4, -6.0)], t, lambda i, x, z: dict(face=VSHOCK if i % 2 else SHOCK, arms=1.0 if i % 3 == 0 else 0.0, yaw=-0.8 if x > 0 else 0.8))
    zz = 14 - 22 * path_pts([(0, 0, 0), (0, 0, 1)], 1)[0][2] if False else 14 - 22 * k * 0.9
    return o, cam((2.6, 3.2, zz + 6.0), (-0.9, 0.6, zz - 2.0), fov=48, t=t), DAY, {}
TW = (0, -5 * 5.6 - 6)
def s27(t):   # ...around the clock tower: white bands wind round it
    o = []; bright_town(o); Z = TW[1]; k = k_(t, W_AROUND - .1, HEL - .3)
    strip(o, (-1.2, 0.06, Z + 12), (-1.2, 0.06, Z + 1.8))
    for i in range(int(14 * k)):
        y = 0.6 + 0.62 * i; r = 2.9 if y < 3.8 else (1.45 if y < 6.3 else 1.3)
        if y > 8.0: break
        cyl(o, T(0, y, Z) @ RZ(0.05 * ((i % 2) * 2 - 1)) @ S(r * (1.0 if y > 3.8 else 1.0), 0.14, 1.65 if y < 3.8 else r), PAPER, 0.3)
    crowd(o, grid(6, 2, 1.5, 1.4, z0=Z + 9, seed=6), t, lambda i, x, z: dict(face=VSHOCK if i % 2 else SHOCK, arms=1.0 if i % 2 else 0.0, yaw=math.pi))
    return o, cam((0, 3.6, Z + 17), (0, 5.2, Z), (0, 4.4, Z + 13.5), (0, 5.6, Z), k, fov=46, t=t), DAY, {}
def s28(t):   # {helly}
    o = []; shop(o, t, 0.25); nood(o, T(0, 1.8, 0), t, HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 0.0)
    return o, cam((0, 2.15, 3.3), (0, 2.05, 0), (0, 2.12, 2.6), (0, 2.05, 0), k_(t, HEL, L16), fov=44, t=t, sway=0), SHOP, HELLY
def bunhouse(o, x, z):
    box(o, T(x, 0.55, z), 0.8, 0.55, 0.7, C('#FFE0F0'), 0.05, 0.2)
    for q in (-1, 1): box(o, T(x + q * 0.42, 1.38, z) @ RZ(-q * 0.62), 0.55, 0.06, 0.8, C('#FF6FA8'), 0.04, 0.3)
    box(o, T(x, 0.35, z + 0.71), 0.22, 0.35, 0.02, C('#8B4A2B'), 0.02, 0.3); cone(o, T(x + 0.9, 0.3, z + 0.3) @ S(0.12, 0.35, 0.12), C('#FF8A1A'), 0.4)
def s29(t):   # it rolled all the way to the bunny's house
    o = []; bright_town(o, depth=3); bunhouse(o, 0.3, -1.0); k = k_(t, L16, PAT - .2)
    receipt_path(o, [(-0.6, 0.06, 9.0), (-0.6, 0.06, 2.0), (0.3, 0.06, 0.2)], k, 0.4, t)
    if t > PAT - .5: bunny(o, T(0.3, 0, 0.0) @ S(1.3), t, SHOCK if False else HAM)
    return o, cam((1.2, 2.0, 5.4), (0.2, 0.9, 0), (1.0, 1.8, 4.6), (0.2, 0.9, 0), k, fov=46, t=t), DAY, {}
def s30(t):   # PATRYK: the bunny, tangled in receipt, screams
    o = []; bright_town(o, depth=3); bunhouse(o, 1.4, -1.6); bunny(o, T(0, 0.3, 0) @ S(1.9 + 0.2 * abs(math.sin(t * 20))), t, face=HAMSHOUT)
    for i in range(4): box(o, T(0, 0.55 + 0.35 * i, 0.05) @ RZ(0.3 * ((i % 2) * 2 - 1)), 0.55, 0.05, 0.5, PAPER, 0.03, 0.3)
    rayburst(o, (0, 1.9, -0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((0, 1.5, 4.2), (0, 1.75, 0), (0, 1.55, 3.1), (0, 1.75, 0), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s31(t):   # Total: one million dollars: Milo holds the end of the receipt, crying
    o = []; shop(o, t, 0.25); R = T(0, 0, 0)
    Hd = milo(o, 0, 0, t, SHOCK if t < X('million') else CRY, dict(aL=-1.2, eL=0.6, aR=-1.2, eR=0.6), nf=HAMFLAT)
    strip(o, (0, 1.55, 0.95), (0, 0.02, 1.4)); coils(o, 0.2, 2.2, 14, 6)
    box(o, T(0, 1.42, 0.97), 0.16, 0.05, 0.005, RED, 0.01, 0.3, 0.6, shadow=False)
    return o, close((0, 0), 4.2, 3.4, k_(t, L18, W_I18), t, h=2.15, up=0.2), SHOP, {'sat': 0.85}
def s32(t):   # I had four dollars and a gold chain
    o = []; shop(o, t, 0.25); R = T(0, 0, 0); a = -1.25
    milo(o, 0, 0, t, CRY, dict(aR=a, eR=0.5, sR=0.05, nod=0.12), nf=None)
    bills(o, hand(R, 'milo', 1, a, 0.5) @ T(0, -0.05, 0.12))
    return o, cam((0.6, 2.2, 3.4), (0.4, 1.75, 0), (0.55, 2.15, 2.8), (0.45, 1.85, 0), k_(t, W_I18, L19), fov=44, t=t), SHOP, {'sat': 0.8}
def s33(t):   # the whole town lined up outside (angry)
    o = []; bright_town(o); storefront(o, -6.0)
    crowd(o, grid(7, 4, 1.4, 1.35, z0=5.0, seed=5), t, lambda i, x, z: dict(face=ANGRY if i % 3 else YELL, yaw=math.pi, jump=0.08 * abs(math.sin(t * 9 + i)), arms=1.0 if i % 4 == 0 else 0.0))
    return o, cam((0, 2.8, -3.6), (0, 1.9, 2.0), (0, 2.6, -3.0), (0, 1.9, 2.0), k_(t, L19, W_PAYUP), fov=48, t=t, shake=0.02), GLOOM, {}
def s34(t):   # PAY UP, PLAYER! the baker, low angle
    o = []; bright_town(o); person(o, 'baker', 'baker', T(0, 0, 0), {**idle(t), 'face': YELL, 'aR': -2.0, 'eR': 0.2, 'aL': -0.6}, t)
    crowd(o, grid(5, 2, 1.5, 1.4, z0=-2.4, seed=5), t, face=ANGRY, arms=1.0)
    return o, cam((0.6, 1.0, 4.8), (0, 2.3, 0), (0.4, 1.1, 4.0), (0, 2.4, 0), k_(t, W_PAYUP, L20), fov=50, t=t, shake=0.04), GLOOM, {}
def s35(t):   # but then... the door opened one more time: light spills in
    o = []; shop(o, t, 0.25, front=True); doors(o, 5.2, k_(t, W_DOOR - .1, W_DOOR + .6))
    box(o, T(0, 2.1, 5.3), 1.6 * k_(t, W_DOOR, W_DOOR + .6) + 0.01, 2.1, 0.01, C('#FFF6C8'), 0.01, 0.2, 1.8, shadow=False)
    milo(o, 0.4, 1.6, t, SIDEEYE, {}, yaw=math.pi, nf=HAM)
    return o, cam((-0.8, 2.6, -2.5), (0.2, 2.0, 5.0), (-0.6, 2.5, -1.5), (0.2, 2.0, 5.0), k_(t, L20, L21), fov=46, t=t), SHOP, {}
def s36(t):   # Mayor Hush ran in, all sweaty
    o = []; shop(o, t, 0.25, front=True); doors(o, 5.2, 1.0); z = 4.6 - 3.0 * k_(t, L21 - .1, W_HE21)
    mayor(o, 0, z, t, VSHOCK, {**walk(t, 10, 0.8), 'lean': 0.2}, yaw=math.pi, sweaty=True)
    return o, cam((0.6, 2.4, z - 5.2), (0, 2.4, z), fov=48, t=t, shake=0.02), SHOP, {}
def s37(t):   # he forgot his wife's present
    o = []; shop(o, t, 0.25); Hd, R = mayor(o, 0, 0, t, SCARED, dict(aL=-2.8, eL=1.4, sL=0.3, aR=-2.8, eR=1.4, sR=0.3), sweaty=True)
    return o, close((0, 0), 5.0, 4.0, k_(t, W_HE21, L22), t, h=2.95, up=0.1), SHOP, {}
def s38(t):   # he grabbed one tiny sock
    o = []; shop(o, t, 0.25); a = -1.5; Hd, R = mayor(o, 0, 0, t, GRIN, dict(aR=a, eR=0.4, sR=0.05), sweaty=True)
    sock(o, hand(R, 'mayor', 1, a, 0.4) @ T(0, -0.1, 0.12), 1.3)
    return o, cam((1.2, 2.8, 3.6), (0.7, 2.3, 0.3), (1.1, 2.7, 3.0), (0.75, 2.3, 0.4), k_(t, L22, W_NOW), fov=44, t=t), SHOP, {}
def s39(t):   # now the mayor was last! the town at the window points and cheers
    o = []; bright_town(o); storefront(o, -6.0)
    crowd(o, grid(7, 3, 1.4, 1.4, z0=4.2, seed=5), t, lambda i, x, z: dict(face=STAR if i % 2 else GRIN, yaw=math.pi, arms=1.0, jump=0.3 * abs(math.sin(t * 9 + i))))
    rayburst(o, (0, 3.0, -5.6), t, W_NOW + .3, YEL, 2.4, .4)
    return o, cam((0, 2.8, -3.6), (0, 2.1, 2.0), (0, 2.6, -2.8), (0, 2.1, 2.0), k_(t, W_NOW, N2), fov=48, t=t), DAY, {}
def s40(t):   # Noodle: Bro is last. (on Milo's shoulder, mayor sweating behind)
    o = []; shop(o, t, 0.25); mayor(o, 1.6, -2.0, t, SCARED, {}, sweaty=True)
    return ncu(o, t, N2, L24 - .4, SHOP, flat=True)
def s41(t):   # the receipt flew off me...
    o = []; shop(o, t, 0.25); k = k_(t, L24, W_WRAP)
    milo(o, -1.4, 0.8, t, STAR, dict(aL=-2.6, aR=-2.6, sL=.3, sR=.3), yaw=0.4, nf=GRIN, narms=1.0)
    Hd, R = mayor(o, 1.4, -0.4, t, VSHOCK, dict(aL=-1.8, aR=-1.8), yaw=-0.4, sweaty=True)
    for i in range(5):
        u = cl(k * 1.3 - i * 0.08); p0 = (-1.2 + 2.6 * u, 1.2 + 1.6 * math.sin(math.pi * u) + 0.2 * i, 0.8 - 1.2 * u)
        roll(o, p0, 0.22, spin=t * 12 + i, ax=0.3)
    return o, cam((0, 2.6, 7.0), (0, 1.9, 0), (0, 2.5, 6.2), (0, 1.9, 0), k, fov=46, t=t), SHOP, {}
def s42(t):   # ...and wrapped the mayor like a mummy
    o = []; shop(o, t, 0.25); k = k_(t, W_WRAP - .1, L25 - .1); spin = 6 * k
    Hd, R = mayor(o, 0, 0, t, VSHOCK, dict(aL=-0.2, aR=-0.2, sL=0.02, sR=0.02), yaw=spin)
    wrapped(o, Hd, R, 1.25, k, t)
    return o, cam((0.4, 2.8, 5.8), (0, 2.2, 0), (0.3, 2.7, 5.0), (0, 2.3, 0), k, fov=46, t=t, shake=0.03 * pulse(t, X('mummy.'), .3)), SHOP, {}
def s43(t):   # the mayor paid for everybody: coins pour out of his pockets onto the counter
    o = []; shop(o, t, 0.25); counter(o, t, 0, -0.9); Hd, R = mayor(o, 0, 0.3, t, CRY, dict(aR=-1.3, eR=0.4), yaw=0.0)
    wrapped(o, Hd, R, 1.25, 0.8, t, flap=False)
    for i in range(10):
        k = ((t - L25) * 2.5 + i / 10) % 1; coin(o, (0.6 + 0.2 * math.sin(i), 1.6 - 0.6 * k, -0.4 + 0.1 * i % 0.4), t * 8 + i)
    coins(o, 0.3, -0.75, 24, 0.5, h=0.3) if False else None
    for i in range(16): cyl(o, T(-0.8 + 0.1 * i, 1.05 + 0.03 * (i % 4), -0.85 + 0.06 * (i % 3)) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
    return o, cam((0.5, 2.6, 6.0), (0, 2.1, -0.2), (0.4, 2.5, 5.2), (0, 2.1, -0.2), k_(t, L25, W_TOWN25), fov=46, t=t), SHOP, {}
def party(o, t):
    bright_town(o); potato(o, T(0, 0, -.6) @ S(1.1), t, 1.); nood(o, T(-1.9, 0, .7) @ S(1.3), t, STAR, 1.0, 0.25 * abs(math.sin(t * 9)))
    milo(o, 1.9, 0.7, t, STAR, dance(t, 1.5, STAR), nf=None)
    gift_crowd(o, grid(7, 4, 1.5, 1.4, z0=-2.8, seed=3), t, lambda i, x, z: dict(face=GRIN, arms=1.0 if i % 2 else 0.0, jump=.3 * abs(math.sin(t * 9 + i)))); confetti(o, (0, 4.5, 0), t - W_TOWN25, n=90, seed=6, spread=7)
def s44(t):
    o = []; party(o, t); return o, cam((0, 2.0, 6.4), (0, 1.9, 0), (0, 2.0, 5.4), (0, 2.0, 0), k_(t, W_TOWN25, PAPA), fov=48, t=t), DAY, {}
def s45(t):
    o = []; party(o, t); return o, cam((-.6, 2.4, 7.2), (0, 2.0, -.5), (.6, 2.4, 6.4), (0, 2.1, -.5), k_(t, PAPA, PAPA + 1.5), fov=50, t=t), DAY, {}
def s46(t):
    o = []; party(o, t); return o, cam((0, 7.0, 9.5), (0, 1.4, -1.5), (0, 5.2, 8), (0, 1.6, -1.5), k_(t, PAPA + 1.5, L27), fov=52, t=t), DAY, {}
def s47(t):   # and the mayor? still paying, in coins: tall coin stacks, one by one
    o = []; shop(o, t, 0.25); counter(o, t, 0, -0.9); Hd, R = mayor(o, 0, 0.3, t, CRY, dict(aR=-1.3, eR=0.4, nod=0.1))
    for j in range(5):
        for i in range(6 + 3 * j): cyl(o, T(-1.0 + 0.32 * j, 1.06 + 0.05 * i, -0.8) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
    return o, cam((0.3, 2.5, 6.2), (0, 2.0, -0.3), (0.2, 2.4, 5.4), (0, 2.0, -0.3), k_(t, L27, W_IN27), fov=46, t=t), SHOP, {'sat': 0.85}
def s48(t):   # ...in coins: one coin drops, ding
    o = []; shop(o, t, 0.25); counter(o, t, 0, -0.9); k = k_(t, W_IN27, W_IN27 + 0.35)
    for i in range(12): cyl(o, T(0, 1.06 + 0.05 * i, -0.8) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.15)
    cyl(o, T(0, 2.2 - 0.5 * k, -0.8) @ RX(1.2 * (1 - k)) @ S(0.13, 0.025, 0.13), GOLD, 0.9, 0.3)
    return o, cam((0.1, 1.8, 0.9), (0, 1.5, -0.8), (0.1, 1.75, 0.7), (0, 1.5, -0.8), k, fov=44, t=t), SHOP, {}
def s49(t):   # so next year he starts shopping in January: mayor with a cart in the snow, a calendar page
    o = []; bright_town(o); storefront(o, -4.0); d = 1.0 * k_(t, L28, W_JAN)
    Hd, R = mayor(o, 0.2, 1.0 - d, t, DETER if 'DETER' in globals() else GRIN, {**walk(t, 6, 0.4)}, yaw=0.15)
    box(o, T(1.2, 1.0, 1.4 - d), 0.5, 0.35, 0.6, C('#B8C0CC'), 0.02, 0.8)
    return o, cam((0.6, 3.0, 7.4), (0.4, 2.2, 0), (0.5, 2.8, 6.4), (0.4, 2.2, 0), k_(t, L28, W_JAN), fov=46, t=t), DAY, {}
def s50(t):   # LOOP: same frame as shot 1
    return s01(t - (W_JAN - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PAYS - .1, s02), (L2 - .08, s03), (W_AND2 - .1, s04), (L3 - .08, s05), (W_GR - .08, s06), (L4 - .08, s07), (W_THREE - .08, s08), (L5 - .08, s09), (W_LASTC - .1, s10),
        (L6 - .08, s11), (W_DRIB - .05, s12), (HU - .08, s13), (HU + 1.2, s14), (L8 - .1, s15), (W_PLAY - .05, s16), (N1 - .1, s17), (L10 - .08, s18), (W_AND10 - .1, s19), (L11 - .08, s20),
        (W_EXC - .05, s21), (L12 - .08, s22), (W_SCANS - .08, s23), (L13 - .08, s24), (W_AND13 - .1, s25), (L14 - .08, s26), (W_AROUND - .08, s27), (HEL - .1, s28), (L16 - .1, s29), (PAT - .08, s30),
        (L18 - .1, s31), (W_I18 - .08, s32), (L19 - .08, s33), (W_PAYUP - .08, s34), (L20 - .1, s35), (L21 - .08, s36), (W_HE21 - .08, s37), (L22 - .08, s38), (W_NOW - .08, s39), (N2 - .1, s40),
        (L24 - .1, s41), (W_WRAP - .08, s42), (L25 - .08, s43), (W_TOWN25 - .08, s44), (PAPA - .08, s45), (PAPA + 1.5, s46), (L27 - .1, s47), (W_IN27 - .08, s48), (L28 - .08, s49), (W_JAN - .1, s50)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SHOP LAST', 'PAY FOR ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['last'], ['everybody.'], ['July.'], ['pajamas'], ['three'], ['smooth'], ['broke.'], ['empty.'], ['receipt'], ['stopped.'], ['tower.'], ['million'], ['player!'], ['sock.'], ['last!'], ['mummy.'], ['coins.'], ['January.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 24
