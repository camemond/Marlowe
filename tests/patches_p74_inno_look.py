"""p74 (18 Dec 2026): Innolugu dressed in the cave with his approved look (Cam: "1"): hair C, the game's blazer in grey with a white
shirt, grey chinos, black sneakers, the cream tie with gold stripes (A, fewer triangles) and a flat cream pocket square, the game's
sunglasses. Below 30% (the game's n.glass) the sunglasses drop to the floor in front of him and his eyes glow, cyan right and purple
left, each flickering on its own. Hair, tie and square come from 3d-test/innolugu/inno.glb (blender/innolugu/inno_game.py) and hang
on the head / chest bones through the body's bind matrices, so player.glb is unchanged."""
def sub(p, pairs):
    h = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert h.count(a) == 1, (p, a[:70]); h = h.replace(a, b)
    open(p, 'w', encoding='utf-8').write(h)
sub('3d-test/template.html', [
 ("  innocent:{top:'#9a9ca6',top2:'#8e909a',leg:'#8e909a',skin:'#4a2e1e',shoe:'#1a1614',face:'N',look:{top:'collared',topC:'#9a9ca6',legs:'chinos',legC:'#8e909a',hair:'afro',hairC:'#8e8e92',beard:'',skin:'#4a2e1e',shoeC:'#1a1614'}},/* cave boss (p20): existing pieces until his own suit is designed */",
  "  innocent:{top:'#8c8e96',top2:'#ecebe6',leg:'#8c8e96',skin:'#4a2e1e',shoe:'#1a1614',face:'N',look:{top:'blazer',topC:'#8c8e96',top2:'#ecebe6',legs:'chinos',legC:'#8c8e96',hair:'',beard:'',skin:'#4a2e1e',shoeC:'#1a1614',shades:1}},/* Innolugu (p74, Cam approved 18 Dec): grey suit; hair C, tie and square added in caveDress */"),
 ("const RACK_GLB = '__RACK_GLB__';", "const INNO_GLB = '__INNO_GLB__';   /* p74: Innolugu's hair C, tie, pocket square, floor glasses */\nconst RACK_GLB = '__RACK_GLB__';"),
 ("function caveRack(){",
  "/* p74: Innolugu's own pieces and the glasses-off look */\n"
  "const IV={g:null,eyes:[],shades:[],floor:null,glass:0};\n"
  "function caveDress(I){if(!INNO_GLB||INNO_GLB[0]==='_')return;\n"
  "  new GLTFLoader().parse(b64buf(INNO_GLB),'',g=>{IV.g=g;const sk=[];I.traverse(o=>{if(o.isSkinnedMesh)sk.push(o);});const S0=sk[0];\n"
  "    const bone=n=>{let b=null;I.traverse(o=>{if(o.isBone&&o.name===n)b=o;});return b;};\n"
  "    const hang=(src,bn)=>{const b=bone(bn);if(!b||!S0)return null;const k=S0.skeleton.bones.indexOf(b);if(k<0)return null;\n"
  "      const m=src.clone();m.traverse(q=>{if(q.isMesh){q.castShadow=true;q.frustumCulled=false;const ms=Array.isArray(q.material)?q.material:[q.material];for(const x of ms){x.roughness=1;x.metalness=0;if(x.map){x.map.colorSpace=THREE.SRGBColorSpace;x.map.magFilter=THREE.NearestFilter;}}}});\n"
  "      m.matrixAutoUpdate=false;m.matrix.copy(S0.skeleton.boneInverses[k]).multiply(S0.bindMatrix);b.add(m);return m;};\n"
  "    const N=n=>g.scene.getObjectByName(n);hang(N('Inno_hair'),'head');hang(N('Inno_tie'),'chest');hang(N('Inno_square'),'chest');\n"
  "    const f=N('Inno_floor_shades').clone();f.traverse(q=>{if(q.isMesh){q.castShadow=true;q.material=q.material.clone();q.material.roughness=q.material.name==='shades_lens'?.35:1;q.material.metalness=0;}});f.visible=false;scene.add(f);IV.floor=f;window.__k3dinno=IV;});\n"
  "  /* the eyes: Face's eye_black split into his right (-x, cyan) and left (+x, purple), each its own glowing material */\n"
  "  I.traverse(o=>{if(!o.isSkinnedMesh)return;if(o.name==='Shades'||(o.parent&&o.parent.name==='Shades'))IV.shades.push(o);\n"
  "    if(o.material&&o.material.name==='eye_black'&&!IV.eyes.length){const G=o.geometry,ix=G.index.array,P=G.attributes.position,R=[],L=[];\n"
  "      for(let t=0;t<ix.length;t+=3){const x=P.getX(ix[t])+P.getX(ix[t+1])+P.getX(ix[t+2]);(x<0?R:L).push(ix[t],ix[t+1],ix[t+2]);}\n"
  "      const gR=G.clone();gR.setIndex(R);const gL=G.clone();gL.setIndex(L);o.geometry=gR;const mL=o.material.clone();\n"
  "      const oL=new THREE.SkinnedMesh(gL,mL);oL.name='Inno_eye_L';oL.frustumCulled=false;oL.bind(o.skeleton,o.bindMatrix);o.parent.add(oL);\n"
  "      if(o.morphTargetInfluences){oL.morphTargetDictionary=o.morphTargetDictionary;oL.morphTargetInfluences=o.morphTargetInfluences;}\n"
  "      o.material.emissive.set('#38e8ff');mL.emissive.set('#b24bff');o.material.emissiveIntensity=mL.emissiveIntensity=0;IV.eyes=[o.material,mL];}});}\n"
  "function caveGlass(I,b,now){const on=!!(b&&b[3]);for(const s of IV.shades)s.visible=!on;\n"
  "  if(on&&!IV.glass&&IV.floor){const a=I.rotation.y;IV.floor.position.set(I.position.x+Math.sin(a)*.45+Math.cos(a)*.2,0,I.position.z+Math.cos(a)*.45-Math.sin(a)*.2);IV.floor.rotation.y=a+.6;IV.floor.visible=true;}\n"
  "  if(!on&&IV.floor)IV.floor.visible=false;IV.glass=on?1:0;\n"
  "  if(IV.eyes.length){IV.eyes[0].emissiveIntensity=on?Math.max(0,1.6+.9*Math.sin(now*.009)*Math.sin(now*.0031)+(Math.random()<.03?-1.5:0)):0;\n"
  "    IV.eyes[1].emissiveIntensity=on?Math.max(0,1.6+.9*Math.sin(now*.0077+1)*Math.sin(now*.0027)+(Math.random()<.03?-1.5:0)):0;}}\n"
  "function caveRack(){"),
 ("CV.inno=npcDress(c0,LOOKS.innocent);CV.inno.scale.setScalar(1.15);scene.add(CV.inno);",
  "CV.inno=npcDress(c0,LOOKS.innocent);CV.inno.scale.setScalar(1.15);scene.add(CV.inno);caveDress(CV.inno);"),
 ("CV.mx.update(dt);ftBarSet(CV.bar,f[2],f[3]);", "CV.mx.update(dt);caveGlass(I,d.boss,now);ftBarSet(CV.bar,f[2],f[3]);"),
 ("function caveEnd(){if(CV.inno)CV.inno.visible=false;", "function caveEnd(){if(CV.inno)CV.inno.visible=false;if(IV.floor)IV.floor.visible=false;IV.glass=0;"),
])
sub('3d-test/build.py', [
 (".replace('__RACK_GLB__',", ".replace('__INNO_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'inno.glb'), 'rb').read()).decode()).replace('__RACK_GLB__',"),
])
sub('index.html', [
 ("chat('Innolugu takes off his glasses. His eyes are lit from inside.','w');", "chat('Innolugu pulls off his glasses and drops them. His eyes are lit from inside.','w');"),
])
print('p74 ok')
