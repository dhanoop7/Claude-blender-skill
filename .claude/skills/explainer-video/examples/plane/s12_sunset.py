"""65.5-70.5 A passenger's point of view out of a round cabin window at sunset: their hand resting on the sill, the
wing below catching the last light over a glowing cloud sea. The slow push ends on the round window (loops to the hook)."""
import bpy, math
from lib import *
from mathutils import Vector
import planes as PL, cabin as CB, people as PP

START, END = 65.5, 70.5
TRACK = {}


def build():
    S = sky(elev=1.2, azim=-25, strength=0.6, dust=2.2, air=1.4, ozone=2.0, sat=1.7, ground=(0.55, 0.38, 0.36))
    bpy.context.scene.view_settings.exposure = -0.8
    sn = sun(energy=3.0, elev=1.2, azim=-25, color=(1.0, 0.55, 0.28))
    sea, emp = PL.cloud_sea('sea', z=-650, seed=4, low=(0.35, 0.28, 0.42), high=(1.0, 0.72, 0.55), warm=(1.0, 0.55, 0.3), emit=0.35)
    sea.data.materials[0].node_tree.nodes[sea.data.materials[0]['haze']].inputs['Color'].default_value = (1.0, 0.62, 0.42, 1)
    j = PL.modern_jet('jet', windows=False)
    j.location = (-3.0, -2.0, -0.55)
    for o in bpy.data.objects:
        if o.name == 'jet' or o.name.endswith('-1') or o.name.startswith('jet_fin') or o.name.startswith('jet_hs'):
            o.hide_render = True
    # cabin wall with two windows; sill / armrest ledge under the hero window
    beige = CB.plastic_mat('cabin_plastic', (0.62, 0.58, 0.53))
    W1 = CB.Window('win', panel=(0.95, 1.6), plastic=beige); W1.set(0.3, 0.43, 0.14)
    W2 = CB.Window('win2', panel=(0.95, 1.6), plastic=beige); W2.set(0.3, 0.43, 0.14)
    for o in (W2.wall, W2.pane): o.location.x = -0.95
    sill = cube('sill', (1.9, 0.14, 0.05), (-0.45, -0.07, -0.34), beige, bevel=0.02)
    seat = cube('seat', (0.12, 0.5, 0.75), (0.72, -0.45, -0.25), flat('seatfab', (0.08, 0.1, 0.16), 0.9), bevel=0.05)
    fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); link(fill)
    fill.data.energy = 5; fill.data.size = 1.0; fill.data.color = (0.7, 0.75, 1.0)
    fill.location = (0.6, -1.4, 0.8); fill.rotation_euler = (math.radians(55), 0, math.radians(20))
    glow = bpy.data.objects.new('glow', bpy.data.lights.new('glow', 'AREA')); link(glow)
    glow.data.energy = 18; glow.data.size = 0.35; glow.data.color = (1.0, 0.55, 0.3)
    glow.location = (0, 0.06, 0.0); glow.rotation_euler = (math.radians(90), 0, 0)
    # passenger: seated facing -X, the window on their right; camera at their eyes
    p = PP.person(seed=2, coat=None, suit='male_casualsuit03', hair='short04')
    c = camera(26, fstop=2.8)
    c.data.clip_start = 0.12

    def update(tl):
        T = tl + START
        PP.pose(p, (0.42, -0.5, -1.55), yaw=-math.pi / 2 + 0.12, lean=-0.05, head=(0.0, 0.0))
        PP.fk_arm(p, 'R', (0.07, -0.1, -0.29), twist=20, elbow_drop=0.18, elbow_out=0.05, wrist_pitch=-10)
        bpy.context.view_layer.update()
        emp.location = (4 * 977 + 60 * T, 4 * 331, 0)
        k = ease_io(rng(T, START, END + 0.6))
        eye = Vector((0.36, -0.52, 0.08))
        pos = eye.lerp(Vector((0.16, -0.36, 0.04)), k)
        look = Vector((0.03, 0.4, -0.16)).lerp(Vector((0.0, 0.5, -0.06)), k)
        place(c, pos + shake(T * 1.2, 0.5, 6.0) * 0.08, look, roll=math.radians(lerp(-4, 0, k)), focus=(Vector((0, 0, 0)) - pos).length)
        TRACK['win'] = Vector((0, 0, 0))
    return update
