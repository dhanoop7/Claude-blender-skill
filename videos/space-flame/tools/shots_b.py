"""24.95 s - end: oxygen, blue flame, exhaust, station 2012, cool flames, fire alarm, birthday, loop."""
from fx import *
from shots import space_set, prop_lights, orbit, room, CAM0, LOOK0, END_T


def o2(n, seed=3, r=0.0021):
    g = NG(f'o2{seed}'); c = g.cos(); g.val('a', 1); m = gloss(f'o2m{seed}', (0.02, 0.62, 0.95), 0.18, coat=0.8); b = NODES[(m.name, 'bsdf')]; b.inputs['Emission Color'].default_value = (0.0, 0.62, 1.0, 1); b.inputs['Emission Strength'].default_value = 1.1
    return Dots(n, r, m, pair=r * 1.5, sub=2, seed=seed)


def shell(n, seed, a, b):
    rg = np.random.default_rng(seed); d = rg.standard_normal((n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; return d, rg.uniform(a, b, n)[:, None], rg.uniform(0, 6.28, (n, 3))


@shot('s13', 24.95, 27.25)
def s13():
    space_set(0.22, amb=(0.010, 0.022, 0.06)); prop_lights(0.5); root, w = candle(floaty=False); f = Flame(light=0.9); sv(w, 'g', 0.8); D = o2(120); d, r, ph = shell(120, 4, 0.05, 0.19); c = camera(42, 5)
    def upd(t):
        f.at(t, 1, 0.0, 1.30); q = r - 0.012 * t; q = np.maximum(q, 0.034); D.set(d * q + 0.0022 * np.sin(t * 1.4 + ph), pop(t, 0.05, 0.5, 1.2) * np.clip((q[:, 0] - 0.033) / 0.004, 0, 1))
        k = smooth(t / 2.3); place(c, orbit(lerp(-0.55, 0.35, k), lerp(0.42, 0.33, k), lerp(0.11, 0.02, k)) + shake(t, 0.3), (0, 0, 0.0), roll=math.radians(lerp(-7, 4, k)))
    return upd


@shot('s14', 27.25, 28.95)
def s14():
    space_set(0.16, amb=(0.010, 0.022, 0.06)); root, w = candle(); f = Flame(light=1.0); sv(w, 'g', 0.8); H = o2(3, 8, 0.0052); D = o2(46, 9, 0.0024); d, r, ph = shell(46, 14, 0.045, 0.14); c = camera(50, 4)
    area((0.05, -0.30, 0.16), (0.05, -0.06, 0.02), 0.9, 0.12, (0.8, 0.95, 1)); area((0.2, 0.0, -0.1), (0.05, -0.06, 0.01), 0.7, 0.1, (0.3, 0.3, 1))
    def upd(t):
        f.at(t, 1, 0.0, 1.30); D.set(d * (r - 0.006 * t) + 0.002 * np.sin(t * 1.4 + ph))
        k = 0.010 * t; P = [(0.056 - k, -0.066 + k, 0.012 + 0.002 * math.sin(t * 2)), (0.082 - k * .8, -0.035, -0.014 + 0.002 * math.sin(t * 1.7 + 1)), (0.010, -0.085 + k * .6, -0.030 + 0.002 * math.sin(t * 2.2 + 2))]; H.set(P)
        q = smooth(t / 1.7); place(c, Vector((lerp(0.17, 0.10, q), lerp(-0.24, -0.27, q), lerp(0.055, -0.005, q))) + shake(t, 0.25), (lerp(0.045, 0.022, q), -0.03, 0.002), roll=math.radians(lerp(5, -5, q)), focus=0.20)
    return upd


@shot('s15', 28.95, 31.8)
def s15():
    space_set(0.20, amb=(0.008, 0.014, 0.05)); prop_lights(0.4); root, w = candle(); f = Flame(light=0.9); S_ = Dots(90, 0.00075, aglow('st', (1.0, 0.55, 0.12), 7), seed=3, ghosted=True); d, r, ph = shell(90, 6, 0.002, 0.024); lim = np.random.default_rng(2).uniform(0, 1, 90); c = camera(52, 5)
    def upd(t):
        b = smooth((t - 0.55) / 2.0); f.at(t, 1, b, lerp(1.30, 1.12, b), lerp(1.0, 0.72, b)); sv(w, 'g', lerp(0.8, 0.4, b)); sv(w, 'b', b)
        S_.set(d * r + 0.0016 * np.sin(t * 2 + ph), np.clip((lim * 2.4 + 0.35 - t) / 0.3, 0, 1)); k = smooth(t / 2.85); place(c, orbit(lerp(0.65, -0.30, k), lerp(0.25, 0.20, k), lerp(-0.04, 0.035, k)) + shake(t, 0.2), (0, 0, 0.0), roll=math.radians(lerp(6, -5, k)))
    return upd


@shot('s16', 31.8, 33.75)
def s16():
    space_set(0.10, amb=(0.004, 0.008, 0.04)); root, w = candle(floaty=True); f = Flame(light=1.0); sv(w, 'g', 0.45); sv(w, 'b', 1); area((0.3, 0.35, 0.2), (0, 0, -0.03), 3.0, 0.2, (0.15, 0.4, 1)); area((-0.35, 0.3, 0.0), (0, 0, -0.03), 2.0, 0.2, (0.6, 0.15, 1)); c = camera(52, 5.6)
    def upd(t):
        f.at(t, 1, 1, 1.25 + 0.03 * math.sin(t * 4), 1.05 + 0.18 * math.sin(t * 3.0)); k = smooth(t / 1.95); place(c, orbit(lerp(-0.9, 0.25, k), lerp(0.17, 0.27, k), lerp(-0.012, 0.03, k)) + shake(t, 0.2), (0, 0, lerp(0.002, -0.012, k)), roll=math.radians(lerp(-10, 3, k)))
    return upd


@shot('s17', 33.75, 36.15)
def s17():
    space_set(0.30, amb=(0.010, 0.014, 0.035)); prop_lights(0.6); root, w = candle(); f = Flame(light=0.9); sv(w, 'g', 0.45); sv(w, 'b', 1); H, hz = haze_ball('hz', (0.42, 0.44, 0.50)); D = Dots(130, 0.0016, gloss('exh', (0.30, 0.31, 0.34), 0.7), seed=5, sub=1); d, r, ph = shell(130, 7, 0, 1); c = camera(46, 5)
    def upd(t):
        f.at(t, 1, 1, 1.18); k = smooth(t / 2.4); H.scale = (lerp(0.030, 0.072, ease_out(t / 2.4)),) * 3; hz(t, 1.0 * smooth(t / 1.2), 0.42)
        q = 0.024 + 0.050 * (1 - (1 - np.clip(t * 0.6 - r * 0.6, 0, 1)) ** 2); D.set(d * q + 0.002 * np.sin(t * 1.5 + ph), np.clip((t * 0.6 - r[:, 0] * 0.6) * 6, 0, 1))
        place(c, orbit(lerp(0.6, -0.25, k), lerp(0.27, 0.34, k), lerp(0.06, 0.01, k)) + shake(t, 0.25), (0, 0, 0), roll=math.radians(lerp(5, -4, k)))
    return upd


@shot('s18', 36.15, 38.15)
def s18():
    space_set(0.22, amb=(0.010, 0.012, 0.03)); prop_lights(0.7); root, w = candle(); f = Flame(light=0.9); sv(w, 'b', 1); H, hz = haze_ball('hz', (0.44, 0.45, 0.50), 3); c = camera(46, 5)
    def upd(t):
        k = smooth(t / 2.0); f.at(t, 1, 1, lerp(1.15, 0.85, k), lerp(1.7, 1.4, k) * (1 + 0.10 * math.sin(t * 21))); sv(w, 'g', 0.35); H.scale = (0.066 - 0.010 * smooth((t - 0.25) / 0.5) + 0.004 * math.sin(t * 3),) * 3; hz(t * 1.6 + 2, lerp(0.60, 0.95, k), 0.40)
        place(c, orbit(lerp(-0.35, 0.45, k), lerp(0.33, 0.215, k), lerp(-0.05, 0.035, k)) + shake(t, 0.3), (0, 0, 0), roll=math.radians(lerp(-8, 5, k)))
    return upd


@shot('s19', 38.15, 39.7)
def s19():
    """the ventilation fan winds down"""
    look(32, 0, 1.0, 0.4); cine_world((0.015, 0.02, 0.04)); st = metal('fst', (0.62, 0.66, 0.72), 0.25); wh = gloss('fwh', (0.70, 0.72, 0.75), 0.4); dk = gloss('fdk', (0.02, 0.022, 0.03), 0.5); bl = gloss('fbl', (0.03, 0.22, 0.85), 0.25, coat=0.6); yl = gloss('fyl', (0.95, 0.55, 0.02), 0.4)
    B = Boxes(); rg = random.Random(3)
    for x in range(-3, 4):
        for z in range(-5, 6):
            if abs(x) < 1.5 and abs(z) < 1.5: continue
            B.add(rg.choice((wh, wh, wh, dk, bl)), (0.185, 0.05, 0.185), (x * 0.19, 0.045, z * 0.19))
    B.add(wh, (0.57, 0.05, 0.12), (0, 0.045, 0.245)); B.add(wh, (0.57, 0.05, 0.12), (0, 0.045, -0.245)); B.add(wh, (0.12, 0.05, 0.40), (0.245, 0.045, 0)); B.add(wh, (0.12, 0.05, 0.40), (-0.245, 0.045, 0)); B.build(0.008)
    du = lathe('duct', [(0.185, -0.01), (0.19, -0.03), (0.205, -0.03), (0.215, 0.0)], st, 72); du.rotation_euler = (-math.pi / 2, 0, 0); du2 = cyl('dk', 0.195, 0.01, (0, 0.16, 0), dk, 64, rot=(math.pi / 2, 0, 0)); du3 = lathe('dw', [(0.187, 0.0), (0.187, 0.16)], dk, 64); du3.rotation_euler = (-math.pi / 2, 0, 0)
    F = empty('fan', (0, 0.06, 0)); hub = lathe('hub', [(0.0005, -0.045), (0.022, -0.043), (0.042, -0.03), (0.046, 0.0), (0.046, 0.03)], bl, 48); hub.rotation_euler = (-math.pi / 2, 0, 0); hub.parent = F
    def blade(bm):
        for i in range(7):
            a = i * 2 * math.pi / 7; g = []
            for q in range(9):
                r_ = 0.04 + 0.140 * q / 8; tw = lerp(0.95, 0.45, q / 8); hw = lerp(0.020, 0.046, q / 8); sw = 0.35 * (q / 8) ** 1.5
                e = []
                for s in (-1, 1): u = a + sw + s * hw * math.cos(tw) / r_; e.append(bm.verts.new((math.cos(u) * r_, s * hw * math.sin(tw) * 0.8, math.sin(u) * r_)))
                g.append(e)
            for p, q in zip(g, g[1:]): bm.faces.new((p[0], p[1], q[1], q[0]))
    bd = bm_obj('bld', blade, bl, True); so = bd.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.004; bd.parent = F; mk = box('mk', (0.02, 0.006, 0.055), (0, -0.016, 0.135), yl, 0.002); mk.parent = F
    for k in range(1, 5): rope('gr', [(0.045 * k * math.cos(a), -0.028, 0.045 * k * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(49)]], 0.0022, st)
    for k in range(3): a = k * math.pi / 3; box('gs', (0.38, 0.004, 0.004), (0, -0.026, 0), st, rot=(0, a, 0))
    led = glow('led', (1.0, 0.05, 0.02), 9); sphere('ld', 0.008, (0.245, 0.012, 0.245), led)
    rb = [rope('rib', [(0, 0, 0)] * 20, 0.0035, gloss(f'rb{i}', (0.95, 0.22, 0.02), 0.6)) for i in range(3)]
    area((-0.7, -0.8, 0.8), (0, 0, 0), 8, 0.4, (1, 0.90, 0.80)); area((0.8, -0.5, -0.4), (0, 0, 0), 9, 0.3, (0.15, 0.45, 1)); area((0.0, 0.13, 0.0), (0, -1, 0), 3.0, 0.3, (0.1, 0.6, 1)); c = camera(38, 4)
    def upd(t):
        a = 16.0 * (t - t * t / (2 * 1.15)) if t < 1.15 else 16.0 * 0.575; v = max(0, 1 - t / 1.15); F.rotation_euler = (0, a, 0)
        for i, o in enumerate(rb):
            z = 0.09 * (1 - i); set_rope(o, [(0.02 * (i - 1) + 0.010 * math.sin(j * 0.6 - t * 14) * v * j / 19, -0.03 - 0.16 * j / 19 * lerp(0.35, 1, v), z + (0.018 * math.sin(j * 0.55 - t * 17 + i) * v + 0.02 * math.sin(j * 0.35 + i) * (1 - v)) * j / 19) for j in range(20)])
        k = smooth(t / 1.55); place(c, orbit(lerp(-0.75, 0.05, k), lerp(0.72, 0.62, k), lerp(0.20, 0.02, k)) + shake(t, 0.4), (0, 0, 0.0), roll=math.radians(lerp(7, -3, k)), focus=0.62)
    return upd


@shot('s20', 39.7, 42.0)
def s20():
    space_set(0.14, amb=(0.008, 0.010, 0.028)); prop_lights(0.5); root, w = candle(); f = Flame(light=0.9); sv(w, 'b', 1); H, hz = haze_ball('hz', (0.42, 0.43, 0.48), 3); c = camera(50, 5)
    def upd(t):
        s = kf(t, [(0, 0.95), (0.8, 0.72), (1.35, 0.50), (1.95, 0.16), (2.1, 0.0)]); fl = 1 + 0.35 * math.sin(t * 23) * math.sin(t * 7.1) * smooth(t / 0.7); p = clamp(kf(t, [(0, 0.9), (1.3, 0.62), (1.9, 0.35), (2.08, 0.0)]) * 1.5 * fl, 0, 1.8)
        f.at(t, 1, 1, s, p); sv(w, 'g', 0.40 * p); H.scale = (lerp(0.060, 0.066, t / 2.3),) * 3; hz(t * 1.2 + 5, lerp(0.75, 1.15, smooth(t / 2)), lerp(0.36, 0.20, smooth((t - 1.2) / 1.0)))
        k = smooth(t / 2.3); place(c, orbit(lerp(0.4, -0.30, k), lerp(0.25, 0.185, k), lerp(0.04, 0.0, k)) + shake(t, 0.25), (0, 0, 0), roll=math.radians(lerp(4, -6, k)))
    return upd


def outside(yaw=0.45, tilt=0.5):
    look(32, 0.0, 1.0, 0.4); stars(1.2); E, at = earth(100, (0, 60, -112)); r = iss(); r.location = (0, 6, 0); r.rotation_euler = (tilt, 0.15, yaw); s = sun(4.8, color=(1, 0.95, 0.86)); s.rotation_euler = (math.radians(48), 0, math.radians(-48)); s.data.angle = 0.01; return E, r


@shot('s21', 42.0, 43.65)
def s21():
    E, r = outside(); c = camera(32)
    def upd(t):
        k = smooth(t / 1.65); E.rotation_euler = (0.012 * t, 0, 0); place(c, Vector((lerp(9.0, 1.5, k), lerp(-12.0, -8.5, k), lerp(5.5, 4.6, k))) + shake(t, 6), (lerp(-0.4, 0.2, k), 6, lerp(-1.2, -1.9, k)), roll=math.radians(lerp(14, 3, k)))
    return upd


def chamber(loc=(0, 0, 0), s=1.0):
    """combustion chamber window: thick bolted ring"""
    st = metal('chs', (0.60, 0.63, 0.68), 0.28); dk = gloss('chd', (0.02, 0.022, 0.03), 0.4); root = empty('ch', loc); o = lathe('chr', [(0.100, 0.03), (0.100, -0.012), (0.106, -0.018), (0.140, -0.018), (0.146, -0.010), (0.146, 0.05)], st, 72); o.rotation_euler = (-math.pi / 2, 0, 0); o.parent = root
    for i in range(12): a = i * math.pi / 6; b = cyl('blt', 0.0075, 0.010, (0.123 * math.cos(a), -0.021, 0.123 * math.sin(a)), dk, 6, rot=(math.pi / 2, 0, 0)); b.parent = root
    root.scale = (s,) * 3; return root


@shot('s22', 43.65, 46.75)
def s22():
    space_set(0.55, seed=6, tint=(0.75, 0.86, 1.0)); p = crew(0); q = crew(1); f = Flame((0, 0, 0), 1.0, light=1.0); H = Vector((0.0, 0.62, 0.10)); f.root.location = H + Vector((-0.005, -0.33, -0.120)); dr = sphere('drp', 0.006, f.root.location, gloss('fuel', (1.0, 0.36, 0.03), 0.04, coat=1), 4)
    for sx in (-1, 1): rope('needle', [tuple(f.root.location + Vector((sx * 0.16, 0.02, -0.07))), tuple(f.root.location + Vector((sx * 0.052, 0, -0.012)))], 0.0014, metal('ndl', (0.85, 0.80, 0.70), 0.18))
    area((-0.7, -0.4, 0.6), H, 12, 0.5, (1, 0.86, 0.72)); area((0.8, 1.1, 0.6), H, 26, 0.3, (0.15, 0.5, 1)); area((-0.8, 1.2, 0.1), H, 16, 0.3, (1.0, 0.22, 0.45)); gl = point(f.root.location + Vector((0, 0.05, 0.05)), 1.6, (0.25, 0.55, 1.0), 0.05); c = camera(45, 2.8)
    def upd(t):
        sh = smooth((t - 1.55) / 0.35)
        float_pose(p, H + Vector((0.0, 0.05, -0.32)), 0.0, t, pitch=0.12, head=(0.10 - 0.06 * sh, 0.06 - 0.08 * smooth(t))); expr(p, up=0.9 * sh, wide=0.7 * sh, open=0.10 * sh, blink=blinks(t, 2.2) * (1 - sh)); eyes(p, -6, 0)
        float_pose(q, H + Vector((0.34, 0.50, -0.26)), 0.35, t, pitch=0.10, head=(0.12, 0.05), ph=2); expr(q, up=0.7 * sh, wide=0.5 * sh, blink=blinks(t, 0.8)); eyes(q, -8, 4)
        f.at(t, 1, 1, 1.35 + 0.05 * math.sin(t * 5), 1.0 + 0.15 * math.sin(t * 9)); h = PP.head_pt(p); k = smooth(t / 3.1); pos = h + Vector((lerp(-0.42, 0.10, k), lerp(-0.92, -0.66, k), lerp(-0.13, -0.10, k))); place(c, pos + shake(t, 0.4), h + Vector((0.02, 0, lerp(-0.07, -0.055, k))), roll=math.radians(lerp(-5, 3, k)), focus=(pos - h).length - 0.08)
    return upd


def lab():
    """inside the combustion chamber: dark metal drum, needles, port lights, fuel droplet at the origin"""
    look(36, 0.0, 1.0, 0.5); cine_world((0.004, 0.006, 0.014)); st = metal('lm', (0.30, 0.34, 0.42), 0.32); dr = lathe('drum', [(0.20, -0.45), (0.20, 0.0), (0.21, 0.02), (0.21, 0.05), (0.20, 0.07), (0.20, 0.30), (0.17, 0.34), (0.06, 0.36), (0.0005, 0.36)], st, 72); dr.rotation_euler = (-math.pi / 2, 0, 0)
    for i in range(10):
        a = i * math.pi / 5 + 0.3; p = (0.16 * math.cos(a), 0.335, 0.16 * math.sin(a)); sphere('pl', 0.009, p, glow(f'pl{i}', ((0.05, 0.5, 1.0), (0.9, 0.12, 0.7))[i % 2], 5), 2)
    nd = metal('ndl', (0.85, 0.80, 0.70), 0.18)
    for s in (-1, 1): rope('needle', [(s * 0.20, 0.0, 0.05), (s * 0.075, 0, 0.012)], 0.0016, nd)
    area((-0.10, -0.25, 0.12), (0, 0, 0), 0.45, 0.1, (0.6, 0.75, 1)); area((0.12, 0.25, 0.10), (0, 0, 0), 0.45, 0.12, (0.2, 0.4, 1)); area((-0.14, 0.22, -0.08), (0, 0, 0), 0.40, 0.12, (0.9, 0.10, 0.6))
    g = gloss('fuel', (1.0, 0.36, 0.03), 0.04, coat=1); b = NODES[('fuel', 'bsdf')]; b.inputs['Emission Color'].default_value = (1.0, 0.26, 0.02, 1); b.inputs['Emission Strength'].default_value = 0.35; return sphere('drop', 0.0075, (0, 0, 0), g, 5), b


def wob(o, t, amp=0.05): o.scale = (1 + amp * math.sin(t * 9), 1 + amp * math.sin(t * 9 + 2.1), 1 + amp * math.sin(t * 9 + 4.2))


@shot('s23', 46.75, 49.15)
def s23():
    d, b = lab(); f = Flame(light=0.6); c = camera(50, 5)
    def upd(t):
        wob(d, t); k = pop(t, 0.10, 0.5, 1.8); f.at(t, 1, lerp(0.15, 1.0, smooth((t - 0.2) / 0.6)), 1.30 * max(k, 0.02) + 0.02 * math.sin(t * 6), 1.0 if t > 0.1 else 0.0); d.location = (0.002 * math.sin(t * 2), 0, 0.002 * math.sin(t * 1.6))
        q = smooth(t / 2.4); place(c, orbit(lerp(-0.7, 0.25, q), lerp(0.27, 0.19, q), lerp(0.05, -0.01, q)) + shake(t, 0.2), (0, 0, 0), roll=math.radians(lerp(8, -4, q)))
    return upd


@shot('s24', 49.15, 50.9)
def s24():
    d, b = lab(); f = Flame(light=0.6); r = ripple_mat('van', (0.2, 0.55, 1.0), 2.5); o = ghost(sphere('van', 1, (0, 0, 0), r, 5)); c = camera(50, 5)
    def upd(t):
        wob(d, t, 0.03); g = smooth((t - 0.30) / 0.42); f.at(t, 1, 1, 1.30 + 0.12 * g, (1 - g) * (1 + 0.3 * math.sin(t * 40) * (0.25 < t < 0.7))); u = clamp((t - 0.55) / 0.55); o.scale = (lerp(0.028, 0.09, ease_out(u)),) * 3; sv(r, 'a', (1 - u) ** 1.5 * (u > 0) * 0.7); o.hide_render = not 0 < u < 1
        b.inputs['Emission Strength'].default_value = lerp(0.35, 0.10, g); q = smooth(t / 1.75); place(c, orbit(lerp(0.25, -0.15, q), lerp(0.19, 0.125, q), lerp(-0.01, 0.012, q)) + shake(t, 0.18), (0, 0, 0), roll=math.radians(lerp(-4, 5, q)))
    return upd


TH = [(0.0, (0.010, 0.0, 0.055)), (0.18, (0.10, 0.0, 0.30)), (0.38, (0.55, 0.0, 0.40)), (0.58, (0.95, 0.10, 0.06)), (0.78, (1.0, 0.45, 0.01)), (0.92, (1.0, 0.85, 0.10)), (1.0, (1.0, 1.0, 0.75))]


def thermal():
    """false-colour heat camera world: every surface is coloured by its temperature"""
    look(24, 0.0, 1.5, 0.35); void((0.015, 0.0, 0.07), (0.008, 0.0, 0.035), 1.0); v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'
    g = NG('thw'); g.val('a', 1); n = g.noise(9, 4); g.emit(g.ramp(g.add(g.mul(g.cos(), 0.12), g.mul(n, 0.22)), TH), 1.0, 1.0); dr = lathe('drum', [(0.20, -0.45), (0.20, 0.0), (0.21, 0.02), (0.21, 0.05), (0.20, 0.07), (0.20, 0.30), (0.17, 0.34), (0.06, 0.36), (0.0005, 0.36)], g.m, 72); dr.rotation_euler = (-math.pi / 2, 0, 0)
    g2 = NG('thn'); g2.emit(TH[2][1], 0.8, 1.0)
    for s in (-1, 1): rope('needle', [(s * 0.20, 0.0, 0.05), (s * 0.075, 0, 0.012)], 0.0016, g2.m)
    h = NG('thh'); a = h.val('a', 1); c = h.cos(); n = h.noise(1.3, 4, offs='mp', dist=0.8); hv = h.mul(h.pow(c, 0.85), h.add(0.80, h.mul(n, 0.42)), a); al = h.mul(h.front(), h.mr(hv, 0.02, 0.34)); h.emit(h.ramp(hv, TH), h.mul(al, 1.0), al); o = ghost(sphere('heat', 1, (0, 0, 0), h.m, 6)); return o, h.m


@shot('s25', 50.9, 53.15)
def s25():
    o, m = thermal(); rm = [ripple_mat(f'tr{i}', (1.0, 0.25, 0.10), 0.9) for i in range(3)]; R = [ghost(sphere('tr', 1, (0, 0, 0), q, 5)) for q in rm]; c = camera(50)
    def upd(t):
        k = pop(t, 0.0, 0.6, 1.7); o.scale = (lerp(0.018, 0.036, k) * (1 + 0.03 * math.sin(t * 7)),) * 3; o.rotation_euler = (t * 0.6, t * 0.4, t * 0.9); NODES[(m.name, 'mp')].inputs['Location'].default_value = (0, t * 0.5, t * 0.3); sv(m, 'a', 0.92 + 0.08 * math.sin(t * 5))
        for i, (x, q) in enumerate(zip(R, rm)): u = (t / 1.8 + i / 3) % 1; x.scale = (lerp(0.036, 0.10, u),) * 3; sv(q, 'a', (1 - u) * min(1, u * 6))
        q = smooth(t / 2.25); place(c, orbit(lerp(-0.5, 0.4, q), lerp(0.17, 0.235, q), lerp(-0.03, 0.03, q)) + shake(t, 0.25), (0, 0, 0), roll=math.radians(lerp(-7, 6, q)))
    return upd


@shot('s26', 53.15, 55.2)
def s26():
    space_set(0.45, seed=6, tint=(0.75, 0.86, 1.0)); p = crew(1); H = Vector((0, 0.45, 0.10)); area((-0.6, -0.4, 0.5), H, 9, 0.4, (1, 0.86, 0.74)); area((0.7, 0.9, 0.5), H, 24, 0.3, (0.15, 0.5, 1)); area((-0.7, 0.9, 0.0), H, 16, 0.3, (1.0, 0.25, 0.5))
    g = gloss('fuel', (1.0, 0.36, 0.03), 0.04, coat=1); NODES[('fuel', 'bsdf')].inputs['Emission Color'].default_value = (1.0, 0.26, 0.02, 1); NODES[('fuel', 'bsdf')].inputs['Emission Strength'].default_value = 0.25; d = sphere('drop', 0.0055, (0, 0, 0), g, 4); c = camera(50, 4)
    def upd(t):
        s = smooth((t - 0.35) / 0.5); float_pose(p, H + Vector((0, 0.05, -0.32)), 0.0, t, head=(0.02, 0.10 + 0.05 * math.sin(t))); expr(p, slit=0.55 * s, angry=0.45 * s, blink=max(blinks(t, 2.3), 0), press=0.2 * s); h = PP.head_pt(p); d.location = h + Vector((lerp(0.142, 0.072, smooth(t / 2.05)), -0.215, -0.030 + 0.003 * math.sin(t * 1.5))); wob(d, t, 0.03); eyes(p, -4, lerp(26, 20, smooth(t / 2.05)))
        k = smooth(t / 2.05); pos = h + Vector((lerp(0.20, 0.02, k), lerp(-0.62, -0.50, k), lerp(0.05, 0.0, k))); place(c, pos + shake(t, 0.25), h + Vector((0.036, 0, -0.022)), roll=math.radians(lerp(5, -4, k)), focus=lerp((pos - d.location).length, (pos - h).length - 0.09, smooth((t - 0.35) / 0.6)))
    return upd


def fire(loc, s=1.0, n=6, seed=3, light=30):
    """weightless fire: a cluster of round yellow flames"""
    rg = random.Random(seed); F = []
    for i in range(n): q = Vector((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(-1, 1))) * 0.105 * s; F.append((Flame(Vector(loc) + q, s * rg.uniform(1.8, 4.4), light=light / n), rg.uniform(0, 6)))
    def at(t, k=1.0, pw=0.85):
        for i, (f, ph) in enumerate(F): f.at(t + ph, 0.80 + 0.12 * math.sin(t * 3 + ph), 0.0, k * (1 + 0.16 * math.sin(t * 5.3 + ph * 2)), pw * (1 + 0.2 * math.sin(t * 9 + ph))); f.root.rotation_euler = (math.sin(ph + t) * 1.2, math.cos(ph * 2 + t * 0.7) * 1.2, 0)
    return at


def alarm(ys=(0.4, 2.2, 4.0)):
    """rotating red beacons on the ceiling"""
    m = glow('bcn', (1.0, 0.02, 0.01), 8); L = []
    for i, y in enumerate(ys):
        x = -0.55 if i % 2 else 0.55; cyl('bb', 0.055, 0.03, (x, y, 0.93), gloss('bbm', (0.05, 0.05, 0.06), 0.4), 32); sphere('bd', 0.045, (x, y, 0.89), m, 3); L.append((area((x * 0.8, y, 0.80), (0, y, -0.4), 1, 0.3, (1.0, 0.02, 0.01)), i))
    def at(t, e=48):
        for l, i in L: l.data.energy = e * (0.10 + 0.90 * (0.5 + 0.5 * math.sin(t * 9.5 - i * 1.2)) ** 2)
        NODES[('bcn', 'emit')].inputs[1].default_value = 3 + 14 * (0.5 + 0.5 * math.sin(t * 9.5)) ** 2
    return at


@shot('s27', 55.2, 57.4)
def s27():
    look(32, 0, 1.0, 0.45); cine_world((0.02, 0.006, 0.012)); station(seed=9, energy=0.16, tint=(0.8, 0.88, 1.0), accent=0.35); al = alarm(); P = [crew(0, ()), crew(1, ()), crew(2, ())]; fp = Vector((0.36, 1.75, -0.36)); fr = fire(fp, 1.7, 7, light=20); H, hz = haze_ball('sm', (0.22, 0.17, 0.16), 2, 4); H.location = fp + Vector((-0.05, 0, 0.05))
    rg = random.Random(4); J = [(box('bx', (rg.uniform(.05, .12), rg.uniform(.04, .09), rg.uniform(.05, .14)), (rg.uniform(-.7, .7), rg.uniform(0.3, 3.6), rg.uniform(-.7, .7)), gloss(f'jk{i}', rg.choice(((.8, .8, .82), (.05, .2, .7), (.95, .35, .02), (.9, .7, .05))), 0.4), 0.006), rg.uniform(0, 6)) for i in range(14)]; L0 = [o.location.copy() for o, _ in J]; c = camera(23, 8)
    def upd(t):
        al(t); fr(t, lerp(0.75, 1.15, smooth(t / 2))); H.scale = (0.36 + 0.05 * t,) * 3; hz(t * 2, 0.40, 0.25)
        float_pose(P[0], (-0.42 + 0.03 * t, 1.55, -0.12), -0.9, t, pitch=0.25, roll=-0.15, head=(0.1, -0.3), hands={'R': (0.02, 1.35, 0.10 + 0.03 * math.sin(t * 3))}); float_pose(P[1], (0.36, 3.3 + 0.10 * t, 0.28), 0.5, t, pitch=0.7, roll=0.3, ph=2, head=(-0.3, 0)); float_pose(P[2], (-0.45, 3.9, 0.12), -0.4, t, pitch=0.2, roll=-0.5, ph=4)
        for (o, ph), q in zip(J, L0): o.location = q + Vector((0.05 * math.sin(t + ph), 0.05 * t, 0.05 * math.cos(t * 0.8 + ph))); o.rotation_euler = (t * 0.8 + ph, t * 0.5, ph)
        k = smooth(t / 2.2); place(c, Vector((lerp(-0.45, 0.10, k), lerp(-1.35, -0.45, k), lerp(0.35, -0.05, k))) + shake(t * 1.5, 1.6), (0.08, 2.4, lerp(-0.05, -0.10, k)), roll=math.radians(lerp(-12, 6, k)), focus=2.8)
    return upd


@shot('s28', 57.4, 58.95)
def s28():
    look(32, 0, 1.0, 0.5); cine_world((0.03, 0.008, 0.012)); station(seed=9, energy=0.20, tint=(0.8, 0.88, 1.0), accent=0.3); al = alarm((0.2, 1.4, 3.0)); p = crew(2); H = Vector((0.0, 0.75, 0.10)); fp = H + Vector((0.075, -0.40, -0.105)); fr = fire(fp, 0.50, 4, 5, 4.5); K = Dots(60, 0.0016, aglow('emb', (1.0, 0.35, 0.05), 12), seed=3, ghosted=True); d, r, ph = shell(60, 5, 0.0, 1.0); area((0.75, 1.3, 0.5), H, 20, 0.3, (0.15, 0.4, 1)); c = camera(40, 9)
    def upd(t):
        al(t, 20); fr(t, lerp(0.8, 1.1, smooth(t / 1.2)), 0.7); u = (r + t * 0.5) % 1; K.set(np.array(fp) + d * u * 0.30 + 0.01 * np.sin(t * 3 + ph), np.sin(np.pi * u[:, 0]))
        float_pose(p, H + Vector((0, 0.05, -0.32)), 0.1, t, head=(0.10 - 0.12 * smooth((t - 0.5) / 0.5), 0.12), pitch=-0.05); expr(p, wide=0.9, up=0.4, inner=0.8, open=0.45 + 0.15 * math.sin(t * 5)); eyes(p, -14, -6 + 4 * t); h = PP.head_pt(p); k = smooth(t / 1.55)
        pos = h + Vector((lerp(0.34, 0.0, k), lerp(-0.98, -0.80, k), lerp(-0.16, -0.05, k))); place(c, pos + shake(t * 1.6, 0.9), h + Vector((0.02, 0, -0.07)), roll=math.radians(lerp(8, -5, k)), focus=(pos - h).length - 0.20)
    return upd


@shot('s29', 58.95, 60.3)
def s29():
    """sealed porthole: a hand against the glass, Earth outside"""
    look(32, 0, 1.0, 0.4); stars(1.0); E, at = earth(60, (12, 90, -60), 1.1); wh = gloss('w1', (0.62, 0.64, 0.68), 0.45); st = metal('w2', (0.60, 0.64, 0.70), 0.25); dk = gloss('w3', (0.03, 0.03, 0.04), 0.5); og = gloss('w4', (0.95, 0.30, 0.02), 0.4)
    o = lathe('wall', [(0.235, 0.16), (0.235, 0.03), (0.245, 0.0), (0.300, -0.012), (0.315, 0.0), (0.33, 0.02), (2.6, 0.02)], wh, 96); o.rotation_euler = (-math.pi / 2, 0, 0); o2_ = lathe('rng', [(0.232, 0.05), (0.232, 0.02), (0.250, 0.012), (0.252, 0.05)], dk, 96); o2_.rotation_euler = (-math.pi / 2, 0, 0)
    for i in range(20): a = i * math.pi / 10; cyl('bl', 0.012, 0.016, (0.275 * math.cos(a), -0.012, 0.275 * math.sin(a)), st, 6, rot=(math.pi / 2, 0, 0))
    B = Boxes(); rg = random.Random(2)
    for x in range(-4, 5):
        for z in range(-6, 7):
            if math.hypot(x * 0.22, z * 0.22) > 0.42: B.add(rg.choice((wh, wh, wh, dk, og if rg.random() < .3 else wh)), (0.205, 0.04, 0.205), (x * 0.22, 0.005, z * 0.22))
    B.build(0.01); box('hr', (0.34, 0.02, 0.022), (0, -0.05, -0.385), gloss('hb', (0.03, 0.16, 0.7), 0.3), 0.006)
    gm = NG('glass'); gm.val('a', 1); cg = gm.cos(); gm.emit((0.25, 0.5, 1.0), 0.02, 0.06); gl = ghost(cyl('gls', 0.234, 0.006, (0, 0.045, 0), gm.m, 64, rot=(math.pi / 2, 0, 0)))
    p = glove_arm(); al = area((0.8, -0.8, 0.9), (0, 0, 0), 1, 0.4, (1, 0.02, 0.01)); area((-0.6, -0.7, 0.5), (0, 0, 0), 5, 0.5, (0.85, 0.9, 1)); area((0, 0.6, 0.25), (0, -0.3, 0), 2.5, 0.4, (0.35, 0.6, 1)); c = camera(35, 5)
    def upd(t):
        hit = pop(t, 0.05, 0.22, 1.2); sl = 0.05 * smooth((t - 0.6) / 0.6); W_ = Vector((0.055, lerp(-0.22, 0.010, clamp(hit)), -0.105 - sl)); hand_to(p, W_, (-0.12, 0.10, 1.0), (0.55, -0.75, -0.65), twist=TW29, curl_=0.10, thumb=0.10, wrist_pitch=-8); al.data.energy = 60 * (0.08 + 0.92 * (0.5 + 0.5 * math.sin((t + 58.95 - 55.2) * 9.5)) ** 2)
        k = smooth(t / 1.35); place(c, Vector((lerp(-0.34, -0.06, k), lerp(-0.92, -0.72, k), lerp(0.18, 0.02, k))) + shake(t, 0.6) + shake(t * 6, 1.2) * (0.13 < t < 0.33), (0.0, 0, -0.01), roll=math.radians(lerp(7, -4, k)), focus=0.8)
    return upd


TW29 = 90


@shot('s30', 60.3, 62.1)
def s30():
    E, r = outside(0.75, 0.42); win = NODES[('isl', 'emit')]; win.inputs[0].default_value = (1.0, 0.03, 0.01, 1); L = point((0, 0, 0), 1, (1.0, 0.03, 0.01), 0.3); L.parent = r; L.location = (0, -2.0, -1.9); c = camera(34)
    def upd(t):
        b = (0.5 + 0.5 * math.sin((t + 60.3 - 55.2) * 9.5)) ** 2; win.inputs[1].default_value = 3 + 26 * b; L.data.energy = 900 * b; k = ease_io(t / 1.7); q = bpy.context.scene.objects['iss'].matrix_world @ Vector((0, -2.2, -0.8))
        place(c, q + Vector((lerp(0.8, 7.0, k), lerp(-3.4, -24, k), lerp(-0.1, 9.0, k))) + shake(t, 3), q.lerp(Vector((0, 6, -0.5)), k), roll=math.radians(lerp(-6, 9, k)))
    return upd


@shot('s31', 62.1, 64.25)
def s31():
    look(36, 0.0, 1.0, 0.45); cine_world((0.05, 0.02, 0.05)); p = flight(wife(ex=ALL + ('purse',)), (0.01, 0.30, 0.36)); dm = p['suit'].modifiers.new('puff', 'DISPLACE'); dm.strength = 0.005; dm.mid_level = 0; H = Vector((0, 0, 1.52)); box('wl', (6, 0.05, 4), (0, 2.0, 1.6), mat_noise('pw_', (0.25, 0.04, 0.16), (0.36, 0.06, 0.22), 0.7, 4, 0.1))
    rg = random.Random(6); BC = ((1.0, 0.10, 0.20), (1.0, 0.55, 0.02), (0.02, 0.45, 0.95), (0.05, 0.70, 0.25), (0.55, 0.10, 0.9))
    for i in range(16):
        x = rg.uniform(-1.1, 1.1); z = rg.uniform(1.3, 2.7); b = sphere('bal', rg.uniform(0.13, 0.18), (x, rg.uniform(1.2, 1.8), z), gloss(f'ba{i}', BC[i % 5], 0.18, coat=0.7), 4); b.scale.z = 1.18
    fy = [glow(f'fy{i}', q, 9) for i, q in enumerate(((1, .6, .2), (1, .25, .4), (.3, .7, 1)))]
    for i in range(22): sphere('fl', 0.014, (-1.3 + i * 0.125, 1.0, 2.05 - 0.22 * math.sin((i % 11) / 11 * math.pi)), fy[i % 3], 2)
    ck = Vector((0.0, -0.40, 1.225)); ic = gloss('ice_', (0.95, 0.80, 0.84), 0.35, coat=0.3); pk = gloss('pk', (0.95, 0.16, 0.36), 0.3, coat=0.5); ch = gloss('chc', (0.16, 0.05, 0.02), 0.4)
    lathe('cake', [(0.0005, 0.0), (0.112, 0.0), (0.112, 0.085), (0.106, 0.095), (0.0005, 0.097)], ic, 72).location = ck; lathe('drz', [(0.0005, 0.1005), (0.105, 0.1005), (0.1145, 0.094), (0.116, 0.080), (0.1125, 0.074)], pk, 72).location = ck
    for i in range(18): a = i * 2 * math.pi / 18; L_ = rg.uniform(0.012, 0.035); o = lathe('dr', [(0.0004, 0), (0.0055, 0.003), (0.0065, 0.008), (0.006, L_ + 0.01), (0.0004, L_ + 0.012)], pk, 14); o.location = ck + Vector((math.cos(a) * 0.1125, math.sin(a) * 0.1125, 0.072 - L_))
    instances('spr', [ck + Vector((math.cos(a) * r_, math.sin(a) * r_, 0.1025)) for a, r_ in [(rg.uniform(0, 6.28), 0.098 * math.sqrt(rg.random())) for _ in range(90)]], lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0022), gloss('sp', (1.0, 0.75, 0.05), 0.3))
    lathe('std', [(0.0005, -0.006), (0.15, -0.006), (0.152, 0.0), (0.0005, 0.0)], gloss('stdm', (0.85, 0.9, 0.95), 0.15, coat=0.8), 72).location = ck
    for i in range(14): a = i * 2 * math.pi / 14; sphere('chy', 0.0105, ck + Vector((math.cos(a) * 0.092, math.sin(a) * 0.092, 0.108)), ic if i % 2 else gloss('ry', (0.75, 0.01, 0.03), 0.12, coat=1), 3)
    tip = ck + Vector((0, 0, 0.097 + 0.078)); root, w = candle(r=0.0052, h=0.07, loc=tip, col=(0.10, 0.42, 0.95), drips=False, name='bw'); f = Flame(tip, 0.75, light=1.0); S_ = Smoke(tip + Vector((0, 0, 0.002)), 4, 0.34, 3, r=0.0026); area((-0.9, -1.0, 2.2), H, 44, 0.6, (1, 0.82, 0.66)); area((0.9, 0.7, 2.1), H, 34, 0.4, (1.0, 0.25, 0.5)); area((-0.9, 0.8, 1.6), H, 24, 0.4, (0.2, 0.5, 1)); c = camera(42, 3.2)
    def upd(t):
        bl = smooth((t - 0.80) / 0.25); out = 1 - smooth((t - 1.28) / 0.16); inh = smooth(t / 0.6) * (1 - bl); pose(p, pos=(0, 0, 0), yaw=0, lean=-0.10 - 0.10 * bl, head=(0.18, 0.0), hands={'L': ck + Vector((0.135, 0.05, -0.035)), 'R': ck + Vector((-0.135, 0.05, -0.035))}, elbows_out=0.0); curl(p, 'L', 0.25, 0.2); curl(p, 'R', 0.25, 0.2); expr(p, open=0.30 * inh, purse=0.95 * bl, up=0.5 * inh, blink=0.35 * bl, smile=0.35 * (1 - bl)); eyes(p, -14, 0)
        f.at(t, tilt=(0.004 * math.sin(t * 40) * bl, -0.030 * bl * (1 + 0.25 * math.sin(t * 33))), flick=1 + 3 * bl, power=out, H=lerp(0.046, 0.040, bl)); sv(w, 'g', 0.6 * out); S_.at(t - 1.36, 0.9 * smooth((t - 1.36) / 0.2), 0.30, wind=(0.03, -0.05))
        h = PP.head_pt(p); k = smooth(t / 2.15); tg = Vector((0, lerp(-0.12, -0.2, k), lerp(h.z - 0.10, h.z - 0.13, k))); place(c, tg + Vector((lerp(0.62, 0.32, k), lerp(-0.92, -0.72, k), lerp(0.10, 0.04, k))) + shake(t, 0.4), tg, roll=math.radians(lerp(5, -3, k)), focus=lerp(0.98, 0.70, k))
    return upd


@shot('s32', 64.25, 65.45)
def s32():
    look(32, 0.0, 1.0, 0.45); cine_world((0.05, 0.015, 0.05)); rg = random.Random(3); fy = [glow(f'fy{i}', q, 6) for i, q in enumerate(((1, .5, .1), (1, .15, .35), (.15, .5, 1), (.6, .2, 1)))]
    for i in range(40): sphere('fl', 0.022, (rg.uniform(-0.7, 0.7), rg.uniform(1.0, 1.5), rg.uniform(-0.5, 0.9)), fy[i % 4], 2)
    root, w = candle(r=0.0052, h=0.08, col=(0.10, 0.42, 0.95), drips=False, name='bw'); sv(w, 'g', 0.0); S_ = Smoke((0.0018, 0, 0.002), 6, 0.20, 5, r=0.0024, st=1.7, col=(0.70, 0.74, 0.90)); area((-0.3, 0.35, 0.25), (0, 0, 0.05), 2.5, 0.2, (0.4, 0.6, 1)); area((0.35, 0.3, 0.1), (0, 0, 0.05), 2.2, 0.2, (1, 0.3, 0.5)); area((-0.2, -0.4, 0.2), (0, 0, -0.03), 0.8, 0.3, (1, 0.85, 0.7)); c = camera(50, 3.5)
    def upd(t):
        S_.at(t + 0.55, 1.0, 0.17); k = smooth(t / 1.2); place(c, orbit(lerp(-0.35, 0.25, k), lerp(0.25, 0.30, k), lerp(0.0, 0.10, k)) + shake(t, 0.25), (0, 0, lerp(0.02, 0.075, k)), roll=math.radians(lerp(-5, 3, k)))
    return upd


@shot('s33', 65.45, END_T)
def s33():
    space_set(); prop_lights(); root, w = candle(floaty=True); f = Flame(light=0.7); sv(w, 'g', 0.5); sv(w, 'b', 1); D = 68.2 - 65.45; rm = ripple_mat('rp', (0.10, 0.45, 1.0), 1.6); rp = ghost(sphere('rp', 1, (0, 0, 0.002), rm, 5)); c = camera(42, 3.2)
    def upd(t):
        f.at(t, 1, 1, 1.22 * (1 + 0.03 * math.sin(t * 3)), 1.0 + 0.08 * math.sin(t * 4)); k = ease_io(t / D); u = clamp((t - 1.0) / 0.9); rp.scale = (lerp(0.026, 0.12, ease_out(u)),) * 3; sv(rm, 'a', (1 - u) * (u > 0)); rp.hide_render = u <= 0 or u >= 1
        a = orbit(0.55, 0.19, 0.03); q = a.lerp(CAM0, k); place(c, q + shake(t, 0.35) * (1 - k), Vector((0, 0, 0)).lerp(LOOK0, k), roll=math.radians(lerp(7, -3, k)), focus=q.length)
    return upd
