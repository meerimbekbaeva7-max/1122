"""Demo video: recorded app inside a phone frame on the brand background, captions per scene, intro and end card."""
import subprocess, json, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
D = '/home/user/1122/gruz24/demo/'; FB = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(FB + n, s)
OR, BG, INK = (242, 162, 12), (22, 23, 26), (241, 242, 244)
M = json.load(open(D + 'marks.json')); T0 = M[0][0]; T1 = M[-1][0]
SC = [(t - T0, txt) for t, txt in M if txt not in ('start', 'end')]
INTRO, OUTRO = 2.2, 3.6; CLIP = T1 - T0; TOTAL = INTRO + CLIP + OUTRO
src = glob.glob(D + 'raw/*.webm')[0]
PH_H = 1420; PH_W = round(540 * PH_H / 1170); PX = (W - PH_W - 36) // 2; PY = 330
bg = Image.new('RGB', (W, H), BG); g = Image.new('L', (W, H)); ImageDraw.Draw(g).ellipse([-300, 900, W + 300, 2500], fill=120); g = g.filter(ImageFilter.GaussianBlur(160))
bg.paste(Image.new('RGB', (W, H), (90, 60, 10)), (0, 0), g)
frame = Image.new('RGBA', (PH_W + 36, PH_H + 36)); fd = ImageDraw.Draw(frame); fd.rounded_rectangle([0, 0, PH_W + 35, PH_H + 35], 70, fill=(8, 8, 9, 255)); fd.rounded_rectangle([3, 3, PH_W + 32, PH_H + 32], 67, outline=(70, 72, 78, 255), width=3)
mask = Image.new('L', (PH_W, PH_H)); ImageDraw.Draw(mask).rounded_rectangle([0, 0, PH_W - 1, PH_H - 1], 54, fill=255)
logo = Image.new('RGBA', (520, 120)); ld = ImageDraw.Draw(logo); ld.text((0, 60), 'ГРУЗ 24', font=font('InterDisplay-Black.otf', 92), fill=OR, anchor='lm')
lw = ld.textlength('ГРУЗ 2', font=font('InterDisplay-Black.otf', 92)); ld.line([(lw - 30, 64), (lw + 70, 64)], fill=INK, width=8); ld.polygon([(lw + 70, 50), (lw + 98, 64), (lw + 70, 78)], fill=INK)
qr = Image.open('/home/user/1122/gruz24/GRUZ24_QR.png').convert('RGB').crop((130, 300, 950, 1120)).resize((420, 420))
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def caption(img, t):
    cur = [c for c in SC if t >= c[0]]
    if not cur: return
    t0, txt = cur[-1]; k = ease((t - t0) / .35); d = ImageDraw.Draw(img)
    f = font('InterDisplay-Black.otf', 64)
    while d.textlength(txt, font=f) > W - 120 and f.size > 40: f = font('InterDisplay-Black.otf', f.size - 2)
    y = 205 + (1 - k) * 30; a = int(255 * k)
    lay = Image.new('RGBA', img.size); ImageDraw.Draw(lay).text((W / 2, y), txt, font=f, fill=INK + (a,), anchor='mm'); img.alpha_composite(lay)
    n = SC.index(cur[-1]); 
    for j in range(len(SC)):
        cx = W / 2 - (len(SC) - 1) * 14 + j * 28; ImageDraw.Draw(img).ellipse([cx - 6, 268, cx + 6, 280], fill=OR if j <= n else (80, 82, 88))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', D + 'silent.mp4'], stdin=subprocess.PIPE)
emit = lambda im: enc.stdin.write(im.convert('RGB').tobytes())
first = None
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0), '-t', str(CLIP), '-i', src, '-vf', f'fps={FPS},scale={PH_W}:{PH_H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
frames = []
while True:
    bts = p.stdout.read(PH_W * PH_H * 3)
    if len(bts) < PH_W * PH_H * 3: break
    frames.append(bts)
def phone(img, fr, dy=0):
    img.alpha_composite(frame, (PX, PY + dy)); scr = Image.frombuffer('RGB', (PH_W, PH_H), fr); img.paste(scr, (PX + 18, PY + 18 + dy), mask)
# intro: logo, then phone rises
for n in range(int(INTRO * FPS)):
    t = n / FPS; img = bg.copy().convert('RGBA'); k = ease(t / .6)
    l2 = logo.copy(); l2.putalpha(l2.getchannel('A').point(lambda v: int(v * k))); img.alpha_composite(l2, ((W - 520) // 2 + 60, 120))
    d = ImageDraw.Draw(img); d.text((W / 2, 260), 'щебень · песок · грунт с доставкой', font=font('Inter-SemiBold.otf', 42), fill=(200, 202, 208), anchor='mm')
    phone(img, frames[0], int((1 - ease((t - .4) / 1.4)) * 1400)); emit(img)
for n, fr in enumerate(frames):
    t = n / FPS; img = bg.copy().convert('RGBA'); img.alpha_composite(logo.resize((260, 60)), (40, 40)); caption(img, t); phone(img, fr); emit(img)
last = frames[-1]
for n in range(int(OUTRO * FPS)):
    t = n / FPS; img = bg.copy().convert('RGBA'); k = ease(t / .5)
    sh = Image.frombuffer('RGB', (PH_W, PH_H), last).filter(ImageFilter.GaussianBlur(10)); img.paste(sh.point(lambda v: int(v * .35)), (PX + 18, PY + 18), mask)
    img.alpha_composite(logo, ((W - 520) // 2 + 60, 360)); d = ImageDraw.Draw(img)
    d.text((W / 2, 520), 'Заказ стройматериалов как такси', font=font('InterDisplay-ExtraBold.otf', 52), fill=INK, anchor='mm')
    q2 = qr.copy(); img.paste(q2, ((W - 420) // 2, 640)); d.text((W / 2, 1110), 'Откройте демо по QR-коду', font=font('Inter-SemiBold.otf', 40), fill=(200, 202, 208), anchor='mm')
    d.rounded_rectangle([170, 1200, W - 170, 1320], 60, fill=OR); d.text((W / 2, 1262), 'Скоро в App Store и Google Play', font=font('InterDisplay-ExtraBold.otf', 40), fill=(20, 18, 12), anchor='mm')
    if k < 1: img.alpha_composite(Image.new('RGBA', img.size, BG + (int(255 * (1 - k)),)))
    emit(img)
enc.stdin.close(); enc.wait(); print('dur', TOTAL, 'frames', len(frames))
json.dump({'total': TOTAL, 'intro': INTRO, 'scenes': [INTRO + c[0] for c in SC], 'outro': INTRO + CLIP}, open(D + 'tl.json', 'w'))
