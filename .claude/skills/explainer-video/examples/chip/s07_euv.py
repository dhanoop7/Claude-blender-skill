"""37.9-47.8 Draw on it with light. Inside a huge machine a stream of molten tin droplets falls; laser pulses hit each one
in bright violet flashes; the light bounces off mirrors and draws fine glowing abstract patterns onto the disc."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *
from chip import *

START, END = 37.9, 47.8
C1, C2 = 40.0, 45.0
TRACK = {}
F = Vector((0, 0, 0.6))    # plasma focus


def pattern_mat(name, color=CYAN):
    """fine abstract interference pattern, revealed by a sweep value"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.7, 0.72, 0.78, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.05
    b.inputs['Thin Film Thickness'].default_value = 350
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    k1 = n.new('ShaderNodeMath'); k1.operation = 'MULTIPLY'; k1.inputs[1].default_value = 52; l.new(nz.outputs['Fac'], k1.inputs[0])
    fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'; l.new(k1.outputs[0], fr.inputs[0])
    dv = n.new('ShaderNodeMath'); dv.operation = 'ABSOLUTE'
    sb = n.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; l.new(fr.outputs[0], sb.inputs[0]); l.new(sb.outputs[0], dv.inputs[0])
    mx = n.new('ShaderNodeMapRange'); mx.inputs['From Min'].default_value = 0.44; mx.inputs['From Max'].default_value = 0.5
    l.new(dv.outputs[0], mx.inputs['Value'])
    # fine grid of tiny cells layered on top (very faint)
    w2 = n.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value = 240; w2.inputs['Distortion'].default_value = 0.0
    l.new(tc.outputs['Object'], w2.inputs['Vector'])
    # sweep mask on object X (value node drives it)
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
    sw = n.new('ShaderNodeValue'); sw.outputs[0].default_value = -1.0
    sub = n.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; l.new(sw.outputs[0], sub.inputs[0]); l.new(sep.outputs['Y'], sub.inputs[1])
    mk = n.new('ShaderNodeMapRange'); mk.inputs['From Min'].default_value = 0.0; mk.inputs['From Max'].default_value = 0.01
    l.new(sub.outputs[0], mk.inputs['Value'])
    em = n.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; l.new(mx.outputs['Result'], em.inputs[0]); l.new(mk.outputs[0], em.inputs[1])
    gain = n.new('ShaderNodeMath'); gain.operation = 'MULTIPLY'; gain.inputs[1].default_value = 6.0; l.new(em.outputs[0], gain.inputs[0])
    b.inputs['Emission Color'].default_value = (*color, 1); l.new(gain.outputs[0], b.inputs['Emission Strength'])
    NODES[(m.name, 'sweep')] = sw; NODES[(m.name, 'gain')] = gain
    return m


def beam(name, a, b, r, mat):
    d = Vector(b) - Vector(a)
    o = cyl(name, r, d.length, (Vector(a) + Vector(b)) / 2, mat, seg=16, cap=False)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    return o


def cone(name, apex, base_c, r, mat):
    d = Vector(base_c) - Vector(apex)
    o = bm_obj(name, lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.0, radius2=r, depth=d.length), mat)
    o.location = (Vector(apex) + Vector(base_c)) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    return o


def build():
    setup(samples=40, exposure=-0.3, glare_th=0.7, glare_str=0.7)
    void()
    rg = random.Random(8)
    # ---------------- A: wafer under a scanning light (x = -30)
    OA = Vector((-30, 0, 0))
    pa = pattern_mat('patA', CYAN)
    wa = cyl('waferA', 0.15, 0.002, OA, pa, seg=160)
    cyl('chuckA', 0.17, 0.03, OA + Vector((0, 0, -0.016)), gloss('chkA', (0.03, 0.03, 0.035), 0.3), seg=96)
    scanA = beam('scanA', OA + Vector((0, 0, 0.8)), OA, 0.0007, glow('scanAm', (0.8, 0.95, 1.0), 12, alpha=0.6))
    for a, col in ((-2.0, CYAN), (-0.6, GOLD), (1.0, (1, 1, 1))):
        pn = box('pnA', (0.3, 0.02, 1.6), OA + Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, 0.6)), glow('pnAm', col, 4)); pn.rotation_euler = (0, 0, a + math.pi / 2); pn.visible_camera = False
    # ---------------- B: source chamber
    wallm = metal('chamber', (0.25, 0.26, 0.28), 0.35, aniso=0.5)
    ch = lathe('vessel', [(1.3, -0.3), (1.3, 1.9), (0.9, 2.4), (0.35, 2.6)], wallm)
    ch.visible_camera = False
    for z in (0.1, 0.5, 0.9, 1.3, 1.7):
        cyl('rib', 1.28, 0.04, (0, 0, z), metal('ribm', (0.4, 0.4, 0.42), 0.25), seg=96, cap=False).visible_camera = False
    # collector: concave dish with multilayer (iridescent gold) coating
    prof = [(0.06 + 0.64 * i / 24, 0.0 + 0.55 * (0.06 + 0.64 * i / 24) ** 2) for i in range(25)]
    coll = lathe('collector', prof, metal('coll', (0.95, 0.75, 0.45), 0.04, film=520))
    for pg in coll.data.polygons: pg.use_smooth = True
    md = coll.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.03
    # droplet generator nozzle
    noz = cyl('nozzle', 0.03, 0.4, F + Vector((0, 0, 0.95)), metal('nozm', (0.55, 0.55, 0.58), 0.2), seg=24)
    cyl('nozbody', 0.09, 0.5, F + Vector((0, 0, 1.4)), metal('nozb', (0.3, 0.3, 0.32), 0.3), seg=32)
    catcher = cyl('catcher', 0.04, 0.2, F + Vector((0, 0, -0.45)), metal('catm', (0.3, 0.3, 0.32), 0.3), seg=24)
    # droplets
    NDR = 60
    tin = metal('tin', (0.8, 0.82, 0.88), 0.08)
    drops = [sphere(f'drop{i}', 0.006, F, tin, sub=2) for i in range(NDR)]
    flashes = [sphere(f'fl{i}', 0.011, F, glow('flm', VIOLET, 14, alpha=0.75), sub=3) for i in range(3)]
    core = sphere('core', 0.004, F, glow('corem', (0.9, 0.8, 1.0), 40), sub=2)
    flash_l = point(F, 400, VIOLET, 0.05)
    laser = beam('laser', Vector((0, 0, -0.2)), F, 0.0022, glow('laserm', (1.0, 0.25, 0.15), 10, alpha=0.6))
    euv = cone('euv', F, Vector((0, 0, 0.18)), 0.6, glow('euvm', VIOLET, 1.2, alpha=0.18))
    euv2 = cone('euv2', Vector((0, 0, 2.3)), Vector((0, 0, 0.25)), 0.62, glow('euvm2', VIOLET, 1.0, alpha=0.14))
    area((1.0, -1.0, 2.2), (0, 0, 0.6), 300, 1.0, CYAN, sx=0.2)
    area((-1.0, -0.6, 0.4), (0, 0, 0.6), 200, 1.0, GOLD, sx=0.2)
    # ---------------- C: optics + wafer (x = 30)
    OC = Vector((30, 0, 0))
    pc = pattern_mat('patC', VIOLET)
    wc = cyl('waferC', 0.15, 0.002, OC, pc, seg=160)
    cyl('chuckC', 0.17, 0.03, OC + Vector((0, 0, -0.016)), gloss('chkC', (0.03, 0.03, 0.035), 0.3), seg=96)
    mirr = metal('mirr', (0.9, 0.8, 0.6), 0.03, film=500)
    M1 = OC + Vector((-0.5, 0, 1.6)); M2 = OC + Vector((0.0, 0.0, 1.6)); M0 = OC + Vector((-0.5, 0, 2.6))
    bm_ = glow('bmC', VIOLET, 6, alpha=0.5)
    b3 = cone('b3', M2, OC + Vector((0, 0, 0.003)), 0.012, glow('b3m', VIOLET, 4, alpha=0.45))
    spotC = sphere('spotC', 0.012, OC, glow('spotm', (0.85, 0.7, 1.0), 30), sub=2)
    for a, col in ((-2.0, CYAN), (-0.8, GOLD), (0.6, (1, 1, 1)), (2.2, VIOLET)):
        pn = box('pnC', (0.3, 0.02, 2.4), OC + Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 1.0)), glow('pnCm', col, 3)); pn.rotation_euler = (0, 0, a + math.pi / 2); pn.visible_camera = False
    c = camera(35, fstop=4)

    def update(tl):
        t = tl + START
        if t < C1:
            k = ease_io(rng(t, START, C1))
            sw = lerp(-0.16, 0.05, k)
            node(pa, 'sweep').outputs[0].default_value = sw
            scanA.location = OA + Vector((0, sw, 0.4)); scanA.rotation_euler = (0, 0, 0)
            pos = OA + vlerp((0.25, -0.5, 0.42), (0.12, -0.36, 0.2), k); look = OA + Vector((0, sw * 0.5, 0))
            place(c, pos + shake(t, 0.2), look); c.data.lens = 40
            c.data.dof.focus_distance = (look - pos).length; c.data.dof.aperture_fstop = 5.6
        elif t < C2:
            # droplets fall through the focus; each one that reaches it is vaporised
            v = 2.2
            for i, d in enumerate(drops):
                z = F.z + 0.9 - ((t * v * 1.0 + i * 0.03) % (NDR * 0.03))
                d.location = (0, 0, z)
                d.hide_render = z < F.z + 0.002 and t > 41.3
            on = t > 41.3
            for j, fl in enumerate(flashes):
                ph = (t * 24 + j * 0.37) % 1.0
                fl.hide_render = not on
                fl.scale = (0.3 + 1.2 * ph,) * 3
                fl.location = F + Vector((0, 0, 0.004 * j))
            core.hide_render = not on
            flash_l.data.energy = (900 * (0.6 + 0.4 * math.sin(t * 157))) if on else 0
            laser.hide_render = not on
            euv.hide_render = euv2.hide_render = t < 42.8
            k = ease_io(rng(t, C1, C2))
            look = F.lerp(Vector((0, 0, 0.9)), ease_io(rng(t, 42.6, C2)))
            a = lerp(-1.2, -1.55, k)
            d = lerp(0.32, 2.6, ease_io(rng(t, 42.3, C2)) ** 1.2)
            pos = look + Vector((math.cos(a) * d, math.sin(a) * d, lerp(0.02, 0.8, ease_io(rng(t, 42.3, C2)))))
            place(c, pos + shake(t, 0.35), look); c.data.lens = lerp(70, 30, ease_io(rng(t, 42.3, C2)))
            c.data.dof.focus_distance = (F - pos).length; c.data.dof.aperture_fstop = lerp(2.8, 8, k)
        else:
            k = ease_io(rng(t, C2, END))
            sw = lerp(-0.16, 0.16, rng(t, C2 + 0.2, END))
            node(pc, 'sweep').outputs[0].default_value = sw
            spotC.location = OC + Vector((0.04 * math.sin(t * 9), sw, 0.003))
            b3.hide_render = False
            # point the last beam at the moving spot
            d3 = spotC.location - M2
            b3.location = (M2 + spotC.location) / 2; b3.rotation_euler = (-d3).to_track_quat('Z', 'Y').to_euler()
            b3.scale = (1, 1, d3.length / (OC + Vector((0, 0, 0.003)) - M2).length)
            pos = OC + vlerp((0.55, -0.9, 0.9), (0.22, -0.48, 0.32), k); look = OC + vlerp((0, 0, 0.25), (0, 0.02, 0.02), k)
            place(c, pos + shake(t, 0.3), look); c.data.lens = lerp(26, 38, k)
            c.data.dof.focus_distance = (look - pos).length; c.data.dof.aperture_fstop = 8
        TRACK['focus'] = F
        TRACK['waferC'] = OC
    return update
