"""Daytime-monsoon toolkit for the raindrop short: overcast storm sky (Poly Haven HDRI + painted cloud deck), wet asphalt with
puddles and rain ripples, colourful apartment streets from the Poly Haven modular facade kit, street props, rain streaks,
refractive water drops."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
from lib import *

RA = lambda *p: os.path.join(ASSETS, *p)
MODELS = RA('models')
WATER_RIPPLE = []          # value nodes driven by time (rain ripples on wet surfaces)


# ---------------------------------------------------------------- render
def rain_render(samples=48, look='AgX - Punchy', exposure=0.0, glare_th=0.9, glare_str=0.35):
    sc = bpy.context.scene; e = sc.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'
    e.ray_tracing_options.resolution_scale = '1'; e.ray_tracing_options.screen_trace_quality = 0.5
    e.use_fast_gi = True; e.fast_gi_method = 'GLOBAL_ILLUMINATION'
    e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 8; e.shadow_resolution_scale = 1.0
    e.use_volumetric_shadows = False
    e.shadow_pool_size = '1024'
    sc.view_settings.look = look; sc.view_settings.exposure = exposure
    from uw import glare
    return glare(threshold=glare_th, strength=glare_str, size=0.7)


def set_time(t):
    for v in WATER_RIPPLE: v.outputs[0].default_value = t


# ---------------------------------------------------------------- sky
def monsoon_world(strength=1.0, rot=0.0, tint=(0.78, 0.88, 1.0), deck=1.0, deck_dark=0.35, seed=3.0):
    """overcast Poly Haven sky, cooled toward grey-blue, with a painted storm-cloud deck darkening the upper sky."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('monsoon'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; n = nt.nodes; l = nt.links
    env = n.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(RA('kloofendal_overcast_puresky.hdr'))
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
    l.new(tc.outputs['Generated'], mp.inputs[0]); l.new(mp.outputs[0], env.inputs[0])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    mul.inputs[7].default_value = (*tint, 1); l.new(env.outputs[0], mul.inputs[6])
    col = mul.outputs[2]
    drift = n.new('ShaderNodeValue'); drift.outputs[0].default_value = 0.0
    if deck:
        # storm deck: noise projected on a plane overhead (x/z, y/z), darker billows with bright gaps
        sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
        zc = n.new('ShaderNodeMath'); zc.operation = 'MAXIMUM'; zc.inputs[1].default_value = 0.06; l.new(sep.outputs['Z'], zc.inputs[0])
        px = n.new('ShaderNodeMath'); px.operation = 'DIVIDE'; l.new(sep.outputs['X'], px.inputs[0]); l.new(zc.outputs[0], px.inputs[1])
        py = n.new('ShaderNodeMath'); py.operation = 'DIVIDE'; l.new(sep.outputs['Y'], py.inputs[0]); l.new(zc.outputs[0], py.inputs[1])
        cmb = n.new('ShaderNodeCombineXYZ'); l.new(px.outputs[0], cmb.inputs[0]); l.new(py.outputs[0], cmb.inputs[1])
        nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.55
        nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = 0.62; nz.inputs['Distortion'].default_value = 0.35
        nz.inputs['W'].default_value = seed
        ad = n.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; l.new(cmb.outputs[0], ad.inputs[0])
        dv = n.new('ShaderNodeCombineXYZ'); l.new(drift.outputs[0], dv.inputs[0]); l.new(ad.outputs[0], nz.inputs['Vector']); l.new(dv.outputs[0], ad.inputs[1])
        ramp = n.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
        cr.elements[0].position = 0.38; cr.elements[0].color = (deck_dark * 0.55, deck_dark * 0.62, deck_dark * 0.78, 1)
        cr.elements[1].position = 0.72; cr.elements[1].color = (1.05, 1.08, 1.12, 1)
        l.new(nz.outputs['Fac'], ramp.inputs[0])
        # fade the deck in above the horizon
        hz = n.new('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 0.0; hz.inputs['From Max'].default_value = 0.35
        hz.inputs['To Min'].default_value = 0.0; hz.inputs['To Max'].default_value = deck; l.new(sep.outputs['Z'], hz.inputs['Value'])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        l.new(hz.outputs[0], mx.inputs['Factor']); l.new(col, mx.inputs[6]); l.new(ramp.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    bg = n['Background']; l.new(col, bg.inputs[0]); bg.inputs[1].default_value = strength
    return {'world': w, 'bg': bg, 'drift': drift, 'mapping': mp}


def sky_drift(W, t, speed=0.025):
    W['drift'].outputs[0].default_value = t * speed


def soft_sun(energy=1.2, elev=55, azim=-30, color=(0.86, 0.92, 1.0), angle=12.0):
    """diffuse overcast key: a big-angle sun for soft directional shadows"""
    o = sun(energy=energy, elev=elev, azim=azim, color=color, angle=angle)
    return o


def flash_light(energy=0.0):
    o = sun(energy=energy, elev=70, azim=150, color=(0.75, 0.85, 1.0), angle=3.0); o.name = 'lightning'
    return o


def lightning(t, flashes):
    """lightning brightness at time t for flash start times (double-pulse each)"""
    v = 0.0
    for f in flashes:
        d = t - f
        if 0 <= d < 0.6:
            v = max(v, math.exp(-d * 18) * 1.0 + (math.exp(-(d - 0.16) * 14) * 0.8 if d > 0.16 else 0))
    return v


# ---------------------------------------------------------------- materials
def _tex(n, l, mp, path, nc=False, box=False):
    t = n.new('ShaderNodeTexImage')
    key = path
    t.image = bpy.data.images.get(key) or bpy.data.images.load(path)
    t.image.name = key
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    if box: t.projection = 'BOX'; t.projection_blend = 0.2
    l.new(mp.outputs[0], t.inputs[0])
    return t


def pbr2(name, folder, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, rough_add=0.0, bump=1.0, coords='UV', sat=1.0, val=1.0, metal=None):
    """Poly Haven texture set (Diffuse / Rough / nor_gl [/ Metal]) from rain/assets/<folder>"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    l.new(tc.outputs['UV' if coords == 'UV' else 'Object'], mp.inputs[0])
    box = coords == 'BOX'
    d = _tex(n, l, mp, RA(folder, 'Diffuse.jpg'), box=box)
    hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
    l.new(d.outputs[0], hs.inputs['Color'])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    mul.inputs[7].default_value = (*tint, 1); l.new(hs.outputs[0], mul.inputs[6]); l.new(mul.outputs[2], b.inputs['Base Color'])
    rp = RA(folder, 'Rough.jpg')
    if os.path.exists(rp):
        r = _tex(n, l, mp, rp, True, box)
        rm = n.new('ShaderNodeMath'); rm.operation = 'MULTIPLY_ADD'; rm.inputs[1].default_value = rough_mul; rm.inputs[2].default_value = rough_add
        rm.use_clamp = True
        l.new(r.outputs[0], rm.inputs[0]); l.new(rm.outputs[0], b.inputs['Roughness'])
        m['rough'] = rm.name
    nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
    l.new(_tex(n, l, mp, RA(folder, 'nor_gl.jpg'), True, box).outputs[0], nm.inputs['Color']); l.new(nm.outputs[0], b.inputs['Normal'])
    mt = RA(folder, 'Metal.jpg')
    if metal is None and os.path.exists(mt):
        l.new(_tex(n, l, mp, mt, True, box).outputs[0], b.inputs['Metallic'])
    elif metal is not None:
        b.inputs['Metallic'].default_value = metal
    m['mul'] = mul.name; m['nm'] = nm.name
    return m


def _ripple_node(n, l, scale=14.0, strength=0.25, dist=0.004, coords=None):
    """animated rain-ripple bump (rings expanding from random points). Returns bump node."""
    tc = coords or n.new('ShaderNodeTexCoord')
    tv = n.new('ShaderNodeValue'); WATER_RIPPLE.append(tv)
    vor = n.new('ShaderNodeTexVoronoi'); vor.voronoi_dimensions = '4D'; vor.feature = 'F1'; vor.inputs['Scale'].default_value = scale
    vor.inputs['Randomness'].default_value = 1.0
    sp = n.new('ShaderNodeMath'); sp.operation = 'MULTIPLY'; sp.inputs[1].default_value = 1.6; l.new(tv.outputs[0], sp.inputs[0])
    l.new(tc.outputs['Object'], vor.inputs['Vector']); l.new(sp.outputs[0], vor.inputs['W'])
    # rings: sin(dist*k - phase) * fade
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 60.0; l.new(vor.outputs['Distance'], k.inputs[0])
    sn = n.new('ShaderNodeMath'); sn.operation = 'SINE'; l.new(k.outputs[0], sn.inputs[0])
    fd = n.new('ShaderNodeMath'); fd.operation = 'SUBTRACT'; fd.inputs[0].default_value = 1.0
    d2 = n.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; d2.inputs[1].default_value = 2.2; l.new(vor.outputs['Distance'], d2.inputs[0])
    l.new(d2.outputs[0], fd.inputs[1])
    cl = n.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.0; l.new(fd.outputs[0], cl.inputs[0])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(sn.outputs[0], m2.inputs[0]); l.new(cl.outputs[0], m2.inputs[1])
    bp_ = n.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = strength; bp_.inputs['Distance'].default_value = dist
    l.new(m2.outputs[0], bp_.inputs['Height'])
    return bp_


def wet_asphalt(name='asphalt', scale=0.25, puddles=0.55, tint=(0.9, 0.92, 1.0), ripples=True):
    """asphalt_02 made wet: darker, glossy, with mirror puddles and rain ripples"""
    m = pbr2(name, 'asphalt_02', scale=scale, tint=tint, rough_mul=0.55, rough_add=0.0, bump=0.8, coords='OBJ', sat=0.85, val=0.62)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    rm = n[m['rough']]; nm = n[m['nm']]
    tc = n.new('ShaderNodeTexCoord')
    pn = n.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 0.18; pn.inputs['Detail'].default_value = 6; pn.inputs['Roughness'].default_value = 0.6
    l.new(tc.outputs['Object'], pn.inputs['Vector'])
    pr = n.new('ShaderNodeMapRange'); pr.inputs['From Min'].default_value = puddles - 0.04; pr.inputs['From Max'].default_value = puddles + 0.04
    l.new(pn.outputs['Fac'], pr.inputs['Value'])
    # roughness -> near zero in puddles
    mr = n.new('ShaderNodeMix'); mr.data_type = 'FLOAT'; l.new(pr.outputs[0], mr.inputs['Factor'])
    l.new(rm.outputs[0], mr.inputs[2]); mr.inputs[3].default_value = 0.02; l.new(mr.outputs[0], b.inputs['Roughness'])
    # colour darker in puddles
    mc = n.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.blend_type = 'MULTIPLY'; l.new(pr.outputs[0], mc.inputs['Factor'])
    l.new(n[m['mul']].outputs[2], mc.inputs[6]); mc.inputs[7].default_value = (0.35, 0.37, 0.4, 1); l.new(mc.outputs[2], b.inputs['Base Color'])
    # normals flat in puddles (+ ripples)
    nmix = n.new('ShaderNodeMix'); nmix.data_type = 'VECTOR'; l.new(pr.outputs[0], nmix.inputs['Factor'])
    l.new(nm.outputs[0], nmix.inputs[4])
    if ripples:
        rp = _ripple_node(n, l, scale=6.0, strength=0.35, dist=0.01, coords=tc)
        l.new(rp.outputs[0], nmix.inputs[5])
    else:
        geo = n.new('ShaderNodeNewGeometry'); l.new(geo.outputs['Normal'], nmix.inputs[5])
    l.new(nmix.outputs[1], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.0
    return m


def wetten(m, rough_mul=0.45, darken=0.8, ripples=False):
    """make an imported material look rained-on: lower roughness, slightly darker, optional ripple bump"""
    if not m or not m.use_nodes: return m
    n = m.node_tree.nodes; l = m.node_tree.links
    b = next((x for x in n if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return m
    ri = b.inputs['Roughness']
    if ri.links:
        src = ri.links[0].from_socket
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        l.new(src, mm.inputs[0]); l.new(mm.outputs[0], ri)
    else:
        ri.default_value *= rough_mul
    ci = b.inputs['Base Color']
    if ci.links and darken < 1:
        src = ci.links[0].from_socket
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        mx.inputs[7].default_value = (darken, darken, darken, 1); l.new(src, mx.inputs[6]); l.new(mx.outputs[2], ci)
    elif darken < 1:
        c = ci.default_value; ci.default_value = (c[0] * darken, c[1] * darken, c[2] * darken, 1)
    b.inputs['Coat Weight'].default_value = max(b.inputs['Coat Weight'].default_value, 0.35); b.inputs['Coat Roughness'].default_value = 0.08
    return m


def tint_mat(m, color, name=None):
    """copy of a material whose base colour is multiplied by `color`"""
    c = m.copy(); c.name = name or (m.name + '_t')
    n = c.node_tree.nodes; l = c.node_tree.links
    b = next((x for x in n if x.type == 'BSDF_PRINCIPLED'), None)
    ci = b.inputs['Base Color']
    if ci.links:
        src = ci.links[0].from_socket
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        mx.inputs[7].default_value = (*color, 1); l.new(src, mx.inputs[6]); l.new(mx.outputs[2], ci)
    else:
        ci.default_value = (*color, 1)
    return c


def water_mat(name='water', tint=(0.92, 0.97, 1.0), rough=0.0, ior=1.333, glow=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = ior
    b.inputs['Specular IOR Level'].default_value = 0.65
    if glow:
        b.inputs['Emission Color'].default_value = (0.75, 0.9, 1.0, 1); b.inputs['Emission Strength'].default_value = glow
    m.surface_render_method = 'DITHERED'
    try: m.use_raytrace_refraction = True
    except Exception: pass
    try: m.thickness_mode = 'SPHERE'
    except Exception: pass
    m.use_backface_culling = False
    return m


def streak_mat(name='streak', alpha=0.35, emit=0.6, color=(0.85, 0.93, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = 0.1
    b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = emit
    # fade toward the ends of each streak (generated Z)
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    ex = n.new('ShaderNodeMath'); ex.operation = 'SUBTRACT'; ex.inputs[1].default_value = 0.5; l.new(sep.outputs['Z'], ex.inputs[0])
    ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; l.new(ex.outputs[0], ab.inputs[0])
    on = n.new('ShaderNodeMath'); on.operation = 'MULTIPLY_ADD'; on.inputs[1].default_value = -2.0; on.inputs[2].default_value = 1.0
    l.new(ab.outputs[0], on.inputs[0])
    am = n.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.inputs[1].default_value = alpha; l.new(on.outputs[0], am.inputs[0])
    l.new(am.outputs[0], b.inputs['Alpha'])
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    return m


# ---------------------------------------------------------------- facade kit
_KIT = {}


def _kit(blend, names=None):
    """append objects from a Poly Haven .blend once; returns dict name->object (hidden templates)"""
    if blend in _KIT: return _KIT[blend]
    path = os.path.join(MODELS, blend, blend + '.blend')
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [o for o in src.objects if names is None or o in names]
    out = {}
    hold = bpy.data.collections.get('_templates') or bpy.data.collections.new('_templates')
    for o in dst.objects:
        if o is None: continue
        hold.objects.link(o); o.hide_render = True; o.hide_viewport = True
        out[o.name] = o
    _KIT[blend] = out
    return out


def inst(src, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, name=None, mats=None, parent=None):
    """linked-data copy of a template object (and its children)"""
    o = src.copy(); o.name = name or src.name + '_i'
    bpy.context.scene.collection.objects.link(o)
    o.hide_render = False; o.hide_viewport = False
    o.parent = parent
    o.location = Vector(loc); o.rotation_euler = rot
    o.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    if mats:
        for i, sl in enumerate(o.material_slots):
            nm = sl.material.name if sl.material else None
            if nm in mats:
                sl.link = 'OBJECT'; sl.material = mats[nm]
    return o


def _interior_mat(seed=0, lit=0.35):
    """room behind the windows: dark interior with some warm-lit rooms and curtains (by 3 m cells)"""
    m = bpy.data.materials.new(f'interior{seed}'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 3, 1 / 3, 1 / 3)
    l.new(tc.outputs['Object'], mp.inputs[0])
    fl = n.new('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; l.new(mp.outputs[0], fl.inputs[0])
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; l.new(fl.outputs[0], wn.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor'); l.new(wn.outputs['Color'], sep.inputs[0])
    gt = n.new('ShaderNodeMath'); gt.operation = 'LESS_THAN'; gt.inputs[1].default_value = lit; l.new(sep.outputs[0], gt.inputs[0])
    warm = n.new('ShaderNodeMix'); warm.data_type = 'RGBA'; l.new(sep.outputs[1], warm.inputs['Factor'])
    warm.inputs[6].default_value = (1.0, 0.62, 0.3, 1); warm.inputs[7].default_value = (1.0, 0.85, 0.62, 1)
    em = n.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 2.2; l.new(gt.outputs[0], em.inputs[0])
    b.inputs['Base Color'].default_value = (0.05, 0.045, 0.04, 1); b.inputs['Roughness'].default_value = 0.9
    l.new(warm.outputs[2], b.inputs['Emission Color']); l.new(em.outputs[0], b.inputs['Emission Strength'])
    return m


PASTELS = [(0.95, 0.42, 0.32), (0.25, 0.72, 0.7), (1.0, 0.78, 0.32), (0.55, 0.62, 0.95), (0.98, 0.6, 0.62), (0.62, 0.85, 0.5), (0.98, 0.95, 0.88)]


def building(x0, ncols, floors, y=0.0, face=-1, seed=0, color=None, shop=True, interior=True):
    """one apartment building of the modular kit: ground floor with doors, `floors` storeys of windows, cornices and a crown.
    Facade runs along +X from x0 at depth y; face=-1 looks toward -Y, face=+1 toward +Y."""
    K = _kit('modular_urban_apartments_facade')
    r = random.Random(seed)
    color = color or PASTELS[seed % len(PASTELS)]
    plaster = next(o for o in K.values() if o.name == 'wall_standard_standard_01').material_slots[0].material
    pm = bpy.data.materials.get(f'plaster_{seed}') or wetten(tint_mat(plaster, color, f'plaster_{seed}'), rough_mul=0.6, darken=0.85)
    mats = {plaster.name: pm}
    for o in K.values():
        for sl in o.material_slots:
            if sl.material and 'objects' in sl.material.name and sl.material.name not in mats:
                mats[sl.material.name] = wetten(sl.material.copy(), rough_mul=0.5, darken=0.9)
    root = bpy.data.objects.new(f'bldg{seed}', None); link(root)
    root.location = (x0, y, 0); root.rotation_euler = (0, 0, 0 if face < 0 else math.pi)
    wins = ['centered_large', 'centered_double', 'centered_small', 'offset_small']
    wtype = [r.choice(wins) for _ in range(ncols)]
    for c in range(ncols):
        x = (c + 1) * 3.0
        for f in range(floors + 1):
            z = f * 3.0
            if f == 0:
                kind = r.choice(['door_centered_large', 'door_centered_small', 'door_offset_small']) if shop else 'standard_standard'
                wall = K.get(f'wall_{kind}_01') or K['wall_standard_standard_01']
                inst(wall, (x, 0, z), parent=root, mats=mats)
                d = K.get(f'{kind}_01')
                if d: inst(d, (x, 0, z), parent=root, mats=mats)
            else:
                k = wtype[c]; lvl = 1 if f == 1 else (2 if f < floors else 3)
                wall = K.get(f'wall_window_{k}_0{lvl}') or K.get(f'wall_window_{k}_01')
                inst(wall, (x, 0, z), parent=root, mats=mats)
                wo = K.get(f'window_{k}_0{lvl}') or K.get(f'window_{k}_01')
                if wo: inst(wo, (x, 0, z), parent=root, mats=mats)
            if f >= 1 and 'cornice_standard_standard_01' in K:
                inst(K['cornice_standard_standard_01'], (x, 0, z - 0.1), parent=root, mats=mats)
        if 'dado_standard_standard_01' in K: inst(K['dado_standard_standard_01'], (x, 0, 0), parent=root, mats=mats)
        if 'crown_standard_standard_01' in K: inst(K['crown_standard_standard_01'], (x, 0, (floors + 1) * 3.0), parent=root, mats=mats)
    if interior:
        im = _interior_mat(seed)
        bk = plane(f'room{seed}', ncols * 3.0, (floors + 1) * 3.0, (ncols * 1.5, 0.9, (floors + 1) * 1.5), im)
        bk.rotation_euler = (math.pi / 2, 0, 0); bk.parent = root
        # side + top caps so the sky does not show through the gaps
        cap = cube(f'cap{seed}', (ncols * 3.0, 1.0, 0.3), (ncols * 1.5, 0.5, (floors + 1) * 3.0 + 0.6), pm); cap.parent = root
    return root


def street_props():
    """street lamp, hydrant, trash can, utility box, manhole templates"""
    out = {}
    for b in ('street_lamp_01', 'street_lamp_02', 'fire_hydrant', 'metal_trash_can', 'utility_box_01', 'water_manhole_cover'):
        K = _kit(b)
        for o in K.values():
            for sl in o.material_slots:
                if sl.material and not sl.material.get('_wet'):
                    wetten(sl.material, rough_mul=0.5, darken=0.92); sl.material['_wet'] = 1
        out[b] = K
    return out


def place_group(K, keys, loc, rot=0.0, scale=1.0):
    """instance several template objects of one kit as a rigid group (keeps their relative layout around origin `ref`)"""
    root = bpy.data.objects.new('grp', None); link(root); root.location = Vector(loc); root.rotation_euler = (0, 0, rot)
    root.scale = (scale, scale, scale)
    ref = K[keys[0]].location.copy()
    for k in keys:
        s = K[k]
        o = inst(s, s.location - ref, s.rotation_euler, s.scale.copy(), parent=root)
    return root


def street(length=80.0, road_w=8.0, walk_w=3.0, x0=-20.0, floors=(3, 5), seed=1, props=True, both=True, lamps=True):
    """a wet street along +X: asphalt road, raised sidewalks with curbs, colourful apartment rows both sides"""
    r = random.Random(seed)
    asp = wet_asphalt('road', scale=0.22, puddles=0.52)
    walk = wet_asphalt('walk', scale=0.3, puddles=0.6, tint=(1.15, 1.1, 1.05))
    road = plane('road', length, road_w + 2 * walk_w + 40, (x0 + length / 2, 0, 0), asp)
    hw = road_w / 2
    sides = [(-1, -(hw + walk_w))] + ([(1, hw + walk_w)] if both else [])
    curbm = wetten(pbr2('curb', 'painted_plaster_wall', scale=0.5, tint=(0.75, 0.75, 0.78), coords='BOX'), 0.5, 0.8)
    for sg, yf in sides:
        cube(f'walk{sg}', (length, walk_w, 0.15), (x0 + length / 2, sg * (hw + walk_w / 2), 0.075), walk)
        cube(f'curb{sg}', (length, 0.18, 0.16), (x0 + length / 2, sg * (hw + 0.09), 0.08), curbm)
    # facades: north side (y>0) faces -Y; south side faces +Y
    bi = 0
    for sg, yf in sides:
        x = x0
        while x < x0 + length:
            nc = r.randint(3, 5); fl = r.randint(*floors)
            if sg > 0:
                building(x, nc, fl, y=yf, face=-1, seed=seed * 10 + bi)
            else:
                building(x + nc * 3.0, nc, fl, y=yf, face=1, seed=seed * 10 + bi)
            x += nc * 3.0; bi += 1
    P = street_props() if props else {}
    if props:
        x = x0 + 4
        while x < x0 + length - 2:
            for sg, yf in sides:
                if lamps: place_group(P['street_lamp_01'], ['street_lamp_01'], (x, sg * (hw + 0.45), 0.15), rot=(math.pi / 2 if sg > 0 else -math.pi / 2))
            x += 14
        for i in range(int(length / 11)):
            sg, yf = r.choice(sides); xx = x0 + r.uniform(2, length - 2)
            k = r.choice(['fire_hydrant', 'metal_trash_can', 'utility_box_01'])
            keys = {'fire_hydrant': ['fire_hydrant', 'fire_hydrant_cap_01', 'fire_hydrant_cap_02', 'fire_hydrant_cap_03', 'fire_hydrant_chain'],
                    'metal_trash_can': ['metal_trash_can', 'metal_trash_can_lid', 'metal_trash_can_handle_left', 'metal_trash_can_handle_right'],
                    'utility_box_01': ['utility_box_01_box_low']}[k]
            keys = [kk for kk in keys if kk in P[k]]
            place_group(P[k], keys, (xx, sg * (hw + walk_w - 0.6), 0.15), rot=r.uniform(-0.3, 0.3) + (0 if sg > 0 else math.pi))
        for i in range(3):
            place_group(P['water_manhole_cover'], [k for k in ('water_manhole_cover_frame', 'water_manhole_cover') if k in P['water_manhole_cover']],
                        (x0 + r.uniform(5, length - 5), r.uniform(-2, 2), 0.005))
    return {'road': road}


# ---------------------------------------------------------------- rain
def rain_field(n=2500, half=(6, 6, 5), r=0.0008, length=0.26, seed=5, alpha=0.28, emit=0.45, name='rain', wind=(0.0, 0.0)):
    """streaks in a box that follows a centre point; set(t, center, speed) moves them down (wrapping)."""
    me = bpy.data.meshes.new(name); me.vertices.add(n)
    o = link(bpy.data.objects.new(name, me))
    rg = random.Random(seed)
    base = [(rg.uniform(-1, 1), rg.uniform(-1, 1), rg.random(), rg.uniform(0.6, 1.4)) for _ in range(n)]
    sc = me.attributes.new('sc', 'FLOAT', 'POINT')
    for i, b in enumerate(base): sc.data[i].value = b[3]
    gn = bpy.data.node_groups.new(name + '_gn', 'GeometryNodeTree')
    gn.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    gn.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = gn.nodes; L = gn.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    m2p = N.new('GeometryNodeMeshToPoints')
    cyl = N.new('GeometryNodeMeshCylinder'); cyl.inputs['Vertices'].default_value = 6; cyl.inputs['Radius'].default_value = r
    cyl.inputs['Depth'].default_value = length
    tr = N.new('GeometryNodeTransform'); tr.inputs['Translation'].default_value = (0, 0, 0)
    L.new(cyl.outputs['Mesh'], tr.inputs['Geometry'])
    iop = N.new('GeometryNodeInstanceOnPoints')
    at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT'; at.inputs['Name'].default_value = 'sc'
    cmb = N.new('ShaderNodeCombineXYZ'); cmb.inputs[0].default_value = 1; cmb.inputs[1].default_value = 1; L.new(at.outputs['Attribute'], cmb.inputs[2])
    rot = N.new('FunctionNodeInputRotation') if 'FunctionNodeInputRotation' in dir(bpy.types) else None
    sm = N.new('GeometryNodeSetMaterial'); mat = streak_mat(name + '_m', alpha, emit); sm.inputs['Material'].default_value = mat
    rz = N.new('GeometryNodeRealizeInstances')
    L.new(gi.outputs[0], m2p.inputs['Mesh']); L.new(m2p.outputs[0], iop.inputs['Points'])
    L.new(tr.outputs[0], iop.inputs['Instance']); L.new(cmb.outputs[0], iop.inputs['Scale'])
    L.new(iop.outputs[0], rz.inputs[0]); L.new(rz.outputs[0], sm.inputs['Geometry']); L.new(sm.outputs[0], go.inputs[0])
    mod = o.modifiers.new('gn', 'NODES'); mod.node_group = gn
    o.visible_shadow = False
    tilt = Vector((wind[0], wind[1], 1)).normalized()
    if wind != (0.0, 0.0):
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(tilt).to_euler()

    def set_r(t, center=(0, 0, 0), speed=9.0):
        c = Vector(center); H = 2 * half[2]
        co = []
        for (bx, by, bz, s) in base:
            z = ((bz * H - t * speed * (0.85 + 0.3 * s)) % H) - half[2]
            co += [c.x + bx * half[0], c.y + by * half[1], c.z + z]
        me.vertices.foreach_set('co', co); me.update()
    set_r(0)
    return o, set_r, mat


def drop_mesh(name='drop', r=0.02, mat=None, seg=48, rings=32):
    """unit drop whose shape is set by set_shape: -1 teardrop, 0 sphere, 1 burger bun, 2 parachute bag"""
    o = mesh_obj(name, lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0), mat or water_mat(name + '_m'))
    for p in o.data.polygons: p.use_smooth = True
    base = [v.co.copy() for v in o.data.vertices]
    o.scale = (r, r, r)

    def set_shape(shape=0.0, wob=0.0, t=0.0, scale=None):
        if scale is not None: o.scale = (scale, scale, scale)
        co = []
        for v in base:
            x, y, z = v
            rho = math.sqrt(x * x + y * y); th = math.atan2(y, x)
            if shape < 0:            # teardrop: pinch the top into a point
                k = -shape
                zz = z
                rr = rho * (1 - k * max(0.0, z) ** 1.6 * 0.92)
                zz = z * (1 + 0.55 * k * max(0.0, z))
                x2, y2, z2 = rr * math.cos(th), rr * math.sin(th), zz
            elif shape <= 1:         # sphere -> bun: flatten, flat underside
                k = shape
                zz = z * (1 - 0.45 * k)
                if z < 0: zz = z * (1 - 0.8 * k) - 0.02 * k
                rr = rho * (1 + 0.28 * k)
                x2, y2, z2 = rr * math.cos(th), rr * math.sin(th), zz
            else:                    # bun -> bag: underside pushed up into a dome, thin rim
                k = min(1.0, shape - 1)
                zb = z * 0.55 if z >= 0 else z * 0.2 - 0.02
                rr = rho * (1.28 + 0.5 * k)
                inner = 1 - rho
                zz = zb + k * (0.9 * (1 - rho ** 2) if z < 0 else 0.55 * (1 - rho ** 2)) - k * 0.15
                if z < 0: zz = zz - k * 0.05
                x2, y2, z2 = rr * math.cos(th), rr * math.sin(th), zz
            if wob:
                w_ = wob * 0.06 * math.sin(3 * th + t * 9) * rho + wob * 0.04 * math.sin(t * 13) * z
                x2 += x2 * w_; y2 += y2 * w_; z2 -= z2 * w_
            co += [x2, y2, z2]
        o.data.vertices.foreach_set('co', co); o.data.update()
    set_shape(0)
    return o, set_shape
