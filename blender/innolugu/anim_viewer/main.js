// Innolugu's animations preview (18 Dec 2026). Designed by Claude, no reference.
// Melee: A backhand, B elbow, C two-handed smash (one every 4 ticks, 2.4 s, like the fight).
// At the rack: typing at random keys, turning his head to look at you (the page aims the head, like the game will);
// the wind-up for cybernetics (cyan/purple) and ranged (green): the servers glow, light surges up their fronts and a
// projectile leaves the top of the middle rack, arcs over him and hits you. Projectile styles A orb, B bolt, C data burst.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#17140f');sc.fog=new THREE.Fog('#17140f',9,20);
sc.add(new THREE.HemisphereLight('#c8c0b4','#3a3028',1.5));const dl=new THREE.DirectionalLight('#ffd9a8',1.6);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(32,1,.05,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1;ctl.maxDistance=12;ctl.maxPolarAngle=Math.PI*.52;
const floor=new THREE.Mesh(new THREE.PlaneGeometry(20,20),new THREE.MeshStandardMaterial({color:'#4a4138',roughness:1}));floor.rotation.x=-Math.PI/2;sc.add(floor);
const b64=s=>{const t=atob(s),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u.buffer;};
const ST={msg:'Loading Innolugu...',err:''};function status(){const e=document.getElementById('t');if(!e)return;e.textContent=ST.err?('Problem: '+ST.err):(I?TITLE():ST.msg);e.style.color=ST.err?'#ff8a7a':'';}
function fail(where,e){ST.err=where+': '+(e&&e.message||e);status();console.error(where,e);}
addEventListener('error',e=>fail('script',e.error||e.message));addEventListener('unhandledrejection',e=>fail('script',e.reason));
// ---- "you": a plain stand-in figure
const you=new THREE.Group();const YM=new THREE.MeshStandardMaterial({color:'#7d8490',roughness:1});
const yb=new THREE.Mesh(new THREE.CapsuleGeometry(.2,.95,4,12),YM);yb.position.y=.75;you.add(yb);const yh=new THREE.Mesh(new THREE.SphereGeometry(.12,16,12),YM);yh.position.y=1.62;you.add(yh);sc.add(you);
const ylab=(()=>{const c=document.createElement('canvas');c.width=128;c.height=48;const x=c.getContext('2d');x.font='bold 28px system-ui';x.fillStyle='#fff';x.textAlign='center';x.fillText('You',64,34);
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),depthTest:false}));s.scale.set(.5,.19,1);s.position.y=2.0;you.add(s);return s;})();
// ---- glow textures
function radial(stops){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);for(const [a,b] of stops)g.addColorStop(a,b);x.fillStyle=g;x.fillRect(0,0,64,64);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;}
const TX=radial([[0,'rgba(255,255,255,1)'],[.25,'rgba(255,255,255,.6)'],[.6,'rgba(255,255,255,.14)'],[1,'rgba(255,255,255,0)']]);
const spr=(col,s,op=1)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:TX,color:col,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:op}));m.scale.setScalar(s);return m;};
const COLS={c:['#38e8ff','#b24bff'],r:['#58ff86','#1fb04c']};
// ---- Innolugu and the rack
let I=null,mx=null,A={},cur=null,bones={},rack=null,rackM=[],glowPlane=null,surge=null,rackLight=null;
const RACK_D=.53;   // rack front .46 m (model) x 1.15 in front of him
const S={mode:'melee',melee:'A',atk:'alt',fx:'pick',wind:'type',pos:'behind',slow:false};
const POS={left:[-2.2,0,1.6],behind:[-.6,0,3.0],right:[2.3,0,1.9]};
function play(n,fade=.15,once=false){const a=A[n];if(!a)return;if(cur===a&&!once)return;a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat);a.clampWhenFinished=true;a.enabled=true;a.setEffectiveWeight(1);
  if(cur&&cur!==a)a.crossFadeFrom(cur,fade,false);a.play();cur=a;}
new GLTFLoader().parse(b64(INNO),'',g=>{I=g.scene;I.scale.setScalar(1.15);sc.add(I);
  I.traverse(o=>{if(o.isMesh){o.frustumCulled=false;const ms=Array.isArray(o.material)?o.material:[o.material];for(const m of ms){m.roughness=1;m.metalness=0;}}if(o.isBone)bones[o.name]=o;});
  mx=new THREE.AnimationMixer(I);for(const c of g.animations)A[c.name]=mx.clipAction(c);
  mx.addEventListener('finished',e=>{if(S.mode==='melee')play('Relaxed',.2);else play('Inno_RackLoop',.2);});setMode(S.mode);},e=>fail('his model',e));
new GLTFLoader().parse(b64(RACK),'',g=>{rack=g.scene;rack.visible=false;sc.add(rack);
  rack.traverse(m=>{if(m.isMesh){const ms=Array.isArray(m.material)?m.material:[m.material];for(const q of ms){q.roughness=1;q.metalness=0;if(q.emissiveMap){q.emissiveMap.colorSpace=THREE.SRGBColorSpace;q.emissive.set('#ffffff');q.userData.id=rackM.length;rackM.push(q);}}}});
  // the whole front glows; a band of light surges up it; a light spills onto the floor and his back
  glowPlane=new THREE.Mesh(new THREE.PlaneGeometry(1.76,2.0),new THREE.MeshBasicMaterial({color:'#38e8ff',blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}));glowPlane.position.set(0,1.03,.012);rack.add(glowPlane);
  const sg=new THREE.CanvasTexture((()=>{const c=document.createElement('canvas');c.width=8;c.height=64;const x=c.getContext('2d'),gr=x.createLinearGradient(0,0,0,64);gr.addColorStop(0,'rgba(255,255,255,0)');gr.addColorStop(.5,'rgba(255,255,255,1)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,8,64);return c;})());
  surge=new THREE.Mesh(new THREE.PlaneGeometry(1.8,.32),new THREE.MeshBasicMaterial({map:sg,color:'#38e8ff',blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0}));surge.position.set(0,.3,.02);rack.add(surge);
  rackLight=new THREE.PointLight('#38e8ff',0,6,2);rackLight.position.set(0,1.4,.5);rack.add(rackLight);if(I&&S.mode==='rack')setMode('rack');},e=>fail('the rack',e));
// ---- head turn toward you (chest, neck, head share the turn, up to 110 degrees)
const LK={w:0,want:0,keep:[]};
function lookRestore(){for(const [b,q] of LK.keep)b.quaternion.copy(q);LK.keep=[];}   // three only writes changed values, so put the clip pose back first
const _q=new THREE.Quaternion(),_p=new THREE.Quaternion(),_v=new THREE.Vector3(),_h=new THREE.Vector3(),UP=new THREE.Vector3(0,1,0);
function lookAtYou(dt){LK.w+=(LK.want-LK.w)*Math.min(1,dt*4.5);if(LK.w<.003||!bones.head)return;I.updateMatrixWorld(true);
  bones.head.getWorldPosition(_h);_v.copy(you.position).setY(_h.y).sub(_h);const fw=new THREE.Vector3(0,0,1).applyQuaternion(I.quaternion);
  let ang=Math.atan2(_v.x,_v.z)-Math.atan2(fw.x,fw.z);ang=Math.atan2(Math.sin(ang),Math.cos(ang));const lim=1.92;ang=Math.max(-lim,Math.min(lim,ang));
  for(const [n,s] of [['chest',.22],['neck',.33],['head',.45]]){const b=bones[n];if(!b)continue;LK.keep.push([b,b.quaternion.clone()]);b.parent.getWorldQuaternion(_p);
    _q.setFromAxisAngle(UP,ang*s*LK.w);const d=_p.clone().invert().multiply(_q).multiply(_p);b.quaternion.premultiply(d);b.updateMatrixWorld(true);}}
// ---- the attack: glow, surges, projectile, hit
const FX={t:-1,k:'c',parts:[],grp:new THREE.Group()};sc.add(FX.grp);
const WIND=1.2,LAUNCH=.72,FLY=.48;
function rackTop(){return new THREE.Vector3(0,2.02,-RACK_D+.06);}
function bez(a,c,b,t){return new THREE.Vector3().copy(a).multiplyScalar((1-t)*(1-t)).addScaledVector(c,2*(1-t)*t).addScaledVector(b,t*t);}
function path(){const a=rackTop(),b=you.position.clone().setY(1.25),c=a.clone().lerp(b,.5);c.y=Math.max(a.y,b.y)+.9;return [a,c,b];}
function clearFx(){for(const o of [...FX.grp.children])FX.grp.remove(o);FX.parts=[];}
function startAtk(k){FX.t=0;FX.k=k;clearFx();const [c1,c2]=COLS[k];FX.st=S.fx==='pick'?(k==='r'?'B':'C'):S.fx;
  if(S.wind==='slam')play('Inno_RackPress',.15,true);
  if(FX.st==='A'){FX.core=spr('#ffffff',.16);FX.h1=spr(c1,.42,.95);FX.h2=spr(c2,.7,.7);FX.trail=[];for(let i=0;i<12;i++){const s=spr(i%2?c2:c1,.3,0);FX.trail.push(s);FX.grp.add(s);}FX.grp.add(FX.h2,FX.h1,FX.core);}
  if(FX.st==='B'){const n=16;FX.line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({length:n},()=>new THREE.Vector3())),new THREE.LineBasicMaterial({color:'#ffffff',blending:THREE.AdditiveBlending,transparent:true}));
    FX.line2=new THREE.Line(FX.line.geometry.clone(),new THREE.LineBasicMaterial({color:c1,blending:THREE.AdditiveBlending,transparent:true}));FX.beads=[];for(let i=0;i<n;i++){const s=spr(i%3?c1:c2,.16,.8);FX.beads.push(s);FX.grp.add(s);}
    FX.head=spr(c1,.5);FX.head2=spr(c2,.8,.6);FX.grp.add(FX.line,FX.line2,FX.head,FX.head2);}
  if(FX.st==='C'){FX.cubes=[];for(let i=0;i<16;i++){const m=new THREE.Mesh(new THREE.BoxGeometry(.055,.055,.055),new THREE.MeshBasicMaterial({color:i%2?c2:c1}));m.userData={o:i*.028,dx:(Math.random()-.5)*.35,dy:(Math.random()-.5)*.3,rs:new THREE.Vector3(Math.random(),Math.random(),Math.random()).multiplyScalar(12)};
      const s=spr(i%2?c2:c1,.2,.7);m.add(s);FX.cubes.push(m);FX.grp.add(m);}}
  FX.hit=spr(c1,.1,0);FX.hit2=spr(c2,.1,0);FX.grp.add(FX.hit,FX.hit2);}
const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
function fxFrame(dt,now){if(!rack)return;const on=FX.t>=0;const [c1,c2]=COLS[FX.k];
  for(const q of rackM)q.emissiveIntensity=.55+.45*Math.sin(now*.011+q.userData.id)*Math.sin(now*.0037);
  if(!on){glowPlane.material.opacity=0;surge.material.opacity=0;rackLight.intensity=0;for(const q of rackM)q.emissive.set('#ffffff');return;}
  FX.t+=dt;const t=FX.t;
  // glow builds over the wind-up, flares at the launch, dies after
  const g=t<LAUNCH?sm(0,LAUNCH,t):Math.max(0,1-(t-LAUNCH)/.7);const flare=Math.max(0,1-Math.abs(t-LAUNCH)/.12);
  const ec=new THREE.Color(c1).lerp(new THREE.Color(c2),.5+.5*Math.sin(now*.02));for(const q of rackM){q.emissive.copy(new THREE.Color('#fff').lerp(ec,Math.min(1,g*1.5)));q.emissiveIntensity=1+2.5*g+3*flare;}
  glowPlane.material.color.copy(ec);glowPlane.material.opacity=.22*g+.35*flare+.05*g*Math.sin(now*.05);
  rackLight.color.copy(ec);rackLight.intensity=5*g+10*flare;
  // two surges up the front before the launch
  const su=[[.1,.42],[.38,LAUNCH]].map(([a,b])=>t>=a&&t<=b?(t-a)/(b-a):-1).find(u=>u>=0);
  if(su!==undefined){surge.position.y=.15+su*1.9;surge.material.opacity=Math.sin(su*Math.PI)*1.1;surge.material.color.set(su<.5?c1:c2);}else surge.material.opacity=0;
  // projectile
  const [a,c,b]=path();const u=(t-LAUNCH)/FLY;
  if(FX.st==='A'){const vis=u>=0&&u<=1;for(const o of [FX.core,FX.h1,FX.h2])o.visible=vis;
    if(vis){const p=bez(a,c,b,u);for(const o of [FX.core,FX.h1,FX.h2])o.position.copy(p);FX.h2.material.rotation=now*.01;FX.h1.scale.setScalar(.42*(1+.15*Math.sin(now*.05)));
      FX.trail.forEach((s,i)=>{const uu=u-(i+1)*.028;s.visible=uu>0;if(uu>0){s.position.copy(bez(a,c,b,uu));s.material.opacity=.75*(1-i/12);s.scale.setScalar(.3*(1-i/14));}});}
    else FX.trail.forEach(s=>s.visible=false);}
  if(FX.st==='B'){const vis=u>=0&&u<=1.12;FX.line.visible=FX.line2.visible=FX.head.visible=FX.head2.visible=vis;FX.beads.forEach(s=>s.visible=vis);
    if(vis){const n=FX.beads.length,uh=Math.min(1,u),ut=Math.max(0,u-.45),P=FX.line.geometry.attributes.position,P2=FX.line2.geometry.attributes.position;
      for(let i=0;i<n;i++){const v=bez(a,c,b,ut+(uh-ut)*i/(n-1));if(i&&i<n-1)v.add(new THREE.Vector3((Math.random()-.5)*.13,(Math.random()-.5)*.13,(Math.random()-.5)*.13));P.setXYZ(i,v.x,v.y,v.z);P2.setXYZ(i,v.x+.01,v.y-.01,v.z);FX.beads[i].position.copy(v);FX.beads[i].material.opacity=.3+.6*Math.random();}
      P.needsUpdate=P2.needsUpdate=true;const hp=bez(a,c,b,uh);FX.head.position.copy(hp);FX.head2.position.copy(hp);const fade=u>1?1-(u-1)/.12:1;FX.line.material.opacity=FX.line2.material.opacity=fade;}}
  if(FX.st==='C'){for(const m of FX.cubes){const d=m.userData,uu=u-d.o;m.visible=uu>=0&&uu<=1;if(!m.visible)continue;const p=bez(a,c,b,uu),spread=Math.sin(uu*Math.PI);
      m.position.copy(p).add(new THREE.Vector3(d.dx*spread,d.dy*spread,d.dx*.5*spread));m.rotation.set(now*.001*d.rs.x,now*.001*d.rs.y,now*.001*d.rs.z);}}
  // the hit on you
  const hu=(t-LAUNCH-FLY)/.35;FX.hit.visible=FX.hit2.visible=hu>=0&&hu<=1;
  if(hu>=0&&hu<=1){const p=b.clone();FX.hit.position.copy(p);FX.hit2.position.copy(p);FX.hit.scale.setScalar(.3+1.0*hu);FX.hit2.scale.setScalar(.5+1.6*hu);FX.hit.material.opacity=1-hu;FX.hit2.material.opacity=.8*(1-hu);
    YM.emissive.set(c1);YM.emissiveIntensity=.8*(1-hu);}else YM.emissiveIntensity=0;
  // look: at the rack during the wind-up, then follows the shot to you
  if(t>2.4){FX.t=-1;clearFx();}}
// ---- modes
let clock=0,next=0,alt=0;
function setMode(m){S.mode=m;if(!I){ui();return;}clearFx();FX.t=-1;FX.mh=0;YM.emissiveIntensity=0;
  if(m==='melee'){I.position.set(0,0,0);I.rotation.y=0;you.position.set(0,0,1.25);you.rotation.y=Math.PI;if(rack)rack.visible=false;play('Relaxed',.1);LK.want=0;
    ctl.target.set(0,1.1,.6);cam.position.set(3.6,1.9,2.4);}
  else{I.position.set(0,0,0);I.rotation.y=Math.PI;if(rack){rack.visible=true;rack.position.set(0,0,-RACK_D-.005);}you.position.set(...POS[S.pos]);you.lookAt(0,0,0);play('Inno_RackLoop',.1);
    ctl.target.set(-.3,1.1,1.3);cam.position.set(4.6,3.0,7.6);}
  ctl.update();next=clock+.8;ui();}
function tick(){if(!I)return;
  if(S.mode==='melee'){if(clock>=next){next=clock+2.4;play('Inno_Melee'+S.melee,.08,true);FX.mh=clock+({A:.5,B:.5,C:.62})[S.melee];}
    if(FX.mh&&clock>=FX.mh){FX.mh=0;YM.emissive.set('#c03020');YM.emissiveIntensity=1;}if(!FX.mh&&YM.emissiveIntensity>0&&FX.t<0)YM.emissiveIntensity=Math.max(0,YM.emissiveIntensity-.05);return;}
  // at the rack: an attack every 2.4 s (2 ticks of wind-up, then the shot), looking back at you between
  if(S.atk!=='none'&&clock>=next){next=clock+2.4;const k=S.atk==='alt'?(alt^=1)?'c':'r':S.atk;startAtk(k);}
  if(S.atk==='none'&&clock>=next)next=clock+2.4;
  const ph=(clock%4.4);let want=ph>2.6?1:0;
  if(FX.t>=0)want=FX.t<LAUNCH+.05?0:FX.t<2.1?1:0;LK.want=want;}
// ---- UI
const NAMES={A:'A: backhand (straight arm)',B:'B: elbow',C:'C: two-handed smash'};
const TITLE=()=>S.mode==='melee'?'Innolugu\'s melee, '+NAMES[S.melee]+' (one every 4 ticks). Drag to turn the camera.':'At his racks: typing, looking back at you; cybernetics glows cyan/purple, ranged green. Drag to turn.';
function btn(row,txt,on,fn){const b=document.createElement('button');b.textContent=txt;b.className=on?'on':'';b.onclick=fn;row.append(b);}
function row(lab){const d=document.createElement('div');d.className='row';if(lab){const s=document.createElement('span');s.className='lab';s.textContent=lab;d.append(s);}document.getElementById('ui').append(d);return d;}
function ui(){const u=document.getElementById('ui');u.innerHTML='';let R=row('Show');
  btn(R,'Melee',S.mode==='melee',()=>setMode('melee'));btn(R,'At the rack (80%)',S.mode==='rack',()=>setMode('rack'));btn(R,S.slow?'Slow motion: on':'Slow motion: off',S.slow,()=>{S.slow=!S.slow;ui();});
  if(S.mode==='melee'){R=row('Melee');for(const k of 'ABC')btn(R,NAMES[k],S.melee===k,()=>{S.melee=k;next=clock+.3;ui();});}
  else{R=row('Attack');for(const [k,t] of [['alt','Alternate (like the fight)'],['c','Cybernetics'],['r','Ranged'],['none','Typing only']])btn(R,t,S.atk===k,()=>{S.atk=k;next=clock+.4;ui();});
    R=row('Projectile');for(const [k,t] of [['pick','Your picks: ranged bolt, cybernetics data burst'],['A','A: orb'],['B','B: bolt'],['C','C: data burst']])btn(R,t,S.fx===k,()=>{S.fx=k;ui();});
    R=row('Wind-up');btn(R,'Slams a key',S.wind==='slam',()=>{S.wind='slam';ui();});btn(R,'Keeps typing',S.wind==='type',()=>{S.wind='type';ui();});
    R=row('You stand');for(const k of ['left','behind','right'])btn(R,k[0].toUpperCase()+k.slice(1),S.pos===k,()=>{S.pos=k;you.position.set(...POS[k]);you.lookAt(0,0,0);ui();});}
  status();}
ui();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
const C=new THREE.Clock();
let bad=0;r.setAnimationLoop(()=>{if(window.__iaPause){C.getDelta();return;}let dt=Math.min(.05,C.getDelta());if(S.slow)dt*=.35;clock+=dt;const now=clock*1000;
  try{tick();lookRestore();if(mx)mx.update(dt);if(I)lookAtYou(dt);fxFrame(dt,now);}catch(e){if(!bad++)fail('frame',e);}ctl.update();r.render(sc,cam);});
window.__ia={S,setMode,FX,get clock(){return clock},set clock(v){clock=v},startAtk,A,bones,LK,step:(dt)=>{clock+=dt;tick();lookRestore();if(mx)mx.update(dt);if(I)lookAtYou(dt);fxFrame(dt,clock*1000);r.render(sc,cam);},cam,ctl,you};
