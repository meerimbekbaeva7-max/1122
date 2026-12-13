"""R6 «КамАЗга канча куб батат?» — text + music version (no paid voice). Builds scene images and timeline.json."""
import json, numpy as np, wave, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFilter
R = pathlib.Path('/home/user/1122'); P = R / 'reels/public/projects/gruz24_kamaz_kub'; G = R / 'gruz24/gen'
W, H = 1080, 1920; OR = (242, 162, 12)
def bg(glow=(242, 162, 12)):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    base = np.stack([22 + 14 * y + 0 * x, 23 + 13 * y + 0 * x, 26 + 12 * y + 0 * x], -1)
    d = np.sqrt((x - .5) ** 2 + ((y - .62) * 1.2) ** 2); g = np.clip(1 - d / .55, 0, 1) ** 2
    img = base + g[..., None] * np.array(glow) * .28
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    return im.filter(ImageFilter.GaussianBlur(.3))
def put(im, f, cx, cy, w, shadow=True):
    o = Image.open(f).convert('RGBA'); h = int(o.height * w / o.width); o = o.resize((w, h), Image.LANCZOS)
    if shadow:
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([cx - w * .42, cy + h * .36, cx + w * .42, cy + h * .5], fill=150)
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(28)))
    im.paste(o, (int(cx - w / 2), int(cy - h / 2)), o); return im
def scene(name, truck=None, pile=None):
    im = bg()
    if pile: put(im, G / f'm3d_{pile}.png', 330, 1180, 560)
    if truck: put(im, G / f'k3d_{truck}.png', 650 if pile else 540, 1120, 760 if pile else 1000)
    im.convert('RGB').save(P / f'img/{name}.jpg', quality=92)
scene('01', 't15'); scene('02', 't15', 'sheb'); scene('03', 't15', 'pesok'); scene('04', 't15', 'grunt')
# tip scene: pile of gravel + "накладная" card look
im = bg(); put(im, G / 'm3d_sheb.png', 540, 1150, 820); im.convert('RGB').save(P / 'img/05.jpg', quality=92)
# fact scene: 1 m3 of concrete — gravel + sand piles side by side
im = bg(); put(im, G / 'm3d_sheb.png', 330, 1150, 560); put(im, G / 'm3d_pesok.png', 760, 1170, 470, False); im.convert('RGB').save(P / 'img/06.jpg', quality=92)
# end card background + product (truck)
im = bg(); im.convert('RGB').save(P / 'img/paper.jpg', quality=92)
Image.open(G / 'k3d_t25.png').save(P / 'img/product.png')
# timeline (manual timings: no voice)
def T(text, t0, step=.28):
    ws = text.replace('\u00a0', '\u00a0').split(' '); return [{'text': w, 'start': round(t0 + i * step, 2), 'end': round(t0 + i * step + .3, 2)} for i, w in enumerate(ws)]
def SUB(text, t0, t1):
    ws = text.split(); n = len(ws); return {'words': [{'text': w, 'start': round(t0 + i * (t1 - t0) / n, 2), 'end': round(t0 + (i + 1) * (t1 - t0) / n, 2)} for i, w in enumerate(ws)], 'start': t0, 'end': t1}
S = [('01', 0, 3.2, 'in'), ('02', 3.2, 7.2, 'out'), ('03', 7.2, 11.2, 'in'), ('04', 11.2, 15.2, 'out'), ('05', 15.2, 19.4, 'in'), ('06', 19.4, 23.4, 'up')]
tl = {'duration': 26.8, 'audio': 'projects/gruz24_kamaz_kub/music.wav', 'brandColor': '#f2a20c', 'safeZone': False,
 'scenes': [{'src': f'projects/gruz24_kamaz_kub/img/{n}.jpg', 'start': a, 'end': b, 'motion': m, 'focusY': .5} for n, a, b, m in S],
 'titles': [
  {'words': T('КамАЗга канча куб батат?', .25), 'end': 3.2},
  {'words': T('15\u00a0т щебень ≈ 10\u00a0куб', 3.45), 'end': 7.2},
  {'words': T('15\u00a0т кум ≈ 9\u00a0куб', 7.45), 'end': 11.2},
  {'words': T('15\u00a0т топурак ≈ 11\u00a0куб', 11.45), 'end': 15.2},
  {'words': T('Тонна менен заказ кылыңыз', 15.45), 'end': 19.4},
  {'words': T('1\u00a0куб бетонго канча керек?', 19.65), 'end': 23.4}],
 'subtitles': [SUB('Жооп сизди таң калтырышы мүмкүн', .9, 3.1), SUB('шагыл 1 куб ≈ 1,5 тонна', 4.6, 7.0), SUB('кум 1 куб ≈ 1,6 тонна', 8.6, 11.0),
               SUB('топурак 1 куб ≈ 1,3 тонна', 12.6, 15.0), SUB('накладнойду сураңыз: салмагы жазылсын', 16.4, 19.2), SUB('шагыл ≈ 1,2 т · кум ≈ 0,8 т · цемент 6–7 мешок', 20.8, 23.2)],
 'end': {'start': 23.4, 'bg': 'projects/gruz24_kamaz_kub/img/paper.jpg', 'product': 'projects/gruz24_kamaz_kub/img/product.png', 'cta': 'Сактап коюңуз', 'sub': 'Курулуш · камазисттер · кызыктуу фактылар', 'accent': '#f2a20c', 'subColor': '#ffffff'}}
json.dump(tl, open(P / 'timeline.json', 'w'), ensure_ascii=False, indent=1)
# music: upbeat 100 bpm beat (kick, hats, bass, chords), -14 LUFS later via ffmpeg
sr = 48000; D = 26.8; n = int(D * sr); t = np.arange(n) / sr; bpm = 100; beat = 60 / bpm; out = np.zeros(n)
def env(a, r, L): e = np.exp(-np.arange(L) / (r * sr)); e[:int(a * sr)] *= np.linspace(0, 1, int(a * sr)); return e
for k in range(int(D / beat)):
    s = int(k * beat * sr)
    if s >= n: break
    L = min(int(.35 * sr), n - s); tt = np.arange(L) / sr; out[s:s + L] += np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * .9      # kick
    for hh in (.5,):
        h0 = int((k + hh) * beat * sr); L2 = min(int(.06 * sr), n - h0)
        if L2 > 0: out[h0:h0 + L2] += np.random.default_rng(k).standard_normal(L2) * np.exp(-np.arange(L2) / (.012 * sr)) * .18
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]; f = lambda m: 440 * 2 ** ((m - 69) / 12)
for b in range(int(D / (4 * beat)) + 1):
    s = int(b * 4 * beat * sr); L = min(int(4 * beat * sr), n - s)
    if L <= 0: break
    tt = np.arange(L) / sr; c = chords[b % 4]; e = np.minimum(1, tt / .05) * np.exp(-tt * .5)
    out[s:s + L] += sum(np.sin(2 * np.pi * f(m) * tt) + .3 * np.sin(4 * np.pi * f(m) * tt) for m in c) * .07 * e
    out[s:s + L] += np.sin(2 * np.pi * f(c[0] - 24) * tt) * .25 * np.minimum(1, tt / .02) * np.exp(-tt * 1.2)
out *= np.minimum(1, t / .3) * np.minimum(1, (D - t) / 1.5); out /= np.abs(out).max() + 1e-9
w = wave.open(str(P / 'music_raw.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * .9 * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(P / 'music_raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-ac', '2', str(P / 'music.wav')], check=True); (P / 'music_raw.wav').unlink()
print('ok')
