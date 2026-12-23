"""59.3-66.0 THE REVEAL: the black square clicks onto a circuit board while the camera pulls back fast, the board slides
into a smartphone, the phone flips into a hand and its screen shows a sunny beach of golden sand."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
from lib import *
from chip import *
import people as PP

START, END = 59.3, 66.0
TRACK = {}
PW, PL, PT = 0.072, 0.152, 0.0085


def beach_mat():
    m = bpy.data.materials.new('beach'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n):
        if x.type != 'OUTPUT_MATERIAL': n.remove(x)
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    y = sep.outputs['Y']; x = sep.outputs['X']
    def ramp(stops):
        r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1)
        e[1].position, e[1].color = stops[1][0], (*stops[1][1], 1)
        for p, c in stops[2:]:
            el = e.new(p); el.color = (*c, 1)
        return r
    # vertical layout: sand -> wet sand -> foam -> sea -> horizon -> sky
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Generated'], nz.inputs['Vector'])
    wav = n.new('ShaderNodeTexWave'); wav.bands_direction = 'Y'; wav.inputs['Scale'].default_value = 14; wav.inputs['Distortion'].default_value = 5
    l.new(tc.outputs['Generated'], wav.inputs['Vector'])
    yy = n.new('ShaderNodeMath'); yy.operation = 'MULTIPLY_ADD'; l.new(nz.outputs['Fac'], yy.inputs[0]); yy.inputs[1].default_value = 0.03; l.new(y, yy.inputs[2])
    base = ramp([(0.0, (0.95, 0.62, 0.28)), (0.34, (0.98, 0.75, 0.42)), (0.37, (0.72, 0.5, 0.3)), (0.4, (1.0, 1.0, 1.0)),
                 (0.43, (0.1, 0.75, 0.8)), (0.56, (0.02, 0.4, 0.7)), (0.585, (0.75, 0.9, 1.0)), (1.0, (0.12, 0.45, 0.95))])
    l.new(yy.outputs[0], base.inputs[0])
    # sun
    sx = n.new('ShaderNodeMath'); sx.operation = 'SUBTRACT'; sx.inputs[1].default_value = 0.7; l.new(x, sx.inputs[0])
    sy = n.new('ShaderNodeMath'); sy.operation = 'SUBTRACT'; sy.inputs[1].default_value = 0.8; l.new(y, sy.inputs[0])
    cmb = n.new('ShaderNodeCombineXYZ'); l.new(sx.outputs[0], cmb.inputs[0]); l.new(sy.outputs[0], cmb.inputs[1])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(cmb.outputs[0], ln.inputs[0])
    sun = n.new('ShaderNodeMapRange'); sun.inputs['From Min'].default_value = 0.09; sun.inputs['From Max'].default_value = 0.05
    l.new(ln.outputs['Value'], sun.inputs['Value'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; l.new(sun.outputs[0], mix.inputs['Factor'])
    l.new(base.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (1.0, 0.97, 0.85, 1)
    # sea waves shimmer
    sh = n.new('ShaderNodeMix'); sh.data_type = 'RGBA'; sh.blend_type = 'SCREEN'
    band = n.new('ShaderNodeMapRange'); band.inputs['From Min'].default_value = 0.85; band.inputs['From Max'].default_value = 1.0
    l.new(wav.outputs['Fac'], band.inputs['Value'])
    inb = n.new('ShaderNodeMapRange'); inb.inputs['From Min'].default_value = 0.42; inb.inputs['From Max'].default_value = 0.43
    l.new(y, inb.inputs['Value'])
    inb2 = n.new('ShaderNodeMapRange'); inb2.inputs['From Min'].default_value = 0.57; inb2.inputs['From Max'].default_value = 0.56
    l.new(y, inb2.inputs['Value'])
    m1 = n.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; l.new(band.outputs[0], m1.inputs[0]); l.new(inb.outputs[0], m1.inputs[1])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(m1.outputs[0], m2.inputs[0]); l.new(inb2.outputs[0], m2.inputs[1])
    m3 = n.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.4; l.new(m2.outputs[0], m3.inputs[0])
    l.new(m3.outputs[0], sh.inputs['Factor']); l.new(mix.outputs[2], sh.inputs[6]); sh.inputs[7].default_value = (1, 1, 1, 1)
    em = n.new('ShaderNodeEmission'); l.new(sh.outputs[2], em.inputs[0]); em.inputs[1].default_value = 0.0
    l.new(em.outputs[0], n['Material Output'].inputs[0])
    NODES[(m.name, 'emit')] = em
    return m


def rounded_slab(name, w, l_, t, r, mat, seg=6):
    def f(bm):
        pts = []
        for cx, cy, a0 in ((w / 2 - r, l_ / 2 - r, 0), (-w / 2 + r, l_ / 2 - r, 90), (-w / 2 + r, -l_ / 2 + r, 180), (w / 2 - r, -l_ / 2 + r, 270)):
            for i in range(seg + 1):
                a = math.radians(a0 + 90 * i / seg)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        bot = [bm.verts.new((x, y, -t / 2)) for x, y in pts]
        top = [bm.verts.new((x, y, t / 2)) for x, y in pts]
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        N = len(pts)
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
    o = bm_obj(name, f, mat)
    md = o.modifiers.new('bev', 'BEVEL'); md.width = min(t * 0.3, 0.002); md.segments = 3; md.limit_method = 'ANGLE'
    return o


def build():
    setup(samples=48, exposure=-0.35, glare_th=1.1, glare_str=0.4)
    void(top=(0.02, 0.012, 0.006))
    rg = random.Random(12)
    root = bpy.data.objects.new('phone_root', None); link(root)
    # ---------------- phone parts (children of root; phone local: X width, Y length, Z thickness, screen +Z)
    alu = metal('alu', (0.62, 0.64, 0.68), 0.22, aniso=0.4)
    frame = rounded_slab('frame', PW, PL, PT, 0.009, alu); frame.parent = root
    frame.data.materials.append(gloss('inner', (0.012, 0.012, 0.014), 0.5))
    frame.data.polygons[0].material_index = 1; frame.data.polygons[1].material_index = 1
    glass = gloss('blackglass', (0.004, 0.004, 0.006), 0.05, coat=1.0)
    front = rounded_slab('front', PW - 0.002, PL - 0.002, 0.0008, 0.008, glass); front.parent = root; front.location = (0, 0, PT / 2 + 0.0002)
    scr = beach_mat()
    def screen_f(bm):
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    screen = bm_obj('screen', screen_f, scr); screen.parent = root
    screen.scale = (PW - 0.006, PL - 0.008, 1); screen.location = (0, 0, PT / 2 + 0.00065)
    back = rounded_slab('back', PW - 0.002, PL - 0.002, 0.0008, 0.008, gloss('backglass', (0.02, 0.022, 0.03), 0.12, coat=1.0))
    back.parent = root
    cam_bump = rounded_slab('cambump', 0.03, 0.03, 0.0016, 0.006, glass); cam_bump.parent = back; cam_bump.location = (-0.016, 0.052, -0.001)
    for dx, dy in ((-0.007, 0.007), (0.007, -0.007)):
        ln = cyl('lens', 0.005, 0.002, (dx, dy, -0.001), metal('lensm', (0.05, 0.05, 0.06), 0.05), seg=32); ln.parent = cam_bump
    cavity = rounded_slab('cavity', PW - 0.006, PL - 0.006, 0.0002, 0.007, gloss('cav', (0.01, 0.01, 0.012), 0.6)); cavity.parent = root
    cavity.location = (0, 0, -PT / 2 + 0.0015)
    # ---------------- board + chip
    pcb_m = gloss('pcb', (0.002, 0.014, 0.01), 0.35, coat=0.3)
    board = box('board', (0.06, 0.11, 0.001), (0, 0, 0), pcb_m)
    tr_m = metal('trace', GOLD, 0.25); bt = node(tr_m, 'bsdf'); bt.inputs['Emission Color'].default_value = (1.0, 0.6, 0.2, 1); bt.inputs['Emission Strength'].default_value = 1.5
    for i in range(70):
        x0 = rg.uniform(-0.028, 0.028); y0 = rg.uniform(-0.052, 0.052)
        L = rg.uniform(0.008, 0.03); hor = rg.random() < 0.5
        b = box('trace', (L if hor else 0.0005, 0.0005 if hor else L, 0.0002), (x0, y0, 0.0006), tr_m); b.parent = board
    comp_m = gloss('comp', (0.02, 0.02, 0.025), 0.3)
    cap_m = gloss('cap', (0.55, 0.4, 0.25), 0.4)
    for i in range(22):
        s = rg.uniform(0.002, 0.008)
        b = box('comp', (s, s * rg.uniform(0.6, 1.4), rg.uniform(0.0008, 0.0016)), (rg.uniform(-0.026, 0.026), rg.uniform(-0.05, 0.05), 0.001), comp_m if rg.random() < 0.6 else cap_m)
        if abs(b.location.x) < 0.012 and abs(b.location.y) < 0.012: b.location.y += 0.03
        b.parent = board
    sock = box('socket', (0.016, 0.016, 0.0004), (0, 0, 0.0007), metal('sock', GOLD, 0.2)); sock.parent = board
    chip = box('chip', (0.014, 0.014, 0.0018), (0, 0, 0), gloss('epoxy', (0.012, 0.012, 0.014), 0.3, coat=0.6), bevel=0.0003)
    dotc = cyl('chipdot', 0.0006, 0.0002, (-0.0045, -0.0045, 0.001), gloss('dotm', (0.04, 0.04, 0.045), 0.5), seg=16); dotc.parent = chip
    ring = bm_obj('clickring', lambda bm: bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=1.0, radius2=1.0, depth=0.0004), glow('ringm', CYAN, 0))
    # ---------------- hand
    p = PP.person(seed=1, coat=None, suit='male_casualsuit06', hair='short04')
    PP.pose(p, (0, 0, 0), yaw=0.0)
    PP.fk_arm(p, 'R', (0.1, -0.5, 1.05), twist=80, elbow_drop=0.1, elbow_out=0.05)
    curl(p, 'R', 0.06, 0.05)
    only_arm(p)
    bpy.context.view_layer.update()
    Hp = PP.bone_pt(p, 'metacarpal3.R', 0.7)
    tip = (PP.bone_pt(p, 'finger3-1.R', 1.0))
    idx = PP.bone_pt(p, 'finger2-1.R', 0.0); pnk = PP.bone_pt(p, 'finger5-1.R', 0.0)
    Fv = (tip - Hp).normalized(); Sv = (pnk - idx).normalized()
    Nv = Sv.cross(Fv).normalized()
    if Nv.z < 0: Nv = -Nv
    Sv = Fv.cross(Nv).normalized()
    Mhand = Matrix((Sv, Fv, Nv)).transposed()
    import os as _os
    P_final = Hp + Nv * (PT / 2 + float(_os.environ.get('PN', '0.032'))) + Fv * float(_os.environ.get('PF', '0.045'))
    arm_objs = [p['body']]
    A0 = Hp + Vector((0.0, 0.1, 0.25))
    # sand-gold bokeh + lights
    bk = glow('bk', (1.0, 0.7, 0.35), 3.0)
    for i in range(40):
        sphere('bk', rg.uniform(0.006, 0.015), Hp + Vector((rg.uniform(-0.9, 0.6), rg.uniform(0.5, 1.6), rg.uniform(-0.4, 0.6))), bk, sub=1)
    area(Hp + Vector((0.5, -0.6, 0.7)), Hp, 150, 0.6, (1.0, 0.82, 0.6))
    area(Hp + Vector((-0.5, 0.4, 0.5)), Hp, 160, 0.5, CYAN)
    area(Hp + Vector((0.6, 0.4, 0.2)), Hp, 160, 0.5, GOLD)
    area(A0 + Vector((0.2, -0.5, 0.4)), A0, 60, 0.4, (1, 1, 1))
    for a, col, e in ((-2.2, CYAN, 3), (-0.8, GOLD, 3), (1.0, (1, 1, 1), 2)):
        pn = box('pnl', (0.3, 0.02, 1.6), Hp + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 0.3)), glow('pnlm', col, e)); pn.rotation_euler = (0, 0, a + math.pi / 2); pn.visible_camera = False
    c = camera(50, fstop=4)

    def update(tl):
        t = tl + START
        # --- chip onto board (board lies flat at A0)
        board.location = A0; board.rotation_euler = (0, 0, 0)
        cz = 0.0016 + 0.06 * (1 - ease_in(rng(t, 59.35, 60.35)))
        chip.location = A0 + Vector((0, 0, cz)); chip.rotation_euler = (0, 0, math.radians(30) * (1 - ease_out(rng(t, 59.35, 60.35))))
        u = t - 60.35
        ring.location = A0 + Vector((0, 0, 0.0012)); ring.scale = (0.01 + 0.05 * max(0, min(1, u / 0.4)),) * 2 + (1,)
        node(bpy.data.materials['ringm'], 'emit').inputs[1].default_value = 25 * max(0, 1 - u / 0.4) if u >= 0 else 0
        # --- board slides into the phone (phone face-down, open back) 60.6-61.5
        slide = ease_io(rng(t, 60.55, 61.45))
        phone_at = A0 + Vector((0, -0.26, 0))
        boff = Vector((0, 0.26 * (1 - slide), 0))
        board.location = phone_at + boff + Vector((0, 0, 0.0))
        chip.location = board.location + Vector((0, 0, cz))
        back.location = (0, 0, -PT / 2 - 0.0002 - 0.06 * (1 - ease_io(rng(t, 61.35, 61.8))))
        back.hide_render = t < 61.3
        # phone pose: face-down (screen -Z) while assembling, then flip + fly into the hand
        flip = ease_io(rng(t, 61.8, 62.55))
        R0 = Matrix.Rotation(math.pi, 3, 'Y')
        Rf = Mhand
        q = R0.to_quaternion().slerp(Rf.to_quaternion(), flip)
        pos = phone_at.lerp(P_final, flip) + Vector((0, 0, 0.08 * math.sin(flip * math.pi)))
        root.matrix_world = Matrix.Translation(pos) @ q.to_matrix().to_4x4()
        # board/chip ride inside the phone after the slide
        if t > 61.45:
            board.matrix_world = root.matrix_world @ Matrix.Translation((0, 0, -PT / 2 + 0.0025)) @ Matrix.Rotation(math.pi, 4, 'Y')
            chip.matrix_world = board.matrix_world @ Matrix.Translation((0, 0, 0.0016))
        else:
            # assembling face-down: board sits in the open back (+Z side of the flipped phone)
            board.location = phone_at + boff + Vector((0, 0, PT / 2 - 0.0025 + 0.0))
            chip.location = board.location + Vector((0, 0, cz if t < 60.5 else 0.0016))
        for o in arm_objs: o.hide_render = t < 61.9
        light = ease_out(rng(t, 62.1, 62.5))
        node(scr, 'emit').inputs[1].default_value = 2.2 * light
        # camera
        if t < 60.5:
            k = ease_in(rng(t, 59.3, 60.5))
            look = A0 + Vector((0, 0, 0.002))
            cpos = look + Vector((0.01, -0.035 - 0.16 * k, 0.07 + 0.16 * k))
            lens = lerp(60, 45, k)
        elif t < 61.85:
            k = ease_io(rng(t, 60.5, 61.85))
            look = (A0.lerp(phone_at, 0.6 + 0.4 * k)) + Vector((0, 0, 0.0))
            cpos = look + Vector((0.12 + 0.05 * k, -0.28 + 0.05 * k, 0.24 + 0.05 * k))
            lens = 45
        else:
            k = ease_io(rng(t, 61.85, END))
            look = phone_at.lerp(P_final, flip)
            pov0 = look + Vector((0.2, -0.3, 0.3))
            pov1 = look - Fv * 0.2 + Nv * 0.24 + Sv * 0.03
            cpos = pov0.lerp(pov1, ease_io(rng(t, 62.0, 63.2))).lerp(look - Fv * 0.15 + Nv * 0.19 + Sv * 0.02, ease_io(rng(t, 63.2, END)))
            lens = lerp(40, 42, k)
        place(c, cpos + shake(t, 0.25), look)
        c.data.lens = lens
        c.data.dof.focus_distance = (look - cpos).length
        TRACK['phone'] = P_final
        TRACK['chip'] = chip.matrix_world.translation.copy()
    return update
