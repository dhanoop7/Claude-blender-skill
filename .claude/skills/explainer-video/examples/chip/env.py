"""Environments: a 1950s airfield (runway, grass, hangars, tower, tree line) and cumulus cloud cards for open skies."""
import bpy, bmesh, math, random
from mathutils import Vector
from lib import *


def grass_mat():
    m = bpy.data.materials.get('grass')
    if m: return m
    m = bpy.data.materials.new('grass'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.02; nz.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.12, 0.2, 0.04, 1); cr.color_ramp.elements[1].color = (0.3, 0.38, 0.1, 1)
    l.new(nz.outputs['Fac'], cr.inputs[0]); l.new(cr.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 8.0
    l.new(tc.outputs['Object'], n2.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3
    l.new(n2.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def runway_mat():
    """asphalt with white centreline dashes and edge lines along X (runway 45 m wide, centred on y=0)"""
    m = bpy.data.materials.get('runway')
    if m: return m
    m = pbr('runway', 'asphalt_02', scale=1.0, tint=(0.62, 0.6, 0.58), rough_mul=1.0, bump=0.6)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sx.inputs[0])
    def band(sock, lo, hi):
        a = n.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = lo; l.new(sock, a.inputs[0])
        c = n.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.inputs[1].default_value = hi; l.new(sock, c.inputs[0])
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; l.new(a.outputs[0], mm.inputs[0]); l.new(c.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    ay = n.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; l.new(sx.outputs['Y'], ay.inputs[0])
    centre = band(ay.outputs[0], -1, 0.45)
    dash = n.new('ShaderNodeMath'); dash.operation = 'PINGPONG'; dash.inputs[1].default_value = 25; l.new(sx.outputs['X'], dash.inputs[0])
    dg = n.new('ShaderNodeMath'); dg.operation = 'GREATER_THAN'; dg.inputs[1].default_value = 10; l.new(dash.outputs[0], dg.inputs[0])
    cl = n.new('ShaderNodeMath'); cl.operation = 'MULTIPLY'; l.new(centre, cl.inputs[0]); l.new(dg.outputs[0], cl.inputs[1])
    edge = band(ay.outputs[0], 21.0, 22.0)
    paint = n.new('ShaderNodeMath'); paint.operation = 'MAXIMUM'; l.new(cl.outputs[0], paint.inputs[0]); l.new(edge, paint.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(paint.outputs[0], mx.inputs['Factor'])
    l.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (0.8, 0.8, 0.76, 1)
    l.new(mx.outputs[2], b.inputs['Base Color'])
    return m


def airfield(length=3000, seed=4):
    rw = plane('runway', length, 46, (0, 0, 0.0), runway_mat(), uv_m=8.0)
    gr = plane('grass', 8000, 8000, (0, 0, -0.03), grass_mat(), uv_m=8000)
    r = random.Random(seed)
    # taxiway strip + hangars + control tower far on the +Y side
    plane('taxi', length, 22, (0, 120, 0.005), runway_mat(), uv_m=8.0)
    wall = flat('hangar', (0.62, 0.6, 0.56), 0.7); roof = flat('hroof', (0.35, 0.36, 0.38), 0.5, metal=0.4)
    for i in range(4):
        x = -500 + i * 140
        cube(f'hangar{i}', (90, 60, 22), (x, 230, 11), wall)
        cylinder(f'hroof{i}', 31, 90, (x, 230, 21), (0, math.radians(90), 0), roof, 40).scale = (1, 1, 0.35)
    cube('tower', (10, 10, 18), (-120, 190, 9), wall)
    cube('tower_cab', (12, 12, 5), (-120, 190, 20.5), flat('towerglass', (0.08, 0.12, 0.15), 0.1))
    # tree line: dark green lumps on the horizon
    tree = flat('trees', (0.05, 0.1, 0.03), 0.9)
    for i in range(160):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(1600, 2600)
        o = cube(f'tree{i}', (r.uniform(60, 200), r.uniform(30, 80), r.uniform(12, 30)), (math.cos(a) * d, math.sin(a) * d, 4), tree, bevel=6)
        o.rotation_euler[2] = a
    return rw


def cumulus_mat(name, seed=0.0, warm=(1, 0.97, 0.92)):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord')
    # radial falloff (puffy, flat-bottomed) x noise
    sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'], sx.inputs[0])
    cx = n.new('ShaderNodeMath'); cx.operation = 'SUBTRACT'; cx.inputs[1].default_value = 0.5; l.new(sx.outputs['X'], cx.inputs[0])
    cy = n.new('ShaderNodeMath'); cy.operation = 'SUBTRACT'; cy.inputs[1].default_value = 0.35; l.new(sx.outputs['Y'], cy.inputs[0])
    cy2 = n.new('ShaderNodeMath'); cy2.operation = 'MULTIPLY'; cy2.inputs[1].default_value = 1.4; l.new(cy.outputs[0], cy2.inputs[0])
    cmb = n.new('ShaderNodeCombineXYZ'); l.new(cx.outputs[0], cmb.inputs[0]); l.new(cy2.outputs[0], cmb.inputs[1])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(cmb.outputs[0], ln.inputs[0])
    fall = n.new('ShaderNodeMapRange'); fall.inputs[1].default_value = 0.5; fall.inputs[2].default_value = 0.1; l.new(ln.outputs['Value'], fall.inputs[0])
    flatb = n.new('ShaderNodeMapRange'); flatb.inputs[1].default_value = 0.2; flatb.inputs[2].default_value = 0.3; l.new(sx.outputs['Y'], flatb.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.6
    nz.noise_dimensions = '4D'; nz.inputs['W'].default_value = seed
    l.new(tc.outputs['UV'], nz.inputs['Vector'])
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; l.new(fall.outputs[0], mul.inputs[0]); l.new(nz.outputs['Fac'], mul.inputs[1])
    mul2 = n.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; l.new(mul.outputs[0], mul2.inputs[0]); l.new(flatb.outputs[0], mul2.inputs[1])
    a = n.new('ShaderNodeMapRange'); a.inputs[1].default_value = 0.3; a.inputs[2].default_value = 0.42; l.new(mul2.outputs[0], a.inputs[0])
    # shading: brighter toward the top
    sh = n.new('ShaderNodeMapRange'); sh.inputs[1].default_value = 0.2; sh.inputs[2].default_value = 0.9; l.new(sx.outputs['Y'], sh.inputs[0])
    col = n.new('ShaderNodeMix'); col.data_type = 'RGBA'; l.new(sh.outputs[0], col.inputs['Factor'])
    col.inputs[6].default_value = (0.78, 0.82, 0.9, 1); col.inputs[7].default_value = (*warm, 1)
    em = n.new('ShaderNodeEmission'); l.new(col.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader'); l.new(a.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    m['em'] = em.name
    return m


def cumulus(cam_pos, n=14, dist=(2500, 6000), h=(250, 900), size=(700, 1600), seed=5, az=(0, 360), bright=1.0, warm=(1, 0.97, 0.92)):
    """billboard cumulus cards around a viewpoint (face the given position)"""
    r = random.Random(seed); out = []
    for i in range(n):
        a = math.radians(r.uniform(*az)); d = r.uniform(*dist)
        sz = r.uniform(*size)
        p = Vector((cam_pos[0] + math.cos(a) * d, cam_pos[1] + math.sin(a) * d, r.uniform(*h)))
        m = cumulus_mat(f'cu{seed}_{i}', r.uniform(0, 50), warm)
        m.node_tree.nodes[m['em']].inputs['Strength'].default_value = bright * 3.0
        def f(bm, sz=sz):
            vs = [bm.verts.new((x * sz / 2, 0, (y + 0.4) * sz * 0.55)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            fc = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
            for lp, (u, v) in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = (u, v)
        o = mesh_obj(f'cu{seed}_{i}', f, m); o.location = p
        d2 = Vector(cam_pos) - p; o.rotation_euler[2] = math.atan2(d2.y, d2.x) + math.pi / 2
        o.visible_shadow = False
        out.append(o)
    return out
