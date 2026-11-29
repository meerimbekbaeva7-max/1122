"""Viral reel from the two liquid-floor clips: open-loop hook (spill) -> fast beat-cut process -> payoff (wipe) -> save/share CTA."""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
D = '/home/user/1122/reel_merge/'; FB = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(FB + n, s)
GOLD, YEL, GREEN, DARK = (242, 190, 78), (255, 214, 64), (46, 204, 113), (14, 14, 16)
HB = 0.4355                         # half-beat of the first clip's music (138 bpm)
# (file, src start, speed, half-beats, caption, style)
SH = [('v2', 24.0, 1.0, 4, 'Кофе төгүлдү…', 'hook'), ('v2', 2.0, 1.0, 3, 'Эски плитка', 'tag'), ('v1', 6.3, 1.3, 2, 'Аралаштырабыз', 'tag'),
      ('v1', 12.0, 1.15, 4, 'Плитканын үстүнөн куябыз', 'tag'), ('v1', 15.0, 1.2, 4, 'Тегиздейбиз', 'tag'), ('v2', 5.6, 1.2, 3, 'Бурчтарга чейин так', 'tag'),
      ('v2', 13.0, 1.2, 3, 'Бир катмар — тигишсиз', 'tag'), ('v2', 18.0, 1.0, 4, 'Ийне ролик: көбүкчөлөр чыгат', 'tag'), ('v2', 20.0, 1.0, 3, 'Күзгүдөй жылмакай', 'tag'),
      ('v2', 28.0, 1.0, 4, 'Балка менен урса?', 'q'), ('v2', 25.6, 1.0, 4, 'Так калбайт!', 'win'), ('v1', 34.3, 1.0, 3, 'Түсүн өзүңүз тандайсыз', 'tag')]
END_HB = 6
TOTAL = HB * (sum(s[3] for s in SH) + END_HB)

def reader(f, s, d, sp):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s), '-t', str(d * sp + .2), '-i', D + f + '.mp4', '-vf',
                          f'setpts=PTS/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,eq=contrast=1.07:saturation=1.12,unsharp=5:5:0.7', '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield Image.frombuffer('RGB', (W, H), b)

ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def pop(t, d=.16): x = min(1, t / d); return 1 + .25 * (1 - x) * np.sin(x * np.pi) if x < 1 else 1
def centered(d, y, txt, fnt, fill, stroke=10, sfill=(0, 0, 0)):
    d.text((W / 2, y), txt, font=fnt, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sfill)

def brand(img, a=1):
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay); f = font('InterDisplay-ExtraBold.otf', 40)
    txt = 'КУЙМА ПОЛ  •  0502 405 405'; tw = d.textlength(txt, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, 118, W / 2 + tw / 2 + 34, 196], 39, fill=DARK + (int(205 * a),))
    d.text((W / 2, 158), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor='mm'); img.alpha_composite(lay)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', D + 'viral_silent.mp4'], stdin=subprocess.PIPE)
fi = 0; cuts = []
def emit(img):
    global fi
    enc.stdin.write(img.convert('RGB').tobytes()); fi += 1

for si, (f, s, sp, hb, cap, style) in enumerate(SH):
    dur = hb * HB; nfr = int(round((sum(x[3] for x in SH[:si + 1])) * HB * FPS)) - fi
    cuts.append(fi / FPS); last = None
    frames = reader(f, s, dur, sp)
    for n in range(nfr):
        try: fr = next(frames); last = fr
        except StopIteration: fr = last
        t = n / FPS
        z = 1.10 - .10 * ease(t / .35) + .03 * (t / dur)                        # punch-in then slow push
        cw, ch = W / z, H / z; img = fr.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.LANCZOS).convert('RGBA')
        if t < .07 and si: img.alpha_composite(Image.new('RGBA', img.size, (255, 255, 255, int(170 * (1 - t / .07)))))
        lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
        if style == 'hook':
            k = pop(t); fh = font('InterDisplay-Black.otf', int(112 * k))
            centered(d, 520, cap, fh, (255, 255, 255));
            if t > .55: centered(d, 650, 'аягына чейин көрүңүз', font('InterDisplay-ExtraBold.otf', 56), YEL, 8)
        elif style in ('q', 'win'):
            k = pop(t); fh = font('InterDisplay-Black.otf', int(104 * k)); col = (255, 255, 255) if style == 'q' else GREEN
            centered(d, 560, cap, fh, col, 11)
            if style == 'win' and t > .5:
                r = 70; cx, cy = W / 2, 760; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (255,)); d.line([(cx - 32, cy + 2), (cx - 8, cy + 28), (cx + 36, cy - 26)], fill=(255, 255, 255), width=16, joint='curve')
        else:
            k = ease(t / .16); fs = 74
            while d.textlength(cap, font=font('InterDisplay-Black.otf', fs)) > W - 230: fs -= 2
            fl = font('InterDisplay-Black.otf', fs); tw = d.textlength(cap, font=fl); y = int(H * .74) + int((1 - k) * 30)
            d.rounded_rectangle([W / 2 - tw / 2 - 42, y - 70, W / 2 + tw / 2 + 42, y + 70], 34, fill=DARK + (int(215 * k),))
            d.rectangle([W / 2 - tw / 2 - 42, y - 70, W / 2 - tw / 2 - 28, y + 70], fill=GOLD + (int(255 * k),))
            d.text((W / 2 + 8, y + 3), cap, font=fl, fill=(255, 255, 255, int(255 * k)), anchor='mm')
        img.alpha_composite(lay)
        if si: brand(img, ease((fi / FPS - cuts[1]) / .3))
        emit(img)
cuts.append(fi / FPS)
# ---- end card: save / share CTA ----
bg = list(reader('v2', 20.5, .1, 1.0))[0].filter(ImageFilter.GaussianBlur(20)).convert('RGBA'); bg.alpha_composite(Image.new('RGBA', bg.size, (8, 8, 10, 170)))
for n in range(int(round(TOTAL * FPS)) - fi):
    t = n / FPS; img = bg.copy(); lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    a = ease(t / .25); centered(d, 640, 'КУЙМА ПОЛ', font('InterDisplay-Black.otf', int(128 * pop(t))), GOLD + (int(255 * a),), 10, (0, 0, 0, int(200 * a)))
    b = ease((t - .25) / .25); y = 830
    d.rounded_rectangle([150, y - 80, W - 150, y + 80], 80, fill=(37, 211, 102, int(245 * b)))
    d.text((W / 2, y + 3), '0502 405 405', font=font('InterDisplay-Black.otf', 88), fill=(255, 255, 255, int(255 * b)), anchor='mm')
    c = ease((t - .6) / .3)
    centered(d, 1060, 'Сактап коюңуз —', font('InterDisplay-ExtraBold.otf', 62), (255, 255, 255, int(255 * c)), 6, (0, 0, 0, int(160 * c)))
    centered(d, 1140, 'керек болот!', font('InterDisplay-ExtraBold.otf', 62), YEL + (int(255 * c),), 6, (0, 0, 0, int(160 * c)))
    e = ease((t - 1.0) / .3); s = 1 + .05 * np.sin(t * 7)
    centered(d, 1330, 'Досуңузга жөнөтүңүз', font('InterDisplay-ExtraBold.otf', int(52 * s)), (255, 255, 255, int(235 * e)), 5, (0, 0, 0, int(150 * e)))
    img.alpha_composite(lay); emit(img)
enc.stdin.close(); enc.wait()
open(D + 'viral_cuts.txt', 'w').write(' '.join(f'{c:.3f}' for c in cuts) + f'\n{fi / FPS:.3f}\n'); print('dur', fi / FPS, 'cuts', [round(c, 2) for c in cuts])
