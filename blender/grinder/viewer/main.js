// Marlowe angle grinder + titanium scrap preview (17 Dec 2026), two triangle counts each.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const NAMES={all:'Both pickups',pickup:'A: pickup, upright',pickup_side:'B: pickup on its side',ti_scrap:'Titanium scrap',grinder_cordless:'Grinder (cordless, picked)'};
const KEYS=['pickup','pickup_side'];
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#262a30');
sc.add(new THREE.HemisphereLight('#ffffff','#6a6a6a',2.0));const dl=new THREE.DirectionalLight('#ffffff',1.8);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,40);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.15;ctl.maxDistance=12;
const grid=new THREE.GridHelper(23,20,'#4a4f57','#353940');sc.add(grid);   // 1.15 m squares (one game tile)
let K='pickup',T='hi',VK='three',spin=true;const cache={},live=[];const holder=new THREE.Group();sc.add(holder);
async function load(k,t){const f='tool_'+k+'_'+t+'.txt';if(cache[f])return cache[f];
  const txt=await (await fetch(f)).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let tot=0;const box=new THREE.Box3().setFromObject(g.scene);
  g.scene.traverse(o=>{if(o.isMesh){o.material.side=THREE.DoubleSide;o.material.metalness=0;tot+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;}});
  return cache[f]={root:g.scene,tot,box};}
document.getElementById('tools').innerHTML=['all',...KEYS,'ti_scrap','grinder_cordless'].map(k=>`<button data-k="${k}" id="k_${k}">${NAMES[k]}</button>`).join('');
async function show(){document.getElementById('load').hidden=false;
  const ks=K==='all'?KEYS:[K];const ds=await Promise.all(ks.map(k=>load(k,T)));
  holder.clear();live.length=0;let x=0;const gap=.07;const info=[];
  const tw=ds.reduce((a,d)=>a+(d.box.max.x-d.box.min.x)+gap,-gap);x=-tw/2;
  ks.forEach((k,i)=>{const d=ds[i];const w=d.box.max.x-d.box.min.x,h=d.box.max.y-d.box.min.y;const g=new THREE.Group();g.add(d.root);d.root.position.set(0,-d.box.min.y,0);
    g.position.x=ks.length>1?x-d.box.min.x:0;x+=w+gap;const len=Math.max(w,h,d.box.max.z-d.box.min.z);holder.add(g);live.push({k,g,h,len});info.push(NAMES[k]+': '+d.tot+' triangles, '+(len>2?len.toFixed(1)+' m long':Math.round(len*100)+' cm long'));});holder.userData.tw=tw;
  document.getElementById('info').textContent=info.join('\n')+(K==='pickup'||K==='pickup_side'||K==='all'?'\nGrid squares are one game tile (1.15 m).':'');
  view(VK);document.getElementById('load').hidden=true;ui();}
function ui(){for(const b of document.querySelectorAll('[data-k]'))b.classList.toggle('on',b.dataset.k===K);
  for(const b of document.querySelectorAll('[data-t]'))b.classList.toggle('on',b.dataset.t===T);
  for(const b of document.querySelectorAll('[data-view]'))b.classList.toggle('on',b.dataset.view===VK);document.getElementById('spin').classList.toggle('on',spin);}
function view(k){VK=k;const port=innerWidth<innerHeight;const H=Math.max(...live.map(L=>L.h)),LN=Math.max(...live.map(L=>L.len));const all=K==='all';
  const d=(all?holder.userData.tw*(port?2.6:1.5):Math.max(.5,LN*(LN>2?(port?4.6:3.0):(port?3.4:2.4))));const ty=all?H*.4:H*.42;
  const P={front:[0,ty,d],side:[d,ty,0],three:[d*.62,ty+d*.28,d*.72]}[k];cam.position.set(...P);ctl.target.set(0,ty,0);ctl.update();}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{K=b.dataset.k;show();});
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view(b.dataset.view);ui();});
document.getElementById('spin').onclick=()=>{spin=!spin;ui();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;if(still)spin=false;
let last=performance.now();r.setAnimationLoop(t=>{const dt=Math.min(.05,(t-last)/1000);last=t;if(spin&&K!=='all')for(const L of live)L.g.rotation.y+=dt*.6;ctl.update();r.render(sc,cam);});
show().then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load: '+e;});
window.__v={set:async(k,t,v,rot)=>{if(k)K=k;if(t)T=t;spin=false;await show();if(v)view(v);if(rot!=null)for(const L of live)L.g.rotation.y=rot;ui();return true;}};





