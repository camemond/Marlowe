import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const ITEMS=[['bat','Baseball bat','R',['Swing','Punch']],['pipe','Lead pipe','R',['Swing','Punch']],['rebar','Rebar','R',['Swing','Punch']],['wraps','Hand wraps','R',['Punch']],
 ['slingshot','Slingshot','L',['Slingshot']],['rocket','Wrist-rocket','L',['Slingshot']],['washers','Tin washers','R',['Slingshot']],['nuts','Steel nuts','R',['Slingshot']],['bearings','Brass ball bearings','R',['Slingshot']],
 ['bottle','Glass bottle','R',['Throw']],['brick','Brick','R',['Throw']],['rspike','Railroad spike','R',['Throw']],['tknife','Throwing knife','R',['Throw']],['rod','Fishing rod','R',[]],['torch','Welding torch','R',[]]];
const AMMO={washers:'slingshot',nuts:'slingshot',bearings:'rocket'};
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',8,18);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.02,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.25;ctl.maxDistance=9;
const cv=document.createElement('canvas');cv.width=cv.height=128;const g2=cv.getContext('2d');g2.fillStyle='#7d7a74';g2.fillRect(0,0,128,128);g2.strokeStyle='#5f5c57';g2.lineWidth=3;g2.strokeRect(1.5,1.5,125,125);
const tx=new THREE.CanvasTexture(cv);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(16,16);tx.colorSpace=THREE.SRGBColorSpace;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18.4,18.4),new THREE.MeshStandardMaterial({map:tx,roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
const COL={skin:'#c99a76',hair:'#5e4330',jeans:'#34425e',shoe:'#e8e4dc',sole:'#8e8a84',laces:'#c8c4bc',shirt:'#4e5d72',eye_black:'#141414',brow:'#3a2a1e',lip:'#8a5a48'};
const ARMSET={ang:1,width:.01};const _q=new THREE.Quaternion(),_qp=new THREE.Quaternion(),_rq=new THREE.Quaternion(),_v=new THREE.Vector3(),_af=new THREE.Vector3(),_ax=new THREE.Vector3(),_m=new THREE.Matrix3();
const M={};let VER='new',item='bat',mode='hold',slow=false,VK='hand';
function armPre(m){for(const b of m.arm)if(b.base){b.s.position.copy(b.base.sp);b.u.quaternion.copy(b.base.uq);}}
function armPost(m){const root=m.root;root.updateWorldMatrix(true,false);root.getWorldQuaternion(_rq);_af.set(0,0,1).applyQuaternion(_rq);_ax.set(1,0,0).applyQuaternion(_rq);
  for(const b of m.arm){b.base={sp:b.s.position.clone(),uq:b.u.quaternion.clone()};b.s.parent.updateWorldMatrix(true,false);_m.setFromMatrix4(b.s.parent.matrixWorld).invert();_v.copy(_ax).multiplyScalar(b.sg*ARMSET.width).applyMatrix3(_m);b.s.position.add(_v);
    b.u.parent.updateWorldMatrix(true,false);b.u.parent.getWorldQuaternion(_qp);_q.copy(_qp).multiply(b.u.quaternion);_rq.setFromAxisAngle(_af,b.sg*ARMSET.ang*Math.PI/180);_q.premultiply(_rq);b.u.quaternion.copy(_qp.invert().multiply(_q));}}
function heldOf(o){let p=o;while(p){if(p.name&&p.name.startsWith('Held_'))return p.name.slice(5);p=p.parent;}return null;}
function apply(){const ammo=AMMO[item],launcher=ammo;for(const k in M){const m=M[k];m.root.visible=k===VER;
  m.root.traverse(o=>{if(!o.isMesh)return;const h=heldOf(o);if(h===null)return;const base=h.replace(/_(tip1|tip2|rest|punch)$/,'');
    o.visible=base===item||(launcher&&base===launcher)||(item==='slingshot'&&false);});}
  document.getElementById('it').value=item;ui();play();}
function clipName(){if(mode==='hold')return 'Hold_'+item;const d=ITEMS.find(i=>i[0]===item);return mode;}
function play(){for(const k in M){const m=M[k];armPre(m);m.mx.stopAllAction();const c=m.clips[clipName()]||m.clips['Hold_'+item];const a=m.mx.clipAction(c);a.reset().play();m.act=a;}}
function ui(){const d=ITEMS.find(i=>i[0]===item);const box=document.getElementById('acts');box.innerHTML='';
  for(const [k,n] of [['hold','Hold'],...d[3].map(a=>[a,a==='Slingshot'?'Shoot':a])]){const b=document.createElement('button');b.textContent=n;b.className=k===mode?'on':'';b.onclick=()=>{mode=k;ui();play();};box.appendChild(b);}
  document.querySelectorAll('[data-ver]').forEach(b=>b.classList.toggle('on',b.dataset.ver===VER));document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('on',b.dataset.view===VK));document.getElementById('slow').classList.toggle('on',slow);}
const HV=new THREE.Vector3();let followK=null;
function view(k){VK=k;followK=null;const port=innerWidth<innerHeight,d=port?4.6:3.6,h=1.25;if(k==='hand'){ui();return;}
  const P={front:[0,h,d],side:[d,h,0],three:[d*.7,h,d*.7]}[k];cam.position.set(...P);ctl.target.set(0,1.0,0);ctl.update();ui();}
const sel=document.getElementById('it');sel.innerHTML=ITEMS.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
sel.onchange=()=>{item=sel.value;mode='hold';apply();};
const step=d=>{const i=ITEMS.findIndex(t=>t[0]===item);item=ITEMS[(i+d+ITEMS.length)%ITEMS.length][0];mode='hold';apply();};
document.getElementById('prev').onclick=()=>step(-1);document.getElementById('next').onclick=()=>step(1);
document.querySelectorAll('[data-ver]').forEach(b=>b.onclick=()=>{VER=b.dataset.ver;apply();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
let n=0;const load=(k,b64)=>new Promise(res=>{const buf=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer;new GLTFLoader().parse(buf,'',g=>{const root=g.scene;sc.add(root);const clips={};for(const a of g.animations)clips[a.name]=a;
  root.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.side=THREE.DoubleSide;o.frustumCulled=false;const c=COL[o.material.name.split('.')[0]];if(c)o.material.color.set(c);}});
  const arm=[];for(const sd of ['L','R']){const s=root.getObjectByName('shoulder'+sd),u=root.getObjectByName('upper_arm'+sd);if(s&&u)arm.push({s,u,sg:sd==='L'?1:-1});}
  M[k]={root,clips,arm,mx:new THREE.AnimationMixer(root)};res();});});
Promise.all([load('new',GLB_NEW),load('old',GLB_OLD)].concat(typeof GLB_ALT!=='undefined'?[load('alt',GLB_ALT)]:[])).then(()=>{apply();view('hand');document.getElementById('load').remove();window.ready=true;
  let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;if(window.__freeze)dt=0;
    for(const k in M){const m=M[k];armPre(m);m.mx.update(dt);armPost(m);}
    if(VK==='hand'){const m=M[VER];const d=ITEMS.find(i=>i[0]===item);const b=m.root.getObjectByName(d[2]==='L'?'handL':'handR');b.getWorldPosition(HV);
      if(followK!==item+VK){const s=d[2]==='L'?-1:1;cam.position.set(HV.x+.32*s,HV.y+.06,HV.z+.42);ctl.target.copy(HV);followK=item+VK;}
      else{const dx=HV.x-ctl.target.x,dy=HV.y-ctl.target.y,dz=HV.z-ctl.target.z;ctl.target.copy(HV);cam.position.x+=dx;cam.position.y+=dy;cam.position.z+=dz;}}
    ctl.update();r.render(sc,cam);});});
window.__set=(it,md,ver,vw,t)=>{item=it;mode=md;VER=ver;apply();view(vw);for(const k in M){const m=M[k];if(m.act){m.act.time=t||0;armPre(m);m.mx.update(0);armPost(m);}}};
