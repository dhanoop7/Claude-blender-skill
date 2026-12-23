"""Realistic MPFB people for the raindrop short: body + rig + MakeHuman eyes/brows/lashes/hair/clothes (CC0 system assets),
with a glossy PVC raincoat shell and hood built over the torso."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
from lib import *
from lib import pose as _lib_pose

from paths import MH
GLOVE = ('wrist', 'finger', 'metacarpal')
BOOT = ('foot', 'toe')
HEAD = ('head', 'jaw', 'special', 'oris', 'tongue', 'levator', 'eye', 'orbicularis', 'temporalis', 'oculi', 'risorius', 'neck0')


def _HS():
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    return HumanService


def _asset(body, rel, kind, mat='MAKESKIN'):
    HS = _HS()
    before = set(bpy.data.objects)
    try:
        HS.add_mhclo_asset(os.path.join(MH, rel), body, asset_type=kind, subdiv_levels=0, material_type=mat)
    except Exception as e:
        print('ASSET FAIL', rel, e)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    return new[0] if new else None


def human(seed=0, male=True, tone=None, hair='short02', brows='eyebrow001', eyes='brown', suit='male_casualsuit02', shoes='shoes01',
          age=None, weight=None):
    HS = _HS()
    r = random.Random(seed)
    macro = {"gender": 1.0 if male else 0.0, "age": age if age is not None else lerp(0.4, 0.55, r.random()),
             "muscle": lerp(0.45, 0.7, r.random()), "weight": weight if weight is not None else lerp(0.4, 0.55, r.random()),
             "proportions": 0.7, "height": lerp(0.45, 0.6, r.random()), "cupsize": 0.5, "firmness": 0.5,
             "race": {"african": lerp(0.1, 0.45, r.random()), "asian": lerp(0.25, 0.6, r.random()), "caucasian": lerp(0.1, 0.35, r.random())}}
    body = HS.create_human(macro_detail_dict=macro)
    HS.set_character_skin(None, body, skin_type="LAYERED")
    rig = HS.add_builtin_rig(body, "default")
    tone = tone or [(0.46, 0.27, 0.16), (0.38, 0.21, 0.12), (0.55, 0.34, 0.22), (0.3, 0.17, 0.1)][seed % 4]
    for mt in body.data.materials:
        for nd in mt.node_tree.nodes:
            if nd.type == 'GROUP' and nd.node_tree and nd.node_tree.name == 'MpfbSkinMasterColor':
                nd.inputs['SkinColor'].default_value = (*tone, 1); nd.inputs['SkinOverride'].default_value = 1.0
    w = {'rig': rig, 'body': body, 'parts': []}
    w['eyes'] = _asset(body, 'eyes/high-poly/high-poly.mhclo', 'Eyes')
    w['brows'] = _asset(body, f'eyebrows/{brows}/{brows}.mhclo', 'Eyebrows')
    w['lashes'] = _asset(body, 'eyelashes/eyelashes01/eyelashes01.mhclo', 'Eyelashes')
    w['teeth'] = _asset(body, 'teeth/teeth_base/teeth_base.mhclo', 'Teeth')
    if hair: w['hair'] = _asset(body, f'hair/{hair}/{hair}.mhclo', 'Hair')
    if suit: w['suit'] = _asset(body, f'clothes/{suit}/{suit}.mhclo', 'Clothes')
    if shoes: w['shoes'] = _asset(body, f'clothes/{shoes}/{shoes}.mhclo', 'Clothes')
    if w.get('hair'):
        for mt in w['hair'].data.materials:
            nt = mt.node_tree
            b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if b and b.inputs['Base Color'].links:
                src = b.inputs['Base Color'].links[0].from_socket
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
                hc = [(0.05, 0.035, 0.025), (0.12, 0.07, 0.04), (0.03, 0.025, 0.02)][seed % 3]
                mx.inputs[7].default_value = (*hc, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
            if b: b.inputs['Roughness'].default_value = 0.35
    for k in ('eyes', 'brows', 'lashes', 'teeth', 'hair', 'suit', 'shoes'):
        o = w.get(k)
        if o:
            for mo in o.modifiers:
                if mo.type == 'ARMATURE': mo.object = rig
    return w


def _centroid(o, group):
    gi = o.vertex_groups[group].index; s = Vector(); k = 0
    for v in o.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.5: s += v.co; k += 1
    return s / max(k, 1)


def _attach(o, rig, bone):
    bpy.context.view_layer.update()
    bn = rig.data.bones[bone]
    P = rig.matrix_world @ bn.matrix_local @ Matrix.Translation((0, bn.length, 0))
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
    o.matrix_parent_inverse = P.inverted(); o.matrix_basis = mw
    return o


def pvc_mat(name, color, rough=0.2, drops=True):
    """glossy wet PVC raincoat with beaded water droplets"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.8; b.inputs['Coat Roughness'].default_value = 0.04
    b.inputs['Subsurface Weight'].default_value = 0.0
    tc = n.new('ShaderNodeTexCoord')
    # soft fabric wrinkles
    wn = n.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 6; wn.inputs['Detail'].default_value = 3; wn.inputs['Distortion'].default_value = 1.2
    l.new(tc.outputs['Object'], wn.inputs['Vector'])
    h = wn.outputs['Fac']
    if drops:
        vr = n.new('ShaderNodeTexVoronoi'); vr.feature = 'SMOOTH_F1'; vr.inputs['Scale'].default_value = 140
        vr.inputs['Randomness'].default_value = 1.0; l.new(tc.outputs['Object'], vr.inputs['Vector'])
        dr = n.new('ShaderNodeMapRange'); dr.inputs['From Min'].default_value = 0.0; dr.inputs['From Max'].default_value = 0.28
        dr.inputs['To Min'].default_value = 1.0; dr.inputs['To Max'].default_value = 0.0; dr.clamp = True
        l.new(vr.outputs['Distance'], dr.inputs['Value'])
        mk = n.new('ShaderNodeTexNoise'); mk.inputs['Scale'].default_value = 30; l.new(tc.outputs['Object'], mk.inputs['Vector'])
        mg = n.new('ShaderNodeMapRange'); mg.inputs['From Min'].default_value = 0.5; mg.inputs['From Max'].default_value = 0.58
        l.new(mk.outputs['Fac'], mg.inputs['Value'])
        dd = n.new('ShaderNodeMath'); dd.operation = 'MULTIPLY'; l.new(dr.outputs[0], dd.inputs[0]); l.new(mg.outputs[0], dd.inputs[1])
        ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.08
        l.new(wn.outputs['Fac'], ad.inputs[0]); l.new(dd.outputs[0], ad.inputs[2]); h = ad.outputs[0]
    bm_ = n.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.35; bm_.inputs['Distance'].default_value = 0.004
    l.new(h, bm_.inputs['Height']); l.new(bm_.outputs[0], b.inputs['Normal'])
    return m


def _hull(pts):
    pts = sorted(set((round(p[0], 5), round(p[1], 5)) for p in pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _ray_hull(h, c, a):
    """distance from c along angle a to the convex polygon h"""
    dx, dy = math.cos(a), math.sin(a); best = 0.0
    for (x0, y0), (x1, y1) in zip(h, h[1:] + h[:1]):
        ex, ey = x1 - x0, y1 - y0; den = dx * ey - dy * ex
        if abs(den) < 1e-12: continue
        t = ((x0 - c[0]) * ey - (y0 - c[1]) * ex) / den
        u = ((x0 - c[0]) * dy - (y0 - c[1]) * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
    return best


def _clear_keys(s):
    if s.data.shape_keys:
        for o in bpy.context.selected_objects: o.select_set(False)
        bpy.context.view_layer.objects.active = s; s.select_set(True)
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True); s.select_set(False)


def _body_copy(w, name):
    body, rig = w['body'], w['rig']
    s = body.copy(); s.data = body.data.copy(); s.name = name; link(s)
    _clear_keys(s)
    for mo in list(s.modifiers):
        if mo.type == 'MASK': s.modifiers.remove(mo)
        elif mo.type == 'ARMATURE': mo.object = rig
        elif mo.type == 'SUBSURF': s.modifiers.remove(mo)
    return s


def _mat_simple(name, color, rough=0.3, metal=0.0, coat=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    return m


ARM = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')
LEG = ('upperleg', 'lowerleg', 'foot', 'toe')


def raincoat(w, color=(0.95, 0.72, 0.03), name='coat', skirt=True, hood=True, sleeves=True):
    """Loose PVC raincoat: a convex-hull body tube from collar to hem (knee-length when skirt=True, hip jacket otherwise),
    skinned from the nearest trunk vertices; inflated sleeves; zip placket, patch pockets, belt; hood shaped on the skull."""
    from mathutils import kdtree
    body, rig = w['body'], w['rig']
    s = _body_copy(w, name)
    names = {g.index: g.name for g in s.vertex_groups}
    gidx = {g.name: g.index for g in s.vertex_groups}
    bodyi = gidx['body']
    eyeL = _centroid(s, 'helper-l-eye'); eyeR = _centroid(s, 'helper-r-eye'); eye = (eyeL + eyeR) / 2
    V = []
    for v in s.data.vertices:
        wd = {g.group: g.weight for g in v.groups}
        if wd.get(bodyi, 0) < 0.5: continue
        def ws(pref): return sum(wt for gi, wt in wd.items() if names.get(gi, '').startswith(pref))
        V.append((v.co.copy(), wd, ws(ARM) + ws(('shoulder',)) * 0.0, ws(HEAD), ws(LEG), ws(('neck',))))
    # landmarks
    neck_z = min(c.z for c, wd, a, h, l, n in V if n > 0.5) + 0.01
    crotch_z = min(c.z for c, wd, a, h, l, n in V if abs(c.x) < 0.02 and l < 0.5 and h < 0.1)
    knee_z = min(c.z for c, wd, a, h, l, n in V if sum(wt for gi, wt in wd.items() if names.get(gi, '').startswith('upperleg')) > 0.5)
    waist_z = crotch_z + 0.18
    hem_z = (knee_z + 0.04) if skirt else (crotch_z - 0.05)
    print('COAT', name, 'neck', neck_z, 'crotch', crotch_z, 'knee', knee_z)
    trunk = [(c, wd) for c, wd, a, h, l, n in V if a < 0.3 and (h < 0.5 or n > 0.3)]
    su0 = w.get('suit')
    SU = []
    if su0:
        M = s.matrix_world.inverted() @ su0.matrix_world
        SU = [M @ v.co for v in su0.data.vertices]
    # rings
    zs = [neck_z + 0.055, neck_z + 0.03, neck_z]
    z = neck_z - 0.02
    while z > hem_z: zs.append(z); z -= 0.022
    zs.append(hem_z)
    fr = math.radians
    angs = [-math.pi / 2 + fr(d) for d in (-0.9, 0.9)]
    angs += [-math.pi / 2 + fr(4.5) + (2 * math.pi - fr(9)) * i / 70 for i in range(71)][:-1]
    angs = [angs[0], angs[1]] + angs[2:] + [-math.pi / 2 - fr(4.5)]
    angs = sorted(set(round(a, 6) for a in angs))
    NA = len(angs)
    R = []; C = []
    for zr in zs:
        band = 0.03
        pts = [(c.x, c.y) for c, wd in trunk if abs(c.z - zr) < band and (c.z > crotch_z or True)]
        if zr < crotch_z: pts += [(c.x, c.y) for c, wd, a, h, l, n in V if abs(c.z - zr) < band and l > 0.5]
        if zr < waist_z: pts += [(c.x, c.y) for c in SU if abs(c.z - zr) < band]
        if zr >= neck_z - 0.005:
            pts = [(c.x, c.y) for c, wd, a, h, l, n in V if abs(c.z - neck_z) < 0.02 and n > 0.3]
        h = _hull(pts)
        cx = 0.0; cy = sum(p[1] for p in h) / max(1, len(h))
        R.append([_ray_hull(h, (cx, cy), a) for a in angs]); C.append(cy)
    # smooth centre line and radii along z
    for it in range(3):
        C = [C[0]] + [(C[i - 1] + 2 * C[i] + C[i + 1]) / 4 for i in range(1, len(C) - 1)] + [C[-1]]
    for it in range(4):
        R = [R[0]] + [[(R[i - 1][j] + 2 * R[i][j] + R[i + 1][j]) / 4 for j in range(NA)] for i in range(1, len(R) - 1)] + [R[-1]]
    for it in range(3):
        R = [[(r[j - 1] + 2 * r[j] + r[(j + 1) % NA]) / 4 for j in range(NA)] for r in R]
    # ease + A-line flare below the waist (monotone going down)
    out = []
    for i, zr in enumerate(zs):
        ease = 0.012 if zr > neck_z - 0.03 else (0.02 if zr > waist_z + 0.25 else (0.028 if zr > waist_z else 0.034))
        if i == 0: ease = 0.03       # collar opens up a little
        row = [r + ease for r in R[i]]
        if zr < waist_z and i > 0:
            k = 1.0 + (0.011 if skirt else 0.004)
            row = [max(row[j], out[-1][j] * k if zs[i - 1] < waist_z + 0.02 else row[j]) for j in range(NA)]
        out.append(row)
    # build mesh with weights copied from the nearest trunk vertex
    kd = kdtree.KDTree(len(trunk))
    for i, (c, wd) in enumerate(trunk): kd.insert(c, i)
    kd.balance()
    bones = set(b.name for b in rig.data.bones if b.use_deform)
    bad = set(gi for gi, nm in names.items() if nm.startswith(ARM) or nm.startswith(LEG) or nm not in bones
              or (nm.startswith(HEAD) and not nm.startswith('neck')))
    bm = bmesh.new(); dl = bm.verts.layers.deform.verify()
    rings = []
    for i, zr in enumerate(zs):
        ring = []
        for j, a in enumerate(angs):
            p = Vector((math.cos(a) * out[i][j], C[i] + math.sin(a) * out[i][j], zr))
            v = bm.verts.new(p)
            q = p.copy() if zr > crotch_z + 0.04 else Vector((p.x * 0.6, p.y, crotch_z + 0.06))
            nb = kd.find_n(q, 4)
            acc = {}
            for co, idx, d in nb:
                for gi, wt in trunk[idx][1].items():
                    if gi in bad: continue
                    acc[gi] = acc.get(gi, 0) + wt / (d + 0.01)
            tot = sum(acc.values()) or 1
            for gi, wt in acc.items():
                if wt / tot > 0.02: v[dl][gi] = wt / tot
            v[dl][bodyi] = 1.0
            ring.append(v)
        rings.append(ring)
    mat_i = {}
    for i in range(len(rings) - 1):
        for j in range(NA):
            f = bm.faces.new((rings[i][j], rings[i][(j + 1) % NA], rings[i + 1][(j + 1) % NA], rings[i + 1][j]))
            am = (angs[j] + angs[(j + 1) % NA] + (2 * math.pi if j == NA - 1 else 0)) / 2
            dfront = abs(((am + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)
            zc = (zs[i] + zs[i + 1]) / 2
            if dfront < fr(1.0) and zc < neck_z + 0.04: f.material_index = 2          # zip
            elif dfront < fr(4.6) and zc < neck_z + 0.04: f.material_index = 1       # placket
            elif skirt and waist_z - 0.015 < zc < waist_z + 0.035: f.material_index = 1  # belt
    bm.normal_update()
    # raise placket + belt a little
    for v in bm.verts:
        if any(f.material_index == 1 for f in v.link_faces): v.co += v.normal * 0.003
    # welt pockets: a raised flap band on each front hip
    pz = (waist_z - 0.07) if skirt else (hem_z + 0.16)
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(c.z - pz) < 0.016:
            ang = abs(((math.atan2(c.y - 0.0, c.x) + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)
            if fr(30) < ang < fr(62): f.material_index = 3
    for v in set(v for f in bm.faces if f.material_index == 3 for v in f.verts): v.co += v.normal * 0.004
    tube = bpy.data.meshes.new(name + '_body'); bm.to_mesh(tube); bm.free()
    t = s.copy(); t.data = tube; t.name = name + '_body'; link(t)
    if len(t.vertex_groups) == 0:     # group names live on the mesh in Blender 4: recreate them in index order
        for gi in range(max(names) + 1): t.vertex_groups.new(name=names.get(gi, f'_unused{gi}'))
    for p in tube.polygons: p.use_smooth = True
    m0 = pvc_mat(name + '_pvc', color)
    m1 = pvc_mat(name + '_trim', tuple(c * 0.72 for c in color), rough=0.28)
    m2 = _mat_simple(name + '_zip', (0.05, 0.05, 0.055), rough=0.35, metal=0.8)
    for m in (m0, m1, m2, m1): tube.materials.append(m)
    sol = t.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.005; sol.offset = 1; sol.use_rim = True
    sub = t.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    parts = [t]
    # sleeves: arm verts of the body copy, inflated, with a slightly flared cuff
    if sleeves:
        bm = bmesh.new(); bm.from_mesh(s.data); dl = bm.verts.layers.deform.active
        def wsum(v, pref): return sum(wt for gi, wt in v[dl].items() if names.get(gi, '').startswith(pref))
        keep = set(v for v in bm.verts if bodyi in v[dl] and v[dl][bodyi] > 0.5 and wsum(v, ('upperarm', 'lowerarm', 'shoulder')) > 0.2
                   and wsum(v, GLOVE) < 0.25 and wsum(v, HEAD) < 0.2)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')
        for it in range(10):
            bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * (0.024 + 0.01 * wsum(v, ('lowerarm',)))
        cuff = [v for v in bm.verts if v.is_boundary and wsum(v, ('lowerarm',)) > 0.3]
        for v in cuff: v.co += v.normal * 0.006
        s.data.materials.clear(); bm.to_mesh(s.data); bm.free(); s.data.materials.append(m0)
        for p in s.data.polygons: p.use_smooth = True
        so = s.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.005; so.offset = 1; so.use_rim = True
        ss = s.modifiers.new('sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
        parts.append(s)
    else:
        bpy.data.objects.remove(s)
    if hood:
        hd = _body_copy(w, name + '_hood')
        bm = bmesh.new(); bm.from_mesh(hd.data); dl = bm.verts.layers.deform.active
        def wsum(v, pref): return sum(wt for gi, wt in v[dl].items() if names.get(gi, '').startswith(pref))
        fz = eye.z - 0.03
        def face(c): return c.y < eye.y + 0.045 and (c.x / 0.072) ** 2 + ((c.z - fz) / 0.105) ** 2 < 1.0
        keep = set(v for v in bm.verts if bodyi in v[dl] and v[dl][bodyi] > 0.5 and (wsum(v, HEAD) > 0.3)
                   and v.co.z > neck_z + 0.015 and wsum(v, ARM) < 0.1 and not face(v.co))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')
        for it in range(40):
            bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.7, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
        for v in bm.verts:
            back = max(0.0, v.co.y - eye.y) / 0.18
            v.co += v.normal * (0.026 + 0.012 * back) + Vector((0, 0.006 * back, 0.004))
        rim = [v for v in bm.verts if v.is_boundary and v.co.z > neck_z + 0.06]
        for v in rim: v.co += Vector((0, -0.006, 0))
        hd.data.materials.clear(); bm.to_mesh(hd.data); bm.free(); hd.data.materials.append(m0)
        for p in hd.data.polygons: p.use_smooth = True
        so = hd.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.006; so.offset = 1; so.use_rim = True
        ss = hd.modifiers.new('sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
        parts.append(hd); w['hood'] = hd
        if w.get('hair'): w['hair'].hide_render = True
    # trim the shirt under the coat: keep only the trouser part of the suit (all of it hidden under a long coat)
    su = w.get('suit')
    if su:
        nm = {g.index: g.name for g in su.vertex_groups}
        bm2 = bmesh.new(); bm2.from_mesh(su.data); d2 = bm2.verts.layers.deform.active
        def up(v):
            return sum(wt for gi, wt in v[d2].items() if nm.get(gi, '').startswith(('spine', 'clavicle', 'shoulder', 'upperarm', 'lowerarm', 'breast', 'neck')))
        bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if up(v) > 0.3 or v.co.z > crotch_z + 0.1], context='VERTS')
        bm2.to_mesh(su.data); bm2.free()
    w['coat'] = t; w['parts'] = parts
    return w


def finish_face(w, tone=None, lips=None):
    """lip / eyelid colours and wet glossy eyes"""
    body = w['body']
    tone = tone or (0.42, 0.25, 0.15)
    lips = lips or (tone[0] * 0.95, tone[1] * 0.6, tone[2] * 0.6)
    for mt in body.data.materials:
        for nd in mt.node_tree.nodes:
            if nd.type == 'GROUP' and nd.node_tree and nd.node_tree.name == 'MpfbSkinMasterColor':
                nd.inputs['LipsColor'].default_value = (*lips, 1); nd.inputs['LipsOverride'].default_value = 1.0
                nd.inputs['EyelidColor'].default_value = (tone[0] * 0.85, tone[1] * 0.8, tone[2] * 0.8, 1); nd.inputs['EyelidOverride'].default_value = 1.0
    e = w.get('eyes')
    if e:
        for mt in e.data.materials:
            b = mt.node_tree.nodes.get('Principled BSDF')
            if b: b.inputs['Roughness'].default_value = 0.08; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.02


def person(seed=0, coat=(0.95, 0.72, 0.03), male=True, hair='short02', skirt=True, hood=True, suit='male_casualsuit02', **kw):
    w = human(seed=seed, male=male, hair=hair, suit=suit, **kw)
    tone = [(0.46, 0.27, 0.16), (0.38, 0.21, 0.12), (0.55, 0.34, 0.22), (0.3, 0.17, 0.1)][seed % 4]
    finish_face(w, tone)
    if coat: raincoat(w, coat, name=f'coat{seed}', skirt=skirt, hood=hood)
    add_ik(w)
    return w


def head_pt(w, fwd=0.0):
    rig = w['rig']; pb = rig.pose.bones['head']
    return rig.matrix_world @ (pb.matrix @ Vector((0, pb.length * 0.45, -fwd)))


def bone_pt(w, bone, frac=1.0):
    rig = w['rig']; pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.matrix @ Vector((0, pb.length * frac, 0)))


def pose(w, pos=(0, 0, 0), yaw=0.0, lean=0.0, **kw):
    """lib.pose with spine-led bending (negative lean = forward)"""
    fl = -lean
    _lib_pose(w, pos=pos, yaw=yaw, lean=-(fl * 0.22), **kw)
    pb = w['rig'].pose.bones
    b = fl * 0.95
    for nm, k in (('spine05', 0.12), ('spine04', 0.3), ('spine03', 0.33), ('spine02', 0.25)):
        if nm in pb: pb[nm].rotation_euler.x -= b * k


def fk_arm(w, side, hand, twist=90.0, elbow_drop=0.12, elbow_out=0.08, wrist_pitch=0.0, pole=None, aim=None):
    """FK arm: shoulder -> elbow -> hand (world points) with the wrist rolled by `twist` degrees (palm up ~ 90)."""
    rig = w['rig']; pb = rig.pose.bones
    lo = pb[f'lowerarm02.{side}']
    for c in lo.constraints:
        if c.type == 'IK': c.influence = 0.0
    # start from rest each call, otherwise the wrist twist accumulates frame after frame (the hand spins)
    for nm in ('upperarm01', 'upperarm02', 'lowerarm01', 'lowerarm02', 'wrist'):
        b = pb.get(f'{nm}.{side}')
        if b is not None: b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    Mw = rig.matrix_world; Mi = Mw.inverted()
    sh = Mw @ pb[f'upperarm01.{side}'].head
    H = Vector(hand)
    sg = 1 if side == 'L' else -1
    side_v = (Mw.to_3x3() @ Vector((sg, 0, 0))).normalized()
    el = sh + (H - sh) * 0.48 + Vector((0, 0, -elbow_drop)) + side_v * elbow_out
    if pole is not None:
        wp = lambda n, tail=False: Mw @ (pb[f'{n}.{side}'].tail if tail else pb[f'{n}.{side}'].head)
        l1 = (wp('lowerarm01') - sh).length; l2 = (wp('wrist') - wp('lowerarm01')).length
        d = H - sh; D = max(0.05, min(d.length, (l1 + l2) * 0.995)); u = d.normalized(); H = sh + u * D
        a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); q = Vector(pole); q = (q - u * q.dot(u)).normalized()
        el = sh + u * a + q * math.sqrt(max(0.0, l1 * l1 - a * a))
    plan = [('upperarm01', el - sh), ('upperarm02', el - sh), ('lowerarm01', H - el), ('lowerarm02', H - el), ('wrist', Vector(aim) if aim is not None else H - el)]
    for nm, dv in plan:
        b = pb[f'{nm}.{side}']
        bpy.context.view_layer.update()
        pm = b.matrix.copy()
        dl = (Mi.to_3x3() @ dv).normalized()
        y = pm.to_3x3().col[1].normalized()
        R = y.rotation_difference(dl).to_matrix()
        new = R @ pm.to_3x3()
        frac = {'lowerarm01': 0.35, 'lowerarm02': 0.35, 'wrist': 0.3}.get(nm, 0.0)
        if frac:
            new = new @ Matrix.Rotation(math.radians(twist * frac), 3, 'Y')
        if nm == 'wrist' and wrist_pitch:
            new = new @ Matrix.Rotation(math.radians(wrist_pitch), 3, 'X')
        b.matrix = Matrix.Translation(pm.translation) @ new.to_4x4()
    bpy.context.view_layer.update()
    wr = pb[f'wrist.{side}']
    return Mw @ wr.matrix
