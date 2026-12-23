"""47.8-56.0 Time-lapse: layers stack on the chip - carving, coating, fine metal lines appearing. Then an extreme zoom:
tiny glowing fins sit next to a single human hair that looks like a giant log."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *
from chip import *
from s07_euv import pattern_mat

START, END = 47.8, 56.0
CUT = 52.3
TRACK = {}
NL = 9
LT = 0.05


def hair_mat():
    m = bpy.data.materials.new('hair'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.22, 0.12, 0.06, 1); b.inputs['Roughness'].default_value = 0.35
    b.inputs['Subsurface Weight'].default_value = 0.3; b.inputs['Subsurface Radius'].default_value = (0.4, 0.2, 0.1)
    b.inputs['Coat Weight'].default_value = 0.6
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 0.22); l.new(tc.outputs['Object'], mp.inputs[0])
    vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 3.2
    l.new(mp.outputs[0], vo.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.08
    l.new(vo.outputs['Distance'], mr.inputs['Value'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.7; bump.inputs['Distance'].default_value = 0.6
    l.new(mr.outputs[0], bump.inputs['Height']); l.new(bump.outputs[0], b.inputs['Normal'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.12, 0.06, 0.03, 1); ramp.color_ramp.elements[1].color = (0.35, 0.2, 0.1, 1)
    l.new(nz.outputs['Fac'], ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs['Base Color'])
    return m


def build():
    setup(samples=40, exposure=-0.3, glare_th=0.75, glare_str=0.6)
    void()
    rg = random.Random(9)
    # ---------------- A: stacking layers on a die block
    sub_m = metal('substrate', (0.35, 0.36, 0.4), 0.25, film=200)
    base = box('die', (1.0, 1.0, 0.2), (0, 0, 0.1), sub_m, bevel=0.005)
    cols = [CYAN, GOLD, VIOLET, CYAN, (0.2, 1.0, 0.6), GOLD, VIOLET, CYAN, GOLD]
    layers = []
    for i in range(NL):
        if i in (5, 7):  # metal line layers: many thin gold strips
            mm = metal(f'metal{i}', (0.85, 0.5, 0.12), 0.38); bb = node(mm, 'bsdf'); bb.inputs['Emission Color'].default_value = (1.0, 0.55, 0.12, 1); bb.inputs['Emission Strength'].default_value = 2.0
            def f(bm, i=i):
                for j in range(26):
                    x = -0.48 + j * 0.0385
                    g = bmesh.ops.create_cube(bm, size=1.0)
                    bmesh.ops.scale(bm, vec=(0.018, 0.98, LT * 0.8), verts=g['verts'])
                    bmesh.ops.translate(bm, vec=(x, 0, 0), verts=g['verts'])
                if i == 7:
                    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Z'), verts=bm.verts)
            o = bm_obj(f'layer{i}', f, mm)
        else:
            pm = pattern_mat(f'lay{i}', cols[i])
            node(pm, 'sweep').outputs[0].default_value = 5.0
            NODES[(pm.name, 'gain')].inputs[1].default_value = 7.0
            for nd in pm.node_tree.nodes:
                if nd.type == 'TEX_NOISE': nd.inputs['Scale'].default_value = 2.6 + 0.3 * i
            b = node(pm, 'sweep')
            o = box(f'layer{i}', (1.0, 1.0, LT), (0, 0, 0), pm)
            bs = pm.node_tree.nodes['Principled BSDF']
            bs.inputs['Base Color'].default_value = (0.05, 0.055, 0.06, 1); bs.inputs['Metallic'].default_value = 0.0; bs.inputs['Roughness'].default_value = 0.4
            bs.inputs['Thin Film Thickness'].default_value = 200 + 60 * i
            o.data.materials[0] = pm
        t_land = lerp(48.0, 51.9, i / (NL - 1))
        layers.append((o, t_land))
    # etch flash plane
    flash = box('flash', (1.04, 1.04, 0.004), (0, 0, 0), glow('etch', (0.85, 0.95, 1.0), 0, alpha=0.6))
    for a, col, e in ((-2.2, CYAN, 4), (-0.8, GOLD, 3), (0.9, (1, 1, 1), 3), (2.4, VIOLET, 4)):
        pn = box('pnl', (0.4, 0.02, 3.0), (math.cos(a) * 3.5, math.sin(a) * 3.5, 1.0), glow('pnlm', col, e))
        pn.rotation_euler = (0, 0, a + math.pi / 2); pn.visible_camera = False
    area((2, -2, 3), (0, 0, 0.4), 150, 2, (1, 1, 1), sx=0.2)
    area((-2.5, 1.5, 2), (0, 0, 0.4), 500, 2, CYAN, sx=0.4)
    black_floor(30, 0.1, loc=(0, 0, 0))
    # ---------------- B: fins + giant hair (x = 40); units: fin pitch 0.05
    O = Vector((40, 0, 0))
    plane('subB', 8, 8, loc=O, mat=metal('subB', (0.12, 0.13, 0.16), 0.3, film=250))
    fin_m = gloss('fin', (0.05, 0.06, 0.08), 0.25)
    edge_m = glow('finedge', CYAN, 5)
    pts = []
    for ix in range(-70, 71):
        pts.append(O + Vector((ix * 0.05, 0, 0.03)))
    def finproto(bm):
        g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.012, 7.0, 0.06), verts=g['verts'])
    instances('fins', pts, finproto, fin_m)
    def edgeproto(bm):
        g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.013, 7.0, 0.004), verts=g['verts'])
    instances('finedges', [p + Vector((0, 0, 0.031)) for p in pts], edgeproto, edge_m)
    # gates crossing the fins
    gate_m = metal('gate', GOLD, 0.25)
    for j in range(-30, 31):
        box('gate', (7.2, 0.018, 0.09), O + Vector((0, j * 0.11, 0.045)), gate_m)
    HR = 1.6   # hair radius ~ 32x fin pitch (real: hair ~70,000 nm vs ~ few-nm features; artistic)
    hair = cyl('hair', HR, 30, O + Vector((0, 1.4, HR + 0.02)), hair_mat(), seg=128, rot=(0, math.pi / 2, 0.25))
    for p in hair.data.polygons: p.use_smooth = True
    area(O + Vector((-3, -4, 5)), O + Vector((0, 1, 1)), 3000, 4, (1.0, 0.9, 0.8), sx=1)
    area(O + Vector((4, 4, 3)), O + Vector((0, 1, 1)), 2500, 4, CYAN, sx=1)
    area(O + Vector((0, 6, 1.5)), O + Vector((0, 1, 1.5)), 2500, 6, GOLD, sx=0.6)
    c = camera(35, fstop=4)

    def update(tl):
        t = tl + START
        if t < CUT:
            top = 0.2
            fl = 0.0
            for i, (o, tl_) in enumerate(layers):
                u = t - (tl_ - 0.35)
                zrest = 0.2 + LT * i + LT / 2
                if u < 0:
                    o.hide_render = True
                else:
                    o.hide_render = False
                    o.location = (0, 0, zrest + 1.2 * (1 - ease_out(min(1, u / 0.35))))
                    if u > 0.35: top = zrest + LT / 2
                    d = t - tl_
                    if 0 <= d < 0.2: fl = max(fl, 1 - d / 0.2)
                    mat = o.data.materials[0]
                    if (mat.name, 'sweep') in NODES:
                        node(mat, 'sweep').outputs[0].default_value = lerp(-0.6, 0.6, rng(t, tl_, tl_ + 0.4))
            flash.location = (0, 0, top + 0.003); flash.hide_render = fl <= 0.01
            node(bpy.data.materials['etch'], 'emit').inputs[1].default_value = 3 * fl
            k = ease_io(rng(t, START, CUT))
            ang = lerp(-1.0, 0.3, k)
            look = Vector((0, 0, 0.2 + 0.25 * k))
            pos = look + Vector((math.cos(ang) * 2.6, math.sin(ang) * 2.6, lerp(1.6, 1.0, k)))
            place(c, pos + shake(t, 0.5), look); c.data.lens = 40
            c.data.dof.focus_distance = (look - pos).length; c.data.dof.aperture_fstop = 8
        else:
            k = ease_io(rng(t, CUT, END))
            look = O + vlerp((0.3, 0.4, 0.5), (0.0, 0.8, 1.2), k)
            pos = O + vlerp((2.0, -4.4, 0.7), (3.6, -8.5, 3.2), k)
            place(c, pos + shake(t, 0.3), look); c.data.lens = lerp(30, 26, k)
            c.data.dof.focus_distance = (look - pos).length; c.data.dof.aperture_fstop = lerp(2.8, 6, k)
        TRACK['hair'] = O + Vector((0, 1.4, 2 * HR))
        TRACK['fins'] = O + Vector((0.6, -1.0, 0.06))
    return update
