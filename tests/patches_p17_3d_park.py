"""Marlowe Park in 3D (15 Dec 2026, Cam picked the fewest-triangle versions: "Fewest triangles").
Page (3d-test/template.html): the stray dog, coyote and goose join the enemies (EDEF, EAREA, ESPAWN in the game's npcs
order, indices 16-28); the rock outcrop gets its own model (CRAG_GLB, filled by build.py from 3d-test/park/crag.glb).
Game (index.html): K3D_FOES has goose, sdog, coyote. extract.py: the park is no longer left out.
Run: py -X utf8 tests/patches_p17_3d_park.py
"""
import sys

def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("3d-test/template.html", [
    ("  cbrute:{name:'Scrapper in a gas mask',lv:'??',ex:'Red coveralls, a black gas mask and a crowbar. The others get out of his way.',sp:1.45,wts:1,h:2.4}};",
     "  cbrute:{name:'Scrapper in a gas mask',lv:'??',ex:'Red coveralls, a black gas mask and a crowbar. The others get out of his way.',sp:1.45,wts:1,h:2.4},\n"
     "  /* Marlowe Park (15 Dec 2026, Cam picked the fewest-triangle models) */\n"
     "  goose:{name:'Goose',lv:6,ex:'A Canada goose. It hisses at everything, including you.',sp:.9,wts:1.1,h:.75},\n"
     "  sdog:{name:'Stray dog',lv:10,ex:'A stray with a chewed ear and no collar. It has been on its own a while.',sp:1.3,wts:1.1,h:.75},\n"
     "  coyote:{name:'Coyote',lv:15,ex:'A coyote, thin and quick. Bolder than it should be this close to town.',sp:1.4,wts:1.1,h:.8}};"),
    ("const EAREA={hall:[13,29,0,2],lot:[22,30,33,38],south:[35,39,26,30],yard:[35,39,0,17]};",
     "const EAREA={hall:[13,29,0,2],lot:[22,30,33,38],south:[35,39,26,30],yard:[35,39,0,17],pgeese:[24,38,45,60],pdogs:[2,14,55,71],pcoy:[2,38,76,88]};"),
    ("  ['scrap',36,3,'yard'],['scrap',38,10,'yard'],['scrap',37,15,'yard'],['vet',38,6,'yard']];",
     "  ['scrap',36,3,'yard'],['scrap',38,10,'yard'],['scrap',37,15,'yard'],['vet',38,6,'yard'],\n"
     "  ['goose',26,50,'pgeese'],['goose',38,51,'pgeese'],['goose',30,59,'pgeese'],['goose',37,46,'pgeese'],['goose',27,56,'pgeese'],\n"
     "  ['sdog',3,58,'pdogs'],['sdog',10,62,'pdogs'],['sdog',13,57,'pdogs'],['sdog',8,68,'pdogs'],\n"
     "  ['coyote',5,80,'pcoy'],['coyote',10,86,'pcoy'],['coyote',32,80,'pcoy'],['coyote',35,86,'pcoy']];   // same order as the game's npcs"),
    ("  bush:p=>{const cx=cx_(p),cz=cz_(p),b=base(p);",
     "  /* rock outcrop with the cave mouth (15 Dec 2026, blender/npcs/park/build_crag.py, Cam picked the 327-triangle one):\n"
     "     model origin at the prop's north-west tile corner, x = tile x, z = tile y */\n"
     "  crag:p=>{new GLTFLoader().parse(b64buf(CRAG_GLB),'',g=>{const o=g.scene;o.position.set(p.x1*S,base(p),p.y1*S);o.scale.setScalar(S/1.15);\n"
     "    o.traverse(m=>{if(m.isMesh){m.material.metalness=0;m.material.flatShading=true;m.material.needsUpdate=true;m.castShadow=true;m.receiveShadow=true;}});scene.add(o);},e=>console.warn('crag',e));},\n"
     "  bush:p=>{const cx=cx_(p),cz=cz_(p),b=base(p);"),
    ("const ENEMY_GLB=__ENEMY_GLB__;", "const ENEMY_GLB=__ENEMY_GLB__;"),
    ("const GLB_B64 = \"__GLB__\";", "const GLB_B64 = \"__GLB__\";\nconst CRAG_GLB = \"__CRAG_GLB__\";"),
    ("  if(p.ex&&p.t!=='pipes'){const h=p.t==='lamp'?4.2:p.t==='tree'?3.2:",
     "  if(p.ex&&p.t!=='pipes'){const h=p.t==='crag'?3.2:p.t==='lamp'?4.2:p.t==='tree'?3.2:"),
])
patch("index.html", [
    ("const K3D_FOES=new Set(['rat','srat','coon','punk','scrap','vet','cscrap','cbrute']);",
     "const K3D_FOES=new Set(['rat','srat','coon','punk','scrap','vet','cscrap','cbrute','goose','sdog','coyote']);/* park animals (15 Dec 2026) */"),
])
patch("3d-test/extract.py", [
    ("def in_park(x, y):          # Marlowe Park (south of town, east of x 0) is left out for now\n    return 0 <= x < 40 and y >= 49",
     "def in_park(x, y):          # Marlowe Park is in 3D since 15 Dec 2026 (was left out)\n    return False"),
])
patch("3d-test/build.py", [
    ("for k in ('rat', 'srat', 'coon', 'punk', 'scrap', 'vet', 'cscrap', 'cbrute')}",
     "for k in ('rat', 'srat', 'coon', 'punk', 'scrap', 'vet', 'cscrap', 'cbrute', 'goose', 'sdog', 'coyote')}"),
    (".replace('__ENEMY_GLB__', json.dumps(eg))",
     ".replace('__ENEMY_GLB__', json.dumps(eg)).replace('__CRAG_GLB__', base64.b64encode(open(os.path.join(here, 'park', 'crag.glb'), 'rb').read()).decode())"),
])
