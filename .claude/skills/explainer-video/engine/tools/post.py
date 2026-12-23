"""Compositor: colour grade, transitions, impact punches, pop captions (numpy + ffmpeg). The cuts and words live in edit.py.
  python post.py video <frames_dir> <out.mp4>
  python post.py stills <in_dir> <out_dir>
"""
import json, math, os, subprocess, sys, hashlib
import numpy as np
from scipy import ndimage

W, H, FPS = 1080, 1920, 24
from paths import ROOT, font_path
from edit import END_T, KIND, CAPS, YPOS, HITS, POPS
CACHE = os.path.join(ROOT, 'post_cache'); os.makedirs(CACHE, exist_ok=True)
F_BLACK = font_path('black').replace(':', chr(92) + ':'); F_SEMI = font_path('semi').replace(':', chr(92) + ':')
WHITE = (1, 1, 1); CY = (0.35, 0.88, 1.0); GOLD = (1.0, 0.76, 0.23); RED = (1.0, 0.2, 0.16); INK = (0.03, 0.06, 0.1)



def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def rng(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))


# ---------------------------------------------------------------- io
def read_png(path):
    w, h = probe(path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4)


_probe = {}
def probe(path):
    if path not in _probe:
        o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
        _probe[path] = tuple(int(x) for x in o.strip().split(','))
    return _probe[path]


def write_png(path, img):
    h, w = img.shape[:2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', path], input=img.astype(np.uint8).tobytes(), check=True)


# ---------------------------------------------------------------- text sprites via ffmpeg drawtext
_spr = {}
def sprite(text, size, color='white', border=9, font=F_BLACK):
    key = hashlib.md5(f'{text}|{size}|{color}|{border}|{font}'.encode()).hexdigest()[:16]
    if key in _spr: return _spr[key]
    f = os.path.join(CACHE, key + '.npy')
    if not os.path.exists(f):
        tf = (CACHE + '/' + key + '.txt').replace(chr(92), '/'); open(tf, 'w', encoding='utf-8').write(text)
        cw, ch = int(len(text) * size * 0.85) + 4 * border + 80, int(size * 1.9) + 4 * border
        vf = (f"drawtext=fontfile='{F_BLACK if font == F_BLACK else F_SEMI}':textfile='{tf.replace(':', chr(92) + ':')}':fontsize={size}:fontcolor={color}"
              f":borderw={border}:bordercolor=black:expansion=none:x=(w-text_w)/2:y=(h-text_h)/2")
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black@0.0:s={cw}x{ch},format=rgba', '-vf', vf,
                              '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(ch, cw, 4)
        ys, xs = np.nonzero(a[..., 3] > 0)
        a = a[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
        np.save(f, a)
    a = np.load(f).astype(np.float32) / 255.0
    _spr[key] = a
    return a


def blit(img, spr, cx, cy, alpha=1.0, scale=1.0):
    """alpha-composite an RGBA float sprite centred at (cx, cy)"""
    if alpha <= 0.002: return
    if abs(scale - 1.0) > 0.01:
        spr = ndimage.zoom(spr, (scale, scale, 1), order=1)
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0); x0c, y0c = max(0, x0), max(0, y0)
    x1c, y1c = min(W, x0 + w), min(H, y0 + h)
    if x1c <= x0c or y1c <= y0c: return
    s = spr[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)]
    a = s[..., 3:4] * alpha
    reg = img[y0c:y1c, x0c:x1c]
    reg[:] = reg * (1 - a) + s[..., :3] * a


# ---------------------------------------------------------------- SDF shapes (drawn into a local box)
def _box(x0, y0, x1, y1):
    x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(W, int(x1) + 1), min(H, int(y1) + 1)
    if x1 <= x0 or y1 <= y0: return None
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    return x0, y0, x1, y1, xx + 0.5, yy + 0.5


def paint(img, box, d, color, alpha=1.0, soft=1.0):
    """fill where signed distance d < 0 with antialiasing"""
    if box is None: return
    x0, y0, x1, y1 = box[:4]
    a = np.clip(0.5 - d / soft, 0, 1)[..., None] * alpha
    reg = img[y0:y1, x0:x1]
    reg[:] = reg * (1 - a) + np.array(color, np.float32) * a


def add_glow(img, box, d, color, alpha=1.0, width=20.0):
    if box is None: return
    x0, y0, x1, y1 = box[:4]
    a = (np.exp(-np.maximum(d, 0) / width) * alpha)[..., None]
    reg = img[y0:y1, x0:x1]
    reg[:] = np.minimum(1.0, reg + np.array(color, np.float32) * a)


def rrect(img, x0, y0, x1, y1, r, color, alpha=1.0, border=None, bw=3):
    b = _box(x0 - 2, y0 - 2, x1 + 2, y1 + 2)
    if b is None: return
    xx, yy = b[4], b[5]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = np.abs(xx - cx) - hx, np.abs(yy - cy) - hy
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    if border is not None: paint(img, b, d, border, alpha)
    paint(img, b, d + (bw if border is not None else 0), color, alpha)


def ring(img, cx, cy, r, w, color, alpha=1.0, glow=0.0):
    b = _box(cx - r - w - 3 * glow - 4, cy - r - w - 3 * glow - 4, cx + r + w + 3 * glow + 4, cy + r + w + 3 * glow + 4)
    if b is None: return
    d = np.abs(np.hypot(b[4] - cx, b[5] - cy) - r) - w / 2
    if glow: add_glow(img, b, d, color, alpha * 0.6, glow)
    paint(img, b, d, color, alpha)


def circles(img, cs, color, alpha=1.0, grow=0.0):
    xs = [c[0] for c in cs]; ys = [c[1] for c in cs]; rs = [c[2] + grow for c in cs]
    b = _box(min(x - r for x, r in zip(xs, rs)) - 3, min(y - r for y, r in zip(ys, rs)) - 3, max(x + r for x, r in zip(xs, rs)) + 3, max(y + r for y, r in zip(ys, rs)) + 3)
    if b is None: return
    d = np.min([np.hypot(b[4] - x, b[5] - y) - r for x, y, r in zip(xs, ys, rs)], axis=0)
    paint(img, b, d, color, alpha)


def segment(img, p, q, w, color, alpha=1.0, glow=0.0):
    b = _box(min(p[0], q[0]) - w - 3 * glow - 3, min(p[1], q[1]) - w - 3 * glow - 3, max(p[0], q[0]) + w + 3 * glow + 3, max(p[1], q[1]) + w + 3 * glow + 3)
    if b is None: return
    px, py = b[4] - p[0], b[5] - p[1]; vx, vy = q[0] - p[0], q[1] - p[1]
    hlen = max(1e-6, vx * vx + vy * vy)
    k = np.clip((px * vx + py * vy) / hlen, 0, 1)
    d = np.hypot(px - vx * k, py - vy * k) - w / 2
    if glow: add_glow(img, b, d, color, alpha * 0.5, glow)
    paint(img, b, d, color, alpha)


def triangle(img, pts, color, alpha=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    b = _box(min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2)
    if b is None: return
    d = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        ex, ey = bx - ax, by - ay; L = math.hypot(ex, ey)
        di = ((b[4] - ax) * ey - (b[5] - ay) * ex) / L
        d = di if d is None else np.maximum(d, di)
    paint(img, b, d, color, alpha)



def arc(img, cx, cy, r, w, a0, a1, color, alpha=1.0, glow=0.0):
    """clockwise-on-screen arc from angle a0 to a1 (degrees, 0 = right, 90 = up)"""
    if a1 <= a0: return
    b = _box(cx - r - w - 3 * glow - 4, cy - r - w - 3 * glow - 4, cx + r + w + 3 * glow + 4, cy + r + w + 3 * glow + 4)
    if b is None: return
    dx, dy = b[4] - cx, cy - b[5]
    ang = np.degrees(np.arctan2(dy, dx)); mid = (a0 + a1) / 2
    rel = (ang - mid + 180) % 360 - 180
    da = (np.abs(rel) - (a1 - a0) / 2) * math.pi / 180 * r
    d = np.maximum(np.abs(np.hypot(dx, dy) - r) - w / 2, da)
    if glow: add_glow(img, b, d, color, alpha * 0.6, glow)
    paint(img, b, d, color, alpha)


def arrow(img, p, q, w, color, alpha=1.0, head=34):
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    if L < 4: return
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    hl = min(head, L * 0.6); base = (q[0] - ux * hl, q[1] - uy * hl)
    segment(img, p, base, w, color, alpha, glow=10)
    nx, ny = -uy, ux; hw = hl * 0.62
    triangle(img, [q, (base[0] + nx * hw, base[1] + ny * hw), (base[0] - nx * hw, base[1] - ny * hw)], color, alpha)


def tag(img, txt, cx, cy, alpha=1.0, accent=CY, size=34):
    s = sprite(txt, size, border=0)
    w = s.shape[1] + 46; h = s.shape[0] + 22
    rrect(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2, (0.02, 0.05, 0.1), alpha * 0.85, border=accent, bw=3)
    blit(img, s, cx, cy, alpha)


def cap_y(t):
    for a, b, y in YPOS:
        if a <= t < b: return y
    return 1400


def caption(img, t):
    """word pops: overshoot scale-in, slight tilt-free bounce, coloured key words"""
    for a, b, txt, col in CAPS:
        if a <= t < b:
            size = 112 if len(txt) <= 10 else 96 if len(txt) <= 15 else 78 if len(txt) <= 19 else 68
            s = sprite(txt, size, color=col, border=11); x = rng(t, a, a + 0.17) - 1
            k = 1 + 2.9 * x ** 3 + 1.9 * x ** 2; fo = 1 - smooth(rng(t, b - 0.07, b)); sc = (0.55 + 0.45 * k) * min(1.0, 960 / s.shape[1]) * (1 + 0.03 * rng(t, a, b))
            sh = s.copy(); sh[..., :3] = 0; y = cap_y(a + 0.01)
            blit(img, sh, W / 2 + 5, y + 9, alpha=0.45 * fo * min(1, k + .2), scale=sc); blit(img, s, W / 2, y, alpha=fo * min(1, max(0, k) + .2), scale=sc)


def zoomed(img, z):
    """centre zoom by factor z >= 1 (bilinear)"""
    if z < 1.003: return
    h, w = img.shape[:2]; yy = np.clip((np.arange(h) - h * 0.45) / z + h * 0.45, 0, h - 1.001); xx = np.clip((np.arange(w) - w / 2) / z + w / 2, 0, w - 1.001)
    y0 = yy.astype(int); fy = (yy - y0)[:, None, None].astype(np.float32); x0 = xx.astype(int); fx = (xx - x0)[None, :, None].astype(np.float32)
    r = img[y0] * (1 - fy) + img[y0 + 1] * fy; img[:] = r[:, x0] * (1 - fx) + r[:, x0 + 1] * fx


def transition(img, t):
    for c, k in KIND.items():
        d = t - c
        if not -0.14 < d < 0.24: continue
        if k in 'hv' and abs(d) < 0.14:
            q = 1 - abs(d) / 0.14; n = int(1 + 190 * q ** 1.5); ax = 1 if k == 'h' else 0
            if n > 1: img[:] = ndimage.uniform_filter1d(img, n, axis=ax, mode='nearest')
            img[:] = np.minimum(1.0, img + 0.10 * q * q)
        if k == 'f' and d >= 0: img[:] = img + (1 - img) * (0.85 * (1 - rng(d, 0, 0.16)) ** 2)
        if k in 'fz' and d >= 0: zoomed(img, 1 + 0.16 * (1 - smooth(rng(d, 0, 0.22))))
        if k == 'z' and d < 0: zoomed(img, 1 + 0.22 * rng(d, -0.14, 0) ** 2)
        if k == 'z' and abs(d) < 0.1: img[:] = np.minimum(1, img + 0.18 * (1 - abs(d) / 0.1))


def punch(img, t):
    """tiny zoom kick on big impacts"""
    for h in HITS:
        if 0 <= t - h < 0.2: zoomed(img, 1 + 0.045 * (1 - smooth((t - h) / 0.2)))


def grade(img, t):
    """vibrant pop grade: saturation, gentle contrast, warm highlights, light vignette, fine grain"""
    global _VIG
    pops = any(a <= t < b for a, b in POPS)
    if not pops:
        img[:] = np.clip(img, 0, 1) ** 0.90 * 1.05
        lum = (img @ np.array([0.3, 0.55, 0.15], np.float32))[..., None]; img[:] = lum + (img - lum) * 1.20
        img[:] = img + np.array((0.016, 0.005, -0.010), np.float32) * lum + np.array((-0.004, 0.0, 0.012), np.float32) * (1 - lum)
    if '_VIG' not in globals():
        yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None]; xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        _VIG = (1 - 0.26 * np.clip(xx * xx * 0.6 + yy * yy * 0.4 - 0.15, 0, 1))[..., None]
    img[:] = img * _VIG
    g = np.random.default_rng(int(t * FPS) + 7).standard_normal((H // 2, W // 2)).astype(np.float32)
    img[:] = np.clip(img + (np.repeat(np.repeat(g, 2, 0), 2, 1) * 0.008)[..., None], 0, 1)


def compose(img, t, src):
    grade(img, t); punch(img, t); transition(img, t); caption(img, t)
    k = smooth(rng(t, END_T - 0.22, END_T))
    if k > 0: img[:] = img * (1 - k)
    return img


def main():
    mode = sys.argv[1]
    if mode == 'stills':
        src, out = sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
        for f in sorted(os.listdir(src)):
            if not f.startswith('t_'): continue
            t = float(f[2:-4])
            im = read_png(os.path.join(src, f))[..., :3].astype(np.float32) / 255
            if im.shape[:2] != (H, W): im = ndimage.zoom(im, (H / im.shape[0], W / im.shape[1], 1), order=1)
            im = compose(np.ascontiguousarray(im), t, os.path.join(src, f))
            write_png(os.path.join(out, f), np.clip(im * 255 + 0.5, 0, 255))
            print('post', f, flush=True)
    else:
        seq, out = sys.argv[2], sys.argv[3]; have = {int(f[:-4]) for f in os.listdir(seq) if f.endswith('.png')}; n = round(END_T * FPS)
        if 0 not in have: sys.exit('frame 00000 is missing: render first')
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        base = None
        for i in range(n):
            if i in have:                       # frames rendered on twos are held
                p = os.path.join(seq, f'{i:05d}.png')
                raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
                base = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            im = compose(base.copy(), i / FPS, None)
            enc.stdin.write(np.clip(im * 255 + 0.5, 0, 255).astype(np.uint8).tobytes())
            if i % 48 == 0: print(f'post {i}/{n}', flush=True)
        enc.stdin.close(); sys.exit(enc.wait())


if __name__ == '__main__':
    main()
