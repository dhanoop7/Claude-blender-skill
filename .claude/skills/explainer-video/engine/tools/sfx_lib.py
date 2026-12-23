"""Sound effects made in code (numpy/scipy). sfx.py imports this, places sounds with put(sound, time, gain, pan), then calls finish()."""
import numpy as np, wave, os
from scipy import signal
from paths import ROOT
from edit import END_T, KIND

SR = 44100
DUR = END_T
N = int(SR * DUR)
rng = np.random.default_rng(3)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)


def t_of(n): return np.arange(n) / SR


def noise(n, color='white'):
    x = rng.standard_normal(n).astype(np.float32)
    if color == 'pink':
        b, a = [0.049922035, -0.095993537, 0.050612699, -0.004408786], [1, -2.494956002, 2.017265875, -0.522189400]
        x = signal.lfilter(b, a, x).astype(np.float32) * 4
    if color == 'brown':
        x = signal.lfilter([1], [1, -0.995], x).astype(np.float32) * 0.08
    return x


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'); return signal.sosfilt(sos, x).astype(np.float32)


def lp(x, f, order=2):
    sos = signal.butter(order, f, 'low', fs=SR, output='sos'); return signal.sosfilt(sos, x).astype(np.float32)


def hp(x, f, order=2):
    sos = signal.butter(order, f, 'high', fs=SR, output='sos'); return signal.sosfilt(sos, x).astype(np.float32)


def env(n, a, d, sus=1.0, curve=2.0):
    """attack a s, release d s at the end"""
    e = np.ones(n, np.float32) * sus
    na, nd = max(1, int(a * SR)), max(1, int(d * SR))
    e[:na] = np.linspace(0, 1, na) ** curve * sus
    if nd < n: e[-nd:] *= np.linspace(1, 0, nd) ** curve
    return e


SEC = [(0.0, 1.0)]


def put(x, t0, g=1.0, pan=0.0):
    g *= [v for a, v in SEC if t0 >= a][-1] if t0 >= 0 else SEC[0][1]
    i0 = int(t0 * SR)
    if i0 >= N: return
    if i0 < 0: x = x[-i0:]; i0 = 0
    x = x[:N - i0]
    gl, gr = g * np.sqrt(0.5 * (1 - pan)), g * np.sqrt(0.5 * (1 + pan))
    L[i0:i0 + len(x)] += x * gl; R[i0:i0 + len(x)] += x * gr


def norm(x):
    m = np.max(np.abs(x)) + 1e-9; return x / m


def segment(t0, t1): return int((t1 - t0) * SR)


# ---------------------------------------------------------------- building blocks
def whoosh(dur=0.45, lo=300, hi=4000, rev=False):
    """band noise whose energy moves from lo to hi (or hi to lo if lo > hi), swelled in the middle"""
    if lo > hi: lo, hi, rev = hi, lo, True
    n = int(dur * SR); x = noise(n, 'pink'); ph = np.linspace(0, 1, n)
    mid = np.sqrt(lo * hi)
    low, high = bp(x, lo, mid), bp(x, mid, hi)
    u = ph[::-1] if rev else ph
    out = (low * (1 - u) + high * u) * np.sin(np.pi * ph) ** 2.2
    hiss = hp(x, 2500) * np.sin(np.pi * ph) ** 4 * 0.3
    return norm(out + hiss)


def boom(dur=2.0, f0=55, f1=32, click=0.2):
    n = int(dur * SR); tt = t_of(n)
    f = f1 + (f0 - f1) * np.exp(-tt * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 2.6)
    rumble = lp(noise(n, 'brown'), 180) * np.exp(-tt * 1.8) * 1.5
    cl = hp(noise(n), 1500) * np.exp(-tt * 60) * click
    return norm(body + rumble * 0.6 + cl)


def crackle(dur, density=120, seed=1, bright=3000):
    n = int(dur * SR); x = np.zeros(n, np.float32); r = np.random.default_rng(seed)
    times = np.sort(r.uniform(0, dur, int(density * dur)))
    for tt in times:
        i = int(tt * SR); m = int(r.uniform(0.002, 0.012) * SR)
        if i + m >= n: continue
        burst = r.standard_normal(m).astype(np.float32) * np.exp(-np.linspace(0, 6, m)) * r.uniform(0.3, 1.0)
        x[i:i + m] += burst
    return norm(hp(x, bright * 0.3) + bp(x, bright * 0.6, min(16000, bright * 3)) * 0.6)


def tone(dur, f, dec=4.0, harm=((1, 1.0), (2.76, 0.5), (5.4, 0.25)), att=0.002):
    n = int(dur * SR); tt = t_of(n); x = np.zeros(n, np.float32)
    for h, a in harm: x += a * np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * dec * (1 + h * 0.3))
    x *= np.clip(tt / att, 0, 1)
    return norm(x)


def creak(dur, f=180, seed=2):
    n = int(dur * SR); tt = t_of(n); r = np.random.default_rng(seed)
    # stick-slip: pulse train with jittering rate, resonated
    rate = f * (1 + 0.3 * np.sin(2 * np.pi * r.uniform(0.5, 2) * tt) + 0.2 * r.standard_normal(n).cumsum() / np.sqrt(n) * 3)
    ph = np.cumsum(np.maximum(rate, 20)) / SR
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(np.float32)
    x = signal.lfilter([1], [1, -0.97], pulses * r.uniform(0.4, 1.0, n).astype(np.float32))
    x = bp(x, 300, 3500) + bp(x, 900, 1300) * 1.5
    return norm(x) * env(n, 0.08, 0.15)


def hum(dur, f=60, amt=(1, 0.5, 0.25, 0.12)):
    n = int(dur * SR); tt = t_of(n); x = np.zeros(n, np.float32)
    for i, a in enumerate(amt): x += a * np.sin(2 * np.pi * f * (i + 1) * tt + i)
    return norm(x)


def riser(dur, f0=200, f1=1600):
    n = int(dur * SR); tt = t_of(n); u = tt / dur
    f = f0 * (f1 / f0) ** u
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * 0.4 + np.sin(ph * 1.5) * 0.2 + bp(noise(n, 'pink'), 800, 6000) * u * 0.5
    return norm(x) * (u ** 1.6) * env(n, 0.01, 0.05)


def turbine(dur, whine=(900, 1500), level=1.0, seed=0):
    n = int(dur * SR); tt = t_of(n)
    roar = lp(noise(n, 'pink'), 1200) + lp(noise(n, 'brown'), 200) * 1.5
    f = np.linspace(*whine, n)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.08 + np.sin(2 * np.pi * np.cumsum(f * 1.51) / SR) * 0.04
    return norm(roar + w) * level


def splash(dur=1.4, seed=4):
    n = int(dur * SR); tt = t_of(n)
    x = bp(noise(n, 'pink'), 200, 7000) * np.exp(-tt * 3.2)
    bub = np.zeros(n, np.float32); r = np.random.default_rng(seed)
    for _ in range(40):
        i = int(r.uniform(0.05, dur * 0.8) * SR); m = int(0.05 * SR)
        if i + m >= n: continue
        f = r.uniform(400, 1400); s = t_of(m)
        bub[i:i + m] += np.sin(2 * np.pi * f * s * (1 + 3 * s)) * np.exp(-s * 70) * r.uniform(0.2, 0.6)
    return norm(x + bub * 0.5)


def beep(dur, f=880):
    return tone(dur, f, dec=10, harm=((1, 1.0), (2, 0.2)))


# ---------------------------------------------------------------- the edit
def sizzle(dur, seed=3):
    n = int(dur * SR); return crackle(dur, density=400, seed=seed, bright=6000) * 0.6 + bp(noise(n), 4000, 12000) * 0.25

def zap(dur=0.35, f0=3000, f1=400):
    n = int(dur * SR); tt = t_of(n); f = f0 * (f1 / f0) ** (tt / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)).astype(np.float32) + bp(noise(n), 2000, 9000) * np.exp(-tt * 20) * 0.5

def tick(f=4200): return tone(0.05, f, dec=60, harm=((1, 1), (2.3, 0.4)))

def pulse_laser(dur, rate, f=1900, seed=5):
    n = int(dur * SR); tt = t_of(n); out = np.zeros(n, np.float32)
    k = 0
    for t0 in np.arange(0, dur, 1 / rate):
        i = int(t0 * SR); x = tone(0.07, f * (1 + 0.05 * np.sin(k)), dec=50, harm=((1, 1), (1.5, 0.4), (3.1, 0.2)))
        out[i:i + len(x)] += x[:n - i]; k += 1
    return out


def click(f=1800, d=0.1): m = int(d * SR); return tone(d, f, dec=50) + bp(noise(m), 2000, 9000)[:len(tone(d, f, dec=50))] * env(m, 0.001, d * 0.8)
def thud(d=0.5): return boom(d, 120, 48, click=0.5)
def stamp(): m = int(0.5 * SR); tt = t_of(m); return norm(boom(0.5, 150, 55, click=0.9) + lp(noise(m), 900) * np.exp(-tt * 30) * 1.2)
def ding(f=1318, d=1.6): return tone(d, f, dec=3.0, harm=((1, 1), (2.0, 0.45), (3.01, 0.2), (4.2, 0.1)))
def pops(f=520): m = int(0.11 * SR); tt = t_of(m); return (np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * tt / 0.11)) / SR) * np.exp(-tt * 30)).astype(np.float32)
def paper(d=0.35, seed=4): m = int(d * SR); return norm(crackle(d, 260, seed, 4200) + bp(noise(m), 1800, 8000) * env(m, d * 0.3, d * 0.5) * 0.35)
def coin(k=0): return tone(0.5, (2637, 3136, 3520, 2960)[k % 4], dec=9, harm=((1, 1), (1.51, 0.6), (2.76, 0.4)))
def metalhit(f=420, d=1.2): return tone(d, f, dec=4, harm=((1, 1), (1.47, .7), (2.09, .6), (2.83, .45), (4.1, .3)))
def kaching(t0, g=0.2):
    put(click(2600, 0.08), t0, g); put(ding(2093, 1.4), t0 + 0.05, g * 0.55); put(ding(2637, 1.4), t0 + 0.11, g * 0.6)
    for k in range(5): put(coin(k), t0 + 0.12 + 0.05 * k, g * 0.25, pan=-0.3 + 0.15 * k)


def step(t0, g=0.2, pan=0): m = int(0.14 * SR); put(lp(noise(m), 1400) * env(m, 0.003, 0.12) + tone(0.14, 150, dec=30) * 0.8, t0, g, pan)
def bed(d, lo, hi, color='pink', a=0.15, r=0.2): m = int(d * SR); return norm(bp(noise(m, color), lo, hi)) * env(m, a, r)
def drone(d, f, a=0.4): m = int(d * SR); tt = t_of(m); return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.25 * np.sin(2 * np.pi * f * 2.003 * tt)).astype(np.float32) * env(m, a, 0.4)
def pizz(f, t0, g=0.1, pan=0): put(tone(0.45, f, dec=11, harm=((1, 1), (2, 0.55), (3, 0.28), (4, 0.12))), t0, g, pan)


def transitions():
    """a sound for every cut in edit.py"""
    for i, (c, k) in enumerate(KIND.items()):
        if k in 'hv': put(whoosh(0.40, 350, 5500 if i % 2 else 4200), c - 0.23, 0.34, pan=-0.25 if i % 2 else 0.25)
        if k == 'z': put(whoosh(0.5, 200, 3000), c - 0.36, 0.34); put(boom(0.7, 80, 40, click=0.1), c, 0.22)
        if k == 'f': put(whoosh(0.35, 600, 7000), c - 0.26, 0.28); put(thud(0.6), c, 0.25)


def finish():
    """call last: writes audio/sfx.wav"""
    mx = max(np.max(np.abs(L)), np.max(np.abs(R)))
    g = 0.89 / mx if mx > 0.89 else 1.0
    st = np.stack([L * g, R * g], 1)
    pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    os.makedirs(ROOT + '/audio', exist_ok=True)
    with wave.open(ROOT + '/audio/sfx.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print('sfx peak', mx, 'gain', g)
