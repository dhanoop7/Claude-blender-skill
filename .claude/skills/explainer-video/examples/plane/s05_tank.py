"""21.7-29.8 Engineers lower a whole fuselage by gantry crane into a giant indoor water tank; then the water level pulses
up and down again and again (pressure cycles) while the camera cranes down behind engineers on the catwalk."""
import bpy, math
from lib import *
from mathutils import Vector
import planes as PL, hangar as HG, people as PP

START, END = 21.7, 29.8
TRACK = {}
PULSE = 25.2 - START


def build():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.32, 0.3, 0.27, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    Hd = HG.hall()
    f = PL.comet('test', windows=True)
    for o in bpy.data.objects:
        if o.name.startswith('test_') and any(k in o.name for k in ('wing', '_hs', '_in', '_nz', '_ni')):
            o.hide_render = True
    # daylight from big side windows high on the +Y wall (soft blue fill)
    win = bpy.data.objects.new('winlight', bpy.data.lights.new('winlight', 'AREA')); link(win)
    win.data.shape = 'RECTANGLE'; win.data.size = 80; win.data.size_y = 8; win.data.energy = 60000; win.data.color = (0.75, 0.85, 1.0)
    win.location = (0, 38, 24); win.rotation_euler = (math.radians(-60), 0, 0)
    eng = []
    for i, (x, seed, suit) in enumerate(((-8.6, 1, 'male_worksuit01'), (-7.4, 2, 'male_casualsuit04'), (-3.8, 3, 'male_worksuit01'))):
        p = PP.person(seed=seed, coat=None, suit=suit, hair='short01')
        HG.hard_hat(p, (0.95, 0.95, 0.92) if i != 1 else (0.9, 0.75, 0.1))
        eng.append((p, x))
    c = camera(28, fstop=4.0)
    H = Hd['H']

    def update(tl):
        lower = ease_io(rng(tl, 0.0, 3.4))
        fz = lerp(11.5, -0.55, lower)
        cyc = max(0.0, tl - PULSE)
        amp = smooth(rng(tl, PULSE, PULSE + 0.4))
        wave = math.sin(cyc * 2 * math.pi / 0.95)
        f.location = (0, 0, fz + 0.04 * amp * wave)
        br = 1 + 0.012 * amp * max(0.0, wave)
        f.scale = (1, br, br)
        Hd['water'].location.z = 0.32 * amp * wave
        HG.set_crane(Hd, fz + 6.8 + 0.4 * (1 - lower), fz)
        for k, (p, x) in enumerate(eng):
            look_t = 0.15 * math.sin(tl * 0.7 + k)
            PP.pose(p, (x, -(HG.TANK['Wd'] / 2 + 1.75), H + 0.12), yaw=math.pi + [0.25, -0.15, 0.1][k] + look_t * 0.3, lean=-0.06,
                    head=(-0.25 if k != 1 else -0.1, 0))
        k = ease_io(rng(tl, 0, 8.1))
        pos = vlerp((-32, -22, 17), (-12.0, -12.4, 5.6), k)
        look = vlerp((2, 2, 1.5), (3, 1.5, 0.2), k)
        place(c, pos + shake(tl * 2, 1.0, 3.0) * 3, look, roll=math.radians(lerp(-4, 0, k)), focus=(Vector((0, 0, 0.5)) - pos).length)
        TRACK['fus'] = Vector((2, 0, fz + 1.5))
    return update
