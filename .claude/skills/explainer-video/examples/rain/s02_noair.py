"""NO AIR: ride down beside a raindrop falling past a tall apartment facade, accelerating toward the street."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from stage import street_stage
import people as P
START, END = 5.28, 9.6
TRACK = {}


def build():
    S = street_stage(seed=5, x0=-30, length=70, floors=(8, 11), rain_n=1500)
    fast, set_f, _ = rain_field(900, (4, 4, 6), r=0.0009, length=1.4, alpha=0.3, emit=0.7, name='fast', seed=9)
    ppl = [P.person(seed=s, coat=c, hood=True) for s, c in ((1, (0.95, 0.2, 0.3)), (4, (0.1, 0.55, 0.95)))]
    d, ds = drop_mesh('hero', 0.03, water_mat('hero2', glow=0.05))
    cam = camera(22, 11)

    def update(t):
        T = t + START
        u = rng(T, START, END)
        z = lerp(32.0, 2.2, 0.25 * u + 0.75 * u * u)
        vel = (32 - 2.2) * (0.25 + 1.5 * u) / (END - START)
        dp = Vector((2.2, 4.4, z))
        ds(-0.1, 0.4, T, 0.03)
        cp = dp + Vector((-0.42, -0.6, 0.45))
        lk = dp + Vector((0.5, 0.9, -1.6))
        place(cam, cp, lk, roll=math.radians(4 * math.sin(T * 1.3)), focus=(dp - cp).length)
        d.location = dp; TRACK['drop'] = dp.copy()
        P.pose(ppl[0], (3.5, 2.5, 0.15), math.radians(20)); P.pose(ppl[1], (-1.0, -3.5, 0.15), math.radians(160))
        S['upd'](T, cp, 9.0)
        set_f(T, cp + Vector((0, 1.5, -1.0)), -vel * 0.9)
    return update
