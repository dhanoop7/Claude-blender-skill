"""Thumbnail: golden sand in a hand (top) -> diagonal glowing seam -> mysterious black chip on a glowing grid (bottom).
Text: SAND  ->  ???"""
import sys, os, numpy as np
sys.path.insert(0, 'D:/videos/chip/tools')
import post as P
W, H = 1080, 1920
OUT = 'D:/videos/chip'


def warp(src, Z, cx, cy, ox, oy):
    h, w = src.shape[:2]
    ys = (np.arange(H) - oy) / Z + cy; xs = (np.arange(W) - ox) / Z + cx
    yi = np.clip(ys, 0, h - 1.001); xi = np.clip(xs, 0, w - 1.001)
    y0 = yi.astype(int); x0 = xi.astype(int); fy = (yi - y0)[:, None, None]; fx = (xi - x0)[None, :, None]
    return src[y0][:, x0] * (1 - fy) * (1 - fx) + src[y0 + 1][:, x0] * fy * (1 - fx) + src[y0][:, x0 + 1] * (1 - fy) * fx + src[y0 + 1][:, x0 + 1] * fy * fx


rd = lambda f: P.read_png(f'{OUT}/frames/{f}.png')[..., :3].astype(np.float32) / 255
sand = warp(rd('00040'), 1.0, 640, 600, 540, 660)
chip = warp(rd('01420'), 0.85, 640, 980, 540, 1440)


def grade(a, tint, sat, con, gain):
    lum = a @ np.array([0.3, 0.55, 0.15], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * sat
    a = np.clip((a - 0.5) * con + 0.5, 0, 1) * gain
    return np.clip(a * np.array(tint, np.float32), 0, 1)


sand = grade(sand, (1.08, 0.9, 0.7), 1.45, 1.25, 1.0)
chip = grade(chip, (0.85, 1.0, 1.1), 1.3, 1.25, 1.0)
yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
seam = 1000 + (xx - W / 2) * -0.22          # gentle diagonal
d = yy - seam                               # <0 sand, >0 chip
m = np.clip(0.5 + d / 3.0, 0, 1)[..., None]
img = sand * (1 - m) + chip * m
# glow along the seam: gold above, cyan below
g = np.exp(-np.abs(d) / 16)[..., None]
img = np.clip(img + g * np.where(d[..., None] < 0, np.array(P.GOLD, np.float32), np.array(P.CY, np.float32)) * 0.9, 0, 1)
img = np.clip(img + (np.exp(-np.abs(d) / 3.5)[..., None]) * 0.9, 0, 1)
# vignette
vig = 1 - 0.45 * np.clip(((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.35 - 0.05, 0, 1)
img = (img * vig[..., None]).astype(np.float32)
img = np.ascontiguousarray(img)

# ---- text
top = P.sprite_f('WHAT DID I MAKE?', 92, color='white', border=10, font=P.F_BLACK)
P.rrect(img, 60, 70, W - 60, 250, 40, (0.01, 0.012, 0.02), 0.72, border=P.GOLD, bw=4)
P.blit(img, top, W / 2, 160)
P.blit(img, P.sprite_f('SAND', 200, color='0xFFC23A', border=14, font=P.F_BLACK), 340, 470)
# arrow across the seam
P.arrow(img, (W / 2 + 150, 820), (W / 2 + 150, 1180), 22, (1, 1, 1), 1.0, head=70)
qq = P.sprite_f('???', 300, color='0x5CE0FF', border=16, font=P.F_BLACK)
b = P._box(0, 1060, W - 1, H - 1)
cyx, cyy = 540, 1480
dd = np.hypot(b[4] - cyx, b[5] - cyy) - 160
P.add_glow(img, b, dd, P.CY, 0.35, 90)
P.blit(img, qq, cyx, cyy)
P.write_png(f'{OUT}/thumbnail.png', np.clip(img * 255 + 0.5, 0, 255))
os.system(f'ffmpeg -v error -y -i {OUT}/thumbnail.png -q:v 2 {OUT}/thumbnail.jpg')
print('ok')
