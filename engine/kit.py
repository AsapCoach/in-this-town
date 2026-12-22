"""Shot kit (2026-12-22): camera/timing helpers, a full bright town and cheap big crowds, so scenes.py stays short.
   from kit import *      (after cast)
bright_town(o, winter=True)   colourful street: lawns, houses close to the road, lamps, hedges. Never an empty white frame.
crowd(o, spots, t, ...)       25-60 people for ~8 boxes each (full person() costs ~60).
grid(...)                     spots for crowd().
"""
import math, random
import numpy as np
from engine import *
from world import *
from faces import *
from cast import *

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ramp(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def pulse(t, at, dur=0.25):
    d = t - at
    return 0.0 if d < 0 or d > dur else math.sin(math.pi * d / dur)
def cam(e0, g0, e1=None, g1=None, k=0.0, fov=45, t=0.0, shake=0.0, roll=0.0, sway=1.0):
    e1 = e1 or e0; g1 = g1 or g0
    eye = np.array(e0, 'f4') * (1 - k) + np.array(e1, 'f4') * k; tgt = np.array(g0, 'f4') * (1 - k) + np.array(g1, 'f4') * k
    eye = eye + np.array([math.sin(t * 0.9) * 0.05, math.sin(t * 1.3 + 1) * 0.04, 0], 'f4') * sway
    if shake:
        r = random.Random(int(t * 30) * 7 + 1); j = np.array([r.uniform(-1, 1) for _ in range(3)], 'f4') * shake
        eye = eye + j; tgt = tgt + j * 0.6
    return dict(eye=tuple(float(x) for x in eye), tgt=tuple(float(x) for x in tgt), fov=fov, roll=roll)
def close(p, d0, d1, k, t, h=2.2, yaw=0.0, up=0.15, fov=40, shake=0.0, roll=0.0):
    """close-up on the head of somebody standing at p (x,z) looking to angle yaw"""
    s, c = math.sin(yaw), math.cos(yaw)
    f = lambda d: (p[0] + s * d, h + up, p[1] + c * d)
    return cam(f(d0), (p[0], h - 0.12, p[1]), f(d1), (p[0], h - 0.12, p[1]), k, fov=fov, t=t, shake=shake, roll=roll)
def walk(t, sp=8.0, amp=0.6):
    s = math.sin(t * sp)
    return dict(lL=s * amp, lR=-s * amp, aL=-s * amp * 0.8, aR=s * amp * 0.8, bounce=abs(math.cos(t * sp)) * 0.07)
def idle(t, ph=0.0):
    return dict(aL=math.sin(t * 1.6 + ph) * 0.05, aR=-math.sin(t * 1.6 + ph) * 0.05, tilt=math.sin(t * 0.8 + ph) * 0.04, squash=1 + math.sin(t * 2.2 + ph) * 0.008, sL=0.08, sR=0.08)
def dance(t, ph=0.0, face=GRIN):
    return dict(aL=-2.6 + 0.4 * math.sin(t * 9 + ph), aR=-2.6 - 0.4 * math.sin(t * 9 + ph), sL=0.3, sR=0.3, bounce=0.14 * abs(math.sin(t * 9 + ph)), tilt=0.12 * math.sin(t * 4.5 + ph), face=face)
def talking(t, a, b, rate=5.5): return a <= t <= b and math.sin(t * rate * 6.28) > -0.3
def finder(WORDS):
    def at(word, after=0.0):
        w0 = word.lower().strip('.,!?"\'')
        for w, a, b in WORDS:
            if a >= after - 1e-6 and w.lower().strip('.,!?"\'').startswith(w0): return a
        raise SystemExit(f'word {word!r} not found after {after:.2f}s')     # never place a cut on a wrong time silently
    return at

LAWN = '#6CC24A'
def pine_tree(o, x, z, s=1.0, snow=True):
    cyl(o, T(x, 0.4 * s, z) @ S(0.22 * s, 0.4 * s, 0.22 * s), C('#6B4226'), 0.2)
    for h, r in ((1.0, 1.25), (1.9, 0.98), (2.7, 0.68)):
        cone(o, T(x, h * s, z) @ S(r * s, 1.2 * s, r * s), C('#2F9E57'), 0.3)
        if snow: cone(o, T(x, (h + 0.72) * s, z) @ S(r * 0.42 * s, 0.5 * s, r * 0.42 * s), C('#FFFFFF'), 0.3)
def bright_town(o, winter=True, depth=5, near=1):
    """street along z (camera looks towards -z). Snow only on roofs, hedges and trees; the lawns stay green."""
    ground(o, T(0, -0.5, 0) @ S(80, 0.5, 80), C(LAWN), checker=2.0)
    ground(o, T(0, 0.02, 0) @ S(3.4, 0.05, 80), C('#59606E'))
    for k in range(-9, 8): ground(o, T(0, 0.08, k * 3.2) @ S(0.12, 0.01, 0.8), C('#F4F4F4'))
    for s in (-1, 1): ground(o, T(s * 4.2, 0.08, 0) @ S(0.85, 0.1, 80), C('#DDD6C8'))
    for k in range(-depth, near + 1):
        for s in (-1, 1):
            wc, rc = HOUSE_COLS[(k * 3 + (s > 0) * 2) % 6]
            house(o, s * 7.3, k * 5.6, C(wc), C(rc), ry=-s * math.pi / 2, w=4.0, h=3.4, d=3.4)
            if winter:
                M = T(s * 7.3, 0, k * 5.6) @ RY(-s * math.pi / 2)
                for q in (-1, 1): box(o, M @ T(q * 1.15, 3.4 + 0.78, 0) @ RZ(-q * 0.6), 1.2, 0.07, 1.98, C('#FFFFFF'), 0.06, 0.2)
                pine_tree(o, s * 5.7, k * 5.6 + 2.8, 0.95)
            else: tree(o, s * 5.7, k * 5.6 + 2.8, 0.75, seed=k * 7 + s)
            if k % 2 == 0: lamp(o, s * 4.75, k * 5.6 - 1.2)
    box(o, T(0, 2.6, -depth * 5.6 - 6), 5.5, 2.6, 1.5, C('#F2E3C6'), 0.06, 0.2)                  # town hall closes the street
    Z = -depth * 5.6 - 6
    for q in (-1, 1): box(o, T(q * 2.75, 5.35, Z) @ RZ(-q * 0.42), 3.1, 0.16, 1.8, C('#C0392B') if not winter else C('#FFFFFF'), 0.1, 0.3)
    box(o, T(0, 5.6, Z), 2.6, 0.7, 1.4, C('#F2E3C6'), 0.06, 0.2)
    box(o, T(0, 7.0, Z), 1.15, 1.5, 1.1, C('#F7EBD2'), 0.06, 0.2); cone(o, T(0, 8.5, Z) @ S(1.75, 2.0, 1.75), C('#C0392B'), 0.3)      # clock tower
    cyl(o, T(0, 7.3, Z + 1.12) @ RX(math.pi / 2) @ S(0.8, 0.06, 0.8), C('#FFFFFF'), 0.4); box(o, T(0, 7.55, Z + 1.2), 0.05, 0.3, 0.03, C('#1E1E22'), 0.02); box(o, T(0.18, 7.3, Z + 1.2), 0.24, 0.05, 0.03, C('#1E1E22'), 0.02)
    for x in (-4.2, -2.6, 2.6, 4.2):
        for y in (1.6, 3.7): box(o, T(x, y, Z + 1.52), 0.5, 0.62, 0.05, C('#FFFFFF'), 0.03, 0.3); box(o, T(x, y, Z + 1.56), 0.4, 0.52, 0.04, C('#8FD0FF'), 0.02, 0.8, 0.3)
    box(o, T(0, 1.3, Z + 1.54), 0.9, 1.3, 0.06, C('#8B4A2B'), 0.04, 0.4)

# ---------------- crowds
_SH = ['#E8453C', '#3B7BE2', '#FFC21A', '#35B862', '#FF6FA8', '#8A5CF0', '#2CC4C4', '#F28C38', '#F4F4F6', '#6BD15A']
_PA = ['#2E3A5A', '#4A4A55', '#7A4D2E', '#24242E', '#3F6FB0']
_HA = ['#4A2E1A', '#1E1E26', '#C7652C', '#F2D16B', '#6B3E1F', '#E4E4EA', '#8E2E4C']
def grid(nx, nz, dx=1.55, dz=1.5, x0=0.0, z0=0.0, jitter=0.25, seed=1):
    r = random.Random(seed)
    return [(x0 + (i - (nx - 1) / 2) * dx + (dx / 2 if j % 2 else 0) + r.uniform(-jitter, jitter), z0 - j * dz + r.uniform(-jitter, jitter)) for j in range(nz) for i in range(nx)]
def mini(o, x, z, i, t, yaw=0.0, face=HAPPY, arms=0.0, jump=0.0, nod=0.0, lean=0.0, tilt=0.0, y=0.0):
    r = random.Random(i * 31 + 7); sh, pa, ha = C(r.choice(_SH)), C(r.choice(_PA)), C(r.choice(_HA)); s = r.uniform(0.94, 1.1)
    R = T(x, y + jump, z) @ RY(yaw) @ S(s); sw = 0.12 * math.sin(t * 3 + i)
    for q in (-1, 1):
        box(o, R @ T(q * 0.22, 0.46, 0), 0.2, 0.46, 0.22, pa, 0.08, 0.25)
        a = -2.75 * arms + sw * (1 - arms)
        box(o, R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a) @ T(0, -0.28, 0), 0.178, 0.3, 0.2, sh, 0.09, 0.3)
        box(o, R @ T(q * 0.63, 1.8, 0) @ RZ(q * (0.06 + 0.2 * arms)) @ RX(a) @ T(0, -0.7, 0), 0.155, 0.18, 0.17, SKIN, 0.085, 0.3)
    To = R @ T(0, 0.92, 0) @ RX(lean)
    box(o, To @ T(0, 0.48, 0), 0.45, 0.48, 0.26, sh, 0.1, 0.3)
    H = To @ T(0, 0.98, 0) @ RX(nod) @ RZ(tilt) @ T(0, 0.34, 0)
    box(o, H, 0.37, 0.34, 0.34, SKIN, 0.15, 0.35, face=face)
    box(o, H @ T(0, 0.3, -0.03), 0.4, 0.115, 0.375, ha, 0.11, 0.3); box(o, H @ T(0, 0.05, -0.315), 0.398, 0.3, 0.085, ha, 0.08, 0.3)
    if i % 3 == 0:
        box(o, H @ T(0, -0.2, -0.31), 0.42, 0.5, 0.1, ha, 0.095, 0.35)
def crowd(o, spots, t, fn=None, face=HAPPY, yaw=0.0, seed=0, **kw):
    """fn(i, x, z) -> dict of mini() options per person (face, yaw, arms, jump, nod...)"""
    for i, (x, z) in enumerate(spots):
        d = dict(face=face, yaw=yaw, **kw)
        if fn: d.update(fn(i, x, z) or {})
        mini(o, x, z, i + seed, t, **d)
def rayburst(o, p, t, t0, col=None, s=1.0, dur=0.3):
    d = t - t0
    if d < 0 or d > dur: return
    k = d / dur
    for i in range(10):
        a = i * math.pi / 5; r = (0.5 + 1.0 * eout(k)) * s
        box(o, T(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]) @ RZ(a), 0.2 * s * (1 - k), 0.035 * s, 0.01, col or C('#FFF6C8'), 0.01, 0.2, 2.2, shadow=False)
HELLY = {'sat': 0.12, 'expo': 0.72, 'vig': 1.6, 'nopunch': True}
