"""Hand wraps texture (14 Dec 2026): off-white cotton tape wound round the hand at a slant, each turn's edge a soft shadow line,
a little grime. Designed by Claude, no reference. u = angle round the arm, v = along the arm. Usage: python3 -I tex_wraps.py out.png"""
import sys, numpy as np
from PIL import Image, ImageFilter
S = 512; y, x = np.mgrid[0:S, 0:S] / S
rng = np.random.default_rng(3)
f = .92 + rng.normal(0, .02, (S, S))
t = (x * 1.0 + y * 4.2) % 1  # slanted turns: 4.2 turns along the wrap
f -= .22 * np.exp(-((t - .02) / .02) ** 2)   # the edge of each turn
f += .05 * np.sin(np.pi * t)
f -= .06 * np.clip(rng.normal(0, 1, (S // 16, S // 16)).repeat(16, 0).repeat(16, 1), 0, 2) / 2
C = np.array([236, 230, 216.])
Image.fromarray(np.clip(C * f[..., None], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).save(sys.argv[1]); print('saved')
