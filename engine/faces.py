import cairocffi as cairo, numpy as np, math

# face index map
HAPPY, SHOCK, GRIN, SAD, ANGRY, SMUG, HAM, HAMSHOUT, GIRL, GIRLLAUGH, DETER, BLUSH, VSHOCK, NEUTRAL, SCARED, TEACHER = range(16)
ASAP_COACH = 16      # 'ASAP COACH' print for Milo's tee / jacket (owner 2026-12-21)

def make_atlas():
    S = 256
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S * 8, S * 8)
    c = cairo.Context(surf)
    ink = (0.12, 0.08, 0.06)

    def eye(x, y, rx=14, ry=20, look=(0, 0)):
        c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*ink); c.fill()
        c.arc(x - rx * 0.3 + look[0], y - ry * 0.4 + look[1], rx * 0.38, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()

    def closed_eye(x, y, w=16, up=True):
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*ink)
        if up: c.arc(x, y + 6, w, math.pi * 1.15, math.pi * 1.85)
        else: c.arc(x, y - 8, w, math.pi * 0.15, math.pi * 0.85)
        c.stroke()

    def brow(x, y, ang, w=22):
        c.save(); c.translate(x, y); c.rotate(ang)
        c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*ink)
        c.move_to(-w, 0); c.line_to(w, 0); c.stroke(); c.restore()

    def smile(x, y, w=34, d=18, open_=False):
        c.set_source_rgb(*ink)
        if open_:
            c.move_to(x - w, y); c.curve_to(x - w * 0.6, y + d * 2.4, x + w * 0.6, y + d * 2.4, x + w, y); c.close_path()
            c.fill_preserve(); c.save(); c.clip()
            c.set_source_rgb(0.95, 0.4, 0.45); c.arc(x, y + d * 2.2, w * 0.6, 0, 2 * math.pi); c.fill(); c.restore()
            c.set_source_rgb(1, 1, 1); c.rectangle(x - w * 0.7, y, w * 1.4, 7); c.fill()
        else:
            c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(x - w, y); c.curve_to(x - w * 0.5, y + d * 1.3, x + w * 0.5, y + d * 1.3, x + w, y); c.stroke()

    def frown(x, y, w=28):
        c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*ink)
        c.move_to(x - w, y + 10); c.curve_to(x - w * 0.5, y - 10, x + w * 0.5, y - 10, x + w, y + 10); c.stroke()

    def omouth(x, y, rx=16, ry=22):
        c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*ink); c.fill()
        c.save(); c.translate(x, y + ry * 0.4); c.scale(rx * 0.6, ry * 0.4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.95, 0.4, 0.45); c.fill()

    def blush(x, y):
        c.save(); c.translate(x, y); c.scale(20, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1, 0.4, 0.45, 0.55); c.fill()

    def lashes(x, y, side):
        c.set_line_width(5); c.set_source_rgb(*ink); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x + side * 10, y - 14); c.line_to(x + side * 22, y - 24); c.stroke()

    def tile(i, fn):
        c.save(); c.translate((i % 8) * S, (i // 8) * S); fn(); c.restore()

    ex, ey, mx, my = 82, 112, 128, 160
    tile(HAPPY, lambda: (eye(ex, ey), eye(256 - ex, ey), smile(mx, my)))
    tile(SHOCK, lambda: (eye(ex, ey - 4, 16, 24), eye(256 - ex, ey - 4, 16, 24), brow(ex, 66, -0.2), brow(256 - ex, 66, 0.2), omouth(mx, my + 8)))
    tile(GRIN, lambda: (closed_eye(ex, ey), closed_eye(256 - ex, ey), smile(mx, my - 4, 40, 20, True)))
    tile(SAD, lambda: (eye(ex, ey + 4, 13, 18, (0, 4)), eye(256 - ex, ey + 4, 13, 18, (0, 4)), brow(ex, 74, -0.35), brow(256 - ex, 74, 0.35), frown(mx, my + 6)))
    def angry():
        eye(ex, ey + 6, 13, 15); eye(256 - ex, ey + 6, 13, 15); brow(ex + 4, 84, 0.45, 26); brow(256 - ex - 4, 84, -0.45, 26)
        c.set_source_rgb(0.3, 0.3, 0.32)  # mustache
        for s in (-1, 1):
            c.save(); c.translate(mx + s * 24, my - 8); c.scale(30, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        frown(mx, my + 18, 18)
    tile(ANGRY, angry)
    def smug():
        eye(ex, ey + 6, 13, 12); eye(256 - ex, ey + 6, 13, 12); brow(ex + 4, 86, 0.3, 26); brow(256 - ex - 4, 82, -0.5, 26)
        c.set_source_rgb(0.3, 0.3, 0.32)
        for s in (-1, 1):
            c.save(); c.translate(mx + s * 24, my - 8); c.scale(30, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        smile(mx + 10, my + 12, 24, 10, True)
    tile(SMUG, smug)
    def ham(shout):
        eye(80, 110, 20, 24); eye(176, 110, 20, 24)
        c.set_source_rgb(0.95, 0.55, 0.6); c.save(); c.translate(128, 140); c.scale(14, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        if shout:
            omouth(128, 182, 26, 30)
            c.set_source_rgb(1, 1, 1); c.rectangle(117, 154, 22, 14); c.fill()
        else:
            smile(128, 160, 22, 12)
            c.set_source_rgb(1, 1, 1); c.rectangle(119, 166, 18, 16); c.fill()
        blush(50, 150); blush(206, 150)
    tile(HAM, lambda: ham(False)); tile(HAMSHOUT, lambda: ham(True))
    tile(GIRL, lambda: (eye(ex, ey), eye(256 - ex, ey), lashes(ex, ey, -1), lashes(256 - ex, ey, 1), smile(mx, my, 26, 14), blush(60, 150), blush(196, 150)))
    tile(GIRLLAUGH, lambda: (closed_eye(ex, ey), closed_eye(256 - ex, ey), smile(mx, my - 6, 36, 22, True), blush(60, 150), blush(196, 150)))
    tile(DETER, lambda: (eye(ex, ey + 2, 14, 18), eye(256 - ex, ey + 2, 14, 18), brow(ex, 76, 0.25), brow(256 - ex, 76, -0.25), smile(mx + 8, my, 26, 10)))
    tile(BLUSH, lambda: (closed_eye(ex, ey), closed_eye(256 - ex, ey), smile(mx, my, 26, 14), blush(56, 146), blush(200, 146)))
    def vshock():
        eye(ex, ey - 4, 17, 26); eye(256 - ex, ey - 4, 17, 26); brow(ex, 62, -0.3); brow(256 - ex, 62, 0.3)
        c.set_source_rgb(0.3, 0.3, 0.32)
        for s in (-1, 1):
            c.save(); c.translate(mx + s * 24, my - 8); c.scale(30, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        omouth(mx, my + 26, 14, 18)
    tile(VSHOCK, vshock)
    tile(NEUTRAL, lambda: (eye(ex, ey), eye(256 - ex, ey), smile(mx, my + 4, 18, 4)))
    tile(SCARED, lambda: (eye(ex, ey, 18, 26, (4, 0)), eye(256 - ex, ey, 18, 26, (4, 0)), brow(ex, 66, -0.35), brow(256 - ex, 66, 0.35), frown(mx, my + 12, 16)))
    def teacher():
        eye(ex, ey, 12, 16); eye(256 - ex, ey, 12, 16)
        c.set_line_width(6); c.set_source_rgb(*ink)
        for x in (ex, 256 - ex):
            c.rectangle(x - 28, ey - 24, 56, 46); c.stroke()
        c.move_to(ex + 28, ey - 4); c.line_to(256 - ex - 28, ey - 4); c.stroke()
        brow(ex, 72, 0.3); brow(256 - ex, 72, -0.3); frown(mx, my + 10, 20)
    tile(TEACHER, teacher)

    def asap():   # gold 'ASAP / COACH' print, fills the tile
        c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for txt, y, size in (('ASAP', 112, 92), ('COACH', 214, 74)):
            c.set_font_size(size); xb, yb, w, h, xa, ya = c.text_extents(txt)
            c.move_to(128 - w / 2 - xb, y)
            c.text_path(txt); c.set_source_rgba(0.08, 0.05, 0.02, 1); c.set_line_width(10); c.stroke_preserve()
            c.set_source_rgba(1.0, 0.80, 0.22, 1); c.fill()
    tile(ASAP_COACH, asap)

    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(S * 8, S * 8, 4)
    rgba = buf[:, :, [2, 1, 0, 3]].astype(np.float32)
    a = rgba[:, :, 3:4] / 255.0
    rgb = np.where(a > 0, rgba[:, :, :3] / np.maximum(a, 1e-3), 0)
    # textures are sampled in shader and mixed in linear space-ish; convert to linear
    rgb = (rgb / 255.0) ** 2.2 * 255
    out = np.concatenate([rgb, rgba[:, :, 3:4]], axis=2).clip(0, 255).astype(np.uint8)
    return out
