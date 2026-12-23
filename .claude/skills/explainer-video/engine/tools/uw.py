"""Underwater toolkit for the Harrison Okene short: murky water volume, light shafts, caustic sea floor, marine snow,
bubbles, sand clouds, the upside-down tugboat, people (survivor + diver), and wordless HUD graphics."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *

NAVY = (0.004, 0.018, 0.035)


# ---------------- render setup ----------------
def uw_render(vol_end=60.0, tile='4', samples=64):
    sc = bpy.context.scene; e = sc.eevee
    e.volumetric_tile_size = tile; e.volumetric_samples = samples
    e.volumetric_start = 0.1; e.volumetric_end = vol_end
    e.use_volumetric_shadows = True; e.volumetric_shadow_samples = 16
    e.volumetric_light_clamp = 0.0
    sc.view_settings.look = 'AgX - Medium High Contrast'
    return sc


def glare(threshold=0.6, strength=0.5, size=0.6, kind='FOG_GLOW'):
    sc = bpy.context.scene; sc.use_nodes = True
    nt = sc.node_tree; n = nt.nodes; l = nt.links
    rl = n.get('Render Layers') or n.new('CompositorNodeRLayers')
    comp = n.get('Composite') or n.new('CompositorNodeComposite')
    g = n.new('CompositorNodeGlare'); g.glare_type = kind
    g.inputs['Threshold'].default_value = threshold; g.inputs['Strength'].default_value = strength
    try: g.inputs['Size'].default_value = size
    except Exception: pass
    # fade-to-black control
    br = n.new('CompositorNodeMixRGB'); br.blend_type = 'MULTIPLY'; br.inputs[2].default_value = (1, 1, 1, 1)
    l.new(rl.outputs['Image'], g.inputs['Image']); l.new(g.outputs['Image'], br.inputs[1]); l.new(br.outputs[0], comp.inputs['Image'])
    def set_fade(v):
        br.inputs[2].default_value = (v, v, v, 1)
    return set_fade


def dark_world(color=NAVY, strength=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('deep'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
    return bg


def water_volume(size=(80, 80, 40), loc=(0, 0, 10), density=0.05, color=(0.25, 0.75, 0.9), absorb=(0.02, 0.25, 0.45), anis=0.55, name='seawater'):
    """box of murky sea water: scatter + absorption. Returns (object, principled volume node)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; n.remove(n['Principled BSDF'])
    pv = n.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (*color, 1); pv.inputs['Density'].default_value = density
    pv.inputs['Absorption Color'].default_value = (*absorb, 1); pv.inputs['Anisotropy'].default_value = anis
    l.new(pv.outputs[0], n['Material Output'].inputs['Volume'])
    o = cube(name, size, loc, m); o.visible_shadow = False
    return o, pv


def spot(name, loc, target, energy=2000, size_deg=20, blend=0.6, color=(0.55, 0.85, 1.0), radius=0.3, vol=1.0):
    L = bpy.data.lights.new(name, 'SPOT'); L.energy = energy; L.spot_size = math.radians(size_deg); L.spot_blend = blend
    L.color = color; L.shadow_soft_size = radius; L.volume_factor = vol
    o = link(bpy.data.objects.new(name, L)); aim(o, loc, target)
    return o


def aim(o, loc, target):
    o.location = Vector(loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, target, energy=50, size=2.0, color=(0.5, 0.8, 1.0), vol=0.0):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size; L.color = color; L.volume_factor = vol
    o = link(bpy.data.objects.new(name, L)); aim(o, loc, target)
    return o


def point(name, loc, energy=50, color=(0.5, 0.8, 1.0), radius=0.1, vol=0.0):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = color; L.shadow_soft_size = radius; L.volume_factor = vol
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    return o


# ---------------- sea floor with caustics ----------------
def seafloor(size=120, loc=(0, 0, 0), caustic=1.0, tint=(0.45, 0.6, 0.68), seed=3):
    """displaced sand floor; a moving voronoi caustic pattern brightens it. Returns (obj, set_time(t), set_caustic(k))."""
    m = pbr('seabed', 'sand_wet', scale=size * 0.35, tint=tint, bump=1.2, rough_mul=1.0)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi'); vor.voronoi_dimensions = '4D'; vor.feature = 'SMOOTH_F1'
    vor.inputs['Scale'].default_value = 0.35; vor.inputs['Smoothness'].default_value = 0.6
    l.new(tc.outputs['Object'], vor.inputs['Vector'])
    vor2 = n.new('ShaderNodeTexVoronoi'); vor2.voronoi_dimensions = '4D'; vor2.feature = 'SMOOTH_F1'
    vor2.inputs['Scale'].default_value = 0.5; vor2.inputs['Smoothness'].default_value = 0.6
    l.new(tc.outputs['Object'], vor2.inputs['Vector'])
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    l.new(vor.outputs['Distance'], mul.inputs[0]); l.new(vor2.outputs['Distance'], mul.inputs[1])
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0; l.new(mul.outputs[0], pw.inputs[0])
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = caustic * 6.0; l.new(pw.outputs[0], k.inputs[0])
    b.inputs['Emission Color'].default_value = (0.35, 0.8, 1.0, 1); l.new(k.outputs[0], b.inputs['Emission Strength'])
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=120, y_segments=120, size=size / 2, calc_uvs=True)
        r = random.Random(seed)
        ph = [r.uniform(0, 6) for _ in range(6)]
        for v in bm.verts:
            x, y = v.co.x, v.co.y
            v.co.z = (math.sin(x * 0.21 + ph[0]) * math.sin(y * 0.17 + ph[1]) * 0.35 + math.sin(x * 0.07 + y * 0.05 + ph[2]) * 0.6
)
    o = mesh_obj('seafloor', f, m); o.location = loc
    for p in o.data.polygons: p.use_smooth = True
    def set_time(t):
        vor.inputs['W'].default_value = t * 0.35; vor2.inputs['W'].default_value = 3.0 - t * 0.27
    def set_caustic(v):
        k.inputs[1].default_value = v * 6.0
    return o, set_time, set_caustic


def floor_z(x, y, seed=3):
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(6)]
    return (math.sin(x * 0.21 + ph[0]) * math.sin(y * 0.17 + ph[1]) * 0.35 + math.sin(x * 0.07 + y * 0.05 + ph[2]) * 0.6)


def rocks(n=14, area_=(40, 40), center=(0, 0), seed=5, avoid=None):
    m = pbr('seabed_rock', 'rock', scale=0.4, tint=(0.38, 0.48, 0.5), bump=1.5)
    r = random.Random(seed); out = []
    for i in range(n):
        x = center[0] + r.uniform(-area_[0] / 2, area_[0] / 2); y = center[1] + r.uniform(-area_[1] / 2, area_[1] / 2)
        if avoid and abs(x - avoid[0]) < avoid[2] and abs(y - avoid[1]) < avoid[3]: continue
        s = r.uniform(0.3, 1.6)
        def f(bm, s=s, rr=random.Random(i * 7 + seed)):
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
            for v in bm.verts:
                v.co *= 1 + 0.25 * math.sin(v.co.x * 3 + rr.uniform(0, 6)) * math.sin(v.co.y * 2.5 + rr.uniform(0, 6))
                v.co.z *= 0.55
        o = mesh_obj(f'rock{i}', f, m); o.scale = (s, s * r.uniform(0.7, 1.3), s); o.location = (x, y, floor_z(x, y) - 0.15 * s)
        o.rotation_euler = (0, 0, r.uniform(0, 6)); uv_box(o); out.append(o)
    return out


# ---------------- particles: marine snow, bubbles, sand cloud ----------------
def _point_cloud(name, n, radius_rng, mat, seed=0):
    """vertices instanced with small icospheres via geometry nodes; returns obj (move verts to animate)."""
    me = bpy.data.meshes.new(name); me.vertices.add(n)
    o = link(bpy.data.objects.new(name, me))
    r = random.Random(seed)
    rad = me.attributes.new('rad', 'FLOAT', 'POINT')
    for i in range(n): rad.data[i].value = r.uniform(*radius_rng)
    gn = bpy.data.node_groups.new(name + '_gn', 'GeometryNodeTree')
    gn.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    gn.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = gn.nodes; L = gn.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    m2p = N.new('GeometryNodeMeshToPoints')
    ico = N.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 2
    iop = N.new('GeometryNodeInstanceOnPoints')
    at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT'; at.inputs['Name'].default_value = 'rad'
    sm = N.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = mat
    rz = N.new('GeometryNodeRealizeInstances')
    L.new(gi.outputs[0], m2p.inputs['Mesh']); L.new(m2p.outputs[0], iop.inputs['Points'])
    L.new(ico.outputs['Mesh'], iop.inputs['Instance']); L.new(at.outputs['Attribute'], iop.inputs['Scale'])
    L.new(iop.outputs[0], rz.inputs[0]); L.new(rz.outputs[0], sm.inputs['Geometry']); L.new(sm.outputs[0], go.inputs[0])
    mod = o.modifiers.new('gn', 'NODES'); mod.node_group = gn
    o.visible_shadow = False
    return o


def snow(n=2500, box=((-6, 6), (-6, 6), (-1, 6)), seed=11, glow=0.6, size=(0.004, 0.014)):
    """marine snow drifting slowly down + sideways; positions are a pure function of t (wrapped in the box)."""
    m = flat('msnow', (0.7, 0.85, 0.9), rough=0.9, emit=glow)
    o = _point_cloud('snow', n, size, m, seed)
    r = random.Random(seed)
    base = [(r.random(), r.random(), r.random(), r.uniform(0.5, 1.5), r.uniform(0, 6.28)) for _ in range(n)]
    (x0, x1), (y0, y1), (z0, z1) = box
    def set_snow(t, drift=(0.02, 0.0, -0.035)):
        co = []
        for (u, v, w, sp, ph) in base:
            x = x0 + ((u * (x1 - x0) + drift[0] * t * sp + 0.05 * math.sin(t * 0.7 * sp + ph)) % (x1 - x0))
            y = y0 + ((v * (y1 - y0) + drift[1] * t * sp + 0.05 * math.cos(t * 0.6 * sp + ph)) % (y1 - y0))
            z = z0 + ((w * (z1 - z0) + drift[2] * t * sp) % (z1 - z0))
            co += (x, y, z)
        o.data.vertices.foreach_set('co', co); o.data.update()
    set_snow(0)
    return o, set_snow


def bubble_mat():
    m = bpy.data.materials.get('bubble')
    if m: return m
    m = bpy.data.materials.new('bubble'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.8, 0.95, 1.0, 1); b.inputs['Roughness'].default_value = 0.02
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 0.75
    b.inputs['Emission Color'].default_value = (0.6, 0.9, 1.0, 1); b.inputs['Emission Strength'].default_value = 0.4
    m.surface_render_method = 'BLENDED'
    return m


def bubbles(n=400, seed=21, size=(0.01, 0.06)):
    """bubbles rising from emitters. set(t, emitters=[(pos, spread)], rise, life)"""
    o = _point_cloud('bubbles', n, size, bubble_mat(), seed)
    r = random.Random(seed)
    base = [(r.random(), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.6, 1.4), r.uniform(0, 6.28), r.randrange(1 << 16)) for _ in range(n)]
    def set_b(t, emitters, rise=1.2, life=3.0, rate=1.0, follow=None):
        co = []
        for i, (u, a, bb, sp, ph, k) in enumerate(base):
            e, spread = emitters[k % len(emitters)]
            age = (t * rate + u * life) % life
            born = t - age
            if born < 0 and rate < 2: age = -1
            p = Vector(e(born)) if callable(e) else Vector(e)
            if age < 0:
                co += (0, 0, -999); continue
            z = rise * sp * age + 0.15 * age * age
            co += (p.x + a * spread + 0.08 * math.sin(age * 5 * sp + ph) * age, p.y + bb * spread + 0.08 * math.cos(age * 4 * sp + ph) * age, p.z + z)
        o.data.vertices.foreach_set('co', co); o.data.update()
    return o, set_b


def silt_mat(alpha=0.35):
    m = bpy.data.materials.new('silt'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; n.remove(n['Principled BSDF'])
    pv = n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (0.8, 0.85, 0.82, 1)
    pv.inputs['Density'].default_value = 1.2
    pv.inputs['Emission Color'].default_value = (0.35, 0.6, 0.75, 1); pv.inputs['Emission Strength'].default_value = 0.08
    l.new(pv.outputs[0], n['Material Output'].inputs['Volume'])
    m['pv'] = pv.name
    return m, pv


def sand_cloud(n=60, seed=31):
    """billowing silt puffs (volume spheres). set(t_since_impact, center, scale)"""
    m, pv = silt_mat()
    r = random.Random(seed)
    puffs = []
    for i in range(n):
        o = mesh_obj(f'puff{i}', lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0), m)
        o.visible_shadow = False
        a = r.uniform(0, 6.28); puffs.append((o, a, r.uniform(0.4, 1.0), r.uniform(0.5, 1.5), r.uniform(-1, 1)))
    def set_c(t, center, span=(14, 4), vis=1.0):
        c = Vector(center)
        for o, a, sp, sz, side in puffs:
            if t < 0 or vis <= 0:
                o.scale = (0.001,) * 3; o.location = c; continue
            k = 1 - math.exp(-t * 1.6 * sp)
            d = Vector((math.cos(a) * span[0] / 2, math.sin(a) * span[1] / 2, 0))
            o.location = c + d * (0.6 + 0.9 * k) + Vector((0, 0, 0.3 + 1.6 * k * sz))
            s = (0.8 + 2.6 * k) * sz; o.scale = (s * 1.4, s * 1.4, s)
        pv.inputs['Density'].default_value = 2.0 * vis * math.exp(-max(t, 0) * 0.2)
    return set_c


# ---------------- materials for the tug ----------------
def steel_paint(name, base, rust=0.35, rough=0.55, grime=0.4, scale=1.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 12; nz.inputs['Roughness'].default_value = 0.65
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.68 - rust * 0.2; cr.color_ramp.elements[1].position = 0.74 - rust * 0.15
    l.new(nz.outputs['Fac'], cr.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*base, 1); mx.inputs[7].default_value = (0.16, 0.06, 0.025, 1)
    l.new(cr.outputs[0], mx.inputs['Factor'])
    # grime streaks
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 6; nz2.inputs['Detail'].default_value = 6
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 0.12); l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], nz2.inputs['Vector'])
    g = n.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'
    gm = n.new('ShaderNodeMapRange'); gm.inputs['To Min'].default_value = 1.0; gm.inputs['To Max'].default_value = 1 - grime
    l.new(nz2.outputs['Fac'], gm.inputs['Value'])
    l.new(gm.outputs[0], g.inputs['Factor']); l.new(mx.outputs[2], g.inputs[6]); g.inputs[7].default_value = (0.25, 0.28, 0.25, 1)
    l.new(g.outputs[2], b.inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rough; rr.inputs['To Max'].default_value = 0.95
    l.new(cr.outputs[0], rr.inputs['Value']); l.new(rr.outputs[0], b.inputs['Roughness'])
    b.inputs['Metallic'].default_value = 0.3
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; l.new(nz.outputs['Fac'], bm.inputs['Height']); l.new(bm.outputs[0], b.inputs['Normal'])
    return m


def hull_mat():
    """painted hull: red antifouling below the waterline, a white boot-top stripe, dark navy topsides (by object Z)."""
    m = steel_paint('hullpaint', (0.5, 0.06, 0.03), rust=0.3)
    n = m.node_tree.nodes; l = m.node_tree.links
    mx = [nd for nd in n if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MIX'][0]
    tc = [nd for nd in n if nd.type == 'TEX_COORD'][0]
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
    cr = n.new('ShaderNodeValToRGB'); r = cr.color_ramp; r.interpolation = 'CONSTANT'
    r.elements[0].position = 0.0; r.elements[0].color = (0.42, 0.05, 0.03, 1)
    r.elements[1].position = 0.5; r.elements[1].color = (0.75, 0.75, 0.72, 1)
    e = r.elements.new(0.56); e.color = (0.02, 0.035, 0.06, 1)
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 4.0
    l.new(sep.outputs['Z'], mr.inputs['Value']); l.new(mr.outputs[0], cr.inputs[0])
    l.new(cr.outputs[0], mx.inputs[6])
    return m


# ---------------- the tugboat ----------------
def tug(L=30.0, B=9.0, D=4.2):
    """an offshore tug: lofted steel hull, bulwark, tyre fenders, two-deck white superstructure with dark windows, mast,
    twin exhaust stacks, stern winch and bollards. Origin at keel amidships; deck at z~D. Returns the root empty."""
    root = link(bpy.data.objects.new('tug', None))
    hm = hull_mat(); white = steel_paint('superwhite', (0.78, 0.78, 0.74), rust=0.2, rough=0.45)
    dark = steel_paint('darksteel', (0.05, 0.06, 0.07), rust=0.25)
    deckm = steel_paint('deckpaint', (0.18, 0.22, 0.2), rust=0.4, rough=0.7)
    glass = flat('wglass', (0.01, 0.015, 0.02), rough=0.08, metal=0.5)
    secs = 40; ring_n = 14

    def half_w(u):
        if u > 0.55: return B / 2 * (1 - ((u - 0.55) / 0.45) ** 2.2) ** 0.55
        return B / 2 * (1 - ((0.55 - u) / 0.55) ** 3.5) ** 0.4 * 0.98 + 0.02

    def deck_z(u): return D + 1.4 * max(0, u - 0.55) ** 2 / 0.2 + 0.3 * max(0, 0.15 - u) / 0.15

    def keel_z(u): return 0.0 + 1.6 * max(0, u - 0.8) ** 1.5 / 0.09 + 1.2 * max(0, 0.18 - u) ** 1.3 / 0.12

    def f(bm):
        rows = []
        for i in range(secs + 1):
            u = i / secs; x = -L / 2 + u * L; w = max(half_w(u), 0.05); zd = deck_z(u); zk = min(keel_z(u), zd - 0.4)
            ring = []
            for k in range(ring_n + 1):
                a = math.pi * k / ring_n  # 0: port deck edge, pi: starboard deck edge
                s = math.sin(a); c = math.cos(a)
                y = math.copysign(abs(c) ** 0.35, c) * w
                z = zd - (zd - zk) * s ** 0.45
                ring.append(bm.verts.new((x, y, z)))
            rows.append(ring)
        for a_, b_ in zip(rows, rows[1:]):
            for k in range(ring_n): bm.faces.new((a_[k], b_[k], b_[k + 1], a_[k + 1]))
        # transom (stern) cap
        bm.faces.new(list(reversed(rows[0])))
        # deck
        for a_, b_ in zip(rows, rows[1:]):
            bm.faces.new((a_[0], a_[ring_n], b_[ring_n], b_[0]))
    hull = mesh_obj('hull', f, hm); hull.parent = root
    hull.data.materials.append(deckm)
    for p in hull.data.polygons:
        p.use_smooth = True
        if abs(p.normal.z) > 0.9 and p.center.z > D - 0.2 and p.normal.z > 0: p.material_index = 1
    bpy.context.view_layer.objects.active = hull
    hull.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); hull.select_set(False)
    uv_box(hull)
    # bulwark: a strip following the deck edge, 1 m tall
    def bw(bm):
        top, bot = [], []
        pts = []
        for i in range(secs + 1):
            u = i / secs; pts.append((-L / 2 + u * L, max(half_w(u), 0.05) - 0.05, deck_z(u)))
        loop = pts + [(x, -y, z) for (x, y, z) in reversed(pts)]
        for (x, y, z) in loop:
            bot.append(bm.verts.new((x, y, z - 0.05))); top.append(bm.verts.new((x, y, z + 1.0)))
        for i in range(len(loop) - 1): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    bul = mesh_obj('bulwark', bw, hm); bul.parent = root
    sol = bul.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.12
    # rub rail
    for side in (-1, 1):
        pts = [(-L / 2 + 1 + u * (L - 3), side * (max(half_w((u * (L - 3) + 1) / L), 0.05) + 0.05), deck_z((u * (L - 3) + 1) / L) - 0.25) for u in [i / 30 for i in range(31)]]
        rr = rope(f'rail{side}', pts, r=0.12, mat=dark); rr.parent = root
    # tyre fenders hanging over the side
    tyre = flat('tyre', (0.015, 0.015, 0.015), rough=0.8)
    for side in (-1, 1):
        for i in range(7):
            u = 0.18 + i * 0.1; x = -L / 2 + u * L; y = side * (half_w(u) + 0.3); z = deck_z(u) - 0.9
            t = mesh_obj(f'tyre{side}{i}', lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=0.5, radius2=0.5, depth=0.35), tyre)
            t.modifiers.new('s', 'SOLIDIFY').thickness = 0.25
            t.location = (x, y, z); t.rotation_euler = (math.pi / 2, 0, 0); t.parent = root
    # superstructure: main deckhouse + bridge with wrap-around windows
    def house(name, sx, sy, sz, loc, win_h=0.0, win_z=0.0):
        o = cube(name, (sx, sy, sz), loc, white, bevel=0.05); o.parent = root
        if win_h:
            for k, (dx, dy, w_, rot) in enumerate(((sx / 2 + 0.02, 0, sy * 0.85, 0), (-sx / 2 - 0.02, 0, sy * 0.85, 0), (0, sy / 2 + 0.02, sx * 0.85, 1), (0, -sy / 2 - 0.02, sx * 0.85, 1))):
                g = cube(f'{name}win{k}', (0.04 if rot == 0 else w_, w_ if rot == 0 else 0.04, win_h), (loc[0] + dx, loc[1] + dy, loc[2] + win_z), glass)
                g.parent = root
        return o
    zd = D + 0.0
    house('deckhouse', 11.0, 7.0, 2.6, (2.0, 0, zd + 1.3), win_h=0.7, win_z=0.3)
    house('bridge', 6.2, 7.6, 2.4, (4.2, 0, zd + 2.6 + 1.2), win_h=1.0, win_z=0.2)
    cube('bridgeroof', (6.8, 8.2, 0.15), (4.2, 0, zd + 5.05), white).parent = root
    # mast + radar
    m1 = cylinder('mast', 0.12, 4.5, (3.6, 0, zd + 7.2), mat=white); m1.parent = root
    cube('yard', (0.15, 3.2, 0.12), (3.6, 0, zd + 8.4), white).parent = root
    cube('radar', (0.3, 2.4, 0.15), (3.6, 0, zd + 6.0), dark).parent = root
    # exhaust stacks
    for side in (-1, 1):
        s = cube(f'stack{side}', (1.0, 0.7, 3.2), (-1.4, side * 2.3, zd + 3.2), white, bevel=0.06); s.parent = root
        c = cube(f'stacktop{side}', (1.05, 0.75, 0.5), (-1.4, side * 2.3, zd + 4.85), dark, bevel=0.03); c.parent = root
    # stern: towing winch drum, H-bitt and bollards
    w_ = cylinder('winch', 0.8, 3.6, (-7.0, 0, zd + 1.0), rot=(math.pi / 2, 0, 0), mat=dark); w_.parent = root
    for side in (-1, 1):
        cube(f'winchcheek{side}', (2.0, 0.15, 2.2), (-7.0, side * 1.9, zd + 1.1), white).parent = root
        for x in (-11.5, -9.5):
            b = cylinder(f'bollard{side}{x}', 0.22, 0.7, (x, side * 2.8, zd + 0.35), mat=dark); b.parent = root
    cube('hbitt', (0.4, 3.0, 1.4), (-12.3, 0, zd + 0.7), dark).parent = root
    cube('hbittbar', (0.45, 3.6, 0.3), (-12.3, 0, zd + 1.45), dark).parent = root
    # bow: towing staple
    cube('bowstaple', (0.4, 2.0, 0.9), (L / 2 - 2.0, 0, deck_z(0.93) + 0.5), dark).parent = root
    # propeller nozzles (kort nozzles) and rudders under the stern
    for side in (-1, 1):
        nz = mesh_obj(f'nozzle{side}', lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=28, radius1=1.15, radius2=1.0, depth=1.3), hm)
        nz.modifiers.new('s', 'SOLIDIFY').thickness = 0.15
        nz.location = (-L / 2 + 3.2, side * 2.2, 1.6); nz.rotation_euler = (0, math.pi / 2, 0); nz.parent = root
        for k in range(4):
            bl = cube(f'blade{side}{k}', (0.1, 0.45, 0.9), (-L / 2 + 3.2, side * 2.2, 1.6), steel_paint('bronze', (0.55, 0.35, 0.12), rust=0.15), rot=(math.pi / 2 * k + 0.4, 0.3, 0))
            bl.parent = root
        rd = cube(f'rudder{side}', (1.4, 0.12, 1.8), (-L / 2 + 1.6, side * 2.2, 1.7), hm); rd.parent = root
    # skeg / keel bar
    cube('skeg', (L * 0.55, 0.3, 0.5), (-1.0, 0, 0.1), hm).parent = root
    # portholes on the hull side (glass discs) — the 'glint' of trapped air sits behind one
    ports = []
    for side in (-1, 1):
        for i in range(5):
            u = 0.42 + i * 0.07; x = -L / 2 + u * L
            p = mesh_obj(f'port{side}{i}', lambda bm: bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=0.22), glass)
            p.location = (x, side * (half_w(u) + 0.02), deck_z(u) - 1.3); p.rotation_euler = (math.pi / 2, 0, 0); p.parent = root
            ports.append(p)
    root['half_w'] = 0
    return root, ports, half_w, deck_z


# ---------------- people ----------------
def person(seed=1, tone=(0.2, 0.11, 0.065), shorts=(0.05, 0.06, 0.09), hair=True, male=True):
    w = worker(seed=seed, tone=tone, kilt=True, hair=hair)
    k = w['parts'][0]; k.data.materials.clear(); k.data.materials.append(flat(f'shorts{seed}', shorts, rough=0.8))
    return w


def diver(seed=9):
    """a commercial diver: black neoprene over the whole body, yellow tank, mask with glass, fins, headlamp."""
    w = worker(seed=seed, kilt=False, hair=False)
    neo = bpy.data.materials.new('neoprene'); neo.use_nodes = True
    b = neo.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.012, 0.012, 0.014, 1)
    b.inputs['Roughness'].default_value = 0.5; b.inputs['Sheen Weight'].default_value = 0.0
    body = w['body']; body.data.materials.clear(); body.data.materials.append(neo)
    rig = w['rig']
    def attach(o, bone, loc=(0, 0, 0), rot=(0, 0, 0)):
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
        o.location = loc; o.rotation_euler = rot
        return o
    yel = steel_paint('tankyellow', (0.85, 0.55, 0.02), rust=0.05, rough=0.35)
    tank = cylinder('tank', 0.1, 0.62, mat=yel); attach(tank, 'spine03', (0, 0.0, 0.2), (0, 0, 0))
    tank.location = (0, 0.12, 0.18)
    w['tank'] = tank
    mask = cube('mask', (0.17, 0.08, 0.09), (0, 0, 0), flat('maskglass', (0.02, 0.03, 0.035), rough=0.05, metal=0.6), bevel=0.02)
    attach(mask, 'head', (0, 0.1, -0.1))
    helmet = mesh_obj('hood', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.125), neo)
    attach(helmet, 'head', (0, 0.1, 0.0))
    lamp = cylinder('lamp', 0.03, 0.09, mat=flat('lampbody', (0.3, 0.3, 0.3), metal=0.8, rough=0.3)); attach(lamp, 'head', (0.07, 0.16, -0.06), (math.pi / 2, 0, 0))
    lens = mesh_obj('lamplens', lambda bm: bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=0.028), flat('lampglow', (0.85, 0.95, 1.0), emit=60))
    attach(lens, 'head', (0.07, 0.16, -0.11), (0, 0, 0))
    w['mask'] = mask; w['lamp'] = lens
    return w


def curl(w, side='R', amount=1.0, thumb=1.0, spread=0.0):
    """close the fingers of one hand (0 open .. 1 fist)"""
    pb = w['rig'].pose.bones
    for f in range(1, 6):
        for j in range(1, 4):
            nm = f'finger{f}-{j}.{side}'
            if nm not in pb: continue
            bn = pb[nm]; bn.rotation_mode = 'XYZ'
            a = (thumb if f == 1 else amount) * (0.55 if f == 1 else [1.1, 1.3, 0.9][j - 1])
            bn.rotation_euler = (a, 0, (f - 3) * spread * 0.1 if j == 1 else 0)


# ---------------- wordless HUD ----------------
def _hud_mat(name, color, strength=3.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; n.remove(n['Principled BSDF'])
    em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
    l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    m['mx'] = mx.name
    return m


def hud_group(cam, name, x, y, depth=0.5):
    g = bpy.data.objects.new(name, None); link(g); g.parent = cam
    fov = 2 * math.atan(cam.data.sensor_width / 2 / cam.data.lens)
    sh = 2 * depth * math.tan(fov / 2)
    g.location = (x * sh, y * sh, -depth)
    return g, sh


def _quad(name, mat, parent, sx, sy, loc=(0, 0, 0), rot=0.0, origin_bottom=False):
    o = mesh_obj(name, lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5), mat)
    if origin_bottom:
        for v in o.data.vertices: v.co.y += 0.5
    o.parent = parent; o.scale = (sx, sy, 1); o.location = loc; o.rotation_euler = (0, 0, rot); o.visible_shadow = False
    return o


def depth_gauge(cam, x=0.2, y=0.0, h=0.5, w=0.035, color=(0.3, 0.9, 1.0)):
    """vertical depth gauge: a track with 7 tick marks and a glowing marker that slides down. set(level 0..1, vis)"""
    g, sh = hud_group(cam, 'gauge', x, y)
    trk = _hud_mat('gtrack', (0.02, 0.06, 0.09), 1.0, alpha=0.5); tk = _hud_mat('gtick', color, 2.5); mk = _hud_mat('gmark', color, 8.0)
    fill = _hud_mat('gfill', color, 2.0, alpha=0.6)
    _quad('gtrack', trk, g, w * sh, h * sh)
    for i in range(7):
        _quad(f'gt{i}', tk, g, w * sh * (1.8 if i % 3 == 0 else 1.1), sh * 0.003, (-w * sh * 1.2, h * sh * (0.5 - i / 6), 0.001))
    fl = _quad('gfill', fill, g, w * sh * 0.5, 1, (0, h * sh / 2, 0.001)); fl.rotation_euler = (0, 0, math.pi)
    for v in fl.data.vertices: v.co.y += 0.5
    marker = mesh_obj('gmarker', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=0.5, radius2=0, depth=0.01), mk)
    marker.parent = g; marker.scale = (w * sh * 1.1, w * sh * 1.1, 1); marker.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    marker.visible_shadow = False
    def set_g(level, vis=1.0):
        marker.location = (w * sh * 1.2, h * sh * (0.5 - level), 0.002)
        marker.rotation_euler = (0, 0, math.pi / 2)
        fl.scale = (w * sh * 0.5, max(0.0005, h * sh * level), 1)
        g.scale = (vis, vis, vis)
    return set_g


def clock_dial(cam, x=0.2, y=0.36, size=0.13):
    g, sh = hud_group(cam, 'dial', x, y); r = size * sh / 2
    face = _hud_mat('dialface', (0.01, 0.03, 0.05), 1.0, alpha=0.55); rim = _hud_mat('dialrim', (0.6, 0.9, 1.0), 4.0)
    disc = mesh_obj('dial_disc', lambda bm: bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=r), face); disc.parent = g
    ring = mesh_obj('dial_ring', lambda bm: bmesh.ops.create_circle(bm, cap_ends=False, segments=64, radius=r), rim); ring.parent = g
    ring.modifiers.new('w', 'WIREFRAME').thickness = r * 0.07
    for k in range(12):
        a = 2 * math.pi * k / 12; L = 0.16 if k % 3 == 0 else 0.09
        _quad(f'tick{k}', rim, g, r * 0.05, r * L, (math.sin(a) * r * 0.82, math.cos(a) * r * 0.82, 0.001), -a)
    hand = _quad('hand', _hud_mat('dialhand', (1.0, 0.75, 0.35), 6.0), g, r * 0.06, r * 0.78, (0, 0, 0.002), origin_bottom=True)
    # sweep wedge showing elapsed time (filled arc)
    wedge = mesh_obj('wedge', lambda bm: None, _hud_mat('wedge', (0.3, 0.85, 1.0), 0.8, alpha=0.18)); wedge.parent = g; wedge.location.z = 0.0015
    pips = [_quad(f'pip{i}', _hud_mat(f'pip{i}', (1.0, 0.75, 0.35), 5.0), g, r * 0.16, r * 0.16, ((i - 1) * r * 0.45, -r * 1.35, 0)) for i in range(3)]
    for c in g.children: c.visible_shadow = False
    def set_dial(angle, vis, days=0, frac=None):
        hand.rotation_euler = (0, 0, -angle); g.scale = (vis, vis, vis)
        frac = (angle / (2 * math.pi)) % 1.0 if frac is None else frac
        me = wedge.data; bm = bmesh.new()
        if frac > 0.002:
            c0 = bm.verts.new((0, 0, 0)); seg = max(2, int(48 * frac))
            vs = [bm.verts.new((math.sin(2 * math.pi * frac * i / seg) * r * 0.95, math.cos(2 * math.pi * frac * i / seg) * r * 0.95, 0)) for i in range(seg + 1)]
            for a_, b_ in zip(vs, vs[1:]): bm.faces.new((c0, b_, a_))
        bm.to_mesh(me); bm.free()
        for i, p in enumerate(pips): s = r * 0.16 * (1.0 if i < days else 0.45); p.scale = (s, s, 1)
    return set_dial


def ring_ripples(n=4, mat=None):
    """expanding rings on the water surface around a point. set(t_breath_phase list, center)"""
    m = mat or flat('ripple', (0.6, 0.85, 1.0), rough=0.1, emit=0.6, alpha=0.6)
    rings = []
    for i in range(n):
        o = mesh_obj(f'ripple{i}', lambda bm: bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=1.0), m)
        o.modifiers.new('w', 'WIREFRAME').thickness = 0.015; o.visible_shadow = False; rings.append(o)
    def set_r(center, ages, strength=1.0):
        for o, a in zip(rings, ages + [None] * (n - len(ages))):
            if a is None or a < 0 or a > 2.0:
                o.scale = (0.001,) * 3; o.location = center; continue
            s = 0.08 + 0.45 * a; o.scale = (s, s, 1); o.location = center
            o.modifiers['w'].thickness = 0.015 * (1 - a / 2.0) * strength + 0.001
    return set_r


def swim(w, pos, d, t, kick=1.0, head_up=0.25, hands=None, pitch=0.0):
    """pose a diver swimming horizontally along direction d (xy), face down, flutter-kicking. hands: world points or None."""
    d = Vector((d[0], d[1], 0)).normalized()
    yaw = math.atan2(d.x, -d.y)
    rig = w['rig']; rig.location = Vector(pos); rig.rotation_euler = (math.pi / 2 - pitch, 0, yaw)
    pb = rig.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    if 'neck01' in pb: pb['neck01'].rotation_euler = (-head_up, 0, 0)
    for nm in ('spine02', 'spine03'):
        if nm in pb: pb[nm].rotation_euler = (0.05 * math.sin(t * 3.0), 0, 0)
    bpy.context.view_layer.update()
    M = rig.matrix_world
    for s, sg, ph in (('L', 1, 0.0), ('R', -1, math.pi)):
        k = math.sin(t * 5.0 + ph) * 0.18 * kick
        w['ik']['foot' + s].location = M @ Vector((sg * 0.13, k, 0.12))
        w['ik']['foot' + s + '_pole'].location = M @ Vector((sg * 0.15, -0.8, 0.5))
        w['ik']['hand' + s].location = Vector(hands[s]) if hands else M @ Vector((sg * 0.22, -0.05, 1.1))
        w['ik']['hand' + s + '_pole'].location = M @ Vector((sg * 0.7, 0.3, 1.2))
    return M


def fins(w):
    m = flat('fin', (0.02, 0.02, 0.02), rough=0.5)
    for s in 'LR':
        f = cube(f'fin{s}', (0.16, 0.5, 0.015), (0, 0, 0), m)
        f.parent = w['rig']; f.parent_type = 'BONE'; f.parent_bone = f'foot.{s}'; f.location = (0, 0.3, 0.0)
