# Builds the melee swing + idle holds preview page from the repo's mk_test.py: same scene, plus Hold, Swing, Punch (to
# compare), Replay, Slow, camera-angle buttons and one button per approved held item (19). Items sit on their bone at their
# approved grips and the fist squeeze is taken off them each frame, as the game's heldFrame does; the slingshot band, the rod's
# line and the float are placed by the page.
# Usage: python3 -I mk_swing.py <mk_test.py> <preview glb> <build dir with three@0.160.0+esbuild> <out html>
import sys
SRC=open(sys.argv[1]).read();GLB=sys.argv[2];BDIR=sys.argv[3];OUTF=sys.argv[4]
s=SRC.replace("/home/claude/work/blender/kit/Marlowe player relaxed.glb",GLB).replace("/home/claude/work/blender/web/b",BDIR).replace("/home/claude/out/Marlowe 3D test.html",OUTF)
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
ITEMS=[('bat','Bat'),('pipe','Pipe'),('rebar','Rebar'),('wraps','Wraps'),('slingshot','Slingshot'),('rocket','Wrist-rocket'),('washers','Washers'),('nuts','Nuts'),('bearings','Bearings'),
 ('bottle','Bottle'),('brick','Brick'),('rspike','Spike'),('tknife','Knife'),('rod','Rod'),('handline','Hand line'),('float','Float'),('torch','Torch'),('hood','Hood'),('bpins','Bobby pins')]
IB=''.join(f'<button id="i_{k}">{n}</button>' for k,n in ITEMS)
rep('<button id="jog">Jog</button>','<button id="jog">Jog</button><button id="hold">Hold</button><button id="swing">Swing</button><button id="punch">Punch</button><button id="replay">Replay</button><button id="slow">Slow</button><button id="vfront">Front</button><button id="vside">Side</button><button id="vback">Back</button><button id="vq">3/4</button><button id="vnear">Close</button></div><div id="items">'+IB)
rep('#info{position:fixed;left:10px;bottom:10px;opacity:.75}','#info{position:fixed;left:10px;bottom:10px;opacity:.75}#items{position:fixed;left:10px;right:10px;bottom:64px;display:flex;gap:5px;flex-wrap:wrap}#items button{padding:5px 8px;font-size:12px}button:disabled{opacity:.35}')
rep('<title>Marlowe 3D test</title>','<title>Marlowe melee swing and holds preview</title>')
rep("const SPEED={Relaxed:0,Walk:1.45,Jog:2.6};","const SPEED=new Proxy({Relaxed:0,Walk:1.45,Jog:2.6},{get:(o,k)=>o[k]||0});let PT=0,TS=1;const ONE=m=>m==='Swing'||m==='Punch';")
BT="['idle','Relaxed'],['walk','Walk'],['jog','Jog'],['swing','Swing'],['punch','Punch']"
rep("for(const[id,n]of[['idle','Relaxed'],['walk','Walk'],['jog','Jog']])document.getElementById(id).classList.toggle('on',n===m);",
    "for(const[id,n]of["+BT+"])document.getElementById(id).classList.toggle('on',n===m);document.getElementById('hold').classList.toggle('on',m.startsWith('Hold_'));")
rep("const a=CL[m];if(!a)return;","const a=CL[m];if(!a)return;if(ONE(m)){a.setLoop(THREE.LoopOnce,1);a.clampWhenFinished=true;PT=0;}")
rep("for(const[id,n]of[['idle','Relaxed'],['walk','Walk'],['jog','Jog']])document.getElementById(id).onclick=()=>setMode(n);",
    "for(const[id,n]of["+BT+"])document.getElementById(id).onclick=()=>setMode(n);document.getElementById('hold').onclick=()=>setMode('Hold_'+ITEM);")
WJS='''const SHOW={bat:['bat'],pipe:['pipe'],rebar:['rebar'],wraps:['wraps'],slingshot:['slingshot'],rocket:['rocket'],washers:['slingshot','washers'],nuts:['slingshot','nuts'],bearings:['rocket','bearings'],
  bottle:['bottle'],brick:['brick'],rspike:['rspike'],tknife:['tknife'],rod:['rod','float'],handline:['spool'],float:['float'],torch:['torch'],hood:['hood'],bpins:['pick','tension']};
const MELEE=new Set(['bat','pipe','rebar']);const H={},HB=[];let ITEM='bat',WS=1;const _m=new THREE.Matrix4(),_v=new THREE.Vector3(),_v2=new THREE.Vector3(),_v3=new THREE.Vector3(),_q=new THREE.Quaternion(),XA=new THREE.Vector3(1,0,0);
const lineM=new THREE.MeshStandardMaterial({color:0xd8d0b8,roughness:.8});const rodLine=new THREE.Mesh(new THREE.CylinderGeometry(.0012,.0012,1,4),lineM);S.add(rodLine);rodLine.visible=false;
function setItem(k){ITEM=k;for(const[n]of ITEMS)document.getElementById('i_'+n).classList.toggle('on',n===k);document.getElementById('swing').disabled=!MELEE.has(k);
  if(mode&&(mode.startsWith('Hold_')||(mode==='Swing'&&!MELEE.has(k))))setMode('Hold_'+k);}
const ITEMS=%ITEMS%;for(const[n]of ITEMS)document.getElementById('i_'+n).onclick=()=>setItem(n);
function heldInit(){player.traverse(o=>{if(o.name.startsWith('Held_')&&!(o.parent&&o.parent.name.startsWith('Held_')))H[o.name.slice(5)]=o;});
  for(const k in H){const o=H[k];o.traverse(x=>{if(x.isMesh)x.castShadow=true;});if(o.parent&&o.parent.isBone){o.updateMatrix();o.userData.m0=o.matrix.clone();o.matrixAutoUpdate=false;HB.push(o);}}
  player.updateMatrixWorld(true);WS=H.float&&H.float.parent?H.float.parent.getWorldScale(_v).x:1;
  for(const k of['band_slingshot','band_rocket','pouch_slingshot','pouch_rocket','float']){const o=H[k];if(!o)continue;S.add(o);o.position.set(0,0,0);o.quaternion.identity();o.scale.setScalar(WS);o.matrixAutoUpdate=false;}
  for(const k of['slingshot','rocket'])if(H['band_'+k]){const b=H['band_'+k].clone();S.add(b);H['band2_'+k]=b;}}
window.__H=H;window.__setItem=k=>setItem(k);function heldStep(){if(!player||!HB.length)return;
  for(const o of HB){const sc=o.parent.scale;o.matrix.copy(o.userData.m0);if(sc.x!==1||sc.y!==1||sc.z!==1)o.matrix.premultiply(_m.makeScale(1/sc.x,1/sc.y,1/sc.z));o.matrixWorldNeedsUpdate=true;}
  const show=new Set(SHOW[ITEM]);for(const k in H)if(!/^(band|band2|pouch)_/.test(k)&&!/_(tip1|tip2|rest)$|^pinch$|^rod_tip$/.test(k))H[k].visible=show.has(k);
  player.updateMatrixWorld(true);
  for(const k of['slingshot','rocket']){const p=H['pouch_'+k],b1=H['band_'+k],b2=H['band2_'+k],on=show.has(k);if(!p||!b1||!b2)continue;p.visible=b1.visible=b2.visible=on;if(!on)continue;
    const src=H[k+'_rest'];p.matrix.copy(src.matrixWorld);p.matrixWorldNeedsUpdate=true;const side=_v3.setFromMatrixColumn(src.matrixWorld,0);
    for(const[b,tip,sg]of[[b1,H[k+'_tip1'],1],[b2,H[k+'_tip2'],-1]]){const a=tip.getWorldPosition(_v),e=_v2.setFromMatrixPosition(src.matrixWorld).addScaledVector(side,sg*.014),len=e.distanceTo(a)/WS;
      _q.setFromUnitVectors(XA,e.sub(a).normalize());b.matrix.compose(a,_q,e.set(len*WS,WS,WS));b.matrixWorldNeedsUpdate=true;}}
  const f=H.float;rodLine.visible=false;if(f&&show.has('float')){let p;
    if(ITEM==='rod'){const t=H.rod_tip.getWorldPosition(_v);p=_v2.copy(t).add(_v3.set(0,-.45*WS,0));rodLine.visible=true;rodLine.position.copy(t).add(p).multiplyScalar(.5);rodLine.scale.set(1,t.distanceTo(p),1);rodLine.quaternion.identity();p.y-=.0*WS;}
    else{p=H.pinch.getWorldPosition(_v2).add(_v3.set(0,-.012*WS,0));}
    f.matrix.compose(p,_q.identity(),_v.set(WS,WS,WS));f.matrixWorldNeedsUpdate=true;}}
'''.replace('%ITEMS%',repr([[k,n] for k,n in ITEMS]))
rep("let spin=false;","document.getElementById('slow').onclick=e=>{TS=TS===1?.25:1;e.target.classList.toggle('on',TS!==1);};\n"
    "const VIEW={vfront:[0,1.45,5.6],vside:[5.6,1.45,0],vback:[0,1.45,-5.6],vq:[3.6,3.1,5.2],vnear:[1.3,1.5,2.3]};for(const k in VIEW)document.getElementById(k).onclick=()=>{C.position.set(...VIEW[k]);O.target.set(0,k==='vnear'?1.05:.95,0);O.update();};\n"
    "document.getElementById('replay').onclick=()=>{if(!ONE(mode))setMode(MELEE.has(ITEM)?'Swing':'Punch');else{PT=0;cur.reset().play();}};\n"
    +WJS+"let spin=false;")
rep("CL={};for(const a of g.animations)","heldInit();\n  CL={};for(const a of g.animations)")
rep("setMode('Relaxed');","setItem('bat');setMode('Swing');")
rep("if(mixer&&!tp)mixer.update(dt);","if(ONE(mode)&&cur&&!tp){PT+=dt*TS;if(PT>2.6){PT=0;cur.reset().play();}}if(mixer&&!tp)mixer.update(dt*TS);heldStep();")
rep("Drag to turn the camera, scroll or pinch to zoom. Player: ","Pick an item along the bottom. Hold is how he stands holding it; Swing (bat, pipe, rebar) swings it every 2.6 seconds, Punch is the stand-in armed fights use now, to compare; Slow plays at quarter speed; Close zooms in on his hands. Drag to turn the camera, scroll or pinch to zoom. Player: ")
exec(s)
