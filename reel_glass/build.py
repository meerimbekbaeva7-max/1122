"""Glass-widget overlay reel: frosted-glass cards (real background blur) with DVORPRO.KG logo, services and contacts."""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS = 1080, 1920, 30
D = '/home/user/1122/reel_glass/'; FB = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(FB + n, s)
T0, END = 2.45, 2.2
SRC = 9.033 - T0
TOTAL = SRC + END
LOGO = Image.open('/home/user/1122/catalog/img/logo_dvorpro.png').convert('RGBA')
GOLD, WA = (242, 190, 78), (37, 211, 102)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def spring(x):
    x = min(1, max(0, x)); return 1 - np.exp(-6 * x) * np.cos(9 * x)

def glass(img, box, r=40, a=1.0, tint=(22, 24, 30)):
    """frosted glass: blur what is behind, lighten, inner highlight, hairline border, soft shadow."""
    x0, y0, x1, y1 = map(int, box)
    if a <= 0 or x1 <= x0 or y1 <= y0: return
    m = Image.new('L', img.size); ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], r, fill=255)
    sh = Image.new('RGBA', img.size); ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 18, x1 + 4, y1 + 18], r, fill=(0, 0, 0, int(70 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    pad = 40; reg = img.crop((max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad))).filter(ImageFilter.GaussianBlur(26))
    reg = ImageEnhance.Brightness(ImageEnhance.Color(reg).enhance(1.25)).enhance(1.08)
    lay = Image.new('RGBA', img.size); lay.paste(reg, (max(0, x0 - pad), max(0, y0 - pad)))
    tl = Image.new('RGBA', img.size, tint + (int(105 * a),)); lay.alpha_composite(tl)
    g = Image.linear_gradient('L').resize((x1 - x0, y1 - y0)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * .22 * a))
    hl = Image.new('RGBA', (x1 - x0, y1 - y0), (255, 255, 255, 0)); hl.putalpha(g); lay.alpha_composite(hl, (x0, y0))
    mm = m.point(lambda v: int(v * a)); out = img.copy(); out.paste(lay, (0, 0), mm); img.paste(out)
    d = ImageDraw.Draw(img); d.rounded_rectangle([x0, y0, x1, y1], r, outline=(255, 255, 255, int(150 * a)), width=3)

def logo(img, x, y, s, a=1):
    lg = LOGO.resize((s, s), Image.LANCZOS)
    if a < 1: lg.putalpha(lg.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(lg, (int(x), int(y)))

def icon_house(d, cx, cy, s, col):
    d.polygon([(cx - s, cy), (cx, cy - s * .9), (cx + s, cy)], fill=col); d.rectangle([cx - s * .7, cy, cx + s * .7, cy + s * .8], fill=col); d.rectangle([cx - s * .2, cy + s * .3, cx + s * .2, cy + s * .8], fill=(60, 50, 40, 255))
def icon_drop(d, cx, cy, s, col):
    d.polygon([(cx, cy - s), (cx - s * .65, cy + s * .1), (cx + s * .65, cy + s * .1)], fill=col); d.ellipse([cx - s * .66, cy - s * .3, cx + s * .66, cy + s * 1.0], fill=col)
def icon_pct(d, cx, cy, s, col):
    d.ellipse([cx - s * .8, cy - s * .8, cx - s * .2, cy - s * .2], outline=col, width=6); d.ellipse([cx + s * .2, cy + s * .2, cx + s * .8, cy + s * .8], outline=col, width=6); d.line([(cx + s * .7, cy - s * .8), (cx - s * .7, cy + s * .8)], fill=col, width=7)
def wa(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WA + (255,)); d.rounded_rectangle([cx - r * .32, cy - r * .6, cx + r * .32, cy + r * .6], r * .16, outline=(255, 255, 255), width=6); d.rectangle([cx - r * .14, cy + r * .34, cx + r * .14, cy + r * .42], fill=(255, 255, 255))

CHIPS = [(1.0, 'SIP-үйлөр', icon_house, (255, 205, 120)), (1.35, 'Куйма пол', icon_drop, (130, 200, 255)), (1.7, 'Бөлүп төлөө бар', icon_pct, (140, 235, 170))]
def overlay(img, t, endcard=False):
    # top brand card
    k = spring(t / .7); y = int(70 - (1 - k) * 160)
    glass(img, (40, y, 640, y + 170), 46, min(1, t / .3))
    logo(img, 58, y + 15, 140, min(1, t / .3)); d = ImageDraw.Draw(img)
    if t >= .25:
     pass
    a = 255
    if t < .25: return
    d.text((214, y + 62), 'DVORPRO.KG', font=font('InterDisplay-Black.otf', 54), fill=(255, 255, 255, a), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, a // 3))
    d.text((216, y + 118), 'Бишкекте курабыз', font=font('Inter-SemiBold.otf', 34), fill=(255, 240, 210, a), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, a // 3))
    if not endcard:
        for i, (t0, txt, ic, col) in enumerate(CHIPS):                       # right-side floating chips
            k = spring((t - t0) / .6)
            if k <= 0.01: continue
            fl = 6 * np.sin(t * 2.2 + i)
            fn = font('InterDisplay-ExtraBold.otf', 44); tw = ImageDraw.Draw(img).textlength(txt, font=fn)
            x1 = W - 36; x0 = x1 - tw - 130; y0 = 1080 + i * 128 + fl; x_off = (1 - k) * 420
            glass(img, (x0 + x_off, y0, x1 + x_off, y0 + 104), 52, min(1, k))
            d = ImageDraw.Draw(img); ic(d, x0 + x_off + 58, y0 + 50, 24, col + (255,))
            d.text((x0 + x_off + 100, y0 + 54), txt, font=fn, fill=(255, 255, 255, 255), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 70))
    # bottom contact bar
    k = spring((t - (0.2 if endcard else 2.4)) / .7)
    if k > .01:
        y0 = int(1660 + (1 - k) * 260)
        glass(img, (40, y0, W - 40, y0 + 170), 50, min(1, k))
        d = ImageDraw.Draw(img); wa(d, 130, y0 + 85, 50)
        d.text((210, y0 + 62), '0502 405 405', font=font('InterDisplay-Black.otf', 64), fill=(255, 255, 255, 255), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 70))
        d.text((212, y0 + 124), 'WhatsApp  •  @dvorpro.kg', font=font('Inter-SemiBold.otf', 34), fill=(235, 240, 245, 255), anchor='lm', stroke_width=2, stroke_fill=(0, 0, 0, 70))
        bx = W - 300; d.rounded_rectangle([bx, y0 + 50, W - 76, y0 + 120], 35, fill=GOLD + (255,)); d.text(((bx + W - 76) / 2, y0 + 86), 'Жазыңыз', font=font('InterDisplay-ExtraBold.otf', 38), fill=(30, 20, 8), anchor='mm')

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0), '-i', D + 'src.mp4', '-vf', 'eq=contrast=1.05:saturation=1.06:gamma=1.02,colorbalance=rs=.02:bs=-.02,unsharp=5:5:0.5', '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', D + 'silent.mp4'], stdin=subprocess.PIPE)
n = 0; last = None
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    fr = Image.frombuffer('RGB', (W, H), b).convert('RGBA'); last = fr.convert('RGB'); t = n / FPS
    overlay(fr, t); enc.stdin.write(fr.convert('RGB').tobytes()); n += 1
# end card: the last frame frozen, blurred, big glass CTA
base = last.filter(ImageFilter.GaussianBlur(14)).convert('RGBA')
for m in range(int(END * FPS)):
    t = m / FPS; img = base.copy()
    k = spring(t / .6); cx, cy = W / 2, 820; w2, h2 = 420, 330
    glass(img, (cx - w2 * k, cy - h2 * k, cx + w2 * k, cy + h2 * k), 60, min(1, k * 1.2))
    if k > .75:
        logo(img, cx - 130, cy - 300, 260, min(1, (k - .5) * 2)); d = ImageDraw.Draw(img); a = 255
        d.text((cx, cy + 40), 'SIP-үйлөр', font=font('InterDisplay-Black.otf', 70), fill=(255, 255, 255, a), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, a // 3))
        d.text((cx, cy + 125), 'Куйма пол', font=font('InterDisplay-Black.otf', 70), fill=(255, 255, 255, a), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, a // 3))
        d.text((cx, cy + 215), 'Бөлүп төлөө бар', font=font('InterDisplay-ExtraBold.otf', 50), fill=GOLD + (a,), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, a // 3))
    overlay(img, SRC + t, endcard=True); enc.stdin.write(img.convert('RGB').tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n, n / FPS)
