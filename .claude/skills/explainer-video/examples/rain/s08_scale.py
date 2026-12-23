"""The biggest raindrop weighs about as much as 2-3 grains of rice: a brass balance on a wooden table."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import balance, rice_grain
from stage import studio, key_area
START, END = 44.1, 48.2
TRACK = {}
SC = 0.25
RICE_T = (45.3, 45.8, 46.3)


def build():
    studio(top=(0.05, 0.14, 0.18), bottom=(0.01, 0.03, 0.04), bokeh=60, dist=1.5, spread=(1.5, 0.8), warm=0.45, center=(0, 0, 0.1))
    key_area((0.35, -0.45, 0.55), (0, 0, 0.12), energy=45, size=0.5, color=(1.0, 0.92, 0.82))
    key_area((-0.4, 0.35, 0.3), (0, 0, 0.12), energy=30, size=0.4, color=(0.5, 0.85, 1.0))
    tbl = plane('table', 3, 3, (0, 0, 0), pbr2('tablewood', 'wood_table_001', scale=1.0, tint=(0.95, 0.7, 0.5), rough_mul=1.0))
    tbl.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.35
    bl, tilt, pan = balance(); bl.scale = (SC, SC, SC)
    d, ds = drop_mesh('drop', 0.0055, water_mat('sdrop'))
    grains = [rice_grain(f'rice{i}', (0, 0, -1), (0, 0, 0), 1.0) for i in range(3)]
    cam = camera(38, 5.6)

    def update(t):
        T = t + START
        a = 0.0
        land = smooth(rng(T, 44.45, 44.6))
        a -= 0.12 * land
        for rt in RICE_T: a += 0.04 * smooth(rng(T, rt + 0.12, rt + 0.3))
        a += 0.02 * math.sin((T - 44.5) * 9) * math.exp(-max(0, T - 44.5) * 2.5) * (T > 44.5)
        tilt(a)
        bpy.context.view_layer.update()
        p1 = pan(1); p0 = pan(0)
        if T < 44.5:
            dp = p1 + Vector((0, 0, 0.0035 + (44.5 - T) * 0.9))
            ds(-0.2, 0.3, T, 0.0055)
        else:
            dp = p1 + Vector((0, 0, 0.0034)); ds(0.6, 0.6 * math.exp(-(T - 44.5) * 5), T, 0.0055)
        d.location = dp
        for i, (g, rt) in enumerate(zip(grains, RICE_T)):
            off = Vector(((i - 1) * 0.006, (i % 2) * 0.004 - 0.002, 0.0013 + (0.0012 if i == 2 else 0)))
            gz = max(0.0, (rt + 0.12 - T)) * 0.9
            g.location = p0 + off + Vector((0, 0, gz)); g.rotation_euler = (0, 0, 0.6 * i + 0.3)
            g.hide_render = T < rt - 0.3
        u = smooth(rng(T, START, END))
        cp = Vector((lerp(-0.06, 0.05, u), lerp(-0.42, -0.38, u), lerp(0.13, 0.12, u)))
        lk = Vector((0, 0, lerp(0.1, 0.095, u)))
        place(cam, cp, lk, focus=(lk - cp).length)
        TRACK['drop'] = dp.copy(); TRACK['rice'] = p0.copy()
    return update
