"""p59b (17 Dec 2026): titanium in 3D (Cam's picks). The page shows the titanium armor (heat-tinted, lighter blue; helmet with
the tinted visor and cage, which hides hair and beard like the other plated helmets), the cordless angle grinder in the right
hand while salvaging with it, and the two wrecked pickups by the scrappers' camp (3d-test/tiwreck/pickup_a.glb upright,
pickup_b.glb on its side, both "more detail"; embedded by build.py as __TIWRECK_GLBS__). export3d.py takes the armor from
"Marlowe player titanium set.blend" (blender/titanium/ti_game.py, which also adds Held_grinder to the held items)."""
T = '3d-test/template.html'; B = '3d-test/build.py'; E = 'blender/export3d.py'
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
h = open(T, encoding='utf-8').read()
h = rep(h, 'const CRAG_GLB = "__CRAG_GLB__";', 'const CRAG_GLB = "__CRAG_GLB__";\nconst TIWRECK_GLBS = __TIWRECK_GLBS__;   /* p59: the two wrecked pickups hauling titanium (upright, on its side) */')
h = rep(h, "mh_brass:['Brass_plated_helmet'],gaiter:", "mh_brass:['Brass_plated_helmet'],mh_ti:['Titanium_plated_helmet'],gaiter:")
h = rep(h, "pc_brass:['Brass_plate_carrier'],cjacket:", "pc_brass:['Brass_plate_carrier'],pc_ti:['Titanium_plate_carrier'],cjacket:")
h = rep(h, "lg_brass:['Brass_leg_guards'],\n", "lg_brass:['Brass_leg_guards'],lg_ti:['Titanium_leg_guards'],\n")
h = rep(h, "const HIDE_HAIR=new Set(['moto','mh_tin','mh_alu','mh_steel','mh_brass','mask'])", "const HIDE_HAIR=new Set(['moto','mh_tin','mh_alu','mh_steel','mh_brass','mh_ti','mask'])")
h = rep(h, "'crowbar','hacksaw','knife','pan'];", "'crowbar','hacksaw','grinder','knife','pan'];")
a = "  crag:p=>{"
h = rep(h, a, "  /* p59: wrecked pickups hauling titanium (blender/grinder/build_ti_wrecks.py, Cam: \"use both pickups, more detail\"); length along x */\n"
        "  tiwreck:p=>{const G=TIWRECK_GLBS[p.v||0];if(!G)return;new GLTFLoader().parse(b64buf(G),'',g=>{const o=g.scene;o.position.set(cx_(p),base(p),cz_(p));o.scale.setScalar(S/1.15);\n"
        "    o.traverse(m=>{if(m.isMesh){m.material.metalness=0;m.castShadow=true;m.receiveShadow=true;}});scene.add(o);},e=>console.warn('tiwreck',e));},\n" + a)
open(T, 'w', encoding='utf-8').write(h)
b = open(B, encoding='utf-8').read()
a = ".replace('__CRAG_GLB__', base64.b64encode(open(os.path.join(here, 'park', 'crag.glb'), 'rb').read()).decode())"
b = rep(b, a, a + ".replace('__TIWRECK_GLBS__', json.dumps([base64.b64encode(open(os.path.join(here, 'tiwreck', k + '.glb'), 'rb').read()).decode() for k in ('pickup_a', 'pickup_b')]))")
open(B, 'w', encoding='utf-8').write(b)
e = open(E, encoding='utf-8').read()
a = '    "Marlowe player moto helmet.blend": ["Motorcycle_helmet"],\n'
e = rep(e, a, a + '    # 17 Dec 2026, Cam picked titanium B (heat-tinted, lighter blue) and the visor + cage helmet (blender/titanium/ti_game.py)\n'
        '    "Marlowe player titanium set.blend": ["Titanium_plated_helmet", "Titanium_plate_carrier", "Titanium_leg_guards"],\n')
open(E, 'w', encoding='utf-8').write(e)
print('p59b ok')
