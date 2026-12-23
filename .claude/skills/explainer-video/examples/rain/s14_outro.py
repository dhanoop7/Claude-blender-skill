"""Outro: rain rings in a puddle, crane up to the exact opening frame of the hook so the video loops."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
import s01_hook as H
START, END = 81.3, 85.4
TRACK = {}


def build():
    upd01 = H.build()
    H.HOOK['own_rain'] = False
    S, cam = H.HOOK['S'], H.HOOK['cam']

    def update(t):
        T = t + START
        upd01(0.0)
        k = ease_io(rng(T, START + 0.3, END))
        # end pose == hook t=0: cp (1.1,-3.6,0.3), look (-0.3,2.5,9.0), lens 16, roll -3
        p0 = Vector((0.6, -2.2, 0.35)); l0 = Vector((0.9, -1.2, 0.0))
        cp = vlerp(p0, (1.1, -3.6, 0.3), k)
        lk = vlerp(l0, (-0.3, 2.5, 9.0), k)
        cam.data.lens = lerp(30, 16, k)
        place(cam, cp, lk, roll=math.radians(-3) * k, focus=lerp(1.2, (Vector((0, 2, 1.5)) - cp).length, k))
        cam.data.dof.aperture_fstop = lerp(2.8, 8, k)
        TRACK['drop'] = H.HOOK['drop'].location.copy()
        S['upd'](T - END, cam.location + Vector((0, 4, 0)), 9.0)
    return update
