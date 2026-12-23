"""46.2-50.7 Macro: a steel paperclip with one leg straightened is bent back and forth at one point; the bend glows hotter
with every cycle (metal fatigue) until it snaps at 48.8 and the leg tumbles away in slow motion."""
import bpy, math, random
from lib import *
from mathutils import Vector, Matrix
import stage as SG

START, END = 46.2, 50.7
SNAP = 48.8
TRACK = {}
B = Vector((0.19, 0.0, -0.012))
R_WIRE = 0.0045


def arc(c, r, a0, a1, n=14):
    return [Vector((c[0] + r * math.cos(a), 0, c[1] + r * math.sin(a))) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))]


def clip_paths():
    base = [Vector((0.06, 0, 0.0)), Vector((0.235, 0, 0.0))]
    base += arc((0.235, 0.022), 0.022, -math.pi / 2, math.pi / 2)[1:]
    base += [Vector((0.0, 0, 0.044))]
    base += arc((0.0, 0.016), 0.028, math.pi / 2, 3 * math.pi / 2)[1:]
    base += [B.copy()]
    leg = [B.copy() + Vector((0.165 * i / 12, 0, 0)) for i in range(13)]
    return base, leg


def steel():
    m = bpy.data.materials.new('clipsteel'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.82, 0.84, 0.86, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = 0.16
    tc = n.new('ShaderNodeTexCoord')
    d = n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = tuple(B)
    l.new(tc.outputs['Object'], d.inputs[0])
    f = n.new('ShaderNodeMapRange'); f.inputs[1].default_value = 0.0095; f.inputs[2].default_value = 0.0; l.new(d.outputs['Value'], f.inputs[0])
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.5; l.new(f.outputs[0], pw.inputs[0])
    heat = n.new('ShaderNodeValue'); heat.outputs[0].default_value = 0.0
    hm = n.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; l.new(pw.outputs[0], hm.inputs[0]); l.new(heat.outputs[0], hm.inputs[1])
    bb = n.new('ShaderNodeBlackbody'); bb.inputs[0].default_value = 1400
    l.new(bb.outputs[0], b.inputs['Emission Color'])
    es = n.new('ShaderNodeMath'); es.operation = 'MULTIPLY'; es.inputs[1].default_value = 12.0; l.new(hm.outputs[0], es.inputs[0])
    l.new(es.outputs[0], b.inputs['Emission Strength'])
    m['heat'] = heat.name
    return m


def wire(name, pts, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = R_WIRE; cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat)
    return o


def build():
    SG.studio(top=(0.03, 0.025, 0.02), bottom=(0.004, 0.003, 0.003), bokeh=40, dist=1.2, spread=(0.9, 0.7), warm=0.75, size=0.35, depth=1.2)
    m = steel()
    base_pts, leg_pts = clip_paths()
    base = wire('clipbase', base_pts, m)
    leg = wire('clipleg', [p - B for p in leg_pts], m); leg.location = B
    SG.key_area((-0.4, -0.5, 0.5), (0.15, 0, 0), 25, 0.4, (1.0, 0.95, 0.9))
    SG.key_area((0.6, -0.2, -0.3), (0.15, 0, 0), 12, 0.3, (0.7, 0.85, 1.0))
    SG.key_area((0.2, 0.5, 0.3), (0.15, 0, 0), 18, 0.3, (1.0, 0.8, 0.6))
    rnd = random.Random(3); sparks = []
    spm = flat('spark', (1.0, 0.6, 0.2), 0.3, emit=25.0)
    for i in range(26):
        o = cylinder(f'sp{i}', 0.0005, 0.006, (0, 0, 0), mat=spm, seg=6)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1))).normalized()
        o['d'] = tuple(d); o['v'] = rnd.uniform(0.15, 0.45); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        sparks.append(o)
    c = camera(70, fstop=4.5)

    def update(tl):
        T = tl + START
        # bending cycles speed up a little; amplitude ~ +/-65 deg
        bend_t = max(0.0, T - 46.35)
        cyc = bend_t * (2.0 + 0.35 * bend_t)
        amp = math.radians(65) * smooth(rng(T, 46.35, 46.7))
        ang = amp * math.sin(cyc * math.pi)
        cycles_done = max(0.0, cyc / 2)
        m.node_tree.nodes[m['heat']].outputs[0].default_value = min(1.0, cycles_done / 4.6) * (1 - smooth(rng(T, SNAP + 0.3, SNAP + 1.6)) * 0.8)
        if T < SNAP:
            leg.location = B; leg.rotation_euler = (0, -ang, 0)
            for o in sparks: o.hide_render = True
        else:
            s = T - SNAP
            a0 = amp * math.sin(((SNAP - 46.35) * (2.0 + 0.35 * (SNAP - 46.35))) * math.pi)
            leg.location = B + Vector((0.05 * s, -0.03 * s, 0.06 * s - 0.25 * s * s))
            leg.rotation_euler = (0.8 * s, -a0 - 2.2 * s, 0.5 * s)
            for o in sparks:
                k = s * o['v'] * 0.6
                o.location = B + Vector(o['d']) * k + Vector((0, 0, -0.3 * s * s))
                o.hide_render = s > 0.35 + o['v'] * 0.5
        a = ease_io(rng(T, START, SNAP)); b = ease_io(rng(T, SNAP, END))
        pos = vlerp((0.3, -0.85, 0.2), (0.24, -0.62, 0.1), a).lerp(Vector((0.24, -0.4, 0.05)), b)
        look = vlerp((0.16, 0, 0.01), (0.18, 0, 0.0), a).lerp(B + Vector((0.03, 0, -0.01)), b)
        sh = shake(T * 20, 1.2 * (rng(T, SNAP, SNAP + 0.04) - rng(T, SNAP + 0.1, SNAP + 0.4)), 5.0) * 0.08
        place(c, pos + sh, look, roll=math.radians(90 + lerp(-8, 4, a)), focus=(look - pos).length)
        TRACK['bend'] = B.copy()
    return update
