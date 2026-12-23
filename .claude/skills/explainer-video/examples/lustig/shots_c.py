"""54 - 81.2 s: the second sale, the call, the vanish, Capone, the arrest, Alcatraz, the certificate, the closing pop set."""
from kit import *
from shots_a import popset
from shots_b import show


@shot('s21', 54.0, 56.05)
def s21():
    look(28, gl=0.3); paris(); dusk(1.05); p = lustig(); cs, hg = suitcase(0.42, 0.30, 0.10, cash=False); tg = tag('FOR\nSALE', w=100, h=66, tsize=24, dy=1.6)
    for o in tg.children:
        if o.name.startswith('string'): o.data.bevel_depth = 0.6
    X, Y = 0.0, -560.0; area((-2.2, Y - 1.5, 2.6), (0, Y, 1.4), 160, 1.0, (1, 0.8, 0.6)); rim = area((2.4, Y + 3, 2.6), (0, Y, 1.4), 320, 1.0, (1, 0.5, 0.25)); c = camera(30)
    box('path', (9, 420, 0.1), (0, -560, 0.45), mat_noise('pth', (0.42, 0.32, 0.22), (0.55, 0.44, 0.32), 0.95, 1.5, 0.2))

    def upd(t):
        y = Y + 1.2 - 1.2 * t; walk(p, (0, y, 0.5), 0.0, t * 1.1, 0.64, head=(-0.02, 0.10 * math.sin(t * 2))); expr(p, smile=0.95, slit=0.35, up=0.35, blink=blinks(t, 1.6))
        for s_ in 'LR': curl(p, s_, 0.6, 0.4)
        hp = PP.bone_pt(p, 'metacarpal3.L', 1.0); cs.matrix_world = Matrix.Translation(hp + Vector((0, 0, -0.20))) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        k = ease_in(rng(t, 0.85, 1.15)); tg.location = (0, -46, lerp(420, 205, k)); tg.rotation_euler = (0, swing(t, 1.15, 0.25, 1.2, 1.2) if t > 1.15 else 0, 0)
        u = smooth(t / 2.05); place(c, Vector((lerp(1.15, 0.52, u), y - lerp(2.3, 2.9, u), lerp(1.0, 0.95, u))) + shake(t, 1.0 + (2.5 if 1.12 < t < 1.3 else 0)), (lerp(0.15, 0, u), y, lerp(1.75, 2.02, u)), roll=math.radians(lerp(-5, 2, u)))
    return upd


@shot('s22', 56.05, 58.65)
def s22():
    look(32, gl=0.45); S = salon(wall=(0.10, 0.10, 0.12), w=5, d=4.6); p = dealer(0); add_expr(p, ('angry', 'open', 'press', 'blink', 'sneer', 'up')); box('desk', (1.6, 0.7, 0.05), (0, -0.48, 0.735), wood('dw'), 0.01)
    ph, ear = telephone((0.13, -0.42, 0.76), 1.15); ear.parent = None; NODES[('brassp', 'bsdf')].inputs['Roughness'].default_value = 0.5; NODES[('brassp', 'bsdf')].inputs['Base Color'].default_value = (0.30, 0.16, 0.05, 1); ear.scale = (1.15,) * 3; cinema((-1.2, -2.0, 2.0), (0, 0, 1.2), 70, (1, 0.8, 0.6), (1.4, 1.2, 2.0), 60, (1, 0.6, 0.3), (1.5, -1.8, 1.2), 12, (0.5, 0.6, 1))
    r = area((-1.5, -0.6, 1.5), (0, 0, 1.25), 0, 0.5, (1, 0.02, 0.02)); b = area((1.5, -0.6, 1.5), (0, 0, 1.25), 0, 0.5, (0.03, 0.12, 1)); c = camera(48, 2.4)

    def upd(t):
        on = rng(t, 1.1, 1.25); f = math.sin((t - 1.1) * 2 * math.pi * 2.2); r.data.energy = 130 * on * smooth(f * 3); b.data.energy = 170 * on * smooth(-f * 3); tk = abs(math.sin(t * 9)) * (0.5 + 0.5 * math.sin(t * 3.3)) ** 2
        pose(p, pos=(0, 0.05, -0.1), yaw=0, lean=0.16 + 0.05 * on, head=(0.05 + 0.04 * tk, 0.12), hands={'L': (0.20, -0.36, 0.95), 'R': (-0.3, -0.1, 0.9)}); h = PP.head_pt(p)
        PP.fk_arm(p, 'R', h + Vector((-0.205, -0.020, -0.125)), twist=0, pole=(-1, -0.3, -0.8), aim=(0.12, -0.05, 1)); curl(p, 'R', 0.75, 0.5); curl(p, 'L', 0.7, 0.5)
        pt = h + Vector((-0.182, 0.008, -0.045)); ear.matrix_world = Matrix.Translation(pt) @ Matrix.Rotation(math.radians(72), 4, 'Y') @ Matrix.Scale(1.15, 4)
        ph.location = h + Vector((0.035, -0.235, -0.435)); ph.rotation_euler = (0, 0, -0.1); PP.fk_arm(p, 'L', ph.location + Vector((0.085, 0.02, 0.15)), twist=40, pole=(0.8, 0, -1), aim=(-0.8, -0.35, 0.1)); curl(p, 'L', 0.6, 0.5)
        expr(p, angry=1.0, open=0.15 + 0.55 * tk, sneer=0.5 * on, blink=blinks(t, 1.4)); u = smooth(t / 2.6); place(c, h + vlerp((0.75, -1.95, 0.06), (-0.28, -1.28, 0.0), u) + shake(t, 0.5 + 1.2 * on), h + Vector((0.02, 0, lerp(-0.16, -0.05, u))), roll=math.radians(lerp(-5, 5, u)))
    return upd


@shot('s23', 58.65, 59.7)
def s23():
    look(32, gl=0.4); void((0.12, 0.02, 0.14), (0.02, 0.004, 0.03), 1); plane('f', 20, 20, (0, 0, 0), gloss('fl', (0.12, 0.01, 0.12), 0.2)); p = lustig(); hat = fedora(gloss('felt', (0.035, 0.037, 0.05), 0.85)); spot((0, -2.2, 4.2), (0, 0, 1), 2400, (1, 0.85, 0.65), 30, 0.2, 0.06)
    area((1.8, 2.2, 2.2), (0, 0, 1.2), 300, 1, (0.8, 0.2, 1)); area((-2, -2.5, 1.5), (0, 0, 1.2), 45, 1.5, (0.5, 0.5, 1)); smoke(1); [hide(o) for o in bpy.data.objects if o.name.startswith('sm')]; pm = bpy.data.materials['smk']; pm.node_tree.nodes['Map Range'].inputs['To Min'].default_value = 0.42; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.85, 0.7, 1, 1); pm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (0.8, 0.55, 1, 1); pm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35; rg = random.Random(3)
    P = [(sphere('p', 1, (0, 0, 0), pm, 3), Vector((rg.uniform(-1, 1), rg.uniform(-0.7, 0.4), rg.uniform(-1.3, 1.3))), rg.uniform(0.24, 0.46), rg.uniform(0, 0.07)) for _ in range(54)]; body = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and (o.parent == p['rig'] or o == p['body'])]; c = camera(40)

    def upd(t):
        hit = 0.34; pose(p, pos=(0, 0, 0), yaw=0.0, head=(0, 0.1), hands={'L': (0.38, -0.22, 1.05), 'R': (-0.38, -0.22, 1.05)}); expr(p, smile=1, up=0.6); show(body, t < hit + 0.08)
        for o, d, r, dl in P: u = t - hit - dl; k = 1 - math.exp(-7 * max(0, u)); o.location = Vector((0, -0.05, 0.95)) + d * 0.52 * k + Vector((0, 0, 0.25 * max(0, u))); s = r * min(1, max(0, u) / 0.09) * max(0.0, 1 - max(0, u - 0.10) / 0.52); o.scale = (max(1e-4, s),) * 3; o.hide_render = s <= 1e-3
        u = t - hit - 0.08; z = max(0.03, 1.72 + 0.5 * u - 5.2 * u * u) if u > 0 else 1.72; hat.location = (0.05 * max(0, u) * 4, -0.1, z); hat.rotation_euler = ((0.5 * math.sin(u * 8), 0.5 * u, 3 * u) if z > 0.031 else (0, 0.0, 2)); show([hat] + list(hat.children), u > 0)
        q = smooth(t / 1.05); place(c, vlerp((-0.5, -4.0, 1.2), (0.25, -3.2, 0.9), q) + shake(t * 2, 4 if hit < t < hit + 0.2 else 0.4), (0, 0, lerp(1.08, 0.72, smooth(rng(t, 0.5, 1.0)))))
    return upd


def office():
    look(32, gl=0.45); void((0.05, 0.035, 0.02), (0.015, 0.01, 0.008), 1); wm = wood('wpn', (0.05, 0.018, 0.008), (0.12, 0.045, 0.018), 0.35); box('wb', (6, 0.1, 3.4), (0, 1.7, 1.7), wm); gm = metal('gilt', (0.95, 0.6, 0.2), 0.28)
    for x in (-1.4, -0.7, 0.7, 1.4): box('pl', (0.05, 0.06, 3.2), (x, 1.63, 1.6), wm, 0.01)
    g = glow('bg', (1.0, 0.42, 0.10), 2.0); box('wg', (1.15, 0.02, 1.5), (0, 1.64, 1.85), g); sl = gloss('sl', (0.03, 0.015, 0.01), 0.5)
    for i in range(17): box('sl', (1.2, 0.07, 0.012), (0, 1.60, 1.12 + i * 0.092), sl, rot=(0.6, 0, 0))
    box('wf1', (0.07, 0.08, 1.6), (-0.6, 1.60, 1.85), gm); box('wf2', (0.07, 0.08, 1.6), (0.6, 1.60, 1.85), gm); box('wf3', (1.27, 0.08, 0.07), (0, 1.60, 2.63), gm); box('wf4', (1.27, 0.08, 0.07), (0, 1.60, 1.07), gm)
    box('desk', (2.0, 0.85, 0.06), (0, -0.45, 0.735), wood('dkt', (0.10, 0.03, 0.01), (0.24, 0.08, 0.025), 0.15), 0.012); box('dk', (1.8, 0.7, 0.7), (0, -0.4, 0.36), wm); box('bl', (0.62, 0.42, 0.006), (0, -0.56, 0.768), gloss('blt', (0.01, 0.12, 0.05), 0.75))
    lt = gloss('lth', (0.22, 0.02, 0.02), 0.35, coat=0.3); box('ch1', (0.78, 0.16, 0.95), (0, 0.46, 1.0), lt, 0.07); box('ch2', (0.75, 0.6, 0.14), (0, 0.15, 0.40), lt, 0.05)
    for s in (-1, 1): box('arm', (0.13, 0.55, 0.12), (s * 0.40, 0.14, 0.64), lt, 0.05)
    np_ = box('npl', (0.26, 0.05, 0.055), (0.0, -0.83, 0.793), gm, 0.006); text3d('AL CAPONE', 0.032, 'rock', gloss('npt', (0.01, 0.01, 0.01), 0.4), ext=0.002, loc=(0, -0.858, 0.792)); cyl('gls', 0.034, 0.08, (0.30, -0.62, 0.805), gloss('wh', (0.55, 0.2, 0.03), 0.04, coat=1))
    cyl('lst', 0.01, 0.34, (-0.55, -0.45, 0.93), gm); cyl('lbs', 0.07, 0.02, (-0.55, -0.45, 0.775), gm); lb = box('shd', (0.26, 0.12, 0.07), (-0.55, -0.47, 1.12), gloss('gsh', (0.0, 0.28, 0.12), 0.12, coat=1), 0.03); area((-0.55, -0.47, 1.08), (-0.45, -0.5, 0.7), 5, 0.15, (1, 0.75, 0.4))
    return gm


def cigar(loc, rot):
    r = empty('cigar', loc); r.rotation_euler = rot; b = cyl('cg', 0.0095, 0.12, (0, 0, 0), mat_noise('cgm', (0.12, 0.05, 0.02), (0.22, 0.1, 0.04), 0.8, 60, 0.3)); e = cyl('ce', 0.0093, 0.008, (0, 0, 0.063), glow('emb', (1, 0.22, 0.02), 9)); a = cyl('cb', 0.0099, 0.015, (0, 0, -0.025), gloss('cbd', (0.8, 0.02, 0.02), 0.3))
    for o in (b, e, a): o.parent = r
    return r


def smoke(n=26, seed=1):
    m = bpy.data.materials.new('smk'); m.use_nodes = True; nd = m.node_tree.nodes; l = m.node_tree.links; b = nd['Principled BSDF']; b.inputs['Base Color'].default_value = (0.9, 0.8, 0.7, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Emission Color'].default_value = (1, 0.7, 0.45, 1); b.inputs['Emission Strength'].default_value = 0.10
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5; iv = nd.new('ShaderNodeMapRange'); iv.inputs['From Min'].default_value = 0.2; iv.inputs['From Max'].default_value = 0.9; iv.inputs['To Min'].default_value = 0.085; iv.inputs['To Max'].default_value = 0.0; l.new(lw.outputs['Facing'], iv.inputs['Value']); l.new(iv.outputs[0], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    rg = random.Random(seed); P = [(sphere('sm', 1, (0, 0, 0), m, 3), rg.uniform(-1, 1), rg.uniform(0, 6.28)) for _ in range(n)]
    for o, *_ in P: o.visible_shadow = False

    def upd(t, src):
        for i, (o, x, ph) in enumerate(P):
            a = ((t * 0.28 + i / n) % 1.0); o.location = Vector(src) + Vector((0.10 * a * math.sin(a * 7 + t * 0.8) + x * 0.07 * a, 0.02 * x, 0.62 * a)); s = 0.008 + 0.085 * a; o.scale = (s * 1.1, s, s * 1.5); o.hide_render = a > 0.97
    return upd


@shot('s24', 59.7, 64.95)
def s24():
    office(); p = capone(); cg = cigar((0, 0, 0), (0, 0, 0)); sm = smoke()
    key = area((-0.9, -1.7, 1.9), (0, 0.1, 1.3), 0, 0.5, (1, 0.74, 0.46)); rim = area((0.0, 1.35, 2.5), (0, 0.15, 1.35), 95, 1.0, (1, 0.45, 0.12)); area((1.6, -1.2, 1.5), (0, 0, 1.2), 9, 0.8, (0.25, 0.45, 1)); c = camera(42, 2.6)

    def upd(t):
        rv = smooth(rng(t, 3.15, 3.75)); key.data.energy = 9 + 55 * rv; w_ = 0.01 * math.sin(t * 1.5)
        sit(p, (0, 0.18, 0), 0, hands={'L': (0.26, -0.36, 0.83), 'R': (-0.24, -0.34, 0.84)}, lean=0.04 + 0.12 * rv + w_, head=(lerp(0.28, 0.02, rv), 0.04 * math.sin(t))); curl(p, 'L', 0.4, 0.2)
        PP.fk_arm(p, 'R', (-0.23, -0.36, lerp(0.90, 0.96, rv)), twist=30, pole=(-1, 0.1, -0.7), aim=(0.25, -0.9, 0.35)); curl(p, 'R', 0.45, 0.35); f = PP.bone_pt(p, 'finger2-2.R', 0.6); cg.location = f + Vector((0.012, -0.030, 0.022)); cg.rotation_euler = (math.radians(58), 0, math.radians(-28))
        tip = cg.location + (Matrix.Rotation(math.radians(-28), 3, 'Z') @ Matrix.Rotation(math.radians(58), 3, 'X') @ Vector((0, 0, 0.066))); sm(t, tip)
        expr(p, angry=0.75, slit=0.35, press=0.25, smile=0.35 * smooth(rng(t, 4.2, 4.8)), blink=blinks(t, 0.3)); h = PP.head_pt(p); u = smooth(t / 5.25); pos = vlerp((0.75, -2.9, 1.02), (-0.16, -1.30, 1.28), u)
        place(c, pos + shake(t, 0.5), vlerp((0, 0, 1.18), h + Vector((0, 0, -0.10)), u), roll=math.radians(lerp(4, -2, u)), focus=(pos - h).length - 0.08)
    return upd


@shot('s25', 64.95, 67.0)
def s25():
    office(); rg = random.Random(2); r = empty('stk'); k = 0
    for ix in range(2):
        for iz in range(5): b = bundle((ix * 0.10 - 0.05, 0, iz * 0.0262), math.pi / 2 + rg.uniform(-.06, .06), h=0.025); b.parent = r
    for o in bpy.data.objects:
        if o.name.startswith(('npl', 'txt', 'gls')): o.hide_render = True
    L_ = lustig(); C = capone(); area((-0.4, -1.5, 1.7), (0, -0.5, 0.8), 34, 0.5, (1, 0.78, 0.5)); area((1.2, -0.3, 1.5), (0, -0.5, 0.8), 22, 0.5, (1, 0.5, 0.2)); area((-1.4, -0.9, 1.3), (0, -0.5, 0.8), 16, 0.5, (0.3, 0.5, 1)); c = camera(26, 2.0)

    def upd(t):
        a = ease_io(rng(t, 0.15, 0.62)); b = ease_io(rng(t, 1.20, 1.72)); x = lerp(0.34, -0.36, a) + 0.70 * b; r.location = (x, -0.60, 0.772)
        pose(C, pos=(0.80, -0.55, -0.05), yaw=-math.pi / 2, lean=0.25, hands={'L': (0.52, -0.70, 0.9), 'R': (0.50, -0.40, 0.86)}); pose(L_, pos=(-0.80, -0.55, -0.05), yaw=math.pi / 2, lean=0.25, hands={'L': (-0.52, -0.42, 0.86), 'R': (-0.5, -0.72, 0.9)})
        cx = min(0.46, x + 0.145) if t < 0.95 or t > 1.75 else x + 0.145; hc = x + 0.17 if t < 0.62 else lerp(-0.19, 0.50, smooth(rng(t, 0.62, 0.95))); hl = -0.50 if t < 0.85 else lerp(-0.60, x - 0.17, smooth(rng(t, 0.85, 1.15))); hl = hl if t < 1.72 else lerp(0.17, -0.4, smooth(rng(t, 1.72, 2.05)))
        PP.fk_arm(C, 'R', (hc + 0.10, -0.585, 0.86), twist=0, pole=(0.3, 0.6, 0.2), aim=(-1, 0, -0.35)); PP.fk_arm(L_, 'L', (hl - 0.10, -0.585, 0.86), twist=0, pole=(-0.3, 0.6, 0.2), aim=(1, 0, -0.35)); curl(C, 'R', 0.18, 0.1); curl(L_, 'L', 0.18, 0.1)
        u = smooth(t / 2.05); place(c, Vector((x * 0.55 + lerp(0.18, -0.12, u), -1.50, lerp(1.28, 1.16, u))) + shake(t, 0.5), (x * 0.85, -0.57, 0.83), roll=math.radians(lerp(-6, 6, u)), focus=1.0)
    return upd


@shot('s26', 67.0, 71.65)
def s26():
    office(); p = capone(); rg = random.Random(4); b = empty('bnd'); cf = confetti(70, 4)
    for i in range(2): q = bundle((0, 0, i * 0.0262), h=0.025); q.parent = b
    key = area((-0.9, -1.8, 1.9), (0, 0, 1.3), 62, 0.6, (1, 0.8, 0.55)); area((0.0, 1.35, 2.5), (0, 0.15, 1.35), 90, 1.0, (1, 0.45, 0.12)); area((1.6, -1.2, 1.5), (0, 0, 1.2), 22, 0.8, (0.35, 0.55, 1)); gl = point((0, -0.8, 1.2), 0, (1, 0.75, 0.3), 0.1); c = camera(45, 2.6)

    def upd(t):
        lg = smooth(rng(t, 0.9, 1.5)); gv = ease_io(rng(t, 2.85, 3.5)); bob = 0.015 * lg * math.sin(t * 15) * (1 - gv)
        sit(p, (0, 0.18, 0), 0, hands={'L': (0.28, -0.36, 0.83), 'R': (-0.25, -0.34, 0.84)}, lean=0.08 + 0.14 * gv + bob, head=(lerp(0.06, -0.06, lg) + bob, 0.10 * math.sin(t * 1.6) * (1 - gv)))
        PP.fk_arm(p, 'R', vlerp((-0.26, -0.36, 0.86), (-0.14, -0.52, 1.13), gv), twist=lerp(0, 92, gv), pole=(-0.8, 0.2, -1), aim=vlerp((0.1, -1, 0), (0.10, -1, 0.05), gv)); curl(p, 'R', lerp(0.4, 0.32, gv), lerp(0.2, 0.25, gv)); curl(p, 'L', 0.35, 0.2)
        m = PP.bone_pt(p, 'metacarpal3.R', 0.95); b.location = m + Vector((0.0, -0.035, 0.028)); b.rotation_euler = (0.05, -0.45, math.pi / 2 + 0.08); show([o for q in b.children for o in q.children], t > 2.95); s = pop(t, 2.95, 0.3); b.scale = (max(1e-3, s),) * 3
        expr(p, up=0.8 * smooth(rng(t, 0.1, 0.5)) * (1 - 0.4 * lg), wide=0.6 * rng(t, 0.1, 0.4) * (1 - lg), smile=1.0 * lg, open=0.12 * (1 - lg) + 0.45 * lg * (0.6 + 0.4 * math.sin(t * 15)) * (1 - 0.6 * gv), slit=0.3 * lg, blink=blinks(t, 1.7)); gl.data.energy = 5 * smooth(rng(t, 3.4, 3.7)); gl.location = b.location + Vector((0, -0.1, 0.2)); cf(t - 3.6, b.location + Vector((0, 0, 0.05)), 0.7)
        h = PP.head_pt(p); u = smooth(t / 2.9); v = smooth(rng(t, 2.8, 3.9)); pos = vlerp((-0.55, -1.75, 1.18), (0.25, -1.40, 1.32), u).lerp(Vector((0.14, -1.72, 1.36)), v); place(c, pos + shake(t, 0.5), vlerp(h + Vector((0, 0, -0.07)), vlerp(h, b.location, 0.45), v), roll=math.radians(lerp(-4, 3, smooth(t / 4.6))), focus=lerp((pos - h).length - 0.08, (pos - b.location).length, smooth(rng(t, 3.1, 3.6))))
    return upd


def cuff_ring(m):
    """two half rings hinged at the top; returns root, moving half"""
    r = empty('cuff'); mv = empty('jaw')

    def half(sg):
        def f(bm):
            N = 22; rs = []
            for i in range(N + 1):
                a = sg * math.pi * i / N + math.pi / 2; ring = []
                for dr, dz in ((-0.0035, -0.006), (0.0035, -0.006), (0.0035, 0.006), (-0.0035, 0.006)): ring.append(bm.verts.new(((0.036 + dr) * math.cos(a) * 0.92, (0.036 + dr) * math.sin(a) * 1.05, dz)))
                rs.append(ring)
            for p, q in zip(rs, rs[1:]):
                for k in range(4): j = (k + 1) % 4; bm.faces.new((p[k], p[j], q[j], q[k]))
            bm.faces.new(rs[0]); bm.faces.new(rs[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = bm_obj('half', f, m); md = o.modifiers.new('b', 'BEVEL'); md.width = 0.001; return o
    a = half(1); a.parent = r; b = half(-1); mv.parent = r; mv.location = (0, 0.0378, 0); b.parent = mv; b.location = (0, -0.0378, 0)
    for o in (cyl('hg', 0.005, 0.016, (0, 0.0378, 0), m, 16), box('lk', (0.026, 0.020, 0.015), (0, -0.046, 0), m, 0.003)): o.parent = r
    return r, mv


@shot('s27', 71.65, 72.95)
def s27():
    look(36, gl=0.45); void((0.02, 0.03, 0.08), (0.005, 0.006, 0.02), 1); p = lustig(); st = metal('stl', (0.95, 0.96, 1.0), 0.34); A_, ja = cuff_ring(st); B_, jb = cuff_ring(st); lk = [lathe('ln', [(0.0065 + 0.0022 * math.cos(x), 0.0022 * math.sin(x)) for x in [2 * math.pi * i / 10 for i in range(11)]], st, 24) for _ in range(11)]; area((0.0, -1.3, 2.3), (0, -0.3, 1.1), 45, 1.4, (1, 0.97, 0.92))
    area((-0.8, -1.8, 1.9), (0, -0.3, 1.1), 95, 0.5, (1, 0.85, 0.7)); r = area((-1.3, -0.3, 1.3), (0, -0.3, 1.1), 0, 0.5, (1, 0.02, 0.02)); b = area((1.3, -0.3, 1.3), (0, -0.3, 1.1), 0, 0.5, (0.03, 0.12, 1)); area((0, 1.5, 2.2), (0, 0, 1.3), 60, 0.8, (0.4, 0.5, 1)); c = camera(50, 2.2)

    def upd(t):
        f = math.sin(t * 2 * math.pi * 2.4); r.data.energy = 85 * smooth(f * 3); b.data.energy = 115 * smooth(-f * 3); jk = 0.012 * math.exp(-14 * max(0, t - 0.45)) * math.sin(60 * t) if t > 0.45 else 0
        pose(p, pos=(0, 0, 0), yaw=0, lean=0.05, head=(0.16, 0), hands={'L': (0.3, -0.1, 0.9), 'R': (-0.3, -0.1, 0.9)}); W_ = {}
        for s_, sg in (('L', 1), ('R', -1)): PP.fk_arm(p, s_, (sg * 0.072, -0.33, 1.10 + jk), twist=-35, pole=(sg * 0.8, 0.1, -1), aim=(-sg * 0.12, -1, 0.15)); curl(p, s_, 0.95, 0.6)
        expr(p, inner=0.4, press=0.5, sad=0.25, blink=blinks(t, 2.0)); k = ease_in(rng(t, 0.22, 0.45)); ct = []
        for s_, R, J in (('L', A_, ja), ('R', B_, jb)):
            w0 = PP.bone_pt(p, f'lowerarm02.{s_}', 1.02); d = (PP.bone_pt(p, f'wrist.{s_}', 0.2) - PP.bone_pt(p, f'lowerarm02.{s_}', 0.4)).normalized(); z = d; y = (Vector((0, 0, 1)) - z * z.z).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = w0 + Vector((0, 0, 0.35 * (1 - ease_out(rng(t, 0.0, 0.24))))); M = M @ Matrix.Scale(1.12, 4); R.matrix_world = M; J.rotation_euler = (0, 0, math.radians(95) * (1 - k)); ct.append(min((M @ Vector((q * 0.037, 0.006, 0)) for q in (-1, 1)), key=lambda v: abs(v.x)))
        cp = lambda u: ct[0].lerp(ct[1], u) - Vector((0, 0.012 * math.sin(math.pi * u), 0.030 * math.sin(math.pi * u)))
        for i, o in enumerate(lk): p0, p1 = cp(i / 11), cp((i + 1) / 11); dv = p1 - p0; o.rotation_mode = 'QUATERNION'; o.location = (p0 + p1) / 2; o.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(dv.normalized()) @ Matrix.Rotation(math.pi / 2 * (i % 2) + 0.5, 4, 'X').to_quaternion(); o.scale = (dv.length * 1.5 / 0.0174, 1.15, 1.15)
        u = smooth(t / 1.3); tg = (ct[0] + ct[1]) / 2 + Vector((0, 0, 0.02)); pos = tg + vlerp((-0.34, -0.62, 0.30), (0.16, -0.50, 0.36), u); place(c, pos + shake(t * 2, 4 if 0.45 < t < 0.6 else 0.4), tg + Vector((0, 0, 0.03)), roll=math.radians(lerp(7, -4, u)), focus=(pos - ct[0]).length)
    return upd


@shot('s28', 72.95, 74.35)
def s28():
    look(30, gl=0.6, th=0.9); grad_world((0.01, 0.02, 0.09), (0.05, 0.16, 0.30), (0.06, 0.22, 0.34), 0.8); sea = mat_noise('sea', (0.004, 0.022, 0.04), (0.008, 0.045, 0.07), 0.12, 0.10, 0.7, dist=1.2); plane('sea', 3000, 3000, (0, 0, 0), sea); rk = mat_noise('rk', (0.05, 0.05, 0.05), (0.17, 0.15, 0.12), 0.95, 0.12, 0.9, dist=1.5); rg = random.Random(3)

    def isl(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=40, radius=1)
        for v in bm.verts: n = 1 + 0.10 * math.sin(v.co.x * 9 + v.co.y * 5) + 0.08 * math.sin(v.co.y * 14 + 1) + rg.uniform(-.035, .035); z = v.co.z; v.co = Vector((v.co.x * 105 * n, v.co.y * 48 * n, min(0.62, z) * 34 * n))
    bm_obj('isl', isl, rk); cw = facade_mat('cell', (0.62, 0.56, 0.45), 0.55); dk = gloss('rf', (0.05, 0.05, 0.06), 0.7)
    for s_, l_ in (((86, 22, 17), (6, 4, 27)), ((24, 14, 22), (-46, 0, 29)), ((30, 12, 9), (64, -8, 22)), ((16, 10, 8), (-76, -8, 20))): box('cb', s_, l_, cw); box('rf', (s_[0] + 1.5, s_[1] + 1.5, 1), (l_[0], l_[1], l_[2] + s_[2] / 2 + 0.5), dk)
    for k in range(7): box('sk', (6, 8, 2), (-28 + k * 12, 4, 37), dk)
    wh = gloss('lh', (0.8, 0.78, 0.7), 0.5); cyl('lt', 3.0, 26, (-30, -16, 33), wh); cyl('lg', 2.2, 5, (-30, -16, 48.5), glow('lgm', (1, 0.8, 0.45), 14)); cyl('lc', 3.2, 1.5, (-30, -16, 51.7), dk); cyl('wt', 4, 7, (52, 14, 43), dk)
    bm_ = bpy.data.materials.new('beam'); bm_.use_nodes = True; n = bm_.node_tree.nodes; l = bm_.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (1, 0.8, 0.5, 1); b.inputs['Emission Strength'].default_value = 1.6; tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sp.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 190; mr.inputs['To Min'].default_value = 0.30; mr.inputs['To Max'].default_value = 0; l.new(sp.outputs['X'], mr.inputs['Value']); l.new(mr.outputs[0], b.inputs['Alpha']); bm_.surface_render_method = 'BLENDED'
    BE = []
    for k in range(2):
        def cone(bm): bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=1.5, radius2=20, depth=190); bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'Y')); bmesh.ops.translate(bm, verts=bm.verts, vec=(95, 0, 0))
        o = bm_obj('beam', cone, bm_, True); o.location = (-30, -16, 48.5); o.visible_shadow = False; BE.append(o)
    mo = sun(1.6, 30, 0, (0.45, 0.62, 1.0), 2); mo.rotation_euler = (math.radians(58), 0, math.radians(-120)); md = sphere('moon', 22, (150, 900, 330), glow('mn', (0.85, 0.92, 1), 3), 4); k2 = sun(0.7, 30, 0, (1, 0.55, 0.3), 5); k2.rotation_euler = (math.radians(60), 0, math.radians(30)); c = camera(38); bars = []; ir = metal('ibar', (0.35, 0.37, 0.42), 0.35); root = empty('bars')
    for i in range(-4, 5): o = cyl('br', 0.016, 1.6, (i * 0.105, 0, 0), ir, 24); o.parent = root; bars.append(o)
    for z in (-0.36, 0.36): o = box('cbx', (1.2, 0.022, 0.06), (0, 0, z), ir, 0.004); o.parent = root; bars.append(o)
    bl = point((0, 0, 0), 6, (1, 0.7, 0.4), 0.05)

    def upd(t):
        for k, o in enumerate(BE): o.rotation_euler = (0, 0.03, t * 1.5 + 3.7 + k * math.pi)
        u = t / 1.4; e = smooth(u); pos = vlerp((-190, -330, 30), (-60, -265, 58), e); place(c, pos + shake(t, 25), (0, 0, lerp(34, 38, e)), roll=math.radians(lerp(-5, 2, e))); bpy.context.view_layer.update()
        k = ease_in(rng(t, 0.86, 1.02)); root.matrix_world = c.matrix_world @ Matrix.Translation((lerp(-1.3, 0, k), 0, -1.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); show(bars, t > 0.84); bl.location = c.matrix_world @ Vector((-0.4, 0.5, -0.5)); bl.data.energy = 6 if t > 0.84 else 0
    return upd


@shot('s29', 74.35, 78.5)
def s29():
    look(38, gl=0.25); void((0.04, 0.045, 0.05), (0.01, 0.012, 0.015), 1); plane('dsk', 4, 4, (0, 0, 0), gloss('mtd', (0.03, 0.10, 0.10), 0.45)); s = paper_sheet(0.50, 0.66, (0, 0, 0.002))
    ptext(s, 'CERTIFICATE OF DEATH', 0.036, 0, 0.275, 'times'); pline(s, 0, 0.245, 0.44, 0.0025); pline(s, 0, 0.240, 0.44, 0.001); y = 0.195; ink = (0.03, 0.03, 0.10)
    for a, b in (('NAME', 'VICTOR LUSTIG'), ('DATE', 'MARCH 11, 1947'), ('PLACE', 'SPRINGFIELD, MO')): ptext(s, a, 0.016, -0.215, y + 0.018, 'reg', align='LEFT'); ptext(s, b, 0.030, -0.10, y, 'type', ink, 'LEFT'); pline(s, 0, y - 0.022, 0.44, 0.001); y -= 0.072
    ptext(s, 'OCCUPATION', 0.020, -0.215, -0.045, 'times', align='LEFT'); pline(s, 0, -0.15, 0.44, 0.0015); L_ = []; x0 = -0.1295; dx = 0.037
    for i, ch in enumerate('SALESMAN'): L_.append(ptext(s, ch, 0.060, x0 + i * dx, -0.108, 'type', (0.45, 0.005, 0.01)))
    for i in range(5): pline(s, 0, -0.19 - i * 0.026, 0.44, 0.001, (0.2, 0.18, 0.15))
    arm = empty('arm'); st = metal('tst', (0.75, 0.77, 0.8), 0.2); a = box('ta', (0.010, 0.17, 0.004), (0, 0.085, 0.004), st); hd = box('th', (0.034, 0.028, 0.014), (0, 0, 0.007), st, 0.003); a.parent = arm; hd.parent = arm
    crc = rope('crc', [(0, 0, 0), (0.001, 0, 0)], 0.0038, gloss('mk', (0.85, 0.01, 0.01), 0.4)); cp = []
    for i in range(61): a_ = 2.3 + 2 * math.pi * 1.06 * i / 60; cp.append((0.168 * math.cos(a_) * (1 + 0.02 * i / 60), -0.094 + (0.044 + 0.005 * i / 60) * math.sin(a_), 0.0045))
    pn = empty('pn'); pb = cyl('pb', 0.0065, 0.15, (0, 0, 0.083), gloss('pnr', (0.7, 0.01, 0.01), 0.12, coat=1)); pt = lathe('pt', [(0, 0), (0.0065, 0.016), (0.0065, 0.02)], gloss('pnk', (0.02, 0.02, 0.02), 0.3)); pb.parent = pn; pt.parent = pn; pn.rotation_euler = (0.5, 0.5, 0)
    area((-0.8, 0.6, 0.9), (0, 0, 0), 15, 0.35, (1, 0.84, 0.62)); area((0.9, -0.4, 0.6), (0, 0, 0), 7, 0.4, (0.3, 0.75, 0.9)); c = camera(50, 2.4)

    def upd(t):
        T0 = 2.86; D = 0.062
        for i, o in enumerate(L_): o.hide_render = t < T0 + i * D + 0.02
        i = int(clamp((t - T0) / D, 0, 7.99)); ph = ((t - T0) / D) % 1; up = abs(ph - 0.35) if T0 - 0.05 < t < T0 + 8 * D else 1; lift = 0.10 * min(1, up * 1.3) + (0.25 * max(0, t - T0 - 8 * D) * 4 if t > T0 + 8 * D else 0) + (0.25 if t < T0 - 0.25 else 0.25 * rng(T0 - t, 0.0, 0.25) if t < T0 else 0)
        arm.location = (x0 + i * dx, -0.100, 0.005 + lift * 0.45); arm.rotation_euler = (-lift * 2.2, 0, 0); show([a, hd], T0 - 0.3 < t < T0 + 8 * D + 0.25)
        k = rng(t, 3.45, 3.85); m = max(2, int(61 * k)); crc.hide_render = k <= 0; set_rope(crc, cp[:m]) if k > 0 else None; q = cp[m - 1]; pn.location = Vector(q) + Vector((0, 0, 0.16 * (1 - rng(t, 3.35, 3.45)) + 0.3 * rng(t, 3.87, 4.1))); show([pb, pt], t > 3.3)
        u = smooth(rng(t, 0, 2.6)); v = smooth(rng(t, 2.5, 4.1)); pos = vlerp((-0.40, -0.42, 0.60), (0.14, -0.62, 0.50), u).lerp(Vector((-0.02, -0.62, 0.66)), v); tg = vlerp((0.0, 0.20, 0), (0.0, -0.05, 0), u).lerp(Vector((0, -0.085, 0)), v); place(c, pos + shake(t, 0.3 + (1.2 if T0 < t < T0 + 8 * D else 0)), tg, roll=math.radians(lerp(-9, 2, smooth(t / 4.1))))
    return upd


@shot('s30', 78.5, 81.2)
def s30():
    R = popset(); A_ = image_card('cA', REF + 'cutA.png', 2.4, 1.8, emit=0.25); B_ = image_card('cB', REF + 'cutB.png', 2.4, 1.8, emit=0.25); root = empty('card'); A_.parent = root; B_.parent = root; st = stamp_text('SOLD!', 0.46); cf = confetti(170, 11)
    area((-2, -3, 4), (0, 0, 1), 320, 1.0, (1, 0.95, 0.85)); area((3, -1, 2), (0, 0.5, 1.3), 160, 1, (0.6, 0.8, 1)); c = camera(50)

    def upd(t):
        R.rotation_euler = (0, t * 0.22, 0); k = pop(t, 0.0, 0.38, 1.3); root.location = (0.32, 0.1, 0.62 - 1.7 * (1 - k)); root.rotation_euler = (0, math.radians(6 * (1 - k) + 1.2 * math.sin(t * 5)), 0); f = int(t * 7) % 2; A_.hide_render = f == 1; B_.hide_render = f == 0
        q = ease_in(rng(t, 0.52, 0.70)); show(st.children, t > 0.52); st.location = (0, -0.15, 2.08); st.scale = (lerp(3.5, 1, q) * 0.98,) * 3; st.rotation_euler = (0, math.radians(-9 + (3 * math.exp(-6 * (t - 0.7)) * math.sin(30 * t) if t > 0.7 else 0)), 0); cf(t - 0.7, (0, 0.2, 2.0), 1.3)
        u = smooth(t / 2.7); place(c, Vector((lerp(-0.30, 0.25, u), lerp(-4.7, -4.25, u), 1.45)) + shake(t * 2, 4 if 0.7 < t < 0.88 else 0.4), (0, 0.2, 1.42), roll=math.radians(lerp(3, -2, u)))
    return upd
