"""1.9-9.1 Sand and black carbon pour into a roaring white-hot arc furnace (three electrodes), then shiny grey silicon
chunks tumble out onto a black mirror floor."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler
from lib import *
from chip import *

START, END = 1.9, 9.1
CUT = 5.6
TRACK = {}


def particles(name, N, mat, proto_fn, sizes):
    """one mesh with N copies of a proto; returns (mesh, base verts per copy, nv)"""
    tmp = bmesh.new(); proto_fn(tmp)
    pv = np.array([v.co[:] for v in tmp.verts]); pf = [[v.index for v in f.verts] for f in tmp.faces]; tmp.free()
    nv = len(pv)
    me = bpy.data.meshes.new(name)
    faces = [[a + i * nv for a in f] for i in range(N) for f in pf]
    me.from_pydata(np.zeros((N * nv, 3)).tolist(), [], faces); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); link(o)
    return o, me, pv, nv


def rock(bm, seed, r=1.0, sub=1, jit=0.28):
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    rg = random.Random(seed)
    for v in bm.verts:
        v.co *= 1 + rg.uniform(-jit, jit)
    bmesh.ops.scale(bm, vec=(1 + rg.uniform(-0.2, 0.3), 1 + rg.uniform(-0.2, 0.2), 1 + rg.uniform(-0.3, 0.1)), verts=bm.verts)


def sim_bounce(p0, v0, r, t, g=9.8, damp=0.45, fric=0.75, dt=1 / 240):
    p = Vector(p0); v = Vector(v0); travel = 0.0
    n = int(max(0, t) / dt)
    for _ in range(n):
        v.z -= g * dt
        q = p + v * dt
        if q.z < r:
            q.z = r
            if v.z < 0: v.z = -v.z * damp
            v.x *= fric; v.y *= fric
            if abs(v.z) < 0.15: v.z = 0
        travel += (q - p).length
        p = q
    return p, travel


def build():
    fade = setup(samples=40, exposure=-0.4, glare_th=0.85, glare_str=0.6)
    void()
    rg = random.Random(11)
    # ---------------- phase A: furnace
    shell = metal('shell', (0.16, 0.16, 0.18), 0.45)
    furn = lathe('furnace', [(1.35, 0.0), (1.35, 1.9), (1.45, 2.0), (1.45, 2.12), (1.1, 2.12), (1.0, 2.05), (1.0, 1.75)], shell)
    rim_m = molten('rim', hot=(1.0, 0.55, 0.15), cool=(0.5, 0.06, 0.0), strength=3.0, scale=9)
    rim = lathe('rim', [(1.0, 1.75), (1.0, 2.04), (1.1, 2.11)], rim_m)
    melt = molten('melt', hot=(1.0, 0.95, 0.8), cool=(1.0, 0.45, 0.05), strength=26.0, scale=3.5)
    pool = cyl('pool', 1.0, 0.05, (0, 0, 1.78), melt, seg=64)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.3
        e = cyl(f'elec{i}', 0.17, 3.2, (0.48 * math.cos(a), 0.48 * math.sin(a), 3.35), metal('graph', (0.08, 0.08, 0.09), 0.5), seg=32)
        sphere(f'arc{i}', 0.2, (0.48 * math.cos(a), 0.48 * math.sin(a), 1.8), glow('arc', (0.75, 0.9, 1.0), 60.0), sub=2)
    hot = point((0, 0, 2.3), 4000, (1.0, 0.7, 0.35), 0.8)
    # bands on the shell
    for z in (0.4, 1.0, 1.6):
        cyl('band', 1.38, 0.06, (0, 0, z), metal('bandm', (0.3, 0.3, 0.32), 0.3), seg=64)
    # chute and the pour
    chute = box('chute', (0.35, 1.6, 0.06), (-1.4, 0, 3.55), metal('chutem', (0.25, 0.25, 0.27), 0.35), rot=(0, math.radians(-25), 0))
    CH = Vector((-0.75, 0, 3.2))
    NS, NC = 1600, 160
    sand_o, sand_me, s_pv, s_nv = particles('sand', NS, sand_mat('sandp', color=(0.9, 0.55, 0.2), sparkle=8, scale=900),
                                            lambda b: bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.0), None)
    carb_o, carb_me, c_pv, c_nv = particles('carb', NC, gloss('carbon', (0.015, 0.015, 0.017), 0.35),
                                            lambda b: rock(b, 3, sub=1), None)
    s_par = [(rg.uniform(0, 3.0), Vector((rg.gauss(0, 0.06), rg.gauss(0, 0.06), 0)), rg.uniform(0.006, 0.014), rg.uniform(0.8, 1.2)) for _ in range(NS)]
    c_par = [(rg.uniform(0, 3.0), Vector((rg.gauss(0, 0.07), rg.gauss(0, 0.07), 0)), rg.uniform(0.03, 0.06), rg.uniform(0.85, 1.15),
              Euler((rg.uniform(0, 6), rg.uniform(0, 6), rg.uniform(0, 6))).to_matrix(), rg.uniform(3, 9)) for _ in range(NC)]
    # sparks rising
    NK = 260
    spk_o, spk_me, k_pv, k_nv = particles('spk', NK, glow('spark', (1.0, 0.6, 0.2), 30), lambda b: bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.0), None)
    k_par = [(rg.uniform(0, 1.6), Vector((rg.uniform(-0.8, 0.8), rg.uniform(-0.8, 0.8), 1.85)), Vector((rg.gauss(0, 0.5), rg.gauss(0, 0.5), rg.uniform(1.5, 3.5)))) for _ in range(NK)]
    A = [furn, rim, pool, chute, sand_o, carb_o, spk_o, hot] + [o for o in bpy.data.objects if o.name.startswith(('elec', 'arc', 'band'))]
    # ---------------- phase B: silicon chunks on a mirror floor (placed far away at x=40)
    O = Vector((40, 0, 0))
    floor = black_floor(30, 0.08, loc=O)
    si = metal('silicon', (0.6, 0.63, 0.7), 0.08, film=180)
    hotsi = molten('hotsi', hot=(1.0, 0.45, 0.1), cool=(0.4, 0.05, 0.0), strength=2.5, scale=20)
    tap = box('tap', (0.7, 1.4, 0.08), O + Vector((0, 1.6, 0.75)), metal('tapm', (0.2, 0.2, 0.22), 0.3), rot=(math.radians(-22), 0, 0))
    chunks = []
    for i in range(44):
        r = rg.uniform(0.035, 0.08) if i else 0.11
        def f(bm, s=i, r=r):
            rock(bm, 100 + s, r, sub=2, jit=0.16)
        o = bm_obj(f'chunk{i}', f, si, False)
        o.data.materials.append(hotsi)
        for pidx, pg in enumerate(o.data.polygons):
            pg.material_index = 1 if random.Random(i * 7 + pidx).random() < 0.05 else 0
        t0 = CUT + (0.35 if i == 0 else rg.uniform(-0.9, 2.4))
        p0 = O + Vector((rg.uniform(-0.25, 0.25), 1.9, 1.0))
        v0 = Vector((rg.uniform(-0.6, 0.6), rg.uniform(-2.6, -1.4), rg.uniform(0.3, 1.2)))
        if i == 0: p0 = O + Vector((0.02, 1.9, 1.0)); v0 = Vector((0.0, -2.05, 0.8))
        chunks.append((o, t0, p0, v0, r, Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized()))
    area(O + Vector((-1.5, -0.5, 1.5)), O + Vector((0, -0.6, 0.1)), 350, 1.6, CYAN, sx=0.12)
    area(O + Vector((1.6, -0.2, 1.2)), O + Vector((0, -0.6, 0.1)), 120, 1.6, GOLD, sx=0.12)
    area(O + Vector((0.3, -2.0, 1.8)), O + Vector((0, -0.6, 0.1)), 160, 2.5, (0.85, 0.9, 1.0), sx=0.3)
    area(O + Vector((0, 2.6, 2.2)), O + Vector((0, 0, 0.3)), 150, 3.0, (1.0, 0.5, 0.2), sx=0.06)
    strip = box('strip', (2.5, 0.04, 0.04), O + Vector((0, 1.0, 1.6)), glow('stripm', CYAN, 8))
    c = camera(30, fstop=4.0)

    def update(tl):
        t = tl + START
        if t < CUT:
            u = t - START
            # pour: sand
            co = np.zeros((NS, s_nv, 3))
            for i, (ph, off, s, sp) in enumerate(s_par):
                a = (u * sp + ph) % 0.9
                p = CH + off + Vector((1.0 * a, 0, -4.9 * a * a))
                if p.z < 1.8: s = 0.0
                co[i] = s_pv * s + np.array(p[:])
            sand_me.vertices.foreach_set('co', co.reshape(-1)); sand_me.update()
            co = np.zeros((NC, c_nv, 3))
            for i, (ph, off, s, sp, R, w) in enumerate(c_par):
                a = (u * sp + ph) % 0.9
                p = CH + off + Vector((1.0 * a, 0, -4.9 * a * a))
                if p.z < 1.8: s = 0.0
                Rm = Matrix.Rotation(w * u, 3, 'X') @ R
                co[i] = (np.array([Rm @ Vector(v) for v in c_pv]) * s) + np.array(p[:])
            carb_me.vertices.foreach_set('co', co.reshape(-1)); carb_me.update()
            co = np.zeros((NK, k_nv, 3))
            for i, (ph, p0, v0) in enumerate(k_par):
                a = (u + ph) % 1.6
                p = p0 + v0 * a + Vector((0, 0, -2.0 * a * a))
                s = 0.008 * max(0, 1 - a / 1.6)
                co[i] = k_pv * s + np.array(p[:])
            spk_me.vertices.foreach_set('co', co.reshape(-1)); spk_me.update()
            node(melt, 'map').inputs['Location'].default_value = (u * 0.15, u * 0.08, u * 0.3)
            hot.data.energy = 4000 * (1 + 0.15 * math.sin(u * 23) + 0.1 * math.sin(u * 37))
            k = ease_io(rng(t, START, CUT))
            pos = vlerp((-2.6, -3.4, 5.2), (-1.1, -1.9, 2.9), k)
            look = vlerp((-0.6, 0, 2.6), (0.0, 0.2, 1.8), k)
            place(c, pos + shake(t, 0.6), look)
            c.data.lens = lerp(28, 24, k)
        else:
            for o, t0, p0, v0, r, ax in chunks:
                if t < t0:
                    o.location = p0; o.scale = (0.001,) * 3
                    continue
                p, trav = sim_bounce(p0, v0, r * 0.75, t - t0)
                o.location = p; o.scale = (1, 1, 1)
                o.rotation_euler = Matrix.Rotation(trav / r, 3, ax).to_euler()
            k = ease_io(rng(t, CUT, END))
            pos = O + vlerp((0.7, -2.1, 0.35), (0.22, -1.15, 0.15), k)
            look = O + vlerp((0.0, -0.2, 0.1), (0.0, -0.55, 0.08), k)
            place(c, pos + shake(t, 0.25), look)
            c.data.lens = 40
            c.data.dof.focus_distance = (look - pos).length
    return update
