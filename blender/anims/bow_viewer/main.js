// Marlowe compound bow motion preview (17 Dec 2026): Hold_bow and BowShot from blender/anims/bow.py, options A and B.
// Bow C (fewer triangles) in the right hand; the page draws the string (to the left hand's pinch while drawn) and the arrow.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',8,18);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.1,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1.6;ctl.maxDistance=9;
ctl.maxPolarAngle=Math.PI*.55;ctl.target.set(0,1.1,-.2);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18,18),new THREE.MeshStandardMaterial({color:'#6f6c66',roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
const M=c=>new THREE.MeshStandardMaterial({color:c,roughness:.9,flatShading:true});
const box=(w,h,d,c,x,y,z,p=sc)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),M(c));m.position.set(x,y,z);p.add(m);return m;};
const COL={skin:'#c99a76',eye_black:'#141414',brow:'#3a2a1e',lip:'#8a5a48',tee:'#556040',jeans:'#34425e',hair:'#5e4330',shoe:'#e8e4dc',sole:'#8e8a84',laces:'#c8c4bc'};
const ARMSET={ang:1,width:.01};
const _q=new THREE.Quaternion(),_qp=new THREE.Quaternion(),_rq=new THREE.Quaternion(),_v=new THREE.Vector3(),_af=new THREE.Vector3(),_ax=new THREE.Vector3(),_m=new THREE.Matrix3();
function armPre(c){for(const b of c.arm)if(b.base){b.s.position.copy(b.base.sp);b.u.quaternion.copy(b.base.uq);}}
function armPost(c){const root=c.root;root.updateWorldMatrix(true,false);root.getWorldQuaternion(_rq);_af.set(0,0,1).applyQuaternion(_rq);_ax.set(1,0,0).applyQuaternion(_rq);
  for(const b of c.arm){b.base={sp:b.s.position.clone(),uq:b.u.quaternion.clone()};
    b.s.parent.updateWorldMatrix(true,false);_m.setFromMatrix4(b.s.parent.matrixWorld).invert();_v.copy(_ax).multiplyScalar(b.sg*ARMSET.width).applyMatrix3(_m);b.s.position.add(_v);
    b.u.parent.updateWorldMatrix(true,false);b.u.parent.getWorldQuaternion(_qp);_q.copy(_qp).multiply(b.u.quaternion);_rq.setFromAxisAngle(_af,b.sg*ARMSET.ang*Math.PI/180);_q.premultiply(_rq);b.u.quaternion.copy(_qp.invert().multiply(_q));}}

const KEEP=/^(Head|Face|Hands|Top_hoodie|Top_longsleeve|Bottom_jeans|Shoes|shoe|Hair_buzz|Bow_c)/;
const O={};let V='A',mode='BowShot',slow=false,act=null;
const smat=new THREE.MeshStandardMaterial({color:'#2a2622',roughness:1});
const seg=()=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.0018,.0018,1,4),smat);sc.add(m);return m;};
const s1=seg(),s2=seg();let arrow=null;
const T=new THREE.Vector3(),Bt=new THREE.Vector3(),Pn=new THREE.Vector3(),Rs=new THREE.Vector3(),Mid=new THREE.Vector3(),D=new THREE.Vector3(),U=new THREE.Vector3(0,1,0);
function line(m,a,b){m.position.copy(a).add(b).multiplyScalar(.5);D.copy(b).sub(a);m.scale.set(1,D.length(),1);m.quaternion.setFromUnitVectors(U,D.normalize());}
function clipName(){return (mode==='BowShot'?'BowShot_':'Hold_bow_')+V;}
function play(){for(const k in O)O[k].root.visible=k===V;const c=O[V];c.mx.stopAllAction();act=c.mx.clipAction(c.clips[clipName()]);act.setLoop(THREE.LoopRepeat,Infinity);act.reset().play();ui();}
function ui(){document.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));document.querySelectorAll('[data-o]').forEach(b=>b.classList.toggle('on',b.dataset.o===V));document.getElementById('slow').classList.toggle('on',slow);}
function view(k){const port=innerWidth<innerHeight,d=port?5.2:4,h=1.45;const P={front:[0,h,d],side:[d,h,.3],back:[0,h,-d],three:[d*.7,h,d*.6],left:[-d,h,.3]}[k];cam.position.set(...P);ctl.target.set(0,1.05,.3);ctl.update();}
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;play();});
document.querySelectorAll('[data-o]').forEach(b=>b.onclick=()=>{V=b.dataset.o;play();});
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>view(b.dataset.v));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();view('three');
function props(){const c=O[V];if(!c||!c.top)return;c.top.getWorldPosition(T);c.bot.getWorldPosition(Bt);c.pinch.getWorldPosition(Pn);c.rest.getWorldPosition(Rs);
  const f=mode==='BowShot'?act.time*24+1:0,drawn=f>=11&&f<26.5;
  if(drawn)Mid.copy(Pn);else Mid.copy(T).add(Bt).multiplyScalar(.5);
  line(s1,T,Mid);line(s2,Mid,Bt);
  if(!arrow)return;
  if(drawn){D.copy(Rs).sub(Mid).normalize();arrow.visible=true;arrow.position.copy(Mid);arrow.quaternion.setFromUnitVectors(U,D);c.dir=D.clone();c.from=Rs.clone();}
  else if(f>=26.5&&f<31&&c.dir){arrow.visible=true;arrow.position.copy(c.from).addScaledVector(c.dir,(f-26.5)*2.2-.6);}
  else arrow.visible=false;}
function load(k,b64){return new Promise((ok,no)=>{const buf=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)).buffer;
  new GLTFLoader().parse(buf,'',g=>{const clips={};for(const a of g.animations)clips[a.name]=a;const root=g.scene;sc.add(root);let arw=null;
    root.traverse(o=>{if(o.isMesh){const nm=(o.parent&&o.parent!==root&&!o.parent.isBone?o.parent.name:o.name);if(/Arrow_goose/.test(nm)||/Arrow_goose/.test(o.name))arw=arw||(o.parent&&o.parent.name==='Arrow_goose'?o.parent:o);
      o.visible=KEEP.test(nm)||KEEP.test(o.name)||/Arrow_goose/.test(nm+o.name);
      o.material=o.material.clone();o.material.metalness=0;o.material.roughness=1;const cn=o.material.name.split('.')[0];if(COL[cn])o.material.color.set(COL[cn]);o.frustumCulled=false;
      const d=o.morphTargetDictionary;if(d&&'Fit_longsleeve' in d)o.morphTargetInfluences[d.Fit_longsleeve]=1;}});
    if(arw){arw.removeFromParent();if(!arrow){arrow=arw;sc.add(arrow);arrow.scale.set(1,1,1);}}
    const arm=[];for(const sd of ['L','R']){const s=root.getObjectByName('shoulder'+sd),u=root.getObjectByName('upper_arm'+sd);if(s&&u)arm.push({s,u,sg:sd==='L'?1:-1});}
    O[k]={root,clips,mx:new THREE.AnimationMixer(root),arm,top:root.getObjectByName('BW_top'),bot:root.getObjectByName('BW_bot'),rest:root.getObjectByName('BW_rest'),pinch:root.getObjectByName('BW_pinch')};ok();},no);});}
Promise.all([load('A',GLB_A),load('B',GLB_B)]).then(()=>{play();document.getElementById('load').remove();
  window.__O=O;window.__act=()=>act;window.__set=(v,m,fr)=>{V=v;mode=m;play();slow=false;armPre(O[V]);act.time=(fr-1)/24;O[V].mx.update(0);armPost(O[V]);props();return true;};window.__hold=false;
  let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;if(window.__hold)dt=0;const c=O[V];
    armPre(c);c.mx.update(dt);armPost(c);props();ctl.update();r.render(sc,cam);});
}).catch(e=>{document.getElementById('load').textContent='Could not load: '+e;});
