"""Stream-function solve for uniform flow (along +x) around a rounded-square hole: lap(psi)=0, psi=y far away, psi=0 in the
hole. |grad psi| stands in for stress: it piles up at sharp corners and stays gentle around round ones.
Writes assets/fields/<name>.npz with psi (normalised to the far-field) and mag (|grad psi| / far-field)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys, os

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
OUT = 'D:/videos/plane/assets/fields'


def solve(a, b, rc, name):
    x = np.linspace(-0.5, 0.5, N); X, Y = np.meshgrid(x, x)       # rows = y
    # rounded rectangle half-size (a, b), corner radius rc
    qx = np.maximum(np.abs(X) - (a - rc), 0); qy = np.maximum(np.abs(Y) - (b - rc), 0)
    inside = (np.hypot(qx, qy) <= rc) & (np.abs(X) <= a) & (np.abs(Y) <= b)
    fixed = inside.copy(); fixed[0, :] = fixed[-1, :] = fixed[:, 0] = fixed[:, -1] = True
    val = np.where(inside, 0.0, Y)
    idx = -np.ones(N * N, int); free = ~fixed.ravel(); idx[free] = np.arange(free.sum())
    rows, cols, data = [], [], []; rhs = np.zeros(free.sum())
    I = np.arange(N * N).reshape(N, N)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = I[1:-1, 1:-1].ravel(); nb = np.roll(np.roll(I, -di, 0), -dj, 1)[1:-1, 1:-1].ravel()
        m = free[src]; s = src[m]; nbm = nb[m]
        isf = free[nbm]
        rows += list(idx[s][isf]); cols += list(idx[nbm][isf]); data += [1.0] * int(isf.sum())
        np.add.at(rhs, idx[s][~isf], -val.ravel()[nbm[~isf]])
    k = free.sum()
    A = sp.csr_matrix((data, (rows, cols)), shape=(k, k)) - 4 * sp.identity(k, format='csr')
    sol = spl.spsolve(A.tocsc(), rhs)
    psi = val.ravel().copy(); psi[free] = sol; psi = psi.reshape(N, N)
    gy, gx = np.gradient(psi, x, x); mag = np.hypot(gx, gy); mag[inside] = 0
    np.savez_compressed(os.path.join(OUT, name + '.npz'), psi=psi.astype(np.float32), mag=mag.astype(np.float32), inside=inside)
    print(name, 'max', mag.max(), 'p99.9', np.percentile(mag[~inside], 99.9))


solve(0.15, 0.15, 0.004, 'square')
solve(0.15, 0.15, 0.15, 'round')
for r in (0.03, 0.06, 0.1):
    solve(0.15, 0.15, r, f'r{int(r * 100):02d}')
# window shapes for the modern fuselage: tall rounded window vs square window
solve(0.13, 0.13, 0.004, 'win_square')
solve(0.15, 0.11, 0.1, 'win_round')
