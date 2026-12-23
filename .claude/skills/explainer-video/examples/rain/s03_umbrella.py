"""NO AIR: drops at 700 km/h punch straight through an umbrella."""
import bpy, math, random
from mathutils import Vector
from lib import *
from rain import *
from props import umbrella, splash_crown
from stage import street_stage
import people as P
START, END = 9.6, 12.6
TRACK = {}
HOLES = [(0.3, 0.18, 0.12), (0.75, -0.22, -0.05), (1.1, 0.05, 0.3), (1.45, -0.3, 0.2), (1.8, 0.2, -0.28), (2.1, -0.08, -0.32), (2.35, 0.36, 0.0), (2.6, -0.4, -0.12)]


def build():
    S = street_stage(seed=7, x0=-25, length=60)
    w = P.person(seed=5, coat=(0.08, 0.35, 0.9), hood=False, hair='short04', skirt=True)
    ug, holes, can = umbrella(0.62, 8, (1.0, 0.18, 0.42))
    sm = water_mat('streakdrop', glow=0.6)
    streaks = [cylinder(f'sd{i}', 0.006, 0.9, (0, 0, -50), (0, 0, 0), sm, seg=8) for i in range(len(HOLES))]
    crowns = [splash_crown(f'cr{i}', sm, 12, i) for i in range(len(HOLES))]
    cam = camera(20, 8)
    PP = Vector((0, 0, 0.15))

    def update(t):
        T = t + START
        yaw = math.radians(-15)
        P.pose(w, PP, yaw, head=(-0.2, 0.1), hands={'R': PP + Vector((-0.12, -0.28, 1.22)), 'L': PP + Vector((0.28, -0.02, 0.95))})
        from uw import curl
        curl(w, 'R', 0.9, 0.7)
        bpy.context.view_layer.update()
        hand = w['ik']['handR'].location
        ug.location = hand + Vector((0, 0, 0.9)); ug.rotation_euler = (math.radians(4), math.radians(-6), 0)
        bpy.context.view_layer.update()
        hs = []
        M = ug.matrix_world
        for i, (th, hx, hy) in enumerate(HOLES):
            ht = START + th
            k = smooth(rng(T, ht, ht + 0.06))
            hs.append((hx, hy, k))
            # canopy point (approx) and streak drop passing through it
            pc = M @ Vector((hx, hy, -0.38 * 0.62 * ((math.hypot(hx, hy) / 0.62) ** 1.8)))
            dz = (ht - T) * 190.0
            sd = streaks[i]
            if -0.03 < T - ht + 0.03 < 0.35:
                sd.location = pc + Vector((0, 0, dz)); sd.hide_render = False
            else:
                sd.hide_render = True
            g = pc.z - PP.z - 0.15
            hit = ht + g / 190.0
            crowns[i][0].location = Vector((pc.x, pc.y, 0.16)); crowns[i][0].scale = (0.06, 0.06, 0.06)
            crowns[i][1](rng(T, hit, hit + 0.5))
        holes(hs)
        top = ug.matrix_world.translation
        if T < 11.0:
            u = smooth(rng(T, START, 11.0))
            cp = top + Vector((lerp(0.45, 0.3, u), lerp(-0.55, -0.4, u), -1.0))
            lk = top + Vector((-0.05, 0.12, -0.05))
            cam.data.lens = 16
            place(cam, cp, lk, roll=math.radians(lerp(0, 25, u)), focus=0.8)
            cam.data.dof.aperture_fstop = 5.6
        else:
            u = smooth(rng(T, 11.0, END))
            a = math.radians(lerp(-40, -20, u))
            cp = PP + Vector((math.sin(a) * -1.55, -math.cos(a) * 1.55, lerp(1.0, 1.2, u)))
            lk = PP + Vector((0, 0, lerp(1.75, 1.7, u)))
            cam.data.lens = 22
            place(cam, cp, lk, focus=(lk - cp).length)
            cam.data.dof.aperture_fstop = 8
        TRACK['drop'] = ug.matrix_world.translation + Vector((0, 0, 0.35))
        S['upd'](T, cp, 9.0)
    return update
