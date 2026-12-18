// Innolugu's copies preview (18 Dec 2026; the plan: "six flickering copies of himself made by his eyes; die in one hit").
// Designed by Claude, no reference. His eyes fire six thin beams; a copy builds up from the feet where each lands,
// walks at you and backhands like him. One hit and it breaks apart. Every copy flickers out for a moment now and then.
//   A hologram: see-through, cyan at the feet to purple at the head, scan lines, bright edges.
//   B glitch double: solid, a little washed out, bands of the body jump sideways, cyan/purple edges.
//   C shade: almost black, a faint cyan/purple edge, only the eyes bright.
// Height (Cam picked A low, "make them 50% shorter"): half size all over (default), half height squashed, or full.
// Sizes: full 4,103 triangles a copy, mid 2,237, low 1,237 (his own model stays full).
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {clone as skClone} from 'three/examples/jsm/utils/SkeletonUtils.js';
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.outputColorSpace=THREE.SRGBColorSpace;
document.getElementById('v').appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color('#15120e');sc.fog=new THREE.Fog('#15120e',10,22);
sc.add(new THREE.HemisphereLight('#c8c0b4','#3a3028',1.3));const dl=new THREE.DirectionalLight('#ffd9a8',1.4);dl.position.set(2,5,3);sc.add(dl);
const cam=new THREE.PerspectiveCamera(34,1,.05,60);cam.position.set(4.2,3.4,5.6);const ctl=new OrbitControls(cam,r.domElement);ctl.target.set(0,.9,-.3);ctl.enablePan=false;ctl.minDistance=1.2;ctl.maxDistance=14;ctl.maxPolarAngle=Math.PI*.5;
const floor=new THREE.Mesh(new THREE.CircleGeometry(9,48),new THREE.MeshStandardMaterial({color:'#4a4036',roughness:1}));floor.rotation.x=-Math.PI/2;sc.add(floor);
const b64=s=>{const t=atob(s),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u.buffer;};
const ST={msg:'Loading Innolugu...',err:''};
function status(){const e=document.getElementById('t');e.textContent=ST.err?('Problem: '+ST.err):ST.msg;e.style.color=ST.err?'#ff8a7a':'';}
function fail(where,e){ST.err=where+': '+(e&&e.message||e);status();console.error(where,e);}
addEventListener('error',e=>fail('script',e.error||e.message));addEventListener('unhandledrejection',e=>fail('script',e.reason));
// ---- "you": a plain stand-in
const you=new THREE.Group();const YM=new THREE.MeshStandardMaterial({color:'#7d8490',roughness:1});
const yb=new THREE.Mesh(new THREE.CapsuleGeometry(.2,.95,4,12),YM);yb.position.y=.75;you.add(yb);const yh=new THREE.Mesh(new THREE.SphereGeometry(.12,16,12),YM);yh.position.y=1.62;you.add(yh);
you.position.set(0,0,1.2);sc.add(you);
(()=>{const c=document.createElement('canvas');c.width=128;c.height=48;const x=c.getContext('2d');x.font='bold 28px system-ui';x.fillStyle='#fff';x.textAlign='center';x.fillText('You',64,34);
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c),depthTest:false}));s.scale.set(.5,.19,1);s.position.y=2.0;you.add(s);})();
function radial(){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);
  for(const [a,b] of [[0,'rgba(255,255,255,1)'],[.25,'rgba(255,255,255,.6)'],[.6,'rgba(255,255,255,.14)'],[1,'rgba(255,255,255,0)']])g.addColorStop(a,b);x.fillStyle=g;x.fillRect(0,0,64,64);return new THREE.CanvasTexture(c);}
const TX=radial();
const spr=(col,s,op=1)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:TX,color:col,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:op}));m.scale.setScalar(s);return m;};
const CY=new THREE.Color('#38e8ff'),PU=new THREE.Color('#b24bff');
// ---- the copy material: the model's own material with the look added in its shader
const LOOKS={A:0,B:1,C:2};
const VS=`uniform float uT,uLook,uSeed,uGl,uH;varying float vWY;varying float vLX;\n`;
const FS=`uniform float uT,uLook,uSeed,uRev,uDis,uFl,uEye,uH;uniform vec3 cC,cP;varying float vWY;varying float vLX;\n`;
function copyMat(m,U){const q=m.clone();q.roughness=1;q.metalness=0;
  q.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
    s.vertexShader=VS+s.vertexShader.replace('#include <project_vertex>',`
      vec4 cw=modelMatrix*vec4(transformed,1.);vWY=cw.y/uH;vLX=position.x;
      float band=floor(vWY*11.);float h=fract(sin(band*12.9898+floor(uT*9.)*78.233+uSeed)*43758.5453);
      if(uLook==1.&&h>.87-uGl*.4)transformed.x+=(fract(h*17.)-.5)*(.16+uGl*.5);
      #include <project_vertex>`);
    s.fragmentShader=FS+s.fragmentShader.replace('#include <dithering_fragment>',`#include <dithering_fragment>
      float wy=vWY;if(wy>uRev)discard;
      float bb=floor(wy*26.);float hh=fract(sin(bb*91.7+uSeed*3.1)*4375.5);if(hh<uDis)discard;
      vec3 V=normalize(vViewPosition);float fr=pow(1.-abs(dot(normalize(vNormal),V)),2.);
      vec3 tint=mix(cC,cP,smoothstep(.2,1.9,wy));float lum=dot(gl_FragColor.rgb,vec3(.3,.59,.11));
      if(uLook==0.){float scan=.55+.45*step(.45,fract(wy*48.-uT*1.2));
        gl_FragColor.rgb=tint*(.18+lum*1.25)*scan+tint*fr*1.5;gl_FragColor.a=(.32+.55*fr)*scan*uFl;}
      else if(uLook==1.){float band=floor(wy*11.);float h=fract(sin(band*12.9898+floor(uT*9.)*78.233+uSeed)*43758.5453);
        gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(lum),.45)*.8+(vLX>0.?cP:cC)*fr*.9;if(h>.93)gl_FragColor.rgb=mix(gl_FragColor.rgb,h>.965?cC:cP,.55);gl_FragColor.a=uFl;}
      else{gl_FragColor.rgb=gl_FragColor.rgb*.05+mix(cC,cP,.5+.5*sin(wy*3.+uT*1.5))*fr*.5;gl_FragColor.a=uFl;}
      if(uEye>.5)gl_FragColor.rgb=(uEye<1.5?cC:cP)*2.6;
      if(uRev<3.&&wy>uRev-.05)gl_FragColor.rgb=tint*3.;`);};
  q.customProgramCacheKey=()=>'innocopy';
  const e=m.name==='eye_black'?1:m.name==='eye_black_L'?2:0;q.userData.eye=e;return q;}
// ---- models
const G={};let I=null,Imx=null,IA={},Ibones={};
const S={look:'A',size:'low',auto:true,ht:'half'};
const HT={half:[.5,.5],squash:[1,.5],full:[1,1]};   // [all over, height] (Cam: "make them 50% shorter")
const TRIS={full:4103,mid:2237,low:1237};
function loadAll(){const ks=['full','mid','low'];let n=0;
  for(const k of ks)new GLTFLoader().parse(b64(GLB[k]),'',g=>{G[k]=g;if(++n===3)ready();},e=>fail('model '+k,e));}
function ready(){const g=G.full;I=skClone(g.scene);I.scale.setScalar(1.15);I.position.set(0,0,-2.4);sc.add(I);
  I.traverse(o=>{if(o.isBone)Ibones[o.name]=o;if(o.isMesh){o.frustumCulled=false;if(o.name.startsWith('Shades'))o.visible=false;
    const ms=Array.isArray(o.material)?o.material:[o.material];o.material=ms.map(m=>{m=m.clone();m.roughness=1;m.metalness=0;
      if(m.name==='eye_black'||m.name==='eye_black_L'){m.emissive=(m.name==='eye_black'?CY:PU).clone();m.emissiveIntensity=2.2;}return m;});if(o.material.length===1)o.material=o.material[0];}});
  Imx=new THREE.AnimationMixer(I);for(const c of g.animations)IA[c.name]=Imx.clipAction(c);IA.Relaxed.play();
  Imx.addEventListener('finished',()=>{IA.Relaxed.reset().play();IA.Inno_MeleeA.stop();});
  ST.msg='';ui();spawn();}
// ---- copies
let C=[];const FX=new THREE.Group();sc.add(FX);
function makeCopy(i,pos){const g=G[S.size];const o=skClone(g.scene);const [hw,hh]=HT[S.ht];o.scale.set(1.15*hw,1.15*hh,1.15*hw);
  const U={uT:{value:0},uLook:{value:LOOKS[S.look]},uSeed:{value:i*7.31+1},uGl:{value:0},uRev:{value:-1},uDis:{value:0},uFl:{value:1},uEye:{value:0},uH:{value:hh},cC:{value:CY},cP:{value:PU}};
  o.traverse(m=>{if(!m.isMesh)return;m.frustumCulled=false;if(m.name.startsWith('Shades')){m.visible=false;return;}
    const ms=(Array.isArray(m.material)?m.material:[m.material]).map(x=>{const q=copyMat(x,{...U,uEye:{value:x.name==='eye_black'?1:x.name==='eye_black_L'?2:0}});
      q.transparent=true;q.depthWrite=true;return q;});m.material=ms.length===1?ms[0]:ms;m.renderOrder=1;});
  o.position.copy(pos);sc.add(o);const mx=new THREE.AnimationMixer(o),A={};for(const c of g.animations)A[c.name]=mx.clipAction(c);
  A.Relaxed.play();const c={o,mx,A,U,st:'spawn',t:-i*.06,atk:1.2+i*.37,cur:A.Relaxed,fl:1+Math.random()*2,flT:0,i};
  // all copies share every uniform except uEye: keep the references to update
  c.Us=[];o.traverse(m=>{if(m.isMesh){for(const q of (Array.isArray(m.material)?m.material:[m.material]))c.Us.push(q);}});
  return c;}
function setU(c,k,v){c.U[k].value=v;}
function clearCopies(){for(const c of C)sc.remove(c.o);C=[];for(const o of [...FX.children])FX.remove(o);}
const RING=[-150,-110,-70,-30,10,50].map(a=>a*Math.PI/180);
function spawn(){clearCopies();if(!I)return;
  IA.Inno_MeleeA&&IA.Relaxed.play();BEAM.t=0;
  C=RING.map((a,i)=>makeCopy(i,new THREE.Vector3(you.position.x+Math.sin(a)*2.7,0,you.position.z-Math.cos(a)*2.7+.3)));
  for(const c of C)c.o.lookAt(you.position.x,0,you.position.z);}
// beams from his eyes to each spot
const BEAM={t:-1,lines:[]};
function eyePos(){const h=Ibones.head;if(!h)return new THREE.Vector3(0,1.9,-2.2);I.updateMatrixWorld(true);return h.localToWorld(new THREE.Vector3(0,.09,-.1));}
function beamFrame(dt){for(const l of BEAM.lines)FX.remove(l);BEAM.lines=[];if(BEAM.t<0)return;BEAM.t+=dt;const t=BEAM.t;if(t>.75){BEAM.t=-1;return;}
  const e=eyePos(),op=t<.1?t/.1:Math.max(0,1-(t-.35)/.4);
  for(const c of C){const to=c.o.position.clone().setY(.05);const pts=[];for(let k=0;k<=12;k++){const p=e.clone().lerp(to,k/12);if(k>0&&k<12){p.x+=(Math.random()-.5)*.05;p.y+=(Math.random()-.5)*.05;}pts.push(p);}
    const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color:c.i%2?PU:CY,blending:THREE.AdditiveBlending,transparent:true,opacity:op,depthWrite:false}));FX.add(l);BEAM.lines.push(l);
    const s=spr(c.i%2?PU:CY,.5*op+.05,op);s.position.copy(to).setY(.08);FX.add(s);BEAM.lines.push(s);}
  const s1=spr(CY,.35,op),s2=spr(PU,.35,op);s1.position.copy(e).x-=.04;s2.position.copy(e).x+=.04;FX.add(s1,s2);BEAM.lines.push(s1,s2);}
function play(c,n,once){const a=c.A[n];if(!a||c.cur===a&&!once)return;a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat);a.clampWhenFinished=true;a.play();if(c.cur&&c.cur!==a)a.crossFadeFrom(c.cur,.15,false);c.cur=a;}
const hits=[];
function hitCopy(c){if(!c||c.st==='die'||c.st==='gone')return;c.st='die';c.t=0;const f=spr(c.i%2?PU:CY,1.4*HT[S.ht][1],.9);f.position.copy(c.o.position).setY(1.1*HT[S.ht][1]);FX.add(f);hits.push({s:f,t:0});}
function nearest(){let b=null,d=1e9;for(const c of C){if(c.st==='die'||c.st==='gone')continue;const q=c.o.position.distanceTo(you.position);if(q<d){d=q;b=c;}}return b;}
let yflash=0;
function copyFrame(c,dt){c.t+=dt;c.mx.update(dt);for(const k of ['uT'])c.U[k].value+=dt;
  // flicker: now and then the copy blinks out for a moment
  c.flT-=dt;if(c.flT<0){c.flT=1+Math.random()*2.2;c.fl=.06+Math.random()*.06;}let fl=1;if(c.fl>0){c.fl-=dt;fl=Math.random()<.5?.1:.6;}c.U.uFl.value=c.st==='die'?1:fl;
  if(S.look!=='A'&&c.fl>0)c.o.visible=Math.random()<.6;else c.o.visible=true;
  if(c.st==='spawn'){const t=c.t-.35;c.U.uRev.value=t<0?-1:Math.min(3.5,t/.6*2.2);if(t>.65){c.U.uRev.value=9;c.st=S.auto?'walk':'idle';}}
  else if(c.st==='walk'){const hw=HT[S.ht][0],to=you.position.clone().setY(0),d=to.clone().sub(c.o.position),L=d.length(),stop=.55+.4*hw;
    // keep a little apart from the other copies
    for(const o of C)if(o!==c&&o.st!=='gone'){const q=c.o.position.clone().sub(o.o.position);q.y=0;const l=q.length();const sp=.35+.35*hw;if(l<sp&&l>1e-3)c.o.position.addScaledVector(q.normalize(),(sp-l)*.5);}
    if(L>stop){play(c,'Walk');c.o.position.addScaledVector(d.normalize(),Math.min(L-stop,dt*1.25*hw));c.o.lookAt(to.x,0,to.z);}else{play(c,'Relaxed');c.o.lookAt(to.x,0,to.z);c.st='fight';}}
  else if(c.st==='fight'){c.atk-=dt;if(c.atk<0){c.atk=2.4;play(c,'Inno_MeleeA',true);c.hitAt=.5;}
    if(c.hitAt!=null){c.hitAt-=dt;if(c.hitAt<0){c.hitAt=null;yflash=.25;}}
    if(c.cur===c.A.Inno_MeleeA&&!c.cur.isRunning())play(c,'Relaxed');}
  else if(c.st==='die'){const t=c.t;c.U.uGl.value=Math.min(1,t*4);c.U.uDis.value=Math.min(1.01,t/.45);if(t>.5){c.st='gone';sc.remove(c.o);}}
}
// ---- UI
function btn(row,label,on,fn){const b=document.createElement('button');b.textContent=label;if(on)b.className='on';b.onclick=()=>{try{fn();}catch(e){fail('button',e);}ui();};row.appendChild(b);}
function ui(){const u=document.getElementById('ui');u.innerHTML='';const R=(lab)=>{const d=document.createElement('div');d.className='row';const l=document.createElement('span');l.className='lab';l.textContent=lab;d.appendChild(l);u.appendChild(d);return d;};
  let row=R('Look');for(const [k,n] of [['A','A hologram'],['B','B glitch double'],['C','C shade']])btn(row,n,S.look===k,()=>{S.look=k;spawn();});
  row=R('Triangles');for(const k of ['full','mid','low'])btn(row,k[0].toUpperCase()+k.slice(1)+' '+TRIS[k].toLocaleString(),S.size===k,()=>{S.size=k;spawn();});
  row=R('Height');for(const [k,n] of [['half','Half size'],['squash','Half height (squashed)'],['full','Full height']])btn(row,n,S.ht===k,()=>{S.ht=k;spawn();});
  row=R('Play');btn(row,'Make copies',false,spawn);btn(row,'Hit one',false,()=>hitCopy(nearest()));btn(row,'Hit all',false,()=>C.forEach((c,i)=>setTimeout(()=>hitCopy(c),i*120)));
  btn(row,S.auto?'They come at you':'They stand still',S.auto,()=>{S.auto=!S.auto;for(const c of C)if(c.st==='idle'&&S.auto)c.st='walk';else if(!S.auto&&(c.st==='walk'||c.st==='fight')){c.st='idle';play(c,'Relaxed');}});
  const t=document.getElementById('t');ST.msg=({half:'Half size',squash:'Half height',full:'Full height'})[S.ht]+', look '+S.look+', '+TRIS[S.size].toLocaleString()+' triangles a copy (x6)';status();}
function size(){const w=innerWidth,h=innerHeight;r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();}addEventListener('resize',size);size();
let last=performance.now(),allGone=0;
function frame(now){requestAnimationFrame(frame);const dt=Math.min(.05,(now-last)/1000);last=now;
  try{if(Imx)Imx.update(dt);for(const c of C)copyFrame(c,dt);beamFrame(dt);
    for(let k=hits.length-1;k>=0;k--){const h=hits[k];h.t+=dt;h.s.material.opacity=Math.max(0,.9-h.t*2);h.s.scale.setScalar(1.4+h.t*2);if(h.t>.5){FX.remove(h.s);hits.splice(k,1);}}
    yflash=Math.max(0,yflash-dt);YM.emissive.setRGB(yflash*2,yflash*.3,yflash*.3);
    if(I&&C.length&&C.every(c=>c.st==='gone')){allGone+=dt;if(allGone>2)spawn();}else allGone=0;
    ctl.update();r.render(sc,cam);}catch(e){fail('frame',e);}}
window.__cv={S,get C(){return C;},spawn,hitCopy,setLook:k=>{S.look=k;spawn();ui();},setSize:k=>{S.size=k;spawn();ui();},setHt:k=>{S.ht=k;spawn();ui();},cam,ctl};
status();ui;requestAnimationFrame(frame);
try{loadAll();}catch(e){fail('loading',e);}
