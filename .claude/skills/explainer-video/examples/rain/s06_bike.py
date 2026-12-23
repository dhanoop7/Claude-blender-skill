"""30 km/h: slow-motion tracking shot of a cyclist in the rain; a raindrop falls beside him at the same speed."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import bicycle
from stage import street_stage
import people as P
START, END = 24.5, 30.7
TRACK = {}
SLOW = 0.32
V = 8.33


def build():
    S = street_stage(seed=13, x0=-30, length=110, rain_n=3000, rain_half=(5, 5, 4))
    w = P.person(seed=8, coat=(1.0, 0.38, 0.05), hood=True, skirt=False, hair='short01')
    bk, spin, pedal, pts = bicycle((0.05, 0.75, 0.72))
    d, ds = drop_mesh('hero', 0.045, water_mat('hero6', glow=0.12))
    cam = camera(32, 4)

    def update(t):
        T = t + START
        tt = (T - START) * SLOW
        x = -14 + V * tt
        base = Vector((x, -1.2, 0.0))
        bk.location = base; bk.rotation_euler = (0, 0, 0)
        ca = spin(tt, V)
        bpy.context.view_layer.update()
        M = bk.matrix_world
        sad = M @ pts['saddle']
        feet = {'L': pedal(0) + Vector((0, 0, 0.05)), 'R': pedal(1) + Vector((0, 0, 0.05))}
        hands = {'L': M @ pts['bar_l'], 'R': M @ pts['bar_r']}
        P.pose(w, sad + Vector((-0.05, 0, -0.98)), math.radians(90), lean=0.45, head=(-0.25, 0), hands=hands, feet=feet, elbows_out=0.1)
        # drop: falls in slow motion beside the front wheel, restarting every 1.6 s of screen time
        ph = ((T - START) % 1.6) / 1.6
        dp = Vector((x + 1.05, -1.6, 2.5 - 2.4 * ph))
        d.location = dp; ds(0.1, 0.3, T, 0.045); d.hide_render = dp.z < 0.1
        TRACK['drop'] = dp.copy(); TRACK['bike'] = sad + Vector((0, 0, 0.7))
        u = smooth(rng(T, START, END))
        a = math.radians(lerp(-75, -40, u))
        cp = base + Vector((0.5 + math.cos(a) * 2.7, math.sin(a) * 2.7, lerp(1.0, 1.3, u)))
        lk = base + Vector((0.35, 0, 1.05))
        place(cam, cp, lk, focus=(lk - cp).length)
        import os
        dbg = os.environ.get('CAMDBG')
        if dbg:
            a2 = math.radians(float(dbg)); c0 = sad + Vector((0.1, 0, 0.35))
            cam.data.lens = 50; place(cam, c0 + Vector((math.cos(a2) * 1.8, math.sin(a2) * 1.8, 0.1)), c0, focus=1.8)
        S['upd'](T, cp + Vector((0, 2, 0)), 9.0 * SLOW)
    return update
