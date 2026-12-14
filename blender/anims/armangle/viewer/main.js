import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import * as SU from 'three/examples/jsm/utils/SkeletonUtils.js';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',8,18);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.1,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=2;ctl.maxDistance=9;
ctl.maxPolarAngle=Math.PI*.55;ctl.target.set(0,.95,0);
/* ground: sidewalk squares that scroll under him at the game's speeds */
const cv=document.createElement('canvas');cv.width=cv.height=128;const g2=cv.getContext('2d');g2.fillStyle='#7d7a74';g2.fillRect(0,0,128,128);
g2.strokeStyle='#5f5c57';g2.lineWidth=3;g2.strokeRect(1.5,1.5,125,125);for(let i=0;i<500;i++){g2.fillStyle=`rgba(0,0,0,${Math.random()*.06})`;g2.fillRect(Math.random()*128,Math.random()*128,2,2);}
const tx=new THREE.CanvasTexture(cv);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(16,16);tx.colorSpace=THREE.SRGBColorSpace;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18.4,18.4),new THREE.MeshStandardMaterial({map:tx,roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
const COL={skin:'#c99a76',eye_black:'#141414',brow:'#3a2a1e',lip:'#8a5a48',tee:'#556040',jeans:'#34425e',hair:'#5e4330',shoe:'#e8e4dc',sole:'#8e8a84',laces:'#c8c4bc'};
const ARMSET={ang:1,width:.01};  // the game's arm set, laid on top of every pose
const _q=new THREE.Quaternion(),_qp=new THREE.Quaternion(),_rq=new THREE.Quaternion(),_v=new THREE.Vector3(),_af=new THREE.Vector3(),_ax=new THREE.Vector3(),_m=new THREE.Matrix3();
function armPre(c){for(const b of c.arm)if(b.base){b.s.position.copy(b.base.sp);b.u.quaternion.copy(b.base.uq);}}
function armPost(c){const root=c.root;root.updateWorldMatrix(true,false);root.getWorldQuaternion(_rq);_af.set(0,0,1).applyQuaternion(_rq);_ax.set(1,0,0).applyQuaternion(_rq);
  for(const b of c.arm){b.base={sp:b.s.position.clone(),uq:b.u.quaternion.clone()};
    b.s.parent.updateWorldMatrix(true,false);_m.setFromMatrix4(b.s.parent.matrixWorld).invert();_v.copy(_ax).multiplyScalar(b.sg*ARMSET.width).applyMatrix3(_m);b.s.position.add(_v);
    b.u.parent.updateWorldMatrix(true,false);b.u.parent.getWorldQuaternion(_qp);_q.copy(_qp).multiply(b.u.quaternion);_rq.setFromAxisAngle(_af,b.sg*ARMSET.ang*Math.PI/180);_q.premultiply(_rq);b.u.quaternion.copy(_qp.invert().multiply(_q));}}
let chars=[],clips={},mode='Walk',arms='new',compare=false,slow=false,GOFF=0;
const SPEED={Relaxed:0,Walk:1.45,Jog:2.6};
function makeChar(src,label){const root=SU.clone(src);sc.add(root);
  root.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.metalness=0;o.material.roughness=1;const n=o.material.name.split('.')[0];if(COL[n])o.material.color.set(COL[n]);
    o.frustumCulled=false;const d=o.morphTargetDictionary;if(d&&'Fit_longsleeve' in d)o.morphTargetInfluences[d.Fit_longsleeve]=1;}});
  const arm=[];for(const sd of ['L','R']){const s=root.getObjectByName('shoulder'+sd),u=root.getObjectByName('upper_arm'+sd);if(s&&u)arm.push({s,u,sg:sd==='L'?1:-1});}
  const mx=new THREE.AnimationMixer(root);const c={root,mx,arm,label,act:null};return c;}
function clipFor(c){const old=c.label==='old';return clips[mode==='Relaxed'?'Relaxed':mode+(old?'_old':'')];}
function play(fade){for(const c of chars){armPre(c);const a=c.mx.clipAction(clipFor(c));if(c.act===a)continue;a.reset().play();if(c.act&&fade)c.act.crossFadeTo(a,.25,false);else if(c.act)c.act.stop();c.act=a;}
  // keep the two in step when comparing
  if(chars.length===2&&chars[0].act&&chars[1].act)chars[1].act.time=chars[0].act.time;}
function layout(){for(const c of chars){c.root.visible=compare||c.label===arms;c.root.position.x=compare?(c.label==='old'?-.55:.55):0;}
  document.getElementById('lbl').style.display=compare?'flex':'none';}
function ui(){document.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));
  document.querySelectorAll('[data-a]').forEach(b=>b.classList.toggle('on',!compare&&b.dataset.a===arms));
  document.getElementById('cmp').classList.toggle('on',compare);document.getElementById('slow').classList.toggle('on',slow);}
let VK='three';function view(k){VK=k;const port=innerWidth<innerHeight,d=(compare?1.35:1)*(port?5.2:4.2),h=1.25;const P={front:[0,h,d],side:[d,h,0],back:[0,h,-d],three:[d*.7,h,d*.7]}[k];cam.position.set(...P);ctl.target.set(0,.95,0);ctl.update();}
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;play(true);ui();});
document.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{arms=b.dataset.a;compare=false;play(false);layout();ui();view(VK);});
document.getElementById('cmp').onclick=()=>{compare=!compare;layout();ui();view(VK);};
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();view('three');
const buf=Uint8Array.from(atob(GLB),c=>c.charCodeAt(0)).buffer;
new GLTFLoader().parse(buf,'',g=>{for(const a of g.animations)clips[a.name]=a;
  chars=[makeChar(g.scene,'new'),makeChar(g.scene,'old')];play(false);layout();ui();document.getElementById('load').remove();
  let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;
    for(const c of chars)armPre(c);for(const c of chars)c.mx.update(dt);for(const c of chars)armPost(c);
    GOFF=(GOFF+SPEED[mode]*dt/1.15)%1;tx.offset.y=-GOFF;  // ground moves toward the back of him (he faces +z)
    ctl.update();r.render(sc,cam);});
},e=>{document.getElementById('load').textContent='Could not load: '+e;});
