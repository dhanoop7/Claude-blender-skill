"""29.8-34.2 Close on the fuselage roof in the tank: a square opening in the skin. "It ripped open": a crack races from
the opening's sharp corner, the skin peels back and water jets out. Then the camera pushes into the corner, which is
outlined in glowing red ("the crack started at a sharp corner")."""
import bpy, bmesh, math, random
from lib import *
from mathutils import Vector
import planes as PL, hangar as HG

START, END = 29.8, 34.2
RIP = (30.66 - START, 31.25 - START)
GLOW = 32.1 - START
TRACK = {}
R = 1.5
ZC = -0.55
HW, HH = 0.32, 0.27          # half size of the square opening (x, arc)
CORNER = (HW, -HH)            # front corner on the camera side
CR_END = (1.85, -1.05)


def P(x, v, r=R):
    a = v / R
    return Vector((x, r * math.sin(a), ZC + r * math.cos(a)))


def Nrm(v):
    a = v / R
    return Vector((0, math.sin(a), math.cos(a)))


def crack_poly(seed=6, n=34):
    rnd = random.Random(seed)
    a, b = Vector(CORNER), Vector(CR_END)
    pts = [a.copy()]
    for i in range(1, n + 1):
        u = i / n
        p = a.lerp(b, u)
        side = Vector((-(b - a).y, (b - a).x)).normalized()
        p += side * (rnd.gauss(0, 0.035) * math.sin(math.pi * u) + 0.06 * math.sin(u * 9.0) * u)
        pts.append(p)
    return pts


def seg_info(p, poly):
    """distance to the crack polyline, arc-length position along it and the side (+/-)"""
    best = (1e9, 0.0, 1.0); acc = 0.0
    for a, b in zip(poly, poly[1:]):
        d = b - a; L = d.length
        t = clamp((p - a).dot(d) / (L * L))
        q = a + d * t; dist = (p - q).length
        if dist < best[0]:
            sd = 1.0 if (d.x * (p - a).y - d.y * (p - a).x) > 0 else -1.0
            best = (dist, acc + t * L, sd)
        acc += L
    return best, acc


def skin_patch(poly, mat_out, mat_in, split=True, name='skin'):
    """fine grid on the roof (x in [-2.6, 2.6], arc in [-1.3, 1.3]) with the square hole removed"""
    nx, nv = 420, 210
    bm = bmesh.new()
    grid = {}
    for i in range(nx + 1):
        for j in range(nv + 1):
            x = -4.5 + 9.0 * i / nx; v = -2.25 + 4.5 * j / nv
            grid[i, j] = bm.verts.new(P(x, v))
    for i in range(nx):
        for j in range(nv):
            x = -4.5 + 9.0 * (i + 0.5) / nx; v = -2.25 + 4.5 * (j + 0.5) / nv
            if abs(x) < HW and abs(v) < HH: continue
            bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # split the skin along the crack so the two sides can part (no visible seam at rest)
    total = None
    fside = {}
    for fc in bm.faces:
        cc = fc.calc_center_median(); v = math.asin(clamp(cc.y / R, -1, 1)) * R
        (d, s_, sd), total = seg_info(Vector((cc.x, v)), poly)
        fside[fc.index] = (sd, s_, d)
    bm.faces.ensure_lookup_table()
    cut = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        a, b = e.link_faces
        sa, sb = fside[a.index], fside[b.index]
        if sa[0] != sb[0] and min(sa[2], sb[2]) < 0.05 and max(sa[1], sb[1]) < total + 0.02:
            cut.append(e)
    if split: bmesh.ops.split_edges(bm, edges=cut)
    vside = {}
    for fc in bm.faces:
        for vt in fc.verts: vside[vt.index] = fside.get(fc.index, (1.0, 0, 0))[0]
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    vs_list = [vside.get(i, 1.0) for i in range(len(me.vertices))]
    bm.free()
    o = link(bpy.data.objects.new(name, me)); me.materials.append(mat_out)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012; sol.offset = -1; sol.material_offset = 1
    me.materials.append(mat_in)
    for p in me.polygons: p.use_smooth = True
    rest = []
    for vt in me.vertices:
        co = vt.co; v = math.asin(clamp(co.y / R, -1, 1)) * R; x = co.x
        (d, s, sd), total = seg_info(Vector((x, v)), poly)
        rest.append((x, v, d, s, vs_list[vt.index]))
    o['rest'] = rest; o['total'] = total
    return o


def set_rip(o, k, poly):
    rest = o['rest']; total = o['total']
    front = k * total
    for vt, (x, v, d, s, sd) in zip(o.data.vertices, rest):
        if k <= 0 or s > front or d > 0.6:
            vt.co = P(x, v); continue
        # opening tapers to nothing at the moving crack tip and away from the crack line
        tip = clamp((front - s) / 0.5)
        fall = math.exp(-(d / 0.24) ** 2)
        lift = 0.13 * k * tip * fall * (1.0 if sd > 0 else 0.45)
        spread = 0.05 * k * tip * math.exp(-(d / 0.12) ** 2)
        a_dir = Vector((0, 0))
        # push perpendicular to the crack in (x, v) param space
        i = min(int(s / max(total, 1e-6) * (len(poly) - 1)), len(poly) - 2)
        dd = (poly[i + 1] - poly[i]).normalized(); perp = Vector((-dd.y, dd.x)) * sd
        xx, vv = x + perp.x * spread, v + perp.y * spread
        vt.co = P(xx, vv, R + lift)
    o.data.update()


def build():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.32, 0.3, 0.27, 1)
    Hd = HG.hall()
    for nm in ('spreader',): Hd[nm].hide_render = True
    for cu, *_ in Hd['cables']: cu.hide_render = True
    for cu, *_ in Hd['slings']: cu.hide_render = True
    alu = PL.alu_mat('alu'); inner = flat('inner', (0.05, 0.055, 0.06), 0.6)
    poly = crack_poly()
    skin = skin_patch(poly, alu, inner)
    intact = skin_patch(poly, alu, inner, split=False, name='intact')
    # rest of the barrel: the lower part + ends (simple cylinder pieces), dark inside under the opening
    def barrel(name, x0, x1, a0, a1):
        def f(bm):
            rows = []
            for i in range(121):
                a = a0 + (a1 - a0) * i / 120
                rows.append([bm.verts.new((x, R * math.sin(a), ZC + R * math.cos(a))) for x in (x0, x1)])
            for r0, r1 in zip(rows, rows[1:]): bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = mesh_obj(name, f, alu)
        for p in o.data.polygons: p.use_smooth = True
        return o
    barrel('lowerL', -4.6, 4.6, 2.2 / R, math.pi)
    barrel('lowerR', -4.6, 4.6, -math.pi, -2.2 / R)
    for nm, (x0, x1) in (('fore', (4.5, 14.0)), ('aft', (-14.0, -4.5))):
        barrel(nm + 'U', x0, x1, -math.pi, math.pi)
    cylinder('cavity', R - 0.05, 5.2, (0, 0, ZC), (0, math.radians(90), 0), inner, 40)
    # raised frame around the square opening
    fr = flat('frame', (0.6, 0.62, 0.64), 0.3, metal=1.0)
    for (x0, v0, x1, v1) in ((-HW, -HH, HW, -HH), (HW, -HH, HW, HH), (HW, HH, -HW, HH), (-HW, HH, -HW, -HH)):
        a, b = P(x0, v0, R + 0.008), P(x1, v1, R + 0.008)
        o = cube('frm', ((b - a).length + 0.035, 0.035, 0.022), tuple((a + b) / 2), fr)
        o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
    # red corner highlight: an L of two glowing bars + a ring
    red = flat('cornerglow', (1.0, 0.0, 0.0), 0.4, emit=0.001)
    cx, cv = CORNER
    Lp = [P(cx - 0.22, cv, R + 0.03), P(cx, cv, R + 0.03), P(cx, cv + 0.2, R + 0.03)]
    hl = rope('hl', [tuple(p) for p in Lp], 0.012, red)
    ring = bpy.data.objects.new('ring', bpy.data.curves.new('ring', 'CURVE')); link(ring)
    ring.data.dimensions = '3D'; ring.data.bevel_depth = 0.008
    sp = ring.data.splines.new('POLY'); sp.points.add(47); sp.use_cyclic_u = True
    for i, pt in enumerate(sp.points):
        a = 2 * math.pi * i / 48; pt.co = (math.cos(a) * 0.14, math.sin(a) * 0.14, 0, 1)
    ring.data.materials.append(red)
    ring.location = P(cx, cv, R + 0.035); ring.rotation_euler = Nrm(cv).to_track_quat('Z', 'X').to_euler()
    # spray: water droplets jetting out of the open crack
    rnd = random.Random(2); drops = []
    dm = flat('spray', (0.85, 0.92, 1.0), 0.05, emit=0.6)
    for i in range(420):
        o = bpy.data.objects.new(f'dr{i}', bpy.data.meshes.new(f'dr{i}')); link(o)
        bmh = bmesh.new(); bmesh.ops.create_uvsphere(bmh, u_segments=8, v_segments=6, radius=rnd.uniform(0.004, 0.009)); bmh.to_mesh(o.data); bmh.free()
        o.data.materials.append(dm)
        o['s'] = rnd.uniform(0, 1); o['t0'] = rnd.uniform(0, 1.6); o['life'] = rnd.uniform(0.5, 1.0)
        o['v'] = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.7, 0.2), rnd.uniform(1.8, 4.0))
        drops.append(o)
    c = camera(40, fstop=2.8)

    def update(tl):
        k = ease_out(rng(tl, *RIP))
        wave = math.sin((tl + 7.9) * 2 * math.pi / 0.95)
        Hd['water'].location.z = 0.32 * wave * (1 - smooth(rng(tl, RIP[1], RIP[1] + 1.0)) * 0.7)
        set_rip(skin, k, poly)
        skin.hide_render = tl < RIP[0]; intact.hide_render = not skin.hide_render
        total = skin['total']
        for o in drops:
            age = tl - RIP[0] - o['t0'] * (RIP[1] - RIP[0] + 1.2) / 1.6
            frac = o['s']
            vis = 0 < age < o['life'] and frac < k
            o.hide_render = not vis
            if vis:
                i = min(int(frac * (len(poly) - 1)), len(poly) - 2)
                q = poly[i].lerp(poly[i + 1], frac * (len(poly) - 1) - i)
                base = P(q.x, q.y, R + 0.02)
                v = Vector(o['v']) * (1.3 - 0.8 * rng(tl, RIP[1], RIP[1] + 1.5))
                o.location = base + v * age + Vector((0, 0, -4.9 * age * age))
                o.scale = (1, 1, 1 + 2.5 * max(0, v.z) * 0.3)
        gl = smooth(rng(tl, GLOW, GLOW + 0.35))
        pulse = 0.75 + 0.25 * math.sin((tl - GLOW) * 7)
        red.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4 * gl * pulse
        hl.hide_render = ring.hide_render = gl <= 0.01
        ring.scale = (1 + 0.6 * ((tl - GLOW) * 0.8 % 1.0),) * 3 if gl > 0 else (1, 1, 1)
        # camera: tense slow push, shake on the rip, then a push into the corner
        cpt = P(CORNER[0], CORNER[1])
        a = ease_io(rng(tl, 0, 2.0)); b = ease_io(rng(tl, 2.0, 4.4))
        pos = vlerp((3.6, -3.4, 2.6), (2.7, -2.6, 2.1), a).lerp(cpt + Vector((0.75, -0.95, 0.75)), b)
        look = vlerp((0.9, -0.5, 0.75), (0.95, -0.55, 0.8), a).lerp(cpt, b)
        sh = shake(tl * 14, 3.5 * (rng(tl, RIP[0], RIP[0] + 0.05) - rng(tl, RIP[0] + 0.3, RIP[1] + 0.6)), 2.0)
        place(c, pos + sh * 0.6, look, roll=math.radians(lerp(-5, 3, a)), focus=(look - pos).length)
        TRACK['corner'] = cpt
    return update
