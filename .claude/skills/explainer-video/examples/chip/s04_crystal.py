"""15.2-25.7 Melt it again; a seed on a rod dips into glowing molten silicon, rises slowly while rotating and a tall
mirror-like crystal grows beneath it. Pull back: a human silhouette stands beside it, shorter than the crystal."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from lib import *
from chip import *
import people as PP

START, END = 15.2, 25.7
TRACK = {}
MELT_Z = 0.86
R = 0.16          # ingot radius
LMAX = 2.05       # final ingot length


def seed_z(t):
    """height of the seed tip above the melt"""
    if t < 16.5: return 0.75
    if t < 17.9: return lerp(0.75, 0.0, ease_io(rng(t, 16.5, 17.9)))
    if t < 18.3: return 0.0
    u = rng(t, 18.3, 23.6); return LMAX * (u ** 1.35) * (1 - 0.25 * (1 - u) * u)


def ingot_profile(L):
    """list of (radius, s) with s = distance down from the seed tip; L = grown length below the seed"""
    rings = [(0.006, 0.0), (0.006, 0.045)]
    if L <= 0.045: return rings, 2
    neck = min(L, 0.08)
    rings += [(0.012, 0.05), (0.012, neck)]
    sh = 0.14
    for i in range(1, 9):
        u = i / 8
        s = 0.08 + sh * u
        if s > L: break
        rings.append((lerp(0.012, R, math.sin(u * math.pi / 2)), s))
    return rings, len(rings)


NB = 40  # body rings


def build():
    setup(samples=40, exposure=-0.3, glare_th=0.8, glare_str=0.55)
    void(top=(0.03, 0.04, 0.05), bottom=(0.0, 0.0, 0.0))
    rg = random.Random(4)
    # pedestal + crucible
    ped = cyl('ped', 0.55, 0.62, (0, 0, 0.31), metal('pedm', (0.12, 0.12, 0.13), 0.35), seg=64)
    sus = lathe('susceptor', [(0.5, 0.62), (0.5, 0.9), (0.53, 0.92), (0.46, 0.92), (0.46, 0.66)], metal('graphite', (0.06, 0.06, 0.065), 0.45))
    quartz = gloss('quartz', (0.85, 0.86, 0.9), 0.08)
    cru = lathe('crucible', [(0.44, 0.66), (0.455, 0.93), (0.43, 0.93), (0.425, 0.68)], quartz)
    melt = molten('melt', hot=(1.0, 0.8, 0.45), cool=(1.0, 0.35, 0.04), strength=10.0, scale=4)
    pool = cyl('pool', 0.43, 0.02, (0, 0, MELT_Z - 0.01), melt, seg=64)
    heat = glow('heat', (1.0, 0.35, 0.05), 6)
    for z in (0.7, 0.78):
        torus = bm_obj('coil', lambda bm, z=z: bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=0.52, radius2=0.52, depth=0.025), heat)
        torus.location = (0, 0, z)
    melt_l = point((0, 0, MELT_Z + 0.12), 900, (1.0, 0.55, 0.2), 0.4)
    # floor
    black_floor(30, 0.12)
    # seed rod + ingot
    rod = cyl('rod', 0.006, 4.0, (0, 0, 2.0), metal('rodm', (0.7, 0.7, 0.72), 0.2), seg=16)
    chuck = cyl('chuck', 0.025, 0.05, (0, 0, 0), metal('chuckm', (0.5, 0.5, 0.52), 0.25), seg=24)
    ing = metal('ingot', (0.72, 0.74, 0.8), 0.05)
    b = node(ing, 'bsdf'); nt = ing.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 1.5
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.08; mr.inputs['To Max'].default_value = 0.2
    nt.links.new(wv.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    SEG = 72
    nring = 2 + 2 + 8 + NB
    me = bpy.data.meshes.new('ingot')
    verts = [(0, 0, 0)] * (nring * SEG) + [(0, 0, 0), (0, 0, 0)]
    faces = []
    for j in range(nring - 1):
        for i in range(SEG):
            a, b2 = j * SEG + i, j * SEG + (i + 1) % SEG
            faces.append((a, b2, b2 + SEG, a + SEG))
    top, bot = nring * SEG, nring * SEG + 1
    for i in range(SEG):
        faces.append((top, (i + 1) % SEG, i)); faces.append((bot, (nring - 1) * SEG + i, (nring - 1) * SEG + (i + 1) % SEG))
    me.from_pydata(verts, [], faces); me.materials.append(ing)
    for p in me.polygons: p.use_smooth = True
    ingot = bpy.data.objects.new('ingot', me); link(ingot)
    ang = np.array([2 * math.pi * i / SEG for i in range(SEG)])
    ca, sa = np.cos(ang), np.sin(ang)
    # glowing meniscus ring where crystal meets melt
    men = bm_obj('men', lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=1.0, radius2=1.0, depth=0.006),
                 glow('menm', (1.0, 0.85, 0.6), 25))
    # human silhouette
    p = PP.person(seed=3, coat=None, suit='male_casualsuit04', hair='short02')
    PP.pose(p, (-1.0, 0.25, 0), yaw=math.radians(75), head=(0.12, 0))
    sil = gloss('sil', (0.006, 0.006, 0.008), 0.35)
    people_objs = [p['body']] + [p[k] for k in ('eyes', 'brows', 'lashes', 'teeth', 'hair', 'suit', 'shoes') if p.get(k)]
    for o in people_objs:
        for i in range(len(o.data.materials)): o.data.materials[i] = sil
    panels = []
    # tall light panels: something for the mirror crystal to reflect
    for a, col, e in ((-2.2, (1, 1, 1), 5), (-1.2, CYAN, 6), (-0.4, GOLD, 5), (0.6, (1, 1, 1), 4), (2.4, CYAN, 5), (3.4, GOLD, 4)):
        pn = box('panel', (0.3, 0.02, 3.2), (math.cos(a) * 4.5, math.sin(a) * 4.5, 1.8), glow('pnl', col, e))
        pn.rotation_euler = (0, 0, a + math.pi / 2); panels.append(pn)
    # lights
    area((1.2, -1.6, 2.4), (0, 0, 1.6), 450, 1.0, GOLD, sx=0.2)
    area((-1.4, 1.5, 2.2), (0, 0, 1.5), 900, 1.5, CYAN, sx=0.25)
    area((-1.5, 1.8, 1.4), (-1.0, 0.25, 1.1), 900, 0.5, (0.7, 0.9, 1.0), sx=2.5)       # rim for the silhouette
    strip = box('backstrip', (5, 0.05, 0.05), (0, 4.0, 3.2), glow('bs', CYAN, 6))
    c = camera(40, fstop=3.2)

    def update(tl):
        t = tl + START
        h = seed_z(t)
        grown = 0.0 if t < 18.3 else h
        tipz = MELT_Z + h
        rot = math.radians(14) * t
        rod.location = (0, 0, tipz + 0.045 + 2.0); chuck.location = (0, 0, tipz + 0.045 + 0.02)
        rings, nr = ingot_profile(max(grown, 0.045))
        L = max(grown, 0.045)
        prof = list(rings)
        if L > 0.22:
            for i in range(1, NB + 1):
                prof.append((R, lerp(0.22, L, i / NB)))
        while len(prof) < nring: prof.append(prof[-1])
        co = np.zeros((nring * SEG + 2, 3))
        for j, (r, s) in enumerate(prof[:nring]):
            co[j * SEG:(j + 1) * SEG, 0] = r * ca; co[j * SEG:(j + 1) * SEG, 1] = r * sa; co[j * SEG:(j + 1) * SEG, 2] = tipz + 0.045 - s - 0.045
        co[-2] = (0, 0, tipz); co[-1] = (0, 0, tipz - prof[nring - 1][1])
        me.vertices.foreach_set('co', co.reshape(-1)); me.update()
        ingot.rotation_euler = (0, 0, rot)
        rb = prof[nring - 1][0] if grown > 0 else 0.006
        men.scale = (rb + 0.004, rb + 0.004, 1); men.location = (0, 0, MELT_Z + 0.002)
        men.hide_render = h > 0.002 and grown == 0
        node(melt, 'map').inputs['Location'].default_value = (t * 0.05, t * 0.03, t * 0.08)
        melt_l.data.energy = 900 * (1 + 0.08 * math.sin(t * 9))
        # camera
        if t < 18.3:
            k = ease_io(rng(t, START, 18.3))
            pos = vlerp((0.9, -1.25, 1.05), (0.55, -0.85, 1.0), k); look = vlerp((0, 0, 0.95), (0, 0, MELT_Z + 0.08), k)
            lens = 45
        elif t < 23.7:
            k = ease_io(rng(t, 18.3, 23.7))
            look = Vector((0, 0, MELT_Z + 0.1 + h * 0.55))
            ang_ = lerp(-0.95, -1.35, k)
            d = lerp(1.1, 2.9, k)
            pos = look + Vector((math.cos(ang_) * d, math.sin(ang_) * d, lerp(0.15, 0.05, k)))
            lens = lerp(45, 35, k)
        else:
            k = ease_io(rng(t, 23.7, END))
            look0 = Vector((0, 0, MELT_Z + 0.1 + LMAX * 0.55)); ang0 = -1.35; d0 = 2.9
            pos0 = look0 + Vector((math.cos(ang0) * d0, math.sin(ang0) * d0, 0.05))
            pos = pos0.lerp(Vector((0.4, -5.6, 1.5)), k); look = look0.lerp(Vector((-0.45, 0, 1.45)), k)
            lens = lerp(35, 38, k)
        place(c, pos + shake(t, 0.3), look)
        c.data.lens = lens
        for o in people_objs: o.hide_render = t < 23.6
        for o in panels: o.hide_render = t < 18.2
        TRACK['ingot'] = Vector((0, 0, MELT_Z + h * 0.5))
        TRACK['human'] = Vector((-1.0, 0.25, 1.9))
        TRACK['top'] = Vector((0, 0, MELT_Z + LMAX + 0.05))
    return update
