"""Work and skill motions in the 3D game (15 Dec 2026, Cam: "Put them in" after the work motions viewer). Run after p24:
py -X utf8 tests/patches_p25_3d_work_motions.py, then 3d-test/build.py. The clips WorkLoop, PickUp, DigLoop and
RummageLoop are in models/Marlowe player animations.blend (blender/anims/work.py blend) and export3d.py's ACTIONS.
Game: when no other 3D action is running, marlowe3dState's act is {type: work|pickup|dig|rummage, at: the object}:
  job take steps (kgrab, kfpick, kcpick, kspick, krpick, kmtake, kglower) -> pickup (repeats while you take);
  graves (kgdig, kgfill) -> dig; every other job step (gutting, boxing, sorting, repair, sewing, Kwik returns, the
  retort), crafting at a station (make, not the welding bench) and cooking -> work; salvage and bins (gather), car
  searches (lsrch) and house searches (lsearch, not lock boxes) -> rummage.
  k3dTake (loot picked up in 3D) posts marlowe3dAct 'grab' (PickUp once).
Page: ACTSEQ work/pickup/dig/rummage loop, grab once; skAnim turns you to the object and plays it, stops when the act
ends; while digging a plain shovel (shaft, grip, blade) is laid along the hands (digFrame).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ("  const act=LK?{type:'lock',at:[LK.o.x1,LK.o.y1]}:mk?mk:a?{",
     "  const wk=k3dWork();const act=LK?{type:'lock',at:[LK.o.x1,LK.o.y1]}:mk?mk:wk&&!(a&&a.type!=='lsrch'&&!(a.type==='lsearch'&&!(a.o&&a.o.type==='lbox')))?wk:a?{"),
    ("function k3dState(){",
     "/* which work motion the 3D view plays (p25) */ const K3W_PICK=new Set(['kgrab','kfpick','kcpick','kspick','krpick','kmtake','kglower']),K3W_DIG=new Set(['kgdig','kgfill']);\n"
     "function k3dWork(){if(!action||player.path.length)return null;const t=action.type,o=action.o;let k=null;\n"
     " if(t[0]==='k'&&t!=='kitchen')k=K3W_PICK.has(t)?'pickup':K3W_DIG.has(t)?'dig':'work';\n"
     " else if(t==='make'&&action.sk!=='fab'||t==='cook')k='work';else if(t==='gather'||t==='lsrch'||t==='lsearch'&&!(o&&o.type==='lbox'))k='rummage';\n"
     " if(!k)return null;return {type:k,at:o?[o.x1,o.y1,o.x2??o.x1,o.y2??o.y1]:null};}\n"
     "function k3dState(){"),
    ("function k3dTake(d){",
     "function k3dTake(d){try{const f=document.querySelector('#k3dw iframe');f&&f.contentWindow.postMessage({marlowe3dAct:'grab'},'*');}catch(e){}"),
])

P = "3d-test/template.html"
patch(P, [
    ("sit:[['SitStart',1],['SitLoop',0]],",
     "sit:[['SitStart',1],['SitLoop',0]],work:[['WorkLoop',0]],pickup:[['PickUp',0]],dig:[['DigLoop',0]],rummage:[['RummageLoop',0]],grab:[['PickUp',1]],"),
    ("act.type==='lpick'||act.type==='lock'||act.type==='lsearch'&&act.box?'pick':null;",
     "act.type==='lpick'||act.type==='lock'||act.type==='lsearch'&&act.box?'pick':WORKK.has(act.type)?act.type:null;"),
    ("  else if(SK.kind==='weld'&&doing&&doing.k==='weld')stopAct();\n",
     "  else if(SK.kind==='weld'&&doing&&doing.k==='weld')stopAct();\n  else if(WORKK.has(SK.kind)&&doing&&doing.k===SK.kind)stopAct();\n"),
    ("function skAnim(act){",
     r"""/* work motions (p25): the shovel is laid along the hands while digging */
const WORKK=new Set(['work','pickup','dig','rummage']);let SHOV=null;
function digFrame(){const on=!!(doing&&doing.k==='dig'&&model);if(!SHOV){if(!on)return;const M=c=>new THREE.MeshStandardMaterial({color:c,roughness:.9,flatShading:true});
    SHOV={g:new THREE.Group(),s:new THREE.Mesh(new THREE.CylinderGeometry(.016,.016,1,6),M('#8a6a3e')),b:new THREE.Mesh(new THREE.BoxGeometry(.2,.26,.012),M('#5a5e62')),h:new THREE.Mesh(new THREE.BoxGeometry(.12,.02,.02),M('#2a2a2a')),L:model.getObjectByName('handL'),R:model.getObjectByName('handR')};
    SHOV.g.add(SHOV.s,SHOV.b,SHOV.h);scene.add(SHOV.g);}
  SHOV.g.visible=on&&!!SHOV.L;if(!SHOV.g.visible)return;const A=SHOV.L.getWorldPosition(new THREE.Vector3()),B=SHOV.R.getWorldPosition(new THREE.Vector3()),d=B.clone().sub(A).normalize(),U=new THREE.Vector3(0,1,0);
  const top=A.clone().addScaledVector(d,-.08),end=A.clone().addScaledVector(d,1.15),q=new THREE.Quaternion().setFromUnitVectors(U,d);
  SHOV.s.position.copy(top).add(end).multiplyScalar(.5);SHOV.s.quaternion.copy(q);SHOV.s.scale.set(1,top.distanceTo(end),1);SHOV.b.position.copy(end).addScaledVector(d,.1);SHOV.b.quaternion.copy(q);SHOV.h.position.copy(top);SHOV.h.quaternion.copy(q);}
function skAnim(act){"""),
    ("enemiesFrame(dt,now);skFrame(dt,now);heldFrame();", "enemiesFrame(dt,now);skFrame(dt,now);heldFrame();digFrame();"),
])

# the act can arrive while he is still walking up (skAnim only starts it when he stands): start it once he stops
patch(P, [
    ("function digFrame(){const on=",
     "function digFrame(){if(WORKK.has(SK.kind)&&model&&!player.moving&&!player.path.length&&!(doing&&doing.k===SK.kind)&&!(LK&&LK.on)){const a=SK.act&&SK.act.at;if(a&&a.length>=2){const fx=(a[0]+(a.length>2?a[2]:a[0])+1)/2,fy=(a[1]+(a.length>2?a[3]:a[1])+1)/2;player.face=Math.atan2(fx-(player.x+.5),fy-(player.y+.5));}doAct(SK.kind);}\n  const on="),
])

# k3dState posts with its own k3dStJ (p22's story poster had taken it over as k3dSyJ; the story poster is now k3dStoryJ)
patch("index.html", [("if(j===k3dSyJ)return;k3dSyJ=j;try{f.contentWindow.postMessage({marlowe3dState:st}", "if(j===k3dStJ)return;k3dStJ=j;try{f.contentWindow.postMessage({marlowe3dState:st}")])
