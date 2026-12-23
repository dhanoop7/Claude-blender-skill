"""Water at ~Mach 3: an industrial waterjet slices through a steel plate in a dark workshop, mist spraying."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import waterjet, mist, steel_mat
from stage import key_area
START, END = 74.8, 81.3
TRACK = {}
ON, C0, C1, DROP = 75.0, 75.4, 80.2, 80.4
X0, X1 = -0.35, 0.35


def build():
    rain_render(samples=48, glare_th=0.7, glare_str=0.6)
    sc = bpy.context.scene
    w = bpy.data.worlds.new('shop'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.03, 0.045, 0.06, 1)
    st = steel_mat()
    rust = pbr2('bed', 'rusty_metal_02', scale=2.0, tint=(0.9, 0.85, 0.8))
    floorm = pbr2('shopfloor', 'asphalt_02', scale=0.5, tint=(0.5, 0.52, 0.55), val=0.7, coords='OBJ')
    plane('floor', 20, 20, (0, 0, -0.6), floorm)
    # cutting bed: slats in a water tank
    for i in range(12):
        cube(f'slat{i}', (1.2, 0.006, 0.06), (0, -0.33 + i * 0.06, -0.035), rust)
    cube('tank', (1.3, 0.9, 0.5), (0, 0, -0.32), rust, bevel=0.01)
    wat = plane('tankwater', 1.25, 0.85, (0, 0, -0.08), water_mat('tankw', tint=(0.6, 0.85, 0.95)))
    th = 0.012
    A = cube('plateA', (0.8, 0.3, th), (0, -0.152, th / 2), st, bevel=0.002)
    B = cube('plateB', (0.8, 0.3, th), (0, 0.152, th / 2), st, bevel=0.002)
    br = cube('bridge', (1.0, 0.0045, th * 0.98), (0, 0, th / 2), st)
    glow = flat('kerf', (1.0, 0.75, 0.45), emit=4.0)
    kf = cube('kerfglow', (1.0, 0.004, 0.002), (0, 0, th + 0.0005), glow)
    jt, stream = waterjet()
    gantry = cube('gantry', (0.12, 1.6, 0.12), (0, 0, 0.75), pbr2('gantrym', 'rusty_metal_02', scale=1.0, tint=(1.0, 0.75, 0.3), sat=1.3), bevel=0.01)
    ms, set_mist = mist('mist', 1500, 7, 1.2)
    key_area((0.6, -0.8, 0.8), (0, 0, 0.05), energy=120, size=0.8, color=(0.7, 0.85, 1.0))
    key_area((-0.8, 0.6, 0.5), (0, 0, 0.05), energy=80, size=0.6, color=(1.0, 0.6, 0.3))
    for i, x in enumerate((-1.5, 0.0, 1.5)):
        lp = flat(f'lamp{i}', (1.0, 0.7, 0.35), emit=12.0)
        o = cube(f'shoplamp{i}', (0.4, 0.06, 0.02), (x, 2.5, 1.6), lp)
    sb = flat('softbox', (0.85, 0.92, 1.0), emit=6.0)
    o = plane('softbox', 1.6, 0.6, (0.0, 0.9, 0.9), sb); o.rotation_euler = (math.radians(70), 0, 0)
    o2 = plane('softbox2', 0.6, 1.6, (-1.0, -0.3, 0.8), flat('softbox2', (1.0, 0.75, 0.5), emit=3.0)); o2.rotation_euler = (0, math.radians(-65), 0)
    cam = camera(35, 4.0)

    def update(t):
        T = t + START
        on = smooth(rng(T, ON, ON + 0.15))
        cut = smooth(rng(T, C0, C1)) if T >= C0 else 0.0
        x = lerp(X0 - 0.05, X1 + 0.05, cut) if T >= C0 else X0 - 0.05
        jt.location = (x, 0, 0.07)
        gantry.location = (x, 0, 0.75)
        stream.hide_render = on < 0.05
        stream.scale = (1, 1, 1.0); stream.location = (0, 0, -0.5)
        # uncut bridge from the jet to the far end
        L = max(0.0005, (X1 + 0.05) - x)
        br.scale = (L / 1.0 * (1 if T < C1 else 0.0001), 1, 1); br.location = ((x + X1 + 0.05) / 2, 0, th / 2)
        cutL = max(0.0005, x - (X0 - 0.05))
        kf.scale = (cutL / 1.0, 1, 1); kf.location = ((x + X0 - 0.05) / 2, 0, th + 0.0005)
        kf.hide_render = T < C0
        glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0 * (1 - smooth(rng(T, C1, C1 + 1.0)))
        dropk = max(0.0, T - DROP)
        B.location = (0, 0.152 + 0.01 * dropk, th / 2 - 0.5 * 9.8 * dropk * dropk * 0.25)
        B.rotation_euler = (math.radians(-25 * min(1.0, dropk * 2)), 0, 0)
        set_mist(T, (x, 0, th), 0.06, 0.05, on * (1 if T < C1 + 0.2 else 0))
        u = smooth(rng(T, START, END))
        cp = Vector((lerp(-0.42, 0.15, u), lerp(-0.42, -0.36, u), lerp(0.2, 0.15, u)))
        lk = Vector((x * 0.7 + 0.05, 0.0, 0.03))
        place(cam, cp, lk, focus=(Vector((x, 0, 0.02)) - cp).length)
        TRACK['drop'] = Vector((x, 0, 0.12))
    return update
