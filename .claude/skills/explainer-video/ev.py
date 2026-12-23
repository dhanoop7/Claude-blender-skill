#!/usr/bin/env python3
"""One command for the whole video. Works on Windows, Mac and Linux.

  ev.py doctor                                   what is installed, what is missing
  ev.py new <project>                            start a video project
  ev.py words <project> <voiceover>              copy the voice in, write word timings
  ev.py bench [--qualities cloud,high]           seconds per frame on THIS machine + time for a full video
  ev.py stills <project> "s01:0.5,1.2 s02:3"     pictures + contact sheet (check.png)
  ev.py render <project> [--only s01,s02]        every frame (resumes)
  ev.py post <project>                           captions, grade, transitions -> silent.mp4
  ev.py mix <project>                            sound effects + voice -> audio/mix.wav
  ev.py finish <project> [--music song.mp3]      post + mix + final mp4s
  --quality high|cloud|draft (default: high with a graphics card, otherwise cloud)   --engine EEVEE|CYCLES
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time

SKILL = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get('EV_HOME') or os.path.join(os.path.expanduser('~'), '.cache', 'explainer-video')
LINUX = sys.platform.startswith('linux')


def first(*c):
    return next((p for p in c if p and os.path.exists(p)), None)


def blender_cmd():
    """command prefix that runs a script inside Blender"""
    b = first(os.environ.get('EV_BLENDER'), os.path.join(HOME, 'blender-app', 'blender'), shutil.which('blender'))
    if b: cmd = [b, '-b', '--python-exit-code', '1', '--python']
    else:
        py = first(os.environ.get('EV_BPY'), os.path.join(HOME, 'bpy-env', 'bin', 'python'))
        if not py: sys.exit('Blender is missing. Linux: bash setup.sh. Windows/Mac: install Blender 4.5 and set EV_BLENDER to its program file.')
        cmd = [py]
    if LINUX and not os.environ.get('DISPLAY') and shutil.which('xvfb-run'): cmd = ['xvfb-run', '-a', '-s', '-screen 0 1280x1024x24'] + cmd
    return cmd


def py_tools():
    """python that has numpy, scipy and sherpa-onnx"""
    p = first(os.environ.get('EV_PY'), os.path.join(HOME, 'venv', 'bin', 'python'), os.path.join(HOME, 'venv', 'Scripts', 'python.exe'))
    return p or sys.executable


def has_gpu():
    n = shutil.which('nvidia-smi')
    if n: return subprocess.run([n], capture_output=True).returncode == 0
    return not LINUX


def env(a):
    e = dict(os.environ, EV_SKILL=SKILL, EV_HOME=HOME, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    e['EV_QUALITY'] = a.quality or ('high' if has_gpu() else 'cloud')
    if a.engine: e['EV_ENGINE'] = a.engine
    u = os.path.join(HOME, 'blender-user')
    if os.path.isdir(u): e['BLENDER_USER_RESOURCES'] = u
    return e


def blender(a, proj, args, log):
    os.makedirs(os.path.join(proj, 'logs'), exist_ok=True); lp = os.path.join(proj, 'logs', log + '.log')
    with open(lp, 'w', encoding='utf8', errors='replace') as f:
        rc = subprocess.run(blender_cmd() + [os.path.join(proj, 'tools', 'run.py'), '--'] + args, cwd=proj, env=env(a), stdout=f, stderr=subprocess.STDOUT).returncode
    tx = open(lp, encoding='utf8', errors='replace').read()
    for m in re.findall(r'^(?:\w*(?:Error|Exception)\b.*|ASSET FAIL.*|  File ".*tools[/\\]shots.*)$', tx, re.M)[:6]: print('   ', m[:300])
    return rc or int('Traceback' in tx), tx


def shots(a, proj):
    rc, tx = blender(a, proj, ['-', 'list'], 'list'); m = re.search(r'^SHOTS (.*)$', tx, re.M)
    if not m: sys.exit(f'could not read the shots (exit {rc}): see {proj}/logs/list.log\n' + tx[-1200:])
    return json.loads(m.group(1))


def tool(a, proj, *args):
    r = subprocess.run([py_tools(), os.path.join(proj, 'tools', args[0]), *args[1:]], cwd=proj, env=env(a))
    if r.returncode: sys.exit(f'{args[0]} failed')


def ff(*args): subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)


def edit_end(proj):
    ns = {}; exec(open(os.path.join(proj, 'tools', 'edit.py'), encoding='utf8').read(), ns); return ns['END_T']


# ---------------------------------------------------------------- commands
def doctor(a):
    ok = True
    def line(n, v, need=True):
        nonlocal ok; ok &= bool(v) or not need; print(f'{"ok  " if v else "MISSING" if need else "none"} {n}: {v or ""}')
    line('ffmpeg', shutil.which('ffmpeg')); r = subprocess.run([py_tools(), '-c', 'import numpy, scipy; print(numpy.__version__)'], capture_output=True, text=True); line('numpy + scipy', r.stdout.strip())
    try: c = blender_cmd()
    except SystemExit: c = None
    line('blender', c and ' '.join(c)); line('people assets', first(os.path.join(SKILL, 'assets', 'makehuman', 'clothes')))
    line('word timing model', (glob.glob(os.path.join(HOME, 'models', 'sherpa-onnx-nemo-parakeet*')) or [None])[0], need=False); line('graphics card', has_gpu(), need=False)
    print('READY' if ok else 'NOT READY: run  bash setup.sh'); return 0 if ok else 1


def new(a):
    p = os.path.abspath(a.project)
    if os.path.exists(os.path.join(p, 'tools')): sys.exit(p + ' already has a project')
    shutil.copytree(os.path.join(SKILL, 'engine', 'tools'), os.path.join(p, 'tools'), ignore=shutil.ignore_patterns('__pycache__'))
    for d in ('audio', 'ref', 'fonts'): os.makedirs(os.path.join(p, d), exist_ok=True)
    print('project ready:', p)


def words(a):
    p = os.path.abspath(a.project); os.makedirs(p + '/audio', exist_ok=True); ff('-i', a.voice, '-ac', '1', '-ar', '44100', p + '/audio/vo.wav')
    s = [x for x in (p + '/script.json', p + '/script.txt') if os.path.exists(x)][:1]; tool(a, p, 'words.py', p + '/audio/vo.wav', *s)


def stills(a):
    p = os.path.abspath(a.project); out = os.path.join(p, 'chk'); shutil.rmtree(out, ignore_errors=True); bad = 0
    for spec in a.spec.split():
        s, ts = spec.split(':'); t0 = time.time(); rc, tx = blender(a, p, [s, 'stills', ts, out, str(a.scale)], 'st_' + s); bad |= rc; print(f'{s}: exit {rc}, {tx.count("RENDERED")} pictures, {time.time() - t0:.0f}s', flush=True)
    if a.captions: tool(a, p, 'post.py', 'stills', out, out + '_post'); out += '_post'
    if glob.glob(out + '/t_*.png'): tool(a, p, 'sheet.py', out, os.path.join(p, 'check.png'), '6')
    return bad


def render(a):
    p = os.path.abspath(a.project); todo = [s for s in shots(a, p) if not a.only or s[0] in a.only.split(',')]; bad = []; t0 = time.time()
    for i, (s, _, _) in enumerate(todo):
        rc, tx = blender(a, p, [s, 'frames', 'frames'], s); n = tx.count('RENDERED'); bad += [s] if rc else []
        print(f'{i + 1}/{len(todo)} {s}: exit {rc}, {n} new frames, {(time.time() - t0) / 60:.1f} min so far', flush=True)
    print('RENDER DONE' if not bad else 'FAILED SHOTS: ' + ' '.join(bad)); return len(bad)


def post(a):
    p = os.path.abspath(a.project); tool(a, p, 'post.py', 'video', 'frames', 'silent.mp4'); print('silent.mp4 ready')


def mix(a):
    p = os.path.abspath(a.project); tool(a, p, 'sfx.py'); end = edit_end(p); A = p + '/audio/'
    vo = ['-i', A + 'vo.wav'] if os.path.exists(A + 'vo.wav') else ['-f', 'lavfi', '-t', str(end), '-i', 'anullsrc=r=44100:cl=mono']
    ff(*vo, '-i', A + 'sfx.wav', '-filter_complex', f'[0:a]aformat=channel_layouts=stereo,apad=whole_dur={end},asplit[v][k];[1:a]volume=0.95[s];[s][k]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=300[sd];[v][sd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=0.5dB,alimiter=limit=0.86:level=disabled,aresample=44100[a]',
       '-map', '[a]', '-t', str(end), A + 'mix.wav'); print('audio/mix.wav ready')


def finish(a):
    p = os.path.abspath(a.project); post(a); mix(a); end = edit_end(p); names = ['video']
    ff('-i', p + '/silent.mp4', '-i', p + '/audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', p + '/video.mp4')
    if a.music:
        vo = p + '/audio/vo.wav'; key = vo if os.path.exists(vo) else p + '/audio/mix.wav'; names.append('video_music')
        ff('-i', p + '/video.mp4', '-i', a.music, '-i', key, '-filter_complex', f'[1:a]atrim=0:{end},asetpts=PTS-STARTPTS,volume={a.music_volume},afade=t=in:d=0.8,afade=t=out:st={max(0, end - 2.5)}:d=2.5,aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo,apad=whole_dur={end}[v];[m][v]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400[md];[0:a][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=disabled[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', p + '/video_music.mp4')
    for n in names:                                  # share copy: capped so an 80 s video stays under 30 MB
        ff('-i', f'{p}/{n}.mp4', '-c:v', 'libx264', '-crf', '23', '-maxrate', f'{int(26 * 8000 / end)}k', '-bufsize', f'{int(52 * 8000 / end)}k', '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', f'{p}/{n}_share.mp4')
    for f in sorted(glob.glob(p + '/video*.mp4')): print(f'{os.path.basename(f)}  {os.path.getsize(f) / 1e6:.1f} MB')


def bench(a):
    d = os.path.join(tempfile.mkdtemp(prefix='ev_bench_'), 'p'); a.project = d; new(a); rows = []
    for q in a.qualities.split(','):
        for en in a.engines.split(','):
            a.quality, a.engine = q, en; ts = []; bad = ''
            for s, t in (('s01', '1.0,1.1,1.2'), ('s02', '3.0,3.1,3.2'), ('s03', '5.0,5.1,5.2')):
                sc = {'high': 100, 'cloud': 60, 'draft': 30}[q]; rc, tx = blender(a, d, [s, 'stills', t, f'{d}/b_{q}_{en}', str(sc)], f'{q}_{en}_{s}')
                v = [float(x) for x in re.findall(r'RENDERED .* ([\d.]+)s$', tx, re.M)]
                if rc or len(v) < 3: bad = s; break
                ts.append(sum(v[1:]) / 2)            # the first frame also compiles materials
            if bad: rows.append((q, en, f'failed on {bad}')); continue
            avg = sum(ts) / 3; frames = {'high': 24, 'cloud': 12, 'draft': 6}[q] * 80
            rows.append((q, en, f'{ts[0]:.1f} / {ts[1]:.1f} / {ts[2]:.1f} s per frame (simple / face / room); 80 s video = about {avg * frames / 3600:.1f} h of rendering')); print(*rows[-1], flush=True)
        if os.path.isdir(f'{d}/b_{q}_{a.engines.split(",")[0]}'): tool(a, d, 'sheet.py', f'{d}/b_{q}_{a.engines.split(",")[0]}', f'{d}/{q}.png', '9'); print('pictures:', f'{d}/{q}.png')
    print('\nRESULT  cores', os.cpu_count(), ' graphics card', has_gpu()); [print(' ', *r) for r in rows]


P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); C = P.add_subparsers(dest='cmd', required=True)
for name, args in (('doctor', ()), ('new', ('project',)), ('words', ('project', 'voice')), ('stills', ('project', 'spec')), ('render', ('project',)), ('post', ('project',)), ('mix', ('project',)), ('finish', ('project',)), ('bench', ())):
    q = C.add_parser(name); [q.add_argument(x) for x in args]; q.add_argument('--quality', choices=('high', 'cloud', 'draft')); q.add_argument('--engine', choices=('EEVEE', 'CYCLES'))
    if name == 'stills': q.add_argument('--scale', type=int, default=45); q.add_argument('--captions', action='store_true')
    if name == 'render': q.add_argument('--only')
    if name == 'finish': q.add_argument('--music'); q.add_argument('--music-volume', type=float, default=0.16)
    if name == 'bench': q.add_argument('--qualities', default='cloud'); q.add_argument('--engines', default='EEVEE')
if __name__ == '__main__':
    a = P.parse_args(); sys.exit(globals()[a.cmd](a) or 0)
