"""Compose the hair preview tiles into one sheet: rows = cuts, columns = levels (front and back)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; T = os.path.join(D, 'tiles')
CUTS = ['buzz', 'crop', 'fade', 'slick', 'spiked', 'afro', 'sidepart']
NOW = {'buzz': 8726, 'crop': 8726, 'fade': 8726, 'slick': 24008, 'spiked': 26808, 'afro': 21206, 'sidepart': 42568}
LEV = [0, 2000, 1000, 500]; S = 190; LW = 120; TH = 46
try: F = ImageFont.truetype('arial.ttf', 17); FB = ImageFont.truetype('arialbd.ttf', 19)
except Exception: F = FB = ImageFont.load_default()
W = LW + len(LEV) * 2 * S + (len(LEV) - 1) * 10; H = TH + len(CUTS) * S
im = Image.new('RGB', (W, H), (34, 36, 40)); d = ImageDraw.Draw(im)
for c, l in enumerate(LEV):
    x = LW + c * (2 * S + 10)
    d.text((x + 8, 12), ('Now' if not l else f'{l} tris') + '   front / back', fill=(240, 240, 240), font=FB)
for r, cut in enumerate(CUTS):
    y = TH + r * S
    d.text((10, y + S // 2 - 22), cut, fill=(240, 240, 240), font=FB); d.text((10, y + S // 2 + 2), f'now {NOW[cut]:,}', fill=(170, 170, 170), font=F)
    for c, l in enumerate(LEV):
        for k, v in enumerate(('front', 'back')):
            t = Image.open(os.path.join(T, f'{cut}_{l}_{v}.png')).convert('RGB').resize((S, S), Image.LANCZOS)
            im.paste(t, (LW + c * (2 * S + 10) + k * S, y))
out = os.path.join(D, 'hair_lod_sheet.png'); im.save(out); print(out, im.size)
