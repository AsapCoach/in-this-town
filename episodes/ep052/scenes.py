"""Episode 52 (the big evening skating party at the town ice rink, new Ice Rink set: a glossy ice sheet inside white boards with
a red top rail and a gate, string lights on poles, a cocoa stand, benches, snowy lawns and the town's houses around it, an ice
machine): in this town, if you fall down, everybody who sees it takes your stuff.
Frame 1: Milo's big face at the boards, the rink full of skaters and a crowd behind; FIRST_HIT 0.3 s: a kid behind him slips and
lands on his back, and his hat, scarf and little house fly into the hands of the people who saw it.
Short setting-only roll call (one kid slipped, two hundred people saw it, now he owns one sock; everybody skates holding the wall).
Milo (player skin + skates) "players don't fall, players glide", Noodle: "Bro. You never skated." Milo's legs go two ways, the
whole town turns, phones up; he grabs the cocoa lady, she falls, her cocoa and her car fly to the crowd. The ice machine comes in
spinning with Dan dribbling on its roof ({huss} 26.2 s, ball on fire, machine bouncing), the ice cracks, everybody slips at once
like dominoes, shoes/scarves/houses fly everywhere, and a penguin saw it all: a penguin owns the whole town -> {helly}.
Everybody lies there with nothing except Milo; the penguin skates over and pushes. Noodle: "Bro. Hold on." Noodle rolls his
hamster ball under Milo's feet: he doesn't fall, he rolls, so fast the penguin slips, everybody sees it, everybody takes their
stuff back. The cocoa lady yells ({patryk} from the bunny on her stand), everybody skates again, the potato spins singing
({papa_fritas} 56.3 s). Backfire (one fast beat): Noodle stops his ball, Milo falls on his face, "Bro. I saw that.", Noodle takes
Milo's jacket, because... -> loops into line 1.
No mayor (ep50 had him), no rival villain: a one-off penguin, Noodle saves the day and then backfires on the hero."""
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

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF'); WOOD = C('#B9824A')
DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINKC = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A'); FIRE = C('#FF7A1A')
FIRE2 = C('#FFD23A'); GREEN = C('#7BE07A'); PURP = C('#8A5CF0'); ICE = C('#DDF3FF'); ICE2 = C('#BFE6FA'); SNOW = C('#F4F8FF')
STEEL = C('#C9CDD6'); GLASS = C('#BFE9FF'); COCOA = C('#7A4A2A'); BLK = C('#1E1E24')
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['slip'] = dict(CHARS['kid1'], shirt=C('#2CC4C4'), hairstyle='messy', hair=C('#C7652C'), face=GRIN, stripe=PAPER)
CHARS['cocoa'] = dict(CHARS['adult1'], shirt=C('#FF6FA8'), pants=C('#6B3E1F'), shoes=C('#6B3E1F'), hairstyle='bun', hair=C('#E4E4EA'), face=GIRL, sleeve='long')
CHARS['milotee'] = dict(CHARS['milo'], player=False, shirt=PAPER)
EVE = dict(ENV_GOLD, sunc=hexc('#FFE2C0', 2.35), sky=hexc('#F4B9C8', 0.95), top=hexc('#6A6AC8', 0.9), fog=hexc('#F0C4D0', 0.95))
DIM = dict(ENV_GOLD, sunc=hexc('#B9AEE8', 1.75), sky=hexc('#8F8CC4', 0.85), gnd=hexc('#6A6280', 0.6), fog=hexc('#9C98C8', 0.9), top=hexc('#4E4A86', 0.85))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_EVERY1 = X('everybody'); L2 = X('And'); W_SKATING = X('skating'); W_PARTY = X('party'); L3 = X('One'); W_TWO = X('Two')
W_NOW3 = X('Now'); W_SOCK = X('sock'); L4 = X('So'); W_SUPER = X('Super'); L5 = X('But'); W_PLAYERS = X('Players'); W_GLIDE = X('glide')
N1 = X('Bro'); W_YOU = X('You', N1); L7 = X('I', N1); W_MY = X('My', L7); L8 = X('The', W_MY); W_PHONES = X('Phones'); L9 = X('I', W_PHONES)
W_GRAB = X('grabbed'); W_LADY = X('lady', W_GRAB); L10 = X('She'); W_HER = X('Her'); W_CAR = X('car'); L11 = X('Then', W_CAR)
W_SPIN = X('spinning'); L12 = X('Dan'); W_DRIB = X('dribbling'); HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1)
L13 = X('The', HU3); W_CRACK = X('cracked'); W_EVERY13 = X('Everybody', L13); W_LIKE = X('Like'); L14 = X('Shoes'); W_HOUSES = X('houses', L14)
W_AND14 = X('And', L14); W_PENG = X('penguin', W_AND14); L15 = X('Now', W_PENG); W_OWNS = X('owns', L15); HEL = X('What')
L16 = X('Everybody', HEL); W_EXCEPT = X('Except'); L17 = X('Then', W_EXCEPT); W_AND17 = X('and', L17); W_PUSH = X('pushed')
N2 = X('Bro', W_PUSH); W_HOLD = X('Hold'); L19 = X('Noodle', W_HOLD); W_IDIDNT = X('I', L19); W_ROLLED2 = X('I', W_IDIDNT + .5)
L20 = X('I', W_ROLLED2 + .3); W_THE20 = X('the', L20); W_EVERY20 = X('Everybody', L20); L21 = X('So', W_EVERY20)
L22 = X('The', L21); PAT = X('Patryk'); L23 = X('Everybody', PAT); W_POT = X('potato'); PAPA = X('Papa'); L24 = X('Then', PAPA)
N3 = X('Bro', L24); L26 = X('I', N3 + .8); W_AND26 = X('And', L26); W_BEC = X('Because')
CRACK0 = W_CRACK - .15                                           # the ice cracks
FALL0 = W_EVERY13 + .2                                           # everybody slips at once
SLIP_P = W_THE20 + .2                                            # the penguin slips
def env_at(t): return EVE

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def flyto(p0, p1, t, t0, dur=0.7, h=2.0):
    u = k_(t, t0, t0 + dur); return arc_p(p0, p1, u, h), u
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def blades(o, root, P, who='milo'):
    """skate blades under a person() drawn with root/pose"""
    sc = CHARS[who].get('scale', 1.0); R = root @ T(0, P.get('bounce', 0.0), 0) @ S(sc)
    for side, key, kk_ in ((-1, 'lL', 'kL'), (1, 'lR', 'kR')):
        a = P.get(key, 0.0); kb = P.get(kk_, 0.9 * max(0.0, a))
        N = R @ T(side * 0.22, 0.92, 0) @ RX(a) @ T(0, -0.46, 0) @ RX(kb)
        box(o, N @ T(0, -0.47, 0.035), 0.05, 0.03, 0.2, BLK, 0.02, 0.4)
        box(o, N @ T(0, -0.53, 0.05), 0.018, 0.04, 0.3, STEEL, 0.01, 0.95, 0.1)
def lying(x, z, yaw, f, y=0.02):
    """root of someone falling onto their back: f 0 standing .. 1 flat on the ice"""
    e = ease(f); return T(x, y + 0.22 * e, z) @ RY(yaw) @ RX(-1.45 * e)
def faceplant(x, z, yaw, f, y=0.02):
    e = ease(f); return T(x, y + 0.22 * e, z) @ RY(yaw) @ RX(1.45 * e)

# ---------- minis on skates (kit.mini with a root matrix, skates and an optional phone)
def mini2(o, R0, i, t, face=HAPPY, arms=0.0, nod=0.0, lean=0.0, phone=False, skates=True, yaw=0.0, jump=0.0):
    r = random.Random(i * 31 + 7); sh, pa, ha = C(r.choice(_kit._SH)), C(r.choice(_kit._PA)), C(r.choice(_kit._HA)); s = r.uniform(0.94, 1.1)
    R = R0 @ T(0, jump + (0.08 if skates else 0.0), 0) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    a = -2.75 * arms + sw * (1 - arms) if not phone else -1.35
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, pa, 0.08, 0.25)
        if skates: box(o, R @ T(q * 0.22, -0.02, 0.05), 0.03, 0.05, 0.26, STEEL, 0.01, 0.9, 0.1)
        A = R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a)
        box(o, A @ T(0, -0.28, 0), 0.178, 0.3, 0.2, sh, 0.09, 0.3); box(o, A @ T(0, -0.7, 0), 0.155, 0.18, 0.17, SKIN, 0.085, 0.3)
    To = R @ T(0, 0.92, 0) @ RX(lean)
    box(o, To @ T(0, 0.48, 0), 0.45, 0.48, 0.26, sh, 0.1, 0.3)
    if i % 4 == 1: box(o, To @ T(0, 0.9, 0.05), 0.48, 0.1, 0.32, (RED, YEL, BLUE, GREEN)[i % 3], 0.08, 0.3)   # a scarf
    H = To @ T(0, 0.98, 0) @ RX(nod) @ T(0, 0.34, 0)
    box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, ha, 0.11, 0.3); box(o, H @ T(0, 0.05, -0.315), 0.398, 0.3, 0.085, ha, 0.08, 0.3)
    if i % 3 == 0: box(o, H @ T(0, -0.2, -0.31), 0.42, 0.5, 0.1, ha, 0.095, 0.35)
    if i % 5 == 2: cone(o, H @ T(0, 0.55, 0) @ S(0.36, 0.42, 0.36), (RED, BLUE, GREEN, PURP)[i % 4], 0.3); sph(o, H @ T(0, 1.0, 0) @ S(0.1), PAPER, 0.2)   # bobble hat
    if phone:
        Pm = R @ T(0, 1.8 - 0.69 * math.cos(1.35), 0.69 * math.sin(1.35) + 0.05)
        box(o, Pm @ T(0, 0.1, 0) @ RX(-0.25), 0.17, 0.27, 0.025, BLK, 0.02, 0.5)
        box(o, Pm @ T(0, 0.1, 0.0) @ RX(-0.25) @ T(0, 0, -0.03), 0.14, 0.23, 0.005, C('#9FE8FF'), 0.005, 0.6, 1.4, shadow=False)
def sk(o, x, z, i, t, yaw=0.0, glide=True, **kw):
    """a skater mini gliding on the ice (sways)"""
    sw = 0.08 * math.sin(t * 2.2 + i) if glide else 0.0
    mini2(o, T(x, 0.02, z) @ RY(yaw) @ RZ(sw), i, t, **kw)
def down(o, x, z, i, t, f, yaw=0.0, face=VSHOCK, **kw):
    mini2(o, lying(x, z, yaw, f), i, t, face=face, arms=0.7 * ease(f), **kw)

# ---------- props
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
def sock(o, M, col=None):
    col = col or C('#E23B3B'); box(o, M @ T(0, 0.3, 0), 0.12, 0.3, 0.12, col, 0.08, 0.3); box(o, M @ T(0, 0.05, 0.12), 0.12, 0.1, 0.22, col, 0.08, 0.3)
    box(o, M @ T(0, 0.58, 0), 0.13, 0.05, 0.13, PAPER, 0.04, 0.3)
def scarf(o, M, col=None):
    col = col or C('#FFC21A')
    for i in range(5): box(o, M @ T(0, 0.0, -0.4 + 0.2 * i) @ RX(0.25 * math.sin(i)), 0.18, 0.04, 0.11, (col, PAPER)[i % 2], 0.03, 0.3)
def bobble(o, M, col=None):
    col = col or C('#3B7BE2'); cone(o, M @ S(0.36, 0.42, 0.36), col, 0.3); sph(o, M @ T(0, 0.45, 0) @ S(0.11), PAPER, 0.2); tor(o, M @ S(0.37, 0.25, 0.37), PAPER, 0.3)
def shoe(o, M, col=None):
    col = col or C('#F4F4F6'); box(o, M @ T(0, 0.12, 0), 0.15, 0.12, 0.3, col, 0.07, 0.4); box(o, M @ T(0, -0.03, 0.02), 0.03, 0.04, 0.32, STEEL, 0.01, 0.9)
def car(o, M, col=None):
    col = col or C('#FF6FA8')
    box(o, M @ T(0, 0.45, 0), 0.75, 0.28, 1.35, col, 0.14, 0.6); box(o, M @ T(0, 0.88, -0.1), 0.6, 0.22, 0.7, col, 0.12, 0.6)
    box(o, M @ T(0, 0.88, 0.6), 0.55, 0.17, 0.02, C('#8FD0FF'), 0.02, 0.8, 0.3)
    for q in (-1, 1):
        for w in (-0.8, 0.8): cyl(o, M @ T(q * 0.72, 0.22, w) @ RZ(1.57) @ S(0.22, 0.08, 0.22), INK, 0.3)
    for q in (-1, 1): sph(o, M @ T(q * 0.45, 0.5, 1.35) @ S(0.1), C('#FFF6C8'), 0.5, 1.5, shadow=False)
def cup(o, M):
    cyl(o, M @ T(0, 0.18, 0) @ S(0.15, 0.18, 0.15), PAPER, 0.4); cyl(o, M @ T(0, 0.37, 0) @ S(0.13, 0.01, 0.13), COCOA, 0.3)
    for i in range(3): sph(o, M @ T(0.04 * i - 0.04, 0.5 + 0.08 * i, 0) @ S(0.05), PAPER, 0.1, 0.5, shadow=False)
ITEMS = ('hat', 'scarf', 'shoe', 'sock', 'house', 'shoe', 'scarf', 'hat')
def item(o, kind, M, i=0):
    if kind == 'hat': bobble(o, M, (RED, BLUE, GREEN, PURP)[i % 4])
    elif kind == 'scarf': scarf(o, M, (YEL, RED, CYAN)[i % 3])
    elif kind == 'shoe': shoe(o, M)
    elif kind == 'sock': sock(o, M, (RED, BLUE, GREEN)[i % 3])
    elif kind == 'house': chouse(o, M @ S(0.35), i)
    elif kind == 'car': car(o, M @ S(0.4))
    elif kind == 'cup': cup(o, M)
def crown(o, M):
    cyl(o, M @ S(0.3, 0.1, 0.3), GOLD, 0.9, 0.3)
    for i in range(5): cone(o, M @ T(0.26 * math.cos(i * 1.257), 0.18, 0.26 * math.sin(i * 1.257)) @ S(0.07, 0.16, 0.07), GOLD, 0.9, 0.3)

# ---------- the penguin (one-off, our own design)
def penguin(o, M, t, face=HAPPY, flip=0.0, s=1.0, crown_on=False, lean=0.0):
    R = M @ S(s) @ RX(lean)
    sph(o, R @ T(0, 0.62, 0) @ S(0.46, 0.6, 0.42), BLK, 0.5)
    sph(o, R @ T(0, 0.58, 0.16) @ S(0.36, 0.5, 0.3), PAPER, 0.4)
    H = R @ T(0, 1.32, 0.02); box(o, H, 0.32, 0.27, 0.28, C('#F7F3EA'), 0.16, 0.35, face=face)
    box(o, H @ T(0, 0.16, -0.05), 0.34, 0.14, 0.27, BLK, 0.12, 0.4); box(o, H @ T(0, -0.02, -0.2), 0.34, 0.3, 0.1, BLK, 0.08, 0.4)
    cone(o, H @ T(0, -0.1, 0.34) @ RX(1.57) @ S(0.09, 0.18, 0.06), ORANGE, 0.4)
    for q in (-1, 1):
        box(o, R @ T(q * 0.46, 0.7, 0) @ RZ(q * (0.25 + 1.2 * flip)) @ T(0, -0.25, 0), 0.07, 0.3, 0.16, BLK, 0.06, 0.4)
        box(o, R @ T(q * 0.2, 0.04, 0.12), 0.13, 0.04, 0.18, ORANGE, 0.03, 0.4)
    if crown_on: crown(o, H @ T(0, 0.36, 0))
    return H

# ---------- Noodle's hamster ball
def hball(o, c, t, roll=0.0, face=HAM, r=0.58, arms=0.5, nood=True, scale=1.0):
    x, y, z = c
    if nood:
        run = abs(roll) > 0.01
        noodle(o, T(x, y - r * 0.95, z) @ S(scale), {'face': face, 'arms': arms, 'bounce': 0.04 * abs(math.sin(t * 14)) if run else 0.0}, t=t)
    Bm = T(x, y, z) @ RX(roll)
    n = 20
    for Rm in (RY(0.0), RY(math.pi / 2), RX(math.pi / 2)):
        for i in range(n):
            a = 2 * math.pi * i / n
            box(o, Bm @ Rm @ T(r * math.cos(a), r * math.sin(a), 0) @ RZ(a), 0.025, 0.1, 0.025, GLASS, 0.02, 0.95, 0.35, shadow=False)

# ---------- the ice machine
def machine(o, M, t, dan_on=False, fire=0.0, bounce=0.0):
    R = M @ T(0, bounce, 0)
    box(o, R @ T(0, 0.75, 0), 0.95, 0.5, 1.5, C('#3B7BE2'), 0.14, 0.5); box(o, R @ T(0, 0.75, 0), 0.97, 0.08, 1.52, PAPER, 0.04, 0.5)
    box(o, R @ T(0, 1.5, 0.2), 0.85, 0.25, 1.0, C('#5FA0F0'), 0.12, 0.5)
    box(o, R @ T(0, 1.3, 1.5), 0.6, 0.2, 0.02, C('#8FD0FF'), 0.02, 0.8, 0.3)
    for q in (-1, 1):
        sph(o, R @ T(q * 0.6, 0.9, 1.52) @ S(0.13), C('#FFF6C8'), 0.5, 2.2, shadow=False)
        for w in (-1.0, 1.0): cyl(o, R @ T(q * 0.95, 0.3, w) @ RZ(1.57) @ S(0.3, 0.1, 0.3), INK, 0.3)
    cyl(o, R @ T(0, 0.25, -1.6) @ RZ(1.57) @ S(0.25, 0.9, 0.25), C('#E23B3B'), 0.4)             # the brush
    box(o, R @ T(0, 0.8, 1.53), 0.35, 0.2, 0.02, C('#F7F3EA'), 0.05, 0.3, face=GRIN)            # a happy face on the front
    if dan_on:
        Hd = person(o, 'dan', 'dan', R @ T(0, 1.75, 0.1), {**idle(t), 'face': STAR, 'aR': -0.6 - 0.5 * abs(math.sin(t * math.pi / 0.45)), 'eR': 0.4, 'sR': 0.15}, t)
        bball(o, pt(R @ T(0, 1.75, 0.1), (0.55, drib(t, 0.45), 0.35)), ORANGE, 0.26, t * 6, fire, t)
def bball(o, p, col=None, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, ORANGE if col is None else col, 0.6)
    for a in (0.0, 1.57): cyl(o, R @ RY(a) @ RZ(1.57) @ S(1.01, 0.02, 1.01), INK, 0.3)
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
def speedlines(o, p, t, n=10, L=1.6, vert=False):
    for i in range(n):
        off = (p[0] + 0.7 * math.sin(i * 2.4), p[1] + 0.35 * (i % 5) - 0.7, p[2] + 0.3 * math.cos(i * 1.3))
        box(o, T(*off), 0.012, L * 0.4 if vert else 0.012, 0.012 if vert else L * 0.4, PAPER, 0.01, 0.2, 1.5, shadow=False)
def icespray(o, p, t, t0, s=1.0, dur=0.6, n=16, seed=1):
    d = t - t0
    if d < 0 or d > dur: return
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); v = r.uniform(0.6, 1.4) * s
        sph(o, T(p[0] + math.cos(a) * v * d * 3, p[1] + r.uniform(0.5, 1.5) * s * d * 3 - 5 * d * d, p[2] + math.sin(a) * v * d * 3) @ S(0.06 * s), PAPER, 0.5, 0.5, shadow=False)

# ---------- the rink
RXH = 6.0; RZ0 = -13.0; RZ1 = 2.2; RC = (RZ0 + RZ1) / 2; RH = (RZ1 - RZ0) / 2
GATEX = 0.6
MILO = (0.6, 3.7); STAND = (-8.2, -1.0)
def cracks(o, c, k, n=9, seed=5):
    if k <= 0: return
    r = random.Random(seed)
    for i in range(n):
        a = i * 6.28 / n + r.uniform(-0.2, 0.2); x, z = c; L = r.uniform(3.0, 7.0) * k
        for j in range(5):
            a2 = a + r.uniform(-0.4, 0.4); seg = L / 5
            nx, nz = x + math.cos(a2) * seg, z + math.sin(a2) * seg
            if abs(nx) > RXH - 0.2 or not (RZ0 + 0.2 < nz < RZ1 - 0.2): break
            box(o, T((x + nx) / 2, 0.035, (z + nz) / 2) @ RY(-a2), seg / 2, 0.006, 0.03, C('#3A5A7A'), 0.004, 0.3, shadow=False)
            x, z = nx, nz
def boards(o, t):
    # white boards with a red rail; a gap for the gate at the front
    for q in (-1, 1):
        box(o, T(q * (RXH + 0.1), 0.45, RC), 0.1, 0.45, RH + 0.2, PAPER, 0.04, 0.4); box(o, T(q * (RXH + 0.1), 0.93, RC), 0.14, 0.05, RH + 0.22, RED, 0.03, 0.4)
    box(o, T(0, 0.45, RZ0 - 0.1), RXH + 0.2, 0.45, 0.1, PAPER, 0.04, 0.4); box(o, T(0, 0.93, RZ0 - 0.1), RXH + 0.22, 0.05, 0.14, RED, 0.03, 0.4)
    for x0, x1 in ((-RXH - 0.2, GATEX - 0.7), (GATEX + 0.7, RXH + 0.2)):
        box(o, T((x0 + x1) / 2, 0.45, RZ1 + 0.1), (x1 - x0) / 2, 0.45, 0.1, PAPER, 0.04, 0.4); box(o, T((x0 + x1) / 2, 0.93, RZ1 + 0.1), (x1 - x0) / 2 + 0.02, 0.05, 0.14, RED, 0.03, 0.4)
    for i, x in enumerate((-4.5, -2.4, 3.0, 5.0)): box(o, T(x, 0.45, RZ1 + 0.21), 0.7, 0.3, 0.01, (BLUE, YEL, GREEN, PINKC)[i], 0.01, 0.3)   # little ad panels
def lights(o, t):
    poles = [(-RXH - 0.9, RZ1 + 0.9), (RXH + 0.9, RZ1 + 0.9), (-RXH - 0.9, RZ0 - 0.9), (RXH + 0.9, RZ0 - 0.9), (-RXH - 0.9, RC), (RXH + 0.9, RC)]
    for x, z in poles: cyl(o, T(x, 2.6, z) @ S(0.07, 2.6, 0.07), C('#6B4226'), 0.3)
    cols = (C('#FF4F6B'), C('#FFD23F'), C('#4FB8FF'), C('#5BE07A'), C('#FF7AD8'))
    for (a, b) in ((0, 2), (1, 3), (0, 1), (2, 3), (4, 5)):
        p, q = poles[a], poles[b]
        for i in range(19):
            u = i / 18; x = p[0] + (q[0] - p[0]) * u; z = p[1] + (q[1] - p[1]) * u; y = 5.1 - 0.8 * math.sin(math.pi * u)
            sph(o, T(x, y, z) @ S(0.11), cols[(i + a) % 5], 0.5, 2.0, shadow=False)
def cocoa_stand(o, t, bunny_on=False):
    x, z = STAND
    box(o, T(x, 0.6, z), 1.1, 0.6, 0.8, C('#B9824A'), 0.06, 0.3); box(o, T(x, 1.22, z), 1.2, 0.05, 0.9, C('#F7F3EA'), 0.04, 0.3)
    for q in (-1, 1): box(o, T(x + q * 1.05, 1.9, z - 0.7), 0.05, 0.7, 0.05, C('#6B4226'), 0.03, 0.3)
    for i in range(6): box(o, T(x - 1.0 + 0.4 * i, 2.62, z - 0.2), 0.2, 0.05, 0.75, (RED, PAPER)[i % 2], 0.03, 0.3)
    for i in range(3): cup(o, T(x - 0.5 + 0.5 * i, 1.27, z + 0.3) @ S(0.8))
    box(o, T(x, 0.75, z + 0.82), 0.7, 0.2, 0.02, C('#FFF3DC'), 0.02, 0.3)
def rink(o, t, town=True, crack=None):
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), SNOW, checker=2.0)
    box(o, T(0, -0.05, RC), RXH, 0.07, RH, ICE, 0.02, 0.95, 0.05, checker=0.0)
    for x in (-3.0, 0.0, 3.0): box(o, T(x, 0.025, RC), 0.03, 0.002, RH - 0.2, C('#E8453C') if x == 0 else C('#6FA8E8'), 0.002, 0.5, shadow=False)
    cyl(o, T(0, 0.025, RC) @ S(1.6, 0.002, 1.6), C('#6FA8E8'), 0.5, shadow=False); cyl(o, T(0, 0.028, RC) @ S(1.5, 0.002, 1.5), ICE, 0.9, shadow=False)
    boards(o, t); lights(o, t); cocoa_stand(o, t)
    for x, z in ((RXH + 1.8, -2.0), (RXH + 1.8, -7.0)): box(o, T(x, 0.35, z), 0.3, 0.06, 1.2, C('#B9824A'), 0.03, 0.3); box(o, T(x + 0.25, 0.7, z), 0.05, 0.35, 1.2, C('#B9824A'), 0.03, 0.3)
    k = k_(t, CRACK0, CRACK0 + .5) if crack is None else crack
    if k > 0 and t < L21 + .3: cracks(o, MCH, k)
    if town:
        for i, x in enumerate((-13, -6.5, 0, 6.5, 13)):
            wc, rc = HOUSE_COLS[i % 6]; house(o, x, -20.5, C(wc), C(rc), w=4.2, h=3.4, d=3.2)
            for q in (-1, 1): box(o, T(x + q * 1.15, 3.4 + 0.78, -20.5) @ RZ(-q * 0.6), 1.2, 0.07, 1.7, SNOW, 0.06, 0.2)
        for i, z in enumerate((-9, -1, 7)):
            for q in (-1, 1):
                wc, rc = HOUSE_COLS[(i * 2 + (q > 0)) % 6]; house(o, q * 15.5, z, C(wc), C(rc), ry=-q * math.pi / 2, w=4.0, h=3.2, d=3.2)
        for x, z in ((-11, -16), (-3.5, -16.5), (3.5, -16.5), (10.5, -16), (11.5, 3.5), (-11.5, 4.5)): pine_tree(o, x, z, 1.1)
MCH = (0.5, -5.5)
SKS = [(x, z) for x, z in grid(5, 7, 2.0, 1.75, 0.0, 0.6, 0.35, 21) if abs(x) < RXH - 0.7 and RZ0 + 0.7 < z < RZ1 - 0.8]
SPECF = [(x, z) for x, z in grid(8, 2, 1.25, 1.2, -1.0, 4.6, 0.2, 22) if abs(x - MILO[0]) > 1.4] + [(x, z) for x, z in grid(2, 9, 1.2, 1.5, -8.0, 1.8, 0.2, 23) if abs(z - STAND[1]) > 1.6]
PHONEROW = [(x, z) for x, z in grid(7, 2, 1.15, 1.1, 0.6, 4.4, 0.15, 25)]
SPECB = [(x, z) for x, z in grid(9, 2, 1.3, 1.2, 0.0, -14.2, 0.2, 24)]
def skaters(o, t, spots=None, fn=None, face=None, seed=0):
    for i, (x, z) in enumerate(SKS if spots is None else spots):
        d = dict(face=([GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face), yaw=math.sin(i * 1.3) * 0.7)
        if fn: d.update(fn(i, x, z) or {})
        sk(o, x, z, i + seed, t, **d)
def specs(o, t, spots=None, fn=None, face=None, seed=0, phone=False):
    for i, (x, z) in enumerate((SPECF + SPECB) if spots is None else spots):
        yaw = math.atan2(0.0 - x, RC - z) * 0.7
        d = dict(face=([GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face), yaw=yaw, phone=phone, skates=False)
        if fn: d.update(fn(i, x, z) or {})
        mini2(o, T(x, 0.0, z), i + seed, t, **d)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, root=None, skates=True, who='milo'):
    M = root if root is not None else T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, who, 'milo', M @ T(0, 0.1 if skates else 0.0, 0), P, t)
    if skates: blades(o, M @ T(0, 0.1, 0), P, who)
    if nood is not None: noodle(o, M @ T(0.72, 2.02 if skates else 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0, root=None, skates=True):
    M = root if root is not None else T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}
    Hd = person(o, who, who, M @ T(0, 0.1 if skates else 0.0, 0), P, t)
    if skates: blades(o, M @ T(0, 0.1, 0), P, who)
    return Hd, M, P
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, ball=False):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if ball: hball(o, (0, 2.35, 0), t, nood=False, r=0.62)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}

# ================= shots
KS = (-1.2, 0.2)                                              # the kid who slips in frame 1 (on the ice behind Milo)
def s01(t):   # FRAME 1: Milo's big face at the boards, skaters behind; 0.3 s: a kid slips on his back, his stuff flies to the people who saw it
    o = []; hit = t > FIRST_HIT; rink(o, t)
    skaters(o, t, [(x, z) for x, z in SKS if z < -1.5], fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 2 == 0 else GRIN), seed=10)
    specs(o, t, [(x, z) for x, z in SPECF if 3.0 < z < 4.2 and (1.6 < x - MILO[0] < 5 or -5 < x - MILO[0] < -3.0)], fn=lambda i, x, z: dict(face=STAR if hit else GRIN, yaw=math.pi * (0.85 if x < 0 else -0.85)), seed=14)
    f = k_(t, 0.05, FIRST_HIT + .05)
    Hk = person(o, 'slip', 'slip', lying(KS[0], KS[1], 0.3, f, 0.12), {**idle(t), 'face': VSHOCK, 'aL': -2.4 * f, 'aR': -2.4 * f, 'lL': 0.8 * f, 'lR': -0.2 * f}, t)
    icespray(o, (KS[0], 0.1, KS[1]), t, FIRST_HIT, 1.0)
    for j, kind in enumerate(('hat', 'scarf', 'house')):
        p, v = flyto((KS[0], 0.8, KS[1]), ((-2.6, 3.0, -1.6)[j], 2.2, (3.3, 3.4, 3.3)[j]), t, FIRST_HIT + .05 + .08 * j, 0.6, 1.6)
        if v > 0: item(o, kind, T(*p) @ RY(5 * v) @ S(0.7 + 0.3 * v), j)
    milo(o, *MILO, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3, skates=False)
    dingfx(o, (-3.0, 2.6, 3.7), t, FIRST_HIT + .6, 0.8, GOLD)
    return o, cam((0.3, 3.1, 8.4), (-0.3, 2.5, 0.0), (0.3, 3.1, 8.1), (-0.3, 2.5, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), EVE, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...everybody who sees it takes your stuff.: the kid flat on the ice, people behind the boards hug his hat, scarf, shoe
    o = []; rink(o, t)
    person(o, 'slip', 'slip', lying(0.0, 1.0, 0.2, 1.0, 0.12), {**idle(t), 'face': CRY, 'aL': -2.4, 'aR': -2.4, 'lL': 0.6}, t)
    for j, (x, kind) in enumerate(((-1.7, 'hat'), (0.4, 'scarf'), (2.3, 'shoe'))):
        mini2(o, T(x, 0.0, 3.4), 30 + j, t, face=STAR, arms=0.0, skates=False, yaw=math.pi)
        item(o, kind, T(x, 1.75, 3.0) @ RY(0.4), j)
    return o, cam((0.6, 3.6, -3.2), (0.3, 1.4, 2.6), (0.5, 3.5, -2.7), (0.3, 1.5, 2.6), k_(t, W_EVERY1 - .1, L2), fov=56, t=t), EVE, {}
def s03(t):   # And tonight is the big skating party: wide: the whole rink, string lights, the town around it
    o = []; rink(o, t); skaters(o, t, seed=30); specs(o, t, seed=35)
    return o, cam((0.5, 7.5, 13.0), (0, 0.5, -5.0), (0.4, 7.0, 12.0), (0, 0.5, -5.0), k_(t, L2 - .1, W_PARTY), fov=62, t=t), EVE, {}
def s04(t):   # ...party at the town ice rink.: low over the ice, skaters glide past, confetti
    o = []; rink(o, t)
    skaters(o, t, [(x + 1.5 * math.sin(t * 0.8 + z), z) for x, z in SKS if z < -1.5], fn=lambda i, x, z: dict(arms=1.0 if i % 3 == 0 else 0.0, face=STAR if i % 2 else GRIN), seed=40)
    confetti(o, (0, 6.5, -4.0), t - W_PARTY, n=60, seed=4, spread=5)
    return o, cam((0.3, 1.9, 3.2), (0, 2.0, -6.0), (0.3, 1.9, 2.6), (0, 2.2, -6.0), k_(t, W_PARTY - .1, L3), fov=58, t=t), EVE, {}
def s05(t):   # One kid slipped.: a kid's feet fly up, he lands on his back, ice spray
    o = []; rink(o, t)
    f = k_(t, X('slipped') - .2, X('slipped') + .15)
    person(o, 'kid1', 'kid1', lying(0.0, -2.0, 0.3, f, 0.12), {**idle(t), 'face': VSHOCK, 'aL': -2.4 * f, 'aR': -2.4 * f, 'lL': 1.0 * f}, t)
    icespray(o, (0.0, 0.1, -2.0), t, X('slipped') + .1, 1.2)
    skaters(o, t, [(x, z) for x, z in SKS if z < -4], fn=lambda i, x, z: dict(face=VSHOCK), seed=50)
    return o, cam((1.6, 2.1, 3.0), (0, 1.0, -2.2), (1.5, 2.0, 2.6), (0, 0.9, -2.2), k_(t, L3 - .1, W_TWO), fov=54, t=t, shake=0.04 * pulse(t, X('slipped') + .1, .3)), EVE, {}
def s06(t):   # Two hundred people saw it.: overhead: the whole crowd round the boards turns and stares, VSHOCK
    o = []; rink(o, t, town=False)
    specs(o, t, fn=lambda i, x, z: dict(face=VSHOCK if t > W_TWO + .2 else HAPPY), seed=60)
    skaters(o, t, [(x, z) for x, z in SKS if abs(x) > 1.5 or abs(z + 2) > 1.5], fn=lambda i, x, z: dict(face=VSHOCK, yaw=math.atan2(-x, -2 - z)), seed=61)
    person(o, 'kid1', 'kid1', lying(0.0, -2.0, 0.3, 1.0, 0.12), {**idle(t), 'face': CRY, 'aL': -2.4, 'aR': -2.4, 'lL': 1.0}, t)
    return o, cam((0.0, 16.0, 6.0), (0, 0.0, -4.5), (0.0, 15.2, 5.4), (0, 0.0, -4.5), k_(t, W_TWO - .1, W_NOW3), fov=58, t=t), EVE, {}
def s07(t):   # Now he owns one sock.: close: the kid sits on the ice, all his stuff gone, holding one red sock, CRY
    o = []; rink(o, t)
    Hd, M, P = body(o, 'kid1', 0.0, -2.0, t, CRY, dict(lL=-1.5, lR=-1.5, kL=0.0, kR=0.0, aR=-1.6, eR=0.6, aL=-0.3), y=-0.5, skates=False)
    sock(o, T(*pt(M, (0.63, 1.25, 0.85))) @ RZ(0.3) @ S(0.9))
    rayburst(o, pt(M, (0.63, 1.6, 0.9)), t, W_SOCK, C('#FFFFFF'), 0.6, 0.35)
    return o, cam((0.5, 1.9, 2.0), (0.0, 1.3, -2.0), (0.4, 1.9, 1.6), (0.0, 1.3, -2.0), k_(t, W_NOW3 - .1, L4), fov=50, t=t), EVE, {}
WALL = [(RXH - 0.6, z) for z in (-10.5, -8.6, -6.7, -4.8, -2.9, -1.0)]
def s08(t):   # So everybody skates holding the wall.: a line of skaters creeps along the boards, hands on the rail, SIDEEYE
    o = []; rink(o, t)
    u = k_(t, L4 - .3, W_SUPER + 1.0)
    for i, (x, z) in enumerate(WALL):
        mini2(o, T(x, 0.02, z + 0.9 * u), 80 + i, t, face=SIDEEYE, arms=0.35, skates=True, yaw=0.0, lean=0.15)
    return o, cam((1.0, 2.0, 3.6), (RXH - 0.6, 1.2, -5.0), (1.2, 2.0, 3.2), (RXH - 0.6, 1.2, -5.0), k_(t, L4 - .1, W_SUPER), fov=52, t=t), EVE, {}
def s09(t):   # Super slow.: high angle: everybody inches along the boards, a snail-slow crawl
    o = []; rink(o, t)
    u = k_(t, W_SUPER - .3, L5 + .5)
    for i in range(20):
        side = i % 2; z = RZ0 + 0.8 + (i // 2) * 1.4 + 0.3 * u
        mini2(o, T((RXH - 0.6) * (1 if side else -1), 0.02, z), 90 + i, t, face=SIDEEYE, arms=0.3, lean=0.12, yaw=0.0)
    return o, cam((RXH - 3.2, 5.5, 3.5), (RXH - 0.8, 0.6, -6.0), (RXH - 3.0, 5.3, 3.0), (RXH - 0.8, 0.6, -6.0), k_(t, W_SUPER - .1, L5), fov=56, t=t), EVE, {}
def s10(t):   # But me? I'm a player.: low angle, Milo at the gate in skates, arms crossed, SMUG
    o = []; rink(o, t)
    Hd, M, P = milo(o, *MILO, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), nood=HAM)
    rayburst(o, pt(Hd, (0.2, 0.35, 0.35)), t, X('player'), C('#FFFFFF'), 0.6, 0.4)
    skaters(o, t, [(x, z) for x, z in SKS if z < -1], seed=100)
    return o, cam((MILO[0] + 0.5, 1.0, MILO[1] + 5.4), (MILO[0], 2.9, MILO[1]), (MILO[0] + 0.45, 1.05, MILO[1] + 5.0), (MILO[0], 3.0, MILO[1]), k_(t, L5 - .1, W_PLAYERS), fov=58, t=t), EVE, {}
def s11(t):   # Players don't fall. Players glide.: Milo leans back on the rail, finger guns, shades down, SMUG
    o = []; rink(o, t)
    g = k_(t, X('Players', W_PLAYERS + .2) - .1, W_GLIDE + .2)
    Hd, M, P = milo(o, *MILO, t, SMUG, dict(aL=-1.5 * g, eL=0.2, aR=-1.5 * g, eR=0.2, lean=-0.12 * g, sL=0.3, sR=0.3), yaw=-0.3, nood=HAM)
    rayburst(o, pt(Hd, (0.15, 0.1, 0.3)), t, W_GLIDE, C('#FFFFFF'), 0.6, 0.4)
    return o, close(MILO, 3.9, 3.4, k_(t, W_PLAYERS - .1, N1), t, h=2.35, yaw=-0.25), EVE, {}
def s12(t):   # Noodle: "Bro."
    o = []; rink(o, t); return ncu(o, t, N1, N1 + .4, EVE, flat=True)
def s13(t):   # You never skated.: Noodle on Milo's shoulder, deadpan; Milo looks down at the ice and sweats
    o = []; rink(o, t)
    Hd, M, P = milo(o, *MILO, t, SCARED if t > X('skated') - .2 else SIDEEYE, dict(nod=0.35, aL=-0.4), yaw=-0.2, nood=HAMSHOUT if talking(t, W_YOU, L7 - .3) else HAMFLAT, nscale=0.78)
    for i in range(3): sph(o, T(*pt(Hd, (0.3 + 0.05 * i, 0.15 - 0.2 * ((t * 1.5 + i * 0.3) % 1), 0.3))) @ S(0.04, 0.06, 0.04), C('#9FE8FF'), 0.9, 0.3, shadow=False)
    return o, close((MILO[0] + 0.35, MILO[1]), 3.2, 2.8, k_(t, W_YOU - .1, L7), t, h=2.45, yaw=0.15), EVE, {}
MI = (GATEX, 1.2)                                               # Milo on the ice, just inside the gate
def s14(t):   # I stepped on the ice.: feet close-up: one skate touches the ice, it slides away
    o = []; rink(o, t)
    u = k_(t, L7, W_MY)
    Hd, M, P = milo(o, MI[0], MI[1] + 0.9 * (1 - u), t, SCARED, dict(lL=0.35 * u, lR=-0.25 * u, aL=-0.8, aR=-0.8, sL=0.6, sR=0.6), yaw=math.pi, nood=SCARED)
    return o, cam((MI[0] + 1.2, 1.5, MI[1] - 4.6), (MI[0], 1.2, MI[1] + 0.4), (MI[0] + 1.1, 1.4, MI[1] - 4.2), (MI[0], 1.1, MI[1] + 0.4), k_(t, L7 - .1, W_MY), fov=52, t=t), EVE, {}
def split_pose(u): return dict(lL=-1.35 * u, lR=1.35 * u, kL=0.0, kR=0.0, aL=-1.6, aR=-1.6, sL=1.3, sR=1.3)
def s15(t):   # My legs went two ways.: Milo drops into the splits, VSHOCK, Noodle clings on
    o = []; rink(o, t)
    u = back(k_(t, W_MY, X('ways') + .1))
    Hd, M, P = milo(o, MI[0], MI[1], t, VSHOCK, split_pose(u), y=-0.8 * u, nood=VSHOCK, narms=1.0)
    icespray(o, (MI[0], 0.1, MI[1]), t, X('ways'), 1.0)
    return o, cam((MI[0] + 0.2, 1.6, MI[1] + 4.2), (MI[0], 1.2, MI[1]), (MI[0] + 0.2, 1.5, MI[1] + 3.8), (MI[0], 1.1, MI[1]), k_(t, W_MY - .1, L8), fov=54, t=t, shake=0.05 * pulse(t, X('ways'), .3)), EVE, {}
def s16(t):   # The whole town turned.: the crowd behind the boards all turn their heads to Milo at once
    o = []; rink(o, t)
    tu = k_(t, L8 + .3, X('turned') + .1)
    specs(o, t, [(x, z) for x, z in SPECF if x < -6], fn=lambda i, x, z: dict(face=SIDEEYE, yaw=math.pi / 2 * tu + (1 - tu) * -0.3), seed=160)
    skaters(o, t, [(x, z) for x, z in SKS if x < -1], fn=lambda i, x, z: dict(face=SIDEEYE, yaw=1.2 * tu), seed=165)
    return o, cam((-1.0, 2.6, 4.0), (-7.5, 1.9, -3.0), (-1.3, 2.6, 3.6), (-7.5, 2.0, -3.0), k_(t, L8 - .1, W_PHONES), fov=54, t=t), EVE, {}
def s17(t):   # Phones up.: close row of spectators snap their phones up, screens glowing
    o = []; rink(o, t)
    specs(o, t, PHONEROW, fn=lambda i, x, z: dict(face=GRIN, yaw=math.pi, phone=t > W_PHONES + .1), seed=170)
    for x in (-3.0, -1.6, 2.2, 3.6): rayburst(o, (x, 2.0, 4.0), t, W_PHONES + .15, C('#FFFFFF'), 0.4, 0.25)
    return o, cam((0.6, 2.4, -1.2), (0.6, 1.9, 4.5), (0.6, 2.4, -0.7), (0.6, 1.9, 4.5), k_(t, W_PHONES - .1, L9), fov=56, t=t), EVE, {'flash': .15 * pulse(t, W_PHONES + .15, .1)}
def s18(t):   # I wobbled.: Milo windmills his arms, wobbling left and right
    o = []; rink(o, t)
    w = math.sin(t * 9)
    Hd, M, P = milo(o, MI[0], MI[1], t, SCARED, dict(roll=0.2 * w, aL=-2.5 + 0.8 * w, aR=-2.5 - 0.8 * w, sL=0.8, sR=0.8, lL=0.3 * w, lR=-0.3 * w), root=T(MI[0], 0, MI[1]) @ RZ(0.08 * w), nood=VSHOCK, narms=1.0)
    specs(o, t, PHONEROW, fn=lambda i, x, z: dict(yaw=math.pi, phone=True, face=GRIN), seed=180)
    return o, cam((MI[0] + 0.4, 2.4, MI[1] - 4.2), (MI[0], 1.9, MI[1]), (MI[0] + 0.4, 2.3, MI[1] - 3.8), (MI[0], 1.9, MI[1]), k_(t, L9 - .1, X('I', L9 + .2)), fov=52, t=t), EVE, {}
LADY = (-5.2, 0.9)
def s19(t):   # I grabbed the cocoa lady.: Milo slides left and grabs the cocoa lady by her scarf at the boards
    o = []; rink(o, t)
    u = k_(t, W_GRAB - .3, W_LADY)
    mx = MI[0] + (LADY[0] + 0.9 - MI[0]) * ease(u)
    Hd, M, P = milo(o, mx, MI[1] - 0.2, t, SCARED if u < 1 else VSHOCK, dict(aL=-1.6 * u, eL=0.2, aR=-2.2, sR=0.8), yaw=-1.2, nood=VSHOCK, narms=1.0)
    body(o, 'cocoa', LADY[0], LADY[1], t, GIRL if t < W_LADY else SCARED, dict(aR=-1.0, eR=1.4), yaw=0.9)
    cup(o, T(LADY[0] + 0.5, 1.55, LADY[1] + 0.6))
    return o, cam((-2.0, 2.4, 6.2), (-3.6, 1.7, 0.8), (-2.2, 2.4, 5.6), (-4.0, 1.8, 0.8), k_(t, X('I', L9 + .2) - .1, L10), fov=54, t=t), EVE, {}
def s20(t):   # She fell.: the cocoa lady's skates fly up, she lands on her back, the cocoa flies
    o = []; rink(o, t)
    f = k_(t, L10 + .05, X('fell', L10) + .1)
    Hd = person(o, 'cocoa', 'cocoa', lying(LADY[0], LADY[1], 0.9, f, 0.12), {**idle(t), 'face': VSHOCK, 'aL': -2.4 * f, 'aR': -2.4 * f, 'lL': 0.9 * f}, t)
    p, v = flyto((LADY[0] + 0.5, 1.5, LADY[1] + 0.6), (LADY[0] + 0.6, 3.5, LADY[1] + 0.2), t, L10 + .05, 0.45, 0.6)
    cup(o, T(*p) @ RZ(6 * v))
    icespray(o, (LADY[0], 0.1, LADY[1]), t, X('fell', L10) + .05, 1.1)
    milo(o, LADY[0] + 1.3, MI[1] - 0.2, t, VSHOCK, dict(aL=-1.6, aR=-2.2), yaw=-1.2, nood=VSHOCK)
    return o, cam((-2.6, 2.0, 5.0), (LADY[0], 1.0, LADY[1]), (-2.8, 2.0, 4.6), (LADY[0], 0.9, LADY[1]), k_(t, L10 - .1, W_HER), fov=54, t=t, shake=0.05 * pulse(t, X('fell', L10) + .05, .3)), EVE, {}
def s21(t):   # Her cocoa and her car flew to the crowd.: her pink car lifts off the street and lands in the crowd's arms, the cocoa too
    o = []; rink(o, t)
    specs(o, t, [(x, z) for x, z in SPECF if x < -6], fn=lambda i, x, z: dict(face=STAR, arms=1.0, yaw=0.8), seed=210)
    u = k_(t, W_CAR - .4, L11 - .1)
    p = arc_p((-11.5, 0.5, -6.0), (-8.0, 2.9, 2.6), u, 3.5)
    car(o, T(*p) @ RY(2.0 * u) @ S(0.8))
    p2, v = flyto((LADY[0], 0.6, LADY[1]), (-8.0, 2.6, 0.2), t, W_HER + .05, 0.55, 1.4)
    cup(o, T(*p2) @ RZ(3 * v))
    return o, cam((-3.0, 2.6, 6.4), (-8.0, 2.4, 0.5), (-3.2, 2.7, 6.0), (-8.0, 2.5, 0.8), k_(t, W_HER - .1, L11), fov=58, t=t), EVE, {}
def mspin(t): return (t - L11) * 4.0
def mpos(t):
    u = k_(t, L11 - .2, W_SPIN); r = 2.2
    c = (MCH[0] + (1 - u) * 3.0, MCH[1] + (1 - u) * 4.0)
    a = (t - L11) * 2.2
    return (c[0] + r * math.cos(a) * u, c[1] + r * math.sin(a) * u)
def s22(t):   # Then the ice machine came,: the blue ice machine drives in through the gate, headlights, spinning
    o = []; rink(o, t)
    x, z = mpos(t); machine(o, T(x, 0.02, z) @ RY(mspin(t)), t)
    skaters(o, t, [(a, b) for a, b in SKS if (a - x) ** 2 + (b - z) ** 2 > 6], fn=lambda i, a, b: dict(face=VSHOCK), seed=220)
    return o, cam((1.0, 4.2, 7.5), (x, 1.0, z), (1.2, 4.0, 7.0), (x, 1.0, z), k_(t, L11 - .1, W_SPIN), fov=58, t=t), EVE, {}
def s23(t):   # ...spinning in circles.: overhead: the machine carves circles, skaters jump out of the way
    o = []; rink(o, t, town=False)
    x, z = mpos(t); machine(o, T(x, 0.02, z) @ RY(mspin(t)), t)
    for i in range(14):
        a = i * 0.45 + (t - L11) * 2.2; ring_ = 2.2
        box(o, T(MCH[0] + ring_ * math.cos(a), 0.03, MCH[1] + ring_ * math.sin(a)) @ RY(-a), 0.25, 0.005, 0.5, PAPER, 0.005, 0.9, shadow=False)
    skaters(o, t, [(a, b) for a, b in SKS if (a - MCH[0]) ** 2 + (b - MCH[1]) ** 2 > 12], fn=lambda i, a, b: dict(face=VSHOCK, arms=1.0), seed=230)
    return o, cam((0.0, 13.5, 3.0), (0, 0.0, -5.0), (0.0, 13.0, 2.6), (0, 0.0, -5.0), k_(t, W_SPIN - .1, L12), fov=58, t=t), EVE, {}
def s24(t):   # Dan was on the roof, dribbling.: Dan on top of the spinning machine, dribbling, STAR
    o = []; rink(o, t)
    x, z = mpos(t); machine(o, T(x, 0.02, z) @ RY(0.3 * math.sin(t * 2)), t, dan_on=True)
    return o, cam((x + 2.2, 3.3, z + 5.2), (x, 2.9, z), (x + 2.0, 3.3, z + 4.8), (x, 3.0, z), k_(t, L12 - .1, HU), fov=52, t=t), EVE, {}
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def mb(t): return 0.12 * abs(math.sin(t * math.pi / 0.45))
def s25(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the machine bounces
    o = []; rink(o, t)
    x, z = MCH; machine(o, T(x, 0.02, z) @ RY(0.2), t, dan_on=True, fire=1.0, bounce=mb(t))
    return o, cam((x + 1.0, 0.6, z + 5.5), (x, 2.8, z), (x + 0.9, 0.65, z + 5.0), (x, 2.9, z), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), EVE, {}
def s26(t):   # HUSS 2: overhead, every skater bounces to the beat around the burning ball, the ice starts to creak
    o = []; rink(o, t, town=False, crack=0.25 * k_(t, HU2, HU3))
    skaters(o, t, [(a, b) for a, b in SKS if (a - MCH[0]) ** 2 + (b - MCH[1]) ** 2 > 5], fn=lambda i, a, b: dict(face=GRIN, arms=1.0 * (i % 2), jump=0.3 * abs(math.sin(t * 7 + i))), seed=260)
    machine(o, T(MCH[0], 0.02, MCH[1]) @ RY(0.2), t, dan_on=True, fire=1.0, bounce=mb(t))
    return o, cam((0.0, 12.0, 2.5), (0, 0.0, -5.5), (0.0, 11.4, 2.0), (0, 0.0, -5.5), k_(t, HU2 - .1, HU3), fov=60, t=t, shake=huss_shake(t)), EVE, {}
def s27(t):   # HUSS 3: close on Dan, the ball slams the roof, it dents, sparks of ice
    o = []; rink(o, t, crack=0.3)
    x, z = MCH; machine(o, T(x, 0.02, z) @ RY(0.2), t, dan_on=True, fire=1.0, bounce=mb(t) * 1.4)
    icespray(o, (x, 0.2, z + 1.5), t, HU3 + .3, 1.0)
    return o, cam((x + 1.4, 3.3, z + 3.8), (x, 3.2, z), (x + 1.3, 3.3, z + 3.4), (x, 3.2, z), k_(t, HU3 - .1, L13), fov=52, t=t, shake=huss_shake(t) * 1.2), EVE, {}
def s28(t):   # The ice cracked.: low on the ice: cracks shoot out from under the machine toward the camera, BOOM
    o = []; rink(o, t)
    machine(o, T(MCH[0], 0.02, MCH[1]) @ RY(0.2), t, dan_on=True)
    skaters(o, t, [(a, b) for a, b in SKS if b < MCH[1] - 1.0], fn=lambda i, a, b: dict(face=VSHOCK), seed=280)
    return o, cam((0.6, 0.7, 2.8), (MCH[0], 0.3, MCH[1]), (0.6, 0.6, 2.5), (MCH[0], 0.2, MCH[1]), k_(t, L13 - .1, W_EVERY13), fov=60, t=t, shake=0.08 * pulse(t, CRACK0, .5)), EVE, {'flash': .12 * pulse(t, CRACK0, .12)}
def falln(t, i, t0=None, step=0.02): t0 = FALL0 if t0 is None else t0; return k_(t, t0 + step * i, t0 + step * i + 0.35)
def s29(t):   # Everybody slipped at once.: wide: every skater's feet fly up at the same moment
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS):
        down(o, x, z, i + 290, t, falln(t, i, FALL0, 0.0), yaw=math.sin(i * 1.3) * 0.7)
    machine(o, T(MCH[0], 0.02, MCH[1]) @ RY(0.2), t, dan_on=True)
    icespray(o, (0, 0.2, -4), t, FALL0 + .3, 3.0, 0.8, 30)
    return o, cam((0.4, 6.0, 9.5), (0, 0.5, -4.5), (0.4, 5.7, 9.0), (0, 0.5, -4.5), k_(t, W_EVERY13 - .1, W_LIKE), fov=62, t=t, shake=0.06 * pulse(t, FALL0 + .3, .4)), EVE, {}
def s30(t):   # Like dominoes!: the wall line falls one after another toward the camera
    o = []; rink(o, t)
    for i, (x, z) in enumerate(WALL):
        down(o, x, z + 0.9, 80 + i, t, k_(t, W_LIKE + 0.11 * i, W_LIKE + 0.11 * i + 0.35), yaw=0.0)
    return o, cam((1.6, 2.2, 4.2), (RXH - 0.6, 0.9, -5.5), (1.7, 2.1, 3.8), (RXH - 0.6, 0.8, -5.5), k_(t, W_LIKE - .1, L14), fov=52, t=t), EVE, {}
PG = (-3.0, -12.2)                                              # the penguin on the far boards
def pile_top(t): return (PG[0], 0.9 + 1.6 * k_(t, W_PENG, W_OWNS + .2), PG[1])
def s31(t):   # Shoes, scarves, houses, flying everywhere.: stuff flies up off everybody lying on the ice
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS): down(o, x, z, i + 290, t, 1.0, yaw=math.sin(i * 1.3) * 0.7)
    for j in range(24):
        kind = ('shoe', 'shoe', 'scarf', 'scarf', 'house', 'hat')[min(5, int((t - L14) / 0.3) % 6 if j % 3 == 0 else j % 6)]
        s = SKS[j % len(SKS)]; t0 = L14 + 0.05 * j
        p, v = flyto((s[0], 0.5, s[1]), (s[0] * 0.6 + 2 * math.sin(j), 5.5 + (j % 4), s[1] - 2), t, t0, 1.6, 1.0)
        if 0 < v < 1: item(o, ('shoe', 'scarf', 'house', 'hat', 'sock')[j % 5], T(*p) @ RY(5 * v) @ RX(3 * v), j)
    return o, cam((0.4, 2.0, 5.0), (0, 3.6, -5.0), (0.4, 2.0, 4.6), (0, 4.2, -5.0), k_(t, L14 - .1, W_AND14), fov=64, t=t), EVE, {}
def stuffpile(o, t, n, top=None):
    """the penguin's growing pile of everybody's stuff on the far boards"""
    r = random.Random(9)
    for i in range(n):
        lv = i // 4; a = i * 1.7
        p = (PG[0] + 0.9 * math.cos(a) * (1 - lv * 0.12), 0.3 + lv * 0.55, PG[1] + 0.6 * math.sin(a))
        item(o, ('house', 'shoe', 'scarf', 'house', 'hat', 'car')[i % 6], T(*p) @ RY(a), i)
def s32(t):   # And a penguin saw it all.: a tiny penguin on the far boards watches, eyes wide; everything flies to him
    o = []; rink(o, t)
    H = penguin(o, T(PG[0], 0.95, PG[1]) @ RY(0.0), t, VSHOCK if t < W_PENG + .3 else STAR, flip=0.3, s=1.2)
    for j in range(12):
        p, v = flyto((PG[0] + 3 * math.sin(j), 6.0, PG[1] + 6 + j * 0.3), (PG[0], 1.2, PG[1]), t, X('saw', W_PENG) + 0.04 * j, 0.5, 0.6)
        if 0 < v < 1: item(o, ('shoe', 'scarf', 'house', 'hat')[j % 4], T(*p) @ RY(5 * v), j)
    dingfx(o, pt(H, (0, 0.2, 0.4)), t, W_PENG, 0.8, GOLD)
    return o, cam((PG[0] + 0.6, 2.2, PG[1] + 4.8), (PG[0], 1.9, PG[1]), (PG[0] + 0.5, 2.2, PG[1] + 4.3), (PG[0], 1.9, PG[1]), k_(t, W_AND14 - .1, L15), fov=52, t=t), EVE, {}
def s33(t):   # Now a penguin owns the whole town.: low angle: the penguin with a crown on top of a mountain of houses, shoes, scarves, the pink car
    o = []; rink(o, t, town=False)
    n = 24; stuffpile(o, t, n)
    for i, x in enumerate((-13, -6.5, 0, 6.5, 13)): box(o, T(x, 0.02, -20.5), 2.0, 0.02, 1.6, C('#8B6B4A'), 0.02, 0.1)   # empty lots where the houses were
    penguin(o, T(PG[0], 3.6, PG[1]) @ RY(0.2), t, STAR, flip=0.8 + 0.2 * math.sin(t * 6), s=1.2, crown_on=True)
    return o, cam((PG[0] + 2.2, 0.8, PG[1] + 6.0), (PG[0], 4.2, PG[1]), (PG[0] + 2.0, 0.85, PG[1] + 5.5), (PG[0], 4.6, PG[1]), k_(t, L15 - .1, HEL), fov=62, t=t), EVE, {}
def s34(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle, dim
    o = []; rink(o, t)
    return ncu(o, t, HEL, L16 - .3, DIM, HELLY, flat=True, d0=1.6, d1=1.35)
def s35(t):   # Everybody lay there with nothing.: overhead: the whole town lying on the ice, no hats, no shoes, CRY
    o = []; rink(o, t, town=False)
    for i, (x, z) in enumerate(SKS): down(o, x, z, i + 290, t, 1.0, yaw=math.sin(i * 1.3) * 0.7, face=CRY)
    person(o, 'cocoa', 'cocoa', lying(LADY[0], LADY[1], 0.9, 1.0, 0.12), {**idle(t), 'face': CRY, 'aL': -2.4, 'aR': -2.4}, t)
    milo(o, MI[0], MI[1] - 0.5, t, SCARED, dict(aL=-1.6, aR=-1.6, sL=1.2, sR=1.2), nood=SCARED)
    return o, cam((0.0, 14.0, 4.5), (0, 0.0, -4.0), (0.0, 13.4, 4.0), (0, 0.0, -4.0), k_(t, L16 - .1, W_EXCEPT), fov=60, t=t), EVE, {}
def s36(t):   # Except me.: Milo the last one standing, wobbling, SMUG but scared, everybody lying around him
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS[:12]): down(o, x, z, i + 290, t, 1.0, yaw=math.sin(i * 1.3) * 0.7, face=CRY)
    w = math.sin(t * 7)
    Hd, M, P = milo(o, MI[0], MI[1] - 0.5, t, SMUG, dict(aL=-1.6 + 0.3 * w, aR=-1.6 - 0.3 * w, sL=1.2, sR=1.2), root=T(MI[0], 0, MI[1] - 0.5) @ RZ(0.05 * w), nood=SIDEEYE)
    return o, close((MI[0], MI[1] - 0.5), 4.0, 3.5, k_(t, W_EXCEPT - .1, L17), t, h=2.4), EVE, {}
def pgpos(t):
    u = k_(t, L17 + .1, W_AND17 + .2)
    return (PG[0] + (MI[0] - 0.9 - PG[0]) * ease(u), MI[1] - 1.4 + (PG[1] - MI[1] + 1.4) * (1 - ease(u)))
def s37(t):   # Then the penguin skated over...: the crowned penguin glides across the ice straight at Milo, SIDEEYE
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS):
        if x > 2.5: down(o, x, z, i + 290, t, 1.0, yaw=math.sin(i * 1.3) * 0.7, face=CRY)
    x, z = pgpos(t)
    penguin(o, T(x, 0.02, z) @ RY(math.atan2(MI[0] - x, MI[1] - z)), t, SIDEEYE, flip=0.4, s=1.0, crown_on=True)
    milo(o, MI[0], MI[1] - 0.5, t, SCARED, dict(aL=-1.6, aR=-1.6, sL=1.2, sR=1.2), yaw=math.pi * 0.9, nood=SCARED)
    return o, cam((x - 0.6, 2.1, z - 2.9), (MI[0], 1.2, MI[1] - 0.5), (x - 0.6, 2.1, z - 2.7), (MI[0], 1.5, MI[1] - 0.5), k_(t, L17 - .1, W_AND17), fov=56, t=t), EVE, {}
def s38(t):   # ...and pushed.: the penguin's flipper pokes Milo's belly; Milo tips backward
    o = []; rink(o, t)
    f = k_(t, W_PUSH, W_PUSH + .5) * 0.35
    penguin(o, T(MI[0] - 0.2, 0.02, MI[1] - 1.4) @ RY(0.1), t, GRIN, flip=-0.6 + 1.6 * k_(t, W_AND17 + .1, W_PUSH), s=1.0, crown_on=True)
    milo(o, 0, 0, t, VSHOCK, dict(aL=-2.6, aR=-2.6, sL=0.9, sR=0.9), root=lying(MI[0], MI[1] - 0.5, math.pi, f), nood=VSHOCK, narms=1.0)
    return o, cam((MI[0] + 3.4, 1.8, MI[1] - 1.0), (MI[0], 1.5, MI[1] - 1.0), (MI[0] + 3.1, 1.8, MI[1] - 1.0), (MI[0], 1.4, MI[1] - 1.0), k_(t, W_AND17 - .1, N2), fov=54, t=t, shake=0.04 * pulse(t, W_PUSH, .3)), EVE, {}
def s39(t):   # Noodle: "Bro."
    o = []; rink(o, t); return ncu(o, t, N2, N2 + .4, EVE, flat=True)
def s40(t):   # Hold on.: Noodle jumps into his hamster ball on the ice, DETER
    o = []; rink(o, t)
    hball(o, (MI[0] - 0.8, 0.62, MI[1] + 0.4), t, roll=0.0, face=HAMSHOUT if talking(t, W_HOLD, L19 - .3) else HAM, arms=0.8)
    milo(o, 0, 0, t, VSHOCK, dict(aL=-2.6, aR=-2.6, sL=0.9, sR=0.9), root=lying(MI[0], MI[1] - 0.5, math.pi, 0.4), nood=None)
    return o, cam((MI[0] - 0.2, 1.3, MI[1] - 2.6), (MI[0] - 0.8, 0.7, MI[1] + 0.4), (MI[0] - 0.3, 1.2, MI[1] - 2.2), (MI[0] - 0.8, 0.7, MI[1] + 0.4), k_(t, W_HOLD - .1, L19), fov=52, t=t), EVE, {}
def s41(t):   # Noodle rolled his ball under me.: the ball rolls under Milo's skates; Milo pops up onto it
    o = []; rink(o, t)
    u = k_(t, L19, X('under', L19) + .2)
    bx = MI[0] - 0.8 + 0.8 * ease(u); R = 0.62
    hball(o, (bx, R, MI[1] - 0.5 + 0.9 * (1 - u)), t, roll=-u * 4, face=DETER if False else HAMSHOUT, arms=1.0)
    up = k_(t, X('under', L19), X('me', L19) + .2)
    f = 0.4 * (1 - up)
    milo(o, 0, 0, t, VSHOCK if up < 1 else SHOCK, dict(aL=-2.6, aR=-2.6, sL=0.9, sR=0.9), root=lying(MI[0], MI[1] - 0.5, math.pi, f, y=2 * R * 0.85 * up), nood=None)
    return o, cam((MI[0] + 2.6, 1.8, MI[1] - 4.0), (MI[0], 1.2, MI[1] - 0.2), (MI[0] + 2.4, 1.8, MI[1] - 3.6), (MI[0], 1.4, MI[1] - 0.2), k_(t, L19 - .1, W_IDIDNT), fov=56, t=t), EVE, {}
def ride(o, x, z, t, face=STAR, yaw=math.pi, lean=0.1):
    R = 0.62
    hball(o, (x, R, z), t, roll=t * 8, face=HAMSHOUT, arms=1.0)
    return milo(o, 0, 0, t, face, dict(aL=-1.5, aR=-1.5, sL=1.0, sR=1.0, lean=lean, lL=0.2, lR=-0.2), root=T(x, 2 * R - 0.1, z) @ RY(yaw), nood=None)
def s42(t):   # I didn't fall. I rolled.: Milo balances on top of the rolling ball, STAR, arms out
    o = []; rink(o, t)
    x = MI[0] - 1.5 * k_(t, W_IDIDNT, L20)
    ride(o, x, MI[1] - 0.5, t, GRIN if t < W_ROLLED2 else STAR)
    rayburst(o, (x, 2.8, MI[1] - 0.2), t, W_ROLLED2 + .1, C('#FFFFFF'), 0.8, 0.4)
    return o, cam((x + 0.6, 1.9, MI[1] - 5.0), (x, 2.2, MI[1] - 0.5), (x + 0.5, 1.9, MI[1] - 4.5), (x, 2.2, MI[1] - 0.5), k_(t, W_IDIDNT - .1, L20), fov=52, t=t), EVE, {}
def rollpos(t):
    u = k_(t, L20, SLIP_P + .1)
    return (MI[0] - 1.5 + (PG[0] + 1.0 - MI[0] + 1.5) * u * 0.55, MI[1] - 0.5 - 7.0 * u)
def s43(t):   # I rolled so fast,: Milo zooms across the ice on the ball, speed lines, the penguin ahead
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS): down(o, x, z, i + 290, t, 1.0, yaw=math.sin(i * 1.3) * 0.7, face=VSHOCK)
    x, z = rollpos(t); ride(o, x, z, t, STAR, yaw=math.pi, lean=0.3)
    speedlines(o, (x, 1.6, z + 1.5), t, 12, 2.0)
    return o, cam((x + 2.0, 2.4, z - 4.5), (x, 1.5, z), (x + 1.8, 2.4, z - 4.2), (x, 1.5, z), 0.5, fov=58, t=t, shake=0.03), EVE, {}
def s44(t):   # ...the penguin slipped.: the penguin dodges, his feet fly up, he lands on his back; the crown flies off
    o = []; rink(o, t)
    f = k_(t, SLIP_P - .1, SLIP_P + .25)
    px, pz = PG[0] + 0.3, MI[1] - 6.0
    penguin(o, lying(px, pz, 0.4, f, 0.02) @ T(0, 0.0, 0), t, VSHOCK, flip=1.0, s=1.0, crown_on=f < 0.5)
    if f >= 0.5:
        p, v = flyto((px, 1.5, pz), (px + 1.2, 0.1, pz - 1.0), t, SLIP_P + .1, 0.5, 1.5); crown(o, T(*p) @ RZ(4 * v))
    icespray(o, (px, 0.1, pz), t, SLIP_P + .15, 1.2)
    x, z = rollpos(t); ride(o, x, z, t, STAR, yaw=math.pi, lean=0.3)
    return o, cam((px + 2.8, 1.6, pz + 3.0), (px, 0.6, pz), (px + 2.6, 1.5, pz + 2.7), (px, 0.5, pz), k_(t, W_THE20 - .1, W_EVERY20), fov=56, t=t, shake=0.05 * pulse(t, SLIP_P + .15, .3)), EVE, {'flash': .1 * pulse(t, SLIP_P + .15, .12)}
def s45(t):   # Everybody saw it!: everybody lying on the ice lifts their head and points, STAR
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS):
        mini2(o, lying(x, z, math.sin(i * 1.3) * 0.7, 0.55, 0.02), i + 290, t, face=STAR, arms=0.5, nod=0.5)
    specs(o, t, [(x, z) for x, z in SPECF + SPECB if z < 3.0], fn=lambda i, x, z: dict(face=STAR, phone=True), seed=450)
    return o, cam((0.4, 5.0, 6.5), (0, 0.8, -4.5), (0.4, 4.8, 6.0), (0, 0.8, -4.5), k_(t, W_EVERY20 - .1, L21), fov=60, t=t), EVE, {}
def s46(t):   # So everybody took their stuff back.: the pile flies apart, shoes, scarves and houses arc back to everybody
    o = []; rink(o, t)
    for i, (x, z) in enumerate(SKS): sk(o, x, z, i + 290, t, face=STAR, arms=1.0)
    for j in range(22):
        s = SKS[j % len(SKS)]
        p, v = flyto((PG[0], 1.5 + (j % 4) * 0.5, PG[1]), (s[0], 1.8, s[1]), t, L21 + 0.035 * j, 0.6, 3.0)
        if v < 1: item(o, ('house', 'shoe', 'scarf', 'hat', 'sock')[j % 5], T(*p) @ RY(4 * v), j)
    p, v = flyto((PG[0], 2.0, PG[1]), (-11.5, 0.5, -6.0), t, L21 + .1, 0.8, 4.0); car(o, T(*p) @ RY(3 * v) @ S(0.8))
    return o, cam((2.0, 4.0, 7.0), (-1.5, 2.2, -6.0), (1.8, 4.2, 6.5), (-1.5, 2.6, -6.0), k_(t, L21 - .1, L22), fov=62, t=t), EVE, {}
def s47(t):   # The cocoa lady yelled.: the cocoa lady back behind her stand, fists up, YELL
    o = []; rink(o, t)
    body(o, 'cocoa', STAND[0] + 0.3, STAND[1] - 1.2, t, YELL, dict(aL=-2.8, aR=-2.8, eL=0.4, eR=0.4), yaw=0.5, skates=False, y=0.3)
    bunny(o, T(STAND[0] - 0.8, 1.27, STAND[1] + 0.2) @ RY(0.6) @ S(1.2), t, HAM, 0.0)
    return o, cam((STAND[0] + 2.6, 3.0, STAND[1] + 3.6), (STAND[0] + 0.2, 2.3, STAND[1] - 1.4), (STAND[0] + 2.4, 3.0, STAND[1] + 3.2), (STAND[0] + 0.2, 2.4, STAND[1] - 1.4), k_(t, L22 - .1, PAT), fov=52, t=t), EVE, {}
def s48(t):   # PATRYK!: the bunny on the cocoa stand screams, cups jump
    o = []; rink(o, t)
    body(o, 'cocoa', STAND[0], STAND[1] - 1.4, t, VSHOCK, dict(aL=-1.5, aR=-1.5), yaw=0.6, skates=False)
    bunny(o, T(STAND[0] + 0.8, 1.27, STAND[1] + 0.2) @ RY(0.6) @ S(1.7 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (STAND[0] + 1.0, 2.6, STAND[1] + 0.6), t, PAT, YEL, 2.2, .5)
    return o, cam((STAND[0] + 2.4, 2.3, STAND[1] + 3.2), (STAND[0] + 0.8, 2.2, STAND[1]), (STAND[0] + 2.2, 2.3, STAND[1] + 2.8), (STAND[0] + 0.8, 2.3, STAND[1]), k_(t, PAT, PAT + .8), fov=52, t=t, shake=0.06), EVE, {'flash': .4 * pulse(t, PAT, .15)}
def s49(t):   # Everybody skated again,: wide: the whole town skates in a big happy circle
    o = []; rink(o, t)
    for i in range(26):
        a = i * 6.283 / 26 + (t - L23) * 0.9; x = 4.2 * math.cos(a); z = RC + 5.0 * math.sin(a)
        sk(o, x, z, 500 + i, t, yaw=a + math.pi, face=(STAR, GRIN, GIRLLAUGH)[i % 3], arms=1.0 if i % 2 else 0.0)
    return o, cam((0.4, 6.5, 11.5), (0, 0.5, -4.5), (0.4, 6.1, 10.8), (0, 0.5, -4.5), k_(t, L23 - .1, W_POT), fov=62, t=t), EVE, {}
def s50(t):   # ...and the potato spun, singing.: Papa Frita spins in the middle of the rink on skates
    o = []; rink(o, t)
    potato(o, T(0, 0.02, RC) @ RY((t - W_POT) * 9) @ S(0.9), t, 1.0)
    for i in range(10):
        a = i * 0.628 + (t - L23) * 0.9
        if math.sin(a) < 0.3: sk(o, 3.0 * math.cos(a), RC - 0.6 + 2.6 * math.sin(a), 520 + i, t, yaw=a + math.pi, face=STAR, arms=1.0)
    return o, cam((0.5, 3.6, RC + 6.6), (0, 1.8, RC), (0.4, 3.5, RC + 6.0), (0, 1.9, RC), k_(t, W_POT - .1, PAPA), fov=56, t=t), EVE, {}
def party(o, t):
    rink(o, t)
    for i in range(22):
        a = i * 6.283 / 22 + (t - L23) * 0.9; sk(o, 4.2 * math.cos(a), RC + 5.0 * math.sin(a), 540 + i, t, yaw=a + math.pi, face=(STAR, GRIN, GIRLLAUGH)[i % 3], arms=1.0, jump=0.2 * abs(math.sin(t * 7 + i)))
    potato(o, T(0, 0.02, RC) @ RY((t - W_POT) * 9) @ S(0.9), t, 1.0)
def s51(t):   # PAPA FRITAS: party, Milo dances on Noodle's ball near the gate, confetti
    o = []; party(o, t); confetti(o, (0, 7.0, -2.0), t - PAPA, n=80, seed=6, spread=7)
    ride(o, MI[0], MI[1] - 0.2, t, STAR, yaw=0.0, lean=0.0)
    return o, cam((0.6, 3.4, 10.0), (0.0, 2.0, -1.0), (0.5, 3.4, 9.4), (0.0, 2.1, -1.0), k_(t, PAPA, PAPA + 1.4), fov=58, t=t), EVE, {}
def s52(t):   # overhead party
    o = []; party(o, t); confetti(o, (0, 7.0, -2.0), t - PAPA, n=80, seed=6, spread=7)
    ride(o, MI[0], MI[1] - 0.2, t, STAR, yaw=0.0, lean=0.0)
    return o, cam((0, 13.0, 6.0), (0, 0.0, -3.0), (0, 12.4, 5.4), (0, 0.2, -3.0), k_(t, PAPA + 1.4, L24), fov=60, t=t), EVE, {}
def s53(t):   # Then Noodle stopped his ball.: the ball stops dead, Milo flies forward off it
    o = []; rink(o, t)
    st = X('stopped') + .1; u = k_(t, st, st + .5)
    hball(o, (MI[0], 0.62, MI[1] - 0.2), t, roll=0.0, face=HAMFLAT, arms=0.2)
    y = 2 * 0.62 - 0.1 + 0.8 * math.sin(math.pi * u * 0.8) - 1.2 * u
    milo(o, 0, 0, t, VSHOCK, dict(aL=-2.8, aR=-2.8, sL=0.6, sR=0.6), root=T(MI[0], max(y, 0.2), MI[1] - 0.2 + 1.8 * u) @ RX(1.2 * u), nood=None)
    return o, cam((MI[0] + 6.0, 3.0, MI[1] - 1.0), (MI[0], 1.9, MI[1] + 0.5), (MI[0] + 5.8, 3.0, MI[1] - 0.8), (MI[0], 1.7, MI[1] + 0.7), k_(t, L24 - .1, N3), fov=56, t=t), EVE, {}
def s54(t):   # Noodle: "Bro. I saw that.": Noodle deadpan in his ball
    o = []; rink(o, t)
    return ncu(o, t, N3, L26 - .3, EVE, face0=HAMFLAT, d0=3.0, d1=2.6, flat=True, ball=True)
def s55(t):   # I fell on my face.: Milo face-down on the ice, skates in the air, the whole rink laughing with phones up
    o = []; rink(o, t)
    milo(o, 0, 0, t, CRY, dict(aL=-2.8, aR=-2.8, lL=-0.6, lR=-0.4), root=faceplant(MI[0], MI[1] - 1.2, math.pi, 1.0), nood=None)
    skaters(o, t, [(x, z) for x, z in SKS if x < -1.0 and z > -8], fn=lambda i, x, z: dict(face=GIRLLAUGH if i % 2 else GRIN, yaw=1.3, phone=True), seed=550)
    return o, cam((MI[0] + 3.6, 2.4, MI[1] - 2.2), (MI[0] - 0.6, 0.6, MI[1] - 2.0), (MI[0] + 3.3, 2.2, MI[1] - 2.2), (MI[0] - 0.6, 0.5, MI[1] - 2.0), k_(t, L26 - .1, W_AND26), fov=54, t=t), EVE, {}
def s56(t):   # And Noodle took my jacket.: Noodle wears Milo's huge black ASAP COACH jacket like a cape, STAR; Milo in a white tee, CRY
    o = []; rink(o, t)
    milo(o, MI[0] + 0.5, MI[1] - 0.6, t, CRY, dict(aL=-0.5, eL=1.6, sL=0.2, aR=-0.5, eR=1.6, sR=0.2), yaw=-0.3, nood=None, who='milotee')
    nx = MI[0] - 0.9; nz = MI[1] - 0.2
    J = T(nx, 0.02, nz) @ RY(0.3) @ S(1.6)
    noodle(o, J, {'face': STAR, 'arms': 0.8}, t=t)
    box(o, J @ T(0, 0.16, 0.0), 0.39, 0.15, 0.345, C('#17171C'), 0.06, 0.5)
    box(o, J @ T(0, 0.15, 0.35), 0.17, 0.09, 0.005, C('#17171C'), 0.005, 0.5, face=ASAP_COACH, shadow=False)
    for s_ in (-1, 1): box(o, J @ T(s_ * 0.43, 0.2, 0.05) @ RZ(s_ * 0.4), 0.08, 0.2, 0.12, C('#17171C'), 0.05, 0.5)
    for i in range(9): sph(o, J @ T(-0.2 + 0.05 * i, 0.32 - 0.08 * math.sin(math.pi * i / 8), 0.34) @ S(0.025), GOLD, 0.9, 0.3)
    rayburst(o, pt(J, (0, 0.8, 0.5)), t, X('jacket') + .05, GOLD, 0.8, 0.4)
    return o, cam((MI[0] + 0.2, 2.0, MI[1] + 4.2), (MI[0] - 0.1, 1.2, MI[1] - 0.4), (MI[0] + 0.2, 1.9, MI[1] + 3.8), (MI[0] - 0.1, 1.2, MI[1] - 0.4), k_(t, W_AND26 - .1, W_BEC), fov=54, t=t), EVE, {}
def s57(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_EVERY1 - .1, s02), (L2 - .1, s03), (W_PARTY - .1, s04), (L3 - .1, s05), (W_TWO - .1, s06), (W_NOW3 - .1, s07),
        (L4 - .1, s08), (W_SUPER - .1, s09), (L5 - .1, s10), (W_PLAYERS - .1, s11), (N1 - .1, s12), (W_YOU - .1, s13), (L7 - .1, s14),
        (W_MY - .1, s15), (L8 - .1, s16), (W_PHONES - .1, s17), (L9 - .1, s18), (X('I', L9 + .2) - .1, s19), (L10 - .1, s20), (W_HER - .1, s21),
        (L11 - .1, s22), (W_SPIN - .1, s23), (L12 - .1, s24), (HU - .08, s25), (HU2 - .08, s26), (HU3 - .08, s27), (L13 - .1, s28),
        (W_EVERY13 - .1, s29), (W_LIKE - .1, s30), (L14 - .1, s31), (W_AND14 - .1, s32), (L15 - .1, s33), (HEL - .1, s34),
        (L16 - .1, s35), (W_EXCEPT - .1, s36), (L17 - .1, s37), (W_AND17 - .1, s38), (N2 - .1, s39), (W_HOLD - .1, s40),
        (L19 - .1, s41), (W_IDIDNT - .1, s42), (L20 - .1, s43), (W_THE20 - .1, s44), (W_EVERY20 - .1, s45), (L21 - .1, s46),
        (L22 - .1, s47), (PAT - .08, s48), (L23 - .1, s49), (W_POT - .1, s50), (PAPA - .08, s51), (PAPA + 1.4, s52), (L24 - .1, s53),
        (N3 - .1, s54), (L26 - .1, s55), (W_AND26 - .1, s56), (W_BEC - .1, s57)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['FALL DOWN', '= LOSE YOUR STUFF']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['fall', 'down,'], ['your', 'stuff.'], ['skating', 'party'], ['slipped.'], ['one', 'sock.'], ['Super', 'slow.'], ['player.'],
               ['Players', 'glide.'], ['never', 'skated.'], ['two', 'ways.'], ['Phones', 'up.'], ['cocoa', 'lady.'], ['She', 'fell.'],
               ['her', 'car'], ['ice', 'machine'], ['spinning'], ['ice', 'cracked.'], ['Like', 'dominoes!'], ['houses,'], ['penguin'],
               ['whole', 'town.'], ['Except', 'me.'], ['pushed.'], ['Hold', 'on.'], ['I', 'rolled.'], ['slipped.'], ['saw', 'it!'],
               ['stuff', 'back.'], ['yelled.'], ['potato'], ['stopped'], ['saw', 'that.'], ['my', 'face.'], ['my', 'jacket.'],
               ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 52
