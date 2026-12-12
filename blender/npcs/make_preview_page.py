import base64,json,subprocess
NPCS=[('punk','Street punk',1.45,.95,4.6),('scrap','Scrapper',1.45,.95,4.6),('vet','Yard boss',1.5,1.05,5.0),('rat','Rat',.55,.12,1.3),('srat','Sewer rat',.62,.16,1.6),('coon','Raccoon',.7,.25,2.2)]
D={k:base64.b64encode(open('/home/claude/npc/glb/npc_%s.glb'%k,'rb').read()).decode() for k,*_ in NPCS}
JS=r'''
import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const DATA=%DATA%,NPCS=%NPCS%;
const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(devicePixelRatio,2));R.setSize(innerWidth,innerHeight);
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputColorSpace=THREE.SRGBColorSpace;document.body.appendChild(R.domElement);
const S=new THREE.Scene();const C=new THREE.PerspectiveCamera(35,innerWidth/innerHeight,.05,200);
const O=new OrbitControls(C,R.domElement);O.enablePan=false;O.minDistance=.6;O.maxDistance=14;O.minPolarAngle=.2;O.maxPolarAngle=1.45;O.enableDamping=true;
const T=1.1,G=new THREE.Group();S.add(G);
function hash(x,y){const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s);}
for(let x=-7;x<=7;x++)for(let z=-7;z<=7;z++){let c,h=0;if(z<=-3){c=new THREE.Color(.13,.13,.15);}else if(z===-2){c=new THREE.Color(.36,.35,.34);h=.12;}else if(z<=4){c=new THREE.Color(.42,.41,.40);h=.12;}else{c=new THREE.Color(.18,.24,.14);h=.06;}
 c.offsetHSL(0,0,(hash(x,z)-.5)*.04);const m=new THREE.Mesh(new THREE.BoxGeometry(T*.985,.2,T*.985),new THREE.MeshStandardMaterial({color:c,roughness:.95}));m.position.set(x*T,h-.1,z*T);m.receiveShadow=true;G.add(m);}
const hemi=new THREE.HemisphereLight(0xdfe8ff,0x20202a,1.3);S.add(hemi);
const sun=new THREE.DirectionalLight(0xfff3e0,2.4);sun.position.set(4,8,5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-4,right:4,top:4,bottom:-4});S.add(sun);
let night=false;function setTod(){document.getElementById('tod').textContent=night?'Night':'Day';
 if(night){S.background=new THREE.Color(0x0b0d1a);S.fog=new THREE.Fog(0x0b0d1a,9,22);hemi.intensity=.8;hemi.color.set(0x8a9ad8);sun.color.set(0x9db0ff);sun.intensity=.8;}
 else{S.background=new THREE.Color(0x9fb6cc);S.fog=new THREE.Fog(0x9fb6cc,14,30);hemi.intensity=1.3;hemi.color.set(0xdfe8ff);sun.color.set(0xfff3e0);sun.intensity=2.4;}}
setTod();document.getElementById('tod').onclick=()=>{night=!night;setTod();};
const LOADED={};let cur=null,mixer=null,CL={},act=null,mode='Idle',ts=1;
const $=id=>document.getElementById(id);
function load(k,cb){if(LOADED[k])return cb(LOADED[k]);const bin=Uint8Array.from(atob(DATA[k]),c=>c.charCodeAt(0)).buffer;
 new GLTFLoader().parse(bin,'',g=>{const o=g.scene;o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;for(const mt of[].concat(m.material)){if(mt){mt.metalness=0;mt.roughness=Math.max(mt.roughness,.85);}}}});
  let n=0;o.traverse(m=>{if(m.isMesh&&m.visible)n+=m.geometry.index?m.geometry.index.count/3:m.geometry.attributes.position.count/3;});
  LOADED[k]={scene:o,anims:g.animations,tris:Math.round(n)};cb(LOADED[k]);},e=>{$('err').style.display='grid';$('err').textContent='Could not load the model: '+e;});}
function pick(i){const[k,name,sp,ty,dist]=NPCS[i];document.querySelectorAll('#who button').forEach((b,j)=>b.classList.toggle('on',j===i));
 load(k,L=>{if(cur)S.remove(cur);cur=L.scene;cur.position.set(0,.12,0);cur.rotation.y=0;S.add(cur);mixer=new THREE.AnimationMixer(cur);CL={};
  for(const a of L.anims)CL[a.name]=mixer.clipAction(a);act=null;SPEEDK=sp;O.target.set(0,.12+ty,0);view(VW,dist);
  $('info').textContent=name+': '+L.tris.toLocaleString()+' triangles. Drag to turn the camera, scroll or pinch to zoom.';setMode(mode==='Die'?'Idle':mode);});}
let SPEEDK=1.45,VW=3,DIST=4.6;
function view(v,d){VW=v;if(d)DIST=d;const a=[0,Math.PI/2,Math.PI,Math.PI/4][v];const t=O.target;C.position.set(t.x+DIST*Math.sin(-a)*.95,t.y+DIST*.32,t.z-DIST*Math.cos(a)*.95);O.update();
 document.querySelectorAll('#views button').forEach((b,j)=>b.classList.toggle('on',j===v));}
function setMode(m){mode=m;document.querySelectorAll('#acts button').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
 const a=CL[m];if(!a)return;a.reset();a.setEffectiveTimeScale(1);a.setEffectiveWeight(1);
 if(m==='Die'){a.setLoop(THREE.LoopOnce,1);a.clampWhenFinished=true;}else if(m==='Attack'||m==='Hit'){a.setLoop(THREE.LoopRepeat,Infinity);}else a.setLoop(THREE.LoopRepeat,Infinity);
 if(act&&act!==a){a.play();act.crossFadeTo(a,m==='Hit'?.08:.2,false);}else a.play();act=a;}
NPCS.forEach(([k,name],i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>pick(i);$('who').appendChild(b);});
for(const[m,lab]of[['Idle','Idle'],['Walk','Walk'],['Attack','Attack'],['Hit','Get hit'],['Die','Die']]){const b=document.createElement('button');b.textContent=lab;b.dataset.m=m;b.onclick=()=>setMode(m);$('acts').appendChild(b);}
['Front','Side','Back','3/4'].forEach((l,v)=>{const b=document.createElement('button');b.textContent=l;b.onclick=()=>view([0,1,2,3][v]);$('views').appendChild(b);});
$('slow').onclick=e=>{ts=ts===1?.25:1;e.target.classList.toggle('on',ts!==1);};
addEventListener('resize',()=>{C.aspect=innerWidth/innerHeight;C.updateProjectionMatrix();R.setSize(innerWidth,innerHeight);});
let GOFF=0;const clk=new THREE.Clock();(function loop(){requestAnimationFrame(loop);const dt=clk.getDelta()*ts;if(mixer)mixer.update(dt);
 const sp=mode==='Walk'?SPEEDK:0;GOFF=(GOFF+sp*dt)%(2*T);G.position.z=-GOFF;O.update();R.render(S,C);})();
pick(0);
'''
html=r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Marlowe NPC animations</title>
<style>html,body{margin:0;height:100%;background:#0b0b12;overflow:hidden;font:13px/1.3 system-ui,sans-serif;color:#d8d4cc}
canvas{display:block;touch-action:none}#ui{position:fixed;left:10px;top:10px;right:10px;display:flex;flex-direction:column;gap:6px}
.row{display:flex;gap:6px;flex-wrap:wrap}button{background:#1c1b24;color:#d8d4cc;border:1px solid #3a3846;border-radius:6px;padding:7px 11px;font:inherit}
button.on{background:#4a4760;border-color:#6a6688}#info{position:fixed;left:10px;bottom:10px;opacity:.85;background:rgba(20,19,26,.7);padding:4px 8px;border-radius:6px}#err{position:fixed;inset:0;display:none;place-items:center;padding:30px;text-align:center}</style>
</head><body><div id="ui"><div class="row" id="who"></div><div class="row" id="acts"></div><div class="row"><span class="row" id="views"></span><button id="slow">Slow</button><button id="tod">Day</button></div></div>
<div id="info"></div><div id="err"></div>
<script>%BUNDLE%</script></body></html>'''
B='/home/claude/bld'
open(B+'/npc.js','w').write(JS.replace('%DATA%',json.dumps(D)).replace('%NPCS%',json.dumps(NPCS)))
subprocess.run(['npx','esbuild','npc.js','--bundle','--minify','--format=iife','--outfile=npc_out.js'],cwd=B,check=True)
bun=open(B+'/npc_out.js').read().replace('</script','<\\/script')
out='/mnt/project-files/Marlowe/npcs/Marlowe NPC animations.html'
open(out,'w').write(html.replace('%BUNDLE%',bun));print(out)
