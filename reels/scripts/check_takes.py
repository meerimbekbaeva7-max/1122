"""Step 3b. Transcribe every take back to text, compare with the script, pick the best take,
and write <project>/words.json — every script word with its start/end time (from the chosen take).
usage: python3 check_takes.py <project_dir>
Speech-to-text: ElevenLabs Scribe (understands Kyrgyz). Report: <project>/voice/report.txt"""
import sys, os, re, json, pathlib, difflib, requests
P = pathlib.Path(sys.argv[1]); cfg = json.load(open(pathlib.Path(__file__).resolve().parent.parent / 'config.json'))
key = os.environ.get('ELEVENLABS_API_KEY', 'set-by-proxy')
script = (P / 'script.txt').read_text(encoding='utf-8')
clean = re.sub(r'\[[^\]]*\]', ' ', script)                       # drop intonation tags like [warm]
tokens = [t for t in re.split(r'\s+', clean) if re.search(r'\w', t)]
norm = lambda w: re.sub(r'[^\wөүңёәіғқұһ]', '', w.lower())
def words_from_alignment(a):
    """characters + times -> words in script order (tags removed)"""
    out, cur, st, en, tag = [], '', None, None, False
    for ch, s, e in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
        if ch == '[': tag = True
        if tag:
            if ch == ']': tag = False
            continue
        if ch.isspace():
            if cur.strip(): out.append({'text': cur, 'start': st, 'end': en})
            cur, st = '', None; continue
        if st is None: st = s
        cur += ch; en = e
    if cur.strip(): out.append({'text': cur, 'start': st, 'end': en})
    return [w for w in out if re.search(r'\w', w['text'])]
rep, best = [], None
for mp3 in sorted((P / 'voice').glob('take_*.mp3')):
    with open(mp3, 'rb') as f:
        r = requests.post('https://api.elevenlabs.io/v1/speech-to-text', headers={'xi-api-key': key},
                          data={'model_id': cfg.get('stt_model', 'scribe_v1'), 'language_code': cfg.get('stt_language', 'kir'), 'timestamps_granularity': 'word'},
                          files={'file': (mp3.name, f, 'audio/mpeg')}, timeout=300)
    if r.status_code != 200: sys.exit(f'STT error {r.status_code}: {r.text[:300]}')
    heard = [w['text'] for w in r.json().get('words', []) if w.get('type', 'word') == 'word']
    a, b = [norm(t) for t in tokens], [norm(t) for t in heard]
    sm = difflib.SequenceMatcher(None, a, b); ratio = sm.ratio()
    diffs = [f"  сценарий: «{' '.join(tokens[i1:i2])}»  →  услышано: «{' '.join(heard[j1:j2])}»" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    rep.append(f'{mp3.name}: совпадение {ratio*100:.1f}%' + ('\n' + '\n'.join(diffs) if diffs else '  (без ошибок)'))
    if not best or ratio > best[0]: best = (ratio, mp3)
(P / 'voice/report.txt').write_text('\n\n'.join(rep), encoding='utf-8'); print('\n\n'.join(rep))
ratio, mp3 = best; print(f'\nЛучший дубль: {mp3.name} ({ratio*100:.1f}%)')
al = json.load(open(str(mp3).replace('.mp3', '.align.json')))
ws = words_from_alignment(al)
if len(ws) != len(tokens): print(f'! слов в выравнивании {len(ws)}, в сценарии {len(tokens)} — проверьте voice/report.txt')
words = [{'text': tokens[i] if i < len(tokens) else w['text'], 'start': round(w['start'], 3), 'end': round(w['end'], 3)} for i, w in enumerate(ws)]
json.dump({'take': mp3.name, 'words': words}, open(P / 'words.json', 'w'), ensure_ascii=False, indent=1)
(P / 'voice.mp3').write_bytes(mp3.read_bytes()); print('words.json и voice.mp3 готовы')
