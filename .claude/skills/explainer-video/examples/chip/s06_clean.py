"""30.6-37.9 A cleanroom bathed in yellow light; workers in white full-body suits (dark visors, no faces) among the tools.
Macro: a single dust speck floats toward the polished disc and is zapped."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *
from chip import *
import people as PP

START, END = 30.6, 37.9
CUT = 34.65
TRACK = {}
YEL = (1.0, 0.72, 0.18)


def bunny(seed, male=True):
    p = PP.person(seed=seed, coat=(0.9, 0.9, 0.9), male=male, hair='short02', suit='male_casualsuit06', skirt=True, hood=True)
    fab = gloss(f'tyvek{seed}', (0.86, 0.86, 0.84), 0.75)
    for o in [p['body']] + [p[k] for k in ('suit', 'shoes', 'hair') if p.get(k)] + list(p.get('parts', [])):
        if o is None: continue
        for i in range(len(o.data.materials)): o.data.materials[i] = fab
    for k in ('eyes', 'brows', 'lashes', 'teeth'):
        if p.get(k): hide(p[k])
    vis = sphere(f'visor{seed}', 0.1, mat=gloss('visor', (0.01, 0.012, 0.02), 0.05, coat=1.0), sub=3)
    vis.scale = (0.95, 0.55, 1.05)
    p['visor'] = vis
    return p


VZ = float(__import__('os').environ.get('VZ', '0.08'))


def place_visor(p):
    rig = p['rig']; pb = rig.pose.bones['head']
    M = rig.matrix_world @ pb.matrix
    p['visor'].location = M @ Vector((0, pb.length * 0.3, VZ))
    p['visor'].rotation_euler = M.to_euler()


def build():
    setup(samples=40, exposure=-1.3, look='AgX - High Contrast', glare_th=0.85, glare_str=0.45)
    void(top=(0.05, 0.035, 0.01), bottom=(0.01, 0.008, 0.002))
    rg = random.Random(6)
    # ---------------- corridor along +Y
    floor = gloss('cfloor', (0.4, 0.4, 0.38), 0.12)
    plane('floor', 4.4, 40, loc=(0, 12, 0), mat=floor)
    wall = gloss('cwall', (0.62, 0.62, 0.6), 0.3)
    for sx in (-1, 1):
        plane(f'wall{sx}', 3.2, 40, loc=(sx * 2.2, 12, 1.6), mat=wall).rotation_euler = (0, math.pi / 2, 0)
    ceil = gloss('ceil', (0.75, 0.75, 0.72), 0.5)
    plane('ceil', 4.4, 40, loc=(0, 12, 3.2), mat=ceil).rotation_euler = (math.pi, 0, 0)
    lamp = glow('lamp', YEL, 6.0)
    for j in range(26):
        y = -2 + j * 1.3
        box('lamp', (1.6, 0.25, 0.02), (0, y, 3.19), lamp)
        box('grid', (4.4, 0.04, 0.03), (0, y + 0.65, 3.18), metal('gridm', (0.5, 0.5, 0.5), 0.4))
    tool = gloss('tool', (0.88, 0.88, 0.85), 0.3)
    dark = gloss('toolwin', (0.02, 0.025, 0.03), 0.05, coat=1.0)
    scr = glow('scr', CYAN, 3.0)
    for sx in (-1, 1):
        for j in range(12):
            y = j * 2.4
            box('tool', (1.2, 2.1, 2.2), (sx * 1.55, y, 1.1), tool, bevel=0.04)
            box('win', (0.02, 1.2, 0.7), (sx * 0.94, y, 1.35), dark)
            box('scr', (0.02, 0.32, 0.22), (sx * 0.94, y + 0.75, 1.45), scr)
            box('base', (1.25, 2.15, 0.12), (sx * 1.55, y, 0.06), metal('basem', (0.3, 0.3, 0.3), 0.4))
    for j in range(8):
        point((0, 1 + j * 3.5, 2.6), 300, YEL, 0.6)
    workers = []
    W1 = bunny(1); W2 = bunny(2); W3 = bunny(5, male=False)
    workers = [(W1, 'walk', Vector((0.25, 9.0, 0)), math.pi), (W2, 'tool', Vector((-0.42, 4.2, 0)), -math.pi / 2), (W3, 'tool', Vector((0.45, 12.5, 0)), math.pi / 2)]
    A = [o for o in bpy.data.objects]
    # ---------------- macro: wafer + dust (x = 30)
    O = Vector((30, 0, 0))
    bench = gloss('bench', (0.7, 0.7, 0.68), 0.25)
    box('bench', (1.2, 0.8, 0.04), O + Vector((0, 0, 0.78)), bench)
    wf = cyl('waferc', 0.15, 0.002, O + Vector((0, 0, 0.802)), metal('waferc', (0.74, 0.76, 0.82), 0.02, film=380), seg=160)
    ring = cyl('carrier', 0.17, 0.012, O + Vector((0, 0, 0.806)), gloss('carr', (0.15, 0.15, 0.17), 0.3), seg=96)
    for j in range(10):
        box('mlamp', (1.4, 0.2, 0.02), O + Vector((0, -1.0 + j * 0.45, 2.4)), lamp)
    box('mwall', (3, 0.05, 3), O + Vector((0, 1.6, 1.5)), wall)
    dust = sphere('dust', 0.0018, O, glow('dustm', (1.0, 0.95, 0.8), 6), sub=2)
    fuzz = sphere('fuzz', 0.004, O, glow('fuzzm', (1.0, 0.9, 0.7), 1.0, alpha=0.4), sub=2)
    zap = cyl('zap', 0.0009, 0.5, O, glow('zapm', CYAN, 40), seg=8)
    flash = sphere('flash', 0.005, O, glow('flashm', (0.7, 0.95, 1.0), 30, alpha=0.8), sub=2)
    spk = [sphere(f'zs{i}', 0.0012, O, glow('zsm', CYAN, 30), sub=1) for i in range(14)]
    spk_v = [Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized() * rg.uniform(0.02, 0.06) for _ in spk]
    point(O + Vector((0.2, -0.4, 1.4)), 120, YEL, 0.5)
    c = camera(28, fstop=5.6)
    TZ = 36.95

    def dust_pos(t):
        u = rng(t, CUT, TZ)
        return O + Vector((lerp(-0.12, 0.02, u) + 0.006 * math.sin(t * 3.1), lerp(-0.1, 0.01, u) + 0.005 * math.sin(t * 2.3), lerp(0.95, 0.83, ease_in(u) * 0.7 + u * 0.3)))

    def update(tl):
        t = tl + START
        if t < CUT:
            for p, kind, base, yaw in workers:
                if kind == 'walk':
                    ph = (t - START) * 0.9
                    fwd = Vector((0, -1, 0)); side = Vector((1, 0, 0))
                    b = base + fwd * (t - START) * 0.7
                    feet = walk_feet(b, fwd, side, ph, stride=0.6)
                    sw = math.sin(ph * 2 * math.pi)
                    PP.pose(p, b + Vector((0, 0, 0.02 * abs(sw))), yaw=0.0, feet=feet,
                            hands={'L': b + side * 0.25 + fwd * (0.12 * sw) + Vector((0, 0, 0.85)), 'R': b - side * 0.25 - fwd * (0.12 * sw) + Vector((0, 0, 0.85))})
                else:
                    fw = Vector((math.sin(yaw), -math.cos(yaw), 0))
                    sd = Vector((math.cos(yaw), math.sin(yaw), 0))
                    reach = 0.04 * math.sin(t * 1.7 + base.y)
                    PP.pose(p, base, yaw=yaw, lean=-0.12, head=(0.25, 0.1 * math.sin(t * 0.6)),
                            hands={'L': base + fw * (0.42 + reach) + sd * 0.15 + Vector((0, 0, 1.25)), 'R': base + fw * (0.42 - reach) - sd * 0.15 + Vector((0, 0, 1.18))})
                bpy.context.view_layer.update()
                place_visor(p)
            k = ease_io(rng(t, START, CUT))
            pos = vlerp((0.1, -2.6, 1.0), (-0.05, 1.2, 1.35), k)
            look = vlerp((0.0, 8.0, 1.25), (0.15, 10.0, 1.2), k)
            place(c, pos + shake(t, 0.5), look); c.data.lens = 26
            c.data.dof.focus_distance = 7.0; c.data.dof.aperture_fstop = 8
        else:
            d = dust_pos(t)
            alive = t < TZ
            dust.location = d; fuzz.location = d
            dust.hide_render = fuzz.hide_render = not alive
            z = t - TZ
            zap.hide_render = not (0 <= z < 0.12)
            zap.location = d + Vector((0.18, 0.08, 0.2)) * 0.5; zap.rotation_euler = Vector((0.18, 0.08, 0.2)).to_track_quat('Z', 'Y').to_euler()
            flash.hide_render = not (0 <= z < 0.25)
            flash.location = d; flash.scale = (1 + z * 3,) * 3
            for s_, v in zip(spk, spk_v):
                s_.hide_render = not (0 <= z < 0.5)
                s_.location = dust_pos(TZ) + v * min(z, 0.5) * 3
            k = ease_io(rng(t, CUT, END))
            look = dust_pos(min(t, TZ)) * 0.6 + (O + Vector((0, 0, 0.81))) * 0.4
            pos = O + vlerp((0.05, -0.5, 1.3), (0.1, -0.3, 1.12), k)
            place(c, pos + shake(t, 0.15), look); c.data.lens = lerp(70, 90, k)
            c.data.dof.focus_distance = (dust_pos(min(t, TZ)) - pos).length; c.data.dof.aperture_fstop = 4
        TRACK['dust'] = dust_pos(min(t, TZ))
    return update
