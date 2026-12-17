"""p52: 3D talking face in the dialogue box (2D removal plan, Part 2 step 3; Cam picked option B, 17 Dec 2026).
The model has two new shape keys (blender/story/talk_keys.py, run by export3d): Talk (the mouth strip opens, on the head and on
facial hair) and Blink (the eyes squash to a line). Designed by Claude, no reference.
Game: dlgFrame sends {marlowe3dTalk:{w,m,b}} (speaker, mouth 0-1, blink) when it changes, null when no face shows.
Page: draws that speaker's head and shoulders (their look; 'you' = your look and worn gear) in a small second renderer at up to
30 fps, with small nods while talking, a slow tilt and turn (option B), and posts each picture back as {marlowe3dFace:{w,bmp}}.
The game draws it in the 100 px portrait (now a 200 px canvas for sharp phones). A speaker without a 3D look (the scrapper),
a hidden or failed 3D view, or pictures older than 0.4 s fall back to the old drawn face."""
P1 = 'index.html'
P2 = '3d-test/template.html'


def patch(path, reps):
    s = open(path, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)


patch(P1, [
    ('<div id="dlg" role="dialog" aria-live="polite"><canvas width="100" height="100" aria-hidden="true"></canvas>',
     '<div id="dlg" role="dialog" aria-live="polite"><canvas width="200" height="200" aria-hidden="true"></canvas>'),
    ("function dlgFrame(now){if(!dlg)return;if(dlg.lines[dlg.i].opts){drawHead(dlgG,'you',0,(now%3200)<130);return;}const l=dlg.lines[dlg.i],n=Math.min(l.text.length,Math.floor((now-dlg.t0)/28));if(n>dlg.ch){dlg.ch=n;dlgTx.textContent=l.text.slice(0,n);}\n"
     " if(l.who==='narr')return;const talking=dlg.ch<l.text.length&&!/[ .,!?]/.test(l.text[dlg.ch-1]||'');drawHead(dlgG,l.who,talking?Math.abs(Math.sin(now/75)):0,(now%3200)<130);}",
     "/* p52: the dialogue face is drawn by the 3D page (Cam picked talking face B, 17 Dec 2026): the game sends who is speaking, the mouth\n"
     "   and the blink; the page sends back a picture of that person's 3D head. Without a fresh picture the old drawn face shows. */\n"
     "const FACE3D={w:null,t:0,last:''};\n"
     "function k3dTalk(v){const s=v?v.w+'|'+v.m+'|'+v.b:'';if(s===FACE3D.last)return;FACE3D.last=s;const f=document.querySelector('#k3dw iframe');if(f&&f.contentWindow)try{f.contentWindow.postMessage({marlowe3dTalk:v},'*');}catch(e){}}\n"
     "function dlgHead(who,mouth,blink,now){k3dTalk({w:who,m:Math.round(mouth*20)/20,b:blink?1:0});if(FACE3D.w===who&&now-FACE3D.t<400)return;\n"
     " dlgG.setTransform(2,0,0,2,0,0);drawHead(dlgG,who,mouth,blink);dlgG.setTransform(1,0,0,1,0,0);}\n"
     "addEventListener('message',e=>{const d=e.data&&e.data.marlowe3dFace;if(!d||!d.bmp)return;\n"
     " const l=dlg&&dlg.lines[dlg.i],w=l?(l.opts?'you':l.who):null;if(w&&w===d.w&&w!=='narr'){dlgG.setTransform(1,0,0,1,0,0);dlgG.drawImage(d.bmp,0,0,dlgCv.width,dlgCv.height);FACE3D.w=w;FACE3D.t=performance.now();}\n"
     " if(d.bmp.close)d.bmp.close();});\n"
     "function dlgFrame(now){if(!dlg){k3dTalk(null);return;}if(dlg.lines[dlg.i].opts){dlgHead('you',0,(now%3200)<130,now);return;}const l=dlg.lines[dlg.i],n=Math.min(l.text.length,Math.floor((now-dlg.t0)/28));if(n>dlg.ch){dlg.ch=n;dlgTx.textContent=l.text.slice(0,n);}\n"
     " if(l.who==='narr'){k3dTalk(null);return;}const talking=dlg.ch<l.text.length&&!/[ .,!?]/.test(l.text[dlg.ch-1]||'');dlgHead(l.who,talking?Math.abs(Math.sin(now/75)):0,(now%3200)<130,now);}"),
])

PAGE = r"""const skPost=m=>{if(INIT.ui)try{parent.postMessage(k3wOut(m),'*');}catch(e){}};
/* p52: the dialogue box's talking face (Cam picked option B, 17 Dec 2026). The game sends {marlowe3dTalk:{w,m,b}} (speaker, mouth, blink;
   null when no face shows). A small second renderer draws that person's head and shoulders, standing in Relaxed, with the Talk and Blink
   shape keys, small nods while the mouth moves, a slow tilt and turn, and posts each picture back ({marlowe3dFace:{w,bmp}}), up to 30 a second. */
const PT={on:null,r:null,sc:null,cam:null,m:{},you:'',t:0,env:0,talkT:0,busy:false,q:new THREE.Quaternion(),e:new THREE.Euler(),v:new THREE.Vector3()};window.__k3dtalk=PT;   /* test hook */
function ptModel(w){if(!GLTF0)return null;
  let n,key='';if(w==='you'){if(!LOOK)return null;key=JSON.stringify([LOOK,EQ]);if(PT.m.you&&PT.m.you.key===key)return PT.m.you;}
  else{if(PT.m[w])return PT.m[w];}
  const L=w==='you'?{look:LOOK}:LOOKS[w==='lin'?'kcook':w];if(!L)return null;
  if(PT.m[w])PT.sc.remove(PT.m[w].n);
  const c0=SkeletonUtils.clone(GLTF0.scene);delete c0.userData.armB;n=npcDress(c0,L);
  if(w==='you'){applyEquip(n,EQ);applyLook(n,LOOK,EQ);}
  n.traverse(o=>{if(o.name.startsWith('Held_'))o.visible=false;});
  const mx=new THREE.AnimationMixer(n),c=GLTF0.animations.find(c=>c.name==='Relaxed');if(c){const a=mx.clipAction(c);a.play();a.paused=true;}
  const ms=[];n.traverse(o=>{const d=o.morphTargetDictionary;if(o.isMesh&&d&&(d.Talk!==undefined||d.Blink!==undefined))ms.push(o);});
  PT.sc.add(n);return PT.m[w]={n,mx,ms,key,head:n.getObjectByName('head')};}
function ptFrame(now){if(!PT.on||PT.busy||now-PT.t<33)return;const dt=Math.min(.1,(now-PT.t)/1000);PT.t=now;
  if(!PT.r){PT.r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});PT.r.setPixelRatio(1);PT.r.setSize(200,200,false);
    PT.r.outputColorSpace=renderer.outputColorSpace;PT.r.toneMapping=THREE.ACESFilmicToneMapping;PT.r.toneMappingExposure=1.05;
    PT.sc=new THREE.Scene();PT.sc.background=new THREE.Color('#2a2521');PT.sc.add(new THREE.HemisphereLight('#fff4e4','#3a3028',1.6));
    const d=new THREE.DirectionalLight('#ffffff',2.2);d.position.set(-1.2,2,2.5);PT.sc.add(d);PT.cam=new THREE.PerspectiveCamera(22,1,.05,20);}
  const w=PT.on.w,P=ptModel(w);if(!P||!P.head)return;
  for(const k in PT.m)PT.m[k].n.visible=PT.m[k]===P;
  if(PT.on.m>.05)PT.talkT=now;PT.env+=((now-PT.talkT<350?1:0)-PT.env)*Math.min(1,dt*4);
  P.mx.update(0);   /* Relaxed, first frame; then option B's nod, turn and tilt on the head bone */
  const D=THREE.MathUtils.degToRad;PT.e.set(D(3.2)*PT.env*Math.sin(now/260)**2,D(2)*Math.sin(now/1300),D(2.5)*Math.sin(now/900));P.head.quaternion.multiply(PT.q.setFromEuler(PT.e));
  for(const o of P.ms){const d=o.morphTargetDictionary;if(d.Talk!==undefined)o.morphTargetInfluences[d.Talk]=PT.on.m;if(d.Blink!==undefined)o.morphTargetInfluences[d.Blink]=PT.on.b;}
  P.n.updateMatrixWorld(true);P.head.getWorldPosition(PT.v);PT.v.y+=.05;
  PT.cam.position.set(PT.v.x-.17,PT.v.y+.02,PT.v.z+1.15);PT.cam.lookAt(PT.v);
  PT.r.render(PT.sc,PT.cam);if(!INIT.ui||typeof createImageBitmap!=='function')return;
  PT.busy=true;createImageBitmap(PT.r.domElement).then(b=>{PT.busy=false;try{parent.postMessage({marlowe3dFace:{w,bmp:b}},'*',[b]);}catch(e){}},()=>{PT.busy=false;});}
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dTalk' in d)PT.on=d.marlowe3dTalk;});"""

patch(P2, [
    ("const skPost=m=>{if(INIT.ui)try{parent.postMessage(k3wOut(m),'*');}catch(e){}};", PAGE),
    ("  if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);\n",
     "  if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);ptFrame(now);\n"),
])
print('p52 ok')
