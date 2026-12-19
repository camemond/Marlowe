"""p98: Innolugu's cave runs smoothly (Cam: "When i go in innos cave and fight the game freezes and is laggy", then "fix all 3 keep the pictures").
Measured with tests/cave_perf_probe.py on 0.203 + p97:
 1. his first rack shot added a light (RF.lt) to the scene: three.js rebuilt 22 shaders in one frame, a 0.7 s freeze. His eye lights also
    came and went with his model. Now the three moving lights (LB: his two eyes, the rack's shots) are made once, sit in the scene while
    you're underground at strength 0 when unused, and only move. The number of lights changes only on the way in and out (as the torches do).
 2. the copies' shader was built the moment they first appeared (130 ms), and each boulder's pieces threw their material away, so the next
    boulder rebuilt it. Now caveWarm builds the copy, rock, dust, shadow, beam and shot shaders as soon as you're in the cave, and keeps one
    material of each alive.
 3. each copy drew 22 pieces (132 draw calls for six). All the plain-colour pieces of a copy are now one skinned piece with the colours
    stored per vertex and the eyes tagged (cyan/purple glow kept); the hair and the tie keep their pictures as their own pieces (Cam: keep
    the pictures). 3 draw calls a copy.
Page only (3d-test/template.html); the rules are untouched. python3 tests/patches_p98_cave_perf.py"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = '3d-test/template.html'
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)

# 1. fixed lights
rep("const IV={g:null,eyes:[],shades:[],floor:null,glass:0,glow:[],EG:window.__innoEG={halo:.12,op:.85,light:.3,dist:2.5}};",
    "const IV={g:null,eyes:[],shades:[],floor:null,glass:0,glow:[],EG:window.__innoEG={halo:.12,op:.85,light:.3,dist:2.5}};\n"
    "/* p98: the cave's moving lights (his eyes, the rack's shots) are made once and stay in the scene while you're underground, at 0 when\n"
    "   unused, so the number of lights never changes mid-fight (a change rebuilds every shader: it froze the game 0.7 s at his first rack shot) */\n"
    "const LB={g:new THREE.Group(),eyes:[0,1].map(()=>new THREE.PointLight('#38e8ff',0,2.5,2)),rack:new THREE.PointLight('#38e8ff',0,6,2)};LB.g.name='caveLights';LB.g.add(...LB.eyes,LB.rack);\n"
    "function lbOff(){for(const L of [...LB.eyes,LB.rack])L.intensity=0;}")
rep("const lt=new THREE.PointLight(col,0,IV.EG.dist,2);lt.position.copy(cf);",
    "const an=new THREE.Object3D();an.position.copy(cf);const lt=LB.eyes[IV.glow.length];lt.color.set(col);")
rep("lt.castShadow=false;hb.add(sp);hb.add(lt);IV.glow.push({sp,lt});", "hb.add(sp);hb.add(an);IV.glow.push({sp,lt,an});")
rep("q.lt.intensity=on?E.light*f:0;q.lt.distance=E.dist;", "q.lt.intensity=on?E.light*f:0;q.lt.distance=E.dist;if(on)q.an.getWorldPosition(q.lt.position);")
rep("RF.lt=new THREE.PointLight('#38e8ff',0,6,2);RF.lt.position.set(0,1.4,.5);CV.rack.add(RF.lt);",
    "RF.lt=LB.rack;CV.rack.updateMatrixWorld(true);CV.rack.localToWorld(LB.rack.position.set(0,1.4,.5));")
rep("st.group.visible=true;UG.sunI=sun.intensity;", "st.group.visible=true;scene.add(LB.g);lbOff();UG.sunI=sun.intensity;")
rep("function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();", "function ugLeave(){if(!UG.on)return;UG.on=false;caveEnd();scene.remove(LB.g);lbOff();")
rep("function caveFrame(dt,now){rkFrame(dt);", "function caveFrame(dt,now){copyLoad();caveWarm();rkFrame(dt);")
rep("  for(const f of FT.foes.values())if(f.type==='innocent'){if(!f.g)innoBuild(f);",
    "  for(const L of LB.eyes)L.intensity=0;for(const f of FT.foes.values())if(f.type==='innocent'){if(!f.g)innoBuild(f);")

# 3. merged copies: the shader takes the eye tag per vertex
rep("function cpMat(m,U){const q=m.clone();", "function cpMat(m,U){const ve=!!(m.userData&&m.userData.ve),q=m.clone();")
rep("s.vertexShader='uniform float uH,uB;varying float vWY;\\n'+", "s.vertexShader='uniform float uH,uB;varying float vWY;'+(ve?'attribute float aEye;varying float vEye;':'')+'\\n'+")
rep("vWY=(cw.y-uB)/uH;", "vWY=(cw.y-uB)/uH;${ve?'vEye=aEye;':''}")
rep("s.fragmentShader='uniform float uT,uSeed,uRev,uDis,uFl,uEye;uniform vec3 cC,cP;varying float vWY;\\n'+",
    "s.fragmentShader='uniform float uT,uSeed,uRev,uDis,uFl,uEye;uniform vec3 cC,cP;varying float vWY;'+(ve?'varying float vEye;':'')+'\\n'+")
rep("if(uEye>.5)gl_FragColor.rgb=(uEye<1.5?cC:cP)*2.6;", "{float ey=max(uEye,${ve?'vEye':'0.'});if(ey>.5)gl_FragColor.rgb=(ey<1.5?cC:cP)*2.6;}")
rep("q.customProgramCacheKey=()=>'innocopy';", "q.customProgramCacheKey=()=>ve?'innocopyv':'innocopy';")

# copyBuild split into copyLoad / copyU / copyMake
i = s.index("function copyBuild(f){"); j = s.index("  scene.add(g);f.g=g;f.h=1.05;", i)
old = s[i:j]
t0 = old.index("  g.traverse(m=>{if(!m.isMesh)return;m.frustumCulled=false;"); trav = old[t0:]
assert trav.rstrip().endswith("m.renderOrder=1;});"), trav[-60:]
new = r"""/* p98: each copy drew 22 pieces (132 draw calls for six). The plain-colour pieces become one skinned piece per face side, with the
   colours stored per vertex and the eyes tagged (aEye 1 cyan, 2 purple); the hair and tie keep their pictures as their own pieces. */
function copyMerge(g){g.scene.updateMatrixWorld(true);const sk=[];g.scene.traverse(o=>{if(o.isSkinnedMesh)sk.push(o);});let S0=null;const B={},gone=[];
  const same=o=>o.matrixWorld.equals(S0.matrixWorld)&&o.bindMatrix.equals(S0.bindMatrix)&&o.skeleton.bones.length===S0.skeleton.bones.length&&o.skeleton.bones.every((b,i)=>b===S0.skeleton.bones[i]);
  const f32=(a,n)=>{const s=a.itemSize,r=new Float32Array(a.count*s);for(let i=0;i<a.count;i++)for(let k=0;k<s;k++)r[i*s+k]=a.getComponent(i,k);return new THREE.BufferAttribute(r,s);};
  for(const o of sk){const m=o.material;if(/^Shades/.test(o.name)||/^Shades/.test(o.parent&&o.parent.name||'')){gone.push(o);continue;}
    if(Array.isArray(m)||m.map||Object.keys(o.geometry.morphAttributes).length&&o.morphTargetInfluences&&o.morphTargetInfluences.some(v=>v))continue;
    if(!S0)S0=o;else if(!same(o))continue;
    const G0=o.geometry,n=G0.attributes.position.count,G=new THREE.BufferGeometry();
    G.setAttribute('position',f32(G0.attributes.position));G.setAttribute('normal',f32(G0.attributes.normal));
    const si=G0.attributes.skinIndex,sI=new Uint16Array(n*4);for(let v=0;v<n;v++)for(let k=0;k<4;k++)sI[v*4+k]=si.getComponent(v,k);G.setAttribute('skinIndex',new THREE.BufferAttribute(sI,4));
    G.setAttribute('skinWeight',f32(G0.attributes.skinWeight));
    const c=new Float32Array(n*3),e=new Float32Array(n),ey=m.name==='eye_black'?1:m.name==='eye_black_L'?2:0;for(let v=0;v<n;v++){c[v*3]=m.color.r;c[v*3+1]=m.color.g;c[v*3+2]=m.color.b;e[v]=ey;}
    G.setAttribute('color',new THREE.BufferAttribute(c,3));G.setAttribute('aEye',new THREE.BufferAttribute(e,1));
    G.setIndex(G0.index?Array.from(G0.index.array):Array.from({length:n},(_,k)=>k));
    (B[m.side]=B[m.side]||[]).push(G);gone.push(o);}
  if(!S0)return;let made=0;
  for(const [side,L] of Object.entries(B)){const G=mergeGeometries(L,false);if(!G)continue;
    const mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:1,metalness:0,side:+side});mat.name='copy_merged';mat.userData.ve=1;
    const M=new THREE.SkinnedMesh(G,mat);M.name='Copy_merged_'+side;M.frustumCulled=false;M.position.copy(S0.position);M.quaternion.copy(S0.quaternion);M.scale.copy(S0.scale);
    S0.parent.add(M);M.bind(S0.skeleton,S0.bindMatrix);made++;}
  if(made)for(const o of gone)if(o.parent)o.parent.remove(o);ICP.merged=made;}
function copyLoad(){if(ICP.g!==null||INNO_COPY_GLB[0]==='_')return;ICP.g=1;
  new GLTFLoader().parse(b64buf(INNO_COPY_GLB),'',g=>{try{copyMerge(g);}catch(e){console.warn('copy merge',e);}ICP.g=g;for(const q of FT.foes.values())if(q.type==='innoclone'&&!q.g)copyBuild(q);},e=>{console.warn('inno copy',e);ICP.g=0;});}
const copyU=()=>({uT:{value:0},uSeed:{value:(ICP.n++)*7.31+1},uRev:{value:-1},uDis:{value:0},uFl:{value:1},uH:{value:.5},uB:{value:0},cC:{value:ICP.CY},cP:{value:ICP.PU}});
function copyMake(U){const g=SkeletonUtils.clone(ICP.g.scene);g.scale.setScalar(1.15*.5);
""" + trav.rstrip() + r"""return g;}
function copyBuild(f){copyLoad();
  if(!ICP.g||ICP.g===1)return;
  const U=copyU(),g=copyMake(U);
"""
s = s[:i] + new + s[j:]

# 2. warm-up of the fight's shaders
rep("window.__k3dcp=ICP;", r"""window.__k3dcp=ICP;
/* p98: build the fight's shaders as soon as you're in the cave, before the effects first show (each froze a frame when built mid-fight),
   and keep one material of each alive so throwing a boulder's pieces away doesn't drop its shader (the next boulder rebuilt it) */
const CW={done:0,keep:[],ok:0};
function caveWarm(){if(CW.done||!UG.on||!ICP.g||ICP.g===1||!CV.rack||CV.rack===1||!renderer.compileAsync)return;CW.done=1;rkInit();rfSetup();
  const W=new THREE.Group(),U=copyU();ICP.n--;W.add(copyMake(U));
  const k=CW.keep=[...RK.mats.map(m=>{const q=m.clone();q.transparent=true;return q;}),new THREE.MeshBasicMaterial({map:RK.sh,transparent:true,depthWrite:false}),
    new THREE.SpriteMaterial({map:RK.dust,transparent:true,depthWrite:false,color:'#b8ad9c'}),
    new THREE.LineBasicMaterial({color:ICP.CY,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,fog:false}),
    new THREE.LineBasicMaterial({color:'#ffffff',blending:THREE.AdditiveBlending,transparent:true}),new THREE.MeshBasicMaterial({color:'#ffffff'})];
  W.add(new THREE.Mesh(RK.geo,RK.gmat[0]));for(const q of k.slice(0,4))W.add(new THREE.Mesh(RK.frag[0],q));
  W.add(new THREE.Mesh(new THREE.PlaneGeometry(1,1),k[4]),new THREE.Sprite(k[5]));
  const lg=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(),new THREE.Vector3(0,1,0)]);W.add(new THREE.Line(lg,k[6]),new THREE.Line(lg,k[7]),new THREE.Mesh(new THREE.BoxGeometry(.05,.05,.05),k[8]));
  if(RF.tex){const sp=rfSpr('#38e8ff',.2);k.push(sp.material);W.add(sp);}
  W.position.set(0,-50,0);W.updateMatrixWorld(true);
  renderer.compileAsync(W,camera,scene).then(()=>{CW.ok=1;},e=>console.warn('cave warm',e));}
window.__k3dperf={LB,CW,ICP};   /* test hook (tests/cave_perf_probe.py) */""")
open(P, 'w', encoding='utf-8').write(s)
print('p98 ok')
