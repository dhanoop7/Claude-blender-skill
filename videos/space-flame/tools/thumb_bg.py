"""Thumbnail plates.  blender -b --python tools/thumb_bg.py -- <earth|space> <out.png> <scale%> <samples>"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--') + 1:]
import lib, quality
from fx import *
from shots import space_set, room
lib.new_scene()
if a[0] == 'earth':
    root, w = room()[:2]; f = Flame(light=1.0); sv(w, 'g', 0.9); f.at(0.3, 0, 0, 1.75, 1.0); area((-0.25, -0.35, 0.10), (0, 0, -0.05), 1.6, 0.2, (1.0, 0.62, 0.30)); area((0.0, 0.5, 0.10), (0, 2, 0.0), 3.5, 0.6, (1.0, 0.16, 0.02))
else:
    space_set(0.22, amb=(0.004, 0.010, 0.05)); root, w = candle(floaty=True); f = Flame(light=1.0); sv(w, 'g', 0.45); sv(w, 'b', 1); f.at(0.4, 1, 1, 1.42, 1.15); area((0.3, 0.35, 0.2), (0, 0, -0.03), 3.0, 0.2, (0.15, 0.4, 1)); area((-0.25, -0.35, 0.10), (0, 0, -0.05), 1.2, 0.2, (0.7, 0.8, 1.0))
c = camera(50, 5.6); place(c, (0, -0.335, 0.012), (0, 0, 0.0)); sc = bpy.context.scene; quality.apply(sc); sc.cycles.samples = int(a[3]); sc.render.resolution_percentage = int(a[2]); sc.render.filepath = os.path.abspath(a[1]); bpy.ops.render.render(write_still=True)
