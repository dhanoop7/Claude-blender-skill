"""Macro studio: not teardrops. Small = sphere, bigger = burger bun (real bun beside it), too big = bag that bursts. Line-up."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import burst_droplets
from rain import _kit, inst
from stage import studio, key_area
START, END = 30.7, 44.1
TRACK = {}
R0 = 0.05


def build():
    studio(top=(0.03, 0.16, 0.2), bottom=(0.004, 0.035, 0.05), bokeh=70, dist=3.0, spread=(2.5, 1.8))
    key_area((0.6, -0.8, 0.9), (0, 0, 0), energy=60, size=1.0, color=(0.85, 0.93, 1.0))
    key_area((-0.7, 0.9, 0.4), (0, 0, 0), energy=90, size=0.6, color=(0.4, 0.85, 1.0))
    key_area((0.0, -0.3, -0.9), (0, 0, 0), energy=15, size=1.0, color=(1.0, 0.8, 0.6))
    wm = water_mat('macro', glow=0.0)
    d, ds = drop_mesh('drop', R0, wm, seg=64, rings=40)
    small, ss = drop_mesh('small', R0, wm, seg=48, rings=32)
    air, set_air, _ = rain_field(90, (0.25, 0.12, 0.4), r=0.00035, length=0.18, alpha=0.3, emit=0.8, name='air', seed=3)
    K = _kit('hamburger_buns')
    bun = inst(K['hamburger_buns_02'], (0.0, 0.03, -0.2), (0.25, 0, 0.4), 1.3)
    burst = burst_droplets('bd', 46, wm)
    cam = camera(70, 4.0)

    def update(t):
        T = t + START
        wob = 0.4
        if T < 33.2:
            shp, sc = -1.0, 1.0
        elif T < 34.9:
            k = smooth(rng(T, 33.2, 33.7)); shp, sc = lerp(-1, 0, k), lerp(1.0, 0.6, k)
        elif T < 38.0:
            k = smooth(rng(T, 34.9, 36.0)); shp, sc = k, lerp(0.6, 1.15, k)
        elif T < 39.55:
            k = smooth(rng(T, 38.0, 39.3)); shp, sc = 1 + k, 1.15 + 0.35 * k; wob = 0.4 + 1.4 * k
        else:
            shp, sc = 2.0, 1.5
        line = T >= 40.8
        if line:
            shp, sc = 0.85, 1.1; wob = 0.3
        ds(shp, wob, T, R0 * sc)
        dpos = Vector((0, 0, -0.06 * smooth(rng(T, 40.8, 41.5))))
        d.location = dpos
        d.hide_render = 39.55 <= T < 40.8
        burst(rng(T, 39.55, 40.6) if T < 40.8 else 0, Vector((0, 0, 0)), R0 * 1.5)
        small.hide_render = not line
        ss(0, 0.2, T, R0 * 0.32); small.location = Vector((0, 0, 0.1 * smooth(rng(T, 40.8, 41.5))))
        bun.hide_render = not (36.6 <= T < 38.2)
        bs = smooth(rng(T, 36.6, 37.0)) * (1 - smooth(rng(T, 37.9, 38.2)))
        bun.scale = Vector((1.3, 1.3, 1.3)) * max(0.001, bs)
        set_air(T, (0, 0, 0), -0.9)
        u = rng(T, START, END)
        a = math.radians(lerp(-80, -110, u))
        dist = 0.55 + 0.25 * smooth(rng(T, 35.0, 36.2)) + 0.25 * smooth(rng(T, 38.0, 39.2)) - 0.1 * smooth(rng(T, 40.8, 41.5))
        if 36.6 <= T < 38.2: dist = lerp(dist, 0.95, smooth(rng(T, 36.6, 37.1)) * (1 - smooth(rng(T, 37.8, 38.2))))
        cp = Vector((math.cos(a) * dist, math.sin(a) * dist, 0.08 + 0.03 * math.sin(T * 0.4)))
        lk = Vector((0, 0, -0.08 * smooth(rng(T, 36.6, 37.1)) * (1 - smooth(rng(T, 37.8, 38.2)))))
        place(cam, cp, lk, focus=(cp - lk).length)
        TRACK['drop'] = d.location + Vector((0, 0, 0))
        TRACK['small'] = small.location.copy()
    return update
