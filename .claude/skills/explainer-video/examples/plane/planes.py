"""Procedural aircraft for the round-window short: a generic 1950s four-jet airliner (engines buried in the wing roots,
polished aluminium, no markings), a modern twin-jet, and layered cloud decks.
Axes: +X is forward (nose), +Y is the left wing, +Z up. Origin at mid-fuselage, on the fuselage axis."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from lib import *


# ---------------------------------------------------------------- materials
def alu_mat(name='alu', tint=(0.92, 0.93, 0.95), rough=0.13, panels=True):
    """polished aluminium with faint panel seams and rivet lines (object-space procedural)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord')
    # slight per-panel tone variation
    vor = n.new('ShaderNodeTexNoise'); vor.inputs['Scale'].default_value = 0.35; vor.inputs['Detail'].default_value = 3
    l.new(tc.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeMapRange'); ramp.inputs[1].default_value = 0.3; ramp.inputs[2].default_value = 0.7
    ramp.inputs[3].default_value = rough * 0.75; ramp.inputs[4].default_value = rough * 1.5
    l.new(vor.outputs['Fac'], ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs['Roughness'])
    if panels:
        # seams every 1.1 m along X and every 0.9 m around: thin dark grooves via bump
        sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
        def seam(sock, period, width):
            md = n.new('ShaderNodeMath'); md.operation = 'PINGPONG'; md.inputs[1].default_value = period / 2
            l.new(sock, md.inputs[0])
            st = n.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; st.inputs[1].default_value = width
            l.new(md.outputs[0], st.inputs[0]); return st.outputs[0]
        a = seam(sep.outputs['X'], 1.1, 0.006); c = seam(sep.outputs['Z'], 0.9, 0.006)
        mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; l.new(a, mx.inputs[0]); l.new(c, mx.inputs[1])
        bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; bm.inputs['Distance'].default_value = 0.003
        bm.invert = True
        l.new(mx.outputs[0], bm.inputs['Height']); l.new(bm.outputs[0], b.inputs['Normal'])
    return m


def paint_mat(name, color, rough=0.28, coat=0.8):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.06
    return m


def glass_dark(name='winglass'):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.02, 0.03, 0.04, 1); b.inputs['Roughness'].default_value = 0.03
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0.8
    return m


def dark_mat(name='intake', c=(0.012, 0.012, 0.014)):
    return bpy.data.materials.get(name) or flat(name, c, 0.6)


# ---------------------------------------------------------------- geometry
def loft(name, stations, seg=40, mats=None, mat_fn=None, close=True):
    """stations: list of (x, ry, rz, zc) ellipse rings; mat_fn(x, ang)->material index per face"""
    def f(bm):
        rings = []
        for x, ry, rz, zc in stations:
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                ring.append(bm.verts.new((x, ry * math.sin(a), zc + rz * math.cos(a))))
            rings.append(ring)
        uv = bm.loops.layers.uv.new()
        for i in range(len(rings) - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                fc = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
                if mat_fn:
                    xm = (stations[i][0] + stations[i + 1][0]) / 2; am = 2 * math.pi * (k + 0.5) / seg
                    fc.material_index = mat_fn(xm, am)
        if close:
            for ring in (rings[0], rings[-1]):
                c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
                for k in range(seg):
                    try: bm.faces.new((ring[k], ring[(k + 1) % seg], c))
                    except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, f)
    for mt in (mats or []): o.data.materials.append(mt)
    for p in o.data.polygons: p.use_smooth = True
    return o


def airfoil_pts(n=16, t=0.12):
    """closed symmetric airfoil outline, chord 0..1 along -X (LE at 0), thickness ratio t"""
    pts = []
    for i in range(n + 1):
        x = (1 - math.cos(math.pi * i / n)) / 2
        y = 5 * t * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        pts.append((x, y))
    up = pts; lo = [(x, -y) for x, y in reversed(pts[1:-1])]
    return up + lo


def lifting(name, sections, mat, n=14, axis='Y'):
    """sections: list of (le=(x,y,z), chord, thick_ratio). Spanwise along the given axis ('Y' wing, 'Z' fin)."""
    prof = airfoil_pts(n)
    dense = []
    for (a, b) in zip(sections, sections[1:]):
        for k in range(6):
            u = k / 6
            dense.append((tuple(a[0][i] + (b[0][i] - a[0][i]) * u for i in range(3)), a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u))
    dense.append(sections[-1]); sections = dense
    def f(bm):
        rings = []
        for le, chord, tr in sections:
            ring = []
            for px, py in prof:
                yy = py * tr / 0.12
                if axis == 'Y': co = (le[0] - px * chord, le[1], le[2] + yy * chord)
                else: co = (le[0] - px * chord, le[1] + yy * chord, le[2])
                ring.append(bm.verts.new(co))
            rings.append(ring)
        m = len(prof)
        for i in range(len(rings) - 1):
            for k in range(m):
                bm.faces.new((rings[i][k], rings[i][(k + 1) % m], rings[i + 1][(k + 1) % m], rings[i + 1][k]))
        for ring in (rings[0], rings[-1]):
            bm.faces.new(ring)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, f, mat)
    for p in o.data.polygons: p.use_smooth = True
    o.data.shade_auto_smooth(angle=math.radians(50)) if hasattr(o.data, 'shade_auto_smooth') else None
    return o


def _auto_smooth(o, deg=40):
    try:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(deg))
        o.select_set(False)
    except Exception as e:
        print('autosmooth', e)


def window_row(name, parent, xs, ang, r_axis, zc, w, h, corner, mat, push=0.004, seg=6):
    """flat rounded-rect window panes wrapped onto a cylinder of radius r_axis (centre height zc), at angle ang (rad, 0=top)"""
    def f(bm):
        for side in (1, -1):
            for x0 in xs:
                pts = []
                cr = min(corner, w / 2, h / 2)
                for cx, cy, a0 in ((w / 2 - cr, h / 2 - cr, 0), (-w / 2 + cr, h / 2 - cr, 90), (-w / 2 + cr, -h / 2 + cr, 180), (w / 2 - cr, -h / 2 + cr, 270)):
                    for s in range(seg + 1):
                        a = math.radians(a0 + 90 * s / seg)
                        pts.append((cx + cr * math.cos(a), cy + cr * math.sin(a)))
                vs = []
                for px, py in pts:
                    a = side * ang + side * py / r_axis   # py is arc length around the barrel
                    r = r_axis + push
                    vs.append(bm.verts.new((x0 + px, r * math.sin(a), zc + r * math.cos(a))))
                try:
                    fc = bm.faces.new(vs if side > 0 else list(reversed(vs)))
                except ValueError: pass
    o = mesh_obj(name, f, mat)
    o.parent = parent
    return o


# ---------------------------------------------------------------- 1950s jet
def comet(name='comet', gear=False, windows=True, split=False):
    """Generic early jet airliner (~28 m): ogive nose with stepped cockpit glazing, slim barrel, upswept tail cone,
    swept wing with two engines buried in each root, tall fin. Polished aluminium, no markings."""
    alu = alu_mat('alu'); glass = glass_dark(); dark = dark_mat()
    R = 1.5
    st = []
    for i in range(61):
        x = 14 - 28 * i / 60
        if x > 8:   # nose
            u = (x - 8) / 6; r = R * (1 - u ** 1.7) ** 0.62; zc = -0.42 * u ** 1.4
        elif x > -6:
            r = R; zc = 0.0
        else:       # tail cone, swept up
            u = (-6 - x) / 8; r = R * (1 - 0.82 * u ** 1.15); zc = 0.95 * u ** 1.7
        st.append((x, max(r, 0.06), max(r, 0.06), zc))
    def mfn(x, a):
        # cockpit glazing: a band on the upper nose
        if 9.6 < x < 10.5 and (0.35 < a < 1.25 or 2 * math.pi - 1.25 < a < 2 * math.pi - 0.35): return 1
        return 0
    if split:
        body = link(bpy.data.objects.new(name, None))
        secs_ = {'nose': [q for q in st if q[0] >= 4.9], 'mid': [q for q in st if -7.1 <= q[0] <= 5.0], 'tail': [q for q in st if q[0] <= -6.9]}
        P = {}
        for k, ss in secs_.items():
            o = loft(f'{name}_{k}', ss, 48, [alu, glass], mfn, close=True); o.parent = body
            sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
            P[k] = o
        body['split'] = True
    else:
        body = loft(name, st, 48, [alu, glass], mfn)
        sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
        P = {'nose': body, 'mid': body, 'tail': body}
    parts = [body]
    # wings (low-mid), sweep ~20 deg, dihedral 3 deg
    for s in (1, -1):
        secs = []
        for y, le_x, ch, tr in ((0.0, 4.6, 8.6, 0.13), (1.4, 4.2, 8.0, 0.13), (4.4, 2.6, 6.0, 0.11), (17.5, -3.6, 2.1, 0.09)):
            secs.append(((le_x, s * y, -0.75 + y * math.tan(math.radians(3))), ch, tr))
        wg = lifting(f'{name}_wing{s}', secs, alu)
        wg.parent = P['mid']; parts.append(wg)
        # buried engines: oval intakes at the root leading edge + round nozzles at the trailing edge
        for yy in (1.95, 3.25):
            le = 4.6 - (yy / 4.4) * 2.0
            it = cylinder(f'{name}_in{s}{yy}', 0.42, 0.5, (le - 0.05, s * yy, -0.72 + yy * 0.05), (0, math.radians(90), 0), dark, 28)
            it.scale = (0.72, 1, 1); it.parent = P['mid']
            nz = cylinder(f'{name}_nz{s}{yy}', 0.36, 0.9, (le - 7.2 + yy * 0.25, s * yy, -0.72 + yy * 0.05), (0, math.radians(90), 0), alu, 28)
            nz.parent = P['mid']
            ni = cylinder(f'{name}_ni{s}{yy}', 0.3, 0.2, (le - 7.66 + yy * 0.25, s * yy, -0.72 + yy * 0.05), (0, math.radians(90), 0), dark, 24)
            ni.parent = P['mid']
        # horizontal stabiliser
        hs = lifting(f'{name}_hs{s}', [((-10.6, s * 0.2, 0.9), 3.2, 0.09), ((-12.9, s * 5.4, 1.15), 1.3, 0.08)], alu)
        hs.parent = P['tail']
    fin = lifting(f'{name}_fin', [((-8.6, 0, 1.2), 5.2, 0.1), ((-12.3, 0, 5.6), 2.0, 0.09)], alu, axis='Z')
    fin.parent = P['tail']
    for o in [ob for ob in bpy.data.objects if ob.name.startswith(name + '_') and ob.type == 'MESH']:
        if o.name.startswith(f'{name}_wing') or o.name.startswith(f'{name}_hs') or o.name.startswith(f'{name}_fin'):
            s2 = o.modifiers.new('sub', 'SUBSURF'); s2.levels = 1; s2.render_levels = 2
    if windows:
        xs = [7.0 - 1.02 * i for i in range(12)]
        window_row(f'{name}_win', P['nose'], [x for x in xs if x > 5.0], math.radians(78), R, 0.0, 0.5, 0.46, 0.06, glass, 0.012)
        window_row(f'{name}_win2', P['mid'], [x for x in xs if x <= 5.0], math.radians(78), R, 0.0, 0.5, 0.46, 0.06, glass, 0.012)
        # cockpit side windows
        window_row(f'{name}_cw', P['nose'], [9.25, 8.75], math.radians(52), R * 0.93, -0.08, 0.38, 0.3, 0.05, glass, 0.03)
    if gear:
        steel = alu_mat('steel', (0.6, 0.62, 0.65), 0.3, False); tyre = flat('tyre', (0.02, 0.02, 0.02), 0.8)
        for (gx, gy) in ((-0.8, 3.6), (-0.8, -3.6), (10.4, 0.0)):
            cylinder(f'{name}_strut{gx}{gy}', 0.1, 1.3, (gx, gy, -1.6), mat=steel).parent = body
            wheels = ((0.55, 0.0), (-0.55, 0.0)) if gx < 5 else ((0.0, 0.0),)
            for dx, _ in wheels:
                for dy in ((-0.28, 0.28) if gx < 5 else (-0.22, 0.22)):
                    cylinder(f'{name}_wh{gx}{gy}{dx}{dy}', 0.46 if gx < 5 else 0.38, 0.26, (gx + dx, gy + dy, -2.3 if gx < 5 else -2.32), (math.radians(90), 0, 0), tyre, 28).parent = body
    body['parts'] = {k: v.name for k, v in P.items()}
    return body


# ---------------------------------------------------------------- modern twin-jet
def modern_jet(name='jet', windows=True):
    white = paint_mat('jet_white', (0.88, 0.89, 0.9)); blue = paint_mat('jet_blue', (0.02, 0.12, 0.42))
    glass = glass_dark(); dark = dark_mat(); alu = alu_mat('alu_m', (0.75, 0.77, 0.8), 0.25, False)
    R = 2.0
    st = []
    for i in range(71):
        x = 19 - 38 * i / 70
        if x > 13: u = (x - 13) / 6; r = R * (1 - u ** 2.4) ** 0.5; zc = -0.3 * u ** 1.6
        elif x > -9: r = R; zc = 0
        else: u = (-9 - x) / 10; r = R * (1 - 0.86 * u ** 1.2); zc = 1.1 * u ** 1.8
        st.append((x, max(r, 0.08), max(r, 0.08), zc))
    def mfn(x, a):
        if 14.6 < x < 15.4 and (0.5 < a < 1.3 or 2 * math.pi - 1.3 < a < 2 * math.pi - 0.5): return 2
        if math.pi * 0.62 < a < math.pi * 1.38: return 1   # blue belly
        return 0
    body = loft(name, st, 56, [white, blue, glass], mfn)
    sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    for s in (1, -1):
        secs = [((5.5, s * 0.0, -1.3), 8.0, 0.13), ((4.6, s * 2.0, -1.25), 7.2, 0.12), ((-4.0, s * 17.0, -0.3), 2.0, 0.09)]
        wg = lifting(f'{name}_wing{s}', secs, white); wg.parent = body
        wl = lifting(f'{name}_wl{s}', [((-3.9, s * 17.0, -0.3), 1.9, 0.08), ((-5.2, s * 17.4, 2.0), 0.8, 0.08)], blue, axis='Z')
        wl.parent = body
        # nacelle under the wing
        nac = loft(f'{name}_nac{s}', [(9.5 - 5.2 * k / 10, 1.25 * (1 - 0.45 * (k / 10) ** 2.2) * (0.93 + 0.07 * min(1, k / 1.5)), 1.25 * (1 - 0.45 * (k / 10) ** 2.2) * (0.93 + 0.07 * min(1, k / 1.5)), 0) for k in range(11)], 40, [alu], close=False)
        nac.modifiers.new('sol', 'SOLIDIFY').thickness = 0.06
        nac.location = (0.6, s * 6.2, -2.6); nac.parent = body
        fan = cylinder(f'{name}_fan{s}', 1.12, 0.1, (9.6, s * 6.2, -2.6), (0, math.radians(90), 0), dark, 32); fan.parent = body
        spn = cylinder(f'{name}_spn{s}', 0.25, 0.4, (9.7, s * 6.2, -2.6), (0, math.radians(90), 0), alu, 16); spn.parent = body
        pyl = cube(f'{name}_pyl{s}', (3.6, 0.3, 1.2), (5.6, s * 6.2, -1.55), alu, bevel=0.1); pyl.parent = body
        hs = lifting(f'{name}_hs{s}', [((-14.0, s * 0.3, 1.2), 4.0, 0.09), ((-17.4, s * 7.0, 1.6), 1.5, 0.08)], white); hs.parent = body
    fin = lifting(f'{name}_fin', [((-11.6, 0, 1.6), 6.4, 0.1), ((-16.6, 0, 8.4), 2.4, 0.09)], blue, axis='Z'); fin.parent = body
    if windows:
        window_row(f'{name}_win', body, [11.0 - 0.95 * i for i in range(22)], math.radians(74), R, 0.0, 0.3, 0.42, 0.13, glass, 0.01)
    for o in [ob for ob in bpy.data.objects if ob.name.startswith(name + '_') and ob.type == 'MESH' and ('wing' in ob.name or 'hs' in ob.name or 'fin' in ob.name)]:
        s2 = o.modifiers.new('sub', 'SUBSURF'); s2.levels = 1; s2.render_levels = 2
    return body


# ---------------------------------------------------------------- clouds
def cloud_mat(name='cloud', color=(1, 1, 1), warm=(1.0, 0.95, 0.88), density=0.5, scale=0.004, seed=0.0, emit=0.25, sharp=0.18):
    """alpha-cut noise card for layered cloud decks; object-space so cards can be scrolled by moving the mapping"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'DITHERED'
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs[0])
    mp.inputs['Scale'].default_value = (scale, scale * 1.6, scale)
    mp.inputs['Location'].default_value = (seed * 13.7, seed * 7.1, 0)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 9
    nz.inputs['Roughness'].default_value = 0.58; nz.inputs['Distortion'].default_value = 0.25
    l.new(mp.outputs[0], nz.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1 - density; mr.inputs[2].default_value = 1 - density + sharp
    l.new(nz.outputs['Fac'], mr.inputs[0]); l.new(mr.outputs[0], b.inputs['Alpha'])
    sh = n.new('ShaderNodeMix'); sh.data_type = 'RGBA'; l.new(mr.outputs[0], sh.inputs['Factor'])
    sh.inputs[6].default_value = (*[c * 0.72 for c in color], 1); sh.inputs[7].default_value = (*color, 1)
    l.new(sh.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0.0
    b.inputs['Emission Color'].default_value = (*warm, 1); b.inputs['Emission Strength'].default_value = emit
    b.inputs['Subsurface Weight'].default_value = 0.0
    m['map'] = mp.name
    return m


def cloud_deck(name='deck', z=0.0, size=6000, layers=7, gap=14.0, color=(1, 1, 1), warm=(1, 0.95, 0.88), density=0.48,
               scale=0.004, emit=0.25, seed=1):
    """stacked noise cards -> a fluffy cloud sea seen from above or the side"""
    objs = []
    for i in range(layers):
        k = i / max(layers - 1, 1)
        dens = density * (1 - 0.55 * abs(k - 0.35) ** 1.3)
        m = cloud_mat(f'{name}_m{i}', tuple(c * (0.82 + 0.18 * k) for c in color), warm, dens, scale, seed + i * 0.031, emit * (0.6 + 0.6 * k))
        o = plane(f'{name}_{i}', size, size, (0, 0, z + i * gap), m, uv_m=size)
        o.visible_shadow = False
        o['bx'] = seed * 13.7 + i * 0.031 * 13.7; o['by'] = seed * 7.1 + i * 0.031 * 7.1; o['sc'] = scale
        objs.append(o)
    return objs


def scroll_deck(objs, dx, dy=0.0):
    for o in objs:
        mt = o.data.materials[0]; mp = mt.node_tree.nodes[mt['map']]
        mp.inputs['Location'].default_value[0] = o['bx'] + dx * o['sc']
        mp.inputs['Location'].default_value[1] = o['by'] + dy * o['sc'] * 1.6


def cloud_sea(name='sea', z=-400.0, size=9000, seg=640, amp=110.0, noise=420.0, low=(0.52, 0.6, 0.74), high=(1.0, 1.0, 1.0),
              warm=(1.0, 0.96, 0.9), emit=0.12, seed=0):
    """opaque billowy cloud floor: a grid displaced by a procedural clouds texture (scroll via the returned empty)"""
    def f(bm): bmesh.ops.create_grid(bm, x_segments=seg, y_segments=seg, size=size / 2, calc_uvs=True)
    o = mesh_obj(name, f); o.location = (0, 0, z)
    emp = bpy.data.objects.new(name + '_tex', None); link(emp); emp.location = (seed * 977.0, seed * 331.0, 0)
    tx = bpy.data.textures.new(name + '_t', 'CLOUDS'); tx.noise_scale = noise; tx.noise_depth = 5; tx.noise_basis = 'ORIGINAL_PERLIN'
    tx.contrast = 1.25
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tx; d.texture_coords = 'OBJECT'; d.texture_coords_object = emp
    d.strength = amp * 2.4; d.mid_level = 0.5; d.direction = 'Z'
    tx2 = bpy.data.textures.new(name + '_t2', 'CLOUDS'); tx2.noise_scale = noise * 0.22; tx2.noise_depth = 2; tx2.noise_type = 'SOFT_NOISE'
    d2 = o.modifiers.new('disp2', 'DISPLACE'); d2.texture = tx2; d2.texture_coords = 'OBJECT'; d2.texture_coords_object = emp
    d2.strength = amp * 0.9; d2.mid_level = 0.5; d2.direction = 'Z'
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 1.0; sm.iterations = 6
    for p in o.data.polygons: p.use_smooth = True
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    gm = n.new('ShaderNodeNewGeometry')
    sx = n.new('ShaderNodeSeparateXYZ'); l.new(gm.outputs['Position'], sx.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = z - amp * 1.4; mr.inputs[2].default_value = z + amp * 1.4
    l.new(sx.outputs['Z'], mr.inputs[0])
    gam = n.new('ShaderNodeMath'); gam.operation = 'POWER'; gam.inputs[1].default_value = 0.7; l.new(mr.outputs[0], gam.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(gam.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*low, 1); mx.inputs[7].default_value = (*high, 1)
    l.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 1.0; b.inputs['Specular IOR Level'].default_value = 0.0
    b.inputs['Sheen Weight'].default_value = 0.25; b.inputs['Sheen Roughness'].default_value = 0.6
    em = n.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = emit
    l.new(gam.outputs[0], em.inputs[0]); l.new(em.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (*warm, 1)
    # cauliflower puffs: two scales of noise bump
    nz1 = n.new('ShaderNodeTexNoise'); nz1.inputs['Scale'].default_value = 0.025; nz1.inputs['Detail'].default_value = 6
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 0.06; nz2.inputs['Detail'].default_value = 2
    l.new(gm.outputs['Position'], nz1.inputs['Vector']); l.new(gm.outputs['Position'], nz2.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.25
    l.new(nz2.outputs['Fac'], ad.inputs[0]); l.new(nz1.outputs['Fac'], ad.inputs[2])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 14.0
    l.new(ad.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    # aerial perspective: blend to a haze colour with camera distance
    cd = n.new('ShaderNodeCameraData')
    hz = n.new('ShaderNodeMapRange'); hz.inputs[1].default_value = 150; hz.inputs[2].default_value = 4200
    l.new(cd.outputs['View Distance'], hz.inputs[0])
    hp = n.new('ShaderNodeMath'); hp.operation = 'POWER'; hp.inputs[1].default_value = 0.8; l.new(hz.outputs[0], hp.inputs[0])
    ms = n.new('ShaderNodeMixShader'); l.new(hp.outputs[0], ms.inputs[0])
    hzE = n.new('ShaderNodeEmission'); hzE.inputs['Color'].default_value = (0.78, 0.84, 0.93, 1); hzE.inputs['Strength'].default_value = 1.0
    out = n['Material Output']
    l.new(b.outputs[0], ms.inputs[1]); l.new(hzE.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], out.inputs['Surface'])
    m['haze'] = hzE.name
    o.data.materials.append(m)
    o['tex'] = emp.name
    return o, emp
