"""The cave under Marlowe Park and Innocent Lugumamu in 3D (15 Dec 2026, Cam: "ok lets redo it all in 3d"). Run after
p18 and p19: py -X utf8 tests/patches_p20_3d_cave.py, then 3d-test/build.py.
The cave is a scene you play in (walk, fight Innocent, leave by the mouth), so unlike the church visits the page sends
clicks back: the game still owns everything (the 2D walking, attackNpc, combat rolls, damage, death, drops, leaving).
Game: k3dChapOK() is true in the cave; marlowe3dChap then also carries walk:1, foe [x,y,hp,hpMax,dead,atk,face,dying],
me [hp,max,punch,dieT], hits [[who,dmg,delay]] (who 'p' player or 'f' Innocent, sent once each); the page posts
marlowe3dCave {a:'walk',x,y} | {a:'atk'} | {a:'leave'} -> walkTo / attackNpc / the cave mouth's goTo.
Page: chTap (left click while CH.d.walk), Innocent as a dressed NPC (LOOKS.innocent: existing pieces, grey suit-coloured
collared shirt and chinos, grey afro for the tall hair, 1.15 scale) that walks, punches and dies with the player's
clips, the player's punch on each new hit, hit splats and a health bar (the fight block's ftSplatTex / ftBar).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ("||scene==='forge';}   /* + Mr. Wen's forge (p19) */",
     "||scene==='forge'||scene==='cave';}   /* + Mr. Wen's forge (p19), the cave (p20) */\n"
     "const K3C=new WeakSet();function k3dCave(){if(scene!=='cave')return {};const n=npcs.find(q=>q.type==='innocent'),now=performance.now(),hs=[];\n"
     " for(const h of hits){if(K3C.has(h))continue;K3C.add(h);const w=h.e===player?'p':h.e===n?'f':null;if(w)hs.push([w,h.dmg,Math.max(0,Math.round(h.t-now))]);}\n"
     " return {walk:1,foe:n?[n.x-.5,n.y-.5,n.hp,n.hpMax,n.dead?1:0,n.atk,n.face,n.dead?Math.round(now-n.dying):0]:null,me:[hp,lvl('health'),player.punch,player.dieT?1:0],hits:hs};}\n"
     "addEventListener('message',e=>{const d=e.data&&e.data.marlowe3dCave;if(!d||scene!=='cave'||cine||player.dieT)return;\n"
     " if(d.a==='walk'){walkTo(d.x|0,d.y|0);return;}const n=npcs.find(q=>q.type==='innocent');if(d.a==='atk'&&n&&!n.dead){attackNpc(n);return;}\n"
     " if(d.a==='leave'){const o=objs.find(q=>q.type==='cavex');if(o)goTo(o);}});"),
    ("npcs:scene==='forge'?[['wen',21,17,'W']]:[],",
     "npcs:scene==='forge'?[['wen',21,17,'W']]:[],...k3dCave(),"),
])

P = "3d-test/template.html"
patch(P, [
    ("  ruth:{top:'#5a5a60'",
     "  innocent:{top:'#9a9ca6',top2:'#8e909a',leg:'#8e909a',skin:'#4a2e1e',shoe:'#1a1614',face:'N',look:{top:'collared',topC:'#9a9ca6',legs:'chinos',legC:'#8e909a',hair:'afro',hairC:'#8e8e92',beard:'',skin:'#4a2e1e',shoeC:'#1a1614'}},/* cave boss (p20): existing pieces until his own suit is designed */\n"
     "  ruth:{top:'#5a5a60'"),
    ("function onTap(...a){if(CH.on)return;return onTap0(...a);}",
     "function onTap(...a){if(CH.on){if(CH.d&&CH.d.walk)chTap(...a);return;}return onTap0(...a);}"),
    ("  if(CH.rmix)CH.rmix.update(dt);\n",
     "  if(CH.rmix)CH.rmix.update(dt);if(d.walk)caveFrame(dt,now);\n"),
    ("addEventListener('message',e=>{const d=e.data||{};if('marlowe3dChap' in d)chMsg(d.marlowe3dChap);});",
     r"""addEventListener('message',e=>{const d=e.data||{};if('marlowe3dChap' in d)chMsg(d.marlowe3dChap);});
/* ------------------------------------------------------------------ the cave and Innocent (15 Dec 2026, p20)
   The game owns the walk and the fight; this sends clicks and shows Innocent, punches, splats and his health bar. */
const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0};
const caveSend=m=>{try{parent.postMessage({marlowe3dCave:m},'*');}catch(e){}};
function chTap(cx,cy){if(!CH.d||!CH.d.walk)return;mouse.set(cx/innerWidth*2-1,-(cy/innerHeight)*2+1);ray.setFromCamera(mouse,camera);
  if(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length){caveSend({a:'atk'});return;}
  const p=new THREE.Vector3();if(!ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,1,0),0),p))return;p.sub(CHOFF);
  const tx=Math.floor(p.x/S),ty=Math.floor(p.z/S);if(ty>=28&&tx>=19&&tx<=23){caveSend({a:'leave'});return;}caveSend({a:'walk',x:tx,y:ty});}
function cvPlay(n,once){const a=CV.acts[n];if(!a||(a===CV.cur&&!once))return;a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,once?1:Infinity);a.clampWhenFinished=!!once;a.reset().play();if(CV.cur&&CV.cur!==a)a.crossFadeFrom(CV.cur,.15,false);CV.cur=a;}
function cvSplat(pos,dmg,delay){CV.fx.push({pos,dmg,t:performance.now()+delay,s:null});}
function caveFrame(dt,now){const d=CH.d,f=d.foe;
  if(f&&!CV.inno&&GLTF0){const c0=SkeletonUtils.clone(GLTF0.scene);delete c0.userData.armB;CV.inno=npcDress(c0,LOOKS.innocent);CV.inno.scale.setScalar(1.15);scene.add(CV.inno);
    CV.mx=new THREE.AnimationMixer(CV.inno);for(const c of GLTF0.animations)CV.acts[c.name]=CV.mx.clipAction(c);CV.mx.addEventListener('finished',e=>{if(e.action===CV.acts.Punch)CV.cur=null;});
    CV.bar=ftBar();CV.inno.position.set((f[0]+.5)*S,0,(f[1]+.5)*S).add(CHOFF);CV.atk=f[5];CV.punch=d.me?d.me[2]:0;}
  const I=CV.inno;if(I){I.visible=!!f&&!(f[4]&&f[7]>2500);
    if(f){const g=new THREE.Vector3((f[0]+.5)*S,0,(f[1]+.5)*S).add(CHOFF),v=g.clone().sub(I.position);v.y=0;const L=v.length();
      if(f[4]){if(!CV.dead){CV.dead=1;cvPlay('Die',true);}}else{if(CV.dead){CV.dead=0;CV.cur=null;}
        if(f[5]!==CV.atk){CV.atk=f[5];if(f[5]>0)cvPlay('Punch',true);}
        const busy=CV.cur===CV.acts.Punch&&CV.cur.isRunning();
        if(L>.03){I.position.add(v.multiplyScalar(Math.min(1,dt*8)));if(!busy)cvPlay('Walk');I.rotation.y=Math.atan2(g.x-I.position.x,g.z-I.position.z)||I.rotation.y;}
        else{if(!busy)cvPlay('Relaxed');const m=model.position;if(m.distanceTo(I.position)<2.2)I.rotation.y=Math.atan2(m.x-I.position.x,m.z-I.position.z);}}
      CV.mx.update(dt);ftBarSet(CV.bar,f[2],f[3]);CV.bar.s.visible=I.visible&&!f[4]&&f[2]<f[3];CV.bar.s.position.copy(I.position).y+=2.35;}}
  if(d.me&&d.me[2]!==CV.punch){CV.punch=d.me[2];if(!doing&&!d.me[3]){doAct('punch');if(I&&!CV.dead)model.rotation.y=Math.atan2(I.position.x-model.position.x,I.position.z-model.position.z);}}
  if(d.me&&d.me[3]&&!CV.pd){CV.pd=1;doAct('die');}else if(d.me&&!d.me[3])CV.pd=0;
  for(const h of d.hits||[]){const who=h[0]==='p'?model:I;if(who)cvSplat(who,h[1],h[2]);}d.hits=[];
  for(const s of CV.fx){if(!s.s&&now>=s.t){s.s=ftSprite(ftSplatTex(s.dmg),.42,.42);s.t=now;}if(s.s){s.s.position.copy(s.pos.position).y+=1.25;s.s.material.opacity=Math.max(0,1-(now-s.t-700)/300);}}
  CV.fx=CV.fx.filter(s=>{if(s.s&&now-s.t>1000){scene.remove(s.s);return false;}return true;});}
function caveEnd(){if(CV.inno)CV.inno.visible=false;if(CV.bar)CV.bar.s.visible=false;for(const s of CV.fx)if(s.s)scene.remove(s.s);CV.fx=[];}"""),
    ("function chEnd(){if(!CH.on)return;CH.on=false;",
     "function chEnd(){if(!CH.on)return;CH.on=false;caveEnd();"),
])

patch("3d-test/template.html", [
    ("for(const k in CH.sets)CH.sets[k].group.visible=k===d.sc;",
     "for(const k in CH.sets)CH.sets[k].group.visible=k===d.sc;CH.sunI=sun.intensity;if(d.sc==='cave')sun.intensity=.12;   /* the cave is lit by its torches */"),
    ("scene.background=CH.bg;scene.fog=CH.fog;", "scene.background=CH.bg;scene.fog=CH.fog;if(CH.sunI!==undefined)sun.intensity=CH.sunI;"),
])