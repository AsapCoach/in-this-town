"""The cast: one shared, detailed version of every person and of Noodle (look upgrade 2026-12-21).

Episodes import it LAST in their imports:   from cast import *
Do NOT copy person()/human_head()/noodle() into scenes.py any more: change them here, so every episode keeps the same look.
Construction ideas (cuffs, hems, elbows/knees, badges) adapted from the MIT-licensed "roblox" kit in
github.com/artemnovitckii/claude-animation-skills (c) 2026 Artem Novitckii. The characters are our own.

CHARS options per person: shirt, pants, shoes, hair, hairstyle (braids short messy curly long pony bun none), face, scale,
  sleeve='long' (sleeve colour to the wrist), hoodie=True, stripe=colour, badge=(BADGE_STAR|BADGE_BOLT|BADGE_HEART), pack=colour,
  player=True (Milo only).
pose keys: aL,aR arm swing  sL,sR arm side  eL,eR elbow bend  lL,lR leg swing  kL,kR knee bend  yaw nod tilt lean roll bounce squash
  face  clap 0..1 (+clapup)  mitt  eyes (glowing in the dark)  bulb
"""
import math
from engine import *
from world import *
from faces import *

WHITE = C('#FFFFFF'); INK = C('#1E1E22'); FUR = C('#EDA558'); CREAM = C('#FFF3DC'); PINK = C('#FF6FA8')
MITT = C('#E23B3B')
BULBC = [C('#FF3B5C'), C('#FFD23F'), C('#3BA8FF'), C('#3BE07A'), C('#FF6FD8'), C('#FF9A3C')]
MUST = {ANGRY: ANGRY_M, SMUG: SMUG_M, VSHOCK: VSHOCK_M}

# small outfit details for the regulars (an episode can override them in CHARS)
STYLE = {'kid1': dict(stripe=C('#FFFFFF')), 'kid2': dict(badge=BADGE_HEART), 'kid3': dict(hoodie=True, badge=BADGE_BOLT),
         'zoe': dict(badge=BADGE_STAR), 'lil': dict(badge=BADGE_HEART), 'sis': dict(stripe=C('#C58BFF')), 'friend': dict(badge=BADGE_STAR, pack=C('#F2A33A')),
         'dan': dict(badge=BADGE_BOLT), 'girl': dict(badge=BADGE_STAR), 'crush': dict(badge=BADGE_HEART),
         'granny': dict(sleeve='long'), 'shush': dict(sleeve='long'), 'teacher': dict(sleeve='long'), 'mayor': dict(sleeve='long'),
         'baker': dict(sleeve='long'), 'flicker': dict(sleeve='long'), 'milo': dict(sleeve='long')}

def _dark(c, k=0.72): return tuple(x * k for x in c)
def _lite(c, k=0.25): return tuple(x + (1 - x) * k for x in c)

def feather(o, M, t, wig=0.0):
    for i in range(9):
        u = i / 8; a = 0.3 + 1.9 * u + 0.25 * math.sin(t * 7 + u * 3) * wig
        sph(o, M @ T(0.38 + 0.55 * math.sin(a) * (1 - 0.2 * u), 0.25 + 0.45 * math.cos(a), 0.05) @ S(0.17 - 0.06 * u, 0.12, 0.1), PINK, 0.3, 0.12)

def hair(o, Hd, d, t=0.0):
    hs = d['hairstyle']; hc = d['hair']
    if hs == 'braids': return player_head(o, Hd, hc, t, d.get('player'))
    if hs == 'none': return
    def cap(y=0.3): box(o, Hd @ T(0, y, -0.03), 0.4, 0.115, 0.375, hc, 0.11, 0.3)
    def backs(h=0.3): box(o, Hd @ T(0, 0.05, -0.315), 0.398, h, 0.085, hc, 0.08, 0.3)
    def sides(h=0.1):
        for s in (-1, 1): box(o, Hd @ T(s * 0.375, 0.17, -0.06), 0.035, h, 0.24, hc, 0.034, 0.3)
    if hs in ('messy', 'spiky'):
        cap(); backs(); sides()
        for x, y, z, a, b, k in ((-0.28, 0.36, 0.24, 0.7, 0.5, 1), (-0.1, 0.4, 0.29, 0.3, 0.6, 1.1), (0.1, 0.41, 0.28, -0.25, 0.6, 1.15), (0.28, 0.36, 0.23, -0.7, 0.5, 1),
                                 (-0.2, 0.45, 0.02, 0.45, 0, 1.2), (0.02, 0.48, 0.04, -0.1, 0.1, 1.3), (0.22, 0.45, 0.0, -0.5, 0, 1.2), (-0.1, 0.44, -0.2, 0.3, -0.5, 1.1), (0.14, 0.44, -0.2, -0.3, -0.5, 1.1)):
            box(o, Hd @ T(x, y, z) @ RZ(a) @ RX(b), 0.085 * k, 0.12 * k, 0.085 * k, hc, 0.07, 0.3)
    elif hs == 'curly':
        backs(0.24); cap(0.27)
        for i in range(20):
            a = i * 2.4; r = 0.36 * math.sqrt((i + 0.5) / 20)
            sph(o, Hd @ T(math.cos(a) * r, 0.44 - r * 0.35, math.sin(a) * r - 0.02) @ S(0.125), hc, 0.25)
        for s in (-1, 1):
            for z in (-0.2, 0.0): sph(o, Hd @ T(s * 0.38, 0.2, z) @ S(0.11), hc, 0.25)
    elif hs == 'short':
        cap(); backs(); sides()
        for i, x in enumerate((-0.27, -0.09, 0.09, 0.27)):        # soft fringe
            box(o, Hd @ T(x, 0.265 - 0.012 * (i % 2), 0.325) @ RZ(0.12 - 0.08 * i), 0.1, 0.075, 0.045, hc, 0.043, 0.3)
    elif hs in ('long', 'pony', 'bun'):
        cap(0.31); sides(0.13)
        for i, x in enumerate((-0.25, -0.02, 0.22)):              # swept fringe
            box(o, Hd @ T(x, 0.275, 0.325) @ RZ(0.28 - 0.1 * i), 0.15, 0.07, 0.048, hc, 0.046, 0.35)
        if hs == 'long':
            box(o, Hd @ T(0, -0.2, -0.31), 0.42, 0.56, 0.1, hc, 0.095, 0.35)
            for s in (-1, 1): box(o, Hd @ T(s * 0.4, -0.14, -0.04), 0.055, 0.44, 0.25, hc, 0.053, 0.35)
        elif hs == 'pony':
            backs(); P = Hd @ T(0, 0.2, -0.43) @ RX(0.5 + 0.13 * math.sin(t * 6))
            sph(o, P @ S(0.1, 0.1, 0.1), C('#FF4F8B'), 0.5)
            for j in range(4):
                P = P @ RX(-0.13 + 0.05 * math.sin(t * 6 - j))
                sph(o, P @ T(0, -0.13 - j * 0.13, 0) @ S(0.15 - 0.018 * abs(j - 1), 0.13, 0.13 - 0.018 * abs(j - 1)), hc, 0.35)
        else:
            backs(); sph(o, Hd @ T(0, 0.5, -0.12) @ S(0.19, 0.17, 0.19), hc, 0.35)
            tor(o, Hd @ T(0, 0.41, -0.12) @ S(0.12, 0.09, 0.12), _dark(hc), 0.4)

def human_head(o, Hd, name, face, t=0.0, wig=0.0, nose=False):
    d = CHARS[name]
    if d.get('mayor'): face = MUST.get(face, face)
    box(o, Hd, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    for s in (-1, 1):
        if d['hairstyle'] != 'long' and not d.get('mayor'): sph(o, Hd @ T(s * 0.37, -0.04, -0.02) @ S(0.045, 0.08, 0.065), _dark(SKIN, 0.93), 0.3)   # ears
    hair(o, Hd, d, t)
    if d.get('mayor'):
        cyl(o, Hd @ T(0, 0.38, 0) @ S(0.55, 0.035, 0.55), C('#1C1C22'), 0.6)
        cyl(o, Hd @ T(0, 0.75, 0) @ S(0.36, 0.36, 0.36), C('#1C1C22'), 0.6)
        cyl(o, Hd @ T(0, 0.5, 0) @ S(0.37, 0.07, 0.37), C('#7A1FD1'), 0.6)
        feather(o, Hd @ T(0, 0.5, 0), t, wig)
        for s in (-1, 1): sph(o, Hd @ T(s * 0.42, 0.0, 0) @ S(0.11, 0.2, 0.2), C('#D7263D'), 0.3)
        arc(o, Hd @ T(0, 0.0, -0.05), 0.46, C('#3A3A3A'))
    if nose: sph(o, Hd @ T(0, -0.04, 0.36) @ S(0.075, 0.065, 0.05), C('#FF3B3B'), 0.7, 0.25)

def ham_head(o, Hd, face=HAM, t=0.0): _ham(o, Hd @ T(0, -0.16, 0) @ S(0.68), face, t)

def draw_head(o, Hd, head, face, t=0.0, wig=0.0, nose=False):
    if head == 'ham': ham_head(o, Hd, HAMSHOUT if face in (VSHOCK, SHOCK, HAMSHOUT) else HAM, t)
    else: human_head(o, Hd, head, face, t, wig, nose)

def headband(o, Hd): box(o, Hd @ T(0, 0.2, 0), 0.413, 0.05, 0.392, WHITE, 0.045, 0.2)

def _torso(o, Tor, d, body):
    sh = d['shirt']
    box(o, Tor @ T(0, 0.48, 0), 0.45, 0.48, 0.26, sh, 0.1, 0.3)
    if d.get('player'): player_torso(o, Tor); return
    box(o, Tor @ T(0, 0.05, 0), 0.464, 0.06, 0.274, _dark(sh, 0.86) if not d.get('mayor') else C('#222226'), 0.05, 0.3)      # hem / belt
    if d.get('stripe') is not None:
        for y in (0.22, 0.42, 0.62, 0.8): box(o, Tor @ T(0, y, 0), 0.4535, 0.045, 0.2635, d['stripe'], 0.044, 0.3, shadow=False)
    if d.get('hoodie') or d.get('hood'):
        box(o, Tor @ T(0, 0.94, -0.2), 0.34, 0.13, 0.13, sh, 0.12, 0.25)
        for s in (-1, 1):
            box(o, Tor @ T(s * 0.21, 0.93, 0.12) @ RZ(-s * 0.35), 0.16, 0.06, 0.14, _dark(sh, 0.9), 0.055, 0.25)
            box(o, Tor @ T(s * 0.09, 0.74, 0.27), 0.014, 0.12, 0.012, WHITE, 0.012, 0.3); sph(o, Tor @ T(s * 0.09, 0.61, 0.275) @ S(0.024), WHITE, 0.3)
        box(o, Tor @ T(0, 0.24, 0.262), 0.25, 0.12, 0.03, _dark(sh, 0.93), 0.028, 0.25)
    else:
        for s in (-1, 1): box(o, Tor @ T(s * 0.1, 0.945, 0.2) @ RZ(s * 0.35), 0.12, 0.035, 0.07, _lite(sh), 0.033, 0.25)      # collar
    if d.get('badge') is not None:
        y = 0.45 if d.get('hoodie') else 0.55
        box(o, Tor @ T(0, y, 0.262), 0.16, 0.16, 0.008, sh, 0.004, 0.3, face=d['badge'], shadow=False)
    if d.get('pack') is not None:
        pk = d['pack']
        box(o, Tor @ T(0, 0.5, -0.4), 0.34, 0.38, 0.16, pk, 0.12, 0.3); box(o, Tor @ T(0, 0.34, -0.56), 0.25, 0.16, 0.05, _dark(pk, 0.88), 0.045, 0.3)
        for s in (-1, 1): box(o, Tor @ T(s * 0.32, 0.6, 0.0), 0.055, 0.37, 0.285, pk, 0.04, 0.3)
    if d.get('mayor'):
        box(o, Tor @ T(0, 0.55, 0.255), 0.09, 0.32, 0.02, C('#F2F2F2'), 0.02, 0.2)
        box(o, Tor @ T(0, 0.62, 0.28), 0.06, 0.22, 0.02, C('#B3202A'), 0.02, 0.5)
        for s in (-1, 1): box(o, Tor @ T(s * 0.17, 0.68, 0.265) @ RZ(-s * 0.2), 0.07, 0.24, 0.02, _dark(sh), 0.018, 0.3)
    if body == 'flicker':
        for i, (x, y) in enumerate(((-0.25, 0.75), (0.2, 0.6), (-0.1, 0.3), (0.3, 0.2), (0.0, 0.85), (-0.32, 0.15))):
            sph(o, Tor @ T(x, y, 0.27) @ S(0.045), BULBC[i % 6], 0.8, 1.4, shadow=False)
        box(o, Tor @ T(0, 0.9, 0.2), 0.2, 0.06, 0.08, C('#E23B3B'), 0.03, 0.6)
    if body == 'baker':
        box(o, Tor @ T(0, 0.3, 0.27), 0.36, 0.34, 0.02, WHITE, 0.018, 0.2)
        box(o, Tor @ T(0, 0.2, 0.292), 0.18, 0.1, 0.01, C('#E8EAF0'), 0.009, 0.2)
        box(o, Tor @ T(0, 0.86, 0.22), 0.2, 0.06, 0.07, C('#E23B3B'), 0.05, 0.3)
    if body in ('shush', 'granny', 'teacher'):
        for y in (0.3, 0.5, 0.7): sph(o, Tor @ T(0, y, 0.265) @ S(0.03, 0.03, 0.015), C('#FFE6A0'), 0.7)

def person(o, body, head, root, pose=None, t=0.0, wig=0.0, nose=False, head_off=None):
    """character with the body of `body` and the head of `head` ('ham' = hamster head). Returns the head matrix."""
    d = {**STYLE.get(body, {}), **CHARS[body]}; p = pose or {}
    R = root @ T(0, p.get('bounce', 0.0), 0) @ S(d.get('scale', 1.0))
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    for side, key, kk_ in ((-1, 'lL', 'kL'), (1, 'lR', 'kR')):
        a = p.get(key, 0.0); kb = p.get(kk_, 0.9 * max(0.0, a))
        L = R @ T(side * 0.22, 0.92, 0) @ RX(a)
        box(o, L @ T(0, -0.23, 0), 0.202, 0.27, 0.225, d['pants'], 0.08, 0.25)
        N = L @ T(0, -0.46, 0) @ RX(kb)
        box(o, N @ T(0, -0.17, 0), 0.198, 0.25, 0.22, d['pants'], 0.08, 0.25)
        box(o, N @ T(0, -0.29, 0), 0.212, 0.035, 0.234, _dark(d['pants'], 0.88), 0.032, 0.25)      # trouser cuff
        box(o, N @ T(0, -0.37, 0.035), 0.215, 0.085, 0.265, d['shoes'], 0.07, 0.4)
        if d.get('player'): player_leg(o, N, d['shoes'])
        else: box(o, N @ T(0, -0.437, 0.035), 0.222, 0.024, 0.274, WHITE if d['shoes'] != WHITE else C('#D9DEE8'), 0.02, 0.3)
    Tor = R @ T(0, 0.92, 0) @ RX(p.get('lean', 0.0)) @ RZ(p.get('roll', 0.0))
    _torso(o, Tor, d, body)
    mitt = p.get('mitt', False); long_ = d.get('sleeve') == 'long' or d.get('hoodie') or d.get('hood')
    slv = d['shirt'] if not d.get('player') else C('#1F1F26')
    for side, ka, ks, ke in ((-1, 'aL', 'sL', 'eL'), (1, 'aR', 'sR', 'eR')):
        if 'clap' in p:
            c_ = p['clap']; yi = 0.12 + (0.34 if mitt else 0.46) * c_
            A = Tor @ T(side * 0.63, 0.88, 0) @ RY(-side * yi) @ RX(-1.25 - 1.3 * p.get('clapup', 0.0)); eb = 0.0
        else:
            A = Tor @ T(side * 0.63, 0.88, 0) @ RZ(side * p.get(ks, 0.05)) @ RX(p.get(ka, 0.0)); eb = p.get(ke, 0.16)
        box(o, A @ T(0, -0.23, 0), 0.178, 0.27, 0.2, slv, 0.09, 0.3)
        E = A @ T(0, -0.46, 0) @ RX(-eb)
        if long_:
            box(o, E @ T(0, -0.13, 0), 0.17, 0.23, 0.19, slv, 0.08, 0.3)
            box(o, E @ T(0, -0.31, 0), 0.181, 0.045, 0.2, _dark(slv, 0.85) if not d.get('player') else C('#2C2C35'), 0.04, 0.35)
            box(o, E @ T(0, -0.42, 0), 0.15, 0.12, 0.165, SKIN, 0.09, 0.3)
        else:
            box(o, A @ T(0, -0.45, 0), 0.187, 0.045, 0.209, _dark(slv, 0.86) if d.get('stripe') is None else d['stripe'], 0.04, 0.3)
            box(o, E @ T(0, -0.25, 0), 0.155, 0.29, 0.17, SKIN, 0.085, 0.3)
        if mitt:
            box(o, E @ T(0, -0.5, 0), 0.25, 0.26, 0.24, MITT, 0.14, 0.3); box(o, E @ T(0, -0.27, 0), 0.22, 0.06, 0.22, WHITE, 0.05, 0.2)
            box(o, E @ T(side * -0.24, -0.45, 0.08), 0.07, 0.12, 0.09, MITT, 0.05, 0.3)
        else:
            sph(o, E @ T(-side * 0.13, -0.41, 0.07) @ S(0.055, 0.085, 0.06), SKIN, 0.3)            # thumb
            if d.get('player') and side == 1: player_wrist(o, E @ T(0, 0.05, 0))
    sph(o, Tor @ T(0, 0.97, 0) @ S(0.2, 0.1, 0.18), _dark(SKIN, 0.9), 0.2)                         # neck
    Hd = Tor @ T(0, 0.98, 0) @ RY(p.get('yaw', 0.0)) @ RX(p.get('nod', 0.0)) @ RZ(p.get('tilt', 0.0)) @ T(0, 0.34, 0)
    if head_off is not None: Hd = Hd @ head_off
    draw_head(o, Hd, head, p.get('face', CHARS[head]['face'] if head != 'ham' else HAM), t, wig, nose)
    if body == 'baker':
        cyl(o, Hd @ T(0, 0.5, 0) @ S(0.33, 0.15, 0.33), WHITE, 0.2)
        for i in range(6): sph(o, Hd @ T(0.24 * math.cos(i * 1.047), 0.78, 0.24 * math.sin(i * 1.047)) @ S(0.21, 0.19, 0.21), WHITE, 0.2)
        sph(o, Hd @ T(0, 0.88, 0) @ S(0.27, 0.19, 0.27), WHITE, 0.2)
    if body == 'flicker':
        bl = p.get('bulb', 1.0)
        cyl(o, Hd @ T(0, 0.48, 0) @ S(0.18, 0.12, 0.18), C('#9A9AA8'), 0.9)
        sph(o, Hd @ T(0, 0.92, 0) @ S(0.4, 0.42, 0.4), C('#FFF1A8') if bl > 0.05 else C('#8A8A70'), 0.9, 2.2 * bl, shadow=False)
    if body == 'granny':
        for sx in (-1, 1): ring(o, Hd @ T(sx * 0.145, 0.03, 0.352), 0.095, C('#8A5AC8'), 0.013)
        box(o, Hd @ T(0, 0.04, 0.355), 0.05, 0.011, 0.008, C('#8A5AC8'), 0.006, 0.4)
    if body == 'dan': headband(o, Hd)
    if p.get('eyes'):
        bl = 1.0 if (t * 0.7 + p.get('ph', 0)) % 1 > 0.06 else 0.15
        for sx in (-1, 1): sph(o, Hd @ T(sx * 0.13, 0.06, 0.35) @ S(0.07, 0.1 * bl, 0.02), WHITE, 0.3, 2.2, shadow=False)
    return Hd

def ring(o, M, r, col, w=0.015, n=18, emis=0.0):
    """thin upright ring facing +z (glasses, halos)"""
    for i in range(n):
        a = i * 2 * math.pi / n
        box(o, M @ T(r * math.cos(a), r * math.sin(a), 0) @ RZ(a), w, r * math.pi / n * 1.25, w, col, w * 0.9, 0.5, emis, shadow=False)

def _ham(o, B, face, t=0.0, aw=0.0, body=True):
    box(o, B, 0.34, 0.3, 0.3, FUR, 0.2, 0.25, face=face)
    sph(o, B @ T(0, -0.225, 0.03) @ S(0.255, 0.115, 0.275), CREAM, 0.2)                             # soft belly
    for s in (-1, 1):
        sph(o, B @ T(s * 0.225, 0.29, -0.02) @ RZ(-s * 0.3) @ S(0.115, 0.115, 0.065), FUR, 0.25)
        sph(o, B @ T(s * 0.225, 0.29, 0.025) @ RZ(-s * 0.3) @ S(0.07, 0.07, 0.035), C('#FF9FB0'), 0.25)
        box(o, B @ T(s * 0.365, 0.05, 0), 0.05, 0.135, 0.125, C('#FF4D8D'), 0.048, 0.5)              # headphones
        box(o, B @ T(s * 0.415, 0.05, 0), 0.018, 0.085, 0.08, C('#FFD0E0'), 0.017, 0.5)
    for x, a in ((-0.05, 0.45), (0.0, 0.0), (0.05, -0.45)):                                           # fluffy tuft
        sph(o, B @ T(x, 0.31, 0.07) @ RZ(a) @ T(0, 0.05, 0) @ S(0.03, 0.075, 0.03), _lite(FUR, 0.12), 0.2)
    arc(o, B @ T(0, 0.05, -0.03), 0.4, C('#3A3A46'))

def noodle(o, root, pose=None, head='ham', t=0.0, wig=0.0):
    p = pose or {}
    R = root @ T(0, p.get('bounce', 0), 0) @ S(p.get('scale', 1.0))
    sq = p.get('squash', 1.0)
    if sq != 1.0: R = R @ S(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))
    B = R @ T(0, 0.33, 0); aw = p.get('arms', 0.0)
    if head == 'ham': _ham(o, B, p.get('face', HAM), t)
    else:
        box(o, B @ T(0, -0.06, 0), 0.32, 0.24, 0.28, FUR, 0.2, 0.3)
        human_head(o, B @ T(0, 0.18 + 0.34 * 0.62, 0) @ S(0.62), head, p.get('face', ANGRY), t, wig)
    sph(o, B @ T(0, -0.2, -0.3) @ S(0.06), CREAM, 0.2)                                                # tail
    for s in (-1, 1):
        sph(o, B @ T(s * (0.29 + 0.13 * aw), -0.15 + aw * 0.38, 0.2) @ RZ(s * (0.5 + aw)) @ S(0.065, 0.095, 0.065), CREAM, 0.25)
        sph(o, B @ T(s * 0.15, -0.3, 0.15) @ S(0.095, 0.055, 0.13), CREAM, 0.25)
    return B
