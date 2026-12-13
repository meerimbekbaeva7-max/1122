"""Step 5a. scenes.json + words.json -> timeline.json for Remotion (photos, word-timed titles, subtitles, end card).
usage: python3 build_timeline.py <project_dir>"""
import sys, re, json, pathlib, subprocess
P = pathlib.Path(sys.argv[1]).resolve(); PUB = P.parents[1]; rel = lambda f: str((P / f).relative_to(PUB))
S = json.load(open(P / 'scenes.json', encoding='utf-8')); W = json.load(open(P / 'words.json', encoding='utf-8'))['words']
repl = {k.lower(): v for k, v in S.get('replace', {}).items()}           # latin spellings for the voice -> how they look on screen
norm = lambda w: re.sub(r'[^\wөүңёәіғқұһ]', '', w.lower())
show = lambda w: (lambda core: re.sub(re.escape(core), repl.get(core.lower(), core), w) if core else w)(re.sub(r'^\W+|\W+$', '', w))
NW = [norm(w['text']) for w in W]
def find(phrase, after=0):
    if isinstance(phrase, int): return phrase
    q = [norm(t) for t in re.split(r'\s+', re.sub(r'\[[^\]]*\]', ' ', phrase)) if norm(t)]
    for i in range(after, len(NW) - len(q) + 1):
        if NW[i:i + len(q)] == q: return i
    sys.exit(f'Фраза не найдена в озвучке: «{phrase}»')
audio = S.get('audio', 'mix.wav')
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(P / audio)]).decode()) if (P / audio).exists() else W[-1]['end'] + 1
lead = float(S.get('voice_delay', 0.3))                                   # mix_audio.sh starts the voice 0.3 s in
for w in W: w['start'] += lead; w['end'] += lead
end = S.get('end'); end_t = (W[find(end['from'])]['start'] - 0.2) if end and end.get('from') is not None else dur
idx = []; a = 0
for sc in S['scenes']: a = find(sc['from'], a) if sc.get('from') is not None else a; idx.append(a)
scenes, titles = [], []
for k, sc in enumerate(S['scenes']):
    st = 0 if k == 0 else W[idx[k]]['start'] - 0.15
    en = (W[idx[k + 1]]['start'] - 0.15) if k + 1 < len(S['scenes']) else end_t
    scenes.append({'src': rel(sc['img']), 'start': round(st, 3), 'end': round(en, 3), 'motion': sc.get('motion', 'in' if k % 2 == 0 else 'out'), 'focusY': sc.get('focusY', .5)})
    t = sc.get('title')
    if t:
        say, shown = (t, None) if isinstance(t, str) else (t['say'], t.get('show'))
        i0 = find(say, idx[k]); n = len([x for x in re.split(r'\s+', say) if norm(x)]); span = W[i0:i0 + n]
        sw = shown.split() if shown else [show(w['text']) for w in span]
        tw = [{'text': x, 'start': span[min(len(span) - 1, j * len(span) // len(sw))]['start'], 'end': span[-1]['end']} for j, x in enumerate(sw)]
        titles.append({'words': tw, 'end': round(min(en, span[-1]['end'] + 1.4), 3), 'pos': (t.get('pos') if isinstance(t, dict) else None) or 'top'})
subs, cur = [], []
for i, w in enumerate(W):
    if w['start'] >= end_t: break
    cur.append({'text': show(w['text']), 'start': w['start'], 'end': w['end']})
    if len(cur) >= int(S.get('sub_words', 4)) or re.search(r'[.!?…,:]$', w['text']) or i == len(W) - 1:
        subs.append({'words': cur, 'start': cur[0]['start'], 'end': cur[-1]['end'] + .15}); cur = []
if cur: subs.append({'words': cur, 'start': cur[0]['start'], 'end': cur[-1]['end'] + .15})
for a, b in zip(subs, subs[1:]): a['end'] = min(a['end'], b['start'])
tl = {'duration': round(dur, 3), 'audio': rel(audio) if (P / audio).exists() else None, 'brandColor': S.get('brand', '#f2a20c'),
      'scenes': scenes, 'titles': titles, 'subtitles': subs if S.get('subtitles', True) else [], 'safeZone': False}
if end:
    tl['end'] = {k: (rel(v) if k in ('bg', 'product', 'logo') else v) for k, v in end.items() if k != 'from'}; tl['end']['start'] = round(end_t, 3)
json.dump(tl, open(P / 'timeline.json', 'w'), ensure_ascii=False, indent=1)
print(f'timeline.json: {len(scenes)} сцен, {len(titles)} заголовков, {len(subs)} субтитров, {dur:.1f} с')
