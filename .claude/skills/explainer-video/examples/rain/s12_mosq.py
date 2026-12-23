"""Super slow motion: a raindrop hits a hovering mosquito; it rides the drop, slips off and flies away."""
import bpy, math
from mathutils import Vector
from lib import *
from rain import *
from props import mosquito
from stage import studio, key_area
START, END = 62.2, 74.8
TRACK = {}
HIT, SLIP, FLY = 67.95, 72.7, 73.45
MS = 0.0095
DR = 0.0029


def build():
    studio(top=(0.05, 0.17, 0.2), bottom=(0.01, 0.04, 0.05), bokeh=45, dist=0.18, spread=(0.14, 0.12), warm=0.3, size=0.05, depth=0.3)
    key_area((0.06, -0.05, 0.08), (0, 0, 0), energy=4, size=0.05, color=(1.0, 0.95, 0.88))
    key_area((-0.05, 0.06, 0.03), (0, 0, 0), energy=6, size=0.04, color=(0.45, 0.85, 1.0))
    mq, setm = mosquito(); mq.scale = (MS, MS, MS)
    d, ds = drop_mesh('drop', DR, water_mat('mdrop'), seg=64, rings=40)
    cam = camera(85, 3.2)

    def update(t):
        T = t + START
        hov = Vector((0.0015 * math.sin(T * 1.3), 0.001 * math.sin(T * 0.9), 0.0012 * math.sin(T * 1.7)))
        ride = 0.0
        if T < HIT:
            mp = hov.copy(); flap = 1.0; rot = (0, 0, math.radians(15 + 5 * math.sin(T)))
            dp = mp + Vector((0.0004, 0, DR * 1.4 + max(0.0, HIT - T) * 0.012))
        elif T < SLIP:
            k = T - HIT
            dp = Vector((0.0004, 0, DR * 1.4)) + hov * 0 - Vector((0, 0, k * 0.0016))
            mp = dp - Vector((0.0004, 0, DR * 1.15)); flap = 0.15; rot = (math.radians(-8), math.radians(10 * math.sin(k * 3)), math.radians(15))
        else:
            k = T - HIT
            dp = Vector((0.0004, 0, DR * 1.4)) - Vector((0, 0, k * 0.0016))
            s = T - SLIP
            base = dp - Vector((0.0004, 0, DR * 1.15))
            slide = Vector((-0.004 * smooth(rng(T, SLIP, FLY)), 0, -0.001 * smooth(rng(T, SLIP, FLY))))
            fly = max(0.0, T - FLY)
            mp = base + slide + Vector((-0.003 * fly, 0.001 * fly, 0.003 * fly * fly))
            flap = smooth(rng(T, SLIP + 0.3, FLY + 0.2)); rot = (0, math.radians(-15 * smooth(rng(T, FLY, FLY + 0.5))), math.radians(15 + 40 * smooth(rng(T, FLY, END))))
        mq.location = mp; mq.rotation_euler = rot
        setm(T * 0.12, flap)
        ds(0.4 if T >= HIT else 0.3, 0.5 + (1.0 if HIT <= T < HIT + 0.6 else 0), T * 0.3, DR)
        d.location = dp
        u = rng(T, START, END)
        foc = mp.lerp(dp, 0.5 * smooth(rng(T, HIT - 1.0, HIT)) * (1 - smooth(rng(T, SLIP, FLY))))
        a = math.radians(lerp(-75, -115, smooth(u)))
        dist = 0.06 - 0.012 * smooth(rng(T, HIT - 2, HIT))
        tgt = foc + Vector((0, 0, 0.001))
        cp = tgt + Vector((math.cos(a) * dist, math.sin(a) * dist, 0.008))
        place(cam, cp, tgt, focus=(foc - cp).length)
        TRACK['drop'] = dp.copy(); TRACK['mosq'] = mp.copy()
    return update
