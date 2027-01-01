"""Episode 51 (the big New Year swim at the town's outdoor heated pool in the snow, new Pool set: tiled deck around a blue pool
with lane ropes, a low diving board and a tall diving tower, a lifeguard chair with an umbrella, deckchairs, bunting, a picket
fence with a gate, snowy lawns and the town's houses behind, and a giant bath plug with a chain in the pool floor): in this
town, if you splash somebody, they get your house.
Frame 1: Milo's big face on the near deck, the pool full of swimmers behind him; FIRST_HIT 0.3 s: a kid in the water slaps a
splash onto the girl at the edge and his little house pops out and flies into her arms.
NO roll call (ep50 had none either; line 3 stays in the setting: everybody swims super, super slowly, the lifeguard too).
Milo (player skin) "players don't swim, players chill", Noodle: "Bro. You can't swim." One-off rival Cannonball Carl (the biggest
kid in town, swim cap, goggles, tiny floaties) does cannonball after cannonball: twenty houses, the lifeguard's house, the ice
cream truck, half the town, a tower of houses. Carl climbs the high tower; Dan tries to stop him dribbling on the low board
({huss} at 25.4 s, ball on fire, board bouncing), the ball falls in and splashes Carl, so Dan's house goes too. Carl's biggest
cannonball splashes the SUN and the sun goes out -> {helly}. Carl owns the sun and every house except Milo's; he jumps at Milo.
Noodle: "Bro. Pull the plug." Milo pulls the giant plug, the pool drains in one second, Carl lands flat in an empty pool: no
splash; the water shoots back up out of the drain onto Carl: Milo splashed him, so everything flies to Milo, even the sun; Milo
gives it all back (player move), the sun lights up again; the bunny yells ({patryk}), everybody jumps in, the potato floats by
singing ({papa_fritas} 56.3 s). Backfire (one fast beat): Noodle shakes himself dry on Milo, Milo's house flies to Noodle,
"Bro. My house now.", Milo got splashed by a hamster, because... -> loops into line 1.
No mayor (ep50 had him); one-off rival, the hero wins with a player move (Noodle's tip), then Noodle takes the hero's house."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
from engine import *
from world import *
from faces import *
from cast import *
from kit import *
from words import WORDS, VO_END

def X(word, after=0.0):
    """exact word (punctuation stripped, case-sensitive) at or after `after`"""
    w0 = word.strip('.,!?"\':')
    for w, a, b in WORDS:
        if a >= after - 1e-6 and w.strip('.,!?"\':') == w0: return a
    raise SystemExit(f'word {word!r} not found after {after:.2f}s')

YEL = C('#FFC21A'); RED = C('#E23B3B'); POT = C('#C99A5B'); GOLD = C('#FFC93A'); PAPER = C('#FFFFFF'); WOOD = C('#B9824A')
DWOOD = C('#6B4226'); BLUE = C('#3B7BE2'); PINKC = C('#FF6FA8'); CYAN = C('#3FE0F0'); ORANGE = C('#FF8A1A'); FIRE = C('#FF7A1A')
FIRE2 = C('#FFD23A'); GREEN = C('#7BE07A'); PURP = C('#8A5CF0'); WATER = C('#33B4EE'); WATER2 = C('#7FD8FF'); TILE = C('#8EDBF7')
DECK = C('#F3EDE2'); SNOW = C('#F4F8FF'); FOAM = C('#F2FBFF')
CHARS['dan'] = dict(CHARS['kid3'], shirt=RED, pants=RED, shoes=C('#FFFFFF'), hair=INK, hairstyle='short', face=GRIN, scale=1.05)
CHARS['carl'] = dict(shirt=C('#2CC4C4'), pants=C('#E8453C'), shoes=SKIN, hair=C('#FFD23F'), hairstyle='short', face=GRIN, scale=1.42, stripe=PAPER)
CHARS['splash'] = dict(CHARS['kid1'], shirt=C('#FF8A1A'), hairstyle='messy', hair=C('#4A2E1A'), face=GRIN)
CHARS['girl2'] = dict(CHARS['kid2'], shirt=C('#FF6FA8'), pants=C('#FF6FA8'), shoes=SKIN, hairstyle='pony', hair=C('#1E1E26'), face=GIRL, badge=BADGE_HEART)
CHARS['guard'] = dict(CHARS['adult1'], shirt=C('#E23B3B'), pants=C('#F4F4F6'), shoes=SKIN, hairstyle='short', hair=C('#F2D16B'), face=NEUTRAL)
DAY = dict(ENV_DAY, sunc=hexc('#FFF1D8', 2.3))
DIM = dict(ENV_GOLD, sunc=hexc('#B9AEE8', 1.75), sky=hexc('#8F8CC4', 0.85), gnd=hexc('#6A6280', 0.6), fog=hexc('#9C98C8', 0.9), top=hexc('#4E4A86', 0.85))
FIRST_HIT = 0.3
FLASH_FORWARD = False

# ---------- word times
L1 = X('In'); W_SPLASH1 = X('splash'); W_THEY = X('they'); L2 = X('And'); W_NEW = X('New'); W_POOL2 = X('pool')
L3 = X('So'); W_SUPER = X('super'); L4 = X('But'); W_PLAYERS = X('Players'); W_CHILL = X('chill'); N1 = X('Bro'); W_YOU5 = X('You', N1)
L6 = X('Then', N1); W_GATE = X('gate'); W_CANNON = X('Cannonball'); L7 = X('Biggest'); W_TINY = X('Tiny'); L8 = X('He', W_TINY)
W_GIANT = X('Giant'); L9 = X('Splash', W_GIANT); W_TW2 = X('Twenty', X('Twenty', L9) + .1); L10 = X('Again'); W_LIFE = X("lifeguard's")
W_ICE = X('ice'); W_BY = X('By'); L11 = X('Then', W_BY); W_CLIMB = X('climbed'); L12 = X('Dan', L11); W_DRIB = X('dribbling')
HU = X('Huss'); HU2 = X('Huss', HU + .1); HU3 = X('Huss', HU2 + .1); L13 = X('The', HU3); W_FELL = X('fell'); W_SPL13 = X('Splash', HU3)
W_DANS = X("Dan's"); W_THEN13 = X('Then', W_DANS); W_JUMP13 = X('jumped', W_THEN13); L14 = X('The', W_JUMP13); W_SPLASHED14 = X('splashed', L14)
W_AND14 = X('And', L14); W_OUT = X('out', W_AND14); HEL = X('What'); L15 = X('Carl', HEL); W_EVERY15 = X('every', L15); W_EXCEPT = X('Except')
L16 = X('Then', W_EXCEPT); W_AND16 = X('and', L16); N2 = X('Bro', L16); W_PULL = X('Pull'); L18 = X('I', W_PULL); W_GONE = X('Gone')
L19 = X('Carl', W_GONE); W_NO = X('No', L19); L20 = X('Then', W_NO); W_ONTO = X('onto', L20); L21 = X('I', W_ONTO); W_SO21 = X('So', L21)
W_EVEN = X('Even', L21); L22 = X('I', W_EVEN); W_BACK22 = X('back', L22); PAT = X('Patryk'); L23 = X('Everybody', PAT); W_POT = X('potato')
PAPA = X('Papa'); L24 = X('Then', PAPA); W_ON24 = X('On', L24); N3 = X('Bro', L24); W_MY = X('My', N3); L26 = X('I', W_MY); W_BEC = X('Because')
SUN_OUT = W_OUT - .1; SUN_BACK = W_BACK22
DRAIN0 = W_GONE - .15; DRAIN1 = W_GONE + .45                  # the pool empties
REFILL0 = L20 + .2; REFILL1 = W_ONTO + .5                      # the water shoots back up and the pool is full again
def sun_on(t): return not (SUN_OUT < t < SUN_BACK)
def env_at(t): return DAY if sun_on(t) else DIM

# ---------- helpers
def k_(t, a, b): return ramp(t, a, b)
def pt(M, v=(0, 0, 0)): return tuple(float(x) for x in (M @ np.array([v[0], v[1], v[2], 1.0]))[:3])
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def arc_p(p, q, u, h=2.0): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h * math.sin(math.pi * u), p[2] + (q[2] - p[2]) * u)
def flyto(p0, p1, t, t0, dur=0.7, h=2.0):
    u = k_(t, t0, t0 + dur); return arc_p(p0, p1, u, h), u
PX = 4.2; PZ0 = -10.5; PZ1 = 1.0; PC = (PZ0 + PZ1) / 2; PH = (PZ1 - PZ0) / 2; BOT = -2.1
def wl_at(t):
    """water level: full, drained in one second, shot back up"""
    if t < DRAIN0: return -0.12
    if t < REFILL0: return -0.12 + (BOT + 0.02 + 0.12) * ease(k_(t, DRAIN0, DRAIN1))
    return BOT + 0.02 + (-0.12 - BOT - 0.02) * ease(k_(t, REFILL0, REFILL1))
MILO = (0.6, 4.2)
def milo(o, x, z, t, face=SMUG, pose=None, yaw=0.0, nood=HAM, narms=0.3, nscale=0.62, y=0.0, wet=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t), 'face': face, **(pose or {})}
    Hd = person(o, 'milo', 'milo', M, P, t)
    if nood is not None: noodle(o, M @ T(0.72, 1.92, 0.06) @ S(nscale), {'face': nood, 'arms': narms}, t=t)
    if wet > 0: drips(o, pt(Hd, (0, -0.1, 0)), t, 0.5, 8)
    return Hd, M, P
def body(o, who, x, z, t, face=HAPPY, pose=None, yaw=0.0, y=0.0):
    M = T(x, y, z) @ RY(yaw); P = {**idle(t, x), 'face': face, **(pose or {})}; Hd = person(o, who, who, M, P, t)
    return Hd, M, P
def goggles(o, Hd, down=False):
    y = 0.06 if down else 0.24
    for s in (-1, 1): ring(o, Hd @ T(s * 0.14, y, 0.356), 0.08, C('#1E1E22'), 0.02); box(o, Hd @ T(s * 0.14, y, 0.352), 0.07, 0.07, 0.01, C('#7FD8FF'), 0.01, 0.9, 0.3, shadow=False)
    box(o, Hd @ T(0, y, 0), 0.392, 0.025, 0.372, C('#1E1E22'), 0.02, 0.4)
def carl(o, x, z, t, face=GRIN, pose=None, yaw=0.0, y=0.0, M=None, ball=0.0):
    """Cannonball Carl: big kid, yellow swim cap, goggles, tiny orange floaties. ball 0..1 curls him into a cannonball"""
    P = {**idle(t, 2.0), 'face': face, **(pose or {})}
    if ball > 0:
        b = ball; P.update(lL=-1.9 * b, lR=-1.9 * b, kL=2.4 * b, kR=2.4 * b, aL=-1.2 * b, aR=-1.2 * b, eL=1.6 * b, eR=1.6 * b, sL=0.1, sR=0.1, lean=0.5 * b, nod=0.2 * b)
    M = M if M is not None else T(x, y, z) @ RY(yaw)
    Hd = person(o, 'carl', 'carl', M, P, t); goggles(o, Hd)
    sc = CHARS['carl']['scale']; R = M @ T(0, P.get('bounce', 0.0), 0) @ S(sc)
    Tor = R @ T(0, 0.92, 0) @ RX(P.get('lean', 0.0)) @ RZ(P.get('roll', 0.0))
    for side, ka, ks in ((-1, 'aL', 'sL'), (1, 'aR', 'sR')):
        A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * P.get(ks, 0.05)) @ RX(P.get(ka, 0.0))
        tor(o, A @ T(0, -0.2, 0) @ S(0.23, 0.32, 0.25), ORANGE, 0.6)                              # tiny floaties
    return Hd, M, P
def dingfx(o, p, t, t0, s=1.0, col=None): rayburst(o, p, t, t0, col or YEL, s, 0.35)
def poof(o, p, t, t0, s=1.0, dur=0.45, col=None):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * 0.628; r = 0.6 * s * eout(k)
        sph(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r * 0.7, p[2] + 0.2) @ S(0.28 * s * (1 - k) + 0.01), col or C('#FFFFFF'), 0.2, 0.4, shadow=False)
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
MHC = C('#26262E')                                           # Milo's house: black with a gold door
def milo_house(o, M):
    mhouse(o, M, MHC, GOLD); box(o, M @ T(0, 0.5, 0.92), 0.22, 0.5, 0.03, GOLD, 0.03, 0.9, 0.2)
def dan_house(o, M):
    mhouse(o, M, C('#FFFFFF'), RED)
    cyl(o, M @ T(0.0, 1.35, 0.95) @ RX(1.57) @ S(0.2, 0.02, 0.2), ORANGE, 0.5)                       # a hoop on the wall
def truck(o, M):
    box(o, M @ T(0, 0.75, 0), 0.7, 0.55, 1.4, PAPER, 0.1, 0.4); box(o, M @ T(0, 0.75, 0.0), 0.72, 0.1, 1.42, PINKC, 0.04, 0.4)
    box(o, M @ T(0, 0.9, 1.0), 0.66, 0.35, 0.02, C('#8FD0FF'), 0.02, 0.8, 0.3)
    for q in (-1, 1):
        for w in (-0.8, 0.8): cyl(o, M @ T(q * 0.7, 0.22, w) @ RZ(1.57) @ S(0.22, 0.08, 0.22), INK, 0.3)
    cone(o, M @ T(0, 1.75, -0.2) @ RX(math.pi) @ S(0.25, 0.45, 0.25), C('#E0A860'), 0.3); sph(o, M @ T(0, 1.85, -0.2) @ S(0.3), PINKC, 0.4)
def drips(o, p, t, s=1.0, n=8, seed=2):
    r = random.Random(seed)
    for i in range(n):
        u = (t * 1.8 + r.random()) % 1.0
        sph(o, T(p[0] + r.uniform(-0.35, 0.35) * s, p[1] - 0.9 * u * s, p[2] + r.uniform(0.2, 0.4) * s) @ S(0.035 * s + 0.02, 0.055 * s + 0.03, 0.035 * s + 0.02), WATER2, 0.9, 0.4, shadow=False)
def splashfx(o, p, t, t0, s=1.0, dur=0.8, n=22, seed=1, up=1.0):
    """a splash: a crown of foam + droplets flying up and out"""
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur; r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); v = r.uniform(0.6, 1.4) * s; vy = r.uniform(1.2, 2.6) * s * up
        x = p[0] + math.cos(a) * v * d * 2.2; z = p[2] + math.sin(a) * v * d * 2.2; y = p[1] + vy * d * 2.2 - 6 * d * d
        sph(o, T(x, max(y, p[1]), z) @ S(0.09 * s * (1 - 0.5 * k) + 0.02), (WATER2, FOAM)[i % 2], 0.9, 0.5, shadow=False)
    for j in range(12):
        a = j * 0.5236; rr = (0.3 + 0.9 * eout(k)) * s
        sph(o, T(p[0] + math.cos(a) * rr, p[1] + 0.15 * s * (1 - k), p[2] + math.sin(a) * rr) @ S(0.16 * s * (1 - k) + 0.02, 0.22 * s * (1 - k) + 0.02, 0.16 * s * (1 - k) + 0.02), FOAM, 0.6, 0.5, shadow=False)
def column(o, x, z, y0, h, t, w=1.0):
    """a tall water column (the cannonball splash going up)"""
    if h <= 0: return
    n = max(3, int(h / 0.5))
    for i in range(n):
        u = i / n; y = y0 + h * u; rr = w * (1.0 - 0.55 * u) * (1 + 0.12 * math.sin(t * 17 + i))
        sph(o, T(x + 0.15 * math.sin(i * 1.7 + t * 9), y, z + 0.15 * math.cos(i * 2.1)) @ S(rr, 0.45, rr), (FOAM, WATER2)[i % 2], 0.7, 0.45, shadow=False)
    sph(o, T(x, y0 + h, z) @ S(w * 0.7, 0.5, w * 0.7), FOAM, 0.6, 0.5, shadow=False)
def rain(o, c, t, t0, dur=1.2, n=40, R=5.0, h=6.0, seed=3):
    """water falling back down over an area"""
    d = t - t0
    if d < 0 or d > dur: return
    r = random.Random(seed)
    for i in range(n):
        ph = r.random(); y = c[1] + h * (1 - ((d / dur + ph) % 1.0))
        sph(o, T(c[0] + r.uniform(-R, R), y, c[2] + r.uniform(-R * 0.7, R * 0.7)) @ S(0.06, 0.16, 0.06), WATER2, 0.9, 0.4, shadow=False)
def sky_sun(o, M, face=HAPPY, glow=1.0, grey=False):
    c1 = C('#9A9AA8') if grey else C('#FFD23A'); c2 = C('#7E7E8C') if grey else C('#FFB21A'); g = 0.0 if grey else glow
    sph(o, M @ S(1.0), c1, 0.2, 2.2 * g, shadow=False)
    box(o, M @ T(0, 0, 0.9), 0.55, 0.5, 0.12, c1, 0.1, 0.2, 1.4 * g + (0.3 if grey else 0), face=face, shadow=False)
    for i in range(12):
        a = i * math.pi / 6; box(o, M @ T(math.cos(a) * 1.45, math.sin(a) * 1.45, 0) @ RZ(a), 0.3, 0.08, 0.05, c2, 0.03, 0.2, 2.0 * g, shadow=False)
SUNP = (-7.0, 19.0, -40.0)
def the_sun(o, t, face=None):
    if t > SUN_OUT and t < W_EVEN: return                         # Carl has it (drawn by the shots)
    sky_sun(o, T(*SUNP) @ S(3.0), face if face is not None else GRIN, 1.0, grey=not sun_on(t))
def cloud(o, p, s=1.0):
    for a, b, r in ((0, 0, 1.0), (1.1, -0.2, 0.75), (-1.1, -0.25, 0.7), (0.5, 0.45, 0.7)): sph(o, T(p[0] + a * s, p[1] + b * s, p[2]) @ S(r * s, r * s * 0.8, r * s * 0.7), PAPER, 0.1, 0.4, shadow=False)

# ---------- the pool
LOWB = (-2.2, 1.0); HIGHB = (2.2, 6.0)                       # (x, board height)
GUARD = (-5.7, -3.2); GATE = (-10.0, 2.5); CP = (-7.3, -7.0)  # lifeguard chair, gate in the left fence, Carl's house pile
PLUG = (0.0, PC); PULL = (MILO[0] + 0.9, MILO[1] - 0.6)
def deck_box(o, x0, x1, z0, z1, col, y=0.0, checker=0.0):
    box(o, T((x0 + x1) / 2, y - 1.1, (z0 + z1) / 2), (x1 - x0) / 2, 1.1, (z1 - z0) / 2, col, 0.02, 0.15, checker=checker)
def tower(o):
    x, h = HIGHB
    for qx in (-0.5, 0.5):
        for z in (-12.4, -11.2): box(o, T(x + qx, h / 2, z), 0.1, h / 2, 0.1, C('#E8EAF0'), 0.04, 0.5)
    box(o, T(x, h, -10.6), 0.62, 0.08, 2.0, C('#3B7BE2'), 0.04, 0.4)
    for q in (-1, 1): box(o, T(x + q * 0.62, h + 0.5, -11.6), 0.03, 0.5, 1.0, C('#E8EAF0'), 0.02, 0.6); box(o, T(x + q * 0.62, h + 1.0, -11.6), 0.04, 0.04, 1.0, C('#E8EAF0'), 0.02, 0.6)
    for k in range(int(h / 0.5)): box(o, T(x, 0.3 + 0.5 * k, -12.75), 0.45, 0.03, 0.03, C('#E8EAF0'), 0.02, 0.6)
    for q in (-1, 1): box(o, T(x + q * 0.45, h / 2 + 0.3, -12.75), 0.03, h / 2 + 0.3, 0.03, C('#E8EAF0'), 0.02, 0.6)
def lowboard(o, t, bend=0.0):
    x, h = LOWB
    box(o, T(x, h / 2, -11.6), 0.35, h / 2, 0.5, C('#E8EAF0'), 0.05, 0.4)
    box(o, T(x, h - 0.08 * bend, -10.0) @ RX(0.06 * bend), 0.36, 0.06, 1.55, C('#FF8A1A'), 0.03, 0.4)
def guard_chair(o):
    x, z = GUARD
    for qx in (-0.4, 0.4):
        for qz in (-0.4, 0.4): box(o, T(x + qx, 1.1, z + qz) @ RZ(-qx * 0.15), 0.05, 1.1, 0.05, PAPER, 0.03, 0.4)
    box(o, T(x, 2.2, z), 0.5, 0.06, 0.5, C('#E23B3B'), 0.03, 0.4)
    cyl(o, T(x - 0.2, 3.3, z - 0.4) @ S(0.03, 1.2, 0.03), PAPER, 0.4)
    cone(o, T(x - 0.2, 4.5, z - 0.4) @ S(1.2, 0.5, 1.2), C('#FFC21A'), 0.3)
def deckchair(o, x, z, col):
    box(o, T(x, 0.35, z), 0.35, 0.05, 0.9, col, 0.04, 0.3)
    box(o, T(x, 0.75, z - 1.05) @ RX(-0.9), 0.35, 0.05, 0.5, col, 0.04, 0.3)
    for q in (-1, 1): box(o, T(x + q * 0.3, 0.17, z + 0.6), 0.03, 0.17, 0.03, PAPER, 0.02, 0.5); box(o, T(x + q * 0.3, 0.17, z - 0.6), 0.03, 0.17, 0.03, PAPER, 0.02, 0.5)
def bunting(o, t):
    cols = (RED, YEL, BLUE, GREEN, PINKC, PURP)
    for row, z in enumerate((-1.6, -6.8)):
        for i in range(16):
            u = i / 15; x = -PX - 0.5 + (2 * PX + 1) * u; y = 5.5 - 0.7 * math.sin(math.pi * u)
            cone(o, T(x, y - 0.25, z) @ RX(math.pi) @ RZ(0.08 * math.sin(t * 3 + i)) @ S(0.2, 0.3, 0.03), cols[(i + row) % 6], 0.3, shadow=False)
    for q in (-1, 1):
        for z in (-1.6, -6.8): cyl(o, T(q * (PX + 0.6), 2.8, z) @ S(0.05, 2.8, 0.05), PAPER, 0.4)
def lane_ropes(o, wl, t):
    for x in (-1.45, 1.45):
        for k in range(24):
            z = PZ0 + 0.25 + k * 0.48
            sph(o, T(x, wl + 0.05 + 0.02 * math.sin(t * 3 + k), z) @ S(0.11, 0.08, 0.11), (RED, PAPER)[k % 2], 0.5, shadow=False)
def ripples(o, wl, t, seed=4):
    r = random.Random(seed)
    for i in range(10):
        x = r.uniform(-PX + 0.6, PX - 0.6); z = r.uniform(PZ0 + 0.6, PZ1 - 0.6); u = (t * 0.5 + r.random()) % 1.0
        ring(o, T(x, wl + 0.02, z) @ RX(math.pi / 2), 0.2 + 0.7 * u, WATER2, 0.025, 20, 0.4 * (1 - u))
def plug(o, wl, t, pulled=0.0):
    """the giant bath plug on the pool floor and its gold chain up to the handle at the edge"""
    up = ease(pulled)
    pz = PLUG[1] + (PULL[1] - 0.6 - PLUG[1]) * up * 0.5
    py = BOT + 0.15 + 1.4 * up
    cyl(o, T(PLUG[0], BOT + 0.02, PLUG[1]) @ S(0.75, 0.02, 0.75), C('#1E1E22'), 0.5)
    cyl(o, T(PLUG[0], py, pz) @ S(0.62, 0.16, 0.62), RED, 0.4); sph(o, T(PLUG[0], py + 0.22, pz) @ S(0.12), GOLD, 0.9)
    hp = (PULL[0], 0.9, PULL[1]); a = (PLUG[0], py + 0.3, pz)
    for j in range(16):
        u = j / 15; p = lerp3(a, hp, u)
        sph(o, T(p[0], p[1] - 0.4 * math.sin(math.pi * u), p[2]) @ S(0.05), GOLD, 0.9, 0.2)
def pool(o, t, wl=None, sun=True, fence=True, town=True):
    wl = wl_at(t) if wl is None else wl
    deck_box(o, -11, -PX, -15, 10, DECK, checker=1.2); deck_box(o, PX, 11, -15, 10, DECK, checker=1.2)
    deck_box(o, -PX, PX, PZ1, 10, DECK, checker=1.2); deck_box(o, -PX, PX, -15, PZ0, DECK, checker=1.2)
    for x0, x1, z0, z1 in ((-60, -11, -60, 60), (11, 60, -60, 60), (-11, 11, -60, -15), (-11, 11, 10, 60)): deck_box(o, x0, x1, z0, z1, SNOW, -0.05)
    box(o, T(0, BOT - 0.1, PC), PX, 0.1, PH, TILE, 0.02, 0.3, checker=1.0)                                  # pool floor
    for q in (-1, 1):
        box(o, T(q * (PX - 0.03), (BOT) / 2, PC), 0.03, -BOT / 2, PH, TILE, 0.01, 0.3, checker=1.0)
        box(o, T(0, BOT / 2, PC + q * (PH - 0.03)), PX, -BOT / 2, 0.03, TILE, 0.01, 0.3, checker=1.0)
        box(o, T(q * (PX + 0.15), 0.04, PC), 0.18, 0.05, PH + 0.3, PAPER, 0.04, 0.4)                            # white coping
        box(o, T(0, 0.04, PC + q * (PH + 0.15)), PX + 0.3, 0.05, 0.18, PAPER, 0.04, 0.4)
    for x in (-2.9, 0.0, 2.9): box(o, T(x, BOT + 0.012, PC), 0.1, 0.005, PH - 0.8, C('#2A5FB0'), 0.005, 0.2, shadow=False)   # lane lines on the floor
    if wl > BOT + 0.05:
        box(o, T(0, (wl + BOT) / 2, PC), PX - 0.05, (wl - BOT) / 2, PH - 0.05, WATER, 0.02, 0.85, 0.12)
        box(o, T(0, wl + 0.002, PC), PX - 0.06, 0.002, PH - 0.06, WATER2, 0.002, 0.9, 0.08, checker=0.9, shadow=False)
        lane_ropes(o, wl, t); ripples(o, wl, t)
    plug(o, wl, t, k_(t, L18 + .1, W_GONE) if t < REFILL0 else 0.0)
    tower(o); lowboard(o, t); guard_chair(o); bunting(o, t)
    for i, x in enumerate((2.6, 4.6)): deckchair(o, 5.6 + 0.0 * i, 3.0 + 2.6 * i, (C('#35B862'), C('#FF6FA8'))[i])
    for i, z in enumerate((-2.0, 0.6)): deckchair(o, -5.6, z + 2.5, (C('#3B7BE2'), C('#FFC21A'))[i])
    if fence:
        for q in (-1, 1):
            for k in range(26):
                z = -14.6 + k * 0.96
                if q < 0 and abs(z - GATE[1]) < 1.0: continue
                box(o, T(q * 10.6, 0.55, z), 0.06, 0.55, 0.07, PAPER, 0.03, 0.3)
            box(o, T(q * 10.6, 0.8, -2.3), 0.04, 0.05, 12.3, PAPER, 0.03, 0.3)
        for k in range(23): box(o, T(-10.6 + k * 0.96, 0.55, -14.7), 0.07, 0.55, 0.06, PAPER, 0.03, 0.3)
        box(o, T(0, 0.8, -14.7), 10.6, 0.05, 0.04, PAPER, 0.03, 0.3)
    if town:
        for i, x in enumerate((-14, -7.5, -1, 5.5, 12)):
            wc, rc = HOUSE_COLS[i % 6]; house(o, x, -20.5, C(wc), C(rc), w=4.2, h=3.4, d=3.2)
            for q in (-1, 1): box(o, T(x + q * 1.15, 3.4 + 0.78, -20.5) @ RZ(-q * 0.6), 1.2, 0.07, 1.7, SNOW, 0.06, 0.2)
        for i, z in enumerate((-9, -1, 7)):
            for q in (-1, 1):
                wc, rc = HOUSE_COLS[(i * 2 + (q > 0)) % 6]; house(o, q * 16, z, C(wc), C(rc), ry=-q * math.pi / 2, w=4.0, h=3.2, d=3.2)
        for x, z in ((-12.5, -16.5), (-4, -17), (3, -16.8), (9, -17), (13, -12), (-13, -3), (13, 4)): pine_tree(o, x, z, 1.1)
    if sun: the_sun(o, t)
    for p in ((-16, 14, -45), (9, 16, -48), (20, 12, -40)): cloud(o, p, 2.2)
SWIM = [(x, z) for x, z in grid(5, 7, 1.55, 1.6, 0.0, 0.2, 0.25, 11) if abs(x) < PX - 0.6 and PZ0 + 0.6 < z < PZ1 - 0.5]
DECKF = [(x, z) for x, z in grid(2, 6, 1.4, 1.7, -7.2, 3.6, 0.2, 12)] + [(x, z) for x, z in grid(2, 6, 1.4, 1.7, 7.2, 3.6, 0.2, 13)]
DECKF = [(x, z) for x, z in DECKF if not (abs(x - GUARD[0]) < 1.2 and abs(z - GUARD[1]) < 1.2) and not (x < -5 and abs(z - CP[1]) < 2.4)]
def swimmers(o, t, spots=None, fn=None, face=None, seed=0, wet=False):
    wl = wl_at(t); y = max(wl - 1.2, BOT)
    for i, (x, z) in enumerate(SWIM if spots is None else spots):
        d = dict(face=([GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face), yaw=math.sin(i * 1.3) * 0.6, y=y + 0.05 * math.sin(t * 2 + i))
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t, **d)
def deckfolks(o, t, spots=None, fn=None, face=None, seed=0):
    for i, (x, z) in enumerate(DECKF if spots is None else spots):
        d = dict(face=([GRIN, HAPPY, STAR, GIRL][i % 4] if face is None else face), yaw=(math.pi / 2 if x < 0 else -math.pi / 2) * 0.6)
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t, **d)
def pile_n(t):
    """how many houses Carl owns (the tower on the left deck)"""
    if t < W_TW2: return 0
    if t < L10: return int(1 + 5 * k_(t, W_TW2, L10 - .2))
    if t < W_BY: return int(6 + 3 * k_(t, L10, W_BY))
    if t < W_DANS: return 11
    if t < W_EVERY15: return 12
    if t < W_SO21: return 16
    return 0
def house_pile(o, t, n=None, truck_on=None):
    n = pile_n(t) if n is None else n
    for i in range(n):
        lv = i // 2; q = (i % 2) * 2 - 1
        chouse(o, T(CP[0] + 0.45 * q * (lv % 2 == 0), lv * 1.45, CP[1] + 0.45 * q * (lv % 2 == 1)) @ RY(0.3 * q + lv * 0.4) @ S(0.62), i)
    tr = (W_BY < t < W_SO21) if truck_on is None else truck_on
    if tr: truck(o, T(CP[0], (n + 1) // 2 * 1.45, CP[1]) @ RY(0.6) @ S(0.7))
    return (CP[0], (n + 1) // 2 * 1.45 + (1.3 if tr else 0.0), CP[1])
def ncu(o, t, a, b, env, post=None, face0=HAM, d0=2.3, d1=1.9, flat=False, arms=0.4, wet=False):
    noodle(o, T(0, 1.8, 0), {'face': (HAMSHOUT if talking(t, a, b) else (HAMFLAT if flat else face0)), 'arms': arms}, t=t)
    if wet: drips(o, (0, 2.35, 0.0), t, 0.5, 6)
    return o, cam((0.1, 2.3, d0), (0, 2.12, 0), (0.05, 2.25, d1), (0, 2.12, 0), k_(t, a - .1, b), fov=44, t=t), env, post or {}
def bball(o, p, col=None, s=0.24, spin=0.0, fire=0.0, t=0.0):
    R = T(*p) @ RX(spin) @ S(s)
    sph(o, R, ORANGE if col is None else col, 0.6)
    for a in (0.0, 1.57): cyl(o, R @ RY(a) @ RZ(1.57) @ S(1.01, 0.02, 1.01), INK, 0.3)
    if fire > 0:
        for i in range(7):
            u = ((t * 3 + i / 7) % 1.0)
            sph(o, T(p[0] + 0.15 * math.sin(i * 2.1), p[1] + s * 0.6 + 0.8 * u * fire, p[2] + 0.1 * math.cos(i * 1.7)) @ S(s * 0.55 * (1 - u) * fire + 0.01), FIRE if i % 2 else FIRE2, 0.2, 2.2, shadow=False)
def drib(t, per=0.45, y0=0.24): return y0 + 0.8 * (1 - abs(1 - 2 * ((t / per) % 1))) ** 0.8
def dan(o, x, z, t, face=GRIN, per=0.45, fire=0.0, y=0.0, pose=None, yaw=0.0, ball=True):
    Hd, M, P = body(o, 'dan', x, z, t, face, {**dict(aR=-0.6 - 0.5 * abs(math.sin(t * math.pi / per)), eR=0.4, sR=0.15), **(pose or {})}, y=y, yaw=yaw)
    if ball: bball(o, pt(M, (0.55, drib(t, per), 0.35)), ORANGE, 0.26, t * 6, fire, t)
    return Hd
def potato(o, M, t, sing=0.0):
    R = M @ RZ(0.14 * math.sin(t * 5) * sing)
    sph(o, R @ T(0, 1.35, 0) @ S(0.95, 1.2, 0.82), POT, 0.25)
    box(o, R @ T(0, 1.55, 0.66) @ S(1, 1 + 0.12 * sing * math.sin(t * 16), 1), 0.48, 0.42, 0.14, POT, 0.12, 0.25, face=GRIN)
    for q in (-1, 1):
        box(o, R @ T(q * 0.95, 1.45, 0) @ RZ(q * (2.2 + 0.5 * math.sin(t * 10 + q))) @ T(0, -0.3, 0), 0.1, 0.32, 0.1, POT, 0.08, 0.3)
    H = R @ T(0, 2.75, 0); box(o, H, 0.48, 0.4, 0.34, RED, 0.05, 0.5)
    for i in range(9): box(o, H @ T(-0.38 + 0.095 * i, 0.55 + 0.06 * (i % 3), -0.1 + 0.08 * (i % 2)) @ RZ(-0.3 + 0.075 * i) @ S(1.4), 0.05, 0.26, 0.05, YEL, 0.03, 0.5, 0.15)
def float_ring(o, M, col=None):
    tor(o, M @ S(1.2, 0.5, 1.2), col or PINKC, 0.6)
def bunny(o, M, t, face=HAM, arm=0.0):
    W_ = C('#FFFFFF'); sph(o, M @ T(0, 0.3, 0) @ S(0.24, 0.28, 0.22), W_, 0.35); box(o, M @ T(0, 0.68, 0.02), 0.2, 0.18, 0.18, W_, 0.12, 0.35, face=face)
    for q in (-1, 1): sph(o, M @ T(q * 0.12, 0.05, 0.12) @ S(0.08, 0.05, 0.11), W_, 0.3); sph(o, M @ T(q * 0.17, 0.33 + 0.25 * arm, 0.17 + 0.12 * arm) @ S(0.06), W_, 0.3)
    box(o, M @ T(-0.09, 0.98, 0) @ RZ(0.35), 0.05, 0.15, 0.035, W_, 0.04, 0.3)
    E = M @ T(0.09, 0.84, 0) @ RZ(-0.1 + 0.15 * math.sin(t * 9)) @ T(0, 0.5, 0); box(o, E, 0.07, 0.5, 0.04, W_, 0.05, 0.3); box(o, E @ T(0, 0, .035), .04, .42, .01, C('#FF9FB0'), .01, .3, shadow=False)
def speedlines(o, p, t, n=10, L=1.6, vert=False):
    for i in range(n):
        off = (p[0] + 0.7 * math.sin(i * 2.4), p[1] + 0.35 * (i % 5) - 0.7, p[2] + 0.3 * math.cos(i * 1.3))
        box(o, T(*off), 0.012, L * 0.4 if vert else 0.012, 0.012 if vert else L * 0.4, PAPER, 0.01, 0.2, 1.5, shadow=False)
def guard(o, t, face=NEUTRAL, pose=None):
    Hd, M, P = body(o, 'guard', GUARD[0], GUARD[1], t, face, pose, yaw=0.7, y=2.26)
    sph(o, T(*pt(M, (0.0, 1.78, 0.3))) @ S(0.07), C('#C9CDD6'), 0.9)      # whistle
    return Hd, M

# ================= shots
KA = (-1.7, -0.3); GA = (-0.4, 1.55)                           # the splashing kid in the water, the girl on the edge
def s01(t):   # FRAME 1: Milo's big face on the near deck, the pool full of swimmers; 0.3 s: a kid splashes the girl, his house flies to her
    o = []; hit = t > FIRST_HIT; pool(o, t)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -1.2], fn=lambda i, x, z: dict(face=VSHOCK) if hit and i % 3 == 0 else None, seed=10)
    wl = wl_at(t)
    Hk, Mk, _ = body(o, 'splash', KA[0], KA[1], t, GRIN if not hit else VSHOCK, dict(aR=-1.6 + 1.2 * k_(t, 0.05, FIRST_HIT), eR=0.2, sR=0.3, aL=-0.4), yaw=0.6, y=wl - 1.15)
    Hg, Mg, _ = body(o, 'girl2', GA[0], GA[1], t, GIRL if not hit else STAR, dict(aL=-1.5, eL=1.4, aR=-1.5, eR=1.4, lean=0.1) if hit else dict(aL=-0.3, aR=-0.3), yaw=-0.5)
    splashfx(o, (KA[0] + 0.5, wl, KA[1] + 0.6), t, FIRST_HIT - .08, 1.0, 0.7, 20, 2)
    p, v = flyto(pt(Mk, (0.2, 1.3, 0.3)), pt(Mg, (0, 1.5, 0.5)), t, FIRST_HIT + .1, 0.6, 1.2)
    if v > 0: mhouse(o, T(*p) @ RY(5 * v) @ S(0.2 + 0.08 * v))
    if hit: drips(o, pt(Hg, (0, -0.1, 0)), t, 0.5, 6)
    milo(o, *MILO, t, VSHOCK if hit else SMUG, dict(aR=-1.5, eR=0.4, sR=0.2) if hit else dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), nood=VSHOCK if hit else HAMFLAT, narms=1.0 if hit else 0.3)
    dingfx(o, pt(Hg, (0, 0.3, 0.3)), t, FIRST_HIT + .6, 0.9, GOLD)
    return o, cam((0.3, 3.1, 8.4), (-0.3, 2.6, 0.0), (0.3, 3.1, 8.1), (-0.3, 2.6, 0.0), k_(t, -0.2, 1.8), fov=48, t=t, shake=0.05 * pulse(t, FIRST_HIT, .35)), DAY, {'flash': .12 * pulse(t, FIRST_HIT, .12)}
def s02(t):   # ...they get your house.: close, the girl hugs his little house, STAR; the kid in the water CRY
    o = []; pool(o, t); wl = wl_at(t)
    Hg, Mg, _ = body(o, 'girl2', 0.4, 1.7, t, STAR, dict(aL=-1.5, eL=1.4, aR=-1.5, eR=1.4), yaw=-0.2)
    mhouse(o, Mg @ T(0, 1.45, 0.45) @ S(0.28)); drips(o, pt(Hg, (0, -0.1, 0)), t, 0.5, 6)
    body(o, 'splash', -0.9, 0.0, t, CRY, dict(aL=-0.3, aR=-0.3), yaw=0.4, y=wl - 1.15)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -2.5], seed=20)
    return o, cam((0.2, 2.3, 6.0), (-0.1, 1.5, 0.5), (0.2, 2.3, 5.5), (-0.1, 1.55, 0.5), k_(t, W_THEY - .1, L2), fov=52, t=t), DAY, {}
def s03(t):   # And today is the big New Year swim: wide: the whole pool in the snow, swimmers, bunting, the town behind
    o = []; pool(o, t); swimmers(o, t, seed=30); deckfolks(o, t, seed=35)
    return o, cam((0.5, 7.0, 12.5), (0, 0.5, -4.5), (0.4, 6.6, 11.6), (0, 0.5, -4.5), k_(t, L2 - .1, W_NEW), fov=62, t=t), DAY, {}
def s04(t):   # ...New Year swim at the town pool.: low over the water, the bunting, confetti, swimmers cheer
    o = []; pool(o, t)
    swimmers(o, t, fn=lambda i, x, z: dict(arms=1.0, face=STAR if i % 2 else GRIN), seed=40)
    confetti(o, (0, 6.5, -4.0), t - W_NEW, n=60, seed=4, spread=5)
    return o, cam((0.3, 1.6, 4.0), (0, 3.2, -6.0), (0.3, 1.7, 3.2), (0, 3.4, -6.0), k_(t, W_NEW - .1, L3), fov=58, t=t), DAY, {}
def s05(t):   # So everybody swims super,: two swimmers glide past each other in slow motion, careful SIDEEYE
    o = []; pool(o, t); wl = wl_at(t)
    u = k_(t, L3 - .2, W_SUPER + 1.0)
    body(o, 'kid1', -0.9 + 0.6 * u, -0.5, t, SIDEEYE, dict(aL=-1.4, aR=-1.4, sL=0.6, sR=0.6), yaw=1.2, y=wl - 1.15)
    body(o, 'kid2', 0.9 - 0.6 * u, -1.1, t, SIDEEYE, dict(aL=-1.4, aR=-1.4, sL=0.6, sR=0.6), yaw=-1.2, y=wl - 1.15)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -3], fn=lambda i, x, z: dict(face=SIDEEYE), seed=50)
    return o, cam((0.2, 1.9, 5.2), (0, 1.0, -0.8), (0.2, 1.9, 4.8), (0, 1.0, -0.8), k_(t, L3 - .1, W_SUPER), fov=54, t=t), DAY, {}
def s06(t):   # ...super slow.: the lifeguard on his chair with a tiny slow paddle wave, swimmers frozen-slow from above
    o = []; pool(o, t)
    guard(o, t, SIDEEYE, dict(aR=-2.0 - 0.2 * math.sin(t * 1.2), eR=1.0))
    swimmers(o, t, [(x, z) for x, z in SWIM if x < 1.5], fn=lambda i, x, z: dict(face=SIDEEYE, arms=0.3), seed=60)
    return o, cam((-1.2, 4.8, 3.2), (-4.2, 2.0, -3.4), (-1.5, 4.7, 2.6), (-4.4, 2.3, -3.4), k_(t, W_SUPER - .1, L4), fov=54, t=t), DAY, {}
def s07(t):   # But me? I'm a player.: low angle, Milo on the deck, arms crossed, SMUG
    o = []; pool(o, t)
    Hd, M, P = milo(o, *MILO, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35, lean=-0.06), nood=HAM)
    rayburst(o, pt(Hd, (0.2, 0.35, 0.35)), t, X('player'), C('#FFFFFF'), 0.6, 0.4)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -1], seed=70)
    return o, cam((MILO[0] + 0.5, 1.0, MILO[1] + 5.4), (MILO[0], 2.9, MILO[1]), (MILO[0] + 0.45, 1.05, MILO[1] + 5.0), (MILO[0], 3.0, MILO[1]), k_(t, L4 - .1, W_PLAYERS), fov=58, t=t), DAY, {}
def s08(t):   # Players don't swim. Players chill.: Milo drops into the green deckchair, hands behind his head, shades down
    o = []; pool(o, t)
    lk = k_(t, W_PLAYERS, W_CHILL)
    M = T(5.6, 0.45 * lk, 3.2 - 0.3 * lk) @ RX(-0.55 * lk) @ RY(0.0)
    Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': SMUG, 'aL': -2.9 * lk, 'eL': 2.3 * lk, 'sL': 0.4, 'aR': -2.9 * lk, 'eR': 2.3 * lk, 'sR': 0.4, 'lL': -1.2 * lk, 'lR': -1.0 * lk, 'kL': 0.2, 'kR': 0.3}, t)
    noodle(o, T(6.4, 0.42, 3.9) @ RY(-0.4) @ S(0.62), {'face': SIDEEYE if False else HAM, 'arms': 0.3}, t=t)
    rayburst(o, pt(Hd, (0.15, 0.1, 0.3)), t, W_CHILL, C('#FFFFFF'), 0.6, 0.4)
    return o, cam((4.2, 2.3, 7.8), (5.6, 1.4, 2.8), (4.4, 2.2, 7.2), (5.6, 1.4, 2.8), k_(t, W_PLAYERS - .1, N1), fov=52, t=t), DAY, {}
def s09(t):   # Noodle: "Bro."
    o = []; pool(o, t); return ncu(o, t, N1, N1 + .4, DAY, flat=True)
def s10(t):   # You can't swim.: Noodle on the deckchair arm, deadpan; Milo peeks at the water, sweats, pulls on a floatie
    o = []; pool(o, t)
    M = T(5.6, 0.45, 2.9) @ RX(-0.55)
    Hd = person(o, 'milo', 'milo', M, {**idle(t), 'face': SCARED if t > X('swim', W_YOU5) - .2 else SIDEEYE, 'aL': -2.9, 'eL': 2.3, 'sL': 0.4, 'aR': -1.0, 'eR': 0.6, 'sR': 0.3, 'lL': -1.2, 'lR': -1.0, 'yaw': -0.5}, t)
    noodle(o, T(6.4, 0.42, 3.9) @ RY(-0.4) @ S(0.72), {'face': HAMSHOUT if talking(t, W_YOU5, L6 - .3) else HAMFLAT, 'arms': 0.3}, t=t)
    for i in range(3): sph(o, T(*pt(Hd, (0.3 + 0.05 * i, 0.15 - 0.2 * ((t * 1.5 + i * 0.3) % 1), 0.3))) @ S(0.04, 0.06, 0.04), WATER2, 0.9, 0.3, shadow=False)
    return o, cam((4.5, 2.0, 6.0), (5.9, 1.3, 3.2), (4.6, 1.9, 5.5), (5.9, 1.3, 3.2), k_(t, W_YOU5 - .1, L6), fov=50, t=t), DAY, {}
def gate_open(t): return back(k_(t, W_GATE, W_GATE + .4))
def gate(o, t):
    a = 1.9 * gate_open(t)
    M = T(GATE[0], 0, GATE[1] - 0.9) @ RY(a)
    for k in range(3): box(o, M @ T(0.0, 0.55, 0.3 + 0.6 * k), 0.06, 0.6, 0.07, PAPER, 0.03, 0.3)
    box(o, M @ T(0.0, 0.8, 0.9), 0.04, 0.05, 0.9, PAPER, 0.03, 0.3)
def carl_walk_x(t): return GATE[0] + 0.6 + 3.2 * k_(t, W_CANNON - .3, L8 - .3)
def s11(t):   # Then the gate banged open. Cannonball...: the gate bangs open, the deck folks turn
    o = []; pool(o, t); gate(o, t)
    deckfolks(o, t, [(x, z) for x, z in DECKF if x < 0 and z > -3], fn=lambda i, x, z: dict(yaw=-1.2, face=VSHOCK if t > W_GATE + .2 else HAPPY), seed=110)
    if t > W_GATE + .25: carl(o, GATE[0] + 0.3, GATE[1], t, SIDEEYE, yaw=math.pi / 2)
    return o, cam((-4.0, 2.6, 6.8), (-9.5, 1.7, 2.3), (-4.4, 2.6, 6.4), (-9.5, 1.8, 2.3), k_(t, L6 - .1, W_CANNON), fov=54, t=t, shake=0.05 * pulse(t, W_GATE + .15, .3)), DAY, {'flash': .1 * pulse(t, W_GATE + .15, .12)}
def s12(t):   # ...Carl.: low angle, Carl struts in: swim cap, goggles, floaties
    o = []; pool(o, t); gate(o, t); x = carl_walk_x(t)
    carl(o, x, GATE[1], t, DETER, walk(t, 6.5, 0.4), yaw=math.pi / 2)
    return o, cam((x + 4.2, 0.9, GATE[1] + 2.4), (x, 3.0, GATE[1]), (x + 3.9, 0.95, GATE[1] + 2.2), (x, 3.2, GATE[1]), k_(t, W_CANNON - .1, L7), fov=60, t=t), DAY, {}
def s13(t):   # Biggest kid in town.: Carl towers over two normal kids next to him, they look up, VSHOCK
    o = []; pool(o, t); x = carl_walk_x(t)
    carl(o, x, GATE[1], t, GRIN, dict(aL=-0.2, aR=-0.2), yaw=0.6)
    body(o, 'kid1', x + 1.3, GATE[1] + 0.9, t, VSHOCK, dict(nod=-0.5), yaw=-0.9); body(o, 'kid3', x - 0.2, GATE[1] + 1.5, t, VSHOCK, dict(nod=-0.5), yaw=-0.2)
    y = 1.6 + 1.6 * ease(k_(t, L7, W_TINY))
    return o, cam((x + 1.6, y, GATE[1] + 6.0), (x + 0.3, y + 0.4, GATE[1]), (x + 1.5, y + 0.2, GATE[1] + 5.6), (x + 0.3, y + 0.5, GATE[1]), 0.5, fov=54, t=t), DAY, {}
def s14(t):   # Tiny floaties.: close on his arms: he flexes, the tiny floaties squeak
    o = []; pool(o, t); x = carl_walk_x(t)
    fl = k_(t, W_TINY, W_TINY + .3)
    Hd, M, P = carl(o, x, GATE[1], t, GRIN, dict(aL=-1.6 * fl, eL=1.9 * fl, sL=0.9 * fl, aR=-1.6 * fl, eR=1.9 * fl, sR=0.9 * fl), yaw=0.6)
    return o, cam((x + 2.2, 3.0, GATE[1] + 3.6), (x, 2.8, GATE[1]), (x + 2.0, 3.0, GATE[1] + 3.3), (x, 2.8, GATE[1]), k_(t, W_TINY - .1, L8), fov=50, t=t), DAY, {}
JUMP0 = (-PX - 0.4, 0.0, -2.5); CB1 = (-1.5, -2.6)               # his first cannonball lands in the middle
def jump_pos(t, t0, t1, p0, p1, h=3.0):
    u = k_(t, t0, t1); return arc_p(p0, p1, u, h), u
def s15(t):   # He jumped.: Carl leaps off the edge and curls into a ball in the air
    o = []; pool(o, t); swimmers(o, t, [(x, z) for x, z in SWIM if z < 0], fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.3), seed=150)
    p, u = jump_pos(t, L8 - .1, W_GIANT + .25, JUMP0, (CB1[0], -0.4, CB1[1]), 3.2)
    carl(o, 0, 0, t, YELL, M=T(p[0], p[1], p[2]) @ RY(1.4) @ RX(-0.6 * u), ball=k_(t, L8, W_JUMP13 if False else W_GIANT))
    return o, cam((2.6, 2.4, 6.6), (-2.2, 2.6, -2.5), (2.4, 2.5, 6.2), (-2.0, 2.8, -2.5), k_(t, L8 - .1, W_GIANT), fov=58, t=t), DAY, {}
def s16(t):   # Giant cannonball!: SPLASH: a tower of water in the middle of the pool
    o = []; pool(o, t); wl = wl_at(t)
    swimmers(o, t, [(x, z) for x, z in SWIM if abs(x - CB1[0]) > 1.2 or abs(z - CB1[1]) > 1.2], fn=lambda i, x, z: dict(face=VSHOCK, arms=0.7), seed=160)
    g = W_GIANT + .2; h = 6.0 * math.sin(math.pi * k_(t, g, g + 1.2))
    if t < g: carl(o, 0, 0, t, YELL, M=T(CB1[0], 0.6 + 2.0 * (1 - k_(t, W_GIANT - .2, g)), CB1[1]) @ RY(1.4), ball=1.0)
    column(o, CB1[0], CB1[1], wl, h, t, 1.2); splashfx(o, (CB1[0], wl, CB1[1]), t, g, 2.2, 1.0, 30, 5)
    return o, cam((1.2, 2.0, 7.5), (-1.0, 3.2, -2.6), (1.2, 2.0, 7.0), (-1.0, 3.8, -2.6), k_(t, W_GIANT - .1, L9), fov=62, t=t, shake=0.08 * pulse(t, g, .5)), DAY, {'flash': .15 * pulse(t, g, .15)}
def s17(t):   # Splash! Twenty people got wet.: wide: water rains down on everybody, soaked, SHOCK faces
    o = []; pool(o, t); wl = wl_at(t)
    swimmers(o, t, fn=lambda i, x, z: dict(face=(VSHOCK, SCARED, YELL)[i % 3], arms=0.8, nod=-0.3), seed=170)
    deckfolks(o, t, [(x, z) for x, z in DECKF if abs(x) < 9 and z < 4], fn=lambda i, x, z: dict(face=VSHOCK, arms=0.6), seed=175)
    carl(o, CB1[0], CB1[1], t, GRIN, dict(aL=-2.8, aR=-2.8), y=wl - 1.7)
    rain(o, (0, 0.0, -3.5), t, L9 - .2, 2.0, 60, 6.0, 6.0)
    return o, cam((0.4, 6.0, 11.0), (0, 0.6, -3.5), (0.4, 5.7, 10.2), (0, 0.6, -3.5), k_(t, L9 - .1, W_TW2), fov=62, t=t), DAY, {}
def s18(t):   # Twenty houses flew to Carl.: little houses pop out of the pool and fly in arcs to Carl's pile on the left deck
    o = []; pool(o, t); wl = wl_at(t)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -1], fn=lambda i, x, z: dict(face=CRY), seed=180)
    top = house_pile(o, t)
    r = random.Random(5)
    for i in range(14):
        s = SWIM[(i * 3) % len(SWIM)]; p, v = flyto((s[0], wl + 1.0, s[1]), (CP[0], top[1] + 0.5, CP[1]), t, W_TW2 + 0.06 * i, 0.7, 2.0 + r.random())
        if 0 < v < 1: chouse(o, T(*p) @ RY(6 * v) @ S(0.28 + 0.2 * v), i)
    carl(o, CP[0] + 1.6, CP[1] + 1.6, t, STAR, dict(aL=-2.8, aR=-2.8), yaw=0.5)
    return o, cam((2.0, 4.2, 6.5), (-4.2, 2.4, -5.0), (1.6, 4.2, 6.0), (-4.5, 2.8, -5.0), k_(t, W_TW2 - .1, L10), fov=60, t=t), DAY, {}
def s19(t):   # Again and again.: Carl cannonballs again and again, splash after splash (quick overhead)
    o = []; pool(o, t, town=False); wl = wl_at(t)
    swimmers(o, t, fn=lambda i, x, z: dict(face=VSHOCK), seed=190)
    for j, (x, z, t0) in enumerate(((-2.0, -6.5, L10 - .05), (1.8, -3.0, L10 + .3))):
        splashfx(o, (x, wl, z), t, t0, 2.0, 0.9, 24, 7 + j); column(o, x, z, wl, 3.5 * math.sin(math.pi * k_(t, t0, t0 + .7)), t, 1.0)
    return o, cam((0.0, 14.0, 4.0), (0, 0.0, -4.5), (0.0, 13.4, 3.6), (0, 0.0, -4.5), k_(t, L10 - .1, W_LIFE), fov=58, t=t, shake=0.05 * pulse(t, L10 + .3, .3)), DAY, {}
def s20(t):   # The lifeguard's house.: the lifeguard gets soaked on his chair, his house pops out and flies off
    o = []; pool(o, t); wl = wl_at(t)
    g = W_LIFE - .05
    Hd, M = guard(o, t, VSHOCK if t > g else NEUTRAL, dict(aL=-0.6, aR=-0.6))
    splashfx(o, (GUARD[0] + 0.4, 2.6, GUARD[1] + 0.3), t, g, 1.2, 0.7, 20, 9)
    if t > g: drips(o, pt(Hd, (0, -0.1, 0)), t, 0.6, 8)
    p, v = flyto(pt(M, (0.2, 1.3, 0.3)), (CP[0], 4.0, CP[1]), t, g + .15, 0.6, 1.4)
    if 0 < v < 1: chouse(o, T(*p) @ RY(5 * v) @ S(0.3), 2)
    return o, cam((-2.2, 2.9, 0.6), (-5.6, 3.3, -3.4), (-2.5, 2.9, 0.2), (-5.9, 3.4, -3.6), k_(t, W_LIFE - .1, W_ICE), fov=52, t=t, shake=0.04 * pulse(t, g, .3)), DAY, {}
def s21(t):   # The ice cream truck.: beyond the fence the ice cream truck lifts off the street and flies over to Carl
    o = []; pool(o, t)
    u = k_(t, W_ICE - .1, W_BY)
    p = arc_p((0.6, 1.6, -17.0), (CP[0], 6.5, CP[1]), u, 3.0)
    truck(o, T(*p) @ RY(2.5 * u) @ RZ(0.3 * math.sin(u * 8)))
    mini(o, 1.9, -17.4, 3, t, yaw=0.0, face=VSHOCK, arms=0.9)
    return o, cam((0.8, 2.4, -8.5), (p[0], p[1] + 0.6, p[2]), (0.4, 2.8, -9.0), (p[0], p[1] + 0.6, p[2]), u, fov=56, t=t), DAY, {}
def s22(t):   # By lunch, he owned half the town.: low angle: Carl sits on top of a tall tower of houses, the truck on top, SMUG
    o = []; pool(o, t)
    top = house_pile(o, t)
    carl(o, CP[0], CP[1], t, GRIN, dict(aL=-2.6, eL=2.0, aR=-2.6, eR=2.0, sL=0.4, sR=0.4, lean=-0.1), y=top[1] - 0.1, yaw=0.5)
    deckfolks(o, t, [(x, z) for x, z in DECKF if x < 0], fn=lambda i, x, z: dict(face=CRY, nod=-0.4), seed=220)
    return o, cam((-3.2, 1.0, -4.6), (CP[0], 5.5, CP[1]), (-3.4, 1.0, -5.0), (CP[0], 6.2, CP[1]), k_(t, W_BY - .1, L11), fov=62, t=t), DAY, {}
def climb_y(t): return 0.2 + 5.6 * k_(t, L11 - .1, L13 + .3)
def s23(t):   # Then Carl climbed the highest board.: Carl climbs the ladder of the diving tower, low angle from behind
    o = []; pool(o, t)
    y = climb_y(t); cl_ = math.sin(t * 8)
    carl(o, HIGHB[0], -13.1, t, DETER, dict(aL=-2.9 + 0.3 * cl_, aR=-2.9 - 0.3 * cl_, lL=-0.6 * cl_, lR=0.6 * cl_), y=y, yaw=0.0)
    return o, cam((HIGHB[0] + 2.6, 0.6, -8.6), (HIGHB[0], 4.6, -12.6), (HIGHB[0] + 2.4, 0.7, -9.0), (HIGHB[0], 5.6, -12.6), k_(t, L11 - .1, L12), fov=60, t=t), DAY, {}
DANZ = -9.2
def s24(t):   # Dan tried to stop him,: Dan runs onto the low board dribbling, points up at Carl
    o = []; pool(o, t)
    z = -11.2 + 1.8 * k_(t, L12 - .2, W_DRIB)
    dan(o, LOWB[0], z, t, DETER, 0.3, pose=dict(walk(t, 12, 0.6), aL=-2.6), y=LOWB[1] + 0.06, yaw=0.0)
    carl(o, HIGHB[0], -13.1, t, DETER, dict(aL=-2.9, aR=-2.9), y=climb_y(t))
    return o, cam((-0.4, 2.8, -3.0), (0.0, 3.2, -11.0), (-0.5, 2.8, -3.5), (0.0, 3.5, -11.0), k_(t, L12 - .1, W_DRIB), fov=60, t=t), DAY, {}
def s25(t):   # ...dribbling on the diving board.: close, Dan dribbles super fast on the board, speed lines
    o = []; pool(o, t)
    dan(o, LOWB[0], DANZ, t, STAR, 0.22, y=LOWB[1] + 0.06, yaw=-0.3)
    speedlines(o, (LOWB[0] + 0.6, LOWB[1] + 1.2, DANZ + 0.3), t, 10, 1.0, vert=True)
    return o, cam((LOWB[0] + 1.3, LOWB[1] + 2.0, DANZ + 3.6), (LOWB[0], LOWB[1] + 1.9, DANZ), (LOWB[0] + 1.2, LOWB[1] + 2.0, DANZ + 3.2), (LOWB[0], LOWB[1] + 1.9, DANZ), k_(t, W_DRIB - .1, HU), fov=54, t=t, shake=0.02), DAY, {}
def huss_shake(t): return 0.05 + 0.04 * abs(math.sin(t * math.pi / 0.45))
def s26(t):   # HUSS 1: low angle, Dan dribbles so hard the ball catches fire, the board bounces
    o = []; pool(o, t)
    bn = 0.08 * abs(math.sin(t * math.pi / 0.45))
    dan(o, LOWB[0], DANZ, t, STAR, 0.45, fire=1.0, y=LOWB[1] + 0.06 - bn)
    return o, cam((LOWB[0] + 0.8, LOWB[1] + 0.3, DANZ + 4.2), (LOWB[0], LOWB[1] + 1.8, DANZ), (LOWB[0] + 0.7, LOWB[1] + 0.35, DANZ + 3.8), (LOWB[0], LOWB[1] + 1.8, DANZ), k_(t, HU - .1, HU2), fov=60, t=t, shake=huss_shake(t)), DAY, {}
def s27(t):   # HUSS 2: overhead, the swimmers bounce to the beat around the burning ball
    o = []; pool(o, t, town=False)
    swimmers(o, t, fn=lambda i, x, z: dict(face=GRIN, arms=1.0 * (i % 2), jump=0.3 * abs(math.sin(t * 7 + i))), seed=270)
    dan(o, LOWB[0], DANZ, t, STAR, 0.45, fire=1.0, y=LOWB[1] + 0.06)
    return o, cam((0.0, 12.0, 2.0), (0, 0.0, -5.5), (0.0, 11.4, 1.6), (0, 0.0, -5.5), k_(t, HU2 - .1, HU3), fov=60, t=t, shake=huss_shake(t)), DAY, {}
def s28(t):   # HUSS 3: Dan dribbles so hard the board bends; Carl high on the ladder looks down
    o = []; pool(o, t)
    dan(o, LOWB[0], DANZ, t, STAR, 0.45, fire=1.0, y=LOWB[1] + 0.06 - 0.08 * abs(math.sin(t * math.pi / 0.45)))
    carl(o, HIGHB[0], -13.1, t, SIDEEYE, dict(aL=-2.9, aR=-2.9, yaw=-0.8), y=climb_y(t))
    return o, cam((1.6, 2.4, -3.6), (0.0, 3.8, -11.0), (1.5, 2.5, -4.0), (0.0, 4.2, -11.0), k_(t, HU3 - .1, L13), fov=62, t=t, shake=huss_shake(t) * 0.7), DAY, {}
BALLHIT = W_SPL13
def s29(t):   # The ball fell in.: the burning ball slips off the board and drops toward the water by the tower ladder
    o = []; pool(o, t); wl = wl_at(t)
    body(o, 'dan', LOWB[0], DANZ, t, VSHOCK, dict(aR=-1.6, eR=0.2, aL=-1.6), y=LOWB[1] + 0.06)
    u = k_(t, L13, BALLHIT)
    bball(o, arc_p((LOWB[0] + 0.6, LOWB[1] + 0.6, DANZ + 0.3), (1.1, wl, -9.9), u, 1.0), ORANGE, 0.26, t * 8, 1.0 - u, t)
    carl(o, HIGHB[0], -13.1, t, SIDEEYE, dict(aL=-2.9, aR=-2.9, yaw=-0.8), y=climb_y(t))
    return o, cam((0.3, 2.2, -3.8), (0.0, 1.8, -10.2), (0.3, 2.2, -4.2), (0.2, 1.2, -10.2), k_(t, L13 - .1, W_SPL13), fov=60, t=t), DAY, {}
def s30(t):   # Splash.: the ball's splash soaks Carl on the ladder, rule ring
    o = []; pool(o, t); wl = wl_at(t)
    Hd, M, P = carl(o, HIGHB[0], -13.1, t, VSHOCK if t > BALLHIT + .1 else SIDEEYE, dict(aL=-2.9, aR=-2.9, yaw=-0.6), y=climb_y(t))
    splashfx(o, (1.1, wl, -9.9), t, BALLHIT - .05, 2.4, 0.9, 26, 11, 1.6)
    column(o, 1.2, -10.4, wl, 5.0 * math.sin(math.pi * k_(t, BALLHIT - .05, BALLHIT + .8)), t, 0.6)
    if t > BALLHIT + .2: drips(o, pt(Hd, (0, -0.1, 0)), t, 0.7, 8)
    return o, cam((HIGHB[0] + 7.0, 5.6, -9.6), (HIGHB[0], 6.6, -13.0), (HIGHB[0] + 6.6, 5.7, -9.8), (HIGHB[0], 7.4, -13.0), k_(t, W_SPL13 - .1, W_DANS), fov=58, t=t, shake=0.05 * pulse(t, BALLHIT, .3)), DAY, {'flash': .1 * pulse(t, BALLHIT, .12)}
def s31(t):   # Carl got Dan's house too.: Dan's white house with a hoop flies over the pool to Carl's pile; Dan CRY on the board
    o = []; pool(o, t)
    top = house_pile(o, t, 10)
    p, v = flyto((LOWB[0], LOWB[1] + 0.8, DANZ), (CP[0], top[1] + 0.3, CP[1]), t, W_DANS - .05, 0.7, 2.4)
    if v < 1: dan_house(o, T(*p) @ RY(5 * v) @ S(0.45))
    else: dan_house(o, T(CP[0], top[1], CP[1]) @ S(0.62))
    body(o, 'dan', LOWB[0], DANZ, t, CRY, dict(aL=-0.3, aR=-0.3), y=LOWB[1] + 0.06, yaw=-0.6)
    return o, cam((1.6, 2.4, -2.2), (-3.8, 2.8, -8.2), (1.4, 2.4, -2.6), (-4.2, 2.9, -8.2), k_(t, W_DANS - .1, W_THEN13), fov=58, t=t), DAY, {}
HPLAT = (HIGHB[0], -9.4)
def s32(t):   # Then he jumped.: Carl on the high platform leaps and curls into a ball, low angle against the sky and the sun
    o = []; pool(o, t)
    u = k_(t, W_JUMP13 - .1, L14 + .2)
    carl(o, 0, 0, t, YELL, M=T(HPLAT[0], HIGHB[1] + 0.08 + 1.6 * math.sin(math.pi * u * 0.8), HPLAT[1] + 1.6 * u) @ RX(-0.7 * u), ball=k_(t, W_JUMP13, W_JUMP13 + .3))
    return o, cam((HIGHB[0] - 1.2, 1.0, -3.4), (HIGHB[0], 6.8, -9.6), (HIGHB[0] - 1.3, 1.0, -3.8), (HIGHB[0], 7.2, -9.6), k_(t, W_THEN13 - .1, L14), fov=62, t=t), DAY, {}
CB2 = (1.2, -5.0); MEGA = L14 + .1
def mega_h(t): return 30.0 * ease(k_(t, MEGA, W_SPLASHED14 + .3))
def s33(t):   # The water flew so high,: the mega cannonball: the water column shoots up and up, the camera tilts up with it
    o = []; pool(o, t); wl = wl_at(t)
    swimmers(o, t, [(x, z) for x, z in SWIM if abs(x - CB2[0]) > 1.4 or abs(z - CB2[1]) > 1.4], fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.6, arms=0.6), seed=330)
    h = mega_h(t); column(o, CB2[0], CB2[1], wl, h, t, 1.7); splashfx(o, (CB2[0], wl, CB2[1]), t, MEGA, 3.0, 1.0, 30, 13)
    u = k_(t, L14, W_SPLASHED14)
    return o, cam((1.0, 1.5, 9.0), (CB2[0], 3.0, CB2[1]), (1.0, 1.5, 9.5), (CB2[0], 14.0, CB2[1] - 6), u, fov=64, t=t, shake=0.08), DAY, {}
def s34(t):   # ...it splashed the sun.: up in the sky the water column hits the sun's face: SPLASH, the sun VSHOCK
    o = []; pool(o, t, town=False)
    hit = W_SPLASHED14 + .3
    sky_sun(o, T(*SUNP) @ S(3.0), VSHOCK if t > hit else GRIN, 1.0)
    u = k_(t, W_SPLASHED14 - .2, hit)
    tip = lerp3((CB2[0], 8.0, CB2[1]), (SUNP[0], SUNP[1] - 1.0, SUNP[2] + 2.5), u)
    for i in range(14):
        p = lerp3((CB2[0], 6.0, CB2[1]), tip, i / 13)
        sph(o, T(*p) @ S(1.1 - 0.03 * i), (FOAM, WATER2)[i % 2], 0.7, 0.5, shadow=False)
    splashfx(o, (SUNP[0], SUNP[1] - 1.5, SUNP[2] + 3.0), t, hit, 4.0, 1.0, 30, 15)
    return o, cam((-3.0, 9.0, -20.0), (SUNP[0], SUNP[1] - 1.5, SUNP[2]), (-3.2, 9.5, -21.5), (SUNP[0], SUNP[1] - 1.0, SUNP[2]), k_(t, W_SPLASHED14 - .1, W_AND14), fov=56, t=t, shake=0.06 * pulse(t, hit, .4)), DAY, {'flash': .2 * pulse(t, hit, .15)}
def s35(t):   # And the sun went out.: the sun sizzles, steams and goes grey; the whole pool turns dim, everybody looks up
    o = []; pool(o, t, sun=False)
    sky_sun(o, T(*SUNP) @ S(3.0), CRY if t > SUN_OUT else VSHOCK, 1.0, grey=t > SUN_OUT)
    for i in range(8): sph(o, T(SUNP[0] + 2.5 * math.sin(i * 0.8), SUNP[1] + 2.0 + 3.0 * ((t * 0.8 + i * 0.13) % 1), SUNP[2] + 3.0) @ S(0.9), C('#E8E8F0'), 0.1, 0.4, shadow=False)
    swimmers(o, t, fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.7), seed=350)
    return o, cam((2.0, 1.4, 8.0), (-2.0, 9.0, -20.0), (2.0, 1.4, 8.6), (-2.5, 10.5, -22.0), k_(t, W_AND14 - .1, HEL), fov=64, t=t), env_at(t), {}
def s36(t):   # {helly}: hard cut, deadpan extreme close-up of Noodle, dim, a raindrop on his head
    o = []; pool(o, t, sun=False)
    return ncu(o, t, HEL, L15 - .3, DIM, HELLY, flat=True, d0=1.6, d1=1.35, wet=True)
def gsun(o, p, s=0.6): sky_sun(o, T(*p) @ S(s), CRY, 0.0, grey=True)
def s37(t):   # Carl owned the sun.: Carl on top of his house tower, spinning the grey sun on one finger, SMUG
    o = []; pool(o, t, sun=False)
    top = house_pile(o, t, 12); dan_house(o, T(CP[0], top[1] - 1.45, CP[1] + 0.9) @ S(0.62))
    Hd, M, P = carl(o, CP[0], CP[1], t, GRIN, dict(aR=-3.05, eR=0.0, sR=0.2, aL=-0.3), y=top[1] - 0.1, yaw=0.5)
    gsun(o, pt(M, (0.75, 4.5, 0.05)), 0.45)
    return o, cam((-3.6, top[1] - 1.0, -1.2), (CP[0], top[1] + 2.6, CP[1]), (-3.9, top[1] - 0.8, -1.6), (CP[0], top[1] + 2.8, CP[1]), k_(t, L15 - .1, W_EVERY15), fov=60, t=t), DIM, {}
def s38(t):   # And every house.: wide: the giant tower of every house in town; beyond the fence the street is empty lots
    o = []; pool(o, t, sun=False, town=False)
    top = house_pile(o, t, 16)
    Hd, M, P = carl(o, CP[0], CP[1], t, STAR, dict(aL=-2.8, aR=-2.8), y=top[1] - 0.1, yaw=0.5)
    gsun(o, pt(M, (0.0, 4.7, 0.2)), 0.5)
    for i, x in enumerate((-14, -7.5, -1, 5.5, 12)): box(o, T(x, 0.02, -20.5), 2.0, 0.02, 1.6, C('#8B6B4A'), 0.02, 0.1)
    deckfolks(o, t, fn=lambda i, x, z: dict(face=CRY), seed=380)
    return o, cam((4.0, 5.0, 10.0), (-3.0, 6.0, -8.0), (3.8, 5.2, 9.4), (-3.0, 7.0, -8.0), k_(t, W_EVERY15 - .1, W_EXCEPT), fov=64, t=t), DIM, {}
def s39(t):   # Except mine.: Milo alone on the near deck, dry, holding his house key chain, SMUG but sweating
    o = []; pool(o, t, sun=False)
    Hd, M, P = milo(o, *MILO, t, SMUG, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35), nood=HAM)
    milo_house(o, T(MILO[0] + 3.0, 0, MILO[1] + 1.0) @ RY(-0.5) @ S(0.9))
    return o, cam((MILO[0] - 1.0, 2.2, MILO[1] + 6.0), (MILO[0] + 0.9, 2.0, MILO[1]), (MILO[0] - 0.8, 2.2, MILO[1] + 5.5), (MILO[0] + 0.9, 2.0, MILO[1]), k_(t, W_EXCEPT - .1, L16), fov=54, t=t), DIM, {}
def s40(t):   # Then he looked at me...: Carl on the high platform turns and looks down at Milo, SIDEEYE, evil grin
    o = []; pool(o, t, sun=False)
    Hd, M, P = carl(o, HPLAT[0], HPLAT[1], t, SIDEEYE if t < X('me', L16) else GRIN, dict(nod=0.4), y=HIGHB[1] + 0.08, yaw=0.2)
    gsun(o, pt(M, (0.0, 4.6, -0.5)), 0.35)
    return o, cam((HPLAT[0] - 0.8, HIGHB[1] + 1.6, HPLAT[1] + 4.2), (HPLAT[0], HIGHB[1] + 2.9, HPLAT[1]), (HPLAT[0] - 0.7, HIGHB[1] + 1.6, HPLAT[1] + 3.8), (HPLAT[0], HIGHB[1] + 2.9, HPLAT[1]), k_(t, L16 - .1, W_AND16), fov=52, t=t), DIM, {}
CB3 = (0.4, -0.2)
def carl_fall(t):
    """the jump at Milo: from the platform toward the near end of the pool (lands at the low point once the pool is empty)"""
    u = k_(t, W_AND16, L19 + .5)
    y = HIGHB[1] + 0.1 + 2.5 * math.sin(math.pi * min(u, 0.5)) if u < 0.5 else HIGHB[1] + 2.6 - (HIGHB[1] + 2.6 - BOT) * ease((u - 0.5) / 0.5)
    return (HPLAT[0] + (CB3[0] - HPLAT[0]) * u, y, HPLAT[1] + (CB3[1] - HPLAT[1]) * u), u
def s41(t):   # ...and jumped.: Carl leaps off the tower toward the camera (toward Milo), curling into a ball, shadow over the pool
    o = []; pool(o, t, sun=False)
    p, u = carl_fall(t)
    carl(o, 0, 0, t, YELL, M=T(*p) @ RX(-0.8 * u), ball=k_(t, W_AND16, W_AND16 + .3))
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -2], fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.6), seed=410)
    return o, cam((0.8, 2.2, 7.0), (HPLAT[0], 6.5, HPLAT[1] + 2), (0.8, 2.1, 6.6), (HPLAT[0], 7.4, HPLAT[1] + 3), k_(t, W_AND16 - .1, N2), fov=62, t=t), DIM, {}
def s42(t):   # Noodle: "Bro."
    o = []; pool(o, t, sun=False); return ncu(o, t, N2, N2 + .4, DIM, flat=True)
def s43(t):   # Pull the plug.: Noodle on Milo's shoulder points down at the big gold chain handle at the pool edge
    o = []; pool(o, t, sun=False)
    Hd, M, P = milo(o, *MILO, t, SHOCK, dict(nod=0.35, aL=-0.4), yaw=-0.5, nood=HAMSHOUT if talking(t, W_PULL, L18 - .3) else HAM, narms=-1.2, nscale=0.78)
    box(o, T(PULL[0], 0.9, PULL[1]), 0.22, 0.08, 0.05, RED, 0.04, 0.4); rayburst(o, (PULL[0], 1.0, PULL[1] + 0.2), t, X('plug', W_PULL), GOLD, 0.6, 0.4)
    return o, cam((MILO[0] - 1.6, 2.7, MILO[1] + 3.2), (MILO[0] + 0.3, 1.9, MILO[1] - 0.6), (MILO[0] - 1.4, 2.6, MILO[1] + 2.8), (MILO[0] + 0.5, 1.5, MILO[1] - 0.8), k_(t, W_PULL - .1, L18), fov=58, t=t), DIM, {}
def s44(t):   # I pulled the plug.: Milo yanks the chain with one hand, player lean, the plug pops POP
    o = []; pool(o, t, sun=False)
    yk = k_(t, L18 + .1, X('plug', L18))
    Hd, M, P = milo(o, *MILO, t, DETER if yk < 1 else GRIN, dict(aR=-1.2 - 1.2 * yk, eR=0.4, sR=0.3, lean=-0.15 * yk), yaw=-0.5, nood=VSHOCK, narms=1.0)
    box(o, T(PULL[0], 0.9 + 1.2 * yk, PULL[1] + 0.2 * yk), 0.22, 0.08, 0.05, RED, 0.04, 0.4)
    return o, cam((MILO[0] - 2.2, 2.0, MILO[1] + 4.2), (MILO[0] + 0.4, 1.8, MILO[1] - 0.4), (MILO[0] - 2.0, 2.0, MILO[1] + 3.8), (MILO[0] + 0.4, 1.8, MILO[1] - 0.4), k_(t, L18 - .1, W_GONE), fov=56, t=t, shake=0.04 * pulse(t, X('plug', L18), .3)), DIM, {}
def whirl(o, wl, t, k):
    if k <= 0 or wl < BOT + 0.1: return
    for j in range(3):
        ring(o, T(PLUG[0], wl + 0.03, PLUG[1]) @ RX(math.pi / 2) @ RZ(t * 6 + j), (0.6 + 1.0 * j) * k, FOAM, 0.05, 24, 0.5)
def s45(t):   # Gone, in one second.: overhead: the water level drops with a whirlpool, the swimmers sink to the bottom; Carl still in the air
    o = []; pool(o, t, sun=False, town=False); wl = wl_at(t)
    whirl(o, wl, t, k_(t, DRAIN0, DRAIN0 + .2))
    swimmers(o, t, [(x, z) for x, z in SWIM if abs(x - CB3[0]) > 1.3 or abs(z - CB3[1]) > 1.3], fn=lambda i, x, z: dict(face=VSHOCK, nod=-0.6), seed=450)
    p, u = carl_fall(t); carl(o, 0, 0, t, YELL, M=T(*p) @ RX(-0.8), ball=1.0)
    return o, cam((0.5, 12.5, 6.0), (0, BOT, -3.5), (0.5, 12.0, 5.6), (0, BOT, -3.5), k_(t, W_GONE - .1, L19), fov=60, t=t), DIM, {}
def s46(t):   # Carl landed in an empty pool.: low on the dry tiles: Carl falls in and lands flat, BONK, tiles crack a little
    o = []; pool(o, t, sun=False); wl = wl_at(t)
    p, u = carl_fall(t); land = L19 + .5
    if t < land: carl(o, 0, 0, t, YELL, M=T(*p) @ RX(-0.8), ball=1.0)
    else: carl(o, 0, 0, t, WINCE, M=T(CB3[0], BOT + 0.35, CB3[1]) @ RX(-1.5), pose=dict(aL=-1.5, aR=-1.5, sL=1.4, sR=1.4, lL=0.2, lR=-0.2))
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -3], fn=lambda i, x, z: dict(face=VSHOCK), seed=460)
    if t > land: poof(o, (CB3[0], BOT + 0.3, CB3[1]), t, land, 1.6, 0.5, C('#E8EAF0'))
    return o, cam((3.6, 0.9, 0.7), (0.3, BOT + 0.7, -1.2), (3.5, 0.8, 0.6), (0.3, BOT + 0.5, -1.2), k_(t, L19 - .1, W_NO), fov=60, t=t, shake=0.07 * pulse(t, land, .4)), DIM, {}
def carl_flat(o, t, face=WINCE, wet=False):
    Hd, M, P = carl(o, 0, 0, t, face, M=T(CB3[0], BOT + 0.35, CB3[1]) @ RX(-1.5), pose=dict(aL=-1.5, aR=-1.5, sL=1.4, sR=1.4, lL=0.2, lR=-0.2))
    return Hd
def s47(t):   # No water. No splash!: overhead: the empty blue pool, Carl flat like a starfish, the plug beside him, zero drops
    o = []; pool(o, t, sun=False, town=False)
    carl_flat(o, t, CRY)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -3], fn=lambda i, x, z: dict(face=VSHOCK), seed=470)
    return o, cam((0.2, 9.0, 3.0), (CB3[0], BOT, CB3[1] - 0.8), (0.2, 8.4, 2.6), (CB3[0], BOT, CB3[1] - 0.8), k_(t, W_NO - .1, L20), fov=56, t=t), DIM, {}
GEY = L20 + .15
def s48(t):   # Then the water shot back up,: a geyser bursts out of the drain, a huge fountain, the camera tilts up
    o = []; pool(o, t, sun=False); wl = wl_at(t)
    carl_flat(o, t, VSHOCK)
    h = 9.0 * math.sin(math.pi * 0.5 * k_(t, GEY, GEY + .6))
    column(o, PLUG[0], PLUG[1], BOT, h, t, 1.3); splashfx(o, (PLUG[0], BOT, PLUG[1]), t, GEY, 2.5, 0.9, 26, 17)
    swimmers(o, t, [(x, z) for x, z in SWIM if z < -6.5], fn=lambda i, x, z: dict(face=VSHOCK, arms=0.8), seed=480)
    return o, cam((2.0, 2.0, 6.5), (0.0, 1.0, PLUG[1]), (2.0, 2.0, 6.0), (0.0, 5.0, PLUG[1]), k_(t, L20 - .1, W_ONTO), fov=62, t=t, shake=0.07), DIM, {}
def s49(t):   # ...onto Carl.: the fountain comes down right on top of Carl, SPLOOSH, soaked, CRY; the pool is full again
    o = []; pool(o, t, sun=False); wl = wl_at(t)
    Hd = carl_flat(o, t, CRY)
    rain(o, (CB3[0], BOT, CB3[1]), t, W_ONTO - .2, 1.0, 40, 1.2, 6.0, 9); splashfx(o, (CB3[0], max(wl, BOT + 0.3), CB3[1]), t, W_ONTO, 1.8, 0.7, 24, 19)
    return o, cam((1.4, 2.2, 5.2), (CB3[0], 0.2, CB3[1]), (1.3, 2.3, 4.8), (CB3[0], 0.2, CB3[1]), k_(t, W_ONTO - .1, L21), fov=56, t=t, shake=0.06 * pulse(t, W_ONTO, .3)), DIM, {'flash': .1 * pulse(t, W_ONTO, .12)}
def s50(t):   # I splashed him!: Milo spins into finger guns, STAR, a gold ring under him (the rule hits for Milo)
    o = []; pool(o, t, sun=False)
    Hd, M, P = milo(o, *MILO, t, STAR, dict(aL=-1.5, eL=0.3, aR=-1.5, eR=0.3, lean=-0.1), nood=STAR, narms=1.0)
    rayburst(o, pt(Hd, (0, 0.2, 0.3)), t, L21 + .1, GOLD, 1.3, 0.45)
    return o, close(MILO, 3.6, 3.1, k_(t, L21 - .1, W_SO21), t, h=2.3), DIM, {}
def s51(t):   # So everything flew to me.: wide: the whole house tower lifts apart, houses arc over the pool to Milo
    o = []; pool(o, t, sun=False)
    for i in range(16):
        lv = i // 2; q = (i % 2) * 2 - 1
        p0 = (CP[0] + 0.45 * q * (lv % 2 == 0), lv * 1.45, CP[1] + 0.45 * q * (lv % 2 == 1))
        p1 = (MILO[0] + 2.5 + (i % 4) * 1.1 - 2.0, 0.0 + (i // 4) * 0.2, MILO[1] + 1.5 - (i // 4) * 1.2)
        p, v = flyto(p0, p1, t, W_SO21 + 0.03 * i, 0.7, 3.0)
        chouse(o, T(*p) @ RY(4 * v) @ S(0.62 - 0.2 * v), i)
    milo(o, *MILO, t, STAR, dict(aL=-2.8, aR=-2.8), nood=STAR, narms=1.0)
    carl_flat(o, t, CRY)
    return o, cam((7.0, 5.0, 10.0), (-2.0, 2.5, -2.0), (6.6, 5.2, 9.4), (-1.5, 2.8, -1.0), k_(t, W_SO21 - .1, W_EVEN), fov=62, t=t), DIM, {}
def s52(t):   # Even the sun.: the little grey sun drops out of the sky into Milo's hands, Milo STAR
    o = []; pool(o, t, sun=False)
    Hd, M, P = milo(o, *MILO, t, STAR, dict(aL=-1.5, eL=1.5, aR=-1.5, eR=1.5), nood=STAR, narms=1.0)
    u = k_(t, W_EVEN - .1, W_EVEN + .35)
    gsun(o, lerp3((MILO[0], 7.0, MILO[1] - 1.0), pt(M, (0, 1.5, 0.6)), ease(u)), 0.3)
    return o, close(MILO, 4.2, 3.8, k_(t, W_EVEN - .1, L22), t, h=2.6), DIM, {}
def s53(t):   # I gave it all back.: Milo throws the sun high; it lights up BOOM, daylight is back; houses fly home
    o = []; pool(o, t, sun=False)
    th = L22 + .2
    Hd, M, P = milo(o, *MILO, t, GRIN if t < SUN_BACK else STAR, dict(aR=-2.9 * k_(t, L22, th), eR=0.2, aL=-0.5), nood=STAR, narms=1.0)
    u = k_(t, th, SUN_BACK)
    if t < SUN_BACK: gsun(o, lerp3(pt(M, (0.5, 2.6, 0.4)), (SUNP[0] * 0.3, 12.0, SUNP[2] * 0.3), u), 0.45 + 1.5 * u)
    else: the_sun(o, t, STAR)
    rayburst(o, (SUNP[0], SUNP[1], SUNP[2] + 4), t, SUN_BACK, C('#FFF6C8'), 8.0, 0.5)
    for i in range(8):
        p, v = flyto((MILO[0] + 1.0, 0.5, MILO[1] - 1.0), ((-9, -5, 5, 9)[i % 4] * 1.5, 0.5, -18.0 + (i // 4) * 24), t, SUN_BACK + 0.04 * i, 0.6, 5.0)
        if 0 < v < 1: chouse(o, T(*p) @ RY(4 * v) @ S(0.4), i)
    return o, cam((MILO[0] + 1.6, 1.4, MILO[1] + 6.0), (MILO[0], 4.5, MILO[1] - 4.0), (MILO[0] + 1.5, 1.4, MILO[1] + 5.6), (MILO[0], 6.5, MILO[1] - 6.0), k_(t, L22 - .1, PAT), fov=62, t=t), env_at(t), {'flash': .25 * pulse(t, SUN_BACK, .15)}
def s54(t):   # PATRYK!: the bunny on top of the lifeguard chair screams, everybody jumps
    o = []; pool(o, t)
    deckfolks(o, t, [(x, z) for x, z in DECKF if x < 0], fn=lambda i, x, z: dict(face=VSHOCK, jump=0.3 * abs(math.sin(t * 8 + i))), seed=540)
    bunny(o, T(GUARD[0], 2.26, GUARD[1]) @ RY(0.7) @ S(1.7 + 0.2 * abs(math.sin(t * 20))), t, HAMSHOUT, 1.0)
    rayburst(o, (GUARD[0] + 0.3, 3.5, GUARD[1] + 0.4), t, PAT, YEL, 2.4, .5)
    return o, cam((GUARD[0] + 2.6, 3.2, GUARD[1] + 4.4), (GUARD[0], 3.2, GUARD[1]), (GUARD[0] + 2.4, 3.2, GUARD[1] + 3.9), (GUARD[0], 3.3, GUARD[1]), k_(t, PAT, PAT + .8), fov=54, t=t, shake=0.06), DAY, {'flash': .4 * pulse(t, PAT, .15)}
def s55(t):   # Everybody jumped in,: wide: the whole deck jumps into the pool at once, a wall of splashes
    o = []; pool(o, t); wl = wl_at(t); g = L23 + .15
    for i, (x, z) in enumerate(DECKF):
        u = k_(t, g + 0.02 * i, g + 0.02 * i + 0.45); tx = (-PX + 1.0) if x < 0 else (PX - 1.0)
        p = arc_p((x, 0.0, z), (tx, wl - 1.2, max(min(z, PZ1 - 0.6), PZ0 + 0.6)), u, 1.6)
        mini(o, p[0], p[2], i + 555, t, yaw=(-1.5 if x > 0 else 1.5), face=STAR, arms=1.0, y=p[1])
        splashfx(o, (tx, wl, max(min(z, PZ1 - 0.6), PZ0 + 0.6)), t, g + 0.02 * i + 0.45, 1.0, 0.6, 8, i)
    swimmers(o, t, fn=lambda i, x, z: dict(face=STAR, arms=1.0), seed=556)
    return o, cam((0.4, 6.2, 11.5), (0, 0.5, -3.5), (0.4, 5.8, 10.8), (0, 0.5, -3.5), k_(t, L23 - .1, W_POT), fov=62, t=t), DAY, {}
def s56(t):   # ...and the potato floated by, singing.: Papa Frita floats past in a pink ring, singing, swimmers wave
    o = []; pool(o, t); wl = wl_at(t)
    x = 2.6 - 2.4 * k_(t, W_POT - .2, PAPA + .2)
    float_ring(o, T(x, wl + 0.1, -0.8)); potato(o, T(x, wl - 0.5, -0.8) @ S(0.8), t, 1.0)
    swimmers(o, t, [(xx, z) for xx, z in SWIM if z < -2.2], fn=lambda i, xx, z: dict(face=GRIN, arms=0.8), seed=560)
    return o, cam((0.5, 2.4, 6.2), (x * 0.6, 1.6, -1.0), (0.4, 2.4, 5.8), (x * 0.6, 1.7, -1.0), k_(t, W_POT - .1, PAPA), fov=56, t=t), DAY, {}
def party(o, t):
    pool(o, t)
    swimmers(o, t, fn=lambda i, x, z: dict(face=(GRIN, STAR, GIRLLAUGH, YELL)[i % 4], arms=1.0, jump=0.25 * abs(math.sin(t * 7 + i))), seed=570)
    x = 0.2; wl = wl_at(t); float_ring(o, T(x, wl + 0.1, -0.8)); potato(o, T(x, wl - 0.5, -0.8) @ S(0.8), t, 1.0)
def s57(t):   # PAPA FRITAS: party, Milo dances on the deck, confetti, the potato sings in his ring
    o = []; party(o, t); confetti(o, (0, 7.0, -2.0), t - PAPA, n=80, seed=6, spread=7)
    milo(o, *MILO, t, STAR, dance(t, 0.0, GRIN), nood=STAR, narms=1.0)
    return o, cam((0.6, 3.4, 10.0), (0.0, 1.8, -1.0), (0.5, 3.4, 9.4), (0.0, 1.9, -1.0), k_(t, PAPA, PAPA + 1.4), fov=58, t=t), DAY, {}
def s58(t):   # overhead party
    o = []; party(o, t); confetti(o, (0, 7.0, -2.0), t - PAPA, n=80, seed=6, spread=7)
    milo(o, *MILO, t, STAR, dance(t, 0.5, GRIN), nood=STAR, narms=1.0); dan(o, MILO[0] - 1.6, MILO[1] - 0.6, t, STAR, 0.45)
    return o, cam((0, 13.0, 7.0), (0, 0.0, -2.0), (0, 12.4, 6.4), (0, 0.2, -2.0), k_(t, PAPA + 1.4, L24), fov=58, t=t), DAY, {}
NOODP = (MILO[0] - 1.1, MILO[1] - 0.5)
def s59(t):   # Then Noodle shook himself dry. On me.: Noodle on the deck shakes like a dog, droplets spray all over Milo
    o = []; pool(o, t)
    sh = math.sin(t * 40) * 0.25 * k_(t, X('shook') - .1, X('shook') + .1)
    noodle(o, T(NOODP[0], 0.0, NOODP[1]) @ RY(0.6 + sh) @ S(1.0), {'face': GRIN, 'arms': 0.6}, t=t)
    Hd, M, P = milo(o, *MILO, t, SMUG if t < W_ON24 else VSHOCK, dict(aR=-2.6, eR=2.0, sR=0.35, aL=-2.6, eL=2.0, sL=0.35) if t < W_ON24 else dict(aL=-1.6, aR=-1.6, sL=0.5, sR=0.5), yaw=-0.6, nood=None, wet=1.0 if t > W_ON24 else 0.0)
    splashfx(o, (NOODP[0], 0.5, NOODP[1]), t, X('shook'), 1.4, 0.9, 28, 21, 0.8)
    return o, cam((MILO[0] - 2.0, 1.6, MILO[1] + 4.2), (MILO[0] - 0.5, 1.2, MILO[1] - 0.3), (MILO[0] - 1.8, 1.7, MILO[1] + 3.8), (MILO[0] - 0.4, 1.4, MILO[1] - 0.3), k_(t, L24 - .1, N3), fov=56, t=t), DAY, {}
def s60(t):   # (On me.) Milo soaked, VSHOCK; his black house pops out of his pocket and zooms to Noodle
    o = []; pool(o, t)
    Hd, M, P = milo(o, *MILO, t, VSHOCK, dict(aL=-1.6, aR=-1.6, sL=0.5, sR=0.5), yaw=-0.6, nood=None, wet=1.0)
    p, v = flyto(pt(M, (0.3, 1.2, 0.3)), (NOODP[0] - 0.3, 0.0, NOODP[1] - 1.0), t, W_ON24 + .05, 0.45, 1.0)
    milo_house(o, T(*p) @ RY(5 * v) @ S(0.25 + 0.55 * v))
    noodle(o, T(NOODP[0], 0.0, NOODP[1]) @ RY(0.6) @ S(1.0), {'face': STAR, 'arms': 1.0}, t=t)
    return o, close(MILO, 3.8, 3.4, k_(t, W_ON24 - .1, N3), t, h=2.3, yaw=-0.5), DAY, {}
def s61(t):   # Noodle: "Bro. My house now.": Noodle deadpan, Milo's black house right behind him, gold door
    o = []; pool(o, t)
    milo_house(o, T(0.9, 0.7, -2.8) @ RY(0.3) @ S(0.8))
    return ncu(o, t, N3, L26 - .3, DAY, face0=HAMFLAT, d0=3.0, d1=2.6, flat=True)
def s62(t):   # I got splashed by a hamster. Because...: Milo soaked, dripping, CRY
    o = []; pool(o, t)
    milo(o, *MILO, t, CRY, dict(aL=-0.5, eL=1.6, sL=0.2, aR=-0.5, eR=1.6, sR=0.2), yaw=-0.2, nood=None, wet=1.0)
    return o, close(MILO, 3.6, 3.1, k_(t, L26 - .1, W_BEC), t, h=2.3), DAY, {}
def s63(t):   # LOOP: same frame as shot 1
    return s01(t - (W_BEC - .1))

TOTAL = round(VO_END + 0.22, 2)
CUTS = [(0.0, s01), (W_THEY - .1, s02), (L2 - .1, s03), (W_NEW - .1, s04), (L3 - .1, s05), (W_SUPER - .1, s06), (L4 - .1, s07),
        (W_PLAYERS - .1, s08), (N1 - .1, s09), (W_YOU5 - .1, s10), (L6 - .1, s11), (W_CANNON - .1, s12), (L7 - .1, s13), (W_TINY - .1, s14),
        (L8 - .1, s15), (W_GIANT - .1, s16), (L9 - .1, s17), (W_TW2 - .1, s18), (L10 - .1, s19), (W_LIFE - .1, s20), (W_ICE - .1, s21),
        (W_BY - .1, s22), (L11 - .1, s23), (L12 - .1, s24), (W_DRIB - .1, s25), (HU - .08, s26), (HU2 - .08, s27), (HU3 - .08, s28),
        (L13 - .1, s29), (W_SPL13 - .1, s30), (W_DANS - .1, s31), (W_THEN13 - .1, s32), (L14 - .1, s33), (W_SPLASHED14 - .1, s34),
        (W_AND14 - .1, s35), (HEL - .1, s36), (L15 - .1, s37), (W_EVERY15 - .1, s38), (W_EXCEPT - .1, s39), (L16 - .1, s40),
        (W_AND16 - .1, s41), (N2 - .1, s42), (W_PULL - .1, s43), (L18 - .1, s44), (W_GONE - .1, s45), (L19 - .1, s46), (W_NO - .1, s47),
        (L20 - .1, s48), (W_ONTO - .1, s49), (L21 - .1, s50), (W_SO21 - .1, s51), (W_EVEN - .1, s52), (L22 - .1, s53), (PAT - .08, s54),
        (L23 - .1, s55), (W_POT - .1, s56), (PAPA - .08, s57), (PAPA + 1.4, s58), (L24 - .1, s59), (W_ON24 - .1, s60), (N3 - .1, s61),
        (L26 - .1, s62), (W_BEC - .1, s63)]
SCENES = [(round(a, 2), round(b, 2), f) for (a, f), b in zip(CUTS, [c[0] for c in CUTS[1:]] + [TOTAL])]
assert all(a < b for a, b, _ in SCENES), SCENES
HOOK = ['SPLASH SOMEBODY', '= LOSE YOUR HOUSE']
CATCHPHRASE = ['Bro']
BIG_PHRASES = [['splash', 'somebody,'], ['your', 'house.'], ['New', 'Year', 'swim'], ['super', 'slow.'], ['player.'], ['Players', 'chill.'],
               ["can't", 'swim.'], ['Cannonball', 'Carl.'], ['Biggest'], ['Tiny', 'floaties.'], ['Giant', 'cannonball!'], ['Splash!'],
               ['Twenty', 'houses'], ["lifeguard's", 'house.'], ['ice', 'cream', 'truck.'], ['half', 'the', 'town.'], ['highest', 'board.'],
               ['Splash.'], ["Dan's", 'house'], ['splashed', 'the', 'sun.'], ['sun', 'went', 'out.'], ['every', 'house.'], ['Except', 'mine.'],
               ['jumped.'], ['Pull', 'the', 'plug.'], ['Gone,'], ['empty', 'pool.'], ['No', 'splash!'], ['onto', 'Carl.'], ['I', 'splashed', 'him!'],
               ['Even', 'the', 'sun.'], ['gave', 'it', 'all', 'back.'], ['potato'], ['On', 'me.'], ['My', 'house', 'now.'], ['hamster.'],
               ['What', 'the', 'helly,', 'bruv?']]
EPISODE = 51
