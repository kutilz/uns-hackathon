"""Ikon Android (mipmap + splash) dan ikon Electron dari tools/logo-1024.png (tanda putih, lihat make-icons.js)."""
from pathlib import Path
from PIL import Image
T = Path(__file__).parent
A = T.parent / 'android' / 'app' / 'src' / 'main' / 'res'
E = T.parent / 'electron'
BG = (0x23, 0x58, 0xA4, 255)   # biru DIGESTRA, sama dengan brand/make_logo.py
logo = Image.open(T / 'logo-1024.png').convert('RGBA')

def on_bg(size, frac, bg=BG, round_=False):
    im = Image.new('RGBA', (size, size), bg if not round_ else (0, 0, 0, 0))
    if round_:
        from PIL import ImageDraw
        m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
        im.paste(Image.new('RGBA', (size, size), bg), (0, 0), m)
    s = int(size * frac); l = logo.resize((s, s), Image.LANCZOS)
    im.alpha_composite(l, ((size - s) // 2, (size - s) // 2))
    return im

for d, n in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
    on_bg(n, .62).save(A / f'mipmap-{d}' / 'ic_launcher.png')
    on_bg(n, .62, round_=True).save(A / f'mipmap-{d}' / 'ic_launcher_round.png')
    f = int(n * 108 / 48)
    on_bg(f, .40, bg=(0, 0, 0, 0)).save(A / f'mipmap-{d}' / 'ic_launcher_foreground.png')

for p in A.glob('drawable*/splash.png'):
    w, h = Image.open(p).size
    im = Image.new('RGBA', (w, h), BG); s = int(min(w, h) * .28); l = logo.resize((s, s), Image.LANCZOS)
    im.alpha_composite(l, ((w - s) // 2, (h - s) // 2)); im.convert('RGB').save(p)

on_bg(512, .7).save(E / 'icon.png')
on_bg(256, .7).save(E / 'icon.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print('ikon selesai')
