"""Thumbnail: dusk Paris + SOLD tower, B/W Lustig cutout in front, two-line title"""
import sys, os, numpy as np
sys.path.insert(0, 'D:/videos/lustig/tools')
import post as P
from scipy import ndimage
W, H = 1080, 1920; O = 'D:/videos/lustig/'
bg = P.read_png(O + 'ref/thumb_bg.png')[..., :3].astype(np.float32) / 255
lw = 1116; raw = np.fromfile(O + 'ref/lus.rgba', np.uint8); lh = raw.size // 4 // lw; L = raw.reshape(lh, lw, 4).astype(np.float32) / 255
yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
# vivid sunset grade, darker top for the title
lum = (bg @ np.array([.3, .55, .15], np.float32))[..., None]; bg = lum + (bg - lum) * 1.6
s = bg * bg * (3 - 2 * bg); bg = bg * 0.35 + s * 0.65; bg *= np.array((1.10, 0.98, 1.0), np.float32)
bg = np.clip(bg, 0, 1) * (1 - 0.62 * np.clip(1 - yy / 520, 0, 1) ** 0.8)[..., None]
# warm glow behind the tower and behind him
g = np.exp(-(((xx - 800) / 430) ** 2 + ((yy - 900) / 560) ** 2))[..., None]; bg = 1 - (1 - np.clip(bg, 0, 1)) * (1 - g * np.array((0.42, 0.20, 0.03), np.float32))
# cutout: place, keep only the main man (drop the hand/tower collage left of the shoulder)
ox, oy = -36, 850
A = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32)
x0, x1 = max(0, ox), min(W, ox + lw); y1 = min(H, oy + lh)
a = L[..., 3].copy(); lab, n = ndimage.label(a > 0.5); sz = ndimage.sum(a > 0.5, lab, range(1, n + 1)); a *= ndimage.binary_dilation(lab == 1 + int(np.argmax(sz)), iterations=3)
A[oy:y1, x0:x1] = a[:y1 - oy, x0 - ox:x1 - ox]; C[oy:y1, x0:x1] = L[:y1 - oy, x0 - ox:x1 - ox, :3]
gr = C @ np.array([.3, .59, .11], np.float32); gr = np.clip((gr - 0.5) * 1.18 + 0.52, 0, 1); blur = ndimage.gaussian_filter(gr, 2.0); gr = np.clip(gr + (gr - blur) * 0.7, 0, 1); C = np.repeat(gr[..., None], 3, 2) * np.array((1.02, 1.0, 0.97), np.float32)
out = ndimage.gaussian_filter(ndimage.binary_dilation(A > 0.5, iterations=9).astype(np.float32), 1.2)
sh = ndimage.gaussian_filter(np.roll(out, (18, 14), (0, 1)), 26)
img = bg * (1 - 0.65 * sh[..., None]); img = img * (1 - out[..., None]) + out[..., None]; img = img * (1 - A[..., None]) + C * A[..., None]
img *= (1 - 0.45 * np.clip((yy - 1600) / 320, 0, 1))[..., None]
img *= (1 - 0.30 * np.clip(((xx - 540) / 540) ** 2 * 0.6 + ((yy - 960) / 960) ** 2 * 0.4 - 0.2, 0, 1))[..., None]
img = np.ascontiguousarray(np.clip(img, 0, 1).astype(np.float32))
def line(txt, size, col, y, maxw=980):
    s = P.sprite(txt, size, color=col, border=14); sc = min(1, maxw / s.shape[1]); d = s.copy(); d[..., :3] = 0
    P.blit(img, d, W / 2 + 7, y + 11, alpha=0.6, scale=sc); P.blit(img, s, W / 2, y, scale=sc)
line('HE SOLD', 190, 'white', 170); line('THE EIFFEL TOWER', 170, '0xFFD21F', 330)
P.write_png(O + 'thumbnail.png', np.clip(img * 255 + 0.5, 0, 255))
