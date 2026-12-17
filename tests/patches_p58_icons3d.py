"""p58 (17 Dec 2026, Cam: "Yes", put all the 3D icons in the game). Every item's inventory icon becomes its 3D render
in style C (blender/icons3d/icons64/<id>.png, 64 px, shown at 32 css px). The pet turtle's icon follows its form
(pet_0..pet_9). The PNGs are cut to 256 colours to keep the file small. The old 2D icon code stays as the fallback.
The inventory slot no longer uses pixelated scaling, so the 64 px pictures shrink smoothly."""
import base64, io, json, os
from PIL import Image
P = 'index.html'
D = 'blender/icons3d/icons64'
h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:80]; return s.replace(a, b)
M = {}
for f in sorted(os.listdir(D)):
    if not f.endswith('.png'): continue
    b = io.BytesIO()
    Image.open(os.path.join(D, f)).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[f[:-4]] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
h = rep(h, ".slot img{width:32px;height:32px;image-rendering:pixelated;pointer-events:none}",
        ".slot img{width:32px;height:32px;image-rendering:auto;pointer-events:none}")
a = "ICON[id]=makeIcon(id);ICON[id].url=ICON[id].toDataURL();}\n"
h = rep(h, a, a + "/* p58: 3D icons (64 px, style C), drawn at 32 css px; old 2D icons stay where none exists */\n"
        "var ICON3D=" + json.dumps(M, separators=(',', ':')) + ";\n"
        "function icon3d(src){const c=document.createElement('canvas');c.width=c.height=64;c.url=src;const im=new Image();im.onload=()=>{c.getContext('2d').drawImage(im,0,0);};im.src=src;return c;}\n"
        "for(const id in ICON3D)if(ICON[id])ICON[id]=icon3d(ICON3D[id]);\n"
        "if(ICON3D.pet_0&&ICON.turtpet)ICON.turtpet=icon3d(ICON3D.pet_0);\n")
h = rep(h, "function petIcon(){const src=PETIMG[PET.form];",
        "function petIcon(){const s3=typeof ICON3D!=='undefined'&&ICON3D['pet_'+PET.form];if(s3&&ICON.turtpet){if(ICON.turtpet.url!==s3){ICON.turtpet=icon3d(s3);if(typeof renderInv==='function'){renderInv();if(bankOpen)renderBank();}}return;}const src=PETIMG[PET.form];")
open(P, 'w', encoding='utf-8').write(h); print('p58 ok', len(M), 'icons', sum(len(v) for v in M.values()) // 1024, 'KB')
