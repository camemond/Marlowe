// Marlowe pigeon preview (17 Dec 2026): three triangle counts, four motions. The motions are code (no skeleton): the body
// is one rigid piece, each wing its own node hinged at the shoulder. pigeonPose() is what the game page will run.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#262a30');
sc.add(new THREE.HemisphereLight('#ffffff','#6a6a6a',2.0));const dl=new THREE.DirectionalLight('#ffffff',1.8);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.15;ctl.maxDistance=20;
sc.add(new THREE.GridHelper(4,40,'#4a4f57','#353940'));   // 10 cm squares
let T='hi',MO='stand',VK='scale',time=0,frozen=null,SZ=1,MAN=true,man=null;const cache={};const holder=new THREE.Group();sc.add(holder);let bird=null;
async function load(t){if(cache[t])return cache[t];const txt=await (await fetch('pigeon_'+t+'.txt')).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let tot=0,wl=null,wr=null,body=null,legs=null;
  g.scene.traverse(o=>{if(o.isMesh){o.material.side=THREE.DoubleSide;o.material.metalness=0;tot+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;}
    if(/^Pigeon_wingL/.test(o.name))wl=wl||o;else if(/^Pigeon_wingR/.test(o.name))wr=wr||o;else if(/^Pigeon_legs/.test(o.name))legs=legs||o;else if(/^Pigeon_body/.test(o.name))body=body||o;});   /* the first match is the node; its per-material meshes come after */
  return cache[t]={root:g.scene,body,wl,wr,legs,tot,p0:[wl.position.clone(),wr.position.clone()]};}
/* the pose for one pigeon: st = stand | peck | walk | fly, t = seconds */
const Q1=new THREE.Quaternion(),Q2=new THREE.Quaternion(),AX=new THREE.Vector3(1,0,0),AY=new THREE.Vector3(0,1,0),AZ=new THREE.Vector3(0,0,1);
function pigeonPose(b,st,t){const fly=st==='fly',body=b.body;
  body.position.set(0,0,0);body.rotation.set(0,0,0);
  if(st==='peck'){const u=(t*1.6)%1,k=u<.5?Math.sin(u/.5*Math.PI):0;const a=-.8*k;body.rotation.z=a;body.position.set(.005-(.005*Math.cos(a)-.058*Math.sin(a)),.058-(.005*Math.sin(a)+.058*Math.cos(a)),0);}   /* tips about the hips, the feet stay down */       // tips forward onto the beak, twice in three beats
  else if(st==='walk'){const u=(t*3.2)%1;body.position.x=.012*(u<.5?u*2:1-(u-.5)*2)-.006;body.position.y=.004*Math.abs(Math.sin(t*3.2*Math.PI));body.rotation.x=.06*Math.sin(t*3.2*Math.PI);}   // the head-forward strut and a small waddle
  else if(fly){body.position.y=.5+.02*Math.sin(t*22);body.rotation.z=.22;}
  b.legs.rotation.set(-body.rotation.x,0,-body.rotation.z);b.legs.visible=true;if(fly)b.legs.rotation.z=-1.1;   /* the legs stay upright under a tipped body; tucked back in flight */
  [[b.wl,1,b.p0[0]],[b.wr,-1,b.p0[1]]].forEach(([w,s,p0])=>{
    if(fly){const a=.15+.95*Math.sin(t*22);w.quaternion.setFromAxisAngle(AX,s*a);w.scale.set(1,1,1);w.position.copy(p0);}
    else{Q1.setFromAxisAngle(AY,s*1.45);Q2.setFromAxisAngle(AZ,2.05);w.quaternion.copy(Q1).multiply(Q2);w.scale.set(.72,1,.58);w.position.copy(p0);w.position.z-=s*.010;w.position.y-=.014;w.position.x-=.012;}   /* folded: swept back along the body, leading edge up against the back, trailing edge down the side */});}
/* a still player (relaxed stance) beside the pigeon, for scale (17 Dec 2026, Cam) */
async function loadMan(){const txt=await (await fetch('scale_player.txt')).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;const g=await new GLTFLoader().parseAsync(buf,'');
  g.scene.traverse(o=>{if(o.isMesh){o.material.metalness=0;if(/^jeans/.test(o.material.name))o.material.color.set('#4a5f86');if(/^tee/.test(o.material.name))o.material.color.set('#55606a');}});
  man=g.scene;man.rotation.y=Math.PI/2;man.position.set(-.42,0,.42);sc.add(man);}   /* he faces +X like the bird, standing 60 cm to one side */
async function show(){document.getElementById('load').hidden=false;bird=await load(T);holder.clear();holder.add(bird.root);holder.scale.setScalar(SZ);if(man)man.visible=MAN;
  document.getElementById('info').textContent='Pigeon: '+bird.tot+' triangles, '+Math.round(30*SZ)+' cm long'+(SZ>1?' (1.5x life size, like the 2D game)':' (life size)')+'\nThe player is 1.8 m. Grid squares are 10 cm.';view(VK);document.getElementById('load').hidden=true;ui();}
function ui(){for(const [a,v] of [['t',T],['m',MO],['view',VK],['s',String(SZ)],['p',MAN?'1':'0']])for(const b of document.querySelectorAll('[data-'+a+']'))b.classList.toggle('on',b.dataset[a]===v);}
function view(k){VK=k;const port=innerWidth<innerHeight,d=k==='far'?9:(port?1.25:.9),ty=MO==='fly'?.55:.1,dd=MO==='fly'&&k!=='far'?1.6:1;
  const P={front:[d*dd,ty,0],side:[0,ty,d*dd],three:[d*dd*.6,ty+d*dd*.35,d*dd*.72],far:[5.2,6.4,5.2],scale:port?[4.3,1.5,4.5]:[2.9,1.3,3.1]}[k];cam.position.set(...P);if(k==='scale')ctl.target.set(-.2,port?.35:.8,.2);else ctl.target.set(0,ty,0);ctl.update();}
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{MO=b.dataset.m;view(VK);ui();});
document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{SZ=+b.dataset.s;show();});
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{MAN=b.dataset.p==='1';show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view(b.dataset.view);ui();});
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
let last=performance.now();r.setAnimationLoop(t=>{const dt=Math.min(.05,(t-last)/1000);last=t;if(!still)time+=dt;if(bird)pigeonPose(bird,MO,frozen??time);ctl.update();r.render(sc,cam);});
loadMan().catch(()=>{}).then(show).then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load the pigeon: '+e;});
window.__v={set:async(t,m,v,at,sz)=>{if(t)T=t;if(m)MO=m;if(sz)SZ=sz;frozen=at??null;await show();if(v)view(v);ui();return true;}};
