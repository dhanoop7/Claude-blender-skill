"""25.7-30.6 A wire saw slices the crystal into discs; one disc stands beside a credit card (equally thin); then a disc
is polished until it reflects like a mirror."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *
from chip import *

START, END = 25.7, 30.6
C1, C2 = 27.55, 28.5
TRACK = {}
R = 0.16
NS = 17
SP = 0.05


def build():
    setup(samples=40, exposure=-0.3, glare_th=0.8, glare_str=0.5)
    void(top=(0.025, 0.035, 0.045))
    rg = random.Random(2)
    si = metal('waferraw', (0.62, 0.64, 0.7), 0.32)
    # panels for reflections (all phases)
    for ox in (0, 20, 40):
        for a, col, e in ((-2.0, (1, 1, 1), 5), (-1.0, CYAN, 6), (-0.2, GOLD, 4), (1.2, (1, 1, 1), 3), (2.4, CYAN, 5)):
            pn = box('panel', (0.35, 0.02, 2.6), (ox + math.cos(a) * 3.2, math.sin(a) * 3.2, 1.2), glow('pnl', col, e))
            pn.rotation_euler = (0, 0, a + math.pi / 2)
        black_floor(14, 0.1, loc=(ox, 0, 0), name=f'floor{ox}')
    # ---------- phase 1: ingot + wire saw
    Z0 = 0.2
    slices = []
    for i in range(NS):
        x = (i - (NS - 1) / 2) * SP
        o = cyl(f'sl{i}', R, SP - 0.0008, (x, 0, Z0), si, seg=96, rot=(0, math.pi / 2, 0))
        slices.append((o, x))
    for sx in (-1, 1):
        box('support', (0.9, 0.05, 0.05), (0, sx * 0.1, 0.04), metal('sup', (0.2, 0.2, 0.22), 0.3), bevel=0.01)
    wire_m = glow('wire', CYAN, 10)
    wires = [cyl(f'w{i}', 0.0012, 0.75, ((i - (NS - 2) / 2) * SP, 0, 0.5), wire_m, seg=8, rot=(math.pi / 2, 0, 0)) for i in range(NS - 1)]
    rollers = []
    sparks = [sphere(f'cut{i}', 0.006, (0, 0, 0), glow('cutg', (1.0, 0.85, 0.6), 40), sub=1) for i in range(NS - 1)]
    # ---------- phase 2: wafer beside a credit card (x = 20)
    O2 = Vector((20, 0, 0))
    H2 = 0.02
    wf2 = cyl('wafer2', 0.15, 0.00078, (0, 0, 0), metal('wafer2m', (0.72, 0.74, 0.8), 0.16, film=320), seg=160)
    card_m = gloss('card', (0.02, 0.02, 0.025), 0.25, coat=1.0)
    card = box('card', (0.0856, 0.00076, 0.054), (0, 0, 0), card_m, bevel=0.0003, seg=2)
    stripe = box('stripe', (0.0856, 0.0009, 0.009), (0, 0, 0.012), metal('gold', GOLD, 0.25)); stripe.parent = card
    stripe.scale = (1 / 0.0856 * 0.0856, 1, 1)
    wf2.data.materials[0] = metal('wafer2m', (0.72, 0.74, 0.8), 0.3, film=320)
    wf2.data.materials.append(glow('wedge', CYAN, 40))
    for pg in wf2.data.polygons:
        if abs(pg.normal.z) < 0.5: pg.material_index = 1
    card.data.materials.append(glow('cedge', GOLD, 40))
    for pg in card.data.polygons:
        if abs(pg.normal.y) < 0.5: pg.material_index = 1
    stand = box('stand', (0.7, 0.3, H2), O2 + Vector((0.03, 0, H2 / 2)), gloss('standm', (0.008, 0.008, 0.01), 0.15))
    for j, col in enumerate(((0.7, 0.92, 1.0), GOLD)):
        box(f'bpanel{j}', (0.02, 0.02, 0.6), O2 + Vector((-0.32 + 0.7 * j, 0.25, 0.3)), glow(f'bp{j}', col, 10))
    # ---------- phase 3: polishing (x = 40)
    O3 = Vector((40, 0, 0))
    wm = metal('wafer3', (0.7, 0.72, 0.78), 0.45, film=0)
    wf3 = cyl('wafer3', 0.15, 0.0008, O3 + Vector((0, 0, 0.0204)), wm, seg=160)
    chuck = cyl('chuck', 0.17, 0.04, O3 + Vector((0, 0, 0.0)), gloss('chk', (0.03, 0.03, 0.035), 0.3), seg=96)
    pad = cyl('pad', 0.085, 0.025, O3, gloss('padm', (0.22, 0.23, 0.25), 0.9), seg=64)
    head = cyl('head', 0.06, 0.12, O3, metal('headm', (0.3, 0.3, 0.32), 0.3), seg=48)
    ring = bm_obj('ring', lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=0.15, radius2=0.15, depth=0.002), glow('ringg', CYAN, 0))
    ring.location = O3 + Vector((0, 0, 0.021))
    strip = box('strip3', (1.6, 0.04, 0.04), O3 + Vector((0, 2.0, 0.35)), glow('st3', CYAN, 10))
    strip2 = box('strip4', (1.6, 0.04, 0.04), O3 + Vector((0, 2.2, 0.6)), glow('st4', GOLD, 8))
    area((1.0, -1.2, 1.4), (0, 0, 0.2), 200, 1.2, (1, 1, 1), sx=0.2)
    area((-1.2, 0.8, 1.0), (0, 0, 0.2), 300, 1.2, CYAN, sx=0.2)
    sb = box('softbox', (1.4, 0.02, 0.9), O2 + Vector((0.0, -2.2, 0.6)), glow('sbm', (0.75, 0.85, 1.0), 0.12)); sb.visible_camera = False
    sb2 = box('softbox2', (0.5, 0.02, 0.5), O2 + Vector((0.9, -1.6, 0.9)), glow('sbm2', GOLD, 3)); sb2.visible_camera = False
    sb2.rotation_euler = (0, 0, 0.6)
    _l2 = area(O2 + Vector((0.5, 0.5, 0.5)), O2 + Vector((0.05, 0, 0.1)), 60, 0.3, CYAN, sx=1.2); _l2.data.specular_factor = 0.1
    _l = area(O2 + Vector((-0.4, -0.9, 0.6)), O2 + Vector((0.05, 0, 0.12)), 50, 0.6, (1, 1, 1), sx=0.6); _l.data.specular_factor = 0.12
    area(O3 + Vector((0.5, -0.6, 0.8)), O3, 80, 0.8, (1, 1, 1), sx=0.2)
    c = camera(40, fstop=4)

    def update(tl):
        t = tl + START
        if t < C1:
            wz = lerp(0.5, Z0 - R - 0.03, ease_io(rng(t, 25.8, 26.95)))
            for w in wires: w.location.z = wz
            for r_ in rollers: r_.location.z = wz; r_.rotation_euler.x = t * 8
            inside = abs(wz - Z0) < R
            for i, sp in enumerate(sparks):
                sp.location = (wires[i].location.x, -math.sqrt(max(0, R * R - (wz - Z0) ** 2)), wz)
                sp.hide_render = not inside
            sep = ease_out(rng(t, 26.95, 27.5))
            for i, (o, x) in enumerate(slices):
                o.location.x = x * (1 + 0.9 * sep)
                o.rotation_euler = (0, math.pi / 2 + (i - NS / 2) * 0.012 * sep, 0)
            k = ease_io(rng(t, START, C1))
            pos = vlerp((1.05, -1.25, 0.95), (0.7, -1.05, 0.55), k); look = vlerp((0, 0, 0.25), (0, 0, 0.18), k)
            place(c, pos + shake(t, 0.3), look); c.data.lens = 38
            c.data.dof.aperture_fstop = 5.6
        elif t < C2:
            k = ease_io(rng(t, C1, C2))
            sk = ease_io(rng(t, 27.75, 28.35)); spin = math.radians(lerp(25, 97.8, sk)); spin_c = math.radians(lerp(25, 82.2, sk))
            wf2.location = O2 + Vector((-0.08, 0, H2 + 0.15)); wf2.rotation_mode = 'XYZ'; wf2.rotation_euler = (Matrix.Rotation(spin, 3, 'Z') @ Matrix.Rotation(math.pi / 2, 3, 'X')).to_euler()
            card.location = O2 + Vector((0.14, 0, H2 + 0.027)); card.rotation_euler = (0, 0, spin_c)
            look = O2 + Vector((0.03, 0, 0.12))
            pos = look + vlerp((0.02, -0.95, 0.05), (0.0, -0.8, 0.02), k)
            place(c, pos, look); c.data.lens = 50
            c.data.dof.aperture_fstop = 8
        else:
            u = rng(t, 28.6, 30.0)
            sweep = math.sin(u * math.pi * 2.0) * 0.09
            lift = ease_io(rng(t, 29.6, 30.1))
            pz = 0.021 + 0.015 + lift * 0.35
            pad.location = O3 + Vector((sweep, 0.02 * math.cos(u * 9), pz)); pad.rotation_euler.z = t * 20
            head.location = pad.location + Vector((0, 0, 0.075)); head.rotation_euler.z = t * 20
            m = ease_io(rng(t, 28.8, 29.9))
            node(wm, 'bsdf').inputs['Roughness'].default_value = lerp(0.45, 0.015, m)
            node(wm, 'bsdf').inputs['Thin Film Thickness'].default_value = 300 * m
            node(bpy.data.materials['ringg'], 'emit').inputs[1].default_value = 12 * max(0, 1 - abs(t - 30.05) / 0.3)
            k = ease_io(rng(t, C2, END))
            look = O3 + Vector((0, 0.02, 0.02))
            pos = O3 + vlerp((0.42, -0.5, 0.32), (0.1, -0.42, 0.11), k)
            place(c, pos + shake(t, 0.2), look); c.data.lens = 40
            c.data.dof.aperture_fstop = 5.6
        c.data.dof.focus_distance = (Vector(c.location) - (look if t >= C1 else Vector((0, 0, 0.2)))).length
        TRACK['card'] = O2 + Vector((0.14, 0, H2 + 0.07))
        TRACK['wafer'] = O2 + Vector((-0.08, 0, H2 + 0.31))
    return update
