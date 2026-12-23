"""The 1950s test hall: a huge concrete-and-steel water tank inside a hangar, an overhead gantry crane with cables and
a spreader beam, high-bay lamps, a catwalk with railings, and engineers in hard hats."""
import bpy, bmesh, math, random
from mathutils import Vector
from lib import *
import planes as PL

TANK = dict(L=44.0, Wd=12.0, D=7.0)   # inner size; water surface z=0 at rest, tank floor z=-D


def water_mat():
    m = bpy.data.materials.get('water')
    if m: return m
    m = bpy.data.materials.new('water'); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.01, 0.045, 0.05, 1); b.inputs['Roughness'].default_value = 0.06
    b.inputs['Transmission Weight'].default_value = 0.0; b.inputs['Alpha'].default_value = 1.0
    b.inputs['Coat Weight'].default_value = 0.6
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 6
    l.new(mp.outputs[0], nz.inputs['Vector'])
    wv = n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.35; wv.inputs['Distortion'].default_value = 4
    l.new(mp.outputs[0], wv.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; l.new(nz.outputs['Fac'], ad.inputs[0]); l.new(wv.outputs['Fac'], ad.inputs[1])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.05
    l.new(ad.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    m['map'] = mp.name
    return m


def steel_mat(name='girder', color=(0.75, 0.55, 0.06)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = pbr(name, 'rusty_metal_02', scale=0.5, tint=(1, 1, 1))
    nd = m.node_tree.nodes[m['mix']]; nd.inputs[7].default_value = (*color, 1); nd.blend_type = 'MIX'; nd.inputs['Factor'].default_value = 0.78
    return m


def beam(name, a, b, w=0.4, h=0.6, mat=None):
    a, b = Vector(a), Vector(b); d = b - a
    o = cube(name, (d.length, w, h), tuple((a + b) / 2), mat)
    o.rotation_euler = d.to_track_quat('X', 'Z').to_euler()
    return o


def hall(seed=2):
    """returns dict with water object, crane hook empty, etc."""
    L, Wd, D = TANK['L'], TANK['Wd'], TANK['D']
    conc = pbr('concrete', 'painted_plaster_wall', scale=0.25, tint=(0.75, 0.74, 0.7), bump=0.8)
    tankm = pbr('tankplate', 'metal_plate', scale=0.4, tint=(0.55, 0.6, 0.62), rough_mul=1.1)
    floor = pbr('hallfloor', 'asphalt_02', scale=0.15, tint=(0.5, 0.48, 0.45))
    # hall shell 120 x 60 x 30
    ox, oy = L / 2 + 0.8, Wd / 2 + 0.8
    plane('hall_floor_n', 140, 40 - oy, (0, (40 + oy) / 2, 1.2), floor, uv_m=6)
    plane('hall_floor_s', 140, 40 - oy, (0, -(40 + oy) / 2, 1.2), floor, uv_m=6)
    plane('hall_floor_w', 70 - ox, 2 * oy, (-(70 + ox) / 2, 0, 1.2), floor, uv_m=6)
    plane('hall_floor_e', 70 - ox, 2 * oy, ((70 + ox) / 2, 0, 1.2), floor, uv_m=6)
    for y, rot in ((-40, 0), (40, math.pi)):
        w = plane(f'hall_wall{y}', 140, 34, (0, y, 16), conc, uv_m=6); w.rotation_euler = (math.radians(90), 0, rot)
    for x in (-70, 70):
        w = plane(f'hall_end{x}', 80, 34, (x, 0, 16), conc, uv_m=6); w.rotation_euler = (math.radians(90), 0, math.radians(90))
    roofm = flat('hallroof', (0.12, 0.13, 0.14), 0.7)
    plane('hall_roof', 140, 80, (0, 0, 31), roofm).rotation_euler = (math.pi, 0, 0)
    # roof trusses + high-bay lamps
    gird = steel_mat('truss', (0.35, 0.37, 0.4))
    lampm = flat('lampglow', (1.0, 0.86, 0.62), 0.3, emit=40.0)
    for i in range(9):
        x = -64 + i * 16
        beam(f'truss{i}', (x, -40, 28.5), (x, 40, 28.5), 0.5, 1.6, gird)
        for y in (-18, 0, 18):
            cylinder(f'lshade{i}{y}', 0.7, 0.5, (x, y, 27.3), mat=flat('lshade', (0.2, 0.22, 0.2), 0.5, metal=0.6), seg=20)
            cylinder(f'lamp{i}{y}', 0.5, 0.05, (x, y, 27.0), mat=lampm, seg=20)
            if abs(x) < 50:
                sp = bpy.data.objects.new(f'spot{i}{y}', bpy.data.lights.new(f'spot{i}{y}', 'SPOT')); link(sp)
                sp.data.energy = 90000; sp.data.spot_size = math.radians(95); sp.data.spot_blend = 0.6; sp.data.color = (1.0, 0.86, 0.66)
                sp.data.shadow_soft_size = 0.6
                sp.location = (x, y, 26.8)
    # tank: walls rise 2.2 m above the hall floor; inner walls steel plate down to the floor at -D
    H = 2.4
    for sgn in (1, -1):
        o = cube(f'tank_side{sgn}', (L + 2, 0.8, D + H), (0, sgn * (Wd / 2 + 0.4), (H - D) / 2), tankm)
        o = cube(f'tank_end{sgn}', (0.8, Wd + 2.4, D + H), (sgn * (L / 2 + 0.4), 0, (H - D) / 2), tankm)
    cube('tank_floor', (L + 2, Wd + 2, 0.4), (0, 0, -D - 0.2), tankm)
    # catwalk along the -Y side with railings
    walk = steel_mat('walk', (0.2, 0.22, 0.24))
    cube('catwalk', (L, 1.6, 0.12), (0, -(Wd / 2 + 1.6), H + 0.06), walk)
    rail = steel_mat('rail', (0.85, 0.65, 0.08))
    for x in range(-22, 23, 2):
        cylinder(f'post{x}', 0.03, 1.1, (x, -(Wd / 2 + 2.35), H + 0.6), mat=rail, seg=8)
    for z in (H + 0.6, H + 1.12):
        cylinder(f'rail{z}', 0.035, L, (0, -(Wd / 2 + 2.35), z), (0, math.radians(90), 0), rail, 10)
    # water (subdivided so its level can pulse)
    water = plane('water', L, Wd, (0, 0, 0), water_mat(), uv_m=4)
    # gantry crane: two rails high on the side walls, a bridge, a trolley with cables to a spreader beam
    crane = steel_mat('crane', (0.85, 0.6, 0.05))
    for sgn in (1, -1):
        beam(f'crail{sgn}', (-60, sgn * 22, 22), (60, sgn * 22, 22), 0.8, 1.0, crane)
    bridge = beam('bridge', (0, -22, 22.6), (0, 22, 22.6), 1.4, 1.8, crane)
    trolley = cube('trolley', (3.0, 3.0, 1.4), (0, 0, 21.2), crane)
    spreader = cube('spreader', (24, 0.5, 0.7), (0, 0, 8), crane)
    cables = []
    cm = flat('cable', (0.08, 0.08, 0.09), 0.4, metal=0.8)
    for i, (ax, bx) in enumerate(((-1.0, -9.0), (1.0, 9.0), (-0.6, -4), (0.6, 4))):
        cu = rope(f'cab{i}', [(ax, 0, 21), (bx, 0, 8.4)], 0.05, cm); cables.append((cu, ax, bx))
    slings = []
    for i, bx in enumerate((-9.0, -4.0, 4.0, 9.0)):
        for sy in (-1, 1):
            slings.append((rope(f'sl{i}{sy}', [(bx, 0, 7.6), (bx, sy * 1.5, 2.0)], 0.035, cm), bx, sy))
    return {'water': water, 'spreader': spreader, 'cables': cables, 'slings': slings, 'trolley': trolley, 'H': H}


def set_crane(Hd, z_spreader, fus_z):
    sp = Hd['spreader']; sp.location.z = z_spreader
    for cu, ax, bx in Hd['cables']:
        set_rope(cu, [(ax, 0, 21), (bx, 0, z_spreader + 0.35)])
    for cu, bx, sy in Hd['slings']:
        set_rope(cu, [(bx, 0, z_spreader - 0.35), (bx, sy * 1.45, fus_z + 0.4)])


def hard_hat(w, color=(0.95, 0.95, 0.92)):
    import people as PP
    m = flat('hat', color, 0.35)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.135)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.005], context='VERTS')
    me = bpy.data.meshes.new('hat'); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('hat', me)); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o.scale = (1.0, 1.15, 0.9)
    brim = cylinder('brim', 0.16, 0.012, (0, 0, 0), mat=m, seg=24); brim.scale = (1.05, 1.25, 1); brim.parent = o
    sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.008
    bpy.context.view_layer.update()
    hp = PP.head_pt(w, 0.0)
    o.location = hp + Vector((0, 0, 0.07))
    if w.get('hair'): w['hair'].hide_render = True
    PP._attach(o, w['rig'], 'head')
    return o
