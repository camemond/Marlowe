"""p64e (17 Dec 2026, Cam: "B heat fade"): the machete's icon re-rendered with the ground edge (blender/icons3d/icons64/machete.png)
replaces the p64d one. The model itself changes in player.glb (Held_machete from build_machete5.py, Tool_groundB_lo)."""
import base64, io, re
from PIL import Image
P = 'index.html'; h = open(P, encoding='utf-8').read()
b = io.BytesIO(); Image.open('blender/icons3d/icons64/machete.png').convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
new = '"machete":"data:image/png;base64,' + base64.b64encode(b.getvalue()).decode() + '"'
m = re.findall(r'"machete":"data:image/png;base64,[A-Za-z0-9+/=]+"', h); assert len(m) == 1
h = h.replace(m[0], new); open(P, 'w', encoding='utf-8').write(h); print('p64e ok')
