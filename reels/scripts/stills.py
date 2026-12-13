"""Step 5b. Before the full render: a still of every scene (and the end card) with the red Instagram safe-zone frame,
plus one contact sheet out/<project>_stills.jpg to look at.  usage: python3 stills.py <project_dir>"""
import sys, json, pathlib, subprocess
from PIL import Image
P = pathlib.Path(sys.argv[1]).resolve(); R = pathlib.Path(__file__).resolve().parent.parent; name = P.name
tl = json.load(open(P / 'timeline.json')); tl['safeZone'] = True
props = R / 'out' / f'{name}_props_safe.json'; props.parent.mkdir(exist_ok=True); json.dump(tl, open(props, 'w'), ensure_ascii=False)
times = []
for s in tl['scenes']:
    t = s['start'] + (s['end'] - s['start']) * .7
    times.append(t)
if tl.get('end'): times.append(min(tl['duration'] - .1, tl['end']['start'] + 1.5))
outs = []
for i, t in enumerate(times):
    f = R / 'out' / f'{name}_still_{i:02d}.png'
    subprocess.run(['npx', 'remotion', 'still', 'src/index.ts', 'Reel', str(f), f'--frame={int(t*30)}', f'--props={props}', '--log=error'], cwd=R, check=True)
    outs.append(f); print('still', i, f'{t:.1f}s', flush=True)
ims = [Image.open(f).convert('RGB').resize((270, 480)) for f in outs]; cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 280, rows * 490), 'white')
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 280, (i // cols) * 490))
sheet.save(R / 'out' / f'{name}_stills.jpg', quality=90); print('контрольный лист:', R / 'out' / f'{name}_stills.jpg')
