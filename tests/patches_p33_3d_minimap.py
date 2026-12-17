"""Minimap and compass follow the 3D view (17 Dec 2026, Cam: "Fix the map and compass so they work in the 3d game. They're stuck").
The minimap and compass were drawn from the 2D camera angle, which never turns in 3D, and centred on the game's tile, which
only changes a whole tile at a time. The 3D page now posts marlowe3dView {yaw,x,y} (camera heading and the player's exact
position in tiles) about 20 times a second while it changes; in 3D the minimap is drawn top-down, turned so up on the minimap
is where the 3D camera looks, centred on that position; clicks map back the same way.
  python3 tests/patches_p33_3d_minimap.py index.html 3d-test/template.html   (then python3 3d-test/build.py)"""
import sys
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
gi, pg = sys.argv[1], sys.argv[2]
g = open(gi).read()
g = rep(g, "function drawMini(){mctx.setTransform(1,0,0,1,0,0);",
 """/* p33: in 3D the minimap follows the 3D camera (marlowe3dView): top-down, the camera's heading up */
let K3V=null;const k3dMini=()=>!!(K3V&&scene==='world'&&!chap&&document.getElementById('k3dw'));
const MU=Math.hypot(HW,16);
function miniP(x,y){if(!k3dMini())return isoM(x,y);const c=Math.cos(K3V.yaw),s=Math.sin(K3V.yaw);return[(x*c-y*s)*MU,(x*s+y*c)*MU];}
function miniInv(X,Y){if(!k3dMini())return wsToWorldM(X,Y);const c=Math.cos(K3V.yaw),s=Math.sin(K3V.yaw);return[(X*c+Y*s)/MU,(-X*s+Y*c)/MU];}
function drawMini(){mctx.setTransform(1,0,0,1,0,0);""")
g = rep(g, " const pc=isoM(player.x,player.y),o=isoM(-XO,0),e1=isoM(1-XO,0),e2=isoM(-XO,1);mctx.imageSmoothingEnabled=false;",
           " const pc=k3dMini()?miniP(K3V.x,K3V.y):miniP(player.x,player.y),o=miniP(-XO,0),e1=miniP(1-XO,0),e2=miniP(-XO,1);mctx.imageSmoothingEnabled=false;")
g = rep(g, " const toM=(x,y)=>{const p=isoM(x,y);return[MCX+(p[0]-pc[0])*MS,MCY+(p[1]-pc[1])*MS];};",
           " const toM=(x,y)=>{const p=miniP(x,y);return[MCX+(p[0]-pc[0])*MS,MCY+(p[1]-pc[1])*MS];};")
g = rep(g, "const C=27,R=23,o=isoM(20,20),dir=(x,y)=>{const p=isoM(x,y),",
           "const C=27,R=23,o=miniP(20,20),dir=(x,y)=>{const p=miniP(x,y),")
g = rep(g, "mx=(e.clientX-r.left)/r.width*MW-MCX,my=(e.clientY-r.top)/r.height*MH-MCY,pc=isoM(player.x,player.y),w=wsToWorldM(pc[0]+mx/MS,pc[1]+my/MS);",
           "mx=(e.clientX-r.left)/r.width*MW-MCX,my=(e.clientY-r.top)/r.height*MH-MCY,pc=k3dMini()?miniP(K3V.x,K3V.y):miniP(player.x,player.y),w=miniInv(pc[0]+mx/MS,pc[1]+my/MS);")
g = rep(g, "addEventListener('message',e=>{const d=e.data;if(!d||!document.getElementById('k3dw'))return;\n",
           "addEventListener('message',e=>{const d=e.data;if(!d||!document.getElementById('k3dw'))return;\n if(d.marlowe3dView){const v=d.marlowe3dView;if(isFinite(+v.yaw)&&isFinite(+v.x)&&isFinite(+v.y))K3V={yaw:+v.yaw,x:+v.x,y:+v.y};}\n")
open(gi, 'w').write(g)
p = open(pg).read()
p = rep(p, "  if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);\n",
 """  if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);
  /* p33: the game's minimap and compass follow this view (camera heading, exact position in tiles) */
  if(model&&!CH.on&&now-VIEWP.t>50){const f=camera.getWorldDirection(VIEWP.v),yaw=Math.atan2(-f.x,-f.z),x=model.position.x/S,y=model.position.z/S;
    if(Math.abs(yaw-VIEWP.yaw)>.002||Math.abs(x-VIEWP.x)>.01||Math.abs(y-VIEWP.y)>.01){VIEWP.t=now;VIEWP.yaw=yaw;VIEWP.x=x;VIEWP.y=y;skPost({marlowe3dView:{yaw,x,y}});}}
""")
p = rep(p, "const cam={yaw:Math.PI*.75,pitch:.72,dist:13,ty:new THREE.Vector3()};",
           "const cam={yaw:Math.PI*.75,pitch:.72,dist:13,ty:new THREE.Vector3()};const VIEWP={t:0,yaw:9,x:0,y:0,v:new THREE.Vector3()};")
open(pg, 'w').write(p)
print('ok')
