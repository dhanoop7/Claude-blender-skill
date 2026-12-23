"""56.9-65.5 Extreme close-up of a cabin window's three panes in a dark studio. The tiny hole in the middle pane glows;
the panes separate into an exploded view; small air arrows pass through the hole (pressure balances), the outer pane bulges
and glows as it takes the strain, and fog on the panes clears."""
import bpy, bmesh, math
from lib import *
from mathutils import Vector, Matrix
import cabin as CB, stage as SG

START, END = 56.9, 65.5
TRACK = {}
W, H, RC = 0.3, 0.42, 0.13
HOLE = Vector((0.0, 0.0, -0.16))
HR = 0.0065


def glass_mat(name, tint=(0.85, 0.95, 1.0), edge=(0.35, 0.8, 1.0), edge_k=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
    tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    fr = n.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = n.new('ShaderNodeMixShader'); l.new(fr.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.15
    em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 2.0
    tint_v = n.new('ShaderNodeMix'); tint_v.data_type = 'RGBA'
    warm = n.new('ShaderNodeValue'); warm.outputs[0].default_value = 0.0
    l.new(warm.outputs[0], tint_v.inputs['Factor']); tint_v.inputs[6].default_value = (*edge, 1); tint_v.inputs[7].default_value = (1.0, 0.35, 0.05, 1)
    l.new(tint_v.outputs[2], em.inputs['Color'])
    ek = n.new('ShaderNodeMath'); ek.operation = 'MULTIPLY'; ek.inputs[1].default_value = edge_k; l.new(lw.outputs['Fresnel'], ek.inputs[0])
    wk = n.new('ShaderNodeMath'); wk.operation = 'MULTIPLY_ADD'; wk.inputs[2].default_value = 0.0; l.new(warm.outputs[0], wk.inputs[0]); wk.inputs[1].default_value = 0.35
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; l.new(ek.outputs[0], ad.inputs[0]); l.new(wk.outputs[0], ad.inputs[1])
    m2 = n.new('ShaderNodeMixShader'); l.new(ad.outputs[0], m2.inputs[0]); l.new(mx.outputs[0], m2.inputs[1]); l.new(em.outputs[0], m2.inputs[2])
    fog = n.new('ShaderNodeValue'); fog.outputs[0].default_value = 0.0
    # fog: milky diffuse with a noisy edge-in pattern
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    fm = n.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; l.new(fog.outputs[0], fm.inputs[0]); l.new(nz.outputs['Fac'], fm.inputs[1])
    fm2 = n.new('ShaderNodeMath'); fm2.operation = 'MULTIPLY'; fm2.inputs[1].default_value = 1.5; fm2.use_clamp = True; l.new(fm.outputs[0], fm2.inputs[0])
    df = n.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (0.8, 0.86, 0.9, 1)
    m3 = n.new('ShaderNodeMixShader'); l.new(fm2.outputs[0], m3.inputs[0]); l.new(m2.outputs[0], m3.inputs[1]); l.new(df.outputs[0], m3.inputs[2])
    l.new(m3.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    m['warm'] = warm.name; m['fog'] = fog.name
    return m


def pane(name, thick, mat, hole=False, curve=0.0):
    bm = bmesh.new()
    outer = [bm.verts.new((x, 0, z)) for x, z in CB.rrect(W, H, RC, 14)]
    es = [bm.edges.new((outer[i], outer[(i + 1) % len(outer)])) for i in range(len(outer))]
    if hole:
        ring = [bm.verts.new((HOLE.x + HR * math.cos(a), 0, HOLE.z + HR * math.sin(a))) for a in (2 * math.pi * i / 24 for i in range(24))]
        es += [bm.edges.new((ring[i], ring[(i + 1) % 24])) for i in range(24)]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
    if hole:
        for f in list(bm.faces):
            c = f.calc_center_median()
            if (Vector((c.x, 0, c.z)) - HOLE).length < HR * 0.98: bm.faces.remove(f)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.03], cuts=2, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = thick; sol.offset = 0
    o['rest'] = [tuple(v.co) for v in me.vertices]
    return o


def bulge(o, k):
    for v, r in zip(o.data.vertices, o['rest']):
        x, z = r[0] / (W / 2), r[2] / (H / 2)
        f = max(0.0, 1 - (x * x + z * z) * 0.8)
        v.co = (r[0], r[1] + k * f, r[2])
    o.data.update()


def chevron(name, mat, s=0.012):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=s * 0.6, radius2=0.0, depth=s * 1.4,
                              matrix=Matrix.Translation((0, 0, s * 0.7)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=s * 0.22, radius2=s * 0.22, depth=s * 1.2)
    return mesh_obj(name, f, mat)


def build():
    SG.studio(top=(0.08, 0.2, 0.38), bottom=(0.01, 0.03, 0.07), bokeh=46, dist=1.6, spread=(1.4, 1.2), warm=0.35, size=0.6, depth=1.5)
    gi = glass_mat('inner', (0.9, 0.95, 0.98), (0.6, 0.85, 1.0), 1.4)
    gm = glass_mat('middle')
    go = glass_mat('outer', edge_k=2.4)
    pin = pane('pane_in', 0.004, gi)
    pmid = pane('pane_mid', 0.008, gm, hole=True)
    pout = pane('pane_out', 0.014, go)
    ringm = flat('holeglow', (0.2, 0.9, 1.0), 0.3, emit=0.0)
    hr = bpy.data.objects.new('holering', bpy.data.curves.new('holering', 'CURVE')); link(hr)
    hr.data.dimensions = '3D'; hr.data.bevel_depth = 0.0016
    sp = hr.data.splines.new('POLY'); sp.points.add(31); sp.use_cyclic_u = True
    for i, pt in enumerate(sp.points):
        a = 2 * math.pi * i / 32; pt.co = (HOLE.x + (HR + 0.002) * math.cos(a), 0, HOLE.z + (HR + 0.002) * math.sin(a), 1)
    hr.data.materials.append(ringm)
    halo = cylinder('halo', 1.0, 0.0001, (0, 0, 0), (math.radians(90), 0, 0), CB.pane_mat('halom'), 32)
    halo.hide_render = True
    am = flat('airarrow', (0.4, 0.95, 1.0), 0.4, emit=12.0)
    arrows = [chevron(f'air{i}', am, 0.04) for i in range(9)]
    pm = flat('pressarrow', (1.0, 0.45, 0.05), 0.4, emit=6.0)
    parrows = [chevron(f'pr{i}', pm, 0.02) for i in range(10)]
    SG.key_area((-0.6, -0.8, 0.6), (0, 0, 0), 25, 0.6, (0.8, 0.9, 1.0))
    SG.key_area((0.7, 0.4, -0.3), (0, 0, 0), 20, 0.4, (1.0, 0.85, 0.7))
    c = camera(60, fstop=4.0)

    def update(tl):
        T = tl + START
        ex = ease_io(rng(T, 58.7, 59.8))
        gap = lerp(0.016, 0.12, ex)
        pin.location = (0, -gap, 0); pmid.location = (0, 0, 0); pout.location = (0, gap, 0)
        hr.location = (0, -0.0045, 0)
        hg = smooth(rng(T, 57.3, 57.8))
        ringm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = hg * (6 + 3 * math.sin(T * 8))
        # strain on the outer pane (61.5-63.0), relaxes after
        st = smooth(rng(T, 61.5, 62.2)) * (1 - smooth(rng(T, 63.0, 63.6)))
        bulge(pout, 0.022 * st)
        go.node_tree.nodes[go['warm']].outputs[0].default_value = st
        # fog forms on the inner/middle panes, then clears once air flows through the hole
        fg = smooth(rng(T, 62.6, 63.3)) * (1 - smooth(rng(T, 63.7, 65.0)))
        for mt in (gi, gm):
            mt.node_tree.nodes[mt['fog']].outputs[0].default_value = 0.55 * fg
        # air arrows: from the cabin-side gap, through the hole, into the outer gap (60.1-62.9, and again during de-fog)
        fa = smooth(rng(T, 60.1, 60.5)) * (1 - smooth(rng(T, 62.6, 63.0))) + smooth(rng(T, 63.7, 64.0)) * (1 - smooth(rng(T, 65.1, 65.5)))
        for i, o in enumerate(arrows):
            ph = (T * 0.9 + i / len(arrows)) % 1.0
            y = lerp(-gap * 0.85, gap * 0.85, ph)
            spread = abs(y) / max(gap, 1e-3)
            ang = 2 * math.pi * i / len(arrows)
            p = HOLE + Vector((math.cos(ang) * 0.03 * spread, y, math.sin(ang) * 0.02 * spread))
            o.location = p
            dirv = Vector((math.cos(ang) * 0.3 * (1 if y > 0 else -1), 1, math.sin(ang) * 0.2 * (1 if y > 0 else -1))).normalized()
            o.rotation_euler = dirv.to_track_quat('Z', 'X').to_euler()
            o.hide_render = fa < 0.05 or ex < 0.9
            sc = fa * (1 - abs(ph - 0.5) * 1.2); o.scale = (sc, sc, sc)
        # pressure arrows pushing on the outer pane from the gap
        for i, o in enumerate(parrows):
            gx = ((i % 5) - 2) * 0.05; gz = ((i // 5) - 0.5) * 0.16
            o.location = (gx, gap * 0.35 + 0.02 * st, gz)
            o.rotation_euler = Vector((0, 1, 0)).to_track_quat('Z', 'X').to_euler()
            o.hide_render = st < 0.05
            o.scale = (st, st, st)
        # camera: extreme close on the hole through the inner pane -> orbit to a 3/4 exploded view -> settle
        a = ease_io(rng(T, 56.9, 58.6)); b = ease_io(rng(T, 58.6, 60.4)); d = ease_io(rng(T, 62.9, 65.5))
        p0 = HOLE + Vector((0.03, -0.32, 0.03)); p1 = HOLE + Vector((0.02, -0.16, 0.0))
        p2 = Vector((-0.62, -0.6, 0.2)); p3 = Vector((-0.55, -0.55, 0.08))
        pos = p0.lerp(p1, a).lerp(p2, b).lerp(p3, d)
        look = HOLE.lerp(Vector((0.0, 0.0, -0.04)), b)
        place(c, pos, look, roll=math.radians(lerp(0, -4, b)), focus=(look - pos).length)
        c.data.lens = lerp(60, 45, b)
        TRACK['hole'] = HOLE + Vector((0, 0, 0)); TRACK['in'] = Vector((0, -gap, H / 2 + 0.01))
        TRACK['mid'] = Vector((0, 0, H / 2 + 0.01)); TRACK['out'] = Vector((0, gap, H / 2 + 0.01))
    return update
