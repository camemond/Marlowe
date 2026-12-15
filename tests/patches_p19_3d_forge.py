"""Mr. Wen's forge in 3D (15 Dec 2026, Cam: "ok lets redo it all in 3d"). The forge scene (forgeScene(): the basement
under the Golden Lantern kitchen, story fence st 2) used to fall back to the 2D view. Now the game treats it like the church
visits (p18): k3dSetOK() is true while scene==='forge', the marlowe3dChap message carries sc 'forge', the player's tile,
the 2D camera (cine pt (20,18), zoom 1.6, pitch 44) and npcs [['wen',21,17,'W']]; the page builds the forge set
(3d-test/sets.js forge()) and stands Mr. Wen at the anvil facing it. Run after p18: py -X utf8 tests/patches_p19_3d_forge.py
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    ("function k3dChapOK(){return !!chap&&(chap.sc==='chapel'||chap.sc==='church');}",
     "function k3dChapOK(){return !!chap&&(chap.sc==='chapel'||chap.sc==='church')||scene==='forge';}   /* + Mr. Wen's forge (p19) */"),
    (" const d=ok?{sc:chap.sc,in:scene===chap.sc,x:player.x,y:player.y,sit:!!player.sit,fade:fadeA,ruth:chap.sc==='chapel'&&story.sanct.st>=2,",
     " const d=ok&&!chap?{sc:scene,in:true,x:player.x,y:player.y,sit:false,fade:fadeA,npcs:scene==='forge'?[['wen',21,17,'W']]:[],cam:cine?{f:cine.follow?1:0,pt:cine.pt||null,p:cine.pitch,z:cine.zoom,s:cine.slow?1:0}:null}:\n"
     "  ok?{sc:chap.sc,in:scene===chap.sc,x:player.x,y:player.y,sit:!!player.sit,fade:fadeA,ruth:chap.sc==='chapel'&&story.sanct.st>=2,"),
])
patch("3d-test/template.html", [
    ("  if(CH.ruth)CH.ruth.visible=false;\n",
     "  if(CH.ruth)CH.ruth.visible=false;for(const n of Object.values(CH.npc||{}))n.visible=false;\n"
     "  if(GLTF0)for(const [k,x,y,f] of d.npcs||[]){if(!LOOKS[k])continue;CH.npc=CH.npc||{};let n=CH.npc[k];if(!n){const c0=SkeletonUtils.clone(GLTF0.scene);delete c0.userData.armB;n=CH.npc[k]=npcDress(c0,LOOKS[k]);scene.add(n);\n"
     "      const mx=new THREE.AnimationMixer(n),c=GLTF0.animations.find(c=>c.name==='Relaxed');if(c)mx.clipAction(c).play();NPCMIX.push(mx);}\n"
     "    n.position.set((x+.5)*S,0,(y+.5)*S).add(CHOFF);n.rotation.y={N:Math.PI,S:0,E:Math.PI/2,W:-Math.PI/2}[f]||0;n.visible=true;}\n"),
    ("function chEnd(){if(!CH.on)return;CH.on=false;for(const k in CH.sets)CH.sets[k].group.visible=false;if(CH.ruth)CH.ruth.visible=false;",
     "function chEnd(){if(!CH.on)return;CH.on=false;for(const k in CH.sets)CH.sets[k].group.visible=false;if(CH.ruth)CH.ruth.visible=false;for(const n of Object.values(CH.npc||{}))n.visible=false;"),
])
