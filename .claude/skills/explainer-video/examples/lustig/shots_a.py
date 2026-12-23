"""0 - 22.95 s: hook, case file, newspaper, rust, idea, forgery, hotel, dealers."""
from kit import *


def popset(col=((0.03, 0.12, 0.85), (0.10, 0.30, 1.0)), emit=0.75):
    look(32, gl=0.2, th=1.4); bg = void((0.2, 0.3, 0.6), (0.1, 0.12, 0.3), 0.8); v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'; return rays(*col, emit=emit)


@shot('s01', 0.0, 2.25)
def s01():
    R = popset()
    A_ = image_card('cA', REF + 'cutA.png', 2.4, 1.8, emit=0.25); B_ = image_card('cB', REF + 'cutB.png', 2.4, 1.8, emit=0.25); root = empty('card')
    for o in (A_, B_): o.parent = root
    g = gloss('yr', (1.0, 0.72, 0.05), 0.25, coat=0.6); NODES[('yr', 'bsdf')].inputs['Emission Color'].default_value = (1.0, 0.55, 0.02, 1); NODES[('yr', 'bsdf')].inputs['Emission Strength'].default_value = 0.35
    ds = [text3d(c, 0.78, 'impact', g, ext=0.07, bevel=0.012, loc=(-0.63 + i * 0.42, 0.75, 2.1)) for i, c in enumerate('1925')]
    wall = plane('sh', 14, 14, (0, 2.9, 1), None); wall.rotation_euler = (math.pi / 2, 0, 0); hide(wall)
    cf = confetti(110, 5)
    area((-2, -3, 4), (0, 0, 1), 320, 1.0, (1, 0.95, 0.85)); area((3, -1, 2), (0, 0.5, 1.3), 160, 1, (0.6, 0.8, 1))
    c = camera(50)
    def upd(t):
        R.rotation_euler = (0, t * 0.22, 0)
        k = pop(t, -0.20, 0.42, 1.3); root.location = (0.32, 0.1, 0.62 - 1.7 * (1 - k)); root.rotation_euler = (0, math.radians(6 * (1 - k) + 1.2 * math.sin(t * 5)), 0)
        f = int(t * 7) % 2; A_.hide_render = f == 1; B_.hide_render = f == 0
        for i, o in enumerate(ds): s = pop(t, 0.10 + 0.07 * i, 0.3, 2.2); o.scale = (max(s, 1e-3),) * 3; o.location.z = 2.12 + 0.02 * math.sin(t * 6 + i); o.rotation_euler = (math.pi / 2, 0, math.radians(14 * math.sin(t * 2 + i)))
        cf(t - 0.12, (0, 0.5, 1.3), 1.2)
        z = lerp(-4.75, -4.2, smooth(t / 2.25)); place(c, Vector((lerp(0.35, -0.25, smooth(t / 2.25)), z, 1.45)) + shake(t, 0.6), (0, 0.2, 1.42), roll=math.radians(lerp(-3, 2, smooth(t / 2.25))))
    return upd


@shot('s02', 2.25, 4.55)
def s02():
    look(28, gl=0.3); T, im = paris(); dusk(1.0)
    tg = tag('FOR\nSALE', w=100, h=66, dy=1.6, tsize=24); tg.location = (0, -42, 150)
    for o in tg.children:
        if o.name.startswith('string'): o.data.bevel_depth = 0.6
    area((-60, -260, 60), (0, -40, 90), 9e5, 60, (1, 0.85, 0.7))
    c = camera(26)
    def upd(t):
        u = t - 0.35
        z = 300 if u < 0 else (300 - 150 * ease_in(u / 0.35) if u < 0.35 else 150 + 10 * math.exp(-5 * (u - 0.35)) * math.sin(22 * (u - 0.35)))
        tg.location = (0, -46, z); tg.rotation_euler = (swing(t, 0.7, 0.10, 0.9, 0.9) * (1 if t > 0.7 else 0), swing(t, 0.7, 0.28, 1.1, 1.3) * (1 if t > 0.7 else 0), 0)
        k = smooth(t / 2.3); p = Vector((lerp(-16, 20, k), lerp(-330, -232, k), lerp(3, 46, k))); sh = shake(t * 2, 40 if 0.7 < t < 0.95 else 3)
        place(c, p + sh, (0, 0, lerp(160, 118, k)), roll=math.radians(lerp(5, -2, k)))
    return upd


@shot('s03', 4.55, 7.0)
def s03():
    R = popset(((0.80, 0.05, 0.01), (1.0, 0.22, 0.02)), 0.9)
    T = eiffel(1.55, iron('mi', 0)); T.location = (0, 0, 0.42); ped = lathe('ped', [(0.0, 0.42), (0.50, 0.42), (0.52, 0.40), (0.52, 0.34), (0.46, 0.32), (0.46, 0.08), (0.54, 0.05), (0.54, 0.0)], gloss('pedm', (0.9, 0.85, 0.75), 0.3, coat=0.4))
    rg = lathe('rg', [(0.525, 0.385), (0.53, 0.37), (0.525, 0.355)], metal('gg', (1, 0.65, 0.2), 0.2))
    plane('fl', 30, 30, (0, 0, 0), gloss('flr', (0.8, 0.13, 0.02), 0.35))
    a = tag('SOLD', 0.46, 0.36, REDC, (1, 1, 1), tsize=0.125); b = tag('FOR\nSALE', 0.46, 0.36, LIME); b.rotation_euler = (0, 0, math.pi); tw = empty('tw')
    for o in (a, b): o.parent = tw; o.location = (0, 0.012 if o is b else -0.012, 0)
    cf = confetti(120, 9); area((-2, -3, 3.5), (0, 0, 1.1), 330, 0.8, (1, 0.9, 0.75)); area((2.5, 1.5, 2.5), (0, 0, 1.2), 260, 0.8, (1, 0.5, 0.2)); area((2.5, -2.5, 1), (0, 0, 1), 70, 2, (0.5, 0.6, 1))
    c = camera(50)
    def upd(t):
        R.rotation_euler = (0, -t * 0.25, 0); T.rotation_euler = (0, 0, 0.6 + t * 0.5)
        s = pop(t, 0.12, 0.3); fl = ease_io(rng(t, 1.25, 1.75)); tw.scale = (max(1e-3, s),) * 3
        tw.location = (0.07, -0.43, 1.42 + 0.12 * math.sin(math.pi * fl)); tw.rotation_euler = (0, swing(t, 1.75 if t > 1.75 else 0.2, 0.25, 1.4, 1.8), 3 * math.pi * fl)
        cf(t - 1.72, (0, -0.3, 1.5), 1.3)
        a_ = lerp(-0.45, 0.35, smooth(t / 2.45)); r = lerp(3.9, 3.3, smooth(t / 2.45)); place(c, Vector((math.sin(a_) * r, -math.cos(a_) * r, lerp(0.75, 1.6, smooth(t / 2.45)))) + shake(t, 0.5), (0, 0, 1.18))
    return upd


@shot('s04', 7.0, 9.35)
def s04():
    look(40, gl=0.25); void((0.02, 0.03, 0.06), (0.01, 0.01, 0.02), 1)
    plane('dsk', 4, 4, (0, 0, 0), wood('dk', (0.07, 0.022, 0.008), (0.17, 0.06, 0.02), 0.3))
    f = box('folder', (0.62, 0.84, 0.006), (0, 0, 0.004), mat_noise('man', (0.62, 0.42, 0.2), (0.74, 0.53, 0.28), 0.85, 12, 0.1), 0.002)
    sh = paper_sheet(0.54, 0.76, (0.015, -0.01, 0.009)); sh.rotation_euler = (0, 0, math.radians(-2))
    ptext(sh, 'POLICE FILE  No. 1925', 0.034, -0.02, 0.335, 'type'); pline(sh, 0, 0.308, 0.48, 0.003)
    ptext(sh, 'VICTOR LUSTIG', 0.066, 0, -0.095, 'impact', (0.45, 0.01, 0.01)); pline(sh, 0, -0.135, 0.48)
    ptext(sh, 'ALIAS:  "THE COUNT"\nTRADE:  CON ARTIST\nSTATUS: AT LARGE', 0.032, -0.235, -0.205, 'type', align='LEFT', line=1.35)
    ph = image_card('por', REF + 'portrait.png', 0.262, 0.34, alpha=False); ph.rotation_euler = (-math.pi / 2, 0, 0); pr = empty('pr'); ph.parent = pr; ph.location = (0, 0, 0.004)
    bd = box('bd', (0.285, 0.365, 0.003), (0, 0, 0.001), gloss('wht', (0.88, 0.86, 0.8), 0.5)); bd.parent = pr
    clip = rope('clip', [(0.03, 0.15, 0.007), (0.03, 0.205, 0.007), (0.05, 0.205, 0.007), (0.05, 0.14, 0.007), (0.022, 0.14, 0.007), (0.022, 0.195, 0.007)], 0.0022, metal('clm', (0.8, 0.8, 0.85), 0.2)); clip.parent = pr
    st = stamp_text('WANTED', 0.066); st.scale = (1, 0.12, 1); st.rotation_euler = (-math.pi / 2, 0, 0); sr = empty('sr'); st.parent = sr
    gls = fedora(loc=(0.47, 0.30, 0.02), s=1.25)
    a = area((-0.9, 0.6, 1.1), (0, 0, 0), 22, 0.35, (1, 0.78, 0.5)); area((1.2, -0.4, 0.8), (0, 0, 0), 9, 0.5, (0.35, 0.55, 1.0))
    c = camera(60, 2.2)
    def upd(t):
        k = ease_out(rng(t, 0.0, 0.3)); pr.location = (-0.02, lerp(0.6, 0.125, k), 0.013 + 0.18 * (1 - k)); pr.rotation_euler = (0, 0, math.radians(lerp(-25, 3, k)))
        s = ease_in(rng(t, 1.5, 1.66)); sr.location = (0.10, -0.255, 0.014 + 0.5 * (1 - s)); sr.rotation_euler = (0, 0, math.radians(14)); hide(sr, t < 1.5); hide(st, t < 1.5)
        for o in st.children: hide(o, t < 1.5)
        u = smooth(t / 2.35); pos = vlerp((-0.28, -0.75, 0.62), (0.16, -0.66, 0.80), u); tg = vlerp((0, 0.14, 0), (0.01, -0.03, 0), smooth(rng(t, 0.4, 2.0)))
        place(c, pos + shake(t, 0.35 + (2.5 if 1.64 < t < 1.8 else 0)), tg, roll=math.radians(lerp(-7, 4, u)))
    return upd


def newspaper(head='EIFFEL TOWER\nIS RUSTING'):
    """broadsheet in the XZ plane facing -Y, slightly folded"""
    r = empty('news'); w, h = 0.60, 0.42; pm = mat_noise('np', (0.62, 0.57, 0.46), (0.76, 0.71, 0.6), 0.9, 14, 0.08)
    def f(bm):
        N = 24; a = []
        for i in range(N + 1): x = (i / N - 0.5) * w; y = -0.05 * (1 - abs(2 * i / N - 1)) ** 0.8 + 0.006 * math.sin(i * 1.1); a.append((bm.verts.new((x, y, 0)), bm.verts.new((x, y + 0.006 * math.sin(i * 0.7), h))))
        for p, q in zip(a, a[1:]): bm.faces.new((p[0], q[0], q[1], p[1]))
    s = bm_obj('sheet', f, pm, True); s.modifiers.new('so', 'SOLIDIFY').thickness = 0.002; s.parent = r
    front = empty('fr', (0.0, -0.056, h / 2)); front.parent = r; hf = empty('hf', (0, 0, 0)); hf.parent = front
    ik = gloss('ink', (0.015, 0.012, 0.01), 0.8)
    def T(b, z, sz, f='times', x=0, al='CENTER', ln=1): return text3d(b, sz, f, ik, ext=0.0003, loc=(x, 0, z), parent=front, align=al, line=ln)
    bk = box('pan', (0.40, 0.002, 0.40), (0, 0.0015, 0), pm); bk.parent = front
    T('LE PETIT JOURNAL', 0.175, 0.030, 'old'); T(head, 0.093, 0.052, 'impact', ln=0.95)
    for z in (0.195, 0.152, 0.03): o = box('ln', (0.385, 0.001, 0.0016), (0, -0.0005, z), ik); o.parent = front
    for cx in (-0.135, 0.135):
        for i in range(24): o = box('tx', (0.11 - (0.04 if i % 6 == 5 else 0), 0.0008, 0.0026), (cx, -0.0004, 0.018 - i * 0.0085), ik); o.parent = front
    pic = box('pic', (0.13, 0.0012, 0.19), (0, -0.0005, -0.085), gloss('gr', (0.42, 0.40, 0.36), 0.9)); pic.parent = front
    e = eiffel(0.17, ik, 'ptow'); e.parent = front; e.scale = (1, 0.004, 1); e.location = (0, -0.0018, -0.172)
    return r


def cafe():
    look(32, gl=0.45); grad_world((0.03, 0.06, 0.28), (0.75, 0.3, 0.18), (0.6, 0.25, 0.3), 0.55)
    plane('pave', 40, 40, (0, 0, 0), mat_noise('pv', (0.08, 0.08, 0.10), (0.16, 0.15, 0.17), 0.35, 8, 0.3))
    fm = facade_mat('cf', (0.6, 0.42, 0.3), 0.55)
    for i, x in enumerate((-9, -1, 7)): box('b', (7.6, 5, 13), (x, 13, 6.5), fm)
    aw = gloss('awn', (0.65, 0.02, 0.03), 0.7)
    for x in (-5, 3): o = box('aw', (6, 1.8, 0.08), (x, 9.8, 3.0), aw, rot=(math.radians(24), 0, 0))
    bl = glow('bk', (1, 0.62, 0.28), 9); rg = random.Random(2)
    for i in range(46): sphere('bk', rg.uniform(0.04, 0.09), (rg.uniform(-5, 5), rg.uniform(5, 10), rg.uniform(1.4, 4.0)), bl, 2)
    for x in (-2.4, 2.4): cyl('lp', 0.05, 3.2, (x, 6, 1.6), gloss('ir', (0.01, 0.03, 0.025), 0.4)); sphere('lb', 0.17, (x, 6, 3.3), glow('lbm', (1, 0.75, 0.42), 12))
    round_table((0, -0.52, 0), 0.36, 0.73, cloth=False); cr = gloss('cup', (0.92, 0.9, 0.86), 0.15, coat=0.5)
    cp = lathe('cup', [(0.0, 0.003), (0.024, 0.003), (0.036, 0.03), (0.041, 0.058), (0.038, 0.058), (0.033, 0.03), (0, 0.012)], cr); cp.location = (0.19, -0.66, 0.74); lathe('sau', [(0, 0.002), (0.045, 0.002), (0.07, 0.012), (0.045, 0.006), (0, 0.005)], cr).location = (0.19, -0.66, 0.735)
    chair((0, 0.05, 0), 0); p = lustig(); n = newspaper()
    cinema((-1.6, -2.2, 2.2), (0, 0, 1.25), 130, (1, 0.8, 0.6), (1.6, 1.6, 2.2), 160, (1, 0.5, 0.2), (2, -2, 1.4), 45, (0.4, 0.55, 1))
    return p, n


def hold_news(p, n, z=0.93, y=-0.40, tilt=0.18, head=0.0, lean=0.10):
    n.location = (0, y, z); n.rotation_euler = (tilt, 0, 0)
    hx = Matrix.Translation((0, y, z)) @ Matrix.Rotation(tilt, 4, 'X')
    sit(p, (0, 0, 0), 0, hands={'L': hx @ Vector((0.305, 0.05, 0.17)), 'R': hx @ Vector((-0.305, 0.05, 0.17))}, lean=lean, head=(head, 0))
    for s_ in 'LR': curl(p, s_, 0.55, 0.3)


@shot('s05', 9.35, 11.15)
def s05():
    p, n = cafe(); c = camera(45, 2.0)
    def upd(t):
        u = smooth(t / 1.8); hold_news(p, n, z=0.97, head=0.18 - 0.04 * u); expr(p, up=0.2 + 0.5 * u, slit=0.2, blink=blinks(t, 1.5)); eyes(p, -14, 8 * math.sin(t * 5))
        pos = vlerp((0.85, -1.85, 1.42), (-0.10, -1.15, 1.33), u); place(c, pos + shake(t, 0.5), vlerp((0, -0.2, 1.25), (0, -0.4, 1.235), u), roll=math.radians(lerp(4, -2, u)), focus=(pos - Vector((0, -0.42, 1.25))).length)
    return upd


@shot('s06', 11.15, 14.7)
def s06():
    look(36, gl=0.3); dusk(0.9); im = iron('hero', -0.3); T = eiffel(14, im); T.rotation_euler = (0, 0, 0.0)
    fl = mat_noise('flake', (0.2, 0.04, 0.008), (0.8, 0.22, 0.03), 0.9, 60, 0.4); rg = random.Random(1); F = []
    for i in range(150): o = box('fk', (rg.uniform(0.012, 0.04), rg.uniform(0.01, 0.03), 0.003), (0, 0, 0), fl); F.append((o, rg.uniform(-1.3, 1.3), rg.uniform(-3.6, -2.2), rg.uniform(0, 4), rg.uniform(1.0, 1.9), rg.uniform(2, 7)))
    B, ub = bills(80, 4); rs = [(rg.uniform(-0.9, 0.9), rg.uniform(-1.4, 1.0), rg.uniform(0, 1.0), rg.uniform(0, 6), rg.uniform(1.5, 4)) for _ in range(80)]
    area((-3, -7, 5), (0, -2, 4), 900, 2, (1, 0.7, 0.45)); area((4, -6, 2), (0, -2, 3), 350, 2, (0.4, 0.55, 1)); c = camera(38, 3.5)
    def upd(t):
        node(im, 'rust').outputs[0].default_value = lerp(0.25, 0.78, smooth(rng(t, 0.1, 1.2)))
        u = t / 3.55; a = smooth(u); pos = vlerp((-1.5, -5.2, 1.4), (1.1, -5.0, 3.6), a); tg = vlerp((-0.9, -2.0, 2.1), (0.1, -1.5, 3.1), a); place(c, pos + shake(t, 1.2), tg, roll=math.radians(lerp(-8, 5, a)), focus=(pos - tg).length - 0.6)
        for o, x, y, z0, v, w_ in F: o.location = (x + 0.08 * math.sin(t * w_), y - 0.6, 4.6 - (z0 + v * t) % 4.2); o.rotation_euler = (t * w_, t * w_ * 0.7, x * 3); o.hide_render = t < 0.15
        e = max(0.0, t - 1.0); P0 = c.location.copy(); D = (Vector(tg) - P0).normalized(); X = D.cross(Vector((0, 0, 1))).normalized(); Z = X.cross(D)
        def f(i):
            x, d0, ph, w_, sp = rs[i]; prog = e * 0.42 - ph * 0.28
            if prog <= 0: return (0, 0, -50), Matrix.Identity(3), 0.01
            return P0 + D * (1.9 + 1.5 * (d0 + 1.4) / 2.4) + X * (x * (0.35 + 0.9 * prog)) + Z * (-1.3 + 3.4 * prog), Euler((t * sp + w_, t * sp * 0.6, w_)).to_matrix(), 1.25
        ub(f); B.hide_render = e <= 0
    return upd


def bulb(root_loc):
    r = empty('bulb', root_loc); gm = bpy.data.materials.new('blb'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 0.75, 0.35, 1); b.inputs['Emission Color'].default_value = (1, 0.62, 0.18, 1); b.inputs['Roughness'].default_value = 0.08; b.inputs['Coat Weight'].default_value = 1
    g = lathe('bg', [(0.0, 0.145), (0.03, 0.14), (0.052, 0.118), (0.058, 0.09), (0.048, 0.055), (0.027, 0.02), (0.022, 0.0)], gm); s = lathe('bs', [(0.023, 0.002), (0.025, -0.008), (0.022, -0.014), (0.025, -0.02), (0.022, -0.026), (0.025, -0.032), (0.012, -0.045), (0, -0.047)], metal('scr', (0.9, 0.65, 0.3), 0.25))
    g.parent = r; s.parent = r; pt = point((0, 0, 0.06), 0, (1, 0.7, 0.3), 0.06); pt.parent = r
    return r, b.inputs['Emission Strength'], pt


@shot('s07', 14.7, 16.55)
def s07():
    p, n = cafe(); bz, em, pt = bulb((0, -0.02, 1.62)); c = camera(60, 2.0)
    def upd(t):
        d = smooth(rng(t, 0.0, 0.7)); hold_news(p, n, z=lerp(0.97, 0.80, d), y=lerp(-0.40, -0.47, d), tilt=lerp(0.18, 0.5, d), head=lerp(0.16, -0.06, d)); on = 1.0 if t > 0.92 else 0.0; fk = on * (0.6 + 0.4 * math.sin(t * 60)) if t < 1.05 else on
        expr(p, smile=0.95 * smooth(rng(t, 0.85, 1.35)), up=0.75 * smooth(rng(t, 0.75, 1.0)) * (1 - 0.5 * rng(t, 1.2, 1.7)), slit=0.35 * rng(t, 1.1, 1.5), blink=blinks(t, 2.1)); eyes(p, lerp(-14, 5, d), 0)
        h = PP.head_pt(p); k = pop(t, 0.80, 0.25); bz.location = h + Vector((0.0, -0.06, 0.245)); bz.scale = (max(1e-3, k * 1.05),) * 3; em.default_value = 5 * fk; pt.data.energy = 9 * fk
        u = smooth(t / 1.85); place(c, h + vlerp((0.42, -1.45, -0.05), (-0.10, -0.98, 0.0), u) + shake(t, 0.4), h + Vector((0, 0, lerp(-0.08, 0.06, u))), roll=math.radians(lerp(-3, 3, u)))
    return upd


@shot('s08', 16.55, 18.1)
def s08():
    look(36, gl=0.25); void((0.03, 0.04, 0.06), (0.01, 0.01, 0.02), 1); plane('dsk', 4, 4, (0, 0, 0), gloss('blot', (0.01, 0.10, 0.075), 0.7))
    for i, (x, y, r) in enumerate(((-0.07, 0.05, 9), (0.06, 0.03, -7))): paper_sheet(0.42, 0.58, (x, y, 0.001 + i * 0.002)).rotation_euler = (0, 0, math.radians(r))
    s = paper_sheet(0.42, 0.58, (0, 0, 0.006)); ptext(s, 'REPUBLIQUE FRANCAISE', 0.030, 0, 0.245, 'serif'); ptext(s, 'MINISTERE DES POSTES', 0.023, 0, 0.205, 'serif'); pline(s, 0, 0.185, 0.36, 0.002); pline(s, 0, 0.180, 0.36, 0.001)
    ptext(s, 'OFFICIAL NOTICE', 0.042, 0, 0.145, 'times'); rg = random.Random(3)
    for i in range(11): pline(s, -0.02 + rg.uniform(-0.01, 0.005), 0.10 - i * 0.019, 0.31 + rg.uniform(-0.04, 0.02), 0.0032, (0.12, 0.1, 0.09))
    ptext(s, 'V. Lustig', 0.045, -0.09, -0.215, 'script', (0.01, 0.03, 0.3)); pline(s, -0.09, -0.24, 0.17, 0.0015)
    im = empty('mark', (0.09, -0.17, 0.0075)); rm = gloss('redi', (0.7, 0.01, 0.02), 0.6)
    ob = [lathe('r1', [(0.066, 0.0), (0.066, 0.0006), (0.060, 0.0006), (0.060, 0)], rm), lathe('r2', [(0.047, 0.0), (0.047, 0.0006), (0.045, 0.0006), (0.045, 0)], rm), text3d('OFFICIAL', 0.024, 'black', rm, ext=0.0003, rot=(0, 0, 0))]
    for o in ob: o.parent = im
    im.rotation_euler = (0, 0, 0.25)
    S = empty('st'); wd = wood('hw', (0.14, 0.04, 0.012), (0.35, 0.13, 0.04), 0.15); br = metal('sb', (0.95, 0.62, 0.2), 0.2)
    for o in (lathe('h', [(0, 0.185), (0.018, 0.182), (0.028, 0.165), (0.027, 0.145), (0.014, 0.12), (0.013, 0.07), (0.03, 0.045), (0.03, 0.04)], wd), lathe('b', [(0, 0.043), (0.066, 0.043), (0.07, 0.038), (0.07, 0.012), (0.066, 0.008), (0, 0.008)], br), cyl('rub', 0.065, 0.01, (0, 0, 0.005), rm)): o.parent = S
    pn = empty('pen', (-0.25, -0.10, 0.02)); a = cyl('pb', 0.009, 0.14, (0, 0, 0), gloss('pnb', (0.01, 0.01, 0.015), 0.1, coat=1), rot=(math.pi / 2, 0, 0)); b = cyl('pc', 0.0095, 0.012, (0, 0.02, 0), br, rot=(math.pi / 2, 0, 0)); a.parent = pn; b.parent = pn; pn.rotation_euler = (0, 0, 0.5)
    area((-0.8, 0.7, 1.0), (0, 0, 0), 20, 0.4, (1, 0.82, 0.58)); area((1.0, -0.5, 0.6), (0, 0, 0), 8, 0.4, (0.4, 0.6, 1)); c = camera(50, 2.5)
    def upd(t):
        hit = 0.80; dn = ease_in(rng(t, 0.45, hit)); up = ease_io(rng(t, hit + 0.12, hit + 0.5)); h = lerp(0.42, 0.0, dn) + 0.34 * up; S.location = Vector((0.09, -0.17, 0.0075 + h)) + Vector((0.22, 0.10, 0)) * (up + (1 - dn) * 0.5); S.rotation_euler = (0.25 * h, -0.5 * h, 0.25)
        for o in ob: hide(o, t < hit)
        u = smooth(t / 1.55); q = 4 if hit < t < hit + 0.16 else 0.3; place(c, vlerp((-0.35, -0.72, 0.50), (0.20, -0.62, 0.42), u) + shake(t * 3, q), vlerp((-0.02, 0.08, 0), (0.06, -0.10, 0.02), smooth(rng(t, 0.1, 0.9))), roll=math.radians(lerp(6, -5, u)))
    return upd


@shot('s09', 18.1, 20.15)
def s09():
    look(32, gl=0.4); void((0.1, 0.07, 0.05), (0.03, 0.02, 0.015), 1); wm = mat_noise('wl', (0.02, 0.13, 0.12), (0.03, 0.18, 0.165), 0.5, 3, 0.04); gm = metal('gilt', (0.95, 0.6, 0.2), 0.28); cm = gloss('cr', (0.8, 0.72, 0.58), 0.4); lm = glow('lm', (1, 0.7, 0.35), 14)
    for s in (-1, 1):
        box('w', (0.1, 22, 3.4), (s * 1.75, 0, 1.7), wm); box('wn', (0.14, 22, 0.9), (s * 1.74, 0, 0.45), cm); box('rl', (0.18, 22, 0.05), (s * 1.73, 0, 0.92), gm)
        for y in range(-9, 10, 3):
            box('dr', (0.1, 1.0, 2.3), (s * 1.70, y, 1.15), wood(f'dw{s}{y}', (0.12, 0.035, 0.012), (0.3, 0.1, 0.035), 0.2), 0.02); box('fr', (0.06, 1.14, 2.42), (s * 1.71, y, 1.21), gm, 0.02); sphere('kn', 0.03, (s * 1.62, y + 0.4, 1.05), gm)
            sphere('sc', 0.055, (s * 1.60, y + 1.5, 1.95), lm); cyl('sk', 0.02, 0.2, (s * 1.64, y + 1.5, 1.82), gm)
            if abs(y) < 8: point((s * 1.35, y + 1.5, 1.95), 22, (1, 0.66, 0.36), 0.1)
    box('cl', (3.6, 22, 0.1), (0, 0, 3.45), cm); plane('fl', 3.6, 22, (0, 0, 0), wood('pq', (0.07, 0.025, 0.01), (0.17, 0.065, 0.025), 0.15)); box('rug', (1.7, 22, 0.012), (0, 0, 0.006), mat_noise('rg', (0.38, 0.01, 0.02), (0.55, 0.02, 0.035), 0.95, 12, 0.3))
    box('rg2', (1.9, 22, 0.008), (0, 0, 0.004), gm); p = lustig(); cs, hg = suitcase(0.42, 0.30, 0.10, cash=False)
    sash = None; a = area((-0.8, -3, 2.3), (0, 0, 1.4), 130, 0.8, (1, 0.85, 0.66)); bk = area((1.2, 4.0, 2.0), (0, 0, 1.4), 70, 0.6, (0.4, 0.75, 1)); box('end', (3.6, 0.1, 3.4), (0, 8, 1.7), wm); box('ew', (1.3, 0.06, 2.2), (0, 7.92, 1.7), glow('ewg', (0.06, 0.16, 0.6), 1.5)); box('ef', (1.45, 0.05, 2.35), (0, 7.94, 1.7), gm); c = camera(38, 2.8)
    def upd(t):
        y = 2.0 - 1.15 * t; walk(p, (0, y, 0), 0, 0.35 + t * 1.05, 0.62, head=(0.02, 0.05 * math.sin(t * 3))); expr(p, smile=0.35 + 0.35 * smooth(rng(t, 0.8, 1.4)), slit=0.25, up=0.15, blink=blinks(t, 1.9))
        for s_ in 'LR': curl(p, s_, 0.6, 0.4)
        a.location.y = y - 3; hp = PP.bone_pt(p, 'metacarpal3.L', 1.0); cs.matrix_world = Matrix.Translation(hp + Vector((0, 0, -0.20))) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        u = smooth(t / 2.05); place(c, Vector((lerp(-0.75, 0.35, u), y - lerp(2.9, 1.75, u), lerp(0.55, 1.25, u))) + shake(t, 1.0), (0, y, lerp(1.12, 1.45, u)), roll=math.radians(lerp(4, -2, u)))
    return upd


SEATS = [(math.radians(a)) for a in (20, 62, 118, 160, 205, 335)]


def meeting(n=6, dark=1.0, r=1.28, lust=True):
    look(28, gl=0.4); void((0.05, 0.05, 0.06), (0.02, 0.02, 0.02), 1); S = salon(wall=(0.035, 0.2, 0.185), w=8, d=7); chandelier((0, 0, 2.55), S['gilt'], S['bulb'], S['cream']); round_table((0, 0, 0), 0.82, 0.75)
    rg = random.Random(7); gl = gloss('gls', (0.5, 0.2, 0.03), 0.05, coat=1)
    for i, a in enumerate(SEATS): paper_sheet(0.21, 0.29, (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.752)).rotation_euler = (0, 0, a + math.pi / 2 + rg.uniform(-.2, .2)); cyl('gl', 0.025, 0.06, (math.cos(a + .28) * 0.62, math.sin(a + .28) * 0.62, 0.785), gl)
    P = []
    for i, a in enumerate(SEATS[:n]):
        pos = Vector((math.cos(a) * r, math.sin(a) * r, 0)); yaw = math.atan2(pos.x, -pos.y) + math.pi
        ch = chair(pos, yaw); q = poisson(2, ('up', 'smile', 'open', 'blink')) if i == 1 else dealer(i)
        P.append((q, pos, yaw))
    L_ = lustig() if lust else None
    return S, P, L_


def seat_all(P, t, lean=0.0):
    for i, (q, pos, yaw) in enumerate(P):
        f = Matrix.Rotation(yaw, 3, 'Z') @ Vector((0, -1, 0)); s = Matrix.Rotation(yaw, 3, 'Z') @ Vector((1, 0, 0)); w_ = 0.015 * math.sin(t * 1.7 + i * 1.3)
        sit(q, pos, yaw, hands={'L': pos + f * 0.56 + s * 0.20 + Vector((0, 0, 0.79)), 'R': pos + f * (0.56 + w_) - s * 0.18 + Vector((0, 0, 0.79))}, lean=0.10 + lean + w_, head=(0.02 + w_ * 2, 0.15 * math.sin(i * 2.1 + t * 0.8)))


@shot('s10', 20.15, 22.95)
def s10():
    S, P, L_ = meeting(); area((-2.5, -2.2, 3.0), (0, 0.3, 1), 160, 1.5, (1, 0.8, 0.58)); area((2.8, -1, 2.6), (0, 0, 1), 90, 1.2, (0.4, 0.7, 1)); c = camera(30)
    def upd(t):
        seat_all(P, t); g = math.sin(t * 2.2); pose(L_, pos=(0, 1.72, 0), yaw=0, lean=0.06, head=(0.08, 0.3 * math.sin(t * 1.4)), hands={'L': (0.42 + 0.06 * g, 1.22, 1.16 + 0.05 * g), 'R': (-0.42 - 0.05 * g, 1.22, 1.14 - 0.04 * g)}); expr(L_, smile=0.5, open=0.25 * abs(math.sin(t * 7)), up=0.3, blink=blinks(t))
        for s_ in 'LR': curl(L_, s_, 0.25, 0.15)
        u = smooth(t / 2.8); place(c, vlerp((1.6, -2.9, 2.9), (-0.75, -2.75, 1.55), u) + shake(t, 0.6), vlerp((0, 0.2, 1.1), (0, 0.9, 1.12), u), roll=math.radians(lerp(-4, 2, u)))
    return upd
