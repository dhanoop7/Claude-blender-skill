"""REALITY: one drop falling through the rain over the street; the camera floats beside it (arrows + speedo added in post)."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from stage import street_stage, key_area
START, END = 14.9, 24.5
TRACK = {}


def build():
    S = street_stage(seed=11, x0=-25, length=70, floors=(4, 7), rain_n=2500, rain_half=(4, 4, 3))
    d, ds = drop_mesh('hero', 0.028, water_mat('hero5', glow=0.04))
    rim = key_area((0, 0, 0), (0, 0, 1), energy=60, size=0.6, color=(0.75, 0.9, 1.0))
    cam = camera(50, 2.8)

    def update(t):
        T = t + START
        u = rng(T, START, END)
        fallen = 9 * 2.6 * math.log(math.cosh(max(0.0, T - START) / 2.6))
        dp = Vector((1.5, 0.5, 13.0 - 0.18 * fallen))
        ds(0.15 * smooth(rng(T, 17, 22)), 0.5, T, 0.028)
        a = math.radians(lerp(20, 70, smooth(u)))
        cp = dp + Vector((-math.cos(a) * 0.62, -math.sin(a) * 0.62, lerp(0.22, 0.12, u)))
        lk = dp + Vector((0, 0, -0.02))
        place(cam, cp, lk, roll=math.radians(lerp(-4, 3, u)), focus=(dp - cp).length)
        rim.location = dp + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.35))
        rim.rotation_euler = (dp - rim.location).to_track_quat('-Z', 'Y').to_euler()
        d.location = dp; TRACK['drop'] = dp.copy()
        S['upd'](T, dp, 1.4)
    return update
