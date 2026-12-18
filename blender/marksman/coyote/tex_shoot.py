"""Coyote-leather shooting jacket texture (level-40 Marksmanship, 17 Dec 2026; preview). Designed by Claude, no reference.
Cam: a modern take on coyote leather, nothing tribal. Same UV layout as the padded jacket (build_padj.py):
torso v .47-1: z .95-1.55, u = angle round the spine (front centre .5, his left > .5, back centre 0/1);
sleeves v 0-.45: |x| .18-.72 (both sleeves share it), u = angle round the arm (top of the T-pose arm .5).
Variants (painted only, matte):
  A smooth: tawny coyote leather, a darker suede recoil pad on his right shoulder, two zip chest pockets, elbow seams.
  B two-tone: dark brown shoulder yoke and forearms over the tawny body, recoil pads on both shoulders, zip sleeve pocket.
  C panelled: tawny body, lighter suede side panels with perforated vents, right recoil pad, stitched seams.
Usage: python3 -I tex_shoot.py out.png A|B|C"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 1024; OUT, VAR = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'A').upper()
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
BODY, DARK2, SUEDE, SUEDE2 = hexc('#8a6c4c'), hexc('#4f3b29'), hexc('#6a513a'), hexc('#a68a68')
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:S, 0:S]
V = 1 - (yy + .5) / S; U = (xx + .5) / S
torso = V >= .47; sleeve = V <= .45
Z = .95 + (V - .47) / .53 * .60
X = .18 + V / .45 * .54
# leather: soft low-frequency mottling plus a fine pebble grain
def blur_noise(sig, amp):
    n = Image.fromarray(((rng.normal(0, 1, (S, S)) * 40) + 128).clip(0, 255).astype(np.uint8))
    n = np.asarray(n.filter(ImageFilter.GaussianBlur(sig)), float)
    return (n - n.mean()) / (n.std() + 1e-6) * amp
f = 1 + blur_noise(18, .045) + blur_noise(2.5, .025) + rng.normal(0, .012, (S, S))
col = np.broadcast_to(BODY, (S, S, 3)).copy()
def paint(mask, c, k=1.0):
    col[mask] = c * k
# regions (torso: u .5 front centre, his right = u < .5; shoulder top z > 1.44)
right = (U > .28) & (U < .47); left = (U > .53) & (U < .72)
pad_r = torso & right & (Z > 1.34) & (Z < 1.53)
pad_l = torso & left & (Z > 1.34) & (Z < 1.53)
hem = torso & (Z < 1.03); cuff = sleeve & (X >= .655)
if VAR == 'A':
    paint(pad_r, SUEDE)
elif VAR == 'B':
    paint(torso & (Z > 1.42), DARK2)                 # shoulder yoke all round
    paint(sleeve & (X > .46), DARK2)                 # forearms
    paint(pad_r | pad_l, SUEDE, .85)
elif VAR == 'C':
    side = torso & (((U > .17) & (U < .28)) | ((U > .72) & (U < .83))) & (Z < 1.40)
    paint(side, SUEDE2); paint(sleeve & (U > .05) & (U < .2), SUEDE2)   # under-arm strip
    paint(pad_r, SUEDE)
paint(hem, DARK2, .9); paint(cuff, DARK2, .9)
img = np.clip(col * f[..., None], 0, 255).astype(np.uint8)
img = Image.fromarray(img, 'RGB'); d = ImageDraw.Draw(img)
vz = lambda z: .47 + (z - .95) / .60 * .53
vx = lambda x: (x - .18) / .54 * .45
P = lambda u, v: (u * S, (1 - v) * S)
THREAD, SEAM = (196, 170, 132), (58, 43, 30)
def dashed(pts, col=THREAD, w=2, on=6, off=4):
    q = [P(*p) for p in pts]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (on + off)))
        for i in range(n):
            t0, t1 = i / n, (i + on / (on + off)) / n
            d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)
def seam(pts, w=3):
    d.line([P(*p) for p in pts], fill=SEAM, width=w); dashed([(u + .004, v) for u, v in pts])
def box(u0, u1, z0, z1):   # outline of a torso panel, stitched
    for a, b in (((u0, vz(z0)), (u1, vz(z0))), ((u1, vz(z0)), (u1, vz(z1))), ((u1, vz(z1)), (u0, vz(z1))), ((u0, vz(z1)), (u0, vz(z0)))):
        seam([a, b], 2)
def zip_line(a, b):
    d.line([P(*a), P(*b)], fill=(40, 32, 24), width=7); d.line([P(*a), P(*b)], fill=(72, 74, 76), width=3)
    cx, cy = P(*a); d.rectangle([cx - 3, cy - 2, cx + 3, cy + 9], fill=(96, 98, 100))
# hem and cuff seams, side seams
seam([(0, vz(1.03)), (1, vz(1.03))]); seam([(0, vx(.655)), (1, vx(.655))])
for u in (.25, .75): seam([(u, vz(1.03)), (u, 1)])
# elbow articulation: two curved seams on the sleeve
for x0 in (.47, .5):
    seam([(t / 20, vx(x0 + .012 * math.sin(math.pi * t / 20))) for t in range(21)], 2)
# chest zip pockets (vertical, both sides) on A and C; B gets a zip pocket on the sleeves
if VAR in ('A', 'C'):
    for u in (.42, .58): zip_line((u, vz(1.36)), (u, vz(1.20)))
if VAR == 'B':
    zip_line((.44, vx(.34)), (.56, vx(.34)))
    seam([(0, vz(1.42)), (1, vz(1.42))])
    seam([(0, vx(.46)), (1, vx(.46))])
# recoil pads: stitched outline with a quilted diamond or two
def pad(u0, u1):
    box(u0, u1, 1.34, 1.53)
    for k in range(1, 3):
        z = 1.34 + .19 * k / 3; dashed([(u0, vz(z)), (u1, vz(z))], col=(150, 124, 92), w=1)
if VAR in ('A', 'C'): pad(.28, .47)
if VAR == 'B': pad(.28, .47); pad(.53, .72)
if VAR == 'C':
    for u0, u1 in ((.17, .28), (.72, .83)):
        box(u0, u1, 1.03, 1.40)
        for zz in np.arange(1.10, 1.36, .035):          # perforated vents
            for uu in np.arange(u0 + .015, u1 - .01, .018):
                cx, cy = P(uu, vz(zz)); d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill=(70, 55, 40))
# back: a stitched yoke curve
for side in (0, 1):
    pts = [(side + (t - .5) * .44, vz(1.43 - .04 * math.cos(math.pi * (t - .5)) ** 2)) for t in [i / 24 for i in range(25)]]
    pts = [(u, v) for u, v in pts if 0 <= u <= 1]
    if len(pts) > 1 and VAR != 'B': seam(pts, 2)
img = img.filter(ImageFilter.GaussianBlur(.6)); img.save(OUT); print('saved', VAR)
