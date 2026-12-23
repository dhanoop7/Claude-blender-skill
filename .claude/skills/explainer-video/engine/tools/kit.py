"""Shared kit: cast, expressions, posing, text, props, sets. Pop palette, Eiffel Tower, Paris, hotel salon, cast, period props."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
from lib import *
from chip import area, point, spot, glow, metal, gloss, bm_obj, sphere, cyl, box, lathe, instances, hide, curl, only_arm, NODES, node, setup as _setup, void
import people as PP
from paths import font_path

BLUE = (0.045, 0.19, 1.0)
LIME = (0.005, 0.62, 0.03)
GOLDC = (1.0, 0.6, 0.12)
REDC = (0.85, 0.03, 0.03)
CREAM = (0.86, 0.78, 0.62)
REF = REF_DIR + '/'

def look(samples=32, exposure=0.0, th=1.0, gl=0.35, lk='AgX - Punchy'):
    return _setup(samples=samples, exposure=exposure, glare_th=th, glare_str=gl, look=lk)


def pop(t, t0, d=0.28, over=1.7):
    """0->1 with overshoot (back ease)"""
    x = clamp((t - t0) / d)
    if x <= 0: return 0.0
    x -= 1
    return 1 + (over + 1) * x ** 3 + over * x ** 2


def swing(t, t0, amp=0.5, f=1.6, dec=1.6):
    u = max(0.0, t - t0); return amp * math.exp(-dec * u) * math.cos(2 * math.pi * f * u)


# ---------------------------------------------------------------- materials
def mat_noise(name, c0, c1, rough=0.6, scale=6.0, bump=0.2, metal_=0.0, dist=0.01, detail=6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1)
    r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.65
    l.new(nz.outputs['Fac'], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal_
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = dist
    l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    NODES[(m.name, 'bsdf')] = b; NODES[(m.name, 'ramp')] = r
    return m


def wood(name='wood', c0=(0.10, 0.035, 0.012), c1=(0.26, 0.10, 0.035), rough=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 14, 14)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Distortion'].default_value = 0.8
    l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1)
    r.color_ramp.elements[0].position = 0.3; r.color_ramp.elements[1].position = 0.7
    l.new(nz.outputs['Fac'], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 0.5; b.inputs['Coat Roughness'].default_value = 0.08
    return m


def image_card(name, path, w, h, emit=0.0, alpha=True, thick=0.0):
    """upright card in the XZ plane facing -Y, textured with an image (alpha clipped)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path, check_existing=True); im.extension = 'CLIP'
    l.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.75; b.inputs['Specular IOR Level'].default_value = 0.2
    if emit: l.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    if alpha:
        l.new(im.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'DITHERED'
    def f(bm):
        uv = bm.loops.layers.uv.new()
        vs = [bm.verts.new((x * w, 0, z * h)) for x, z in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        fc = bm.faces.new(vs)
        for lp, c in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    return bm_obj(name, f, m)


def text3d(body, size=0.2, font='black', mat=None, ext=0.02, bevel=0.0, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), parent=None, align='CENTER', spacing=1.0, line=1.0):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = body; c.size = size; c.extrude = ext; c.bevel_depth = bevel; c.bevel_resolution = 2
    c.font = bpy.data.fonts.load(font_path(font), check_existing=True)
    c.align_x = align; c.align_y = 'CENTER'; c.space_character = spacing; c.space_line = line
    o = bpy.data.objects.new('txt', c); link(o)
    if mat: c.materials.append(mat)
    o.location = Vector(loc); o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def empty(name='e', loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = Vector(loc); return e


def strut(bm, a, b, r):
    """square beam from a to b"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-6: return
    d /= L; up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    x = d.cross(up).normalized() * r; y = d.cross(x).normalized() * r
    vs = [bm.verts.new(p + sx * x + sy * y) for p in (a, b) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        j = (i + 1) % 4; bm.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))
    bm.faces.new(vs[3::-1]); bm.faces.new(vs[4:])


# ---------------------------------------------------------------- Eiffel Tower (300 m mapped to height H, origin at base centre)
def iron(name='iron', rust=0.0):
    """tower iron with a controllable rust amount: node(m,'rust').outputs[0] 0..1"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 9
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    v = n.new('ShaderNodeValue'); v.outputs[0].default_value = rust
    mr = n.new('ShaderNodeMath'); mr.operation = 'ADD'; l.new(nz.outputs['Fac'], mr.inputs[0]); l.new(v.outputs[0], mr.inputs[1])
    st = n.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.95; st.inputs['From Max'].default_value = 1.1; l.new(mr.outputs[0], st.inputs['Value'])
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 40; n2.inputs['Detail'].default_value = 6; l.new(tc.outputs['Object'], n2.inputs['Vector'])
    rr = n.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color = (0.16, 0.03, 0.006, 1); rr.color_ramp.elements[1].color = (0.75, 0.2, 0.03, 1)
    l.new(n2.outputs['Fac'], rr.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(st.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (0.27, 0.15, 0.085, 1)
    l.new(rr.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color'])
    rg = n.new('ShaderNodeMapRange'); l.new(st.outputs[0], rg.inputs['Value']); rg.inputs['To Min'].default_value = 0.38; rg.inputs['To Max'].default_value = 0.95
    l.new(rg.outputs[0], b.inputs['Roughness'])
    mt = n.new('ShaderNodeMapRange'); l.new(st.outputs[0], mt.inputs['Value']); mt.inputs['To Min'].default_value = 0.55; mt.inputs['To Max'].default_value = 0.0
    l.new(mt.outputs[0], b.inputs['Metallic'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; bp.inputs['Distance'].default_value = 0.01; l.new(n2.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    NODES[(m.name, 'rust')] = v; NODES[(m.name, 'bsdf')] = b
    return m


def _prof(z):
    """outer half-width of the tower at height z metres"""
    return kf(z, [(0, 62.0), (28, 46.0), (57, 33.0), (85, 24.5), (115, 18.0), (150, 12.6), (190, 8.8), (230, 6.2), (276, 4.2), (300, 3.0)], ease=lambda u: u)


def _leg(z):
    """leg width"""
    return kf(z, [(0, 25.0), (57, 16.0), (115, 11.0), (150, 9.5), (190, 8.8)], ease=lambda u: u)


def eiffel(H=3.0, mat=None, name='eiffel', detail=1.0, split=False):
    """returns the tower as one object, or a list of chunks (for the scrap collapse) when split"""
    S = H / 324.0; mat = mat or iron(name + '_iron')
    parts = []   # list of lists of (a, b, r)
    plates = []  # (centre, size)
    def seg(lst, a, b, r): lst.append((Vector(a) * S, Vector(b) * S, r * S))
    lv = [0, 10, 20, 30, 39, 48, 57, 67, 77, 87, 97, 106, 115]
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        for i, (z0, z1) in enumerate(zip(lv, lv[1:])):
            lst = []
            def cor(z):
                o = _prof(z); w = _leg(z); return [Vector((sx * (o - u * w), sy * (o - v * w), z)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
            c0, c1 = cor(z0), cor(z1)
            for k in range(4):
                j = (k + 1) % 4
                seg(lst, c0[k], c1[k], 1.15); seg(lst, c1[k], c1[j], 0.6)
                m0, m1 = (c0[k] + c0[j]) / 2, (c1[k] + c1[j]) / 2
                seg(lst, c0[k], m1, 0.42); seg(lst, c0[j], m1, 0.42); seg(lst, m0, c1[k], 0.42); seg(lst, m0, c1[j], 0.42)
                seg(lst, (c0[k] + c1[k]) / 2, (c0[j] + c1[j]) / 2, 0.35)
            parts.append(lst)
        plates.append(((sx * (62 - 12.5) * S, sy * (62 - 12.5) * S, 1.5 * S), (30 * S, 30 * S, 5 * S)))
    # upper shaft
    z = 115.0; ups = []
    while z < 276: ups.append(z); z += lerp(9.5, 6.0, (z - 115) / 160)
    ups.append(276)
    grp = []
    for i, (z0, z1) in enumerate(zip(ups, ups[1:])):
        p0, p1 = _prof(z0), _prof(z1); lst = []
        q0 = [Vector((a * p0, b * p0, z0)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        q1 = [Vector((a * p1, b * p1, z1)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for k in range(4):
            j = (k + 1) % 4
            seg(lst, q0[k], q1[k], 1.0); seg(lst, q1[k], q1[j], 0.5)
            for f0, f1 in ((0, 0.36), (0.64, 1.0)) if z0 < 190 else ((0, 1.0),):
                a0, b0 = q0[k].lerp(q0[j], f0), q0[k].lerp(q0[j], f1); a1, b1 = q1[k].lerp(q1[j], f0), q1[k].lerp(q1[j], f1)
                seg(lst, a0, b1, 0.36); seg(lst, b0, a1, 0.36)
                if f0 > 0: seg(lst, a0, a1, 0.6)
                if f1 < 1: seg(lst, b0, b1, 0.6)
        grp += lst
        if len(grp) > 90: parts.append(grp); grp = []
    if grp: parts.append(grp)
    # arches between the legs
    for side in range(4):
        R = Matrix.Rotation(side * math.pi / 2, 3, 'Z'); lst = []; N = 22
        def ap(i, rad):
            a = math.pi * i / N; x = math.cos(a) * rad; zz = math.sin(a) * rad * 1.02 + 2
            y = -_prof(max(0, zz)) + 1.0; return R @ Vector((x, y, zz))
        for i in range(N):
            seg(lst, ap(i, 37), ap(i + 1, 37), 0.75); seg(lst, ap(i, 41.5), ap(i + 1, 41.5), 0.75)
            seg(lst, ap(i, 37), ap(i + 1, 41.5), 0.32); seg(lst, ap(i, 41.5), ap(i + 1, 37), 0.32)
        parts.append(lst)
        # parapet lattice of both platforms
        for zz, hw in ((57, 35.5), (115, 20.5)):
            l2 = []; n_ = 26 if zz == 57 else 16
            for i in range(n_):
                x0, x1 = -hw + 2 * hw * i / n_, -hw + 2 * hw * (i + 1) / n_
                a, b, c_, d_ = [R @ Vector(q) for q in ((x0, -hw, zz - 4), (x1, -hw, zz - 4), (x0, -hw, zz + 2.5), (x1, -hw, zz + 2.5))]
                seg(l2, a, d_, 0.3); seg(l2, b, c_, 0.3); seg(l2, c_, d_, 0.5); seg(l2, a, b, 0.5)
            parts.append(l2)
    plates += [((0, 0, 58 * S), (70 * S, 70 * S, 2.2 * S)), ((0, 0, 116 * S), (41 * S, 41 * S, 2.0 * S)), ((0, 0, 277 * S), (14 * S, 14 * S, 3 * S)), ((0, 0, 283 * S), (9 * S, 9 * S, 9 * S)),
               ((0, 0, 291 * S), (5 * S, 5 * S, 8 * S))]
    parts.append([(Vector((0, 0, 290 * S)), Vector((0, 0, 324 * S)), 0.8 * S), (Vector((0, 0, 295 * S)), Vector((0, 0, 305 * S)), 1.8 * S)])
    def build(lsts, pls, nm):
        def f(bm):
            for lst in lsts:
                for a, b, r in lst: strut(bm, a, b, r)
            for c, sz in pls:
                g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=sz, verts=g['verts']); bmesh.ops.translate(bm, vec=c, verts=g['verts'])
        return bm_obj(nm, f, mat)
    if not split: return build(parts, plates, name)
    out = [build([p], [], f'{name}_{i}') for i, p in enumerate(parts)] + [build([], [p], f'{name}_p{i}') for i, p in enumerate(plates)]
    for o in out:   # origin to centre of mass
        c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
        o.data.transform(Matrix.Translation(-c)); o.location = c
    return out


def tag(txt='FOR\nSALE', w=0.5, h=0.32, color=None, tcol=(0.005, 0.005, 0.005), font='black', tsize=None, dy=0.011):
    """price tag hanging from its string hole; root empty at the string's top; local -Z hangs down, faces -Y"""
    root = empty('tag')
    m = gloss('tagm', color or LIME, 0.45); r = h * 0.28
    def f(bm):
        pts = [(-h / 2 + r * 0.9, 0), (h / 2 - r * 0.9, 0), (h / 2, -r), (h / 2, -w), (-h / 2, -w), (-h / 2, -r)]
        a = [bm.verts.new((x, -0.008, z)) for x, z in pts]; b = [bm.verts.new((x, 0.008, z)) for x, z in pts]
        bm.faces.new(a[::-1]); bm.faces.new(b)
        for i in range(6): j = (i + 1) % 6; bm.faces.new((a[i], a[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    body = bm_obj('tagbody', f, m); body.parent = root; body.location = (0, 0, -0.16)
    ho = cyl('hole', h * 0.05, 0.02, (0, 0, -0.16 - r * 0.55), gloss('holem', (0.01, 0.01, 0.01), 0.5), seg=20, rot=(math.pi / 2, 0, 0)); ho.parent = root
    t = text3d(txt, tsize or h * 0.36, font, gloss('tagt', tcol, 0.5), ext=0.003, loc=(0, -dy, -0.16 - w * 0.58), parent=root, line=0.85)
    st = rope('string', [(0, 0, 0), (0.004, 0, -0.08), (0, 0, -0.16 - r * 0.5)], r=0.005, mat=gloss('strm', (0.01, 0.01, 0.01), 0.7)); st.parent = root
    return root


def stamp_text(txt, size=0.5, color=REDC, w=None):
    """rubber-stamp style framed word in the XZ plane facing -Y"""
    root = empty('stamp'); m = gloss('stm', color, 0.5); NODES[('stm', 'bsdf')].inputs['Emission Color'].default_value = (*color, 1); NODES[('stm', 'bsdf')].inputs['Emission Strength'].default_value = 0.35
    t = text3d(txt, size, 'impact', m, ext=0.012, parent=root, spacing=1.08)
    bpy.context.view_layer.update(); W_ = w or t.dimensions.x + size * 0.5; Hh = size * 1.15; th = size * 0.09
    for a, b in (((-W_ / 2, Hh / 2), (W_ / 2, Hh / 2)), ((-W_ / 2, -Hh / 2), (W_ / 2, -Hh / 2)), ((-W_ / 2, -Hh / 2), (-W_ / 2, Hh / 2)), ((W_ / 2, -Hh / 2), (W_ / 2, Hh / 2))):
        o = box('sf', (abs(a[0] - b[0]) + th, 0.024, abs(a[1] - b[1]) + th), ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), m); o.parent = root
    return root


# ---------------------------------------------------------------- worlds / Paris
def grad_world(top, bottom, horizon=None, strength=1.0, z0=-0.1, z1=0.6):
    sc = bpy.context.scene; w = bpy.data.worlds.new('grad'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1; l.new(sep.outputs['Z'], mr.inputs['Value'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*bottom, 1); e[1].color = (*top, 1)
    if horizon: x = e.new(0.3); x.color = (*horizon, 1)
    l.new(mr.outputs[0], r.inputs[0])
    # soft painted clouds
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 1.5, 6); l.new(tc.outputs['Generated'], mp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 7; l.new(mp.outputs[0], nz.inputs['Vector'])
    cm = n.new('ShaderNodeMapRange'); cm.inputs['From Min'].default_value = 0.5; cm.inputs['From Max'].default_value = 0.75; cm.inputs['To Max'].default_value = 0.55; l.new(nz.outputs['Fac'], cm.inputs['Value'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(cm.outputs[0], mx.inputs['Factor']); l.new(r.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (*(horizon or top), 1)
    l.new(mx.outputs[2], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = strength
    return n['Background'], mp


def facade_mat(name='haus', wall=(0.78, 0.66, 0.48), lit=0.35):
    """Haussmann facade: cream stone, rows of tall windows, some lit (object coords in metres)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], s.inputs[0])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; l.new(s.outputs['X'], ad.inputs[0]); l.new(s.outputs['Y'], ad.inputs[1])
    def cell(sock, size, lo, hi):
        d = n.new('ShaderNodeMath'); d.operation = 'DIVIDE'; l.new(sock, d.inputs[0]); d.inputs[1].default_value = size
        f = n.new('ShaderNodeMath'); f.operation = 'FRACT'; l.new(d.outputs[0], f.inputs[0]); fl = n.new('ShaderNodeMath'); fl.operation = 'FLOOR'; l.new(d.outputs[0], fl.inputs[0])
        a = n.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; l.new(f.outputs[0], a.inputs[0]); a.inputs[1].default_value = lo
        c = n.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; l.new(f.outputs[0], c.inputs[0]); c.inputs[1].default_value = hi
        p = n.new('ShaderNodeMath'); p.operation = 'MULTIPLY'; l.new(a.outputs[0], p.inputs[0]); l.new(c.outputs[0], p.inputs[1]); return p.outputs[0], fl.outputs[0]
    wx, ix = cell(ad.outputs[0], 3.2, 0.3, 0.7); wz, iz = cell(s.outputs['Z'], 3.6, 0.15, 0.8)
    win = n.new('ShaderNodeMath'); win.operation = 'MULTIPLY'; l.new(wx, win.inputs[0]); l.new(wz, win.inputs[1])
    cb = n.new('ShaderNodeCombineXYZ'); l.new(ix, cb.inputs[0]); l.new(iz, cb.inputs[1]); wn = n.new('ShaderNodeTexWhiteNoise'); l.new(cb.outputs[0], wn.inputs['Vector'])
    on = n.new('ShaderNodeMath'); on.operation = 'LESS_THAN'; l.new(wn.outputs['Value'], on.inputs[0]); on.inputs[1].default_value = lit
    em = n.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; l.new(on.outputs[0], em.inputs[0]); l.new(win.outputs[0], em.inputs[1])
    es = n.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; l.new(em.outputs[0], es.inputs[0]); es.inputs[1].default_value = 3.0
    l.new(es.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.22, 1)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(win.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (*wall, 1); mx.inputs[7].default_value = (0.04, 0.06, 0.09, 1)
    l.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6
    return m


def paris(tower_h=300.0, seed=3, rust=0.0, lit=0.35, near=170):
    """metres. Tower at the origin, lawn toward -Y, tree rows, Haussmann blocks around and behind."""
    rg = random.Random(seed)
    im = iron('towerm', rust); T = eiffel(324, im, 'tower')
    plane('ground', 3000, 3000, (0, 0, -0.05), mat_noise('gr', (0.30, 0.24, 0.16), (0.42, 0.34, 0.24), 0.95, 0.05, 0.1))
    gm = mat_noise('lawn', (0.05, 0.16, 0.02), (0.12, 0.28, 0.04), 0.95, 0.6, 0.3)
    for y in range(6): box('lawn', (46, 70, 0.3), (0, -130 - y * 82, 0.1), gm)
    lm = mat_noise('leaf', (0.03, 0.10, 0.015), (0.14, 0.26, 0.04), 0.9, 1.2, 0.8, dist=0.4)
    tm = gloss('trunk', (0.09, 0.05, 0.03), 0.9)
    pts, sc_, tr = [], [], []
    for sx in (-1, 1):
        for row in (34, 43, 52):
            for k in range(52):
                y = -95 - k * 9.5; p = Vector((sx * (row + rg.uniform(-1, 1)), y, 9 + rg.uniform(-1, 1)))
                for q in range(3): pts.append(p + Vector((rg.uniform(-2, 2), rg.uniform(-2, 2), rg.uniform(-1.5, 2.5)))); sc_.append(rg.uniform(2.4, 4.0))
                tr.append(Vector((p.x, p.y, 3)))
    def leafy(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        r2 = random.Random(4)
        for v in bm.verts: v.co *= r2.uniform(0.82, 1.15)
    instances('trees', pts, leafy, lm, scales=sc_)
    instances('trunks', tr, lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=0.35, radius2=0.25, depth=7), tm)
    fm = [facade_mat(f'haus{i}', w, lit) for i, w in enumerate(((0.80, 0.68, 0.5), (0.72, 0.58, 0.42), (0.85, 0.76, 0.6)))]
    rm = metal('zinc', (0.25, 0.30, 0.38), 0.45)
    def blk(x, y, w, d, h):
        box('b', (w, d, h), (x, y, h / 2), rg.choice(fm))
        def f(bm):
            a = [bm.verts.new((u * w / 2, v * d / 2, 0)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b = [bm.verts.new((u * (w / 2 - 3), v * (d / 2 - 3), 6)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
            bm.faces.new(b)
        bm_obj('roof', f, rm).location = (x, y, h)
        for _ in range(3): box('ch', (2, 1.2, 4), (x + rg.uniform(-w / 3, w / 3), y + rg.uniform(-d / 4, d / 4), h + 7.5), tm)
    for sx in (-1, 1):
        for k in range(9): blk(sx * rg.uniform(82, 95), -120 - k * 48, 34, 44, rg.uniform(17, 24))
    for k in range(80):
        a = rg.uniform(0.04, 0.96) * math.pi; r = rg.uniform(near, 900)
        blk(math.cos(a) * r, math.sin(a) * r * 0.9 + 40, rg.uniform(26, 48), rg.uniform(26, 40), rg.uniform(15, 25))
    return T, im


def dusk(strength=1.0):
    bg = grad_world((0.06, 0.12, 0.42), (0.95, 0.42, 0.16), (1.0, 0.5, 0.28), strength)
    s = sun(5.0, 14, 60, (1.0, 0.58, 0.3), 1.5); s.rotation_euler = (math.radians(74), 0, math.radians(52))
    f = sun(1.2, 40, 0, (0.45, 0.6, 1.0), 30); f.rotation_euler = (math.radians(50), 0, math.radians(-40))
    return bg


# ---------------------------------------------------------------- hotel salon (Hotel de Crillon feel)
def salon(table=True, chairs=0, wall=(0.03, 0.16, 0.15), w=7.0, d=6.0, h=3.4, floor=True):
    wm = mat_noise('wallp', tuple(c * 0.8 for c in wall), wall, 0.55, 3.0, 0.05); gm = metal('gilt', (0.95, 0.6, 0.2), 0.28); cm = gloss('creamp', (0.8, 0.72, 0.58), 0.4)
    box('wallB', (w, 0.1, h), (0, d / 2, h / 2), wm)
    for s in (-1, 1): box('wallS', (0.1, d, h), (s * w / 2, 0, h / 2), wm)
    box('ceil', (w, d, 0.1), (0, 0, h + 0.05), cm)
    if floor:
        plane('parq', w, d, (0, 0, 0), wood('parquet', (0.09, 0.03, 0.01), (0.22, 0.085, 0.03), 0.18))
        box('rug', (3.6, 2.6, 0.012), (0, 0, 0.006), mat_noise('rugm', (0.28, 0.01, 0.015), (0.42, 0.02, 0.03), 0.95, 12, 0.3))
    y = d / 2 - 0.06
    def frame(cx, cz, fw, fh, yy=y, t=0.035):
        for a, b in (((cx - fw / 2, cz), (t, fh)), ((cx + fw / 2, cz), (t, fh)), ((cx, cz - fh / 2), (fw + t, t)), ((cx, cz + fh / 2), (fw + t, t))):
            box('mould', (b[0], 0.035, b[1]), (a[0], yy, a[1]), gm, bevel=0.008)
    box('wains', (w, 0.06, 0.9), (0, d / 2 - 0.07, 0.45), cm); box('rail', (w, 0.09, 0.05), (0, d / 2 - 0.08, 0.92), gm); box('corn', (w, 0.16, 0.16), (0, d / 2 - 0.1, h - 0.1), cm)
    for x in (-2.75, 2.75): frame(x, 1.95, 1.0, 1.7)
    # central tall window with the Paris night and red curtains
    wg = glow('wing', (0.02, 0.07, 0.36), 0.30); box('winp', (1.9, 0.02, 2.5), (0, y - 0.0, 1.75), wg); frame(0, 1.75, 1.95, 2.55, y - 0.03, 0.06)
    for x in (-0.33, 0.33): box('mul', (0.03, 0.03, 2.5), (x * 1.0, y - 0.03, 1.75), cm)
    for z in (1.1, 1.75, 2.4): box('mul', (1.9, 0.03, 0.03), (0, y - 0.03, z), cm)
    cu = gloss('curt', (0.42, 0.012, 0.02), 0.7); NODES[('curt', 'bsdf')].inputs['Sheen Weight'].default_value = 0.6
    for s in (-1, 1):
        def f(bm):
            N = 60; a = []
            for i in range(N + 1):
                u = i / N; x = s * (0.85 + u * 0.75); yy = y - 0.16 + 0.05 * math.sin(u * 40); a.append((bm.verts.new((x, yy, 0.02)), bm.verts.new((x, yy, 3.1))))
            for p, q in zip(a, a[1:]): bm.faces.new((p[0], q[0], q[1], p[1]))
        bm_obj('curtain', f, cu, True)
    box('pelm', (3.5, 0.25, 0.22), (0, y - 0.14, 3.08), gm, bevel=0.03)
    # wall sconces + chandelier
    lm = glow('bulb', (1.0, 0.7, 0.35), 14)
    for x in (-1.95, 1.95):
        cyl('sc', 0.03, 0.2, (x, y - 0.08, 1.95), gm)
        for k in (-1, 1): sphere('b', 0.035, (x + k * 0.09, y - 0.14, 2.12), lm); cyl('cdl', 0.014, 0.1, (x + k * 0.09, y - 0.14, 2.04), cm)
        point((x, y - 0.35, 2.15), 28, (1.0, 0.65, 0.35), 0.1)
    return {'gilt': gm, 'cream': cm, 'bulb': lm}


def chandelier(loc, gm, lm, cm, r=0.5):
    x, y, z = loc; cyl('cst', 0.015, 0.7, (x, y, z + 0.35), gm); lathe('cbody', [(0.0, -0.16), (0.05, -0.13), (0.03, -0.06), (0.08, 0), (0.03, 0.08), (0.02, 0.2)], gm).location = loc
    for ring, (rr, n_, dz) in enumerate(((r, 10, 0.0), (r * 0.55, 6, 0.18))):
        for i in range(n_):
            a = 2 * math.pi * i / n_; p = Vector((x + rr * math.cos(a), y + rr * math.sin(a), z + dz))
            rope('arm', [(x, y, z + dz - 0.02), tuple(Vector((x, y, z + dz - 0.1)).lerp(p, 0.55)), tuple(p)], 0.009, gm)
            cyl('cd', 0.013, 0.09, p + Vector((0, 0, 0.045)), cm); sphere('fl', 0.026, p + Vector((0, 0, 0.115)), lm)
    point((x, y, z - 0.25), 110, (1.0, 0.72, 0.42), 0.35)


def round_table(loc=(0, 0, 0), r=0.75, h=0.75, cloth=True):
    x, y, z = loc
    if cloth:
        m = gloss('cloth', (0.9, 0.86, 0.78), 0.8)
        def f(bm):
            N = 96; rings = []
            for rr, zz, wv in ((0.001, h, 0), (r * 0.6, h, 0), (r, h, 0), (r + 0.02, h - 0.02, 0), (r + 0.05, h - 0.3, 0.03), (r + 0.09, 0.08, 0.06)):
                rings.append([bm.verts.new(((rr + wv * math.sin(i / N * 2 * math.pi * 14)) * math.cos(2 * math.pi * i / N), (rr + wv * math.sin(i / N * 2 * math.pi * 14)) * math.sin(2 * math.pi * i / N), zz)) for i in range(N)])
            for a, b in zip(rings, rings[1:]):
                for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], b[i], b[j], a[j]))
        o = bm_obj('tcloth', f, m, True)
    else:
        o = cyl('ttop', r, 0.04, (0, 0, 0), wood('tabw'), 96); o.data.transform(Matrix.Translation((0, 0, h - 0.02)))
    o.location = (x, y, z); return o


def chair(loc, yaw, seat=(0.45, 0.02, 0.03)):
    root = empty('chair', loc); root.rotation_euler = (0, 0, yaw)
    gm = bpy.data.materials.get('gilt') or metal('gilt', (0.95, 0.6, 0.2), 0.28); vm = bpy.data.materials.get('velv') or gloss('velv', seat, 0.8)
    ps = [box('cs', (0.48, 0.46, 0.09), (0, 0, 0.44), vm, 0.03), box('cb', (0.42, 0.06, 0.5), (0, 0.24, 0.82), vm, 0.03), box('cf', (0.5, 0.045, 0.58), (0, 0.265, 0.82), gm, 0.02)]
    for a in (-1, 1):
        for b in (-1, 1): ps.append(cyl('cl', 0.02, 0.42, (a * 0.2, b * 0.19, 0.21), gm, 12))
    for p in ps: p.parent = root
    return root


# ---------------------------------------------------------------- props
def note_mat(name='franc', col=(0.42, 0.62, 0.40)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 3
    l.new(tc.outputs['Object'], wv.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[c * 0.55 for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * 1.35) for c in col], 1)
    l.new(wv.outputs['Fac'], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7
    return m


def note_edge():
    return bpy.data.materials.get('nedge') or mat_noise('nedge', (0.55, 0.56, 0.42), (0.85, 0.84, 0.7), 0.85, 120, 0.4)


def bundle(loc=(0, 0, 0), rot=0.0, w=0.17, d=0.09, h=0.022, nm=None):
    """strapped stack of banknotes"""
    root = empty('bundle', loc); root.rotation_euler = (0, 0, rot)
    nm = nm or bpy.data.materials.get('franc') or note_mat(); st = bpy.data.materials.get('strap') or gloss('strap', (0.9, 0.82, 0.6), 0.6)
    a = box('bn', (w, d, h), (0, 0, h / 2), note_edge()); t = box('bt', (w * 0.995, d * 0.995, 0.0012), (0, 0, h + 0.0005), nm)
    p = cyl('bo', d * 0.3, 0.0006, (0, 0, h + 0.0014), bpy.data.materials.get('noteo') or gloss('noteo', (0.16, 0.3, 0.2), 0.7), 32)
    s = box('bs', (w * 0.17, d * 1.02, h * 1.1), (w * 0.28, 0, h / 2), st)
    for o in (a, t, p, s): o.parent = root
    return root


def bills(n, seed=1, mat=None, w=0.17, d=0.085, name='bills'):
    """flying notes: one mesh; upd(fn) where fn(i)->(pos, Matrix3, scale)"""
    mat = mat or bpy.data.materials.get('franc') or note_mat()
    def f(bm):
        for i in range(n):
            vs = [bm.verts.new((0, 0, 0)) for _ in range(6)]
            bm.faces.new((vs[0], vs[1], vs[4], vs[3])); bm.faces.new((vs[1], vs[2], vs[5], vs[4]))
    o = bm_obj(name, f, mat, True)
    import numpy as np
    base = [Vector((x, y, z)) for y in (-d / 2, d / 2) for x, z in ((-w / 2, 0), (0, d * 0.16), (w / 2, 0))]
    def upd(fn):
        co = np.zeros((n, 6, 3), np.float32)
        for i in range(n):
            p, R, s = fn(i)
            for k, q in enumerate(base): v = Vector(p) + (R @ q) * s; co[i, k] = v
        o.data.vertices.foreach_set('co', co.reshape(-1)); o.data.update()
    return o, upd


def suitcase(w=0.62, d=0.4, h=0.16, col=(0.20, 0.07, 0.025), cash=True):
    """open-able leather suitcase lying flat; returns (root, lid) lid.rotation_euler.x = -angle opens (hinge at +Y)"""
    lm = mat_noise('leather', tuple(c * 0.7 for c in col), col, 0.42, 30, 0.35, dist=0.002); br = metal('brassc', (0.9, 0.6, 0.22), 0.25); li = gloss('lining', (0.5, 0.03, 0.04), 0.8)
    root = empty('case'); t = 0.012
    def tray(parent, hh, flip=1):
        z = flip * hh / 2; ps = [box('cb', (w, d, t), (0, 0, -hh / 2 + t / 2) if flip > 0 else (0, 0, hh / 2 - t / 2), lm, 0.004)]
        ps += [box('cs', (w, t, hh), (0, s * (d / 2 - t / 2), 0), lm, 0.004) for s in (-1, 1)] + [box('cs', (t, d, hh), (s * (w / 2 - t / 2), 0, 0), lm, 0.004) for s in (-1, 1)]
        ps.append(box('li', (w - 2 * t, d - 2 * t, 0.004), (0, 0, (-hh / 2 + t + 0.002) if flip > 0 else (hh / 2 - t - 0.002)), li))
        ps += [box('cc', (0.05, 0.05, hh * 1.04), (a * (w / 2 - 0.02), b * (d / 2 - 0.02), 0), br, 0.012) for a in (-1, 1) for b in (-1, 1)]
        for p in ps: p.parent = parent; p.location = p.location + Vector((0, 0, hh / 2))
    base = empty('cbase'); base.parent = root; tray(base, h * 0.62)
    hinge = empty('hinge', (0, d / 2, h * 0.62)); hinge.parent = root; lid = empty('lid', (0, -d / 2, 0)); lid.parent = hinge; tray(lid, h * 0.38, -1)
    for x in (-0.17, 0.17): o = box('lock', (0.05, 0.012, 0.05), (x, -d / 2 - 0.006, h * 0.62), br, 0.004); o.parent = root
    hd = rope('handle', [(-0.07, -d / 2 - 0.002, h * 0.5), (-0.06, -d / 2 - 0.04, h * 0.5), (0.06, -d / 2 - 0.04, h * 0.5), (0.07, -d / 2 - 0.002, h * 0.5)], 0.011, lm); hd.parent = root
    if cash:
        for ix in range(3):
            for iy in range(3):
                for iz in range(3):
                    o = bundle((-0.19 + ix * 0.19, -0.12 + iy * 0.12, 0.018 + iz * 0.0265), random.Random(ix * 9 + iy * 3 + iz).uniform(-0.06, 0.06), h=0.025); o.parent = root
    return root, hinge


def telephone(loc=(0, 0, 0), s=1.0):
    """1920s candlestick phone"""
    root = empty('phone', loc); bk = gloss('bake', (0.008, 0.008, 0.009), 0.12, coat=1.0); br = bpy.data.materials.get('brassp') or metal('brassp', (0.95, 0.62, 0.22), 0.18)
    a = lathe('pbase', [(0.0, 0), (0.075, 0), (0.078, 0.012), (0.06, 0.028), (0.025, 0.04), (0.017, 0.06), (0.015, 0.24), (0.022, 0.25), (0.0, 0.262)], bk); b = cyl('pd', 0.04, 0.012, (0, -0.052, 0.036), br, rot=(math.radians(62), 0, 0))
    mp = lathe('pm', [(0.012, 0), (0.018, 0.02), (0.02, 0.04), (0.036, 0.075), (0.037, 0.078), (0.016, 0.05)], bk); mp.rotation_euler = (math.radians(72), 0, 0); mp.location = (0, -0.005, 0.27)
    hk = rope('hook', [(0.012, 0, 0.2), (0.05, 0, 0.205), (0.07, -0.01, 0.215)], 0.005, br)
    ear = empty('ear', (0.068, 0, 0.20)); e1 = lathe('e1', [(0.0, -0.09), (0.012, -0.088), (0.013, 0.02), (0.018, 0.045), (0.034, 0.07), (0.034, 0.078), (0.0, 0.07)], bk); e1.parent = ear; r1 = cyl('er', 0.0145, 0.012, (0, 0, 0.01), br); r1.parent = ear
    for o in (a, b, mp, hk, ear): o.parent = root
    root.scale = (s, s, s); return root, ear


def fedora(mat=None, band=None, loc=(0, 0, 0), s=1.0):
    """stand-alone lathe+dent fedora prop, brim radius ~0.16, origin at brim centre"""
    mat = mat or gloss('felt', (0.02, 0.022, 0.03), 0.85); band = band or gloss('hband', (0.004, 0.004, 0.005), 0.4)
    def f(bm):
        N = 72; prof = [(0.095, 0.004), (0.165, 0.012), (0.168, 0.018), (0.165, 0.02), (0.097, 0.012), (0.094, 0.05), (0.088, 0.105), (0.075, 0.128), (0.04, 0.122), (0.0005, 0.112)]; rs = []
        for r, z in prof:
            ring = []
            for i in range(N):
                a = 2 * math.pi * i / N; x, y = r * math.cos(a) * 0.9, r * math.sin(a) * 1.12; zz = z
                if z > 0.09: zz -= 0.028 * math.exp(-(x / 0.028) ** 2); x *= 1 - 0.25 * smooth(max(0, -y) / 0.1)
                if 0.1 < r and z < 0.03: zz += 0.018 * (abs(math.cos(a)) ** 3) - (0.012 if y < 0 else -0.01) * abs(math.sin(a))
                ring.append(bm.verts.new((x, y, zz)))
            rs.append(ring)
        for a, b in zip(rs, rs[1:]):
            for i in range(N): j = (i + 1) % N; bm.faces.new((a[i], a[j], b[j], b[i]))
    o = bm_obj('fedora', f, mat, True); o.modifiers.new('s', 'SUBSURF').render_levels = 1
    b = cyl('hb', 1.0, 0.026, (0, 0, 0.028), band, 64, cap=False); b.scale = (0.097 * 0.9, 0.097 * 1.12, 1); b.parent = o
    o.location = Vector(loc); o.scale = (s, s, s); return o


def paper_sheet(w=0.42, h=0.6, loc=(0, 0, 0), col=(0.88, 0.8, 0.62), name='paper'):
    """flat sheet on XY facing +Z. Children text: use ptext(sheet, ...)"""
    o = box(name, (w, h, 0.0015), loc, bpy.data.materials.get('paperm') or mat_noise('paperm', tuple(c * 0.9 for c in col), col, 0.8, 8, 0.06)); return o


def ptext(sheet, body, size, x=0, y=0, font='times', col=(0.02, 0.015, 0.01), align='CENTER', line=1.0):
    m = bpy.data.materials.get(f'ink{col}') or gloss(f'ink{col}', col, 0.7)
    return text3d(body, size, font, m, ext=0.0002, loc=(x, y, 0.0014), rot=(0, 0, 0), parent=sheet, align=align, line=line)


def pline(sheet, x, y, w, h=0.002, col=(0.02, 0.015, 0.01)):
    m = bpy.data.materials.get(f'ink{col}') or gloss(f'ink{col}', col, 0.7)
    o = box('pl', (w, h, 0.0005), (x, y, 0.0011), m); o.parent = sheet; return o


def confetti(n=120, seed=2, cols=(LIME, GOLDC, BLUE, REDC)):
    ms = [gloss(f'cf{i}', c, 0.35) for i, c in enumerate(cols)]; rg = random.Random(seed); out = []
    for i in range(n):
        o = box('cf', (0.02, 0.012, 0.0008), (0, 0, 0), ms[i % len(ms)]); out.append((o, Vector((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(0.4, 1.6))), rg.uniform(4, 11), rg.uniform(0, 6)))
    def upd(u, origin, spread=1.0, g=1.6):
        for o, v, w_, ph in out:
            o.hide_render = u <= 0
            if u > 0: k = (1 - math.exp(-2.2 * u)) / 2.2; o.location = Vector(origin) + v * k * 1.8 * spread - Vector((0, 0, g * 0.25 * u * u)); o.rotation_euler = (w_ * u + ph, w_ * 0.7 * u, ph)
    return upd


# ---------------------------------------------------------------- cast
WHITE_SKIN = (0.56, 0.30, 0.18)


def _tint(o, col, rough=None, keep_light=False):
    """multiply the clothes/hair diffuse by a colour"""
    for mt in o.data.materials:
        nt = mt.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        if b.inputs['Base Color'].links:
            src = b.inputs['Base Color'].links[0].from_socket
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            mx.inputs[7].default_value = (*col, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value = (*col, 1)
        if rough is not None: b.inputs['Roughness'].default_value = rough


def actor(seed=0, male=True, suit='male_elegantsuit01', suit_col=(1, 1, 1), hat=None, hat_col=(1, 1, 1), hair='short02', age=0.6, weight=0.5, tone=WHITE_SKIN, race=None,
          brows='eyebrow001', muscle=0.5, height=0.55, shoes='shoes01', shape=None, hair_col=(0.05, 0.035, 0.025), lips=None):
    w = human_eu(seed, male, tone, hair, brows, suit, shoes, age, weight, muscle, height, shape)
    if w.get('hair'): _tint(w['hair'], hair_col, 0.4)
    if w.get('brows'): _tint(w['brows'], tuple(c * 0.6 for c in hair_col), 0.6)
    if w.get('shoes'): _tint(w['shoes'], (0.06, 0.04, 0.04), 0.3)
    PP.finish_face(w, tone, lips=lips or (tone[0] * 0.92, tone[1] * 0.62, tone[2] * 0.62))
    if hat:
        w['hat'] = PP._asset(w['body'], f'clothes/{hat}/{hat}.mhclo', 'Clothes')
        for mo in w['hat'].modifiers:
            if mo.type == 'ARMATURE': mo.object = w['rig']
        _tint(w['hat'], hat_col, 0.85)
        if w.get('hair'):   # cut the hair under the hat
            bpy.context.view_layer.update(); hm = w['hat'].matrix_world; zs = sorted((hm @ v.co).z for v in w['hat'].data.vertices); cut = zs[len(zs) // 6]
            me = w['hair'].data; M = w['hair'].matrix_world; bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if (M @ v.co).z > cut + 0.004], context='VERTS'); bm.to_mesh(me); bm.free()
    if w.get('suit') and suit_col != (1, 1, 1): _tint(w['suit'], suit_col)
    add_ik(w); return w


def human_eu(seed, male, tone, hair, brows, suit, shoes, age, weight, muscle, height, shape=None):
    HS = PP._HS()
    macro = {"gender": 1.0 if male else 0.0, "age": age, "muscle": muscle, "weight": weight, "proportions": 0.6, "height": height, "cupsize": 0.5, "firmness": 0.5,
             "race": {"african": 0.0, "asian": 0.0, "caucasian": 1.0}}
    body = HS.create_human(macro_detail_dict=macro); HS.set_character_skin(None, body, skin_type="LAYERED")
    if shape: add_shapes(body, shape)
    rig = HS.add_builtin_rig(body, "default")
    for mt in body.data.materials:
        for nd in mt.node_tree.nodes:
            if nd.type == 'GROUP' and nd.node_tree and nd.node_tree.name == 'MpfbSkinMasterColor':
                nd.inputs['SkinColor'].default_value = (*tone, 1); nd.inputs['SkinOverride'].default_value = 1.0
    w = {'rig': rig, 'body': body, 'parts': []}
    for k, rel, kd in (('eyes', 'eyes/high-poly/high-poly.mhclo', 'Eyes'), ('brows', f'eyebrows/{brows}/{brows}.mhclo', 'Eyebrows'), ('lashes', 'eyelashes/eyelashes01/eyelashes01.mhclo', 'Eyelashes'),
                       ('teeth', 'teeth/teeth_base/teeth_base.mhclo', 'Teeth'), ('hair', hair and f'hair/{hair}/{hair}.mhclo', 'Hair'), ('suit', suit and f'clothes/{suit}/{suit}.mhclo', 'Clothes'),
                       ('shoes', shoes and f'clothes/{shoes}/{shoes}.mhclo', 'Clothes')):
        if rel: w[k] = PP._asset(body, rel, kd)
        o = w.get(k)
        if o:
            for mo in o.modifiers:
                if mo.type == 'ARMATURE': mo.object = rig
    return w


def face(w, smile=0.0, brow=0.0, jaw=0.0, blink=0.0, frown=0.0):
    """rough facial expression on the default rig face bones (call after pose)"""
    pb = w['rig'].pose.bones
    def R(n_, x=0, y=0, z=0, loc=None):
        b = pb.get(n_)
        if b: b.rotation_mode = 'XYZ'; b.rotation_euler = (x, y, z); b.location = loc or (0, 0, 0)
    R('jaw', jaw * 0.35)
    return R


# ---------------------------------------------------------------- real facial expressions (FACS-like MakeHuman units)
EU = {'smile': ['mouth-corner-puller'], 'smirk': ['mouth-part-later'], 'open': ['mouth-open'], 'sad': ['mouth-depression'], 'press': ['mouth-compression'], 'purse': ['mouth-protusion'],
      'up': ['eyebrows-left-up', 'eyebrows-right-up'], 'inner': ['eyebrows-left-inner-up', 'eyebrows-right-inner-up'], 'angry': ['eyebrows-left-down', 'eyebrows-right-down'],
      'browL': ['eyebrows-left-up'], 'wide': ['eye-left-opened-up', 'eye-right-opened-up'], 'slit': ['eye-left-slit', 'eye-right-slit'], 'blink': ['eye-left-closure', 'eye-right-closure'],
      'sneer': ['nose-left-elevation', 'nose-right-elevation'], 'winkL': ['eye-left-closure']}


def _tdir():
    import bl_ext.user_default.mpfb as mp
    return os.path.join(os.path.dirname(mp.__file__), 'data', 'targets')


def add_shapes(body, shape):
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    for k, v in shape.items():
        for s in (('l-', 'r-') if '*' in k else ('',)):
            rel = k.replace('*', s); TS.load_target(body, os.path.join(_tdir(), *(rel + '.target.gz').split('/')), weight=v)


def add_expr(w, names):
    """load expression shape keys (value 0) and transfer them to brows / lashes"""
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    from mathutils import kdtree
    import numpy as np
    body = w['body']; w['ex'] = {}; kb = body.data.shape_keys
    n = len(body.data.vertices); base = np.empty(n * 3, np.float32); body.data.vertices.foreach_get('co', base)
    if kb: kb.key_blocks[0].data.foreach_get('co', base)
    base = base.reshape(-1, 3); mix = base.copy()
    if kb:
        for k in kb.key_blocks[1:]:
            c = np.empty(n * 3, np.float32); k.data.foreach_get('co', c); mix += (c.reshape(-1, 3) - base) * k.value
    bi = body.vertex_groups['body'].index
    isb = [any(g.group == bi and g.weight > 0.5 for g in v.groups) for v in body.data.vertices]
    kd = kdtree.KDTree(n)
    for i in range(n):
        if isb[i]: kd.insert(mix[i], i)
    kd.balance(); near = {}
    for part in ('brows', 'lashes'):
        o = w.get(part)
        if o:
            M = body.matrix_world.inverted() @ o.matrix_world
            near[part] = [kd.find_n(M @ v.co, 4) for v in o.data.vertices]
            if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    for nm in names:
        for u in EU[nm]:
            if u in w['ex']: continue
            sk = TS.load_target(body, os.path.join(_tdir(), 'expression', 'units', 'caucasian', u + '.target.gz'), weight=0.0, name='x_' + u)
            ks = [sk]; sk.slider_min = -1; sk.slider_max = 1.6
            c = np.empty(n * 3, np.float32); sk.data.foreach_get('co', c); dl = c.reshape(-1, 3) - base
            for part, nb in near.items():
                o = w[part]; k2 = o.shape_key_add(name='x_' + u, from_mix=False); k2.slider_min = -1; k2.slider_max = 1.6; k2.value = 0
                for i, lst in enumerate(nb): k2.data[i].co = o.data.vertices[i].co + Vector(sum(dl[j] for _, j, _ in lst) / len(lst))
                ks.append(k2)
            w['ex'][u] = ks


def expr(w, **kw):
    """set expression weights, e.g. expr(p, smile=.8, up=.4)"""
    tot = {}
    for nm, v in kw.items():
        for u in EU[nm]: tot[u] = tot.get(u, 0) + v
    for u, ks in w['ex'].items():
        for k in ks: k.value = tot.get(u, 0.0)


def blinks(t, seed=0.0, every=2.7):
    u = (t + seed) % every; return max(0.0, 1 - abs(u - 0.1) / 0.085) if u < 0.2 else 0.0


ALL = ('smile', 'smirk', 'open', 'sad', 'press', 'up', 'inner', 'angry', 'wide', 'slit', 'blink')


def lustig(hat=True, seed=1, ex=ALL):
    p = actor(seed, hat='fedora01' if hat else None, hat_col=(0.16, 0.17, 0.22), hair='short02' if not hat else 'short02', age=0.66, weight=0.5, brows='eyebrow001',
              shape={'head/head-rectangular': 0.5, 'chin/chin-width-incr': 0.35, 'chin/chin-prominent-incr': 0.3, 'nose/nose-scale-vert-incr': 0.25, 'nose/nose-hump-incr': 0.25, 'cheek/*cheek-inner-decr': 0.3})
    add_expr(p, ex); return p


def poisson(seed=2, ex=ALL):
    p = actor(seed, suit_col=(0.62, 0.36, 0.2), age=0.6, weight=0.66, hair='short04', height=0.42, hair_col=(0.32, 0.15, 0.06),
              shape={'head/head-round': 0.8, 'nose/nose-volume-incr': 0.5, 'chin/chin-height-decr': 0.4, 'eyes/*eye-scale-incr': 0.4, 'cheek/*cheek-volume-incr': 0.5})
    add_expr(p, ex); glasses(p); return p


def wife(seed=3, ex=ALL):
    p = actor(seed, male=False, suit='female_elegantsuit01', hair='ponytail01', age=0.6, weight=0.42, height=0.5, brows='eyebrow010', hair_col=(0.5, 0.2, 0.08), lips=(0.5, 0.02, 0.03))
    add_expr(p, ex); return p


def capone(seed=4, ex=ALL):
    p = actor(seed, hat='fedora_cocked', hat_col=(1.9, 1.75, 1.5), age=0.64, weight=0.98, hair='short02', muscle=0.6, brows='eyebrow001', suit_col=(0.55, 0.62, 1.0),
              shape={'head/head-round': 0.9, 'head/head-fat-incr': 0.9, 'nose/nose-volume-incr': 0.6, 'cheek/*cheek-volume-incr': 0.8, 'mouth/mouth-scale-horiz-incr': 0.4})
    add_expr(p, ex); return p


def glasses(w, col=(0.95, 0.65, 0.25)):
    bpy.context.view_layer.update(); body = w['body']
    s = body.matrix_world; gl = body.vertex_groups
    def cen(g):
        gi = gl[g].index; q = [v.co for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices] if False else None
        kb = body.data.shape_keys.key_blocks; acc = Vector(); c = 0
        for v in body.data.vertices:
            if any(x.group == gi and x.weight > .5 for x in v.groups):
                p = kb[0].data[v.index].co.copy()
                for k in kb[1:]:
                    if k.value: p += (k.data[v.index].co - kb[0].data[v.index].co) * k.value
                acc += p; c += 1
        return s @ (acc / c)
    L, R = cen('helper-l-eye'), cen('helper-r-eye'); gm = metal('specs', col, 0.2); ob = []
    for e, sg in ((L, 1), (R, -1)):
        c = e + Vector((sg * 0.002, -0.026, -0.003)); pts = [tuple(c + Vector((math.cos(a) * 0.0225, 0, math.sin(a) * 0.0215))) for a in [2 * math.pi * i / 36 for i in range(37)]]
        ob.append(rope('rim', pts, 0.0012, gm)); ob.append(rope('temple', [tuple(c + Vector((sg * 0.0225, 0, 0.004))), tuple(c + Vector((sg * 0.040, 0.012, 0.006))), tuple(c + Vector((sg * 0.046, 0.085, 0.004)))], 0.0012, gm))
    ob.append(rope('bridge', [tuple(L + Vector((-0.0205, -0.026, 0))), tuple((L + R) / 2 + Vector((0, -0.030, 0.004))), tuple(R + Vector((0.0205, -0.026, 0)))], 0.0012, gm))
    for o in ob: PP._attach(o, w['rig'], 'head')


def sit(w, pos, yaw, hands=None, lean=0.0, head=(0, 0), seat=0.47, spread=0.14):
    """seated pose: hips on a chair of height `seat`"""
    pos = Vector(pos); R = Matrix.Rotation(yaw, 3, 'Z'); f = R @ Vector((0, -1, 0)); s = R @ Vector((1, 0, 0)); cr = 0.93 - seat - 0.06
    feet = {'L': pos + f * 0.42 + s * spread + Vector((0, 0, 0.09)), 'R': pos + f * 0.42 - s * spread + Vector((0, 0, 0.09))}
    pose(w, pos=pos, yaw=yaw, lean=lean, head=head, hands=hands, feet=feet, crouch=cr)


def eyes(w, x=0.0, z=0.0):
    """gaze: x>0 looks up, z>0 looks to the character's left (degrees)"""
    for s_ in 'LR':
        b = w['rig'].pose.bones.get(f'eye.{s_}')
        if b: b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(-x), 0, math.radians(z))


REG = {}


class _S: pass


def shot(name, a, b):
    def d(fn):
        o = _S(); o.START, o.END, o.build, o.TRACK = a, b, fn, {}; REG[name] = o; return fn
    return d


def rays(color=(0.03, 0.12, 0.85), c2=(0.10, 0.30, 1.0), n=14, r=12.0, y=3.0, z=1.3, emit=0.75):
    """rotating sunburst backdrop facing -Y"""
    m1, m2 = glow('ray1', color, emit), glow('ray2', c2, emit)
    def f(bm):
        c = bm.verts.new((0, 0, 0)); p = [bm.verts.new((r * math.cos(a), 0, r * math.sin(a))) for a in [2 * math.pi * i / (2 * n) for i in range(2 * n)]]
        for i in range(2 * n): fc = bm.faces.new((c, p[i], p[(i + 1) % (2 * n)])); fc.material_index = i % 2
    o = bm_obj('rays', f, m1); o.data.materials.append(m2); o.location = (0, y, z); return o


def walk(w, pos, yaw, phase, stride=0.6, hands=None, lean=0.05, head=(0, 0), swing_=0.26, bob=0.02):
    R = Matrix.Rotation(yaw, 3, 'Z'); f = R @ Vector((0, -1, 0)); s = R @ Vector((1, 0, 0)); pos = Vector(pos)
    feet = walk_feet(pos, f, s, phase, stride, 0.1); b = bob * math.sin(phase * 4 * math.pi)
    k = math.sin(2 * math.pi * phase + math.pi / 2)
    H = {'L': pos + s * 0.30 + f * (-swing_ * k + 0.04) + Vector((0, 0, 0.84 + 0.04 * abs(k))), 'R': pos - s * 0.30 + f * (swing_ * k + 0.04) + Vector((0, 0, 0.84 + 0.04 * abs(k)))}
    if hands: H.update(hands)
    pose(w, pos=pos + Vector((0, 0, b - 0.02)), yaw=yaw, lean=lean, head=head, hands=H, feet=feet, crouch=0.03, elbows_out=0.1)


def cinema(key=(-2, -3, 3), tgt=(0, 0, 1.4), ke=220, kc=(1, 0.82, 0.62), rim=(2.2, 2.0, 2.6), re=260, rc=(0.35, 0.6, 1.0), fill=(2.5, -2.5, 1.6), fe=50, fc=(0.55, 0.7, 1.0), size=1.4):
    return area(key, tgt, ke, size, kc), area(rim, tgt, re, 1.0, rc), area(fill, tgt, fe, 2.5, fc)


def dealer(i):
    r = random.Random(40 + i)
    cfg = [dict(hair='short02', suit_col=(0.45, 0.5, 0.7), weight=0.75, shape={'head/head-square': 0.6}), dict(hair=None, suit_col=(1, 1, 1), weight=0.9, shape={'head/head-round': 0.7}),
           dict(hair='short01', suit_col=(0.5, 0.65, 0.45), weight=0.4, shape={'head/head-oval': 0.8, 'nose/nose-scale-vert-incr': 0.5}), dict(hat='fedora01', hat_col=(0.5, 0.35, 0.22), suit_col=(0.7, 0.45, 0.3), weight=0.6),
           dict(hair='short02', suit_col=(0.6, 0.6, 0.65), weight=0.5, shape={'head/head-triangular': 0.6}), dict(hat='fedora_cocked', hat_col=(0.3, 0.32, 0.4), suit_col=(0.8, 0.8, 0.8), weight=0.8)][i % 6]
    return actor(40 + i, age=r.uniform(0.6, 0.78), height=r.uniform(0.4, 0.65), hair_col=r.choice(((0.05, 0.035, 0.025), (0.2, 0.1, 0.05), (0.4, 0.4, 0.4))), **cfg)
