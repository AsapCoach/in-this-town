"""Episode 50 (New Year sale in the new Mall set: glossy tiled hall with a pink catwalk runway down the middle, sliding glass doors
at the back under a balcony with a red SALE sign, storefronts with glowing windows and awnings on both side walls, clothes racks,
an escalator up to the balcony, a cash register counter and a skylight in the ceiling): in this town, if you dress like somebody,
the cooler one takes it all.
Frame 1: Milo's big face on the runway in front of the crowd; FIRST_HIT 0.3 s: behind him two kids in the SAME red shirt bump into
each other, the one with shades strikes a pose (gold rays) and the other kid's cap, coins and a little house fly into his arms.
NO roll call (ep49 had one): line 3 stays in the setting (everybody eyes everybody, one kid pulls on the wrong sweater, his house
flies). Milo (player skin) "nobody else has my jacket" (back print shown); Noodle: "Bro. Look at the door." Mayor Hush walks in
through the sliding doors in Milo's EXACT outfit (black jacket, gold chain, grey braids, a tiny top hat on top): twins. Catwalk
battle: the mayor struts and spins, Dan runs on to help Milo ({huss} at 25.0 s, ball on fire, runway shakes), the mayor catches
the ball on one finger: cooler, so Milo's shoes, chain and then his house (through the skylight) fly to the mayor. Pose battle:
they get so cool the whole mall freezes solid (ice floor, icicles on the escalator, a snowman at the cash register) -> {helly}.
Low point: Milo in his socks. Noodle: "Bro. Flip your jacket." Milo flips it inside out: pure gold. The mayor copies him, rips his
jacket and his pants fall down (heart boxers): not cool, everything flies back to Milo; the bunny yells ({patryk}), the ice melts,
the potato sings ({papa_fritas} 56.3 s). Backfire (one fast beat): the whole town bought the gold jacket, Noodle: "Bro. Three
hundred twins.", they are all cooler than Milo, because... -> loops into line 1.
Mayor episode (ep49 had none); hero wins with a player move (Noodle's tip), then the town copies him and he loses."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END
import kit as _kit
import cast as _cast

def X(word, after=0.0):
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF'); WOOD = C('#B9824A')
DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINKC = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A'); FIRE = C('#FF7A1A')
FIRE2 = C('#FFD23A'); WALL = C('#F4E6CC'); GREEN = C('#7BE07A'); PURP = C('#8A5CF0'); MINT = C('#9FE3C8'); GOLDJ = C('#D08A14')
ICE = C('#CFEFFF'); ICE2 = C('#E8F8FF'); FLOOR = C('#EDE6F4'); RUNC = C('#FF4F8A'); GLASS = C('#BFE6FF')
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['twinA'] = dict(CHARS['kid1'], shirt=RED, pants=C('#2E3A5A'), hairstyle='short', hair=C('#4A2E1A'), face=GRIN, stripe=None, badge=BADGE_STAR)
CHARS['twinB'] = dict(CHARS['kid1'], shirt=RED, pants=C('#2E3A5A'), hairstyle='curly', hair=C('#1E1E26'), face=GRIN, stripe=None, badge=BADGE_STAR)
CHARS['sweat'] = dict(CHARS['kid2'], shirt=C('#35B862'), pants=C('#4A4A55'), hairstyle='messy', hair=C('#C7652C'), face=GRIN, sleeve='long')
CHARS['sweat2'] = dict(CHARS['kid2'], shirt=C('#35B862'), pants=C('#7A4D2E'), hairstyle='pony', hair=C('#F2D16B'), face=GIRL, sleeve='long')
CHARS['milos'] = dict(CHARS['milo'], shoes=C('#E4E7EE'), sleeve='long')                         # Milo in his socks
CHARS['mtwin'] = dict(CHARS['milo'], hair=C('#D4D4DA'), scale=1.16, sleeve='long', face=SMUG)   # Mayor Hush in Milo's outfit
CHARS['mtwinb'] = dict(CHARS['mtwin'], pants=C('#FF9FC8'))                                      # ...after his pants fell down
ROOM = dict(ENV_ROOM, sunc=hexc('#FFF2DC', 2.15))
ICEENV = dict(ENV_ROOM, sunc=hexc('#DDF0FF', 2.1), sky=hexc('#E4F4FF', 1.1), gnd=hexc('#BFD8EA', 0.95), fog=hexc('#DCEEFF', 1.0))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_DRESS = X('dress'); W_COOLER1 = X('cooler'); W_TAKES = X('takes'); L2 = X('And'); W_MALL2 = X('mall'); W_NEW = X('New')
L3 = X('Everybody'); W_ONE3 = X('One'); W_SWEATER = X('sweater'); W_HOUSE3 = X('house', W_SWEATER); L4 = X('But')
W_PLAYER = X('player'); W_NOBODY = X('Nobody'); N1 = X('Bro'); W_LOOK = X('Look'); L6 = X('The', W_LOOK); W_OPEN = X('open')
W_WALKED = X('walked'); L7 = X('Black'); W_GOLD7 = X('Gold'); W_BRAIDS = X('Braids'); W_MY7 = X('My', W_BRAIDS); L8 = X('Twins')
W_GASP = X('gasped'); W_WHOS = X("Who's"); L9 = X('The', W_WHOS); W_ONE9 = X('One', L9); W_SPIN = X('spin'); W_CROWD = X('crowd')
L10 = X('Then', W_CROWD); W_DAN = X('Dan'); W_DRIB = X('dribbling'); HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1)
L12 = X('But', HU3); W_CAUGHT = X('caught'); W_FINGER = X('finger'); W_COOLER12 = X('Cooler', L12); W_SHOES12 = X('shoes', L12)
L13 = X('Then', W_SHOES12); W_CHAIN13 = X('chain', L13); W_THEN13 = X('Then', W_CHAIN13); W_HOUSE13 = X('house', W_THEN13); W_ROOF = X('roof')
L14 = X('I', W_ROOF); W_POSE14 = X('pose', L14); W_HE14 = X('He', L14); W_SO14 = X('So', L14); W_FROZE = X('froze'); L15 = X('Icicles')
W_ESC = X('escalator'); W_A15 = X('a', W_ESC); W_SNOWMAN = X('snowman'); HEL = X('What'); L16 = X('I', HEL); W_SOCKS = X('socks')
N2 = X('Bro', W_SOCKS); W_FLIP = X('Flip'); L18 = X('So', W_FLIP); W_FLIPPED = X('flipped'); W_PURE = X('Pure'); L19 = X('The', W_PURE)
W_COPIED = X('copied'); W_RIPPED = X('ripped'); W_AND19 = X('and', W_RIPPED); W_PANTS = X('pants'); W_DOWN = X('down')
L20 = X('Not'); W_EVERY20 = X('Everything', L20); W_MY20 = X('My', L20); W_CHAIN20 = X('chain', W_MY20); W_SHOES20 = X('shoes', W_MY20)
W_HOUSE20 = X('house', W_MY20); PAT = X('Patryk'); L22 = X('The', PAT); W_POT = X('potato'); PAPA = X('Papa'); L24 = X('Then', PAPA)
W_BOUGHT = X('bought'); N3 = X('Bro', L24); W_THREE = X('Three'); L26 = X('And', W_THREE); W_COOLER26 = X('cooler', L26); W_BEC = X('Because')
SHOES_OFF = W_SHOES12 + .1; SHOES_BACK = W_SHOES20 + .1
CHAIN_OFF = W_CHAIN13 + .0; CHAIN_BACK = W_CHAIN20 + .1
GOLD_T = W_FLIPPED + .3; RIP_T = W_RIPPED + .1; PANTS_T = W_PANTS + .1
FREEZE_T = W_FROZE - .2; MELT_T = L22 + .1

# ---------- outfit states (jacket colour, chain, socks, ripped jacket) through the cast's player helpers
ST = dict(chain=True, gold=False, rip=False, socks=False)
_orig_C = _cast.C
def _C(h):
    if h in ('#1F1F26', '#2C2C35'):
        if ST['gold']: return GOLDJ if h == '#1F1F26' else C('#D99A12')
        if ST['rip']: return C('#F8F8F6')
    return _orig_C(h)
_cast.C = _C
def _torso(objs, Tor):
    jc = GOLDJ if ST['gold'] else C('#1F1F26'); cc = C('#D99A12') if ST['gold'] else C('#2A2A32')
    box(objs, Tor @ T(0, 0.5, 0.245), 0.2, 0.44, 0.03, C('#F8F8F6'), 0.02, 0.2)
    box(objs, Tor @ T(0, 0.3, 0.27), 0.192, 0.192, 0.01, C('#F8F8F6'), 0.01, 0.2, face=ASAP_COACH)
    if not ST['rip']:
        box(objs, Tor @ RY(math.pi) @ T(0, 0.56, 0.265), 0.38, 0.38, 0.01, C('#1C1C22') if not ST['gold'] else GOLDJ, 0.01, 0.5, face=ASAP_COACH)
        for sd in (-1, 1):
            box(objs, Tor @ T(sd * 0.3, 0.48, 0.262), 0.105, 0.45, 0.025, jc, 0.022, 0.75, 0.15 if ST['gold'] else 0.0)
            box(objs, Tor @ T(sd * 0.205, 0.44, 0.285), 0.011, 0.38, 0.008, C('#C9CDD6'), 0.006, 0.95)
            box(objs, Tor @ T(sd * 0.25, 0.9, 0.23) @ RZ(sd * 0.5), 0.15, 0.085, 0.07, cc, 0.04, 0.75)
        box(objs, Tor @ T(0, 0.045, 0), 0.462, 0.055, 0.275, C('#26262E') if not ST['gold'] else C('#D99A12'), 0.045, 0.6)
    else:                                                                       # torn jacket: two black rags hang off the shoulders
        for sd in (-1, 1): box(objs, Tor @ T(sd * 0.36, 0.62, 0.0) @ RZ(sd * 0.25), 0.08, 0.3, 0.26, C('#1F1F26'), 0.03, 0.6)
    if ST['chain']:
        for sd in (-1, 1):
            for j in range(7):
                u = j / 6
                sph(objs, Tor @ T(sd * (0.17 - 0.16 * u), 0.88 - 0.21 * u, 0.29 + 0.012 * math.sin(math.pi * u)) @ S(0.026), GOLD, 0.95, 0.12)
        box(objs, Tor @ T(0, 0.635, 0.305) @ RZ(0.785), 0.056, 0.056, 0.022, GOLD, 0.02, 0.95, 0.15)
_orig_leg = _cast.player_leg
def _leg(objs, M, shoes):
    if ST['socks']: return
    return _orig_leg(objs, M, shoes)
_cast.player_torso = _torso; _cast.player_leg = _leg

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
RW = 0.5                                                   # runway top
MILO = (0.0, 1.6); MAY = (0.0, -1.4)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=RW, M=None, gold=None, chain=None, socks=None):
    ST['gold'] = (t > GOLD_T and t < W_BEC - .2) if gold is None else gold
    ST['chain'] = (not (CHAIN_OFF < t < CHAIN_BACK)) if chain is None else chain
    ST['socks'] = (SHOES_OFF < t < SHOES_BACK) if socks is None else socks
    M = M if M is not None else T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milos' if ST['socks'] else 'milo', 'milo', M, P, t)
    ST.update(gold=False, chain=True, socks=False)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    return Hd, M, P
def mayor(o, x, z, t, face=SMUG_M, pose=None, yaw=0.0, y=RW, M=None):
    ST['rip'] = t > RIP_T; ST['chain'] = True
    M = M if M is not None else T(x, y, z) @ RY(yaw); P = {**idle(t, 1.0), 'face': face, **(pose or {})}
    Hd = person(o, 'mtwinb' if t > PANTS_T else 'mtwin', 'mtwin', M, P, t)
    ST['rip'] = False
    for s in (-1, 1): sph(o, Hd @ T(s * 0.42, 0.0, 0) @ S(0.1, 0.18, 0.18), C('#D7263D'), 0.3)          # his red ear puffs
    cyl(o, Hd @ T(0.08, 0.47, 0) @ RZ(-0.15) @ S(0.2, 0.02, 0.2), C('#1C1C22'), 0.6)                   # a tiny top hat on the braids
    cyl(o, Hd @ T(0.1, 0.62, 0) @ RZ(-0.15) @ S(0.13, 0.15, 0.13), C('#1C1C22'), 0.6)
    cyl(o, Hd @ T(0.09, 0.52, 0) @ RZ(-0.15) @ S(0.135, 0.03, 0.135), C('#7A1FD1'), 0.6)
    if t > PANTS_T:                                                                                  # hearts on the boxers + jeans around the ankles
        sc = CHARS['mtwin']['scale']
        for q in (-1, 1):
            sph(o, M @ S(sc) @ T(q * 0.22, 0.62, 0.23) @ S(0.05, 0.05, 0.01), RED, 0.3)
            box(o, M @ S(sc) @ T(q * 0.22, 0.12, 0.02), 0.24, 0.1, 0.26, C('#6E8FBF'), 0.08, 0.25)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    return Hd, M, P
def shades(o, Hd):
    for s in (-1, 1): box(o, Hd @ T(s * 0.15, 0.06, 0.352), 0.12, 0.06, 0.02, C('#0E0E12'), 0.02, 1.0)
    box(o, Hd @ T(0, 0.09, 0.352), 0.3, 0.012, 0.015, C('#0E0E12'), 0.01, 0.9)
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
def coolring(o, p, t, t0, s=1.0, dur=0.6, col=None):
    """the rule hits: a gold shock ring around whoever is cooler"""
    d = t - t0
    if d < 0 or d > dur: return
    k = eout(d / dur)
    for j in range(16):
        a = j * math.pi / 8; r = (0.3 + 1.2 * k) * s
        box(o, T(p[0] + math.cos(a) * r, p[1] + 0.06, p[2] + math.sin(a) * r) @ RY(-a), 0.06 * s, 0.01, 0.22 * s * (1 - 0.5 * k), col or GOLD, 0.01, 0.2, 2.0 * (1 - k), shadow=False)
def mhouse(o, M, wc=None, rc=None):
    wc = wc or C('#FFE3A0'); rc = rc or RED
    box(o, M @ T(0, 0.8, 0), 1.0, 0.8, 0.9, wc, 0.06, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.95, 0) @ RZ(-q * 0.72), 0.78, 0.09, 1.0, rc, 0.05, 0.35)
    box(o, M @ T(0.5, 2.2, -0.3), 0.14, 0.4, 0.14, C('#8B4A2B'), 0.04, 0.3)
    box(o, M @ T(0, 0.5, 0.91), 0.22, 0.5, 0.03, C('#8B4A2B'), 0.03, 0.4)
    for q in (-1, 1): box(o, M @ T(q * 0.58, 1.0, 0.91), 0.2, 0.2, 0.03, C('#8FD0FF'), 0.02, 0.8, 0.4)
MHC = C('#26262E')                                           # Milo's house: black with a gold door
def milo_house(o, M):
    mhouse(o, M, MHC, GOLD); box(o, M @ T(0, 0.5, 0.92), 0.22, 0.5, 0.03, GOLD, 0.03, 0.9, 0.2)
def flyto(p0, p1, t, t0, dur=0.7, h=2.0):
    u = k_(t, t0, t0 + dur); return arc_p(p0, p1, u, h), u
def chain_obj(o, M, glint=0.0):
    for j in range(16):
        a = j * math.pi / 8
        sph(o, M @ T(0.32 * math.cos(a), 0.0, 0.26 * math.sin(a)) @ S(0.045), GOLD, 0.95, 0.25 + glint)
    box(o, M @ T(0, 0.0, 0.33) @ RY(0.785), 0.08, 0.03, 0.08, GOLD, 0.02, 0.95, 0.3 + glint)
def shoe(o, M):
    box(o, M @ T(0, 0.03, 0.03), 0.232, 0.032, 0.284, C('#E0202F'), 0.024, 0.5); box(o, M @ T(0, 0.075, 0.03), 0.222, 0.03, 0.272, PAPER, 0.024, 0.4)
    box(o, M @ T(0, 0.21, -0.02), 0.205, 0.12, 0.215, C('#F6F6F6'), 0.06, 0.45)
def coins(o, p, t, t0, n=8, s=1.0, seed=1, to=None):
    r = random.Random(seed)
    for i in range(n):
        u = k_(t, t0 + 0.04 * i, t0 + 0.04 * i + 0.6)
        if u <= 0 or u >= 1: continue
        q = to or (p[0] + r.uniform(-1.5, 1.5), p[1] + 1.0, p[2] + r.uniform(-0.5, 0.5))
        c = arc_p(p, q, u, 1.2 + r.random())
        cyl(o, T(*c) @ RX(1.57 + 6 * u) @ S(0.09 * s, 0.015 * s, 0.09 * s), GOLD, 0.9, 0.3)

# ---------- the mall
def rack(o, M, seed=0, gold=False):
    r = random.Random(seed)
    for q in (-1, 1): cyl(o, M @ T(q * 1.0, 0.8, 0) @ S(0.03, 0.8, 0.03), C('#C9CDD6'), 0.9)
    cyl(o, M @ T(0, 1.6, 0) @ RZ(1.57) @ S(0.03, 1.02, 0.03), C('#C9CDD6'), 0.9)
    for i in range(7):
        col = GOLDJ if gold else C(r.choice(['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F4F4F6']))
        box(o, M @ T(-0.78 + 0.26 * i, 1.22, 0) @ RY(1.35), 0.24, 0.32, 0.045, col, 0.04, 0.3)
def storefront(o, M, col, glow):
    box(o, M @ T(0, 1.8, 0), 2.0, 1.8, 0.06, col, 0.04, 0.3)
    box(o, M @ T(0, 1.55, 0.05), 1.7, 1.25, 0.03, glow, 0.02, 0.8, 0.5, shadow=False)
    for i in range(6): box(o, M @ T(-1.66 + 0.66 * i, 3.35, 0.35) @ RX(0.5), 0.33, 0.02, 0.4, (col, PAPER)[i % 2], 0.02, 0.3)
    box(o, M @ T(0, 3.85, 0.08), 1.2, 0.22, 0.03, PAPER, 0.02, 0.3, 0.7, shadow=False)
    for q in (-0.6, 0.6):                                     # mannequins in the window
        cyl(o, M @ T(q, 0.9, 0.2) @ S(0.18, 0.5, 0.12), C('#F4F4F6'), 0.6); sph(o, M @ T(q, 1.55, 0.2) @ S(0.15), C('#F4F4F6'), 0.6)
FRONTS = [(-1, 2.0, '#FF6FA8', '#FFE4F0'), (-1, -3.2, '#3B7BE2', '#DDF0FF'), (-1, -8.4, '#35B862', '#E6FFE8'),
          (1, 2.0, '#FFC21A', '#FFF6D8'), (1, -3.2, '#8A5CF0', '#EFE4FF')]
RACKS = [(-5.6, 3.4, 0.2), (5.6, 3.4, -0.2), (-6.4, -5.0, 0.0), (-3.4, -10.2, 0.0), (3.4, -10.6, 0.0)]
ESC0 = (8.0, 0.0, -2.6); ESC1 = (8.0, 4.4, -9.0)
REG = (-6.6, 0.0, 0.2)
def icicles(o, pts, f, seed=0, L=0.7):
    if f <= 0: return
    r = random.Random(seed)
    for p in pts:
        l = L * f * r.uniform(0.6, 1.2)
        cone(o, T(p[0], p[1] - l, p[2]) @ RX(math.pi) @ S(0.08, l, 0.08), ICE2, 0.9, 0.15, shadow=False)
def mall(o, t, doors=0.0, frost=0.0, hole=False, shake=0.0, ceiling=True, gold_racks=False):
    """frost 0..1: the ice spreads out from the runway; hole: the skylight is smashed (house came through)"""
    ground(o, T(0, -0.5, 0) @ S(60, 0.5, 60), FLOOR, checker=1.6, gloss=0.35)
    jx = shake * math.sin(t * 43)
    box(o, T(jx, RW / 2, -4.5), 1.25, RW / 2, 9.0, PAPER, 0.05, 0.6)                                     # runway
    box(o, T(jx, RW + 0.01, -4.5), 0.92, 0.012, 9.0, RUNC if frost < 0.5 else ICE, 0.01, 0.35 + 0.5 * frost)
    for k in range(18):
        for q in (-1, 1): sph(o, T(q * 1.18 + jx, RW + 0.03, 4.2 - k * 1.0) @ S(0.06), (CYAN, PINKC)[k % 2] if frost < 0.5 else ICE2, 0.6, 1.8 * (1 - frost * 0.7), shadow=False)
    box(o, T(0, 4.2, -14.5), 12.0, 4.2, 0.3, WALL, 0.05, 0.3)                                            # back wall + sliding doors
    box(o, T(0, 1.35, -14.18), 2.5, 1.35, 0.05, C('#9AA3B5'), 0.03, 0.6)
    box(o, T(0, 1.3, -14.16), 2.3, 1.25, 0.03, C('#FFF8E0'), 0.02, 0.3, 1.2 * doors, shadow=False)        # light behind the doors
    for q in (-1, 1): box(o, T(q * (0.58 + 1.1 * doors), 1.3, -14.1), 0.56, 1.25, 0.03, GLASS, 0.02, 0.9, 0.35, shadow=False)
    box(o, T(0, 4.4, -11.8), 12.0, 0.18, 2.6, C('#F8F4EC'), 0.05, 0.3)                                   # balcony
    box(o, T(0, 4.95, -9.2), 12.0, 0.4, 0.03, GLASS, 0.02, 0.9, 0.25, shadow=False)
    box(o, T(0, 5.55, -9.3), 3.4, 0.55, 0.06, RED, 0.04, 0.3, 0.5)                                       # SALE sign
    for i in range(4): box(o, T(-2.4 + 1.6 * i, 5.55, -9.22), 0.5, 0.36, 0.02, YEL, 0.02, 0.3, 0.9, shadow=False)
    for i in range(12): sph(o, T(-5.5 + i, 6.35, -9.25) @ S(0.09), (YEL, PINKC, CYAN)[i % 3], 0.5, 1.6, shadow=False)
    for q in (-1, 1): box(o, T(q * 11.8, 4.2, -2), 0.3, 4.2, 13, MINT if q < 0 else C('#FFD0E0'), 0.05, 0.3)
    for s_, z, col, glow in FRONTS: storefront(o, T(s_ * 11.45, 0, z) @ RY(-s_ * math.pi / 2), C(col), C(glow))
    for i, (x, z, ry) in enumerate(RACKS): rack(o, T(x, 0, z) @ RY(ry), i, gold_racks)
    a = math.atan2(ESC1[1] - ESC0[1], ESC0[2] - ESC1[2]); Lh = math.hypot(ESC1[1] - ESC0[1], ESC0[2] - ESC1[2]) / 2
    Mc = T(ESC0[0], (ESC0[1] + ESC1[1]) / 2, (ESC0[2] + ESC1[2]) / 2) @ RX(a)
    box(o, Mc, 0.7, 0.12, Lh, C('#8A93A6'), 0.04, 0.6)
    for q in (-1, 1): box(o, Mc @ T(q * 0.72, 0.5, 0), 0.05, 0.4, Lh, GLASS, 0.02, 0.9, 0.2, shadow=False); box(o, Mc @ T(q * 0.72, 0.92, 0), 0.07, 0.05, Lh, INK, 0.04, 0.5)
    for k in range(14): box(o, Mc @ T(0, 0.13, -Lh + 0.15 + k * 2 * Lh / 14), 0.66, 0.01, 0.02, ICE2 if frost > 0.5 else C('#FFC21A'), 0.01, 0.3, 0.6, shadow=False)
    box(o, T(REG[0], 0.55, REG[2]), 1.5, 0.55, 0.6, C('#C99A5B'), 0.05, 0.35)                           # cash register counter
    box(o, T(REG[0] + 0.3, 1.32, REG[2]), 0.38, 0.22, 0.3, C('#5D6475'), 0.05, 0.5)
    box(o, T(REG[0] + 0.3, 1.66, REG[2] + 0.05) @ RX(-0.4), 0.3, 0.16, 0.03, C('#6FE0A0'), 0.02, 0.6, 1.0, shadow=False)
    if ceiling:
        for x0, w in ((-7.6, 4.4), (7.6, 4.4)): box(o, T(x0, 8.3, -2), w, 0.2, 13, C('#F8F4EC'), 0.05, 0.2, shadow=False)
        for z0, d in ((4.1, 3.9), (-11.35, 3.15)): box(o, T(0, 8.3, z0), 3.2, 0.2, d, C('#F8F4EC'), 0.05, 0.2, shadow=False)
        if not hole: box(o, T(0, 8.35, -4.0), 3.2, 0.05, 4.2, GLASS, 0.02, 0.9, 0.9, shadow=False)        # skylight
        else:
            for i in range(6): box(o, T(-2.6 + i * 1.05, 8.32, -0.4 - (i % 2) * 7.0) @ RZ(0.4 * (i % 3 - 1)), 0.5, 0.04, 0.3, GLASS, 0.02, 0.9, 0.9, shadow=False)
    if frost > 0:                                                                                       # ice spreads from the runway
        R = 26 * ease(frost)
        cyl(o, T(0, 0.012, -2.0) @ S(R, 0.004, R), ICE, 0.95, 0.15, shadow=False)
        icicles(o, [(-6 + 0.8 * i, 4.3, -10.55) for i in range(16)], frost, 1, 0.8)
        icicles(o, [lerp3((ESC0[0] + 0.75, ESC0[1] + 1.0, ESC0[2]), (ESC1[0] + 0.75, ESC1[1] + 1.0, ESC1[2]), i / 9) for i in range(10)], frost, 2, 0.6)
        icicles(o, [lerp3((ESC0[0] - 0.75, ESC0[1] + 1.0, ESC0[2]), (ESC1[0] - 0.75, ESC1[1] + 1.0, ESC1[2]), i / 9) for i in range(10)], frost, 3, 0.6)
        icicles(o, [(REG[0] - 1.4 + 0.35 * i, 1.1, REG[2] + 0.62) for i in range(9)], frost, 4, 0.4)
        icicles(o, [(-11.4, 3.5, 2.0 - i * 1.2) for i in range(10)] + [(11.4, 3.5, 2.0 - i * 1.2) for i in range(10)], frost, 5, 0.6)
def frost_of(t):
    if t < FREEZE_T: return 0.0
    if t < MELT_T: return k_(t, FREEZE_T, FREEZE_T + 0.9)
    return 1 - k_(t, MELT_T, MELT_T + 1.4)
def env_at(t): return ICEENV if 0.5 < frost_of(t) else ROOM
CROWD = [(x, z) for x, z in grid(4, 9, 1.35, 1.6, -4.2, 4.2, 0.2, 3)] + [(x, z) for x, z in grid(4, 9, 1.35, 1.6, 4.2, 4.2, 0.2, 4)]
CROWD = [(x, z) for x, z in CROWD if abs(x) > 1.8 and abs(x) < 7.4 and not (x < -5 and abs(z - REG[2]) < 1.2)]
def folks(o, t, spots=None, fn=None, face=None, seed=0, frozen=None, hop=0.0):
    sp = CROWD if spots is None else spots
    fz = frost_of(t) > 0.6 if frozen is None else frozen
    for i, (x, z) in enumerate(sp):
        yaw = (math.pi / 2 if x < 0 else -math.pi / 2) * 0.55
        d = dict(face=([GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face), yaw=yaw, jump=hop * abs(math.sin(t * 7 + i)))
        if fz: d.update(face=SCARED, arms=0.6 * (i % 2))
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t if not fz else 0.0, **d)
        if fz: box(o, T(x, 2.32, z), 0.36, 0.05, 0.33, ICE2, 0.05, 0.8, 0.2, shadow=False)      # frost cap
def gmini(o, x, z, i, t, yaw=0.0, face=STAR, arms=0.0, jump=0.0, y=0.0):
    """a townsperson in the gold jacket (the ending): gold body, white tee, chain, dark braids cap"""
    r = random.Random(i * 31 + 7); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, C('#6E8FBF'), 0.08, 0.25)
        a = -2.75 * arms + sw * (1 - arms)
        box(o, R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a) @ T(0, -0.35, 0), 0.178, 0.38, 0.2, GOLDJ, 0.09, 0.6, 0.1)
    To = R @ T(0, 0.92, 0)
    box(o, To @ T(0, 0.48, 0), 0.45, 0.48, 0.26, GOLDJ, 0.1, 0.6, 0.1)
    box(o, To @ T(0, 0.5, 0.25), 0.18, 0.42, 0.03, PAPER, 0.02, 0.2)
    box(o, To @ T(0, 0.62, 0.285) @ RZ(0.785), 0.05, 0.05, 0.02, GOLD, 0.02, 0.95, 0.2)
    H = To @ T(0, 1.32, 0)
    box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, C('#1E140E'), 0.11, 0.3); box(o, H @ T(0, 0.05, -0.315), 0.398, 0.3, 0.085, C('#1E140E'), 0.08, 0.3)
    for s_ in (-1, 1): box(o, H @ T(s_ * 0.15, 0.06, 0.352), 0.12, 0.06, 0.02, C('#0E0E12'), 0.02, 1.0)
def twins_crowd(o, t, fn=None, seed=0, spots=None):
    for i, (x, z) in enumerate(CROWD if spots is None else spots):
        d = dict(yaw=(math.pi / 2 if x < 0 else -math.pi / 2) * 0.55, face=(STAR, SMUG, GRIN)[i % 3], arms=0.0)
        if fn: d.update(fn(i, x, z) or {})
        gmini(o, x, z, i + seed, t, **d)
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, frost=False):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if frost:
        box(o, T(0, 2.5, 0.0), 0.3, 0.04, 0.26, ICE2, 0.04, 0.8, 0.3, shadow=False)
        icicles(o, [(-0.2 + 0.1 * i, 1.95, 0.32) for i in range(5)], 1.0, 7, 0.12)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bball(o, p, col=BLUE, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, ORANGE if col is None else col, 0.6)
    for a in (0.0, 1.57): cyl(o, R @ RY(a) @ RZ(1.57) @ S(1.01, 0.02, 1.01), INK, 0.3)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.8 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.24): return y0 + 0.8 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def dan(o, x, z, t, face=GRIN, per=0.45, fire=0.0, y=RW, pose=None, yaw=0.0):
    Hd, M, P = body(o, 'dan', x, z, t, face, {**dict(aR=-0.6 - 0.5 * abs(math.sin(t * math.pi / per)), eR=0.4, sR=0.15), **(pose or {})}, y=y, yaw=yaw)
    bball(o, pt(M, (0.55, drib(t, per), 0.35)), ORANGE, 0.26, t * 6, fire, t)
    return Hd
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
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.25 * arm, 0.17 + 0.12 * arm) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def snowman(o, M, t, face=HAPPY, beep=0.0):
    sph(o, M @ T(0, 0.55, 0) @ S(0.6), PAPER, 0.3); sph(o, M @ T(0, 1.35, 0) @ S(0.45), PAPER, 0.3)
    box(o, M @ T(0, 1.98, 0), 0.3, 0.28, 0.28, PAPER, 0.14, 0.3, face=face)
    cone(o, M @ T(0, 1.96, 0.36) @ RX(1.57) @ S(0.06, 0.2, 0.06), ORANGE, 0.3)
    cyl(o, M @ T(0, 2.3, 0) @ S(0.32, 0.03, 0.32), RED, 0.4); cyl(o, M @ T(0, 2.42, 0) @ S(0.22, 0.12, 0.22), RED, 0.4)   # cashier cap
    box(o, M @ T(0, 1.55, 0.0), 0.42, 0.06, 0.4, RED, 0.04, 0.3)
    for q in (-1, 1): box(o, M @ T(q * 0.55, 1.4, 0.15) @ RZ(q * (0.9 - 0.5 * beep)), 0.04, 0.35, 0.04, DWOOD, 0.02, 0.3)
def speedlines(o, p, t, n=10, L=1.6, vert=False):
    for i in range(n):
        off = (p[0] + 0.7 * math.sin(i * 2.4), p[1] + 0.35 * (i % 5) - 0.7, p[2] + 0.3 * math.cos(i * 1.3))
        box(o, T(*off), 0.012, L * 0.4 if vert else 0.012, 0.012 if vert else L * 0.4, PAPER, 0.01, 0.2, 1.5, shadow=False)
PILE = (1.4, RW, -4.6)                                        # where Milo's stuff lands behind the mayor
def pile(o, t, house=True, shoes=True, chain=True, hz=None):
    if shoes:
        for q in (-1, 1): shoe(o, T(PILE[0] - 0.9 + 0.35 * q, RW, PILE[2] + 1.3) @ RY(0.4 * q) @ S(1.6))
    if chain: chain_obj(o, T(PILE[0] - 0.9, RW + 0.05, PILE[2] + 0.4) @ S(1.3), 0.6 + 0.4 * math.sin(t * 6))
    if house: milo_house(o, T(PILE[0] - 0.4, RW, PILE[2] - 1.6) @ RY(-0.3) @ S(0.85))

# ================= shots
TA = (-1.5, -1.2); TB = (1.5, -1.0)
def s01(t):   # FRAME 1: Milo's big face on the runway, crowd behind; 0.3 s: two kids in the SAME red shirt; the cool one takes it all
    o = []; hit = t > FIRST_HIT; mall(o, t)
    folks(o, t, [(x, z) for x, z in CROWD if z < 1.5], fn=lambda i, x, z: dict(face=VSHOCK if hit and i % 3 == 0 else None) if hit and i % 3 == 0 else None, seed=10)
    u = k_(t, 0.0, FIRST_HIT)
    Ha, Ma, _ = body(o, 'twinA', TA[0] + 0.5 * u, TA[1], t, STAR if hit else GRIN, dict(aL=-2.9, eL=1.9, sL=0.3, aR=-1.5, eR=0.2, sR=0.3, lean=-0.12) if hit else dict(aR=-0.8), yaw=0.5)
    shades(o, Ha)
    Hb, Mb, _ = body(o, 'twinB', TB[0] - 0.5 * u, TB[1], t, VSHOCK if hit else GRIN, dict(aL=-2.6, eL=0.6, aR=-2.6, eR=0.6, sL=0.3, sR=0.3) if hit else dict(aL=-0.8), yaw=-0.5)
    coolring(o, (TA[0] + 0.5, 0.0, TA[1]), t, FIRST_HIT, 1.0)
    dst = pt(Ma, (0.0, 1.5, 0.5))
    p, v = flyto(pt(Mb, (0, 2.9, 0)), dst, t, FIRST_HIT + .05, 0.55, 0.9)                     # his cap
    if 0 < v < 1: box(o, T(*p) @ RY(8 * v), 0.22, 0.06, 0.22, BLUE, 0.05, 0.3)
    p, v = flyto(pt(Mb, (0, 1.2, 0.3)), dst, t, FIRST_HIT + .15, 0.7, 1.4)                    # his little house
    if v > 0: mhouse(o, T(*p) @ RY(5 * v) @ S(0.22 + 0.06 * v))
    coins(o, pt(Mb, (0.3, 1.0, 0.3)), t, FIRST_HIT + .05, 8, 1.2, 3, dst)
    milo(o, 0.3, 4.3, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.5, eR=1.7, sR=0.4), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, pt(Ha, (0, 0.2, 0.3)), t, FIRST_HIT, 1.0, GOLD)
    return o, cam((0.2, 3.1, 8.3), (-0.25, 2.75, 0.0), (0.2, 3.1, 8.0), (-0.25, 2.75, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), ROOM, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...the cooler one takes it all.: close, the kid with shades poses, arms full (house, cap, coins); his twin cries
    o = []; mall(o, t)
    Ha, Ma, _ = body(o, 'twinA', -0.5, 0.0, t, STAR, dict(aL=-1.5, eL=1.4, aR=-1.5, eR=1.4, sL=0.1, sR=0.1, lean=-0.1), yaw=0.2)
    shades(o, Ha); mhouse(o, Ma @ T(0, 1.45, 0.45) @ S(0.28)); box(o, Ha @ T(0, 0.42, 0), 0.22, 0.06, 0.22, BLUE, 0.05, 0.3)
    body(o, 'twinB', 1.2, -0.6, t, CRY, dict(aL=-0.3, aR=-0.3), yaw=-0.4)
    rayburst(o, pt(Ha, (0, 0.3, 0.2)), t, W_COOLER1, GOLD, 1.0, 0.5)
    coins(o, pt(Ma, (0.5, 1.2, 0.5)), t, W_TAKES, 8, 1.0, 5)
    folks(o, t, [(x, z) for x, z in CROWD if z < -2], seed=20)
    return o, cam((0.5, 2.4, 5.6), (0.2, 1.9, -0.2), (0.45, 2.4, 5.1), (0.2, 1.95, -0.2), k_(t, W_COOLER1 - .1, L2), fov=52, t=t), ROOM, {}
def s03(t):   # And today, the whole town is at the mall: wide, the whole mall: runway, storefronts, crowds with shopping bags
    o = []; mall(o, t)
    folks(o, t, fn=lambda i, x, z: dict(arms=0.6 * (i % 4 == 0)), seed=30)
    return o, cam((0.4, 6.0, 13.5), (0, 2.0, -4.0), (0.3, 5.6, 12.6), (0, 2.0, -4.0), k_(t, L2 - .1, W_MALL2), fov=62, t=t), ROOM, {}
def s04(t):   # ...for the New Year sale.: the SALE sign lights up bulb by bulb, confetti
    o = []; mall(o, t)
    folks(o, t, [(x, z) for x, z in CROWD if z < -4], fn=lambda i, x, z: dict(arms=1.0, face=STAR), seed=40, hop=0.2)
    confetti(o, (0, 7.5, -8.0), t - W_NEW, n=60, seed=4, spread=5)
    return o, cam((0.3, 4.6, -1.5), (0, 5.2, -9.3), (0.3, 4.5, -2.4), (0, 5.4, -9.3), k_(t, W_MALL2 - .1, L3), fov=52, t=t), ROOM, {}
def s05(t):   # Everybody checks everybody.: two shoppers side-eye each other's outfits, heads turn all along the line
    o = []; mall(o, t); rack(o, T(0.0, 0, -1.4))
    body(o, 'kid1', -0.8, 0.0, t, SIDEEYE, dict(yaw=0.4 * math.sin(t * 3)), yaw=0.35)
    body(o, 'girl' if 'girl' in CHARS else 'kid2', 0.8, 0.1, t, SIDEEYE, dict(yaw=-0.4 * math.sin(t * 3 + 1)), yaw=-0.35)
    folks(o, t, [(x, z) for x, z in CROWD if z < -2 and abs(x) < 5], fn=lambda i, x, z: dict(face=SIDEEYE, yaw=math.sin(t * 2.5 + i) * 0.8), seed=50)
    return o, cam((0.2, 2.2, 5.6), (0, 1.9, -0.5), (0.2, 2.2, 5.0), (0, 1.9, -0.5), k_(t, L3 - .1, W_ONE3), fov=54, t=t), ROOM, {}
def s06(t):   # One wrong sweater,: at a rack a kid pulls on a green sweater... next to a girl in the SAME green sweater. DING
    o = []; mall(o, t); rack(o, T(0.0, 0, -1.2))
    g = W_SWEATER + .1
    Hs, Ms, _ = body(o, 'sweat', -0.7, 0.0, t, GRIN if t < g else VSHOCK, dict(aL=-2.8, aR=-2.8, eL=1.2, eR=1.2) if t < g - .3 else dict(aL=-0.5, aR=-0.5), yaw=0.3)
    Hg, Mg, _ = body(o, 'sweat2', 0.8, 0.1, t, GIRL if t < g else STAR, dict(aL=-2.9, eL=1.8, sL=0.3) if t > g else None, yaw=-0.3)
    coolring(o, (0.8, 0.0, 0.1), t, g, 1.0)
    dingfx(o, pt(Hg, (0, 0.3, 0.2)), t, g, 0.9, GOLD)
    return o, cam((0.2, 2.2, 5.2), (0.0, 1.9, 0.0), (0.2, 2.2, 4.7), (0.0, 1.9, 0.0), k_(t, W_ONE3 - .1, W_HOUSE3), fov=52, t=t, shake=0.04 * pulse(t, g, .3)), ROOM, {'flash': .1 * pulse(t, g, .12)}
def s07(t):   # ...house gone.: his little house pops out of his pocket and zips over to the girl; he stares, CRY
    o = []; mall(o, t); rack(o, T(0.0, 0, -1.2))
    Hs, Ms, _ = body(o, 'sweat', -0.7, 0.0, t, CRY, dict(aL=-1.3, aR=-1.3, eL=0.3, eR=0.3), yaw=0.3)
    Hg, Mg, _ = body(o, 'sweat2', 0.8, 0.1, t, STAR, dict(aL=-1.6, eL=1.4, aR=-1.6, eR=1.4), yaw=-0.3)
    p, v = flyto(pt(Ms, (0.3, 1.1, 0.3)), pt(Mg, (0, 1.45, 0.5)), t, W_HOUSE3 - .15, 0.6, 1.2)
    mhouse(o, T(*p) @ RY(4 * v) @ S(0.2 + 0.08 * v))
    return o, cam((-0.2, 2.0, 4.3), (-0.1, 1.9, 0.0), (-0.2, 2.0, 3.9), (0.2, 1.9, 0.0), k_(t, W_HOUSE3 - .1, L4), fov=54, t=t), ROOM, {}
def s08(t):   # But me? I'm a player.: low angle, Milo on the runway, arms crossed, SMUG, shades glint
    o = []; mall(o, t)
    Hd, M, P = milo(o, *MILO, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35, lean=-0.06), nood=HAM)
    rayburst(o, pt(Hd, (0.2, 0.35, 0.35)), t, W_PLAYER, C('#FFFFFF'), 0.6, 0.4)
    folks(o, t, [(x, z) for x, z in CROWD if z < 0], face=SIDEEYE, seed=80)
    return o, cam((0.5, 1.0, MILO[1] + 5.6), (0.0, 2.9, MILO[1]), (0.45, 1.05, MILO[1] + 5.2), (0.0, 3.0, MILO[1]), k_(t, L4 - .1, W_NOBODY), fov=58, t=t), ROOM, {}
def s09(t):   # Nobody else in this whole town has my jacket.: Milo turns around: the big gold ASAP COACH print on his back, thumbs at it
    o = []; mall(o, t)
    yw = math.pi * ease(k_(t, W_NOBODY, W_NOBODY + .5))
    milo(o, *MILO, t, SMUG, dict(aL=-1.0, eL=1.9, sL=0.3, aR=-1.0, eR=1.9, sR=0.3), yaw=yw, nood=GRIN)
    folks(o, t, [(x, z) for x, z in CROWD if z > 0], face=VSHOCK, seed=90)
    return o, cam((0.6, 2.9, MILO[1] - 4.6), (0.0, 2.2, MILO[1]), (0.55, 2.8, MILO[1] - 4.1), (0.0, 2.2, MILO[1]), k_(t, W_NOBODY - .1, N1), fov=52, t=t), ROOM, {}
def s10(t):   # Noodle: "Bro."
    o = []; mall(o, t); return ncu(o, t, N1, N1 + .4, ROOM, flat=True)
def s11(t):   # Look at the door.: Noodle on Milo's shoulder points back down the runway at the doors
    o = []; mall(o, t)
    milo(o, *MILO, t, SMUG if t < X('door') else SHOCK, dict(aL=-0.4), yaw=math.pi * 0.85, nood=HAMSHOUT if talking(t, W_LOOK, L6 - .3) else HAM, narms=1.5, nscale=0.78)
    return o, cam((1.7, 2.6, MILO[1] + 3.4), (0.2, 2.5, MILO[1]), (1.5, 2.6, MILO[1] + 3.0), (0.2, 2.5, MILO[1] - 1.0), k_(t, W_LOOK - .1, L6), fov=56, t=t), ROOM, {}
def walk_z(t): return -13.2 + 11.8 * ease(k_(t, W_WALKED - .2, L8 - .2))
def s12(t):   # The doors slid open...: the sliding doors glide apart, bright light and fog pour in, the crowd turns
    o = []; mall(o, t, doors=ease(k_(t, L6, W_OPEN + .3)))
    folks(o, t, [(x, z) for x, z in CROWD if z < -3], fn=lambda i, x, z: dict(yaw=math.atan2(-x, -14 - z) * 0.8, face=VSHOCK), seed=120)
    for i in range(6): sph(o, T(-1.5 + 0.6 * i, 0.3, -13.2 + 0.6 * k_(t, W_OPEN, W_OPEN + 1.0) * (i % 3)) @ S(0.6, 0.3, 0.5), PAPER, 0.1, 0.5 * k_(t, W_OPEN, W_OPEN + .4), shadow=False)
    return o, cam((0.2, 2.3, -4.0), (0, 1.9, -14.0), (0.2, 2.2, -5.2), (0, 1.8, -14.0), k_(t, L6 - .1, W_WALKED), fov=54, t=t), ROOM, {}
def s13(t):   # ...in walked Mayor Hush.: low angle, the mayor struts out of the light in Milo's exact outfit
    o = []; mall(o, t, doors=1.0); z = walk_z(t); w = walk(t, 7.0, 0.45)
    mayor(o, 0.0, z, t, SMUG_M, dict(w, aL=-0.3, aR=-0.3))
    for i in range(5): sph(o, T(-1.2 + 0.6 * i, 0.5, -13.0) @ S(0.7, 0.35, 0.5), PAPER, 0.1, 0.4, shadow=False)
    return o, cam((0.4, 0.9, z + 5.0), (0, 2.6, z), (0.35, 0.95, z + 4.6), (0, 2.8, z), k_(t, W_WALKED - .1, L7), fov=60, t=t), dict(ROOM, sunc=hexc('#FFF2DC', 2.4)), {'expo': 1.05}
def s14(t):   # Black jacket. Gold chain.: tilt up the mayor's outfit: the jacket, then the chain glints
    o = []; mall(o, t, doors=1.0); z = walk_z(t)
    Hd, M, P = mayor(o, 0.0, z, t, SMUG_M, walk(t, 7.0, 0.35))
    rayburst(o, pt(M, (0.0, 1.95, 0.4)), t, W_GOLD7 + .1, GOLD, 0.6, 0.4)
    y = 1.3 + 0.9 * ease(k_(t, L7, X('chain', L7)))
    return o, cam((0.5, y + 0.2, z + 3.0), (0.0, y, z), (0.5, y + 0.3, z + 2.8), (0.0, y + 0.1, z), 0.5, fov=46, t=t), ROOM, {}
def s15(t):   # Braids.: close on his head: grey braids, a tiny top hat on top, mustache, SMUG
    o = []; mall(o, t, doors=1.0); z = walk_z(t)
    Hd, M, P = mayor(o, 0.0, z, t, SMUG_M, walk(t, 7.0, 0.3))
    return o, cam((0.4, 3.3, z + 2.6), (0.0, 3.05, z), (0.35, 3.3, z + 2.3), (0.0, 3.05, z), k_(t, W_BRAIDS - .1, W_MY7), fov=44, t=t), ROOM, {}
def s16(t):   # My exact outfit!: Milo YELL, Noodle VSHOCK
    o = []; mall(o, t, doors=1.0)
    Hd, M, P = milo(o, *MILO, t, YELL, dict(aL=-1.6, eL=0.4, sL=0.5, aR=-1.6, eR=0.4, sR=0.5), nood=VSHOCK, narms=1.0)
    return o, close(MILO, 3.2, 2.8, k_(t, W_MY7 - .1, L8), t, h=2.6, shake=0.02), ROOM, {}
def s17(t):   # Twins!: side two-shot on the runway, face to face, same outfit, a flash and rays between them
    o = []; mall(o, t, doors=1.0)
    milo(o, 0.0, 0.9, t, VSHOCK, dict(aL=-0.5, aR=-0.5), yaw=math.pi, nood=VSHOCK, narms=1.0)
    mayor(o, 0.0, -0.9, t, SMUG_M, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35))
    rayburst(o, (0.0, 2.8, 0.0), t, L8 + .05, YEL, 1.6, .5)
    folks(o, t, [(x, z) for x, z in CROWD if x < 0 and z < 3], face=VSHOCK, seed=170)
    return o, cam((7.5, 2.6, 0.3), (0, 2.4, 0.0), (6.8, 2.6, 0.3), (0, 2.4, 0.0), k_(t, L8 - .1, W_GASP), fov=48, t=t, shake=0.04 * pulse(t, L8, .3)), ROOM, {'flash': .2 * pulse(t, L8, .15)}
def s18(t):   # The mall gasped.: the crowd, hands to cheeks, VSHOCK, a bag drops
    o = []; mall(o, t, doors=1.0)
    folks(o, t, fn=lambda i, x, z: dict(face=VSHOCK, arms=0.6, lean=0.1), seed=180)
    return o, cam((-3.0, 3.4, 7.5), (-4.0, 1.8, -2.0), (-3.0, 3.4, 6.8), (-4.0, 1.8, -2.0), k_(t, W_GASP - .1, W_WHOS), fov=56, t=t), ROOM, {}
def spots(o, p, r=1.1, col=None):
    cyl(o, T(p[0], RW + 0.02, p[1]) @ S(r, 0.004, r), col or C('#FFF8D8'), 0.2, 1.0, shadow=False)
def s19(t):   # Who's cooler?: overhead, the two twins on the runway in spotlights, the crowd in a ring, question-mark beat
    o = []; mall(o, t, ceiling=False, doors=1.0)
    spots(o, (0.0, 0.9)); spots(o, (0.0, -0.9))
    milo(o, 0.0, 0.9, t, SMUG, yaw=math.pi, nood=HAM); mayor(o, 0.0, -0.9, t, SMUG_M)
    folks(o, t, fn=lambda i, x, z: dict(face=(SIDEEYE, VSHOCK)[i % 2], yaw=math.atan2(-x, -z)), seed=190)
    return o, cam((0.0, 15.0, 4.0), (0, 0.5, -0.5), (0.0, 14.0, 3.6), (0, 0.5, -0.5), k_(t, W_WHOS - .1, L9), fov=54, t=t), ROOM, {}
STRUT0 = -7.0
def strut_z(t): return STRUT0 + 6.0 * k_(t, L9 - .2, W_ONE9)
def s20(t):   # The mayor hit the runway first.: low angle from the runway end, the mayor struts at us, the crowd flashes phones
    o = []; mall(o, t, doors=1.0); z = strut_z(t)
    mayor(o, 0.0, z, t, SMUG_M, dict(walk(t, 7.5, 0.55), aL=-0.2, tilt=0.1 * math.sin(t * 7.5)))
    folks(o, t, [(x, z2) for x, z2 in CROWD if z2 < z + 3], fn=lambda i, x, z2: dict(arms=0.8 * (i % 3 == 0), face=STAR if i % 2 else VSHOCK), seed=200)
    for i in range(4): rayburst(o, ((-2.6, 2.6)[i % 2], 2.3, z - 1.0 - i), t, L9 + 0.25 * i, PAPER, 0.5, 0.2)
    return o, cam((0.5, 0.9, 2.4), (0, 2.5, z), (0.5, 0.95, 2.1), (0, 2.6, z), k_(t, L9 - .1, W_ONE9), fov=56, t=t), ROOM, {}
def s21(t):   # One spin,: the mayor spins on one heel, sparkles, the jacket flares
    o = []; mall(o, t, doors=1.0); z = STRUT0 + 6.0
    yw = 2 * math.pi * ease(k_(t, W_ONE9, X('and', W_SPIN)))
    Hd, M, P = mayor(o, 0.0, z, t, SMUG_M, dict(aL=-1.5, sL=1.2, aR=-2.9, eR=1.6, sR=0.3, lR=0.4), yaw=yw)
    for i in range(8):
        a = yw * 2 + i * 0.785
        sph(o, T(math.cos(a) * 1.1, 1.0 + 0.2 * i, z + math.sin(a) * 1.1) @ S(0.06), GOLD, 0.9, 1.5, shadow=False)
    return o, close((0.0, z), 4.8, 4.3, k_(t, W_ONE9 - .1, W_CROWD), t, h=2.6, yaw=0.15), ROOM, {}
def s22(t):   # ...and the crowd went crazy.: the crowd jumps and screams, confetti, phone flashes
    o = []; mall(o, t, doors=1.0)
    folks(o, t, fn=lambda i, x, z: dict(face=(STAR, YELL, GIRLLAUGH)[i % 3], arms=1.0), seed=220, hop=0.35)
    confetti(o, (0, 6.5, -1.0), t - W_CROWD, n=70, seed=5, spread=7)
    return o, cam((0.5, 4.6, 11.5), (0, 1.8, -2.5), (0.4, 4.4, 10.6), (0, 1.8, -2.5), k_(t, W_CROWD - .1, L10), fov=60, t=t, shake=0.03), ROOM, {}
def dan_z(t): return 7.0 - 5.4 * k_(t, L10 - .2, W_DRIB)
def s23(t):   # Then Dan ran onto the runway to help me,: wide, Dan sprints up the runway steps dribbling, Milo points at him GRIN
    o = []; mall(o, t, doors=1.0); z = dan_z(t)
    dan(o, 0.6, z, t, GRIN, 0.3, pose=walk(t, 12, 0.7), yaw=math.pi, y=RW if z < 4.5 else 0.0)
    milo(o, -0.5, 0.2, t, GRIN, dict(aR=-1.6, eR=0.2, sR=0.3), yaw=0.6, nood=GRIN)
    mayor(o, 0.0, -1.6, t, SMUG_M)
    return o, cam((3.8, 3.2, 6.5), (0.0, 2.0, 0.5), (3.6, 3.1, 6.0), (0.0, 2.0, 0.5), k_(t, L10 - .1, W_DRIB), fov=56, t=t), ROOM, {}
def s24(t):   # ...dribbling super fast.: close, Dan dribbles, the ball a blur, speed lines
    o = []; mall(o, t, doors=1.0)
    dan(o, 0.6, 1.6, t, STAR, 0.22, yaw=-0.3)
    speedlines(o, (1.2, 1.2, 1.9), t, 10, 1.0, vert=True)
    return o, close((0.6, 1.6), 3.8, 3.3, k_(t, W_DRIB - .1, HU), t, h=2.8, yaw=-0.2, shake=0.02), ROOM, {}
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def s25(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the runway shakes
    o = []; mall(o, t, doors=1.0, shake=0.05)
    dan(o, 0.0, 1.0, t, STAR, 0.45, fire=1.0)
    return o, cam((0.6, 0.9, 5.2), (0.2, 2.5, 1.0), (0.55, 0.95, 4.8), (0.2, 2.5, 1.0), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s26(t):   # HUSS 2: overhead, the crowd bounces to the beat around the burning ball, the runway lights flash
    o = []; mall(o, t, ceiling=False, doors=1.0, shake=0.08)
    folks(o, t, fn=lambda i, x, z: dict(face=GRIN, arms=1.0 * (i % 2)), seed=260, hop=0.4)
    dan(o, 0.0, 1.0, t, STAR, 0.45, fire=1.0); milo(o, -0.5, 2.6, t, GRIN, dance(t, 0.0, GRIN), nood=GRIN)
    mayor(o, 0.0, -1.6, t, SIDEEYE)
    return o, cam((0.0, 13.0, 6.5), (0, 0.5, -1.0), (0.0, 12.4, 6.0), (0, 0.5, -1.0), k_(t, HU2 - .1, HU3), fov=60, t=t, shake=huss_shake(t)), ROOM, {}
def s27(t):   # HUSS 3: Dan flings the burning ball high toward the mayor, Milo hyped with finger guns
    o = []; mall(o, t, doors=1.0, shake=0.05)
    u = k_(t, HU3 + .3, L12 + .2)
    dan(o, 0.8, 1.6, t, STAR, 0.45, fire=1.0 * (u <= 0), pose=dict(aR=-3.0) if u > 0 else None) if u <= 0 else body(o, 'dan', 0.8, 1.6, t, STAR, dict(aR=-3.0, eR=0.1), y=RW)
    if u > 0: bball(o, arc_p((1.3, 2.6, 1.9), (0.3, 3.9, -1.4), u, 1.5), ORANGE, 0.26, t * 8, 1.0, t)
    milo(o, -0.6, 1.4, t, GRIN, dict(aL=-1.5, eL=0.3, aR=-1.5, eR=0.3, lean=-0.08), nood=STAR)
    return o, cam((0.4, 2.2, 6.6), (0.0, 2.3, 0.8), (0.4, 2.3, 6.2), (0.0, 2.5, 0.6), k_(t, HU3 - .1, L12), fov=56, t=t, shake=huss_shake(t) * 0.7), ROOM, {}
def s28(t):   # But the mayor caught the ball on one finger.: close, the mayor spins the burning ball on one finger, SMUG
    o = []; mall(o, t, doors=1.0)
    Hd, M, P = mayor(o, *MAY, t, SMUG_M, dict(aR=-3.05, eR=0.0, sR=0.2, aL=-0.3))
    tip = pt(M, (0.75, 3.75, 0.05)); cu = k_(t, W_CAUGHT - .2, W_CAUGHT)
    bp_ = lerp3((1.6, 5.5, 0.5), (tip[0], tip[1] + 0.32, tip[2]), cu)
    bball(o, bp_, ORANGE, 0.3, t * 14 if cu >= 1 else t * 4, max(0.0, 1 - k_(t, W_FINGER, W_FINGER + .6)), t)
    return o, cam((0.6, 3.2, MAY[1] + 4.6), (0.2, 3.3, MAY[1]), (0.55, 3.25, MAY[1] + 4.2), (0.2, 3.35, MAY[1]), k_(t, L12 - .1, W_COOLER12), fov=56, t=t), ROOM, {}
def s29(t):   # Cooler.: the crowd points at the mayor; gold ring under him, the rule motif
    o = []; mall(o, t, doors=1.0)
    Hd, M, P = mayor(o, *MAY, t, STAR, dict(aR=-3.05, eR=0.0, sR=0.2))
    bball(o, pt(M, (0.75, 4.1, 0.05)), ORANGE, 0.3, t * 14, 0.0, t)
    coolring(o, (MAY[0], RW, MAY[1]), t, W_COOLER12, 1.4)
    folks(o, t, [(x, z) for x, z in CROWD if z < 3], fn=lambda i, x, z: dict(face=STAR, arms=0.9, yaw=math.atan2(-x, MAY[1] - z)), seed=290)
    return o, cam((0.3, 2.6, 7.6), (0.0, 2.6, -1.0), (0.3, 2.6, 7.0), (0.0, 2.6, -1.0), k_(t, W_COOLER12 - .1, W_SHOES12), fov=58, t=t, shake=0.03 * pulse(t, W_COOLER12, .3)), ROOM, {'flash': .12 * pulse(t, W_COOLER12, .12)}
def s30(t):   # My shoes flew to him.: low at Milo's feet: both high-tops pop off and fly away down the runway; white socks
    o = []; mall(o, t, doors=1.0)
    Hd, M, P = milo(o, *MILO, t, VSHOCK, dict(aL=-0.6, aR=-0.6), yaw=0.3, nood=VSHOCK, narms=1.0)
    for q in (-1, 1):
        p, v = flyto((MILO[0] + 0.25 * q, RW + 0.1, MILO[1] + 0.05), (PILE[0] - 0.9 + 0.35 * q, RW, PILE[2] + 1.3), t, SHOES_OFF, 0.8, 1.6)
        if v > 0: shoe(o, T(*p) @ RY(5 * v * q) @ RX(7 * v) @ S(1.6))
    poof(o, (MILO[0], RW + 0.2, MILO[1] + 0.2), t, SHOES_OFF, 0.8)
    return o, cam((MILO[0] + 1.2, 0.95, MILO[1] + 2.6), (MILO[0], 0.9, MILO[1] - 0.8), (MILO[0] + 1.1, 1.0, MILO[1] + 2.3), (MILO[0], 1.0, MILO[1] - 1.5), k_(t, W_SHOES12 - .1, L13), fov=58, t=t), ROOM, {}
def s31(t):   # Then my chain.: the chain lifts off Milo's neck and flies to the mayor
    o = []; mall(o, t, doors=1.0)
    Hd, M, P = milo(o, *MILO, t, SCARED, dict(aL=-1.6, eL=0.6, aR=-0.6), nood=VSHOCK, narms=1.0)
    p, v = flyto(pt(M, (0, 1.75, 0.3)), (PILE[0] - 0.9, RW + 0.05, PILE[2] + 0.4), t, CHAIN_OFF, 0.7, 1.2)
    if t > CHAIN_OFF: chain_obj(o, T(*p) @ RX(0.6 + 5 * v) @ S(1.3), 0.8)
    return o, close(MILO, 3.4, 3.0, k_(t, L13 - .1, W_THEN13), t, h=2.6), ROOM, {}
HOUSE_T = W_HOUSE13 - .1
def s32(t):   # Then my house flew through the roof.: looking up: Milo's black house smashes through the skylight, glass rains
    o = []; hole = t > X('through', W_HOUSE13); mall(o, t, doors=1.0, hole=hole)
    u = k_(t, HOUSE_T, X('roof') + .2)
    milo_house(o, T(0.2, 12.0 - 8.5 * ease(u), -3.0) @ RY(2.5 * u) @ RZ(0.3 * math.sin(u * 6)) @ S(0.85))
    if hole:
        r = random.Random(3); d = t - X('through', W_HOUSE13)
        for i in range(14): box(o, T(r.uniform(-2.5, 2.5), 8.2 - 6 * d * d - r.random() * d * 3, -3 + r.uniform(-2, 2)) @ RZ(r.uniform(0, 6) + 4 * d), 0.15, 0.02, 0.1, GLASS, 0.02, 0.9, 0.8, shadow=False)
    folks(o, t, [(x, z) for x, z in CROWD if z < 0], fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.5, arms=0.7), seed=320)
    return o, cam((0.5, 1.6, 6.5), (0.1, 6.2, -3.0), (0.5, 1.6, 6.0), (0.1, 4.0, -3.0), k_(t, W_THEN13 - .1, L14), fov=62, t=t, shake=0.05 * pulse(t, X('roof'), .4)), ROOM, {}
def s33(t):   # I did a cooler pose.: Milo in socks leans back, finger guns, SMUG
    o = []; mall(o, t, doors=1.0, hole=True)
    lk = k_(t, L14, W_POSE14)
    milo(o, *MILO, t, SMUG, dict(lean=-0.2 * lk, aL=-1.5 * lk, aR=-1.5 * lk, eL=0.3, eR=0.3, lR=0.5 * lk), nood=SIDEEYE)
    rayburst(o, (MILO[0], 2.7, MILO[1] + 0.4), t, W_POSE14, C('#FFFFFF'), 0.8, 0.4)
    return o, cam((0.5, 1.4, MILO[1] + 4.8), (0.0, 2.3, MILO[1]), (0.5, 1.45, MILO[1] + 4.4), (0.0, 2.35, MILO[1]), k_(t, L14 - .1, W_HE14), fov=56, t=t), ROOM, {}
def s34(t):   # He did a cooler one.: the mayor does a bigger pose, one knee up, hat tip, a huge sparkle; Milo's stuff piled behind him
    o = []; mall(o, t, doors=1.0, hole=True); pile(o, t)
    lk = k_(t, W_HE14, X('one', W_HE14))
    Hd, M, P = mayor(o, *MAY, t, SMUG_M, dict(lean=-0.25 * lk, aL=-1.5 * lk, eL=0.3, aR=-3.0 * lk, eR=1.6 * lk, lR=-1.2 * lk, kR=1.5 * lk))
    rayburst(o, pt(Hd, (0, 0.2, 0.3)), t, X('one', W_HE14), GOLD, 1.2, 0.45)
    return o, cam((0.5, 1.2, MAY[1] + 5.4), (0.1, 2.7, MAY[1] - 0.6), (0.45, 1.25, MAY[1] + 5.0), (0.1, 2.8, MAY[1] - 0.6), k_(t, W_HE14 - .1, W_SO14), fov=58, t=t), ROOM, {}
def s35(t):   # So cool, the mall froze solid.: wide, ice races out from the runway across the floor, icicles shoot down, everybody freezes
    o = []; mall(o, t, doors=1.0, hole=True, frost=frost_of(t)); pile(o, t)
    milo(o, *MILO, t, SMUG, dict(lean=-0.2, aL=-1.5, aR=-1.5, eL=0.3, eR=0.3, lR=0.5), yaw=0.0, nood=VSHOCK)
    mayor(o, *MAY, t, SMUG_M, dict(lean=-0.25, aL=-1.5, eL=0.3, aR=-3.0, eR=1.6, lR=-1.2, kR=1.5))
    folks(o, t, seed=350)
    return o, cam((0.5, 6.0, 12.5), (0, 1.6, -3.0), (0.4, 5.6, 11.6), (0, 1.6, -3.0), k_(t, W_SO14 - .1, L15), fov=62, t=t, shake=0.04 * pulse(t, W_FROZE, .5)), env_at(t), {'flash': .25 * pulse(t, FREEZE_T + .3, .2)}
def s36(t):   # Icicles on the escalator...: the escalator covered in icicles, a frozen shopper halfway up, the steps don't move
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    p = lerp3(ESC0, ESC1, 0.45); mini(o, p[0], p[2], 7, 0.0, yaw=math.pi, face=SCARED, arms=0.6, y=p[1] + 0.15)
    box(o, T(p[0], p[1] + 2.5, p[2]), 0.36, 0.05, 0.33, ICE2, 0.05, 0.8, 0.2, shadow=False)
    return o, cam((3.0, 2.4, 3.2), (8.0, 2.8, -5.5), (3.4, 2.5, 2.6), (8.0, 3.0, -5.8), k_(t, L15 - .1, W_A15), fov=54, t=t), ICEENV, {}
def s37(t):   # ...a snowman at the cash register.: a snowman in a cashier cap rings up a frozen customer, beep
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    snowman(o, T(REG[0] - 0.2, 0.0, REG[2] - 1.3), t, HAPPY, pulse(t, X('register'), .3))
    mini(o, REG[0] + 0.3, REG[2] + 1.6, 3, 0.0, yaw=math.pi, face=SCARED, arms=0.4)
    rayburst(o, (REG[0] + 0.3, 1.9, REG[2] + 0.2), t, X('register'), C('#6FE0A0'), 0.5, 0.3)
    return o, cam((REG[0] + 2.2, 2.4, REG[2] + 4.8), (REG[0] - 0.1, 1.7, REG[2] - 0.6), (REG[0] + 2.0, 2.4, REG[2] + 4.3), (REG[0] - 0.1, 1.7, REG[2] - 0.6), k_(t, W_A15 - .1, HEL), fov=54, t=t), ICEENV, {}
def s38(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle with frost on his head
    o = []; mall(o, t, frost=1.0, hole=True)
    return ncu(o, t, HEL, L16 - .3, ICEENV, HELLY, flat=True, d0=1.6, d1=1.35, frost=True)
def s39(t):   # I stood there in my socks.: Milo alone on the icy runway in socks, CRY, shivering; the mayor behind on his pile
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0); pile(o, t)
    sh = 0.04 * math.sin(t * 40)
    milo(o, MILO[0] + sh, MILO[1], t, CRY, dict(aL=-0.5, eL=1.6, sL=0.2, aR=-0.5, eR=1.6, sR=0.2), nood=CRY, narms=-0.3)
    mayor(o, *MAY, t, SMUG_M, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35))
    return o, cam((0.8, 1.3, MILO[1] + 4.0), (0.1, 1.5, MILO[1] - 1.0), (0.75, 1.35, MILO[1] + 3.6), (0.1, 1.6, MILO[1] - 1.0), k_(t, L16 - .1, N2), fov=60, t=t), ICEENV, {}
def s40(t):   # Noodle: "Bro."
    o = []; mall(o, t, frost=1.0, hole=True); return ncu(o, t, N2, N2 + .4, ICEENV, flat=True, frost=True)
def s41(t):   # Flip your jacket.: Noodle on Milo's shoulder tugs his jacket collar, Milo looks down at it
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    Hd, M, P = milo(o, *MILO, t, SHOCK, dict(nod=0.35, aL=-1.0, eL=1.5, sL=0.2), nood=HAMSHOUT if talking(t, W_FLIP, L18 - .3) else HAM, narms=-1.2, nscale=0.78)
    return o, cam((0.9, 2.5, MILO[1] + 3.2), (0.2, 2.5, MILO[1]), (0.8, 2.5, MILO[1] + 2.8), (0.2, 2.5, MILO[1]), k_(t, W_FLIP - .1, L18), fov=56, t=t), ICEENV, {}
def s42(t):   # So I flipped my jacket.: Milo whips the jacket off and back on in a spin, POOF, it is gold now
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    yw = 2 * math.pi * ease(k_(t, W_FLIPPED - .1, W_FLIPPED + .45))
    milo(o, *MILO, t, DETER if t < GOLD_T else STAR, dict(aL=-2.9, aR=-2.9, sL=0.4, sR=0.4), yaw=yw, nood=VSHOCK, narms=1.0)
    poof(o, (MILO[0], 1.9, MILO[1] + 0.3), t, GOLD_T - .05, 1.5, 0.5, GOLD)
    return o, close(MILO, 3.9, 3.5, k_(t, L18 - .1, W_PURE), t, h=2.3), ICEENV, {'flash': .2 * pulse(t, GOLD_T, .15)}
def s43(t):   # Pure gold inside.: low angle, Milo in the shining gold jacket, STAR, gold rays; the ice around him starts to glow
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    Hd, M, P = milo(o, *MILO, t, STAR, dict(aL=-1.2, eL=1.9, sL=0.3, aR=-1.2, eR=1.9, sR=0.3, lean=-0.08), nood=STAR, narms=1.0)
    rayburst(o, pt(M, (0, 1.5, 0.4)), t, W_GOLD7 if False else X('gold', W_PURE), GOLD, 1.8, 0.6)
    folks(o, t, [(x, z) for x, z in CROWD if z < 0], seed=430)
    return o, cam((0.5, 0.9, MILO[1] + 5.0), (0.0, 2.6, MILO[1]), (0.45, 0.95, MILO[1] + 4.6), (0.0, 2.7, MILO[1]), k_(t, W_PURE - .1, L19), fov=58, t=t), ICEENV, {'expo': 1.06}
def s44(t):   # The mayor copied me, ripped his jacket,: the mayor yanks at his jacket to flip it... RIIIP, rags
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0); pile(o, t)
    g = RIP_T
    Hd, M, P = mayor(o, *MAY, t, DETER if t < g else VSHOCK_M, dict(aL=-0.7, eL=1.3, sL=0.6, aR=-0.7, eR=1.3, sR=0.6) if t < g else dict(aL=-2.2, aR=-2.2, sL=0.9, sR=0.9))
    if t > g:
        r = random.Random(2); d = t - g
        for i in range(8): box(o, T(r.uniform(-1, 1) * (0.5 + 2 * d), 2.4 + 2 * d - 4 * d * d, MAY[1] + r.uniform(-0.5, 0.8)) @ RZ(r.uniform(0, 6) + 5 * d), 0.12, 0.08, 0.02, C('#1F1F26'), 0.02, 0.6)
    return o, close(MAY, 4.2, 3.8, k_(t, L19 - .1, W_AND19), t, h=3.0, shake=0.04 * pulse(t, g, .3)), ICEENV, {}
def s45(t):   # ...and his pants fell down!: wide, his jeans drop to his ankles: pink heart boxers; the crowd gasps
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    mayor(o, *MAY, t, VSHOCK_M if t > PANTS_T else SCARED, dict(aL=-0.4, aR=-0.4, kL=0.2, kR=0.2))
    folks(o, t, [(x, z) for x, z in CROWD if z < 2], fn=lambda i, x, z: dict(face=VSHOCK, arms=0.6), seed=450, frozen=False)
    return o, cam((0.4, 1.8, MAY[1] + 6.0), (0.0, 1.6, MAY[1]), (0.4, 1.8, MAY[1] + 5.5), (0.0, 1.5, MAY[1]), k_(t, W_AND19 - .1, L20), fov=56, t=t, shake=0.05 * pulse(t, PANTS_T, .3)), ICEENV, {'flash': .15 * pulse(t, PANTS_T, .12)}
def s46(t):   # Not cool!: the whole crowd points and laughs at the mayor, a red ring, CRY
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    mayor(o, *MAY, t, CRY, dict(aL=-0.4, aR=-0.4))
    coolring(o, (MAY[0], RW, MAY[1]), t, L20 + .05, 1.4, 0.6, RED)
    folks(o, t, fn=lambda i, x, z: dict(face=GIRLLAUGH if i % 2 else YELL, arms=0.9, yaw=math.atan2(-x, MAY[1] - z)), seed=460, frozen=False)
    return o, cam((0.3, 3.6, 8.4), (0.0, 2.0, -1.5), (0.3, 3.5, 7.8), (0.0, 2.0, -1.5), k_(t, L20 - .1, W_EVERY20), fov=60, t=t, shake=0.03), ICEENV, {}
def s47(t):   # Everything flew back.: wide, the house lifts off the pile and flies up through the skylight, shoes and chain zip back
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0); pile(o, t, house=False, shoes=False, chain=False)
    u = k_(t, W_EVERY20, W_MY20 + .2)
    milo_house(o, T(PILE[0] - 0.4 + 0.2 * u, RW + 8.0 * ease(u), PILE[2] - 1.6) @ RY(-0.3 + 3 * u) @ S(0.85))
    for q in (-1, 1):
        p, v = flyto((PILE[0] - 0.9 + 0.35 * q, RW, PILE[2] + 1.3), (MILO[0] + 0.25 * q, RW + 0.1, MILO[1]), t, W_EVERY20 + .1, 0.8, 1.8)
        if v < 1: shoe(o, T(*p) @ RY(5 * v) @ S(1.6))
    p, v = flyto((PILE[0] - 0.9, RW + 0.05, PILE[2] + 0.4), (MILO[0], 2.3, MILO[1]), t, W_EVERY20 + .2, 0.8, 1.6)
    if v < 1: chain_obj(o, T(*p) @ RX(5 * v) @ S(1.3), 0.8)
    milo(o, *MILO, t, STAR, dict(aL=-2.6, aR=-2.6), nood=STAR, narms=1.0); mayor(o, *MAY, t, CRY)
    return o, cam((4.6, 3.6, 7.0), (0.3, 3.0, -1.5), (4.3, 3.8, 6.4), (0.3, 4.2, -1.5), k_(t, W_EVERY20 - .1, W_MY20), fov=60, t=t), ICEENV, {}
def s48(t):   # My chain, my shoes, my house.: close, the chain drops over his head, the shoes snap onto his feet, STAR
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    Hd, M, P = milo(o, *MILO, t, STAR, dict(aL=-2.9, aR=-2.9, sL=0.3, sR=0.3) if t > W_HOUSE20 else dict(aL=-1.4, eL=1.2, aR=-1.4, eR=1.2), nood=STAR, narms=1.0)
    for tm in (CHAIN_BACK, SHOES_BACK, W_HOUSE20): rayburst(o, pt(M, (0, 1.6, 0.4)), t, tm, GOLD, 1.0, 0.35)
    return o, close(MILO, 4.0, 3.5, k_(t, W_MY20 - .1, PAT), t, h=2.3), ICEENV, {}
def s49(t):   # PATRYK!: the bunny on the cash register screams, the ice cracks, everybody jumps
    o = []; mall(o, t, doors=1.0, hole=True, frost=1.0)
    folks(o, t, [(x, z) for x, z in CROWD if x < 0], fn=lambda i, x, z: dict(face=VSHOCK), seed=490, frozen=False, hop=0.3)
    bunny(o, T(REG[0] + 0.2, 1.1, REG[2] + 0.1) @ S(1.7 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (REG[0] + 0.2, 2.4, REG[2] + 0.5), t, PAT, YEL, 2.4, .5)
    return o, cam((REG[0] + 0.9, 2.6, REG[2] + 5.0), (REG[0] + 0.2, 2.2, REG[2]), (REG[0] + 0.9, 2.6, REG[2] + 4.4), (REG[0] + 0.2, 2.3, REG[2]), k_(t, PAT, PAT + .8), fov=54, t=t, shake=0.06), ICEENV, {'flash': .4 * pulse(t, PAT, .15)}
def party(o, t, pot=False):
    mall(o, t, doors=1.0, hole=True, frost=frost_of(t))
    folks(o, t, fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH, YELL)[i % 4], arms=1.0, tilt=0.12 * math.sin(t * 4.5 + i)), seed=540, frozen=False, hop=0.3)
    if pot: potato(o, T(-3.0, 0.0, -1.4) @ S(1.0), t, 1.0)
    mayor(o, 1.0, -3.2, t, CRY, dict(aL=-0.3, aR=-0.3))
def s50(t):   # The ice melted, and the potato sang.: the ice drips away into puddles; Papa Frita pops out of a clothes rack
    o = []; party(o, t); up = back(k_(t, W_POT - .15, W_POT + .25)); rack(o, T(-3.0, 0, -0.6))
    potato(o, T(-3.0, -2.6 * (1 - up), -1.4) @ S(1.0), t, .5)
    for i in range(10): sph(o, T(-6 + 1.3 * i, 4.2 - 3.0 * ((t * 1.6 + i * 0.3) % 1), -10.55) @ S(0.05, 0.08, 0.05), ICE, 0.9, 0.2, shadow=False)
    milo(o, *MILO, t, STAR, dance(t, 0.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((-1.2, 3.6, 7.6), (-1.8, 2.6, -1.0), (-1.2, 3.6, 8.1), (-1.8, 2.7, -1.0), k_(t, L22 - .1, PAPA), fov=56, t=t), env_at(t), {}
def s51(t):   # PAPA FRITAS: party on the runway, Milo dances in gold, confetti, the potato sings
    o = []; party(o, t, pot=True); confetti(o, (0, 7.0, 0.0), t - PAPA, n=80, seed=6, spread=7)
    milo(o, *MILO, t, STAR, dance(t, 1.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((0.4, 3.4, 10.4), (-0.6, 2.6, -0.5), (0.3, 3.4, 9.8), (-0.6, 2.7, -0.5), k_(t, PAPA, PAPA + 1.3), fov=58, t=t), ROOM, {}
def s52(t):   # overhead party
    o = []; mall(o, t, ceiling=False, doors=1.0, frost=0.0)
    folks(o, t, fn=lambda i, x, z: dict(face=GRIN, arms=1.0), seed=540, frozen=False, hop=0.35)
    potato(o, T(-3.0, 0.0, -1.4) @ S(1.0), t, 1.0); confetti(o, (0, 7.0, 0.0), t - PAPA, n=80, seed=6, spread=7)
    milo(o, *MILO, t, STAR, dance(t, 0.5, GRIN), nood=STAR, narms=1.0); dan(o, 0.6, -0.6, t, STAR, 0.45)
    return o, cam((0, 14.0, 7.0), (0, 1.0, -1.0), (0, 13.4, 6.4), (0, 1.2, -1.0), k_(t, PAPA + 1.3, L24), fov=58, t=t), ROOM, {}
def s53(t):   # Then the whole town bought my jacket.: wide, a gold wave: everybody now wears the gold jacket, the racks are gold too
    o = []; mall(o, t, doors=1.0, hole=True, gold_racks=True)
    twins_crowd(o, t, fn=lambda i, x, z: dict(arms=0.0 if t < W_BOUGHT + 0.03 * i else 0.8 * (i % 2)), seed=530)
    milo(o, *MILO, t, SHOCK, dict(aL=-0.5, aR=-0.5), nood=VSHOCK, narms=1.0, gold=True)
    for i in range(6): poof(o, (CROWD[i * 5][0], 1.5, CROWD[i * 5][1]), t, W_BOUGHT + 0.05 * i, 0.8, 0.4, GOLD)
    return o, cam((0.5, 4.6, 11.5), (0, 1.8, -2.5), (0.4, 4.4, 10.6), (0, 1.8, -2.5), k_(t, L24 - .1, N3), fov=60, t=t), ROOM, {}
def s54(t):   # Noodle: "Bro. Three hundred twins.": on Milo's shoulder, deadpan, gold twins all around
    o = []; mall(o, t, doors=1.0, hole=True, gold_racks=True)
    twins_crowd(o, t, spots=[(x, z) for x, z in CROWD if z > -1], seed=540)
    Hd, M, P = milo(o, *MILO, t, SCARED, dict(aL=-0.6, aR=-0.6), nood=HAMSHOUT if talking(t, N3, L26 - .3) else HAMFLAT, narms=-0.4, nscale=0.78, gold=True)
    return o, close((MILO[0] + 0.55, MILO[1]), 2.9, 2.6, k_(t, N3 - .1, L26), t, h=2.55), ROOM, {}
def s55(t):   # And they're all cooler than me.: all the gold twins strike a pose at once, gold ring; Milo's chain and shoes fly off again, CRY
    o = []; mall(o, t, doors=1.0, hole=True, gold_racks=True)
    g = W_COOLER26
    twins_crowd(o, t, fn=lambda i, x, z: dict(face=STAR, arms=1.0 if t > g else 0.0, yaw=math.atan2(-x, MILO[1] - z) * 0.7), seed=550)
    Hd, M, P = milo(o, *MILO, t, CRY if t > g else SCARED, dict(aL=-0.5, aR=-0.5), nood=CRY, narms=-0.3, gold=True, chain=t < g + .1, socks=t > g + .1)
    coolring(o, (MILO[0], RW, MILO[1]), t, g, 1.6, 0.6, GOLD)
    p, v = flyto(pt(M, (0, 1.75, 0.3)), (-4.0, 2.6, -2.0), t, g + .1, 0.6, 1.2)
    if 0 < v < 1: chain_obj(o, T(*p) @ RX(5 * v) @ S(1.3), 0.8)
    return o, cam((0.4, 3.0, MILO[1] + 6.4), (0.0, 2.2, MILO[1] - 1.5), (0.4, 3.0, MILO[1] + 5.8), (0.0, 2.2, MILO[1] - 1.5), k_(t, L26 - .1, W_BEC), fov=58, t=t, shake=0.04 * pulse(t, g, .3)), ROOM, {'flash': .12 * pulse(t, g, .12)}
def s56(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_COOLER1 - .1, s02), (L2 - .1, s03), (W_MALL2 - .1, s04), (L3 - .1, s05), (W_ONE3 - .1, s06), (W_HOUSE3 - .1, s07),
        (L4 - .1, s08), (W_NOBODY - .1, s09), (N1 - .1, s10), (W_LOOK - .1, s11), (L6 - .1, s12), (W_WALKED - .1, s13), (L7 - .1, s14),
        (W_BRAIDS - .1, s15), (W_MY7 - .1, s16), (L8 - .1, s17), (W_GASP - .1, s18), (W_WHOS - .1, s19), (L9 - .1, s20), (W_ONE9 - .1, s21),
        (W_CROWD - .1, s22), (L10 - .1, s23), (W_DRIB - .1, s24), (HU - .08, s25), (HU2 - .08, s26), (HU3 - .08, s27), (L12 - .1, s28),
        (W_COOLER12 - .1, s29), (W_SHOES12 - .1, s30), (L13 - .1, s31), (W_THEN13 - .1, s32), (L14 - .1, s33), (W_HE14 - .1, s34),
        (W_SO14 - .1, s35), (L15 - .1, s36), (W_A15 - .1, s37), (HEL - .1, s38), (L16 - .1, s39), (N2 - .1, s40), (W_FLIP - .1, s41),
        (L18 - .1, s42), (W_PURE - .1, s43), (L19 - .1, s44), (W_AND19 - .1, s45), (L20 - .1, s46), (W_EVERY20 - .1, s47), (W_MY20 - .1, s48),
        (PAT - .08, s49), (L22 - .1, s50), (PAPA - .08, s51), (PAPA + 1.3, s52), (L24 - .1, s53), (N3 - .1, s54), (L26 - .1, s55), (W_BEC - .1, s56)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['DRESS THE SAME', '= LOSE IT ALL']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['dress', 'like'], ['cooler', 'one'], ['takes', 'it', 'all.'], ['mall'], ['New', 'Year', 'sale.'], ['wrong', 'sweater,'], ['house', 'gone.'],
               ['player.'], ['my', 'jacket.'], ['door.'], ['Mayor', 'Hush.'], ['Black', 'jacket.'], ['Gold', 'chain.'], ['Braids.'], ['exact', 'outfit!'],
               ['Twins!'], ['gasped.'], ["Who's", 'cooler?'], ['runway'], ['spin,'], ['crazy.'], ['one', 'finger.'], ['Cooler.'], ['shoes'],
               ['chain.'], ['roof.'], ['cooler', 'pose.'], ['froze', 'solid.'], ['Icicles'], ['snowman'], ['socks.'], ['Flip'], ['Pure', 'gold'],
               ['ripped'], ['pants', 'fell', 'down!'], ['Not', 'cool!'], ['flew', 'back.'], ['house.'], ['potato'], ['bought'],
               ['Three', 'hundred', 'twins.'], ['cooler', 'than', 'me.'], ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 50
