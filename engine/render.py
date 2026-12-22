import sys, os, subprocess, math, time
import numpy as np, cairocffi as cairo
from engine import *
import world as Wd
from faces import make_atlas

EP = os.environ['EP']  # episode folder
sys.path.insert(0, EP)
OUT = os.environ.get('OUT', os.path.join(EP, 'out'))
import scenes as SC
from words import WORDS

FPS = 30
FONT = 'Poppins'
CATCH = set()
def _norm(w): return w.lower().strip('.,!?"\'')
# CATCHPHRASE plus any extra BIG_PHRASES (e.g. the "Papa frita!" gag) get the big yellow caption
for _ph in [getattr(SC, 'CATCHPHRASE', ['Turn', 'it', 'up!'])] + list(getattr(SC, 'BIG_PHRASES', [])):
    _cp = [_norm(w) for w in _ph]; _n = len(_cp)
    for i in range(len(WORDS) - _n + 1):
        if [_norm(w) for w, _, _ in WORDS[i:i + _n]] == _cp:
            CATCH.update(range(i, i + _n))

# original meme sounds (voice.py {huss}/{patryk}/{papa_fritas}) always get the big yellow caption
CATCH.update(i for i, (w, _, _) in enumerate(WORDS) if _norm(w) in ('huss', 'patryk', 'fritas') or
             (_norm(w) == 'papa' and i + 1 < len(WORDS) and _norm(WORDS[i + 1][0]) == 'fritas'))

def clean(w):
    w = w.replace('"', '').replace('...', '')
    while w and w[-1] in '.,': w = w[:-1]
    return w

def text_img(txt, size, fill, stroke=None, sw=0):
    tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10); c = cairo.Context(tmp)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    xb, yb, tw, th, xa, ya = c.text_extents(txt)
    pad = sw + 12
    Wt, Ht = int(tw + pad * 2), int(size * 1.35 + pad * 2)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wt, Ht); c = cairo.Context(s)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    x = pad - xb; y = pad + size * 1.0
    c.move_to(x, y); c.text_path(txt)
    if stroke:
        c.set_source_rgb(*stroke); c.set_line_width(sw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*fill); c.fill()
    return s

def surf_rgba(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_width(), 4)
    rgba = a[:, :, [2, 1, 0, 3]].astype(np.float32)
    al = rgba[:, :, 3:4] / 255
    rgba[:, :, :3] = np.where(al > 0, rgba[:, :, :3] / np.maximum(al, 1e-3), 0)
    return rgba.clip(0, 255).astype(np.uint8)

def caption_tex(e, i):
    key = ('cap', i)
    if key in e.tex_cache: return e.tex_cache[key], e.tex_cache[key + ('sz',)]
    w = clean(WORDS[i][0])
    if i in CATCH:
        s = text_img(w, 190, (1, 0.84, 0.1), (0, 0, 0), 14)
    else:
        s = text_img(w, 118, (1, 1, 1), (0, 0, 0), 11)
    rgba = surf_rgba(s)
    t = e.texture(key, rgba); e.tex_cache[key + ('sz',)] = (rgba.shape[1], rgba.shape[0])
    return t, (rgba.shape[1], rgba.shape[0])

def endcard_rgba():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, H * 0.45, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    c.set_source(g); c.paint()
    def center_text(txt, size, y, fill, sw):
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        xb, yb, tw, th, _, _ = c.text_extents(txt)
        c.move_to(W / 2 - tw / 2 - xb, y); c.text_path(txt)
        c.set_source_rgb(0, 0, 0); c.set_line_width(sw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgb(*fill); c.fill()
    center_text('Follow for', 104, 1330, (1, 1, 1), 10)
    center_text(f"Episode {getattr(SC, 'EPISODE', 1) + 1}", 170, 1520, (1, 0.84, 0.1), 15)
    # follow pill
    bw, bh = 470, 130; bx, by = W / 2 - bw / 2, 1600
    r = bh / 2
    c.new_sub_path(); c.arc(bx + bw - r, by + r, r, -math.pi / 2, math.pi / 2); c.arc(bx + r, by + r, r, math.pi / 2, 3 * math.pi / 2); c.close_path()
    c.set_source_rgb(1, 0.23, 0.36); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.stroke()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(70)
    xb, yb, tw, th, _, _ = c.text_extents('+ Follow')
    c.move_to(W / 2 - tw / 2 - xb, by + bh / 2 + th / 2 - 4); c.set_source_rgb(1, 1, 1); c.show_text('+ Follow')
    return surf_rgba(s)

HOOK = getattr(SC, 'HOOK', None)          # e.g. ['SAYING NO', 'IS ILLEGAL'] : on screen from the very first frame
HOOK_T = getattr(SC, 'HOOK_T', 2.3)
ENDCARD = getattr(SC, 'ENDCARD', False)   # off since 2026-12-22: 30 % of the remaining viewers left on the card; the last shot loops into line 1

def hook_rgba():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 520); c = cairo.Context(s)
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_line_join(cairo.LINE_JOIN_ROUND)
    y = 0
    for i, txt in enumerate(HOOK[:3]):
        big = i == len(HOOK) - 1; size = 150 if big else 112
        c.set_font_size(size); xb, yb, tw, th, _, _ = c.text_extents(txt)
        if tw > 900: size *= 900 / tw; c.set_font_size(size); xb, yb, tw, th, _, _ = c.text_extents(txt)
        y += size * 1.08
        c.move_to(W / 2 - tw / 2 - xb, y); c.text_path(txt)
        c.set_source_rgb(0, 0, 0); c.set_line_width(30); c.stroke_preserve()
        c.set_source_rgb(*((1, 0.84, 0.1) if big else (1, 1, 1))); c.fill()
    return surf_rgba(s)

def overlays_at(e, t):
    ov = []
    if HOOK and t < HOOK_T:
        tex = e.texture('hook', hook_rgba())
        k = 1 - SC.cl((t - (HOOK_T - 0.12)) / 0.12)
        sc = (1 + 0.05 * math.exp(-t * 9)) * (0.8 + 0.2 * k); h_ = 520 / H * sc
        ov.append((tex, (0.5 - sc / 2, 0.905 - h_, sc, h_), k))         # below the app's top bar, above the faces
    if not ENDCARD or t < SC.SCENES[-1][0] - 0.1:
        idx = None
        for i, (w, a, b) in enumerate(WORDS):
            nxt = WORDS[i + 1][1] if i + 1 < len(WORDS) else b + 0.5
            if a <= t < min(nxt, b + 0.6): idx = i
        if idx is not None:
            tex, (tw, th) = caption_tex(e, idx)
            dt = t - WORDS[idx][1]
            sc = 0.55 + 0.45 * SC.back(dt / 0.16)
            w_ = tw * sc / W; h_ = th * sc / H
            cy = 0.37
            ov.append((tex, (0.5 - w_ / 2, cy - h_ / 2, w_, h_), 1.0))
    else:
        k = SC.cl((t - SC.SCENES[-1][0] - 0.15) / 0.35)
        if k > 0:
            tex = e.texture('end', endcard_rgba())
            sc = 0.6 + 0.4 * SC.back(k)
            ov.append((tex, (0.5 - sc / 2, 0.5 - sc / 2 - 0.0, sc, sc), min(1, k * 2)))
    return ov

def frame_at(e, t):
    for a, b, fn in SC.SCENES:
        if a <= t < b or (fn is SC.SCENES[-1][2] and t >= a):
            objs, cam, env, post = fn(t)
            if a > 0 and not (post or {}).get('nopunch'):                # small snap zoom on every cut (reads as faster editing)
                k = min(1.0, (t - a) / 0.2); cam = dict(cam, fov=cam.get('fov', 45) * (1 + 0.075 * (1 - k) ** 3))
            return e.render(objs, cam, env, overlays_at(e, t), post)

def main():
    e = Engine(); Wd.init(e); e.set_faces(make_atlas())
    mode = sys.argv[1]
    if mode == 'stills':
        import cv2
        os.makedirs(os.path.join(OUT, 'stills'), exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); b = frame_at(e, t)
            im = np.frombuffer(b, np.uint8).reshape(H, W, 3)[::-1]
            cv2.imwrite(os.path.join(OUT, 'stills', f'{t:06.2f}.jpg'), im[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])
        return
    os.makedirs(os.path.join(OUT, 'scenes'), exist_ok=True)
    ids = [int(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else range(len(SC.SCENES))
    for k in ids:
        a, b, fn = SC.SCENES[k]
        f0, f1 = round(a * FPS), round(b * FPS)
        out = os.path.join(OUT, 'scenes', f's{k:02d}.mp4')
        if os.path.exists(out): continue
        tmp = os.path.join(OUT, 'scenes', f'tmp_s{k:02d}.mp4')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-vf', 'vflip', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        st = time.time()
        for f in range(f0, f1):
            p.stdin.write(frame_at(e, f / FPS))
        p.stdin.close(); rc = p.wait()
        if rc == 0: os.rename(tmp, out)
        print(f'scene {k} frames {f1 - f0} {time.time() - st:.0f}s', flush=True)

if __name__ == '__main__':
    main()
