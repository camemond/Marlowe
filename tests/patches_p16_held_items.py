"""Held items in 3D (12 Dec 2026, Cam approved all 19 item models: "Items look good").
The player glb gets Held_* objects from models/Marlowe held items.blend (blender/held_items.py ... all game blend;
blender/export3d.py puts each on its hand or head bone at the grip it has in the approved key pose).
The page shows:
  the weapon you hold: bat, pipe, rebar club, hand wraps (brass knuckles were already in);
  thrown items (bottle, brick, railroad spike, throwing knife) in the right hand until the throw lets go;
  the slingshot or wrist-rocket in the left fist, with bands to the pouch; the pouch and your ammo go to the right
    hand from the draw (frame 9) to the release (frame 27), and the ammo flies;
  thrown items fly as themselves (the old coloured ball stays for anything without a model);
  the rod (with its tip for the line) and the hand line spool while fishing, the new float on the water;
  torch and hood while welding; the opened-out pick and tension pin while picking.
Hand bones squeeze into a fist in some actions; the page cancels that on the items so they keep their shape.
The game now also sends your ammo slot to the 3D page. No animation and no save changes.
Run: python3 -I tests/patches_p16_held_items.py   then   python3 3d-test/build.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
G=os.path.join(R,'index.html');T=os.path.join(R,'3d-test','template.html')
# the game: send the ammo slot too
rep(G,"function eq3d(){const o={};for(const k of['head','body','legs','hands','weapon'])",
      "function eq3d(){const o={};for(const k of['head','body','legs','hands','weapon','ammo'])")
# hand wraps: a skinned item like the knuckles
rep(T,"lgloves:['Gloves_marksman'],knuckles:['Brass_knuckles'],","lgloves:['Gloves_marksman'],knuckles:['Brass_knuckles'],wraps:['Held_wraps'],")
# NPCs share the player model: no held items on them
rep(T,"    n.traverse(o=>{if(EXTRA_TOP.has(o.name)){o.visible=false;return;}",
      "    n.traverse(o=>{if(EXTRA_TOP.has(o.name)||o.name.startsWith('Held_')){o.visible=false;return;}")
rep(T,"  document.getElementById('load').remove();placePlayer();\n},e=>",
      "  heldSetup();document.getElementById('load').remove();placePlayer();\n},e=>")
# fishing and picking use the held models when they are in the glb (the plain shapes stay as a fallback)
rep(T,"  rod.visible=pins.visible=line.visible=flo.visible=false;return {hand,rod,tip,pins,line,flo,N};}",
      "  rod.visible=pins.visible=line.visible=flo.visible=false;\n"
      "  if(HELD.rod&&HELD.rod_tip&&HELD.pick&&HELD.tension&&HELD.float){const pk=HELD.pick,tn=HELD.tension;\n"
      "    return {hand,rod:HELD.rod,tip:HELD.rod_tip,pins:{set visible(v){pk.visible=tn.visible=v;}},line,flo:HELD.float,floY:-.03,N};}\n"
      "  return {hand,rod,tip,pins,line,flo,N};}")
rep(T,"  P.flo.position.copy(fp);","  P.flo.position.copy(fp);if(P.floY)P.flo.position.y+=P.floY;")
# thrown items and slingshot ammo fly as themselves
rep(T,"const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+(k==='sling'?1080:460),d:k==='sling'?220:300}:null;",
      "const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+(k==='sling'?1080:460),d:k==='sling'?220:300,sl:k==='sling'}:null;")
rep(T,"        x.m=new THREE.Mesh(new THREE.SphereGeometry(.06,10,8),new THREE.MeshStandardMaterial({color:x.col,roughness:.5}));x.m.castShadow=true;scene.add(x.m);FT.n.proj++;}",
      "        x.m=heldProj(x.sl)||new THREE.Mesh(new THREE.SphereGeometry(.06,10,8),new THREE.MeshStandardMaterial({color:x.col,roughness:.5}));x.m.castShadow=true;scene.add(x.m);FT.n.proj++;}")
rep(T,"x.m.position.lerpVectors(x.p0,to,k);x.m.position.y+=Math.sin(k*Math.PI)*.5;",
      "x.m.position.lerpVectors(x.p0,to,k);x.m.position.y+=Math.sin(k*Math.PI)*.5;if(x.m.userData.spin)x.m.rotation.z-=dt*(x.sl?0:16);")
rep(T,"skFrame(dt,now);ftFrame(dt,now);","skFrame(dt,now);heldFrame();ftFrame(dt,now);")
HELD_JS=r"""/* ------------------------------------------------------------------ held items (12 Dec 2026)
   Cam approved all 19 item models. Each Held_* node sits on its hand or head bone at the grip from the approved key pose
   (blender/held_items.py). Shown: the weapon you hold, a thrown item until the throw lets go (frame 11), the slingshot or
   wrist-rocket in the left fist with its bands, the pouch and ammo in the right hand from the draw (frame 9) to the release
   (frame 27), torch and hood while welding, the hand line spool while fishing with a line. The rod, float and pins are run
   by skFrame. The hands squeeze into a fist in some actions: that squeeze is taken off the items so they keep their shape. */
const HELD={},HELD_BONE=[],HELD_M=new THREE.Matrix4(),HELD_Q=new THREE.Quaternion(),HELD_V=new THREE.Vector3(),HELD_V2=new THREE.Vector3(),HELD_V3=new THREE.Vector3(),HELD_X=new THREE.Vector3(1,0,0);
const HELD_HAND=new Set(['bat','pipe','rebar','bottle','brick','rspike','tknife']),HELD_THROWN=new Set(['bottle','brick','rspike','tknife']);
const HELD_SET=['bat','pipe','rebar','bottle','brick','rspike','tknife','slingshot','rocket','washers','nuts','bearings','torch','hood','spool'];
let HELD_WS=1;
function heldSetup(){const all=[];model.traverse(o=>{if(o.name.startsWith('Held_')&&!(o.parent&&o.parent.name.startsWith('Held_')))all.push(o);});
  for(const o of all){const k=o.name.slice(5);HELD[k]=o;if(k==='wraps')continue;o.visible=false;
    if(o.parent&&o.parent.isBone){o.userData.m0=o.matrix.clone();o.matrixAutoUpdate=false;HELD_BONE.push(o);}}
  model.updateMatrixWorld(true);HELD_WS=HELD.float&&HELD.float.parent?HELD.float.parent.getWorldScale(HELD_V).x:1;
  for(const k of ['band_slingshot','band_rocket','pouch_slingshot','pouch_rocket','float']){const o=HELD[k];if(!o)continue;scene.add(o);o.position.set(0,0,0);o.quaternion.identity();o.scale.setScalar(HELD_WS);
    if(k!=='float')o.matrixAutoUpdate=false;}
  for(const k of ['slingshot','rocket'])if(HELD['band_'+k]){const b=HELD['band_'+k].clone();scene.add(b);HELD['band2_'+k]=b;}}
function heldFrame(){if(!model||!HELD_BONE.length)return;
  for(const o of HELD_BONE){const s=o.parent.scale;o.matrix.copy(o.userData.m0);if(s.x!==1||s.y!==1||s.z!==1)o.matrix.premultiply(HELD_M.makeScale(1/s.x,1/s.y,1/s.z));o.matrixWorldNeedsUpdate=true;}
  const w=EQ.weapon||null,clip=cur?cur.getClip().name:'',t=cur?cur.time:0,mv=player.moving||player.path.length>0;
  const sk=!!(SK.kind||doing&&/^(fish|fishline|weld|pick|pickend)$/.test(doing.k)),vis={};
  if(!sk&&HELD_HAND.has(w))vis[w]=!(HELD_THROWN.has(w)&&clip==='Throw'&&t>=11/24);
  const fr=!sk&&(w==='slingshot'||w==='rocket')&&HELD[w]?w:null,draw=!!fr&&clip==='Slingshot'&&t>=8/24&&t<26/24;
  if(fr){vis[fr]=1;const am=EQ.ammo;if(draw&&am&&(am!=='bearings'||fr==='rocket'))vis[am]=1;}
  vis.torch=vis.hood=!mv&&!!doing&&doing.k==='weld';vis.spool=!mv&&SK.kind==='fishline';
  for(const k of HELD_SET)if(HELD[k])HELD[k].visible=!!vis[k];
  model.updateMatrixWorld(true);
  for(const k of ['slingshot','rocket']){const p=HELD['pouch_'+k],b1=HELD['band_'+k],b2=HELD['band2_'+k],on=fr===k;if(!p||!b1||!b2)continue;
    p.visible=b1.visible=b2.visible=on;if(!on)continue;
    const src=draw?HELD.pinch:HELD[k+'_rest'];if(!src)continue;p.matrix.copy(src.matrixWorld);p.matrixWorldNeedsUpdate=true;
    const side=HELD_V3.setFromMatrixColumn(src.matrixWorld,0);
    for(const [b,tip,sg] of [[b1,HELD[k+'_tip1'],1],[b2,HELD[k+'_tip2'],-1]]){if(!tip)continue;
      const a=tip.getWorldPosition(HELD_V),e=HELD_V2.setFromMatrixPosition(src.matrixWorld).addScaledVector(side,sg*.014),len=e.distanceTo(a)/HELD_WS;
      HELD_Q.setFromUnitVectors(HELD_X,e.sub(a).normalize());b.matrix.compose(a,HELD_Q,e.set(len*HELD_WS,HELD_WS,HELD_WS));b.matrixWorldNeedsUpdate=true;}}}
/* a thrown item or slingshot ammo in flight: a copy of the held model (ammo twice its size so you can follow it) */
function heldProj(sl){const id=sl?EQ.ammo:EQ.weapon,b=id&&HELD[id];if(!b||!(sl||HELD_THROWN.has(id)))return null;
  const m=b.clone(true);m.matrixAutoUpdate=true;m.position.set(0,0,0);m.quaternion.setFromRotationMatrix(model.matrixWorld);m.scale.setScalar(HELD_WS*(sl?2:1));
  m.traverse(o=>{o.visible=true;if(o.isMesh)o.castShadow=true;});m.userData.spin=1;return m;}
"""
rep(T,"/* ------------------------------------------------------------------ camera controls */",HELD_JS+"\n/* ------------------------------------------------------------------ camera controls */")
print('ok')
