"""Thumbnail: same candle, Earth | space.  python tools/thumb.py <earth.png> <space.png> <out.png>"""
import os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post as P
W, H = 1080, 1920; yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None]
def plate(p, dx):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5', '-pix_fmt', 'rgb24', 'thumb_tmp.png'], check=True)
    b = P.read_png('thumb_tmp.png')[..., :3].astype(np.float32) / 255; os.remove('thumb_tmp.png'); b = b[:, np.clip(np.arange(W) - dx, 0, W - 1)]
    l = (b @ np.array([.3, .55, .15], np.float32))[..., None]; b = np.clip(l + (b - l) * 1.18, 0, 1); return b * 0.55 + 0.45 * b * b * (3 - 2 * b)
E_, S_ = plate(sys.argv[1], -275), plate(sys.argv[2], 270)
edge = 540 + (yy - 1000) * -0.05; m = np.clip(xx - edge + 0.5, 0, 1)[..., None]; img = E_ * (1 - m) + S_ * m
bar = np.clip(7 - np.abs(xx - edge) + 0.5, 0, 1)[..., None]; img = img * (1 - bar) + bar
img = img * (1 - 0.62 * np.clip(1 - yy / 400, 0, 1) ** 0.8)[..., None]; img = np.ascontiguousarray(np.clip(img, 0, 1).astype(np.float32))
def line(txt, size, col, y, x=W / 2, maxw=990):
    s = P.sprite(txt, size, color=col, border=16); sc = min(1, maxw / s.shape[1]); d = s.copy(); d[..., :3] = 0
    P.blit(img, d, x + 7, y + 12, alpha=0.6, scale=sc); P.blit(img, s, x, y, scale=sc)
line('SAME CANDLE?!', 215, 'white', 215); line('EARTH', 150, '0xFFD21F', 1560, 268, 450); line('SPACE', 150, '0x4FD8FF', 1560, 812, 450)
P.write_png(sys.argv[3], np.clip(img * 255 + 0.5, 0, 255))
