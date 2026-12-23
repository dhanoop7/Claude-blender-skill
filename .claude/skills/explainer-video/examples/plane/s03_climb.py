"""10.9-14.7 The jet climbs above a sunlit cloud sea ("higher and faster"): a chase camera swings from low front-quarter
to the side while the clouds stream backwards underneath."""
import bpy, math
from lib import *
from mathutils import Vector
import planes as PL, env as EV

START, END = 10.9, 14.7
TRACK = {}


def build():
    S = sky(elev=42, azim=-120, strength=0.62, dust=0.2, sat=1.4)
    sn = sun(energy=5.0, elev=42, azim=-120, color=(1.0, 0.94, 0.85))
    sea, emp = PL.cloud_sea('sea', z=-320, seed=5)
    EV.cumulus((0, 0, 0), n=10, dist=(3000, 7000), h=(-250, 150), size=(1200, 2600), seed=8, bright=1.1)
    j = PL.comet('comet')
    c = camera(35, fstop=8)

    def update(tl):
        k = ease_io(rng(tl, 0, 3.8))
        pitch = math.radians(lerp(13, 8, k)); bank = math.radians(lerp(-8, 4, k))
        j.location = (0, 0, 0); j.rotation_euler = (bank, -pitch, 0)
        emp.location = (5 * 977 - 230 * tl, 5 * 331, 0)   # clouds stream backwards
        sea.location.z = -320 - 18 * tl                     # and drop away as it climbs
        az = math.radians(lerp(35, 95, k)); d = lerp(44, 52, k); h = lerp(-9, 4, k)
        pos = Vector((math.cos(az) * d, -math.sin(az) * d, h))
        look = Vector((lerp(3, -1, k), 0, lerp(0.5, 0, k)))
        place(c, pos + shake(tl * 3, 1.2, 4.0) * 8, look, roll=math.radians(lerp(-6, 2, k)))
    return update
