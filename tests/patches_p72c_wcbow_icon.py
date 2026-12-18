"""p72c (18 Dec 2026): Cam picked A for the wired compound bow icon: the bow leaning left (rot [-20,-35,0]) with the
chip and copper bands drawn twice as big on the icon model only (Wired_cbow_x20), style Cd. Replaces p72b's wcbow icon."""
import base64, io, re
from PIL import Image
P = 'index.html'
h = open(P, encoding='utf-8').read()
b = io.BytesIO(); Image.open('blender/icons3d/icons64/wcbow.png').convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
new = '"wcbow":"data:image/png;base64,' + base64.b64encode(b.getvalue()).decode() + '"'
m = re.findall(r'"wcbow":"data:image/png;base64,[A-Za-z0-9+/=]+"', h)
assert len(m) == 1
h = h.replace(m[0], new)
open(P, 'w', encoding='utf-8').write(h); print('p72c ok')
