"""56.0-59.3 The disc is cut into a grid of hundreds of tiny squares; one square is lifted out and sealed into a small black
package. The camera holds on it, still mysterious. (scene units: x10)"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *
from chip import *
from s07_euv import pattern_mat

START, END = 56.0, 59.3
TRACK = {}
RW = 1.5
P = 0.11
D = 0.1


def build():
    setup(samples=40, exposure=-0.3, glare_th=0.75, glare_str=0.6)
    void()
    pm = pattern_mat('dies', CYAN)
    node(pm, 'sweep').outputs[0].default_value = 50
    NODES[(pm.name, 'gain')].inputs[1].default_value = 3.0
    for nd in pm.node_tree.nodes:
        if nd.type == 'TEX_NOISE': nd.inputs['Scale'].default_value = 16
    bs = pm.node_tree.nodes['Principled BSDF']; bs.inputs['Thin Film Thickness'].default_value = 420; bs.inputs['Roughness'].default_value = 0.08
    sites = []
    n = int(RW / P) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * P, j * P
            if math.hypot(abs(x) + D / 2, abs(y) + D / 2) < RW - 0.03:
                sites.append((x, y))
    hero = (0.0, 0.0)
    others = [s for s in sites if s != hero]
    def tile(bm):
        g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(D, D, 0.012), verts=g['verts'])
    instances('dies', [Vector((x, y, 0.006)) for x, y in others], tile, pm)
    herod = box('hero', (D, D, 0.012), (0, 0, 0.006), pm)
    base = cyl('waferbase', RW, 0.01, (0, 0, -0.005), metal('wb', (0.35, 0.36, 0.4), 0.2, film=300), seg=200)
    black_floor(40, 0.1, loc=(0, 0, -0.012))
    # dicing laser lines (glow) that sweep along the streets
    cut_m = glow('cut', (0.7, 0.95, 1.0), 14)
    cuts_x = [box(f'cx{i}', (0.006, 0.006, 0.006), (0, 0, 0.014), cut_m) for i in range(-n, n + 1)]
    cuts_y = [box(f'cy{i}', (0.006, 0.006, 0.006), (0, 0, 0.014), cut_m) for i in range(-n, n + 1)]
    head = sphere('laserhead', 0.012, (0, 0, 0.02), glow('lh', (0.8, 0.95, 1.0), 60), sub=2)
    # package: black epoxy body + gold pads, lid
    epoxy = gloss('epoxy', (0.012, 0.012, 0.014), 0.3, coat=0.6)
    gold = metal('gold', GOLD, 0.2)
    pkg = box('pkg', (0.2, 0.2, 0.025), (0, 0, 0), epoxy, bevel=0.004)
    pads = []
    for k in range(-4, 5):
        for side in range(4):
            a = side * math.pi / 2
            px, py = 0.104 * math.cos(a) - k * 0.02 * math.sin(a), 0.104 * math.sin(a) + k * 0.02 * math.cos(a)
            pads.append(box('pad', (0.012 if side % 2 == 0 else 0.008, 0.008 if side % 2 == 0 else 0.012, 0.004), (px, py, 0), gold))
    lid = box('lid', (0.2, 0.2, 0.01), (0, 0, 0), epoxy, bevel=0.003)
    dot = cyl('dot', 0.008, 0.002, (0, 0, 0), gloss('dotm', (0.04, 0.04, 0.045), 0.5), seg=24)
    for a, col, e in ((-2.2, CYAN, 5), (-0.7, GOLD, 4), (0.8, (1, 1, 1), 3), (2.3, CYAN, 4)):
        pn = box('pnl', (0.5, 0.02, 3), (math.cos(a) * 3.5, math.sin(a) * 3.5, 1.2), glow('pnlm', col, e)); pn.rotation_euler = (0, 0, a + math.pi / 2); pn.visible_camera = False
    area((1.2, -1.5, 1.6), (0, 0, 0.3), 120, 1.2, GOLD, sx=0.1)
    area((-1.5, 1.0, 1.2), (0, 0, 0.3), 150, 1.2, CYAN, sx=0.1)
    c = camera(35, fstop=5.6)
    TL, TP, TS = 57.2, 58.05, 58.85

    def update(tl):
        t = tl + START
        # dicing: x streets 56.05-56.65, y streets 56.6-57.15
        ux = rng(t, 56.05, 56.7); uy = rng(t, 56.6, 57.2)
        for i, cbox in enumerate(cuts_x):
            x = (i - n) * P + P / 2
            L = 2 * math.sqrt(max(0, RW * RW - x * x))
            g = ease_io(rng(ux, abs(i - n) / (n + 1) * 0.4, abs(i - n) / (n + 1) * 0.4 + 0.6))
            cbox.scale = (0.006, max(1e-4, L * g), 0.004); cbox.location = (x, -L / 2 + L * g / 2, 0.013)
            cbox.dimensions = (0.0025, max(1e-4, L * g), 0.002)
        for j, cbox in enumerate(cuts_y):
            y = (j - n) * P + P / 2
            L = 2 * math.sqrt(max(0, RW * RW - y * y))
            g = ease_io(rng(uy, abs(j - n) / (n + 1) * 0.4, abs(j - n) / (n + 1) * 0.4 + 0.6))
            cbox.dimensions = (max(1e-4, L * g), 0.0025, 0.002); cbox.location = (-L / 2 + L * g / 2, y, 0.013)
        node(cut_m, 'emit').inputs[1].default_value = 10 * (1 - rng(t, 57.3, 57.9)) + 0.6
        head.hide_render = not (56.05 < t < 57.2)
        head.location = (0.3 * math.sin(t * 13), 1.2 * math.sin(t * 5.1), 0.03)
        # hero die lifts, flips into the package
        lift = ease_io(rng(t, TL, TP))
        hz = 0.006 + 0.35 * lift
        herod.location = (0, 0, hz); herod.rotation_euler = (0, 0, math.radians(90) * lift)
        # package body rises from below to meet the die, lid drops on top
        pz = hz - 0.03
        on = t > TP - 0.15
        pkg.hide_render = not on; lid.hide_render = not (t > TP)
        for pd in pads: pd.hide_render = not on
        pkg.location = (0, 0, pz + (1 - ease_out(rng(t, TP - 0.15, TP + 0.15))) * -0.25); pkg.rotation_euler = (0, 0, math.radians(90) * lift)
        for pd, (px, py) in zip(pads, [(p.location.x, p.location.y) for p in pads]):
            pd.location.z = pkg.location.z - 0.005
        ls = ease_io(rng(t, TP + 0.05, TS))
        lid.location = (0, 0, hz + 0.012 + 0.3 * (1 - ls)); lid.rotation_euler = (0, 0, math.radians(90) * lift)
        dot.location = (-0.06, -0.06, lid.location.z + 0.006); dot.hide_render = not (t > TS - 0.1)
        # camera: top-down over the grid, then follow the die up, hold on the package
        k1 = ease_io(rng(t, START, TL)); k2 = ease_io(rng(t, TL, END))
        p1 = vlerp((0.25, -2.4, 2.2), (0.15, -1.0, 0.9), k1)
        l1 = vlerp((0, 0, 0), (0, 0, 0.0), k1)
        pos = p1.lerp(Vector((0.12, -0.55, 0.7)), k2)
        look = l1.lerp(Vector((0, 0, hz)), k2)
        place(c, pos + shake(t, 0.25), look, roll=lerp(0.0, 0.08, k2)); c.data.lens = lerp(32, 55, k2)
        c.data.dof.focus_distance = (look - pos).length
        TRACK['pkg'] = Vector((0, 0, hz))
    return update
