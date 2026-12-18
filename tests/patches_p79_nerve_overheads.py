# p79 (18 Dec 2026): the three Nerve shields (Shield Cybernetics 34, Shield Ranged 37, Shield Melee 40) show an icon above
# your head while on, like OSRS protection prayers (Cam: "give them an image that appears above the player when activated").
# Icons designed by Claude, no reference: melee a fist, ranged an arrow, cybernetics his eye chip. Styles A shield badge,
# B round token, C the symbol alone (window.__k3dovh.style while Cam picks).
# The game sends the shield that is on as marlowe3dState.ovh; the page hangs a sprite above the head bone.
import sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
def rep(path, pairs):
    p = ROOT + '/' + path; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
rep('index.html', [(
 "use:useSel!==null&&inv[useSel]?ITEMS[inv[useSel].id].name:null};Object.assign(st,k3dFight());",
 "use:useSel!==null&&inv[useSel]?ITEMS[inv[useSel].id].name:null,\n  ovh:(PERKS.find(p=>p[5]==='p'&&perk(p[0]))||[])[0]||null};Object.assign(st,k3dFight());   /* p79: the Nerve shield that is on, drawn above your head in 3D */")])
DRAW = open(sys.argv[2] if len(sys.argv) > 2 else ROOT + '/3d-test/ovh_draw.js', encoding='utf-8').read()
DRAW = DRAW.replace("if(typeof module!=='undefined')module.exports={ovhDraw};\n", '')
OVH = r'''/* p79: Nerve shields above your head, like OSRS protection prayers (marlowe3dState.ovh: 'smel' | 'srng' | 'scyb' | null) */
''' + DRAW + r'''const OVH={k:null,style:'A',spr:null,cv:null,drawn:''};window.__k3dovh=OVH;   /* test hook */
function ovhState(k){OVH.k=k==='smel'||k==='srng'||k==='scyb'?k:null;}
function ovhFrame(){const on=!!(OVH.k&&model&&model.visible&&!CH.on);
  if(!OVH.spr){if(!on)return;OVH.cv=document.createElement('canvas');OVH.cv.width=OVH.cv.height=128;const t=new THREE.CanvasTexture(OVH.cv);t.colorSpace=THREE.SRGBColorSpace;
    OVH.spr=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,depthTest:false,depthWrite:false}));OVH.spr.renderOrder=999;OVH.spr.scale.set(.42,.42,1);scene.add(OVH.spr);OVH.head=model.getObjectByName('head');}
  OVH.spr.visible=on;if(!on)return;
  const key=OVH.k+OVH.style;if(key!==OVH.drawn){OVH.drawn=key;ovhDraw(OVH.cv.getContext('2d'),OVH.k,OVH.style,128);OVH.spr.material.map.needsUpdate=true;}
  model.updateMatrixWorld();const h=OVH.head;if(h)h.getWorldPosition(OVH.spr.position);else OVH.spr.position.copy(model.position).y+=1.75;OVH.spr.position.y+=.62;}
'''
rep('3d-test/template.html', [
 ("/* p55: the pet turtle in 3D (Cam approved the Canal Snapper", OVH + "/* p55: the pet turtle in 3D (Cam approved the Canal Snapper"),
 ("function skState(st){if(!st||typeof st!=='object')return;SK.st=st;petState(st.pet);", "function skState(st){if(!st||typeof st!=='object')return;SK.st=st;petState(st.pet);ovhState(st.ovh);"),
 ("petFrame(dt,now);skFrame(dt,now);heldFrame();digFrame();ftFrame(dt,now);", "petFrame(dt,now);skFrame(dt,now);heldFrame();digFrame();ftFrame(dt,now);ovhFrame();"),
])
print('p79 ok')
