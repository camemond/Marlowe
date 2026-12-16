"""People and things that story scenes move, in 3D (15 Dec 2026, Cam: "Yes, do that" after p21). Run after p21:
py -X utf8 tests/patches_p22_3d_story_actors.py, then 3d-test/build.py.
Game: every 100 ms (only when it changes) posts marlowe3dStory {hid: types of world props the story hides (recorded by
applyStoryVis's set() in window.K3SV, not o.hidden, which walk-in interiors use too: town Ray while he walks with you, Ruth, Lenny / Lenny at the grave, Gus at the camp...), act: [['ray',
x, y, moving, alpha]] while RAYF (Ray following you on the old road, then walking off and fading) is out, td: [open,
mat] for Mr. Wen's kitchen trap door}.
Page: hides the NPC models whose key is in hid (NPCMAP); shows Ray as a walking actor (ACTR: his look, Walk/Relaxed,
turns the way he walks, gone when he fades); covers the static trap door with the rubber mat (mat 1), kicks it back
(mat 2), and when open shows the dark hole, the ladder top and the lid standing up, the mat rolled at the edge.
The yard boss's crew already ran in: they are fight-block foes and move with the game's tiles.
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ('const set=(sc,type,hid)=>{const S=SC[sc];', "const set=(sc,type,hid)=>{if(sc==='world')(window.K3SV=window.K3SV||{})[type]=hid?1:0;   /* the story's own hides, for 3D (p22) */const S=SC[sc];"),
    ("const K3C=new WeakSet();",
     "/* story people and things in 3D (p22) */ let k3dStoryJ='';setInterval(()=>{const f=document.querySelector('#k3dw iframe');if(!f||!f.contentWindow||!SC.world){k3dStoryJ='';return;}\n"
     " const W=SC.world.objs,SV=window.K3SV||{},hid=Object.keys(SV).filter(k=>SV[k]),td=W.find(o=>o.type==='trapdoor'),act=[];\n"
     " if(RAYF.out&&scene==='world'){const al=RAYF.leave?Math.max(0,Math.min(1,(9000-(performance.now()-RAYF.lt))/1800)):1;act.push(['ray',+RAYF.x.toFixed(2),+RAYF.y.toFixed(2),RAYF.mv?1:0,+al.toFixed(2)]);}\n"
     " const d={hid,act,td:td?[td.open?1:0,td.mat||0]:null},j=JSON.stringify(d);if(j===k3dStoryJ)return;k3dStoryJ=j;try{f.contentWindow.postMessage({marlowe3dStory:d},'*');}catch(e){}},100);\n"
     "const K3C=new WeakSet();"),
])

P = "3d-test/template.html"
patch(P, [
    ("GLTF0=gltf;for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(SkeletonUtils.clone(gltf.scene),L);",
     "GLTF0=gltf;for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(SkeletonUtils.clone(gltf.scene),L);NPCMAP[p.t+','+p.x1+','+p.y1]=n;if(STY.d)styHide();"),
    ("const CV={inno:null,",
     r"""/* ------------------------------------------------------------------ story people and things (15 Dec 2026, p22)
   marlowe3dStory {hid, act, td}: NPCs the story hides, Ray walking with you on the old road, the kitchen trap door. */
const NPCMAP={},STY={d:null,act:{},td:null};
function styHide(){const H=new Set(STY.d.hid||[]);for(const k in NPCMAP)NPCMAP[k].visible=!H.has(k.split(',')[0]);}
function styTd(){const p=MAP.props.find(q=>q.t==='trapdoor');if(!p)return null;const g=new THREE.Group(),b=base(p),cx=(p.x1+.5)*S,cz=(p.y1+.5)*S;g.position.set(cx,b,cz);scene.add(g);
  const M=c=>new THREE.MeshStandardMaterial({color:c,roughness:.95,flatShading:true});
  const mat=new THREE.Mesh(new THREE.BoxGeometry(1.02,.012,1.06),M('#26282a'));mat.position.y=.045;g.add(mat);
  const roll=new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,1.0,8),M('#26282a'));roll.rotation.z=Math.PI/2;roll.position.set(0,.06,S*.45);g.add(roll);
  const hole=new THREE.Mesh(new THREE.PlaneGeometry(.86,.86),new THREE.MeshBasicMaterial({color:'#0c0a08'}));hole.rotation.x=-Math.PI/2;hole.position.y=.034;g.add(hole);
  const lid=new THREE.Group();lid.position.set(0,.03,-.43);g.add(lid);const lb=new THREE.Mesh(new THREE.BoxGeometry(.8,.03,.8),M('#6a4a2e'));lb.position.set(0,.015,.4);lid.add(lb);lid.rotation.x=-1.75;
  const lad=new THREE.Group();g.add(lad);for(const x of[-.2,.2]){const r=new THREE.Mesh(new THREE.BoxGeometry(.05,.5,.05),M('#6a4a2e'));r.position.set(x,.1,-.3);lad.add(r);}
  return {g,mat,roll,hole,lid,lad};}
function styMsg(d){STY.d=d;styHide();
  if(d.td){if(!STY.td)STY.td=styTd();const T=STY.td;if(T){const [op,m]=d.td;T.hole.visible=T.lid.visible=T.lad.visible=!!op;T.roll.visible=!!op&&!!m;
    T.mat.visible=!op&&!!m;T.mat.position.z=m===2?S*.55:0;}}}
function styFrame(dt){const d=STY.d;if(!d||!GLTF0)return;const on=new Set();
  for(const [k,x,y,mv,al] of d.act||[]){on.add(k);let A=STY.act[k];
    if(!A){const c0=SkeletonUtils.clone(GLTF0.scene);delete c0.userData.armB;const n=npcDress(c0,LOOKS[k]);scene.add(n);const mx=new THREE.AnimationMixer(n),acts={};
      for(const c of GLTF0.animations)acts[c.name]=mx.clipAction(c);A=STY.act[k]={n,mx,acts,cur:null};n.position.set(x*S,tileH(Math.floor(x),Math.floor(y)),y*S);}
    const g=new THREE.Vector3(x*S,tileH(Math.floor(x),Math.floor(y)),y*S),v=g.clone().sub(A.n.position);v.y=0;
    if(v.length()>.02){A.n.position.add(v.multiplyScalar(Math.min(1,dt*10)));const want=Math.atan2(g.x-A.n.position.x,g.z-A.n.position.z);let r=want-A.n.rotation.y;r=Math.atan2(Math.sin(r),Math.cos(r));A.n.rotation.y+=r*Math.min(1,dt*8);}
    A.n.position.y=g.y;const nm=mv?'Walk':'Relaxed',a=A.acts[nm];if(a&&A.cur!==a){a.reset().play();if(A.cur)a.crossFadeFrom(A.cur,.2,false);A.cur=a;}
    A.n.visible=al>.25;A.mx.update(dt);}
  for(const k in STY.act)if(!on.has(k))STY.act[k].n.visible=false;}
addEventListener('message',e=>{const d=e.data||{};if('marlowe3dStory' in d)styMsg(d.marlowe3dStory);});
const CV={inno:null,"""),
    ("if(CH.on)chFrame(dt,now);renderer.render(scene,camera);",
     "if(CH.on)chFrame(dt,now);else styFrame(dt);renderer.render(scene,camera);"),
])
