import cairocffi as cairo, numpy as np, math

# face index map
HAPPY, SHOCK, GRIN, SAD, ANGRY, SMUG, HAM, HAMSHOUT, GIRL, GIRLLAUGH, DETER, BLUSH, VSHOCK, NEUTRAL, SCARED, TEACHER = range(16)
ASAP_COACH = 16      # 'ASAP COACH' print for Milo's tee / jacket (owner 2026-12-21)

ANGRY_M, SMUG_M, VSHOCK_M = 17, 18, 19    # with mustache: Mayor Hush only (cast.py maps them)
STAR, CRY, YELL, WINCE, SIDEEYE, HAMFLAT = 20, 21, 22, 23, 24, 25
BADGE_STAR, BADGE_BOLT, BADGE_HEART = 26, 27, 28

def make_atlas():
    """face atlas 8x8 tiles, drawn in 256 units at double resolution. Ink style adapted from the MIT-licensed
    roblox kit in github.com/artemnovitckii/claude-animation-skills (c) 2026 Artem Novitckii."""
    S = 256; K = 2
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S * 8 * K, S * 8 * K)
    c = cairo.Context(surf); c.scale(K, K)
    ink = (0.115, 0.085, 0.09); browc = (0.23, 0.14, 0.1)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    EX, EY, MX, MY = 78, 116, 128, 176

    def oval(x, y, rx, ry, col=None, sw=0, a=1.0):
        c.new_path(); c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        if col: c.set_source_rgba(*col, a); (c.fill_preserve if sw else c.fill)()
        if sw: c.set_source_rgb(*ink); c.set_line_width(sw); c.stroke()
    def qline(p0, p1, p2, w, col=ink):
        c.new_path(); c.move_to(*p0)
        c.curve_to(p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1]), p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1]), *p2)
        c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
    def seg(p0, p1, w, col=ink):
        c.new_path(); c.move_to(*p0); c.line_to(*p1); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
    W_ = (1, 1, 1); RED_ = (0.55, 0.08, 0.13); TON = (1.0, 0.42, 0.46)

    def eyes(kind, look=(0, 0)):
        for s in (-1, 1):
            x = 128 + s * (128 - EX) + look[0]; y = EY + look[1]
            if kind == 'dot':
                oval(x, y, 14.5, 23, ink); oval(x + 5, y - 9, 5.2, 7.5, W_); oval(x - 4.5, y + 10, 2.8, 3.4, W_, a=0.6)
            elif kind == 'low':      # half-closed, cool
                oval(x, y + 2, 14.5, 20, ink); oval(x + 5, y - 3, 4.6, 6, W_)
                c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(x - 22, y - 26, 44, 17); c.fill(); c.restore()
                seg((x - 18, y - 9), (x + 18, y - 9), 6)
            elif kind == 'wide':
                oval(x, y, 24, 29, W_, 5.5); oval(x + 1 + look[0] * .3, y + 2, 9.5, 12, ink); oval(x + 4, y - 3, 3.4, 4.6, W_)
            elif kind == 'happy': qline((x - 19, y + 10), (x, y - 24), (x + 19, y + 10), 8)
            elif kind == 'closed': qline((x - 18, y), (x, y + 12), (x + 18, y), 7)
            elif kind == 'shut':
                seg((x + s * 16, y - 15), (x - s * 14, y), 8); seg((x - s * 14, y), (x + s * 16, y + 15), 8)
            elif kind == 'star':
                c.new_path()
                for i in range(10):
                    a = i * math.pi / 5 - math.pi / 2; r = 30 if i % 2 == 0 else 13
                    (c.line_to if i else c.move_to)(x + math.cos(a) * r, y + math.sin(a) * r)
                c.close_path(); c.set_source_rgb(1.0, 0.8, 0.12); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(5.5); c.stroke()
    def brows(tilt, lift, w=20, col=browc, th=8):     # tilt + = angry
        k = math.tan(math.radians(tilt)) * w; y = 78 - lift
        for s in (-1, 1):
            x = 128 + s * (128 - EX)
            qline((x - w, y + s * -k * -1), (x, y - 5), (x + w, y - s * k), th, col)
    def hole(w, h, y=MY, teeth=True):
        c.save(); c.new_path(); c.move_to(MX - w, y - h * .55)
        c.curve_to(MX - w * .4, y - h * .85, MX + w * .4, y - h * .85, MX + w, y - h * .55)
        c.curve_to(MX + w * 1.1, y + h * .6, MX + w * .55, y + h, MX, y + h)
        c.curve_to(MX - w * .55, y + h, MX - w * 1.1, y + h * .6, MX - w, y - h * .55); c.close_path()
        path = c.copy_path(); c.set_source_rgb(*RED_); c.fill_preserve(); c.clip()
        oval(MX, y + h * .98, w * .7, h * .62, TON)
        if teeth: c.set_source_rgb(1, 1, 1); c.rectangle(MX - w * 1.2, y - h, w * 2.4, h * .58); c.fill()
        c.restore(); c.new_path(); c.append_path(path); c.set_source_rgb(*ink); c.set_line_width(5.5); c.stroke()
    def smile(w=28, d=20, dx=0, y=MY - 6): qline((MX - w + dx, y), (MX + dx, y + d), (MX + w + dx, y), 7)
    def smirk(): qline((MX - 24, MY + 1), (MX + 4, MY + 16), (MX + 30, MY - 9), 7)
    def frown(w=24, d=20, y=MY + 6): qline((MX - w, y), (MX, y - d), (MX + w, y), 7)
    def wavy():
        qline((MX - 30, MY + 3), (MX - 20, MY - 12), (MX - 10, MY + 2), 7); qline((MX - 10, MY + 2), (MX, MY + 14), (MX + 10, MY + 2), 7); qline((MX + 10, MY + 2), (MX + 20, MY - 11), (MX + 30, MY + 3), 7)
    def omouth(rx=16, ry=22, y=MY + 2): oval(MX, y, rx, ry, RED_, 5.5); 
    def teeth():
        c.new_path(); c.rectangle(MX - 32, MY - 12, 64, 22); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(5.5); c.stroke()
        for i in (-1, 0, 1): seg((MX + i * 16, MY - 10), (MX + i * 16, MY + 8), 2, (.6, .58, .6))
    def blush(a=0.32):
        for s in (-1, 1): oval(128 + s * 88, 152, 19, 12, (1, .32, .36), a=a)
    def lashes():
        for s in (-1, 1):
            x = 128 + s * (128 - EX)
            seg((x + s * 11, EY - 15), (x + s * 23, EY - 25), 5); seg((x + s * 14, EY - 7), (x + s * 27, EY - 12), 5)
    def tache():
        for s in (-1, 1): oval(MX + s * 23, MY - 18, 28, 9.5, (.3, .3, .33))
    def tile(i, fn):
        c.save(); c.translate((i % 8) * S, (i // 8) * S); c.rectangle(0, 0, S, S); c.clip(); fn(); c.restore()

    tile(HAPPY, lambda: (eyes('dot'), brows(-6, 6), smile()))
    tile(SHOCK, lambda: (eyes('wide'), brows(-14, 14), omouth()))
    tile(GRIN, lambda: (eyes('happy'), brows(-6, 10), hole(40, 29)))
    tile(SAD, lambda: (eyes('dot', (0, 4)), brows(-22, 2), frown()))
    tile(ANGRY, lambda: (eyes('dot'), brows(24, -10, th=10), frown(22, 16)))
    tile(SMUG, lambda: (eyes('low'), brows(10, -2), smirk()))
    def ham(shout, flat=False):
        for s in (-1, 1):
            x = 128 + s * 50; oval(x, 112, 20, 25, ink); oval(x + 7, 101, 7.5, 9, W_); oval(x - 7, 123, 4, 5, W_, a=.6)
        oval(128, 140, 12, 8, (.95, .47, .55)); oval(125, 137, 4, 2.4, W_, a=.6)
        if shout:
            oval(128, 184, 25, 29, RED_, 5.5); oval(128, 202, 15, 9, TON); c.set_source_rgb(1, 1, 1); c.rectangle(117, 157, 22, 15); c.fill()
        elif flat: seg((108, 170), (148, 170), 7)
        else:
            qline((104, 160), (116, 176), (128, 160), 6); qline((128, 160), (140, 176), (152, 160), 6)
            c.set_source_rgb(1, 1, 1); c.rectangle(119.5, 170, 17, 15); c.fill(); c.rectangle(119.5, 170, 17, 15); c.set_source_rgb(*ink); c.set_line_width(2.5); c.stroke(); seg((128, 171), (128, 184), 2)
        if not flat: blush(.4)
    tile(HAM, lambda: ham(False)); tile(HAMSHOUT, lambda: ham(True)); tile(HAMFLAT, lambda: ham(False, True))
    tile(GIRL, lambda: (eyes('dot'), lashes(), brows(-6, 8, 17), smile(24, 18), blush()))
    tile(GIRLLAUGH, lambda: (eyes('happy'), brows(-6, 12, 17), hole(36, 27), blush()))
    tile(DETER, lambda: (eyes('dot'), brows(16, -5), smirk()))
    tile(BLUSH, lambda: (eyes('happy'), brows(-8, 8), smile(24, 20), blush(.45)))
    tile(VSHOCK, lambda: (eyes('wide'), brows(-22, 16), hole(33, 34, MY + 2)))
    tile(NEUTRAL, lambda: (eyes('dot'), brows(0, 2), seg((MX - 18, MY), (MX + 18, MY), 7)))
    tile(SCARED, lambda: (eyes('wide'), brows(-26, 14), wavy()))
    def teacher():
        eyes('dot'); brows(12, 4)
        for s in (-1, 1): oval(128 + s * 50, EY, 32, 33, None, 6)
        seg((111, EY - 3), (145, EY - 3), 6); frown(18, 12)
    tile(TEACHER, teacher)
    tile(ANGRY_M, lambda: (eyes('dot'), brows(24, -10, th=10), frown(18, 10, MY + 10), tache()))
    tile(SMUG_M, lambda: (eyes('low'), brows(10, -2), smirk(), tache()))
    tile(VSHOCK_M, lambda: (eyes('wide'), brows(-22, 16), omouth(14, 18, MY + 14), tache()))
    tile(STAR, lambda: (eyes('star'), brows(-8, 14), hole(42, 32)))
    def cry():
        eyes('dot', (0, 2)); brows(-26, 4); frown(22, 18)
        for s in (-1, 1):
            oval(128 + s * 58, 160, 9, 13, (.45, .78, 1.0)); oval(128 + s * 58 - 3, 156, 2.6, 4, W_, a=.8)
    tile(CRY, cry)
    tile(YELL, lambda: (eyes('dot'), brows(18, -5), hole(37, 36, MY + 2)))
    tile(WINCE, lambda: (eyes('shut'), brows(14, 2), teeth()))
    tile(SIDEEYE, lambda: (eyes('dot', (-13, 3)), brows(-10, 8), smile(20, 8, -6)))
    def poly(pts, col, dark):
        c.new_path()
        for i, p in enumerate(pts): (c.line_to if i else c.move_to)(*p)
        c.close_path(); c.set_source_rgb(*dark); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
    tile(BADGE_STAR, lambda: poly([(128 + math.cos(i * math.pi / 5 - math.pi / 2) * (104 if i % 2 == 0 else 46), 134 + math.sin(i * math.pi / 5 - math.pi / 2) * (104 if i % 2 == 0 else 46)) for i in range(10)], (1, 1, 1), (.9, .9, .92)))
    tile(BADGE_BOLT, lambda: poly([(156, 20), (62, 142), (116, 142), (96, 236), (196, 106), (138, 106)], (1, .8, .15), (.95, .72, .08)))
    tile(BADGE_HEART, lambda: poly([(128 + 6.1 * 16 * math.sin(a / 40 * 2 * math.pi) ** 3, 122 - 6.1 * (13 * math.cos(a / 40 * 2 * math.pi) - 5 * math.cos(a / 20 * 2 * math.pi) - 2 * math.cos(3 * a / 40 * 2 * math.pi) - math.cos(4 * a / 40 * 2 * math.pi))) for a in range(40)], (1, 1, 1), (.96, .9, .93)))

    def asap():   # gold 'ASAP / COACH' print, fills the tile
        c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for txt, y, size in (('ASAP', 118, 92), ('COACH', 210, 74)):
            c.set_font_size(size); xb, yb, w, h, xa, ya = c.text_extents(txt)
            c.set_font_size(size * 232 / w); xb, yb, w, h, xa, ya = c.text_extents(txt)   # fit the tile, never cut off
            c.move_to(128 - w / 2 - xb, y)
            c.text_path(txt); c.set_source_rgba(0.08, 0.05, 0.02, 1); c.set_line_width(10); c.stroke_preserve()
            c.set_source_rgba(1.0, 0.80, 0.22, 1); c.fill()
    tile(ASAP_COACH, asap)

    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(S * 8 * K, S * 8 * K, 4)
    rgba = buf[:, :, [2, 1, 0, 3]].astype(np.float32)
    a = rgba[:, :, 3:4] / 255.0
    rgb = np.where(a > 0, rgba[:, :, :3] / np.maximum(a, 1e-3), 0)
    # textures are sampled in shader and mixed in linear space-ish; convert to linear
    rgb = (rgb / 255.0) ** 2.2 * 255
    out = np.concatenate([rgb, rgba[:, :, 3:4]], axis=2).clip(0, 255).astype(np.uint8)
    return out
