"""When it hits you, it splashes: a raindrop lands in an open palm and spreads out in a crown."""
import bpy, math
from mathutils import Vector, Matrix
from lib import *
from rain import *
from props import splash_crown, burst_droplets
from stage import street_stage, key_area
import people as P
START, END = 48.2, 52.5
TRACK = {}
HIT = 49.45
TEST = False
TW = -75.0


def build():
    S = street_stage(seed=3, x0=-25, length=60, rain_n=2000, rain_half=(3, 3, 3))
    w = P.person(seed=3, coat=(1.0, 0.74, 0.02), male=False, hair='ponytail01', suit='female_casualsuit01', hood=False)
    d, ds = drop_mesh('hero', 0.0045, water_mat('pdrop'))
    cw, setc = splash_crown('crown', water_mat('pcrown', glow=0.1), 16, 5)
    burst = burst_droplets('pb', 24, water_mat('pbd'))
    key = key_area((0.6, -1.2, 2.0), (0.2, -0.5, 1.2), energy=80, size=1.0, color=(0.9, 0.95, 1.0))
    cam = camera(60, 4)
    PP = Vector((0, 0, 0.15))

    def update(t):
        T = t + START
        hand = PP + Vector((-0.2, -0.42, 1.18))
        P.pose(w, PP, 0.0, head=(0.35, -0.2), hands={'R': hand, 'L': PP + Vector((0.25, -0.02, 0.95))}, elbows_out=0.05)
        bpy.context.view_layer.update()
        tw = lerp(-90, 270, rng(T, START, END)) if TEST else TW
        from uw import curl
        curl(w, 'R', -0.08, -0.05, 0.4)
        M = P.fk_arm(w, 'R', hand, tw)
        wr = w['rig'].pose.bones['wrist.R']
        palm = M @ Vector((0, wr.length * 1.7, 0)) + Vector((0, 0, 0.03))
        if T < HIT:
            dp = palm + Vector((0, 0, (HIT - T) * 0.55 + 0.004)); ds(-0.15, 0.3, T, 0.0045); d.hide_render = False
        else:
            d.hide_render = True; dp = palm
        cw.location = palm - Vector((0, 0, 0.004)); cw.scale = (0.012, 0.012, 0.012)
        setc(rng(T, HIT, HIT + 1.4))
        burst(rng(T, HIT, HIT + 1.2), palm + Vector((0, 0, 0.004)), 0.01)
        u = smooth(rng(T, START, END))
        a = math.radians(lerp(-150, -120, u))
        cp = palm + Vector((math.cos(a) * 0.38, math.sin(a) * 0.38, lerp(0.3, 0.24, u)))
        place(cam, cp, palm + Vector((0, 0, 0.01)), focus=(palm - cp).length)
        TRACK['drop'] = dp.copy()
        S['upd'](T, cp, 1.5)
    return update
