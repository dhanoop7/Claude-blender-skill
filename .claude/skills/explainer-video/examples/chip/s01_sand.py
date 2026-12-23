"""0-1.9 HOOK: a hand rises out of golden beach sand holding a heap; grains sparkle and stream between the fingers."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from lib import *
from chip import *
import people as PP

START, END = 0.0, 1.9
TRACK = {}
SURF = 1.07


def dz(t):  # hand height offset (scoop up out of the sand)
    return lerp(-0.07, 0.14, ease_out(rng(t, 0.0, 1.25))) + 0.012 * rng(t, 1.25, 1.9)


def build():
    setup(samples=40, exposure=-0.6, glare_th=0.9, glare_str=0.5)
    void(top=(0.01, 0.008, 0.006))
    # sand heap in the palm
    sm = sand_mat('sand', color=(0.72, 0.4, 0.12), sparkle=10.0, scale=900)
    heap = sphere('heap', 0.05, mat=sm, sub=5)
    heap.scale = (1.05, 0.95, 0.55)
    tx = bpy.data.textures.new('hn', 'CLOUDS'); tx.noise_scale = 0.008; tx.noise_depth = 2
    md = heap.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = 0.005
    heap_off = Vector((0.0, 0.0, 0.018))
    # beach bed: rippled sand
    bed_m = sand_mat('bed', color=(0.95, 0.5, 0.12), sparkle=5.0, scale=500)
    def bedf(bm):
        bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=1.6)
        rg = random.Random(3)
        for v in bm.verts:
            x, y = v.co.x, v.co.y
            r = math.hypot(x - 0.1, y + 0.45)
            v.co.z = 0.006 * math.sin(x * 38 + y * 9) + 0.004 * math.sin(x * 11 - y * 23) - 0.03 * math.exp(-(r / 0.12) ** 2)
    bed = bm_obj('bed', bedf, bed_m, True); bed.location = (0.1, -0.45, SURF)
    # grains
    N = 1400
    rg = random.Random(7)
    proto = bmesh.new(); bmesh.ops.create_icosphere(proto, subdivisions=1, radius=1.0)
    pv = np.array([v.co[:] for v in proto.verts]); pf = [[v.index for v in f.verts] for f in proto.faces]; proto.free()
    nv = len(pv)
    me = bpy.data.meshes.new('grains')
    verts = np.zeros((N * nv, 3)); faces = []
    for i in range(N):
        faces += [[a + i * nv for a in f] for f in pf]
    me.from_pydata(verts.tolist(), [], faces); me.materials.append(sand_mat('grain', sparkle=14.0, scale=4000))
    gr = bpy.data.objects.new('grains', me); link(gr)
    for f in me.polygons: f.use_smooth = True
    sizes = np.array([rg.uniform(0.0006, 0.0013) for _ in range(N)])
    # lights: warm key spot, gold side, cyan rim behind
    spot((0.6, -1.0, 2.2), (0.1, -0.45, 1.1), 420, (1.0, 0.84, 0.6), angle=22, blend=0.7, radius=0.15)
    area((-0.3, 0.2, 1.6), (0.1, -0.45, 1.25), 40, 0.3, CYAN)
    area((0.9, 0.2, 1.2), (0.1, -0.45, 1.15), 160, 0.6, GOLD)
    area((0.4, -1.2, 1.25), (0.1, -0.2, 1.05), 220, 1.5, (1.0, 0.6, 0.25))
    # distant golden bokeh
    bk = glow('bk', (1.0, 0.7, 0.35), 3.0)
    for i in range(40):
        sphere('bk', rg.uniform(0.008, 0.02), (rg.uniform(-1.5, 0.6), rg.uniform(0.8, 2.5), SURF + rg.uniform(0.0, 0.9)), bk, sub=1)
    p = PP.person(seed=1, coat=None, suit='male_casualsuit06', hair='short04')
    PP.pose(p, (0, 0, 0), yaw=0.0)
    PP.fk_arm(p, 'R', (0.1, -0.5, 1.05), twist=80, elbow_drop=0.1, elbow_out=0.05)
    curl(p, 'R', 0.32, 0.25)
    only_arm(p)
    rig = p['rig']
    H0 = PP.bone_pt(p, 'metacarpal3.R', 0.6)
    tips = [PP.bone_pt(p, f'finger{f}-3.R') for f in range(2, 6)]
    # spawn: along the hand rim (finger tips, palm edge), times over the shot
    rims = tips + [H0 + Vector((0.055, 0.03, 0)), H0 + Vector((-0.03, -0.06, 0)), H0 + Vector((0.06, -0.05, 0))]
    spawn = []
    for i in range(N):
        a = rims[rg.randrange(len(rims))] + Vector((rg.gauss(0, 0.008), rg.gauss(0, 0.008), rg.uniform(-0.004, 0.01)))
        ts = rg.uniform(0.35, 1.95)
        v = Vector((rg.gauss(0, 0.04), rg.gauss(0, 0.04), rg.uniform(-0.05, 0.05)))
        spawn.append((a, ts, v))
    c = camera(85, fstop=4.0)

    def update(tl):
        t = tl + START
        d = dz(t)
        rig.location = (0, 0, d)
        bpy.context.view_layer.update()
        H = H0 + Vector((0, 0, d))
        heap.location = H + heap_off
        heap.rotation_euler = (0, 0, t * 0.2)
        co = np.zeros((N, nv, 3))
        for i, (a, ts, v) in enumerate(spawn):
            if t < ts:
                pos = H + (a - H0) * 0.3 + Vector((0, 0, 0.012))  # tucked inside the heap
                s = 0.0001
            else:
                u = t - ts
                a0 = a + Vector((0, 0, dz(ts)))
                pos = a0 + v * u + Vector((0, 0, -4.9 * u * u))
                if pos.z < SURF + 0.002: pos.z = SURF + 0.002
                s = sizes[i]
            co[i] = pv * s + np.array(pos[:])
        me.vertices.foreach_set('co', co.reshape(-1))
        me.update()
        k = ease_io(rng(t, 0, 1.9))
        look = H + Vector((0, 0, lerp(-0.03, 0.01, k)))
        orb = lerp(1.05, 0.55, k)
        dist = lerp(0.75, 0.55, k)
        pos = look + Vector((math.cos(orb) * dist, math.sin(orb) * dist, lerp(0.0, 0.05, k)))
        place(c, pos + shake(t, 0.25), look, focus=(look - pos).length)
        TRACK['hand'] = H
    return update
