// Marlowe work motions viewer (15 Dec 2026): WorkLoop, PickUp, DigLoop, RummageLoop from blender/anims/work.py, with simple
// props: a counter with a cutting board, a crate on the floor (carried between the hands while he lifts it), a shovel laid
// along his hands, a bin. The game's arm set is laid on top, like in the game.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',8,18);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.1,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1.6;ctl.maxDistance=9;
ctl.maxPolarAngle=Math.PI*.55;ctl.target.set(0,.85,.2);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18,18),new THREE.MeshStandardMaterial({color:'#6f6c66',roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
const M=c=>new THREE.MeshStandardMaterial({color:c,roughness:.9,flatShading:true});
const box=(w,h,d,c,x,y,z,p=sc)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),M(c));m.position.set(x,y,z);p.add(m);return m;};
// props per motion
const P={WorkLoop:new THREE.Group(),PickUp:new THREE.Group(),DigLoop:new THREE.Group(),RummageLoop:new THREE.Group(),CookLoop:new THREE.Group(),SewLoop:new THREE.Group(),LowerLoop:new THREE.Group(),RetortLoop:new THREE.Group()};for(const k in P)sc.add(P[k]);
box(1.2,.88,.5,'#7a6a58',0,.44,.56,P.WorkLoop);box(.42,.025,.28,'#b08a5a',0,.895,.44,P.WorkLoop);box(.24,.03,.08,'#9aa4a8',-.02,.92,.44,P.WorkLoop);
const crate=box(.42,.26,.32,'#8a6a3e',0,.13,.36,P.PickUp);
box(1.1,.7,.62,'#3e5a4a',0,.35,.72,P.RummageLoop);box(1.0,.02,.52,'#1a1c1a',0,.705,.72,P.RummageLoop);
const hole=new THREE.Mesh(new THREE.PlaneGeometry(.9,1.6),new THREE.MeshBasicMaterial({color:'#2a1e14'}));hole.rotation.x=-Math.PI/2;hole.position.set(0,.005,1.15);P.DigLoop.add(hole);
const mound=new THREE.Mesh(new THREE.SphereGeometry(.45,10,6,0,Math.PI*2,0,Math.PI/2),M('#5a4430'));mound.scale.set(1,.5,1.3);mound.position.set(-.85,0,.6);P.DigLoop.add(mound);
box(1.0,.88,.55,'#4a4c50',0,.44,.58,P.CookLoop);box(.3,.05,.3,'#1e1e20',.02,.905,.46,P.CookLoop);const pan=new THREE.Mesh(new THREE.CylinderGeometry(.13,.11,.05,12),M('#2a2a2c'));pan.position.set(.02,.95,.46);P.CookLoop.add(pan);box(.2,.02,.03,'#2a2a2c',.2,.96,.44,P.CookLoop);
box(1.0,.76,.6,'#6a5440',0,.38,.6,P.SewLoop);box(.42,.2,.16,'#d8d0c0',-.12,.86,.62,P.SewLoop);box(.12,.12,.16,'#d8d0c0',.06,.82,.62,P.SewLoop);box(.5,.01,.36,'#7a4a5a',0,.765,.48,P.SewLoop);
const pit=new THREE.Mesh(new THREE.PlaneGeometry(.9,2.0),new THREE.MeshBasicMaterial({color:'#1e160e'}));pit.rotation.x=-Math.PI/2;pit.position.set(0,.005,1.35);P.LowerLoop.add(pit);
const rope=new THREE.Mesh(new THREE.CylinderGeometry(.008,.008,1,5),M('#b8a478'));P.LowerLoop.add(rope);
box(1.1,1.5,.7,'#5a5a5e',0,.75,.95,P.RetortLoop);box(.7,.4,.05,'#140c08',0,.98,.595,P.RetortLoop);const glow=new THREE.Mesh(new THREE.PlaneGeometry(.62,.32),new THREE.MeshBasicMaterial({color:'#ff7a2a'}));glow.position.set(0,.98,.62);P.RetortLoop.add(glow);
const tray=box(.4,.03,.55,'#8a8c90',0,.95,.4,P.RetortLoop);
const shovel=new THREE.Group();sc.add(shovel);
const shaft=new THREE.Mesh(new THREE.CylinderGeometry(.016,.016,1,6),M('#8a6a3e'));shovel.add(shaft);
const blade=new THREE.Mesh(new THREE.BoxGeometry(.2,.26,.012),M('#5a5e62'));shovel.add(blade);
const grip=new THREE.Mesh(new THREE.BoxGeometry(.12,.02,.02),M('#2a2a2a'));shovel.add(grip);
const COL={skin:'#c99a76',eye_black:'#141414',brow:'#3a2a1e',lip:'#8a5a48',tee:'#556040',jeans:'#34425e',hair:'#5e4330',shoe:'#e8e4dc',sole:'#8e8a84',laces:'#c8c4bc'};
const ARMSET={ang:1,width:.01};
const _q=new THREE.Quaternion(),_qp=new THREE.Quaternion(),_rq=new THREE.Quaternion(),_v=new THREE.Vector3(),_af=new THREE.Vector3(),_ax=new THREE.Vector3(),_m=new THREE.Matrix3();
function armPre(c){for(const b of c.arm)if(b.base){b.s.position.copy(b.base.sp);b.u.quaternion.copy(b.base.uq);}}
function armPost(c){const root=c.root;root.updateWorldMatrix(true,false);root.getWorldQuaternion(_rq);_af.set(0,0,1).applyQuaternion(_rq);_ax.set(1,0,0).applyQuaternion(_rq);
  for(const b of c.arm){b.base={sp:b.s.position.clone(),uq:b.u.quaternion.clone()};
    b.s.parent.updateWorldMatrix(true,false);_m.setFromMatrix4(b.s.parent.matrixWorld).invert();_v.copy(_ax).multiplyScalar(b.sg*ARMSET.width).applyMatrix3(_m);b.s.position.add(_v);
    b.u.parent.updateWorldMatrix(true,false);b.u.parent.getWorldQuaternion(_qp);_q.copy(_qp).multiply(b.u.quaternion);_rq.setFromAxisAngle(_af,b.sg*ARMSET.ang*Math.PI/180);_q.premultiply(_rq);b.u.quaternion.copy(_qp.invert().multiply(_q));}}
const KEEP=/^(Head|Face|Hands|Top_hoodie|Top_longsleeve|Bottom_jeans|Shoes|shoe|Hair_buzz)/;
let C=null,clips={},mode='WorkLoop',slow=false,act=null,hL,hR;
function play(){const a=C.mx.clipAction(clips[mode]);a.setLoop(THREE.LoopRepeat,Infinity);if(act===a)return;a.reset().play();if(act)act.crossFadeTo(a,.25,false);act=a;
  for(const k in P)P[k].visible=k===mode;shovel.visible=mode==='DigLoop';ui();}
function ui(){document.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));document.getElementById('slow').classList.toggle('on',slow);}
function view(k){const port=innerWidth<innerHeight,d=port?5:3.8,h=1.35;const V={front:[0,h,d],side:[d,h,.3],back:[0,h,-d],three:[d*.75,h,-d*.35]}[k];cam.position.set(...V);ctl.target.set(0,.8,.3);ctl.update();}
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;play();});
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();view('side');
const A=new THREE.Vector3(),B=new THREE.Vector3(),U=new THREE.Vector3(0,1,0);
function props(){if(!hL)return;hL.getWorldPosition(A);hR.getWorldPosition(B);
  if(mode==='PickUp'){const t=act.time*24;if(t>=15&&t<=26){crate.position.copy(A).add(B).multiplyScalar(.5);crate.position.y-=.06;}else crate.position.set(0,.13,.36);}
  if(mode==='LowerLoop'){const top=A.clone().add(B).multiplyScalar(.5),end=new THREE.Vector3(0,.0,1.35),d=end.clone().sub(top),L=d.length();rope.position.copy(top).add(end).multiplyScalar(.5);rope.quaternion.setFromUnitVectors(U,d.normalize());rope.scale.set(1,L,1);}
  if(mode==='RetortLoop'){const c=A.clone().add(B).multiplyScalar(.5);tray.position.set(0,c.y-.03,c.z+.25);}
  if(mode==='DigLoop'){const d=B.clone().sub(A).normalize(),top=A.clone().addScaledVector(d,-.08),end=A.clone().addScaledVector(d,1.15),L=top.distanceTo(end);
    shaft.position.copy(top).add(end).multiplyScalar(.5);shaft.quaternion.setFromUnitVectors(U,d);shaft.scale.set(1,L,1);
    blade.position.copy(end).addScaledVector(d,.1);blade.quaternion.setFromUnitVectors(U,d);grip.position.copy(top);grip.quaternion.setFromUnitVectors(U,d);}}
const buf=Uint8Array.from(atob(GLB),c=>c.charCodeAt(0)).buffer;
new GLTFLoader().parse(buf,'',g=>{for(const a of g.animations)clips[a.name]=a;const root=g.scene;sc.add(root);
  root.traverse(o=>{if(o.isMesh){const nm=(o.parent&&o.parent!==root&&!o.parent.isBone?o.parent.name:o.name);o.visible=KEEP.test(nm)||KEEP.test(o.name);
    o.material=o.material.clone();o.material.metalness=0;o.material.roughness=1;const cn=o.material.name.split('.')[0];if(COL[cn])o.material.color.set(COL[cn]);o.frustumCulled=false;
    const d=o.morphTargetDictionary;if(d&&'Fit_longsleeve' in d)o.morphTargetInfluences[d.Fit_longsleeve]=1;}});
  hL=root.getObjectByName('handL');hR=root.getObjectByName('handR');
  const arm=[];for(const sd of ['L','R']){const s=root.getObjectByName('shoulder'+sd),u=root.getObjectByName('upper_arm'+sd);if(s&&u)arm.push({s,u,sg:sd==='L'?1:-1});}
  C={root,mx:new THREE.AnimationMixer(root),arm};play();document.getElementById('load').remove();
  window.__vis=()=>{const v=[];root.traverse(o=>{if(o.isMesh&&o.visible)v.push(o.name+'<'+(o.parent&&o.parent.name));});return v;};
  window.__dbg=()=>({hL:!!hL,A:A.toArray(),B:B.toArray(),sv:shovel.visible,sp:shaft.position.toArray(),ss:shaft.scale.y});window.__set=(m,t)=>{mode=m;C.mx.stopAllAction();act=null;play();act.time=t/24;C.mx.update(0);};
  let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;
    armPre(C);C.mx.update(dt);armPost(C);props();ctl.update();r.render(sc,cam);});
},e=>{document.getElementById('load').textContent='Could not load: '+e;});
