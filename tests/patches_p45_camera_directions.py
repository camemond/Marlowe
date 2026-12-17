"""p45 (17 Dec 2026, Cam's 2D removal plan step 6): keep the cutscene camera numbers
as plain directions for the 3D view, and drop the leftover 2D-picture camera.

The eased ang / pitch / zoom / camW values (and cine) still drive the 3D cutscene
camera through marlowe3dCine and marlowe3dChap, so they stay exactly as they were:
no visible change. Removed: the screen-space camera (camX/camY, the zoom transform
on the hidden #c canvas), the unused player screen position, and the unused
mouse/pick leftovers from the 2D click code (p43).
"""
import sys
P=sys.argv[1] if len(sys.argv)>1 else 'index.html'
h=open(P,encoding='utf-8').read()
def rep(a,b):
    global h
    n=h.count(a);assert n==1,(n,a[:80]);h=h.replace(a,b)
rep(" const c=iso(player.x,player.y);{const tg=cine?",
    " /* cutscene camera directions for the 3D view (marlowe3dCine / marlowe3dChap): where it looks (camW), turn (ang), tilt (pitch), zoom */\n {const tg=cine?")
rep("const cc=iso(camW.x,camW.y);camX=cc[0];camY=cc[1]-24*KH-(player.fl&&scene==='world'&&!cine?FLZ*KH:0);ctx.setTransform(DPR*zoom,0,0,DPR*zoom,DPR*(W/2-camX*zoom),DPR*(H/2-camY*zoom));","")
rep("let mouse={x:-1,y:-1,in:false,touch:false},pick=[],camX=0,camY=0;","")
open(P,'w',encoding='utf-8').write(h);print('p45 ok')
