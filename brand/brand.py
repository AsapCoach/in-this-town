import sys, math, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/in-this-town/engine')
import engine as EN
def render(w, h, fn):
    EN.W, EN.H = w, h
    e = EN.Engine(); import world as Wd; Wd.init(e)
    from faces import make_atlas; e.set_faces(make_atlas())
    objs, cam, env = fn(Wd)
    b = e.render(objs, cam, env, (), {'vig': 0.7})
    return np.frombuffer(b, np.uint8).reshape(h, w, 3)[::-1].copy()

def avatar(Wd):
    from world import character, hamster, note, kazoo, set_street, T, RY, S, C, ENV_GOLD
    from faces import GRIN, HAMSHOUT
    o = []; set_street(o)
    character(o, 'milo', T(0, 0.1, 3), {'face': GRIN, 'aR': -2.5, 'sR': 0.5, 'tilt': 0.08})
    hamster(o, T(0, 2.98, 3.0) @ S(0.85), {'face': HAMSHOUT, 'arms': 1.0})
    kazoo(o, T(0.95, 2.3, 3.5) @ RY(-0.5) @ S(0.6))
    for i, (x, y) in enumerate([(-1.1, 3.9), (1.1, 4.1), (-0.8, 2.6)]):
        note(o, T(x, y, 3.0) @ S(0.55), C(['#FFC21A', '#FF6FB5', '#3FA9FF'][i]))
    return o, dict(eye=(0, 2.9, 6.4), tgt=(0, 2.85, 3), fov=40), ENV_GOLD

def banner(Wd):
    from world import character, hamster, note, set_street, T, RY, S, C, ENV_GOLD
    from faces import GRIN, HAM, SMUG
    o = []; set_street(o, cars=False)
    character(o, 'milo', T(-3.2, 0.1, 4) @ RY(0.3), {'face': GRIN, 'aR': -2.5, 'sR': 0.5})
    hamster(o, T(-2.0, 0.1, 4.6) @ RY(0.2), {'face': HAM, 'arms': 1.0})
    character(o, 'crush', T(3.0, 0.1, 4) @ RY(-0.35), {'face': GRIN})
    character(o, 'mayor', T(5.0, 0.1, 2.0) @ RY(-0.5), {'face': SMUG})
    for i in range(9):
        note(o, T(-7 + i * 1.75, 4.6 + 0.6 * math.sin(i * 1.7), 2.5) @ S(0.6), C(['#FFC21A', '#FF6FB5', '#3FA9FF', '#38E08A'][i % 4]))
    return o, dict(eye=(0, 3.0, 15.5), tgt=(0, 2.6, 2), fov=34), ENV_GOLD

def text_on(img, lines):
    h, w = img.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    for txt, size, y, col, sw in lines:
        c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        xb, yb, tw, th, _, _ = c.text_extents(txt)
        c.move_to(w / 2 - tw / 2 - xb, y); c.text_path(txt)
        c.set_source_rgb(0, 0, 0); c.set_line_width(sw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgb(*col); c.fill()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32)
    al = a[:, :, 3:4] / 255; rgb = a[:, :, [2, 1, 0]]
    return (img * (1 - al) + rgb).clip(0, 255).astype(np.uint8)

which = sys.argv[1]
if which == 'avatar':
    im = render(1080, 1080, avatar)
else:
    im = render(2560, 1440, banner)
    im = text_on(im, [('In This Town...', 175, 650, (1, 0.84, 0.1), 14), ('A new animated story every day', 66, 760, (1, 1, 1), 8)])
cv2.imwrite(f'/home/claude/{which}.png', im[:, :, ::-1])
