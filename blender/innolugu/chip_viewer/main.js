// Innolugu's eye chip and the wired machete and compound bow (18 Dec 2026): three triangle counts.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const VER=['A','B','C'],LBL={A:'A: most detail',B:'B: fewer triangles',C:'C: fewest'};
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#24272d');
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',2.2));const dl=new THREE.DirectionalLight('#ffffff',1.8);dl.position.set(1,2,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,20);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.08;ctl.maxDistance=5;
ctl.target.set(.14,0,0);cam.position.set(.14,.05,2.1);
let cur='A',spin=false;const G={},T={},leds=[];
const tris=o=>{let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3;});return n;};
const PL={chip:{p:[-.33,.2,0],rx:Math.PI/2,s:4},mwired:{p:[-.12,-.1,0],rx:Math.PI/2,s:1},bwired:{p:[.6,0,0],ry:Math.PI,s:1}};
function show(v){cur=v;for(const k in G)G[k].visible=k.endsWith('_'+v);ui();}
function ui(){const u=document.getElementById('ui');u.innerHTML='';
  for(const v of VER){const b=document.createElement('button');b.textContent=LBL[v]+' (chip '+(T['chip_'+v]||'?')+', added on a weapon '+(T['add_'+v]||'?')+' tris)';b.className=v===cur?'on':'';b.onclick=()=>show(v);u.appendChild(b);}
  for(const [l,f] of [['All',()=>{ctl.target.set(.14,0,0);cam.position.set(.14,.05,2.1);}],['Chip',()=>{ctl.target.set(-.33,.2,0);cam.position.set(-.33,.22,.42);}],['Machete',()=>{ctl.target.set(.02,-.1,0);cam.position.set(.02,-.06,.3);}],['Bow',()=>{ctl.target.set(.62,.12,0);cam.position.set(.5,.14,.3);}],[spin?'Stop':'Spin',()=>{spin=!spin;ui();}]]){
    const b=document.createElement('button');b.textContent=l;b.onclick=f;u.appendChild(b);}
  document.getElementById('t').textContent="Innolugu's eye chip (shown 4x size), the wired machete and the wired compound bow. Designed by Claude.";}
const glb=async f=>{const txt=await (await fetch(f)).text();return new GLTFLoader().parseAsync(Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer,'');};
(async()=>{for(const k of ['chip','mwired','bwired'])for(const v of VER){const g=await glb(k+'_'+v+'.txt'),o=g.scene,P=PL[k];
    const w=new THREE.Group();w.add(o);o.rotation.x=P.rx||0;o.rotation.y=P.ry||0;w.scale.setScalar(P.s);w.position.set(...P.p);sc.add(w);G[k+'_'+v]=w;
    o.traverse(m=>{if(m.isMesh){m.material.roughness=1;m.material.metalness=0;if(m.material.map)m.material.map.colorSpace=THREE.SRGBColorSpace;if(m.material.emissiveMap){m.material.emissiveMap.colorSpace=THREE.SRGBColorSpace;m.material.emissive.set('#ffffff');leds.push(m.material);}}});
    if(k==='chip')T['chip_'+v]=tris(o);if(k==='mwired'){let n=0;o.traverse(m=>{if(m.isMesh&&/_add/.test((m.parent&&m.parent.name)||'')+m.name)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3;});T['add_'+v]=n;}}
  show('A');window.READY=1;})();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
window.VIEW=(v,p,t)=>{show(v);if(t)ctl.target.set(...t);cam.position.set(...p);ctl.update();r.render(sc,cam);};
(function loop(t){requestAnimationFrame(loop);for(const m of leds)m.emissiveIntensity=.6+.4*Math.sin(t*.006);
  if(spin){const p=cam.position.clone().sub(ctl.target);p.applyAxisAngle(new THREE.Vector3(0,1,0),.006);cam.position.copy(ctl.target).add(p);}ctl.update();r.render(sc,cam);})(0);
