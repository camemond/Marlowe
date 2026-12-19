"""p100 (Cam, 18 Dec): Nerve shield overheads sit above your health bar, like OSRS prayers.
The health bar is at model.y+2.28 (.12 tall); the icon (.42) now sits at a fixed height above it, following the head only sideways."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
rep("model.updateMatrixWorld();const h=OVH.head;if(h)h.getWorldPosition(OVH.spr.position);else OVH.spr.position.copy(model.position).y+=1.75;OVH.spr.position.y+=.62;}",
    "model.updateMatrixWorld();const h=OVH.head;if(h)h.getWorldPosition(OVH.spr.position);else OVH.spr.position.copy(model.position);OVH.spr.position.y=model.position.y+OVH.Y;}   /* p100: above the health bar (2.28), like OSRS */")
rep("const OVH={k:null,style:'C',spr:null,cv:null,drawn:''};", "const OVH={k:null,style:'C',spr:null,cv:null,drawn:'',Y:2.62};")
open(P, 'w', encoding='utf-8').write(s); print('p100 ok')
