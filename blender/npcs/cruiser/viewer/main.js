// Marlowe police cruiser preview (17 Dec 2026): three triangle counts, light bar off or flashing, a player beside it for scale.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#262a30');
sc.add(new THREE.HemisphereLight('#ffffff','#6a6a6a',2.0));const dl=new THREE.DirectionalLight('#ffffff',1.8);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,80);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.5;ctl.maxDistance=30;
sc.add(new THREE.GridHelper(8,80,'#4a4f57','#353940'));   // 10 cm squares
let T='hi',MO='off',VK='three',MAN=true,man=null,time=0,frozen=null;const cache={};const holder=new THREE.Group();sc.add(holder);let car=null;
const b64=async f=>Uint8Array.from(atob((await (await fetch(f)).text()).trim()),c=>c.charCodeAt(0)).buffer;
async function load(t){if(cache[t])return cache[t];const g=await new GLTFLoader().parseAsync(await b64('cruiser_'+t+'.txt'),'');let tot=0,red=null,blue=null;
  g.scene.traverse(o=>{if(o.isMesh){o.material.metalness=0;tot+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;if(o.material.name==='cop_red')red=o.material;if(o.material.name==='cop_blue')blue=o.material;if(o.material.name==='cop_lamp'){o.material.emissive.set('#fff4c8');o.material.emissiveIntensity=.5;}}});
  return cache[t]={root:g.scene,tot,red,blue};}
async function loadMan(){const g=await new GLTFLoader().parseAsync(await b64('scale_player.txt'),'');
  g.scene.traverse(o=>{if(o.isMesh){o.material.metalness=0;if(/^jeans/.test(o.material.name))o.material.color.set('#4a5f86');if(/^tee/.test(o.material.name))o.material.color.set('#55606a');}});
  man=g.scene;man.rotation.y=Math.PI/2;man.position.set(-1.75,0,.75);sc.add(man);}
/* the light bar, as the game page will run it: red and blue take turns every 180 ms (the 2D cruiser's rate) */
function copLights(c,on,t){const k=on&&Math.floor(t/.18)%2;for(const [m,lit,hex] of [[c.red,on&&!k,'#ff3b3b'],[c.blue,on&&k,'#3b6bff']]){if(!m)continue;m.emissive.set(lit?hex:'#000000');m.emissiveIntensity=lit?1.6:0;}}
async function show(){document.getElementById('load').hidden=false;car=await load(T);holder.clear();holder.add(car.root);if(man)man.visible=MAN;
  document.getElementById('info').textContent='Police cruiser: '+car.tot+' triangles, 2.4 m long\nThe game\'s cars are small: its parked sedans are 2.1 m. The player is 1.8 m.';view(VK);document.getElementById('load').hidden=true;ui();}
function ui(){for(const [a,v] of [['t',T],['m',MO],['view',VK],['p',MAN?'1':'0']])for(const b of document.querySelectorAll('[data-'+a+']'))b.classList.toggle('on',b.dataset[a]===v);}
function view(k){VK=k;const port=innerWidth<innerHeight,d=port?8.5:5.2,ty=port?.25:.55;
  const P={front:[d,ty+.3,0],back:[-d,ty+.3,0],side:[0,ty+.3,d],three:[d*.62,ty+d*.3,d*.7],far:[7,8.6,7]}[k];cam.position.set(...P);ctl.target.set(0,ty,.2);ctl.update();}
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{MO=b.dataset.m;ui();});
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{MAN=b.dataset.p==='1';show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view(b.dataset.view);ui();});
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
let last=performance.now();r.setAnimationLoop(t=>{const dt=Math.min(.05,(t-last)/1000);last=t;time+=dt;if(car)copLights(car,MO==='flash',frozen??time);ctl.update();r.render(sc,cam);});
loadMan().catch(()=>{}).then(show).then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load the cruiser: '+e;});
window.__v={set:async(t,m,v,at,p)=>{if(t)T=t;if(m)MO=m;if(p!=null)MAN=!!p;frozen=at??null;await show();if(v)view(v);ui();return true;}};
