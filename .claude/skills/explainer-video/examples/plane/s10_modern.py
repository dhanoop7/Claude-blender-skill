"""50.7-56.9 A modern jet above the clouds. Close on its window row: the square windows morph into rounded ones while a
stress overlay on the skin turns from red-cornered to smooth green flow. Then the camera pulls back to reveal the whole
airliner cruising over a sunlit cloud sea ("every passenger jet since has rounded windows")."""
import bpy, bmesh, math
from lib import *
from mathutils import Vector, Matrix
import planes as PL, stress as ST, cabin as CB

START, END = 50.7, 56.9
TRACK = {}
R = 2.0
ANG = math.radians(74)
XS = [11.0 - 0.95 * i for i in range(22)]
HERO = 8
S = 1.31
MORPH = (50.85, 52.5)


def panes_mesh(me, w, h, r):
    bm = bmesh.new()
    for side in (-1, 1):
        for x0 in XS:
            vs = []
            for px, py in CB.rrect(w, h, r, 8):
                a = ANG + py / R
                rr = R + 0.012
                vs.append(bm.verts.new((x0 + px, side * rr * math.sin(a), rr * math.cos(a))))
            try: bm.faces.new(vs if side < 0 else list(reversed(vs)))
            except ValueError: pass
    bm.to_mesh(me); bm.free(); me.update()


def surf(x, a=ANG, off=0.0, side=-1):
    return Vector((x, side * (R + off) * math.sin(a), (R + off) * math.cos(a)))


def build():
    S_ = sky(elev=40, azim=-60, strength=0.62, dust=0.2, sat=1.4)
    sn = sun(energy=5.0, elev=40, azim=-60, color=(1.0, 0.95, 0.88))
    sea, emp = PL.cloud_sea('sea', z=-280, seed=9)
    j = PL.modern_jet('jet', windows=False)
    glass = PL.glass_dark()
    win = link(bpy.data.objects.new('wins', bpy.data.meshes.new('wins'))); win.data.materials.append(glass)
    # stress overlay patch around the hero window (local x = hoop, y = fuselage axis, z = outward)
    sm = ST.stress_mat('ovl', ['win_square', 'win_round'], fade=(0.3, 0.5), corners=[(0.5 + a * 0.13, 0.5 + b * 0.13) for a in (1, -1) for b in (1, -1)], glow_r=0.07)
    ov = link(bpy.data.objects.new('ovl', bpy.data.meshes.new('ovl'))); ov.data.materials.append(sm)
    x0 = XS[HERO]; n = Vector((0, -math.sin(ANG), math.cos(ANG))); t = Vector((0, -math.cos(ANG), -math.sin(ANG)))
    M = Matrix((t, Vector((1, 0, 0)), n)).transposed().to_4x4(); M.translation = surf(x0, off=0.008)
    ov.matrix_world = M
    ov.visible_shadow = False
    state = {'key': None}
    c = camera(40, fstop=5.6)

    def set_shape(m):
        w, h, r = lerp(0.34, 0.29, m), lerp(0.34, 0.39, m), lerp(0.01, 0.13, m)
        key = round(m, 3)
        if key == state['key']: return
        state['key'] = key
        old = win.data; me = bpy.data.meshes.new('wins'); panes_mesh(me, w, h, r); me.materials.append(glass); win.data = me; bpy.data.meshes.remove(old)
        a, b, rc = lerp(0.13, 0.15, m), lerp(0.13, 0.11, m), lerp(0.004, 0.1, m)
        tmp = ST.plate_mesh('tmp', a, b, rc, S, 150, curve_r=R)
        old = ov.data; ov.data = tmp.data; ov.data.materials.clear(); ov.data.materials.append(sm)
        bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)

    def update(tl):
        T = tl + START
        m = ease_io(rng(T, *MORPH))
        set_shape(m)
        ST.set_ctrl(sm, mix=m, heat=smooth(rng(T, 50.75, 51.1)) * (1 - smooth(rng(T, 53.0, 53.7))),
                    lines=1.05 * ease_io(rng(T, 50.75, 51.5)), phase=T * 7.0, hot=2.2 * (1 - m) * smooth(rng(T, 50.8, 51.2)))
        emp.location = (9 * 977 - 240 * T, 9 * 331, 0)
        j.rotation_euler = (math.radians(1.5 * math.sin(T * 0.7)), math.radians(1.0), 0)
        # camera: close on the hero window, then a long pull-back to the whole jet
        p_close = surf(x0 + 0.9, off=2.3) + Vector((0, 0, 0.35)); l_close = surf(x0 + 0.25, off=0.0)
        p_far = Vector((-6, -58, 9)); l_far = Vector((0.5, 0, -1.0))
        k = ease_io(rng(T, 53.3, 56.9))
        kk = k ** 0.55
        pos = p_close.lerp(p_far, kk) + Vector((0.4 * math.sin(T * 0.8), 0, 0)) * (1 - k)
        look = l_close.lerp(l_far, ease_io(rng(T, 53.3, 55.4)))
        c.data.lens = lerp(40, 30, k)
        place(c, pos, look, roll=math.radians(lerp(-8, 3, k)), focus=(look - pos).length)
        TRACK['win'] = surf(x0, off=0.0)
    return update
