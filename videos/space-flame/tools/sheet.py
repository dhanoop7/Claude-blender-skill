"""Contact sheet of stills, sorted by time:  python sheet.py <stills_dir> <out.png> [cols]"""
import glob, os, subprocess, sys
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 7
files = sorted(glob.glob(os.path.join(d, 't_*.png')), key=lambda f: float(os.path.basename(f)[2:-4]))
rows = (len(files) + cols - 1) // cols
args = ['ffmpeg', '-v', 'error', '-y']
for f in files: args += ['-i', f]
n = len(files)
filt = ''.join(f'[{i}:v]scale=270:480[v{i}];' for i, f in enumerate(files))
pad = cols * rows - n
for i in range(pad): filt += f'color=black:s=270x480:d=1[p{i}];'
inputs = ''.join(f'[v{i}]' for i in range(n)) + ''.join(f'[p{i}]' for i in range(pad))
layout = '|'.join(f'{(k % cols) * 274}_{(k // cols) * 484}' for k in range(cols * rows))
filt += f'{inputs}xstack=inputs={cols * rows}:layout={layout}:fill=black'
subprocess.run(args + ['-filter_complex', filt, '-frames:v', '1', '-pix_fmt', 'rgb24', out], check=True)
print(out)
