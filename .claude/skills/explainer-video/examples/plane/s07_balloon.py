"""34.2-41.8 X-ray cutaway of the jet on a dark blueprint backdrop: a glowing translucent skin with its ring frames and
cabin floor. At cruising height the cabin inflates like a balloon (pressure arrows push outward, the skin warms from
cyan to orange), then relaxes on landing; it happens again on the next flight."""
import bpy, bmesh, math
from lib import *
from mathutils import Vector
import planes as PL, stage as SG

START, END = 34.2, 41.8
TRACK = {}
CYCLES = [(35.35, 38.0, 38.3, 39.0), (39.15, 39.9, 40.2, 41.0)]   # inflate start, full, relax start, relaxed


def xray_mat(name='xray', col=(0.1, 0.75, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; l.new(lw.outputs['Facing'], pw.inputs[0])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 0.015; l.new(pw.outputs[0], ad.inputs[0])
    warm = n.new('ShaderNodeValue'); warm.outputs[0].default_value = 0.0
    cm = n.new('ShaderNodeMix'); cm.data_type = 'RGBA'; l.new(warm.outputs[0], cm.inputs['Factor'])
    cm.inputs[6].default_value = (*col, 1); cm.inputs[7].default_value = (1.0, 0.42, 0.05, 1)
    em = n.new('ShaderNodeEmission'); l.new(cm.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 2.0
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader'); l.new(ad.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    m['warm'] = warm.name
    return m


def arrow(name, mat, L=1.0, r=0.07):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=L * 0.7,
                              matrix=__import__('mathutils').Matrix.Translation((0, 0, L * 0.35)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r * 2.6, radius2=0.0, depth=L * 0.3,
                              matrix=__import__('mathutils').Matrix.Translation((0, 0, L * 0.85)))
    return mesh_obj(name, f, mat)


def build():
    SG.studio(top=(0.004, 0.02, 0.05), bottom=(0.0, 0.006, 0.02), bokeh=0)
    # blueprint grid floor far below
    gm = bpy.data.materials.new('grid'); gm.use_nodes = True
    n = gm.node_tree.nodes; l = gm.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.0, 0.01, 0.03, 1); b.inputs['Roughness'].default_value = 0.6
    br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 0.5; br.inputs['Mortar Size'].default_value = 0.004
    br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (0, 0, 0, 1); br.inputs['Mortar'].default_value = (0.1, 0.45, 0.8, 1)
    br.offset = 0.0; br.squash = 1.0
    tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], br.inputs['Vector'])
    l.new(br.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.2
    plane('grid', 400, 400, (0, 0, -9), gm)
    j = PL.comet('xj', windows=True)
    xm = xray_mat('xray'); fm = flat('frames', (0.5, 0.95, 1.0), 0.5, emit=4.0)
    for o in bpy.data.objects:
        if o.type == 'MESH' and (o.name == 'xj' or o.name.startswith('xj_')):
            o.data.materials.clear(); o.data.materials.append(xm)
            for mo in o.modifiers:
                if mo.type == 'SUBSURF': mo.render_levels = 1
    # ring frames + cabin floor + seats rows (simple glowing boxes) inside the barrel
    root = bpy.data.objects.new('cabin', None); link(root); root.parent = j
    for i in range(26):
        x = 7.5 - i * 0.55
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=1.47)
        me = bpy.data.meshes.new(f'ring{i}'); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new(f'ring{i}', me)); o.rotation_euler = (0, math.radians(90), 0); o.location = (x, 0, 0)
        w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = 0.03
        o.data.materials.append(fm); o.parent = root
    fl = cube('floor', (15, 2.6, 0.04), (0, 0, -0.62), xray_mat('floorm', (0.1, 0.5, 0.8))); fl.parent = root
    seatm = xray_mat('seats', (0.3, 0.85, 1.0))
    for i in range(12):
        for sy in (-0.85, -0.45, 0.45, 0.85):
            s = cube(f'seat{i}{sy}', (0.45, 0.36, 0.5), (6.6 - i * 1.02, sy, -0.35), seatm); s.parent = root
    am = flat('parrow', (1.0, 0.45, 0.05), 0.5, emit=6.0)
    arrows = []
    for i in range(5):
        x = 5.5 - i * 2.6
        for k in range(8):
            a = 2 * math.pi * k / 8 + (0.2 if i % 2 else 0)
            o = arrow(f'ar{i}{k}', am, 1.0)
            o['a'] = a; o['x'] = x; arrows.append(o)
    c = camera(30, fstop=None)

    def update(tl):
        T = tl + START
        inf = 0.0
        for a0, a1, r0, r1 in CYCLES:
            inf = max(inf, ease_io(rng(T, a0, a1)) * (1 - ease_io(rng(T, r0, r1))))
        sy = 1 + 0.11 * inf
        j.location = (0, 0, 0)
        j.scale = (1 + 0.02 * inf, sy, sy)
        for mt in (xm, seatm):
            mt.node_tree.nodes[mt['warm']].outputs[0].default_value = 0.85 * inf
        for o in arrows:
            a, x = o['a'], o['x']
            r = 1.5 * sy + 0.15 + 0.35 * inf
            d = Vector((0, math.sin(a), math.cos(a)))
            p = Vector((x, 0, 0)) + d * r
            o.location = p
            o.rotation_euler = d.to_track_quat('Z', 'X').to_euler()
            s = 0.25 + 0.9 * inf
            o.scale = (s, s, s)
            o.hide_render = inf < 0.03
        k = ease_io(rng(T, START, END))
        pos = vlerp((15, -13.5, 5.5), (10.5, -11.5, 2.8), k)
        place(c, pos, vlerp((0.5, 0, -0.2), (-1.5, 0, 0.0), k), roll=math.radians(lerp(-4, 2, k)))
        TRACK['cabin'] = Vector((0, 0, 1.6 * sy))
    return update
