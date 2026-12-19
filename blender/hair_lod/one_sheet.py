"""Picture: a cut now, at Cam's picked size, and as one piece at 1000 and 600 (front and back). python one_sheet.py <cut> <picked size>"""
import sys
from PIL import Image, ImageDraw, ImageFont
cut, pick = sys.argv[1], sys.argv[2]
NOW = {'slick': '24,008', 'spiked': '26,808', 'sidepart': '42,568'}
T = 'models/preview/hair_lod/tiles/'; S = 260
cols = [(f'{cut}_0', f'Now {NOW[cut]}'), (f'{cut}_{pick}', f'{pick} (your pick)'), (f'{cut}_one1000', 'One piece 1000'), (f'{cut}_one600', 'One piece 600')]
F = ImageFont.truetype('arialbd.ttf', 18)
im = Image.new('RGB', (len(cols) * S + (len(cols) - 1) * 8, 40 + 2 * S), (34, 36, 40)); d = ImageDraw.Draw(im)
for i, (k, l) in enumerate(cols):
    x = i * (S + 8); d.text((x + 8, 10), f'{cut}: {l}' if i == 0 else l, fill=(240, 240, 240), font=F)
    for j, v in enumerate(('front', 'back')): im.paste(Image.open(T + f'{k}_{v}.png').convert('RGB').resize((S, S), Image.LANCZOS), (x, 40 + j * S))
im.save(f'models/preview/hair_lod/{cut}_one_sheet.png'); print(cut, im.size)
