"""NO AIR: a raindrop slams into a parked car roof and dents the metal."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import car, splash_crown, burst_droplets
from stage import street_stage
START, END = 12.6, 14.9
TRACK = {}
HIT = 13.25


def build():
    S = street_stage(seed=9, x0=-25, length=60)
    cr, dent, C = car((0.02, 0.32, 0.6), 'car')
    for o in list(bpy.data.objects):
        if 'car_rail' in o.name: bpy.data.objects.remove(o)
    cr.location = (0.5, 2.6, 0.0)
    bpy.context.view_layer.update()
    hx, hy = -0.35, 0.1
    roof = cr.matrix_world @ Vector((hx, hy, 1.45))
    sm = water_mat('cdrop', glow=0.2)
    d = cylinder('cd', 0.012, 0.18, (0, 0, -50), (0, 0, 0), sm, seg=12)
    cw, setc = splash_crown('crown', sm, 18, 3)
    burst = burst_droplets('bd', 30, sm)
    cam = camera(28, 5.6)

    def update(t):
        T = t + START
        k = rng(T, HIT, HIT + 0.08)
        dent(0.09 * ease_out(k), hx, hy, 0.14, 1.0)
        if T < HIT:
            d.location = roof + Vector((0, 0, (HIT - T) * 45 + 0.09)); d.hide_render = False
        else:
            d.hide_render = True
        cw.location = roof + Vector((0, 0, -0.06 * ease_out(k))); cw.scale = (0.1, 0.1, 0.1)
        setc(rng(T, HIT, HIT + 0.9))
        burst(rng(T, HIT, HIT + 0.9), roof + Vector((0, 0, 0.03)), 0.12)
        u = smooth(rng(T, START, END))
        sh = shake(T, 0.012 * math.exp(-max(0, T - HIT) * 6) * (T > HIT), 2.0) if T > HIT else Vector((0, 0, 0))
        cp = roof + Vector((lerp(-0.62, -0.5, u), lerp(-0.78, -0.62, u), lerp(0.2, 0.3, u))) + Vector(sh)
        lk = roof + Vector((0.05, 0.05, -0.01))
        place(cam, cp, lk, focus=(roof - cp).length)
        TRACK['drop'] = roof.copy()
        S['upd'](T, cp, 9.0)
    return update
