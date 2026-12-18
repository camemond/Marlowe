"""p76 (Cam, 18 Dec 2026: "Do step 2 next"): Innolugu becomes a normal 3D enemy.
Since p75 the cave is an underground area walked by the normal 3D player; Innolugu was still drawn by his own cave code
(caveFrame: own model, walk, punch, death, health bar and splats). Now he is one of the game's 3D foes (k3dFight foes,
like the brute and the park animals): the same walk between tiles, Attack/Die, health bar, splats at contact, facing,
click and hover boxes. His own model is the player model in his look (as before, Relaxed/Walk/Punch/Die clips), kept once
and reused, so his hair, tie, square, glasses-off and eye glow (caveDress/caveGlass) stay as they were; the rack too.
His copies (innoclone) are still not drawn in 3D (no design yet), as before."""
import sys
G = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
T = sys.argv[2] if len(sys.argv) > 2 else '3d-test/template.html'
def patch(p, reps):
    s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:100])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
def cut(p, start, end, new):
    s = open(p, encoding='utf-8').read()
    assert s.count(start) == 1 and s.count(end) == 1, (p, start[:60], end[:60])
    i, j = s.index(start), s.index(end); assert i < j
    open(p, 'w', encoding='utf-8').write(s[:i] + new + s[j:])

patch(G, [
 ("const K3D_FOES=new Set(['rat','srat','coon','punk','scrap','vet','cscrap','cbrute','goose','sdog','coyote']);",
  "const K3D_FOES=new Set(['rat','srat','coon','punk','scrap','vet','cscrap','cbrute','goose','sdog','coyote','innocent']);   /* p76: + Innolugu, in his cave */"),
 ("const k3dFoe=i=>{const n=npcs[i|0];return n&&K3D_FOES.has(n.type)&&(n.sc||'world')==='world'&&",
  "const k3dFoe=i=>{const n=npcs[i|0];return n&&K3D_FOES.has(n.type)&&(n.sc||'world')===k3dSc()&&"),
])

patch(T, [
 # his model: the player model in his look, built once and reused
 ("function ftBuild(f){const M=FT.models[f.type];if(!M)return;",
  "function ftBuild(f){if(f.type==='innocent')return innoBuild(f);const M=FT.models[f.type];if(!M)return;"),
 # click, hover and menu in the cave: any 3D foe there
 ("const ugInno=()=>!!(CV.inno&&CV.inno.visible&&!CV.dead&&ray.intersectObject(CV.inno,true).length);   /* after ugTile has aimed the ray */",
  "const ugFoe=()=>{let b=null,bd=1e9;const pt=new THREE.Vector3();for(const f of FT.foes.values())if(f.g&&f.g.visible&&!f.dead&&ray.ray.intersectBox(f.q.box,pt)){const d=pt.distanceTo(ray.ray.origin);if(d<bd){bd=d;b=f.q;}}return b;};   /* p76: after ugTile has aimed the ray */"),
 ("  if(ugInno()){marker.visible=false;caveSend({a:'atk'});return;}", "  const fq=ugFoe();if(fq){ftAttack(fq);return;}"),
 ("  const lq=ugInno()?null:ugLoot();if(!lq&&ugInno())v='Attack|Innolugu';else if(lq)",
  "  const fq=ugFoe(),lq=fq?null:ugLoot();if(fq)v='Attack|'+fq.name;else if(lq)"),
 ("const t=ugTile(cx,cy),inno=ugInno(),ex=t&&ugExit(t[0],t[1]),f=UG.d&&UG.d.foe,opts=[];", "const t=ugTile(cx,cy),fq=ugFoe(),ex=t&&ugExit(t[0],t[1]),opts=[];"),
 ("  if(inno)opts.push(['Attack ','Innolugu','ye',()=>caveSend({a:'atk'})]);", "  if(fq)opts.push(['Attack ',fq.name,'ye',()=>ftAttack(fq)]);"),
 ("  if(inno)opts.push(['Examine ','Innolugu','ye',()=>chat((f&&f[8])||'Innolugu.','ex')]);", "  if(fq)opts.push(['Examine ',fq.name,'ye',()=>chat(fq.ex||fq.name,'ex')]);"),
])

# his old cave-only drawing -> the foe model builder and the extras (glasses, eyes, rack)
cut(T, "function cvPlay(n,once){", "/* p75: going down and coming up",
 "/* p76: Innolugu is a normal 3D foe (ftFoes/ftFrame draw his walk, Attack, Die, bar and splats). His model is the player model\n"
 "   in his look, built once and reused (his hair, tie, square and eyes hang on it); Idle/Walk/Attack/Die are Relaxed/Walk/Punch/Die. */\n"
 "function innoBuild(f){if(!GLTF0)return;let g=CV.inno;\n"
 "  if(!g){const c0=SkeletonUtils.clone(GLTF0.scene);delete c0.userData.armB;g=CV.inno=npcDress(c0,LOOKS.innocent);g.scale.setScalar(1.15);caveDress(g);}\n"
 "  g.visible=true;scene.add(g);f.g=g;f.h=2.07;f.mx=new THREE.AnimationMixer(g);f.acts={};\n"
 "  for(const [k,n] of [['Idle','Relaxed'],['Walk','Walk'],['Attack','Punch'],['Die','Die']]){const c=GLTF0.animations.find(c=>c.name===n);if(c)f.acts[k]=f.mx.clipAction(c);}\n"
 "  f.mx.addEventListener('finished',e=>{if(e.action===f.cur&&f.cur!==f.acts.Die){f.busy=0;ftLoop(f);}});f.cur=null;ftPlay(f,'Idle');ftPlace(f);}\n"
 "function caveFrame(dt,now){caveRack();if(CV.rack&&CV.rack!==1){CV.rack.visible=true;for(const q of CV.leds)q.emissiveIntensity=.55+.45*Math.sin(now*.011+q.id)*Math.sin(now*.0037);}\n"
 "  for(const f of FT.foes.values())if(f.type==='innocent'){if(!f.g)innoBuild(f);if(f.g)caveGlass(f.g,UG.d&&UG.d.boss,now);}}   /* the model needs the player model loaded */\n")
patch(T, [
 ("function caveEnd(){if(CV.inno)CV.inno.visible=false;if(IV.floor)IV.floor.visible=false;IV.glass=0;if(CV.rack&&CV.rack!==1)CV.rack.visible=false;if(CV.bar)CV.bar.s.visible=false;for(const s of CV.fx)if(s.s)scene.remove(s.s);CV.fx=[];}",
  "function caveEnd(){if(IV.floor)IV.floor.visible=false;IV.glass=0;if(CV.rack&&CV.rack!==1)CV.rack.visible=false;}   /* p76: he leaves with the foes list */"),
 ("const CV={inno:null,mx:null,acts:{},cur:null,atk:0,punch:0,bar:null,fx:[],dead:0,mk:[-1,-1],rack:null,leds:[]};",
  "const CV={inno:null,mk:[-1,-1],rack:null,leds:[]};   /* p76: inno = his model, kept between visits */"),
])
print('p76 applied')
