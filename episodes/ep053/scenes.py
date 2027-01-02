"""Episode 53 (first school day after winter break, the classroom set of ep036 plus a new wall of house shelves behind the teacher's desk,
a door on the right wall, a bunny cage on the window sill, and a snowy street of houses outside): in this town, if you forget your
homework, the teacher keeps your house.
Frame 1: Milo's big face in front of a full class holding up their homework; FIRST_HIT 0.3 s: the kid behind him has empty hands and his
little house zooms over the desks onto the teacher's desk.
No roll call of stock townsfolk: line 3 stays in the setting (one kid forgot one page, his house shrinks on the street and flies in
through the window), everybody holds their homework tight. Milo (player skin) "players don't do homework", Noodle: "Bro. That's your
house." One-off teacher Miss Crumble (never smiles, glasses) walks in: "homework. Now." Milo's bag: socks, a sandwich, no homework.
The girl next to him forgot a drawing, her house flies in; the twins forgot one page, two houses squeeze onto one shelf; Dan's homework
is a basketball, he dribbles it to her desk ({huss} 28.7 s, the ball catches fire, desks bounce), his house flies in too; by lunch the
whole town sits on her shelves like tiny toys -> {helly}. She looks at Milo: "my dog ate it", Noodle: "Bro. You don't have a dog."
Milo's house shakes outside. Noodle: "Bro. Ask her." Milo: did you grade last week's homework? She goes pale: grading is HER homework,
a tower of ungraded papers, she forgot: her own house flies onto Milo's desk and every house flies home. The class bunny yells
({patryk}), everybody throws their homework, the potato sings ({papa_fritas} 58.5 s). Backfire (one beat): she hands out new homework,
Noodle: "Bro. Tasty." Noodle ate it, because... -> loops into line 1.
No mayor (ep52 had none either, ep50 had him; rotation ok), a one-off teacher loses to her own rule on Noodle's tip, the hero asks the
winning question, Noodle backfires on him."""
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
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); ORANGE = C('#F07A1A'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF')
INKD = C('#141418'); PINKH = C('#FF5FB0'); BLUEP = C('#3B7BE2'); STEEL = C('#C9CED8'); WOOD = C('#D9A86C'); BOARD = C('#2F5D4A')
FIRE = C('#FF7A1A'); FIRE2 = C('#FFD23A'); PURP = C('#8A5CF0'); GREEN = C('#35B862'); BREAD = C('#E9C27A'); LINE = C('#9CC3F0')
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['crumble'] = dict(CHARS['teacher'], shirt=C('#7A5CC8'), pants=C('#3A3550'), hair=C('#C9C9D2'), hairstyle='bun', face=TEACHER, scale=1.12)
STYLE['crumble'] = dict(sleeve='long')
CHARS['girlb'] = dict(CHARS['kid2'], shirt=C('#FFC21A'), hair=C('#6B3E1F'), hairstyle='pony', face=GIRL)
CHARS['twin'] = dict(CHARS['kid1'], shirt=C('#2CC4C4'), hair=C('#C7652C'), hairstyle='messy', face=GRIN)
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.1)); DIM = dict(ENV_ROOM, sunc=hexc('#D8D8F0', 1.4), sky=hexc('#B8B8D8', 0.85))
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.35))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_THE1 = X('the'); L2 = X('And'); W_WINTER = X('winter'); L3 = X('One'); W_HIS3 = X('His'); W_SHRANK = X('shrank')
W_FLEW3 = X('flew'); W_DESK3 = X('desk'); L4 = X('So'); W_NOBODY = X('Nobody'); L5 = X('But'); W_PLAYERS = X('Players')
N1 = X('Bro'); W_THATS = X('That\'s'); L7 = X('Then', N1); W_MISS = X('Miss', L7); L8 = X('She', W_MISS + .6); W_NOW8 = X('Now', L8)
L9 = X('I', W_NOW8); W_SOCKS = X('Socks'); W_SAND = X('sandwich'); W_NO9 = X('No', W_SAND); L10 = X('The', W_NO9); W_DRAW = X('drawing')
W_HER10 = X('Her', W_DRAW); W_IN10 = X('in', W_HER10); L11 = X('The', W_IN10); W_TWO = X('Two'); W_SHELF11 = X('shelf', W_TWO)
L12 = X('Dan'); L12 = X('Then', L12 - 0.5); W_BALL12 = X('basketball'); L13 = X('He', W_BALL12); W_DESK13 = X('desk', L13)
HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1); L15 = X('The', HU3); W_FIRE = X('fire'); W_HIS15 = X('His', W_FIRE)
W_FLEW15 = X('flew', W_HIS15); L16 = X('By'); W_TOWN16 = X('town', L16); W_LIKE = X('Like'); HEL = X('What'); L18 = X('Then', HEL)
L19 = X('I', L18); W_DOG = X('dog', L19); N2 = X('Bro', L19); W_YOU20 = X('You', N2); L21 = X('My', N2); W_SHOOK = X('shook')
N3 = X('Bro', W_SHOOK); W_ASK = X('Ask'); L23 = X('So', W_ASK); W_DID = X('Did'); L24 = X('She', W_DID); W_PALE = X('pale')
W_GRADING = X('Grading'); W_FORGOT24 = X('forgot', W_GRADING); L25 = X('Her', W_FORGOT24); W_DESK25 = X('desk', L25)
W_AND25 = X('And', L25); W_HOME = X('home', W_AND25); L26 = X('The', W_HOME); PAT = X('Patryk'); L27 = X('Everybody', PAT)
W_POT = X('potato'); PAPA = X('Papa'); L28 = X('Then', PAPA); N4 = X('Bro', L28); W_TASTY = X('Tasty'); L30 = X('Noodle', W_TASTY)
W_BEC = X('Because')
BYLUNCH = L16 + .2                                              # from here the whole town sits on the shelves
HOMEB = W_AND25 + .1                                           # every house flies home
def env_at(t): return ROOM

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def flyto(p0, p1, t, t0, dur=0.7, h=2.0):
    u = k_(t, t0, t0 + dur); return arc_p(p0, p1, u, h), u
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def hand_mat(root, name, pose, side):
    d = CHARS[name]; p = pose; R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    ka, ks, ke = ('aL', 'sL', 'eL') if side < 0 else ('aR', 'sR', 'eR')
    A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0))
    return A @ T(0, -0.46, 0) @ RX(-p.get(ke, 0.16)) @ T(0, -0.5, 0)
def mhead(x, z, i, yaw=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    """head matrix of kit.mini() (same random draws)"""
    r = random.Random(i * 31 + 7); r.choice(_kit._SH); r.choice(_kit._PA); r.choice(_kit._HA); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); To = R @ T(0, 0.92, 0) @ RX(lean)
    return To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)

# ---------- props
def hw(o, M, s=1.0, col=None):
    """a homework sheet (faces +z), blue lines and a red A"""
    box(o, M @ S(s), 0.3, 0.4, 0.008, col or PAPER, 0.006, 0.3)
    for j in range(6): box(o, M @ S(s) @ T(0, 0.28 - 0.11 * j, 0.01), 0.24, 0.008, 0.003, LINE, 0.002, 0.2, shadow=False)
def mhouse(o, M, wc=None, rc=None):
    wc = wc or C('#FFE3A0'); rc = rc or RED
    box(o, M @ T(0, 0.8, 0), 1.0, 0.8, 0.9, wc, 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.95, 0) @ RZ(-q * 0.72), 0.78, 0.09, 1.0, rc, 0.05, 0.35)
    box(o, M @ T(0.5, 2.2, -0.3), 0.14, 0.4, 0.14, C('#8B4A2B'), 0.04, 0.3)
    box(o, M @ T(0, 0.5, 0.91), 0.22, 0.5, 0.03, C('#8B4A2B'), 0.03, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.58, 1.0, 0.91), 0.2, 0.2, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.4)
HCOLS = [('#FFE3A0', '#E23B3B'), ('#9AD3F5', '#34495E'), ('#F7A6B8', '#8E2E4C'), ('#B8E986', '#6B3E1F'), ('#FFFFFF', '#2E5E8E'), ('#FFB570', '#7A3B1F')]
def chouse(o, M, i):
    wc, rc = HCOLS[i % 6]; mhouse(o, M, C(wc), C(rc))
def tiny(o, p, i, s=0.28, yaw=0.0, spin=0.0):
    chouse(o, T(*p) @ RY(yaw + spin) @ S(s), i)
MILO_H = (C('#1E1E24'), C('#FFC93A'))                          # Milo's house: black walls, gold roof
CRUM_H = (C('#C9B6F2'), C('#5A3A8A'))                          # Miss Crumble's house: lilac, purple roof
def sock(o, M, col=None):
    col = col or C('#E23B3B'); box(o, M @ T(0, 0.3, 0), 0.12, 0.3, 0.12, col, 0.08, 0.3); box(o, M @ T(0, 0.05, 0.12), 0.12, 0.1, 0.22, col, 0.08, 0.3)
    box(o, M @ T(0, 0.58, 0), 0.13, 0.05, 0.13, PAPER, 0.04, 0.3)
def sandwich(o, M):
    for y, col, h in ((0.0, BREAD, 0.05), (0.07, GREEN, 0.02), (0.1, C('#E86A5A'), 0.02), (0.16, BREAD, 0.05)):
        box(o, M @ T(0, y, 0), 0.26, h, 0.26, col, 0.04, 0.3)
def bag(o, M, open_=0.0):
    box(o, M @ T(0, 0.35, 0), 0.32, 0.35, 0.2, C('#E23B3B'), 0.1, 0.35); box(o, M @ T(0, 0.3, 0.21), 0.22, 0.16, 0.04, C('#B82E2E'), 0.05, 0.35)
    box(o, M @ T(0, 0.72, -0.05) @ RX(-1.6 * open_), 0.3, 0.04, 0.18, C('#B82E2E'), 0.03, 0.35)
def bball(o, p, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, ORANGE, 0.6)
    for a in (0.0, 1.57): cyl(o, R @ RY(a) @ RZ(1.57) @ S(1.01, 0.02, 1.01), INK, 0.3)
    box(o, R @ T(0, 0, 1.0), 0.5, 0.3, 0.02, PAPER, 0.01, 0.3, shadow=False)                          # a homework sheet taped on
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.8 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.24): return y0 + 0.8 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def bunny(o, M, t, face=HAM, arm=0.0):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.25 * arm, 0.17 + 0.12 * arm) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def cage(o, M):
    box(o, M @ T(0, 0.02, 0), 0.6, 0.03, 0.45, C('#3B7BE2'), 0.02, 0.4)
    for i in range(9):
        x = -0.55 + 0.1375 * i
        for z in (-0.42, 0.42): box(o, M @ T(x, 0.5, z), 0.012, 0.48, 0.012, STEEL, 0.01, 0.8, shadow=False)
    box(o, M @ T(0, 0.99, 0), 0.6, 0.015, 0.45, STEEL, 0.01, 0.8, shadow=False)
def paper_rain(o, t, t0, n=40, c=(0, 5.0, 1.0), spread=6.0, seed=3):
    d = t - t0
    if d < 0: return
    r = random.Random(seed)
    for i in range(n):
        x = c[0] + r.uniform(-spread, spread); z = c[2] + r.uniform(-spread * 0.6, spread * 0.6); v = r.uniform(1.5, 3.0)
        y = 1.2 + v * 2.2 * d - 2.2 * d * d if d < 1.0 else max(0.1, 1.2 + v * 2.2 - 2.2 - 0.9 * (d - 1.0))
        hw(o, T(x + 0.3 * math.sin(d * 3 + i), y, z) @ RX(d * 4 + i) @ RZ(d * 3 + i * 0.7), 0.9)
def speedlines(o, p, t, n=10, L=1.6):
    for i in range(n):
        off = (p[0] + 0.3 * math.cos(i * 1.3), p[1] + 0.35 * (i % 5) - 0.7, p[2] + 0.7 * math.sin(i * 2.4))
        box(o, T(*off), L * 0.4, 0.012, 0.012, PAPER, 0.01, 0.2, 1.5, shadow=False)
def sweat(o, Hd, t):
    for i in range(3): sph(o, T(*pt(Hd, (0.3 + 0.05 * i, 0.15 - 0.2 * ((t * 1.5 + i * 0.3) % 1), 0.3))) @ S(0.04, 0.06, 0.04), C('#9FE8FF'), 0.9, 0.3, shadow=False)

# ---------- the classroom (ep036's room: the kids face +z, the blackboard and the teacher's desk are at z ~ 6)
SEATY = -0.5
TD = (3.6, 4.4)                                                 # teacher's desk (top y 0.93)
CR = (2.2, 4.9)                                                 # Miss Crumble's spot, facing the class (yaw pi)
DOOR = (7.3, 2.6)
SLOTS = [(4.55 + 0.62 * c, 1.32 + 0.95 * r, 5.62) for r in range(4) for c in range(4)]       # the shelf to the right of the board
WALLSLOTS = [(-6.6 + 0.62 * c, 1.32 + 0.95 * r, 5.62) for r in range(4) for c in range(22)]
def desk(o, x, z, col=C('#F2C27A')):
    box(o, T(x, 0.74, z + 0.62), 0.62, 0.04, 0.36, col, 0.03, 0.4)
    box(o, T(x, 0.4, z + 0.95), 0.6, 0.32, 0.03, C('#4F8BFF'), 0.02, 0.4)
    for q in (-1, 1): box(o, T(x + q * 0.56, 0.36, z + 0.62), 0.03, 0.36, 0.3, C('#5A5A66'), 0.02, 0.5)
def pupil(o, x, z, i, t, face=HAPPY, paper=True, arms=0.0, jump=0.0, nod=0.0, yaw=0.0, tilt=0.0, hold=0.0, has_desk=True, pcol=None):
    """a seated kid at a desk; paper: holds a homework sheet up in front of the chest (hold 0 low .. 1 hugged / 2 over the head)"""
    mini(o, x, z, i, t, yaw=yaw, face=face, arms=arms, jump=jump, nod=nod, tilt=tilt, y=SEATY)
    H = mhead(x, z, i, yaw, jump, nod, 0, tilt, SEATY)
    if paper:
        y = 1.55 + 0.25 * min(hold, 1.0) + (0.9 if hold > 1.5 else 0.0)
        hw(o, T(x, y + jump, z + (0.42 if hold < 0.9 else 0.33)) @ RX(-0.15), 0.85, pcol)
    if has_desk: desk(o, x, z)
    return H
SPOTS = [(x, -0.6 - 2.1 * r) for r in range(3) for x in (-4.2, -2.1, 0.0, 2.1, 4.2)]
def shelves(o, t, wall=False):
    """the shelf unit right of the board; wall=True: shelves over the whole front wall"""
    xs = (-6.9, 6.9) if wall else (4.2, 6.75)
    for r in range(5): box(o, T((xs[0] + xs[1]) / 2, 0.88 + 0.95 * r, 5.7), (xs[1] - xs[0]) / 2, 0.035, 0.3, C('#8B5A2B'), 0.02, 0.35, shadow=False)
    for x in ((xs[0], xs[1]) if not wall else [xs[0] + 1.86 * k for k in range(8)]): box(o, T(x, 2.75, 5.7), 0.035, 1.9, 0.3, C('#7A4E2D'), 0.02, 0.35, shadow=False)
def room(o, t, board=True, wall=False):
    ground(o, T(0, -0.1, 0) @ S(14, 0.1, 14), WOOD, checker=0.9, gloss=0.35)
    box(o, T(0, 3.6, -7.2), 7.6, 3.6, 0.15, C('#BFE3D9'), 0.02, 0.1)
    for x in (-4.6, 0.0, 4.6):
        box(o, T(x, 3.3, -7.02), 1.15, 1.0, 0.04, WHITE, 0.02, 0.2); box(o, T(x, 3.3, -6.98), 1.0, 0.86, 0.03, C('#DDF0FF'), 0.02, 0.8, 0.8, shadow=False)
        for j in range(5): sph(o, T(x - 0.7 + 0.35 * j, 2.35 + 0.08 * (j % 2), -6.95) @ S(0.22, 0.1, 0.1), PAPER, 0.3, 0.6, shadow=False)   # snow on the sill
    for x, col in ((-2.3, '#FF6FA8'), (2.3, '#FFC21A'), (-6.4, '#35B862'), (6.4, '#8A5CF0')):
        box(o, T(x, 3.0, -7.0), 0.55, 0.75, 0.03, C(col), 0.02, 0.3); box(o, T(x, 3.15, -6.96), 0.35, 0.2, 0.02, WHITE, 0.01, 0.3, shadow=False)
    box(o, T(0, 0.55, -6.7), 6.8, 0.55, 0.35, C('#E8A54B'), 0.04, 0.3)
    for i in range(14): box(o, T(-6.2 + 0.95 * i, 1.25, -6.7), 0.12 + 0.05 * (i % 3), 0.18 + 0.06 * (i % 2), 0.2, C(_kit._SH[i % 10]), 0.03, 0.3)
    for q in (-1, 1): box(o, T(q * 7.4, 3.6, -0.5), 0.15, 3.6, 7.0, C('#F2D9A6'), 0.02, 0.1, shadow=False)
    box(o, T(7.28, 1.5, DOOR[1]), 0.06, 1.5, 0.75, C('#8B4A2B'), 0.03, 0.4, shadow=False); sph(o, T(7.2, 1.45, DOOR[1] - 0.5) @ S(0.07), GOLD, 0.9, shadow=False)
    box(o, T(0, 3.6, 6.2), 7.6, 3.6, 0.15, C('#BFE3D9'), 0.02, 0.1, shadow=False)
    if board and not wall:
        box(o, T(0, 2.7, 6.0), 3.4, 1.35, 0.08, C('#7A4E2D'), 0.05, 0.3, shadow=False); box(o, T(0, 2.7, 5.93), 3.2, 1.2, 0.05, BOARD, 0.03, 0.2, shadow=False)
        for i, w_ in enumerate((0.5, 0.9, 0.7)): box(o, T(-1.6 + 1.2 * i, 3.4, 5.86), w_ / 2, 0.05, 0.01, C('#EEEEEE'), 0.01, 0.1, 0.25, shadow=False)
        for i in range(4): box(o, T(-2.2 + 1.4 * i, 2.6 - 0.25 * (i % 2), 5.86), 0.4, 0.04, 0.01, C('#EEEEEE'), 0.01, 0.1, 0.25, shadow=False)
    box(o, T(TD[0], 0.85, TD[1]), 1.4, 0.08, 0.7, C('#8B5A2B'), 0.04, 0.5); box(o, T(TD[0], 0.42, TD[1]), 1.3, 0.42, 0.6, C('#7A4E2D'), 0.04, 0.4)
    sph(o, T(TD[0] + 1.0, 1.08, TD[1] - 0.2) @ S(0.15), RED, 0.9)
    shelves(o, t, wall)
def on_shelf(t):
    """how many houses sit on the small shelf at time t (before the whole town arrives)"""
    n = 0
    for lt in (FIRST_HIT + .75, W_DESK3 + .05, W_IN10 + .05, W_TWO + .15, W_TWO + .25, W_FLEW15 + .4): n += t >= lt
    return n
def shelf_houses(o, t, skip=0):
    if t >= HOMEB + .05: return
    if t < BYLUNCH:
        for j in range(on_shelf(t) - skip): tiny(o, SLOTS[j], j, 0.3, math.pi)
    else:
        for j, p in enumerate(WALLSLOTS): tiny(o, p, j, 0.3, math.pi)
def classroom(o, t, fn=None, skip=(), spots=SPOTS, seed=0):
    for i, (x, z) in enumerate(spots):
        if i in skip: continue
        d = dict(face=[GRIN, HAPPY, SIDEEYE, WINCE][(i + seed) % 4], hold=0.5)
        if fn: d.update(fn(i) or {})
        pupil(o, x, z, i + seed, t, **d)
MILO = (0.45, 1.3)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, root=None):
    M = root if root is not None else T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def mdesk(o): desk(o, MILO[0], MILO[1] - 0.1)
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    return Hd, M, P
def crumble(o, x, z, t, face=TEACHER, pose=None, yaw=math.pi, glasses=True):
    Hd, M, P = body(o, 'crumble', x, z, t, face, pose, yaw)
    if glasses:
        for q in (-1, 1): ring(o, Hd @ T(q * 0.15, 0.035, 0.36), 0.11, INKD, 0.02)
        box(o, Hd @ T(0, 0.05, 0.36), 0.04, 0.012, 0.01, INKD, 0.005, 0.3, shadow=False)
    return Hd, M, P
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, sheet=0.0):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if sheet > 0: hw(o, T(0, 2.0, 0.42) @ RX(-0.2) @ S(sheet), 0.8)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ---------- the street outside (kids' houses)
HP = [(-6.2, 2.0), (6.2, 2.0), (-6.2, -5.0), (6.2, -5.0), (-6.2, -12.0), (6.2, -12.0), (-6.2, -19.0), (6.2, -19.0)]
def street(o, t, gone=(), custom=None):
    """snowy street along z; gone: house indices that are missing (empty lot); custom: {i: (matrix, wc, rc)} draws house i there"""
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 0) @ S(3.0, 0.05, 80), C('#59606E'))
    for k in range(-9, 6): ground(o, T(0, 0.08, k * 3.2) @ S(0.12, 0.01, 0.8), C('#F4F4F4'))
    for s in (-1, 1): ground(o, T(s * 3.7, 0.08, 0) @ S(0.7, 0.1, 80), C('#DDD6C8'))
    for i, (x, z) in enumerate(HP):
        M = T(x, 0, z) @ RY(-math.copysign(math.pi / 2, x)) @ S(2.6)
        if custom and i in custom:
            Mi, wc, rc = custom[i]
            if Mi is not None: mhouse(o, Mi, wc, rc)
        elif i in gone: box(o, T(x, 0.03, z), 2.4, 0.03, 2.4, C('#8B6B4A'), 0.02, 0.1)
        else: chouse(o, M, i + 2)
        pine_tree(o, x * 0.78, z + 3.4, 0.9)
    box(o, T(0, 2.6, -28), 5.0, 2.6, 1.6, C('#E0604A'), 0.05, 0.25); box(o, T(0, 5.35, -28), 5.3, 0.18, 1.8, C('#F4F4F4'), 0.05, 0.3)   # the school at the end
    for x in (-3.6, -2.0, 2.0, 3.6): box(o, T(x, 2.6, -26.36), 0.55, 0.62, 0.04, C('#8FD0FF'), 0.02, 0.8, 0.3)
def hmat(i, s=2.6, y=0.0, spin=0.0, shake=0.0):
    x, z = HP[i]; return T(x + shake, y, z) @ RY(-math.copysign(math.pi / 2, x) + spin) @ S(s)

# ================= shots
KS = (0.0, -0.6)                                               # the kid right behind Milo (front row, middle)
def s01(t):   # FRAME 1: Milo's big face, the class holds up their homework; 0.3 s: the kid behind him has none, his house zooms to the desk
    o = []; hit = t > FIRST_HIT; room(o, t); shelf_houses(o, t)
    classroom(o, t, skip=(2,), fn=lambda i: dict(face=VSHOCK if hit and i % 2 == 0 else [GRIN, HAPPY, SIDEEYE, WINCE][i % 4], hold=1.0))
    pupil(o, KS[0], KS[1], 2, t, VSHOCK if hit else SIDEEYE, paper=False, arms=0.5 if hit else 0.0)
    p, v = flyto((KS[0], 2.3, KS[1]), SLOTS[0], t, FIRST_HIT, 0.75, 1.6)
    if 0 < v < 1: tiny(o, p, 0, 0.18 + 0.12 * v, math.pi, 6 * v)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    mdesk(o)
    dingfx(o, (KS[0], 2.9, KS[1] + 0.3), t, FIRST_HIT, 0.7, GOLD)
    return o, cam((0.3, 2.75, 5.3), (0.05, 2.2, 0.4), (0.3, 2.7, 4.8), (0.05, 2.15, 0.4), k_(t, -0.2, 1.4), fov=50, t=t, shake=0.04 * pulse(t, FIRST_HIT, .3)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the teacher keeps your house.: from behind the teacher's desk: the little house lands on her shelf, the class gasps
    o = []; room(o, t); shelf_houses(o, t)
    classroom(o, t, spots=SPOTS[:5], fn=lambda i: dict(face=VSHOCK, hold=1.0, yaw=0.5))
    dingfx(o, SLOTS[0], t, FIRST_HIT + .75, 0.6, GOLD)
    return o, cam((-0.6, 2.9, -1.4), (4.6, 1.7, 5.4), (-0.3, 2.8, -1.0), (4.8, 1.6, 5.5), k_(t, W_THE1 - .1, L2), fov=56, t=t), ROOM, {}
def s03(t):   # And today is the first day back...: wide from the front: the whole class, snow in the windows, backpacks, GRIN
    o = []; room(o, t); shelf_houses(o, t)
    classroom(o, t, fn=lambda i: dict(face=(GRIN, STAR, HAPPY, GIRL)[i % 4], hold=0.3, arms=0.0))
    milo(o, MILO[0], MILO[1], t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), yaw=0.2)
    mdesk(o)
    return o, cam((0.6, 4.0, 6.0), (0, 1.0, -2.5), (0.5, 3.8, 5.6), (0, 1.0, -2.5), k_(t, L2 - .1, W_WINTER), fov=60, t=t), ROOM, {}
def s04(t):   # ...after winter break.: low from the back row window side: kids stretch and yawn, snow falling outside the window
    o = []; room(o, t)
    classroom(o, t, fn=lambda i: dict(face=(GRIN, HAPPY)[i % 2], arms=1.0 if i % 3 == 0 else 0.0, hold=0.2))
    for j in range(14):
        u = (t * 0.4 + j / 14) % 1.0
        sph(o, T(-5.8 + 0.5 * j + 0.2 * math.sin(t + j), 4.2 - 1.9 * u, -7.2) @ S(0.05), PAPER, 0.3, 1.0, shadow=False)
    return o, cam((-3.0, 2.0, 1.6), (-4.6, 3.0, -7.0), (-3.0, 2.0, 1.2), (-4.6, 3.1, -7.0), k_(t, W_WINTER - .1, L3), fov=56, t=t), ROOM, {}
KB = (-2.1, -2.7)                                              # the kid who forgot one page (second row)
def s05(t):   # One kid forgot one page.: close, the kid pats his empty desk, VSHOCK
    o = []; room(o, t)
    H = pupil(o, KB[0], KB[1], 7, t, VSHOCK if t > X('forgot') else HAPPY, paper=False, arms=0.6 if t > X('page') else 0.0)
    classroom(o, t, skip=(6,), fn=lambda i: dict(face=SIDEEYE, hold=1.0, yaw=-0.5 if i < 5 else 0.5))
    return o, close(KB, 3.4, 2.9, k_(t, L3 - .1, W_HIS3), t, h=1.92), ROOM, {}
def s06(t):   # His house shrank...: outside on the snowy street his house squeezes down small, pop
    o = []
    u = k_(t, W_SHRANK - .1, W_SHRANK + .35); s = 2.6 * (1 - 0.9 * back(u))
    street(o, t, custom={2: (hmat(2, s, 0.0, 0.0, 0.03 * math.sin(t * 40) * (u < 1)), *[C(c) for c in HCOLS[4]])})
    rayburst(o, (-6.2, 1.2, -5.0), t, W_SHRANK + .3, PAPER, 0.9, 0.35)
    return o, cam((1.6, 2.4, 1.5), (-6.0, 1.8, -5.2), (1.4, 2.2, 1.0), (-6.0, 1.2, -5.2), k_(t, W_HIS3 - .1, W_FLEW3), fov=54, t=t, shake=0.04 * pulse(t, W_SHRANK + .3, .3)), DAY, {}
def s07(t):   # ...and flew onto her desk.: inside: the tiny house zooms in through the window over the class onto the shelf
    o = []; room(o, t); shelf_houses(o, t)
    classroom(o, t, fn=lambda i: dict(face=VSHOCK, hold=1.0, nod=-0.2))
    p, v = flyto((-4.6, 3.3, -7.4), SLOTS[1], t, W_FLEW3 - .15, W_DESK3 + .05 - (W_FLEW3 - .15), 1.2)
    if 0 < v < 1: tiny(o, p, 1, 0.3, math.pi, 8 * v); speedlines(o, p, t, 6, 1.0)
    dingfx(o, SLOTS[1], t, W_DESK3 + .05, 0.6, GOLD)
    return o, cam((-1.0, 2.6, 6.0), (0.0, 2.2, -3.0), (-0.8, 2.6, 5.6), (1.5, 2.2, 0.0), k_(t, W_FLEW3 - .1, L4), fov=62, t=t), ROOM, {}
def s08(t):   # So everybody holds their homework tight.: the front row hugs their sheets, SIDEEYE
    o = []; room(o, t)
    classroom(o, t, spots=SPOTS[:10], fn=lambda i: dict(face=SIDEEYE if i % 2 else WINCE, hold=1.0, arms=0.0, nod=0.1))
    return o, cam((0.2, 2.0, 3.0), (0.0, 1.6, -1.2), (0.2, 2.0, 2.6), (0.0, 1.6, -1.2), k_(t, L4 - .1, W_NOBODY), fov=56, t=t), ROOM, {}
def s09(t):   # Nobody breathes.: close on one kid holding his breath, cheeks puffed, sheet hugged tight
    o = []; room(o, t)
    pupil(o, 0.0, -0.6, 2, t, WINCE, hold=1.0, nod=0.1)
    sph(o, T(0.0, 1.98 + SEATY + 0.5, -0.6 + 0.34) @ S(0.08 + 0.03 * k_(t, W_NOBODY, W_NOBODY + .5)), SKIN, 0.3)
    pupil(o, -2.1, -0.6, 1, t, WINCE, hold=1.0); pupil(o, 2.1, -0.6, 3, t, WINCE, hold=1.0)
    return o, close((0.0, -0.6), 2.8, 2.4, k_(t, W_NOBODY - .1, L5), t, h=1.95), ROOM, {}
def s10(t):   # But me? I'm a player.: low angle, Milo leans back on his desk, arms crossed, SMUG, the class behind
    o = []; room(o, t)
    classroom(o, t, fn=lambda i: dict(face=SIDEEYE, hold=1.0))
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35, lean=-0.08), nood=HAM)
    rayburst(o, pt(Hd, (0.2, 0.35, 0.35)), t, X('player'), PAPER, 0.6, 0.4)
    return o, cam((MILO[0] + 0.5, 1.0, MILO[1] + 5.0), (MILO[0], 2.9, MILO[1]), (MILO[0] + 0.45, 1.05, MILO[1] + 4.6), (MILO[0], 3.0, MILO[1]), k_(t, L5 - .1, W_PLAYERS), fov=58, t=t), ROOM, {}
def s11(t):   # Players don't do homework.: close, finger guns, then a paper plane flies out of his hand
    o = []; room(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SMUG, dict(aL=-1.5, eL=0.2, aR=-1.5, eR=0.2, lean=-0.1, sL=0.3, sR=0.3), yaw=-0.25, nood=HAM)
    u = k_(t, X('homework', W_PLAYERS) - .1, N1 + .1)
    if u > 0: cone(o, T(MILO[0] + 0.5 - 2.5 * u, 2.2 + 0.8 * u, MILO[1] + 0.6 - 3 * u) @ RY(0.6) @ RX(-math.pi / 2) @ S(0.15, 0.35, 0.04), PAPER, 0.3)
    return o, close(MILO, 3.6, 3.1, k_(t, W_PLAYERS - .1, N1), t, h=2.3, yaw=-0.2), ROOM, {}
def s12(t):   # Noodle: "Bro."
    o = []; room(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s13(t):   # That's your house.: Noodle on Milo's shoulder points out of the window; Milo looks, sweats
    o = []; room(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SCARED if t > X('house', W_THATS) - .1 else SIDEEYE, dict(nod=0.1, aL=-0.4), yaw=-0.2,
                    nood=HAMSHOUT if talking(t, W_THATS, L7 - .3) else HAMFLAT, nscale=0.78, narms=1.0)
    sweat(o, Hd, t)
    return o, close((MILO[0] + 0.35, MILO[1]), 3.0, 2.6, k_(t, W_THATS - .1, L7), t, h=2.35, yaw=0.15), ROOM, {}
def crpos(t):
    u = k_(t, L7, W_MISS)
    return (DOOR[0] - 0.8 + (CR[0] - DOOR[0] + 0.8) * u, DOOR[1] + (CR[1] - DOOR[1]) * u), u
def s14(t):   # Then the teacher walked in.: low angle, the door bangs open, Miss Crumble strides in
    o = []; room(o, t); shelf_houses(o, t)
    (x, z), u = crpos(t)
    crumble(o, x, z, t, TEACHER, {**walk(t, 7, 0.45)} if u < 1 else None, yaw=-math.pi / 2 - (math.pi / 2) * u)
    classroom(o, t, spots=SPOTS[:5], fn=lambda i: dict(face=VSHOCK, hold=1.0, yaw=0.6))
    return o, cam((1.6, 0.9, 0.6), (5.0, 2.4, 4.0), (1.7, 0.95, 0.9), (4.0, 2.5, 4.4), k_(t, L7 - .1, W_MISS), fov=58, t=t, shake=0.04 * pulse(t, L7 + .1, .3)), ROOM, {}
def s15(t):   # Miss Crumble. She never smiles.: close, glasses, stern; the class freezes
    o = []; room(o, t); shelf_houses(o, t)
    crumble(o, CR[0], CR[1], t, TEACHER if t < X('smiles') - .1 else SIDEEYE, dict(aL=-0.3, aR=-0.3))
    return o, close(CR, 3.4, 3.0, k_(t, W_MISS - .1, L8), t, h=2.55, yaw=math.pi, up=0.1), ROOM, {}
def s16(t):   # She said, homework. Now.: she slams her hand out, YELL, shake; papers flutter on the front desks
    o = []; room(o, t); shelf_houses(o, t)
    crumble(o, CR[0], CR[1], t, YELL if t > X('homework', L8) - .1 else TEACHER, dict(aR=-1.5 * k_(t, X('homework', L8) - .2, X('homework', L8)), eR=0.1))
    classroom(o, t, spots=SPOTS[:5], fn=lambda i: dict(face=VSHOCK, hold=1.0, jump=0.1 * pulse(t, W_NOW8, .3), yaw=0.5))
    return o, cam((0.6, 1.6, 1.8), (CR[0], 2.4, CR[1]), (0.8, 1.6, 2.2), (CR[0], 2.5, CR[1]), k_(t, L8 - .1, L9), fov=54, t=t, shake=0.06 * pulse(t, W_NOW8, .35)), ROOM, {'flash': .1 * pulse(t, W_NOW8, .12)}
def s17(t):   # I checked my bag. Socks. A sandwich.: Milo digs in his red bag on the desk; a sock and a sandwich pop out
    o = []; room(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SIDEEYE, dict(aR=-1.0, eR=0.6, aL=-0.9, eL=0.6, nod=0.35), nood=HAM)
    mdesk(o); B = T(MILO[0], 0.78, MILO[1] + 0.5); bag(o, B, 1.0)
    p, v = flyto((MILO[0], 1.4, MILO[1] + 0.5), (MILO[0] - 0.8, 1.0, MILO[1] + 0.9), t, W_SOCKS - .15, 0.35, 0.6)
    if v > 0: sock(o, T(*p) @ RZ(3 * v) @ S(0.9))
    p, v = flyto((MILO[0], 1.4, MILO[1] + 0.5), (MILO[0] + 0.8, 0.8, MILO[1] + 0.9), t, W_SAND - .15, 0.35, 0.6)
    if v > 0: sandwich(o, T(*p) @ RX(2 * v))
    return o, cam((MILO[0] + 0.3, 2.9, MILO[1] + 3.2), (MILO[0], 1.5, MILO[1] + 0.3), (MILO[0] + 0.3, 2.8, MILO[1] + 2.8), (MILO[0], 1.6, MILO[1] + 0.3), k_(t, L9 - .1, W_NO9), fov=54, t=t), ROOM, {}
def s18(t):   # No homework.: close, Milo holds the bag upside down, nothing falls out, VSHOCK
    o = []; room(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, VSHOCK, dict(aR=-2.4, eR=0.6, sR=0.3), nood=VSHOCK)
    bag(o, T(*pt(hand_mat(M, 'milo', P, 1), (0, -0.1, 0))) @ RX(math.pi) @ T(0, -0.35, 0), 1.0)
    return o, close(MILO, 3.4, 3.0, k_(t, W_NO9 - .1, L10), t, h=2.3), ROOM, {}
GB = (-1.5, 1.2)                                               # the girl next to Milo
def s19(t):   # The girl next to me forgot a drawing.: she flips through her folder, empty, CRY
    o = []; room(o, t)
    Hd, M, P = body(o, 'girlb', GB[0], GB[1], t, GIRL if t < W_DRAW else CRY, dict(aL=-1.2, eL=0.8, aR=-1.2, eR=0.8))
    box(o, T(GB[0], 1.55, GB[1] + 0.5) @ RX(-0.3), 0.32, 0.42, 0.02, C('#35B862'), 0.02, 0.3)
    milo(o, MILO[0], MILO[1], t, SIDEEYE, dict(), yaw=-0.6, nood=HAM)
    return o, cam((-0.6, 2.4, 4.6), (-0.6, 2.0, 1.2), (-0.7, 2.4, 4.2), (-0.7, 2.0, 1.2), k_(t, L10 - .1, W_HER10), fov=52, t=t), ROOM, {}
def s20(t):   # Her house flew in.: her pink house crashes in through the window glass, over the class, onto the shelf
    o = []; room(o, t); shelf_houses(o, t)
    classroom(o, t, fn=lambda i: dict(face=VSHOCK, hold=1.0, nod=-0.25))
    p, v = flyto((0.0, 3.3, -7.6), SLOTS[2], t, W_HER10 - .05, W_IN10 + .05 - (W_HER10 - .05), 1.0)
    if 0 < v < 1: tiny(o, p, 2, 0.3, math.pi, 8 * v); speedlines(o, p, t, 6, 1.0)
    for j in range(8): sph(o, T(0.3 * math.sin(j * 2.2), 3.3 + 0.5 * math.cos(j), -6.9 + 2.5 * k_(t, W_HER10, W_HER10 + .4) * (0.5 + 0.1 * j)) @ S(0.07), C('#DDF0FF'), 0.9, 0.5, shadow=False)
    dingfx(o, SLOTS[2], t, W_IN10 + .05, 0.6, GOLD)
    return o, cam((0.2, 3.0, 5.6), (0.0, 2.6, -5.0), (0.2, 3.0, 5.2), (2.5, 2.4, 0.0), k_(t, W_HER10 - .1, L11), fov=62, t=t, shake=0.04 * pulse(t, W_HER10 + .1, .25)), ROOM, {}
TW = ((2.1, -2.7), (4.2, -2.7))                                # the twins
def s21(t):   # The twins forgot one page.: two identical kids, one half sheet each, CRY
    o = []; room(o, t)
    for j, (x, z) in enumerate(TW):
        Hd, M, P = body(o, 'twin', x, z + 0.3, t, CRY if t > X('forgot', L11) else GRIN, dict(aL=-1.3, eL=0.8, aR=-1.3, eR=0.8))
        box(o, T(x + 0.25 * (1 if j == 0 else -1), 1.6, z + 0.8) @ RZ(0.2 * (1 if j else -1)), 0.15, 0.4, 0.008, PAPER, 0.006, 0.3)
    return o, cam((3.1, 2.4, 2.2), (3.15, 2.1, -2.4), (3.1, 2.4, 1.8), (3.15, 2.1, -2.4), k_(t, L11 - .1, W_TWO), fov=50, t=t), ROOM, {}
def s22(t):   # Two houses, one shelf.: two houses squeeze onto one slot, they bump and wobble
    o = []; room(o, t); shelf_houses(o, t)
    crumble(o, CR[0] + 0.9, CR[1] - 0.3, t, SIDEEYE, dict(aR=-1.6, eR=0.5), yaw=0.4)
    for j in range(2):
        p, v = flyto((-4.6, 3.3, -7.4), SLOTS[3 + j], t, W_TWO - .4 + .1 * j, 0.55, 1.0)
        if 0 < v < 1: tiny(o, p, 3 + j, 0.3, math.pi, 8 * v)
    dingfx(o, SLOTS[4], t, W_TWO + .25, 0.7, GOLD)
    return o, cam((3.6, 2.6, 2.0), (5.5, 2.0, 5.6), (3.7, 2.5, 2.4), (5.5, 2.0, 5.6), k_(t, W_TWO - .1, L12), fov=52, t=t, shake=0.03 * pulse(t, W_SHELF11, .3)), ROOM, {}
DN = (-4.2, -2.7)
def dan(o, x, z, t, face=STAR, fire=0.0, yaw=0.0, per=0.45, ball=True):
    M = T(x, 0, z) @ RY(yaw); P = {**idle(t), 'face': face, 'aR': -0.6 - 0.5 * abs(math.sin(t * math.pi / per)), 'eR': 0.4, 'sR': 0.15}
    Hd = person(o, 'dan', 'dan', M, P, t)
    if ball: bball(o, pt(M, (0.55, drib(t, per), 0.35)), 0.26, t * 6, fire, t)
    return Hd, M
def s23(t):   # Then Dan stood up. His homework was a basketball.: Dan stands up at his desk, the ball with a sheet taped on, STAR
    o = []; room(o, t)
    u = k_(t, L12 + .1, X('up', L12))
    classroom(o, t, skip=(5,), fn=lambda i: dict(face=SIDEEYE, hold=1.0, yaw=-0.5))
    Hd, M = dan(o, DN[0], DN[1], t, STAR, yaw=0.3, ball=False)
    bball(o, (DN[0] + 0.5, 1.25 + 0.5 * k_(t, W_BALL12 - .3, W_BALL12), DN[1] + 0.5), 0.3, 0.0)
    rayburst(o, (DN[0] + 0.5, 1.75, DN[1] + 0.6), t, W_BALL12, YEL, 0.6, 0.35)
    return o, cam((DN[0] + 1.6, 2.2, DN[1] + 4.2), (DN[0], 1.9, DN[1]), (DN[0] + 1.5, 2.1, DN[1] + 3.8), (DN[0], 1.9, DN[1]), k_(t, L12 - .1, L13), fov=54, t=t), ROOM, {}
def dpos(t):
    u = k_(t, L13, W_DESK13 + .2)
    return (DN[0] + (CR[0] - 1.6 - DN[0]) * ease(u), DN[1] + (3.2 - DN[1]) * ease(u))
def s24(t):   # He dribbled it to her desk.: Dan dribbles up the aisle to Miss Crumble, everybody turns
    o = []; room(o, t); shelf_houses(o, t)
    x, z = dpos(t); dan(o, x, z, t, STAR, yaw=0.5)
    crumble(o, CR[0], CR[1], t, SIDEEYE, dict(aL=-0.3))
    classroom(o, t, spots=SPOTS[:10], skip=(5,), fn=lambda i: dict(face=VSHOCK, hold=1.0, yaw=0.8))
    return o, cam((-3.5, 3.6, 5.2), (x * 0.5 + CR[0] * 0.5, 1.4, z * 0.5 + CR[1] * 0.5), (-3.2, 3.5, 4.8), (x * 0.5 + CR[0] * 0.5, 1.4, z * 0.5 + CR[1] * 0.5), k_(t, L13 - .1, HU), fov=60, t=t), ROOM, {}
DA = (CR[0] - 1.6, 3.2)                                        # Dan in front of her desk
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def db(t): return 0.15 * abs(math.sin(t * math.pi / 0.45))
def s25(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the floor shakes
    o = []; room(o, t); shelf_houses(o, t)
    dan(o, DA[0], DA[1], t, STAR, fire=1.0, yaw=-1.1)
    crumble(o, CR[0], CR[1], t, VSHOCK, dict(aL=-0.5, aR=-0.5))
    return o, cam((DA[0] - 3.4, 0.6, DA[1] + 1.4), (DA[0], 2.4, DA[1]), (DA[0] - 3.0, 0.65, DA[1] + 1.3), (DA[0], 2.5, DA[1]), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s26(t):   # HUSS 2: overhead, every desk and kid bounces to the beat
    o = []; room(o, t)
    classroom(o, t, fn=lambda i: dict(face=GRIN, hold=2.0 if i % 2 else 0.5, jump=db(t + i * 0.05)))
    dan(o, DA[0], DA[1], t, STAR, fire=1.0, yaw=0.3)
    return o, cam((0.0, 6.6, 6.0), (0, 0.0, -1.5), (0.0, 6.4, 5.6), (0, 0.0, -1.5), k_(t, HU2 - .1, HU3), fov=62, t=t, shake=huss_shake(t)), ROOM, {}
def s27(t):   # HUSS 3: close on Dan, the burning ball slams the floor, the houses on the shelf jump
    o = []; room(o, t); shelf_houses(o, t)
    dan(o, DA[0], DA[1], t, STAR, fire=1.0, yaw=math.pi - 0.4)
    return o, cam((DA[0] + 1.6, 2.6, DA[1] - 2.6), (DA[0], 2.1, DA[1]), (DA[0] + 1.5, 2.6, DA[1] - 2.3), (DA[0], 2.1, DA[1]), k_(t, HU3 - .1, L15), fov=52, t=t, shake=huss_shake(t) * 1.2), ROOM, {}
def s28(t):   # The ball caught fire.: the flaming ball lands on her desk, she stares, the sheet on it burns
    o = []; room(o, t); shelf_houses(o, t)
    crumble(o, CR[0], CR[1], t, SIDEEYE, dict(aL=-0.3))
    bball(o, (TD[0] - 0.4, 1.2, TD[1]), 0.3, 0.0, 1.0 + 0.5 * k_(t, W_FIRE - .2, W_FIRE), t)
    dan(o, DA[0], DA[1], t, VSHOCK, yaw=0.3, ball=False)
    return o, cam((DA[0] + 0.5, 2.0, DA[1] - 2.4), (TD[0] - 0.6, 1.6, TD[1]), (DA[0] + 0.6, 2.0, DA[1] - 2.0), (TD[0] - 0.6, 1.6, TD[1]), k_(t, L15 - .1, W_HIS15), fov=54, t=t, shake=0.04 * pulse(t, W_FIRE, .3)), ROOM, {'flash': .1 * pulse(t, W_FIRE, .12)}
def s29(t):   # His house flew in too.: outside, Dan's red house pulls up out of the ground and whooshes toward the school
    o = []
    u = k_(t, W_FLEW15 - .15, W_FLEW15 + .5)
    p = arc_p((6.2, 0.0, -12.0), (0.0, 6.0, -28.0), u, 2.5)
    street(o, t, custom={5: (T(*p) @ RY(math.pi / 2 + 4 * u) @ S(2.6 * (1 - 0.7 * u)), C('#FF6F6F'), C('#8E2E2E'))})
    crowd(o, [(1.8, -8.0), (2.6, -9.2), (1.2, -10.0)], t, face=VSHOCK, yaw=2.0)
    return o, cam((-1.8, 2.2, -2.0), (4.0, 2.4, -14.0), (-1.6, 2.4, -2.6), (2.0, 4.0, -20.0), k_(t, W_HIS15 - .1, L16), fov=56, t=t), DAY, {}
def s30(t):   # By lunch, she had the whole town on her shelf.: low angle: shelves over the whole front wall, full of little houses
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    crumble(o, CR[0] - 1.0, CR[1] - 0.5, t, SMUG, dict(aL=-0.3, eL=1.6, sL=0.5, aR=-0.3, eR=1.6, sR=0.5))
    return o, cam((-0.8, 0.9, -1.8), (0.0, 2.8, 5.6), (-0.7, 1.0, -1.4), (0.0, 3.0, 5.6), k_(t, L16 - .1, W_LIKE), fov=64, t=t), ROOM, {}
def s31(t):   # Like tiny toys.: close, she pinches one tiny house and puts it on the shelf like a toy, the roof-people inside wave
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    Hd, M, P = crumble(o, 0.6, 4.6, t, TEACHER, dict(aR=-2.2, eR=0.6, sR=0.2), yaw=math.pi * 0.85)
    hm = hand_mat(M, 'crumble', P, 1); tiny(o, pt(hm, (0, -0.15, 0.05)), 9, 0.34, math.pi)
    return o, cam((0.2, 2.6, 2.0), (0.9, 2.5, 5.0), (0.25, 2.6, 2.4), (0.9, 2.5, 5.0), k_(t, W_LIKE - .1, HEL), fov=50, t=t), ROOM, {}
def s32(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle, dim
    o = []; room(o, t, wall=True)
    return ncu(o, t, HEL, L18 - .3, DIM, HELLY, flat=True, d0=1.6, d1=1.35)
def s33(t):   # Then she looked at me.: over Milo's shoulder: Miss Crumble slowly turns her head to him, glasses flash
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    Hd, M, P = crumble(o, CR[0], CR[1], t, SIDEEYE, dict(aL=-0.3), yaw=math.pi + 0.5 * (1 - k_(t, L18, X('looked', L18) + .2)))
    rayburst(o, pt(Hd, (0.15, 0.05, 0.4)), t, X('me', L18), PAPER, 0.4, 0.3)
    milo(o, MILO[0], MILO[1], t, SCARED, dict(), yaw=0.3, nood=SCARED)
    return o, cam((MILO[0] - 0.8, 2.8, MILO[1] - 2.2), (CR[0], 2.4, CR[1]), (MILO[0] - 0.7, 2.75, MILO[1] - 1.9), (CR[0], 2.4, CR[1]), k_(t, L18 - .1, L19), fov=50, t=t), ROOM, {}
def s34(t):   # I said, my dog ate it.: Milo shrugs smooth, finger guns, SMUG; a thought bubble with a dog chewing paper
    o = []; room(o, t, wall=True)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SMUG, dict(aL=-1.5, eL=0.2, aR=-1.5, eR=0.2, sL=0.3, sR=0.3, tilt=0.08), yaw=-0.15, nood=HAMFLAT)
    k = k_(t, W_DOG - .2, W_DOG + .1)
    if k > 0:
        c = pt(Hd, (-0.9, 0.8, 0.0))
        sph(o, T(*c) @ S(0.55 * k, 0.4 * k, 0.1), PAPER, 0.3, 0.5, shadow=False)
        for j, r in enumerate((0.1, 0.07)): sph(o, T(*pt(Hd, (-0.45 + 0.15 * j, 0.35 - 0.12 * j, 0.0))) @ S(r * k), PAPER, 0.3, 0.5, shadow=False)
        box(o, T(c[0], c[1], c[2] + 0.12) @ S(k), 0.2, 0.12, 0.05, C('#C98A3A'), 0.06, 0.3, face=HAPPY)
        hw(o, T(c[0] + 0.25, c[1] - 0.05, c[2] + 0.14) @ RZ(0.5), 0.4 * k)
    return o, close(MILO, 3.6, 3.2, k_(t, L19 - .1, N2), t, h=2.45, yaw=-0.2), ROOM, {}
def s35(t):   # Noodle: "Bro."
    o = []; room(o, t, wall=True); return ncu(o, t, N2, N2 + .4, ROOM, flat=True)
def s36(t):   # You don't have a dog.: Noodle on Milo's shoulder, deadpan; Milo's smile melts, sweat
    o = []; room(o, t, wall=True)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SMUG if t < X('dog', W_YOU20) else SCARED, dict(aL=-0.4), yaw=-0.2,
                    nood=HAMSHOUT if talking(t, W_YOU20, L21 - .3) else HAMFLAT, nscale=0.78)
    if t > X('dog', W_YOU20): sweat(o, Hd, t)
    return o, close((MILO[0] + 0.35, MILO[1]), 3.0, 2.6, k_(t, W_YOU20 - .1, L21), t, h=2.4, yaw=0.15), ROOM, {}
def s37(t):   # My house shook.: outside, Milo's black-and-gold house rattles hard, snow falls off the roof
    o = []
    sh = 0.08 * math.sin(t * 45) * k_(t, L21, L21 + .2)
    street(o, t, gone=(0, 1, 2, 3, 4, 5, 6), custom={7: (hmat(7, 2.6, 0.03 * abs(math.sin(t * 38)), 0.03 * math.sin(t * 29), sh), *MILO_H)})
    for j in range(10): sph(o, T(6.2 + 0.4 * math.sin(j * 2.1), 5.6 - 4.0 * ((t * 1.3 + j / 10) % 1), -19.0 + 0.6 * math.cos(j * 1.7)) @ S(0.1), PAPER, 0.3, 0.5, shadow=False)
    return o, cam((-1.8, 3.0, -8.0), (6.2, 3.0, -19.0), (-1.6, 3.0, -8.6), (6.2, 3.0, -19.0), k_(t, L21 - .1, N3), fov=54, t=t, shake=0.04 + 0.03 * abs(math.sin(t * 20))), DAY, {}
def s38(t):   # Noodle: "Bro."
    o = []; room(o, t, wall=True); return ncu(o, t, N3, N3 + .4, ROOM, flat=True)
def s39(t):   # Ask her.: Noodle leans to Milo's ear and whispers, Milo's eyes light up (STAR)
    o = []; room(o, t, wall=True)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SIDEEYE if t < W_ASK + .4 else SMUG, dict(tilt=0.1), yaw=-0.3, nood=HAMSHOUT if talking(t, W_ASK, L23 - .2) else HAM, nscale=0.78, narms=1.0)
    rayburst(o, pt(Hd, (0.0, 0.4, 0.3)), t, W_ASK + .5, YEL, 0.6, 0.35)
    return o, close((MILO[0] + 0.3, MILO[1]), 2.8, 2.4, k_(t, W_ASK - .1, L23), t, h=2.4, yaw=0.35), ROOM, {}
def s40(t):   # So I asked.: low angle, Milo raises his hand, cool, the class turns
    o = []; room(o, t, wall=True)
    classroom(o, t, fn=lambda i: dict(face=VSHOCK, paper=False))
    Hd, M, P = milo(o, MILO[0], MILO[1], t, SMUG, dict(aR=-2.9 * k_(t, L23, L23 + .3), eR=0.2, aL=-2.6, eL=2.0, sL=0.35), nood=HAM)
    return o, cam((MILO[0] + 0.6, 1.0, MILO[1] + 4.2), (MILO[0], 2.8, MILO[1]), (MILO[0] + 0.55, 1.05, MILO[1] + 3.8), (MILO[0], 2.9, MILO[1]), k_(t, L23 - .1, W_DID), fov=58, t=t), ROOM, {}
def s41(t):   # Did you grade last week's homework?: two-shot, Milo asks with finger guns, Miss Crumble's eyebrows jump
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    milo(o, MILO[0], MILO[1], t, SMUG, dict(aR=-1.5, eR=0.2, sR=0.3), yaw=0.35, nood=HAM)
    crumble(o, CR[0], CR[1], t, TEACHER if t < X('homework', W_DID) else SHOCK, dict(aL=-0.3))
    return o, cam((-2.6, 2.6, 1.0), (1.4, 2.2, 3.2), (-2.4, 2.6, 1.4), (1.4, 2.2, 3.2), k_(t, W_DID - .1, L24), fov=54, t=t), ROOM, {}
def s42(t):   # She went pale.: close, her face drains (grey-blue, desaturated), glasses slide down
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    crumble(o, CR[0], CR[1], t, SCARED, dict(aL=-0.5, aR=-0.5))
    u = k_(t, W_PALE - .2, W_PALE + .2)
    return o, close(CR, 3.2, 2.8, k_(t, L24 - .1, W_GRADING), t, h=2.55, yaw=math.pi, up=0.1), ROOM, {'sat': 1.0 - 0.75 * u}
PILE = (TD[0] + 0.3, TD[1])
def s43(t):   # Grading is her homework. She forgot.: low angle, a tower of ungraded papers on her desk up to the ceiling, it wobbles
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    n = int(6 + 34 * k_(t, W_GRADING - .2, W_GRADING + .6))
    for j in range(n): hw(o, T(PILE[0] + 0.04 * math.sin(j * 1.9 + t * 3 * (j > 20)), 0.95 + 0.11 * j, PILE[1]) @ RX(-math.pi / 2) @ RZ(0.3 * math.sin(j)), 1.0)
    crumble(o, CR[0], CR[1], t, VSHOCK if t > W_FORGOT24 - .1 else SCARED, dict(aL=-2.6, eL=1.2, aR=-2.6, eR=1.2, sL=0.5, sR=0.5))
    return o, cam((0.2, 0.9, 0.4), (TD[0] - 0.4, 3.2, TD[1]), (0.4, 0.95, 0.8), (TD[0] - 0.4, 3.5, TD[1]), k_(t, W_GRADING - .1, L25), fov=62, t=t, shake=0.05 * pulse(t, W_FORGOT24, .35)), ROOM, {}
def s44(t):   # Her own house flew onto my desk!: her lilac house zooms in through the window and lands on Milo's desk; Milo STAR
    o = []; room(o, t, wall=True); shelf_houses(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, GRIN if t < W_DESK25 else STAR, dict(aL=-1.5, eL=0.2, aR=-1.5, eR=0.2, sL=0.3, sR=0.3), nood=HAMSHOUT)
    mdesk(o)
    tgt = (MILO[0], 0.78, MILO[1] + 0.52)
    p, v = flyto((4.6, 3.3, -7.4), tgt, t, L25 - .05, W_DESK25 - L25 + .05, 1.0)
    if v < 1: mhouse(o, T(*p) @ RY(8 * v) @ S(0.3), *CRUM_H); speedlines(o, p, t, 6, 1.0)
    else: mhouse(o, T(*tgt) @ S(0.3), *CRUM_H)
    dingfx(o, (tgt[0], 1.3, tgt[2]), t, W_DESK25, 0.7, GOLD)
    return o, cam((MILO[0] + 0.3, 2.6, MILO[1] + 3.6), (MILO[0], 1.7, MILO[1]), (MILO[0] + 0.3, 2.5, MILO[1] + 3.2), (MILO[0], 1.8, MILO[1]), k_(t, L25 - .1, W_AND25), fov=56, t=t, shake=0.04 * pulse(t, W_DESK25, .3)), ROOM, {}
def s45(t):   # And every house flew home!: all the little houses leap off the shelves and stream out through the windows; the class jumps up
    o = []; room(o, t, wall=True)
    classroom(o, t, fn=lambda i: dict(face=STAR, paper=False, arms=1.0, jump=0.2 * abs(math.sin(t * 7 + i))))
    for j, p0 in enumerate(WALLSLOTS):
        w = (-4.6, 0.0, 4.6)[j % 3]
        p, v = flyto(p0, (w, 3.3, -7.6), t, HOMEB + 0.012 * j, 0.7, 1.5)
        if v < 1: tiny(o, p, j, 0.3, math.pi, 6 * v)
    return o, cam((0.3, 3.8, 5.2), (0.0, 2.2, -6.0), (0.3, 3.6, 4.8), (0.0, 2.6, -6.0), k_(t, W_AND25 - .1, L26), fov=64, t=t), ROOM, {}
CAGE = (-4.6, -6.6)
def s46(t):   # The class bunny yelled.: the class bunny in its cage on the window sill, ears up
    o = []; room(o, t, wall=True)
    cage(o, T(CAGE[0], 1.1, CAGE[1]))
    bunny(o, T(CAGE[0], 1.13, CAGE[1]) @ S(1.2), t, HAM, 0.0)
    return o, cam((CAGE[0] + 0.8, 2.0, CAGE[1] + 3.0), (CAGE[0], 1.6, CAGE[1]), (CAGE[0] + 0.7, 1.95, CAGE[1] + 2.6), (CAGE[0], 1.6, CAGE[1]), k_(t, L26 - .1, PAT), fov=50, t=t), ROOM, {}
def s47(t):   # PATRYK!: the bunny screams, the cage bars rattle, the windows shake
    o = []; room(o, t, wall=True)
    cage(o, T(CAGE[0] + 0.02 * math.sin(t * 60), 1.1, CAGE[1]))
    bunny(o, T(CAGE[0], 1.13, CAGE[1]) @ S(1.5 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (CAGE[0], 2.2, CAGE[1] + 0.4), t, PAT, YEL, 2.0, .5)
    return o, cam((CAGE[0] + 0.6, 1.9, CAGE[1] + 2.6), (CAGE[0], 1.8, CAGE[1]), (CAGE[0] + 0.5, 1.9, CAGE[1] + 2.2), (CAGE[0], 1.8, CAGE[1]), k_(t, PAT, PAT + .8), fov=52, t=t, shake=0.06), ROOM, {'flash': .4 * pulse(t, PAT, .15)}
def s48(t):   # Everybody threw their homework,: the whole class throws the sheets up, paper rain
    o = []; room(o, t)
    classroom(o, t, fn=lambda i: dict(face=(STAR, GRIN, GIRLLAUGH)[i % 3], paper=False, arms=1.0, jump=0.15 * abs(math.sin(t * 7 + i))))
    paper_rain(o, t, L27 + .2, 50, (0, 0, -2.5), 5.0)
    milo(o, MILO[0], MILO[1], t, STAR, dance(t), nood=HAMSHOUT)
    return o, cam((0.4, 3.4, 6.2), (0, 2.0, -2.0), (0.4, 3.2, 5.6), (0, 2.2, -2.0), k_(t, L27 - .1, W_POT), fov=62, t=t), ROOM, {}
PT = (-1.4, 3.6)
def s49(t):   # ...and the potato sang.: Papa Frita pops up in front of the board and sings, papers falling
    o = []; room(o, t)
    potato(o, T(PT[0], 0, PT[1]) @ RY(math.pi) @ S(0.9), t, 1.0)
    paper_rain(o, t, L27 + .2, 30, (PT[0], 0, PT[1] - 1.5), 3.0, seed=5)
    return o, cam((PT[0] + 0.5, 2.6, PT[1] - 4.0), (PT[0], 1.9, PT[1]), (PT[0] + 0.4, 2.5, PT[1] - 3.6), (PT[0], 2.0, PT[1]), k_(t, W_POT - .1, PAPA), fov=54, t=t), ROOM, {}
def party(o, t):
    room(o, t)
    classroom(o, t, fn=lambda i: dict(face=(STAR, GRIN, GIRLLAUGH)[i % 3], paper=i % 2 == 0, hold=2.0, arms=1.0, jump=0.2 * abs(math.sin(t * 7 + i))))
    potato(o, T(PT[0], 0, PT[1]) @ RY(math.pi) @ S(0.9), t, 1.0)
    crumble(o, CR[0] + 1.6, CR[1] - 0.2, t, GIRLLAUGH, dance(t, 1.0, GIRLLAUGH), glasses=True)
    milo(o, MILO[0], MILO[1], t, STAR, dance(t), nood=HAMSHOUT, narms=1.0)
    paper_rain(o, t, PAPA - .3, 40, (0, 0, -1.0), 6.0, seed=7)
def s50(t):   # PAPA FRITAS: party, even Miss Crumble dances
    o = []; party(o, t)
    return o, cam((-6.2, 3.4, 4.8), (0.5, 1.8, 0.0), (-5.8, 3.3, 4.4), (0.5, 1.9, 0.0), k_(t, PAPA, PAPA + 1.4), fov=60, t=t), ROOM, {}
def s51(t):   # overhead party
    o = []; party(o, t)
    return o, cam((0, 6.6, 6.0), (0, 0.0, -0.5), (0, 6.3, 5.6), (0, 0.2, -0.5), k_(t, PAPA + 1.4, L28), fov=62, t=t), ROOM, {}
def s52(t):   # Then she gave new homework.: she slaps a fresh sheet on Milo's desk, SIDEEYE (still no smile); Milo's face drops
    o = []; room(o, t)
    u = k_(t, L28 + .1, X('homework', L28))
    Hd, M, P = crumble(o, MILO[0] + 1.5, MILO[1] + 0.9, t, SIDEEYE, dict(aL=-1.4, eL=0.3), yaw=-math.pi / 2 - 0.3)
    milo(o, MILO[0], MILO[1], t, STAR if u < 0.7 else CRY, dict(), nood=HAM)
    mdesk(o); hw(o, T(MILO[0] + 0.8 * (1 - u), 0.8 + 0.6 * (1 - u), MILO[1] + 0.55) @ RX(-math.pi / 2 * u), 1.0)
    return o, cam((MILO[0] - 0.6, 2.6, MILO[1] + 3.6), (MILO[0] + 0.5, 1.6, MILO[1] + 0.4), (MILO[0] - 0.5, 2.5, MILO[1] + 3.2), (MILO[0] + 0.5, 1.6, MILO[1] + 0.4), k_(t, L28 - .1, N4), fov=56, t=t, shake=0.04 * pulse(t, X('homework', L28), .25)), ROOM, {}
def s53(t):   # Noodle: "Bro. Tasty.": Noodle holds the sheet, takes a big bite
    o = []; room(o, t)
    return ncu(o, t, N4, L30 - .3, ROOM, face0=HAM, flat=False, arms=1.0, sheet=1.0 - 0.5 * k_(t, W_TASTY, W_TASTY + .6))
def s54(t):   # Noodle ate mine.: Milo CRY, Noodle on his shoulder with puffed cheeks, paper crumbs
    o = []; room(o, t)
    Hd, M, P = milo(o, MILO[0], MILO[1], t, CRY, dict(aL=-0.5, eL=1.6, sL=0.2, aR=-0.5, eR=1.6, sR=0.2), nood=STAR, nscale=0.8)
    mdesk(o)
    for j in range(6): box(o, T(MILO[0] + 0.72 + 0.3 * math.sin(j * 2.2), 2.1 - 1.2 * ((t * 1.2 + j / 6) % 1), MILO[1] + 0.2 + 0.2 * math.cos(j)) @ RZ(j), 0.05, 0.05, 0.005, PAPER, 0.004, 0.3, shadow=False)
    return o, close((MILO[0] + 0.3, MILO[1]), 3.2, 2.8, k_(t, L30 - .1, W_BEC), t, h=2.35, yaw=0.1), ROOM, {}
def s55(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_THE1 - .1, s02), (L2 - .1, s03), (W_WINTER - .1, s04), (L3 - .1, s05), (W_HIS3 - .1, s06), (W_FLEW3 - .1, s07),
        (L4 - .1, s08), (W_NOBODY - .1, s09), (L5 - .1, s10), (W_PLAYERS - .1, s11), (N1 - .1, s12), (W_THATS - .1, s13), (L7 - .1, s14),
        (W_MISS - .1, s15), (L8 - .1, s16), (L9 - .1, s17), (W_NO9 - .1, s18), (L10 - .1, s19), (W_HER10 - .1, s20), (L11 - .1, s21),
        (W_TWO - .1, s22), (L12 - .1, s23), (L13 - .1, s24), (HU - .08, s25), (HU2 - .08, s26), (HU3 - .08, s27), (L15 - .1, s28),
        (W_HIS15 - .1, s29), (L16 - .1, s30), (W_LIKE - .1, s31), (HEL - .1, s32), (L18 - .1, s33), (L19 - .1, s34), (N2 - .1, s35),
        (W_YOU20 - .1, s36), (L21 - .1, s37), (N3 - .1, s38), (W_ASK - .1, s39), (L23 - .1, s40), (W_DID - .1, s41), (L24 - .1, s42),
        (W_GRADING - .1, s43), (L25 - .1, s44), (W_AND25 - .1, s45), (L26 - .1, s46), (PAT - .08, s47), (L27 - .1, s48), (W_POT - .1, s49),
        (PAPA - .08, s50), (PAPA + 1.4, s51), (L28 - .1, s52), (N4 - .1, s53), (L30 - .1, s54), (W_BEC - .1, s55)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['FORGET HOMEWORK', '= LOSE YOUR HOUSE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['forget', 'your', 'homework,'], ['your', 'house.'], ['winter', 'break.'], ['one', 'page.'], ['shrank'], ['Nobody', 'breathes.'],
               ['player.'], ['don\'t', 'do', 'homework.'], ['your', 'house.'], ['Miss', 'Crumble.'], ['never', 'smiles.'], ['Now.'],
               ['Socks.'], ['sandwich.'], ['No', 'homework.'], ['drawing.'], ['flew', 'in.'], ['twins'], ['one', 'shelf.'],
               ['basketball.'], ['caught', 'fire.'], ['whole', 'town'], ['tiny', 'toys.'], ['looked', 'at', 'me.'], ['dog', 'ate', 'it.'],
               ['have', 'a', 'dog.'], ['shook.'], ['Ask', 'her.'], ['grade'], ['pale.'], ['her', 'homework.'], ['She', 'forgot.'],
               ['my', 'desk!'], ['flew', 'home!'], ['bunny'], ['potato'], ['Tasty.'], ['ate', 'mine.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 53
