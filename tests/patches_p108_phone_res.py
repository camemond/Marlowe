"""p108: phones draw the 3D view at 1.5x sharpness instead of 2x (Cam picked 1.5 from models/preview/dpr/dpr_*.png).
A phone is a touch-first screen (pointer: coarse); desktops keep min(devicePixelRatio, 2). The menus are the game's own HTML and stay sharp.
python -X utf8 tests/patches_p108_phone_res.py"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d-test', 'template.html')
s = open(P, encoding='utf8').read()
a = "renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(innerWidth,innerHeight);"
b = ("/* p108: phones (touch-first screens) draw at 1.5x, others at up to 2x */\n"
     "const PXR=(window.matchMedia&&matchMedia('(pointer: coarse)').matches)?1.5:2;window.__k3dpxr=PXR;\n"
     "renderer.setPixelRatio(Math.min(devicePixelRatio,PXR));renderer.setSize(innerWidth,innerHeight);")
assert s.count(a) == 1, a
s = s.replace(a, b)
open(P, 'w', encoding='utf8').write(s); print('p108 applied')
