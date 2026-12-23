"""0 - 24.95 s: hook, Earth flame, no 'up', sphere."""
from fx import *
END_T = 68.2
CAM0 = Vector((-0.07, -0.45, 0.062)); LOOK0 = Vector((0.022, 0, 0.006))       # first frame = last frame, so the video loops


def space_set(energy=0.55, seed=4, tint=(0.80, 0.90, 1.0), ex=0.0, gl=0.45, amb=(0.010, 0.016, 0.035)):
    look(32, ex, 1.0, gl); cine_world(amb); return station(seed=seed, energy=energy, tint=tint, accent=min(1.0, energy * 1.6))


def prop_lights(k=1.0):
    area((-0.5, -0.55, 0.5), (0, 0, -0.03), 5.0 * k, 0.35, (1, 0.93, 0.85)); area((0.55, 0.35, 0.25), (0, 0, -0.03), 7 * k, 0.25, (0.25, 0.5, 1)); area((-0.5, 0.45, -0.1), (0, 0, -0.03), 4 * k, 0.25, (1, 0.35, 0.65))


def orbit(a, r, z): return Vector((math.sin(a) * r, -math.cos(a) * r, z))


@shot('s01', 0.0, 1.7)
def s01():
    space_set(); prop_lights(); root, w = candle(floaty=True); f = Flame(light=0.5); p = glove_arm(); L = lighter(); lf = Flame(light=0.25)
    sp = Dots(26, 0.0009, aglow('spk', (1.0, 0.6, 0.15), 14), seed=4, ghosted=True); rg = np.random.default_rng(5); d = rg.standard_normal((26, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; v = rg.uniform(0.05, 0.16, 26)[:, None]; c = camera(42, 3.2)
    def upd(t):
        g = pop(t, 0.04, 0.45, 1.5); f.at(t, lerp(0.25, 0.62, smooth((t - 0.2) / 1.4)), 0.0, lerp(0.45, 1.0, clamp(g, 0, 1.2)), 1.0); sv(w, 'g', 0.8 * clamp(g)); sv(w, 'b', 0)
        away = ease_in((t - 0.55) / 1.1); tip = Vector((0.006, -0.004, 0.006)) + Vector((0.20, -0.06, 0.05)) * away
        grip(p, L, tip, (-0.5, 0.15, 0.85), (0.75, -0.35, -0.6), twist=0); lf.root.location = tip; lf.root.rotation_euler = (0, 0.4, 0); lf.at(t, 0.85, 0.75, 0.38, 1.2 if t < 0.75 else 0.0)
        u = max(0, t); sp.set(np.array((0.004, -0.002, 0.004)) + d * v * u * 1.6, np.clip(1 - u / 0.7, 0, 1)); sp.o.hide_render = t > 0.72
        k = smooth(t / 1.7); q = CAM0.lerp(Vector((0.05, -0.37, 0.045)), k); place(c, q + shake(t, 0.35), LOOK0.lerp(Vector((0.012, 0, 0.008)), k), roll=math.radians(lerp(-3, 2, k)), focus=q.length)
    return upd


@shot('s02', 1.7, 3.35)
def s02():
    space_set(0.35); prop_lights(0.45); root, w = candle(floaty=True); f = Flame(light=0.7); rm = ripple_mat('rp', (0.10, 0.45, 1.0), 2.2); rp = ghost(sphere('rp', 1, (0, 0, 0.002), rm, 5)); c = camera(50, 5.6)
    def upd(t):
        m = lerp(0.35, 1.0, ease_out((t - 0.15) / 0.75)); b = smooth((t - 0.30) / 0.75); k = pop(t, 0.15, 0.95, 2.0); f.at(t, m, b, lerp(0.75, 1.25, k), 1.0); sv(w, 'g', 0.7 - 0.2 * b); sv(w, 'b', b)
        u = clamp((t - 0.95) / 0.6); rp.scale = (lerp(0.026, 0.12, ease_out(u)),) * 3; sv(rm, 'a', (1 - u) * (u > 0)); rp.hide_render = u <= 0 or u >= 1
        a = lerp(0.55, -0.15, smooth(t / 1.65)); place(c, orbit(a, lerp(0.30, 0.205, ease_out(t / 1.4)), lerp(0.045, 0.012, smooth(t / 1.65))) + shake(t, 0.18), (0, 0, lerp(0.004, -0.004, t)), roll=math.radians(lerp(5, -3, smooth(t / 1.65))))
    return upd


def room(moon=1.0):
    """cosy dark room on Earth: wooden table, teal wall, fairy lights, window"""
    look(36, 0.0, 1.0, 0.42); cine_world((0.012, 0.010, 0.020)); r, w = candle(h=0.12, holder=True, name='wx'); zt = r['base']
    plane('tbl', 3, 2.4, (0, 0.2, zt), wood('tw', (0.10, 0.032, 0.012), (0.27, 0.10, 0.035), 0.22)); wl = box('wall', (5, 0.05, 3), (0, 1.5, 0.6), mat_noise('wlm', (0.010, 0.055, 0.075), (0.015, 0.085, 0.11), 0.7, 5, 0.1))
    rg = random.Random(3); cols = ((1, 0.55, 0.15), (1, 0.32, 0.10), (1.0, 0.12, 0.35), (0.15, 0.6, 1.0)); ms = [glow(f'fy{i}', q, 7) for i, q in enumerate(cols)]
    for j in range(3):
        for i in range(13): x = -1.3 + i * 0.22; sphere('fl', 0.012, (x, 1.42, 0.62 + j * 0.42 - 0.16 * math.sin((i % 6) / 6 * math.pi) + rg.uniform(-.02, .02)), ms[(i + j) % 4], 2)
    for x, h_, m_ in ((-0.42, 0.20, (0.45, 0.03, 0.03)), (-0.36, 0.24, (0.05, 0.16, 0.30)), (-0.30, 0.18, (0.60, 0.35, 0.05))): box('book', (0.045, 0.16, h_), (x, 0.55, zt + h_ / 2), gloss('bk', m_, 0.5), 0.004)
    lathe('mug', [(0.0005, 0), (0.036, 0), (0.040, 0.01), (0.040, 0.09), (0.036, 0.09), (0.035, 0.012), (0.0005, 0.010)], gloss('mugm', (0.75, 0.20, 0.06), 0.2, coat=0.6)).location = (0.30, 0.45, zt)
    area((1.2, 0.6, 1.2), (0, 0, -0.05), 7 * moon, 0.6, (0.25, 0.45, 1)); area((-1.0, 0.7, 0.7), (0, 0, -0.03), 4 * moon, 0.4, (1.0, 0.30, 0.45)); area((-0.3, -1.0, 0.8), (0, 0, -0.05), 1.2 * moon, 0.8, (1, 0.8, 0.6)); point((0, 1.1, 0.9), 2.5, (0.3, 0.7, 1.0), 0.2)
    return r, w


UPM = ('upm', (1.0, 0.95, 0.88), 4.2)


@shot('s03', 3.35, 6.25)
def s03():
    r, w = room(); f = Flame(light=1.3); sv(w, 'g', 0.9); rm = [ripple_mat(f'hr{i}', HEAT, 1.5) for i in range(3)]; H = [ghost(sphere('hr', 1, (0, 0, 0), m, 5)) for m in rm]; c = camera(45, 2.8)
    def upd(t):
        f.at(t); hot = smooth((t - 1.4) / 0.5)
        for i, (o, m) in enumerate(zip(H, rm)): u = ((t - 1.4) / 1.5 + i / 3) % 1; q = lerp(0.014, 0.075, u); o.scale = (q * 0.85, q * 0.85, q * 1.25); o.location = (0, 0, 0.022 + 0.030 * u); sv(m, 'a', hot * math.sin(math.pi * u) ** 1.2 * 0.8); o.hide_render = hot <= 0
        k = smooth(t / 2.9); place(c, orbit(lerp(-0.75, 0.10, k), lerp(0.56, 0.34, k), lerp(0.12, 0.06, k)) + shake(t, 0.3), (0, 0, lerp(-0.01, 0.022, k)), roll=math.radians(lerp(3, -2, k)))
    return upd


@shot('s04', 6.25, 8.6)
def s04():
    r, w = room(); f = Flame(light=1.3); sv(w, 'g', 0.9); m = shaded(*UPM); A = []
    for i in range(6):
        a = i * math.pi / 3 + 0.3; R = 0.019; A.append((Arrow([(math.cos(a) * R * q, math.sin(a) * R * q, z) for q, z in ((0.75, 0.030), (0.80, 0.055), (0.95, 0.085), (1.35, 0.120), (1.9, 0.155))], 0.0026, m), i * 0.31 % 1))
    sm = aglow('hot', (1.0, 0.45, 0.10), 3.2, 0.5); D = Dots(70, 0.0009, sm, seed=2, ghosted=True); rg = np.random.default_rng(3); an, rr, ph = rg.uniform(0, 6.28, 70), rg.uniform(0.002, 0.016, 70), rg.uniform(0, 1, 70); c = camera(45, 4)
    def upd(t):
        f.at(t); on = smooth((t - 0.15) / 0.3); sv(m, 'a', on)
        for ar, p in A: u = (t * 0.85 + p) % 1; ar.at(clamp(u * 1.5 - 0.5), clamp(u * 1.5)) if on > 0 else ar.at(0, 0)
        u = (t * 0.55 + ph) % 1; q = rr * (1 + 2.2 * u); D.set(np.stack([np.cos(an + t) * q, np.sin(an + t) * q, 0.03 + u * 0.14], 1), np.sin(np.pi * u))
        k = smooth(t / 2.35); place(c, orbit(lerp(0.45, -0.25, k), lerp(0.40, 0.46, k), lerp(-0.035, 0.115, k)) + shake(t, 0.25), (0, 0, lerp(0.025, 0.078, k)), roll=math.radians(lerp(-3, 3, k)))
    return upd


@shot('s05', 8.6, 10.25)
def s05():
    r, w = room(1.2); f = Flame(light=1.3); sv(w, 'g', 0.9); m = shaded('cold', (0.16, 0.66, 1.0), 4.0); A = []
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.2; A.append((Arrow([(math.cos(a) * q, math.sin(a) * q, z) for q, z in ((0.125, -0.052), (0.085, -0.042), (0.050, -0.026), (0.028, -0.008), (0.0175, 0.012))], 0.0026, m), 0.05 * (i % 3)))
    c = camera(38, 4)
    def upd(t):
        f.at(t, tilt=(0, 0)); sv(m, 'a', smooth((t - 0.02) / 0.2))
        for ar, p in A: u = t * 1.15 - p; q = u if u < 1 else 1 + (u - 1) % 1; k1 = ease_out(min(1, u)); ar.at(clamp((u - 0.75) * 0.7, 0, 0.45), k1)
        k = smooth(t / 1.65); place(c, orbit(lerp(-0.6, 0.35, k), lerp(0.40, 0.31, k), lerp(-0.055, 0.045, k)) + shake(t, 0.25), (0, 0, lerp(-0.012, 0.004, k)), roll=math.radians(lerp(6, -3, k)))
    return upd


@shot('s06', 10.25, 12.25)
def s06():
    r, w = room(); f = Flame(light=1.4); sv(w, 'g', 0.9); m = shaded(*UPM); A = [Arrow([(s * 0.020, -0.004, 0.0), (s * 0.017, -0.004, 0.030), (s * 0.016, -0.004, 0.060), (s * 0.015, -0.004, 0.098)], 0.0024, m) for s in (-1, 1)]; c = camera(50, 4)
    def upd(t):
        k = pop(t, 0.35, 0.9, 1.3); f.at(t, H=lerp(0.036, 0.078, k), R=lerp(0.0098, 0.0085, k), light=lerp(1.1, 1.7, clamp(k))); sv(m, 'a', smooth((t - 0.1) / 0.2) * (1 - smooth((t - 1.6) / 0.3)))
        for a in A: a.at(clamp((t - 0.9) * 0.6), ease_out((t - 0.15) / 0.9))
        q = smooth(t / 2.0); place(c, orbit(lerp(0.30, -0.35, q), lerp(0.30, 0.34, q), lerp(-0.01, 0.055, q)) + shake(t, 0.2), (0, 0, lerp(0.010, 0.032, q)), roll=math.radians(lerp(-2, 3, q)))
    return upd


@shot('s07', 12.25, 13.55)
def s07():
    r, w = room(0.8); f = Flame(light=1.2); sv(w, 'g', 0.9); c = camera(60, 5.6)
    def upd(t):
        f.at(t, power=1 + 0.35 * smooth((t - 0.6) / 0.4)); k = ease_io(t / 1.3); place(c, orbit(lerp(-0.4, 0.05, k), lerp(0.30, 0.075, k), lerp(0.05, 0.026, k)) + shake(t, 0.12), (0, 0, lerp(0.014, 0.026, k)), roll=math.radians(lerp(-4, 2, k)))
    return upd


def soot(n, r, seed, mat):
    """branching cluster of little balls"""
    rg = random.Random(seed); P = [Vector((0, 0, 0))]
    while len(P) < n:
        q = rg.choice(P[-6:]); d = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized(); z = q + d * r * 1.7
        if all((z - o).length > r * 1.5 for o in P): P.append(z)
    c = sum(P, Vector()) / n; return instances('soot', [q - c for q in P], lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r), mat, scales=[rg.uniform(0.8, 1.2) for _ in P])


@shot('s08', 13.55, 16.4)
def s08():
    look(36, 0.0, 1.0, 0.5); void((1.0, 0.30, 0.02), (0.16, 0.018, 0.004), 0.30); g = NG('hotsoot'); a = g.val('a', 1); cc = g.cos(); g.emit(g.ramp(cc, [(0.0, (0.35, 0.025, 0.002)), (0.45, (1.0, 0.22, 0.01)), (1.0, (1.0, 0.66, 0.08))]), g.mul(a, g.add(0.35, g.mul(g.pow(cc, 1.5), 1.5))), 1.0)
    K = [(soot(24, 0.10, i, g.m), Vector(q), i) for i, q in enumerate(((0.02, 0.0, -0.15), (-0.75, 1.3, 0.6), (0.85, 1.6, -0.7), (0.6, 2.6, 1.3), (-0.9, 2.4, -1.2)))]
    d = aglow('ds', (1.0, 0.50, 0.10), 5, 0.6); D = Dots(420, 0.020, d, seed=5, ghosted=True); rg = np.random.default_rng(8); P = np.stack([rg.uniform(-2.2, 2.2, 420), rg.uniform(-1.6, 5, 420), rg.uniform(-3, 3, 420)], 1); sp = rg.uniform(0.5, 1.2, 420); s_ = rg.uniform(0.3, 1.3, 420); c = camera(45, 1.2); c.data.dof.aperture_fstop = 0.35
    def upd(t):
        z = (P[:, 2] + 3 + sp * t * 1.3) % 6 - 3; D.set(np.stack([P[:, 0] + 0.08 * np.sin(t * 3 + P[:, 1] * 4), P[:, 1], z], 1), s_)
        gl = 0.55 + 0.75 * smooth((t - 1.4) / 0.6); sv(g.m, 'a', gl)
        for o, q, i in K: o.location = q + Vector((0.04 * math.sin(t * 2 + i), 0, 0.22 * t if i else 0.05 * t)); o.rotation_euler = (t * 0.5 + i, t * 0.7, i)
        k = smooth(t / 2.85); y = lerp(-3.6, -1.75, ease_out(t / 2.6)); place(c, Vector((lerp(0.7, -0.35, k), y, lerp(-0.6, 0.25, k))) + shake(t, 1), (0, 0, -0.05), roll=math.radians(lerp(10, -8, k)), focus=abs(y))
    return upd


@shot('s09', 16.4, 18.75)
def s09():
    space_set(0.9, tint=(0.85, 0.94, 1.0)); prop_lights(1.0); root, w = candle(floaty=True); f = Flame(light=0.6, parent=root); sv(w, 'g', 0.7); sv(w, 'b', 0.1); c = camera(34, 5.6)
    def upd(t):
        f.at(t, 0.72, 0.0, 1.15); k = ease_io(t / 2.35); root.rotation_euler = (0.35 * math.sin(t), lerp(0.25, -2.6, k), 0.2); root.location = (0.02 * math.sin(t * 1.5), 0, 0.03)
        place(c, Vector((lerp(0.12, -0.08, k), lerp(-0.42, -0.30, k), lerp(-0.05, 0.06, k))) + shake(t, 0.4), (0, 0.0, 0.0), roll=lerp(-0.25, 2.5, k), focus=0.36)
    return upd


@shot('s10', 18.75, 20.25)
def s10():
    space_set(0.35); prop_lights(0.6); root, w = candle(floaty=True); f = Flame(light=0.7); sv(w, 'g', 0.7); m = shaded(*UPM); A = []
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3; A.append((Arrow([(math.cos(a) * q, math.sin(a) * q, z) for q, z in ((0.017, 0.028), (0.019, 0.052), (0.024, 0.076), (0.033, 0.100))], 0.0027, m), a))
    D = Dots(160, 0.0011, aglow('crumb', (1.0, 0.92, 0.8), 3), seed=2, ghosted=True); rg = np.random.default_rng(3); ia = rg.integers(0, 5, 160); u0 = rg.uniform(0.1, 1, 160); B = np.array([A[i][0].pt(q)[:] for i, q in zip(ia, u0)]); V_ = rg.standard_normal((160, 3)) * 0.030; c = camera(48, 5)
    def upd(t):
        f.at(t, lerp(0.15, 0.8, smooth((t - 0.6) / 0.8)), 0.0, 1.0); br = 0.62; k1 = ease_out(t / 0.35) if t < br else 0
        for ar, a in A: ar.at(0, k1 * (1 - 0.06 * math.sin(t * 40)))
        sv(m, 'a', 1.0); u = max(0, t - br); D.set(B + V_ * (1 - math.exp(-2.6 * u)), np.clip(1.1 - u / 0.8, 0, 1)); D.o.hide_render = t < br
        k = smooth(t / 1.5); place(c, orbit(lerp(-0.35, 0.3, k), lerp(0.36, 0.30, k), lerp(0.09, 0.03, k)) + shake(t, 0.25) + (shake(t * 5, 0.5) if br < t < br + 0.15 else Vector()), (0, 0, 0.034), roll=math.radians(lerp(4, -4, k)))
    return upd


@shot('s11', 20.25, 23.55)
def s11():
    space_set(0.30); prop_lights(0.6); root, w = candle(floaty=True); f = Flame(light=0.9); sv(w, 'g', 0.8); rm = [ripple_mat(f'rw{i}', (1.0, 0.42, 0.08), 2.4) for i in range(5)]; W_ = [ghost(sphere('rw', 1, (0, 0, 0), m, 5)) for m in rm]
    am = shaded('oa', (1.0, 0.95, 0.85), 4.0); dirs = [Vector(q).normalized() for q in ((1, -.2, 0.15), (-1, -.2, 0.15), (0, -.25, 1), (.75, -.2, .85), (-.75, -.2, .85), (.8, -.3, -.65), (-.8, -.3, -.65))]; A = [Arrow([tuple(d * q) for q in (0.034, 0.045, 0.056, 0.068)], 0.0023, am) for d in dirs]; c = camera(48, 5)
    def upd(t):
        m = smooth((t - 0.2) / 2.0); f.at(t, lerp(0.72, 1, m), 0.0, lerp(0.95, 1.30, ease_out(t / 3)))
        for i, (o, q) in enumerate(zip(W_, rm)): u = (t / 2.0 + i / 5) % 1; o.scale = (lerp(0.024, 0.13, u),) * 3; sv(q, 'a', smooth(t / 0.4) * (1 - u) ** 1.3 * min(1, u * 8))
        for i, a in enumerate(A): k1 = ease_out((t - 1.55 - 0.05 * i) / 0.45); a.at(clamp((t - 2.5) * 0.4), k1)
        sv(am, 'a', 1 - smooth((t - 2.95) / 0.3)); k = smooth(t / 3.3); place(c, orbit(lerp(0.5, -0.55, k), lerp(0.30, 0.36, k), lerp(-0.03, 0.06, k)) + shake(t, 0.25), (0, 0, 0.0), roll=math.radians(lerp(-7, 7, k)))
    return upd


@shot('s12', 23.55, 24.95)
def s12():
    space_set(0.25); prop_lights(0.4); root, w = candle(floaty=True); f = Flame(light=0.8); sv(w, 'g', 0.7); c = camera(55, 6.3)
    def upd(t):
        k = pop(t, 0.02, 0.55, 2.2); f.at(t, 1, 0.0, lerp(1.0, 1.35, k), 1.0); q = smooth(t / 1.4); place(c, orbit(lerp(-0.7, 0.2, q), lerp(0.215, 0.165, q), lerp(0.05, 0.0, q)) + shake(t, 0.12), (0, 0, 0.0), roll=math.radians(lerp(8, -4, q)))
    return upd
