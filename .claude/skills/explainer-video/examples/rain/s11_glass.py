"""Large hail at 100+ km/h smashes a car windscreen into a spider-web crack."""
import bpy, math, random
from mathutils import Vector
from lib import *
from rain import *
from props import car, crack_lines, ice_mat, hailstone
from stage import street_stage
START, END = 58.0, 62.2
TRACK = {}
HIT = 60.55


def build():
    S = street_stage(seed=19, x0=-25, length=60, world_s=0.85, flashes=(60.6,), rain_n=2500)
    cr, dent, C = car((0.72, 0.03, 0.05), 'car2')
    for o in list(bpy.data.objects):
        if 'car2_rail' in o.name: bpy.data.objects.remove(o)
    cr.location = (0, 2.8, 0); cr.rotation_euler = (0, 0, math.radians(180))
    bpy.context.view_layer.update()
    M = cr.matrix_world
    wc = M @ Vector((0.7, 0.0, 1.2)); wn = (M.to_3x3() @ Vector((0.64, 0, 0.77))).normalized(); up = (M.to_3x3() @ Vector((-0.77, 0, 0.64))).normalized()
    ws_hit = wc - up * 0.02 + (M.to_3x3() @ Vector((0, 0.15, 0)))
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, nor, *_ = bpy.context.scene.ray_cast(dg, ws_hit + wn * 1.0, -wn)
    if ok:
        ws_hit = loc; wn = nor.normalized(); up = (up - wn * up.dot(wn)).normalized()
    print('WS', ok, ws_hit, wn)
    co, setc = crack_lines('crack', ws_hit + wn * 0.002, wn, up, r=0.28, n=22, seed=5, width=0.0008)
    im = ice_mat('ice11')
    hs = hailstone('hail', 0.045, im, 7)
    rg = random.Random(2)
    shards = []
    for i in range(14):
        o = hailstone(f'sh{i}', rg.uniform(0.006, 0.014), im, 20 + i)
        dv = (wn * rg.uniform(0.5, 1.2) + up * rg.uniform(-0.6, 0.6) + Vector((rg.uniform(-0.6, 0.6), rg.uniform(-0.6, 0.6), 0))).normalized()
        shards.append((o, dv, rg.uniform(0.8, 1.6)))
    cam = camera(32, 5.6)

    def update(t):
        T = t + START
        k = rng(T, HIT, HIT + 0.35)
        setc(ease_out(k))
        if T < HIT:
            hs.location = ws_hit + wn * 0.045 + (wn * 0.3 + Vector((0, 0, 1))).normalized() * (HIT - T) * 28.0
        else:
            b = T - HIT
            hs.location = ws_hit + wn * (0.05 + 0.9 * b) + Vector((0, 0, 1.2 * b - 4.9 * b * b))
        hs.rotation_euler = (T * 4, T * 3, 0)
        for o, dv, sp in shards:
            b = max(0.0, T - HIT)
            o.hide_render = T < HIT
            o.location = ws_hit + wn * 0.02 + dv * sp * b * 1.6 + Vector((0, 0, -4.9 * b * b))
        u = smooth(rng(T, START, END))
        sh = Vector(shake(T, 2.5, 3.0)) * math.exp(-max(0, T - HIT) * 5) * (T > HIT)
        cp = ws_hit + wn * lerp(1.25, 1.0, u) + up * lerp(-0.25, -0.15, u) + Vector((lerp(-0.45, -0.3, u), 0, 0)) + sh
        place(cam, cp, ws_hit + up * 0.02, focus=(ws_hit - cp).length)
        TRACK['drop'] = hs.location.copy()
        S['upd'](T, cp, 9.0)
    return update
