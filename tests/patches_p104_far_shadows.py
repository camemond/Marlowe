"""p104 (18 Dec 2026, Cam: "Build A"): FPS fix 3. People and animals more than 12 m from the middle of the sun's shadow area
(sun.target = the camera's target, you) cast no shadow; nearer ones keep theirs. Drawing people into the shadow was most of the
shadow cost (tests/town_perf_probe.py PERF_SHADOW/PERF_COMBO). Page only (3d-test/template.html), then run 3d-test/build.py.
Roots: scene children holding a SkinnedMesh, not the player, not at the world origin; the list is rebuilt when the scene's
child count changes or every 120 frames (then every root is re-applied). Each mesh's own castShadow is kept in userData.cs0."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf8').read()
def rep(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
rep("window.__k3dcull=CULL;", """window.__k3dcull=CULL;
const SHD={R:12,roots:[],len:-1,t:0};   /* p104: people far from you cast no shadow */
function shdStep(){const ch=scene.children;
  if(ch.length!==SHD.len||++SHD.t>120){SHD.t=0;SHD.len=ch.length;SHD.roots=[];
    for(const c of ch){if(c===model||c.position.lengthSq()<.01)continue;let sk=false;c.traverse(o=>{if(o.isSkinnedMesh)sk=true;});if(sk){c.userData.shFar=undefined;SHD.roots.push(c);}}}
  const p=sun.target.position,R2=SHD.R*SHD.R;
  for(const c of SHD.roots){const dx=c.position.x-p.x,dz=c.position.z-p.z,far=dx*dx+dz*dz>R2;
    if(c.userData.shFar===far)continue;c.userData.shFar=far;
    c.traverse(o=>{if(!o.isMesh)return;if(o.userData.cs0===undefined)o.userData.cs0=o.castShadow;o.castShadow=far?false:o.userData.cs0;});}}
window.__k3dshd=SHD;""")
rep("  cullStep();   /* p102 */", "  cullStep();   /* p102 */\n  shdStep();   /* p104 */")
open(P, 'w', encoding='utf8').write(s); print('p104 applied')
