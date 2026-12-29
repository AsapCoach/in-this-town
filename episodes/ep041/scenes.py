"""Episode 41 (Pizza Palace, a new pizzeria set on the snowy main street: checkered long tables, brick pizza oven, hanging lamps):
in this town, whoever finishes eating first pays for everybody. Frame 1: Milo's big face at the front table, the whole town seated
behind him at long tables facing us; FIRST_HIT 0.3 s: the kid next to Milo licks his plate clean and a giant bill slaps onto his head.
Montage: Grandma has been eating the same soup since 1980 (cobwebs), the baker chews one noodle a day, the mailman eats one pea per
year, nobody ever finishes, the food is very old (mould + flies). Milo (player skin): orders soup and eats it with a fork; Noodle:
"Bro. Your stomach is talking." Mayor Hush walks in, orders everything and never finishes: gold lobster, a cake as big as a car, ten
pizzas; his bill runs longer than the whole street. The town orders more too and Dan dribbles a giant meatball down the table ({huss}
at 27.6 s, inside the story); the food piles up to the roof; the mayor orders a pizza so big it covers the whole town like a blanket
({helly}). Noodle: "Bro. I'm shedding." Noodle drops one hair on the mayor's pizza, Milo leans over, smooth: "Mayor... there's a hair
on your pizza." He screams "take it away!", the bunny waiter takes his plate: empty plate, he finished first! The bill flies onto the
mayor, he pays with his house and his golden hat; the bunny calls everybody ({patryk}), free food, the potato sings ({papa_fritas}).
Noodle: "Bro. I ate your soup." Empty bowl: now Milo pays for everybody, forever, because... -> line 1.
Mayor episode (ep39 had him, ep40 not); the mayor loses to Milo's smooth trick with Noodle's hair, then the hero loses to Noodle."""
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
WOOD = C('#8B5A2B'); WOODL = C('#B9814E'); BRICK = C('#B5523B'); BRICKD = C('#7E3426'); CREAM = C('#F6E7CC'); PAPER = C('#FBFBF6')
CHEESE = C('#FFCB45'); CRUST = C('#E0A050'); PEPP = C('#C8283C'); SOUP = C('#F28C38'); MOLD = C('#7FBF3A'); MEAT = C('#7A3E22')
STEEL = C('#C9CED8'); BLACK = C('#17171C'); GREY = C('#8E95A3'); LOB = C('#FFB31A'); PINK = C('#FF8FB8')
CHARS['granny'] = dict(CHARS['adult2'], shirt=C('#B45CFF'), pants=C('#5A3A6A'), hair=C('#E4E4EA'), hairstyle='bun', face=HAPPY, scale=1.0)
CHARS['mail'] = dict(CHARS['adult2'], shirt=C('#3B6FD8'), pants=C('#24345A'), hairstyle='short', face=HAPPY)
CHARS['baker'] = dict(CHARS['adult1'], shirt=C('#F4F4F4'), pants=C('#3A3A48'), hair=C('#6B3E1F'), hairstyle='short', face=GRIN, scale=1.05)
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15)); DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_PAYS = X('pays'); L2 = X('Every'); W_EV2 = X('Every', L2 + .1); L3 = X('Grandma'); W_SINCE = X('since')
L4 = X('The', W_SINCE); W_NOOD = X('noodle', L4); L5 = X('The', W_NOOD); W_PER = X('per'); L6 = X('Nobody'); W_THE6 = X('The', L6)
L7 = X('But'); W_ORDER = X('order'); W_AND7 = X('and', W_ORDER); N1 = X('Bro.'); W_STOM = X('stomach'); L9 = X('Then')
L10 = X('He', L9); W_AND10 = X('and', L10); W_GOLD = X('Gold'); W_CAKE = X('A', W_GOLD); W_TEN = X('Ten'); L12 = X('His')
W_THAN = X('than', L12); L13 = X('So'); W_DAN = X('Dan'); HU = X('Huss!'); HU2 = X('Huss!', HU + .1); HU3 = X('Huss!', HU2 + .1)
L14 = X('The', HU3); L15 = X('Then', L14); W_PIZZA15 = X('pizza', L15); W_COV = X('covered'); HEL = X('What'); N2 = X('Bro.', HEL)
L17 = X('Noodle', N2); W_I17 = X('I', L17); L18 = X('Mayor...', W_I17); W_THERES = X("there's"); L19 = X('He', W_THERES)
W_TAKE = X('take', L19); L20 = X('The', L19); W_EMPTY = X('Empty', L20); W_FIRST = X('first!', L20); L21 = X('The', W_FIRST)
W_EV21 = X('Every', L21); L22 = X('He', W_EV21); W_GOLDEN = X('golden'); L23 = X('The', W_GOLDEN); W_CALLED = X('called', L23)
PAT = X('Patryk!'); L24 = X('Free'); W_POT = X('potato', L24); PAPA = X('Papa'); N3 = X('Bro.', PAPA); W_SOUP3 = X('soup.', N3)
L26 = X('Empty', N3); W_NOW = X('Now', L26); W_BEC = X('Because...')

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
SIT = dict(lL=-1.45, lR=-1.45, kL=1.45, kR=1.45)
SY = -0.45
TY = 1.02                                           # table-top height
ROWS = [0.0, -2.2, -4.4, -6.6, -8.8]
COLS = [-4.6, -3.65, -2.7, -1.75, -0.85, 0.85, 1.75, 2.7, 3.65, 4.6]
MILO_X, MILO_Z = -0.85, 0.0
MAY_X = 1.3

def chair(o, x, z):
    box(o, T(x, 0.44, z), 0.36, 0.05, 0.34, WOODL, 0.05, 0.3)
    box(o, T(x, 1.05, z - 0.33), 0.36, 0.48, 0.05, WOOD, 0.05, 0.3)
def table(o, z, x0=-5.2, x1=5.2):
    """long table in front of the diners of row z (towards the camera), red/white checker cloth"""
    cx = (x0 + x1) / 2; hx = (x1 - x0) / 2
    box(o, T(cx, TY - 0.03, z + 0.75), hx, 0.05, 0.5, C('#F4F4F4'), 0.03, 0.2, checker=0.35)
    box(o, T(cx, TY - 0.3, z + 1.24), hx, 0.25, 0.02, RED, 0.01, 0.3)
    for x in (x0 + 0.2, x1 - 0.2): box(o, T(x, TY * 0.5 - 0.05, z + 0.75), 0.07, TY * 0.5 - 0.05, 0.07, WOOD, 0.03, 0.3)
def plate(o, x, z, food='pizza', s=1.0, k=1.0, t=0.0):
    """plate on the table in front of seat (x, z); k = how much food is left"""
    P = T(x, TY + 0.03, z + 0.62); cyl(o, P @ S(0.3 * s, 0.02, 0.3 * s), SNOW, 0.6)
    if k <= 0: return
    if food == 'pizza':
        cyl(o, P @ T(0, 0.04, 0) @ S(0.25 * s * k, 0.025, 0.25 * s * k), CRUST, 0.3); cyl(o, P @ T(0, 0.06, 0) @ S(0.21 * s * k, 0.02, 0.21 * s * k), CHEESE, 0.4)
        for i in range(4): sph(o, P @ T(0.11 * s * k * math.cos(i * 1.6), 0.085, 0.11 * s * k * math.sin(i * 1.6)) @ S(0.05 * s, 0.015, 0.05 * s), PEPP, 0.4)
    elif food == 'soup':
        cyl(o, P @ T(0, 0.1, 0) @ S(0.2 * s, 0.1, 0.2 * s), C('#FFFFFF'), 0.6); cyl(o, P @ T(0, 0.2 * (0.4 + 0.6 * k), 0) @ S(0.17 * s, 0.01, 0.17 * s), SOUP, 0.7)
    elif food == 'pasta':
        for i in range(6): tor(o, P @ T(0.05 * math.cos(i), 0.05 + 0.02 * i, 0.05 * math.sin(i)) @ RX(math.pi / 2) @ S(0.12 * s * k), CHEESE, 0.4)
    elif food == 'pea':
        sph(o, P @ T(0, 0.05, 0) @ S(0.03), C('#5FBF3A'), 0.5)
    elif food == 'cake':
        cyl(o, P @ T(0, 0.12, 0) @ S(0.2 * s, 0.12, 0.2 * s), PINK, 0.4); cyl(o, P @ T(0, 0.25, 0) @ S(0.21 * s, 0.02, 0.21 * s), SNOW, 0.4); sph(o, P @ T(0, 0.3, 0) @ S(0.05), RED, 0.6)
FOODS = ['pizza', 'soup', 'pasta', 'cake']
def pizzeria(o, t, tables=True, back=True, sk=None):
    """the Pizza Palace. Diners sit at z = ROWS facing +z (the camera side); the door is in the back wall"""
    ground(o, T(0, -0.5, 0) @ S(40, 0.5, 40), C('#E9D9C4'), checker=1.0)
    if back:
        box(o, T(0, 4.2, -11.4), 10.0, 4.2, 0.3, CREAM, 0.05, 0.2, shadow=False)
        for x in (-6.8, -3.2, 3.2, 6.8):
            box(o, T(x, 3.4, -11.05), 1.15, 1.25, 0.06, SNOW, 0.04, 0.3, shadow=False); box(o, T(x, 3.4, -11.0), 1.0, 1.1, 0.05, C('#9FD8FF'), 0.03, 0.6, 0.5, shadow=False)
            box(o, T(x, 2.5, -10.98), 1.0, 0.2, 0.04, SNOW, 0.03, 0.2, 0.3, shadow=False)
        # brick pizza oven in the middle of the back wall
        sph(o, T(0, 2.2, -10.4) @ S(2.4, 2.0, 1.4), BRICK, 0.2, shadow=False)
        box(o, T(0, 1.6, -9.05), 0.9, 0.75, 0.05, C('#2A140C'), 0.03, 0.2, shadow=False); box(o, T(0, 1.3, -9.0), 0.75, 0.35, 0.04, C('#FF8A1E'), 0.02, 0.4, 2.2, shadow=False)
        box(o, T(0, 0.5, -9.6), 2.6, 0.5, 0.9, BRICKD, 0.05, 0.2, shadow=False)
        for i in range(5): box(o, T(-1.6 + 0.8 * i, 2.2, -9.35 + 0.5 * abs(i - 2) ** 1.4 * 0.0), 0.36, 0.06, 0.04, BRICKD, 0.02, 0.2, shadow=False)
        # sign: a big pizza slice over the oven
        cone(o, T(0, 6.0, -11.0) @ RX(math.pi / 2) @ RZ(math.pi) @ S(1.3, 0.1, 1.6), CHEESE, 0.3, 0.6, shadow=False)
        for q in (-0.4, 0.3, 0.0): sph(o, T(q, 6.2 + abs(q), -10.85) @ S(0.22, 0.22, 0.04), PEPP, 0.3, 0.5, shadow=False)
    for q in (-1, 1):
        box(o, T(q * 9.4, 4.2, -2.0), 0.3, 4.2, 11.0, C('#F2D6B0'), 0.05, 0.2, shadow=False)
        box(o, T(q * 9.05, 1.0, -2.0), 0.06, 1.0, 11.0, BRICK, 0.03, 0.2, shadow=False)
    for i, x in enumerate((-4.4, 0.0, 4.4)):
        for z in (-1.0, -5.5):
            box(o, T(x, 7.0, z), 0.015, 1.0, 0.015, BLACK, 0.01, 0.3, shadow=False)
            cone(o, T(x, 5.75, z) @ S(0.55, 0.45, 0.55), C('#2F9E57'), 0.5, shadow=False); sph(o, T(x, 5.55, z) @ S(0.2), C('#FFF4C8'), 0.4, 2.5, shadow=False)
    if tables:
        for z in ROWS:
            table(o, z)
            for x in COLS:
                if sk and (x, z) in sk: continue
                chair(o, x, z)
def diners(o, t, seed=0, skip=(), fn=None, rows=None, face=HAPPY, food=True, k=1.0):
    """townsfolk sitting at every table seat facing +z, each with a full plate"""
    for j, z in enumerate(rows or ROWS):
        for i, x in enumerate(COLS):
            if (x, z) in skip: continue
            n = j * 10 + i; d = dict(face=face, yaw=0.0, y=SY)
            if fn: d.update(fn(n, x, z) or {})
            fd = d.pop('food', FOODS[(n + seed) % 4] if food else None); kk = d.pop('k', k)
            if d.pop('gone', False): continue
            mini(o, x, z, n + seed, t, **d)
            if fd: plate(o, x, z, fd, 1.0, kk)
def ballp(o, p, s=0.27):
    sph(o, T(*p) @ S(s), BALL, 0.45)
    for a in ((s * 1.01, .012, .012), (.012, s * 1.01, .012), (.012, .012, s * 1.01)): box(o, T(*p), *a, INK, 0.005, 0.2, shadow=False)
def meatball(o, p, s=0.35):
    sph(o, T(*p) @ S(s), MEAT, 0.35)
    for i in range(5): sph(o, T(p[0] + s * 0.6 * math.cos(i * 1.3), p[1] + s * 0.75, p[2] + s * 0.5 * math.sin(i * 1.3)) @ S(s * 0.18), C('#C8283C'), 0.6)
def drib(t, per=0.5, y0=0.27, h=0.75): return y0 + h * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3); box(o, M @ T(q * 0.35, 0.12, 0.05), 0.14, 0.14, 0.2, C('#8B5A2B'), 0.06, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def bunny(o, M, t, face=HAM, arm=0.0, tray=False):
    """the bunny waiter: white bunny with a black bow tie (tray=True: a silver tray over his head)"""
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.2 * arm * (q > 0), 0.17 + 0.1 * arm * (q > 0)) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
    for q in (-1, 1): box(o, M @ T(q * 0.06, 0.5, 0.22) @ RZ(q * 0.3), 0.06, 0.04, 0.02, BLACK, 0.02, 0.4, shadow=False)
    if tray: cyl(o, M @ T(0.3, 1.25, 0.1) @ S(0.45, 0.02, 0.45), STEEL, 0.9)
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, sit=False):
    M = T(x, (SY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, who, who, M, P, t)
    if who == 'mail': box(o, Hd @ T(0, 0.4, 0), 0.41, 0.09, 0.39, C('#24345A'), 0.06, 0.4); box(o, Hd @ T(0, 0.33, 0.45), 0.36, 0.03, 0.14, C('#1A2440'), 0.03, 0.4)
    if who == 'baker': cyl(o, Hd @ T(0, 0.55, 0) @ S(0.36, 0.25, 0.36), SNOW, 0.2); sph(o, Hd @ T(0, 0.85, 0) @ S(0.45, 0.22, 0.45), SNOW, 0.2)
    return Hd, M, P
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, sit=True):
    M = T(x, (SY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
MSY = 0.49 - 0.92 * 1.25                            # seated root height for the 1.25-scale mayor
def mayor(o, x, z, t, face=SMUG, pose=None, yaw=0.0, y=0.0, sit=True, gold=True):
    M = T(x, (MSY if sit else 0.0) + y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(SIT if sit else {}), **(pose or {})}
    Hd = person(o, 'mayor', 'mayor', M, P, t)
    if gold:                                        # his golden hat (over the top hat)
        cyl(o, Hd @ T(0, 0.76, 0) @ S(0.38, 0.37, 0.38), GOLD, 0.95, 0.15); cyl(o, Hd @ T(0, 0.4, 0) @ S(0.57, 0.04, 0.57), GOLD, 0.95, 0.15)
        cyl(o, Hd @ T(0, 0.5, 0) @ S(0.39, 0.07, 0.39), C('#7A1FD1'), 0.6)
    return Hd, M, P
def nood(o, M, t, face=HAM, arms=0.3, cheeks=0.0, soup=False):
    noodle(o, M, {'face': face, 'arms': arms}, t=t)
    if cheeks > 0:
        for q in (-1, 1): sph(o, M @ T(q * 0.28, 0.48, 0.12) @ S(0.2 * cheeks + 0.02), C('#E9B27A'), 0.3)
    if soup:
        for i in range(4): sph(o, M @ T(-0.15 + 0.1 * i, 0.4 + 0.05 * (i % 2), 0.34) @ S(0.04), SOUP, 0.7)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, **kw):
    nood(o, T(0, 1.8, 0), t, (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), arms, **kw)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bill(o, M, L=3.0, w=0.45, curl=True):
    """a long receipt strip from M along -z (local), with grey price lines; curl = rolled-up end"""
    box(o, M @ T(0, 0, -L / 2), w, 0.01, L / 2, PAPER, 0.005, 0.2)
    for i in range(int(L / 0.18)):
        box(o, M @ T(-w * 0.25 + 0.05 * (i % 3), 0.012, -0.12 - 0.18 * i), w * 0.55 - 0.05 * (i % 3), 0.003, 0.02, GREY, 0.002, 0.2, shadow=False)
        if i % 4 == 0: box(o, M @ T(w * 0.6, 0.012, -0.12 - 0.18 * i), w * 0.18, 0.003, 0.02, RED, 0.002, 0.2, shadow=False)
    if curl: cyl(o, M @ T(0, 0.12, -L) @ RZ(math.pi / 2) @ S(0.14, w, 0.14), PAPER, 0.2)
def slapbill(o, Hd, t, t0, big=1.0):
    """the bill drops onto somebody's head and drapes down his front"""
    u = eout(k_(t, t0, t0 + 0.15)); y = 3.0 * (1 - u)
    H = Hd @ T(0, 0.38 + y, 0)
    box(o, H, 0.48 * big, 0.06, 0.46 * big, PAPER, 0.03, 0.2)
    box(o, H @ T(0, -0.62 * big, 0.47 * big), 0.42 * big, 0.62 * big, 0.012, PAPER, 0.005, 0.2)
    for i in range(7): box(o, H @ T(-0.08, -0.15 - 0.16 * i * big, 0.485 * big), 0.25 * big, 0.016, 0.004, GREY, 0.002, 0.2, shadow=False)
    box(o, H @ T(0.22 * big, -1.05 * big, 0.485 * big), 0.12 * big, 0.03, 0.004, RED, 0.002, 0.2, shadow=False)
    cyl(o, H @ T(0, -1.3 * big, 0.5 * big) @ RZ(math.pi / 2) @ S(0.12 * big, 0.42 * big, 0.12 * big), PAPER, 0.2)
def coins(o, p, t, t0, n=14, s=1.0):
    d = t - t0
    if d < 0 or d > 1.2: return
    for i in range(n):
        a = i * 2.3; v = (1.2 + (i % 4) * 0.4) * s
        x = p[0] + math.cos(a) * v * d; z = p[2] + math.sin(a) * v * d * 0.5; y = p[1] + 3.5 * d - 6 * d * d
        if y > 0.05: cyl(o, T(x, y, z) @ RX(1.2 + d * 9 + i) @ S(0.1, 0.015, 0.1), GOLD, 0.95, 0.2)
def lobster(o, M, s=1.0):
    sph(o, M @ T(0, 0.2 * s, 0) @ S(0.3 * s, 0.18 * s, 0.55 * s), LOB, 0.95, 0.2)
    for q in (-1, 1):
        sph(o, M @ T(q * 0.38 * s, 0.25 * s, 0.6 * s) @ S(0.16 * s, 0.1 * s, 0.26 * s), LOB, 0.95, 0.2)
        box(o, M @ T(q * 0.08 * s, 0.4 * s, 0.6 * s) @ RX(-0.6) @ RZ(q * 0.4), 0.01, 0.3 * s, 0.01, LOB, 0.01, 0.9)
    for k in range(3): sph(o, M @ T(0, 0.2 * s, -0.5 * s - 0.15 * s * k) @ S(0.2 * s - 0.04 * k * s, 0.1 * s, 0.1 * s), LOB, 0.95, 0.2)
def bigcake(o, M, s=1.0):
    for k, (r, h, c) in enumerate(((1.6, 0.6, PINK), (1.2, 0.55, C('#FFF1F6')), (0.8, 0.5, PINK))):
        y = sum(hh * 2 for _, hh, _ in ((1.6, 0.6, 0), (1.2, 0.55, 0), (0.8, 0.5, 0))[:k])
        cyl(o, M @ T(0, (y + h) * s, 0) @ S(r * s, h * s, r * s), c, 0.4); cyl(o, M @ T(0, (y + 2 * h) * s, 0) @ S((r + 0.03) * s, 0.04 * s, (r + 0.03) * s), SNOW, 0.4)
    for i in range(5): sph(o, M @ T(0.4 * math.cos(i * 1.25) * s, 3.4 * s, 0.4 * math.sin(i * 1.25) * s) @ S(0.16 * s), RED, 0.7)
    for q in (-1, 1):
        for z in (-1, 1): cyl(o, M @ T(q * 1.3 * s, 0.35 * s, z * 0.9 * s) @ RZ(math.pi / 2) @ S(0.35 * s, 0.1 * s, 0.35 * s), BLACK, 0.4)
def pizza_disk(o, M, r=1.0):
    cyl(o, M @ S(r, 0.06, r), CRUST, 0.3); cyl(o, M @ T(0, 0.05, 0) @ S(r * 0.9, 0.04, r * 0.9), CHEESE, 0.45)
    rr = random.Random(5)
    for i in range(int(8 + r * 3)):
        a = rr.random() * 6.28; d = math.sqrt(rr.random()) * r * 0.75
        cyl(o, M @ T(math.cos(a) * d, 0.1, math.sin(a) * d) @ S(r * 0.09, 0.02, r * 0.09), PEPP, 0.4)
def pizza_tower(o, p, n, r=0.55):
    for i in range(n):
        cyl(o, T(p[0] + 0.03 * math.sin(i * 2.1), p[1] + 0.06 + 0.13 * i, p[2]) @ S(r + 0.05, 0.06, r + 0.05), C('#F2E3C6'), 0.3)
        cyl(o, T(p[0] + 0.03 * math.sin(i * 2.1), p[1] + 0.12 + 0.13 * i, p[2]) @ S(r, 0.02, r), CHEESE, 0.4)
def flies(o, p, t, n=4, r=0.35):
    for i in range(n):
        a = t * 7 + i * 1.6; sph(o, T(p[0] + r * math.cos(a), p[1] + 0.25 + 0.1 * math.sin(t * 9 + i), p[2] + r * math.sin(a)) @ S(0.04), BLACK, 0.3, shadow=False)
def web(o, p, s=0.6):
    for i in range(6):
        a = i * math.pi / 6; box(o, T(*p) @ RZ(a), s, 0.006, 0.006, C('#FFFFFF'), 0.004, 0.2, 0.5, shadow=False)
    for r in (0.25, 0.45): ring(o, T(*p) @ RX(math.pi / 2), r * s / 0.6 * 0.6, C('#FFFFFF'), 0.006, 12, 0.5)
def wave_rings(o, p, t, t0):
    d = t - t0
    if d < 0: return
    for k in range(3):
        u = ((d * 2.2 + k / 3) % 1); ring(o, T(*p), 0.15 + 0.5 * u, C('#FFF27A'), 0.02, 18, 1.2 * (1 - u))
def food_pile(o, h, t, seed=1, x0=-7.0, x1=7.0, z0=-9.0, z1=1.5):
    """mountains of plates, pizzas, cakes and meatballs up to height h"""
    r = random.Random(seed)
    for i in range(70):
        x = r.uniform(x0, x1); z = r.uniform(z0, z1); y = r.uniform(0.3, h) * (1 - 0.3 * abs(x) / 7)
        c = r.random()
        if c < 0.3: pizza_disk(o, T(x, y, z) @ RX(r.uniform(-0.6, 0.6)) @ RZ(r.uniform(-0.6, 0.6)), 0.7)
        elif c < 0.5: cyl(o, T(x, y, z) @ RX(r.uniform(-0.4, 0.4)) @ S(0.6, 0.35, 0.6), PINK, 0.4)
        elif c < 0.7: meatball(o, (x, y, z), 0.45)
        elif c < 0.85: cyl(o, T(x, y, z) @ RZ(r.uniform(-0.8, 0.8)) @ S(0.5, 0.04, 0.5), SNOW, 0.6)
        else: lobster(o, T(x, y, z) @ RY(r.uniform(0, 6)), 0.9)
def back_cam(t, a, b, fov=50, h=3.2, z0=8.5):
    return cam((0.5, h, z0), (0, 1.5, -3.4), (0.4, h - 0.2, z0 - 0.8), (0, 1.5, -3.4), k_(t, a, b), fov=fov, t=t)

# ================= shots
SKIPM = ((MILO_X, MILO_Z), (0.85, 0.0))
def s01(t):   # FRAME 1: Milo's big face at the front table, the whole town behind; 0.3 s: the kid next to him finishes, BILL slaps his head
    o = []; pizzeria(o, t); hit = t > FIRST_HIT
    diners(o, t, 10, skip=SKIPM, fn=lambda k, x, z: dict(face=VSHOCK if hit else [HAPPY, GRIN, SIDEEYE][k % 3]))
    Hk = T(0.85, SY, 0.0)
    mini(o, 0.85, 0.0, 7, t, face=CRY if hit else STAR, y=SY, nod=0.25 if not hit else 0.0, arms=0.3 if hit else 0.0)
    plate(o, 0.85, 0.0, 'pizza', 1.0, 0.0)
    if t > FIRST_HIT - 0.2: slapbill(o, Hk @ T(0, 0.92 + 0.98 + 0.34, 0), t, FIRST_HIT - 0.15, 1.0)
    milo(o, MILO_X, MILO_Z, t, VSHOCK if hit else SMUG, dict(aR=-1.3, eR=0.6, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), yaw=0.3, nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    plate(o, MILO_X, MILO_Z, 'soup')
    coins(o, (0.85, 1.6, 0.3), t, FIRST_HIT, 12)
    return o, cam((-0.35, 2.1, 5.4), (-0.25, 1.75, -1.0), (-0.35, 2.05, 5.0), (-0.25, 1.75, -1.0), k_(t, -0.2, 1.8), fov=50, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .16 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...pays for everybody: the kid under the bill, coins pour out of his pockets, the crowd grins
    o = []; pizzeria(o, t); diners(o, t, 30, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN, arms=0.6 * (k % 2)))
    mini(o, 0.0, 0.0, 7, t, face=CRY, y=SY, arms=0.2); plate(o, 0.0, 0.0, 'pizza', 1.0, 0.0)
    slapbill(o, T(0, SY + 2.24, 0.0), t, W_PAYS - 1, 1.0)
    coins(o, (0.0, 1.4, 0.4), t, W_PAYS, 18); coins(o, (0.0, 1.4, 0.4), t, W_PAYS + .4, 12)
    return o, close((0.0, 0), 5.0, 4.4, k_(t, W_PAYS - .2, L2), t, h=1.85), ROOM, {}
def s03(t):   # every plate: plates fly in and stack in front of the kid
    o = []; pizzeria(o, t); diners(o, t, 40, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    mini(o, 0.0, 0.0, 7, t, face=VSHOCK, y=SY, arms=0.5); slapbill(o, T(0, SY + 2.24, 0.0), t, -9, 1.0)
    n = int(14 * k_(t, L2, W_EV2))
    for i in range(n): cyl(o, T(0.05 * math.sin(i), TY + 0.05 + 0.06 * i, 0.62) @ S(0.3, 0.02, 0.3), SNOW, 0.6)
    u = (t - L2) * 6 % 1; cyl(o, T(2.0 - 2.0 * u, TY + 2.0 - 1.0 * u, 0.62) @ S(0.3, 0.02, 0.3), SNOW, 0.6)
    return o, close((0.0, 0), 4.6, 4.0, k_(t, L2, W_EV2), t, h=1.9), ROOM, {}
def s04(t):   # every pizza: a tower of pizza boxes slams onto the table
    o = []; pizzeria(o, t); diners(o, t, 50, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    mini(o, 0.0, 0.0, 7, t, face=CRY, y=SY, arms=0.5); slapbill(o, T(0, SY + 2.24, 0.0), t, -9, 1.0)
    u = eout(k_(t, W_EV2 - .05, W_EV2 + .2)); pizza_tower(o, (0.0, TY + 4.0 * (1 - u), 0.7), 12, 0.42)
    return o, close((0.0, 0), 5.6, 5.0, k_(t, W_EV2, L3), t, h=2.0, shake=0.05 * pulse(t, W_EV2 + .2, .3)), ROOM, {}
def s05(t):   # Grandma has been eating the same soup...: close, Grandma lifts one spoon super slowly, cobwebs on her
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0); diners(o, t, 60, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    Hd, M, P = body(o, 'granny', 0.85, 0.0, t, NEUTRAL, dict(aR=-1.0 - 0.15 * k_(t, L3, W_SINCE), eR=1.3, sR=0.1), sit=True)
    plate(o, 0.85, 0.0, 'soup'); web(o, pt(Hd, (0.38, 0.25, 0.0)), 0.35); web(o, (0.85 + 0.45, TY + 0.4, 0.62), 0.3)
    return o, close((0.85, 0), 4.2, 3.6, k_(t, L3, W_SINCE), t, h=1.8), ROOM, {}
def s06(t):   # ...since nineteen eighty: wider, Grandma under dust + giant cobwebs, the soup green, her spoon frozen mid-air
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0); diners(o, t, 70, rows=ROWS[1:], fn=lambda k, x, z: dict(face=WINCE))
    Hd, M, P = body(o, 'granny', 0.85, 0.0, t, SAD, dict(aR=-1.15, eR=1.3, sR=0.1, nod=0.15), sit=True)
    plate(o, 0.85, 0.0, 'soup')
    for p in ((0.2, 2.4, 0.2), (1.6, 2.2, 0.3), (0.85, 3.0, -0.2)): web(o, p, 0.6)
    flies(o, (0.85, TY + 0.2, 0.62), t)
    return o, cam((1.2, 2.4, 6.2), (0.85, 1.9, 0), (1.1, 2.3, 5.6), (0.85, 1.9, 0), k_(t, W_SINCE, L4), fov=46, t=t), ROOM, {}
def s07(t):   # the baker chews one noodle...: close, one noodle hangs from his mouth to the plate
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0); diners(o, t, 80, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN))
    Hd, M, P = body(o, 'baker', 0.85, 0.0, t, NEUTRAL, dict(aL=-0.6, aR=-0.6, nod=0.05 * math.sin(t * 2)), sit=True)
    plate(o, 0.85, 0.0, 'pasta', 1.0, 0.6)
    m = pt(Hd, (0, -0.2, 0.36)); p = (0.85, TY + 0.1, 0.62)
    for i in range(10):
        u = i / 9; box(o, T(m[0] + (p[0] - m[0]) * u + 0.03 * math.sin(u * 9 + t * 3), m[1] + (p[1] - m[1]) * u, m[2] + (p[2] - m[2]) * u), 0.02, 0.06, 0.02, CHEESE, 0.02, 0.4)
    return o, close((0.85, 0), 4.2, 3.7, k_(t, L4, W_NOOD), t, h=1.85), ROOM, {}
def s08(t):   # ...a day: extreme close, the noodle slurps in one millimetre, a snail passes him
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0)
    Hd, M, P = body(o, 'baker', 0.85, 0.0, t, WINCE, dict(aL=-0.6, aR=-0.6), sit=True)
    plate(o, 0.85, 0.0, 'pasta', 1.0, 0.6)
    m = pt(Hd, (0, -0.2, 0.36)); p = (0.85, TY + 0.1, 0.62); sl = 0.04 * k_(t, W_NOOD, L5)
    for i in range(10):
        u = i / 9; box(o, T(m[0] + (p[0] - m[0]) * u, m[1] + (p[1] - m[1]) * u + sl, m[2] + (p[2] - m[2]) * u), 0.02, 0.06, 0.02, CHEESE, 0.02, 0.4)
    sx = 1.8 - 0.1 * (t - W_NOOD); sph(o, T(sx, TY + 0.12, 0.7) @ S(0.1, 0.1, 0.06), C('#C98B5A'), 0.5); sph(o, T(sx - 0.12, TY + 0.05, 0.7) @ S(0.12, 0.04, 0.05), C('#B9C88A'), 0.4)
    return o, close((0.85, 0.1), 3.0, 2.7, k_(t, W_NOOD, L5), t, h=1.7), ROOM, {}
def s09(t):   # the mailman eats one pea...: close, the mailman, one pea on a fork, staring at it
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0); diners(o, t, 90, rows=ROWS[1:], fn=lambda k, x, z: dict(face=HAPPY))
    Hd, M, P = body(o, 'mail', 0.85, 0.0, t, SIDEEYE, dict(aR=-1.6, eR=1.5, sR=-0.2), sit=True)
    plate(o, 0.85, 0.0, 'pea'); fp = pt(Hd, (0.15, -0.3, 0.55))
    box(o, T(*fp) @ RX(-0.4), 0.012, 0.2, 0.012, STEEL, 0.01, 0.9); sph(o, T(fp[0], fp[1] + 0.22, fp[2] - 0.08) @ S(0.045), C('#5FBF3A'), 0.5)
    return o, close((0.85, 0), 4.0, 3.5, k_(t, L5, W_PER), t, h=1.85), ROOM, {}
def s10(t):   # ...per year: the window behind him flips from snow to summer to snow, he still holds the pea
    o = []; pizzeria(o, t, sk=((0.85, 0.0),)); chair(o, 0.85, 0.0); diners(o, t, 100, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    Hd, M, P = body(o, 'mail', 0.85, 0.0, t, NEUTRAL, dict(aR=-1.6, eR=1.5, sR=-0.2, nod=0.1), sit=True)
    plate(o, 0.85, 0.0, 'pea'); fp = pt(Hd, (0.15, -0.3, 0.55))
    box(o, T(*fp) @ RX(-0.4), 0.012, 0.2, 0.012, STEEL, 0.01, 0.9); sph(o, T(fp[0], fp[1] + 0.22, fp[2] - 0.08) @ S(0.045), C('#5FBF3A'), 0.5)
    web(o, pt(Hd, (0.0, 0.5, 0.0)), 0.4)
    for i in range(3):
        a = t * 3 + i * 2.1; sph(o, T(0.85 + 1.6 * math.cos(a), 3.4, -1.0 + 0.6 * math.sin(a)) @ S(0.12), [C('#FFD23F'), C('#FF6FA8'), SNOW][i], 0.4, 1.5, shadow=False)
    return o, cam((1.2, 2.3, 5.4), (0.85, 1.9, 0), (1.1, 2.2, 4.8), (0.85, 1.9, 0), k_(t, W_PER, L6), fov=48, t=t), ROOM, {}
def s11(t):   # nobody ever finishes: wide, the whole Pizza Palace, full plates everywhere, nobody eats, all staring
    o = []; pizzeria(o, t); diners(o, t, 110, skip=((MILO_X, MILO_Z),), fn=lambda k, x, z: dict(face=VSHOCK if k % 2 else SIDEEYE))
    milo(o, MILO_X, MILO_Z, t, SMUG, nood=HAM); plate(o, MILO_X, MILO_Z, 'soup')
    return o, back_cam(t, L6, W_THE6, 52), ROOM, {}
def s12(t):   # the food is very old: close, a mouldy green pizza with flies and stink lines
    o = []; pizzeria(o, t); diners(o, t, 120, rows=ROWS[:1], fn=lambda k, x, z: dict(face=WINCE, food='pizza'))
    P = T(0.85, TY + 0.03, 0.62); cyl(o, P @ T(0, 0.1, 0) @ S(0.24, 0.015, 0.24), MOLD, 0.2)
    for i in range(5): sph(o, P @ T(0.13 * math.cos(i * 1.3), 0.12, 0.13 * math.sin(i * 1.3)) @ S(0.06, 0.02, 0.06), C('#4E8A2A'), 0.2)
    flies(o, (0.85, TY + 0.15, 0.62), t, 6, 0.3)
    for i in range(3):
        for j in range(5): box(o, T(0.65 + 0.2 * i + 0.05 * math.sin(j + t * 5), TY + 0.35 + 0.12 * j + 0.1 * ((t * 1.5) % 1), 0.62), 0.02, 0.06, 0.02, C('#9BD35A'), 0.02, 0.3, 0.4, shadow=False)
    return o, cam((1.1, 2.3, 3.4), (0.85, TY + 0.3, 0.5), (1.0, 2.1, 2.9), (0.85, TY + 0.3, 0.5), k_(t, W_THE6, L7), fov=46, t=t), ROOM, {}
def s13(t):   # but me? I'm a player: low angle, Milo leans back, arm behind his head
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); diners(o, t, 130, rows=ROWS[1:])
    Hd, M, _ = milo(o, MILO_X, MILO_Z, t, SMUG, dict(aL=-2.6, eL=2.0, sL=0.5, aR=-0.9, eR=1.2, lean=-0.12), yaw=-0.1, nood=HAM)
    plate(o, MILO_X, MILO_Z, 'soup')
    return o, cam((MILO_X + 0.4, 1.15, 3.8), (MILO_X, 1.75, 0), (MILO_X + 0.3, 1.2, 3.3), (MILO_X, 1.8, 0), k_(t, L7, W_ORDER), fov=50, t=t), ROOM, {}
def fork_in(o, Hd, M, P, t, dip=0.0):
    fp = (MILO_X + 0.25, TY + 0.25 - 0.12 * dip, 0.62)
    box(o, T(*fp) @ RX(0.3), 0.012, 0.22, 0.012, STEEL, 0.01, 0.9)
    for q in (-1, 0, 1): box(o, T(fp[0] + 0.025 * q, fp[1] - 0.24, fp[2] + 0.07), 0.006, 0.05, 0.006, STEEL, 0.005, 0.9)
def s14(t):   # I order soup...: Milo waves the bunny waiter over, a bowl lands in front of him
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); diners(o, t, 140, rows=ROWS[1:])
    milo(o, MILO_X, MILO_Z, t, GRIN, dict(aR=-2.4, eR=0.6, sR=0.4), nood=HAM)
    u = eout(k_(t, W_ORDER, W_ORDER + .35)); plate(o, MILO_X, MILO_Z + 1.2 * (1 - u), 'soup')
    bunny(o, T(MILO_X + 1.2, 0.0, 1.0) @ RY(-0.5) @ S(1.5), t, HAPPY, 1.0)
    return o, close((MILO_X + 0.3, 0.2), 4.4, 3.9, k_(t, W_ORDER, W_AND7), t, h=1.85), ROOM, {}
def s15(t):   # ...and eat it with a fork: overhead close, the fork goes in, the soup drips through, nothing gone
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); Hd, M, P = milo(o, MILO_X, MILO_Z, t, SMUG, dict(aR=-1.3, eR=1.2), nood=HAMFLAT)
    plate(o, MILO_X, MILO_Z, 'soup'); dip = abs(math.sin((t - W_AND7) * 5)); fork_in(o, Hd, M, P, t, dip)
    for i in range(3):
        u = ((t * 3 + i / 3) % 1); sph(o, T(MILO_X + 0.25, TY + 0.12 - 0.0 * u + 0.15 * (1 - u), 0.69) @ S(0.02, 0.035, 0.02), SOUP, 0.8)
    return o, cam((MILO_X + 0.4, 2.6, 2.4), (MILO_X + 0.1, TY + 0.6, 0.3), (MILO_X + 0.35, 2.5, 2.0), (MILO_X + 0.1, TY + 0.6, 0.3), k_(t, W_AND7, N1), fov=50, t=t), ROOM, {}
def s16(t):   # Noodle: "Bro. Your stomach..."
    o = []; pizzeria(o, t, tables=False); return ncu(o, t, N1, W_STOM, ROOM, flat=True)
def s17(t):   # ...is talking: Milo's belly growls, yellow rings pulse out of it, he winces
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); diners(o, t, 150, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    Hd, M, P = milo(o, MILO_X, MILO_Z, t, WINCE, dict(aL=-0.5, aR=-0.5, sL=-0.1, sR=-0.1, tilt=0.06 * math.sin(t * 18)), nood=HAMFLAT)
    plate(o, MILO_X, MILO_Z, 'soup'); wave_rings(o, (MILO_X, 1.15, 0.45), t, W_STOM)
    return o, close((MILO_X, 0), 4.0, 3.5, k_(t, W_STOM, L9), t, h=1.75, shake=0.02 * abs(math.sin(t * 20))), ROOM, {}
def s18(t):   # then Mayor Hush walked in: low angle, the doors swing open, the mayor strides in
    o = []; pizzeria(o, t); diners(o, t, 160, rows=ROWS[2:], fn=lambda k, x, z: dict(face=VSHOCK, yaw=math.pi))
    z = 0.0 + 1.2 * k_(t, L9, L10 + .3); mayor(o, 0.0, z, t, SMUG, walk(t, 6, 0.3), sit=False, yaw=0.0)
    return o, cam((0.3, 0.7, z + 4.6), (0.0, 2.6, z), (0.2, 0.8, z + 4.2), (0.0, 2.7, z), k_(t, L9, L10), fov=52, t=t), ROOM, {'flash': .06 * pulse(t, L9, .1)}
def s19(t):   # he orders everything: the mayor at the front table, a giant menu, he points at everything
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 170, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    Hd, M, P = mayor(o, MAY_X, 0.0, t, GRIN, dict(aR=-1.6 - 0.5 * abs(math.sin(t * 7)), eR=0.4, sR=0.2, aL=-1.3, eL=1.3))
    box(o, M @ T(-0.45, 2.1, 0.7) @ RX(-0.2), 0.45, 0.65, 0.02, RED, 0.02, 0.3)
    for i in range(6): box(o, M @ T(-0.45, 2.55 - 0.17 * i, 0.73) @ RX(-0.2), 0.32, 0.025, 0.004, CREAM, 0.003, 0.2, shadow=False)
    return o, close((MAY_X, 0), 5.0, 4.4, k_(t, L10, W_AND10), t, h=2.3), ROOM, {}
def s20(t):   # ...and never finishes: one bite from each plate, then he shoves it away, plates pile up beside him
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 180, rows=ROWS[1:], fn=lambda k, x, z: dict(face=WINCE))
    Hd, M, P = mayor(o, MAY_X, 0.0, t, SMUG if (t * 3) % 2 < 1 else GRIN, dict(aR=-0.9, eR=1.0, aL=-0.9, eL=1.0))
    n = 3 + int(10 * k_(t, W_AND10, W_GOLD))
    for i in range(n): cyl(o, T(MAY_X + 1.0 + 0.02 * math.sin(i), TY + 0.05 + 0.07 * i, 0.6) @ S(0.3, 0.025, 0.3), SNOW, 0.6); cyl(o, T(MAY_X + 1.0, TY + 0.09 + 0.07 * i, 0.6) @ S(0.22, 0.012, 0.22), CHEESE, 0.4)
    u = (t * 2.5) % 1; plate(o, MAY_X - 0.4 + 1.2 * u, 0.0, FOODS[int(t * 2.5) % 4], 1.0, 0.85)
    return o, close((MAY_X + 0.4, 0), 5.2, 4.6, k_(t, W_AND10, W_GOLD), t, h=2.1), ROOM, {}
def s21(t):   # gold lobster: the bunny waiter slides a shining golden lobster onto the table
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 190, rows=ROWS[1:], fn=lambda k, x, z: dict(face=STAR))
    mayor(o, MAY_X, 0.0, t, STAR, dict(aL=-1.4, aR=-1.4, eL=1.0, eR=1.0))
    u = eout(k_(t, W_GOLD - .1, W_GOLD + .2)); lobster(o, T(MAY_X - 1.5 * (1 - u), TY + 0.06, 0.7), 1.0); rayburst(o, (MAY_X, TY + 0.4, 0.9), t, W_GOLD + .15, YEL, 0.9, 0.3)
    bunny(o, T(MAY_X - 1.4, 0.0, 1.3) @ RY(0.4) @ S(1.5), t, GRIN, 1.0)
    return o, cam((MAY_X - 0.1, 2.0, 4.0), (MAY_X, 1.6, 0.4), (MAY_X - 0.1, 1.9, 3.5), (MAY_X, 1.6, 0.4), k_(t, W_GOLD, W_CAKE), fov=48, t=t), ROOM, {}
def s22(t):   # a cake as big as a car: a giant cake on wheels rolls in and crushes the table
    o = []; pizzeria(o, t); diners(o, t, 200, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    x = 6.0 - 5.0 * eout(k_(t, W_CAKE - .1, W_CAKE + .5)); bigcake(o, T(x, 0.0, 1.6), 0.9)
    mayor(o, MAY_X - 2.4, 0.6, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), sit=False)
    return o, cam((0.0, 2.4, 9.5), (0.2, 2.0, 0.5), (0.0, 2.3, 8.8), (0.2, 2.0, 0.5), k_(t, W_CAKE, W_TEN), fov=52, t=t, shake=0.04 * abs(math.sin(t * 12)) * (t < W_CAKE + .6)), ROOM, {}
def s23(t):   # ten pizzas: a pizza tower lands in front of the mayor, one by one
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 210, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    mayor(o, MAY_X, 0.0, t, GRIN, dict(aR=-2.6, sR=0.3))
    n = 1 + int(9 * k_(t, W_TEN - .05, L12 - .05)); pizza_tower(o, (MAY_X - 0.6, TY, 0.75), n, 0.5)
    return o, close((MAY_X - 0.3, 0), 5.4, 4.8, k_(t, W_TEN, L12), t, h=2.3), ROOM, {}
def s24(t):   # his bill grew longer: the bill unrolls off the table, across the floor, out of the door
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 220, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK, yaw=0.0))
    mayor(o, MAY_X, 0.0, t, SMUG, dict(aL=-1.3, eL=1.4, aR=-1.3, eR=1.4, sL=-0.2, sR=-0.2))
    L = 1.0 + 12.0 * k_(t, L12, W_THAN + .1)
    bill(o, T(MAY_X - 0.7, TY + 0.02, 1.2) @ RY(math.pi), min(L, 0.6), 0.4, False)
    bill(o, T(MAY_X - 0.7, 0.03, 1.8) @ RY(math.pi * 0.0) @ RY(math.pi), L, 0.4, True)
    return o, cam((MAY_X + 2.2, 3.6, 7.5), (MAY_X - 0.8, 0.8, 2.0), (MAY_X + 2.0, 3.4, 6.8), (MAY_X - 0.8, 0.8, 3.0), k_(t, L12, W_THAN), fov=52, t=t), ROOM, {}
def s25(t):   # ...than the whole street: outside, the bill runs down the snowy main street past every house to the clock tower
    o = []; bright_town(o, depth=4, near=1); L = 10 + 26 * k_(t, W_THAN - .2, L13)
    bill(o, T(0.0, 0.1, 6.0), L, 0.6, True)
    for k in range(5): mini(o, -2.6 + 5.2 * (k % 2), 4.0 - 6 * k, 400 + k, t, face=VSHOCK, yaw=(1 if k % 2 == 0 else -1) * 0.8)
    return o, cam((0.6, 6.5, 10.0), (0, 0.5, -6.0), (0.5, 7.5, 9.0), (0, 0.5, -10.0), k_(t, W_THAN - .1, L13), fov=50, t=t), DAY, {}
def s26(t):   # so the town ordered more too: everybody waves menus at the bunny waiter, plates rain onto the tables
    o = []; pizzeria(o, t); diners(o, t, 230, fn=lambda k, x, z: dict(face=GRIN if k % 2 else YELL, arms=0.7 + 0.3 * math.sin(t * 9 + k)))
    for i in range(10):
        u = ((t * 1.5 + i / 10) % 1); x = COLS[i]; cyl(o, T(x, TY + 3.0 * (1 - u) + 0.1, ROWS[i % 3] + 0.62) @ S(0.3, 0.02, 0.3), SNOW, 0.6)
        pizza_disk(o, T(x, TY + 3.0 * (1 - u) + 0.15, ROWS[i % 3] + 0.62), 0.24)
    bunny(o, T(0.0, 0.0, 1.8) @ S(1.6), t, VSHOCK, 1.0, tray=True)
    return o, back_cam(t, L13, W_DAN, 52), ROOM, {}
def s27(t):   # ...and Dan dribbled a giant meatball down the table: Dan on the table, the meatball bounces, plates jump
    o = []; pizzeria(o, t, sk=((0.0, 0.0),)); per = 0.45; x = -3.5 + 4.0 * k_(t, W_DAN - .1, HU)
    diners(o, t, 240, rows=ROWS[:2], skip=((-0.85, 0.0), (0.85, 0.0)), fn=lambda k, x_, z: dict(face=VSHOCK, nod=-0.2))
    body(o, 'dan', x, 0.75, t, GRIN, {**walk(t, 6, 0.3), 'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per)}, y=TY + 0.03)
    meatball(o, (x + 0.75, TY + drib(t, per, 0.38, 0.7), 1.1), 0.38)
    return o, cam((x * 0.5 + 0.3, 2.7, 6.2), (x, 2.2, 0.6), (x * 0.5 + 0.3, 2.6, 5.6), (x, 2.2, 0.6), k_(t, W_DAN, HU), fov=52, t=t), ROOM, {}
def huss_room(o, t, per=0.45):
    pizzeria(o, t)
    diners(o, t, 250, fn=lambda k, x, z: dict(face=GRIN if k % 2 else STAR, y=SY + 0.3 * abs(math.sin(t * math.pi / per + k)), arms=0.5, gone=(k % 4 == 0)))
    for k, z in enumerate(ROWS):
        for i, x in enumerate(COLS):
            if (k * 10 + i) % 3 == 0: meatball(o, (x + 0.3, TY + drib(t + 0.05 * i, per, 0.28, 0.6), z + 0.7), 0.24)
def s28(t):   # HUSS 1: Dan on the table, low angle, dribbling the meatball on the beat
    o = []; per = 0.45; huss_room(o, t, per)
    body(o, 'dan', 0, 0.75, t, GRIN if (t / per) % 2 < 1 else WINCE, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.06 * abs(math.sin(t * math.pi / per)), 'lean': 0.12}, y=TY + 0.03)
    meatball(o, (0.8, TY + drib(t, per, 0.38, 0.7), 1.15), 0.38)
    return o, cam((-0.6, 1.4, 6.0), (0.1, 3.0, 0.8), (0.5, 1.5, 5.5), (0.1, 3.1, 0.8), k_(t, HU, HU2), fov=52, t=t), ROOM, {'flash': 0.1 * pulse(t % .9, 0, .1)}
def s29(t):   # HUSS 2: overhead, the whole Pizza Palace dribbles meatballs
    o = []; huss_room(o, t)
    body(o, 'dan', 0, 0.75, t, GRIN, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / 0.45)}, y=TY + 0.03); meatball(o, (0.8, TY + drib(t, .45, 0.38, 0.7), 1.15), 0.38)
    return o, cam((2.5, 10.0, 8.0), (0, 1.0, -3.5), (2.2, 9.4, 7.0), (0, 1.0, -3.5), k_(t, HU2, HU3), fov=54, t=t), ROOM, {}
def s30(t):   # HUSS 3: Milo dribbles a meatball too, smooth, Noodle bounces on his shoulder
    o = []; huss_room(o, t); per = 0.45
    milo(o, 0, 1.6, t, STAR, {'aR': -0.6 - 0.5 * math.sin(t * 2 * math.pi / per), 'bounce': 0.05 * abs(math.sin(t * math.pi / per))}, sit=False, nood=HAMSHOUT, narms=1.0)
    meatball(o, (0.8, drib(t, per, 0.3, 0.8), 2.1), 0.3)
    return o, close((0, 1.6), 5.4, 4.8, k_(t, HU3, L14), t, h=2.1), ROOM, {}
def s31(t):   # the food piled up to the roof: wide, mountains of food up to the ceiling lamps, heads poke out
    o = []; pizzeria(o, t, tables=False); h = 1.0 + 5.0 * k_(t, L14 - .1, L15)
    food_pile(o, h, t, 3)
    for i, (x, z) in enumerate(((-3.0, 0.5), (-1.0, -1.0), (1.5, 0.0), (3.2, -2.0), (0.0, -3.5), (-3.8, -4.0))):
        mini(o, x, z, 260 + i, t, face=VSHOCK, y=h * 0.75 - 1.9, arms=1.0)
    return o, cam((0.5, 3.0, 9.5), (0, 3.2, -3.0), (0.4, 3.4, 8.7), (0, 3.8, -3.0), k_(t, L14, L15), fov=54, t=t), ROOM, {}
def s32(t):   # then the mayor ordered a pizza so big: on top of the food mountain, the mayor yells at the bunny, arms wide
    o = []; pizzeria(o, t, tables=False); food_pile(o, 3.0, t, 3)
    Hd, M, P = mayor(o, 0.0, 0.5, t, YELL, dict(aL=-2.3, aR=-2.3, sL=0.9, sR=0.9), sit=False, y=2.4)
    bunny(o, T(1.6, 2.5, 1.3) @ RY(-0.5) @ S(1.5), t, VSHOCK, 1.0)
    return o, cam((0.3, 3.4, 6.8), (0.0, 4.6, 0.5), (0.3, 3.3, 6.2), (0.0, 4.7, 0.5), k_(t, L15, W_PIZZA15), fov=52, t=t, shake=0.03 * pulse(t, L15 + .4, .3)), ROOM, {}
def s33(t):   # ...pizza: outside, a pizza bigger than the town comes down out of the sky
    o = []; bright_town(o, depth=4, near=1); y = 30 - 22 * eout(k_(t, W_PIZZA15 - .1, W_COV + .1))
    pizza_disk(o, T(0, y, -8.0) @ RX(0.15), 22.0)
    for k in range(6): mini(o, -2.0 + 0.8 * k, 3.0 - 0.6 * (k % 2), 410 + k, t, face=VSHOCK, nod=-0.5, arms=1.0)
    return o, cam((0.3, 1.6, 9.5), (0, 6.0, -6.0), (0.3, 1.5, 9.0), (0, 7.0, -6.0), k_(t, W_PIZZA15, W_COV), fov=58, t=t), DAY, {}
def s34(t):   # ...covered the whole town like a blanket: overhead, the pizza lies over every house, only the clock tower pokes out
    o = []; bright_town(o, depth=4, near=1); s = 1 - 0.04 * k_(t, W_COV, HEL)
    M = T(0, 4.6, -9.0); pizza_disk(o, M, 15.5)
    for i in range(14):
        a = i * 0.45; r = 15.3; d = 0.6 + 0.8 * ((i * 7) % 5) / 5 * k_(t, W_COV, HEL)
        box(o, T(r * math.cos(a), 4.6 - d / 2, -9.0 + r * math.sin(a)), 0.25, d / 2, 0.25, CHEESE, 0.2, 0.4)
    return o, cam((0, 30.0 * s, 16.0 * s), (0, 3.0, -9.0), (0, 27.0 * s, 13.0 * s), (0, 3.0, -9.0), k_(t, W_COV, HEL), fov=56, t=t), DAY, {}
def s35(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle
    o = []; pizzeria(o, t, tables=False); noodle(o, T(0, 1.8, 0), {'face': HAMSHOUT if talking(t, HEL, HEL + 2.2, 2.0) else HAMFLAT, 'arms': 0.0}, t=t)
    return o, cam((0, 2.2, 1.95), (0, 2.12, 0), (0, 2.15, 1.45), (0, 2.1, 0), k_(t, HEL, N2), fov=44, t=t, sway=0), ROOM, HELLY
def s36(t):   # Noodle: "Bro. I'm shedding." (a hair floats off his head)
    o = []; pizzeria(o, t, tables=False); r = ncu(o, t, N2, X('shedding.', N2) + .4, ROOM, flat=True, arms=0.6)
    u = k_(t, X('shedding.', N2), L17); box(o, T(0.1 + 0.15 * math.sin(t * 4), 2.6 + 0.3 * u, 0.3) @ RZ(0.6 + t), 0.004, 0.08, 0.004, C('#C77A3A'), 0.003, 0.3, shadow=False)
    return r
def s37(t):   # Noodle dropped one hair on the pizza: close on the mayor's slice, a single hair floats down onto the cheese
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); mayor(o, MAY_X, 0.0, t, SMUG, dict(aL=-0.9, aR=-0.9, eL=1.0, eR=1.0))
    pizza_disk(o, T(MAY_X - 0.2, TY + 0.03, 0.7), 0.42)
    u = k_(t, L17, W_I17 - .1); hp = (MAY_X - 0.2 + 0.2 * math.sin(t * 5) * (1 - u), TY + 0.16 + 1.2 * (1 - u), 0.7)
    box(o, T(*hp) @ RZ(0.8 + 1.4 * (1 - u) * math.sin(t * 3)), 0.006, 0.11, 0.006, C('#C77A3A'), 0.004, 0.3, shadow=False)
    nood(o, T(MAY_X - 1.0, TY + 0.6 + 0.6 * (1 - u), 0.9) @ RY(0.4) @ S(0.7), t, SMUG, 0.6)
    return o, cam((MAY_X - 0.4, 2.1, 2.9), (MAY_X - 0.3, TY + 0.35, 0.6), (MAY_X - 0.35, 2.0, 2.5), (MAY_X - 0.3, TY + 0.3, 0.6), k_(t, L17, W_I17), fov=46, t=t), ROOM, {}
def s38(t):   # I leaned over, smooth: Milo leans towards the mayor, shades down, SMUG
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 270, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    lean = 0.35 * k_(t, W_I17, W_I17 + .5)
    milo(o, MILO_X + 0.2, MILO_Z, t, SMUG, dict(roll=-lean, aR=-1.0, eR=1.2, aL=-0.4), nood=SMUG if False else HAM, yaw=0.5)
    mayor(o, MAY_X + 0.3, 0.0, t, GRIN, dict(aL=-0.9, aR=-0.9, eL=1.0, eR=1.0), yaw=-0.2); pizza_disk(o, T(MAY_X, TY + 0.03, 0.7), 0.42)
    return o, cam((0.1, 2.0, 6.8), (0.0, 1.9, 0.0), (0.1, 2.0, 6.2), (0.0, 1.9, 0.0), k_(t, W_I17, L18), fov=46, t=t), ROOM, {}
def s39(t):   # Mayor...: close two-shot, Milo whispers into the mayor's ear
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),))
    milo(o, MILO_X + 0.6, MILO_Z + 0.1, t, SMUG if not talking(t, L18, W_THERES, 4) else GRIN, dict(roll=-0.3, aR=-1.8, eR=1.5, sR=0.2), nood=HAM, yaw=0.7)
    mayor(o, MAY_X + 0.3, 0.0, t, SIDEEYE, dict(aL=-0.9, aR=-0.9, eL=1.0, eR=1.0), yaw=-0.25)
    return o, close((0.6, 0.0), 4.4, 3.8, k_(t, L18, W_THERES), t, h=2.15, yaw=0.15), ROOM, {}
def s40(t):   # there's a hair on your pizza: extreme close, the hair on the cheese, zoom, the mayor's eyes pop
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); Hd, M, P = mayor(o, MAY_X, 0.0, t, VSHOCK, dict(aL=-1.6, aR=-1.6, eL=0.4, eR=0.4))
    pizza_disk(o, T(MAY_X - 0.2, TY + 0.03, 0.7), 0.42); box(o, T(MAY_X - 0.2, TY + 0.16, 0.7) @ RZ(0.8) @ RX(math.pi / 2), 0.006, 0.11, 0.006, C('#C77A3A'), 0.004, 0.3, shadow=False)
    hp = X('hair', W_THERES); rayburst(o, (MAY_X - 0.2, TY + 0.25, 0.75), t, hp, RED, 0.4, 0.3)
    k = k_(t, W_THERES, L19)
    return o, cam((MAY_X - 0.2, 1.9 + 0.7 * k, 1.9 + 1.5 * k), (MAY_X - 0.2, TY + 0.2 + 1.2 * k, 0.7 - 0.5 * k), None, None, 0, fov=46, t=t), ROOM, {}
def s41(t):   # he screamed, take it away!: low angle, the mayor stands up and screams, shake
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 280, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    Hd, M, P = mayor(o, MAY_X, -0.1, t, YELL, dict(aL=-2.4, aR=-0.8, eR=1.2, sL=0.4), sit=False)
    pizza_disk(o, T(MAY_X - 0.2, TY + 0.03, 0.7), 0.42)
    return o, cam((MAY_X - 0.4, 0.9, 4.6), (MAY_X, 2.9, 0), (MAY_X - 0.3, 1.0, 4.0), (MAY_X, 3.0, 0), k_(t, L19, L20), fov=52, t=t, shake=0.07 * pulse(t, W_TAKE, .5)), ROOM, {'flash': .08 * pulse(t, W_TAKE, .1)}
def s42(t):   # the waiter took his plate: the bunny waiter zooms past and snatches the plate
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 290, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    mayor(o, MAY_X, -0.1, t, YELL, dict(aL=-1.6, aR=-1.6), sit=False)
    u = eout(k_(t, X('took', L20) - .1, X('took', L20) + .3)); bx = MAY_X - 0.2 + 3.5 * u
    bunny(o, T(bx - 0.2, 0.0, 1.3) @ RY(1.2) @ S(1.5), t, GRIN, 1.0)
    pizza_disk(o, T(bx, TY + 0.03 + 0.8 * u, 0.7 + 0.4 * u), 0.42)
    return o, cam((MAY_X + 0.2, 2.2, 5.4), (MAY_X + 0.4, 1.7, 0.6), (MAY_X + 0.6, 2.2, 5.0), (MAY_X + 1.0, 1.7, 0.6), k_(t, L20, W_EMPTY), fov=50, t=t), ROOM, {}
def s43(t):   # empty plate. He finished first!: the empty spot glows gold, the whole Pizza Palace gasps and points
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); fin = t > W_FIRST - .1
    diners(o, t, 300, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK if not fin else STAR, arms=0.8 if fin else 0.0))
    mayor(o, MAY_X, -0.1, t, VSHOCK, dict(aL=-1.2, aR=-1.2), sit=False)
    cyl(o, T(MAY_X - 0.2, TY + 0.05, 0.7) @ S(0.3, 0.02, 0.3), SNOW, 0.6, 0.6 + 1.2 * pulse(t, W_FIRST, .5))
    rayburst(o, (MAY_X - 0.2, TY + 0.6, 0.8), t, W_FIRST - .05, GOLD, 1.6, 0.4)
    return o, cam((MAY_X - 0.6, 3.2, 6.0), (MAY_X - 0.1, 1.5, -0.5), (MAY_X - 0.5, 3.0, 5.2), (MAY_X - 0.1, 1.5, -0.5), k_(t, W_EMPTY, L21), fov=52, t=t), ROOM, {'flash': .12 * pulse(t, W_FIRST, .12)}
def s44(t):   # the bill flew onto the mayor: the giant bill comes flying from the street and wraps around him
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 310, rows=ROWS[1:], fn=lambda k, x, z: dict(face=STAR, arms=0.6))
    Hd, M, P = mayor(o, MAY_X, -0.1, t, VSHOCK, dict(aL=-2.4, aR=-2.4, sL=0.3, sR=0.3), sit=False)
    u = eout(k_(t, L21, X('onto', L21) + .2))
    if u < 1: bill(o, T(MAY_X - 6 + 6 * u, 2.5, 1.0 + 4 * (1 - u)) @ RY(math.pi / 2) @ RX(0.2 * math.sin(t * 9)), 2.5, 0.5, True)
    else:
        for k in range(4): cyl(o, T(MAY_X, 1.0 + 0.55 * k, -0.1) @ S(0.75, 0.24, 0.6), PAPER, 0.2)
        slapbill(o, Hd, t, -9, 1.3)
    coins(o, (MAY_X, 2.5, 0.4), t, X('mayor.', L21), 16)
    return o, close((MAY_X, -0.1), 6.2, 5.6, k_(t, L21, W_EV21), t, h=2.5, shake=0.06 * pulse(t, X('onto', L21) + .2, .3)), ROOM, {'flash': .1 * pulse(t, X('onto', L21) + .2, .1)}
def s45(t):   # every lobster, every cake, every pizza: lobsters, cakes and pizzas pile onto the mayor's bill mountain
    o = []; pizzeria(o, t, sk=SKIPM + ((1.75, 0.0),)); diners(o, t, 320, rows=ROWS[1:], fn=lambda k, x, z: dict(face=GRIN, arms=1.0))
    Hd, M, P = mayor(o, MAY_X, -0.1, t, CRY, dict(aL=-0.4, aR=-0.4), sit=False)
    for k in range(4): cyl(o, T(MAY_X, 1.0 + 0.55 * k, -0.1) @ S(0.75, 0.24, 0.6), PAPER, 0.2)
    slapbill(o, Hd, t, -9, 1.3)
    for j, w in enumerate(('lobster,', 'cake,', 'pizza.')):
        tw = X(w, W_EV21); u = eout(k_(t, tw - .15, tw + .1)); p = (MAY_X + (-1.0 + j) * 0.9, 3.9 + 3.0 * (1 - u) + 0.3 * j, 0.5)
        if t > tw - .15:
            if j == 0: lobster(o, T(*p) @ RY(0.5), 1.0)
            elif j == 1: cyl(o, T(*p) @ S(0.5, 0.35, 0.5), PINK, 0.4)
            else: pizza_disk(o, T(*p) @ RX(0.4), 0.55)
    return o, cam((MAY_X, 2.6, 7.6), (MAY_X, 3.0, 0.0), (MAY_X, 2.7, 7.0), (MAY_X, 3.2, 0.0), k_(t, W_EV21, L22), fov=52, t=t), ROOM, {}
def mhouse(o, x, z, k=0.0):
    M = T(x, 0, z); box(o, M @ T(0, 2.2, 0), 2.6, 2.2, 1.8, C('#F2E3C6'), 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 1.4, 4.9, 0) @ RZ(-q * 0.6), 1.7, 0.12, 2.0, C('#7A1FD1'), 0.08, 0.3); box(o, M @ T(q * 1.4, 5.02, 0) @ RZ(-q * 0.6), 1.55, 0.06, 1.9, SNOW, 0.05, 0.2)
    for q in (-1, 1):
        for y in (1.4, 3.2): box(o, M @ T(q * 1.4, y, 1.82), 0.42, 0.5, 0.04, C('#8FD0FF'), 0.03, 0.8, 0.3)
    box(o, M @ T(0, 1.05, 1.82), 0.55, 1.05, 0.05, C('#8B4A2B'), 0.04, 0.4)
    for q in (-1, 1): cyl(o, M @ T(q * 0.8, 0.4, 2.0) @ S(0.5, 0.4, 0.5), GOLD, 0.95, 0.15)
def s46(t):   # he paid with his house: outside, the bunny hammers a gold coin sign on the mayor's mansion, the mayor hands over the key
    o = []; bright_town(o, depth=3, near=1); mhouse(o, 0, -3.5)
    Hd, M, P = mayor(o, -1.4, 1.2, t, CRY, dict(aR=-1.5, eR=0.4, sR=0.1), sit=False, yaw=0.4)
    hp = pt(M, (0.9, 2.2, 0.9)); box(o, T(*hp) @ RZ(t * 4), 0.08, 0.22, 0.02, GOLD, 0.03, 0.95, 0.4)
    bunny(o, T(1.4, 0.0, 1.4) @ RY(-0.5) @ S(1.6), t, STAR, 1.0)
    box(o, T(2.4, 1.6, 0.6), 0.6, 0.5, 0.05, RED, 0.03, 0.4); cyl(o, T(2.4, 1.6, 0.66) @ RX(math.pi / 2) @ S(0.28, 0.02, 0.28), GOLD, 0.95, 0.3); box(o, T(2.4, 0.6, 0.6), 0.04, 0.6, 0.04, WOOD, 0.03, 0.3)
    return o, cam((0.2, 2.4, 9.0), (0, 2.4, -1.0), (0.2, 2.3, 8.2), (0, 2.4, -1.0), k_(t, L22, W_GOLDEN), fov=52, t=t), DAY, {}
def s47(t):   # ...and his golden hat: close, the bunny lifts the gold hat off, the mayor's bald head shines
    o = []; bright_town(o, depth=3, near=1); u = k_(t, W_GOLDEN - .05, W_GOLDEN + .35)
    Hd, M, P = mayor(o, 0, 0, t, CRY, dict(aL=-0.4, aR=-0.4), sit=False, gold=False)
    H = Hd @ T(0, 1.2 * u, 0.0)
    cyl(o, H @ T(0, 0.76, 0) @ S(0.39, 0.38, 0.39), GOLD, 0.95, 0.15); cyl(o, H @ T(0, 0.4, 0) @ S(0.58, 0.04, 0.58), GOLD, 0.95, 0.15)
    bunny(o, T(0.0, 3.0 + 1.0 * u, -0.3) @ S(1.1), t, GRIN, 1.0)
    rayburst(o, pt(Hd, (0, 0.5, 0.2)), t, W_GOLDEN + .3, YEL, 0.8, 0.3)
    return o, close((0, 0), 5.6, 5.0, k_(t, W_GOLDEN, L23), t, h=2.9), DAY, {}
def s48(t):   # the bunny waiter saw it: the bunny opens the mayor's wallet, a moth flies out, nothing inside
    o = []; pizzeria(o, t); diners(o, t, 330, rows=ROWS[1:], fn=lambda k, x, z: dict(face=SIDEEYE))
    B = T(0.0, TY + 0.03, 0.8); bunny(o, B @ S(1.3), t, VSHOCK, 1.0)
    W_ = T(0.6, TY + 1.0, 1.0) @ RZ(0.2); box(o, W_, 0.3, 0.2, 0.04, C('#5A3220'), 0.04, 0.4); box(o, W_ @ T(0, 0.22, -0.06) @ RX(-0.8), 0.3, 0.2, 0.03, C('#6B4226'), 0.04, 0.4)
    u = (t - L23) * 0.8; sph(o, T(0.6 + 0.4 * u, TY + 1.4 + 0.6 * u + 0.1 * math.sin(t * 20), 1.0) @ S(0.08, 0.05, 0.05), C('#D8CFB8'), 0.3)
    for q in (-1, 1): box(o, T(0.6 + 0.4 * u + q * 0.08, TY + 1.42 + 0.6 * u, 1.0) @ RZ(q * (0.3 + 0.8 * abs(math.sin(t * 30)))), 0.08, 0.01, 0.06, C('#EDE5D0'), 0.01, 0.3, shadow=False)
    return o, cam((0.4, 2.6, 4.6), (0.3, 2.0, 0.8), (0.35, 2.5, 4.1), (0.3, 2.0, 0.8), k_(t, L23, W_CALLED), fov=48, t=t), ROOM, {}
def s49(t):   # ...and called everybody: the bunny on the table cups his paws
    o = []; pizzeria(o, t); diners(o, t, 340, rows=ROWS[1:], fn=lambda k, x, z: dict(face=HAPPY))
    bunny(o, T(0.0, TY + 0.03, 0.8) @ S(1.5), t, YELL, 1.0)
    return o, cam((0.1, 2.4, 4.6), (0.0, 2.1, 0.8), (0.05, 2.4, 4.0), (0.0, 2.1, 0.8), k_(t, W_CALLED, PAT), fov=48, t=t), ROOM, {}
def s50(t):   # PATRYK!: the bunny screams, the whole Pizza Palace jumps
    o = []; pizzeria(o, t); diners(o, t, 350, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK, y=SY + 0.25 * abs(math.sin(t * 9 + k))))
    bunny(o, T(0.0, TY + 0.03, 1.0) @ S(1.7 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT); rayburst(o, (0.0, TY + 1.3, 1.0), t, PAT, YEL, 2.2, .5)
    return o, cam((0.0, 2.3, 5.2), (0.0, 2.2, 0.8), (0.0, 2.3, 4.2), (0.0, 2.2, 0.8), k_(t, PAT, PAT + .8), fov=48, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=True):
    pizzeria(o, t, sk=((MILO_X, MILO_Z),))
    diners(o, t, 360, skip=((MILO_X, MILO_Z), (0.85, 0.0)), fn=lambda k, x, z: dict(face=GRIN if k % 2 else STAR, arms=1., y=SY + .25 * abs(math.sin(t * 9 + k))))
    milo(o, MILO_X, MILO_Z, t, STAR, dict(aL=-2.6, aR=-2.6, sL=0.3, sR=0.3), nood=STAR, narms=1.0); plate(o, MILO_X, MILO_Z, 'soup')
    if pot: potato(o, T(0.85, 0, 1.6) @ S(0.8), t, 1.)
def s51(t):   # free food for the whole town: everybody digs in, pizzas fly, STAR faces
    o = []; pizzeria(o, t); diners(o, t, 370, fn=lambda k, x, z: dict(face=STAR if k % 2 else GRIN, arms=0.6 + 0.4 * math.sin(t * 8 + k), k=1 - 0.7 * k_(t, L24, W_POT)))
    for i in range(8):
        u = ((t * 1.2 + i / 8) % 1); pizza_disk(o, T(-4 + i * 1.15, 1.5 + 3.5 * math.sin(math.pi * u), -2 + 4 * u) @ RX(u * 6), 0.4)
    return o, back_cam(t, L24, W_POT, 52), ROOM, {}
def s52(t):   # ...and the potato sang: Papa Frita pops up out of the pizza oven
    o = []; pizzeria(o, t, tables=False); up = back(k_(t, W_POT - .15, W_POT + .25)); potato(o, T(0, -2.6 * (1 - up) + 0.3, -8.4) @ S(0.9), t, .5)
    for i, x in enumerate((-3.0, -1.6, 1.6, 3.0)): mini(o, x, -6.5, 380 + i, t, face=STAR, arms=1.0, yaw=0.0)
    return o, cam((0.2, 2.6, -2.0), (0, 2.4, -8.4), (0.2, 2.6, -2.8), (0, 2.5, -8.4), k_(t, W_POT - .1, PAPA), fov=50, t=t), ROOM, {}
def s53(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, back_cam(t, PAPA, PAPA + 1.5, 52, h=2.6, z0=7.0), ROOM, {}
def s54(t):
    o = []; party(o, t); confetti(o, (0, 4.5, 0), t - PAPA, n=90, seed=6, spread=7)
    return o, cam((0, 9.5, 8.0), (0, 1.2, -3.5), (0, 8.2, 7.0), (0, 1.4, -3.5), k_(t, PAPA + 1.5, N3), fov=52, t=t), ROOM, {}
def s55(t):   # Noodle: "Bro. I ate your soup." (round cheeks, soup on his face, empty bowl)
    o = []; pizzeria(o, t, tables=False); r = ncu(o, t, N3, W_SOUP3 + .4, ROOM, face0=GRIN, cheeks=1.0, soup=True)
    cyl(o, T(0.0, 1.25, 0.6) @ S(0.3, 0.12, 0.3), C('#FFFFFF'), 0.6)
    return r
def s56(t):   # empty bowl: close, Milo stares into the empty bowl, the motif ding, gasp
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); diners(o, t, 390, rows=ROWS[1:], fn=lambda k, x, z: dict(face=VSHOCK))
    milo(o, MILO_X, MILO_Z, t, VSHOCK, dict(aL=-1.0, aR=-1.0, eL=1.2, eR=1.2, nod=0.3), nood=STAR, narms=1.0)
    plate(o, MILO_X, MILO_Z, 'soup', 1.0, 0.0); cyl(o, T(MILO_X, TY + 0.15, 0.62) @ S(0.2, 0.1, 0.2), C('#FFFFFF'), 0.6, 0.6 * pulse(t, L26 + .2, .4))
    return o, cam((MILO_X + 0.2, 2.6, 2.6), (MILO_X, TY + 0.5, 0.3), (MILO_X + 0.15, 2.5, 2.2), (MILO_X, TY + 0.5, 0.3), k_(t, L26, W_NOW), fov=48, t=t), ROOM, {}
def s57(t):   # now I pay for everybody, forever: the giant bill slaps onto Milo, coins fly out, CRY, the crowd cheers
    o = []; pizzeria(o, t, sk=((MILO_X, MILO_Z),)); diners(o, t, 400, rows=ROWS[1:], fn=lambda k, x, z: dict(face=STAR, arms=0.8))
    Hd, M, P = milo(o, MILO_X, MILO_Z, t, CRY, dict(aL=-0.3, aR=-0.3), nood=STAR, narms=1.0)
    plate(o, MILO_X, MILO_Z, 'soup', 1.0, 0.0); slapbill(o, Hd, t, W_NOW + .1, 1.1)
    coins(o, (MILO_X, 1.5, 0.4), t, X('pay', W_NOW), 18); coins(o, (MILO_X, 1.5, 0.4), t, X('forever.', W_NOW), 14)
    return o, close((MILO_X, 0), 5.0, 4.3, k_(t, W_NOW, W_BEC), t, h=1.95, shake=0.05 * pulse(t, W_NOW + .25, .3)), ROOM, {'flash': .12 * pulse(t, W_NOW + .25, .12)}
def s58(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_PAYS - .2, s02), (L2 - .08, s03), (W_EV2 - .08, s04), (L3 - .1, s05), (W_SINCE - .08, s06), (L4 - .1, s07),
        (W_NOOD - .08, s08), (L5 - .1, s09), (W_PER - .08, s10), (L6 - .1, s11), (W_THE6 - .08, s12), (L7 - .1, s13), (W_ORDER - .08, s14),
        (W_AND7 - .08, s15), (N1 - .1, s16), (W_STOM - .08, s17), (L9 - .1, s18), (L10 - .1, s19), (W_AND10 - .08, s20), (W_GOLD - .1, s21),
        (W_CAKE - .08, s22), (W_TEN - .08, s23), (L12 - .1, s24), (W_THAN - .08, s25), (L13 - .1, s26), (W_DAN - .08, s27),
        (HU - .08, s28), (HU2 - .08, s29), (HU3 - .08, s30), (L14 - .1, s31), (L15 - .1, s32), (W_PIZZA15 - .08, s33), (W_COV - .08, s34),
        (HEL - .1, s35), (N2 - .1, s36), (L17 - .1, s37), (W_I17 - .08, s38), (L18 - .1, s39), (W_THERES - .08, s40), (L19 - .1, s41),
        (L20 - .1, s42), (W_EMPTY - .08, s43), (L21 - .1, s44), (W_EV21 - .08, s45), (L22 - .1, s46), (W_GOLDEN - .08, s47),
        (L23 - .1, s48), (W_CALLED - .08, s49), (PAT - .08, s50), (L24 - .1, s51), (W_POT - .1, s52), (PAPA - .08, s53), (PAPA + 1.5, s54),
        (N3 - .1, s55), (L26 - .1, s56), (W_NOW - .08, s57), (W_BEC - .1, s58)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['FINISH FIRST', '= PAY FOR ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['first'], ['everybody.'], ['plate.'], ['pizza.'], ['soup'], ['nineteen', 'eighty.'], ['noodle'], ['pea...'], ['very', 'old.'],
               ['player.'], ['fork.'], ['talking.'], ['Mayor', 'Hush'], ['never', 'finishes.'], ['Gold', 'lobster.'], ['car.'], ['Ten', 'pizzas.'],
               ['whole', 'street.'], ['meatball'], ['roof.'], ['blanket.'], ['shedding.'], ['smooth.'], ['hair'], ['take', 'it', 'away!'],
               ['Empty', 'plate.'], ['finished', 'first!'], ['house'], ['golden', 'hat.'], ['sang.'], ['ate', 'your', 'soup.'], ['Empty', 'bowl.'],
               ['forever.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 41
