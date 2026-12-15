// Marlowe Park preview viewer (15 Dec 2026): stray dog, coyote, goose at three triangle counts, the rock outcrop at two.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const NAMES={sdog:'Stray dog',coyote:'Coyote',goose:'Goose',crag:'Rock outcrop'};
const VERS={sdog:['hi','mid','lo'],coyote:['hi','mid','lo'],goose:['hi','mid','lo'],crag:['hi','lo'],all:['hi','mid','lo']};
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',18,40);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.05,80);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.6;ctl.maxDistance=30;ctl.maxPolarAngle=Math.PI*.55;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(60,60),new THREE.MeshStandardMaterial({color:'#3f5a2e',roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
// a 1.75 m figure for scale (the player's height)
const ref=new THREE.Group();{const m=new THREE.MeshStandardMaterial({color:'#8a8f98',roughness:1,transparent:true,opacity:.55});
  const b=new THREE.Mesh(new THREE.CapsuleGeometry(.2,1.0,4,10),m);b.position.y=.7;ref.add(b);const h=new THREE.Mesh(new THREE.SphereGeometry(.13,12,8),m);h.position.y=1.62;ref.add(h);}
sc.add(ref);
let K='all',T='hi',mode='Idle',slow=false,VK='three',showRef=true;const cache={},live=[];
async function load(k,t){const f=k==='crag'?'crag_'+t+'.txt':'npc_'+k+'_'+t+'.txt';if(cache[f])return cache[f];
  const txt=await (await fetch(f)).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let tot=0;
  g.scene.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.metalness=0;o.frustumCulled=false;if(k==='crag')o.material.flatShading=true;
    tot+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;}});
  return cache[f]={g,tot};}
function vers(){const v=VERS[K];if(!v.includes(T))T=v[0];
  document.getElementById('vers').innerHTML=v.map(t=>`<button data-t="${t}">${{hi:'Most triangles',mid:'Middle',lo:'Fewest'}[t]}</button>`).join('');
  document.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});}
async function show(){vers();document.getElementById('load').style.display='block';
  const ks=K==='all'?['sdog','coyote','goose']:[K];const ds=await Promise.all(ks.map(k=>load(k,T)));
  for(const L of live)sc.remove(L.root);live.length=0;
  ks.forEach((k,i)=>{const d=ds[i];const root=d.g.scene;
    if(k==='crag'){root.position.set(-13*1.15/2,0,-4*1.15/2);}   // tile corner origin -> centre it
    else root.position.set(ks.length>1?(i-(ks.length-1)/2)*1.1:0,0,0);
    sc.add(root);const mx=new THREE.AnimationMixer(root);const clips={};for(const a of d.g.animations)clips[a.name]=a;live.push({k,d,root,mx,clips,act:null});});
  ref.position.set(K==='crag'?1.15*4.2:(ks.length>1?-2.1:-.9),0,K==='crag'?1.15*2.6:0);ref.visible=showRef;
  for(const L of live)play(L,false);
  document.getElementById('info').textContent=live.map(L=>NAMES[L.k]+': '+L.d.tot+' triangles').join('\n')+(K==='crag'?'\nThe cave mouth faces south (the player walks in there).':'');
  view(VK);document.getElementById('load').style.display='none';ui();}
function play(L,fade){const c=L.clips[mode];if(!c)return;const a=L.mx.clipAction(c);if(L.act===a)return;a.reset();if(mode==='Die'){a.setLoop(THREE.LoopOnce);a.clampWhenFinished=true;}a.play();
  if(L.act&&fade)L.act.crossFadeTo(a,.2,false);else if(L.act)L.act.stop();L.act=a;}
function ui(){for(const [k,v] of [['k',K],['t',T],['m',mode]])document.querySelectorAll('[data-'+k+']').forEach(b=>b.classList.toggle('on',b.dataset[k]===v));
  document.getElementById('slow').classList.toggle('on',slow);document.getElementById('ref').classList.toggle('on',showRef);
  document.getElementById('anims').style.visibility=K==='crag'?'hidden':'';}
function view(k){VK=k;const port=innerWidth<innerHeight;let d,h,ty;
  if(K==='crag'){d=port?24:17;h=6;ty=1.2;}else if(K==='all'){d=port?6.5:4.6;h=1.1;ty=.35;}else{d=port?3.6:2.6;h=.8;ty=.35;}
  const P={front:[0,h,d],side:[d,h,0],back:[0,h,-d],three:[d*.7,h,d*.7],close:[d*.25,h*.7,d*.3]}[k];cam.position.set(...P);ctl.target.set(0,ty,0);ctl.update();}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{K=b.dataset.k;show();});
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;for(const L of live)play(L,mode!=='Die');ui();});
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};
document.getElementById('ref').onclick=()=>{showRef=!showRef;ref.visible=showRef;ui();};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;for(const L of live)L.mx.update(dt);ctl.update();r.render(sc,cam);});
show().then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load: '+e;});
window.__v={set:async(k,t,m,v,time)=>{if(k)K=k;if(t)T=t;await show();if(m){mode=m;for(const L of live){L.act=null;L.mx.stopAllAction();play(L,false);}}
  if(time!=null)for(const L of live)L.mx.setTime(time);if(v)view(v);ui();return true;},pause:on=>{for(const L of live)L.mx.timeScale=on?0:1;}};
