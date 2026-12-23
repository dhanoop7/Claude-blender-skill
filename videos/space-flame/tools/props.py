"""Hand-built props for the raindrop short: umbrella with tearable canopy, sedan car with dentable roof and crackable
windscreen, bicycle, mosquito, brass balance scale, rice grains, hailstones, splash crown, waterjet cutter, steel plate."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from lib import *
from rain import pbr2, wetten, water_mat, RA


def _smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def paint(name, color, metal=0.6, rough=0.28, flake=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.02
    tc = n.new('ShaderNodeTexCoord')
    vr = n.new('ShaderNodeTexVoronoi'); vr.feature = 'SMOOTH_F1'; vr.inputs['Scale'].default_value = 160
    l.new(tc.outputs['Object'], vr.inputs['Vector'])
    dr = n.new('ShaderNodeMapRange'); dr.inputs['From Min'].default_value = 0.0; dr.inputs['From Max'].default_value = 0.3
    dr.inputs['To Min'].default_value = 1.0; dr.inputs['To Max'].default_value = 0.0; dr.clamp = True
    l.new(vr.outputs['Distance'], dr.inputs['Value'])
    mk = n.new('ShaderNodeTexNoise'); mk.inputs['Scale'].default_value = 12; l.new(tc.outputs['Object'], mk.inputs['Vector'])
    mg = n.new('ShaderNodeMapRange'); mg.inputs['From Min'].default_value = 0.48; mg.inputs['From Max'].default_value = 0.56
    l.new(mk.outputs['Fac'], mg.inputs['Value'])
    dd = n.new('ShaderNodeMath'); dd.operation = 'MULTIPLY'; l.new(dr.outputs[0], dd.inputs[0]); l.new(mg.outputs[0], dd.inputs[1])
    bm_ = n.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.4; bm_.inputs['Distance'].default_value = 0.003
    l.new(dd.outputs[0], bm_.inputs['Height']); l.new(bm_.outputs[0], b.inputs['Coat Normal'])
    return m


def chrome(name='chrome', rough=0.12, color=(0.9, 0.9, 0.92)):
    return flat(name, color, rough=rough, metal=1.0)


def rubber(name='rubber'):
    return flat(name, (0.02, 0.02, 0.022), rough=0.55)


def glass_mat(name='glass', tint=(0.75, 0.85, 0.9), rough=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.5
    m.surface_render_method = 'DITHERED'
    try: m.use_raytrace_refraction = True
    except Exception: pass
    try: m.thickness_mode = 'SLAB'
    except Exception: pass
    return m


# ---------------------------------------------------------------- umbrella
def umbrella(r=0.55, ribs=8, color=(0.95, 0.15, 0.35), name='umb'):
    """canopy (rings x ribs grid) with a per-vertex 'hole' attribute driving an alpha cutout; shaft + handle.
    Returns root (origin at the tip; canopy points up +Z, handle down -Z), set_holes(list of (u,v,k))."""
    root = bpy.data.objects.new(name, None); link(root)
    R, S = 24, ribs * 12
    def mk(bm):
        tip = bm.verts.new((0, 0, 0))
        rings = []
        for i in range(1, R + 1):
            rr = r * i / R
            ring = []
            for j in range(S):
                a = 2 * math.pi * j / S
                ph = (j % 12) / 12.0
                sc = 1 - 0.07 * math.sin(math.pi * ph) * (i / R) ** 3       # scalloped edge between ribs
                z = -0.38 * r * (i / R) ** 1.8 + 0.02 * math.sin(math.pi * ph) * (i / R)
                ring.append(bm.verts.new((math.cos(a) * rr * sc, math.sin(a) * rr * sc, z)))
            rings.append(ring)
        for j in range(S): bm.faces.new((tip, rings[0][j], rings[0][(j + 1) % S]))
        for a_, b_ in zip(rings, rings[1:]):
            for j in range(S): bm.faces.new((a_[j], b_[j], b_[(j + 1) % S], a_[(j + 1) % S]))
    m = bpy.data.materials.new(name + '_fab'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = 0.3
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.05
    b.inputs['Sheen Weight'].default_value = 0.2
    at = n.new('ShaderNodeAttribute'); at.attribute_name = 'hole'
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.5; l.new(nz.outputs['Fac'], ad.inputs[0]); l.new(at.outputs['Fac'], ad.inputs[2])
    lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.78; l.new(ad.outputs[0], lt.inputs[0])
    l.new(lt.outputs[0], b.inputs['Alpha'])
    m.surface_render_method = 'DITHERED'; m.use_backface_culling = False
    can = _smooth(mesh_obj(name + '_canopy', mk, m)); can.parent = root
    hole = can.data.attributes.new('hole', 'FLOAT', 'POINT')
    so = can.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.002
    blk = flat(name + '_blk', (0.02, 0.02, 0.02), rough=0.35, metal=0.3)
    for j in range(ribs):
        a = 2 * math.pi * j / ribs
        pts = [Vector((math.cos(a) * r * k * 0.99, math.sin(a) * r * k * 0.99, -0.38 * r * k ** 1.8 - 0.006)) for k in (0.02, 0.5, 1.0)]
        rb = cylinder(f'{name}_rib{j}', 0.0025, (pts[2] - pts[0]).length, (pts[0] + pts[2]) / 2, (0, 0, 0), blk, seg=6)
        rb.rotation_euler = (pts[2] - pts[0]).to_track_quat('Z', 'Y').to_euler(); rb.parent = root
        tp = cylinder(f'{name}_tipc{j}', 0.005, 0.02, pts[2], (0, 0, 0), blk, seg=8); tp.parent = root
    sh = cylinder(name + '_shaft', 0.006, 0.85, (0, 0, -0.42), (0, 0, 0), chrome(name + '_chr', 0.2, (0.7, 0.7, 0.72)), seg=12); sh.parent = root
    top = cylinder(name + '_top', 0.008, 0.05, (0, 0, 0.02), (0, 0, 0), blk, seg=10); top.parent = root
    # J handle
    def mkh(bm):
        pts = [Vector((0, 0, -0.84))] + [Vector((0.045 - 0.045 * math.cos(math.pi * k / 10), 0, -0.88 - 0.045 * math.sin(math.pi * k / 10))) for k in range(11)]
        prev = None
        for i, p in enumerate(pts):
            ring = [bm.verts.new(p + Vector((math.cos(2 * math.pi * q / 10) * 0.012, math.sin(2 * math.pi * q / 10) * 0.012, 0))) for q in range(10)]
            if prev:
                for q in range(10): bm.faces.new((prev[q], prev[(q + 1) % 10], ring[(q + 1) % 10], ring[q]))
            prev = ring
    hd = _smooth(mesh_obj(name + '_handle', mkh, flat(name + '_wood', (0.18, 0.08, 0.03), rough=0.35))); hd.parent = root
    co0 = [v.co.copy() for v in can.data.vertices]

    def set_holes(holes):
        """holes: list of (x, y, size) in canopy-local xy; size 0..1 grows the tear"""
        vals = []
        for c in co0:
            h = 0.0
            for (hx, hy, k) in holes:
                if k <= 0: continue
                d = math.hypot(c.x - hx, c.y - hy)
                h = max(h, k * max(0.0, 1 - d / (0.07 + 0.05 * k)))
            vals.append(h)
        hole.data.foreach_set('value', vals); can.data.update()
    set_holes([])
    return root, set_holes, can


# ---------------------------------------------------------------- car
def car(color=(0.05, 0.2, 0.75), name='car', L=4.5, Wd=1.8):
    """sedan built from cross-sections, subdivided. Origin at ground centre, nose toward +X.
    Returns root, set_dent(depth, x, y, rad), dict(body, glass, ws_center, ws_normal)"""
    root = bpy.data.objects.new(name, None); link(root)
    hw = Wd / 2
    # side profile: (x, z_bottom, z_belt, z_roof or None, greenhouse half-width factor)
    prof = [(-2.25, 0.32, 0.72, None), (-2.18, 0.28, 0.86, None), (-1.9, 0.26, 0.9, None), (-1.45, 0.26, 0.92, 0.95), (-1.1, 0.26, 0.93, 1.38),
            (-0.6, 0.26, 0.93, 1.44), (0.0, 0.26, 0.92, 1.45), (0.45, 0.26, 0.91, 1.42), (0.95, 0.26, 0.88, 1.08), (1.3, 0.26, 0.82, None),
            (1.8, 0.27, 0.76, None), (2.12, 0.3, 0.68, None), (2.25, 0.36, 0.58, None)]
    sections = []
    for (x, zb, zt, zr) in prof:
        k = 1 - 0.06 * (abs(x) / 2.25) ** 2
        pts = []
        # lower body loop (right side bottom -> belt -> [greenhouse] -> left belt -> bottom)
        pts.append((x, -hw * k * 0.96, zb)); pts.append((x, -hw * k, zb + 0.12)); pts.append((x, -hw * k, zt - 0.08)); pts.append((x, -hw * k * 0.97, zt))
        if zr:
            gw = hw * k * 0.78
            pts += [(x, -gw, zt + 0.06), (x, -gw * 0.86, zr - 0.05), (x, -gw * 0.6, zr), (x, gw * 0.6, zr), (x, gw * 0.86, zr - 0.05), (x, gw, zt + 0.06)]
        else:
            pts += [(x, -hw * k * 0.8, zt + 0.015), (x, -hw * k * 0.5, zt + 0.02), (x, -hw * k * 0.3, zt + 0.022), (x, hw * k * 0.3, zt + 0.022), (x, hw * k * 0.5, zt + 0.02), (x, hw * k * 0.8, zt + 0.015)]
        pts += [(x, hw * k * 0.97, zt), (x, hw * k, zt - 0.08), (x, hw * k, zb + 0.12), (x, hw * k * 0.96, zb)]
        sections.append([Vector(p) for p in pts])
    def mk(bm):
        rings = [[bm.verts.new(p) for p in s] for s in sections]
        n_ = len(sections[0])
        for a_, b_ in zip(rings, rings[1:]):
            for i in range(n_):
                bm.faces.new((a_[i], b_[i], b_[(i + 1) % n_], a_[(i + 1) % n_]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    pm = paint(name + '_paint', color)
    gm = glass_mat(name + '_glass', (0.18, 0.22, 0.25), 0.0); gb = gm.node_tree.nodes['Principled BSDF']; gb.inputs['Transmission Weight'].default_value = 0.0
    gb.inputs['Base Color'].default_value = (0.015, 0.02, 0.025, 1); gb.inputs['Coat Weight'].default_value = 1.0; gb.inputs['Coat Roughness'].default_value = 0.0; gb.inputs['Specular IOR Level'].default_value = 1.0
    gm.surface_render_method = 'DITHERED'
    body = mesh_obj(name + '_body', mk, pm); body.data.materials.append(gm); body.parent = root
    # window faces: greenhouse quads between belt+0.06 and roof-0.05 on the sides, and the screens front/back
    for p in body.data.polygons:
        c = p.center
        if c.z > 0.97 and c.z < 1.38 and abs(p.normal.z) < 0.85: p.material_index = 1
    _smooth(body)
    bm = bmesh.new(); bm.from_mesh(body.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    bm.to_mesh(body.data); bm.free(); _smooth(body)
    sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    wh = []
    tire = rubber(name + '_tire'); rim = chrome(name + '_rim', 0.18, (0.75, 0.75, 0.78))
    for (x, y) in ((1.42, hw - 0.12), (1.42, -hw + 0.12), (-1.42, hw - 0.12), (-1.42, -hw + 0.12)):
        t_ = mesh_obj(name + '_tire', lambda bm_: bmesh.ops.create_cone(bm_, cap_ends=True, segments=32, radius1=0.33, radius2=0.33, depth=0.22), tire)
        t_.location = (x, y, 0.33); t_.rotation_euler = (math.pi / 2, 0, 0); t_.parent = root; _smooth(t_)
        bv = t_.modifiers.new('bev', 'BEVEL'); bv.width = 0.05; bv.segments = 3
        r_ = cylinder(name + '_rim', 0.21, 0.23, (x, y, 0.33), (math.pi / 2, 0, 0), rim, seg=24); r_.parent = root
        wh.append(t_)
    # lights
    hl = flat(name + '_hl', (1.0, 0.97, 0.9), rough=0.1, emit=3.0)
    tl = flat(name + '_tl', (0.9, 0.02, 0.02), rough=0.2, emit=2.0)
    for sg in (1, -1):
        cube(name + '_hl', (0.06, 0.32, 0.09), (2.19, sg * 0.6, 0.66), hl, bevel=0.02).parent = root
        cube(name + '_tl', (0.06, 0.34, 0.08), (-2.22, sg * 0.6, 0.78), tl, bevel=0.02).parent = root
        cube(name + '_mirror', (0.1, 0.16, 0.09), (0.95, sg * (hw + 0.07), 1.0), pm, bevel=0.03).parent = root
    cube(name + '_grille', (0.04, 0.7, 0.14), (2.22, 0, 0.5), flat(name + '_gr', (0.02, 0.02, 0.02), rough=0.4), bevel=0.02).parent = root
    for sg in (1, -1):
        cube(name + '_rail', (1.4, 0.03, 0.025), (-0.3, sg * 0.42, 1.455), chrome(name + '_rl', 0.3, (0.2, 0.2, 0.21)), bevel=0.01).parent = root
    base = [v.co.copy() for v in body.data.vertices]

    def set_dent(depth=0.0, x=0.0, y=0.0, rad=0.12, ring=0.0):
        co = []
        for c in base:
            d = math.hypot(c.x - x, c.y - y)
            dz = 0.0
            if c.z > 1.3 and d < rad * 2.2:
                f = math.exp(-(d / rad) ** 2)
                dz = -depth * f + ring * depth * 0.25 * math.exp(-((d - rad * 1.3) / (rad * 0.4)) ** 2)
            co += [c.x, c.y, c.z + dz]
        body.data.vertices.foreach_set('co', co); body.data.update()
    # windscreen: centre + normal for crack overlays (front screen between x 0.45 and 0.95)
    ws_c = Vector((0.72, 0, 1.25)); ws_n = Vector((0.36 / 0.5, 0, 0.5 / 0.5 * 0.7)).normalized()
    return root, set_dent, {'body': body, 'paint': pm, 'glass': gm, 'ws_c': ws_c, 'ws_n': ws_n}


def crack_lines(name, center, normal, up, r=0.35, n=14, seed=3, width=0.0016):
    """spider-web crack lines lying on a plane (radial cracks + concentric rings); set_crack(k) grows them."""
    rg = random.Random(seed)
    nrm = Vector(normal).normalized(); u = Vector(up); u = (u - nrm * u.dot(nrm)).normalized(); v = nrm.cross(u)
    m = flat(name + '_m', (0.9, 0.95, 1.0), rough=0.1, emit=0.35)
    segs = []
    angs = sorted(rg.uniform(0, 2 * math.pi) for _ in range(n))
    for a in angs:
        p = Vector((0, 0)); d = Vector((math.cos(a), math.sin(a))); L = 0
        rl = r * rg.uniform(0.6, 1.1)
        while L < rl:
            st = rg.uniform(0.025, 0.06); d = Vector((d.x + rg.uniform(-0.25, 0.25), d.y + rg.uniform(-0.25, 0.25))).normalized()
            q = p + d * st; segs.append((p.copy(), q.copy(), L / r)); p = q; L += st
    for ring_r in (0.05, 0.11, 0.19, 0.28):
        for i in range(len(angs)):
            if rg.random() < 0.25: continue
            a0, a1 = angs[i], angs[(i + 1) % len(angs)] + (2 * math.pi if i == len(angs) - 1 else 0)
            rr = ring_r * rg.uniform(0.85, 1.15)
            p0 = Vector((math.cos(a0), math.sin(a0))) * rr; p1 = Vector((math.cos(a1), math.sin(a1))) * rr * rg.uniform(0.9, 1.1)
            mid = (p0 + p1) / 2 * 0.96
            segs.append((p0, mid, ring_r / r + 0.1)); segs.append((mid, p1, ring_r / r + 0.1))
    objs = []
    me = bpy.data.meshes.new(name); o = link(bpy.data.objects.new(name, me)); o.data.materials.append(m)
    C = Vector(center)

    def set_crack(k):
        bm = bmesh.new()
        for (a, b, t0) in segs:
            if k <= t0: continue
            f = min(1.0, (k - t0) / 0.12)
            bb = a + (b - a) * f
            A = C + u * a.x + v * a.y + nrm * 0.004; B = C + u * bb.x + v * bb.y + nrm * 0.004
            side = (B - A).cross(nrm).normalized() * width
            vs = [bm.verts.new(A - side), bm.verts.new(B - side), bm.verts.new(B + side), bm.verts.new(A + side)]
            bm.faces.new(vs)
        bm.to_mesh(me); bm.free(); me.update()
    set_crack(0)
    return o, set_crack


# ---------------------------------------------------------------- bicycle
def bicycle(color=(0.05, 0.75, 0.7), name='bike'):
    """city bike, origin at ground under the bottom bracket, forward +X. Returns root, spin(t, speed)->crank angle, pts"""
    root = bpy.data.objects.new(name, None); link(root)
    fm = paint(name + '_frame', color, metal=0.4, rough=0.3, flake=False)
    blk = flat(name + '_blk', (0.02, 0.02, 0.022), rough=0.45)
    met = chrome(name + '_met', 0.2, (0.78, 0.78, 0.8))
    R = 0.34
    rear = Vector((-0.42, 0, R)); front = Vector((0.62, 0, R)); bb = Vector((0, 0, 0.3))
    seat_top = Vector((-0.14, 0, 0.88)); head_top = Vector((0.5, 0, 0.92)); head_bot = Vector((0.54, 0, 0.74))
    def tube(a, b, r=0.016, m=fm, nm='tube'):
        a, b = Vector(a), Vector(b)
        o = cylinder(f'{name}_{nm}', r, (b - a).length, (a + b) / 2, (0, 0, 0), m, seg=12)
        o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.parent = root; return o
    tube(bb, seat_top, 0.017, nm='seat'); tube(bb, head_bot, 0.02, nm='down'); tube(seat_top + Vector((0.02, 0, -0.05)), head_top - Vector((0, 0, 0.04)), 0.016, nm='top')
    for sg in (1, -1):
        tube(bb + Vector((0, sg * 0.04, 0)), rear + Vector((0, sg * 0.06, 0)), 0.01, nm='chain'); tube(seat_top + Vector((0, 0, -0.06)), rear + Vector((0, sg * 0.06, 0)), 0.01, nm='stay')
        tube(head_bot + Vector((0, sg * 0.05, 0)), front + Vector((0, sg * 0.05, 0)), 0.012, met, 'fork')
    tube(head_bot, head_top, 0.022, nm='head')
    stem = head_top + Vector((-0.03, 0, 0.12))
    tube(head_top, stem, 0.014, met, 'stem')
    bar_l = stem + Vector((-0.1, 0.27, 0.02)); bar_r = stem + Vector((-0.1, -0.27, 0.02))
    tube(bar_l, bar_r, 0.012, met, 'bar')
    tube(bar_l, bar_l + Vector((-0.11, 0, 0)), 0.018, blk, 'gripL'); tube(bar_r, bar_r + Vector((-0.11, 0, 0)), 0.018, blk, 'gripR')
    post = seat_top + Vector((-0.03, 0, 0.1)); tube(seat_top, post, 0.013, met, 'post')
    sad = cube(name + '_saddle', (0.26, 0.14, 0.06), post + Vector((-0.02, 0, 0.03)), flat(name + '_sad', (0.06, 0.035, 0.02), rough=0.5), bevel=0.03); sad.parent = root
    # mudguards
    for c in (rear, front):
        def mkg(bm_, c=c):
            prev = None
            for i in range(15):
                a = math.radians(lerp(20, 160, i / 14))
                p = c + Vector((math.cos(a) * (R + 0.03), 0, math.sin(a) * (R + 0.03)))
                ring = [bm_.verts.new(p + Vector((math.cos(a) * 0.012 * math.cos(q), 0.03 * math.sin(q) * 1.0, math.sin(a) * 0.012 * math.cos(q)))) for q in [math.pi * k / 4 - math.pi / 2 for k in range(5)]]
                if prev:
                    for q in range(4): bm_.faces.new((prev[q], prev[q + 1], ring[q + 1], ring[q]))
                prev = ring
        g = _smooth(mesh_obj(name + '_guard', mkg, fm)); g.parent = root
    wheels = []
    for c in (rear, front):
        wr = bpy.data.objects.new(name + '_wheel', None); link(wr); wr.parent = root; wr.location = c
        t_ = mesh_obj(name + '_tyre', lambda bm_: bmesh.ops.create_cone(bm_, cap_ends=False, segments=48, radius1=R, radius2=R, depth=0.035), blk)
        t_.rotation_euler = (math.pi / 2, 0, 0); t_.parent = wr; _smooth(t_)
        tor = bpy.data.objects.new(name + '_tt', bpy.data.meshes.new(name + '_tt')); link(tor)
        bm_ = bmesh.new()
        for i in range(48):
            a = 2 * math.pi * i / 48
            for q in range(8):
                b_ = 2 * math.pi * q / 8
                rr = R - 0.012 + 0.018 * math.cos(b_)
                bm_.verts.new((math.cos(a) * rr, 0.018 * math.sin(b_), math.sin(a) * rr))
        bm_.verts.ensure_lookup_table()
        for i in range(48):
            for q in range(8):
                a_ = bm_.verts[i * 8 + q]; b2 = bm_.verts[((i + 1) % 48) * 8 + q]; c2 = bm_.verts[((i + 1) % 48) * 8 + (q + 1) % 8]; d2 = bm_.verts[i * 8 + (q + 1) % 8]
                bm_.faces.new((a_, b2, c2, d2))
        bm_.to_mesh(tor.data); bm_.free(); tor.data.materials.append(blk); tor.parent = wr; _smooth(tor)
        bpy.data.objects.remove(t_)
        rimo = mesh_obj(name + '_rim', lambda bm_: bmesh.ops.create_cone(bm_, cap_ends=False, segments=48, radius1=R - 0.03, radius2=R - 0.03, depth=0.02), met)
        rimo.rotation_euler = (math.pi / 2, 0, 0); rimo.parent = wr
        for s_ in range(18):
            a = 2 * math.pi * s_ / 18
            sp = cylinder(name + '_spoke', 0.0012, R - 0.04, (math.cos(a) * (R - 0.04) / 2, 0, math.sin(a) * (R - 0.04) / 2), (0, math.pi / 2 - a, 0), met, seg=4)
            sp.parent = wr
        hub = cylinder(name + '_hub', 0.025, 0.1, (0, 0, 0), (math.pi / 2, 0, 0), met, seg=12); hub.parent = wr
        wheels.append(wr)
    crank = bpy.data.objects.new(name + '_crank', None); link(crank); crank.parent = root; crank.location = bb
    dkm = chrome(name + '_dk', 0.35, (0.12, 0.12, 0.13))
    def mkring(bm_):
        nt = 36; ro, ri = 0.1, 0.075
        outer = []; inner = []
        for i in range(nt * 2):
            a = math.pi * i / nt; r = ro + (0.008 if i % 2 == 0 else 0.0)
            outer.append(bm_.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
            inner.append(bm_.verts.new((math.cos(a) * ri, 0, math.sin(a) * ri)))
        for i in range(nt * 2):
            j = (i + 1) % (nt * 2); bm_.faces.new((outer[i], outer[j], inner[j], inner[i]))
        for k in range(5):
            a = 2 * math.pi * k / 5
            for e in (-1, 1):
                pass
    ring = mesh_obj(name + '_ring', mkring, dkm)
    so = ring.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.005
    ring.location = (0, -0.05, 0); ring.parent = crank
    for k in range(5):
        a = 2 * math.pi * k / 5
        sp = cube(name + '_spider', (0.085, 0.012, 0.014), (math.cos(a) * 0.04, -0.05, math.sin(a) * 0.04), dkm, bevel=0.003)
        sp.rotation_euler = (0, -a, 0); sp.parent = crank
    # chain: loop from the chainring to the rear sprocket
    def mkchain(bm_):
        L = rear - bb; n = 60; pts_ = []
        for i in range(n):
            u = i / n
            if u < 0.5:
                q = u * 2; p = Vector((L.x * q, -0.05, 0.1 + (0.04 - 0.1) * q + L.z * q))
            else:
                q = (u - 0.5) * 2; p = Vector((L.x * (1 - q), -0.05, -0.04 + (-0.1 + 0.04) * (1 - q) + L.z * (1 - q)))
            pts_.append(p)
        rs = []
        for p in pts_:
            rs.append([bm_.verts.new(p + Vector((0, dy, dz))) for dy, dz in ((-0.004, -0.003), (0.004, -0.003), (0.004, 0.003), (-0.004, 0.003))])
        for i in range(n):
            a_, b_ = rs[i], rs[(i + 1) % n]
            for q in range(4): bm_.faces.new((a_[q], a_[(q + 1) % 4], b_[(q + 1) % 4], b_[q]))
    ch = mesh_obj(name + '_chain', mkchain, dkm); ch.parent = root; ch.location = bb
    spr = cylinder(name + '_sprocket', 0.045, 0.01, (rear.x, -0.05, rear.z), (math.pi / 2, 0, 0), dkm, seg=24); spr.parent = root
    pedals = []
    for sg, off in ((1, 0.0), (-1, math.pi)):
        arm = cube(name + '_arm', (0.025, 0.02, 0.17), (0, -sg * 0.085, 0), met, bevel=0.005); arm.parent = crank
        arm.location = (math.sin(off) * 0.085, -sg * 0.085 if False else sg * 0.085, -math.cos(off) * 0.085)
        arm.rotation_euler = (0, -off, 0)
        pd = bpy.data.objects.new(name + f'_pedal{sg}', None); link(pd); pd.parent = crank
        pd.location = (math.sin(off) * 0.17, sg * 0.12, -math.cos(off) * 0.17)
        pb = cube(name + '_pb', (0.1, 0.08, 0.02), (0, 0, 0), blk, bevel=0.005); pb.parent = pd
        pedals.append(pd)
    chain = mesh_obj(name + '_chainline', lambda bm_: None, blk)
    pts = {'bar_l': bar_l + Vector((-0.06, 0, 0)), 'bar_r': bar_r + Vector((-0.06, 0, 0)), 'saddle': post + Vector((-0.04, 0, 0.07)), 'bb': bb}

    def spin(t, speed):
        ang = t * speed / R
        for wr in wheels: wr.rotation_euler = (0, ang, 0)
        ca = ang * 0.55
        crank.rotation_euler = (0, ca, 0)
        for pd in pedals: pd.rotation_euler = (0, -ca, 0)
        return ca

    def pedal(i):
        return pedals[i].matrix_world.translation.copy()
    return root, spin, pedal, pts


# ---------------------------------------------------------------- mosquito
def mosquito(name='mosq'):
    """real-size-proportioned mosquito (body ~1 unit long, scale the root). Forward +X. Returns root, set_m(t, flap 0..1)."""
    root = bpy.data.objects.new(name, None); link(root)
    body_m = bpy.data.materials.new(name + '_body'); body_m.use_nodes = True
    n = body_m.node_tree.nodes; l = body_m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.35; b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Sheen Tint'].default_value = (0.9, 0.9, 1.0, 1)
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
    st = n.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 34; l.new(sep.outputs['X'], st.inputs[0])
    sn = n.new('ShaderNodeMath'); sn.operation = 'SINE'; l.new(st.outputs[0], sn.inputs[0])
    gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.55; l.new(sn.outputs[0], gt.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(gt.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (0.05, 0.04, 0.035, 1); mx.inputs[7].default_value = (0.75, 0.75, 0.72, 1)
    l.new(mx.outputs[2], b.inputs['Base Color'])
    dark = flat(name + '_dark', (0.04, 0.035, 0.03), rough=0.4)
    def ell(nm, c, s, rot=(0, 0, 0), m=body_m):
        o = _smooth(mesh_obj(f'{name}_{nm}', lambda bm_: bmesh.ops.create_uvsphere(bm_, u_segments=20, v_segments=12, radius=1.0), m))
        o.location = c; o.scale = s; o.rotation_euler = rot; o.parent = root; return o
    ell('thorax', (0, 0, 0), (0.16, 0.12, 0.14), m=dark)
    ell('abdomen', (-0.34, 0, -0.03), (0.32, 0.075, 0.07), (0, 0.15, 0))
    ell('head', (0.2, 0, 0.02), (0.07, 0.07, 0.065), m=dark)
    eye = flat(name + '_eye', (0.08, 0.02, 0.02), rough=0.2)
    for sg in (1, -1): ell('eye', (0.22, sg * 0.04, 0.03), (0.04, 0.035, 0.045), m=eye)
    pro = cylinder(name + '_prob', 0.007, 0.36, (0.42, 0, -0.06), (0, math.radians(100), 0), dark, seg=6); pro.parent = root
    for sg in (1, -1):
        an = cylinder(name + '_ant', 0.006, 0.22, (0.32, sg * 0.04, 0.05), (math.radians(sg * 25), math.radians(75), 0), dark, seg=5); an.parent = root
    # legs: three pairs, long and bent
    leg_m = dark
    def leg(base, knee, foot, nm):
        for a, b_ in ((base, knee), (knee, foot)):
            a, b_ = Vector(a), Vector(b_)
            o = cylinder(f'{name}_{nm}', 0.008, (b_ - a).length, (a + b_) / 2, (0, 0, 0), leg_m, seg=5)
            o.rotation_euler = (b_ - a).to_track_quat('Z', 'Y').to_euler(); o.parent = root
    for sg in (1, -1):
        leg((0.06, sg * 0.05, -0.08), (0.32, sg * 0.32, 0.12), (0.62, sg * 0.42, -0.5), f'legF{sg}')
        leg((0.0, sg * 0.06, -0.09), (0.0, sg * 0.42, 0.14), (0.05, sg * 0.66, -0.52), f'legM{sg}')
        leg((-0.06, sg * 0.05, -0.08), (-0.3, sg * 0.36, 0.16), (-0.75, sg * 0.5, -0.45), f'legH{sg}')
    wm = bpy.data.materials.new(name + '_wing'); wm.use_nodes = True
    wb = wm.node_tree.nodes['Principled BSDF']; wb.inputs['Base Color'].default_value = (0.85, 0.9, 1.0, 1)
    wb.inputs['Roughness'].default_value = 0.05; wb.inputs['Alpha'].default_value = 0.28
    wb.inputs['Thin Film Thickness'].default_value = 420; wb.inputs['Thin Film IOR'].default_value = 1.5
    wb.inputs['Coat Weight'].default_value = 0.5
    wm.surface_render_method = 'BLENDED'; wm.use_backface_culling = False
    wings = []
    for sg in (1, -1):
        piv = bpy.data.objects.new(f'{name}_wp{sg}', None); link(piv); piv.parent = root; piv.location = (0.0, sg * 0.06, 0.1)
        def mkw(bm_, sg=sg):
            pts = [(0.0, 0.0), (0.06, 0.1), (0.05, 0.35), (0.0, 0.62), (-0.06, 0.66), (-0.1, 0.5), (-0.09, 0.2), (-0.04, 0.02)]
            vs = [bm_.verts.new((x, sg * y, 0)) for x, y in pts]; bm_.faces.new(vs if sg > 0 else vs[::-1])
        wg = mesh_obj(f'{name}_wing{sg}', mkw, wm); wg.parent = piv
        vein = flat(name + '_vein', (0.3, 0.3, 0.32), rough=0.4)
        for vx in (0.0, -0.05):
            vv = cylinder(f'{name}_vein', 0.003, 0.6, (vx, sg * 0.32, 0.001), (math.pi / 2, 0, 0), vein, seg=4); vv.parent = piv
        wings.append((piv, sg))

    def set_m(t, flap=1.0, rate=60.0):
        for piv, sg in wings:
            a = math.sin(t * rate * 2 * math.pi) * 0.9 * flap
            piv.rotation_euler = (sg * (0.35 + a), -0.15, sg * 0.35 * (1 - flap))
    set_m(0)
    return root, set_m


# ---------------------------------------------------------------- balance, rice, hail, splash
def brass(name='brass'):
    return flat(name, (0.95, 0.68, 0.32), rough=0.22, metal=1.0)


def balance(name='scale'):
    """brass beam balance: base, pillar, beam with two hanging pans. Returns root, set_tilt(a), pan_pt(i) (centre of pan top)"""
    root = bpy.data.objects.new(name, None); link(root)
    bm_ = brass(name + '_br')
    wood = pbr2(name + '_wood', 'wood_table_001', scale=1.0, tint=(0.8, 0.55, 0.4))
    cube(name + '_base', (0.5, 0.22, 0.05), (0, 0, 0.025), wood, bevel=0.01).parent = root
    cylinder(name + '_foot', 0.06, 0.03, (0, 0, 0.065), (0, 0, 0), bm_, seg=32).parent = root
    cylinder(name + '_pillar', 0.012, 0.5, (0, 0, 0.33), (0, 0, 0), bm_, seg=16).parent = root
    knob = mesh_obj(name + '_knob', lambda b: bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=10, radius=0.02), bm_); knob.location = (0, 0, 0.6); knob.parent = root
    beam = bpy.data.objects.new(name + '_beam', None); link(beam); beam.parent = root; beam.location = (0, 0, 0.58)
    cube(name + '_bm', (0.6, 0.012, 0.016), (0, 0, 0), bm_, bevel=0.004).parent = beam
    needle = cube(name + '_needle', (0.006, 0.006, 0.16), (0, 0, 0.08), bm_); needle.parent = beam
    pans = []
    for sg in (1, -1):
        hang = bpy.data.objects.new(f'{name}_hang{sg}', None); link(hang); hang.parent = beam; hang.location = (sg * 0.29, 0, 0)
        for a in range(3):
            ang = 2 * math.pi * a / 3
            p0 = Vector((0, 0, 0)); p1 = Vector((math.cos(ang) * 0.085, math.sin(ang) * 0.085, -0.3))
            o = cylinder(name + '_str', 0.0012, (p1 - p0).length, (p0 + p1) / 2, (0, 0, 0), bm_, seg=4)
            o.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); o.parent = hang
        def mkp(b):
            prev = None
            for i in range(9):
                rr = 0.1 * math.sin(math.pi / 2 * i / 8); zz = -0.3 - 0.025 * math.cos(math.pi / 2 * i / 8)
                ring = [b.verts.new((math.cos(2 * math.pi * q / 32) * rr, math.sin(2 * math.pi * q / 32) * rr, zz)) for q in range(32)]
                if prev:
                    for q in range(32): b.faces.new((prev[q], prev[(q + 1) % 32], ring[(q + 1) % 32], ring[q]))
                prev = ring
        pan = _smooth(mesh_obj(name + '_pan', mkp, bm_)); pan.parent = hang
        so = pan.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.003
        pans.append(hang)

    def set_tilt(a):
        beam.rotation_euler = (0, a, 0)
        for h in pans: h.rotation_euler = (0, -a, 0)

    def pan_pt(i):
        bpy.context.view_layer.update()
        return pans[i].matrix_world @ Vector((0, 0, -0.325))
    return root, set_tilt, pan_pt


def rice_grain(name, loc, rot, s=1.0):
    m = bpy.data.materials.get('rice') or bpy.data.materials.new('rice')
    if not m.use_nodes:
        m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.95, 0.93, 0.86, 1); b.inputs['Roughness'].default_value = 0.45
        b.inputs['Subsurface Weight'].default_value = 0.6; b.inputs['Subsurface Radius'].default_value = (0.5, 0.45, 0.35)
        b.inputs['Subsurface Scale'].default_value = 0.002
    o = _smooth(mesh_obj(name, lambda b: bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=10, radius=1.0), m))
    o.scale = (0.0035 * s, 0.0013 * s, 0.0012 * s); o.location = loc; o.rotation_euler = rot
    return o


def ice_mat(name='ice'):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.92, 0.96, 1.0, 1); b.inputs['Roughness'].default_value = 0.12
    b.inputs['Transmission Weight'].default_value = 0.75; b.inputs['IOR'].default_value = 1.31
    b.inputs['Subsurface Weight'].default_value = 0.35; b.inputs['Subsurface Radius'].default_value = (1, 1, 1); b.inputs['Subsurface Scale'].default_value = 0.01
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp_ = n.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.3; l.new(nz.outputs['Fac'], bp_.inputs['Height']); l.new(bp_.outputs[0], b.inputs['Normal'])
    m.surface_render_method = 'DITHERED'
    try: m.use_raytrace_refraction = True
    except Exception: pass
    return m


def hailstone(name, r, mat, seed=0):
    o = _smooth(mesh_obj(name, lambda b: bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0), mat))
    rg = random.Random(seed)
    off = Vector((rg.random() * 50, rg.random() * 50, rg.random() * 50))
    for v in o.data.vertices:
        v.co *= 1 + 0.18 * noise.noise(v.co * 1.6 + off) + 0.06 * noise.noise(v.co * 5 + off)
    o.scale = (r, r, r)
    return o


def splash_crown(name='crown', mat=None, spikes=18, seed=2):
    """milk-crown splash: a thin flaring wall with spikes tipped by droplets. set_c(k 0..1, scale)"""
    mat = mat or water_mat(name + '_m', glow=0.15)
    rg = random.Random(seed)
    S = spikes * 6
    o = _smooth(mesh_obj(name, lambda b: None, mat))
    beads = []
    for i in range(spikes):
        bd = _smooth(mesh_obj(f'{name}_bead', lambda b: bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=1.0), mat)); bd.parent = o
        beads.append((bd, 2 * math.pi * (i + rg.uniform(-0.2, 0.2)) / spikes, rg.uniform(0.75, 1.25)))
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.06
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2

    def set_c(k):
        k = clamp(k)
        rise = math.sin(math.pi * min(1.0, k * 1.3)) if k < 0.77 else max(0.0, 1 - (k - 0.77) / 0.23) * math.sin(math.pi * 0.999)
        h = 1.0 * math.sin(math.pi * min(1.0, k * 1.25)) ** 0.7
        rad = 0.6 + 1.6 * k ** 0.6
        bm = bmesh.new()
        rings = []
        for j in range(6):
            fz = j / 5
            ring = []
            for i in range(S):
                a = 2 * math.pi * i / S
                sp = 0.5 + 0.5 * math.cos(a * spikes)
                zz = fz * h * (0.75 + 0.45 * sp ** 3 * fz)
                rr = rad * (1 + 0.35 * fz ** 2) + 0.05 * math.sin(a * 3)
                ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, zz)))
            rings.append(ring)
        for a_, b_ in zip(rings, rings[1:]):
            for i in range(S): bm.faces.new((a_[i], a_[(i + 1) % S], b_[(i + 1) % S], b_[i]))
        bm.to_mesh(o.data); bm.free(); o.data.update(); _smooth(o)
        sol.thickness = 0.08 * (1 - 0.6 * k)
        for bd, a, sz in beads:
            rr = rad * 1.35 + 0.15 * k
            lift = h * 1.25 + k * 0.6 * sz - max(0.0, k - 0.6) ** 2 * 3.0
            bd.location = (math.cos(a) * rr * (1 + 0.4 * k), math.sin(a) * rr * (1 + 0.4 * k), lift)
            s_ = 0.09 * sz * (0.3 + 0.7 * min(1.0, k * 3))
            bd.scale = (s_, s_, s_ * (1.4 if k < 0.5 else 1.0))
        o.hide_render = k <= 0.001 or k >= 0.999
        for bd, _, _ in beads: bd.hide_render = o.hide_render
    set_c(0)
    return o, set_c


def burst_droplets(name, n=40, mat=None, seed=4):
    """a cloud of droplets flung outward from a centre: set_b(k, center, R)"""
    mat = mat or water_mat(name + '_m')
    rg = random.Random(seed)
    ds = []
    for i in range(n):
        o = _smooth(mesh_obj(f'{name}{i}', lambda b: bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=1.0), mat))
        d = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 0.6) - 0.4)).normalized()
        ds.append((o, d, rg.uniform(0.6, 1.4), rg.uniform(0.04, 0.12)))

    def set_b(k, center, R):
        for o, d, sp, sz in ds:
            o.hide_render = k <= 0
            o.location = Vector(center) + d * R * (0.6 + 2.2 * k * sp) + Vector((0, 0, -R * 1.5 * k * k))
            s_ = R * sz * (1 - 0.3 * k); o.scale = (s_, s_, s_)
    set_b(0, (0, 0, 0), 1)
    return set_b


# ---------------------------------------------------------------- waterjet + steel
def steel_mat(name='steel'):
    """clean brushed mild-steel plate"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.6, 0.62, 0.65, 1); b.inputs['Metallic'].default_value = 1.0
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 400.0, 2.0)
    l.new(tc.outputs['Object'], mp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8; l.new(mp.outputs[0], nz.inputs['Vector'])
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.18; rr.inputs['To Max'].default_value = 0.38; l.new(nz.outputs['Fac'], rr.inputs['Value'])
    l.new(rr.outputs[0], b.inputs['Roughness'])
    gz = n.new('ShaderNodeTexNoise'); gz.inputs['Scale'].default_value = 6.0; l.new(tc.outputs['Object'], gz.inputs['Vector'])
    gm = n.new('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; l.new(gz.outputs['Fac'], gm.inputs['Factor'])
    gm.inputs[6].default_value = (0.62, 0.64, 0.67, 1); gm.inputs[7].default_value = (0.45, 0.45, 0.46, 1); l.new(gm.outputs[2], b.inputs['Base Color'])
    bp_ = n.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.08; l.new(nz.outputs['Fac'], bp_.inputs['Height']); l.new(bp_.outputs[0], b.inputs['Normal'])
    return m


def waterjet(name='jet'):
    """CNC waterjet cutting head (origin at the nozzle tip, pointing -Z) + the jet stream"""
    root = bpy.data.objects.new(name, None); link(root)
    st = flat(name + '_st', (0.75, 0.76, 0.78), rough=0.25, metal=1.0)
    dk = flat(name + '_dk', (0.08, 0.085, 0.09), rough=0.35, metal=0.8)
    yl = paint(name + '_yl', (0.95, 0.55, 0.02), metal=0.2, rough=0.35, flake=False)
    cylinder(name + '_nozzle', 0.012, 0.06, (0, 0, 0.03), (0, 0, 0), dk, seg=24).parent = root
    cone = mesh_obj(name + '_cone', lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=32, radius1=0.012, radius2=0.032, depth=0.07), st)
    cone.location = (0, 0, 0.095); cone.parent = root; _smooth(cone)
    cylinder(name + '_body', 0.035, 0.22, (0, 0, 0.24), (0, 0, 0), st, seg=32).parent = root
    cylinder(name + '_ring1', 0.042, 0.03, (0, 0, 0.16), (0, 0, 0), dk, seg=32).parent = root
    cylinder(name + '_ring2', 0.042, 0.03, (0, 0, 0.33), (0, 0, 0), dk, seg=32).parent = root
    cube(name + '_valve', (0.12, 0.09, 0.12), (0, 0, 0.42), yl, bevel=0.015).parent = root
    hose = cylinder(name + '_hose', 0.015, 0.6, (0.12, 0, 0.62), (0, math.radians(-25), 0), dk, seg=16); hose.parent = root
    cube(name + '_carriage', (0.3, 0.18, 0.22), (0, 0.0, 0.6), yl, bevel=0.02).parent = root
    jm = bpy.data.materials.new(name + '_jet'); jm.use_nodes = True
    b = jm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.85, 0.95, 1.0, 1); b.inputs['Roughness'].default_value = 0.05
    b.inputs['Transmission Weight'].default_value = 0.6
    b.inputs['Emission Color'].default_value = (0.75, 0.92, 1.0, 1); b.inputs['Emission Strength'].default_value = 3.0
    jm.surface_render_method = 'DITHERED'
    stream = cylinder(name + '_stream', 0.0018, 1.0, (0, 0, -0.5), (0, 0, 0), jm, seg=12); stream.parent = root
    return root, stream


def mist(name, n=400, seed=7, emit=1.2):
    """fine glowing mist/abrasive spray points (move with set_mist)"""
    from uw import _point_cloud
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.9, 0.96, 1.0, 1)
    b.inputs['Emission Color'].default_value = (0.9, 0.96, 1.0, 1); b.inputs['Emission Strength'].default_value = emit
    b.inputs['Alpha'].default_value = 0.5; m.surface_render_method = 'BLENDED'
    o = _point_cloud(name, n, (0.0003, 0.0011), m, seed)
    rg = random.Random(seed)
    base = [(rg.gauss(0, 1), rg.gauss(0, 1), rg.random(), rg.random()) for _ in range(n)]

    def set_mist(t, center, spread=0.12, up=0.08, on=1.0):
        co = []
        for (a, b_, ph, sp) in base:
            k = (ph + t * (1.5 + sp)) % 1.0
            r = spread * k * (0.3 + sp)
            co += [center[0] + a * r, center[1] + b_ * r * 0.6, center[2] + up * math.sin(math.pi * k) * (0.5 + sp) * on - 0.03 * k]
        o.data.vertices.foreach_set('co', co); o.data.update()
        o.hide_render = on <= 0
    return o, set_mist
