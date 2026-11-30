"""Drone build reel: barnhouse assembles while the camera orbits; phase labels; end card with the project card."""
import subprocess, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
D = '/home/user/1122/reel_drone/'; FB = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(FB + n, s)
GOLD, DARK, WA = (242, 190, 78), (16, 18, 22), (37, 211, 102)
LOGO = Image.open('/home/user/1122/catalog/img/logo_dvorpro.png').convert('RGBA')
CARD = Image.open('/root/.claude/uploads/baafca0a-3286-5745-8381-c2f1cff59929/ae5197a2-image.jpg').convert('RGB')
STEPS = [(0.4, 'Фундамент'), (1.6, 'Стены из SIP-панелей'), (5.0, 'Перекрытие'), (6.2, 'Фронтоны'), (7.8, 'Крыша'), (9.8, 'Окна'), (11.2, 'Терраса'), (12.6, 'Готово!')]
END = 3.2
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def pop(t, d=.18): x = min(1, max(0, t / d)); return 1 + .22 * (1 - x) * np.sin(x * np.pi) if x < 1 else 1
def logo(img, x, y, s): img.alpha_composite(LOGO.resize((s, s), Image.LANCZOS), (int(x), int(y)))

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', D + 'silent.mp4'], stdin=subprocess.PIPE)
files = sorted(glob.glob(D + 'fr/f_*.jpg')); n = 0
for i, f in enumerate(files):
    t = i / FPS; img = Image.open(f).convert('RGBA')
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    # top brand pill
    d.rounded_rectangle([40, 60, 760, 210], 75, fill=DARK + (200,)); img.alpha_composite(lay); logo(img, 52, 70, 130)
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    d.text((200, 112), 'Барнхаус 90', font=font('InterDisplay-Black.otf', 56), fill=(255, 255, 255), anchor='lm')
    d.text((202, 168), 'DVORPRO.KG  •  7 × 7,6 м', font=font('Inter-SemiBold.otf', 34), fill=(230, 210, 170), anchor='lm')
    if t < 1.5:
        a = ease(t / .3) * (1 if t < 1.2 else (1.5 - t) / .3); fh = font('InterDisplay-Black.otf', int(104 * pop(t)))
        for li, txt in enumerate(['СТРОИМ', 'С НУЛЯ']):
            d.text((W / 2, 560 + li * 120), txt, font=fh, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=10, stroke_fill=(0, 0, 0, int(200 * a)))
    cur = [s for s in STEPS if t >= s[0]]
    if cur:
        t0, txt = cur[-1]; k = ease((t - t0) / .25); done = txt == 'Готово!'
        fl = font('InterDisplay-Black.otf', 92 if done else 66); tw = d.textlength(txt, font=fl); y = int(H * .8) + int((1 - k) * 40)
        d.rounded_rectangle([W / 2 - tw / 2 - 48, y - 74, W / 2 + tw / 2 + 48, y + 74], 37, fill=(GOLD if done else DARK) + (int(225 * k),))
        d.text((W / 2, y + 3), txt, font=fl, fill=(DARK if done else (255, 255, 255)) + (int(255 * k),), anchor='mm')
        # step dots
        for j in range(len(STEPS) - 1):
            cx = W / 2 - 3 * 46 - 23 + j * 46; on = t >= STEPS[j][0]
            d.ellipse([cx - 11, y + 108, cx + 11, y + 130], fill=(GOLD if on else (255, 255, 255)) + (230,))
    img.alpha_composite(lay); enc.stdin.write(img.convert('RGB').tobytes()); n += 1
# end card
last = Image.open(files[-1]).convert('RGB').filter(ImageFilter.GaussianBlur(22)).convert('RGBA'); last.alpha_composite(Image.new('RGBA', last.size, (10, 10, 12, 175)))
for m in range(int(END * FPS)):
    t = m / FPS; img = last.copy(); k = ease(t / .4); s = int(900 * (.9 + .1 * k))
    c = CARD.resize((s, s), Image.LANCZOS).convert('RGBA'); c.putalpha(int(255 * k)); img.alpha_composite(c, ((W - s) // 2, 300 + int((1 - k) * 60)))
    lay = Image.new('RGBA', img.size); d = ImageDraw.Draw(lay)
    logo(img, W / 2 - 75, 110, 150)
    k2 = ease((t - .5) / .3); y = 1380
    d.rounded_rectangle([140, y - 72, W - 140, y + 72], 72, fill=WA + (int(245 * k2),))
    d.text((W / 2, y + 3), 'WhatsApp: 0502 405 405', font=font('InterDisplay-Black.otf', 58), fill=(255, 255, 255, int(255 * k2)), anchor='mm')
    k3 = ease((t - .9) / .3)
    d.text((W / 2, 1530), '@dvorpro.kg  •  Есть рассрочка', font=font('InterDisplay-ExtraBold.otf', 46), fill=(255, 255, 255, int(240 * k3)), anchor='mm')
    d.text((W / 2, 1610), 'Сохраните, чтобы не потерять', font=font('Inter-SemiBold.otf', 38), fill=(GOLD + (int(230 * k3),)), anchor='mm')
    img.alpha_composite(lay); enc.stdin.write(img.convert('RGB').tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n, n / FPS)
