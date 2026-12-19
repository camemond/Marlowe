"""p107 (19 Dec 2026, Cam: "next fps fix"): FPS fix 6, no look change. Every person and animal ran its animation and had all its
bones placed every frame (79 animations, ~1.0 ms + ~0.85 ms of a 5.6 ms frame at phone size with the processor slowed 4x), though
only those on screen are seen: ~29 are hidden (the wandering enemies while the game drives a fight, story people) and most of
the rest are off screen. Now a person who is hidden, or off screen and too far to cast a shadow (p104, SHD.R), skips its
animation and its bone placing (its updateMatrixWorld is a no-op until it is drawn again); the time it skipped is played at once when it is next drawn,
so it carries on where it would have been. Town NPCs (NPCMIX), wandering enemies (ENEMIES) and fight enemies (FT.foes; not
Innolugu). Hook window.__k3dani {on, run, skip}."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf8').read()
def rep(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
assert 'function aniOn' not in s, 'p107 already applied'
rep("const TURN=Math.PI/.64;", """/* p107: people hidden, or off screen and too far to cast a shadow, don't animate until they are drawn again */
const ANI={on:true,run:0,skip:0,M:3},_anF=new THREE.Frustum(),_anM=new THREE.Matrix4(),_anS=new THREE.Sphere();
function aniFrame(){camera.updateMatrixWorld();_anM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);_anF.setFromProjectionMatrix(_anM);ANI.run=ANI.skip=0;}
function aniOn(root){if(!ANI.on||root.parent!==scene)return true;for(let o=root;o;o=o.parent)if(!o.visible)return false;
  const p=root.position,t=sun.target.position,dx=p.x-t.x,dz=p.z-t.z,R=SHD.R+2;if(dx*dx+dz*dz<R*R)return true;
  _anS.center.set(p.x,p.y+1,p.z);_anS.radius=ANI.M*Math.max(1,root.scale.x);return _anF.intersectsSphere(_anS);}
const aniNo=function(){};   /* three walks every child each frame even with matrixWorldAutoUpdate off, so a skipped person's own update is switched off */
function aniStep(m,root,dt){if(aniOn(root)){if(root.updateMatrixWorld===aniNo)delete root.updateMatrixWorld;const a=m.userData_acc||0;m.userData_acc=0;m.update(dt+a);ANI.run++;return true;}
  root.updateMatrixWorld=aniNo;m.userData_acc=(m.userData_acc||0)+dt;ANI.skip++;return false;}
ANI.npc=()=>NPCMIX;ANI.skipped=r=>r.updateMatrixWorld===aniNo;window.__k3dani=ANI;
const TURN=Math.PI/.64;""")
rep("    armPre(model);for(const m of NPCMIX)armPre(m.getRoot());\n    mixer.update(dt);for(const m of NPCMIX)m.update(dt);armPost(model);pitPost(model);for(const m of NPCMIX)armPost(m.getRoot());",
    "    aniFrame();armPre(model);for(const m of NPCMIX)if(aniOn(m.getRoot()))armPre(m.getRoot());\n    mixer.update(dt);for(const m of NPCMIX)m.__an=aniStep(m,m.getRoot(),dt);armPost(model);pitPost(model);for(const m of NPCMIX)if(m.__an)armPost(m.getRoot());   /* p107 */")
rep("function enemiesFrame(dt,now){for(const e of ENEMIES){if(!e)continue;e.mx.update(dt);", "function enemiesFrame(dt,now){for(const e of ENEMIES){if(!e)continue;aniStep(e.mx,e.o,dt);   /* p107 */")
rep("for(const f of FT.foes.values()){if(!f.g)continue;if(f.pre)f.pre();f.mx.update(dt);", "for(const f of FT.foes.values()){if(!f.g)continue;if(f.pre)f.pre();if(f.pre)f.mx.update(dt);else aniStep(f.mx,f.g,dt);   /* p107: not Innolugu */")
# the cull fit (p102) measures a piece once against its world matrix: a person skipped since it was added has a stale one,
# so update the whole chain up from the piece first (updateWorldMatrix goes through the parents, not the switched-off method)
rep("function cullFitMesh(o){\n  o.updateMatrixWorld(true);", "function cullFitMesh(o){\n  o.updateWorldMatrix(true,false);   /* p107 */")
open(P, 'w', encoding='utf8').write(s); print('p107 applied')
