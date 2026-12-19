"""p102 (Cam, 18 Dec: "Build fix 1"): people and enemies off screen are no longer drawn.
Every animated piece of a person was set never to be skipped (frustumCulled=false), because an animated mesh's own bounds stay in
the bind pose. The town probe (tests/town_perf_probe.py) found 50 people, 611 pieces, about 359,000 triangles drawn every frame
wherever the camera looked. Now each piece gets a fixed sphere round its person that moves with them (CULL.R metres round the
skeleton's first bone; rigid pieces on bones get their own bounds plus CULL.PAD), and three.js skips the ones off screen.
The shadow pass has its own frustum, so people just off screen still cast their shadow into view. The player is left as it was.
Pieces are fitted a few top-level scene children per frame (CULL.N), so new people (late enemies, copies, story sets) get fitted
within about a second without a hitch. No change to how anything looks."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)

CODE = r"""/* p102: people off screen aren't drawn. Their pieces were never skipped (an animated mesh's bounds stay in the bind pose);
   each now gets a fixed sphere round its person that moves with them. Shadows have their own pass and still see people just off screen. */
const CULL={R:1.8,PAD:.6,N:24,i:0,fit:0};
const _cuV=new THREE.Vector3(),_cuM=new THREE.Matrix4();
function cullFitMesh(o){
  o.updateMatrixWorld(true);const sc=o.matrixWorld.getMaxScaleOnAxis()||1;
  if(o.isSkinnedMesh&&o.skeleton&&o.skeleton.bones.length){
    o.skeleton.bones[0].getWorldPosition(_cuV);_cuV.applyMatrix4(_cuM.copy(o.matrixWorld).invert());
    o.boundingSphere=new THREE.Sphere(_cuV.clone(),CULL.R/sc);}
  else{const g=o.geometry;if(!g)return;if(!g.boundingSphere)g.computeBoundingSphere();
    o.boundingSphere=g.boundingSphere.clone();o.boundingSphere.radius+=CULL.PAD/sc;}
  o.frustumCulled=true;o.userData.cull=1;CULL.fit++;}
function cullStep(){const ch=scene.children,n=ch.length;if(!n)return;
  for(let k=0;k<Math.min(CULL.N,n);k++){CULL.i=(CULL.i+1)%n;const c=ch[CULL.i];if(c===model)continue;
    c.traverse(o=>{if(o.isMesh&&o.frustumCulled===false&&!o.userData.cull&&!o.userData.noCull)cullFitMesh(o);});}}
window.__k3dcull=CULL;
"""
rep("const TURN=Math.PI/.64;", CODE + "const TURN=Math.PI/.64;")
rep("function frame(){\n  const dt=Math.min(clock.getDelta(),.1),now=performance.now();",
    "function frame(){\n  const dt=Math.min(clock.getDelta(),.1),now=performance.now();\n  cullStep();   /* p102 */")
open(P, 'w', encoding='utf-8').write(s); print('p102 ok')
