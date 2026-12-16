"""Texture for Lin's cook's cap: python3 tex_cookcap.py <out.png>. Designed by Claude from the 2D cook's white cap.
v 0-.05 inside edge, .05-.35 band (plain weave, two stitch lines), .36-.90 the tall wall (vertical pleats), .90-1 flat top."""
import sys, numpy as np
from PIL import Image
W = 256; rng = np.random.default_rng(7)
y, x = np.mgrid[0:W, 0:W]; u = x / W; v = 1 - y / W
c = np.full((W, W), .915) + rng.normal(0, .012, (W, W))
c -= .018 * ((x % 4 == 0) | (y % 4 == 0))                          # weave
band = v < .35
for vs in (.085, .315): c -= .16 * (np.abs(v - vs) < .006) * ((x // 3) % 2 == 0)   # stitching
c -= .05 * (np.abs(v - .35) < .012)                                 # seam where the crown is gathered into the band
pl = np.abs(np.sin(u * np.pi * 32))                                 # straight pleats up the wall
c -= np.where(~band & (v < .90), .13 * (1 - pl) ** 2, 0)
c -= .05 * (np.abs(v - .90) < .008)
c = np.clip(c, 0, 1)
rgb = np.stack([c * 1.0, c * .985, c * .95], -1)
Image.fromarray((rgb * 255).astype('uint8')).save(sys.argv[1]); print('saved', sys.argv[1])
