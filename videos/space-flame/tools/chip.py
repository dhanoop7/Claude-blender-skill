"""Shared look for the chip short: deep black studio, cyan + gold highlights, reflective surfaces, soft bloom."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *

CYAN = (0.1, 0.75, 1.0)
GOLD = (1.0, 0.62, 0.18)
VIOLET = (0.55, 0.2, 1.0)
NODES = {}  # (material name, key) -> node (never store nodes in ID props)


def node(m, key): return NODES[(m.name, key)]


def setup(samples=48, exposure=0.0, glare_th=0.75, glare_str=0.55, look='AgX - Punchy'):
    sc = bpy.context.scene; e = sc.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'
    e.ray_tracing_options.resolution_scale = '1'; e.ray_tracing_options.screen_trace_quality = 0.6
    e.use_fast_gi = True; e.fast_gi_method = 'GLOBAL_ILLUMINATION'
    e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 8
    e.use_volumetric_shadows = False
    sc.view_settings.look = look; sc.view_settings.exposure = exposure
    from uw import glare
    return glare(threshold=glare_th, strength=glare_str, size=0.75)


def void(top=(0.004, 0.012, 0.018), bottom=(0.0, 0.0, 0.0), strength=1.0):
    """near-black world with a faint cool gradient"""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('void'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 0.7
    l.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(mr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*bottom, 1); mx.inputs[7].default_value = (*top, 1)
    bg = n['Background']; l.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    return bg


def area(loc, target, energy=300, size=2.0, color=(1, 1, 1), shape='DISK', sx=None):
    o = bpy.data.objects.new('area', bpy.data.lights.new('area', 'AREA')); link(o)
    o.data.energy = energy; o.data.size = size; o.data.color = color
    if sx: o.data.shape = 'RECTANGLE'; o.data.size_y = sx
    else: o.data.shape = shape
    o.location = Vector(loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(loc, energy=100, color=(1, 1, 1), radius=0.1):
    o = bpy.data.objects.new('pt', bpy.data.lights.new('pt', 'POINT')); link(o)
    o.data.energy = energy; o.data.color = color; o.data.shadow_soft_size = radius; o.location = Vector(loc)
    return o


def spot(loc, target, energy=500, color=(1, 1, 1), angle=40, blend=0.6, radius=0.1):
    o = bpy.data.objects.new('spot', bpy.data.lights.new('spot', 'SPOT')); link(o)
    o.data.energy = energy; o.data.color = color; o.data.spot_size = math.radians(angle); o.data.spot_blend = blend
    o.data.shadow_soft_size = radius
    o.location = Vector(loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes, nt.links, nt.nodes['Principled BSDF']


def glow(name, color, strength=8.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n):
        if x.type != 'OUTPUT_MATERIAL': n.remove(x)
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength
    out = n['Material Output']
    if alpha < 1:
        tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'BLENDED'
    else:
        l.new(e.outputs[0], out.inputs[0])
    NODES[(m.name, 'emit')] = e
    return m


def metal(name, color=(0.62, 0.64, 0.68), rough=0.15, film=0.0, aniso=0.0):
    m, nt, n, l, b = _nodes(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    if film:
        b.inputs['Thin Film Thickness'].default_value = film; b.inputs['Thin Film IOR'].default_value = 1.45
    if aniso: b.inputs['Anisotropic'].default_value = aniso
    NODES[(m.name, 'bsdf')] = b
    return m


def gloss(name, color, rough=0.2, coat=0.0, metal_=0.0):
    m, nt, n, l, b = _nodes(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal_
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    NODES[(m.name, 'bsdf')] = b
    return m


def sand_mat(name='sand', color=(0.86, 0.6, 0.28), sparkle=6.0, scale=900.0, coords='Object'):
    """golden grains: fine bump + random glints that sparkle as the light/camera moves"""
    m, nt, n, l, b = _nodes(name)
    tc = n.new('ShaderNodeTexCoord')
    src = tc.outputs[coords]
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale * 0.08; nz.inputs['Detail'].default_value = 6
    l.new(src, nz.inputs['Vector'])
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale; l.new(src, vo.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (color[0] * 0.55, color[1] * 0.5, color[2] * 0.45, 1)
    ramp.color_ramp.elements[1].color = (min(1, color[0] * 1.15), color[1] * 1.08, color[2], 1)
    l.new(nz.outputs['Fac'], ramp.inputs[0])
    hsv = n.new('ShaderNodeMix'); hsv.data_type = 'RGBA'; hsv.blend_type = 'MULTIPLY'; hsv.inputs['Factor'].default_value = 0.35
    l.new(ramp.outputs[0], hsv.inputs[6]); l.new(vo.outputs['Color'], hsv.inputs[7])
    l.new(hsv.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.002
    l.new(vo.outputs['Distance'], bump.inputs['Height']); l.new(bump.outputs[0], b.inputs['Normal'])
    # glints: a few voronoi cells, picked by their random colour, glow
    sep = n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'], sep.inputs[0])
    gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.985
    l.new(sep.outputs[0], gt.inputs[0])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; l.new(gt.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = sparkle
    l.new(mul.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (1.0, 0.85, 0.55, 1)
    NODES[(m.name, 'bsdf')] = b
    return m


def molten(name='melt', hot=(1.0, 0.75, 0.3), cool=(1.0, 0.25, 0.02), strength=12.0, scale=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n):
        if x.type != 'OUTPUT_MATERIAL': n.remove(x)
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
    nz.inputs['Distortion'].default_value = 0.6
    l.new(mp.outputs[0], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*cool, 1); ramp.color_ramp.elements[1].color = (*hot, 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
    l.new(nz.outputs['Fac'], ramp.inputs[0])
    e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = strength
    l.new(ramp.outputs[0], e.inputs[0])
    l.new(e.outputs[0], n['Material Output'].inputs[0])
    NODES[(m.name, 'emit')] = e; NODES[(m.name, 'map')] = mp
    return m


def black_floor(size=60, rough=0.18, color=(0.006, 0.007, 0.009), loc=(0, 0, 0), name='floor'):
    m = gloss(name + 'm', color, rough)
    return plane(name, size, size, loc=loc, mat=m)


# ---------------------------------------------------------------- geometry helpers
def bm_obj(name, fn, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    if mat: o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o


def sphere(name, r, loc=(0, 0, 0), mat=None, sub=2, smooth=True):
    o = bm_obj(name, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r), mat, smooth)
    o.location = Vector(loc)
    return o


def cyl(name, r, h, loc=(0, 0, 0), mat=None, seg=48, smooth=True, cap=True, rot=(0, 0, 0)):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r, depth=h)
    o = bm_obj(name, f, mat, False)
    if smooth:
        for p in o.data.polygons:
            if abs(p.normal.z) < 0.5: p.use_smooth = True
    o.location = Vector(loc); o.rotation_euler = rot
    return o


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, rot=(0, 0, 0), seg=3):
    o = bm_obj(name, lambda bm: bmesh.ops.create_cube(bm, size=1.0), mat)
    o.data.transform(Matrix.Diagonal((*size, 1.0)))   # bake the size into the mesh (children/matrix_world stay unscaled)
    o.location = Vector(loc); o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'
        md.affect = 'EDGES'
        o.modifiers.new('wn', 'WEIGHTED_NORMAL')
        bpy.context.view_layer.objects.active = o
        o.data.update()
    return o


def lathe(name, prof, mat=None, seg=64):
    """revolve a (r, z) profile around Z"""
    def f(bm):
        rings = []
        for r, z in prof:
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((a[i], a[j], b[j], b[i]))
    o = bm_obj(name, f, mat, True)
    return o


def instances(name, pts, proto_fn, mat, scales=None, rots=None):
    """one mesh holding a copy of proto (bmesh builder) at each point; returns object"""
    def f(bm):
        tmp = bmesh.new(); proto_fn(tmp)
        for i, p in enumerate(pts):
            s = scales[i] if scales else 1.0
            R = rots[i] if rots else Matrix.Identity(3)
            M = Matrix.Translation(Vector(p)) @ (R.to_4x4() if hasattr(R, 'to_4x4') else R) @ Matrix.Scale(s, 4)
            vm = {}
            for v in tmp.verts: vm[v] = bm.verts.new(M @ v.co)
            for fc in tmp.faces: bm.faces.new([vm[v] for v in fc.verts])
        tmp.free()
    return bm_obj(name, f, mat, True)


def hide(o, h=True):
    o.hide_render = h; o.hide_viewport = h


def curl(p, side, amt=0.3, thumb=0.2, spread=0.0):
    """bend every finger joint (radians-ish fraction of 90 deg); call after the arm pose"""
    pb = p['rig'].pose.bones
    for f in range(1, 6):
        for j in range(1, 4):
            b = pb.get(f'finger{f}-{j}.{side}')
            if not b: continue
            b.rotation_mode = 'XYZ'
            a = (thumb if f == 1 else amt) * math.radians(90) * (0.7 if j == 1 else 1.0)
            b.rotation_euler = (a, 0, spread * (f - 3) * 0.1 if j == 1 else 0)
    bpy.context.view_layer.update()


def only_arm(p, side='R', parts=('lowerarm', 'wrist', 'finger', 'metacarpal', 'upperarm02'), thr=0.25):
    """mask the body down to one forearm + hand; hide clothes/hair/eyes"""
    body = p['body']
    keep = body.vertex_groups.new(name='keep_arm')
    idx = [g.index for g in body.vertex_groups if g.name.endswith('.' + side) and g.name.startswith(parts)]
    sel = []
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx)
        if w > thr: sel.append(v.index)
    keep.add(sel, 1.0, 'REPLACE')
    md = body.modifiers.new('mask', 'MASK'); md.vertex_group = 'keep_arm'
    for k in ('eyes', 'brows', 'lashes', 'teeth', 'hair', 'suit', 'shoes'):
        o = p.get(k)
        if o: hide(o)
    for o in p.get('parts', []): hide(o)
    return len(sel)
