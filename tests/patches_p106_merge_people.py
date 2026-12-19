"""p106 (18 Dec 2026, Cam: "one piece per person"): FPS fix 5. After p105 a person still drew ~12 separate pieces (body, face,
top, pants, shoes, hair, hat parts...), each its own draw call and its own skeleton. personMerge (3d-test/person_merge.js,
pasted in here) bakes every shown skinned piece of a person that uses the same bones into one piece per kind of material:
all plain-colour pieces into one (colour, roughness and metalness stored per vertex, one shared shader), pieces with a picture
merged with others using the same picture. Shape keys in use are baked in, so only for people never re-dressed (the same as
p105: town NPCs, story-room people, Ruth, story actors) and the enemy models (merged once when loaded, then copied).
Town people and enemies: 598 pieces -> 149. No look change: tests/k3d_merge_test.py renders every look and every enemy both ways.
Hook window.__k3dpm (n taken out, made, skip reasons, cmp(look), cmpE(enemy))."""
import os, sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(P, encoding='utf8').read()
def rep(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
assert 'function personMerge' not in s, 'p106 already applied'
PM = open(os.path.join(ROOT, '3d-test', 'person_merge.js'), encoding='utf8').read().strip()
# test hook: render one person (or enemy) dressed the p105 way and merged, same pose, and compare the pixels
CMP = r"""
PM.shoot=(roots,clipName,t,yaw)=>{const W=200,H=400,rt=new THREE.WebGLRenderTarget(W,H),sc=new THREE.Scene();sc.add(new THREE.HemisphereLight(0xffffff,0x555555,1.6));
  const dl=new THREE.DirectionalLight(0xffffff,2.2);dl.position.set(2,3,4);sc.add(dl);const cam=new THREE.PerspectiveCamera(30,W/H,.05,30);
  const cc=new THREE.Color(),ca=renderer.getClearAlpha();renderer.getClearColor(cc);const shots=[];
  for(const [n,anims] of roots){n.position.set(0,0,0);n.rotation.y=yaw;sc.add(n);const mx=new THREE.AnimationMixer(n);const c=anims.find(a=>a.name===clipName)||anims[0];if(c){mx.clipAction(c).play();mx.update(t);}
    n.updateMatrixWorld(true);const bb=new THREE.Box3().setFromObject(n),h=Math.max(.3,bb.max.y-bb.min.y),cy=(bb.max.y+bb.min.y)/2;
    cam.position.set(0,cy,h*2.1+1);cam.lookAt(0,cy,0);cam.updateMatrixWorld(true);
    renderer.setRenderTarget(rt);renderer.setClearColor(0x202020,1);renderer.clear();renderer.render(sc,cam);const px=new Uint8Array(W*H*4);renderer.readRenderTargetPixels(rt,0,0,W,H,px);
    renderer.setRenderTarget(null);sc.remove(n);mx.stopAllAction();shots.push(px);}
  renderer.setClearColor(cc,ca);rt.dispose();
  const [a,b]=shots;let diff=0,maxd=0,body=0;for(let i=0;i<a.length;i+=4){const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));if(d>maxd)maxd=d;if(d>12)diff++;if(a[i]!==32||a[i+1]!==32||a[i+2]!==32)body++;}
  const cv=document.createElement('canvas');cv.width=W*2;cv.height=H;const x=cv.getContext('2d');shots.forEach((p,k)=>{const im=x.createImageData(W,H);for(let y=0;y<H;y++)im.data.set(p.subarray((H-1-y)*W*4,(H-y)*W*4),y*W*4);x.putImageData(im,k*W,0);});
  const cnt=n=>{let m=0;n.traverseVisible(o=>{if(o.isMesh)m++;});return m;};
  return {pieces:[cnt(roots[0][0]),cnt(roots[1][0])],body,diff,maxd,png:cv.toDataURL()};};
PM.mk=k=>npcPrune(npcDress(npcBase(),LOOKS[k]));PM.glb=k=>ENEMY_GLB[k];
PM.cmp=(k,t=.37,yaw=.6)=>{const L=LOOKS[k],a=npcPrune(npcDress(npcBase(),L)),b=personMerge(npcPrune(npcDress(npcBase(),L)));return PM.shoot([[a,GLTF0.animations],[b,GLTF0.animations]],L.sit?'SitLoop':'Walk',t,yaw);};
PM.cmpE=(k,t=.37,yaw=.6)=>new Promise(res=>new GLTFLoader().parse(b64buf(ENEMY_GLB[k]),'',g=>{const a=SkeletonUtils.clone(g.scene);personMerge(g.scene);const b=SkeletonUtils.clone(g.scene);
  res(PM.shoot([[a,g.animations],[b,g.animations]],'Walk',t,yaw));},e=>res({err:String(e)})));"""
rep("function npcDress(n,L){", PM + CMP + "\nfunction npcDress(n,L){")
# people never re-dressed (the p105 ones)
rep("for(const p of NPCS){const L=LOOKS[p.t];const n=npcPrune(npcDress(npcBase(),L));", "for(const p of NPCS){const L=LOOKS[p.t];const n=personMerge(npcPrune(npcDress(npcBase(),L)));")
rep("n=CH.npc[k]=npcPrune(npcDress(c0,LOOKS[k]));", "n=CH.npc[k]=personMerge(npcPrune(npcDress(c0,LOOKS[k])));")
rep("if(!CH.ruth){const n=npcPrune(npcDress(npcBase(),LOOKS.ruth));", "if(!CH.ruth){const n=personMerge(npcPrune(npcDress(npcBase(),LOOKS.ruth)));")
rep("if(!A){const c0=npcBase();delete c0.userData.armB;const n=npcPrune(npcDress(c0,LOOKS[k]));", "if(!A){const c0=npcBase();delete c0.userData.armB;const n=personMerge(npcPrune(npcDress(c0,LOOKS[k])));")
# enemies: merged once when loaded (wandering copies and fight copies are cloned from the merged scene)
rep("new GLTFLoader().parse(b64buf(ENEMY_GLB[k]),'',g=>{proto[k]=g;if(--left===0)spawn();}", "new GLTFLoader().parse(b64buf(ENEMY_GLB[k]),'',g=>{personMerge(g.scene);proto[k]=g;if(--left===0)spawn();}")
rep("new GLTFLoader().parse(b64buf(b),'',g=>{g.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;}});",
    "new GLTFLoader().parse(b64buf(b),'',g=>{personMerge(g.scene);g.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;}});")
open(P, 'w', encoding='utf8').write(s); print('p106 applied')
