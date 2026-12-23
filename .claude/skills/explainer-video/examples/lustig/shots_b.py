"""22.95 - 54 s: the secret, shh, the mark, the wife, the bribe, the payment, Vienna, shame."""
from kit import *
from shots_a import popset, meeting, seat_all


def show(objs, on):
    for o in objs: o.hide_render = not on


@shot('s11', 22.95, 26.9)
def s11():
    S, P, L_ = meeting(3, lust=False); H = 0.62; parts = eiffel(H, iron('tmi', 0.0), split=True); rg = random.Random(5); z0 = 0.752
    info = []
    for o in parts:
        a = rg.uniform(0, 6.28); r = 0.21 * math.sqrt(rg.random())
        info.append((o, o.location.copy(), Vector((math.cos(a) * r, math.sin(a) * r, 0.015 + 0.14 * (1 - r / 0.21) * rg.random())),
                     Euler((rg.uniform(-1.6, 1.6), rg.uniform(-1.6, 1.6), rg.uniform(-3, 3))), rg.uniform(0, 0.16) + 0.22 * (1 - o.location.z / H)))
    tg = tag('FOR\nSCRAP', 0.16, 0.13, REDC, (1, 1, 1), tsize=0.034, dy=0.0095); tg.location = (0, 0, 2)
    for o in tg.children:
        if o.name.startswith('string'): o.data.bevel_depth = 0.0025
    spot((0.0, -0.3, 2.35), (0, 0, 0.9), 420, (1, 0.82, 0.55), 26, 0.5, 0.05); area((1.6, 1.4, 1.8), (0, 0, 1), 60, 0.6, (0.3, 0.6, 1)); area((-1.2, -1.8, 1.5), (0, 0, 1), 22, 0.6, (1, 0.7, 0.45))
    du = mat_noise('dust', (0.5, 0.3, 0.18), (0.7, 0.45, 0.28), 1, 10, 0.1)
    
    c = camera(50, 2.8); hit = 2.85

    def upd(t):
        seat_all(P, t, 0.05)
        for i, (o, p0, p1, e, dl) in enumerate(info):
            u = t - hit - dl
            if u <= 0:
                j = 0.0025 * rng(t, hit - 0.25, hit); o.location = p0 + Vector((j * math.sin(t * 90 + i), j * math.cos(t * 80 + i), z0)); o.rotation_euler = (0, 0, 0); continue
            T_ = 0.24 + 0.22 * math.sqrt(max(0.02, p0.z / H)); k = min(1, u / T_); zz = p0.z + (p1.z - p0.z) * k * k; b = 0
            if 0 < u - T_ < 0.16: b = 0.03 * math.sin((u - T_) / 0.16 * math.pi)
            o.location = Vector((lerp(p0.x, p1.x, k), lerp(p0.y, p1.y, k), z0 + zz + b)); q = min(1, u / (T_ + 0.1)); o.rotation_euler = (e.x * q, e.y * q, e.z * q)
        s = pop(t, 3.35, 0.28); tg.scale = (max(1e-3, s),) * 3; tg.location = (0.02, -0.30, z0 + 0.36); tg.rotation_euler = (math.radians(-8), swing(t, 3.35, 0.3, 1.5, 2), 0)
        for o, a, sp, r in []:
            u = max(0, t - hit - 0.25); k = 1 - math.exp(-3 * u); o.location = (math.cos(a) * 0.34 * sp * k, math.sin(a) * 0.34 * sp * k, z0 + 0.02 + 0.07 * k * sp)
            g = r * math.sin(math.pi * min(1, u / 0.75)) * 1.6; o.scale = (max(1e-4, g),) * 3; o.hide_render = u <= 0 or g < 2e-4
        q = smooth(t / 3.95); a = lerp(-0.75, 0.32, q); r = lerp(1.75, 1.22, q); sh = 5 * math.exp(-4 * (t - hit)) if t > hit else 0.25
        place(c, Vector((math.sin(a) * r, -math.cos(a) * r, lerp(1.45, 1.14, q))) + shake(t * 2, sh * 0.5), (0, 0, lerp(1.06, 0.93, smooth(rng(t, 2.6, 3.5)))), focus=r - 0.05)
    return upd


@shot('s12', 26.9, 28.85)
def s12():
    look(36, gl=0.4); void((0.01, 0.07, 0.08), (0.0, 0.015, 0.03), 1); p = lustig(); bl = glow('b1', (1, 0.5, 0.2), 4); rg = random.Random(3)
    for i in range(22): sphere('b', rg.uniform(0.05, 0.1), (rg.uniform(-2, 2), rg.uniform(4, 6), rg.uniform(0.6, 3)), bl, 2)
    a, b, f = cinema((-1.5, -1.6, 2.1), (0, 0, 1.55), 75, (1, 0.72, 0.48), (1.4, 1.1, 1.9), 130, (0.1, 0.75, 0.8), (1.4, -1.8, 1.3), 9, (0.3, 0.5, 1)); a.data.size = 0.5
    c = camera(65, 2.0)

    def upd(t):
        pose(p, pos=(0, 0, 0), yaw=0, lean=0.08, head=(0.04, 0.10 * (1 - smooth(rng(t, 0.2, 0.9)))), hands={'L': (0.28, -0.1, 0.9), 'R': (-0.28, -0.1, 0.9)})
        h = PP.head_pt(p); k = ease_io(rng(t, 0.10, 0.62))
        PP.fk_arm(p, 'R', vlerp((-0.25, -0.30, 1.15), h + Vector((0.004, -0.150, -0.290)), k), twist=60, pole=(-0.7, -0.1, -1), aim=(0.02, 0.06, 1)); curl(p, 'R', 0.95, 0.75)
        for j in range(1, 4): p['rig'].pose.bones[f'finger2-{j}.R'].rotation_euler = (0.06, 0, 0)
        expr(p, smile=0.45 * smooth(rng(t, 0.9, 1.4)), slit=0.3, up=0.45 * smooth(rng(t, 0.5, 0.9)), blink=blinks(t, 1.4)); eyes(p, 0, 12 * math.sin(max(0, t - 0.7) * 5) * rng(t, 0.7, 0.9))
        u = smooth(t / 1.95); place(c, h + vlerp((0.50, -1.35, -0.05), (-0.22, -0.92, -0.02), u) + shake(t, 0.4), h + Vector((0, 0, -0.055)), roll=math.radians(lerp(3, -3, u)))
    return upd


def crown():
    r = empty('crown'); g = metal('cg', (1.0, 0.62, 0.15), 0.16)

    def f(bm):
        N = 70; a = []
        for i in range(N):
            an = 2 * math.pi * i / N; z = 0.05 + 0.055 * abs(((i / N * 7) % 1) * 2 - 1); R = 0.098
            a.append((bm.verts.new((R * math.cos(an), R * 1.12 * math.sin(an), 0)), bm.verts.new((R * 1.1 * math.cos(an), R * 1.22 * math.sin(an), z))))
        for i in range(N): p, q = a[i], a[(i + 1) % N]; bm.faces.new((p[0], q[0], q[1], p[1]))
    o = bm_obj('cr', f, g); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.005; o.parent = r
    js = [gloss('j1', (0.8, 0.0, 0.03), 0.05, coat=1), gloss('j2', (0.0, 0.15, 0.9), 0.05, coat=1)]
    for i in range(7): an = 2 * math.pi * i / 7; s = sphere('tip', 0.011, (0.108 * math.cos(an), 0.108 * 1.11 * math.sin(an), 0.108), g); s.parent = r
    for i in range(10): an = 2 * math.pi * i / 10; s = sphere('jw', 0.010, (0.101 * math.cos(an), 0.101 * 1.13 * math.sin(an), 0.024), js[i % 2]); s.parent = r
    return r


@shot('s13', 28.85, 33.5)
def s13():
    look(30, gl=0.4); void((0.03, 0.02, 0.09), (0.005, 0.004, 0.02), 1); plane('f', 30, 30, (0, 0, 0), gloss('fl', (0.035, 0.02, 0.09), 0.18))
    X = [-1.7, -1.02, 0.0, 0.85, 1.55]; P = [dealer(0), dealer(3), poisson(), dealer(2), dealer(1)]; cr = crown()
    for k, (p, x) in enumerate(zip(P, X)):
        y = -0.0 if k == 2 else 0.35 + 0.1 * (k % 2); pose(p, pos=(x, y, 0), yaw=0.0, hands={'L': (x + 0.27, y - 0.05, 0.86), 'R': (x - 0.27, y - 0.05, 0.86)}, head=(0, 0.06 * math.sin(k * 2)), elbows_out=0.1)
    s = spot((0, -2.3, 4.0), (0, 0, 1), 2600, (1, 0.83, 0.55), 24, 0.25, 0.06); area((0, 3.5, 3.2), (0, 0, 1.3), 520, 2.5, (0.45, 0.25, 1)); fl = area((0.8, -2.4, 1.6), (0, 0, 1.5), 4, 0.7, (1, 0.8, 0.65)); area((-3, -3.5, 2.5), (0, 0, 1.2), 90, 2, (0.3, 0.35, 1))
    c = camera(42, 2.8)

    def upd(t):
        x = kf(t, [(0.0, -1.7), (0.35, -1.0), (0.62, 1.5), (0.95, 0.0)]); s.rotation_euler = (Vector((x, 0.1, 1.1)) - s.location).to_track_quat('-Z', 'Y').to_euler(); fl.data.energy = 26 * smooth(rng(t, 1.0, 1.6))
        p = P[2]; pr = smooth(rng(t, 2.2, 3.2)); pose(p, pos=(0, -0.05, 0.012 * pr), yaw=0, lean=-0.05 * pr, head=(-0.10 * pr, 0.02 * math.sin(t * 2)), hands={'L': (0.28, -0.05, 0.88), 'R': (-0.28, -0.05, 0.88)}, elbows_out=0.12 + 0.2 * pr)
        for q in 'LR': curl(p, q, 0.4, 0.3)
        expr(p, up=0.8 * rng(t, 0.95, 1.15) * (1 - 0.5 * pr), wide=0.7 * rng(t, 0.95, 1.1) * (1 - pr), smile=0.85 * pr, blink=blinks(t, 1.0)); eyes(p, 10 * rng(t, 3.4, 3.7), 0)
        h = PP.head_pt(p); k = rng(t, 3.35, 3.72); z = 0.60 * (1 - k * k); bn = 0.03 * abs(math.sin((t - 3.72) * 14)) * math.exp(-7 * (t - 3.72)) if t > 3.72 else 0
        cr.matrix_world = Matrix.Translation(h + Vector((0, 0.012, 0.062 + z + bn))) @ Matrix.Rotation(0.5 * (1 - k) + 0.07, 4, 'Y') @ Matrix.Rotation(3 * (1 - k), 4, 'Z'); show(cr.children, t >= 3.3)
        u = smooth(rng(t, 0.75, 4.3)); pos = vlerp((1.35, -4.3, 1.15), (-0.16, -1.22, 1.50), u)
        place(c, pos + shake(t, 0.5), vlerp((0, 0, 1.15), h + Vector((0, 0, 0.02)), smooth(rng(t, 0.6, 2.2))), roll=math.radians(lerp(5, -2, u)), focus=(pos - h).length - 0.05)
    return upd


@shot('s14', 33.5, 36.0)
def s14():
    look(34, gl=0.35); salon(wall=(0.42, 0.09, 0.13), w=6, d=5.4); p = wife(); q = poisson(2, ('up', 'smile', 'inner', 'blink', 'sad'))
    cinema((-1.6, -1.8, 2.2), (0, -0.4, 1.5), 85, (1, 0.8, 0.62), (1.6, 1.1, 2.3), 110, (0.35, 0.5, 1), (1.6, -2.2, 1.3), 20, (1, 0.5, 0.55)); qm = gloss('qm', (1.0, 0.62, 0.02), 0.25, coat=0.6)
    Q = [text3d('?', sz, 'black', qm, ext=0.02, bevel=0.006) for sz in (0.34, 0.2, 0.24)]; c = camera(52, 2.2)

    def upd(t):
        a = smooth(rng(t, 0.9, 1.5)); pose(p, pos=(0.0, -0.5, 0), yaw=lerp(0.45, -0.05, a), head=(0.05, lerp(-0.3, 0.12, a)), hands={'L': (-0.13, -0.80, 1.10), 'R': (0.12, -0.83, 1.13)}, elbows_out=0.5)
        for s_ in 'LR': curl(p, s_, 0.35, 0.3)
        expr(p, angry=0.35, slit=0.5 * a, press=0.6 * a, sad=0.35 * a, browL=1.0 * a, blink=blinks(t, 2.0)); eyes(p, 0, 14 * (1 - a))
        pose(q, pos=(0.62, 0.75, 0), yaw=-0.35, head=(0, 0.1 * math.sin(t * 3)), hands={'L': (0.75, 0.32, 1.12), 'R': (0.42, 0.36, 1.12)}); expr(q, up=0.7, smile=0.3)
        h = PP.head_pt(p)
        for i, o in enumerate(Q):
            k = pop(t, 1.35 + 0.16 * i, 0.3, 2.2); o.scale = (max(1e-3, k),) * 3; o.location = h + Vector(((-0.20, 0.23, 0.10)[i], 0.20, (0.28, 0.24, 0.42)[i] + 0.012 * math.sin(t * 4 + i)))
            o.rotation_euler = (math.pi / 2, math.radians((-14, 12, 4)[i]), math.radians(16 * math.sin(t * 2 + i)))
        u = smooth(t / 2.5); place(c, h + vlerp((-0.65, -1.75, 0.05), (0.18, -1.22, 0.03), u) + shake(t, 0.5), h + Vector((0.03, 0, lerp(-0.12, 0.06, u))), roll=math.radians(lerp(-4, 3, u)))
    return upd


@shot('s15', 36.0, 39.95)
def s15():
    look(32, gl=0.4); S = salon(wall=(0.05, 0.07, 0.26), w=6, d=5.4); round_table((0, 0, 0), 0.40, 0.74); chair((-0.82, 0, 0), math.pi / 2); chair((0.82, 0, 0), -math.pi / 2); L_ = lustig(); P = poisson()
    cyl('cn', 0.012, 0.14, (0.0, 0.27, 0.81), S['cream']); sphere('fm', 0.013, (0, 0.27, 0.90), S['bulb']); cyl('cb', 0.04, 0.02, (0, 0.27, 0.75), S['gilt']); point((0, 0.22, 0.95), 14, (1, 0.6, 0.25), 0.04)
    area((0.6, -1.6, 2.2), (-0.6, 0, 1.1), 75, 0.7, (1, 0.8, 0.58)); area((1.9, 1.6, 2.2), (0, 0, 1.2), 90, 0.8, (0.35, 0.5, 1)); area((-1.9, 1.6, 2.2), (0, 0, 1.2), 80, 0.8, (1, 0.45, 0.2)); c = camera(45, 2.4)

    def upd(t):
        k = ease_io(rng(t, 2.35, 3.05)); sit(L_, (-0.80, 0, 0), math.pi / 2, hands={'L': (-0.28, 0.17, 0.80), 'R': (-0.30, -0.16, 0.80)}, lean=0.16 + 0.12 * smooth(t / 2), head=(0.0, 0.05 * math.sin(t * 2)))
        PP.fk_arm(L_, 'R', vlerp((-0.34, -0.17, 0.83), (-0.11, -0.13, 0.90), k), twist=lerp(10, 88, k), elbow_drop=0.09, elbow_out=0.06); rb = 0.10 * math.sin(t * 16) * rng(t, 3.1, 3.25); curl(L_, 'R', 0.28 + rb, 0.35 + rb); curl(L_, 'L', 0.3, 0.2)
        expr(L_, smile=0.5 + 0.3 * k, slit=0.4, up=0.5 * k, open=0.22 * abs(math.sin(t * 8)) * (1 - k), blink=blinks(t, 0.7)); sh_ = rng(t, 2.9, 3.2)
        sit(P, (0.80, 0, 0), -math.pi / 2, hands={'L': (0.50, -0.17, 0.62), 'R': (0.50, 0.17, 0.62)}, lean=0.10 - 0.14 * smooth(sh_), head=(0.12 * sh_, 0)); expr(P, up=0.9 * sh_ + 0.2, wide=0.8 * sh_, open=0.28 * sh_, blink=blinks(t, 2.2)); eyes(P, -12 * sh_, 0)
        a = smooth(t / 2.6); b = smooth(rng(t, 2.3, 3.5)); pos = vlerp((0.55, -2.05, 1.95), (1.00, -0.62, 1.32), a).lerp(Vector((0.62, -0.62, 1.22)), b); tg = vlerp((-0.45, 0.0, 1.05), (-0.62, 0.02, 1.16), a).lerp(Vector((-0.40, -0.06, 1.02)), b)
        place(c, pos + shake(t, 0.5), tg, roll=math.radians(lerp(-3, 4, smooth(t / 3.95))), focus=lerp((pos - Vector((-0.5, 0, 1.2))).length, (pos - Vector((-0.10, -0.12, 0.92))).length, b))
    return upd


@shot('s16', 39.95, 44.05)
def s16():
    look(34, gl=0.35); void((0.03, 0.22, 0.30), (0.01, 0.06, 0.12), 1.0); p = poisson()
    cinema((-1.5, -1.9, 2.1), (0, 0, 1.5), 90, (1, 0.82, 0.64), (1.5, 1.2, 2.1), 120, (0.1, 0.8, 0.9), (1.6, -2, 1.2), 18, (0.5, 0.6, 1))
    cm = gloss('cld', (0.93, 0.95, 1.0), 0.9); bs = NODES[('cld', 'bsdf')]; bs.inputs['Emission Color'].default_value = (0.8, 0.9, 1, 1); bs.inputs['Emission Strength'].default_value = 0.32
    cl = empty('cl'); sm = []
    for x, z, r in ((0, 0, .20), (-.17, -.02, .145), (.17, -.02, .145), (-.09, .11, .145), (.10, .11, .15), (-.10, -.11, .13), (.10, -.11, .13), (0, .14, .13)): o = sphere('c', r, (x, 0, z), cm, 4); o.scale = (1, 0.35, 1); o.parent = cl
    for r in (0.03, 0.045, 0.06): sm.append(sphere('s', r, (0, 0, 0), cm, 3))
    bd = empty('bd'); bd.parent = cl; bd.location = (0, -0.115, 0.01); g = metal('mg', (1, 0.65, 0.18), 0.2)

    def star(bm):
        n = 24; a = [bm.verts.new(((0.085 if i % 2 else 0.104) * math.cos(math.pi * i / n), 0, (0.085 if i % 2 else 0.104) * math.sin(math.pi * i / n))) for i in range(2 * n)]
        r = bmesh.ops.extrude_face_region(bm, geom=[bm.faces.new(a)]); bmesh.ops.translate(bm, vec=(0, -0.015, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    s = bm_obj('star', star, g); s.parent = bd
    for r_, y_, col in ((0.074, -0.018, (0.02, 0.08, 0.6)), (0.052, -0.022, (0.95, 0.95, 0.95)), (0.030, -0.026, (0.75, 0.01, 0.03))): o = cyl('ck', r_, 0.008, (0, y_, 0), gloss(f'k{r_}', col, 0.35, coat=0.5), 48, rot=(math.pi / 2, 0, 0)); o.parent = bd
    for x, col in ((-0.032, (0.02, 0.08, 0.6)), (0.032, (0.75, 0.01, 0.03))): o = box('rb', (0.045, 0.006, 0.13), (x, 0.004, -0.11), gloss(f'r{x}', col, 0.5), rot=(0, x * 5, 0)); o.parent = bd
    ev = box('env', (0.23, 0.012, 0.14), (0, -0.14, -0.02), mat_noise('en', (0.7, 0.55, 0.32), (0.8, 0.65, 0.4), 0.8, 10, 0.05)); ev.parent = cl; fr = bundle(); fr.parent = ev; fr.location = (0, 0.0, 0.05); fr.rotation_euler = (math.pi / 2, 0, 0)
    stp = stamp_text('LEGIT!', 0.085, LIME); c = camera(50, 3.2)

    def upd(t):
        nd = rng(t, 3.2, 3.5); pose(p, pos=(0, 0, 0), yaw=0.12, lean=0.02, head=(-0.07 + 0.10 * math.sin(nd * math.pi * 2), -0.12), hands={'L': (0.24, -0.16, 1.08), 'R': (-0.28, -0.05, 0.9)}); h = PP.head_pt(p)
        PP.fk_arm(p, 'R', h + Vector((-0.045, -0.150, -0.215)), twist=60, pole=(-0.6, -0.2, -1), aim=(0.25, 0.25, 1)); curl(p, 'R', 0.85, 0.4)
        expr(p, up=0.5 + 0.3 * math.sin(t * 2), smile=0.95 * smooth(rng(t, 3.2, 3.7)), inner=0.3 * (1 - rng(t, 3, 3.4)), slit=0.25, blink=blinks(t, 1.8)); eyes(p, 16, -12)
        for i, o in enumerate(sm): k = pop(t, 0.12 + 0.12 * i, 0.22); o.scale = (max(1e-3, k),) * 3; o.location = h + Vector((0.09 + 0.045 * i, 0.04, 0.155 + 0.065 * i + 0.006 * math.sin(t * 3 + i)))
        k = pop(t, 0.46, 0.4, 1.2); cl.scale = (max(1e-3, k),) * 3; cl.location = h + Vector((0.07, 0.10, 0.56 + 0.010 * math.sin(t * 2.2)))
        z = pop(t, 1.45, 0.32); e = pop(t, 0.6, 0.3); ev.scale = (max(1e-3, e * (1 - smooth(rng(t, 1.3, 1.5)))),) * 3; bd.scale = (max(1e-3, z),) * 3
        bd.rotation_euler = (0, 0, 2 * math.pi * ease_out(rng(t, 1.45, 2.2)) + 0.25 * math.sin(t * 2)); ev.rotation_euler = (0, 0.1 * math.sin(t * 4), 0)
        q = ease_in(rng(t, 3.25, 3.42)); show(stp.children, t >= 3.25); stp.location = cl.location + Vector((0.02, -0.20, -0.10)); stp.rotation_euler = (0, math.radians(-12), 0); stp.scale = (lerp(3, 1, q),) * 3
        u = smooth(t / 4.1); place(c, h + vlerp((0.75, -2.15, 0.02), (-0.32, -1.85, 0.16), u) + shake(t, 0.4 + (3 if 3.42 < t < 3.56 else 0)), h + Vector((0.03, 0, lerp(0.16, 0.22, u))), roll=math.radians(lerp(3, -3, u)), focus=2.0)
    return upd


@shot('s17', 44.05, 46.15)
def s17():
    look(34, gl=0.45); void((0.10, 0.02, 0.05), (0.03, 0.01, 0.02), 1); plane('t', 5, 5, (0, 0, 0), gloss('vel', (0.22, 0.005, 0.02), 0.6)); rg = random.Random(8); bl = glow('bl', (1, 0.55, 0.2), 6)
    for i in range(26): sphere('b', rg.uniform(0.02, 0.05), (rg.uniform(-1.3, 1.3), rg.uniform(1.6, 2.6), rg.uniform(0.1, 1.5)), bl, 2)
    en = box('env', (0.24, 0.16, 0.012), (0, 0, 0), mat_noise('en', (0.62, 0.45, 0.24), (0.75, 0.58, 0.34), 0.8, 10, 0.05), 0.003); nt = box('nt', (0.17, 0.08, 0.01), (0.0, 0.07, 0.001), note_mat()); nt.parent = en
    ls = cyl('wx', 0.017, 0.006, (0, 0, 0.008), gloss('wax', (0.6, 0.0, 0.01), 0.25, coat=0.5)); ls.parent = en
    ST = []
    for i in range(54):
        col, row = i % 18, i // 18; gx = (col % 6 - 2.5) * 0.185; gy = (col // 6) * 0.105 + 0.16
        ST.append((bundle(), Vector((gx + rg.uniform(-.008, .008), gy, row * 0.024 + 0.001)), 1.42 + 0.0105 * i + rg.uniform(0, 0.03), rg.uniform(-0.08, 0.08)))
    B, ub = bills(50, 3); bs = [(rg.uniform(0, 6.28), rg.uniform(0.5, 1.5), rg.uniform(0.6, 1.5), rg.uniform(2, 7)) for _ in range(50)]
    area((-0.9, -0.5, 1.2), (0, 0.1, 0), 26, 0.4, (1, 0.78, 0.5)); area((0.9, 0.9, 0.7), (0, 0.1, 0), 22, 0.4, (1, 0.35, 0.25)); area((0.8, -0.9, 0.5), (0, 0, 0), 6, 0.5, (0.4, 0.55, 1)); c = camera(45, 2.5)

    def upd(t):
        h = 0.42; k = ease_in(rng(t, 0.12, h)); en.location = (0.0, lerp(-0.2, -0.02, k), 0.007 + 0.45 * (1 - k)); en.rotation_euler = (0.6 * (1 - k), 0, 0.25 + 1.2 * (1 - k))
        for o, p, t0, r in ST: k = ease_in(rng(t, t0, t0 + 0.16)); o.location = p + Vector((0, 0, 0.75 * (1 - k))); o.rotation_euler = (0, 0, r + 1.0 * (1 - k)); show(o.children, t >= t0)
        u0 = t - 1.58

        def f(i):
            a, v, w_, s = bs[i]
            if u0 <= 0: return (0, 0, -9), Matrix.Identity(3), 0.01
            return (math.cos(a) * v * 0.95 * u0, 0.25 + math.sin(a) * v * 0.5 * u0, 0.05 + w_ * u0 - 1.0 * u0 * u0), Euler((u0 * s + a, u0 * s * 0.6, a)).to_matrix(), 0.62
        ub(f); B.hide_render = u0 <= 0; u = smooth(t / 2.1); q = 4 * math.exp(-8 * (t - h)) if h < t < 1.4 else (3.5 if 1.5 < t < 1.95 else 0.3)
        place(c, vlerp((-0.45, -0.62, 0.42), (0.28, -0.98, 0.34), u) + shake(t * 3, q), vlerp((0, 0, 0.02), (0, 0.16, 0.08), smooth(rng(t, 0.9, 1.6))), roll=math.radians(lerp(-7, 3, u)))
    return upd


@shot('s18', 46.15, 47.85)
def s18():
    look(34, gl=0.35); void((0.12, 0.09, 0.05), (0.04, 0.03, 0.02), 1); plane('mp', 6, 6, (0, 0, 0), mat_noise('par', (0.50, 0.33, 0.14), (0.78, 0.6, 0.33), 0.85, 3.0, 0.15)); rg = random.Random(3); ink = gloss('mk', (0.12, 0.06, 0.02), 0.8)
    for i in range(-12, 13): box('g', (0.002, 6, 0.0006), (i * 0.18, 0, 0.0006), ink); box('g', (6, 0.002, 0.0006), (0, i * 0.18, 0.0006), ink)
    mt = mat_noise('mtn', (0.16, 0.30, 0.20), (0.75, 0.72, 0.6), 0.9, 14, 0.5)
    for i in range(26):
        x, y, h = rg.uniform(-0.7, 1.1), rg.uniform(0.75, 1.1), rg.uniform(0.10, 0.22)

        def cone(bm):
            bmesh.ops.create_cone(bm, cap_ends=False, segments=9, radius1=h * 0.9, radius2=0.002, depth=h)
            for v in bm.verts: v.co.x *= rg.uniform(.8, 1.2)
        bm_obj('m', cone, mt).location = (x, y, h / 2)
    gt = mat_noise('tr', (0.03, 0.16, 0.04), (0.08, 0.30, 0.08), 0.9, 20, 0.5)
    instances('fr', [Vector((rg.uniform(-1.2, 1.3), rg.uniform(0.28, 0.75), 0.02)) for _ in range(130)], lambda b: bmesh.ops.create_cone(b, cap_ends=False, segments=7, radius1=0.02, radius2=0, depth=0.06), gt)
    pts = [Vector((lerp(-0.85, 0.95, k / 60), 0.05 + 0.10 * math.sin(k / 60 * 5.2), 0.006)) for k in range(61)]; rd = glow('rd', (1, 0.05, 0.03), 1.6)
    ds = [rope('d', [tuple(pts[i]), tuple(pts[i + 1])], 0.0085, rd) for i in range(0, 60, 2)]
    for nm, p in (('PARIS', pts[0]), ('VIENNA', pts[-1])):
        g = empty('pin', p); o = sphere('ph', 0.032, (0, 0, 0.15), gloss('pn' + nm, (0.8, 0.01, 0.02) if nm == 'PARIS' else (0.0, 0.16, 0.95), 0.12, coat=1), 3); o.parent = g; o = cyl('ps', 0.004, 0.14, (0, 0, 0.07), metal('pm', (0.8, 0.8, 0.8), 0.2)); o.parent = g
        text3d(nm, 0.085, 'rock', gloss('lb' + nm, (0.55, 0.01, 0.015), 0.4), ext=0.010, loc=(p.x, p.y - 0.13, 0.011), rot=(0, 0, 0))
    e = eiffel(0.24, iron('ei'), 'mt'); e.location = pts[0] + Vector((-0.05, 0.16, 0))
    blk = gloss('tb', (0.01, 0.012, 0.015), 0.25, coat=0.6); rdm = gloss('trd', (0.6, 0.01, 0.02), 0.25, coat=0.6); bs = metal('tbr', (0.95, 0.62, 0.2), 0.2); cars = []

    def wheels(g, xs):
        for x in xs:
            for y in (-0.026, 0.026): o = cyl('w', 0.014, 0.006, (x, y, 0.014), rdm, 20, rot=(math.pi / 2, 0, 0)); o.parent = g
    g = empty('loco')
    for o in [cyl('bo', 0.024, 0.085, (0.012, 0, 0.044), blk, rot=(0, math.pi / 2, 0)), box('cab', (0.04, 0.056, 0.058), (-0.045, 0, 0.053), rdm, 0.004), cyl('ch', 0.008, 0.032, (0.038, 0, 0.078), blk), cyl('ct', 0.012, 0.008, (0.038, 0, 0.095), bs),
              sphere('dm', 0.011, (0.006, 0, 0.068), bs), box('bs', (0.13, 0.044, 0.012), (-0.005, 0, 0.022), blk), cyl('fr', 0.02, 0.004, (0.056, 0, 0.044), bs, rot=(0, math.pi / 2, 0))]: o.parent = g
    wheels(g, (-0.045, -0.005, 0.035)); cars.append((g, 0.0)); wn = glow('wn', (1, 0.7, 0.3), 5)
    for k in range(3):
        g = empty('car')
        for o in (box('cb', (0.12, 0.052, 0.046), (0, 0, 0.046), gloss(f'cr{k}', (0.01, 0.10, 0.34), 0.25, coat=0.6), 0.005), box('ct', (0.122, 0.044, 0.008), (0, 0, 0.073), bs, 0.003)): o.parent = g
        for x in (-0.04, -0.013, 0.013, 0.04): o = box('wn', (0.016, 0.0535, 0.016), (x, 0, 0.052), wn); o.parent = g
        wheels(g, (-0.04, 0.04)); cars.append((g, 0.141 + k * 0.132))
    pf = gloss('pf', (0.85, 0.85, 0.88), 1.0); PF = [sphere('p', 1, (0, 0, 0), pf, 2) for _ in range(16)]
    area((-1.2, -0.9, 1.5), (0.1, 0, 0), 45, 0.5, (1, 0.82, 0.55)); area((1.6, 0.9, 1.0), (0.2, 0, 0), 26, 0.5, (0.4, 0.6, 1)); c = camera(40, 3.0)

    def at(s):
        k = s / 1.85 * 60; i = max(0, min(59, math.floor(k))); d = pts[i + 1] - pts[i]; return pts[i].lerp(pts[i + 1], k - i), math.atan2(d.y, d.x)

    def upd(t):
        S_ = lambda tt: 0.16 + (1.62 * smooth(tt / 1.7) if tt > 0 else 0.35 * tt); s = S_(t)
        for g, off in cars: p, a = at(s - off); g.location = p; g.rotation_euler = (0, 0, a)
        hp, ha = at(s)
        for i, d in enumerate(ds): d.hide_render = (2 * i + 1) / 60 * 1.85 > s
        for i, o in enumerate(PF):
            age = (t * 9 + i) % 16 / 9; sp, _ = at(S_(t - age) + 0.038); r = 0.010 + 0.035 * (age / 1.8) ** 0.7; o.location = sp + Vector((0, 0.01 * age, 0.105 + 0.10 * age ** 0.7)); o.scale = (max(1e-4, r * (1 - (age / 1.8) ** 4)),) * 3
        u = smooth(t / 1.7); place(c, Vector((hp.x - 0.34 + 0.30 * u, -0.92, lerp(0.62, 0.80, u))) + shake(t, 0.4), (hp.x + lerp(-0.07, 0.11, u), 0.05, 0.05), roll=math.radians(lerp(-4, 3, u)), focus=1.12)
    return upd


@shot('s19', 47.85, 49.45)
def s19():
    R = popset(((0.95, 0.42, 0.0), (1.0, 0.62, 0.03)), 0.85); p = lustig(); cs, hg = suitcase(0.66, 0.42, 0.20); cs.location = (0, -0.62, 0.90); box('tb', (2.6, 0.8, 0.05), (0, -0.62, 0.872), wood('tw'), 0.01); box('tf', (2.6, 0.7, 0.86), (0, -0.62, 0.42), gloss('tfm', (0.5, 0.02, 0.02), 0.6))
    B, ub = bills(90, 6); rg = random.Random(2); bs = [(rg.uniform(-1, 1), rg.uniform(-0.5, 0.5), rg.uniform(1.1, 2.6), rg.uniform(3, 9), rg.uniform(0, 0.8)) for _ in range(90)]
    area((-1.6, -2.6, 2.6), (0, -0.3, 1.4), 150, 0.8, (1, 0.88, 0.7)); area((1.8, 0.8, 2.2), (0, 0, 1.4), 120, 0.7, (1, 0.6, 0.2)); g = point((0, -0.60, 1.20), 0, (1, 0.72, 0.25), 0.15); cf = confetti(60, 3); c = camera(42)

    def upd(t):
        R.rotation_euler = (0, t * 0.3, 0); k = pop(t, 0.10, 0.4, 1.1); hg.rotation_euler = (-1.95 * k, 0, 0); g.data.energy = 14 * clamp(k)
        pose(p, pos=(0, 0.02, 0), yaw=0, lean=0.10, head=(0.10, 0.06 * math.sin(t * 5)), hands={'L': (0.42, -0.50, 1.0), 'R': (-0.42, -0.50, 1.0)}); expr(p, smile=1.0, open=0.30 * k, up=0.6 * k, wide=0.2, blink=blinks(t, 2.2))

        def f(i):
            x, y, v, w_, d = bs[i]; u = t - 0.30 - d
            if u <= 0: return (0, 0, -9), Matrix.Identity(3), 0.01
            x += 0.38 if x > 0 else -0.38; return (x * 0.80 * u + x * 0.25, -0.62 + y * u, 1.02 + v * u - 1.35 * u * u), Euler((u * w_ + x, u * w_ * 0.7, x * 3)).to_matrix(), 1.0
        ub(f); cf(t - 0.35, (0, -0.4, 1.3), 1.1); u = smooth(t / 1.6); place(c, vlerp((0.50, -2.75, 1.75), (-0.20, -2.20, 1.55), u) + shake(t, 0.8), vlerp((0, -0.4, 1.18), (0, -0.2, 1.36), u), roll=math.radians(lerp(6, -3, u)))
    return upd


@shot('s20', 49.45, 54.0)
def s20():
    look(36, gl=0.35); void((0.02, 0.05, 0.12), (0.005, 0.01, 0.03), 1); box('wb', (6, 0.1, 3.4), (0, 1.9, 1.7), mat_noise('wl', (0.02, 0.05, 0.11), (0.03, 0.075, 0.16), 0.7, 3, 0.05))
    box('wi', (1.5, 0.03, 1.7), (0.75, 1.84, 1.75), glow('wg', (0.05, 0.16, 0.55), 0.45)); wc = gloss('wf', (0.25, 0.2, 0.15), 0.5)
    for x in (0.0, 0.5, 1.0, 1.5): box('wm', (0.05, 0.06, 1.75), (x, 1.80, 1.75), wc)
    for z in (0.9, 1.75, 2.6): box('wm', (1.55, 0.06, 0.05), (0.75, 1.80, z), wc)
    dr = glow('dr', (0.6, 0.8, 1), 2.4); rg = random.Random(4); RN = [(sphere('r', rg.uniform(0.006, 0.012), (0, 0, 0), dr, 1), rg.uniform(0.02, 1.48), rg.uniform(0, 1.7), rg.uniform(0.15, 0.7)) for _ in range(70)]
    for o, *_ in RN: o.scale = (0.7, 0.4, 2.2)
    box('desk', (1.8, 0.8, 0.05), (0, -0.35, 0.735), wood('dw', (0.06, 0.02, 0.008), (0.15, 0.055, 0.02), 0.22), 0.01); box('dk', (1.6, 0.6, 0.7), (0, -0.3, 0.36), wood('dw2', (0.05, 0.018, 0.007), (0.12, 0.045, 0.018), 0.3)); telephone((-0.30, -0.52, 0.76), 1.0)
    ds = paper_sheet(0.21, 0.29, (0.05, -0.46, 0.762)); ptext(ds, 'DEED OF SALE', 0.022, 0, 0.10, 'serif'); ptext(ds, 'TOUR EIFFEL', 0.018, 0, 0.065, 'serif'); ds.rotation_euler = (0, 0, 0.15)
    for i in range(7): pline(ds, 0, 0.03 - i * 0.018, 0.16, 0.002)
    text3d('FAKE', 0.07, 'impact', gloss('fk', REDC, 0.5), ext=0.0004, loc=(0, -0.05, 0.0016), rot=(0, 0, 0.35), parent=ds); p = poisson(); brs = bpy.data.materials['brassp']
    lb = lathe('shade', [(0.05, 0.10), (0.12, 0.0), (0.118, 0.0), (0.048, 0.10)], gloss('sh', (0.01, 0.20, 0.10), 0.15, coat=1)); lb.location = (0.46, -0.28, 1.06); cyl('lst', 0.008, 0.32, (0.46, -0.28, 0.91), brs); cyl('lbs', 0.06, 0.02, (0.46, -0.28, 0.77), brs)
    spot((0.46, -0.28, 1.12), (0.40, -0.32, 0.7), 26, (1, 0.7, 0.38), 100, 0.6, 0.04); point((0.44, -0.34, 1.0), 5, (1, 0.66, 0.35), 0.05); area((1.3, 1.3, 2.3), (0, 0, 1.2), 85, 1.0, (0.25, 0.5, 1)); area((-1.5, -1.9, 1.7), (0, 0, 1.15), 75, 0.8, (0.45, 0.6, 1)); area((-0.9, 0.6, 1.5), (-0.28, -0.5, 0.95), 14, 0.4, (0.5, 0.75, 1)); c = camera(45, 2.0)

    def upd(t):
        for o, x, z0, v in RN: o.location = (x, 1.80, 2.6 - (z0 + v * t) % 1.7)
        go = smooth(rng(t, 0.9, 1.75)); bk = smooth(rng(t, 2.15, 2.9)); r = go * (1 - bk)
        sit(p, (0.05, 0.28, 0), 0.0, hands={'L': (0.24, -0.15, 0.82), 'R': (-0.18, -0.15, 0.82)}, lean=0.12 + 0.20 * bk, head=(0.10 + 0.34 * bk, -0.22 * r))
        PP.fk_arm(p, 'R', vlerp((-0.16, -0.10, 0.83), (-0.27, -0.40, 0.95), r), twist=lerp(0, 30, r), elbow_drop=0.10, elbow_out=0.08); curl(p, 'R', lerp(0.25, 0.4, r), 0.2); curl(p, 'L', 0.35, 0.2)
        expr(p, inner=1.0, sad=0.4 + 0.75 * bk, open=0.10 * (1 - bk), blink=max(blinks(t, 1.1), 0.75 * smooth(rng(t, 2.8, 3.3)))); eyes(p, -8 * (1 - bk) - 10 * bk, -14 * r)
        u = smooth(t / 4.55); pos = vlerp((-1.05, -1.75, 1.00), (0.42, -1.40, 1.30), u); h = PP.head_pt(p); tg = vlerp((-0.08, -0.1, 1.06), h + Vector((0, 0, -0.06)), u); f1 = (pos - Vector((-0.28, -0.5, 0.95))).length
        place(c, pos + shake(t, 0.4), tg, roll=math.radians(lerp(3, -2, u)), focus=lerp(f1, (pos - h).length - 0.06, smooth(rng(t, 2.2, 3.0))))
    return upd
