"""41.8-46.2 Side-by-side stress panels: a square hole (top) and a round hole (bottom) in aluminium sheet. Flow lines draw
on and pulse; the heat map fades in: lines bunch up and glow red at the square's corners but stream smoothly around the
round hole, which stays green. The camera pushes into the hottest corner ("one tiny spot")."""
import bpy, math
from lib import *
from mathutils import Vector
import stress as ST, stage as SG

START, END = 41.8, 46.2
TRACK = {}
SZ = 1.1


def build():
    SG.studio(top=(0.008, 0.02, 0.045), bottom=(0.0, 0.004, 0.012), bokeh=50, dist=4.0, spread=(4, 4), warm=0.1, size=1.3, depth=4)
    mats = {}
    for k, (nm, a, rc, z) in enumerate((('square', 0.15, 0.004, 0.64), ('round', 0.15, 0.15, -0.64))):
        o = ST.plate_mesh(nm, a, a, rc, SZ, 200)
        o.location = (0, 0, z); o.rotation_euler = (math.radians(90), 0, 0)
        m = ST.stress_mat(nm + '_m', [nm], corners=[(0.5 + sx * 0.15, 0.5 + sy * 0.15) for sx in (1, -1) for sy in (1, -1)] if nm == 'square' else None); o.data.materials.append(m)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012
        mats[nm] = m
    SG.key_area((-2.0, -2.5, 2.5), (0, 0, 0), 160, 3.0, (0.8, 0.9, 1.0))
    SG.key_area((2.5, -1.0, -1.5), (0, 0, 0), 90, 2.0, (1.0, 0.85, 0.7))
    c = camera(50, fstop=4.0)
    corner = Vector((0.15 * SZ, -0.01, 0.64 + 0.15 * SZ))
    TRACK['sq'] = Vector((0, 0, 0.64 + 0.55 * SZ)); TRACK['rd'] = Vector((0, 0, -0.64 - 0.55 * SZ)); TRACK['corner'] = corner

    def update(tl):
        T = tl + START
        for nm, m in mats.items():
            ST.set_ctrl(m, lines=1.05 * ease_io(rng(T, 41.85, 42.9)), heat=smooth(rng(T, 42.4, 43.3)), phase=T * 7.0,
                        hot=(smooth(rng(T, 43.2, 43.8)) * (2.0 + 0.7 * math.sin(T * 9))) if nm == 'square' else 0.0)
        a = ease_io(rng(T, 41.8, 43.6)); b = ease_io(rng(T, 43.7, 46.2))
        pos = vlerp((0.9, -3.6, -0.2), (0.45, -3.25, 0.05), a).lerp(corner + Vector((0.25, -0.95, 0.12)), b)
        look = vlerp((0.0, 0, -0.05), (0.0, 0, 0.0), a).lerp(corner, b)
        place(c, pos, look, roll=math.radians(lerp(-3, 2, a) + 4 * b), focus=(look - pos).length)
    return update
