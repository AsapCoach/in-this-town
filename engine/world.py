import math, random
import numpy as np
from engine import *
from faces import *

E = None  # engine set by init
def init(engine):
    global E; E = engine

def C(h, k=1.0): return hexc(h, k)

def box(objs, M, hx, hy, hz, col, r=0.06, gloss=0.35, emis=0.0, face=-1, shadow=True, checker=0.0):
    objs.append(Obj(E.rbox(hx, hy, hz, r), M, col, gloss, emis, face, shadow, checker))

def ground(objs, M, col, checker=0.0, gloss=0.05):
    objs.append(Obj('ground', M, col, gloss, 0.0, -1, True, checker))

def sph(objs, M, col, gloss=0.4, emis=0.0, shadow=True):
    objs.append(Obj('sphere', M, col, gloss, emis, -1, shadow))

def cyl(objs, M, col, gloss=0.4, emis=0.0, shadow=True):
    objs.append(Obj('cyl', M, col, gloss, emis, -1, shadow))

def cone(objs, M, col, gloss=0.4, emis=0.0, shadow=True):
    objs.append(Obj('cone', M, col, gloss, emis, -1, shadow))

def tor(objs, M, col, gloss=0.4, emis=0.0):
    objs.append(Obj('torus', M, col, gloss, emis, -1, True))

# ---------------- characters ----------------
SKIN = C('#F7C843')
CHARS = {
    # Milo's permanent 'player' skin (owner 2026-12-21): black leather jacket over a white tee with a gold
    # ASAP COACH print (also big on the jacket back), gold chain + watch, shades pushed up, braids, washed
    # baggy denim, white high-tops with red soles. Rap-fashion vibe, not a copy of any real person.
    'milo':   dict(shirt=C('#17171C'), pants=C('#6E8FBF'), shoes=C('#F6F6F6'), hair=C('#1E140E'), hairstyle='braids', face=HAPPY, player=True),
    'sis':    dict(shirt=C('#8A3CE0'), pants=C('#24242E'), shoes=C('#E23B3B'), hair=C('#E8457F'), hairstyle='long', face=GRIN),
    'friend': dict(shirt=C('#35B862'), pants=C('#C9A36B'), shoes=C('#5B3A22'), hair=C('#1E1E26'), hairstyle='short', face=HAPPY),
    'crush':  dict(shirt=C('#2CC4C4'), pants=C('#F2F2F2'), shoes=C('#F26DA6'), hair=C('#C7652C'), hairstyle='pony', face=GIRL),
    'teacher':dict(shirt=C('#8C6A4A'), pants=C('#4A4A55'), shoes=C('#2A2A2A'), hair=C('#B9B9B9'), hairstyle='bun', face=TEACHER, scale=1.12),
    'mayor':  dict(shirt=C('#5D6475'), pants=C('#3F4452'), shoes=C('#1C1C1C'), hair=C('#DADADA'), hairstyle='none', face=ANGRY, scale=1.25, mayor=True),
    'kid1':   dict(shirt=C('#FFD23F'), pants=C('#3060C0'), shoes=C('#FFFFFF'), hair=C('#6B3E1F'), hairstyle='short', face=HAPPY),
    'kid2':   dict(shirt=C('#FF5D8F'), pants=C('#2E2E3A'), shoes=C('#FFFFFF'), hair=C('#F2D16B'), hairstyle='long', face=HAPPY),
    'kid3':   dict(shirt=C('#4FA3FF'), pants=C('#7A4D2E'), shoes=C('#222222'), hair=C('#222222'), hairstyle='messy', face=HAPPY),
    'adult1': dict(shirt=C('#E85D3A'), pants=C('#3A3A48'), shoes=C('#222222'), hair=C('#4A2E1A'), hairstyle='short', face=HAPPY, scale=1.1),
    'adult2': dict(shirt=C('#7C5CFF'), pants=C('#2A3A5A'), shoes=C('#EEEEEE'), hair=C('#2A1A10'), hairstyle='bun', face=HAPPY, scale=1.08),
}

# ---------------- Milo's permanent "player" skin (owner 2026-12-21) ----------------
# Episodes that draw characters with their own person()/human_head() MUST call these for any
# CHARS entry with player=True (Milo):  player_leg(o, M_leg, d['shoes']) after each leg,
# player_torso(o, Tor) after the torso, player_wrist(o, M_arm) on the right arm (side == 1),
# and player_head(o, Hd, d['hair'], t) instead of their own hair for hairstyle 'braids'.
GOLD = C('#FFC23A')

def player_leg(objs, M, shoes):
    """M = old leg centre; draws the high-top with red sole"""
    box(objs, M @ T(0, -0.43, 0.035), 0.232, 0.032, 0.284, C('#E0202F'), 0.024, 0.5)     # red sole
    box(objs, M @ T(0, -0.385, 0.035), 0.222, 0.03, 0.272, C('#FFFFFF'), 0.024, 0.4)        # white midsole
    box(objs, M @ T(0, -0.25, -0.02), 0.205, 0.09, 0.215, shoes, 0.06, 0.45)               # high-top
    for i in range(3): box(objs, M @ T(0, -0.23 - 0.05 * i, 0.2 + 0.018 * i), 0.09, 0.011, 0.012, C('#C9CDD6'), 0.008, 0.4, shadow=False)  # laces

def player_torso(objs, Tor):
    box(objs, Tor @ T(0, 0.5, 0.245), 0.2, 0.44, 0.03, C('#F8F8F6'), 0.02, 0.2)            # white tee in the open jacket
    box(objs, Tor @ T(0, 0.3, 0.27), 0.192, 0.192, 0.01, C('#F8F8F6'), 0.01, 0.2, face=ASAP_COACH)   # ASAP COACH on the tee
    box(objs, Tor @ RY(math.pi) @ T(0, 0.56, 0.265), 0.38, 0.38, 0.01, C('#1C1C22'), 0.01, 0.5, face=ASAP_COACH)  # big back print
    for sd in (-1, 1):
        box(objs, Tor @ T(sd * 0.3, 0.48, 0.262), 0.105, 0.45, 0.025, C('#1F1F26'), 0.022, 0.75)      # jacket front panels
        box(objs, Tor @ T(sd * 0.205, 0.44, 0.285), 0.011, 0.38, 0.008, C('#C9CDD6'), 0.006, 0.95)    # zip
        box(objs, Tor @ T(sd * 0.33, 0.27, 0.29) @ RZ(sd * 0.35), 0.062, 0.01, 0.006, C('#C9CDD6'), 0.005, 0.95)  # pocket zip
        box(objs, Tor @ T(sd * 0.25, 0.9, 0.23) @ RZ(sd * 0.5), 0.15, 0.085, 0.07, C('#2A2A32'), 0.04, 0.75)      # collar
        for j in range(7):                                                                             # chain links
            u = j / 6
            sph(objs, Tor @ T(sd * (0.17 - 0.16 * u), 0.88 - 0.21 * u, 0.29 + 0.012 * math.sin(math.pi * u)) @ S(0.026), GOLD, 0.95, 0.12)
    box(objs, Tor @ T(0, 0.635, 0.305) @ RZ(0.785), 0.056, 0.056, 0.022, GOLD, 0.02, 0.95, 0.15)  # pendant
    box(objs, Tor @ T(0, 0.045, 0), 0.462, 0.055, 0.275, C('#26262E'), 0.045, 0.6)                 # jacket hem

def player_wrist(objs, M):
    box(objs, M @ T(0, -0.36, 0), 0.18, 0.05, 0.2, GOLD, 0.03, 0.95, 0.15)                # gold watch

def player_head(objs, Hd, hc, t=0.0, shades=True):
    box(objs, Hd @ T(0, 0.29, -0.03), 0.392, 0.1, 0.365, hc, 0.095, 0.4)
    for i in range(6):                                       # round cornrows, front to back
        x = -0.3 + i * 0.12
        for j in range(5):
            sph(objs, Hd @ T(x, 0.385 - 0.05 * abs(j - 2) ** 1.5 / 2.8, 0.25 - j * 0.135) @ S(0.054, 0.05, 0.078), hc, 0.5)
    box(objs, Hd @ T(0, 0.05, -0.32), 0.392, 0.3, 0.07, hc, 0.065, 0.4)
    for i, x in enumerate((-0.44, -0.3, -0.15, 0.0, 0.15, 0.3, 0.44)):  # braids hanging at the back, gold bead at the end
        B = Hd @ T(x, 0.13 if abs(x) > 0.4 else 0.0, -0.4 if abs(x) < 0.4 else -0.24)   # outer two peek out beside the face
        for j in range(5):
            B = B @ RX(0.05 + 0.05 * math.sin(t * 5 + i + j * 0.6))
            sph(objs, B @ T(0, -0.07 - j * 0.105, 0) @ S(0.052, 0.072, 0.052), hc, 0.5)
        sph(objs, B @ T(0, -0.6, 0) @ S(0.045), GOLD, 0.95, 0.15)
    if shades:                                               # shades pushed up + diamond stud
        for sd in (-1, 1):
            box(objs, Hd @ T(sd * 0.17, 0.35, 0.32) @ RX(-0.5), 0.145, 0.08, 0.03, C('#0E0E12'), 0.03, 1.0)
            box(objs, Hd @ T(sd * 0.17 - 0.04, 0.38, 0.345) @ RX(-0.5) @ RZ(0.5), 0.05, 0.009, 0.006, C('#9FB4D8'), 0.004, 0.9, 0.5, shadow=False)
            box(objs, Hd @ T(sd * 0.37, 0.33, 0.12), 0.015, 0.02, 0.2, C('#0E0E12'), 0.01, 0.9)
        box(objs, Hd @ T(0, 0.355, 0.33) @ RX(-0.5), 0.34, 0.013, 0.02, GOLD, 0.01, 0.95)
        sph(objs, Hd @ T(0.385, -0.05, 0.02) @ S(0.045), C('#E8F4FF'), 0.95, 0.4)

def character(objs, name, root, pose=None):
    """root: 4x4 at feet. pose keys: aL,aR (arm swing x), sL,sR (arm side z), lL,lR (legs), yaw, tilt, nod, face, lean, bounce, squash"""
    d = CHARS[name]; p = pose or {}
    sc = d.get('scale', 1.0)
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(sc)
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    # legs
    for side, key in ((-1, 'lL'), (1, 'lR')):
        M = R @ T(side * 0.22, 0.92, 0) @ RX(p.get(key, 0.0)) @ T(0, -0.46, 0)
        box(objs, M, 0.2, 0.46, 0.22, d['pants'], 0.08, 0.3)
        box(objs, M @ T(0, -0.38, 0.03), 0.21, 0.09, 0.25, d['shoes'], 0.07, 0.5)
        if d.get('player'): player_leg(objs, M, d['shoes'])
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    box(objs, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, d['shirt'], 0.1, 0.35)
    if d.get('mayor'):
        box(objs, Tor @ T(0, 0.55, 0.255), 0.09, 0.32, 0.02, C('#F2F2F2'), 0.02, 0.2)
        box(objs, Tor @ T(0, 0.62, 0.28), 0.06, 0.22, 0.02, C('#B3202A'), 0.02, 0.5)
        box(objs, Tor @ T(0, 0.08, 0), 0.46, 0.06, 0.27, C('#222226'), 0.03, 0.6)
    if d.get('player'): player_torso(objs, Tor)
    if d.get('hood'):
        box(objs, Tor @ T(0, 0.96, -0.2), 0.36, 0.12, 0.12, d['shirt'], 0.1, 0.3)
        box(objs, Tor @ T(0, 0.3, 0.265), 0.22, 0.1, 0.02, hexc('#E5651E'), 0.03, 0.3)
    for side, ka, ks in ((-1, 'aL', 'sL'), (1, 'aR', 'sR')):
        M = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)) @ T(0, -0.42, 0)
        box(objs, M, 0.17, 0.44, 0.19, d['shirt'], 0.08, 0.35)
        box(objs, M @ T(0, -0.46, 0), 0.15, 0.12, 0.16, SKIN, 0.08, 0.5)
        if d.get('player') and side == 1: player_wrist(objs, M)
    Hd = Tor @ T(0, 0.98, 0) @ RY(p.get('yaw', 0.0)) @ RX(p.get('nod', 0.0)) @ RZ(p.get('tilt', 0.0)) @ T(0, 0.34, 0)
    box(objs, Hd, 0.37, 0.34, 0.34, SKIN, 0.17, 0.55, face=p.get('face', d['face']))
    hs = d['hairstyle']; hc = d['hair']
    if hs == 'messy':
        box(objs, Hd @ T(0, 0.31, -0.03), 0.4, 0.1, 0.37, hc, 0.08, 0.45)
        for i, (x, z, a) in enumerate([(-0.25, 0.22, 0.5), (0.0, 0.26, -0.2), (0.24, 0.2, -0.6), (-0.1, -0.1, 0.3), (0.18, -0.05, -0.3)]):
            box(objs, Hd @ T(x, 0.4, z) @ RZ(a) @ RX(0.3), 0.13, 0.11, 0.13, hc, 0.06, 0.45)
        box(objs, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
    elif hs == 'braids':
        player_head(objs, Hd, hc, p.get('t', 0), d.get('player'))
    elif hs == 'short':
        box(objs, Hd @ T(0, 0.3, -0.03), 0.4, 0.1, 0.37, hc, 0.09, 0.45)
        box(objs, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
    elif hs in ('long', 'pony'):
        box(objs, Hd @ T(0, 0.31, -0.02), 0.41, 0.11, 0.38, hc, 0.1, 0.5)
        box(objs, Hd @ T(0, 0.27, 0.33), 0.38, 0.07, 0.05, hc, 0.04, 0.5)
        if hs == 'long':
            box(objs, Hd @ T(0, -0.2, -0.32), 0.42, 0.55, 0.08, hc, 0.08, 0.5)
            for s in (-1, 1): box(objs, Hd @ T(s * 0.4, -0.12, 0.0), 0.05, 0.45, 0.3, hc, 0.05, 0.5)
        else:
            box(objs, Hd @ T(0, 0.05, -0.34), 0.4, 0.3, 0.06, hc, 0.06, 0.5)
            pz = Hd @ T(0, 0.15, -0.45) @ RX(0.35 + 0.15 * math.sin(p.get('t', 0) * 6))
            box(objs, pz @ T(0, -0.25, 0), 0.13, 0.32, 0.13, hc, 0.12, 0.5)
            sph(objs, Hd @ T(0, 0.24, -0.42) @ S(0.1), C('#FF4D8D'), 0.6)
    elif hs == 'bun':
        box(objs, Hd @ T(0, 0.3, -0.03), 0.4, 0.1, 0.37, hc, 0.09, 0.45)
        box(objs, Hd @ T(0, 0.05, -0.33), 0.4, 0.3, 0.06, hc, 0.06, 0.45)
        sph(objs, Hd @ T(0, 0.48, -0.12) @ S(0.18), hc, 0.45)
    if d.get('mayor'):
        # top hat + earmuffs
        cyl(objs, Hd @ T(0, 0.38, 0) @ S(0.55, 0.035, 0.55), C('#18181C'), 0.7)
        cyl(objs, Hd @ T(0, 0.75, 0) @ S(0.36, 0.36, 0.36), C('#18181C'), 0.7)
        cyl(objs, Hd @ T(0, 0.5, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
        for s in (-1, 1):
            sph(objs, Hd @ T(s * 0.42, 0.0, 0) @ S(0.11, 0.2, 0.2), C('#D7263D'), 0.3)
        arc(objs, Hd @ T(0, 0.0, -0.05), 0.46, C('#3A3A3A'))
    return Hd

def hamster(objs, root, pose=None):
    p = pose or {}
    R = root @ T(0, p.get('bounce', 0), 0) @ S(p.get('scale', 1.0))
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    fur = C('#E9A458'); cream = C('#FFF1D6')
    B = R @ T(0, 0.33, 0)
    box(objs, B, 0.34, 0.3, 0.3, fur, 0.22, 0.4, face=p.get('face', HAM))
    box(objs, B @ T(0, -0.25, 0.06), 0.22, 0.06, 0.245, cream, 0.05, 0.3)
    for s in (-1, 1):
        sph(objs, B @ T(s * 0.22, 0.3, -0.02) @ S(0.1, 0.1, 0.06), fur, 0.3)
        sph(objs, B @ T(s * 0.22, 0.3, 0.02) @ S(0.06, 0.06, 0.03), C('#FF9FB0'), 0.3)
        # paws
        aw = p.get('arms', 0.0)
        sph(objs, B @ T(s * (0.3 + 0.14 * aw), -0.18 + aw * 0.42, 0.22) @ S(0.075), cream, 0.3)
        sph(objs, B @ T(s * 0.16, -0.3, 0.12) @ S(0.09, 0.06, 0.11), cream, 0.3)
        # headphones cups
        box(objs, B @ T(s * 0.37, 0.05, 0), 0.06, 0.13, 0.12, C('#FF4D8D'), 0.05, 0.8)
    arc(objs, B @ T(0, 0.05, 0), 0.4, C('#30303A'))
    return B

def arc(objs, M, R, col, n=13):
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        box(objs, M @ T(-math.cos(a) * R, math.sin(a) * R, 0) @ RZ(a - math.pi / 2), 0.045, R * 1.75 / n, 0.07, col, 0.03, 0.7)

# ---------------- props ----------------
def note(objs, M, col, emis=1.4, shadow=False):
    sph(objs, M @ S(0.2, 0.15, 0.15) @ RZ(-0.3), col, 0.6, emis, shadow)
    cyl(objs, M @ T(0.17, 0.38, 0) @ S(0.035, 0.38, 0.035), col, 0.6, emis, shadow)
    box(objs, M @ T(0.29, 0.66, 0) @ RZ(-0.5), 0.13, 0.05, 0.035, col, 0.02, 0.6, emis, -1, shadow)

def kazoo(objs, M, col=None):
    col = col or C('#FFC21A')
    cyl(objs, M @ RZ(math.pi / 2) @ S(0.11, 0.4, 0.11), col, 0.9)
    cone(objs, M @ T(-0.4, 0, 0) @ RZ(math.pi / 2) @ S(0.11, 0.15, 0.11), col, 0.9)
    cyl(objs, M @ T(0.04, 0.12, 0) @ S(0.07, 0.04, 0.07), C('#E23B3B'), 0.9)
    cyl(objs, M @ T(0.42, 0, 0) @ RZ(math.pi / 2) @ S(0.13, 0.04, 0.13), C('#E23B3B'), 0.9)

def guitar(objs, M):
    box(objs, M, 0.3, 0.36, 0.06, C('#E23B3B'), 0.15, 0.8)
    box(objs, M @ T(0, 0.7, 0), 0.05, 0.45, 0.04, C('#2A2A2A'), 0.02, 0.6)

def violin(objs, M):
    box(objs, M, 0.18, 0.28, 0.05, C('#A0522D'), 0.14, 0.8)
    box(objs, M @ T(0, 0.45, 0), 0.04, 0.22, 0.03, C('#2A1A10'), 0.02, 0.6)

def tree(objs, x, z, s=1.0, seed=0):
    rnd = random.Random(seed)
    M = T(x, 0, z) @ S(s)
    cyl(objs, M @ T(0, 1.2, 0) @ S(0.22, 1.2, 0.22), C('#7A4E2D'), 0.2)
    g = [C('#5DBB3F'), C('#4CAF3A'), C('#6CCB4A')]
    for i in range(3):
        a = rnd.random() * 6.28
        sph(objs, M @ T(math.cos(a) * 0.5, 2.8 + rnd.random() * 0.8, math.sin(a) * 0.5) @ S(1.1 + rnd.random() * 0.4), g[i], 0.25)

def bush(objs, x, z, s=1.0):
    for dx, dy, r in ((-0.4, 0.4, 0.6), (0.3, 0.45, 0.65), (0, 0.7, 0.55)):
        sph(objs, T(x + dx * s, dy * s, z) @ S(r * s), C('#4CAF3A'), 0.25)

def lamp(objs, x, z, on=0.0):
    cyl(objs, T(x, 1.8, z) @ S(0.07, 1.8, 0.07), C('#2E2E36'), 0.6)
    box(objs, T(x, 3.65, z), 0.22, 0.12, 0.22, C('#2E2E36'), 0.04, 0.6)
    box(objs, T(x, 3.48, z), 0.17, 0.07, 0.17, C('#FFE9A8'), 0.04, 0.3, emis=0.4 + on)

def house(objs, x, z, wall, roof, ry=0.0, w=3.2, h=2.6, d=3.0, door=None):
    M = T(x, 0, z) @ RY(ry)
    box(objs, M @ T(0, h / 2, 0), w / 2, h / 2, d / 2, wall, 0.06, 0.2)
    # gable roof
    rw = w / 2 + 0.25
    for s in (-1, 1):
        box(objs, M @ T(s * rw * 0.5, h + 0.62, 0) @ RZ(-s * 0.6), rw * 0.62, 0.1, d / 2 + 0.25, roof, 0.05, 0.4)
    box(objs, M @ T(0, h + 0.4, 0), w / 2 - 0.2, 0.45, d / 2 - 0.05, wall, 0.05, 0.2)
    win = C('#9FD8FF')
    for s in (-1, 1):
        box(objs, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.02), 0.38, 0.38, 0.04, C('#FFFFFF'), 0.03, 0.3)
        box(objs, M @ T(s * w * 0.28, h * 0.62, d / 2 + 0.05), 0.3, 0.3, 0.03, win, 0.02, 0.9, emis=0.25)
    box(objs, M @ T(0, 0.75, d / 2 + 0.03), 0.36, 0.75, 0.05, door or C('#B5462E'), 0.04, 0.5)
    sph(objs, M @ T(0.22, 0.75, d / 2 + 0.1) @ S(0.05), C('#FFD24A'), 0.9)
    box(objs, M @ T(0, 0.06, d / 2 + 0.4), 0.6, 0.06, 0.35, C('#D9D2C3'), 0.03, 0.1)

def fence(objs, x0, x1, z, col=None):
    col = col or C('#FFFFFF')
    n = int((x1 - x0) / 0.5)
    for i in range(n + 1):
        box(objs, T(x0 + i * 0.5, 0.45, z), 0.07, 0.45, 0.05, col, 0.04, 0.3)
    for y in (0.35, 0.7):
        box(objs, T((x0 + x1) / 2, y, z - 0.07), (x1 - x0) / 2, 0.05, 0.03, col, 0.02, 0.3)

def car(objs, M, col):
    box(objs, M @ T(0, 0.55, 0), 1.0, 0.3, 0.55, col, 0.15, 0.95)
    box(objs, M @ T(-0.1, 1.0, 0), 0.6, 0.25, 0.5, col, 0.14, 0.95)
    box(objs, M @ T(-0.1, 1.0, 0), 0.62, 0.18, 0.46, C('#BFE6FF'), 0.08, 1.0, emis=0.1)
    for sx in (-0.62, 0.62):
        for sz in (-0.55, 0.55):
            cyl(objs, M @ T(sx, 0.3, sz) @ RX(math.pi / 2) @ S(0.28, 0.1, 0.28), C('#1E1E22'), 0.3)

def mute_machine(objs, M, shake=0.0, glow=0.6, t=0.0, kazoo_in=False):
    rnd = random.Random(int(t * 30))
    j = T((rnd.random() - .5) * shake, (rnd.random() - .5) * shake, 0) if shake else np.eye(4, dtype='f4')
    M = M @ j
    body = C('#4B4F63'); trim = C('#8E3BEA'); dark = C('#26283A')
    # treads
    for s in (-1, 1):
        box(objs, M @ T(s * 1.35, 0.55, 0), 0.35, 0.55, 1.7, dark, 0.3, 0.3)
        for k in range(4):
            cyl(objs, M @ T(s * 1.72, 0.55, -1.2 + k * 0.8) @ RZ(math.pi / 2) @ S(0.3, 0.03, 0.3), C('#6A6E80'), 0.7)
    box(objs, M @ T(0, 1.9, 0), 1.45, 0.9, 1.6, body, 0.3, 0.7)
    box(objs, M @ T(0, 1.9, 1.61), 1.2, 0.15, 0.02, trim, 0.05, 0.6, emis=glow)
    box(objs, M @ T(0, 2.85, -0.3), 1.0, 0.15, 1.0, trim, 0.12, 0.8)
    # big funnel pointing forward (+z)
    F = M @ T(0, 2.2, 1.6) @ RX(math.pi / 2)
    cyl(objs, F @ T(0, 0.35, 0) @ S(0.45, 0.4, 0.45), body, 0.7)
    cone(objs, F @ T(0, 1.5, 0) @ RX(math.pi) @ S(0.85, 1.0, 0.85), C('#9AA0B5'), 0.9)
    tor(objs, F @ T(0, 1.5, 0) @ S(0.82, 0.82, 0.82) @ S(1, 0.5, 1), trim, 0.8, glow)
    # antenna
    cyl(objs, M @ T(0.8, 3.6, -0.7) @ S(0.05, 0.7, 0.05), C('#2E2E36'), 0.6)
    sph(objs, M @ T(0.8, 4.35, -0.7) @ S(0.16), C('#FF2B4A'), 0.8, 1.5 + glow)
    # gauges
    for i, x in enumerate((-0.8, 0.8)):
        cyl(objs, M @ T(x, 1.4, 1.62) @ RX(math.pi / 2) @ S(0.3, 0.03, 0.3), C('#F2F2F2'), 0.5)
    if kazoo_in:
        kazoo(objs, M @ T(0, 2.2, 3.0) @ RY(math.pi / 2 + 0.3) @ S(1.5))
    # mayor's seat
    box(objs, M @ T(0, 3.15, -0.6), 0.5, 0.2, 0.45, C('#B3202A'), 0.15, 0.6)

def confetti(objs, origin, t, n=140, seed=3, spread=9.0):
    rnd = random.Random(seed)
    cols = [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#4F8BFF'), C('#B45CFF'), C('#FF8A3D')]
    for i in range(n):
        a = rnd.random() * 6.28; el = rnd.random() * 1.2 + 0.2; sp = (0.5 + rnd.random()) * spread
        vx, vy, vz = math.cos(a) * math.cos(el) * sp, math.sin(el) * sp * 1.2, math.sin(a) * math.cos(el) * sp
        drag = 1 - math.exp(-t * 2.2)
        x = origin[0] + vx * drag / 2.2; z = origin[2] + vz * drag / 2.2
        y = origin[1] + vy * drag / 2.2 - 1.2 * t * t * 0.6
        if y < 0.05: y = 0.05
        rot = RX(t * (3 + rnd.random() * 6) + i) @ RZ(t * 4 + i)
        box(objs, T(x, y, z) @ rot, 0.12, 0.08, 0.01, cols[i % 6], 0.005, 0.6, emis=0.3, shadow=False)

# ---------------- envs ----------------
ENV_DAY = dict(sun=(0.5, 0.95, 0.85), sunc=hexc('#FFF1D8', 2.2), sky=hexc('#A8D8FF', 1.0), gnd=hexc('#C9B08A', 0.7),
               fog=hexc('#D6ECFF', 1.0), top=hexc('#4FA8FF', 0.9), fogn=35, fogf=140)
ENV_GOLD = dict(sun=(0.55, 0.7, 0.8), sunc=hexc('#FFD9A8', 2.4), sky=hexc('#FFD8B0', 0.95), gnd=hexc('#B08860', 0.7),
                fog=hexc('#FFE2C4', 1.0), top=hexc('#7FB8FF', 0.9), fogn=30, fogf=130)
ENV_GLOOM = dict(sun=(0.4, 0.8, 0.3), sunc=hexc('#C8C8E8', 1.2), sky=hexc('#8A8AA8', 0.8), gnd=hexc('#5A5A6A', 0.6),
                 fog=hexc('#9A9AB4', 0.9), top=hexc('#4A4A66', 0.8), fogn=25, fogf=110)
ENV_NIGHT = dict(sun=(-0.4, 0.7, 0.5), sunc=hexc('#8C9CFF', 1.25), sky=hexc('#3A4A8A', 0.95), gnd=hexc('#1A1A2A', 0.4),
                 fog=hexc('#141A33', 1.0), top=hexc('#0A0E22', 1.0), fogn=20, fogf=60)
ENV_ROOM = dict(sun=(-0.4, 1.0, 0.85), sunc=hexc('#FFF2DC', 1.95), sky=hexc('#FFFAF2', 1.05), gnd=hexc('#E8D2B4', 0.95),
                fog=hexc('#F4E6D4', 1.0), fogn=40, fogf=120)

# ---------------- sets ----------------
HOUSE_COLS = [('#F6D365', '#C0392B'), ('#9AD3F5', '#34495E'), ('#F7A6B8', '#8E2E4C'), ('#B8E986', '#6B3E1F'), ('#FFFFFF', '#2E5E8E'), ('#FFB570', '#7A3B1F')]

def set_street(objs, quiet=False, cars=True):
    ground(objs, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#6CC24A' if not quiet else '#7FA67A'), checker=2.0)
    ground(objs, T(0, 0.02, 0) @ S(3.2, 0.05, 80), C('#4A4E5A'))
    for s in (-1, 1):
        ground(objs, T(s * 4.4, 0.08, 0) @ S(1.2, 0.1, 80), C('#D7D2C8'))
        for k in range(-6, 7):
            ground(objs, T(0, 0.08, k * 4) @ S(0.12, 0.02, 0.9), C('#F4F4F4'))
    for k in range(-5, 6):
        for s in (-1, 1):
            wc, rc = HOUSE_COLS[(k * 3 + (s > 0)) % 6]
            house(objs, s * 9.5, k * 7.5, C(wc), C(rc), ry=-s * math.pi / 2)
            tree(objs, s * 6.3, k * 7.5 + 3.5, 0.9, seed=k * 7 + s)
            if k % 2 == 0: lamp(objs, s * 5.4, k * 7.5 - 1.5)
            fence(objs, s * 6.0 - 1.4, s * 6.0 + 1.4, k * 7.5 - 2.2) if False else None
    if cars:
        car(objs, T(-1.6, 0, -6) @ RY(math.pi / 2), C('#E23B3B'))
        car(objs, T(1.6, 0, 9) @ RY(-math.pi / 2), C('#3B7BE2'))
        car(objs, T(-1.6, 0, 20) @ RY(math.pi / 2), C('#FFC21A'))

def set_square(objs, gloom=False):
    ground(objs, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#6CC24A' if not gloom else '#6E8C6A'), checker=2.0)
    ground(objs, T(0, 0.03, 0) @ S(14, 0.05, 14), C('#E8DCC4' if not gloom else '#B8B0A4'), checker=1.0)
    # fountain
    cyl(objs, T(0, 0.35, -6) @ S(2.2, 0.35, 2.2), C('#CFCFD8'), 0.4)
    cyl(objs, T(0, 0.62, -6) @ S(1.95, 0.08, 1.95), C('#58B7FF'), 0.95, 0.15)
    cyl(objs, T(0, 1.3, -6) @ S(0.3, 1.0, 0.3), C('#CFCFD8'), 0.4)
    cyl(objs, T(0, 2.3, -6) @ S(0.9, 0.12, 0.9), C('#CFCFD8'), 0.4)
    for i, (wc, rc) in enumerate(HOUSE_COLS):
        a = -0.9 + i * 0.36
        house(objs, math.sin(a) * 20, -math.cos(a) * 20, C(wc), C(rc), ry=-a, w=4.0, h=3.6)
    for i, a in enumerate(range(-3, 4)):
        tree(objs, a * 4.5, -14 + abs(a) * 1.5, 1.0, seed=i + 40)
    for x in (-9, 9):
        house(objs, x * 1.6, 6, C('#F2E3C6'), C('#8E3B2E'), ry=-math.copysign(math.pi / 2, x), w=4, h=3.4)
    lamp(objs, -7, -3); lamp(objs, 7, -3); lamp(objs, -7, 5); lamp(objs, 7, 5)

def set_classroom(objs):
    floor = C('#D9A86C'); wall = C('#BFE3D9')
    ground(objs, T(0, -0.1, 0) @ S(12, 0.1, 12), floor, checker=0.9, gloss=0.35)
    box(objs, T(0, 4, -6), 9, 4, 0.2, wall, 0.02, 0.1)
    box(objs, T(-7.5, 4, 0), 0.2, 4, 8, wall, 0.02, 0.1)
    box(objs, T(7.5, 4, 0), 0.2, 4, 8, C('#F2D9A6'), 0.02, 0.1)
    box(objs, T(0, 3.4, -5.75), 3.6, 1.5, 0.08, C('#7A4E2D'), 0.05, 0.3)
    box(objs, T(0, 3.4, -5.68), 3.4, 1.35, 0.05, C('#2F5D4A'), 0.03, 0.2)
    # scribbles on board
    for i in range(5):
        box(objs, T(-2.4 + i * 0.6, 3.9 - (i % 2) * 0.4, -5.6), 0.22, 0.04, 0.01, C('#EEEEEE'), 0.01, 0.1, emis=0.2, shadow=False)
    # windows on left wall
    for z in (-3, 1):
        box(objs, T(-7.3, 3.6, z), 0.05, 1.2, 1.1, C('#FFFFFF'), 0.02, 0.2)
        box(objs, T(-7.25, 3.6, z), 0.05, 1.05, 0.95, C('#BFE6FF'), 0.02, 0.9, emis=0.8)
    # teacher desk
    box(objs, T(2.5, 0.85, -3.6), 1.5, 0.08, 0.75, C('#8B5A2B'), 0.04, 0.5)
    box(objs, T(2.5, 0.42, -3.6), 1.4, 0.42, 0.65, C('#7A4E2D'), 0.04, 0.4)
    sph(objs, T(3.4, 1.07, -3.6) @ S(0.15), C('#E23B3B'), 0.9)
    for r in range(3):
        for c in range(3):
            x = -3.2 + c * 3.0; z = -0.5 + r * 2.6
            box(objs, T(x, 1.0, z), 0.8, 0.06, 0.5, C('#F2C27A'), 0.03, 0.4)
            for sx in (-0.7, 0.7):
                for sz in (-0.4, 0.4):
                    box(objs, T(x + sx, 0.5, z + sz), 0.04, 0.5, 0.04, C('#5A5A66'), 0.02, 0.5)
            box(objs, T(x, 0.55, z + 0.9), 0.4, 0.05, 0.35, C('#4F8BFF'), 0.03, 0.5)

def set_park(objs):
    ground(objs, T(0, -0.5, 0) @ S(80, 0.5, 80), C('#6CC24A'), checker=2.0)
    ground(objs, T(2, 0.02, 0) @ S(1.2, 0.04, 40), C('#E3CFA0'))
    for i, (x, z, s) in enumerate([(-6, -6, 1.2), (5, -9, 1.1), (-9, 2, 1.0), (8, 1, 1.3), (-3, -14, 1.2), (7, -16, 1.0), (-12, -10, 1.3), (12, -6, 1.2)]):
        tree(objs, x, z, s, seed=100 + i)
    bush(objs, -1.5, 0, 1.4)
    # slide
    box(objs, T(6, 1.2, -4), 0.8, 0.08, 0.8, C('#FF4D6D'), 0.04, 0.7)
    for sx in (-0.7, 0.7):
        for sz in (-0.7, 0.7):
            cyl(objs, T(6 + sx, 0.6, -4 + sz) @ S(0.06, 0.6, 0.06), C('#4F8BFF'), 0.7)
    box(objs, T(6, 0.7, -2.2) @ RX(0.6), 0.5, 0.05, 1.3, C('#FFD23F'), 0.05, 0.9)

def set_bedroom(objs, closet_open=0.0, closet_glow=0.0):
    ground(objs, T(0, -0.1, 0) @ S(10, 0.1, 10), C('#8A6A9E'), gloss=0.2)
    wall = C('#5A6CB8')
    box(objs, T(0, 3.5, -4), 6, 3.5, 0.15, wall, 0.02, 0.1)
    box(objs, T(-5, 3.5, 0), 0.15, 3.5, 5, wall, 0.02, 0.1)
    box(objs, T(5, 3.5, 0), 0.15, 3.5, 5, wall, 0.02, 0.1)
    # window with moon
    box(objs, T(-1.5, 3.8, -3.85), 1.0, 0.9, 0.05, C('#FFFFFF'), 0.02, 0.2)
    box(objs, T(-1.5, 3.8, -3.8), 0.85, 0.75, 0.05, C('#1B2A5A'), 0.02, 0.9, emis=0.3)
    sph(objs, T(-1.2, 4.1, -3.75) @ S(0.25, 0.25, 0.05), C('#FFF4C2'), 0.2, 2.0, shadow=False)
    # bed
    box(objs, T(-2.6, 0.45, -1.6), 1.4, 0.45, 2.2, C('#7A4E2D'), 0.08, 0.4)
    box(objs, T(-2.6, 0.95, -1.6), 1.3, 0.12, 2.1, C('#F2F2F2'), 0.1, 0.3)
    box(objs, T(-2.6, 1.15, -0.6), 1.32, 0.12, 1.1, C('#FF7A2C'), 0.12, 0.3)
    box(objs, T(-2.6, 1.15, -3.2), 0.9, 0.18, 0.4, C('#FFFFFF'), 0.15, 0.3)
    box(objs, T(-2.6, 1.2, -3.85), 1.4, 1.2, 0.1, C('#7A4E2D'), 0.05, 0.4)
    # nightstand + lamp
    box(objs, T(-0.6, 0.5, -3.3), 0.45, 0.5, 0.4, C('#8B5A2B'), 0.05, 0.5)
    cyl(objs, T(-0.6, 1.2, -3.3) @ S(0.06, 0.2, 0.06), C('#EEEEEE'), 0.5)
    cone(objs, T(-0.6, 1.3, -3.3) @ S(0.3, 0.35, 0.3), C('#FFD9A0'), 0.3, 0.15)
    # closet on right
    cx = 3.0
    box(objs, T(cx, 2.4, -3.3), 1.5, 2.4, 0.6, C('#6B4A2E'), 0.06, 0.4)
    # inner glow panel
    box(objs, T(cx, 2.3, -2.72), 1.3, 2.15, 0.02, C('#7CFFB2'), 0.02, 0.2, emis=closet_glow * 3.0, shadow=False)
    # doors (hinged at outer edges)
    for s in (-1, 1):
        ang = closet_open * 1.1 * s
        M = T(cx + s * 1.35, 2.3, -2.68) @ RY(ang) @ T(-s * 0.66, 0, 0)
        box(objs, M, 0.66, 2.2, 0.06, C('#8B5A2B'), 0.04, 0.5)
        sph(objs, M @ T(-s * 0.5, 0, 0.08) @ S(0.06), C('#FFD24A'), 0.9)
    # rug
    cyl(objs, T(0.8, 0.02, 0.2) @ S(1.6, 0.02, 1.2), C('#FFB4C8'), 0.1)
