import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
{
/* Manny's gold chain viewer (15 Dec 2026): Manny as the game dresses him (heavy body, Hawaiian shirt, dark jeans, bald) with each chain build. */
const $=id=>document.getElementById(id);
const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(2,devicePixelRatio));R.outputColorSpace=THREE.SRGBColorSpace;$('view').appendChild(R.domElement);
const scene=new THREE.Scene();scene.background=new THREE.Color('#2b2d31');
const cam=new THREE.PerspectiveCamera(30,1,.05,50);const ctl=new OrbitControls(cam,R.domElement);ctl.enableDamping=true;ctl.minDistance=.3;ctl.maxDistance=7;
scene.add(new THREE.HemisphereLight('#f4f1ea','#4a4640',1.5));const sun=new THREE.DirectionalLight('#fff6e8',2.3);sun.position.set(1.5,3,2.5);scene.add(sun);
const rim=new THREE.DirectionalLight('#cfe0ff',.9);rim.position.set(-2,2,-2.5);scene.add(rim);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.2,48),new THREE.MeshLambertMaterial({color:'#3a3c41'}));floor.rotation.x=-Math.PI/2;scene.add(floor);
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),toh=a=>'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');
const mixc=(a,b,t)=>{a=hx(a);b=hx(b);return toh(a.map((v,i)=>v+(b[i]-v)*t));},shc=(a,k)=>toh(hx(a).map(v=>v*k));
const SK='#c89a72',LEG='#3a3a44',SH='#1a1a1a';
const COL={skin:SK,lip:mixc(SK,'#2e1814',.7),brow:shc('#3a2a20',.68),jeans:LEG,jeans_seam:shc(LEG,.82),shoe:SH,laces:shc(SH,.86),sole:shc(SH,.6),hawaii_collar:'#dbdbdb'};
const NAMES=window.CHAIN_NAMES||{};
let model,mixer,ACT={},cur,CH={},SHIRT=[],ST={chain:null,play:true,shirt:true};
function fit(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',fit);fit();
const bin=atob(window.GLB),buf=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)buf[i]=bin.charCodeAt(i);
const tris=o=>(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;
new GLTFLoader().parse(buf.buffer,'',g=>{model=g.scene;scene.add(model);
  model.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;
    for(const m of [].concat(o.material)){m.roughness=m.name.startsWith('chain')?.45:1;m.metalness=0;const n=m.name.split('.')[0];if(COL[n])m.color.set(COL[n]);}
    if(o.name.startsWith('Skin_'))o.visible=false;if(o.name.startsWith('Top_hawaii')||(o.parent&&o.parent.name==='Top_hawaii'))SHIRT.push(o);
    const c=(o.parent&&o.parent.name.startsWith('Chain_'))?o.parent.name:o.name.startsWith('Chain_')?o.name.replace(/_\d+$/,''):null;
    if(c){const k=c.slice(6);(CH[k]=CH[k]||[]).push(o);}
    const d=o.morphTargetDictionary;if(d)for(const [n,i] of Object.entries(d))o.morphTargetInfluences[i]=(n==='Heavy'||n==='Fit_hawaii')?1:0;});
  const keys=Object.keys(CH).sort();$('chain').innerHTML=keys.map(k=>`<option value="${k}">${NAMES[k]||k}</option>`).join('')+'<option value="">No chain</option>';
  ST.chain=window.START||keys[0];$('chain').value=ST.chain;
  mixer=new THREE.AnimationMixer(model);for(const c of g.animations)ACT[c.name]=mixer.clipAction(c);
  setPose('Relaxed');view('close');apply();$('load').remove();window.ready=true;});
function apply(){for(const o of SHIRT)o.visible=ST.shirt;$('shirt').textContent=ST.shirt?'Shirt: on':'Shirt: off';for(const [k,l] of Object.entries(CH))for(const o of l)o.visible=k===ST.chain;
  const n=(CH[ST.chain]||[]).reduce((a,o)=>a+tris(o),0);$('stats').textContent=ST.chain?`${NAMES[ST.chain]||ST.chain}: ${n} triangles`:'No chain';$('play').textContent=ST.play?'Pause':'Play';}
function setPose(p){const a=ACT[p];if(!a)return;a.reset().play();if(cur&&cur!==a)a.crossFadeFrom(cur,.25,false);cur=a;}
const VIEWS={close:[[.42,1.42,.95],1.3],front:[[0,1.4,1.4],1.28],three:[[1,1.5,1],1.28],side:[[1.4,1.4,0],1.28],back:[[0,1.5,-1.3],1.3],full:[[2.2,1.4,2.4],.95]};
function view(k){const [p,y]=VIEWS[k];cam.position.set(...p);ctl.target.set(0,y,0);ctl.update();}
$('chain').onchange=e=>{ST.chain=e.target.value;apply();};$('pose').onchange=e=>setPose(e.target.value);
$('shirt').onclick=()=>{ST.shirt=!ST.shirt;apply();};window.__shirt=v=>{ST.shirt=v;apply();};
$('play').onclick=()=>{ST.play=!ST.play;apply();};$('vw').onchange=e=>view(e.target.value);
window.__set=(c,p,t,v,cp,tg)=>{if(c!==undefined){ST.chain=c;apply();}if(p){mixer.stopAllAction();cur=null;setPose(p);}ST.play=false;mixer.setTime(t||0);if(v)view(v);if(cp){cam.position.set(...cp);ctl.target.set(...tg);}ctl.update();R.render(scene,cam);};
const clock=new THREE.Clock();R.setAnimationLoop(()=>{const dt=clock.getDelta();if(mixer)mixer.update(ST.play?dt:0);ctl.update();R.render(scene,cam);});
}
