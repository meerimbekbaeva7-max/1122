"""SIP-house reel: cinematic talking head (fillers cut) + 3D build motion ad + SIP panel explainer + instalment CTA."""
import subprocess, json, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
D = '/home/user/1122/reel_sip/'
FB = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(FB + n, s)
F_CAP, F_T, F_T2, F_LBL, F_S, F_BTN = font('InterDisplay-Black.otf', 74), font('InterDisplay-Black.otf', 120), font('InterDisplay-Black.otf', 86), font('InterDisplay-ExtraBold.otf', 58), font('Inter-SemiBold.otf', 40), font('InterDisplay-ExtraBold.otf', 46)
GOLD, YEL, WA, DARK = (242, 190, 78), (255, 214, 64), (37, 211, 102), (14, 16, 20)
TALK = 20.4
PH = [(0.1, 1.52, 'Ассалому алейкум,'), (1.52, 3.32, 'урматтуу биздин мекендештер,'), (3.32, 5.45, 'SIP панель үйүнө кызыгып жаткан туугандар!'),
      (5.54, 6.85, 'Сиздерге айта кетет элек:'), (6.85, 9.12, 'бүгүн SIP панелге заготовка кылып жатабыз'), (9.12, 12.36, 'жана SIP панель үйлөрүн салып жатабыз.'),
      (12.36, 14.9, 'Эгерде биздин кызмат сиздерге кызык болсо,'), (14.9, 17.12, 'төмөндөгү WhatsApp номерден кайрыла бериңиздер.'),
      (17.12, 20.3, 'Анда эмесе, үй куруу процессин көрсөтө кетели!')]
ZOOM = [1.0, 1.06, 1.12, 1.0, 1.07, 1.12, 1.0, 1.16, 1.06]
KEY = {'SIP', 'WhatsApp', 'үйлөрүн', 'үй', 'үйүнө'}
BUILD, DET, CTA = 375 / FPS, 90 / FPS, 6.0
TOTAL = TALK + BUILD + DET + CTA

def reader(args):
    p = subprocess.Popen(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield Image.frombuffer('RGB', (W, H), b)

def wrap(words, fnt, maxw, d):
    lines, cur = [], []
    for w in words:
        if d.textlength(' '.join(cur + [w]), font=fnt) > maxw and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    return lines + [cur] if cur else lines

def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, txt in PH:
        if a <= t < b + .12:
            words = txt.split(); n = len(words); k = min(n - 1, int((t - a) / max(.01, b - a) * n))
            lines = wrap(words, F_CAP, W - 140, d); y0 = int(H * .69) - (len(lines) - 1) * 45; pop = min(1, (t - a) / .12); idx = 0
            for li, ln in enumerate(lines):
                x = (W - d.textlength(' '.join(ln), font=F_CAP)) / 2
                for w in ln:
                    col = YEL if idx == k or w.strip(',.!:') in KEY else (255, 255, 255)
                    d.text((x, y0 + li * 90 + (1 - pop) * 18), w, font=F_CAP, fill=col, stroke_width=9, stroke_fill=(0, 0, 0), anchor='lm')
                    x += d.textlength(w + ' ', font=F_CAP); idx += 1
            return

def wa_icon(d, cx, cy, r, a=255):
    wh = (255, 255, 255, a); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=wh); d.polygon([(cx - r * .75, cy + r * .55), (cx - r * 1.05, cy + r * 1.05), (cx - r * .25, cy + r * .9)], fill=wh)
    d.ellipse([cx - r * .72, cy - r * .72, cx + r * .72, cy + r * .72], fill=WA + (a,))
    d.rounded_rectangle([cx - r * .38, cy - r * .42, cx - r * .1, cy + r * .05], r * .1, fill=wh); d.rounded_rectangle([cx - r * .1, cy + r * .12, cx + r * .4, cy + r * .4], r * .1, fill=wh)

def wa_button(d, y, txt, a, f=F_BTN, x0=140, x1=W - 140):
    d.rounded_rectangle([x0, y - 66, x1, y + 66], 66, fill=WA + (int(245 * a),)); wa_icon(d, x0 + 92, y, 36, int(255 * a))
    d.text(((x0 + x1) / 2 + 50, y + 2), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor='mm')

def progress(img, t):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, 9], fill=(0, 0, 0, 90)); d.rectangle([0, 0, int(W * t / TOTAL), 9], fill=GOLD + (255,))

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pill(d, cx, y, txt, fnt, a, bg=DARK, fg=(255, 255, 255), bar=True, pad=40, h=56):
    tw = d.textlength(txt, font=fnt)
    d.rounded_rectangle([cx - tw / 2 - pad, y - h, cx + tw / 2 + pad, y + h], 28, fill=bg + (int(215 * a),))
    if bar: d.rectangle([cx - tw / 2 - pad, y - h, cx - tw / 2 - pad + 12, y + h], fill=GOLD + (int(255 * a),))
    d.text((cx + (6 if bar else 0), y + 2), txt, font=fnt, fill=fg + (int(255 * a),), anchor='mm')

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', D + 'video_silent.mp4'], stdin=subprocess.PIPE)
fi = 0; marks = {}
def emit(img):
    global fi
    enc.stdin.write(img.convert('RGB').tobytes()); fi += 1

topgrad = Image.linear_gradient('L').resize((W, 460)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * .6))
# ---- 1. talking head: zoom punches, cinematic bars, captions ----
for n, fr in enumerate(reader(['-i', D + 'talk_video.mp4'])):
    t = n / FPS
    if t >= TALK: break
    seg = max([i for i, p in enumerate(PH) if t >= p[0]] or [0]); z = ZOOM[seg] + .015 * (t - PH[seg][0])
    cw, ch = W / z, H / z; cx, cy = W / 2, H * .42
    x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch * .42), H - ch)
    fr = fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    img = fr.convert('RGBA'); img.paste((0, 0, 0), (0, 0, W, 460), topgrad)
    d = ImageDraw.Draw(img)
    if t < 3.3:
        a = ease(t / .35) * (1 if t < 2.9 else (3.3 - t) / .4)
        lay = Image.new('RGBA', img.size); dl = ImageDraw.Draw(lay)
        dl.text((W / 2, 250), 'SIP ҮЙЛӨР', font=F_T, fill=GOLD + (int(255 * a),), anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0, int(255 * a)))
        dl.text((W / 2, 360), 'тез • жылуу • жеткиликтүү баада', font=F_S, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))
        img.alpha_composite(lay)
    caption(img, t)
    if 15.2 <= t < TALK:
        k = ease((t - 15.2) / .3); lay = Image.new('RGBA', img.size); dl = ImageDraw.Draw(lay); wa_button(dl, int(H * .855 + (1 - k) * 60), 'WhatsApp — жазыңыз', k); img.alpha_composite(lay)
    if t < .5: img.alpha_composite(Image.new('RGBA', img.size, (0, 0, 0, int(255 * (1 - t / .5)))))
    # cinematic bars
    d = ImageDraw.Draw(img); d.rectangle([0, 0, W, 64], fill=(0, 0, 0, 255)); d.rectangle([0, H - 64, W, H], fill=(0, 0, 0, 255))
    progress(img, t); emit(img)
marks['build'] = fi / FPS

# ---- 2. 3D build of the SIP house with step titles ----
STEPS = [(0, 1.0, '1', 'Пайдубал', 'бетон плита'), (1.0, 6.7, '2', 'Дубалдар', 'SIP панелден — бир нече күндө'), (6.7, 8.5, '3', 'Чатыр', 'SIP панель + металл'),
         (8.5, 10.4, '4', 'Жасалгалоо', 'терезе, эшик, фасад'), (10.4, 99, '✓', 'Даяр үй!', 'жылуу, бышык, үнөмдүү')]
files = sorted(glob.glob(D + 'frames/b_*.jpg'))
for n, f in enumerate(files):
    t = n / FPS; img = Image.open(f).convert('RGB').resize((W, H)).convert('RGBA')
    z = 1 + .04 * (t / BUILD); cw, ch = W / z, H / z; img = img.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.LANCZOS)
    if t < .12: img.alpha_composite(Image.new('RGBA', img.size, (255, 255, 255, int(220 * (1 - t / .12)))))
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    a = ease(t / .4)
    d.text((W / 2, 200), 'ҮЙ КУРУУ', font=F_T2, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=8, stroke_fill=(20, 40, 70, int(200 * a)))
    d.text((W / 2, 290), 'процесси', font=F_S, fill=(255, 255, 255, int(235 * a)), anchor='mm', stroke_width=4, stroke_fill=(20, 40, 70, int(200 * a)))
    for a0, a1, num, ttl, sub in STEPS:
        if a0 <= t < a1:
            k = ease((t - a0) / .3); y = int(H * .76) + int((1 - k) * 40)
            big = num == '✓'; ft = F_T2 if big else F_LBL
            tw = d.textlength(ttl, font=ft); bw = tw + 190
            d.rounded_rectangle([W / 2 - bw / 2, y - 70, W / 2 + bw / 2, y + 70], 36, fill=DARK + (int(225 * k),))
            d.ellipse([W / 2 - bw / 2 + 24, y - 46, W / 2 - bw / 2 + 116, y + 46], fill=GOLD + (int(255 * k),))
            d.text((W / 2 - bw / 2 + 70, y + 2), num if not big else 'OK', font=F_LBL if not big else font('InterDisplay-Black.otf', 36), fill=DARK + (int(255 * k),), anchor='mm')
            d.text((W / 2 - bw / 2 + 150, y + 2), ttl, font=ft, fill=(255, 255, 255, int(255 * k)), anchor='lm')
            d.text((W / 2, y + 112), sub, font=F_S, fill=(255, 255, 255, int(255 * k)), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, int(180 * k)))
    for i, (a0, a1, *_r) in enumerate(STEPS[:4]):                                 # step dots
        on = t >= a0; cx = W / 2 - 90 + i * 60
        d.ellipse([cx - 12, 360 - 12, cx + 12, 360 + 12], fill=(GOLD if on else (255, 255, 255)) + (int(255 * a),))
    img.alpha_composite(lay); progress(img, fi / FPS); emit(img)
marks['det'] = fi / FPS

# ---- 3. what is a SIP panel ----
LAY = [('#c79a5b', 'OSB-3 плита — 12 мм', 'бышык, катуу'), ('#f4f6f2', 'Жылуулоочу катмар — 150 мм', 'жылуулукту сактайт'), ('#c79a5b', 'OSB-3 плита — 12 мм', 'ичине жасалгага ылайык')]
for n, f in enumerate(sorted(glob.glob(D + 'frames/d_*.jpg'))):
    t = n / FPS; img = Image.open(f).convert('RGB').resize((W, H)).convert('RGBA')
    if t < .12: img.alpha_composite(Image.new('RGBA', img.size, (255, 255, 255, int(200 * (1 - t / .12)))))
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay); a = ease(t / .3)
    d.text((W / 2, 230), 'SIP панель', font=F_T2, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=8, stroke_fill=(20, 40, 70, int(210 * a)))
    d.text((W / 2, 320), 'деген эмне?', font=F_LBL, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=6, stroke_fill=(20, 40, 70, int(210 * a)))
    for i, (c, ttl, sub) in enumerate(LAY):
        k = ease((t - .5 - i * .45) / .3); y = 1290 + i * 150
        if k <= 0: continue
        d.rounded_rectangle([110, y - 60, W - 110, y + 60], 30, fill=DARK + (int(215 * k),))
        col = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); d.rounded_rectangle([140, y - 36, 212, y + 36], 12, fill=col + (int(255 * k),))
        d.text((240, y - 14), ttl, font=font('InterDisplay-ExtraBold.otf', 44), fill=(255, 255, 255, int(255 * k)), anchor='lm')
        d.text((240, y + 30), sub, font=font('Inter-SemiBold.otf', 32), fill=(210, 214, 220, int(255 * k)), anchor='lm')
    img.alpha_composite(lay); progress(img, fi / FPS); emit(img)
marks['cta'] = fi / FPS

# ---- 4. instalment CTA over the finished house ----
hero = Image.open(D + 'frames/hero.jpg').convert('RGB').resize((W, H))
for n in range(int(CTA * FPS)):
    t = n / FPS; z = 1.0 + .07 * t / CTA; cw, ch = W / z, H / z
    img = hero.crop((int((W - cw) / 2), int((H - ch) * .45), int((W + cw) / 2), int((H - ch) * .45 + ch))).resize((W, H), Image.LANCZOS).convert('RGBA')
    img.alpha_composite(Image.new('RGBA', img.size, (6, 10, 18, int(110 * ease(t / .5)))))
    if t < .12: img.alpha_composite(Image.new('RGBA', img.size, (255, 255, 255, int(200 * (1 - t / .12)))))
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    # rotated gold stamp "БӨЛҮП ТӨЛӨӨ БАР!"
    k = ease(t / .35); s = 1.35 - .35 * k
    st = Image.new('RGBA', (980, 300)); ds = ImageDraw.Draw(st)
    ds.rounded_rectangle([10, 10, 970, 290], 46, fill=GOLD + (255,)); ds.rounded_rectangle([24, 24, 956, 276], 36, outline=DARK + (255,), width=6)
    ds.text((490, 112), 'БӨЛҮП ТӨЛӨӨ', font=font('InterDisplay-Black.otf', 104), fill=DARK, anchor='mm'); ds.text((490, 214), 'БАР!', font=font('InterDisplay-Black.otf', 92), fill=DARK, anchor='mm')
    st = st.resize((int(980 * s), int(300 * s)), Image.LANCZOS).rotate(-4, expand=True, resample=Image.BICUBIC)
    st.putalpha(st.getchannel('A').point(lambda v: int(v * k)))
    img.alpha_composite(lay); img.alpha_composite(st, (int(W / 2 - st.width / 2), int(470 - st.height / 2)))
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    k2 = ease((t - .7) / .35)
    d.text((W / 2, 760), 'Үйүңүздү жеткиликтүү', font=F_T2, fill=(255, 255, 255, int(255 * k2)), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, int(200 * k2)))
    d.text((W / 2, 860), 'баада курабыз', font=F_T2, fill=YEL + (int(255 * k2),), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, int(200 * k2)))
    k3 = ease((t - 1.4) / .35)
    for i, txt in enumerate(['Жылуу жана бышык', 'Тез курулат', 'Ыңгайлуу бөлүп төлөө']):
        y = 1010 + i * 84; d.text((W / 2, y), '•  ' + txt, font=font('InterDisplay-ExtraBold.otf', 48), fill=(255, 255, 255, int(255 * ease((t - 1.4 - i * .2) / .3))), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 160))
    k4 = ease((t - 2.2) / .35); wa_button(d, 1340, 'WhatsApp аркылуу жазыңыз', k4, f=font('InterDisplay-ExtraBold.otf', 43))
    k5 = ease((t - 2.8) / .35); y = 1520
    for x0, x1, txt, col, fg in [(140, 525, 'Жазылыңыз', (225, 48, 108), (255, 255, 255)), (555, W - 140, 'Кененирээк', (245, 242, 236), (20, 18, 16))]:
        d.rounded_rectangle([x0, y - 58, x1, y + 58], 58, fill=col + (int(245 * k5),)); d.text(((x0 + x1) / 2, y + 2), txt, font=F_BTN, fill=fg + (int(255 * k5),), anchor='mm')
    sc = 1 + .06 * np.sin(t * 6) if t > 3.2 else 1
    d.text((W / 2, 1670), 'Лайк басыңыз', font=font('InterDisplay-ExtraBold.otf', int(46 * sc)), fill=(255, 255, 255, int(230 * k5)), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 150))
    img.alpha_composite(lay); progress(img, fi / FPS); emit(img)
enc.stdin.close(); enc.wait()
marks.update(total=fi / FPS, talk=TALK); json.dump(marks, open(D + 'timeline.json', 'w')); print(marks)
