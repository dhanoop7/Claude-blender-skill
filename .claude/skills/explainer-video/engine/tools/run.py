"""Render a shot. Normally started by ev.py.
  blender -b --python tools/run.py -- <shot> stills <t1,t2,..> <outdir> [scale%]
  blender -b --python tools/run.py -- <shot> frames <outdir>
  blender -b --python tools/run.py -- - list
Times are GLOBAL seconds. Shots are every @shot in tools/shots*.py. Existing frames are skipped, so a stopped render resumes."""
import bpy, glob, importlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib, quality
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')   # people add-on; a fresh Blender has it switched off
import kit
for f in sorted(glob.glob(os.path.join(HERE, 'shots*.py'))): importlib.import_module(os.path.basename(f)[:-3])
if args[1] == 'list':
    print('SHOTS ' + json.dumps([[k, s.START, s.END] for k, s in sorted(kit.REG.items(), key=lambda kv: kv[1].START)]), flush=True); sys.exit(0)
shot = kit.REG[args[0]]; mode = args[1]
lib.new_scene(); update = shot.build(); sc = bpy.context.scene; quality.apply(sc)
sc.render.resolution_percentage = int(args[4]) if mode == 'stills' and len(args) > 4 else quality.Q['scale']


def render(t, path):
    t0 = time.time(); update(t - shot.START); bpy.context.view_layer.update()
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    if not os.path.exists(path): raise RuntimeError('Blender wrote no picture: no usable graphics context?')
    print(f'RENDERED {path} t={t:.2f} {time.time() - t0:.1f}s', flush=True)


if mode == 'stills':
    out = os.path.abspath(args[3]); os.makedirs(out, exist_ok=True)
    for t in map(float, args[2].split(',')): render(t, os.path.join(out, f't_{t:06.2f}.png'))
else:
    out = os.path.abspath(args[2]); os.makedirs(out, exist_ok=True); st = quality.Q['step']
    f0, f1 = round(shot.START * lib.FPS), round(shot.END * lib.FPS)
    for f in range(f0, f1):
        if f % st and f != f0: continue          # first frame of a shot always, so a cut never shows the old shot
        p = os.path.join(out, f'{f:05d}.png')
        if not os.path.exists(p): render(f / lib.FPS, p)
