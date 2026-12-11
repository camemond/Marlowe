import base64
glb=base64.b64encode(open('/home/claude/work/blender/kit/Marlowe player relaxed.glb','rb').read()).decode()
JS=r'''
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const GLB='%GLB%';
const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(devicePixelRatio,2));R.setSize(innerWidth,innerHeight);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputColorSpace=THREE.SRGBColorSpace;document.body.appendChild(R.domElement);
const S=new THREE.Scene();const C=new THREE.PerspectiveCamera(35,innerWidth/innerHeight,.1,200);
const O=new OrbitControls(C,R.domElement);O.enablePan=false;O.minDistance=2.2;O.maxDistance=14;O.minPolarAngle=.35;O.maxPolarAngle=1.38;O.enableDamping=true;
O.target.set(0,.95,0);C.position.set(3.6,3.1,5.2);O.update();
// ground: a small patch of Marlowe, 1.1 m tiles. Asphalt road, kerb, sidewalk slabs, a strip of grass
const T=1.1,G=new THREE.Group();S.add(G);
const mats={};const M=c=>mats[c]||(mats[c]=new THREE.MeshStandardMaterial({color:c,roughness:.95}));
function hash(x,y){const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s);}
for(let x=-7;x<=7;x++)for(let z=-7;z<=7;z++){
  let c,h=0;if(z<=-3){c=new THREE.Color(.13,.13,.15);}else if(z===-2){c=new THREE.Color(.36,.35,.34);h=.12;}else if(z<=4){c=new THREE.Color(.42,.41,.40);h=.12;}else{c=new THREE.Color(.18,.24,.14);h=.06;}
  c.offsetHSL(0,0,(hash(x,z)-.5)*.04);
  const m=new THREE.Mesh(new THREE.BoxGeometry(T*.985,.2,T*.985),new THREE.MeshStandardMaterial({color:c,roughness:.95}));m.position.set(x*T,h-.1,z*T);m.receiveShadow=true;G.add(m);}
// road line
for(let x=-7;x<=7;x+=2){const m=new THREE.Mesh(new THREE.BoxGeometry(T*.7,.01,.08),M(0xb8a44a));m.position.set(x*T,.005,-5*T);G.add(m);}
// a streetlamp on the kerb
const lamp=new THREE.Group();const pole=new THREE.Mesh(new THREE.CylinderGeometry(.05,.07,4.2,8),M(0x2a2a30));pole.position.y=2.1;pole.castShadow=true;lamp.add(pole);
const arm=new THREE.Mesh(new THREE.BoxGeometry(.9,.06,.08),M(0x2a2a30));arm.position.set(-.42,4.15,0);lamp.add(arm);
const bulb=new THREE.Mesh(new THREE.BoxGeometry(.32,.08,.18),new THREE.MeshBasicMaterial({color:0xffd9a0}));bulb.position.set(-.8,4.08,0);lamp.add(bulb);
lamp.position.set(-1.6*T,.12,-2*T);lamp.rotation.y=Math.PI;G.add(lamp);
const lampL=new THREE.SpotLight(0xffc98a,0,14,.95,.6,1.6);lampL.position.set(-1.6*T+.8,4.05,-2*T);lampL.target.position.set(.2,0,-.6);lampL.castShadow=true;lampL.shadow.mapSize.set(1024,1024);S.add(lampL,lampL.target);
// sky, sun / moon
const hemi=new THREE.HemisphereLight(0x9fb4ff,0x20202a,.4);S.add(hemi);
const sun=new THREE.DirectionalLight(0xffffff,1);sun.position.set(4,8,5);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{left:-6,right:6,top:6,bottom:-6});S.add(sun);
let night=true;function setTod(){night=!night;document.getElementById('tod').textContent=night?'Night':'Day';
  if(night){S.background=new THREE.Color(0x0b0d1a);S.fog=new THREE.Fog(0x0b0d1a,9,22);hemi.intensity=.7;hemi.color.set(0x8a9ad8);sun.color.set(0x9db0ff);sun.intensity=.6;lampL.intensity=16;bulb.material.color.set(0xffd9a0);}
  else{S.background=new THREE.Color(0x9fb6cc);S.fog=new THREE.Fog(0x9fb6cc,14,30);hemi.intensity=1.3;hemi.color.set(0xdfe8ff);sun.color.set(0xfff3e0);sun.intensity=2.4;lampL.intensity=0;bulb.material.color.set(0x8a8578);}}
night=true;setTod();document.getElementById('tod').onclick=setTod;
// the player
let mixer,act,player;const bin=Uint8Array.from(atob(GLB),c=>c.charCodeAt(0)).buffer;
new GLTFLoader().parse(bin,'',g=>{player=g.scene;player.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;if(o.material){o.material.roughness=o.name.startsWith('Hair_')||(o.parent&&o.parent.name.startsWith('Hair_'))?1:.9;o.material.metalness=0;}}});
  S.add(player);player.position.y=.12;mixer=new THREE.AnimationMixer(player);
  HAIRS=[];player.traverse(o=>{if(HN[o.name]&&!HAIRS.find(h=>h.name===o.name))HAIRS.push(o);});player.traverse(o=>{if(o.isMesh)for(const m of[].concat(o.material)){if(!m||!m.name)continue;(MATS[m.name]=MATS[m.name]||[]).includes(m)||MATS[m.name].push(m);}});applyLook();
  setHair(0);player.traverse(o=>{if(BN[o.name]&&!BEARDS.find(b=>b.name===o.name))BEARDS.push(o);});const ord=(L,K)=>L.sort((p,q)=>Object.keys(K).indexOf(p.name)-Object.keys(K).indexOf(q.name));ord(HAIRS,HN);ord(BEARDS,BN);setHair(0);setBeard(-1);
  CL={};for(const a of g.animations)CL[a.name]=mixer.clipAction(a);window.CLN=Object.keys(CL);setMode('Relaxed');
  let n=0;const inHair=o=>{for(let p=o;p;p=p.parent)if(p.name&&(p.name.startsWith('Hair_')||p.name.startsWith('Beard_')))return true;return false;};player.traverse(o=>{if(o.isMesh&&!inHair(o))n+=o.geometry.index?o.geometry.index.count/3:o.geometry.attributes.position.count/3;});
  document.getElementById('info').textContent='Drag to turn the camera, scroll or pinch to zoom. Player: '+Math.round(n).toLocaleString()+' triangles before hair and facial hair (a haircut adds about 170-280, facial hair 140-170).';
},e=>{const d=document.getElementById('err');d.style.display='grid';d.textContent='Could not load the model: '+e;});
let HAIRS=[],hi=0;const HN={Hair_buzz:'Buzz cut',Hair_crew:'Crew cut',Hair_part:'Side part',Hair_tcrop:'Textured crop',Hair_swept:'Swept back',Hair_messy:'Messy medium',Hair_long:'Shoulder length',Hair_tied:'Tied back',Hair_recede:'Receding hairline'};
function setHair(i){hi=i%(HAIRS.length+1);HAIRS.forEach((h,k)=>h.visible=k===hi);document.getElementById('hair').textContent='Hair: '+(hi<HAIRS.length?HN[HAIRS[hi].name]:'Shaved');}
document.getElementById('hair').onclick=()=>setHair(hi+1);
// ---- colours: hair, skin, top, pants, shoes. Materials are found by their Blender names ----
const PAL={hair:[['Black','#1e1a17'],['Dark brown','#3e2a1e'],['Brown','#5e4330'],['Light brown','#8a6a4a'],['Dark blond','#a8875a'],['Blond','#c8aa72'],['Auburn','#7a3a22'],['Grey','#8e8a86'],['White','#d4d0ca']],
 skin:[['Very light','#f1d3bd'],['Light','#e0b896'],['Medium','#c99a76'],['Tan','#a8714f'],['Brown','#7d4f35'],['Dark','#523224']],
 top:[['Olive','#556040'],['Charcoal','#34363a'],['Navy','#2c3a58'],['Burgundy','#5e2830'],['Grey','#7a7c80'],['Tan','#9a8462'],['Black','#1e1e22'],['Forest','#2e4a36']],
 pants:[['Denim','#34425e'],['Dark denim','#252e44'],['Black','#1e1e22'],['Khaki','#8a7a5a'],['Olive','#4e5238'],['Grey','#5a5c62']],
 shoes:[['White','#e8e4dc'],['Black','#222224'],['Grey','#8a8c90'],['Tan','#9a7a52'],['Red','#8e2a2a']]};
const LK={hair:'#8a6a4a',skin:'#c99a76',top:'#556040',pants:'#34425e',shoes:'#e8e4dc'};
try{Object.assign(LK,JSON.parse(localStorage.getItem('marlowe3d-look')||'{}'));}catch(e){}
const hx=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),toh=a=>'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');
const mixc=(a,b,t)=>{a=hx(a);b=hx(b);return toh(a.map((v,i)=>v+(b[i]-v)*t));},shc=(a,k)=>{a=hx(a);return toh(a.map(v=>v*k));};
let MATS={};
function applyLook(){if(!player)return;const h=LK.hair,sk=LK.skin,set=(n,c)=>{(MATS[n]||[]).forEach(m=>m.color.set(c));};
 set('hair',h);set('hair_2side',h);set('beard',mixc(h,shc(h,.55),.35));set('brow',shc(h,.68));
 set('stubble',mixc(sk,h,.45));set('buzz',mixc(sk,h,.55));set('beard_stubble',mixc(sk,h,.42));
 set('skin',sk);set('lip',mixc(sk,'#2e1814',.7));set('beard_mouth',mixc(mixc(h,shc(h,.55),.35),'#1a100c',.55));
 set('hoodie',LK.top);set('hoodie_rib',shc(LK.top,.84));set('jeans',LK.pants);set('jeans_seam',shc(LK.pants,.82));
 set('shoe',LK.shoes);set('laces',shc(LK.shoes,.86));set('sole',LK.shoes==='#e8e4dc'?'#8e8a84':shc(LK.shoes,.6));
 try{localStorage.setItem('marlowe3d-look',JSON.stringify(LK));}catch(e){}
 document.querySelectorAll('#cp .s').forEach(b=>b.classList.toggle('on',LK[b.dataset.k]===b.dataset.c));}
(function(){const cp=document.getElementById('cp');for(const[k,lab]of[['hair','Hair'],['skin','Skin'],['top','Top'],['pants','Pants'],['shoes','Shoes']]){
 const r=document.createElement('div');r.className='r';r.innerHTML='<span class="l">'+lab+'</span>';
 for(const[n,c]of PAL[k]){const b=document.createElement('div');b.className='s';b.title=n;b.style.background=c;b.dataset.k=k;b.dataset.c=c;b.onclick=()=>{LK[k]=c;applyLook();};r.appendChild(b);}
 cp.appendChild(r);}
 document.getElementById('colb').onclick=e=>{const on=cp.style.display!=='block';cp.style.display=on?'block':'none';e.target.classList.toggle('on',on);};})();
let BEARDS=[],bi=-1;const BN={Beard_stubble:'Stubble',Beard_stache:'Moustache and stubble',Beard_short:'Short beard',Beard_full:'Full beard',Beard_mustache:'Moustache'};
function setBeard(i){bi=i>=BEARDS.length?-1:i;BEARDS.forEach((b,k)=>b.visible=k===bi);document.getElementById('beard').textContent='Face: '+(bi<0?'Clean shaven':BN[BEARDS[bi].name]);}
document.getElementById('beard').onclick=()=>setBeard(bi+1);
let CL={},mode='Relaxed',tp=false,cur=null;const SPEED={Relaxed:0,Walk:1.45,Jog:2.6};
function setMode(m){mode=m;tp=false;document.getElementById('pose').classList.remove('on');
  for(const[id,n]of[['idle','Relaxed'],['walk','Walk'],['jog','Jog']])document.getElementById(id).classList.toggle('on',n===m);
  const a=CL[m];if(!a)return;if(cur&&cur!==a){a.reset().play();cur.crossFadeTo(a,.25,false);}else a.play();cur=a;}
for(const[id,n]of[['idle','Relaxed'],['walk','Walk'],['jog','Jog']])document.getElementById(id).onclick=()=>setMode(n);
document.getElementById('pose').onclick=e=>{tp=!tp;e.target.classList.toggle('on',tp);if(tp){mixer.stopAllAction();cur=null;player.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.pose();});}else setMode(mode);};
let spin=false;document.getElementById('spin').onclick=e=>{spin=!spin;e.target.classList.toggle('on',spin);};
addEventListener('resize',()=>{C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();R.setSize(innerWidth,innerHeight);});
let GOFF=0;const clk=new THREE.Clock();(function loop(){requestAnimationFrame(loop);const dt=clk.getDelta();if(spin&&player)player.rotation.y+=dt*.6;if(mixer&&!tp)mixer.update(dt);const sp=tp?0:SPEED[mode];GOFF=(GOFF+sp*dt)%(2*T);G.position.z=-GOFF;O.update();R.render(S,C);})();
window.__qa=e=>eval(e);
'''
html=r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Marlowe 3D test</title>
<style>html,body{margin:0;height:100%;background:#0b0b12;overflow:hidden;font:13px/1.3 system-ui,sans-serif;color:#d8d4cc}
canvas{display:block;touch-action:none}#ui{position:fixed;left:10px;top:10px;display:flex;gap:6px;flex-wrap:wrap}
button{background:#1c1b24;color:#d8d4cc;border:1px solid #3a3846;border-radius:6px;padding:7px 11px;font:inherit}
button.on{background:#3a3846}#info{position:fixed;left:10px;bottom:10px;opacity:.75}#cp{position:fixed;left:10px;top:54px;display:none;background:rgba(20,19,26,.92);border:1px solid #3a3846;border-radius:8px;padding:8px 10px;max-width:calc(100vw - 40px)}#cp .r{display:flex;align-items:center;gap:6px;margin:5px 0;flex-wrap:wrap}#cp .l{width:46px;font-size:12px;opacity:.8}#cp .s{width:24px;height:24px;border-radius:5px;border:2px solid transparent;cursor:pointer}#cp .s.on{border-color:#fff}#err{position:fixed;inset:0;display:none;place-items:center;padding:30px;text-align:center}</style>
</head><body><div id="ui"><button id="tod" class="on">Night</button><button id="idle" class="on">Stand</button><button id="walk">Walk</button><button id="jog">Jog</button><button id="pose">T-pose</button><button id="spin">Turn</button><button id="hair">Hair: Buzz cut</button><button id="beard">Face: Clean shaven</button><button id="colb">Colours</button></div>
<div id="cp"></div><div id="info">Drag to turn the camera, scroll or pinch to zoom.</div><div id="err"></div>
<script>%BUNDLE%</script></body></html>'''
import subprocess
src=JS.replace("'three/addons/","'three/examples/jsm/")
open('/home/claude/work/blender/web/b/main.js','w').write(src.replace('%GLB%',glb))
subprocess.run(['npx','esbuild','main.js','--bundle','--minify','--format=iife','--outfile=out.js'],cwd='/home/claude/work/blender/web/b',check=True)
bun=open('/home/claude/work/blender/web/b/out.js').read().replace('</script','<\\/script')
open('/home/claude/out/Marlowe 3D test.html','w').write(html.replace('%BUNDLE%',bun))
print(len(html)+len(glb))
