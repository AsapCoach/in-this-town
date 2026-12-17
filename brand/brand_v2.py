import sys, math, importlib.util, numpy as np, cv2, cairocffi as cairo
R='/home/claude/in-this-town'
sys.path.insert(0, R+'/engine')
import engine as EN
which = sys.argv[1]
if which == 'avatar': EN.W, EN.H = 1080, 1080
else: EN.W, EN.H = 2560, 1440
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
e = EN.Engine(); import world as Wd; Wd.init(e)
from faces import *
e.set_faces(make_atlas())
E5 = load('e5', R+'/episodes/ep005/scenes.py')
E4 = load('e4', R+'/episodes/ep004/scenes.py')
from world import *

def balloons(o, x, y, z, n=4):
    cols = [C('#FF4D6D'), C('#FFD23F'), C('#3BCEAC'), C('#4F8BFF'), C('#B45CFF')]
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.45
        bx, by = x + math.sin(a) * 0.9, y + 1.6 + math.cos(a) * 0.5
        sph(o, T(bx, by, z) @ S(0.42, 0.5, 0.42), cols[i % 5], 0.9)
        box(o, T((x + bx) / 2, (y + by) / 2 - 0.2, z) @ RZ(-a * 0.8), 0.01, (by - y) / 2, 0.01, C('#EEEEEE'), 0.005, 0.2, shadow=False)

if which == 'avatar':
    o = []; set_street(o, cars=False)
    character(o, 'milo', T(0, 0.1, 3), {'face': GRIN, 'aR': -0.3, 'aL': -0.3, 'sR': 0.25, 'sL': 0.25, 'tilt': 0.05})
    hamster(o, T(0.0, 2.86, 3.0) @ S(0.8), {'face': HAMSHOUT, 'arms': 1.0})
    cam = dict(eye=(0.0, 2.75, 7.4), tgt=(0.0, 2.6, 3.0), fov=36)
    b = e.render(o, cam, ENV_GOLD, (), {'vig': 0.6})
    im = np.frombuffer(b, np.uint8).reshape(EN.H, EN.W, 3)[::-1].copy()
else:
    o = []; set_street(o, cars=False)
    # left group: Milo + Noodle, grumpy kid with snow cloud (ep5), balloons (ep2)
    character(o, 'kid1', T(-5.4, 0.1, 8.0) @ RY(0.3), {'face': SAD})
    E5.cloud(o, (-5.4, 3.55, 8.0), 0.75)
    E5.flakes(o, (-5.4, 3.55, 8.0), 3.0, 0.75, 16, 1, 0.1)
    character(o, 'milo', T(-3.8, 0.1, 8.6) @ RY(0.3), {'face': GRIN, 'aR': -2.7, 'sR': 0.5})
    hamster(o, T(-2.7, 0.1, 9.4) @ RY(0.1), {'face': HAMSHOUT, 'arms': 1.0})
    # right group: friend with lie balloons (ep2), mayor (ep4) + alarm clock
    character(o, 'kid2', T(3.7, 0.1, 8.6) @ RY(-0.3), {'face': SHOCK, 'aL': -2.8, 'sL': 0.2})
    balloons(o, 3.1, 2.6, 8.6)
    character(o, 'mayor', T(5.4, 0.1, 7.8) @ RY(-0.35), {'face': SMUG, 'aL': -1.0, 'sL': -0.5})
    E4.alarm_clock(o, T(6.6, 0, 9.2) @ RY(-0.5) @ S(0.3), 0.0, 1.0)
    cam = dict(eye=(0, 2.0, 21.0), tgt=(0, 2.2, 8.0), fov=33)
    b = e.render(o, cam, ENV_GOLD, (), {'vig': 0.6})
    im = np.frombuffer(b, np.uint8).reshape(EN.H, EN.W, 3)[::-1].copy()
    h, w = im.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    for txt, size, y, col, sw in [('In This Town...', 165, 700, (1, 0.84, 0.1), 13), ('New animated story 3x a day', 60, 800, (1, 1, 1), 7)]:
        c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        xb, yb, tw, th, _, _ = c.text_extents(txt)
        c.move_to(w / 2 - tw / 2 - xb, y); c.text_path(txt)
        c.set_source_rgb(0, 0, 0); c.set_line_width(sw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgb(*col); c.fill()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32)
    al = a[:, :, 3:4] / 255; rgb = a[:, :, [2, 1, 0]]
    im = (im * (1 - al) + rgb).clip(0, 255).astype(np.uint8)
cv2.imwrite(f'/home/claude/in-this-town/brand/v2_{which}.png', im[:, :, ::-1])
