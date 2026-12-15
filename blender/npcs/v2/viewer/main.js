import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const NAMES={punk:'Street punk',vet:'Yard boss',scrap:'Rail yard scrapper',cscrap:'Camp scrapper',brute:'Scrapper in a gas mask'};
const VERS={crew:[['790','Top ~780'],['600','Top ~590'],['450','Top ~440'],['old','Old model']],brute:[['lo','Jab (in game)'],['sw','Crowbar swing']],punk:[['oh','Old hood 696'],['h999','Smoothed 696'],['h230','Smoothed 524'],['h160','Smoothed 384'],['old','Old model']]};
function vers(){const v=VERS[K]||VERS.crew;if(!v.some(x=>x[0]===T))T=v[K==='brute'?1:K==='punk'?0:1][0];
  const el=document.getElementById('vers');el.innerHTML=v.map(([t,l])=>`<button data-t="${t}">${l}</button>`).join('');
  el.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{T=b.dataset.t;show();});}
const r=new THREE.WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#2a2d33');sc.fog=new THREE.Fog('#2a2d33',9,20);
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',1.9));const dl=new THREE.DirectionalLight('#ffffff',1.7);dl.position.set(2,4,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.1,60);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=1;ctl.maxDistance=11;ctl.maxPolarAngle=Math.PI*.6;
const cv=document.createElement('canvas');cv.width=cv.height=128;const g2=cv.getContext('2d');g2.fillStyle='#6e6a60';g2.fillRect(0,0,128,128);
g2.strokeStyle='#57534b';g2.lineWidth=3;g2.strokeRect(1.5,1.5,125,125);for(let i=0;i<500;i++){g2.fillStyle=`rgba(0,0,0,${Math.random()*.07})`;g2.fillRect(Math.random()*128,Math.random()*128,2,2);}
const tx=new THREE.CanvasTexture(cv);tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(16,16);tx.colorSpace=THREE.SRGBColorSpace;
const ground=new THREE.Mesh(new THREE.PlaneGeometry(18.4,18.4),new THREE.MeshStandardMaterial({map:tx,roughness:1}));ground.rotation.x=-Math.PI/2;sc.add(ground);
let K='punk',T='h230',mode='Idle',slow=false,VK='three';const cache={},live=[];
const file=(k,t)=>'npc_'+k+'_'+t+'.txt';
async function load(k,t){const f=file(k,t);if(cache[f])return cache[f];
  const txt=await (await fetch(f)).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');let tris={},tot=0;
  g.scene.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.metalness=0;o.frustumCulled=false;
    const n=o.parent&&o.parent.type==='Group'&&o.parent.name?o.parent.name:o.name;const c=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;tris[n]=(tris[n]||0)+c;tot+=c;}});
  return cache[f]={g,tris,tot};}
function info(){const lines=[];for(const L of live){const tr=L.d.tris;const pick=Object.entries(tr).filter(([n])=>/^(Top_|Bottom_|Neck_|Gloves_|Hands|Shoes|Head|Gas_mask|Crowbar|Hood_up)/.test(n)).map(([n,c])=>n.replace(/^(Top|Bottom)_.*/,'$1')+' '+c);
  lines.push(NAMES[L.k]+(T==='old'?' (old)':'')+': '+pick.join(' · '));}
  document.getElementById('info').textContent=lines.join('\n');}
async function show(){vers();document.getElementById('load').style.display='block';
  if(T==='old'&&K==='cscrap')T='790';const ks=(K==='all'?['scrap','vet','cscrap','brute']:[K]).filter(k=>!(T==='old'&&(k==='cscrap'||k==='brute')));const ds=await Promise.all(ks.map(k=>load(k,K==='all'&&k==='brute'?'sw':T)));
  for(const L of live)sc.remove(L.root);live.length=0;
  ks.forEach((k,i)=>{const d=ds[i];const root=d.g.scene;root.position.set(ks.length>1?(i-(ks.length-1)/2)*1.15:0,0,0);sc.add(root);
    const mx=new THREE.AnimationMixer(root);const clips={};for(const a of d.g.animations)clips[a.name]=a;live.push({k,d,root,mx,clips,act:null});});
  for(const L of live)play(L,false);info();view(VK);document.getElementById('load').style.display='none';ui();}
function play(L,fade){const c=L.clips[mode];if(!c)return;const a=L.mx.clipAction(c);if(L.act===a)return;a.reset();if(mode==='Die'){a.setLoop(THREE.LoopOnce);a.clampWhenFinished=true;}a.play();
  if(L.act&&fade)L.act.crossFadeTo(a,.2,false);else if(L.act)L.act.stop();L.act=a;}
function ui(){for(const [k,v] of [['k',K],['t',T],['m',mode]])document.querySelectorAll('[data-'+k+']').forEach(b=>b.classList.toggle('on',b.dataset[k]===v));
  document.getElementById('slow').classList.toggle('on',slow);const o=document.querySelector('[data-t=old]');if(o)o.disabled=K==='cscrap';}
function view(k){VK=k;let H=1.75;if(live.length===1){const b=new THREE.Box3().setFromObject(live[0].root);H=b.max.y;}const port=innerWidth<innerHeight,wide=live.length>1,d=(port?4.6:3.6)*(wide?(live.length>3?2.1:1.55):1),h=1.25;
  const P={front:[0,h,d],side:[d,h,0],back:[0,h,-d],three:[d*.7,h,d*.7],close:[d*.3,H*.86,d*.3]}[k];cam.position.set(...P);ctl.target.set(0,k==='close'?H*.84:H*.57,0);ctl.update();}
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{K=b.dataset.k;show();});
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;for(const L of live)play(L,mode!=='Die');ui();});
document.getElementById('slow').onclick=()=>{slow=!slow;ui();};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>view(b.dataset.view));
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.fov=w<h?44:30;cam.updateProjectionMatrix();}
addEventListener('resize',size);size();
let last=performance.now();r.setAnimationLoop(t=>{let dt=Math.min(.05,(t-last)/1000);last=t;if(slow)dt*=.25;for(const L of live)L.mx.update(dt);ctl.update();r.render(sc,cam);});
show().then(()=>{window.ready=true;}).catch(e=>{document.getElementById('load').textContent='Could not load: '+e;});
window.__v={set:async(k,t,m,v,time)=>{if(k)K=k;if(t)T=t;await show();if(m){mode=m;for(const L of live){L.act=null;L.mx.stopAllAction();play(L,false);}}
  if(time!=null){for(const L of live){L.mx.setTime(time);}}if(v)view(v);ui();return true;},pause:on=>{for(const L of live)L.mx.timeScale=on?0:1;}};
