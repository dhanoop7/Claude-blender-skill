
# ================================================================ lustig-specific
YEL, LIM, REDH, WHT = '0xFFD21F', '0x3DFF6E', '0xFF4A3D', 'white'
CUTS = [2.25, 4.55, 7.0, 9.35, 11.15, 14.7, 16.55, 18.1, 20.15, 22.95, 26.9, 28.85, 33.5, 36.0, 39.95, 44.05, 46.15, 47.85, 49.45, 54.0, 56.05, 58.65, 59.7, 64.95, 67.0, 71.65, 72.95, 74.35, 78.5]
# transition into each cut: h = whip left/right, v = whip up/down, f = white flash, z = zoom punch, c = soft (plain cut)
KIND = dict(zip(CUTS, 'h f h h v z f v h z c h h z c f h z c f h z c h h f v c f'.split()))
CAPS = [(1.75, 2.22, 'THIS MAN', WHT), (2.30, 2.78, 'SOLD', YEL), (2.80, 4.40, 'THE EIFFEL TOWER', WHT),
        (4.60, 5.45, 'CAME BACK', WHT), (5.50, 6.35, 'TO SELL IT', WHT), (6.38, 6.98, 'AGAIN', LIM),
        (7.75, 9.25, 'VICTOR LUSTIG', YEL), (9.40, 10.6, 'ONE DAY', WHT), (11.35, 12.1, 'RUSTING', REDH), (12.15, 13.05, 'COSTING PARIS', WHT), (13.08, 14.6, 'A FORTUNE', YEL),
        (14.85, 15.55, 'HE HAD AN', WHT), (15.58, 16.5, 'IDEA', YEL), (16.6, 18.05, 'FORGED PAPERS', REDH), (18.2, 20.1, 'FAKE OFFICIAL', YEL),
        (20.2, 21.6, '6 SCRAP DEALERS', WHT), (21.7, 22.9, 'LUXURY HOTEL', YEL), (23.0, 24.2, 'HIS SECRET', WHT), (24.75, 25.75, 'SELLING THE TOWER', WHT), (25.8, 26.85, 'FOR SCRAP', REDH),
        (27.0, 28.8, 'NOBODY COULD KNOW', WHT), (28.9, 30.0, 'ONE BUYER', WHT), (30.1, 31.5, 'ANDRÉ POISSON', YEL), (31.75, 33.45, 'WANTED TO BE IMPORTANT', WHT),
        (33.6, 34.8, 'HIS WIFE', WHT), (34.85, 35.95, 'NOT SO SURE', REDH), (37.35, 38.35, 'BRILLIANT', YEL), (38.5, 39.9, 'HE ASKED FOR A BRIBE', LIM),
        (40.0, 41.2, 'POISSON THOUGHT', WHT), (41.5, 43.1, 'ONLY A REAL OFFICIAL', WHT), (43.15, 44.0, 'IS THAT CORRUPT', YEL), (44.15, 45.4, 'HE PAID THE BRIBE', WHT), (45.45, 46.1, 'AND THE PRICE', LIM),
        (46.2, 47.8, 'OFF TO VIENNA', WHT), (47.9, 49.4, 'FULL OF CASH', LIM), (49.6, 50.7, 'AND POISSON?', WHT), (51.0, 52.0, 'TOO EMBARRASSED', YEL), (52.05, 53.6, 'TO TELL THE POLICE', WHT),
        (54.0, 54.9, 'HE CAME BACK', WHT), (54.95, 56.0, 'TO SELL IT AGAIN', LIM), (56.1, 57.1, 'THIS TIME', WHT), (57.15, 58.6, 'POLICE CALLED', REDH), (58.95, 59.65, 'VANISHED', YEL),
        (60.1, 61.6, 'THE STORY GOES', WHT), (62.2, 63.5, 'MOST FEARED GANGSTER', REDH), (63.55, 64.9, 'AL CAPONE', YEL), (65.0, 66.1, 'BORROWED HIS MONEY', WHT), (66.15, 66.98, 'GAVE IT ALL BACK', LIM),
        (67.1, 68.8, 'CAPONE WAS IMPRESSED', WHT), (68.85, 69.9, 'BY HIS HONESTY', YEL), (70.2, 71.6, 'A REWARD', LIM), (71.75, 72.9, 'FINALLY CAUGHT', REDH), (73.0, 74.3, 'ALCATRAZ', WHT),
        (74.45, 76.0, 'DEATH CERTIFICATE', WHT), (76.1, 77.2, 'HIS JOB?', WHT), (77.35, 78.45, 'SALESMAN', YEL), (78.6, 81.0, "HE WASN'T WRONG", YEL)]
END_T = 81.2
YPOS = [(16.55, 18.1, 1720), (71.65, 72.95, 1720), (30.1, 33.45, 1500), (39.95, 44.05, 1660), (74.35, 78.5, 1480), (7.0, 9.35, 1560), (26.9, 28.85, 1560), (63.5, 64.9, 1540), (18.1, 20.15, 1480), (0, 2.22, 1770), (78.5, 81.2, 1770), (33.5, 36, 1560), (56.05, 58.65, 1600), (47.85, 49.45, 1640), (54, 56.05, 1640), (14.7, 16.5, 1600), (67, 70, 1560)]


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


HITS = [2.95, 16.55 + 0.80, 22.95 + 2.85, 43.37, 44.47, 45.6, 55.15, 66.6, 72.10, 73.97, 79.2]


def punch(img, t):
    """tiny zoom kick on big impacts"""
    for h in HITS:
        if 0 <= t - h < 0.2: zoomed(img, 1 + 0.045 * (1 - smooth((t - h) / 0.2)))


def grade(img, t):
    """vibrant pop grade: saturation, gentle contrast, warm highlights, light vignette, fine grain"""
    global _VIG
    pops = any(a <= t < b for a, b in ((0, 2.25), (4.55, 7.0), (47.85, 49.45), (78.5, 99)))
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


