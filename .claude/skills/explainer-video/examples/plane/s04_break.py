"""14.7-21.7 Calm high sky. A distant silver jet with a thin contrail; at 17.4 its silhouette quietly separates into
sections that drift apart and sink away into the haze. Respectful: far away, no fire, no people."""
import bpy, math, random
from lib import *
from mathutils import Vector, Euler
import planes as PL, env as EV

START, END = 14.7, 21.7
BREAK = 17.4 - START
TRACK = {}
V = 160.0


def trail_mat():
    m = bpy.data.materials.new('trail'); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sx.inputs[0])
    fd = n.new('ShaderNodeMapRange'); fd.inputs[1].default_value = 0.0; fd.inputs[2].default_value = 0.985
    l.new(sx.outputs['Z'], fd.inputs[0])
    fi = n.new('ShaderNodeMapRange'); fi.inputs[1].default_value = 1.0; fi.inputs[2].default_value = 0.993
    l.new(sx.outputs['Z'], fi.inputs[0])
    a2 = n.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'; l.new(fd.outputs[0], a2.inputs[0]); l.new(fi.outputs[0], a2.inputs[1])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    fc = n.new('ShaderNodeMath'); fc.operation = 'POWER'; fc.inputs[1].default_value = 2.0; l.new(lw.outputs['Facing'], fc.inputs[0])
    ifc = n.new('ShaderNodeMath'); ifc.operation = 'SUBTRACT'; ifc.inputs[0].default_value = 1.0; l.new(fc.outputs[0], ifc.inputs[1])
    a3 = n.new('ShaderNodeMath'); a3.operation = 'MULTIPLY'; l.new(a2.outputs[0], a3.inputs[0]); l.new(ifc.outputs[0], a3.inputs[1])
    pw = n.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 0.85; l.new(a3.outputs[0], pw.inputs[0])
    em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 1, 1, 1); em.inputs['Strength'].default_value = 1.6
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader'); l.new(pw.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    return m


def puff_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    iv = n.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; l.new(lw.outputs['Facing'], iv.inputs[1])
    am = n.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.inputs[1].default_value = 0.6; l.new(iv.outputs[0], am.inputs[0])
    em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.95, 0.96, 1.0, 1); em.inputs['Strength'].default_value = 2.2
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader'); l.new(am.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    m['am'] = am.name
    return m


def build():
    S = sky(elev=30, azim=10, strength=0.6, dust=0.15, sat=1.8)
    bpy.context.scene.view_settings.exposure = -0.45
    sn = sun(energy=4.5, elev=30, azim=10, color=(1.0, 0.93, 0.82))
    sea, emp = PL.cloud_sea('sea', z=-2600, seed=7, size=40000, noise=1400, amp=300)
    EV.cumulus((0, 0, 0), n=12, dist=(9000, 16000), h=(-2400, -1500), size=(2500, 5000), seed=11, bright=1.05)
    j = PL.comet('comet', split=True)
    P = {k: bpy.data.objects[v] for k, v in j['parts'].items()}
    for k in P: P[k].scale = (1, 1, 1)
    tm = trail_mat(); trails = []
    for yy in (-4.6, -2.6, 2.6, 4.6):
        tr = cylinder(f'trail{yy}', 1.0, 1.0, (0, 0, 0), (0, math.radians(90), 0), tm, 16)
        for v in tr.data.vertices: v.co.z += 0.5     # 0..1 along the local axis
        tr['y'] = yy; trails.append(tr)
    r = random.Random(4)
    flakes = []
    alu = PL.alu_mat('alu')
    for i in range(26):
        o = cube(f'flake{i}', (r.uniform(0.3, 1.2), r.uniform(0.3, 1.0), 0.05), (0, 0, 0), alu)
        o['v'] = (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(-12, 18)); o['w'] = (r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-4, 4))
        o['at'] = r.choice((5.0, -6.5)); flakes.append(o)
    puffs = []
    for i, x in enumerate((5.0, -6.8, 2.0, -2.0)):
        o = bpy.data.objects.new(f'puff{i}', bpy.data.meshes.new(f'puff{i}')); link(o)
        bmh = __import__('bmesh').new(); __import__('bmesh').ops.create_uvsphere(bmh, u_segments=24, v_segments=16, radius=1.0); bmh.to_mesh(o.data); bmh.free()
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(puff_mat(f'puffm{i}')); o['x'] = x; o['d'] = i * 0.12; o.visible_shadow = False
        puffs.append(o)
    c = camera(280)
    CAM = Vector((-520, -880, -240))

    def update(tl):
        x = V * tl
        jp = Vector((x, 0, 0))
        j.location = jp
        s = max(0.0, tl - BREAK)
        g = 9.81 * 0.35
        # sections drift apart with the momentum they had, then sink and tumble
        mot = {'nose': ((0.98, 0.0, -0.18 * g * s), (0, math.radians(28) * s, 0)),
               'mid': ((0.93, 0.9, -0.12 * g * s), (math.radians(16) * s, math.radians(6) * s, 0)),
               'tail': ((0.86, -0.7, -0.2 * g * s), (0, -math.radians(38) * s, math.radians(9) * s))}
        for k, o in P.items():
            (fx, fy, fz), rot = mot[k]
            ox = -V * (1 - fx) * s * min(1, s / 0.8)       # slows relative to the formation
            o.location = (ox, fy * s * 2.2, fz * s * 1.1)
            pv = {'nose': Vector((5, 0, 0)), 'mid': Vector((0, 0, 0)), 'tail': Vector((-9, 0, 1))}[k]
            o.rotation_euler = Euler(rot)
            # rotate about the section's own centre
            o.location = Vector(o.location) + pv - o.rotation_euler.to_matrix() @ pv
        for fl in flakes:
            vis = s > 0
            fl.hide_render = not vis
            if vis:
                v = Vector(fl['v']); w = Vector(fl['w'])
                fl.location = jp + Vector((fl['at'], 0, 0)) + Vector((-V * 0.1 * s, 0, 0)) + v * s * 1.2 + Vector((0, 0, -g * s * s * 0.6))
                fl.rotation_euler = (w.x * s, w.y * s, w.z * s)
        for p in puffs:
            ps = max(0.0, s - p['d'])
            p.hide_render = ps <= 0
            if ps > 0:
                p.location = jp + Vector((p['x'] - V * 0.08 * ps, 0, 0))
                sc = 1 + 9 * (1 - math.exp(-ps * 1.2)); p.scale = (sc * 1.4, sc, sc)
                mt = p.data.materials[0]; mt.node_tree.nodes[mt['am']].inputs[1].default_value = 0.35 * math.exp(-ps * 0.6)
        # contrail: from far behind up to the tail (it stops growing at the break and drifts)
        tail = min(x, V * BREAK) - 2
        for tr in trails:
            tr.location = (tail - 2400, tr['y'], 0.3)
            tr.rotation_euler = (0, math.radians(90), 0)
            tr.scale = (0.9, 0.9, 2400)
        cen = jp + Vector((0, 0, -g * s * s * 0.12))
        look = cen + Vector((-12 - 10 * min(s, 3), 0, 0))
        drift = ease_io(rng(tl, 0, 7.0))
        place(c, CAM + Vector((lerp(0, 700, drift), 0, 0)), look, roll=math.radians(-2))
        c.data.lens = lerp(280, 240, drift)
        TRACK['jet'] = cen
    return update
