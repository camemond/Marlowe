// Marlowe job items preview (17 Dec 2026): ten items, two triangle counts each.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const NAMES={all:'All ten',fish:'Fish',bottle:'Bottle',can:'Can',scrap:'Scrap',radio:'Radio',lamp:'Lamp',toaster:'Toaster',clothes:'Clothes',body:'Shrouded body',urn:'Urn'};
const KEYS=['fish','bottle','can','scrap','radio','lamp','toaster','clothes','body','urn'];
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#262a30');
sc.add(new THREE.HemisphereLight('#ffffff','#6a6a6a',2.0));const dl=new THREE.DirectionalLight('#ffffff',1.8);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,40);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.15;ctl.maxDistance=12;
const grid=new THREE.GridHelper(4,40,'#4a4f57','#353940');sc.add(grid);   // 10 cm squares
let K='all',T='hi',VK='three',spin=true;const cache={},live=[];const holder=new THREE.Group();sc.add(holder);
async function load(k,t){const f='carry_'+k+'_'+t+'.txt';if(cache[f])return cache[f];
  const txt=await (await fetch(f)).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let tot=0;const box=new THREE.Box3().setFromObject(g.scene);
  g.scene.traverse(o=>{if(o.isMesh){o.material.side=THREE.DoubleSide;o.material.metalness=0;tot+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;}});
  return cache[f]={root:g.scene,tot,box};}
document.getElementById('tools').innerHTML=['all',...KEYS].map(k=>`<button data-k="${k}" id="k_${k}">${NAMES[k]}</button>`).join('');
async function show(){document.getElementById('load').hidden=false;
  const ks=K==='all'?KEYS:[K];const ds=await Promise.all(ks.map(k=>load(k,T)));
  holder.clear();live.length=0;let x=0;const gap=.07;const info=[];
  const many=ks.length>1;const tw=ds.reduce((a,d,i)=>a+(many&&ks[i]==='body'?0:(d.box.max.x-d.box.min.x)+gap),-gap);x=-tw/2;   /* in the row of all ten the body lies behind the small things */
  ks.forEach((k,i)=>{const d=ds[i];const w=d.box.max.x-d.box.min.x,h=d.box.max.y-d.box.min.y;const g=new THREE.Group();g.add(d.root);d.root.position.set(0,-d.box.min.y,0);
    if(many&&k==='body')g.position.set(0,0,-.42);else{g.position.x=many?x-d.box.min.x:0;x+=w+gap;}const len=Math.max(w,h,d.box.max.z-d.box.min.z);holder.add(g);live.push({k,g,h,len});info.push(NAMES[k]+': '+d.tot+' triangles, '+Math.round(len*100)+' cm');});holder.userData.tw=tw;
  document.getElementById('info').textContent=(many?'Pick an item for its triangle count and size.':info.join('\n'))+'\nGrid squares are 10 cm.';
  view(VK);document.getElementById('load').hidden=true;ui();}
function ui(){for(const b of document.querySelectorAll('[data-k]'))b.classList.toggle('on',b.dataset.k===K);
  for(const b of document.querySelectorAll('[data-t]'))b.classList.toggle('on',b.dataset.t===T);
  for(const b of document.querySelectorAll('[data-view]'))b.classList.toggle('on',b.dataset.view===VK);document.getElementById('spin').classList.toggle('on',spin);}
function view(k){VK=k;const port=innerWidth<innerHeight;const H=Math.max(...live.map(L=>L.h)),LN=Math.max(...live.map(L=>L.len));const all=K==='all';
  const d=(all?holder.userData.tw*(port?3.8:2.0):Math.max(.5,LN*(port?4.6:3.2)));const ty=all?.1:H*.42;
  const P={front:[0,ty,d],side:[d,ty,0],three:[d*.62,ty+d*.28,d*.72]}[k];cam.position.set(...P);ctl.target.set(0,ty,0);ctl.update();}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{K=b.dataset.k;show();});
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view(b.dataset.view);ui();});
document.getElementById('spin').onclick=()=>{spin=!spin;ui();};
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;if(still)spin=false;
let last=performance.now();r.setAnimationLoop(t=>{const dt=Math.min(.05,(t-last)/1000);last=t;if(spin&&K!=='all')for(const L of live)L.g.rotation.y+=dt*.6;ctl.update();r.render(sc,cam);});
show().then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load the items: '+e;});
window.__v={set:async(k,t,v,rot)=>{if(k)K=k;if(t)T=t;spin=false;await show();if(v)view(v);if(rot!=null)for(const L of live)L.g.rotation.y=rot;ui();return true;}};
