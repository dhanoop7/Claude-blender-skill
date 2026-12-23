"""Starter shots, also used by the speed test: a bright pop shot, a close-up, a full room (the heaviest kind). Replace with your own."""
from kit import *


@shot('s01', 0.0, 2.0)
def s01():
    look(32, gl=0.2, th=1.4); void((0.2, 0.3, 0.6), (0.1, 0.12, 0.3), 0.8); v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'
    R = rays(); T = tag('TEST'); g = metal('g', (0.95, 0.6, 0.2), 0.25); cyl('ped', 0.7, 0.3, (0, 0, 0.15), g, 64)
    area((-2, -3, 4), (0, 0, 1), 320, 1.0, (1, 0.95, 0.85)); area((3, -1, 2), (0, 0.5, 1.3), 160, 1, (0.6, 0.8, 1)); c = camera(45)

    def upd(t):
        R.rotation_euler = (0, t * 0.22, 0); k = pop(t, 0.3, 0.35, 1.6); T.scale = (max(k, 1e-3) * 2.4,) * 3; T.location = (0, -0.2, 2.2); T.rotation_euler = (0, swing(t, 0.5, 0.3), 0)
        u = smooth(t / 2); place(c, vlerp((0.9, -4.8, 1.5), (-0.6, -4.1, 1.7), u) + shake(t), (0, 0, 1.35), roll=math.radians(lerp(4, -3, u)))
    return upd


@shot('s02', 2.0, 4.0)
def s02():
    look(48, gl=0.4); void((0.0, 0.05, 0.06), (0.0, 0.01, 0.015), 1.0); p = lustig(); cinema(); c = camera(70, 2.0)

    def upd(t):
        pose(p, pos=(0, 0, 0), yaw=0, head=(0.04, 0.10 * math.sin(t * 1.5))); expr(p, smile=0.7 * smooth(t - 0.4), up=0.4 * smooth(t - 0.4), blink=blinks(t, 2.0))
        h = PP.head_pt(p); u = smooth(t / 2); pos = h + vlerp((0.50, -1.45, 0.05), (-0.15, -1.05, 0.0), u); place(c, pos + shake(t, 0.5), h + Vector((0, 0, -0.04)), focus=(pos - h).length)
    return upd


@shot('s03', 4.0, 6.0)
def s03():
    look(40, gl=0.35); m = salon(); chandelier((0, 0, 2.75), m['gilt'], m['bulb'], m['cream']); round_table((0, 0, 0), 0.8)
    P = [dealer(0), dealer(3)]; q = lustig()
    for s in (-1, 1): chair((s * 1.25, 0, 0), s * math.pi / 2)
    area((-2.2, -2.6, 2.8), (0, 0, 1), 150, 1.4, (1, 0.82, 0.62)); area((2.4, -2.0, 2.2), (0, 0, 1), 70, 1.6, (0.5, 0.65, 1)); c = camera(30)

    def upd(t):
        for p, s in zip(P, (-1, 1)): sit(p, (s * 1.20, 0, 0), s * math.pi / 2, hands={'L': (s * 0.62, s * 0.17, 0.79), 'R': (s * 0.62, -s * 0.17, 0.79)})
        pose(q, pos=(0, 1.35, 0), yaw=0, head=(0.1, 0.2 * math.sin(t * 2)))
        u = smooth(t / 2); place(c, vlerp((1.5, -3.6, 2.1), (-0.7, -2.8, 1.7), u) + shake(t, 0.6), (0, 0.4, 1.15), roll=math.radians(lerp(3, -2, u)))
    return upd
