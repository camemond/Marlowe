// Innolugu's hair preview (18 Dec 2026): three triangle counts of one design, on his stand-in body. Drag to turn, pinch/scroll to zoom.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const VER=(window.VERS||[['Hair_inno','A: most detail'],['Hair_innoB','B: fewer triangles'],['Hair_innoC','C: fewest triangles']]);
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#262a30');
sc.add(new THREE.HemisphereLight('#ffffff','#5a5a5a',2.2));const dl=new THREE.DirectionalLight('#ffffff',1.6);dl.position.set(1.5,3,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(30,1,.01,40);const ctl=new OrbitControls(cam,r.domElement);ctl.enablePan=false;ctl.minDistance=.3;ctl.maxDistance=8;
ctl.target.set(0,1.55,0);cam.position.set(0,1.62,2.4);
sc.add(new THREE.GridHelper(2,20,'#4a4f57','#353940'));
let cur=0,spin=false,model=null;const hairs={};
function tris(o){let n=0;o.traverse(m=>{if(m.isMesh)n+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3;});return n;}
function show(i){cur=i;for(const [k] of VER)if(hairs[k])hairs[k].visible=k===VER[i][0];ui();}
function ui(){const u=document.getElementById('ui');u.innerHTML='';
  VER.forEach(([k,l],i)=>{const b=document.createElement('button');b.textContent=l+(hairs[k]?' ('+tris(hairs[k])+' tris)':'');b.className=i===cur?'on':'';b.onclick=()=>show(i);u.appendChild(b);});
  for(const [l,f] of [['Front',()=>{cam.position.set(0,1.62,2.4);}],['Side',()=>{cam.position.set(2.4,1.62,0);}],['Back',()=>{cam.position.set(0,1.9,-2.4);}],['Close',()=>{const d=cam.position.clone().sub(ctl.target).setLength(1.1);cam.position.copy(ctl.target).add(d);}],[spin?'Stop':'Spin',()=>{spin=!spin;ui();}]]){
    const b=document.createElement('button');b.textContent=l;b.onclick=f;u.appendChild(b);}
  document.getElementById('t').textContent="Innolugu's hair, copied from Cam's photo (built by Claude). Drag to turn.";}
(async()=>{const txt=await (await fetch('inno_hair.txt')).text();const buf=Uint8Array.from(atob(txt.trim()),c=>c.charCodeAt(0)).buffer;
  const g=await new GLTFLoader().parseAsync(buf,'');model=g.scene;sc.add(model);
  model.traverse(o=>{if(o.isMesh){if(o.material&&o.material.map)o.material.map.colorSpace=THREE.SRGBColorSpace;o.material.roughness=1;o.material.metalness=0;o.frustumCulled=false;}
    for(const [k] of VER){if(o.name===k||(o.parent&&o.parent.name===k&&!o.isBone))hairs[k]=o.name===k?o:o.parent;}});
  show(0);window.READY=1;})();
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
window.VIEW=(i,p)=>{show(i);cam.position.set(...p);ctl.update();r.render(sc,cam);};
(function loop(){requestAnimationFrame(loop);if(spin){const a=.006,p=cam.position.clone().sub(ctl.target);p.applyAxisAngle(new THREE.Vector3(0,1,0),a);cam.position.copy(ctl.target).add(p);}ctl.update();r.render(sc,cam);})();
