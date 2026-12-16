"""Trying on clothes at Calloway Thrift and sitting in Lou's chair, in 3D (15 Dec 2026, Cam: "making a 3D environment
for that would be good ... Do the same for the barbershop. Show me previews"). Page side. Run after p22:
py -X utf8 tests/patches_p23_3d_look_page.py, then 3d-test/build.py.
marlowe3dTryOn {kind:'thrift'|'barber', turn} (null ends it): the page walks you to the spot (thrift: by Ida's tall mirror,
turned toward it; barber: upstairs, sat in the near red chair facing the mirrors), then frames you close up from the
front, a little to the left so the window on the right doesn't cover you. turn (0-3) turns you a quarter at a time.
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

P = "3d-test/template.html"
patch(P, [
    ("const CV={inno:null,",
     r"""/* ------------------------------------------------------------------ try-on and the barber's chair (15 Dec 2026, p23)
   marlowe3dTryOn {kind, turn}: walk to the spot, face it, close-up camera from the front with the player left of centre. */
const LK={on:false,d:null,save:null,sit:0};
function lkMsg(d){if(!d){if(LK.on){LK.on=false;Object.assign(cam,LK.save);if(LK.near!=null){camera.near=LK.near;camera.updateProjectionMatrix();LK.near=null;}if(LK.sit){doing=null;play('Relaxed');}LK.sit=0;player.fl=LK.fl0;f2Vis&&f2Vis();}return;}
  if(!LK.on){LK.on=true;LK.save={yaw:cam.yaw,pitch:cam.pitch,dist:cam.dist};LK.fl0=player.fl;player.path=[];player.target=null;if(marker)marker.visible=false;}
  LK.d=d;const b=d.kind==='barber';player.fl=b?1:0;player.x=b?14:15;player.y=b?35:36;if(typeof f2Vis==='function')f2Vis();}
function lkSpot(b,P){return b?new THREE.Vector3(14.5*S,F2+.08,35.5*S-.30):new THREE.Vector3((P.x??15.5)*S,tileH(15,36),(P.y??36.5)*S);}
function lkFrame(dt){const d=LK.d,P=d.p||{},b=d.kind==='barber',g=lkSpot(b,P),v=g.clone().sub(model.position);
  if(v.length()>2.5)model.position.copy(g);else model.position.add(v.multiplyScalar(Math.min(1,dt*6)));
  player.face=(P.face??(b?Math.PI:.5))+(d.turn||0)*Math.PI/2;   /* the frame loop turns the model toward player.face */
  if(b&&!LK.sit){LK.sit=1;doAct('sit');}if(!b&&!doing)play('Relaxed');
  const yaw=P.yaw??(b?Math.PI+.42:.5),k=Math.min(1,dt*3),c=Math.cos(yaw),s=Math.sin(yaw),off=innerWidth>innerHeight?.62:0;
  const tgt=model.position.clone().add(new THREE.Vector3(c*off,b?.78:1.0,-s*off));
  let dy=yaw-cam.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));cam.yaw+=dy*k;cam.pitch+=((P.pitch??(b?.2:.42))-cam.pitch)*k;cam.dist+=((P.dist??(b?2.5:3.6))-cam.dist)*k;cam.ty.lerp(tgt,k);
  if(LK.near==null)LK.near=camera.near;camera.near=Math.max(LK.near,cam.dist-1.05);camera.updateProjectionMatrix();}   /* cut away the wall, mirror counter or rack between the camera and you */
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dTryOn' in d)lkMsg(d.marlowe3dTryOn);});   /* marlowe3dLook is the game's look itself */
const CV={inno:null,"""),
    ("    if(CN.on)cnCam(dt);else cam.ty.lerp(",
     "    if(LK.on&&model)lkFrame(dt);else if(CN.on)cnCam(dt);else cam.ty.lerp("),
    ("function onTap(...a){if(CN.on)return;", "function onTap(...a){if(CN.on||LK.on)return;"),
    ("function openMenu(...a){if(CH.on||CN.on)return;", "function openMenu(...a){if(CH.on||CN.on||LK.on)return;"),
])
