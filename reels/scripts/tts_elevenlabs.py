"""Step 3a. Voice the WHOLE script in one request, several takes (different seeds).
usage: python3 tts_elevenlabs.py <project_dir> [takes=4]
reads  <project>/script.txt and ../config.json (voice_id, model_id)
writes <project>/voice/take_N.mp3 and take_N.align.json (character timings from ElevenLabs)
The API key is never stored in files: it comes from the environment (ELEVENLABS_API_KEY) or is injected by the cloud proxy."""
import sys, os, json, base64, pathlib, requests
P = pathlib.Path(sys.argv[1]); takes = int(sys.argv[2]) if len(sys.argv) > 2 else 4
cfg = json.load(open(pathlib.Path(__file__).resolve().parent.parent / 'config.json'))
text = (P / 'script.txt').read_text(encoding='utf-8').strip()
if not cfg.get('voice_id'): sys.exit('config.json: voice_id is empty — put the ElevenLabs voice id (e.g. of the voice "Erdjan")')
key = os.environ.get('ELEVENLABS_API_KEY', 'set-by-proxy')
url = f"https://api.elevenlabs.io/v1/text-to-speech/{cfg['voice_id']}/with-timestamps?output_format=mp3_44100_128"
(P / 'voice').mkdir(exist_ok=True)
for n in range(1, takes + 1):
    body = {'text': text, 'model_id': cfg.get('model_id', 'eleven_v3'), 'seed': 1000 + n * 17}
    if cfg.get('voice_settings'): body['voice_settings'] = cfg['voice_settings']
    r = requests.post(url, headers={'xi-api-key': key, 'Content-Type': 'application/json'}, json=body, timeout=300)
    if r.status_code != 200: sys.exit(f'ElevenLabs error {r.status_code}: {r.text[:400]}')
    d = r.json(); (P / f'voice/take_{n}.mp3').write_bytes(base64.b64decode(d['audio_base64']))
    json.dump(d.get('alignment') or d.get('normalized_alignment'), open(P / f'voice/take_{n}.align.json', 'w'), ensure_ascii=False)
    print(f'take {n} saved', flush=True)
