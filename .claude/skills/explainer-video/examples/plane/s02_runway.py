"""6.0-10.9 The 1950s jet gleaming on the runway: a low tracking shot slides from the glinting nose along the polished
fuselage as it begins its take-off roll; ends rotating (nose lifting)."""
import bpy, math
from lib import *
from mathutils import Vector
import planes as PL, env as EV

START, END = 6.0, 10.9
TRACK = {}


def build():
    S = sky(elev=38, azim=-150, strength=0.6, dust=0.3, sat=1.35, ground=(0.3, 0.33, 0.25))
    sn = sun(energy=5.0, elev=38, azim=-150, color=(1.0, 0.92, 0.8))
    EV.airfield()
    EV.cumulus((0, 0, 0), n=16, dist=(2200, 5000), h=(300, 700), seed=3)
    j = PL.comet('comet', gear=True)
    c = camera(24, fstop=5.6)
    GZ = 2.76

    def update(tl):
        # take-off roll: x(t) = x0 + a t^2 / 2
        x = -30 + 0.5 * 3.4 * tl ** 2
        rot = ease_in(rng(tl, 3.7, 4.9)) * math.radians(7)
        j.location = (x, 0, GZ + max(0, (tl - 4.2)) * 0.8 * ease_in(rng(tl, 4.2, 4.9)))
        j.rotation_euler = (0, -rot, 0)
        k = ease_io(rng(tl, 0, 4.9))
        cx = x + lerp(20, -4, k)
        pos = Vector((cx, lerp(-24, -27, k), lerp(0.9, 1.8, k)))
        look = Vector((x + lerp(10, 3, k), 0, lerp(2.6, 3.2, k)))
        place(c, pos + shake(tl * 6, 0.6, 2.0), look, roll=math.radians(lerp(3, -2, k)), focus=(look - pos).length)
        TRACK['nose'] = Vector((x + 14, 0, GZ))
    return update
