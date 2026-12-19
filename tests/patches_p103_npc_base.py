"""p103 (Cam, 18 Dec: "would it be better to just make them not copy my model?", then "yes").
Innolugu stayed drawn facing away from you. Cause: every person in 3D is a copy of the one player model file, but most were
copied from the LIVE player model, so they took your position and turn at that moment. three.js copies a turn as a quaternion
and turns it back into angles; a turn facing roughly north (cos < 0) comes back as x = z = -pi with y mirrored. The facing code
only sets y, so the copy stayed drawn as a mirror image: right from his sides, facing away from in front or behind
(Cam's readout: rx -3.142, rz -3.142; reproduced by entering the cave facing north).
Now the page keeps one clean base copy, made when the model loads (standing at zero, facing straight ahead, never shown or
moved), and every person is copied from it (npcBase()): town NPCs, story-room people, Ruth, the talking face, Innolugu and
the wake-up person.
python tests/patches_p103_npc_base.py [template.html]"""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, '3d-test', 'template.html')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b, 1)

rep("  GLTF0=gltf;for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(SkeletonUtils.clone(gltf.scene),L);",
    "  GLTF0=gltf;NPCB=SkeletonUtils.clone(gltf.scene);NPCB.position.set(0,0,0);NPCB.rotation.set(0,0,0);NPCB.scale.set(1,1,1);NPCB.updateMatrixWorld(true);   /* p103: the clean base every person is copied from */\n"
    "  for(const p of NPCS){const L=LOOKS[p.t];const n=npcDress(npcBase(),L);")
rep("new GLTFLoader().parse(b64buf(GLB_B64),'',gltf=>{",
    "/* p103: people are copied from NPCB, a copy of the player model taken at load and never shown or moved, so they never take\n"
    "   your position or turn (a copied north-facing turn came back as x = z = -pi and Innolugu was drawn mirrored, facing away) */\n"
    "let NPCB=null;const npcBase=()=>{const c=SkeletonUtils.clone(NPCB);delete c.userData.armB;delete c.userData.pitB;return c;};\n"
    "new GLTFLoader().parse(b64buf(GLB_B64),'',gltf=>{")
n = s.count("SkeletonUtils.clone(GLTF0.scene)")
s = s.replace("SkeletonUtils.clone(GLTF0.scene)", "npcBase()")
assert n == 6, n
assert "SkeletonUtils.clone(gltf.scene)" in s and s.count("SkeletonUtils.clone(gltf.scene)") == 1   # only the base itself
open(P, 'w', encoding='utf-8').write(s)
print('p103 ok:', n, 'copies now from the clean base')
