"""Flame-in-space toolkit: flames that morph teardrop <-> sphere, candle, particles, arrows, haze, station inside + outside, crew. Metres."""
from kit import *
import numpy as np

HEAT = (1.0, 0.33, 0.06); COOL = (0.08, 0.55, 1.0); WHT3 = (0.9, 0.95, 1.0)


_look0 = look


def look(samples=32, exposure=0.0, th=1.0, gl=0.35, lk=None):
    r = _look0(samples, exposure, th, gl); v = bpy.context.scene.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = exposure; return r


class NG:
    """tiny helper to write shader maths"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links
        for x in list(s.n):
            if x.type != 'OUTPUT_MATERIAL': s.n.remove(x)
        s.out = s.n['Material Output'].inputs[0]; s.m.surface_render_method = 'BLENDED'
    def _in(s, sock, v):
        if hasattr(v, 'is_output'): s.l.new(v, sock)
        else: sock.default_value = v
    def op(s, o, a, b=0.0, clamp_=False):
        x = s.n.new('ShaderNodeMath'); x.operation = o; x.use_clamp = clamp_; s._in(x.inputs[0], a); s._in(x.inputs[1], b); return x.outputs[0]
    def mul(s, *a):
        r = a[0]
        for b in a[1:]: r = s.op('MULTIPLY', r, b)
        return r
    def add(s, *a):
        r = a[0]
        for b in a[1:]: r = s.op('ADD', r, b)
        return r
    def pow(s, a, b): return s.op('POWER', a, b)
    def val(s, key, v):
        x = s.n.new('ShaderNodeValue'); x.outputs[0].default_value = v; NODES[(s.m.name, key)] = x; return x.outputs[0]
    def mr(s, v, a, b, c=0.0, d=1.0):
        x = s.n.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; s._in(x.inputs[0], v)
        for i, q in enumerate((a, b, c, d)): s._in(x.inputs[1 + i], q)
        return x.outputs[0]
    def ramp(s, v, stops):
        x = s.n.new('ShaderNodeValToRGB'); s._in(x.inputs[0], v); e = x.color_ramp.elements
        e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]: q = e.new(p); q.color = (*c, 1)
        return x.outputs[0]
    def mix(s, f, a, b):
        x = s.n.new('ShaderNodeMix'); x.data_type = 'RGBA'; s._in(x.inputs[0], f)
        for i, c in ((6, a), (7, b)): s._in(x.inputs[i], c if hasattr(c, 'is_output') else (*c, 1))
        return x.outputs[2]
    def cos(s):
        x = s.n.new('ShaderNodeLayerWeight'); x.inputs[0].default_value = 0.5; return s.op('SUBTRACT', 1.0, x.outputs['Facing'])
    def front(s):
        g = s.n.new('ShaderNodeNewGeometry'); return s.op('SUBTRACT', 1.0, g.outputs['Backfacing'])
    def attr(s, k):
        x = s.n.new('ShaderNodeAttribute'); x.attribute_name = k; return x.outputs['Fac']
    def noise(s, scale, detail=4, coord='Object', offs=None, dist=0.0):
        tc = s.n.new('ShaderNodeTexCoord'); mp = s.n.new('ShaderNodeMapping'); s.l.new(tc.outputs[coord], mp.inputs[0])
        nz = s.n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail; nz.inputs['Distortion'].default_value = dist; s.l.new(mp.outputs[0], nz.inputs['Vector'])
        if offs: NODES[(s.m.name, offs)] = mp
        return nz.outputs['Fac']
    def emit(s, col, st, alpha=0.0):
        """additive glow; alpha 0..1 also hides what is behind"""
        e = s.n.new('ShaderNodeEmission'); s._in(e.inputs[0], col if hasattr(col, 'is_output') else (*col, 1)); s._in(e.inputs[1], st)
        t = s.n.new('ShaderNodeBsdfTransparent')
        if alpha != 0.0:
            k = s.op('SUBTRACT', 1.0, alpha); cb = s.n.new('ShaderNodeCombineColor')
            for i in range(3): s._in(cb.inputs[i], k)
            s.l.new(cb.outputs[0], t.inputs[0])
        a = s.n.new('ShaderNodeAddShader'); s.l.new(t.outputs[0], a.inputs[0]); s.l.new(e.outputs[0], a.inputs[1]); s.l.new(a.outputs[0], s.out); return s.m


def sv(m, key, v): NODES[(m if isinstance(m, str) else m.name, key)].outputs[0].default_value = v


def ghost(o):
    o.visible_shadow = False; o.visible_diffuse = False; return o


# ---------------------------------------------------------------- flame
_fc = [0]


class Flame:
    """at(t, m, blue, size, power): m 0 teardrop .. 1 sphere; blue 0 yellow .. 1 blue. Root sits at the wick tip, +Z is up."""
    SEG, RNG = 40, 44

    def __init__(s, loc=(0, 0, 0), scale=1.0, light=1.0, parent=None):
        _fc[0] += 1; k = _fc[0]; s.k = k; s.root = empty(f'flame{k}', loc); s.root.scale = (scale,) * 3; s.scale = scale; s.L0 = light
        if parent: s.root.parent = parent
        s.obs = []
        for i, (nm, w) in enumerate((('halo', 1.75), ('body', 1.0), ('core', 0.62))):
            m = getattr(s, '_' + nm)(f'{nm}{k}'); o = lathe(nm, [(0.01, 0.0)] * (s.RNG + 1), m, s.SEG); ghost(o); o.parent = s.root
            a = o.data.attributes.new('v', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.repeat(np.linspace(0, 1, s.RNG + 1), s.SEG).astype(np.float32)); s.obs.append((o, w, m))
        s.lamp = point((0, 0, 0), 1, (1, 0.6, 0.25), 0.012 * scale); s.lamp.parent = s.root
        ang = 2 * np.pi * np.arange(s.SEG) / s.SEG; s.ca, s.sa = np.cos(ang), np.sin(ang)

    YB = [(0.0, (0.03, 0.12, 1.0)), (0.10, (0.05, 0.10, 0.6)), (0.22, (0.75, 0.20, 0.02)), (0.42, (1.0, 0.58, 0.05)), (0.72, (1.0, 0.44, 0.025)), (1.0, (1.0, 0.18, 0.01))]

    def _body(s, nm):
        g = NG(nm); v = g.attr('v'); c = g.cos(); f = g.front(); b = g.val('blue', 0); m = g.val('m', 0); p = g.val('p', 1)
        yc = g.mix(m, g.ramp(v, s.YB), (1.0, 0.44, 0.03)); ys = g.ramp(v, [(0.0, (.16,) * 3), (0.14, (.10,) * 3), (0.40, (1,) * 3), (0.8, (1,) * 3), (1.0, (.45,) * 3)])
        yk = g.mul(g.pow(c, 1.25), g.add(g.mul(ys, g.op('SUBTRACT', 1, m)), g.mul(m, 0.85)), 1.9)
        rim = g.mul(g.pow(g.op('SUBTRACT', 1, c), 1.5), g.mr(c, 0.0, 0.32)); bk = g.add(g.mul(rim, 5.4), g.mul(c, 0.17))
        bc = g.mix(g.mr(rim, 0.1, 0.6), (0.015, 0.10, 0.95), (0.10, 0.50, 1.0))
        st = g.mul(f, p, g.add(g.mul(yk, g.pow(g.op('SUBTRACT', 1, b), 1.6)), g.mul(bk, g.pow(b, 1.4))))
        return g.emit(g.mix(g.mr(b, 0.38, 0.62), yc, bc), st, g.mul(f, g.op('MINIMUM', p, 1.0), g.pow(c, 0.7), g.add(0.80, g.mul(b, -0.52))))

    def _core(s, nm):
        g = NG(nm); v = g.attr('v'); c = g.cos(); f = g.front(); b = g.val('blue', 0); m = g.val('m', 0); p = g.val('p', 1)
        ys = g.ramp(v, [(0.0, (0,) * 3), (0.22, (0,) * 3), (0.5, (1,) * 3), (0.85, (.8,) * 3), (1.0, (.1,) * 3)])
        yk = g.mul(g.pow(c, 1.4), g.add(g.mul(ys, g.op('SUBTRACT', 1, m)), g.mul(m, 0.55)), 2.1)
        st = g.mul(f, p, g.add(g.mul(yk, g.pow(g.op('SUBTRACT', 1, b), 1.8)), g.mul(g.pow(c, 2.2), 0.30, b)))
        return g.emit(g.mix(g.mr(b, 0.38, 0.62), (1.0, 0.84, 0.20), (0.10, 0.35, 1.0)), st)

    def _halo(s, nm):
        g = NG(nm); c = g.cos(); f = g.front(); b = g.val('blue', 0); g.val('m', 0); p = g.val('p', 1)
        return g.emit(g.mix(g.mr(b, 0.38, 0.62), (1.0, 0.30, 0.04), (0.03, 0.16, 1.0)), g.mul(f, p, g.pow(c, 3.2), g.add(0.20, g.mul(b, 0.14))))

    def at(s, t, m=0.0, blue=0.0, size=1.0, power=1.0, flick=1.0, H=0.046, R=0.0088, S=0.021, tilt=(0, 0), light=None):
        size = max(size, 1e-3); n = s.RNG + 1; u = np.linspace(0, 1, n); fl = 1 + 0.04 * flick * (1 - m) * (math.sin(t * 17) + 0.6 * math.sin(t * 29.3 + 1))
        for o, w, mt in s.obs:
            uu = 0.5 - 0.5 * np.cos(np.pi * u); f = uu ** 0.55 * (1 - uu) ** 0.95; f = f / f.max()
            hh = H * fl * (1.0 if w <= 1 else 1.22) * (1.0 if w >= 1 else 0.80); z0 = -0.007 if w >= 1 else 0.003
            if w > 1: z0 = -0.013
            rt = R * w * f; zt = z0 + hh * uu; rr = S * w * np.sin(np.pi * u); zs = -S * w * np.cos(np.pi * u)
            r = (rt * (1 - m) + rr * m) * size; z = (zt * (1 - m) + zs * m) * size
            wob = (1 - m) * flick * uu ** 2 * 0.0024 * size; dx = wob * np.sin(t * 9 - uu * 4) + tilt[0] * uu ** 2 * size * (1 - m); dy = wob * np.sin(t * 7.3 - uu * 5 + 2) + tilt[1] * uu ** 2 * size * (1 - m)
            co = np.stack([np.outer(r, s.ca) + dx[:, None], np.outer(r, s.sa) + dy[:, None], np.repeat(z[:, None], s.SEG, 1)], -1).astype(np.float32)
            o.data.vertices.foreach_set('co', co.ravel()); o.data.update(); sv(mt, 'blue', blue); sv(mt, 'm', m); sv(mt, 'p', power)
        q = lambda a, b: a + (b - a) * blue
        s.lamp.location = (0, 0, H * 0.45 * (1 - m) * size); s.lamp.data.color = (q(1, .10), q(.52, .34), q(.18, 1)); s.lamp.data.energy = (light if light is not None else s.L0) * power * size * q(1, 0.55) * fl
        for o, _, _ in s.obs: o.hide_render = power < 0.004


def wax(name='wax', col=(0.86, 0.80, 0.68)):
    """candle wax whose top glows from the flame (value 'g'), colour value nodes stay warm/cool via 'b'"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.38; b.inputs['Coat Weight'].default_value = 0.25
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sx.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs[1].default_value = -0.055; mr.inputs[2].default_value = 0.004; l.new(sx.outputs['Z'], mr.inputs[0])
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; l.new(mr.outputs[0], pw.inputs[0])
    g = n.new('ShaderNodeValue'); g.outputs[0].default_value = 0.6; mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(pw.outputs[0], mu.inputs[0]); l.new(g.outputs[0], mu.inputs[1]); l.new(mu.outputs[0], b.inputs['Emission Strength'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (1.0, 0.36, 0.07, 1); mx.inputs[7].default_value = (0.04, 0.16, 1.0, 1); bl = n.new('ShaderNodeValue'); bl.outputs[0].default_value = 0; l.new(bl.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs['Emission Color'])
    NODES[(m.name, 'g')] = g; NODES[(m.name, 'b')] = bl; NODES[(m.name, 'bsdf')] = b
    return m


def candle(r=0.0125, h=0.15, loc=(0, 0, 0), col=(0.86, 0.80, 0.68), holder=False, drips=True, name='wax', floaty=False):
    """origin at the wick tip; candle hangs below. returns root, wax material"""
    root = empty('candle', loc); m = wax(name, col); top = -0.011
    prof = [(0.0005, top - 0.0035), (r * 0.45, top - 0.0030), (r * 0.78, top - 0.0008), (r * 0.93, top + 0.0002), (r, top - 0.0016), (r * 1.01, top - 0.010), (r, top - h * 0.5), (r * 1.01, top - h + 0.002), (r * 0.96, top - h), (0.0005, top - h)]
    def lt(nm, pr, mt, seg=48): o = lathe(nm, pr[::-1], mt, seg); o.parent = root; return o
    lt('cbody', prof, m)
    pool = gloss(name + 'pool', (0.9, 0.62, 0.32), 0.05, coat=1); d = cyl('pool', r * 0.72, 0.0008, (0, 0, top - 0.0016), pool); d.parent = root
    wk = rope('wick', [(0, 0, top - 0.004), (0.0002, 0, -0.006), (0.0009, 0.0002, -0.002), (0.0024, 0.0004, 0.0012)], 0.00085, gloss(name + 'wk', (0.012, 0.009, 0.008), 0.9)); wk.parent = root
    tip = sphere('ember', 0.0011, (0.0024, 0.0004, 0.0012), glow(name + 'emb', (1.0, 0.16, 0.02), 6), 2); tip.parent = root
    root['r'] = r
    if drips:
        rg = random.Random(5)
        for i in range(6):
            a = i * 1.05 + rg.uniform(0, .5); L = rg.uniform(0.012, 0.045); x, y = math.cos(a) * r, math.sin(a) * r
            o = lathe('drip', [(0.0003, 0), (0.0014, 0.0008), (0.0021, 0.0028), (0.0016, 0.006), (0.0010, L * 0.6), (0.0006, L)], m, 14); o.data.transform(Matrix.Translation((x, y, top - 0.001 - L))); o.parent = root
    if holder:
        bm_ = metal(name + 'brass', (0.95, 0.60, 0.22), 0.22); zb = top - h
        lt('hold', [(0.0005, zb - 0.012), (0.045, zb - 0.012), (0.050, zb - 0.010), (0.052, zb - 0.004), (0.049, zb - 0.003), (0.044, zb - 0.008), (0.019, zb - 0.007), (0.0155, zb + 0.004), (0.0165, zb + 0.022), (0.0175, zb + 0.024), (0.0150, zb + 0.024), (0.0140, zb + 0.002)][::-1], bm_, 64)
        rg_ = [(0.060 + 0.014 * math.cos(a), 0, zb - 0.002 + 0.012 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(25)]]; h_ = rope('ear', rg_, 0.0028, bm_); h_.parent = root
        root['base'] = zb - 0.012
    if floaty:
        rg = random.Random(9)
        for i in range(9):
            a = rg.uniform(0, 6.28); q = rg.uniform(0.03, 0.085); o = sphere('blob', rg.uniform(0.0012, 0.0034), (math.cos(a) * q, math.sin(a) * q, rg.uniform(-0.12, 0.02)), m, 2); o.parent = root
    return root, m


# ---------------------------------------------------------------- particles / arrows / haze
class Dots:
    """n little solids moved every frame: set(positions Nx3, scales N)"""
    def __init__(s, n, r, mat, pair=0.0, sub=1, seed=1, ghosted=False):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        if pair:
            bmesh.ops.translate(bm, vec=(pair / 2, 0, 0), verts=bm.verts); g = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bmesh.ops.translate(bm, vec=(-pair / 2, 0, 0), verts=g['verts'])
        tv = np.array([v.co[:] for v in bm.verts], np.float32); bm.verts.index_update(); tf = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        rg = np.random.default_rng(seed); s.n = n; s.k = len(tv); T = []
        for i in range(n):
            q = rg.standard_normal(4); q /= np.linalg.norm(q); T.append(tv @ np.array(__import__('mathutils').Quaternion(q).to_matrix(), np.float32).T if pair else tv)
        s.T = np.array(T, np.float32); me = bpy.data.meshes.new('dots'); me.from_pydata(s.T.reshape(-1, 3).tolist(), [], [[a + i * s.k for a in f] for i in range(n) for f in tf])
        s.o = link(bpy.data.objects.new('dots', me)); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if ghosted: ghost(s.o)
    def set(s, P, sc=1.0):
        sc = np.broadcast_to(np.asarray(sc, np.float32), (s.n,)); s.o.data.vertices.foreach_set('co', (s.T * sc[:, None, None] + np.asarray(P, np.float32)[:, None, :]).ravel()); s.o.data.update()


def aglow(name, col, st=3.0, alpha=0.9):
    """solid glowing material that can fade: sv(m,'a',0..1)"""
    g = NG(name); a = g.val('a', 1.0); return g.emit(col, g.mul(a, st), g.mul(a, alpha))


def shaded(name, col, st=2.2):
    """glowing arrow material with a little form shading, fades with 'a'"""
    g = NG(name); a = g.val('a', 1.0); c = g.cos(); return g.emit(g.mix(g.mr(c, 0.1, 0.9), tuple(x * 0.35 for x in col), col), g.mul(a, st, g.front()), g.mul(a, g.front(), 0.96))


class Arrow:
    """curved arrow that draws itself: at(k0, k1) = visible part of the path 0..1"""
    def __init__(s, pts, r, mat, head=3.0):
        P = [Vector(p) for p in pts]; fine = []
        for i in range(len(P) - 1):       # Catmull-Rom
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for j in range(10): u = j / 10; fine.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
        s.P = fine + [P[-1]]; s.r = r; s.hl = r * head * 1.5
        s.tube = ghost(rope('arr', [tuple(p) for p in s.P], r, mat)); s.tube.data.bevel_resolution = 5
        s.head = ghost(bm_obj('hd', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r * head, radius2=0.0, depth=s.hl), mat, False))
    def pt(s, k): x = clamp(k) * (len(s.P) - 1); i = min(int(x), len(s.P) - 2); return s.P[i].lerp(s.P[i + 1], x - i)
    def at(s, k0, k1):
        vis = k1 - k0 > 0.02; s.tube.hide_render = s.head.hide_render = not vis
        if not vis: return
        N = len(s.P); pts = [s.pt(lerp(k0, k1, i / (N - 1))) for i in range(N)]
        for q, p in zip(s.tube.data.splines[0].points, pts): q.co = (*p, 1)
        d = (s.pt(k1) - s.pt(k1 - 0.04)).normalized(); s.head.location = pts[-1] + d * s.hl * 0.35; s.head.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.head.scale = (min(1, (k1 - k0) * 5),) * 3


def ripple_mat(name, col=HEAT, st=2.6):
    """thin expanding sphere: bright soft rim. fades with 'a'"""
    g = NG(name); a = g.val('a', 1.0); c = g.cos(); rim = g.mul(g.pow(g.op('SUBTRACT', 1, c), 3.0), g.mr(c, 0.0, 0.25)); return g.emit(col, g.mul(g.front(), a, st, g.add(rim, 0.012)))


def haze_ball(name, col=(0.32, 0.34, 0.38), layers=3, sub=5):
    """swirling smoke ball radius 1; returns root, set(t, density, lit)"""
    root = empty(name); obs = []
    for i in range(layers):
        g = NG(f'{name}{i}'); a = g.val('a', 0.5); c = g.cos(); lit = g.val('lit', 0.35)
        nz = g.mr(g.noise(1.7 + 0.5 * i, 6, offs='mp', dist=1.4), 0.36, 0.70); al = g.mul(g.front(), g.pow(c, 1.1), nz, a)
        m = g.emit(col, g.mul(al, lit), al); o = ghost(sphere(name + 'o', 1.0 - 0.2 * i, (0, 0, 0), m, sub)); o.parent = root; obs.append((o, m, i))
    def st(t, dens, lit=0.4):
        for o, m, i in obs: o.rotation_euler = (t * 0.10 * (1 if i % 2 else -1), t * 0.07 * i, t * (0.16 + 0.07 * i) * (1 if i % 2 else -1)); sv(m, 'a', dens); sv(m, 'lit', lit); NODES[(m.name, 'mp')].inputs['Location'].default_value = (t * 0.06, i * 3.1, t * 0.09)
    return root, st


class Smoke:
    """curling smoke threads rising from a point; at(t since start, strength)"""
    def __init__(s, src, n=5, H=0.5, seed=2, col=(0.55, 0.6, 0.7), r=0.004, st=0.9):
        s.src = Vector(src); s.H = H; s.th = []; rg = random.Random(seed); s.N = 70
        for i in range(n):
            g = NG(f'smk{seed}_{i}'); a = g.val('a', 1); v = g.attr('v'); al = g.mul(g.front(), g.pow(g.cos(), 1.3), g.mr(v, 1.0, 0.25), a, g.mr(g.noise(14, 4, offs='mp'), 0.25, 0.7))
            m = g.emit(col, g.mul(al, st), g.mul(al, 0.8)); o = lathe('smk', [(0.001, 0)] * s.N, m, 12); ghost(o); at = o.data.attributes.new('v', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(np.linspace(0, 1, s.N), 12).astype(np.float32))
            s.th.append((o, m, [rg.uniform(0, 6.28) for _ in range(5)], rg.uniform(0.75, 1.25), r * rg.uniform(0.7, 1.4)))
        q = 2 * np.pi * np.arange(12) / 12; s.c, s.s = np.cos(q), np.sin(q)
    def at(s, t, a=1.0, speed=0.22, wind=(0, 0)):
        for o, m, ph, k, r in s.th:
            top = max(1e-3, min(s.H * k, speed * k * max(t, 0))); u = np.linspace(0, 1, s.N); z = u * top; w = np.clip(z / s.H, 0, 1)
            amp = s.H * 0.14 * w ** 1.3; x = amp * (np.sin(z / s.H * 9 - t * 3.0 + ph[0]) + 0.5 * np.sin(z / s.H * 19 - t * 4.4 + ph[1])) + wind[0] * w; y = amp * (np.sin(z / s.H * 8 - t * 2.7 + ph[2]) + 0.5 * np.sin(z / s.H * 17 - t * 4.1 + ph[3])) + wind[1] * w
            rr = r * (0.35 + 3.2 * w); co = np.stack([x[:, None] + np.outer(rr, s.c), y[:, None] + np.outer(rr, s.s), np.repeat(z[:, None], 12, 1)], -1) + np.array(s.src)
            o.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); o.data.update(); sv(m, 'a', a); NODES[(m.name, 'mp')].inputs['Location'].default_value = (0, 0, -t * 0.12)
            o.hide_render = t <= 0.02 or a < 0.01


# ---------------------------------------------------------------- station interior: square tube along Y, camera looks +Y
class Boxes:
    """collect boxes, build one bevelled mesh per material"""
    def __init__(s): s.d = {}
    def add(s, mat, size, loc, rot=None): s.d.setdefault(mat, []).append((size, loc, rot))
    def build(s, bevel=0.006):
        for mat, L in s.d.items():
            def f(bm):
                for size, loc, rot in L:
                    M = Matrix.Translation(Vector(loc)) @ (rot.to_4x4() if rot else Matrix.Identity(4)) @ Matrix.Diagonal((*size, 1)); bmesh.ops.create_cube(bm, size=1.0, matrix=M)
            o = bm_obj('bx', f, mat); md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'


def screen_mat(name, hue=(0.05, 0.5, 0.9), st=1.6):
    """laptop screen: dark interface with bright lines and blocks"""
    g = NG(name); tc = g.n.new('ShaderNodeTexCoord'); br = g.n.new('ShaderNodeTexBrick'); g.l.new(tc.outputs['Generated'], br.inputs[0]); br.inputs['Scale'].default_value = 7; br.inputs['Mortar Size'].default_value = 0.035
    br.inputs['Color1'].default_value = (*hue, 1); br.inputs['Color2'].default_value = (0.01, 0.03, 0.06, 1); br.inputs['Mortar'].default_value = (0.004, 0.008, 0.015, 1); return g.emit(br.outputs[0], st, 1.0)


def station(y0=-3.2, y1=5.4, w=1.08, seed=4, lamps=True, energy=1.0, tint=(1.0, 0.97, 0.92), hatch=True, clutter=True, accent=1.0):
    rg = random.Random(seed); B = Boxes()
    P = {'white': gloss('pw', (0.72, 0.73, 0.74), 0.42), 'grey': gloss('pg', (0.34, 0.36, 0.40), 0.45), 'cream': gloss('pc', (0.66, 0.60, 0.48), 0.5), 'dark': gloss('pd', (0.035, 0.04, 0.05), 0.4), 'blue': gloss('pb', (0.03, 0.14, 0.55), 0.35),
         'steel': metal('ps', (0.62, 0.65, 0.70), 0.3), 'orange': gloss('po', (0.95, 0.26, 0.02), 0.4), 'yellow': gloss('py', (0.95, 0.60, 0.03), 0.4), 'green': glow('pgl', (0.05, 1.0, 0.25), 5), 'amber': glow('pal', (1.0, 0.45, 0.05), 5), 'cyan': glow('pcl', (0.1, 0.7, 1.0), 4), 'red': gloss('pr', (0.75, 0.02, 0.02), 0.35)}
    S = {'strip': glow('strip', tint, 5.5 * energy), 'P': P}
    faces = [(0, Vector((1, 0, 0)), Vector((0, 0, 1))), (1, Vector((-1, 0, 0)), Vector((0, 0, 1))), (2, Vector((0, 0, 1)), Vector((1, 0, 0))), (3, Vector((0, 0, -1)), Vector((1, 0, 0)))]
    nR = int(round((y1 - y0) / 1.05)); LAP = []
    for k in range(nR):
        yc = y0 + (k + 0.5) * 1.05
        for fi, nrm, up in faces:
            c = nrm * w + Vector((0, yc, 0)); R = Matrix((Vector((0, 1, 0)), up, nrm)).transposed()    # local x=along Y, y=across, z=outwards
            def put_(mat, sx, sy, sz, x, y, z): B.add(P[mat], (sx, sy, sz), c + R @ Vector((x, y, z)), R)
            put_('dark', 1.05, 2 * w, 0.06, 0, 0, 0.10); put_('grey', 0.035, 1.72, 0.10, 0.507, 0, 0.0); put_('grey', 0.035, 1.72, 0.10, -0.507, 0, 0.0)
            y = -0.84
            while y < 0.80:
                h = min(rg.choice((0.14, 0.20, 0.28, 0.40)), 0.84 - y); cols = rg.choice((1, 1, 2, 2, 3))
                for q in range(cols):
                    sx = 0.96 / cols; x = -0.48 + sx * (q + 0.5); mat = rg.choice(('white', 'white', 'white', 'grey', 'cream', 'white', 'dark' if h < 0.25 else 'white', 'blue' if h < 0.2 else 'grey')); dz = rg.choice((0, 0, 0.012, -0.012))
                    put_(mat, sx - 0.014, h - 0.014, 0.05, x, y + h / 2, 0.02 - dz)
                    zf = -0.012 - dz                              # front face
                    if h >= 0.14 and rg.random() < 0.6: put_('steel', min(0.14, sx * .5), 0.014, 0.022, x, y + h * 0.22, zf - 0.006)
                    if rg.random() < 0.40: put_(rg.choice(('green', 'amber', 'cyan', 'green')), 0.010, 0.010, 0.006, x - sx * 0.36, y + h * 0.78, zf)
                    if rg.random() < 0.35: put_(rg.choice(('yellow', 'orange', 'dark', 'red')), 0.075, 0.026, 0.004, x + sx * 0.24, y + h * 0.80, zf)
                    if mat == 'dark':
                        for e in range(4): put_(rg.choice(('steel', 'grey')), 0.016, 0.016, 0.02, x - sx * 0.3 + e * sx * 0.2, y + h * 0.5, zf)
                    if h > 0.25 and rg.random() < 0.35:            # vent slots
                        for e in range(6): put_('dark', sx * 0.5, 0.010, 0.004, x, y + h * 0.35 + e * 0.022, zf)
                y += h
            if fi < 3 or clutter:
                for sg in (-1, 1):
                    if rg.random() < 0.75:                         # handrails
                        yy = sg * rg.uniform(0.55, 0.80); put_('blue', 0.60, 0.022, 0.016, 0, yy, -0.075)
                        for e in (-0.29, 0.29): put_('steel', 0.02, 0.026, 0.075, e, yy, -0.04)
            if fi < 2 and rg.random() < 0.55 and clutter: LAP.append((c, R, rg.uniform(-0.2, 0.2), rg.uniform(-0.25, 0.45)))
    # corner stand-offs with light strips
    L = y1 - y0; ym = (y0 + y1) / 2
    for sx in (-1, 1):
        for sz in (-1, 1): B.add(P['cream'], (0.20, L, 0.20), (sx * (w - 0.02), ym, sz * (w - 0.02)), Matrix.Rotation(math.pi / 4, 3, 'Y'))
        for k in range(nR): box('lt', (0.10, 0.80, 0.02), (sx * (w - 0.135), y0 + (k + 0.5) * 1.05, w - 0.135), S['strip'], rot=(0, sx * math.pi / 4, 0))
    B.build()
    sm = [screen_mat('scrA', (0.05, 0.5, 0.95)), screen_mat('scrB', (0.95, 0.45, 0.06)), screen_mat('scrC', (0.08, 0.8, 0.45))]
    for i, (c, R, x, y) in enumerate(LAP):
        inward = R @ Vector((0, 0, -1)); p = c + R @ Vector((x, y, -0.20)); r2 = empty('lap', p); r2.rotation_euler = (R @ Matrix.Rotation(rg.uniform(-.2, .2), 3, 'Z')).to_euler()
        for o in (box('ls', (0.32, 0.22, 0.012), (0, 0, 0), P['dark'], 0.004), box('lg', (0.30, 0.20, 0.002), (0, 0, -0.0075), sm[i % 3]), box('lk', (0.32, 0.012, 0.21), (0, -0.115, -0.105), P['dark'], 0.004), box('la', (0.03, 0.03, 0.18), (0, 0, 0.09), P['steel'])): o.parent = r2
    if clutter:
        cm = [gloss('cab1', (0.02, 0.02, 0.025), 0.5), gloss('cab2', (0.75, 0.75, 0.78), 0.5), gloss('cab3', (0.03, 0.18, 0.7), 0.5), gloss('cab4', (0.95, 0.30, 0.02), 0.5)]
        for i in range(16):
            fi, nrm, up = rg.choice(faces[:3]); c = nrm * (w - 0.10); a = c + up * rg.uniform(-0.75, 0.75) + Vector((0, rg.uniform(y0, y1), 0)); b = a + up * rg.uniform(-0.5, 0.5) + Vector((0, rg.uniform(0.5, 1.5), 0)); b -= up * (up.dot(b) - max(-0.8, min(0.8, up.dot(b))))
            ph = rg.uniform(0, 6); rope('cable', [tuple(a.lerp(b, u) - nrm * 0.13 * math.sin(math.pi * u) + up * 0.09 * math.sin(u * 7 + ph) * math.sin(math.pi * u)) for u in [j / 24 for j in range(25)]], rg.choice((0.005, 0.007, 0.010)), rg.choice(cm))
        bag = mat_noise('bag', (0.62, 0.62, 0.60), (0.80, 0.80, 0.78), 0.8, 30, 0.3)
        for i in range(5):
            fi, nrm, up = faces[rg.choice((0, 1, 3))]; p = nrm * (w - 0.22) + up * rg.uniform(-0.6, 0.6) + Vector((0, rg.uniform(y0 + 2.6, y1 - 0.4), 0)); o = box('ctb', (0.34, 0.30, 0.24), p, bag, 0.05, (rg.uniform(-.3, .3), rg.uniform(-.3, .3), rg.uniform(-.3, .3)), 4)
            for q in (-0.09, 0.09): t_ = box('strap', (0.03, 0.31, 0.25), (q, 0, 0), P['blue'], 0.01); t_.parent = o
    if hatch:
        yb = y1; hm = P['white']; ring = P['steel']
        lathe('bulk', [(0.52, 0.0), (0.52, 0.12), (0.60, 0.14), (0.62, 0.02), (1.75, 0.0)], hm, 64).rotation_euler = (math.pi / 2, 0, 0); bpy.context.scene.collection.objects[-1].location = (0, yb, 0)
        door = lathe('door', [(0.0005, 0.03), (0.09, 0.03), (0.10, 0.05), (0.12, 0.05), (0.13, 0.025), (0.46, 0.015), (0.50, 0.03), (0.525, 0.0)], P['grey'], 64); door.rotation_euler = (math.pi / 2, 0, 0); door.location = (0, yb - 0.02, 0)
        for a in range(4): box('spoke', (0.86, 0.03, 0.045), (0, yb - 0.06, 0), ring, 0.01, (0, a * math.pi / 4, 0))
        rope('whl', [(0.20 * math.cos(a), yb - 0.11, 0.20 * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(41)]], 0.014, P['yellow'])
    if lamps:
        for k in range(3):
            yy = lerp(y0 + 0.8, y1 - 0.8, k / 2)
            for sx in (-1, 1): S.setdefault('L', []).append(area((sx * (w - 0.2), yy, w - 0.2), (0, yy, -0.2), 16 * energy, 0.12, tint, sx=1.4))
    if accent:
        area((-0.75, y1 - 1.6, -0.5), (0.4, y1, 0.3), 20 * accent, 0.5, (0.04, 0.30, 1.0)); area((0.8, y1 - 2.6, 0.1), (-0.6, y1 - 0.6, -0.4), 9 * accent, 0.4, (1.0, 0.18, 0.50)); area((0.0, y1 - 0.9, 0.85), (0, y1, -0.3), 12 * accent, 0.4, (0.05, 0.55, 1.0)); area((-0.8, 0.9, -0.7), (1.0, 2.2, 0.4), 9 * accent, 0.4, (0.35, 0.15, 1.0))
    return S


# ---------------------------------------------------------------- crew
def flight(p, col=(0.025, 0.11, 0.46)):
    """turn shirt + trousers into a one-colour flight suit with patches"""
    for mt in p['suit'].data.materials:
        b = next((x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        for lk in list(b.inputs['Base Color'].links): mt.node_tree.links.remove(lk)
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.7; b.inputs['Sheen Weight'].default_value = 0.3
    return p


def crew(i=0, ex=ALL):
    if i == 0: p = actor(11, suit='male_casualsuit01', hair='short02', age=0.55, weight=0.45, muscle=0.6, brows='eyebrow001', hair_col=(0.22, 0.12, 0.06), tone=(0.58, 0.33, 0.21), shape={'head/head-rectangular': 0.4, 'chin/chin-width-incr': 0.25})
    elif i == 1: p = actor(12, male=False, suit='female_casualsuit01', hair='ponytail01', age=0.52, weight=0.42, height=0.5, brows='eyebrow010', hair_col=(0.14, 0.06, 0.03), tone=(0.42, 0.23, 0.13), lips=(0.42, 0.12, 0.10))
    else: p = actor(13, suit='male_casualsuit01', hair='short01', age=0.62, weight=0.55, brows='eyebrow001', hair_col=(0.03, 0.02, 0.015), tone=(0.20, 0.10, 0.055), shape={'head/head-oval': 0.5})
    if ex: add_expr(p, ex)
    flight(p)
    for mt in p['hair'].data.materials:
        b = next((x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if b: b.inputs['Roughness'].default_value = 0.72; b.inputs['Specular IOR Level'].default_value = 0.22
    return p


def float_pose(p, pos, yaw, t, pitch=0.0, roll=0.0, hands=None, feet_back=0.35, head=(0, 0), ph=0.0, spread=0.16):
    """weightless: body at pos (chest height ~1.3 above the feet origin), knees softly bent. hands: world points. pitch>0 leans forward"""
    rig = p['rig']; pose(p, pos=(0, 0, 0), yaw=yaw, head=head); rig.rotation_mode = 'XYZ'
    R = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X'); pv = Vector((0, 0, 1.25)); M = Matrix.Translation(Vector(pos)) @ R @ Matrix.Translation(-pv)
    rig.location = M.to_translation(); rig.rotation_euler = M.to_euler('XYZ'); bpy.context.view_layer.update(); k = math.sin(t * 1.1 + ph)
    for s, sg in (('L', 1), ('R', -1)):
        ik = p['ik']; ik['foot' + s].location = M @ Vector((sg * spread, feet_back + 0.04 * k * sg, 0.24 + 0.05 * sg * k)); ik['foot' + s + '_pole'].location = M @ Vector((sg * 0.25, -1.4, 0.6))
        d = M @ Vector((sg * 0.46, -0.30 + 0.03 * k, 1.12 + 0.04 * sg * k)); ik['hand' + s].location = Vector(hands[s]) if hands and s in hands else d; ik['hand' + s + '_pole'].location = M @ Vector((sg * 0.9, 0.5, 0.9))
    bpy.context.view_layer.update(); return M


def glove_arm(side='R', col=(0.80, 0.81, 0.83), sleeve=(0.78, 0.79, 0.81)):
    """one gloved forearm of a pressure suit; pose with hand_to()"""
    p = human_eu(21, True, WHITE_SKIN, None, 'eyebrow001', None, None, 0.5, 0.5, 0.6, 0.55); add_ik(p); only_arm(p, side, parts=('lowerarm', 'wrist', 'finger', 'metacarpal'), thr=0.35); b = p['body']
    g = mat_noise('glove', tuple(c * 0.86 for c in col), col, 0.75, 220, 0.25, dist=0.001); pad = gloss('pad', (0.10, 0.22, 0.42), 0.6)
    b.data.materials.clear(); b.data.materials.append(g); b.data.materials.append(pad)
    tips = {q.index for q in b.vertex_groups if q.name.endswith('-3.' + side)}
    tv = {v.index for v in b.data.vertices if sum(x.weight for x in v.groups if x.group in tips) > 0.55}
    for f in b.data.polygons: f.material_index = 1 if all(i in tv for i in f.vertices) else 0; f.use_smooth = True
    d = b.modifiers.new('fat', 'DISPLACE'); d.strength = 0.0035; d.mid_level = 0.0; s = b.modifiers.new('ss', 'SUBSURF'); s.levels = s.render_levels = 1
    sm = mat_noise('sleevem', tuple(c * 0.8 for c in sleeve), sleeve, 0.8, 26, 0.5, dist=0.004); st = metal('cuffm', (0.75, 0.78, 0.82), 0.25); red = gloss('stripe', (0.75, 0.02, 0.02), 0.6); blu = gloss('cuffb', (0.03, 0.18, 0.75), 0.35)
    root = empty('sleeve'); prof = [(0.050, 0.30), (0.060, 0.24)] + [(0.056 + 0.004 * math.cos(i * math.pi), 0.22 - i * 0.022) for i in range(9)] + [(0.050, 0.03)]
    for o in (lathe('slv', prof[::-1], sm, 40), lathe('cuf', [(0.047, -0.002), (0.053, 0.0), (0.055, 0.010), (0.055, 0.026), (0.052, 0.030), (0.047, 0.031)], blu, 48), lathe('cuf2', [(0.0555, 0.008), (0.0575, 0.010), (0.0575, 0.015), (0.0555, 0.017)], st, 48), lathe('str', [(0.0612, 0.115), (0.0620, 0.120), (0.0620, 0.136), (0.0612, 0.141)], red, 40)): o.parent = root
    p['sleeve'] = root; p['side'] = side; return p


def hand_to(p, wrist, fwd, shoulder_dir, twist=90.0, curl_=0.3, thumb=0.2, wrist_pitch=0.0, pole=(0, 0, -1), arm=0.5):
    """put the wrist at a world point with the forearm coming from shoulder_dir; returns the wrist matrix"""
    s = p['side']; rig = p['rig']; W_ = Vector(wrist); D = Vector(shoulder_dir).normalized(); yaw = math.atan2(-D.x, D.y); rig.rotation_mode = 'XYZ'; rig.rotation_euler = (0, 0, yaw); rig.location = (0, 0, 0); bpy.context.view_layer.update()
    sh = rig.matrix_world @ rig.pose.bones[f'upperarm01.{s}'].head; rig.location = W_ + D * arm - sh; bpy.context.view_layer.update()
    M = PP.fk_arm(p, s, W_, twist=twist, wrist_pitch=wrist_pitch, pole=pole, aim=fwd); curl(p, s, curl_, thumb)
    a = rig.matrix_world @ rig.pose.bones[f'wrist.{s}'].head; e = rig.matrix_world @ rig.pose.bones[f'lowerarm01.{s}'].head; q = (e - a).normalized(); p['sleeve'].location = a + q * 0.005; p['sleeve'].rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
    return M


def lighter():
    """long-nose lighter, tip at the origin, body along +Z"""
    root = empty('lighter'); st = metal('lst', (0.7, 0.72, 0.76), 0.2); bd = gloss('lbd', (0.95, 0.20, 0.01), 0.3, coat=0.6); dk = gloss('ldk', (0.02, 0.02, 0.025), 0.4)
    for o in (cyl('noz', 0.0042, 0.10, (0, 0, 0.05), st, 24), cyl('noz2', 0.0052, 0.012, (0, 0, 0.007), st, 24), lathe('hnd', [(0.0005, 0.095), (0.008, 0.095), (0.011, 0.105), (0.0125, 0.13), (0.0115, 0.17), (0.0135, 0.215), (0.012, 0.228), (0.0005, 0.23)], bd, 32), box('trg', (0.008, 0.012, 0.026), (0, -0.013, 0.137), dk, 0.003), lathe('bnd', [(0.0127, 0.12), (0.0135, 0.122), (0.0135, 0.126), (0.0127, 0.128)], dk, 32)): o.parent = root
    return root


def grip(p, L, tip, aim, shoulder_dir, twist=90.0, sgn=1, curl_=0.82, thumb=0.30, at=0.165):
    """close the glove around the lighter's handle and put the lighter's tip exactly at `tip`"""
    M = hand_to(p, tip, aim, shoulder_dir, twist=twist, curl_=curl_, thumb=thumb); R = M.to_3x3().normalized(); x, y, z = R.col
    ax = x * sgn; palm = M.translation + y * 0.088 + z * 0.026; d = Vector(tip) - (palm - ax * at)
    p['rig'].location += d; p['sleeve'].location += d; L.location = Vector(tip); L.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler(); bpy.context.view_layer.update(); return ax


# ---------------------------------------------------------------- outside: Earth + station
def stars(st=1.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new('st'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 130; l.new(tc.outputs['Generated'], v.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.075; mr.inputs[2].default_value = 0.0; l.new(v.outputs['Distance'], mr.inputs[0])
    sp = n.new('ShaderNodeSeparateColor'); l.new(v.outputs['Color'], sp.inputs[0]); pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 7; l.new(sp.outputs[0], pw.inputs[0])
    mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(mr.outputs[0], mu.inputs[0]); l.new(pw.outputs[0], mu.inputs[1]); m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(mu.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = 5 * st
    n['Background'].inputs[0].default_value = (0.8, 0.88, 1, 1); l.new(m2.outputs[0], n['Background'].inputs[1])


def earth(R=100.0, loc=(0, 0, 0), selfl=0.0):
    m = bpy.data.materials.new('earth'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    def nz(sc_, det, dist=0.0, off=(0, 0, 0), rough=0.55):
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = off; l.new(tc.outputs['Object'], mp.inputs[0]); x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = sc_ / R; x.inputs['Detail'].default_value = det; x.inputs['Distortion'].default_value = dist; x.inputs['Roughness'].default_value = rough; l.new(mp.outputs[0], x.inputs['Vector']); return x.outputs['Fac']
    def rp(v, stops):
        r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; l.new(v, r.inputs[0]); e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]: q = e.new(p); q.color = (*c, 1)
        return r.outputs[0]
    land = nz(2.6, 9, 0.3, (13, 4, 7)); col = rp(land, [(0.47, (0.004, 0.035, 0.15)), (0.515, (0.01, 0.12, 0.26)), (0.53, (0.16, 0.17, 0.06)), (0.58, (0.05, 0.13, 0.03)), (0.66, (0.32, 0.22, 0.10)), (0.75, (0.45, 0.36, 0.22))])
    cl = nz(6.5, 12, 0.35, (3, 9, 2), 0.60); cm = rp(cl, [(0.48, (0, 0, 0)), (0.66, (1, 1, 1))]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(cm, mx.inputs[0]); l.new(col, mx.inputs[6]); mx.inputs[7].default_value = (0.92, 0.94, 0.97, 1); l.new(mx.outputs[2], b.inputs['Base Color']); l.new(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = selfl; b.inputs['Roughness'].default_value = 0.62; b.inputs['Specular IOR Level'].default_value = 0.3
    E = sphere('earth', R, loc, m, 6); g = NG('atmo'); c = g.cos(); at = ghost(sphere('atm', R * 1.022, loc, g.emit((0.10, 0.38, 1.0), g.mul(g.front(), g.pow(g.op('SUBTRACT', 1, c), 2.2), g.mr(c, 0.0, 0.17), 3.2)), 6)); return E, at


def iss(s=1.0):
    """station along X truss, modules along Y; about 22 units wide"""
    root = empty('iss'); wh = mat_noise('isw', (0.60, 0.61, 0.63), (0.82, 0.83, 0.85), 0.5, 3, 0.15); gr = metal('isg', (0.55, 0.57, 0.6), 0.35); gd = metal('isf', (0.95, 0.62, 0.22), 0.35); dk = gloss('isd', (0.03, 0.03, 0.035), 0.5); win = glow('isl', (1.0, 0.75, 0.4), 6)
    pv = bpy.data.materials.new('pv'); pv.use_nodes = True; n = pv.node_tree.nodes; l = pv.node_tree.links; b = n['Principled BSDF']; tc = n.new('ShaderNodeTexCoord'); br = n.new('ShaderNodeTexBrick'); l.new(tc.outputs['Object'], br.inputs[0]); br.offset = 0; br.inputs['Scale'].default_value = 5.0; br.inputs['Mortar Size'].default_value = 0.02
    br.inputs['Color1'].default_value = (0.02, 0.07, 0.42, 1); br.inputs['Color2'].default_value = (0.05, 0.10, 0.50, 1); br.inputs['Mortar'].default_value = (0.75, 0.42, 0.12, 1); l.new(br.outputs[0], b.inputs['Base Color']); b.inputs['Metallic'].default_value = 0.1; b.inputs['Roughness'].default_value = 0.3
    ob = []
    def tr(bm):
        for i in range(36):
            x0, x1 = -9 + i * 0.5, -8.5 + i * 0.5; q = [(-.22, -.22), (.22, -.22), (.22, .22), (-.22, .22)]
            for k in range(4):
                a, c = q[k], q[(k + 1) % 4]; strut(bm, (x0, a[0], a[1]), (x1, a[0], a[1]), 0.025); strut(bm, (x0, a[0], a[1]), (x0, c[0], c[1]), 0.018); strut(bm, (x0, a[0], a[1]), (x1, c[0], c[1]), 0.014)
    ob.append(bm_obj('truss', tr, gr))
    for x in (-3.4, -1.9, 0, 1.9, 3.4): ob.append(box('tb', (0.9, 0.34, 0.34), (x, 0, 0), wh, 0.04))
    for sx in (-1, 1):
        for x in (8.6, 6.4):
            for sy in (-1, 1):
                for k in (-0.31, 0.31): ob.append(box('sa', (0.55, 5.0, 0.02), (sx * x + k, sy * 3.0, 0), pv))
                ob.append(box('mast', (0.05, 5.4, 0.05), (sx * x, sy * 2.8, 0.0), gd))
        for k in range(3): ob.append(box('rad', (0.62, 2.2, 0.03), (sx * 2.4 + (k - 1) * 0.68, 1.6, 0.25), wh))
    def mod(r, L, c, ax='Y', m=wh):
        o = lathe('mod', [(0.001, -L / 2), (r * 0.6, -L / 2), (r * 0.72, -L / 2 + 0.06), (r, -L / 2 + 0.22), (r, L / 2 - 0.22), (r * 0.72, L / 2 - 0.06), (r * 0.6, L / 2), (0.001, L / 2)], m, 40); o.rotation_euler = (math.pi / 2, 0, 0) if ax == 'Y' else (0, math.pi / 2, 0); o.location = c; ob.append(o)
        for u in (-0.3, 0, 0.3):
            q = lathe('rib', [(r * 1.0, -0.02), (r * 1.03, -0.02), (r * 1.03, 0.02), (r, 0.02)], gr, 40); q.rotation_euler = o.rotation_euler; q.location = Vector(c) + Vector((0, u * L, 0) if ax == 'Y' else (u * L, 0, 0)); ob.append(q)
    for r, L, c, ax in ((.42, 2.0, (0, -1.1, -0.75), 'Y'), (.42, 1.6, (0, -3.0, -0.75), 'Y'), (.44, 2.3, (1.6, -3.1, -0.75), 'X'), (.42, 1.9, (-1.5, -3.1, -0.75), 'X'), (.40, 2.2, (0, 1.2, -0.75), 'Y'), (.38, 2.6, (0, 3.7, -0.75), 'Y'), (.30, 1.2, (0, 2.5, -1.5), 'Y')): mod(r, L, c, ax)
    ob.append(cyl('cap', 0.24, 0.5, (0, -4.0, -0.75), gd, 32, rot=(math.pi / 2, 0, 0)))
    cu = lathe('cup', [(0.001, -0.30), (0.17, -0.30), (0.27, -0.12), (0.29, 0.0)], win, 6); cu.location = (0, -1.4, -1.22); ob.append(cu)
    for i in range(9): ob.append(cyl('wn', 0.045, 0.03, (0.40 * (1 if i % 2 else -1), -3.5 + i * 0.8, -0.72), win, 16, rot=(0, math.pi / 2, 0)))
    for sx in (-1, 1): ob.append(box('sa2', (2.6, 0.55, 0.02), (sx * 1.8, 3.9, -0.75), pv))
    for o in ob: o.parent = root
    root.scale = (s,) * 3; root['win'] = 1; return root


def cine_world(c=(0.004, 0.007, 0.016)): return void(c, tuple(x * 0.4 for x in c), 1.0)
