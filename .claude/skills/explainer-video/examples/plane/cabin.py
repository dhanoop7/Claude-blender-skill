"""Cabin window pieces: a cream sidewall panel with a deep window reveal whose outline morphs from a rounded window
(corner radius r) to a sharp square, the outer pane, and a red crack that grows from a corner.
Panel lies in the XZ plane at y=0, cabin side is -Y, the sky is +Y."""
import bpy, bmesh, math, random
from mathutils import Vector
from lib import *


def plastic_mat(name='cabin_plastic', color=(0.72, 0.7, 0.66)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = 0.42
    b.inputs['Coat Weight'].default_value = 0.15
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 2
    tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.06
    l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m


def pane_mat(name='pane', tint=(0.92, 0.96, 1.0), fog=0.0):
    """thin clear acrylic: mostly transparent with fresnel reflections; fog>0 makes it milky"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']
    n.remove(n['Principled BSDF'])
    tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
    fr = n.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.49
    mx = n.new('ShaderNodeMixShader'); l.new(fr.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2])
    fg = n.new('ShaderNodeBsdfDiffuse'); fg.inputs[0].default_value = (0.9, 0.93, 0.95, 1)
    mf = n.new('ShaderNodeMixShader'); mf.inputs[0].default_value = fog
    l.new(mx.outputs[0], mf.inputs[1]); l.new(fg.outputs[0], mf.inputs[2]); l.new(mf.outputs[0], out.inputs['Surface'])
    m['fog'] = mf.name
    m.use_backface_culling = False
    return m


def rrect(w, h, r, n=10):
    """rounded-rect outline (counter-clockwise, starting top-right), corner radius r (0 -> sharp)"""
    r = max(0.0005, min(r, w / 2 - 1e-4, h / 2 - 1e-4))
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for s in range(n + 1):
            a = math.radians(a0 + 90 * s / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def window_mesh(me, w, h, r, panel=(1.3, 1.5), depth=0.11, taper=0.82, bevel=0.035, outer_pad=0.05):
    """sidewall panel (y=0) with a soft bevelled reveal tunnel going +Y to the pane opening"""
    bm = bmesh.new()
    PW, PH = panel
    # rings: panel border -> surround lip -> bevel -> tunnel end
    rings = []
    def ring(sx, sy, y, rr):
        return [bm.verts.new((x, y, z)) for x, z in rrect(sx, sy, rr)]
    outer = ring(PW, PH, 0.0, 0.0001)
    lip = ring(w + 2 * (outer_pad + bevel), h + 2 * (outer_pad + bevel), -0.006, r + outer_pad + bevel)
    b0 = ring(w + 2 * bevel, h + 2 * bevel, -0.004, r + bevel)
    b1 = ring(w + bevel * 0.6, h + bevel * 0.6, 0.02, r + bevel * 0.3)
    t1 = ring(w * taper, h * taper, depth, r * taper)
    rings = [outer, lip, b0, b1, t1]
    for a, b in zip(rings, rings[1:]):
        m = len(a)
        for k in range(m):
            bm.faces.new((a[k], a[(k + 1) % m], b[(k + 1) % m], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    me.update()


def pane_mesh(me, w, h, r, y):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, z in rrect(w, h, r)]
    bm.faces.new(vs)
    bm.to_mesh(me); bm.free(); me.update()


class Window:
    """morphable cabin window; call .set(w, h, r) per frame"""
    def __init__(self, name='win', panel=(1.3, 1.5), depth=0.11, taper=0.82, plastic=None, pane=None):
        self.panel, self.depth, self.taper = panel, depth, taper
        self.wall = link(bpy.data.objects.new(name, bpy.data.meshes.new(name)))
        self.wall.data.materials.append(plastic or plastic_mat())
        self.pane = link(bpy.data.objects.new(name + '_pane', bpy.data.meshes.new(name + '_pane')))
        self.pane.data.materials.append(pane or pane_mat())
        self.pane.visible_shadow = False
        self.key = None

    def set(self, w, h, r):
        k = (round(w, 5), round(h, 5), round(r, 5))
        if k == self.key: return
        self.key = k
        for o, fn in ((self.wall, lambda me: window_mesh(me, w, h, r, self.panel, self.depth, self.taper)),
                      (self.pane, lambda me: pane_mesh(me, w * self.taper * 1.02, h * self.taper * 1.02, r * self.taper, self.depth - 0.004))):
            old = o.data; me = bpy.data.meshes.new(old.name); fn(me)
            for mt in old.materials: me.materials.append(mt)
            o.data = me; bpy.data.meshes.remove(old)


def crack_paths(start, out_dir, seed=3, n=5, length=0.55, step=0.018):
    """branching jagged crack polylines in the XZ plane from a corner point, heading roughly along out_dir"""
    r = random.Random(seed)
    paths = []
    base = math.atan2(out_dir[1], out_dir[0])
    for i in range(n):
        a = base + r.uniform(-0.75, 0.75) * (0.3 if i == 0 else 1.0)
        L = length * (1.0 if i == 0 else r.uniform(0.25, 0.7))
        p = Vector((start[0], start[1])); pts = [p.copy()]
        d = 0.0
        while d < L:
            a += r.gauss(0, 0.32)
            a = base + max(-1.2, min(1.2, a - base))
            p = p + Vector((math.cos(a), math.sin(a))) * step * r.uniform(0.6, 1.4)
            pts.append(p.copy()); d += step
        paths.append(pts)
    return paths


def crack_obj(name, paths, y, mat, width=0.0016):
    """curves for every crack path; grow with set_crack(objs, k) (bevel_factor_end per path)"""
    objs = []
    for i, pts in enumerate(paths):
        cu = bpy.data.curves.new(f'{name}{i}', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = width * (1.0 if i == 0 else 0.7); cu.bevel_resolution = 1; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for pp, q in zip(sp.points, pts): pp.co = (q[0], y, q[1], 1)
        cu.bevel_factor_mapping_end = 'SPLINE'
        o = link(bpy.data.objects.new(f'{name}{i}', cu)); cu.materials.append(mat)
        o['delay'] = 0.0 if i == 0 else 0.12 + 0.18 * i / len(paths)
        objs.append(o)
    return objs


def set_crack(objs, k):
    for o in objs:
        kk = clamp((k - o['delay']) / max(1e-3, 1 - o['delay']))
        o.data.bevel_factor_end = max(0.0, kk)
        o.hide_render = kk <= 0.002
