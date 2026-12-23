"""9.1-15.2 A lattice of grey silicon atoms with red impurity atoms; the red ones pop away one by one until a single red
atom remains in a vast grey field."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from lib import *
from chip import *

START, END = 9.1, 15.2
TRACK = {}
SURV = (0, 0, 0)


def build():
    setup(samples=32, exposure=-0.2, glare_th=0.8, glare_str=0.6)
    void()
    rg = random.Random(5)
    atom = metal('atom', (0.5, 0.52, 0.56), 0.22)
    bondm = glow('bond', CYAN, 1.6)
    reds = set()
    near = [(x, y, z) for x in range(-5, 6) for y in range(0, 5) for z in range(-6, 7)]
    picks = rg.sample([p for p in near if p != SURV and abs(p[0]) <= 4 and abs(p[2]) <= 5 and p[1] <= 3], 46)
    reds = set(picks)
    pts_n, pts_f = [], []
    for x in range(-20, 21):
        for z in range(-34, 35):
            for y in range(0, 5):
                if (x, y, z) in reds or (x, y, z) == SURV: continue
                (pts_n if abs(x) <= 6 and abs(z) <= 7 else pts_f).append((x, y, z))
    instances('atoms_n', pts_n, lambda b: bmesh.ops.create_icosphere(b, subdivisions=2, radius=0.3), atom)
    instances('atoms_f', pts_f, lambda b: bmesh.ops.create_icosphere(b, subdivisions=1, radius=0.3), atom)
    # glowing bonds near the camera
    bonds = []
    for x in range(-6, 7):
        for y in range(0, 5):
            for z in range(-7, 8):
                for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                    q = (x + d[0], y + d[1], z + d[2])
                    if abs(q[0]) <= 6 and q[1] <= 4 and abs(q[2]) <= 7:
                        bonds.append(((x, y, z), d))
    def bproto(b):
        bmesh.ops.create_cone(b, cap_ends=False, segments=6, radius1=0.025, radius2=0.025, depth=0.4)
    rots = {(1, 0, 0): Matrix.Rotation(math.pi / 2, 3, 'Y'), (0, 1, 0): Matrix.Rotation(math.pi / 2, 3, 'X'), (0, 0, 1): Matrix.Identity(3)}
    instances('bonds', [Vector(p) + Vector(d) * 0.5 for p, d in bonds], bproto, bondm, rots=[rots[d] for p, d in bonds])
    # red impurities
    redm = metal('red', (0.9, 0.05, 0.03), 0.2)
    redg = glow('redg', (1.0, 0.08, 0.04), 6.0)
    red_objs = []
    order = sorted(picks, key=lambda p: (Vector(p) - Vector((1.5, 0, 0.8))).length)
    for i, p in enumerate(order):
        o = sphere(f'red{i}', 0.32, p, redm, sub=2)
        o.data.materials.append(redg)
        g = sphere(f'redh{i}', 0.4, p, glow('halo', (1.0, 0.1, 0.05), 1.2, alpha=0.25), sub=2)
        tp = lerp(10.1, 14.0, i / (len(order) - 1)) + rg.uniform(-0.12, 0.12)
        red_objs.append((o, g, Vector(p), tp))
    surv = sphere('surv', 0.34, SURV, metal('survm', (1.0, 0.04, 0.02), 0.2), sub=3)
    sh = sphere('survh', 0.6, SURV, glow('survg', (1.0, 0.1, 0.04), 2.5, alpha=0.35), sub=3)
    pl = point(SURV, 30, (1.0, 0.15, 0.05), 0.2)
    # lights
    area((6, -8, 6), (0, 2, 0), 2500, 6, (0.75, 0.88, 1.0))
    area((-8, -4, -3), (0, 2, 0), 1500, 6, GOLD)
    area((0, 12, 4), (0, 0, 0), 2500, 8, CYAN)
    c = camera(35, fstop=2.8)

    def update(tl):
        t = tl + START
        for o, g, p, tp in red_objs:
            u = t - tp
            if u < 0:
                s = 1.0; off = Vector((0, 0, 0)); ga = 1.0
            elif u < 0.1:
                s = 1 + 0.4 * (u / 0.1); off = Vector((0, 0, 0)); ga = 1.0
            else:
                w = (u - 0.1) / 0.35
                s = max(0.0, 1.4 * (1 - w)); off = (p - Vector((0, -3, 0))).normalized() * 0.0 + Vector((0, -1.2, 0.8)) * ease_in(min(1, w))
            o.scale = (max(s, 1e-4),) * 3; o.location = p + off
            g.scale = (max(s * (1 + 0.6 * max(0, min(1, u / 0.12))), 1e-4),) * 3; g.location = o.location
        pulse = 1 + 0.25 * math.sin(t * 6)
        sh.scale = (pulse * lerp(1.0, 1.6, rng(t, 12.6, 14.8)),) * 3
        pl.data.energy = 30 * pulse * lerp(1, 6, rng(t, 12.6, 14.8))
        k1 = ease_io(rng(t, START, 12.3)); k2 = ease_io(rng(t, 12.3, END))
        p1 = vlerp((2.6, -3.0, 1.6), (1.4, -4.2, 0.9), k1)
        l1 = vlerp((0.9, 1.0, 0.6), (0.6, 1.0, 0.3), k1)
        pos = p1.lerp(Vector((0.0, -46, 2.5)), k2)
        look = l1.lerp(Vector((0, 2, 0)), k2)
        place(c, pos + shake(t, 0.4), look, roll=lerp(0.12, 0.0, k2))
        c.data.lens = lerp(32, 40, k2)
        c.data.dof.focus_distance = (Vector(SURV) - pos).length if k2 > 0.3 else (l1 - pos).length
        c.data.dof.aperture_fstop = lerp(2.8, 16, k2)
        node(bondm, 'emit').inputs[1].default_value = 1.6 * (1 - ease_io(rng(t, 12.6, 14.6)))
        TRACK['surv'] = Vector(SURV)
    return update
