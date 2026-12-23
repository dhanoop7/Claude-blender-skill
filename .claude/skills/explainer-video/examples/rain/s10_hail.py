"""Freeze it: a falling raindrop freezes into a hailstone; then hail pelts the street, bouncing off the asphalt."""
import bpy, math, random
from mathutils import Vector
from lib import *
from rain import *
from props import ice_mat, hailstone
from stage import street_stage, key_area
START, END = 52.5, 58.0
TRACK = {}
HERO_T = 57.3


def build():
    S = street_stage(seed=17, x0=-25, length=60, flashes=(53.0, 56.1), world_s=0.8, rain_n=1500)
    im = ice_mat()
    d, ds = drop_mesh('hero', 0.03, water_mat('h10'))
    hero = hailstone('herohail', 0.05, im, 3)
    rg = random.Random(4)
    stones = []
    for i in range(130):
        r = rg.uniform(0.022, 0.05)
        o = hailstone(f'hs{i}', r, im, i)
        stones.append((o, r, rg.uniform(-1.2, 3.2), rg.uniform(-1.2, 3.5), rg.random(), rg.uniform(0.8, 1.2), rg.uniform(0, 6.28)))
    key = key_area((1.2, -1.0, 2.5), (0, 0, 1.5), energy=0, size=1.0, color=(0.85, 0.93, 1.0))
    cam = camera(50, 4)

    def update(t):
        T = t + START
        if T < 54.3:
            u = rng(T, START, 54.3)
            dp = Vector((0, 0, 3.0 - 0.25 * (T - START)))
            fz = smooth(rng(T, 52.9, 53.7))
            ds(0.1, 0.6 * (1 - fz), T, 0.03 * (1 - fz) + 0.001)
            d.hide_render = fz >= 0.99
            hero.location = dp; hero.scale = Vector((1, 1, 1)) * 0.05 * max(0.001, smooth(rng(T, 53.1, 53.8)))
            hero.rotation_euler = (T * 0.8, T * 0.5, 0)
            d.location = dp
            a = math.radians(lerp(-100, -60, u))
            cp = dp + Vector((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.06))
            place(cam, cp, dp, focus=(dp - cp).length); cam.data.lens = 60
            key.data.energy = 60; key.location = dp + Vector((0.5, -0.4, 0.6))
            key.rotation_euler = (dp - key.location).to_track_quat('-Z', 'Y').to_euler()
            for o, *_ in stones: o.hide_render = True
            TRACK['drop'] = dp.copy()
            S['upd'](T, cp, 1.0)
            return
        d.hide_render = True; key.data.energy = 0
        for o, r, x, y, ph, sp, rot in stones:
            o.hide_render = False
            cyc = 1.1 * sp
            k = ((T * 0.9 + ph * cyc) % cyc) / cyc
            fall = 0.62
            if k < fall:
                z = r + (1 - k / fall) * 7.0
                xx, yy = x, y
            else:
                b = (k - fall) / (1 - fall)
                z = r + 0.35 * sp * 4 * b * (1 - b) * math.exp(-b)
                xx, yy = x + 0.25 * b * math.cos(rot), y + 0.25 * b * math.sin(rot)
            o.location = (xx, yy, z); o.rotation_euler = (T * 3 + rot, T * 2, 0)
        # hero stone: falls into a close-up and bounces at HERO_T
        hp = Vector((0.4, -0.2, 0))
        if T < HERO_T:
            z = 0.05 + (HERO_T - T) * 14.0
        else:
            b = T - HERO_T
            z = 0.05 + max(0.0, 2.2 * b - 4.9 * b * b * 1.2)
        hero.location = hp + Vector((0.12 * max(0, T - HERO_T), 0, z)); hero.scale = (0.05, 0.05, 0.05)
        hero.rotation_euler = (T * 2, T * 1.3, 0)
        u = smooth(rng(T, 54.3, END))
        cp = Vector((lerp(-0.85, -0.6, u), lerp(-1.35, -1.0, u), lerp(0.16, 0.22, u)))
        lk = hp + Vector((0.25, 0.5, 0.2))
        cam.data.lens = 28
        place(cam, cp, lk, focus=(hp - cp).length)
        TRACK['drop'] = hero.location.copy()
        S['upd'](T, cp + Vector((1, 3, 0)), 9.0)
    return update
