from PIL import Image, ImageDraw
import os
src = Image.open('icon.png').convert('RGBA')
res = 'android/app/src/main/res'
for d, k in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
    dr = os.path.join(res, 'mipmap-' + d)
    os.makedirs(dr, exist_ok=True)
    s = int(48 * k)
    leg = src.resize((s, s), Image.LANCZOS)
    leg.save(os.path.join(dr, 'ic_launcher.png'))
    m = Image.new('L', (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    m = m.resize((s, s), Image.LANCZOS)
    rd = leg.copy()
    rd.putalpha(m)
    rd.save(os.path.join(dr, 'ic_launcher_round.png'))
    f = int(108 * k)
    fg = Image.new('RGBA', (f, f), (0, 0, 0, 255))
    n = int(f * 0.68)
    fg.paste(src.resize((n, n), Image.LANCZOS), ((f - n) // 2, (f - n) // 2))
    fg.save(os.path.join(dr, 'ic_launcher_foreground.png'))
open(os.path.join(res, 'values', 'ic_launcher_background.xml'), 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#000000</color>\n</resources>\n')
print('ikonica ok')
