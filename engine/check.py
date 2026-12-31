"""Quality gate before rendering (2026-12-22).  EP=episodes/epNNN python3 engine/check.py
Built from our own TikTok retention curves (21 videos): 29 % are gone after 1 s, 66 % after 5 s. Exit code 1 = fix the FAIL lines first."""
import os, sys, re
import numpy as np
EP = os.environ['EP']; sys.path.insert(0, EP); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bad = 0
def rule(ok, txt, warn=False):
    global bad
    print(('ok   ' if ok else 'WARN ' if warn else 'FAIL ') + txt); bad += (not ok and not warn)
L = [l.strip() for l in open(os.path.join(EP, 'narration.txt')) if l.strip()]
from words import WORDS, VO_END
import render as R
SC = R.SC; SCN = SC.SCENES; N = [w.lower().strip('.,!?"\'') for w, _, _ in WORDS]
# --- story and owner rules
for m in ('{huss}', '{patryk}', '{papa_fritas}', '{helly}'): rule(L.count(m) == 1, f'{m} exactly once (found {L.count(m)})')
rule(sum(l.startswith('[noodle]') for l in L) >= 2, 'at least 2 [noodle] lines')
rule(sum(bool(re.match(r'\[(excited|angry|loud|sad|whisper|suspense|confused|neutral)\]', l)) for l in L) >= 8, 'at least 8 emotion tags')
# 2026-12-28: in ep26-37 {huss} sat at 11-15 s right after the montage, and 30 % of the viewers still there left within 5 s of it
# (median -8.5 points in 5 s, vs -1 point from 25 to 30 s). Put it inside the story at 25 s or later, never right after the montage.
HUSS_MIN = 25
rule(WORDS[N.index('huss')][1] >= HUSS_MIN if 'huss' in N else False,
     f'{{huss}} at {HUSS_MIN} s or later, inside the story ({WORDS[N.index("huss")][1]:.1f} s)' if 'huss' in N else '{huss} missing')
# 2026-12-31: ep38-46 all open with the same roll call (Grandma -> the baker -> the mailman -> "So nobody ... Ever.") and lose more
# between 3 s and 10 s than ep26-37 (median 45 -> 28 % vs 48.5 -> 34 %). Returning viewers recognise the template, and YouTube's
# inauthentic-content policy targets templated storylines. The roll call (lines 2-8) may use at most ONE of the stock townsfolk that
# any of the last 3 episodes used there, and must not repeat the "nobody ... ever" line.
STOCK = ('grandma', 'baker', 'mailman', 'granny', 'grandpa', 'dan', 'teacher', 'dog')
def _roll(lines): return {w for w in STOCK if re.search(r'\b' + w + r'\b', ' '.join(lines[1:8]).lower())}
def _nobody(lines): return any(re.search(r'\bnobody\b.*\bever\b', l.lower()) for l in lines[1:8])
_num = int(re.sub(r'\D', '', os.path.basename(os.path.normpath(EP))) or 0); _root = os.path.dirname(os.path.normpath(EP))
_prev = []
for k in range(_num - 1, max(0, _num - 4), -1):
    p = os.path.join(_root, f'ep{k:03d}', 'narration.txt')
    if os.path.exists(p): _prev.append((k, [l.strip() for l in open(p) if l.strip()]))
_mine = _roll(L); _shared = {k: sorted(_mine & _roll(pl)) for k, pl in _prev}
rule(all(len(s) <= 1 for s in _shared.values()), f'roll call is new: townsfolk {sorted(_mine)}; shared with last 3 eps {_shared} (max 1 each)')
rule(not (_nobody(L) and any(_nobody(pl) for _, pl in _prev)), 'no "nobody ... ever" line in the roll call when one of the last 3 eps had it')
# 2026-12-31: {papa_fritas} at ~57 s loses 38 % of the viewers still there within 5 s (ep38-46); full watches fell 7.2 -> 4.5 %.
# Put it on the big happy beat around 48-52 s and keep the last stretch to one fast beat (backfire + Noodle + loop line).
if 'papa' in N: rule(WORDS[N.index('papa')][1] <= 54, f"{{papa_fritas}} by 54 s, on the happy beat ({WORDS[N.index('papa')][1]:.1f} s)", warn=True)
first = next(b for w, a, b in WORDS if w.rstrip('"').endswith(('.', '!', '?')))
rule(first <= 3.2, f'rule fully said by 3.2 s ({first:.1f})')
# --- pacing
T = SCN[-1][1]; rule(62 <= T <= 70, f'length 62-70 s ({T:.1f})')
D = [b - a for a, b, _ in SCN]; rule(len(SCN) >= T / 1.75, f'{len(SCN)} shots, average {T / len(SCN):.2f} s (max 1.75)')
long_ = [(round(a, 1), round(b - a, 2)) for a, b, f in SCN if b - a > 2.8]; rule(not long_, f'no shot over 2.8 s {long_}')
rule(sum(a < 4.0 for a, _, _ in SCN) >= 3, 'at least 3 shots in the first 4 s')
gap = sum(max(0, WORDS[i + 1][1] - WORDS[i][2] - 0.05) for i in range(len(WORDS) - 1)); rule(gap <= 0.16 * T, f'silence {gap:.1f} s (max 16 %)')
rule(not getattr(SC, 'ENDCARD', False), 'no end card (last shot loops into line 1)')
rule(bool(getattr(SC, 'HOOK', None)), "HOOK = ['...', '...'] text on the first frame")
# 2026-12-24: ep22-25 still lose 12-21 points between 1 s and 2 s while frame 1 only shows Milo posing; the first SPLAT/receipt/
# empty tree came in shot 2 (~1.2 s). Show the rule's CONSEQUENCE happening in shot 1 and hit the rule motif SFX at the same time.
# scenes.py sets FIRST_HIT = <seconds> (when it is seen and heard); audio.py fires motif() at Z.FIRST_HIT.
fh = getattr(SC, 'FIRST_HIT', None)
if fh is None: rule(False, 'FIRST_HIT = <s> in scenes.py: the rule visibly + audibly hits someone in shot 1 (target <= 0.5 s)', warn=True)
else: rule(fh <= 0.6 and fh < SCN[0][1], f'FIRST_HIT {fh:.2f} s: rule consequence seen + heard inside shot 1, by 0.6 s')
# --- what the viewer really sees in the first 3 s
from engine import *; import world as Wd; from faces import make_atlas
e = Engine(samples=1) if not os.environ.get('MS') else Engine(); Wd.init(e); e.set_faces(make_atlas())
def look(t):
    a, b, fn = next(s for s in SCN if s[0] <= t < s[1]); objs, cam, env, post = fn(t)
    VP = persp(cam.get('fov', 45), W / H, .2, 400) @ lookat(cam['eye'], cam['tgt']); n = 0; big = 0
    for o in objs:
        if o.face < 0 or o.mesh[0] != 'rb' or 26 <= o.face <= 28 or o.face == 16: continue
        if (np.array(cam['eye']) - o.M[:3, 3]) @ o.M[:3, 2] <= 0: continue            # looks away
        p = [VP @ o.M @ np.array([x, y, o.mesh[3], 1]) for x, y in ((0, -o.mesh[2]), (0, o.mesh[2]))]
        if p[0][3] <= 0: continue
        q = [v[:2] / v[3] for v in p]
        if abs(q[0][0]) < .95 and abs(q[0][1]) < .95: n += 1; big = max(big, abs(q[1][1] - q[0][1]) / 2)
    im = np.frombuffer(e.render(objs, cam, env, (), post), np.uint8).reshape(H, W, 3)[:, :, :].astype(np.float32).mean(2)
    c = im[:H // 60 * 60, :W // 60 * 60].reshape(H // 60, 60, W // 60, 60); return n, big, float((c.std((1, 3)) < 2.5).mean())
for t in (0.0, 0.5, 1.0, 2.0, 3.0):
    n, big, empty = look(t); print(f'     t={t:.1f}s faces {n}, biggest {big * 100:.0f} % of height, empty area {empty * 100:.0f} %')
    if t == 0: rule(n >= 3 and big >= .10, 'frame 1: at least 3 faces, one of them at least 10 % of the height')
    rule(empty <= .5, f't={t}: at most 50 % empty area')
print('RESULT:', 'PASS' if not bad else f'{bad} problems'); sys.exit(bool(bad))
