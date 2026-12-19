// Marlowe lighter haircuts preview (18 Dec 2026, FPS fix 2): each short cut now (left) next to a lighter version (right).
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const CUTS=['buzz','crop','fade','slick','spiked','afro','sidepart'];
const NOW={buzz:8726,crop:8726,fade:8726,slick:24008,spiked:26808,afro:21206,sidepart:42568};
const LEV=[2000,1000,500];
const LEVX={slick:['one1000','one600'],spiked:['one1000','one600'],sidepart:['one1000','one600']};   // one-piece slick (Cam, 18 Dec)
const LNAME=l=>String(l).startsWith('one')?'One piece '+String(l).slice(3):l+' triangles';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
r.toneMapping=THREE.ACESFilmicToneMapping;r.localClippingEnabled=true;document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#b4bfc4');
sc.add(new THREE.HemisphereLight('#dfe8f0','#6a6458',1.4));const dl=new THREE.DirectionalLight('#fff1dc',2.3);dl.position.set(-3,6,4);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,80);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.3;ctl.maxDistance=30;
let C='buzz',L=1000,VK='close',spin=true;const cache={};const A=new THREE.Group(),B=new THREE.Group();sc.add(A,B);
const HY=1.62,GAP=.62;
async function load(c,l){const f='hair_'+c+'_'+l+'.txt';if(cache[f])return cache[f];
  const txt=await (await fetch(f)).text();const buf=Uint8Array.from(atob(txt.trim()),ch=>ch.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let hair=0;
  g.scene.traverse(o=>{if(o.isMesh){for(const m of [].concat(o.material)){m.metalness=0;m.roughness=1;}if(o.name.startsWith('Hair_')){const gg=o.geometry;hair+=(gg.index?gg.index.count:gg.attributes.position.count)/3;}}});
  return cache[f]={root:g.scene,hair};}
document.getElementById('cuts').innerHTML=CUTS.map(c=>`<button data-c="${c}">${c}</button>`).join('');
function levels(){document.getElementById('levels').innerHTML=[...LEV,...(LEVX[C]||[])].map(l=>`<button data-l="${l}">${LNAME(l)}</button>`).join('');
  document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{L=isNaN(+b.dataset.l)?b.dataset.l:+b.dataset.l;show();});}
levels();
async function show(){document.getElementById('load').hidden=false;
  const [a,b]=await Promise.all([load(C,0),load(C,L)]);
  A.clear();B.clear();A.add(a.root);B.add(b.root);A.position.x=-GAP/2;B.position.x=GAP/2;
  // a head-and-shoulders bust: the rest pose's arms would cross between the two heads
  for(const [G,x] of [[A,-GAP/2],[B,GAP/2]])G.traverse(o=>{if(o.isMesh){o.material=[].concat(o.material).map(m=>{const c=m.clone();c.clippingPlanes=[new THREE.Plane(new THREE.Vector3(0,1,0),-1.36),new THREE.Plane(new THREE.Vector3(1,0,0),-(x-.21)),new THREE.Plane(new THREE.Vector3(-1,0,0),x+.21)];c.side=THREE.DoubleSide;return c;});if(o.material.length===1)o.material=o.material[0];}});
  document.getElementById('tagL').textContent='Now: '+a.hair.toLocaleString()+' triangles';
  document.getElementById('tagR').textContent='Lighter: '+b.hair.toLocaleString()+' triangles';
  document.getElementById('info').textContent=C+' hair. Drag to turn, pinch or scroll to zoom.\nGame distance uses the game camera\'s lens and its usual distance (12 m).';
  view(VK);document.getElementById('load').hidden=true;ui();}
function ui(){for(const b of document.querySelectorAll('[data-c]'))b.classList.toggle('on',b.dataset.c===C);
  for(const b of document.querySelectorAll('[data-l]'))b.classList.toggle('on',b.dataset.l===String(L));
  for(const b of document.querySelectorAll('[data-view]'))b.classList.toggle('on',b.dataset.view===VK);document.getElementById('spin').classList.toggle('on',spin);}
function view(k){VK=k;const port=innerWidth<innerHeight;
  if(k==='game'){cam.fov=42;const d=12;cam.position.set(0,HY-.6+Math.sin(.6)*d,Math.cos(.6)*d);ctl.target.set(0,HY-.6,0);}
  else{cam.fov=port?40:28;const d=port?2.6:1.9;cam.position.set(0,HY+.1,d);ctl.target.set(0,HY-.02,0);}
  cam.updateProjectionMatrix();ctl.update();}
document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{C=b.dataset.c;if(!LEV.includes(L)&&!(LEVX[C]||[]).includes(L))L=1000;levels();show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view(b.dataset.view);ui();});
document.getElementById('spin').onclick=()=>{spin=!spin;ui();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;view(VK);}
addEventListener('resize',size);
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;if(still)spin=false;size();
let last=performance.now();r.setAnimationLoop(t=>{const dt=Math.min(.05,(t-last)/1000);last=t;if(spin){A.rotation.y+=dt*.6;B.rotation.y=A.rotation.y;}ctl.update();r.render(sc,cam);});
show().then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load: '+e;});
window.__v={set:async(c,l,v,rot)=>{if(c){C=c;levels();}if(l)L=l;spin=false;await show();if(v)view(v);if(rot!=null){A.rotation.y=B.rotation.y=rot;}ui();return true;}};
