"""p68 (18 Dec 2026, Cam: "Did the players eyes dissapear after we fixed the twisting talking heads?", then "Yes do both fixes").
Since p52 the face's Blink shape key (blender/story/talk_keys.py) came out of the export at full strength (glTF weight 1), so in the
3D world the player's and every NPC's black eyes were squashed to a thin line. Only the dialogue portrait set Blink itself each frame.
The page now turns Blink off on the loaded model, before the NPCs are cloned from it; the portrait keeps driving it as before.
talk_keys.py also leaves Talk and Blink at 0 from the next export."""
P = '3d-test/template.html'; h = open(P, encoding='utf-8').read()
a = "  model=gltf.scene;model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});\n"
assert h.count(a) == 1
h = h.replace(a, a + "  model.traverse(o=>{const d=o.isMesh&&o.morphTargetDictionary;if(d&&d.Blink!==undefined)o.morphTargetInfluences[d.Blink]=0;});   /* p68: eyes open (Blink was exported at 1; the portrait sets its own) */\n")
open(P, 'w', encoding='utf-8').write(h); print('p68 page ok')
P = 'blender/story/talk_keys.py'; h = open(P, encoding='utf-8').read()
a = '    return o.data.shape_keys.key_blocks[0], o.shape_key_add(name=name, from_mix=False)\n'
assert h.count(a) == 1
h = h.replace(a, '    kb = o.shape_key_add(name=name, from_mix=False); kb.value = 0.0   # p68: exported at 0 (it came out at 1: eyes shut in the world)\n    return o.data.shape_keys.key_blocks[0], kb\n')
open(P, 'w', encoding='utf-8').write(h); print('p68 talk_keys ok')
