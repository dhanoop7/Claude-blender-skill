"""Shared Blender toolkit (math, scene, materials, rig posing).
Every shot module defines build() -> update(t) and the runner renders frames from t only (no state between frames).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Euler, Matrix

from paths import ROOT, ASSETS, REF_DIR, QUALITY
A = lambda *p: os.path.join(ASSETS, *p)
FPS = 24
W, H = 1080, 1920


# ---------------- math helpers ----------------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): return 1 - (1 - clamp(t)) ** 3
def ease_in(t): return clamp(t) ** 3
def ease_io(t): t = clamp(t); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
def rng(t, a, b): return clamp((t - a) / (b - a))
def V(x, y, z): return Vector((x, y, z))
def vlerp(a, b, t): return Vector(a).lerp(Vector(b), t)
def kf(t, keys, ease=smooth):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t - t0) / (t1 - t0))
            return [lerp(a, b, k) for a, b in zip(v0, v1)] if isinstance(v0, (list, tuple)) else lerp(v0, v1, k)
    return keys[-1][1]
def shake(t, amp=1.0, seed=0.0):
    f = lambda a, b, c: math.sin(t * a + seed) * 0.5 + math.sin(t * b + seed * 2.3) * 0.3 + math.sin(t * c + seed * 4.1) * 0.2
    return V(f(1.3, 2.9, 5.1) * 0.01 * amp, f(1.7, 3.3, 4.7) * 0.01 * amp, f(0.9, 2.1, 6.3) * 0.007 * amp)


# ---------------- scene / render ----------------
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.fps = FPS
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    e = sc.eevee
    e.taa_render_samples = 48
    e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 8
    e.use_raytracing = True; e.ray_tracing_options.resolution_scale = '2'
    e.use_fast_gi = True
    e.use_volumetric_shadows = False
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    return sc


def world(hdri='goegap_2k.hdr', strength=1.0, rot=0.0, sat=1.15, tint=(1, 1, 1)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; n = nt.nodes; l = nt.links
    env = n.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(A('hdri', hdri))
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    l.new(tc.outputs['Generated'], mp.inputs[0]); l.new(mp.outputs[0], env.inputs[0])
    hsv = n.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = sat
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
    mix.inputs[7].default_value = (*tint, 1)
    l.new(env.outputs[0], hsv.inputs['Color']); l.new(hsv.outputs[0], mix.inputs[6])
    bg = n['Background']; l.new(mix.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    mp.inputs['Rotation'].default_value[2] = rot
    return {'world': w, 'mapping': mp, 'bg': bg, 'tint': mix}


def sky(elev=35, azim=-40, strength=0.35, dust=1.5, air=1.0, ozone=1.0, sat=1.15, ground=(0.72, 0.77, 0.85)):
    """Nishita physical sky (no photo background) + matching sun lamp."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links
    st = n.new('ShaderNodeTexSky'); st.sky_type = 'NISHITA'
    st.sun_elevation = math.radians(elev); st.sun_rotation = math.radians(azim); st.sun_disc = True
    st.dust_density = dust; st.air_density = air; st.ozone_density = ozone; st.altitude = 50
    hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat
    l.new(st.outputs[0], hs.inputs['Color'])
    # below the horizon the physical sky is black: blend to a soft ground/cloud colour so metal reflections stay bright
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sx.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.01; mr.inputs[2].default_value = -0.06; l.new(sx.outputs['Z'], mr.inputs[0])
    gc = n.new('ShaderNodeMix'); gc.data_type = 'RGBA'; l.new(mr.outputs[0], gc.inputs['Factor'])
    l.new(hs.outputs[0], gc.inputs[6]); gc.inputs[7].default_value = (*[c * 6 for c in ground], 1)
    l.new(gc.outputs[2], n['Background'].inputs[0])
    n['Background'].inputs[1].default_value = strength
    return {'world': w, 'sky': st, 'bg': n['Background'], 'ground': gc}


def set_sky(S, elev, azim, lamp=None):
    S['sky'].sun_elevation = math.radians(elev); S['sky'].sun_rotation = math.radians(azim)
    if lamp:
        d = sun_dir(elev, azim)
        lamp.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def sun_dir(elev, azim):
    e, a = math.radians(elev), math.radians(azim)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def dunes(mat, radius=900, inner=40, seed=1, height=9.0):
    """ring of soft dunes to the horizon"""
    import random as _r
    rr = _r.Random(seed)
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=180, y_segments=180, size=radius, calc_uvs=True)
        for v in bm.verts:
            d = v.co.xy.length
            k = smooth((d - inner) / (inner * 3))
            h = (math.sin(v.co.x * 0.011 + 1.3) * math.sin(v.co.y * 0.008 + 0.4) * 0.6 + math.sin(v.co.x * 0.023 + v.co.y * 0.017) * 0.4) * height
            v.co.z = max(0.0, h) * k - 0.02
    o = mesh_obj('dunes', f, mat)
    return o


def sun(energy=4.5, elev=35, azim=-40, color=(1.0, 0.84, 0.64), angle=1.2):
    o = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.scene.collection.objects.link(o)
    o.data.energy = energy; o.data.color = color; o.data.angle = math.radians(angle)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim))
    return o


def set_sun(o, elev, azim):
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim))


def camera(lens=35, fstop=None):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera = c
    c.data.lens = lens; c.data.sensor_width = 36; c.data.sensor_fit = 'AUTO'
    c.data.clip_start = 0.05; c.data.clip_end = 60000
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    return c


def place(c, pos, look, roll=0.0, focus=None):
    c.location = Vector(pos)
    d = Vector(look) - c.location
    q = d.to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler()
    if roll: c.rotation_euler.rotate_axis('Z', roll)
    if c.data.dof.use_dof: c.data.dof.focus_distance = focus if focus else d.length


# ---------------- materials ----------------
def _img(nodes, path, noncolor=False):
    t = nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.get(os.path.basename(os.path.dirname(path)) + '/' + os.path.basename(path)) or bpy.data.images.load(path)
    if noncolor: t.image.colorspace_settings.name = 'Non-Color'
    return t


def pbr(name, folder, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, bump=1.0, coords='UV', hue_sat=None, disp=0.0, ripples=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    l.new(tc.outputs['UV' if coords == 'UV' else 'Object'], mp.inputs[0])
    def tex(f, nc=False):
        t = _img(n, A('tex', folder, f), nc)
        if coords == 'BOX': t.projection = 'BOX'; t.projection_blend = 0.25
        l.new(mp.outputs[0], t.inputs[0]); return t
    d = tex('diff.jpg')
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    mul.inputs[7].default_value = (*tint, 1); l.new(d.outputs[0], mul.inputs[6])
    out = mul.outputs[2]
    if hue_sat:
        hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value, hs.inputs['Saturation'].default_value, hs.inputs['Value'].default_value = hue_sat
        l.new(out, hs.inputs['Color']); out = hs.outputs[0]
    l.new(out, b.inputs['Base Color'])
    r = tex('rough.jpg', True); rm = n.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul
    l.new(r.outputs[0], rm.inputs[0]); l.new(rm.outputs[0], b.inputs['Roughness'])
    nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
    l.new(tex('nor.jpg', True).outputs[0], nm.inputs['Color'])
    if ripples:
        tc2 = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = ripples
        wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Scale'].default_value = 1.5
        l.new(tc2.outputs['Object'], wv.inputs[0])
        rb = n.new('ShaderNodeBump'); rb.inputs['Strength'].default_value = 0.35; rb.inputs['Distance'].default_value = 0.02
        l.new(wv.outputs['Fac'], rb.inputs['Height']); l.new(nm.outputs[0], rb.inputs['Normal']); l.new(rb.outputs[0], b.inputs['Normal'])
    else:
        l.new(nm.outputs[0], b.inputs['Normal'])
    if disp:
        dn = n.new('ShaderNodeDisplacement'); dn.inputs['Scale'].default_value = disp
        l.new(tex('disp.jpg', True).outputs[0], dn.inputs['Height']); l.new(dn.outputs[0], n['Material Output'].inputs['Displacement'])
        m.displacement_method = 'BOTH'
    m['mix'] = mul.name
    return m


def flat(name, color, rough=0.6, emit=0.0, alpha=1.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    return m


def linen():
    m = bpy.data.materials.get('linen')
    if m: return m
    m = bpy.data.materials.new('linen'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.86, 0.82, 0.72, 1); b.inputs['Roughness'].default_value = 0.85
    b.inputs['Sheen Weight'].default_value = 0.4; b.inputs['Subsurface Weight'].default_value = 0.08
    wv = n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 180; wv.inputs['Distortion'].default_value = 3
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.15
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
    l.new(wv.outputs['Fac'], ad.inputs[0]); l.new(nz.outputs['Fac'], ad.inputs[1]); l.new(ad.outputs[0], bm.inputs['Height'])
    l.new(bm.outputs[0], b.inputs['Normal'])
    return m


def rope_mat():
    m = bpy.data.materials.get('rope')
    if m: return m
    m = bpy.data.materials.new('rope'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.2, 0.13, 0.065, 1); b.inputs['Roughness'].default_value = 0.95
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'; wv.inputs['Scale'].default_value = 60
    tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['UV'], wv.inputs[0])
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.6
    l.new(wv.outputs['Fac'], bm.inputs['Height']); l.new(bm.outputs[0], b.inputs['Normal'])
    return m


# ---------------- geometry helpers ----------------
def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def mesh_obj(name, bm_fn, mat=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bm_fn(bm); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    return o


def cube(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, rot=(0, 0, 0)):
    o = mesh_obj(name, lambda bm: bmesh.ops.create_cube(bm, size=1.0), mat)
    for v in o.data.vertices: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o.location = loc; o.rotation_euler = rot
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    uv_box(o)
    return o


def uv_box(o):
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.selected_objects: ob.select_set(False)
    o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=1.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)


def cylinder(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, seg=24):
    o = mesh_obj(name, lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth, calc_uvs=True), mat)
    o.location = loc; o.rotation_euler = rot
    return o


def plane(name, sx, sy, loc=(0, 0, 0), mat=None, uv_m=10.0):
    """flat rectangle with UVs in units of uv_m metres"""
    def f(bm):
        vs = [bm.verts.new((x * sx / 2, y * sy / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        fc = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
        for lp in fc.loops: lp[uv].uv = (lp.vert.co.x / uv_m, lp.vert.co.y / uv_m)
    o = mesh_obj(name, f, mat); o.location = loc
    return o


def ground(size=200, mat=None, subdiv=0, disp_tex=None, disp=0.0, loc=(0, 0, 0)):
    def f(bm): bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2, calc_uvs=True)
    o = mesh_obj('ground', f, mat); o.location = loc
    if subdiv:
        s = o.modifiers.new('sub', 'SUBSURF'); s.subdivision_type = 'SIMPLE'; s.levels = s.render_levels = subdiv
    if disp_tex:
        t = bpy.data.textures.new('dt', 'IMAGE'); t.image = bpy.data.images.load(A('tex', disp_tex, 'disp.jpg'))
        d = o.modifiers.new('disp', 'DISPLACE'); d.texture = t; d.texture_coords = 'UV'; d.strength = disp; d.mid_level = 0.5
    return o


def rope(name, pts, r=0.016, mat=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat or rope_mat())
    o['n'] = len(pts)
    return o


def set_rope(o, pts):
    sp = o.data.splines[0]
    need = len(pts) - len(sp.points)
    if need > 0: sp.points.add(need)
    for i, p in enumerate(sp.points): p.co = (*(pts[min(i, len(pts) - 1)]), 1)


def sag(a, b, n=12, droop=0.05):
    a, b = Vector(a), Vector(b)
    return [tuple(a.lerp(b, i / (n - 1)) - Vector((0, 0, droop * math.sin(math.pi * i / (n - 1))))) for i in range(n)]


# ---------------- limestone block ----------------
def limestone(name, size=(1.25, 0.95, 0.85), loc=(0, 0, 0), white=False):
    tint = (1.28, 1.14, 0.86) if not white else (1.8, 1.7, 1.5)
    m = pbr('limestone' + ('_w' if white else ''), 'rock', scale=0.22, tint=tint, hue_sat=(0.5, 0.5 if not white else 0.25, 1.35), bump=0.8, rough_mul=1.1)
    o = cube(name, size, (loc[0], loc[1], loc[2] + size[2] / 2), m, bevel=0.025)
    return o


# ---------------- humans (MPFB) ----------------
_BASE = {}


def _mpfb():
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    return HumanService


def _extract(body, group, name, mat, push=0.0, min_z=None):
    """Copy the body, keep only the vertices of a helper vertex group (skirt / hair), deformed by the same rig."""
    o = body.copy(); o.data = body.data.copy(); o.name = name; link(o)
    for mo in list(o.modifiers):
        if mo.type == 'MASK': o.modifiers.remove(mo)
    gi = o.vertex_groups[group].index
    bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
    kill = [v for v in bm.verts if not (gi in v[dl] and v[dl][gi] > 0.5) or (min_z is not None and v.co.z < min_z)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    if push:
        for v in bm.verts: v.co += v.normal * push
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(mat)
    o.parent = body.parent
    return o


def worker(seed=0, tone=None, kilt=True, hair=True):
    """A realistic Egyptian worker: MPFB body + default rig + layered skin + linen kilt + short dark hair."""
    HS = _mpfb()
    r = random.Random(seed)
    macro = {"gender": 1.0, "age": lerp(0.35, 0.6, r.random()), "muscle": lerp(0.65, 0.95, r.random()),
             "weight": lerp(0.38, 0.55, r.random()), "proportions": 0.65, "height": lerp(0.4, 0.65, r.random()),
             "cupsize": 0.5, "firmness": 0.5, "race": {"african": lerp(0.35, 0.6, r.random()), "asian": 0.05, "caucasian": lerp(0.35, 0.55, r.random())}}
    body = HS.create_human(macro_detail_dict=macro)
    HS.set_character_skin(None, body, skin_type="LAYERED")
    rig = HS.add_builtin_rig(body, "default")
    tone = tone or [(0.42, 0.24, 0.14), (0.36, 0.2, 0.11), (0.5, 0.3, 0.18), (0.3, 0.16, 0.09)][seed % 4]
    for mt in body.data.materials:
        for nd in mt.node_tree.nodes:
            if nd.type == 'GROUP' and nd.node_tree and nd.node_tree.name == 'MpfbSkinMasterColor':
                nd.inputs['SkinColor'].default_value = (*tone, 1); nd.inputs['SkinOverride'].default_value = 1.0
    parts = []
    if kilt: parts.append(_extract(body, 'helper-skirt', f'kilt{seed}', linen(), push=0.006, min_z=0.62))
    if hair:
        hm = flat('hair', (0.025, 0.018, 0.014), rough=0.7)
        parts.append(_extract(body, 'helper-hair', f'hair{seed}', hm, push=0.002, min_z=1.53))
    for o in [body] + parts:
        for mo in o.modifiers:
            if mo.type == 'ARMATURE': mo.object = rig
    w = {'rig': rig, 'body': body, 'parts': parts}
    add_ik(w)
    return w


def add_ik(w):
    rig = w['rig']
    tg = {}
    for side in 'LR':
        for limb, bone, chain in (('hand', f'lowerarm02.{side}', 4), ('foot', f'lowerleg02.{side}', 4)):
            e = bpy.data.objects.new(f'{rig.name}_{limb}{side}', None); link(e); e.empty_display_size = 0.05
            pole = bpy.data.objects.new(f'{rig.name}_{limb}{side}_pole', None); link(pole)
            c = rig.pose.bones[bone].constraints.new('IK'); c.target = e; c.chain_count = chain
            c.pole_target = pole; c.pole_angle = math.radians(-90)
            tg[limb + side] = e; tg[limb + side + '_pole'] = pole
    w['ik'] = tg
    return w


def clone(w, name):
    """Duplicate a worker (meshes share data, the rig and IK targets are new)."""
    rig = w['rig'].copy(); rig.data = w['rig'].data.copy(); rig.name = name; link(rig)
    out = {'rig': rig, 'parts': []}
    for k, src in [('body', w['body'])] + [(None, p) for p in w['parts']]:
        o = src.copy(); o.name = name + '_' + src.name; link(o); o.parent = rig
        for mo in o.modifiers:
            if mo.type == 'ARMATURE': mo.object = rig
        if k: out['body'] = o
        else: out['parts'].append(o)
    for pb in rig.pose.bones:
        for c in list(pb.constraints): pb.constraints.remove(c)
    add_ik(out)
    return out


def pose(w, pos=(0, 0, 0), yaw=0.0, lean=0.0, twist=0.0, head=(0, 0), hands=None, feet=None, elbows_out=0.35, crouch=0.0):
    """Place + pose a worker. hands/feet are world points (dict L/R). yaw in radians (0 = facing -Y)."""
    rig = w['rig']
    rig.location = Vector(pos) + Vector((0, 0, -crouch))
    rig.rotation_euler = (-lean * 0.55, 0, yaw)
    pb = rig.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    sp = [('spine05', 0.15), ('spine04', 0.3), ('spine03', 0.3), ('spine02', 0.25)]
    for nme, k in sp:
        if nme in pb: pb[nme].rotation_euler = (lean * 0.45 * k, twist * k, 0)
    if 'neck01' in pb: pb['neck01'].rotation_euler = (head[0] - lean * 0.4, head[1], 0)
    bpy.context.view_layer.update()
    M = rig.matrix_world
    fwd = (M.to_3x3() @ Vector((0, -1, 0))).normalized(); side = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    hip = M @ Vector((0, 0, 0.95 - crouch))
    for s, sg in (('L', 1), ('R', -1)):
        t = w['ik']['hand' + s]
        t.location = Vector(hands[s]) if hands else hip + side * sg * 0.25 + fwd * 0.05
        w['ik']['hand' + s + '_pole'].location = hip + side * sg * (0.6 + elbows_out) - fwd * 0.4 + Vector((0, 0, 0.3))
        f = w['ik']['foot' + s]
        f.location = Vector(feet[s]) if feet else M @ Vector((sg * 0.12, 0, 0.09))
        w['ik']['foot' + s + '_pole'].location = M @ Vector((sg * 0.12, -1.2, 0.5))


def walk_feet(base, fwd, side, phase, stride=0.55, lift=0.12):
    """feet positions for a walking cycle (phase in cycles)"""
    out = {}
    for s, sg, off in (('L', 1, 0.0), ('R', -1, 0.5)):
        p = (phase + off) % 1.0
        if p < 0.5:  # stance: foot slides back
            u = p / 0.5; f = lerp(0.5, -0.5, u) * stride; z = 0.0
        else:  # swing
            u = (p - 0.5) / 0.5; f = lerp(-0.5, 0.5, smooth(u)) * stride; z = math.sin(math.pi * u) * lift
        out[s] = Vector(base) + fwd * f + side * sg * 0.12 + Vector((0, 0, 0.09 + z))
    return out


# ---------------- overlays (wordless graphics, parented to the camera) ----------------
def hud_plane(cam, name, w, h, mat, x=0.0, y=0.0, depth=1.0):
    """plane in front of the camera; x,y in frame units (-0.5..0.5 of the frame height)"""
    def f(bm): bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
    o = mesh_obj(name, f, mat); o.parent = cam
    fov_h = 2 * math.atan(cam.data.sensor_width / 2 / cam.data.lens)  # sensor fit AUTO on portrait -> height
    sh = 2 * depth * math.tan(fov_h / 2)
    o.location = (x * sh, y * sh, -depth); o.scale = (w * sh, h * sh, 1)
    o.visible_shadow = False
    return o


# ---------------- common desert stage + hauler pose ----------------
def desert(elev=32, azim=105, strength=0.3, dust=0.7, sat=1.35, sun_energy=5.5, ground_size=600, ripples=1.6, wet=False, dune_inner=40, dune_height=9.0):
    S = sky(elev, azim, strength=strength, dust=dust, sat=sat)
    s = sun(energy=sun_energy, color=(1.0, 0.8, 0.58)); set_sky(S, elev, azim, lamp=s)
    g = None
    if not wet:
        g = ground(ground_size, pbr('sand', 'sand_dry', scale=ground_size * 0.55, tint=(1.1, 0.88, 0.6), bump=1.4, ripples=ripples))
    dunes(pbr('sand_far', 'sand_dry', scale=900, tint=(1.05, 0.84, 0.6), bump=0.6), inner=dune_inner, height=dune_height)
    return S, s, g


def hauler(w, base, yaw, t, phase=0.0, speed=0.0, strain=1.0, rope_from=None):
    """pose a worker hauling a rope over his shoulder, walking forward (facing yaw) at `speed` m/s.
    Returns the world point where the rope leaves his hands."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    fwd = R @ Vector((0, -1, 0)); side = R @ Vector((1, 0, 0))
    cyc = t * max(speed, 0.05) / 1.1 + phase
    bob = 0.025 * math.sin(cyc * 4 * math.pi)
    lean = math.radians(18 + 14 * strain + 3 * math.sin(cyc * 2 * math.pi))
    pos = Vector(base) + fwd * (speed * t)
    feet = walk_feet(pos, fwd, side, cyc, stride=0.45 + 0.25 * min(speed, 1.0), lift=0.1)
    hands = {'L': pos + fwd * 0.28 + side * 0.06 + Vector((0, 0, 1.18 + bob)), 'R': pos + fwd * 0.22 - side * 0.1 + Vector((0, 0, 1.1 + bob))}
    pose(w, pos=pos + Vector((0, 0, bob)), yaw=yaw, lean=lean, head=(math.radians(-10), 0), hands=hands, feet=feet, crouch=0.05)
    return (hands['L'] + hands['R']) / 2
