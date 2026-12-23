"""Blender: dusk Paris + tower + SOLD tag, background plate for the thumbnail"""
import sys, os; sys.path.insert(0, 'D:/videos/lustig/tools')
import lib, kit; from kit import *
lib.new_scene(); look(96, gl=0.35); T, im = paris(); dusk(1.15)
tg = tag('SOLD', w=84, h=66, dy=1.6, tsize=29, color=(0.42, 0.002, 0.002), tcol=(1, 1, 1)); tg.location = (12, -46, 200); tg.rotation_euler = (0, 0.16, 0)
for o in tg.children:
    if o.name.startswith('string'): o.data.bevel_depth = 0.8
area((-60, -260, 60), (0, -40, 90), 5e5, 60, (1, 0.80, 0.58)); area((160, 120, 200), (0, 0, 150), 1.2e6, 60, (1, 0.5, 0.25))
c = camera(30); place(c, Vector((0, -400, 6)), (0, 0, 120)); c.data.shift_x = -0.135; c.data.shift_y = 0.055
bpy.context.scene.render.resolution_percentage = 100; bpy.context.scene.render.filepath = 'D:/videos/lustig/ref/thumb_bg.png'; bpy.ops.render.render(write_still=True)
