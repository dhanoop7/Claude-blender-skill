"""0-6.0 HOOK: cabin window close-up, clouds sliding past; the round window morphs to a sharp square, then a red crack
shoots from its top-right corner ("cost lives")."""
import bpy, math
from lib import *
from mathutils import Vector
import planes as PL, cabin as CB

START, END = 0.0, 6.0
TRACK = {}
MORPH = (2.05, 3.2)
CRACK = (4.42, 5.05)


def build():
    S = sky(elev=46, azim=200, strength=0.6, dust=0.15, sat=1.4)
    sn = sun(energy=4.5, elev=46, azim=200, color=(1.0, 0.93, 0.84))
    sea, emp = PL.cloud_sea('sea', z=-260, seed=2, noise=300.0, amp=70.0)
    bpy.context.scene.view_settings.exposure = -0.6
    W = CB.Window('win')
    # warm cabin fill from behind the camera + a cool bounce from the window
    fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); link(fill)
    fill.data.energy = 14; fill.data.size = 1.2; fill.data.color = (1.0, 0.9, 0.78)
    fill.location = (-0.4, -1.4, 0.6); fill.rotation_euler = (math.radians(60), 0, math.radians(-20))
    bounce = bpy.data.objects.new('bounce', bpy.data.lights.new('bounce', 'AREA')); link(bounce)
    bounce.data.energy = 4; bounce.data.size = 0.3; bounce.data.color = (0.8, 0.9, 1.0)
    bounce.location = (0, 0.05, 0); bounce.rotation_euler = (math.radians(90), 0, 0)
    red = flat('crackred', (1.0, 0.0, 0.0), 0.4, emit=2.2)
    w1, h1 = 0.4, 0.4
    c0 = (w1 / 2 + 0.035, h1 / 2 + 0.035)
    cr_wall = CB.crack_obj('crw', CB.crack_paths(c0, (1, 0.8), seed=4, n=7, length=0.17, step=0.01), -0.0095, red, 0.0032)
    pc = (w1 * 0.82 / 2 - 0.004, h1 * 0.82 / 2 - 0.004)
    cr_pane = CB.crack_obj('crp', CB.crack_paths(pc, (-1, -0.7), seed=9, n=5, length=0.22, step=0.012), 0.1, red, 0.0018)
    # connector: crack runs from the pane-opening corner up the reveal bevel to the wall corner
    import random as _r
    rr = _r.Random(5); pts = []
    keys = [(0.164, 0.108, 0.164), (0.188, 0.07, 0.19), (0.2105, 0.016, 0.2105), (0.236, -0.008, 0.236)]
    for a, b in zip(keys[:-1], keys[1:]):
        for q in range(6):
            u = q / 6; pv = Vector(a).lerp(Vector(b), u)
            pts.append(pv + Vector((rr.uniform(-0.004, 0.004), 0, rr.uniform(-0.004, 0.004))) * (0 < q))
    pts.append(Vector(keys[-1]))
    cu = bpy.data.curves.new('crcon', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0032; cu.bevel_resolution = 1; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for pp, q in zip(sp.points, pts): pp.co = (q.x, q.y - 0.004, q.z, 1)
    cu.bevel_factor_mapping_end = 'SPLINE'; cu.materials.append(red)
    con = link(bpy.data.objects.new('crcon', cu)); con['delay'] = 0.0
    TRACK['corner'] = Vector((c0[0], -0.01, c0[1]))
    c = camera(30)

    def update(t):
        m = ease_io(rng(t, *MORPH))
        W.set(lerp(0.3, w1, m), lerp(0.43, h1, m), lerp(0.14, 0.002, m))
        k = ease_out(rng(t, *CRACK))
        CB.set_crack([con], min(1.0, k / 0.3)); CB.set_crack(cr_wall, clamp((k - 0.22) / 0.78)); CB.set_crack(cr_pane, k)
        emp.location.x = 2 * 977 + 55 * t   # clouds stream past (plane flies along -X)
        push = ease_io(rng(t, 0, 3.3))
        pos = vlerp((0.12, -0.86, 0.06), (0.03, -0.66, 0.01), push)
        look = vlerp((0.0, 1.0, -0.2), (0.03, 1.0, -0.15), push)
        cz = ease_io(rng(t, 3.3, 4.6))   # drift toward the top-right corner where the crack starts
        pos = pos.lerp(Vector((0.1, -0.8, 0.09)), cz); look = look.lerp(Vector((0.13, 1.0, 0.0)), cz)
        sh = shake(t * 9, 1.6 * (rng(t, CRACK[0], CRACK[0] + 0.05) - rng(t, CRACK[0] + 0.1, CRACK[1] + 0.5)), 1.0)
        place(c, pos + sh * 0.25, look, roll=math.radians(lerp(-2.5, 1.0, push)))
    return update
