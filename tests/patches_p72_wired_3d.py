"""p72 (Cam, 18 Dec 2026: "lets work on the 3d items"): the wired machete and wired compound bow in 3D. They are the game's
machete and bow with eye chip A and its copper wire bands (blender/innolugu/build_chip.py, chip_game.py ->
3d-test/innolugu/wired.glb), hung on Held_machete / Held_cbow and shown only while the wired one is wielded. The page treats
wmachete as machete and wcbow as cbow for holds, swings and the bow string (eqIn)."""
import sys
T = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
B = sys.argv[2] if len(sys.argv) > 2 else '3d-test/build.py'
def patch(p, reps):
    s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:90])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
patch(T, [
 ("const TIWRECK_GLBS = __TIWRECK_GLBS__;",
  "const WIRED_GLB = '__WIRED_GLB__';   /* p72: eye chip A + wire bands for the wired machete and bow */\n"
  "const WIRED={wmachete:'machete',wcbow:'cbow'};const eqIn=e=>{e=e||{};const b=WIRED[e.weapon];return b?Object.assign({},e,{weapon:b,wired:e.weapon}):e;};\n"
  "const TIWRECK_GLBS = __TIWRECK_GLBS__;"),
 ("let EQ=INIT.equip||{};", "let EQ=eqIn(INIT.equip);"),
 ("if(d.marlowe3dEquip){EQ=d.marlowe3dEquip;", "if(d.marlowe3dEquip){EQ=eqIn(d.marlowe3dEquip);"),
 ("  heldSetup();document.getElementById('load').remove();",
  "  heldSetup();wiredSetup();document.getElementById('load').remove();"),
 ("  for(const k of HELD_SET)if(HELD[k])HELD[k].visible=!!vis[k];",
  "  for(const k of HELD_SET)if(HELD[k])HELD[k].visible=!!vis[k];\n"
  "  for(const k in WIRED_ADD)WIRED_ADD[k].visible=EQ.wired===k;   /* p72 */"),
 ("function heldSetup(){",
  "/* p72: the chip and its wire bands ride on the plain weapon's node (same frame as its mesh) */\n"
  "const WIRED_ADD={};window.__k3dwired=WIRED_ADD;\n"
  "function wiredSetup(){new GLTFLoader().parse(b64buf(WIRED_GLB),'',g=>{for(const [k,n] of [['wmachete','Wired_machete_add'],['wcbow','Wired_cbow_add']]){\n"
  "    const o=g.scene.getObjectByName(n),h=HELD[WIRED[k]];if(!o||!h)continue;o.position.set(0,0,0);o.quaternion.identity();o.scale.set(1,1,1);\n"
  "    o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.frustumCulled=false;}});h.add(o);o.visible=false;WIRED_ADD[k]=o;}},e=>console.warn('wired',e));}\n"
  "function heldSetup(){"),
])
patch(B, [
 (".replace('__TIWRECK_GLBS__',",
  ".replace('__WIRED_GLB__', base64.b64encode(open(os.path.join(here, 'innolugu', 'wired.glb'), 'rb').read()).decode()).replace('__TIWRECK_GLBS__',"),
])
print('p72 ok')
