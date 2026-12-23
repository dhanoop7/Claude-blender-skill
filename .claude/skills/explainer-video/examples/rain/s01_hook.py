"""Hook: storm sky over a wet colourful street; a raindrop falls toward a woman in a yellow raincoat looking up; slow-mo close-up."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from stage import street_stage, key_area
import people as P
START, END = 0.0, 5.28
TRACK = {}
HOOK = {}
PP = Vector((0.0, 2.0, 0.0))


def build():
    S = street_stage(seed=2, flashes=(0.05, 3.35), x0=-25, length=70)
    w = P.person(seed=3, coat=(1.0, 0.74, 0.02), male=False, hair='ponytail01', suit='female_casualsuit01', hood=False)
    w2 = P.person(seed=6, coat=(0.1, 0.45, 0.95), male=True, hood=True, skirt=True)
    dmat = water_mat('hero', glow=0.0)
    d, ds = drop_mesh('hero', 0.02, dmat)
    key = key_area((1.5, 0.6, 3.0), PP + Vector((0, 0, 1.6)), energy=0, size=1.5, color=(0.8, 0.9, 1.0))
    rim = key_area((-1.0, 3.6, 2.6), PP + Vector((0, 0, 1.7)), energy=0, size=1.0, color=(0.7, 0.85, 1.0))
    cam = camera(18, 8)
    HOOK.update(S=S, cam=cam, w=w, drop=d)

    def update(t):
        T = t + START
        P.pose(w, PP, 0.0, head=(-0.62, 0.05))
        P.pose(w2, (-4.5, 6.5, 0), math.radians(-70), lean=-0.05)
        bpy.context.view_layer.update()
        hp = P.head_pt(w, 0.02) + Vector((0, -0.09, 0.03))
        if T < 2.9:
            k = smooth(rng(T, 0.0, 2.9))
            z = lerp(14.0, hp.z + 1.4, ease_in(rng(T, 0.0, 2.9)) * 0.85 + 0.15 * rng(T, 0, 2.9))
            dp = Vector((hp.x + 0.03, hp.y - 0.02, z))
            ds(-0.25, 0.3, T, 0.05)
            cp = vlerp((1.1, -3.6, 0.3), (0.55, -1.6, 1.05), k)
            lk = vlerp((-0.3, 2.5, 9.0), PP + Vector((0, 0, 2.4)), smooth(rng(T, 0.4, 2.9)))
            cam.data.lens = lerp(16, 24, k)
            place(cam, cp, lk, roll=math.radians(-3), focus=(PP + Vector((0, 0, 1.5)) - cp).length)
            cam.data.dof.aperture_fstop = 8
            key.data.energy = 0; rim.data.energy = 0
        else:
            u = rng(T, 2.9, 5.28)
            dp = hp + Vector((0.0, -0.1, lerp(0.62, 0.12, ease_in(u) * 0.5 + u * 0.5)))
            ds(-0.05, 0.6, T * 0.3, 0.02)
            cp = hp + Vector((lerp(0.48, 0.36, u), lerp(-0.66, -0.56, u), lerp(-0.06, 0.0, u)))
            lk = hp + Vector((0.02, -0.08, lerp(0.15, 0.1, u)))
            cam.data.lens = 50
            place(cam, cp, lk, focus=(hp - cp).length)
            cam.data.dof.aperture_fstop = 4
            key.data.energy = 120; rim.data.energy = 220
        d.location = dp
        TRACK['drop'] = dp.copy()
        if HOOK.get('own_rain', True): S['upd'](T, cam.location + Vector((0, 4, 0)), 9.0 if T < 2.9 else 1.2)
    return update
