"""Shared stages: the daytime-monsoon street and a dark-teal macro studio with rain bokeh."""
import bpy, math, random
from mathutils import Vector
from lib import *
from rain import *


def street_stage(seed=2, length=80, x0=-20, flashes=(), sun_e=1.6, world_s=1.0, rain_n=3500, rain_half=(6, 6, 5), floors=(3, 5), both=True,
                 rain_alpha=0.28, deck=1.0):
    rain_render(samples=40)
    W = monsoon_world(strength=world_s, deck=deck)
    soft_sun(sun_e, 52, -35)
    fl = flash_light(0.0)
    street(length=length, x0=x0, seed=seed, floors=floors, both=both)
    rn, set_r, rm = rain_field(rain_n, rain_half, alpha=rain_alpha)

    def upd(t, center, speed=9.0):
        set_time(t); sky_drift(W, t)
        set_r(t, center, speed)
        v = lightning(t, flashes)
        fl.data.energy = 9.0 * v
        W['bg'].inputs[1].default_value = world_s * (1 + 1.3 * v)
        return v
    return {'upd': upd, 'W': W, 'rain': rn}


def studio(top=(0.01, 0.05, 0.07), bottom=(0.0, 0.012, 0.02), bokeh=60, seed=3, dist=6.0, spread=(5, 3), warm=0.25, strength=1.0, center=(0, 0, 0), size=1.0, depth=4.0):
    """dark teal gradient world, glowing out-of-focus rain/bokeh balls far behind the subject (+Y)"""
    rain_render(samples=48, glare_th=0.8, glare_str=0.45)
    sc = bpy.context.scene
    w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sep.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.4; mr.inputs['From Max'].default_value = 0.6
    l.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(mr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*bottom, 1); mx.inputs[7].default_value = (*top, 1)
    bg = n['Background']; l.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    rg = random.Random(seed)
    C = Vector(center)
    for i in range(bokeh):
        warmc = rg.random() < warm
        col = (1.0, 0.7, 0.4) if warmc else (0.55, 0.85, 1.0)
        m = bpy.data.materials.get('bk_w' if warmc else 'bk_c') or flat('bk_w' if warmc else 'bk_c', col, emit=rg.uniform(2.0, 3.0))
        o = mesh_obj('bokeh', lambda b: __import__('bmesh').ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=1.0), m)
        o.location = C + Vector((rg.uniform(-spread[0], spread[0]), dist + rg.uniform(0, depth), rg.uniform(-spread[1], spread[1])))
        s = rg.uniform(0.03, 0.09) * size; o.scale = (s, s, s); o.visible_shadow = False
    return {'bg': bg}


def key_area(loc, target, energy=300, size=2.0, color=(1, 1, 1)):
    o = bpy.data.objects.new('area', bpy.data.lights.new('area', 'AREA')); link(o)
    o.data.energy = energy; o.data.size = size; o.data.color = color
    o.location = Vector(loc); o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
