# Ski mask texture (`mask`, "A black ski mask"; designed by Claude, no reference): black 1x1 rib knit, 512 x 512.
# u = angle round the head (front centre at 0 and 1... columns from build_mask.py), v = height (z - 1.40) / .42.
# Vertical ribs, a little fuzz, a stitched fold band near the bottom (v .05-.12) like a rolled neck, a ring of stitching round the top.
# python3 -I tex_mask.py <out.png>
import sys
import numpy as np, cv2
OUT = sys.argv[1]; S = 512
r = np.random.default_rng(4)
x = np.arange(S)[None, :].repeat(S, 0).astype(np.float32)
rib = .5 + .5 * np.cos(x / S * 2 * np.pi * 96)          # 96 ribs round the head
base = 30 + 8 * rib + r.normal(0, 2.2, (S, S))
fuzz = cv2.GaussianBlur(r.random((S, S)).astype(np.float32), (0, 0), 1.5); base += (fuzz - .5) * 10
def vrow(v): return int((1 - v) * S)
# neck band: ribs a touch tighter and darker, stitched fold line
y0, y1 = vrow(.12), vrow(.04)
base[y0:y1] = 26 + 7 * (.5 + .5 * np.cos(x[y0:y1] / S * 2 * np.pi * 160)) + r.normal(0, 2, (y1 - y0, S))
for xx in range(0, S, 8): cv2.line(base, (xx, vrow(.122)), (xx + 4, vrow(.122)), 48, 1)
# crown stitching ring
for xx in range(0, S, 8): cv2.line(base, (xx, vrow(.93)), (xx + 4, vrow(.93)), 46, 1)
img = np.clip(base, 0, 255).astype(np.uint8)
img = cv2.merge([img, img, (img * 1.02).clip(0, 255).astype(np.uint8)])
cv2.imwrite(OUT, img); print('saved')
