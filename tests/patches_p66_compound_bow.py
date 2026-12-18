"""p66 (17 Dec 2026, Cam: "compound bow" ... picked C fewer triangles with painted rust and rivets, stance B hunter; then
"Yew shortbow", "Made at the bench", "Rune-arrow strength"). The level-40 Marksmanship launcher.
Compound bow `cbow`: OSRS yew shortbow (Ranged +47), speed 4, range 8, Marksmanship 40; fires only goose-feather arrows.
Fabrication 42 at the bench: 3 steel, 1 copper wire coil, 1 rubber.
Goose-feather arrows `garrows`: OSRS rune arrows (ranged strength +49), Marksmanship 40, need the compound bow.
Fabrication 40: 5 goose feathers (the park geese drop them) and 1 steel make 10.
3D: Held_cbow on the right hand (left-handed archer: the string is drawn with the left), Hold_bow and BowShot (release frame 26
like the slingshot). The page draws the string (to the left hand's pinch while drawn), the nocked arrow, and the arrow in flight."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
# items
a = " rocket:{name:'Wrist-rocket',value:80,ex:'A braced slingshot. Much stronger.',eq:{slot:'weapon',sling:1,rng:29,speed:4,range:7,req:{marks:30}}},\n"
h = rep(h, a, a + " cbow:{name:'Compound bow',value:240,ex:'A compound bow cut from steel plate, with fibreglass limbs bolted on. It only fires arrows.',eq:{slot:'weapon',sling:1,bow:1,rng:47,speed:4,range:8,req:{marks:40}}},\n")
a = "eq:{slot:'ammo',rstr:31,need:'rocket',req:{marks:30}}},\n"
h = rep(h, a, a + " garrows:{name:'Goose-feather arrows',stack:1,some:1,value:5,ex:'Carbon arrows fletched with goose feathers. Only a compound bow can fire them.',eq:{slot:'ammo',rstr:49,need:'cbow',req:{marks:40}}},\n")
# the bow fires only arrows
a = "if(am.eq.need&&equip.weapon.id!==am.eq.need){reqPop(am.name+' need a '+ITEMS[am.eq.need].name.toLowerCase()+' to fire.');action=null;return;}"
h = rep(h, a, a + "if(w.eq.bow&&!am.eq.need){reqPop('A compound bow only fires arrows.');action=null;return;}")
# 3D: the shot kind
h = rep(h, "mv=r?(w&&w.eq&&w.eq.sling?'sling':'')", "mv=r?(w&&w.eq&&w.eq.sling?(w.eq.bow?'bow':'sling'):'')")
# recipes
h = rep(h, "['mh_ti',41,160,{moto:1,titan:3}],['machete',42,170,{titan:2}],",
        "['garrows',40,45,{feather:5,steel:1},10],['mh_ti',41,160,{moto:1,titan:3}],['machete',42,170,{titan:2}],['cbow',42,170,{steel:3,coil:1,rubber:1}],")
# guide rows: Fabrication and Marksmanship
h = rep(h, "[38,'Angle grinder','','grinder',1],[41,'Titanium-plated helmet','','mh_ti',1],[42,'Titanium machete','','machete',1],",
        "[38,'Angle grinder','','grinder',1],[40,'Goose-feather arrows','From goose feathers and steel. The park geese drop feathers.','garrows',1],[41,'Titanium-plated helmet','','mh_ti',1],[42,'Titanium machete, compound bow','','machete',1],")
a = "The jacket and pants need Defence 40 too.','coy_jacket',1]]},\n nerve:"
h = rep(h, a, "The jacket and pants need Defence 40 too.','coy_jacket',1],[40,'Compound bow + goose-feather arrows','Arrows only fire from a compound bow. Fabrication.','cbow',1]]},\n nerve:")
# 2D fallback icon and look-preview colour
h = rep(h, " pipe:rod('#6f767c',5),machete:", " pipe:rod('#6f767c',5),cbow:(g,L)=>{L(10,4,6,16,'#3d4632',3);L(6,16,10,28,'#3d4632',3);L(9,10,9,22,'#5d6268',4);L(10,4,22,16,'#222',1);L(22,16,10,28,'#222',1);L(14,16,27,16,'#19191b',1.5);L(24,14,27,16,'#8c8a84',2);},machete:")
h = rep(h, "rebar:'#6a5040',machete:'#7d8894',", "rebar:'#6a5040',machete:'#7d8894',cbow:'#5d6268',")
open(P, 'w', encoding='utf-8').write(h)

T = '3d-test/template.html'; t = open(T, encoding='utf-8').read()
t = rep(t, "sling:[['Slingshot',1]],", "sling:[['Slingshot',1]],bow:[['BowShot',1]],")
# shot timing: the arrow leaves at frame 26 (~1080 ms like the slingshot) and flies fast and flat
t = rep(t, "const k=e[4]==='kick'||e[4]==='sling'?e[4]:", "const k=e[4]==='kick'||e[4]==='sling'||e[4]==='bow'?e[4]:")
t = rep(t, "const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+(k==='sling'?1080:460),d:k==='sling'?220:300,sl:k==='sling'}:null;",
        "const pj=e[2]&&f?{k:'proj',f,col:e[3]||'#888',t:now+(k==='sling'||k==='bow'?1080:460),d:k==='bow'?140:k==='sling'?220:300,sl:k==='sling'||k==='bow',bow:k==='bow'}:null;")
t = rep(t, "if(P.pj){P.pj.t=now+(P.k==='sling'?1080:460);", "if(P.pj){P.pj.t=now+(P.k==='sling'||P.k==='bow'?1080:460);")
t = rep(t, "pa.k==='sling'?1300:", "pa.k==='sling'?1300:pa.k==='bow'?1230:")
# the arrow in flight: from the bow's rest, nearly flat, pointing along its path
t = rep(t, "if(!x.m){const hand=model.getObjectByName('handR')||model;x.p0=hand.getWorldPosition(new THREE.Vector3());",
        "if(!x.m){const hand=x.bow&&HELD.cbow_rest||model.getObjectByName('handR')||model;x.p0=hand.getWorldPosition(new THREE.Vector3());")
t = rep(t, "x.m.position.lerpVectors(x.p0,to,k);x.m.position.y+=Math.sin(k*Math.PI)*.5;",
        "x.m.position.lerpVectors(x.p0,to,k);x.m.position.y+=Math.sin(k*Math.PI)*(x.bow?.06:.5);if(x.bow)x.m.quaternion.setFromUnitVectors(HELD_UP,FT_V.copy(to).sub(x.p0).normalize());")
t = rep(t, "function heldProj(sl){const id=sl?EQ.ammo:EQ.weapon,b=id&&HELD[id];if(!b||!(sl||HELD_THROWN.has(id)))return null;",
        "function heldProj(sl){const id=sl?EQ.ammo:EQ.weapon,b=id&&HELD[id];if(!b||!(sl||HELD_THROWN.has(id)))return null;\n  if(id==='garrows'){const m=b.clone(true);m.matrixAutoUpdate=true;m.scale.setScalar(HELD_WS);m.traverse(o=>{o.visible=true;if(o.isMesh)o.castShadow=true;});return m;}")
# held: the bow on the right hand; the string and the nocked arrow drawn here
t = rep(t, "const HELD_SET=['bat','pipe','rebar','machete',", "const HELD_SET=['cbow','bat','pipe','rebar','machete',")
t = rep(t, "  for(const k of ['band_slingshot','band_rocket','pouch_slingshot','pouch_rocket','float','shovel']){",
        "  for(const k of ['band_slingshot','band_rocket','pouch_slingshot','pouch_rocket','float','shovel','garrows']){")
t = rep(t, "  const k=(w==='slingshot'&&(am==='washers'||am==='nuts'))||(w==='rocket'&&am==='bearings')?am:w==='machete'?'pipe':w;",
        "  const k=(w==='slingshot'&&(am==='washers'||am==='nuts'))||(w==='rocket'&&am==='bearings')?am:w==='machete'?'pipe':w==='cbow'?'bow':w;")
a = "  vis.torch=vis.hood=!mv&&!!doing&&doing.k==='weld';\n"
t = rep(t, a, "  const bw=!sk&&w==='cbow'&&HELD.cbow?1:0,bdraw=!!bw&&clip==='BowShot'&&t>=10/24&&t<25.5/24;if(bw)vis.cbow=1;\n" + a)
a = "  for(const k of ['slingshot','rocket']){const p=HELD['pouch_'+k],b1=HELD['band_'+k],b2=HELD['band2_'+k],on=fr===k;"
t = rep(t, a, "  bowFrame(bw,bdraw);\n" + a)
a = "/* a thrown item or slingshot ammo in flight:"
t = rep(t, a, """/* compound bow (17 Dec 2026, Cam picked bow C and stance B): the string runs cam to cam, pulled to the left hand's pinch
   from the hook (frame 11) to the release (frame 26); the goose-feather arrow sits on it, pointing through the rest */
const HELD_UP=new THREE.Vector3(0,1,0),BOWV=[new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3(),new THREE.Vector3()];let BOWS=null;
function bowFrame(on,drawn){if(!BOWS){const mt=new THREE.MeshStandardMaterial({color:'#2a2622',roughness:1});
    BOWS=[0,1].map(()=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(1,1,1,4),mt);m.visible=false;scene.add(m);return m;});}
  const A=HELD.garrows;if(A)A.visible=false;BOWDBG={on:!!on,drawn:!!drawn,ammo:EQ.ammo,A:!!A,rest:!!HELD.cbow_rest,arrow:false};
  if(!on||!HELD.cbow_top||!HELD.cbow_bot){BOWS[0].visible=BOWS[1].visible=false;return;}
  const [T,B,M,R,D]=BOWV;HELD.cbow_top.getWorldPosition(T);HELD.cbow_bot.getWorldPosition(B);
  if(drawn&&HELD.lpinch)HELD.lpinch.getWorldPosition(M);else M.copy(T).add(B).multiplyScalar(.5);
  for(const [s,a,b] of [[BOWS[0],T,M],[BOWS[1],M,B]]){s.visible=true;s.position.copy(a).add(b).multiplyScalar(.5);D.copy(b).sub(a);
    s.scale.set(.0018*HELD_WS,D.length(),.0018*HELD_WS);s.quaternion.setFromUnitVectors(HELD_UP,D.normalize());}
  if(drawn&&A&&EQ.ammo==='garrows'&&HELD.cbow_rest){HELD.cbow_rest.getWorldPosition(R);A.visible=true;A.position.copy(M);
    A.quaternion.setFromUnitVectors(HELD_UP,D.copy(R).sub(M).normalize());A.scale.setScalar(HELD_WS);BOWDBG.arrow=true;}}
let BOWDBG={};window.__k3dbow=()=>BOWDBG;   /* test hook */
""" + a)
open(T, 'w', encoding='utf-8').write(t)
print('p66 ok')
# icons: the 3D renders (blender/icons3d/icons64/cbow.png with the string painted on, garrows.png)
import io, json, base64
from PIL import Image
h = open(P, encoding='utf-8').read(); M = {}
for k in ('cbow', 'garrows'):
    b = io.BytesIO(); Image.open('blender/icons3d/icons64/%s.png' % k).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
a = "\nfunction icon3d(src){"
h = rep(h, a, "\nObject.assign(ICON3D," + json.dumps(M, separators=(',', ':')) + ");   /* p66: compound bow, goose-feather arrows */" + a)
open(P, 'w', encoding='utf-8').write(h)
print('p66 icons ok')
