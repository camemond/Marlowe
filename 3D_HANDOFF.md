# Marlowe: 2D to 3D handoff

Written 11 Dec 2026 for the next Claude working on Marlowe. This file has three jobs:

1. Set the goal: turn the whole 2D game into a real 3D game that runs in the browser.
2. Record everything already built for 3D, in both chats, and where each file lives.
3. Carry every piece of planning and information about the 2D game. Parts 7 to 9 hold the game's full handoff notes (CLAUDE.md) and the full text of every design doc, so nothing has to be looked up elsewhere.

Read Part 1 and Part 2 before doing anything.

---

## Part 1. Cam's standing rules (apply to every reply)

- **Start every reply with "Cam".**
- **Do not push to GitHub, publish the artifact or send release files until Cam says so.** Build and test locally, commit locally, and say when something is ready to go out. Several changes can go into one patch.
- **Release files are named `Marlowe 0.X.html`.** The number goes up by one per patch (0.132 is the latest release; the next is 0.133). It never becomes 1.0.
- **Never reset Cam's character or save** unless he asks. The save key stays `marlowe-save-0.22`. Every 3D version must load the existing 2D save: skills, XP, inventory, bank, equipment, story stages, position.
- **Show previews before adding any new visual** (items, models, animations, layouts) and let Cam pick. In 3D that means renders of the model, or a test page, sent as files he can open.
- **New starting-area skills and activities also go into Ray's tour** (the tutorial), with matching instructions and cutscenes.
- **Tone is serious, not jokey.** There is no crime in Marlowe itself. All crime skills happen past the fence (Old Sable Road, Sable City).
- **Never use `ctx.filter`** (or any feature Safari ignores) for anything Cam must see. He plays on an iPhone a lot, so test phone-sized screens and touch.
- **3D art rules from Cam:**
  - About 1,500 triangles for the whole player with default clothes.
  - Smooth, not blocky; no "Lego" look. Organic shapes, soft joints.
  - Natural proportions.
  - Flat matte colours: no shine on hair, roughness 1, no specular.
  - Realistic, not cartoony. The 2D haircuts were rejected as too cartoony for 3D, and the same applies to everything carried over from 2D.
  - Show one model at a time. No variety sheets unless he asks.
  - When he picks something, lock it in and don't change it unless he asks.
- He likes to work in small steps, with a preview and a short question at each step. Present options as a few clear choices.

## Part 2. Where everything is (read carefully: there are two copies of the repo)

**GitHub `camemond/Marlowe`, branch `main`** is the live game.

- `index.html`, BUILD 0.132.
- The **3D test** built by the other chat (`3d-test/`). Settings has a "3D test: Marlowe" button that opens the three.js town and Old Sable Road with the player in brass.
- It does **not** contain the Sable City look test (`sable/`), the Blender character scripts (`blender/`), or the CLAUDE.md notes about them.

**This chat's local clone** (`/home/claude/marlowe` in that session) has about 87 commits that were never pushed: the Sable City look test, the Blender player model, hair, facial hair, colours and the 3D test page. These scripts are in the companion zip **"Marlowe 3D handoff kit.zip"**, which is sent with this file.

When work continues in a fresh session:

1. Clone `camemond/Marlowe` (main).
2. Unzip the kit into the repo: `blender/`, `sable/` and `models/`.
3. Commit the kit before changing anything else.
4. Use this file's Part 7 as the new CLAUDE.md. It is the local CLAUDE.md plus the other chat's 3D test note, which is in Part 7B.

**Files Cam has (from the other chat, "Marlowe 3D models" zip, 11 Dec):**
- `Brass set/`
  - `Marlowe_player_brass_set.blend/.glb`: player plus the whole brass set, the 23-bone rig, and the Relaxed, Walk and Jog animations.
  - One glb per piece, each with the rig: `Brass_plated_helmet`, `Brass_plate_carrier`, `Brass_leg_guards`, `Brass_knuckles`.
  - Built by `brass_set.py`. Shapes are fitted to the clothes by ray casting. Weights are copied from the garment underneath by barycentric interpolation, so each piece bends exactly like the cloth. The helmet is 100% head; the knuckles are 100% hand.R.
  - Materials: brass #c9a23a, brass_shadow #9a7a26, brass_hi #efd27a, strap #2e3229, carrier #343b2d, pouch #2b3125, helmet_shell #1a1b1d. All double-sided.
- `Motorcycle helmet/`: the plain black motorcycle helmet with the visor down (`moto_helmet.py`), on its own and on the player.
- `Map/Marlowe_3D_map.glb`: static meshes of the town (without the park) and Old Sable Road, exported from the 3D page. About 392,000 triangles in 285 meshes with 142 materials. 1 tile = 1.15 m.
- The other chat's `player.glb` in `3d-test/` dates from 10 Dec 23:54. It is **older than the final player**: it predates the straight hem and cuff fixes, the 9 haircuts, the facial hair and the sweatshirt colour slots. Swap in the final glb from the kit (see Part 3) and re-run `brass_set.py` against it.

## Part 3. The 3D player (final, built in this chat)

Blender runs headless as the `bpy` pip package (`pip install bpy`), driven by scripts only. Work copies are in `blender/`.

- `kit.py`: builds the sweatshirt and jeans in T-pose.
  - Method: metaball shapes, voxel remesh, smooth, then decimate.
  - The pocket is cast onto the shirt surface.
  - The hem is cut at z .965. The rounded bottom is deleted and the loop is extruded straight down to .915 as a darker band.
  - Each cuff is cut 7.5 cm from the wrist. The rounded end is deleted, and the sorted cut loop is bridged to a 93% ring plus an end cap.
  - The collar band is coloured above a level cut at the neckline.
  - The jeans are pulled inside the shirt wherever they would poke out.
- `human.py`: the hands. A mitten shape with a thumb on the front of the hand, 96 triangles each.
- `heads.py`: the head builder (`make_head`, `HEADS`). The chosen head is **B "Long and lean"**:
  - Settings: k 1.2, s (.085,.1,.121), round .07, nose projection .015 with the tip lowered.
  - Eyes: 8-sided ovals 1.35× taller than wide. Brows #5e4530. Flat-line mouth. Bald.
  - Sized for the clothes, with a short neck (the head sits 5.5 cm lower).
- `hair.py`: 9 haircuts, `facial.py`: 3 facial hair styles (details below).
- `rig.py`: the master build. Run `python3 -I rig.py`; it takes about 10 minutes on 2 CPUs.
  - Builds everything in T-pose (`POSE=T`).
  - Adds a 23-bone skeleton: hips, spine, chest, neck, head, plus shoulder, upper_arm, forearm, hand, thigh, shin and foot on each side (.L and .R).
  - Paints weights by distance, limited per piece: head, hair and beard → neck/head; hands → forearm/hand; jeans → hips/legs; shirt → spine/arms; shoes → foot.
  - Keys the animations and exports `Marlowe player relaxed.glb` (with the Relaxed, Walk and Jog actions as NLA tracks) and `Marlowe player rigged.blend`.
- `web/mk_test.py`: builds `Marlowe 3D test.html`, a standalone page.
  - The page has three.js 0.160 bundled in with esbuild, plus the glb as base64.
  - Buttons: Day/Night (opens in Day), Stand/Walk/Jog with crossfade, T-pose, Turn, Hair, Face and Colours.
  - The ground scrolls under him at 1.45 m/s for the walk and 2.6 m/s for the jog.

**Triangle budget (final):** head 360, hands 192, sweatshirt 570, jeans 332, sneakers 112. Total **1,566** before hair. Hair adds 170–285 and facial hair 120–190.

**Animations (Cam: FINAL, don't change them unless he asks).** Both cycles stay in place; the game moves the character.
- **Walk:** 26 frames at 24 fps.
  - No side-to-side sway or twist at all.
  - Chest and head lean forward, chin slightly up.
  - Arms and legs swing straight, parallel to the body.
  - Light up-and-down bounce.
- **Jog:** 18 frames.
  - Casual and athletic, with a slight forward lean.
  - Elbows about 75°. The forward arm swing is bigger than the back swing, and the forearm lags behind the upper arm, so the arms look loose.
  - On the forward swing the hand comes up to chest height and in toward the middle of the body.
  - High back kick, bigger bounce, hips and chest twist 3°.
- **Relaxed:** one frame. Arms down with soft elbows, left knee slightly bent.

**Hair (all light brown #8a6a4a, flat).** Each cut is a shell cast onto the head along rows that follow a `hairline()`: forehead, temples, low over the ears, sideburns in front of the ears, and a level nape. The ears are ignored. Weighted to the head bone. The cuts:
1. Buzz cut
2. Crew cut (a buzz shell plus a separate top layer)
3. Side part (parted on his left)
4. Textured crop
5. Swept back
6. Messy medium
7. Shoulder length (one surface from crown to ends, double-sided; Cam rejected a two-layer version with a cut halfway down)
8. Tied back (low ponytail with a dark tie)
9. Receding hairline (deep temples, widow's peak, thin crown)

**Facial hair.** Built on grids whose rows run from the cheek line down to the jaw line, so every edge is clean. They come up in front of the ear to meet the sideburns, and the mouth is covered (Cam's call).
- Built: Stubble, Moustache and stubble, Short beard.
- **Still to do: Full beard, Moustache only, Goatee.**

**Colours.** Each material is recoloured by its Blender name: `hair`, `hair_2side`, `beard`, `brow`, `stubble`, `buzz`, `beard_stubble`, `skin`, `lip`, `hoodie`, `hoodie_rib`, `jeans`, `jeans_seam`, `shoe`, `laces`, `sole`. The test page's palettes (`PAL`, saved in localStorage `marlowe3d-look`):
- **Hair (9):** black #1e1a17, dark brown #3e2a1e, brown #5e4330, light brown #8a6a4a, dark blond #a8875a, blond #c8aa72, auburn #7a3a22, grey #8e8a86, white #d4d0ca.
- **Skin (6):** #f1d3bd, #e0b896, #c99a76 (default), #a8714f, #7d4f35, #523224.
- **Top (8):** olive #556040 (default), charcoal #34363a, navy #2c3a58, burgundy #5e2830, grey #7a7c80, tan #9a8462, black #1e1e22, forest #2e4a36.
- **Pants (6):** denim #34425e (default), dark denim #252e44, black, khaki #8a7a5a, olive #4e5238, grey #5a5c62.
- **Shoes (5):** white #e8e4dc (default), black #222224, grey #8a8c90, tan #9a7a52, red #8e2a2a.
- **Derived shades:** brows are hair ×.68. Beard is hair mixed 35% toward a darker hair shade. Stubble is skin mixed 45% toward hair. Lips are skin mixed 30% toward #7a3a30. Rib, seam and laces are about 0.84× their base colour. The sole is #8e8a84 on white shoes and shoe ×0.6 on the rest.

**Known rough spots** (only fix them if Cam asks):
- The short beard reads slightly like a smooth mask up close.
- Long hair doesn't swing; it would need extra bones.
- The sole band on the sneakers is faint at 56 triangles per shoe.

## Part 4. The 3D world (built by the other chat; its full note is in Part 7B)

How it's built:
- **Data pipeline:** everything is generated from live game data.
  - `3d-test/dump.js X0 Y0 X1 Y1` runs against a `__qa` copy of index.html and writes `region.json`.
  - `extract.py` turns that into `map.json`: tiles, blocking, buildings, walk-in wall segments and doors, props and rails.
  - `build.py` fills `template.html` and embeds the page in index.html as `K3D_B64`. Settings → "3D test: Marlowe" (`open3d()`) opens it in a full-screen iframe.
- **The page (`template.html`, three.js 0.170):**
  - Click or tap to walk, with A* (`findPath`) on the game's blocking. Drag, the ◀ ▶ buttons or the arrow keys turn the camera.
  - Run toggle.
  - Static meshes are merged per 20×20-tile chunk, with camera far 110.
  - Solid buildings come from `solidBuilding` (windows, storefronts, awnings, chapel, signs). Walk-ins come from `walkinBuilding`: walls fade and the roof hides when you're inside.
  - Props are drawn by type from `PROPS`. Unknown types get a grey placeholder box.
  - NPCs are the player model recoloured from the game's `*_LOOK` colours, with one talk line each.
  - Trees use a `leaf` material that cuts away between the camera and the player.
  - The Lights button saves to `marlowe3d-lights`.
- **What the game passes in:** `MARLOWE_INIT` = player tile, worn brass pieces, `story.fence.st`, and whether the page is embedded. The fence hole opens from st 11, and the camp barrels are cold from st 14. Leave / Esc posts `{marlowe3d:'leave'}` back to the game.
- **Scale:** 1 tile = 1.15 m, height unit `U=.043` m.
- **Coverage:** the town (x -40..129, y 0..90) without Marlowe Park, plus all of Old Sable Road. Deep woods become a wall of tall trees.

## Part 5. Goal and plan: the whole of Marlowe in 3D

**Goal:** one game, index.html (or a small set of files), where the world, characters and items are real 3D in three.js. All game logic stays exactly as it is in the 2D game: 0.6 s ticks, skills and XP, combat rolls, shops, jobs, storylines, Ray's tour, and saves. **Only the renderer and input change.** The 2D game stays playable until the 3D version reaches parity.

**Architecture (recommended):**
1. **Split logic from drawing in index.html.**
   - Pure logic: ticks (`gameTick`), pathfinding (`edgeBlk`, `block`), NPCs (`npcTick`), combat, skills, inventory, bank, shops, storylines, save/load.
   - Drawing: `prep`, `order`, `cmpW`, `drawAvatar`, building and prop drawers, minimap.
   - The 3D renderer reads the same state each frame.
   - Keep `__qa` testing working throughout.
2. **World data:** keep generating the 3D world from the game's own tile, prop and building data (the `dump.js` → `extract.py` approach), so map edits in game data show up in 3D automatically. Eventually generate it at runtime in the browser instead of via the Python step.
3. **Character system:** one skinned body with swappable meshes per equip slot (head, body, legs, hands, feet, weapon), plus hair and facial hair, all bound to the same 23-bone skeleton and recoloured by material name. Each equipable item in `ITEMS` (164 items) needs a 3D mesh, or a fallback, plus an icon. Icons can be rendered from the 3D models.
4. **Camera and input:** an OSRS-style orbit camera (rotate, zoom, limited pitch). Click or tap to walk. Right-click or long-press opens the same option menus as the 2D game (`invMenu`, object option lists). Picking uses raycasts mapped back to the same object records.
5. **UI:** keep the existing HTML UI (tabs, chat, bars, dialogs, minimap, world map, patch notes, settings) over the 3D canvas. Most of it is already DOM.

**Suggested phases** (each one a preview for Cam, then a test-button build, then a patch when he says so):
1. **Character complete:** finish facial hair (full beard, moustache only, goatee). Rebuild the brass set and motorcycle helmet on the final body. Then the remaining wardrobe as realistic 3D pieces: Ida's thrift clothes, the Marksmanship armor line, and the tin/aluminium/steel/cardboard armor tiers. Propose realistic designs; don't copy the 2D look.
2. **Animations needed by skills and jobs:**
   - Skills: fishing cast/wait, salvage/scavenge, cooking, fabrication welding (the hood and torch from `weldFx`), crafting, Larceny picking (kneel), searching.
   - Jobs: grave digging, carrying (body, boxes, urns, shelving).
   - Combat: punch, kick, block, armed swings, throwing, slingshot/wrist-rocket.
   - Death fall: down to the knees, kneel, then collapse forward.
   - Sitting: the chapel visit, Lenny.
3. **NPCs:** every named NPC as a 3D look from their `*_LOOK`. Also Ray following you (`RAYF`), the camp scrappers and the brute (gas mask, red coveralls, crowbar).
4. **World parity:**
   - Marlowe Park, and every walk-in interior including the Calloway second floor.
   - The canal and bridges, the hill test if Cam keeps it, St Agnes and the cemetery, the morgue, and the row houses.
   - Night lighting, fireflies, deep woods and render distance.
5. **Systems in 3D:** shops, banking, jobs, Ray's tour cutscenes, and story cutscenes:
   - the chapel visit
   - the yard boss whistle
   - Ray's knees
   - the camp waves and the brute
   - the blackout and the POV wake-up with Augie/Gus's shadow on the ceiling
   - the lock screen, which can stay 2D UI
6. **Swap the default renderer** to 3D once Cam is happy. Keep the 2D renderer behind a setting until he says it can go.
7. **Sable City in 3D:** use the approved Sable City designs in Part 7 (layout A, look A, towers, middle ring, suburbs, alleys, docks, waterfront, cathedral, plaza, people) as the brief.

**Open questions for Cam** (ask, don't assume):
- Does the hill test become part of the map?
- What is the Sable City portal?
- Does Marlowe get a shield slot or melee gloves?
- Rune (40) and dragon (60) tier gear.
- Pickpocketing or stealing cars in Sable City.
- Long-hair physics.
- Should the 2D renderer be kept permanently as a low-spec option?

## Part 6. Quick reference: the 2D game

- **Skills (13):** Attack, Strength, Defence, Health, Marksmanship, Nerve, Fishing, Rummaging (`scav`), Salvage, Cooking, Fabrication (`fab`), Crafting, Larceny (`larc`). They use the OSRS XP curve (`XPT`).
- 164 items in `ITEMS`, with icons in `ICS`.
- Storylines: Sanctuary, Crook's Assistant, Ray's Last Route (`rts`), Behind the Counter (`brass`), Hand-Stitched (`thread`), Six Feet (`unm`), Square Corners, and The Hole in the Fence (`fence`, finished, st 16).
- Everything else, including the code map, every system and every patch's details, is in Part 7.

---

## Part 7. Game handoff notes (CLAUDE.md, full text)

### 7A. Local CLAUDE.md (this chat, includes everything not on GitHub)

### Marlowe: handoff notes for Claude

Marlowe is Cam's isometric crime-sim game inspired by Old School RuneScape. The whole game is one file: `index.html` (canvas, no build step).

#### Cam's standing rules
- Start every reply with "Cam".
- Each release is sent as a file named `Marlowe 0.X.html`. The number goes up by one each patch: 0.96, then 0.97, and so on (never 1.0). The latest released build is in `BUILD='0.X'` in index.html.
- Never reset Cam's character or save unless asked. The save key stays `marlowe-save-0.22`.
- When a new starting-area skill or activity is added, also add it to Ray's tour (the tutorial).
- Before adding new visuals (items, animations, layouts), show previews rendered in the game engine and let Cam pick.
- The tone is serious, not jokey. There is no crime in Marlowe itself; all crime skills happen past the fence (Old Sable Road, Sable City).

#### Release workflow
**Cam's rule (from 0.131): do NOT push to GitHub, publish the artifact or send release files until Cam says so.** Build and test locally, commit locally, and suggest when a patch is ready to go out. Several changes can be batched into one patch.
Every patch that goes out gets an entry at the top of `PATCHES` (search `0.131: patch notes`): version, date, a title and player-facing notes in plain words. Players who haven't opened the newest notes get a chat line pointing them to Settings → Patch notes (`PNKEY` in localStorage).
1. Edit `index.html`. Small patches work best as Python string replacements with an assert that each target appears exactly once.
2. Syntax check: pull the largest `<script>` out of the file and run `node --check` on it.
3. Test with Playwright on a copy. Put `window.__qa=e=>eval(e);` just before the final `}\n</script>` (the whole game sits in one block, so it has to go inside it). Then call `__qa("...")` to set state and check results. Before testing, hide the tutorial: `tutActive=false; cine=null; dlgClose();`.
4. Bump `BUILD`, commit (end the message with the session's Co-Authored-By and Claude-Session lines) and push to `camemond/Marlowe`.
5. Publish the same file to Cam's artifact. The slug is `65127fbe-9f01-4527-b118-24c1e55a2ca3`; call get_artifact first to get the live `base_version`.
6. Send Cam `Marlowe 0.X.html` and write a short summary.

#### Code map (search for these names)
- **Map:** world tiles are indexed `y*N+XO+x`, with `XO=40`, `N=170`, `XL=-40` and `XR=130` (widened west in 0.117; nothing old moved). `MN=44` is the old south edge of the town; Marlowe Park lies south of it. Tile constants: `GRASS, SIDE, ROAD, LOT, WILD, OLDRD`...
- **Scenes:** `SC.world`, plus instances such as `SC.kwik` and `SC.lantern` that are now mostly used as prop sources. The live `block` and `tile` arrays are copies made by `setScene`. To change both, write to `SC.world.block` and also to `block` when `scene==='world'`.
- **Drawing:** `prop()`, `add()`, `iso`, `P3`, `drawBox`, `bld`, plus topological draw ordering (`order`, `cmpW`, `prep`).
- **Walk-in buildings:** `WI` (shack, lantern, pawn, kwik, thrift) and `buildWalkIns()`. `wiClone(src,type,x,y,opt)` copies an instance prop into the world. Walls are blocking edges in `WE` (`WE0` holds floor-0 partitions), and `edgeBlk` applies them in pathfinding. Doors use `wiDoor`/`wiDoorGo`. Room hooks are `WROOM[id].enter/leave`. `wiUpdate` hides the roof and fades the walls when the player is inside. The Calloway has a second floor (`player.fl`, `BL1`, stair tower). Sal's Chop Shop garage walls are hard-coded edges at the top of `wiEdges()`.
- **Shops:** `SHOPS`: pawn (Manny), kwik (Dale), bait (Gus), lenny, wen (buys only). An NPC with `vendor` trades on left-click unless it has `talkFirst`. NPCs no longer speak when you walk into a shop; only quest moments greet you (Ida's `deeGreet(entry)`).
- **Items:** `ITEMS` plus inventory icons in `ICS`.
- **Crafting:** `openMake`/`startMake`/`makeTick`. Fabrication is `sk==='fab'` with `benchObj`. `weldFx` and `welding()` draw the welding hood, torch and arc while you fabricate at a bench.
- **Old Sable Road:** `WDEP` marks deep woods; tiles with values over 10 are left dark and not drawn. `RDIST` is the render distance, saved in localStorage `marlowe-settings` (the window is `#setw`, default Far since 0.132). Fireflies (`drawNight`) are skipped on dark tiles and fade in only near the fence (player x of about 33 and up).
- **Story:** the `story` object (crook, brass, rts, thread, fence...). Ray's tour is `pt/marks/lines` steps built with `ray('...')`. `wenLocked()` means Crook's Assistant isn't finished.

#### Design docs (Claude Docs, readable with the docs tools)
- Larceny skill design: https://claude.ai/artifact/TV9FpEYyX25pPfn8HbJopK. This is the current plan; the older "Lockpicking" doc is marked Replaced.
- The Hole in the Fence walkthrough: project `6dd3ad87-4e95-4a9c-9657-d2df3e1e5418`.
- Road to Sable City design doc (fence storyline background).
- Marlowe gear vs OSRS tiers: https://claude.ai/artifact/JYji51M4ZXrhmAAtCNEzLQ. Every weapon/armor/ammo item is matched to the OSRS tier at its level (1 bronze/iron, 5 steel, 10 black, 20 mithril, 30 adamant, 40 rune, 60 dragon); new gear should follow it. Enemies now chase with OSRS-style diagonal steps (0.131, npcTick).

#### Where things stand (0.132 released 10 Dec 2026: pushed, artifact published)
- **3D player model (Blender, 10 Dec 2026):** Blender runs here as the `bpy` pip package (headless, scripts only). Scripts in `blender/` (work copies in /home/claude/work/blender): `kit.py` builds the hoodie and jeans (metaball, voxel remesh, decimate; pocket and drawstrings cast onto the hoodie surface; hem and cuffs are bisect cuts coloured darker; jeans pulled inside the hoodie), `human.py` hands, `heads.py` the head builder (`make_head`, `HEADS`), `rig.py` the final build: everything in T-pose (`POSE=T`), 23-bone skeleton, distance-painted weights per piece, relaxed pose made only by bone rotations, renders and exports `Marlowe player rigged.glb/.blend`. **Locked in by Cam as the base to work from:** natural proportions, head B 'Long and lean' (k 1.2, s .085/.1/.121, round .07, nose projection .015 with the tip lowered, head 4 cm lower for a short neck), flat-line mouth, bald, default colours (olive hoodie, jeans, white sneakers). About 1,505 tris: head 356, hands 192, hoodie 513, jeans 332, sneakers 112. **Cam's plan (10 Dec): Marlowe goes real 3D in the browser (three.js), not pre-rendered sprites**, so clothes/hair are separate swappable meshes on one skeleton. 3D test page (10 Dec): `blender/web/mk_test.py` bundles three.js 0.160 (npm + esbuild in /home/claude/work/blender/web/b; the CDN is blocked here, so everything is inlined) with the relaxed glb (`rig.py` exports `Marlowe player relaxed.glb` with a one-frame 'Relaxed' action) as base64 into `Marlowe 3D test.html`: small sidewalk/road/grass patch, streetlamp spot light, Day/Night, T-pose and Turn buttons, OrbitControls (no pan, limited pitch). Animations (10 Dec, Cam): `rig.py` `cycle(p,kind)` + `make_action` key Walk (26 frames at 24 fps, confident with swagger: hip sway and twist, chest counter-twist, chin up, arms swinging slightly across) and Jog (18 frames, casual athletic: forward lean, elbows ~75 deg, high back kick, bigger bounce), both in place; exported with Relaxed as NLA tracks into `Marlowe player relaxed.glb`; the test page has Stand/Walk/Jog buttons with crossfade and scrolls the ground at 1.45 / 2.6 m/s. Eyes are 8-sided ovals 1.35x taller than wide; sweatshirt hips narrowed. Round 2 (Cam): too much side-to-side sway, so hip sway/roll, twists and arm cross-swing were cut way down; legs and arms now swing parallel to the body in straight lines (hips twist 3 deg, chest 3, no lateral shift in the jog). The model is a crew neck now (hood and drawstrings removed, rounded neckline kept, head 5.5 cm lower). Round 3 (Cam): walk chest/head lean 7 deg further forward (spine +2, chest 0 instead of -2/-3); jog arms looser: forward swing 34 vs back 22, forearm lags the upper arm and bends to ~100 deg on the forward swing so the hand comes up to chest height, and the upper arm turns in (RZ 24 deg) so the hand crosses toward the middle. Round 4: the walk has no side-to-side sway or twist at all (hips, spine, chest, neck, head only lean forward; up-down bounce kept). **Cam, 10 Dec: Walk and Jog are FINAL; don't change them unless he asks.** Hair (10-11 Dec): Cam found the 2D game's haircuts too cartoony for 3D; new realistic men's cuts are built 3 at a time in `blender/hair.py` (exec'd by rig.py): a shell cast onto the head along rows that follow a `hairline()` (forehead, temples, low at the ears, sideburns in front of the ears, level nape; ears ignored by clamping to the skull ellipsoid), thickness per style, decimated to ~170-200 tris, weighted to the head bone; all hair is light brown #8a6a4a, flat (roughness 1, no specular, Cam: no shine). Round 1: Buzz cut, Crew cut (buzz shell + separate top layer), Side part (part on his left). Round 2: Textured crop (choppy noise top, fringe), Swept back (high forehead line, lift, longer nape), Messy medium (tousled, over the ear tops). Round 3: Shoulder length (middle part; now ONE surface built by `build_long`: each column runs from the crown over the head and straight on down past the jaw, front columns stop at the hairline; double-sided `hair_2side`, 259 tris; Cam rejected the earlier two-layer version with a cut halfway down), Tied back (close shell + 5-ring ponytail `tail_extra` with a dark tie at the nape, 285 tris), Receding hairline (`rec_line` deep temples with a widow's peak, thin crown in stubble colour, 180 tris). All 9 proposed cuts are built. Facial hair (11 Dec, `blender/facial.py`, exec'd after hair.py): rebuilt after Cam said the first try looked really bad. Each piece is a grid whose columns run across the face (angle f up to .44) and whose rows run from the cheek line `cheek_top(f)` (mouth corner up to the sideburn) down to the jaw line `jaw_bot(f)` (under the chin, rising to the ear), points found by horizontal rays from inside the head (`surf`), so every edge is clean. The mouth is covered (no gap; Cam: remove the mouth for facial hair). Stubble colour = skin/hair mix, beard a shade darker than the hair. Round 1: Stubble (120), Moustache and stubble (189, Cam's request; `stache` patch over the lip), Short beard (159). Cam: beards must come up to meet the sideburns, so `cheek_top` rises straight up in front of the ear to the temple hairline height (fmax .45). Next: full beard, moustache alone, goatee. Test page has a Face button. Colours (11 Dec, Cam): the test page has a Colours panel (`PAL`, `LK`, `applyLook`, saved in localStorage `marlowe3d-look`) that recolours materials by their Blender names: hair 9 (black to white, light brown default), skin 6, top 8, pants 6, shoes 5; brows, beard, stubble/buzz mixes, lips, rib/seam/laces/sole shades are derived from those. Test page: ground scroll fixed (it flipped between two offsets every frame when standing: now `GOFF` accumulates), opens in Day. Brows are #5e4530. Test page Hair button cycles them. Hem (11 Dec, Cam: back of the shirt had cropping issues): kit.py now deletes the whole rounded bottom below the .965 cut and extrudes the cut loop straight down to .915 (1.5% wider) as the darker hem band, so the bottom edge is a clean straight line all round (no ragged decimated underside showing the jeans through). Cuffs the same way (Cam): every face near the wrist is bisected at 7.5 cm from the wrist (works because the kit is built in T-pose, so the plane misses the torso), the sleeve end past it is deleted, and the cut loop's boundary verts are sorted by angle round the forearm and bridged to a 93% ring 6.8 cm further out plus an end cap (no `extrude_edge_only`, which left spikes). Sweatshirt 570 tris, whole body 1,566. Cam's rules: one model around 1,500 tris total (no variety sheets unless asked), smooth not blocky, no Lego look.
- **Sable City (design in progress, Cam, 10 Dec 2026):** bigger than Marlowe (1.5-2x), always night, run-down cyberpunk. Skyscraper core, apartments/big businesses ring, urban-suburb outer ring, not a perfect grid, filler buildings between every enterable building/shop. Has a harbour. Entered like Prifddinas: shown on the world map, reached through a "portal" (Cam hasn't decided what it is), a shared area (not a solo instance) so other players would be there if the game went multiplayer. Church with pixel-screen windows in place of stained glass. **Look picked: look A** (blue moonlight wash, overlay .4, lots of lit windows, dead/flickering signs, boarded/shattered windows, scorch, cracks, gutted top floors, roof holes, rubble, half the puddles) and **fade** for tall buildings (not cut). Look test code: `sable/look.js` + `sable/mk_look.py` (builds `Sable City look test.html` as scene `sablelook`; `neonFace` hooks faceDecor via `b.neon`, `sbProp` for holo/svent/sbcar/sblamp/sbrub, `drawSableNight`, `sableGround` wet reflections, `sbRoofDmg`). Cam wants one step at a time with previews and questions. **Layout picked: A (spokes from the towers)**, 112x80 tiles, harbour east (working docks north, run-down waterfront south), towers by the water, plaza on the west avenue, industrial along the north with a rail line, back alleys south-west of the towers; suburb roads must be smooth curves (like Marlowe's curved street, `drawCurve`) and the harbour road a gentle, smooth line. Plan drawn by `sable/layout.py` (v8 approved as good enough, 10 Dec). **Scale rule (Cam):** one floor is `SB_FH=56` (a little taller than the player) and windows are person-sized (standard 15 wide on a 26+ grid, stacked 13-23, crown 13, capsule pods 27, favela 14); `sbB` sets h = floors*56+6 for every building with 2+ floors (towers 18-36 floors, landmarks NOVA 46 and a glass tower 40). **Towers picked (option 2, mix):** glass (`style:'glass'`) and crown (`style:'crown'`, logo on the crown) towers on the rich water side, stacked concrete towers (`style:'stack'`) on the poorer side; heights varied (about 240-640) plus two much taller landmarks (NOVA crown ~1040, a glass tower ~860). Code: `sbTowerFace`, `sbRoofTop` in `sable/look.js`, scene `sabletowers`. Towers approved. Middle-ring options shown (scene `sablemid`, `sbMidFace`/`sbExtras`/`sbMidRoof`): A brick tenements (fire escapes, water tanks) + MEGAMART big-box, B concrete panel slabs (balconies) + HALVERSEN office block, C capsule stacks + data centre. **Picked:** brick tenements on the poorer side, slabs or capsules nearer the towers; businesses (big-box, office, data centre) mixed and matched. Outer-suburb options shown (scene `sablesub`, `sbHouseBits`, `sbSubProp`: sbfence chain-link, sbstoop, sbdish): A brownstone rows + bodega, B small detached houses with chain-link and junk yards, C triple-deckers with stacked porches + liquor store. **Picked: B + C mixed with favela-style stacked filler (`style:'favela'`, `sbFavCluster`); suburbs almost entirely dead and burnt out (`ruin`, `warm` windows only, lit ~.12), no neon, sparse warm streetlights mostly broken (`sbAddLamp2`); the only cyberpunk is 2-3 data centres and 3-4 capsule stacks.** Preview scene `sablesub2`. Test file has place buttons only (Street, Towers, Middle ring, Suburbs, Docks); Look/Fade/Cut buttons removed. Industrial/docks/waterfront preview shown (scene `sabledock`: `style:'ware'` warehouses, `sbcont2` 40-foot containers (`sbContainer`: 2x7 tiles, 48 high, ribs, door ends, corner castings, faded line names, rust) and `sbcrane2` ship-to-shore crane (`sbSTS`: red portal legs, white boom with backreach and outreach, machinery house, A-frame apex with stays, trolley and spreader carrying a box); old `sbcont`/`sbcrane`, `sbchim`, `sbboat`, `sbboll`, `sbWater` dark water + rails). Docks approved ("looks good"). Cathedral (Cam): in the suburbs, big, abandoned, screens never switched off; scene `sablechurch` (`style:'cath'` `sbCathFace`, lancet screen windows `sbLancet`/`sbScreenFill`, pixel content `sbPix(mode)` saints/glitch/ads/abstract via `SBL.cm`, coloured light spill on the ground `sbCathGround`, bell tower with spire, 'NO GOD HERE' graffiti). **Picked: ads** (mostly saints, about 40% of windows glitched; every 30 s a glitched window scrolls an ad from the city for ~9 s in a 5x5 pixel font: `sbWinMode`, `sbAdPix`, `PF`, `CADS`). Cathedral made half size with no overlapping parts (nave 5x13 h210, transepts, separate bell tower with spire). Windows skip any stretch of wall where another part touches it (`sbCathBlock` → `neon.blk`) and the tower's door side; no rose window (Cam removed it), door on the tower (`neon.door`) with two glitching screen windows above it (tall + small, `sbFrontMode`: always glitched, they take turns scrolling an ad every 30 s), graffiti beside the door. Bell tower top is an open belfry (Cam, 10 Dec): `sbBelfry` (called from `sbRoofTop` for cath towers; the old `tower`/`spire` options are gone from the tower) draws 4 thin corner posts with arches on every side, a cornice, a pyramid spire with a cross, and a swinging cyan hologram bell inside (scanlines, flicker, pink clapper, a ring pulse every 4 s) plus a cyan light in `SBL.L` (z 440). Cathedral is named St Gall Cathedral. Interior (10 Dec, preview): clicking the tower → Enter runs the same visit as St Columba's (`chapelVisit` with `restSc:'sablenave'`, door tile 27,30): fade, walk up the aisle, sit at (18,15), camera drift, fade out, narration. Scene `sablenave` (`sableNave`, same footprint as St Columba's) has two tall cath walls with screen lancets, pews, altar, rubble; `drawNaveLight` throws each screen's live picture onto the floor as coloured squares with shafts and dust (`SBL.NW`, `sbWinPix`); while you sit, one screen always scrolls an ad (`sbNaveSit`, `SBL.naveAd`); sit lasts 9.5 s; `sbNaveOut` returns you outside. mk_look hooks chapIn/chapOut/chapUpdate for it. Sitting restores Nerve fully and gives daily Nerve XP like St Columba's (Cam, 10 Dec): lvl('nerve')*10, its own daily timer (`SBL.gallDay`, test file keeps it in localStorage `marlowe-sable-gall`; in the real game put it in the save like `churchDay`). Every screen window (inside and outside) throws feathered coloured shafts in its own live colours (`sbShafts`: 3 strips per window, saturation-weighted colour, 5 scaled layers for feathering, peak alpha ~.075, Cam asked for half as bright + more feathering) and coloured squares on the floor/ground (`sbFloorPix`). Outside windows are listed by `sbCathWins` → `SBL.CWW` (same spots as `sbCathFace`, incl. the two door-side windows); shafts are drawn after `drawSableNight`, ground squares in `sbCathGround`; high windows get a shorter throw (max ~2.6 tiles).
- **Sable plaza (10 Dec):** Cam: busiest spot in town, market stalls, scenery only for now. Scene `sableplaza` (`sablePlaza`): plaza x 7-36, y 8-32 on the west avenue (road x 1-4), tall shop fronts with signs/screens on the north and west, low 3-floor rows east and south. **Centrepiece picked: the giant screen** (NOVA ad on the Halversen Arcade tower) with 8 `sbbench` benches facing it in the middle (statue/fountain/metro options removed; `sbstatue`/`sbfount`/`sbmetro` drawing code still in `sbPlazaProp` if wanted later). Stalls (Cam round 2): 25 placed at random (hash, kept apart, middle left open) instead of a grid; about 22% dark and abandoned (`ss:1`: no lights, no goods, faded tarp, dead sign) and 20% wrecked (`ss:2`: fallen tarp, leaning pole, broken counter, junk); working ones keep tarp, neon strip, bulbs, sign, steam and a light (`sbStall`, `STALLS`). Test button 'Plaza'.
- **Sable back alleys (preview, 10 Dec):** Cam picked: a maze with little courtyards; back-door neon, trash and camps, overhead clutter; a bit darker than the streets. Scene `sablealley` (`sableAlley`, 40x34): 27 buildings from the ASCII plan `sable/alley_map.txt` (`ALLEY_R`), 2 floors (30% 3), brick or panel, some fire escapes and water tanks; lanes 1-2 tiles opening into courtyards (about x 11-16 y 4-9, x 27-30 y 17-26, x 12-18 y 25-27). Back doors with small vertical neon (`BD`: DOC, BAR, ROOMS, CASH, OPEN, NO NAME, TATTOO, CLINIC). Props: dumpsters, trash bags, `sbtent`, `sbmatt`, `sbburn` burn barrels (fire, sparks, orange light), `sbcrates`, steam vents, 3 dim lamps (`sbAlleyProp`). Overhead cables, laundry lines and string lights (`SBL.OH` → `SBL.AOH`, drawn by `sbOverhead` after the night pass). Overlay .52 here instead of .4. Test button 'Back alleys'. Cam tried a wider version (lanes spread 1.35x) and went **back to the original narrow alleys** (10 Dec). `sableAlley(K,nm)` still takes a spread factor if ever needed; the wide scene and its button were removed.
- **Sable waterfront (preview, 10 Dec):** Cam picked: a mix of boardwalk, piers and a market hall; houseboats, fishing spots, otherwise open dark water; a few bars still lit. Scene `sablewater` (`sableWater`, `sbWaterProp`): road x 1-4, a strip of 2-4 floor buildings x 7-13 facing the water (lit: The Anchor, Pier 9, Lucky's; dead: Bait & Ice, Funland Arcade, Clam Shack), boardwalk (BRIDGE) x 15-21 the whole length with posts, 4 piers east (y 6, 16, 26, 36; the y 26 one collapsed in places with `sbplank` broken planks), `sbpost` pier posts. Sable Fish Market hall at the south end (`sbhall` posts as a prop, its gable roof drawn semi-transparent in a late pass `sbHallRoof` before the night overlay) with 6 stalls (mostly dark or wrecked). 5 `sbhboat` houseboats (hull, cabin with a warm window, tarp roof, stovepipe smoke, laundry on some, bob on the water, warm lights), 4 `sbfish` fishing spots (rings, the odd fish jumping), `sbjunk` floating junk and `sboil` oil sheens, benches, trash, a few working warm lamps. Test button 'Waterfront'. Waiting on Cam.
- **Sable people (preview, 10 Dec):** Cam: all four groups (residents, corporate security, dealers/fixers, gangs); **no tech on people at all, the only thing is glowing eyes in the city light colours** (one or two colours per person); same body model as Marlowe, much darker clothes with variety, hoods up. Code: look fields `hood` (+`hoodC`) and `eyes:[c1,c2]` (names in `SB_EYE`: pink, cyan, purple, amber, red, green, white); `sbHood` draws the hood with a dark face opening, `sbEyes` the eye pixels and queues glows (`SBL.eyeQ`), `sbEyeGlow` draws them after the night overlay (mk_look patches drawAvatar's eye line and the night hook). Looks in `SB_PEOPLE` built with `DK()`: residents x4, corporate security x3 (navy, steel-blue trim, cyan eyes), dealers & fixers x3, gangs Ninth Street (maroon, red eyes) and Harbor Rats (dark teal, amber trim). `sbnpc` props (`sbPeopleProp`) placed in the plaza by `sbPeopleAdd`. Test button 'People sheet' toggles a full-screen front/back sheet (`sbPeopleSheet`). Cam round 2: don't darken faces or force hoods (some people stay unhooded with normal faces); eyes always glow but **sometimes flicker and glitch** (`sbEyes`: per-person seed `L._sd`, 12 slots/s, ~3.5% flicker to 15% and ~4% glitch: jump sideways, swap colours or flash white); eye glow halved (`sbEyeGlow` peak .42, core .4; sheet .4). Round 3 (Cam): gangs need to read as gangs, security gets military helmets whose whole visor is a pixel face in the city colours. Gangs now 3 each: `gang:{c,mark}` → `sbGang` (armband on the near arm, big mark on the back: Ninth Street a red '9', Harbor Rats an amber rat; text un-mirrored when facing left) and `sbBandana` (bandana over the lower face, knot at the back), some carry a weapon (`wpn`: bat/pipe/rebar, passed as eq.weapon). Security: `helm:{c,f:[c1,c2],face}` → `sbHelm` (dome, rim, ear guard; visor = 6x6 pixel face from `SB_FACES` calm/stern/grin, top half colour 1, mouth colour 2, blinks every ~4.3 s, glitches; small blinking light on the back) instead of hood/eyes. Round 4 (Cam: more detail, not just smileys): visors are now 12x14 pixel faces `SB_VIS` (human with brows, sockets, irises, nose and lip shading; skull with glowing pupils and teeth; oni mask with horns, slanted brows and fangs; company face with a logo on the forehead and a ticker row) drawn by `sbVisor` (dim/bright/accent/white/dark pixels, blinks, pupils look left and right, a scanline sweeps down, rows jump and pixels flip when it glitches; white eye pixels glow). Close-up sheet button 'Visor faces' (`sbVisorSheet`). **Cam picked: a mix of all four** — 4 guards: human (cyan/pink), company (cyan/pink), skull (white/red), oni (red/amber).
- **Sable City full build (started 10 Dec, Cam: 'let's start building it', piece by piece):** scene `sablecity` (`sableCity`) in the look test, test button 'CITY'. Step 1 done: ground and roads for the whole 112x80 map from layout A v8 (`SBMAP` rows exported from `sable/layout.py` build('A'): . land ~ water p pier b boardwalk A avenue r street a alley = rail P plaza; `SBZONE`: c core, m mid, o outer, i industrial, d docks, w waterfront). Sidewalks on land next to roads, suburb lots are dirt/grass, alleys dark, rail line from '=' tiles (`SBL.CTR`), water region x 90+, lamps every ~7 tiles along avenues (warm and mostly dead in the suburbs), faint zone names on the ground (`sbzone`). No buildings yet. Note: the layout's plaza is a small circle at (61,40) r6; the approved plaza preview is a much bigger square, so the plaza area will need reshaping when it is built. Step 2 done (towers, `sableCityTowers`): 11 towers placed only on buildable core tiles (land not touching a road): NOVA crown 46 floors (77-83,31-36), Halversen Glass 40 floors (77-83,43-48), stack towers on the west edges (75-76,33-36; 75-76,43-46; 81-83,49-51), glass/crown in the narrow strips by the harbour road (88-90 x 28-31 Kaizen, 33-36 Volt, 43-46 NOVA annex, 48-51 hotel), a small glass tower (81-83,28-30); the Harbour tower on the water was removed (Cam); 4 holo ads, steam vents, puddles. Step 3 done (plaza, `sableCityPlaza`; Cam: medium ~18x18, the avenue cuts through): plaza rect x 52-68, y 31-48 (`PZ`/`inPZ` in sableCity turn it to PLAZA tiles; rows 38-41 stay avenue, including where the layout's old circle had painted plaza over it). North half: Halversen Arcade tower (56-64,31-33, 22 floors) with the giant NOVA screen facing the square and 10 benches facing it; 16 stalls at random (some dark/wrecked), 3 holos, vents, ~14 `sbnpc` people, lamps at the corners. Step 4 done (middle ring, `sableCityMid`): greedy packing of every free middle-ring LOT tile (zone m, not the back-alley box x 53-75 y 48-62) into 3-6 tile footprints with random 1-tile gaps; ~8% empty lots (`sbrub`); poorer side (x centre < 68 or far from the core) = brick tenements 4-7 floors with fire escapes/tanks; nearer the towers = concrete slabs 6-11 floors (balconies) or capsule stacks; footprints of 16+ tiles have a ~26% chance to be a business (big-box MEGAMART/SAVE-U/KWIK MART, office HALVERSEN/KAIZEN/VOLT, or data centre); ground-floor shops on the south face (BAR, LAUNDRY, CHECKS CASHED, PHO, PAWN, LIQUOR, NAILS, DELI, REPAIR, NOODLES; ~1 in 3 shut). Counts: 15 tenements, 14 slabs, 6 capsules, 1 business. Note: in layout A the middle ring is only a band around the towers; most of the west is suburbs. Step 5 done (back alleys, `sableCityAlleys`; Cam: tighten it): inside the box x 50-78 y 46-64 the layout's side streets and alley tiles are turned into land (`inAB` in sableCity; the two diagonal avenues stay). The land is carved into a maze: DFS over cells every 3 tiles gives 1-tile lanes with 2-tile building blocks between, extra openings make loops, up to 4 3x3 courtyards; a flood fill from the sidewalks digs short tunnels until every lane is reachable (checked: 0 unreachable). Remaining land packed with 2-3 tile, 2-3 floor brick/panel buildings; back-door neon on lane-facing sides; courtyards get a burn barrel (light), mattress and tent; dead ends get dumpsters/trash/crates (all non-blocking); cables/laundry/string lights across 1-tile lanes; the ground in the box is drawn a bit darker (`SBL.ABOX` in sableGround). Step 6 first pass (industrial + rail, `sableCityIndustrial`): packs zone i LOT tiles (north edge, y 0-14, x 34-89, the rail runs along y 7-8) into 6-12 tile footprints: low `ware` warehouses 2-3 floors with numbers and company signs (HALVERSEN FREIGHT, KAIZEN LOGISTICS, NOVA COLD STORAGE, SABLE STEEL, ORIENT BAY, VOLT PARTS; ~30% have a warm light), up to 4 factories with a `sbchim` smokestack, container yards (`sbcont2`, mostly next to the rail) behind chain-link, fenced empty lots with rubble and the odd burn barrel, pallets (`sbcrates`) in open yards, sodium lamps mostly dead, steam vents. Result: 16 footprints, 5 yards, 2 factories (`SBL.IND`). Rail freight cars would be a new visual (needs a preview first). Planned order: towers core (done) → plaza (done) → middle ring (done) → back alleys (done) → industrial/rail (first pass) → plaza + west avenue → middle ring → back alleys → industrial/rail → docks → waterfront → suburbs + cathedral → people, props, lights → portal/world map hookup.
- **Look test UI (Cam, 10 Dec):** all test buttons are gone (`sbUI` no longer called) and the file opens straight into `sablecity` at (70,40); HUD clutter is hidden with CSS so phones see only the city (#chat, #tabs, #mini, #bars, #job, #run, #svb, #bugb, #setb, #wmb, #hover, #area). The other preview scenes still exist in code (reach them with `sbGo(...)` in QA).
- **Sketch board (for Cam's markups):** artifact slug `f179ded6-f7d5-43d8-9d14-1d611b9f8040` (https://claude.ai/artifact/WpUQnvb3BJb3DieKjKp87q), source `sable/sketch/index.html`. Add a picture: `upload_asset` then `db_write` `images/<id>` {title,url,order} (highest order shows first). Read Cam's marks with `db_get` `marks/<id>`: `strokes` (JSON list of {k:pen|arrow|box,c,w,p:[[x,y]...]} in 0..1 image coords), `notes` (JSON list of {x,y,c,t}), `comment`. Redraw them over the picture locally with PIL to see them.
- **0.132 released 10 Dec 2026** (pushed, artifact published). Render distance defaults to Far (`RDIST=36`; saved `SETS.rd` still wins). Patch notes are spoiler-free; the 0.131 fence section was removed. Pending: update the walkthrough doc with the later quest changes (Gus, brute rules, writing shadow, etc.). Earlier 0.132 notes:
  - Storylines renamed: Return to Sender → Ray's Last Route, Brass Tacks → Behind the Counter, Thread of Truth → Hand-Stitched, Unmarked → Six Feet, Square Corners (Sanctuary, Crook's Assistant, The Hole in the Fence unchanged). Only display names changed; story keys (`rts`, `brass`, `thread`, `unm`) stay so saves still work.
  - Behind the Counter: the 10 fishing hooks are replaced by washers plus a new item `plock` "Padlock latch" (Fabrication 1, from 1 tin). Icon: a locked brass padlock hanging through the latch tab (Cam approved).
  - `PATCHES` has a 0.132 entry dated 10 December 2026, "Storylines renamed".
  - Walkthrough doc updated (new names, Behind the Counter note, stages 11-16, After the fence as built, rewards). 0.132 is ready to push; waiting on Cam's go-ahead.
- **0.132 (local, cont.):** the hill test is now merged into index.html (commit e02d6eb), so `hill-test/patch_v2t.py` no longer applies; edit index.html directly. The Hole in the Fence is finished (commit a143b70, patch script kept at work/fence/fence_end.py): `STFIN.fence=16`. st10 + 25 bobby pins → Ray "I've got the pins" (`fenceRayEnd`) → st11: Ray follows you (`RAYF`, `rfUpdate`, `drawRayF`, `rayFig` is Ray's figure with swing; town Ray hidden at st11-12), fence hole opens for walking (`fenceGate`, also run before the load reachability check). First step past x 42: Ray's cars speech (`F.h.thru`). Pop's note (`popnote`, Read option, icon note A) is in the glovebox of one of the 6 lk wrecks on the old road (`POPCARS`, `F.h.car` random at st11, `popCheck` in `lsrchTick`); other gloveboxes give `CARFIND` lines → st12. Entering The Hollows (x>=80, y<=22) at st11 pushes you back; at st12 Ray's knees cutscene → st13, Ray walks off and fades. Scrappers' camp (camp B, built before the east shift with `OFS=[-20,0]`: clearing at world x 105-118, y 73-86, wrecks + pallets across the road at x 107 with a gap at y 79-80, `tarp` tents, fire barrels in `CAMPF`/WARM). `cscrap` NPCs (`camp:1`, allowed past x 40 in `npcFree`; passive ones can't be attacked). st13 entering x>=105 → `campStart` → waves (`campTick`, `CAMPK={ar:1.1,max:5}`: attack roll = 1.1 x the player's defence roll, max hit 5 + 1 per 3 waves, up to 8 alive). Death while `CAMP.ph===2` → `campDefeat` (black fade, keep items) → st14 wake in 18 Juniper Court with Gus Marsh, renamed from Augie in round 5 (`augie` prop and ids keep the old name, `AUGIE_LOOK` gray flannel, `augieWake`) → `augieWall` → st15 at the wall (`augiew` at 117,79) → Ray "I made it to the end of the road." → `fenceFinish` st16: 1 story point, 500 Larceny, 1,500 Att/Str/Def/Marks, Ray keeps the note. Fence padlock gives 75 Larceny XP (`F.h.lx`, retro on load). Story h keys `car, thru, lx` were added to the default `story.fence.h` (load only keeps known keys). Round 2 (Cam): Ray asks for 10 bobby pins; no accuracy scaling (camp scrappers use normal `cscrap` stats); at 200 ticks (2 min) the brute `cbrute` arrives (gas mask, red coveralls, crowbar, `_drawBrute`; `sure:7` = never misses, 7-10 a tick, hp resets, walks with `ybStep`) for a scripted death. Every player death now plays fall B (`playerFall`, `deathPose`, `DIE_MS`; `playerDie` → `playerDie2` after the fall). Camp death → `blackout()`: fall, fade to black, hold 5 s, `povPlay` (POV wake-up on your back: eyelids, blur, candle light, Augie's shadow on the ceiling, `POV_DUR` 9.5 s) → Augie dialogue. Augie is never visible before that. From st14 the camp scrappers are gone for good (`gate`) and the camp fire barrels are cold (`campF`, WARM `off`). The Settings testing buttons were removed for release (0.132). Sim at quest levels: brute at 120 s, dead about 9 s later. Round 4 (Cam): camp scrappers are level 45 (`CAMPN={ar:5200,max:9,waves:[0,4,2,3,3,4]}`: fixed attack roll that hits brass about 38%, max 9, hp 45), 5 waves max (next wave when fewer than 2 are left or 25 ticks pass), brute at 200 ticks or once wave 5 is down. Brute (`ownAtk`, handled in `campTick`): up to 3 tiles a tick with `ybStep` pathing, attacks from any of the 8 tiles around you, and if no path exists he climbs over to a free tile next to you; tested reachable from all 149 free tiles in and around the camp within 7 ticks. Sim: players eat 16-24 eels in the 2 minutes before the brute. Wake-up scene (round 3+, Cam): `povDraw` is a 3D room corner (`PV`, `pvCam`, `pvTilt` tilts up per screen shape so the shadow's cut-off legs stay below the frame), candle on the floor by you, Augie's shadow ray-cast (`pvCast`) up the left of the back wall onto the ceiling: side-on, facing away, sitting at a desk writing (`AUG_SIT` outlines: body, shin, arm along the desk, chair, desk; `pvAugie`). Feathering uses `pvSoft` (shrink/scale-up blur) because Safari ignores ctx.filter; never use ctx.filter for anything Cam must see. Death fall (`deathPose`, `DIE_MS` 1800): straight down to the knees, kneel about a second, then collapse forward. World map shows past the fence from st11.
- **Hill / topography TEST (separate file, not in index.html):** Cam plays `Marlowe hill test.html` and asks for changes; after each change send him the file plus a screenshot. It is built by `hill-test/patch_v2t.py`, which runs `patch_v2s.py` on index.html (string replacements with asserts), adds `wmap.js` and writes `game.html` (send this as `Marlowe hill test.html`) and `qa.html` (has `__qa`). Paths inside the scripts are `/home/claude/marlowe/index.html` and `/home/claude/work/topo/`; fix them if the workspace differs. Cam has not decided yet whether the hill goes into 0.132. What the test contains:
  - Height field `TOPO` (corner heights, `topoAt`, `topoCorner`, `topoIso`; `iso()` subtracts `topoAt*KH`; `screenToWorld` iterates for picking). The hill starts at the Lucky Pawn/Bait & Tackle alley and climbs west (smoothstep from x 0 to x -10, max 64, flat plateau west of -10).
  - Flat pads with stone retaining walls (`TOPO.fl`, `topoTileWalls`): the whole bank parking lot (LOT tiles) at 0, a border around Bait & Tackle out to the sidewalk (`rect(-6,26,0,31,0)`), the red house behind the Lantern (x -9..-6, y 12-15) at road height 64 with 1 tile north and 2 tiles south kept flat. Walls block walking (`TOPO.te` edges in `edgeBlk`). Topo ground tiles are depth-sorted (`TQ`, `topoTile`) so rotating doesn't clip.
  - Map edits (`topoSidewalk`): south Main St sidewalk is 1 tile west of the pawn; opening cut for the row-house street; duplex moved 2 north with a door path; the cul-de-sac replaced by an L-shaped dead end (road x -13..-12 from y 9 south, and y 9-10 from x -34 to -12).
  - Road centre lines on every road (`rlBuild`/`rlDraw`; drawn after topo ground).
  - Apartments plaza trimmed 1 tile on the east and south, its 4 corner streetlamps removed, plaza-tile paths to the sidewalk at the middle of the west, east and south sides (Ray, the two trash cans and the Ray's Last Route postcard can moved 1 north to y 19).
  - 2-tile sidewalk walks to the Golden Lantern and Marlowe Savings doors.
  - Two concrete barriers (`jersey` with `ew:1`, `bx0/bx1`, no wire) across the row-house street 2 tiles before the St Agnes cemetery gate, leaving a gap on the centre line to walk through.
  - World map: Map button left of Run, opens `#wmw` (north up, drag, zoom, Me, Esc), labels for places and areas. Everything past the fence (x >= 40) is hidden until The Hole in the Fence is finished (or while you are past the fence via the testing teleport).
  - `patch_v3.py` is an alternate version Cam rejected (continuous climb, carved roads); kept only in case he wants it back.
- **0.131 is released.** The next patch is 0.132: add a new entry at the top of `PATCHES` for it. Armor sheets in the notes come from `armorSheet()` (`marksCmpCanvas`, `meleeCmpCanvas`); note entries starting with `!` are pictures (`!gearcmp`, `!meleecmp`, `!markscmp`). Ski mask hides hair and beard (`mskd` in drawAvatar).
- **0.131 combat (local):** Melee split into `attack`/`strength`/`defence` (SKILLS; old `xp.melee` copied to Attack and Strength on load, Defence starts at 1 (Cam's call), with a chat line). Item `req.melee` → `attack` for weapons, `defence` for armor (rewritten at startup). OSRS rolls: `hitChance(A,D)`, `meleeRoll`/`rangedRoll` (eff level + style bonus + 8; gear bonuses scaled `ATKK=4`, `STRK=12`, `DEFK=4`), `npcDefRoll=(def+9)*64`, `npcAtkRoll` calibrated from each NPC's old `acc` so a level-1 player in no armor is hit as often as before, `plyDefRoll`. Styles `CSTY`, `cstM`/`cstR` (save keys cm/cr): melee Accurate/Aggressive/Defensive (Punch/Kick/Block unarmed, Pound/Pummel/Block armed), ranged Accurate/Rapid(-1 tick)/Longrange(+2 range, max 10, XP 2 marks + 2 defence). `cmbLvl()` (OSRS formula without prayer). Combat tab `#cbt`/`#cbb` (`renderCombat`) holds the styles and the auto-retaliate toggle (removed from Settings). FENCE_LV now Attack 30 and Strength 30. Guides split; Sanctuary gives 100 XP to each.
- **0.131 gear (local):** gear follows the OSRS ladder (doc above). Multipliers are off (`ATKK=STRK=DEFK=1`); every item stores OSRS-scale bonuses. New `legs` equip slot. Fabrication: plate carriers (`padding` is now the cardboard one, `pc_tin/alu/steel/brass`), leg guards (`lg_card..lg_brass`), plated motorcycle helmets (`mh_*`, made from Manny's `moto` + metal), railroad spikes `rspike`, throwing knives `tknife`, brass ball bearings `bearings` (`eq.need:'rocket'`). Crafting: `wvest`; vest/jacket/mask are now Marksmanship armor (rng bonus, Marks req). Hand wraps are a level 1 weapon (old saves with wraps on hands move them to the weapon slot or pack); `cKind` treats wraps as unarmed. Drawn on the character with `gCarrier/gLegs/gMoto/gWpn` (`GMAT`, `GCARR/GLEG/GHELM`, defined before `ICS` so icons can use them). Cam picked the plated motorcycle helmet line. Fabrication levels for armor are spread like OSRS Smithing (Cam, 0.131): metal tier level for the weapon, helmet +1, leg guards +3, plate carrier +4 (cardboard legs 4/body 5, tin 6/8/9, aluminum 11/13/14, steel 21/23/24, brass 31/33/34); `FENCE_LV` Fabrication is 34. Cam's calls: leave enemy health as is (fights past 20 take longer), players keep gear they already wear even if they no longer meet new requirements, prices/recipe costs and Fabrication levels (= equip level) are fine for now.
- **0.131 fence/gloves (local):** `lgloves` is now Marksman's gloves (rng 4, def 2, Marks 10; old Leather gloves). Ray's list (`FENCE_GEAR`, `RLIST`, `RAY_GEAR`) asks for knuckles, the brass plate carrier/helmet/leg guards, Marksman's gloves, wrist-rocket and brass ball bearings (no jacket, mask or nuts); `FENCE_LV` adds Defence 30. `FENCE_LV` Rummaging dropped to 15 (Cam). Marksmanship legs (Cam picked line A): `mlg_cargo` (Marks 1, rags), `mlg_dk` double-knee work pants (Marks 20, cloth), `mlg_pad` padded pants (Marks 30 + Def 30, canvas+cloth); drawn by `MPANTS` (colour + `det(g,x)` per leg) in drawAvatar, icons from MPANTS. Level-10 Marksmanship body (Cam's pick): `cjacket` Canvas work jacket (Marks 10 + Def 10, rng 8 def 15, Crafting 10 from 2 cloth + 2 rags), colour in drawAvatar's body map plus `cjDet` details. Gap fillers (Cam's picks): `gaiter` Neck gaiter (head, Marks 1, rng 1 def 3 = OSRS leather cowl, Crafting 1 from 2 rags; drawn after the face in drawAvatar, hair still shows) and `mlg_rip` Ripstop utility pants (legs, Marks 10, rng 5 def 9, no OSRS match, Crafting 10 from 2 cloth + 1 rag; in MPANTS).
- **0.131 patch notes list (local):** `openPatchNotes()` shows every patch newest first (`.pnrow`); `openPatchNotes(v)` opens one with a back button. Read versions are a JSON list in localStorage `PNREAD` ('marlowe-patch-read'; old `PNKEY` value counts as read). Unopened patches get an UNREAD tag, Settings button shows `Patch notes (n unread)` via `pnLabel()`. Chat line shows while the newest patch is unread. To add a patch, put a new entry at the top of `PATCHES`.
- **Done in 0.131 (local only, waiting for Cam):** patch notes system: `PATCHES`, `openPatchNotes()` (#pnw), Settings button `#setpn`, chat line (class `pn`) on load until the newest notes are opened. The 0.131 notes cover everything from 0.128-0.130 (background ticking, real-time ticks, tick-queued inventory clicks, food delay, FPS and auto-retaliate toggles) plus the notes themselves.
- **Done in 0.130:** Settings now saves an object `SETS` in `marlowe-settings` (`rd`, `fps`, `ar`; `setSave()`). Show FPS toggle (`#fps` top left, `fpsFrame`/`fpsShow`). Auto-retaliate toggle (`SETS.ar`, default on; gate in `npcTick`); Cam wants it moved to the combat tab when Attack/Strength/Defence come in. Inventory clicks (Wield, Wear, Eat, Drink, Bury, Drop, Open, Ditch) go into `invQ` and run at the start of the next `gameTick` (`invQueue`, checks the slot still holds the same item). Food has a 3-tick delay (`eatCd`; extra eats in that window are ignored), drinks their own (`drinkCd`).
- **Done in 0.129:** ticks follow real time. `frame()` sets `realDt` (unclamped, max 5s) and `update()` adds that to `tickAcc` (max 10 ticks per frame); the clamped `dt` is only for camera and animation. At ~10 fps the game still runs 1 tick per 0.6s (tested).
- **Done in 0.128:** the game keeps running when the tab is hidden or minimized (search `0.128: keep the game running`). rAF stops in hidden tabs, so a Blob Worker clock (fallback setInterval) calls `bgRun()`, which runs `gameTick()` from real elapsed time (max 300s / 600 ticks per catch-up). `update()` only adds ticks when `!document.hidden`, so ticks never double. `visibilitychange` resets `bgLast`/`last`.
- **Done in 0.127:** (search `0.127: Larceny cars`) Larceny now needs bobby pins (`bpins`, Lou sells them at $1: right-click Lou → Trade, `SHOPS.lou`; buying 10+ gets a `LOUQ` remark, an extra one at Larceny 20). Mr. Wen's picks are quest only. New targets on Old Sable Road, all `lk:1`: upright wrecks (door lvl 1: 8 XP + door pocket/glovebox 4 each; trunk lvl 5: 8 + 6), 5 mailboxes in The Hollows (lvl 5, 20 XP), 4 sheds behind Hollows/Parish Row houses (lvl 15, padlock 25 + 2 searches at 15; `face` sets the door side; added right after `buildWalkIns()` because that clears the house yards). Picking is timed (`lpick`/`lpickTick`): pins needed per `LKT`, success 50% at the target level +2.5%/level up to 95%, a slip has a 10% chance to snap a pin. Player kneels while picking (`lpicking`, `pickFx`). Opened doors/trunks/mailboxes/sheds stay open 60s (sheds 90s) then shut (`osrTick`). 1 in 8 car searches finds a bobby pin. Houses moved up: The Hollows 10, Parish Row (incl. Parsonage) 20, Larkspur Heights 30 (`LAREA` names now match the gate signs). Front doors still use the 5-pin lock screen but need bobby pins; a miss has a 10% snap chance (`lockOpen` cfg `onMiss`). The Hole in the Fence: Ray (st9 line and st10 chat) asks for 25 bobby pins before going through; journal tracks n/25. Larceny guide rewritten.
- **Done in 0.126:** Storyline Unmarked (`story.unm`, st 0-10, `STFIN.unm=10`; search `Unmarked (Lenny, Ellis, Ruth, Walt)`). Needs Nerve 10 + Sanctuary. Lenny → Ellis (Earl Mott, drawer four) → Ruth (shown on the chapel steps only at st2) → Walt Pruitt (groundskeeper, `keeper`, `KEEPER_LOOK`, at (-20,46)) lends a `shovel` → dig Earl's plot (`dgrave` with `eg`, (-25,50..51), 3 stages) → Ellis releases `earl` (story item) → Lower → Fill (2 stages) → tell Lenny → `lennyg` at (-24,51) graveside scene, canal stone (`fstoneAt`, EARL) → job unlocked. Cam asked for no reward but the job, so Unmarked is left out of `storyPts`. Grave digging job (Nerve 10): Walt stakes one of 5 plots (`gp` 0-4), dig 3 stages (`DIGT` 8 ticks each), 40 XP per grave (`GXP`), talk to Walt to report, $8 every 3rd grave, old plot shows a mound for 3 min (`gmound`). Save keys gj/gd/gp/gg/gpy. In the Nerve guide (`GUIDE_GRAVE`) and Ray's tour (before the morgue). Cam's rule: grave digging XP sits below the crematorium and above burying remains (40 vs 45 per action; about a quarter of the morgue rate per hour). Cemetery gate sign is curved brass (`archText`, gate `curve:1`). Mr. Wen in the Lantern has `stand:[5,17]` and `talkTo`/`wenAct` use `o.stand`, so you talk to him over the counter.
- **Done in 0.125:** (search `0.125: row houses`) New land south of Main St west of Bait & Tackle (x -40..-7, y 28-56). A loose 3-tile tree line (x -9..-7) separates it from the back lot, which shrank to x -6..1 (stalls moved to x -6..-5, the sedan to (-6..-5,35)). One straight street (x -24..-22) runs south off Main St with a terrace of 7 pitched-roof row houses on each side (`unit`/`terrace`, 2 wide, house:1, ~1 in 6 abandoned). It ends at St Agnes Cemetery (x -29..-17, y 45-52): wrought-iron fence, `gate` style 'iron' arch, dirt paths, `grave` props (4 kinds). The dark notch south of it and west of the park is now grass and trees. Across Main St the brick house at (-21,14) was removed; Marlowe Morgue & Crematorium stands at (-20..-17,15..20) (`crem:1` gives it flush stonework via `cremDeco` and a stone gable in `houseRoof`; sign MORGUE · CREMATORY), with a `stack` smokestack behind and a 2-tile tree strip toward the side street. It is a walk-in (`mk('morgue')`): office in front (desk, chairs, Ellis Vane, `ELLIS_LOOK`, head 'ellis', `ellisTalk`), back room `morgueback` with `retort`, `mdrawers`, `mtable`, `urnshelf`. Nerve 20 job (`mjob`): Take-body (job item `body`) → Cremate at the retort (35 Nerve XP, gives `urn`) → Shelve-urn (10 XP; every 3rd urn pays $12; `cremDone` counts urns for Augie's future requirement). In the Nerve guide and Ray's tour (after St Agnes).
- **Done in 0.124:** walking out of any walk-in building no longer needs a door click. `wiUpdate` opens a building's outer doors (not `inR` partition doors like the Lantern kitchen) whenever you're inside it on the ground floor, so a click outside paths straight out, even after loading a save inside or closing the door. Old Sable Road houses still lock behind you when you leave.
- **Done in 0.123:** Larceny houses no longer reset on leave. Leaving a house you got into marks it done (`LDONE`) and its door stays shut ("You've already been through..."). `LAREA` groups houses: Juniper Court (h1-h3), Parish Row (h4, h5, h6 Parsonage), Ashgrove (h7, h8). When every house in the area that your level allows is done, the whole area resets (spots refill) via `larcAreaCheck`. Search results no longer print a line (no "Nothing worth taking").
- **Done in 0.122:** Larceny skill (`larc`, last in SKILLS) for testing only, not part of the quest; the fence stays shut. Old Sable Road houses h1-h8 are walk-ins now (search `0.122: Old Sable Road houses`; `SR(name,id,src,[x1,y1,x2,y2,doorU],floor,walls,layout,f2)` in buildWalkIns), enlarged to 6x5/6x6 (Halloran 7x7, greenhouse 3x4), worn down with per-tile `mess` decals (grime, stains, leaves, papers, plaster, missing floorboards only on TFLOOR along the plank bands, moss and glass at walls). St Columba's stays an instance (cutscene entry). Search spots are props `lcab/ldrawer/lward/lnight/ldesk/lbox` with `face` S/E/W/N, `lsp:1`, `done` when searched. Front door gate `larcDoor`: 5-pin `lockOpen` every run, or instant with the Old Sable Master Key (`mkey`, 1/1000 per search, 1/400 lock boxes, one at a time, Manny pays $2,500 via `SHOPS.pawn.fixed`). `LARC[id]=[level,doorXP,searchXP,lockboxXP]`: Juniper Court 1, Parish Row 10, Parsonage 20, Halloran + greenhouse 30. `larcGo` only paths to tiles inside the house. No loot yet; searches give XP and flavour lines. `larcTp` teleports (the Settings testing buttons for it were removed in 0.132). Cam considers this F2P-pace XP; faster methods come later.
- **Done in 0.121:** The Hole in the Fence up to Ray's "today isn't the day" (fence st 0-10, `STFIN.fence=11` so it isn't counted complete; search `The Hole in the Fence, 0.121`). The riot helmet (`rhelm`) is gone; load purges it and gives `wenpicks` to saves at st>=3. Mr. Wen takes you down a kitchen trap door (`trapdoor` prop at lantern (2,17)) to the `forge` basement and makes Mr. Wen's lockpick set. st3 Ray → st4 practice on the qcar (Pick-lock only at st4, `h.p` up to 2 clean picks) → st5 fence padlock (5 pins, `fenceHoleAct`) → st6 second padlock, talk to Ray → st7 yard boss fight (`YB`, `ybStart` at 25% hp: whistle cutscene, crew one at a time with `#ybc` counter, then the boss; drops `ykeys`) → st8 unlock → st9 talk to Ray → st10 paused. `lockOpen(o,cfg)` takes n/title/tool/start/openMsg/onOpen. Ray's list is `rayListRows()` with the five storylines named. Larceny XP is not granted yet (no skill).
- **Done in 0.120:** yard vegetation in the neighborhood: shrubs along house walls (about half the tiles next to a house), bushes and the odd tree 2 tiles out. All are `block:false` so they never cut off a door or walk.
- **Done in 0.119:** more trees in that strip (about 1 in 2 tiles, 2 in 3 in the middle column).
- **Done in 0.118:** the woods strip behind the Lantern and church is now a loose line of trees and brush on grass (about 1 in 3 tiles, a bit thicker in the middle column), walkable between trees. It was WILD and too dense.
- **Done in 0.117:** a neighborhood behind the Golden Lantern and St Agnes (search `0.117: the neighborhood`). Main St runs west to the map edge (x -40). One curving dead-end street leaves Main St at x -12 and ends in a turnaround at (-32,10). 7 houses from the approved catalog styles (houses, duplex, triple-decker), each with a front yard and walk; about 1 in 5 empty (`noOG`, no ivy). A 3-tile strip of woods (WILD + trees, x -3..-1, y 0-20) separates it from the Lantern and church. South of Main St west of x -8 is dark map edge. Cam liked the dead-end layout but wanted fewer houses (houses keep 3 tiles from each other; that spacing sets how many fit).
- **Done in 0.116:** Cam didn't like the spread-out town with filler buildings (0.114/0.115), so it was reverted: 0.116 is the 0.113 map and code. Saves made in 0.114/0.115 carry `mv:2`; `load()` maps their position back to the old map (spots on land that no longer exists go to the town square). The filler-building catalog and layout plans are still in the history if Cam wants to revisit them later.
- **Done in 0.113:** every item's menu has Use, Drop (Destroy for storyline items) and Examine, including cash. Openable items such as the wallet keep Open as their top option and now also get Drop. A test loop over all `ITEMS` confirms this.
- **Done in 0.112:** left-clicking an inventory item now runs the top option of its menu (`invMenu(i,x,y,true)` runs `o[0]`), like OSRS. Right-click or long-press still opens the full menu.
- **Done in 0.111:** Sal can be clicked. His prop had no `h`, so his click box came out as NaN and he could never be picked. Every NPC prop needs an `h` (50 for people).
- **Done in 0.110:** the chop shop waiting seats are three single `ochair`s (back:'W', against the front wall, facing into the room) in place of the bench. The brick park gate's pillars and sign are raised (`ph` 56→84) so the player no longer clips the sign.
- **Done in 0.109:** Report a bug moved into the Settings window (`#setbug`). It clicks the hidden `#bugb`, which still holds the bug-report handler.
- **Done in 0.108:**
  - The chop shop office can be entered. The post-build re-block of Sal's footprint now skips it when `cs.wi` is set.
  - Waiting chairs (`wbench`, rot W) stand with their backs to the front (west) wall. Sal stands at (16,44) behind his desk (15,44-45) by the east wall.
  - A second door (N wall at x=15) leads to and from the garage.
  - The back-lot wrecks sit in the painted stalls: the sedan at (-8..-7,35) and the car on blocks at (-3,39..40).
- **Done in 0.107:**
  - Repair and mending give 17 plus 3 XP per piece (about 17-18k an hour).
  - Sal's Chop Shop office is a walk-in (`mk('chop')`). Sal (look C, `SAL_LOOK`, `head:'sal'`, talkFirst, over) stands behind a counter and sells washers at $2 and nuts at $4 (`SHOPS.sal`).
  - Every seller's dialog now uses the same option, "What do you have for sale?": Manny, Dale, Ida, Gus, Lenny and Sal. Gus and Lenny are now talk-first with heads. Ida's clothes option is "I want to try on clothes."
  - The back lot west of the pawn, bank and Bait & Tackle has two wrecks at (-7,33) and (-5,37), a dumpster at (-3,31) and a recycling bin at (-2,31).
- **Done in 0.106:**
  - Ray's tour no longer visits Marlowe Park. The Fabrication stop turns the camera (`ang:FACEA.W-.28`) to show the chop shop's front.
  - Ida sells rags at $3 (`SHOPS.thrift`, via the 'Do you sell rags?' dialog option). Crafting from bought rags always loses money.
  - Job XP was cut to about 1.5 times the level-15 method: Kwik returns 22, scrap sort 24 plus hand-in 16, repair 11 plus shelve 2, mending 4 plus hang 1, kitchen gut 16 plus box 3.
  - The four level-20 jobs are marked live in the Skill Guide.
- **Done in 0.105:** Salvage was moved out of public view, because Marlowe should feel crime-free.
  - Brass: wall drainpipes (`pipes` with `wall`/`ph`/`us`) on Rosie's (21,29) and the Kwik Stop (22,30), on the alley seams between windows, running up over the roof edge.
  - Copper: wall electrical boxes (`panel` with `wall`/`uc`) on the back of the Calloway (17,33) and the back of Rosie's (15,33).
  - Tin: carts at (29,35) in the Kwik back lot and (26,1) in the grass behind the apartments.
  - Aluminum: bikes at (22,32) in the alley and (2,35) in the bank alley.
  - All of these are `block:false`, and 'pipes'/'panel' are in BOXT so they draw in world space.
  - Stripped looks while `dep>0`: bikes and carts vanish and can't be picked; pipes leave only brackets; boxes lose their wires; wrecked cars show `carFrame`.
  - The hatchback is a normal working car and no longer a salvage node.
  - Wall-mounted things must sit on tile seams so they never cover windows or doors.
  - Guide, Ray's lines and the storyline hints were updated to match.
- **Done in 0.104:** Golden Lantern lanterns now hang inside the front windows. They're drawn in `storefront` for `shop==='lantern'` with a glow seen through the glass, plus four interior `hlantern` props (`ox`/`z` options) at window-top height. The old outside string of lanterns (`lanterns:'E'`) was removed. The Salvage guide rows now show what you salvage (scrap piles and carts, bikes, wrecks, electrical box, rail spikes, brass pipes) with new `src_*` icons, not the metal you get.
- **Done in 0.103:** canal walls and bridge faces are clipped to the water tiles' screen area (`waterClip`), so they never poke into land or decks when rotating. Fishing-spot ripples and Lenny's bobber ripples are clipped the same way; leaping fish are not. Spots drop to the waterline when the west wall faces the camera.
- **Done in 0.102:** Canal current: streaks run along the canal, water next to bridges is shaded, and the bridge face shows a dark opening with water running under. Canal bridge decks are redrawn after the canal walls so the walls never poke through. THE CALLOWAY roof signs are weathered: sagging panel, peeling paint, rust runs, dead bulbs, dark or flickering letters, and one hanging letter; all deterministic per side. Bins moved out of walkways: trash to (15,20), (28,27), (14,27) and (20,27); recycling to (23,27); Calloway dumpster to (23,36) against the stair tower. RTS_CANS was updated to match, so Return to Sender cans are still west and east of Rosie's.
- **Done in 0.100:** Calloway stair tower has windows on N and S only (`winSides`, plus `fh` to override floor height so rows line up). New minimap compass with N E S W. Canal is deeper (`CANAL_D`=34 wall depth for x 32-34, y≤50; `cdz(x,y)` lowers water-surface drawing such as ripples, lily pads, fishing spots and the bobber). Lenny now sits (`sitting`, `sx`/`sy`) on a 2-tile bedroll (28-29,8) with the pillow against the apartments' east wall. He has drawn legs when sitting (drawAvatar sit mode draws none) and a few bricks on the grass beside him (0.101). His rod (`lrod`, 32,8) is lashed to the canal railing with a bobber out.
- **Done in 0.99:** THE CALLOWAY signs now stand on the roof (`roofSigns(b,t,front)` in `drawBuilding`; back faces are plain panels). The wall-mounted `topSign` drawing was removed. Sal's Chop Shop lost its painted side lettering (`sign2`); its front neon stays.
- **Done in 0.97:** practice lock on the old sedan behind the Kwik Stop (`qcar`). Left-click shows Pick-lock, the player walks over and `lockOpen(o)` opens `#lockw`. You click when the marker is in the green (`lockHit`). It has 4 pins and unlimited tries, with no tools, levels or XP; this is for Cam's testing only. A miss drops all set pins (Cam's choice, 0.98). Walking away or pressing Esc closes it (`lockClose`). The drawing is `lockDraw(s,g,now)`. It still supports a tension bar (`tensionOn`) for story locks later. It is not in Ray's tour because it's a test feature.
- **Later:** a crematorium as a repeatable Nerve job (Cam's idea; don't build it until asked). Also the Larceny skill, the second half of The Hole in the Fence (yard boss key ring, two crossed padlocks, cinematic option A where scrappers must not clip through the shipping container), and Innocent Lugumamu's boss mechanics.

### 7B. The other chat's 3D test note (from GitHub CLAUDE.md)

- **3D test (no patch, BUILD stays 0.132; Kwik Stop block pushed 10 Dec, Main Street pushed 11 Dec, whole town minus the park pushed 11 Dec; Old Sable Road pushed 11 Dec):** Settings → "3D test: Marlowe" (`#set3d`, `open3d()`) saves, then opens a full-screen instance (`#k3dw`, iframe `srcdoc`) with a three.js version of the town and Old Sable Road (dump region x -40..129, y 0..90; Marlowe Park, x 0..39 and y >= 49, is left out as tile 11: `in_park` in extract.py; WDEP>10 tiles and VOID become tile 21 DEEP, drawn as a wall of tall trees near open ground; WILD gets brush). The hole in the fence (40,3) opens when `MARLOWE_INIT.fence` (story.fence.st) >= 11 or when the page is opened on its own (`FENCE_OPEN`); camp barrels are cold from st 14 (`CAMP_COLD`). `pos` is `Math.floor(player.x/y)` (was rounded, one tile off). Static meshes are merged per 20x20-tile chunk (`CHUNK`) so far chunks are culled; camera far 110. Trees/brush use the `leaf` material, which cuts away fragments between the camera and the player. OSR props are in the `Old Sable Road props` block (`lp()` local frame helper); story-only props (`augie`, `augiew`, `mess` decals) are skipped. Walk-ins: Kwik Stop, Calloway ground floor, Sal's Chop Shop office, Bait & Tackle, Morgue, Golden Lantern, Lucky Pawn. Houses get gable/hip roofs (`pitchedRoof`, `ridge`, `hip`, `rh`), siding lines, boarded windows when `abandon`. The page is embedded as base64 in `K3D_B64`; the game passes `MARLOWE_INIT` (embedded flag, `pos` = your tile, worn brass pieces `mh_brass`/`pc_brass`/`lg_brass`/`knuckles`). Leave / Esc posts `{marlowe3d:'leave'}`. Everything in the 3D page is generated from game data: `3d-test/dump.js X0 Y0 X1 Y1` (needs a `__qa` copy of index.html, path in `$QA`) writes `region.json`; `extract.py` turns it into `map.json` (tiles, blocking, `blds`, walk-in wall segments from `gwall`/`wiwall` `seg`, `widoor` doors, props, rails); `build.py` fills `template.html` and updates `K3D_B64`. In `template.html`: solid buildings (`solidBuilding`: windows, storefront, awning, bank columns, chapel gable/tower/spire with stained glass, container ribs, fire escape, signs, AC units), walk-ins (`walkinBuilding`: walls from segments, storefront glass on the store side, roof + signs hidden inside, walls fade), props by type in `PROPS` (unknown types get a grey placeholder box), NPCs = the player model recoloured from `LOOKS` (game `*_LOOK` colours), talk line = first `talk` entry. 1 tile = 1.15 m, height unit `U=.043` m. Lights button turns sun/shadows/reflections off (flat colour, saved in localStorage `marlowe3d-lights`). For headless tests, route jsDelivr to a local `npm pack three@0.170.0`.

---

## Part 8. Design docs (full text, exported 11 Dec 2026; pictures left out)


### Marlowe beginner storylines

Dec 8, 2026 · @Cameron

#### Overview

Four short beginner storylines teach the Marlowe skills by doing them once, start to finish. Each one is standalone: none needs another, and players can take them in any order. Each takes 10 to 20 minutes and finishes with the same centred "Storyline complete" panel as Crook's Assistant.

| Storyline | Given by | Skills taught | Requirement | XP reward | Unlock |
| --- | --- | --- | --- | --- | --- |
| Return to Sender | Ray (by the bus stop) | Scavenging | Scavenging 3 | 700 Scavenging | Mail sorting bin, a new scavenging spot in the bank alley |
| Brass Tacks | Manny (Lucky Pawn) | Salvage, Fabrication | None | 500 Salvage, 500 Fabrication | Manny pays 50% instead of 40% |
| Thread of Truth | Dee (Calloway Thrift) | Crafting | None | 800 Crafting | Field jacket, a new top at the thrift |
| Sanctuary | Sister Ruth (new, outside St Agnes) | Melee, Marksmanship, Nerve | None | 600 Nerve, 300 Melee, 300 Marksmanship | Ruth's blessing: 50% more daily chapel Nerve XP |

Shared rules:

- Story items can't be traded or sold. Right-clicking one shows Destroy instead of Drop, with a confirm: "Destroy the \[item\]? You can get another from \[where it was found\]." A destroyed item goes back to where it came from (the same bin, heap, steps or NPC), so a storyline can never get stuck.
- Story-only finds (letters, the jacket, the rag) are guaranteed while the storyline is active, so nobody farms for them.
- Every storyline adds one line to the Story tab and counts toward the Sable City requirement.
- Journal text below is what shows in the Story tab at each stage.
- Storylines teach each skill's lowest-level training method and never use a job's equipment, items or areas. Jobs are explained by their employers.

#### Return to Sender

Ray carried mail in Marlowe for 22 years. When the post office closed, his last route bag went out with the trash. The player recovers four letters from bins around town, delivers three of them and brings the fourth back to Ray. It teaches Scavenging: wear gloves, search containers, find something that matters.

**Giver:** Ray, after the tour is done. **Requirement:** Scavenging 3 (about ten minutes of picking trash). **Needs:** work gloves worn when talking to Ray, or he won't start it.

##### Step 1: Ray asks

Talking to Ray after the tour adds a new option: "You look like you've got something on your mind."

> **Ray:** Twenty-two years I walked this neighborhood. Every door, every dog, every name. **Ray:** Day they shut the post office, they cleared the back room. My last bag went out with everything else. Never got finished. **Ray:** Somebody's still waiting on those letters. Maybe they don't know it, but they are. **Ray:** You've got the gloves for it. Check the trash cans. The one in the bank alley, this one here by me, and the two either side of Rosie's.

Choice, titled START STORYLINE: RETURN TO SENDER?

- "I'll find them."

  > **Ray:** Bring them to me before you deliver anything. I want to see them.
- "Not right now."

  > **Ray:** They've waited this long.

If the player is under Scavenging 3:

> **Ray:** Dig through a few more cans first. You need to know what you're looking at before you start reading other people's mail.

If the player has the level but isn't wearing work gloves, Ray doesn't offer the storyline:

> **Ray:** Not with bare hands. You don't know what's in those bins. **Ray:** Put some work gloves on and come back. Then we'll talk.

The level check comes first, so a player missing both hears the level line.

**Journal:** Ray's last mail bag was thrown out when the post office closed. Search the bins around Marlowe for his undelivered letters.

##### Step 2: Search the bins

Four trash cans, the lowest Scavenging method, each hold one letter, found on the first search while the storyline is active. Normal scavenging loot rolls as usual.

| Trash can | Letter | Chat message |
| --- | --- | --- |
| Bank alley (2,33) | Letter to G. Wen, Golden Lantern | Under the coffee grounds: an envelope, water-stained, addressed to the Golden Lantern. |
| By Ray (19,20) | Postcard to D. Okafor, Calloway Thrift | A postcard, face down. Palm trees. Addressed to Dee. |
| West of Rosie's (13,27) | Envelope to M. Russo, Lucky Pawn | A stiff envelope with a window. Lucky Pawn, attention Manny. |
| East of Rosie's (26,26) | Letter to "Pop," Sable City | Hand-addressed. No street number. Just a name and Sable City. |

Without gloves equipped, clicking a story bin gives the existing tool pop-up: "You need work gloves to search this."

After all four:

> You have all four letters. Ray will want to see them.

**Journal:** I found all four letters. Ray wants to see them before I deliver them.

##### Step 3: Back to Ray

> **Ray:** Let me see. (He turns each one over.) **Ray:** Wen. That's a utility bill, the old account. He'll want it for his books, believe it or not. **Ray:** Dee's sister. She used to get one every spring. This one's two springs late. **Ray:** Manny's a claim ticket. Somebody pawned something and never came back. He'll know what. **Ray:** (He holds the last one a moment longer.) I'll keep this one. Go on. The other three.

**Journal:** Deliver the letters to Mr. Wen, Dee and Manny.

##### Step 4: Deliveries

Each delivery plays only when the player talks to that NPC with their letter in the bag, and they can be done in any order. Without the letter, the NPC's normal dialogue plays and nothing about letters appears. Wen works both outside and inside, so this doesn't depend on Crook's Assistant.

**Mr. Wen**

> **Wen:** Mail? No mail come here two years. **Wen:** (He reads it.) Electric company. Old account. They say I owe nine dollar. **Wen:** Two years late, still they want nine dollar. Okay. I keep. Thank you.

**Dee**

> **Dee:** For me? (She sees the palm trees and goes quiet.) **Dee:** My sister moved to the coast. We stopped talking for a while, and I always thought she just stopped writing. **Dee:** She says she's sorry. She says call her. (She tucks it under the register.) Thank you. Really.

**Manny**

> **Manny:** A claim ticket. Number 0412. (He checks a ledger under the counter.) **Manny:** Pocket watch. Kid pawned it, swore he'd be back in thirty days. That was three years ago. **Manny:** Watch is long gone. Sold it. But I'll keep the ticket. Feels wrong to throw it out.

**Journal:** Letters delivered. Ray kept the fourth.

##### Step 5: Finish with Ray

> **Ray:** All three? **Ray:** Good. That's the route finished, then. Twenty-two years and two extra. **Player choice:** "Who's the last one for?" **Ray:** A man in Sable City. His son wrote it from here, the week before the roads closed. **Ray:** Some letters can't be delivered. Not yet. **Ray:** (He puts it in his coat.) Here. I set up an old sorting bin in the bank alley. Folks still drop things in it out of habit. Whatever turns up is yours.

The "Who's the last one for?" line is the only choice. If the player skips it, Ray says the last two lines anyway.

##### Rewards

- 700 Scavenging XP.
- Unlock: **Mail sorting bin** in the bank alley. It's a scavenging node with better loot than a trash can (coins, stamps, a rare sealed envelope worth $25 to Manny) and a 2-minute respawn.
- Ray gains a new idle line: "Still got that last letter. Waiting on the road to open."

##### Build notes

- `story.rts`: st 0, 1, 2, 3, 4, with `h` holding found and delivered flags.
- Four new untradeable items: `ltrwen`, `ltrdee`, `ltrmanny`, `ltrsable`. They are removed on delivery.
- New prop `mailbin` in the bank alley, hidden until the storyline is done.

#### Brass Tacks

Someone tried to pry open Manny's display case overnight. The bar tore the hinge washers out and pulled the pegboard off the wall behind the counter. Manny won't pay a locksmith, so he talks the player through the two lowest training methods: stripping tin from junk around town with pliers (Salvage 1), and hammering it into washers and hooks at the workbench (Fabrication 1). Nothing here uses the scrap yard or Manny's repair job.

**Giver:** Manny, on the sales floor. **Requirement:** none. **Needs:** pliers and a hammer. Manny gives the player a hammer for free to keep. Pliers come from his shop.

##### Step 1: Manny asks

When the player enters the sales floor, the case beside the counter hangs crooked, and the pegboard behind Manny lies on the floor with its tools in a heap. Manny's options gain: "What happened in here?"

> **Manny:** Somebody went at the case with a bar last night. Didn't get in. Tore the hinges half off and pulled my pegboard down doing it. **Manny:** Locksmith wants sixty bucks to come out. Sixty. For washers and hooks. **Manny:** You can make those yourself. Tin's all over this neighborhood if you've got pliers. Old shopping carts. That scrap heap by the Calloway.

Choice, titled START STORYLINE: BRASS TACKS?

- "I'll fix it."

  > **Manny:** Two pieces of tin. Tin, not rust. Then come see me about the bench.
- "Call the locksmith."

  > **Manny:** Funny.

Manny hands over a hammer either way:

> **Manny:** (He sets a hammer on the counter.) That's yours. Don't bring it back. **Manny (if the player has no pliers):** Pliers you buy. Shelf by the door. I'm not a charity.

**Journal:** Someone tried to break into Manny's display case. He needs 2 tin scrap to make new washers and hooks.

##### Step 2: Strip some tin

This is the normal Salvage 1 method: use pliers on a shopping cart or a scrap heap for tin scrap (10 XP each). Any tin counts, so a player who already has some can skip ahead.

The first time the player salvages the scrap heap by the Calloway during this storyline, they also find a story item, the **taped crowbar**:

> Under the scrap, someone has stuffed a crowbar. The grip is wrapped in fresh black tape.

If the player gets their tin elsewhere and never searches that heap, Manny nudges them at hand-in:

> **Manny:** Before you start. Whoever it was ran toward the Calloway. Have a look in that heap on your way back.

**Journal:** I have the tin. I also found a crowbar someone hid in the scrap by the Calloway.

##### Step 3: The workbench

> **Manny:** Back room. Bench is on the left. Washers first.

The first time the player opens the bench during this storyline, Manny calls from the front:

> **Manny:** One sheet of tin, one hammer. Cut it, punch it, flatten it. You get fifteen washers out of a sheet if you're careful.

These are the normal level-1 recipes, not story recipes:

| Recipe | Uses | Makes | Fabrication XP |
| --- | --- | --- | --- |
| Washers | 1 tin scrap + hammer | 15 washers | 12 |
| Hooks | 1 tin scrap + hammer | 10 hooks | 12 |

After the washers:

> **Manny:** Now hooks. Ten of them. Bend them, don't snap them.

**Journal:** I made washers and hooks. Bring them to Manny, and the crowbar.

##### Step 4: The crowbar

Manny takes 15 washers and 10 hooks. A short scene shows him seating the case hinges and hanging the pegboard back up. Then the player hands over the crowbar.

> **Manny:** (He turns it over and holds the tip against the marks on the case.) Same bar. **Manny:** Tape's new. Somebody bought tape for this. They planned it. **Manny:** And they ditched it two blocks away. On foot. Local. **Player choice:** "Who do you think it was?" or "Want me to keep an eye out?" **Manny ("who"):** Somebody who knows I keep cash in the case on Fridays. That's a short list, and I don't like any of the names on it. **Manny ("keep an eye out"):** Keep your eyes open. That's all. Don't go knocking on doors. **Manny:** (He puts the crowbar under the counter.) Case is fixed. You did good work, so I'll do better by you. Whatever you bring me, I'll pay fifty on the dollar from now on. **Manny:** And don't tell anyone about the rate. I mean it.

This leaves a future thread (someone local who knows Manny's habits) without tying it to the scrap yard or the scrappers.

##### Rewards

- 500 Salvage XP and 500 Fabrication XP on completion, on top of the normal XP from the tin and the recipes.
- Unlock: **Manny pays 50%** instead of 40%. The shop header shows "Manny pays: 50%".
- The hammer Manny gave at the start is the player's to keep.
- Manny's idle line: "Lock's holding. Crowbar's still under the counter."

##### Build notes

- `story.brass`: st 0 to 3.
- Uses the existing `tin` node (carts and scrap heaps) and the existing `washers` and `hooks` recipes. The workbench in the back room is the only bench, but no repair-job items are involved.
- Story item `tcrowbar`, a guaranteed find on the first salvage of the scrap heap at (21,32) while st===1. If destroyed, it goes back in that heap.
- Damaged and repaired looks for the case and pegboard on `pawnfloor`.
- Sell rate: `rate = story.brass.st===3 ? .5 : .4`.

#### Thread of Truth

An old field jacket came in with a donation bag. It has a torn sleeve and a name stitched inside the collar: D. Kowalski. Dee won't sell it as it is, and she won't let a beginner touch it until they've proved they can sew. The player sews a real bandana first, mends the jacket, and meets the granddaughter who has come looking for it. It teaches Crafting: materials, sewing by hand with a needle, finished goods.

**Giver:** Dee, at Calloway Thrift. **Requirement:** none. **Needs:** nothing (Dee supplies the needle and thread).

##### Step 1: Dee asks

Dee's options gain: "What's that jacket on the counter?"

> **Dee:** Came in a donation bag this morning. Army field jacket, old one. Look at the stitching on that collar. **Dee:** D. Kowalski. Someone sewed that by hand. That's not something you give away on purpose. **Dee:** Sleeve's torn at the elbow. I could fix it, but I've got a store to run. You want to learn?

Choice, titled START STORYLINE: THREAD OF TRUTH?

- "Teach me."

  > **Dee:** Not on this. You practice on rags first.
- "Not today."

  > **Dee:** It'll be here. Somebody's going to come asking for it. I can feel it.

**Journal:** Dee has an old field jacket with a name stitched inside. Before she lets me mend it, I need to sew a bandana to show I can.

##### Step 2: Sew a bandana

Dee hands over a needle, a spool of thread and 3 rags. These are normal items, so the spares can go into more bandanas or hand wraps.

> **Dee:** Square it up first. Cut the frayed edges off. Then hem all four sides. Slow is fine. Crooked isn't.

Sewing by hand is the lowest Crafting method: use the needle (Sew) and pick **Bandana**, the normal level-1 recipe (1 rag and 1 thread, 10 XP). Any bandana counts. There's no sewing machine involved, so nothing from the mending job is used.

> You trim the rags into a square and run a hem around the edge. The last corner wanders a little.

Give it to Dee:

> **Dee:** (She pulls the corners.) Last corner wandered. Everybody's does. **Dee:** Keep it. First thing you ever made. Now the jacket.

The bandana is a normal cosmetic item the player keeps (it goes in the Extras slot).

**Journal:** Dee approved my bandana. Now I can mend the Kowalski jacket.

##### Step 3: Mend the jacket

Dee hands over the torn jacket and a patch of matching olive canvas.

> **Dee:** Patch goes inside the sleeve, not on top. Nobody should be able to tell.

The mend is done by hand the same way. With the torn jacket and patch in the bag, the Sew window shows a story recipe, **Mend field jacket** (torn jacket + olive patch + 1 thread). It needs no level.

> You set the patch inside the sleeve and stitch around the tear. From the outside you can barely see it.

**Journal:** The jacket is mended. Take it back to Dee.

##### Step 4: June arrives

When the player returns, a new NPC is standing at the counter: **June Kowalski**, mid-20s, coat over hospital scrubs. A short cutscene centres on the counter.

> **June:** I'm sorry, this is going to sound strange. My mom cleared out my grandfather's place last week and dropped some bags here. **June:** There was a jacket. Green. His. It wasn't supposed to go. **Dee:** (She looks at the player.) Go on. You fixed it.

The player hands it over.

> **June:** (She finds the collar first, then the sleeve.) This was torn. He tore it on a fence, years ago, and wouldn't let anyone fix it. **June:** It's good. You can't even see it. **Player choice:** "He'd have liked it fixed." or "Sorry, I didn't know." **June ("liked it fixed"):** Maybe. He'd have pretended not to. **June ("didn't know"):** Don't be. I'd rather have it whole. **June:** Thank you. Both of you.

June leaves. She doesn't return.

##### Step 5: Finish with Dee

> **Dee:** Told you somebody would come. **Dee:** You've got decent hands. I had a few of those jackets on order for the rack, same cut. I'll put one out for you. Yours has your name in it. I stitched it myself, by hand, same as his.

##### Rewards

- 800 Crafting XP on completion, plus the normal XP for each bandana.
- Unlock: **Field jacket**, a new top in the thrift's Top tab, olive with a canvas texture. A hand-stitched name tape above the chest pocket shows the player's own name, drawn on the avatar and in the chat head. It costs the normal thrift price and is visible to everyone after completion.
- Keep the bandana. It's the normal crafted Bandana item, not a story item, so it can be worn, sold or banked like any other.
- Dee's idle line: "June sent a picture. He's wearing it in an old photo, same sleeve."

##### Build notes

- `story.thread`: st 0 to 4.
- Uses the existing needle, thread, rag and bandana items and the Sew window. No sewing machine, mending bags or job rack.
- Story items: `tjacket`, `opatch`, `mjacket`. The mend recipe shows in Sew only at step 3. A destroyed jacket or patch goes back to Dee.
- New NPC `june` in the `thrift` scene, shown only at step 4.
- New look entry `top:'field'`, gated by `story.thread.st===4` in `openLook`. drawAvatar adds a name tape (the player's name in small stitched lettering) when this top is worn.

#### Sanctuary

Sister Ruth keeps St Agnes running on her own. Rats have taken over the churchyard garden, and this morning she found a bloodied rag on the chapel steps. The player clears the rats, buries what's left, gets rid of the rag without being seen, then sits in the pews and learns what Nerve is for. It teaches Melee and Marksmanship basics, burying remains, discretion, and the chapel's Nerve restore and perks.

**Giver:** Sister Ruth (new NPC), sweeping outside St Agnes. **Requirement:** none. **Needs:** any weapon or bare fists, plus work gloves to dig glass bottles out of a trash can.

##### Sister Ruth

She's in her 60s, wearing a grey habit and a cardigan, and she always has a broom. She's calm and direct and doesn't moralise. She appears on the chapel steps from the start, and the tour gains one line when Ray reaches St Agnes: "Sister Ruth looks after the place. Be decent to her."

##### Step 1: Ruth asks

> **Ruth:** Morning. Mind the steps, I haven't finished. **Player:** "Need a hand?" **Ruth:** I might. The garden round the side is full of rats. Bold ones. They've been at the vegetables and now they're coming in under the door. **Ruth:** And there's this. (She lifts the broom. A rag, dark with blood, on the bottom step.) **Ruth:** I don't want to know whose it is. I don't want the police asking me either. This is a place people come when they've nowhere else.

Choice, titled START STORYLINE: SANCTUARY?

- "I'll deal with both."

  > **Ruth:** Rats first. Then the rag. Then come inside and sit a while. You'll need it.
- "Not my business."

  > **Ruth:** No. It rarely is.

**Journal:** Rats have overrun the St Agnes garden, and someone left a bloodied rag on the chapel steps. Sister Ruth wants both gone, quietly.

##### Step 2: Clear the garden

Five story rats spawn in the fenced garden on the east side of the chapel (level 1, like the existing rats). Four are on the ground. The fifth sits on top of the back wall, out of reach (Step 3). They drop rat remains as normal.

> **Ruth (on the first kill, from the steps):** Don't leave them lying there. Bury them by the back wall. The soil's soft.

Burying 3 remains on the soil patch completes the step. Burying anywhere else still gives normal XP but doesn't count.

> You dig a shallow hole by the back wall and cover it over.

After 3:

> The garden's quiet.

**Journal:** Four rats down. One is still sitting on the garden wall.

##### Step 3: The rat on the wall

Clicking the wall rat with a melee weapon or bare fists:

> You can't reach it from here. **Ruth (from the steps):** That one's been sitting up there all week, laughing at me. Throw something at it. **Ruth:** Folks leave bottles in the trash can by the gate. Plenty of those.

This teaches the Marksmanship 1 method: thrown glass bottles. Bottles come from trash cans (Scavenging 1, work gloves). While this step is active, the first search of the can by the chapel gate always gives 3 glass bottles, and later searches use the normal loot. The player wields a bottle in the weapon slot (thrown, range 5, Marksmanship 1) and attacks the rat from the garden. Each throw uses up a bottle, hit or miss.

When the player wields the first bottle:

> **Ruth:** Throw it, don't lob it.

On the kill:

> The bottle catches it square. It drops off the wall into the garden.

Its remains land in the garden and can be buried with the others.

**Journal:** I got the last rat off the wall with a thrown bottle. Now the rag.

##### Step 4: The rag

Clicking the rag on the steps picks it up (story item, "Bloodied rag"). Ruth gives no hint where to put it. Two places work:

| Disposal | How | Chat message |
| --- | --- | --- |
| Canal | Use rag on any water tile | You weight it with a stone and drop it in. It sinks. |
| Dumpster | Use rag on any dumpster | You push it to the bottom, under the bags. |

If the player is carrying the rag when a police car passes within 4 tiles, a one-time warning appears:

> You keep your hands in your pockets until the patrol car is gone.

No penalty. It's flavour that teaches "don't be seen with it" before crime matters.

There's no Drop option. Destroy works like any story item: the rag goes back on the chapel steps and the step stays open.

**Journal:** The rag's gone. Sister Ruth asked me to come inside.

##### Step 5: Sit

Entering the chapel plays the normal pew cutscene, with Ruth sitting in the front pew. It grants no daily XP if the player has already visited today. Then:

> **Ruth:** (Without turning round.) You did something ugly for a good reason today. Small, but ugly. **Ruth:** That weight you're carrying out there is your Nerve. It runs out. When it does, you stop thinking straight. **Ruth:** Sitting here puts it back. You can come every day if you like. I won't ask why. **Ruth:** Open your Nerve book. Pick something you want to be good at. Then go back out there and be careful.

The Nerve tab flashes. The step completes when the player turns on any perk.

> **Ruth (after a perk is on):** Good. That's it, then. **Player choice:** "Whose rag was it?" or "Thank you, Sister." **Ruth ("whose rag"):** I said I didn't want to know. I still don't. Neither should you. **Ruth ("thank you"):** Thank me by coming back in one piece. **Ruth:** Come back tomorrow, and the day after. Now you know why you're sitting, you'll get more out of it.

##### Rewards

- 600 Nerve XP, 300 Melee XP and 300 Marksmanship XP.
- Unlock: **Ruth's blessing**. The first chapel visit each day gives 50% more Nerve XP (Nerve level × 15 instead of × 10). The daily chat line gains: "Sister Ruth nods to you from the front pew." The chapel still restores nerve only, not health.
- After completion, Ruth leaves the steps for good and always sits in the front pew, in every chapel visit. Now and then the visit chat adds her line: "Garden's coming back. The rats haven't."

##### Build notes

- `story.sanct`: st 0 to 4, with `h.bur` (0 to 3).
- New NPC `ruth` on the chapel steps (world) and a seated pose in `chapel` during step 4.
- New fenced garden with a `SOIL` patch east of St Agnes. Story rats spawn only while st===1.
- Item `brag`. Disposal by use-on-WATER or use-on-dumpster; Drop is replaced by Destroy. Use the id bloodrag, since brag is already an existing drop.
- `chapOut`: if `story.sanct.st===4`, daily XP uses Nerve level × 15 instead of × 10.
- Wall rat: a story rat on a blocked wall tile next to the garden. It can only be hit by ranged or thrown attacks; melee clicks give "You can't reach it from here."
- The can by the chapel gate gives 3 `bottle` on its first search while the storyline is on the wall-rat step.
- `chapel` scene: once `story.sanct` is complete, Ruth is drawn in the front pew on every visit, and the world NPC on the steps is hidden.

#### Open decisions

These need Cam's call before anything is built. Everything else above is ready to implement as written.

- [ ] **XP amounts.** Rewards are now 500 to 800 per skill, about two-thirds of one job load. Keep, raise or lower?
- [ ] **New names.** Sister Ruth, June Kowalski, Dee Okafor and Manny Russo (the surnames only appear on letters). Keep or rename?
- [ ] **Sable City gate.** Require all four plus Crook's Assistant, or any three of the five?
- [ ] **Manny at 50%.** That's a permanent 25% raise on every sale. Too strong this early, or fine as the best unlock?
- [ ] **Sanctuary reward.** Ruth's blessing gives 50% more daily chapel Nerve XP. Keep it, or pick a different reward?
- [ ] **Tour lines.** Only Sanctuary adds a tour line (Ray introducing Sister Ruth). The others have their givers explain them, the same as jobs. OK?

---

### The Hole in the Fence walkthrough

Dec 8, 2026 · @Cameron

The storyline runs from Ray's offer to the player reporting back to Ray from the wall in front of Sable City. Mr. Wen's big reveal is the lockpick set he forges in a basement under his kitchen. The yard boss fight closes the first half, the scrappers' camp at the end of Old Sable Road is the finale, and the fence padlocks are the player's first taste of lockpicking.

#### Stages

The storyline has sixteen stages. Each one moves the storyline forward in the Story tab.

1. **Offer.** Crook's Assistant, Ray's Last Route, Behind the Counter, Hand-Stitched and Sanctuary are all complete. Ray offers The Hole in the Fence, whatever the player's levels.
2. **Ray's list.** The player accepts. Ray explains the smoke in the woods, the letter, and every requirement: levels, one hand-in at each job, and each piece of gear with its materials and where to find them. He sends the player to Mr. Wen.
3. **Mr. Wen denies it.** Talking to him before the player is ready gets a flat denial every time.
4. **Mr. Wen remembers.** The player returns with every level, every job hand-in and the full kit. He looks it over, then asks for 3 steel, 2 rubber and 2 leather scrap without saying why.
5. **The lockpick set.** The player hands over the supplies. A cutscene follows him through a trap door in the kitchen floor to a basement forge, where he makes a lockpick set and gives it to the player.
6. **Practice.** Ray sends the player to the junker behind Kwik Stop. Two clean picks of its 4-pin lock prove it wasn't a fluke.
7. **The fence padlock.** Ray tells the player about the padlock on the hole in the fence. The player picks it (5 pins) and earns the first Larceny XP.
8. **The second padlock.** When the first padlock drops, a second one is underneath, and it needs a key. Ray explains that the only key ring hangs on the yard boss's belt.
9. **The yard boss.** The player fights the yard boss and his crew in the rail yard and takes the key ring.
10. **Through the fence.** The key opens the second padlock. Ray says today isn't the day and asks for 10 bobby pins from Lou's barbershop.
11. **Ray comes along.** With 10 bobby pins, Ray walks through the fence with the player and says the cars on the old road could still hold something written to Sable City.
12. **Pop's note.** The player picks the wrecked cars on the old road. One glovebox holds Pop's note with his Sable City address, and Ray knows it's Danny's car.
13. **Ray turns back.** At The Hollows gate Ray's knees give out. He sends the player on alone toward the smoke.
14. **The scrappers' camp.** At the end of the road the scrappers attack in waves. After 2 minutes a man in a gas mask arrives and the player blacks out.
15. **Augie Marsh.** The player wakes in 18 Juniper Court. Augie Marsh dragged them out and walks them to the wall of wreckage in front of Sable City.
16. **Back to Ray.** The player tells Ray about the camp and Augie. Ray keeps Pop's note with his letter, and the storyline is complete.

#### Requirement checks

Mr. Wen only opens up when every line below is met. The gear can be equipped, in the inventory or in the bank.

| Check | Requirement |
| --- | --- |
| Storylines | Crook's Assistant, Ray's Last Route, Behind the Counter, Hand-Stitched and Sanctuary complete |
| Job hand-ins | One hand-in each at: Golden Lantern fish orders, Golden Lantern kitchen, Kwik Stop returns, Manny's scrap runs, Manny's repair bench, Ida's mending |
| Skill levels | Attack 30, Strength 30, Defence 30, Marksmanship 30, Fabrication 34, Crafting 30, Salvage 30, Rummaging 15 |
| Weapon | Brass knuckles |
| Body | Brass plate carrier |
| Head | Brass-plated helmet |
| Legs | Brass leg guards |
| Hands | Marksman's gloves |
| Ranged | Wrist-rocket |
| Ammo | Brass ball bearings, any amount (Ray and Mr. Wen say to bring plenty) |
| Extra supplies (stage 4 only) | 3 steel, 2 rubber, 2 leather scrap |

The jobs need Fishing 20, Cooking 20, Rummaging 20, Salvage 20, Fabrication 20 and Crafting 20 to take, so those come along on the way.

Behind the Counter (0.132): Manny asks for washers for the hinge bolts and a padlock latch for his display case, in place of fishing hooks. The padlock latch is made at Sal's bench from 1 tin (Fabrication 1).

#### Ray's offer

With Crook's Assistant, Ray's Last Route, Behind the Counter, Hand-Stitched and Sanctuary complete, talking to Ray adds a new option: **"You look like something's on your mind."**

> **You:** You look like something's on your mind.
>
> **Ray:** That obvious? Sit down a minute.
>
> **Ray:** Couple nights now I've been up late. Can't sleep, so I watch the street. Past the fence, out in the trees on Old Sable Road, there's smoke. Thin, but it's there. Every night.
>
> **Ray:** Nobody's lived out there in years. But somebody is keeping a fire going.
>
> **Ray:** You remember that last letter. The one addressed to "Pop" in Sable City. I've been carrying it since the road closed. Never figured I'd get the chance.
>
> **Ray:** If somebody can live out there, somebody can get through. And if they can, so can that letter.
>
> **Ray:** I'm too old to walk that road. You're not. Will you hear me out?
>
> **Choices:**
>
> 1. *"I'll hear you out."* → Ray's list
> 2. *"Not right now, Ray."* → **Ray:** Fair enough. The smoke's not going anywhere. Neither am I.

Choosing "Not right now" leaves the option on Ray until the player accepts.

#### Ray's list

Ray walks through everything, one item at a time, then hands over a written copy. The storyline starts when he finishes.

> **Ray:** Here's the thing. That road isn't safe, and I won't send you out there in a hoodie with your fists up.
>
> **Ray:** First, you need to know this town. Work one job for everybody who hires. Mr. Wen's fish orders and his kitchen. Dale's returns at Kwik Stop. Manny's scrap runs and his repair bench. Ida's mending at the Calloway. One hand-in each.
>
> **Ray:** Second, you need to be good. Attack, Strength and Defence 30, and Marksmanship 30, so you can use what you're carrying. Fabrication 34, Crafting 30, Salvage 30 and Rummaging 15, so you can make it.
>
> **Ray:** Third, the gear. I'll go piece by piece.
>
> **Ray:** Brass knuckles. Two brass. There's old brass drainpipe running down the walls in the alley between Rosie's and the Kwik Stop. You'll need Salvage 30 and a hacksaw to cut it.
>
> **Ray:** The hacksaw's the tricky part. You make it at workbench at Sal's, Fabrication 25, from two iron. Iron comes off the rail spikes in the yard, but you need a hacksaw for those too. So your first two iron come off the scrappers in the rail yard. They carry it.
>
> **Ray:** Then you hammer the brass into knuckles on the workbench at Sal's. Fabrication 30. Bring a hammer. Manny sells them.
>
> **Ray:** Armor. Brass all the way. A plate carrier takes five brass, leg guards three. Same bench. Leg guards need Fabrication 33, the carrier 34. You'll want Defence 30 to wear it.
>
> **Ray:** For your head, buy a motorcycle helmet off Manny and rivet three brass plates to it at Sal's. Fabrication 31.
>
> **Ray:** Marksman's gloves. Three leather scraps out of the dumpster behind the Calloway. Rummaging 15 to dig for them, Crafting 15 to sew them. They steady your aim.
>
> **Ray:** A wrist-rocket, for when you'd rather not get close. Two rubber, a copper wire coil and one steel. Rubber's in the Calloway dumpster and the junk pile south of Lucky Pawn.
>
> **Ray:** For the coil, pry two copper out of the electrical boxes in the alley behind the Calloway. Salvage 15 and a crowbar. Twist it into a coil at Sal's bench, Fabrication 15.
>
> **Ray:** Steel comes off the wrecked cars. Salvage 10 and a crowbar. Manny sells crowbars, but he'll want $500 for one. Then sew the whole thing together, Crafting 30.
>
> **Ray:** And ammunition. Brass ball bearings are the best you can make, and only a wrist-rocket can fire them. One brass makes fifteen at Sal's bench, Fabrication 30. Bring as many as you can carry. More than you think.
>
> **Ray:** Same with food. Cook the best fish you can and fill your pockets. Nobody's selling sandwiches out there.
>
> **Ray:** Needles, thread, hammers and helmets are all at Lucky Pawn.
>
> **Ray:** I wrote it all down. Here.
>
> *Ray hands you a folded list.*
>
> **Ray:** When you've got all of it, go see Mr. Wen at the Golden Lantern.
>
> **You:** Mr. Wen? What's he got to do with it?
>
> **Ray:** Before he ever cooked a fish, he made things. Things a lot better than what you'll put together. Don't tell him I said so.
>
> **Ray:** He'll say he doesn't know what you're talking about. He's been saying that for twenty years. Show up ready and see if it jogs his memory.

**Ray's list (item).** Readable at any time, with a tick beside each line the player has met. It can be destroyed and taken from Ray again. Each piece of gear is a heading with the level to make it, then every material with its amount and where it comes from:

```
Storylines
    Crook's Assistant
    Ray's Last Route
    Behind the Counter
    Hand-Stitched
    Sanctuary

One hand-in at each job
    Golden Lantern fish order (Fishing 20)
    Golden Lantern kitchen (Cooking 20)
    Kwik Stop returns (Rummaging 20)
    Manny's scrap runs (Salvage 20)
    Manny's repair bench (Fabrication 20)
    Ida's mending (Crafting 20)

Levels
    Attack 30, Strength 30, Defence 30, Marksmanship 30,
    Fabrication 34, Crafting 30, Salvage 30, Rummaging 15

Brass Knuckles (Fabrication 30, Sal's bench)
    2x Brass – drainpipes in the alley between Rosie's and the Kwik Stop (Salvage 30, hacksaw)
    1x Hammer – Lucky Pawn

Hacksaw (Fabrication 25, Sal's bench)
    2x Iron – off the rail yard scrappers

Brass Plate Carrier (Fabrication 34, Sal's bench)
    5x Brass – same drainpipes

Brass-plated Helmet (Fabrication 31, Sal's bench)
    1x Motorcycle helmet – Lucky Pawn
    3x Brass – same drainpipes

Brass Leg Guards (Fabrication 33, Sal's bench)
    3x Brass – same drainpipes

Marksman's Gloves (Crafting 15)
    3x Leather scrap – Calloway dumpster (Rummaging 15)
    Needle and thread – Lucky Pawn

Wrist-rocket (Crafting 30)
    2x Rubber – Calloway dumpster or the junk pile south of Lucky Pawn
    1x Copper wire coil – see below
    1x Steel – wrecked cars (Salvage 10, crowbar)

Copper Wire Coil (Fabrication 15, Sal's bench)
    2x Copper – electrical boxes behind the Calloway (Salvage 15, crowbar)

Brass Ball Bearings (Fabrication 30, Sal's bench)
    1x Brass makes 15 – bring as many as you can carry
```

#### Talking to Ray again

While the storyline is running, Ray greets the player with one of these, then offers three options.

> **Ray:** Smoke again last night. Same spot.
>
> **Ray:** Letter's still in my coat. Waiting on you.
>
> **Ray:** How's the list coming?

**Options:**

1. *"Go over the list again."* Ray repeats the gear part of his list, item by item, as above.
2. *"What am I missing?"* Ray names only what is not done yet, one line each:
   - **Ray:** You still need a hand-in at Dale's. Kwik Stop returns.
   - **Ray:** Your Salvage isn't there yet. You need 30.
   - **Ray:** No brass knuckles yet. 2 brass from the drainpipes in the alley between Rosie's and the Kwik Stop (Salvage 30, hacksaw). Fabrication 30 at Sal's bench.
   - When nothing is missing: **Ray:** That's everything. Go see Mr. Wen.
3. *"I lost the list."* (only if the player has no list) **Ray:** Lucky I write twice. Here. *Ray hands you another copy.*

#### Mr. Wen denies it

Once the storyline is running, Mr. Wen has a new option: **"Ray sent me."** Until the player meets every requirement, it plays like this.

> **You:** Ray sent me.
>
> **Mr. Wen:** Ray sends many people. For fish.
>
> **You:** He says you used to make things. Before the restaurant.
>
> **Mr. Wen:** I make dumplings. I make soup. You want soup?
>
> **You:** He says you'd know what I need for Old Sable Road.
>
> **Mr. Wen:** *(a long pause)* Nobody goes on that road. I don't know what you are talking about.
>
> **Mr. Wen:** Go. I have orders.

Asking again before the player is ready gets one short line, picked at random:

> **Mr. Wen:** Still don't know what you are talking about.
>
> **Mr. Wen:** Ray is an old man. Old men tell stories.
>
> **Mr. Wen:** You want work, take an order. You want stories, go to Ray.
>
> **Mr. Wen:** *(He looks you over and goes back to his ledger.)* No.

If the player has the full kit but is missing levels or job hand-ins, Mr. Wen gives one extra line:

> **Mr. Wen:** Nice gloves. Doesn't matter. Hands inside are still soft.

If the player has every level and hand-in but is missing gear:

> **Mr. Wen:** You look like someone who could be useful. You don't look ready.

#### Mr. Wen remembers

When every requirement is met, "Ray sent me" plays this instead. He never says what the supplies are for.

> **You:** Ray sent me.
>
> **Mr. Wen:** *(He sets down his pen and looks at you for a long time.)* Show me.
>
> *Mr. Wen walks around you slowly.*
>
> **Mr. Wen:** Knuckles. Brass. Filed clean. Good.
>
> **Mr. Wen:** Plates. Rivets tight. They will stop a knife, maybe two.
>
> **Mr. Wen:** Gloves, helmet, slingshot. Fine. Fine.
>
> **Mr. Wen:** *(He raps a knuckle on your helmet.)* Under this. Still soft. On that road, this is what gets you killed.
>
> **You:** So you do know about the road.
>
> **Mr. Wen:** I know nothing. I remember a little. Different thing.
>
> **Mr. Wen:** Bring me three steel. Two rubber. Two leather scrap.
>
> **You:** What for?
>
> **Mr. Wen:** You ask a lot of questions for someone who wants my help. Bring them. Then we see.

Talking to him again before the supplies arrive:

> **Mr. Wen:** Three steel. Two rubber. Two leather scrap. I don't say it again.

If the player asks where to find them:

> **Mr. Wen:** Steel, the dead cars. Rubber, the dumpster behind the Calloway. Leather, same dumpster. You know this already. Ray wrote you a list.

Ray's list gains a new line at this point: *Mr. Wen wants 3 steel, 2 rubber and 2 leather scrap. He wouldn't say why.*

#### The lockpick set

Handing over the supplies starts a short cutscene in the Golden Lantern kitchen. This is the first time the player learns what Mr. Wen is making, and the first time anyone sees the basement.

**Cutscene, shot by shot**

1. Mr. Wen takes the supplies without a word and walks into the kitchen. The camera follows.
2. He kicks back the rubber mat in front of the stove. Underneath is a wooden trap door with an iron ring.
3. He pulls the ring, lifts the door and climbs down a steep wooden ladder. The camera follows him down.
4. A small brick basement: a forge in the corner, an anvil, tools hung in neat rows on pegboard. Everything is clean. The coals are already warm.
5. Close on the anvil: he heats the steel, draws it thin and files out a row of picks and a tension wrench. Sparks fly.
6. He cuts the rubber into grips for the handles, then stitches the leather scrap into a roll-up case and slides each pick into its own pocket.
7. He ties the roll shut and holds it out. The camera rises back up the ladder as the trap door drops shut.

> **Mr. Wen:** Supplies. Good. Come.
>
> *(The cutscene plays.)*
>
> **Mr. Wen:** Picks. A wrench. Good steel, not the soft junk.
>
> **Mr. Wen:** The rubber is so your hands don't slip. The leather is so they don't rattle in your pocket.
>
> **You:** Where did you learn to do this?
>
> **Mr. Wen:** Sable City. A long time ago. I made these for men who opened doors for the law.
>
> **Mr. Wen:** Then there was no more law. So I made dumplings.
>
> **You:** Does this mean you'll help with the road?
>
> **Mr. Wen:** It means you have picks. Ray can show you what to do with them.
>
> **Mr. Wen:** And you tell nobody about the basement.

*You receive Mr. Wen's lockpick set.*

**Mr. Wen's lockpick set.** A storyline item. It cannot be sold, and if the player destroys it, Mr. Wen makes another and grumbles about it. It only opens storyline locks; everyday Larceny uses the regular tools from the Larceny design. Examine: *A leather roll of hand-filed picks and a tension wrench. Mr. Wen made it in the basement under his kitchen.*

The riot helmet is removed from the game. Any save that holds one loses it on load.

#### Story tab journal

The Story tab entry for The Hole in the Fence reads like this at each stage. Ticked lines stay visible as the entry grows.

| Stage | Journal text |
| --- | --- |
| Not started, storylines unfinished | Finish Crook's Assistant, Ray's Last Route, Behind the Counter, Hand-Stitched and Sanctuary. Someone in town has something on his mind. |
| Not started, ready | Ray has something on his mind. Talk to him by the fountain. |
| Ray's list | Ray has been seeing smoke past the fence at night. He thinks someone is living on Old Sable Road, and wants his last letter carried through. He wrote me a list of everything I need, then told me to see Mr. Wen. *(Below: every line of Ray's list, each ticked when met.)* |
| Mr. Wen denies it | Mr. Wen says he doesn't know what I'm talking about. Ray said to show up ready. |
| Mr. Wen remembers | Mr. Wen finally looked at me properly. He wants 3 steel, 2 rubber and 2 leather scrap. He wouldn't say why. |
| The lockpick set | Mr. Wen made me a lockpick set in a forge in the basement under his kitchen. He says Ray can show me what to do with it. |
| Practice | Ray wants me to pick the lock on the junker behind Kwik Stop twice, to prove it wasn't luck. *(Ticks: 1 of 2, 2 of 2.)* |
| The fence padlock | Ray says the hole in the fence is chained shut with a padlock. That's my door. |
| The second padlock | The first padlock came off, but a second one still holds the chain, and it needs a key. I should tell Ray. |
| The key ring | The yard boss keeps the only key ring on his belt and won't give it up while he's on his feet. Ray says his crew will come if he calls, so I should bring plenty of food. |
| Through the fence | The fence is open. Tell Ray. |
| Today isn't the day | Ray says today isn't the day to explore Old Sable Road. Ray wants me to bring 10 bobby pins. Lou sells them at the barbershop in the Calloway (n/10). |
| Ray comes along | Ray came with me through the fence. Cars were left on the old road where they stopped, and he thinks anything written to Sable City could still be in one. Pick the wrecked cars on the road south of The Hollows and check their gloveboxes. |
| Pop's note | Pop's note was in the glovebox of Danny's car. It has Pop's address in Sable City. Ray says the smoke is up past The Hollows. |
| Ray turns back | Ray's knees gave out on the hill up to The Hollows, and he turned back. Follow the smoke to the end of Old Sable Road. |
| The scrappers' camp | Scrappers have a camp at the end of the road, too many to fight. I woke up in 18 Juniper Court. A man named Augie Marsh dragged me out. |
| The wall | Augie showed me the wall of wreckage in front of Sable City. He says there is another way in, but not for clean hands. I should tell Ray. |
| Complete | Ray put Pop's note with his letter. It has a street number now. It waits a little longer. Augie will be at the wall. |

#### Practice on the junker

With the lockpick set in hand, Ray sends the player to the old sedan behind Kwik Stop. Until then the sedan has no Pick-lock option at all.

> **Ray:** Mr. Wen made you something. Good. Now you learn to use it before you need it.
>
> **Ray:** There's a junker behind Kwik Stop. Dale's old car, no plates, nobody's coming back for it. He said anyone can have it.
>
> **Ray:** Pick the door. Then do it again, so we both know it wasn't luck.

**The lock.** The side-view lock screen with 4 pins and no tension bar. Tries are unlimited. A missed pin drops every set pin. After each clean pick, chat shows *1 of 2 clean picks*, then *2 of 2*.

**Journal line:** *Ray wants me to pick the lock on the junker behind Kwik Stop twice, to prove it wasn't luck.*

#### The fence padlock

After two clean picks, talking to Ray opens the next step. He only mentions one padlock.

> **Ray:** Twice. Good. Your hands are steadier than mine ever were.
>
> **Ray:** The hole in the fence, up past the rail yard. Somebody chained it shut and hung a padlock on it. That's your door.

**The lock.** The same lock screen with 5 pins and no tension bar. Tries are unlimited, and a missed pin drops every set pin. Picking it gives the player's first Larceny XP.

#### The second padlock

When the first padlock drops, the chain doesn't. A second padlock was hanging underneath it, and its keyway is cut for a key, not a pick.

*The first padlock falls into the grass. A second padlock still holds the chain. This one needs a key.*

The player goes back to Ray, who explains the key ring.

#### The yard boss's key ring

This is where the storyline sends the player into the rail yard to face the yard boss.

**How it's said.** Marlowe is a quiet town and everyone wants to keep it that way. Nobody ever tells the player to hurt or kill the yard boss. Ray only lays out the facts: the boss never lets go of the key ring, his crew is loyal, and the player should bring plenty of food. The player works out the rest.

> **Ray:** There's one set of keys for that yard. The yard boss keeps them on a ring on his belt. Day and night. Never takes it off.
>
> **You:** So I ask him for them?
>
> **Ray:** I wouldn't bother asking, he's not going to just hand them over. At least while he's on his feet.
>
> **Ray:** *(He looks back toward the fountain.)* Marlowe is a quiet town, don't go telling anyone you heard that from me.
>
> **Ray:** Some men only let go of a thing when they're too tired to hold it. Whatever happens in that yard stays in that yard.
>
> **Ray:** One more thing. Those scrappers of his are loyal. If he calls, they come running. All of them.
>
> **Ray:** So bring food. The best you can cook, as much as you can carry. More than you think you'll need.

Asking Ray again while this stage is open gets one short line, picked at random:

> **Ray:** Ring's still on his belt, I'd bet.
>
> **Ray:** You eat before you go in there?
>
> **Ray:** I don't want to know how. Just bring me the keys.

**Journal line:** *The yard boss keeps the only key ring on his belt and won't give it up while he's on his feet. Ray says his crew will come if he calls, so I should bring plenty of food.*

**The fight.** At 25% health the fight stops and a short cutscene plays: the yard boss blows a whistle and his scrappers come running. The scrappers attack one after another until all of them are down, then the player finishes the yard boss's last 25%. He drops the key ring. Cutscene style: option A (cinematic). The bars slide in, the camera pushes in on the whistle, there's a wide shot of the crew running in, then the bars lift and a "Yard crew 1 / 3" counter shows. The scrappers must path around the shipping container and never walk or stand inside it (one did in the mockup).

**Through the fence:** the yard boss's key opens the second padlock. The chain drops, and the player walks out onto Old Sable Road. Ray then says today isn't the day and asks for 10 bobby pins.

#### Decisions

- **Ray's list:** a readable item, as written above.
- **Gear check:** Mr. Wen only looks. The player keeps everything.
- **Ray's tour:** no new stop. Ray's own offer introduces the storyline.
- **Mr. Wen's reveal:** the lockpick set, made in a basement forge under a trap door in the kitchen. The riot helmet is removed from the game; the brass-plated helmet is the head piece on Ray's list.
- **Lockpick set:** a storyline item the player keeps. It only opens storyline locks.
- **Lock order:** the practice car and the fence padlock come before the yard boss. The second padlock is a surprise, and the boss fight ends the first half. The scrappers' camp is the finale.
- **Locks:** practice car 4 pins, fence padlock 5 pins. Both allow unlimited tries, and a missed pin resets every pin.
- **Larceny:** the fence padlock gives the first Larceny XP, 75 of it. Players who picked it before 0.132 get the 75 when they log in.
- **Reward:** 1 story point, 500 Larceny XP and 1,500 XP each to Attack, Strength, Defence and Marksmanship when Ray hears about the wall. Old Sable Road stays open.

#### After the fence

Built in 0.132. The storyline ends when the player reports back to Ray from the wall in front of Sable City.

1. **Ten bobby pins.** With 10 bobby pins from Lou's barbershop, the player tells Ray. Ray buttons his coat, pats the letter in his pocket and comes along, "as far as these knees will take me." He walks behind the player, and the Ray by the fountain is gone while he does.
2. **Through the fence.** On the first steps past the fence Ray says cars were left on the old road where they stopped, and anything written to Sable City could still be in one. Pick the doors, then check the door pockets and gloveboxes.
3. **The wrecked cars.** The six Larceny wrecks on the old road south of The Hollows (driver's door Larceny 1, bobby pins). Pop's note is in one glovebox, picked at random once per player and saved. The other gloveboxes hold small things to read: a county road map, a ROAD TRIP 2 cassette, an unpaid Sable City parking ticket, a gas receipt, a child's drawing of a dog, a St Columba's bulletin. Heading into The Hollows before the note gets Ray's "Not yet. The cars first."
4. **Pop's note.** A readable storyline item: *Danny. I am on Wren Street now, number 214, the top floor over the bakery. Come by when you are done out there. I will leave the light on. Pop.* Ray knows the car is Danny's. His letter never had a street number, so now it can get where it's going.
5. **Ray turns back.** At The Hollows gate Ray's knees give out in a short cutscene. He sends the player on to find out who keeps the fire going, then walks back toward the fence and fades out.
6. **The scrappers' camp.** At the very end of the road, against the wreckage wall: two wrecked cars and pallets pushed across the road with a gap to walk through, blue tarp tents with bedrolls, two fire barrels (the smoke Ray sees), a scrap pile. Walking in starts a cutscene, then level 28 scrappers attack in waves.
7. **The man in the gas mask.** After 2 minutes of fighting, a big man in red coveralls and a gas mask pushes through with a crowbar. He never misses, hits 7 to 10 every tick and can't be killed. The defeat is scripted, and the player keeps every item. Backing off out of the camp resets the fight.
8. **The blackout.** The player drops straight to the knees, kneels for a second, then collapses forward. The screen fades to black and holds for 5 seconds. Then a first-person wake-up: lying on the floor of 18 Juniper Court looking up into a corner of the room, eyes blurring open, a candle on the floor, Augie's feathered shadow on the left of the wall and ceiling, sitting at a desk writing with his back turned.
9. **Augie Marsh.** Not seen anywhere before the wake-up. Gray flannel shirt, beanie, full beard. He dragged the player out of the camp, was Danny's best friend, was in the car with Danny the night the road closed (he says nothing more about it), found Pop's note in the player's pockets and knows Pop.
10. **The wall.** Augie walks the player down to the wreckage wall. The camp is empty: the scrappers are gone for good and the fire barrels are cold. "There's another way in. But it isn't for clean hands." Augie waits at the wall from then on.
11. **Back to Ray.** The player tells Ray about the camp and Augie. Ray sits down on the fountain, remembers Augie as the skinny kid on the back of Danny's bike, and keeps Pop's note with his letter: "It's waited twenty years. It can wait a little longer."

**Rewards:** 1 story point, 500 Larceny XP, and 1,500 XP each to Attack, Strength, Defence and Marksmanship. Old Sable Road stays open, and the world map shows it from the moment Ray walks the player through.

**Every death** now plays the same fall: straight to the knees, a second kneeling, then forward. Settings has "Testing: play the blackout scene" to watch the fall, the black hold and the wake-up without changing a save.

**Augie's next storyline.** Augie waits at the debris wall from then on, and his storyline shows the player the other way into Sable City (route to be decided). Like Mr. Wen, talking to him names what the player is still missing. Requirements:

- Larceny 30
- Nerve 30
- Every Old Sable Road house broken into at least once (ticked off house by house)
- At least one job completed at the crematorium

**Still open:** the other way into Sable City (ideas: the old rail tunnel from Marlowe's rail yard, the storm drains, the river). The crematorium is planned as a Nerve job in Marlowe, location to be decided; one completed job there is one of Augie's requirements.

---

### Road to Sable City design

Dec 8, 2026 · @Cameron

#### Decisions so far

The road is one winding route east from Marlowe to Sable City. It passes three neighborhoods that get wealthier the closer you get to the city. It's built as an extension of the Marlowe map, but past the fence it's no longer Marlowe: it's always night, and the area name changes.

- **Layout:** A, pocket neighborhoods. Each house sits off a short overgrown spur from the main road and is reached by a winding path through the growth.
- **Houses:** 8 for the first pass. They're spread across the three neighborhoods, and all can be entered.
- **Future skills:** Burglary and Lockpicking will be trained here. For now every house is empty, with nothing to steal and nothing locked.
- **Inside:** abandoned but explorable, with set dressing to examine such as furniture under sheets and photos. There's nothing to search for loot yet.
- **Danger:** none. No enemies, no NPCs. The road is meant to feel eerie, not threatening.
- **Light:** moonlight, fireflies and a few warm spots only. There's no flashlight or lantern, because a light would draw attention.
- **Entrance:** a hole in the fence in Marlowe's northeast corner. The jersey barriers stay up. Ray sends you through once you've met a set of Marlowe requirements and are ready with armor, weapons and food. The storyline itself isn't written yet.
- **Themes:** 1A The Hollows, 2B foursquares under the trees, 3A Larkspur Heights.
- **Light:** L2 dusk walk, M1 and M2 combined, warm spots W2, W3, W4 and W5, fireflies F2 and F3 combined, and H1 and H2 for houses.
- **Houses:** 1c, 2c, 3a, 4c with the window candle, 5a and 5c combined, 6a plus a sittable collapsed church, 7b with the streetlamp, and 8c. No tying details yet.
- **Map:** grow the map east as far as the road needs.
- **Fence hole:** open for now, for testing only. It gets locked behind Ray's Sable City storyline later.
- **End of the road:** another huge debris blockage in front of Sable City, so the city can't be entered yet.
- **Area name:** Old Sable Road. The neighborhoods also show their own names as you enter: The Hollows, then the foursquare street, then Larkspur Heights.
- **The collapsed church:** both a cutscene and a reward. You sit in the moonlit ruin like at St Agnes, nerve is restored, and the first visit each day gives Nerve XP.

#### Neighborhood themes

The road has three stops: poor near Marlowe, working-class in the middle, and old money near Sable City. Pick one option per neighborhood, or mix them. Each one names what you'd see along the road and what makes it feel abandoned.

##### Neighborhood 1: nearest Marlowe, poorest (3 houses)

**1A. The Hollows: dead tract suburb.** Small 1950s single-story houses, all the same design, with collapsed carports. Lawns have grown into chest-high weeds, and chain-link fences sag under vines. Cars sit on blocks with trees growing through the engine bays. Kids' bikes rust in the driveways. Feeling: a family neighborhood that emptied out overnight.

**1B. Creekside trailer lots.** Mobile homes on cinder blocks along a stagnant creek, with skirting torn off and blue tarps over the roofs. Plastic lawn chairs and a grill are tipped over in the mud, and cattails and willows choke the paths. Feeling: the poorest edge of town, swallowed first.

**1C. Rail-side shacks.** Shotgun houses lined up along the same rail spur that runs through Marlowe's scrap yard. There are porches you could fall through, laundry lines still strung, and a rusted boxcar abandoned on the siding. Feeling: it ties the road to Marlowe's rail yard and hints the trains once ran to Sable.

&#91;image: Night sketches of 1A, 1B and 1C\]

##### Neighborhood 2: middle of the road, working-class (3 houses)

**2A. Mill Row.** Narrow brick row houses for a shut-down textile mill. Its smokestack stands on the skyline. There are stoops, coal chutes, and alleys blocked by fallen fire escapes. Fog sits in the low street. Feeling: a whole town that worked one job, and the job is gone.

**2B. Two-story foursquares.** Boxy houses with deep porches on a tree-lined street, where the trees have grown together overhead into a dark tunnel. There's a church with its steeple collapsed onto the lawn, and a corner store with its windows punched out. Feeling: a real neighborhood with a center, now a shell.

**2C. Duplexes and a laundromat.** Split-level duplexes around a small plaza with a dead laundromat and a dry fountain. Signs are still up, and the noticeboard is papered with missing-person flyers. Feeling: the most "lived in" stop, and the most unsettling.

&#91;image: Night sketches of 2A, 2B and 2C\]

##### Neighborhood 3: nearest Sable City, wealthy (2 houses)

**3A. Larkspur Heights: Victorians.** Big painted-lady houses behind rusted iron gates. Turrets, wraparound porches, a carriage house, and gardens gone wild into thorn hedges with a dead fountain. Feeling: old money that left in a hurry.

**3B. Mid-century hillside estates.** Long glass-walled modern houses on terraces with drained pools full of leaves. Ivy covers the concrete, and a three-car garage holds one covered car. Feeling: newer money, more exposed, lots of glass to see through.

**3C. A gated enclave.** A short private loop behind a guard booth with the gate arm snapped off. Brick colonial houses with columns, dead hedges trimmed into shapes, and security signs on every lawn. Feeling: the people who could afford to leave first.

&#91;image: Night sketches of 3A, 3B and 3C\]

**Chosen:** 1A (The Hollows, dead tract suburb), 2B (foursquares under the trees) and 3A (Larkspur Heights Victorians). The road goes from a poor suburb, to a working-class street with a center, to old money near Sable City.

#### Darkness and light

The road has no light you carry, so the darkness has to be readable without one. Paths should always be just visible, and anything you can enter should catch a little light. Pick one option in each group.

##### Crossing the fence

**L1. Hard cut.** Squeezing through the fence fades the screen to black, and you come out on the other side in full night. It's dramatic and clear, and it works like entering a building.

**L2. Dusk walk.** The first 6 to 8 tiles past the fence slowly darken from Marlowe daylight to night as you walk. It feels seamless and makes the road feel far from town.

**L3. Fog bank.** A wall of low fog sits just past the fence. Walking through it, the day drains out and you come out into night. It's the most atmospheric, and the fog also hides the road from Marlowe.

&#91;image: Sketches of L1, L2 and L3\]

##### The moon

**M1. Flat blue night.** The whole area is tinted dark blue-grey and evenly lit, with no moon in the sky. It's the simplest to read on a phone.

**M2. Moon with cast shadows.** A pale moon low in the sky, with buildings and trees casting long soft shadows across the road. Open ground is lighter and under trees is near black. It looks the best, and paths stay readable because they're open ground.

**M3. Moon through clouds.** Same as M2, but slow clouds drift across. Every 30 to 60 seconds the area dims for a few seconds, then the moon comes back. It's the eeriest, but those dim moments will be hard to see in on a phone.

&#91;image: Sketches of M1, M2 and M3\]

##### Warm spots (3 to 5 on the road)

Pick any you like:

- **W1. The porch light.** One house in the poor neighborhood still has a working porch light, a yellow bulb buzzing with moths. Nobody's home.
- **W2. Squatter's barrel.** A burn barrel with embers still glowing under a bridge or overpass. Whoever lit it is gone.
- **W3. The window candle.** A candle flickering in an upstairs window of the second neighborhood. When you go inside it's out and the wax is cold.
- **W4. Streetlamp that works.** The one working streetlamp on the whole road, flickering, at the turn into the wealthy neighborhood.
- **W5. Sable City glow.** An orange haze on the eastern horizon that grows brighter the closer you get. It's always visible, so it doubles as a compass.
- **W6. TV glow.** Blue light flickering from a living room window in the wealthy neighborhood. Inside, an old TV shows static and there's no power cord.

&#91;image: Sketches of warm spots W1 to W6\]

##### Fireflies

**F1. Path markers.** Fireflies gather thickest over the walkable paths through the growth, so they quietly show the way to each house.

**F2. Ambient only.** Fireflies drift randomly in the overgrown areas for atmosphere, without marking anything.

**F3. They scatter.** Like F1, but they scatter and dim when you walk close, then drift back. It's a small touch that makes you feel watched.

&#91;image: Sketches of F1, F2 and F3\]

##### Houses at night

**H1. Moonlit doorways.** The door of every house you can enter gets a faint pale edge of moonlight, so you can always find the way in.

**H2. Inside is darker.** House interiors are lit only by moonlight coming through the windows, in sharp pale rectangles on the floor. Rooms without windows are almost black but still walkable.

&#91;image: Sketches of H1 and H2\]

**Chosen:**

- **Crossing:** L2, a dusk walk. The first stretch past the fence darkens from day to night as you walk.
- **Moon:** M1 and M2 combined. The whole area has the flat blue-grey night tint so it stays readable, plus a moon that casts long soft shadows from buildings and trees.
- **Warm spots:** W2 (squatter's barrel), W3 (window candle), W4 (the one working streetlamp) and W5 (Sable City glow on the horizon).
- **Fireflies:** F2 and F3 combined. They drift through the overgrowth for atmosphere and scatter and dim when you walk close.
- **Houses:** H1 and H2. Doorways have a faint moonlit edge outside, and inside, light comes only from the windows.

#### Example houses

Each house gets 2 or 3 options. Interiors are small (one to four rooms) and get bigger as the road gets richer. Each house has one way in for now. Later, Burglary and Lockpicking can add locked doors, windows to climb through and things to steal. The set dressing listed can be examined but has no use yet. Houses 1 to 3 are in The Hollows, 4 to 6 on the foursquare street, and 7 and 8 in Larkspur Heights.

##### Neighborhood 1: The Hollows

**House 1: the first house past the fence, on the main road**

- **1a. The carport house.** A collapsed carport lies across the driveway, and the path ducks under it to the side kitchen door. Inside: two rooms, a TV tray with a dinner still on it, a recliner, and a wall clock stopped on the date.
- **1b. The car-tree house.** The car on blocks in the yard has a tree growing through the engine bay, and the front door hangs open. Inside: shag carpet, a couch with the springs out, and the phone off the hook.
- **1c. The fallen-fence house.** The chain-link fence is buried in vines and the gate is rusted shut, so the path goes through a gap where the fence has fallen. Inside: a kitchen with cereal boxes on the counter and kids' height marks on the doorframe.

&#91;image: House 1 options\]

**House 2: down the overgrown spur**

- **2a. The kid's room.** A rusted bike in the driveway. Inside: a bedroom with stars painted on the ceiling, a small bed, and crayon drawings taped to the wall of a boy and a man labeled "Pop".
- **2b. The pool house.** An aboveground pool of black water in the backyard, and the path squeezes past it to a sliding glass door. Inside: wet carpet, pool toys and towels still on their hooks.
- **2c. The garage workshop.** You go in through the garage. Tools still hang on the pegboard and a half-built bike sits on the bench. A door leads into a dark hallway.

&#91;image: House 2 options\]

**House 3: the last house before the street bends**

- **3a. The squatter's house.** The fire barrel (W2) smolders in the backyard. Inside: bedrolls, empty cans and a wall of tally marks.
- **3b. The barricaded house.** The front door is blocked from inside, and you get in through a broken back window. Inside: furniture is stacked against the front door, as if someone was hiding.
- **3c. The packed car.** A station wagon in the driveway is loaded to the roof with suitcases, and it never left. Inside: an almost empty house with one open suitcase on the bed.

&#91;image: House 3 options\]

##### Neighborhood 2: the foursquares under the trees

**House 4: on the main street, under the tree tunnel**

- **4a. The candle house.** A two-story foursquare with the candle in the upstairs window (W3). Inside, the stairs are half collapsed but you can climb them, and the candle at the top is cold, with a chair facing the window.
- **4b. The corner store.** The neighborhood's store, with the owner's rooms behind it. Shelves are empty and the register drawer is open. Behind the counter is a kitchen and a cot.
- **4c. The porch-swing house.** A deep porch with the swing still moving slightly. Inside: a front hall with coats on hooks and a pile of mail under the slot, all postmarked the same week.

&#91;image: House 4 options\]

**House 5: down a side path off the main street**

- **5a. The sheeted house.** Every piece of furniture is under dust sheets, and the family photos on the mantel are turned to face the wall.
- **5b. The nursery.** A crib, a rocking chair, and a music box on the windowsill. Examining it says it still has some wind left in it.
- **5c. The tree-through house.** An old oak has grown through the porch roof into the front room, and you go in past its roots. Inside: a living room built around the trunk, with leaves on the floor.

&#91;image: House 5 options\]

**House 6: beside the church with the fallen steeple**

- **6a. The parsonage.** The pastor's house next to the church. Inside: a study with sermon notes on the desk, the last one about leaving, and the church bell lying in the front yard.
- **6b. The piano parlor.** A piano with missing keys, a gramophone, and a fallen chandelier in the middle of the floor.
- **6c. The boarding house.** Many small rooms, each with a single bed, and a sign-in book at the front desk with the last entry dated the same week.

&#91;image: House 6 options\]

##### Neighborhood 3: Larkspur Heights

**House 7: the first Victorian**

- **7a. The dining hall house.** It stands just past the one working streetlamp (W4), at the turn into Larkspur Heights. Inside: four rooms, a sitting room with high-backed chairs, a dining table set for twelve, and a grand staircase blocked by fallen beams.
- **7b. The greenhouse house.** You get in through a glass greenhouse on the side, where the vines have taken over and burst through the panes. Inside: a library with toppled shelves and books swollen from damp.
- **7c. The servants' entrance.** The front gate is chained, so the path winds round to the kitchen door. Inside: a big kitchen, a servants' bell board, and a dumbwaiter.

&#91;image: House 7 options\]

**House 8: the mansion at the end of the road, closest to Sable City**

- **8a. The mill owner's mansion.** The biggest house, with a turret. Inside: an entrance hall, a study with a painted portrait slashed across the face, and a safe in the wall with its door hanging open, already empty. From here, the road continues to the Sable City gate.
- **8b. The packed-up mansion.** Crates and trunks are stacked in every room, all labeled for Sable City, and none of them ever shipped.
- **8c. The watched house.** The tallest house, looking out over the city. The turret room has a telescope pointed at Sable City and a desk covered in notes about the city lights.

&#91;image: House 8 options\]

##### Tying details across the houses (optional)

Not used for now, kept here for later. A few repeating details could hint at what happened without spelling it out:

- **The stopped date.** Every calendar and clock stopped on the same date, the week the roads closed. It matches Ray's letter.
- **The letter's sender.** One house turns out to be where Ray's letter came from. It could be house 2a, the kid's room with the "Pop" drawings, so the son who wrote to his father in Sable City grew up here.
- **Turned photos.** Photos are turned to face the wall in more than one house.

**Chosen houses:**

1. **1c, the fallen-fence house.** You get in through the gap where the vine-covered chain-link has fallen.
2. **2c, the garage workshop.** You go in through the garage, past the pegboard and the half-built bike.
3. **3a, the squatter's house,** with the fire barrel (W2) in the backyard.
4. **4c, the porch-swing house, with the window candle (W3) upstairs.** Inside are the coats on hooks and the mail pile, and the stairs lead up to the cold candle and the chair facing the window.
5. **5a and 5c combined.** The oak grows through the porch roof into the front room, and the furniture around the trunk is under dust sheets, with the photos turned to face the wall.
6. **6a, the parsonage, plus the collapsed church.** The church next door can be entered, and you can sit in it like St Agnes. It's overgrown and half destroyed but still beautiful: moonlight comes through the surviving stained glass, dust hangs in the light, vines climb the pews and the steeple lies across the lawn outside.
7. **7b, the greenhouse house, with the lone streetlamp (W4)** standing at the turn just before it.
8. **8c, the watched house,** with the telescope in the turret pointed at the Sable City glow.

The tying details below are not used for now.

#### Questions left before building

- [x] **Theme picks:** one option for each neighborhood (1A to 1C, 2A to 2C, 3A to 3C).
- [x] **Light picks:** one each from L, M, F and H, plus any warm spots from W.
- [x] **House picks:** one option per house, plus whether to use the tying details.
- [x] **Map size:** the road needs roughly 40 to 60 tiles of new map east of Marlowe to feel long and winding. OK to grow the map that much, or keep it tighter for the first 8 houses?
- [x] **Before the storyline exists:** should the fence hole be blocked for now, or open so you can test the road?
- [x] **The end of the road:** stop at a shut Sable City gate, or fade out into fog with the city glow ahead?
- [x] **Area name:** what the road is called on screen when you cross, such as "The Old Road", "Sable Road" or "The Hollows".
- [x] **Sitting in the collapsed church:** a mood-only cutscene, or a reward like St Agnes (restore nerve, daily Nerve XP)?

#### Hole in the Fence quest (on hold)

Parked for later. Three versions to mix and match. Fixed points from Cam: all beginner storylines plus one shift of every job to start; level 20 gear (weapons, armor, food, anything else needed); Mr. Wen is secretly skilled at crafting and fabricating weapons and armor; the quest introduces Lockpicking and Burglary, with a padlocked hole in the fence, breaking into a house and cracking a safe or lockbox.

##### Chosen opening (decided)

The quest opens through Ray, follows Option 1's letter, and uses Option 2's smoke in the woods as the hook.

1. **Unlock:** once all starter storylines are done, Ray offers a new storyline, The Hole in the Fence. He offers it even if the player's levels are too low.
2. **Ray's pitch:** he has been seeing smoke in the woods past the fence late at night and thinks someone is out there. That is his chance to finally deliver his last letter.
3. **Ray's list:** he spells out the levels required and every material needed to make the quest gear. He tells the player to equip themselves for the journey and to go talk to Mr. Wen.
4. **Mr. Wen denies it:** he claims not to know what the player is talking about.
5. **Memory refreshed:** once the player meets the level requirements and comes back with everything Ray listed, Mr. Wen opens up.

###### Requirements to finish Ray's list

The bar is level 30 gear. The player makes the gear themselves, then brings it to Mr. Wen along with extra materials for one piece only his forge can make.

- All starter storylines complete.
- One shift worked at each of the six jobs: Golden Lantern fish orders (Fishing 20), Golden Lantern kitchen (Cooking 20), Kwik Stop returns (Rummaging 20), Manny's scrap runs (Salvage 20), Manny's repair bench (Fabrication 20), Ida's mending (Crafting 20).
- The skill levels needed to make all the gear (table below): Fabrication 30, Crafting 30, Salvage 30, Rummaging 30.

| Gear | Made with | Materials | Gathered with |
| --- | --- | --- | --- |
| Brass knuckles | Fabrication 30 | 2 brass | Salvage 30, hacksaw (Fabrication 25, 2 iron) |
| Padded jacket | Crafting 30 | 2 canvas, 2 cloth, 1 thread | Rummaging 30 (rail yard container), Rummaging 10 (dumpsters) |
| Wrist-rocket | Crafting 30 | 2 rubber, 1 copper wire coil, 1 steel, 1 thread | Rummaging 15, Fabrication 15 coil from 2 copper (Salvage 15), Salvage 10 steel |
| Ski mask | Crafting 20 | 2 cloth, 1 thread | Rummaging 10 |
| Leather gloves | Crafting 15 | 3 leather scrap, 1 thread | Rummaging 15 (Calloway dumpster) |
| Steel nuts | Fabrication 10 | 1 steel per 15 nuts | Salvage 10, crowbar |

- **Wearing levels:** Melee 30 and Marksmanship 30 are required too, since Ray tells the player to equip themselves.
- **Supplies:** not a hard requirement. Ray and Mr. Wen tell the player to bring plenty of the best ammo they can make and as much good food as they can carry.
- **One shift:** one hand-in at each job counts.

* **Mr. Wen's forged piece:** a riot helmet. An old police riot helmet with a cracked visor, relined and fitted with a steel brow plate at his forge. Head slot, Melee 30 to wear. Proposed extra materials: 3 steel, 2 rubber, 2 leather scrap. Proposed stats: +9 defence (the ski mask gives +4).

##### Option 1: Ray's last letter

- **Start:** after all five beginner storylines and one shift of every job, Ray asks for help getting his last letter (from Return to Sender) to the man in Sable City. The only way is Old Sable Road. Story tab checklist shows what's missing.
- **Gear wall:** Ray won't send you without a level 20 weapon, level 20 armor and road food. Nobody in Marlowe sells that.
- **Wen reveal:** a hint (maker's mark, Manny noticing a re-sharpened blade, or Ray: "the cook at the Lantern didn't always cook") leads to Wen. He denies it until your history with him wins him over, then shows a hidden forge behind the freezer (cinematic). He made weapons and armor in Sable City before it fell. You bring materials from your jobs (salvage scrap, mended cloth and leather, fish or cash); he forges your level 20 kit and packs food. His forge could become the place to train Fabricating higher.
- **Help from others (optional):** Dee mends Ray's old mailbag, Sister Ruth gives a medal that steadies nerve, Dale gives an old road map.
- **Padlock:** the hole is a chained gate with a padlock. Ray gives you his old lockpick set from his post office days. Picking it is the Lockpicking tutorial; the gate stays open after.
- **Trail (optional):** a one-time fight, such as feral dogs around level 20, or nerve pressure in the dark instead.
- **Burglary intro:** the son who wrote the letter grew up at 12 Juniper Court (the height marks). Pick the back door, search drawers and cupboards (first Burglary), crack a lockbox for a photo and the father's Sable City address.
- **Ending:** Sable City is blocked at the wreckage. Halloran House notes hint at another way in (a storm drain). Report back to Ray; the letter waits.
- **Rewards:** permanent fence route, Lockpicking and Burglary unlocked, doubled quest XP, Ray's mail carrier cap, Wen's forge.

##### Option 2: Two Letters

- **Twist:** the road isn't empty. The son who wrote Ray's letter has been living out there: he keeps the fire barrel burning, lights the upstairs candle at 41 Parish Row, scratched the tally marks, and wrote the Halloran turret notes while watching for his father's signal lamp in Sable City.
- **Start:** Ray sees smoke past the fence at night. He gives you his lockpick set. Lockpicking starts in Marlowe on old blue collection mailboxes (level 1 training spot, sometimes a stray undelivered letter).
- **Padlock you can't pick:** the fence gap is chained with a hand-forged padlock stamped with a lantern, the same mark as the Golden Lantern sign. Manny recognizes it.
- **Wen:** confronted with the mark, he shows his forge. He chained the fence years ago to stop the son going out on the road; the son left anyway. He forges your level 20 kit from your materials, won't give the key, but tells you the lock's one weakness so you can pick it.
- **Fight:** the yard scrappers (level 20, Yard Boss level 30 nearby) jump you at the gate, thinking you opened their way out.
- **Burglary intro:** 12 Juniper Court is the son's childhood home. Pick the back door, search, crack a tin cash box under the floor: his journal and a photo with his father.
- **The signal:** tally marks are days waited, the candle is his signal, the turret notes record his father's answering lamp. The last column is empty; the light stopped.
- **Wreckage:** a storm drain under the wreckage, grate pried open from this side. He went through. Too flooded or collapsed to follow yet.
- **Ending:** Ray: "Then there are two letters now. His, and the one I'll write telling his father he's coming." The candle and barrel go out after the quest.
- **Rewards:** permanent gate, Lockpicking and Burglary unlocked, mailbox training spot in Marlowe, Wen's forge, Ray's cap, doubled quest XP.

##### Option 3: Paper Houses

- **Twist:** the mayor is quietly buying deeds to the abandoned Old Sable Road houses for pocket change, betting on the road to Sable City reopening. The Yard Boss and his scrappers hold a padlocked gate for him and strip the houses at night. No Ray letter in this version.
- **Start:** Dee was offered $50 for her late mother's house past the fence. June got an offer, someone asked Sister Ruth who owns St Columba's, and Wen went quiet.
- **Investigation:** tail the mayor's aide at night to the scrap yard gate. Manny teaches lockpicking on a practice padlock in his back room (pays off Brass Tacks).
- **Burglary intro in Marlowe:** pick Town Hall's back office door at night, search cabinets and drawers, crack the mayor's office safe: a ledger of every deed, who was cheated, and his buyer in Sable City. The gate key is on the Yard Boss.
- **Wen:** his family's old house is the one with the oak through the porch, and he got an offer too. He shows his forge and makes your level 20 gear from your materials.
- **Take the gate:** fight the scrappers and the Yard Boss for the key (Melee), or sneak in while they sleep and pick the padlock (Lockpicking).
- **On the road:** SOLD is spray-painted on some doors. Use the ledger to break into each family's house before the crew strips it, recovering papers and keepsakes. A strongbox under a Hollows floor holds the original deed the mayor needs most.
- **Choice:** return everything (reputation and better treatment from Dee, June, Ruth and Wen), sell the deeds to the buyer (big payout), or blackmail the mayor (weekly cut, permanent enemy).
- **Rewards:** permanent gate, Lockpicking and Burglary unlocked, Wen's forge, doubled quest XP, plus a payoff tied to your choice.

##### Option review

Option 2 (Two Letters) has the strongest story and makes the most of what is already built on Old Sable Road. Option 1 (Ray's last letter) is the safest and smallest build. Option 3 (Paper Houses) is the most ambitious, but it needs the most new content and drifts away from Ray.

| Option | Story hook | Uses what is already built | Wen reveal | Lockpicking and Burglary intro | New content to build | Biggest risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Ray's last letter | Solid, personal, predictable | Some: Juniper Court height marks, Halloran notes | A hint chain, then his forge | Clean: Ray's picks on the padlock, then one house | Small | Feels like a fetch quest |
| 2. Two Letters | Strongest: the road has a secret, and Wen has a stake in it | Most: the fire barrel, the candle, the tally marks, the turret notes and Juniper Court all pay off | Best: his own padlock gives him away | Clean, plus a Lockpicking spot in Marlowe | Medium | The son is never seen, so the payoff rests on notes and props |
| 3. Paper Houses | Big, political, with branching endings | Little: needs a Town Hall, a mayor, an aide and SOLD doors | Weakest: a deed offer, then the forge | Richest: practice lock, office break-in, safe, house break-ins | Large | Tone and scope: a cartoon villain risk, and lasting branches to maintain |

One thing affects every option: level 20 gear already exists. Players can make a rebar club (Fabrication 20), a leather vest and a ski mask (Crafting 20). The gear wall needs a reason to go to Wen anyway, such as something only his forge can make.

###### Option 1: Ray's last letter, in depth

This is the most direct version: clear goal, clear steps, low risk. Its weakness is that nothing on the road surprises you.

**Strengths**

- Ties straight into Return to Sender, which players have already finished. Ray is the tutorial NPC, so his last request lands with weight.
- Every fixed point fits naturally: the prerequisite checklist, the gear wall, Wen's secret forge, Ray's lockpicks on the padlock, one house break-in.
- The Story tab checklist makes the start requirement easy to understand.
- Optional help from Ida, Sister Ruth and Dale gives every Marlowe character a small part.

**Weaknesses**

- It plays as a delivery quest that ends without a delivery. The letter waits, so the ending can feel flat.
- The Wen reveal is told by hints rather than earned by evidence. "The cook didn't always cook" is a line, not a discovery.
- The road's existing mysteries (the fire barrel, the lit candle, the tally marks) stay unexplained.

**Build cost (small)**

- New: Lockpicking and Burglary skills, a padlock gate, a lockbox, Wen's forge room, a cinematic, Ray's cap.
- Reused: Juniper Court interior, Halloran House notes, existing NPCs.

**Risks**

- The ending needs a strong hook into the next quest, or players finish it wondering what changed.

###### Option 2: Two Letters, in depth

This version turns Old Sable Road from scenery into a story. The clues players have already walked past become the plot.

**Strengths**

- Pays off set dressing that is already in the game: the fire barrel in The Hollows, the candle in the upstairs window at 41 Parish Row, the tally marks, the Halloran turret notes, the height marks at 12 Juniper Court.
- The Wen reveal is earned. The lantern stamp on the padlock matches the Golden Lantern sign, and Manny recognizing it is a natural beat.
- Wen gets a real motive: he chained the fence to keep the son off the road. That makes him more than a hidden blacksmith.
- "Wen won't give you the key, but tells you the lock's weakness" makes the Lockpicking tutorial part of the story, not a menu step.
- Mailbox lockpicking in Marlowe gives a level 1 training spot that fits Ray's postal past.
- The ending gives Ray a new purpose (a second letter) and leaves a concrete lead: the storm drain.

**Weaknesses**

- The son never appears. Everything is learned from notes and props, which can feel distant if the writing is thin.
- Two separate mysteries (the son and Wen's padlock) need careful pacing so neither feels rushed.
- The scrapper ambush at the gate is a little convenient. It needs a line explaining why they care about the fence.

**Build cost (medium)**

- New: Lockpicking and Burglary skills, mailbox training spots, a stamped padlock, Wen's forge room, a floor cash box, a journal and photo, a storm drain grate at the wreckage, an ambush event.
- Reused: almost every Old Sable Road prop, the yard scrappers and Yard Boss, existing NPCs.
- Changed: the candle and fire barrel go out after the quest, which needs a saved story state.

**Risks**

- If players never noticed the barrel, candle or tally marks, the reveal loses its punch. A few earlier hints (Ray seeing smoke, an examine line) would help.

###### Option 3: Paper Houses, in depth

This is the biggest and most game-like version, with investigation, two ways through the gate and a real moral choice. It is also the furthest from what exists today.

**Strengths**

- The richest introduction to the new skills: a practice padlock, an office break-in, a safe, then house-by-house break-ins with a purpose.
- The gate offers a choice between fighting (Melee) and sneaking (Lockpicking), which rewards different builds.
- The ending choice (return, sell or blackmail) gives replay value and lasting consequences.
- Pulls in the most Marlowe characters: Ida, June, Sister Ruth, Wen and Manny all have a stake.

**Weaknesses**

- Marlowe has no Town Hall, mayor or aide yet. All three have to be built and introduced before the quest can work.
- The prerequisite (all beginner storylines plus one shift of every job) doesn't connect to the plot, since Ray and his letter aren't in it.
- A greedy mayor can tip into a cartoon villain, which works against the serious tone Cam wants.
- Wen's reveal is the weakest of the three: he got a deed offer too, so he shows his forge. It works, but it isn't a discovery.
- Return to Sender's letter is left without a follow-up.

**Build cost (large)**

- New: Town Hall exterior and interior, mayor and aide NPCs, a night tail sequence, Manny's practice padlock, an office safe, a ledger, SOLD doors, per-family keepsakes, a strongbox, three endings with lasting effects on NPC dialogue.
- Reused: the scrappers and Yard Boss, Old Sable Road houses.

**Risks**

- Branching endings multiply future work. Every later quest has to respect which choice the player made.
- Breaking into Town Hall puts Burglary inside Marlowe, which blurs the rule that crime lives past the fence and in Sable City.

###### Game changes that affect the options

Four things were added to the game after the options were written, and each one changes a detail of the plan.

| Change | Effect on the quest |
| --- | --- |
| Dee is now Ida | Every mention of Dee in Options 1 and 3 means Ida (mending Ray's mailbag, the deed offer for her mother's house). |
| Level 20 gear can already be made | Rebar club, leather vest and ski mask come from Fabrication and Crafting 20. Wen's forge needs to offer something players can't make, such as steel armor, a forged weapon, or a better version of the kit. |
| Marlowe Park and its cave | Coyotes (level 15) and Innocent Lugumamu (level 25) give players a place to prove themselves before the road. Option 1's "feral dogs around level 20" would repeat the park's stray dogs; the scrapper ambush in Option 2 avoids that. |
| Sister Ruth's and Ida's storylines were reworked | Both now end with clear rewards, so they work cleanly as prerequisites in any option. |

###### Hybrids and decisions

The strongest hybrid is Option 2's story with two pieces borrowed from the others.

- **From Option 1:** the clear start. Ray asks for help with his letter, and the Story tab checklist shows the missing prerequisites. Then the smoke past the fence turns the errand into Option 2's mystery.
- **From Option 3:** the choice at the gate. Fight the scrappers for a way through, or pick Wen's padlock using the weakness he tells you about.
- **Keep for later:** the mayor and the deeds from Option 3 could become a separate Marlowe storyline once Town Hall exists.

Decisions to make before writing the quest step by step:

- [ ] Which option, or which hybrid, is the base?
- [ ] Was Wen an honest smith who left Sable City, or an armorer for a crew?
- [ ] Does Wen make the level 20 kit, teach you to make it at his forge, or both?
- [ ] Does the quest end at the wreckage with a lead, or reach Sable City?
- [ ] Option 2 only: should the son ever appear, now or in a later quest?

##### Training on the road after the quest (any option)

- **Lockpicking:** padlocks and simple door locks in The Hollows (level 1), deadbolts on Parish Row (level 20), heavy locks in Larkspur Heights (level 40). Picks can break; replacements as a money sink.
- **Burglary:** searching drawers, closets and cupboards in every tier, with better loot in richer houses. Lockboxes in The Hollows, wall safes on Parish Row, floor safes in Larkspur. Risk grows by tier (rotten floors, collapsing stairs, the watcher at Halloran House), but the houses stay empty of people.

##### Open questions

- Which armor slots count for level 20 gear, and do level 20 pieces exist for every slot?
- Does Wen make the gear, teach you to make it, or both?
- Was Wen a weapon maker for a crew (darker) or a legitimate smith who left when the city fell?
- Fight on the road, or only gear and nerve checks?
- Does the quest end at the wreckage with a lead, or reach Sable City?
- After the quest, are house doors locked every visit (lockpicking practice) or open once picked?
- Ray's tour stops for Lockpicking and Burglary.
- Option 2: should the son ever appear as an NPC? Are Marlowe mailboxes a good first Lockpicking spot?
- Option 3: does a villain mayor fit? Branching endings with lasting consequences? Break-ins inside Marlowe?

---

### Larceny skill design

Dec 9, 2026 · @Cameron

Larceny is Marlowe's theft skill. It combines lockpicking and burglary: you pick your way into a car, a shed or a house, then work it for anything worth taking. It trains only on Old Sable Road, where it is always night, and leaves room to grow into pickpocketing and more in Sable City.

#### How Larceny works

Every target has two halves: getting in, then working it. Both give Larceny XP. Like a RuneScape skill, it is built to be trained for hours: each action is one click and a short rhythmic animation.

**Getting in (pick).** Click a lock and your character works the pins one at a time, 0.6 seconds each. Each pin sets 50% of the time at the target's level, rising 2.5% per level above it, up to 95%. A better tool adds 10%. If a pin slips, your character starts again automatically.

**Working it (search).** Once inside a car, a shed or a house, click a search spot: a glovebox, a toolbox, a dresser, a wardrobe. Each spot is one search with its own loot table, then it's empty until the target resets. Higher levels find more valuable items more often.

**Resetting.** A picked car door or trunk swings open and stays open, so you can see at a glance which cars are done. After about a minute it shuts again and the car can be picked again. Sheds and houses reset a few minutes after you leave: the door locks again and the search spots refill, so a loop of targets never runs dry.

**Story locks.** The side-view lock screen, where you click each pin into place yourself, is used only for special locks in The Hole in the Fence. It is not a training method.

**Tools**

| Tool | Level | Where it comes from | What it opens |
| --- | --- | --- | --- |
| Bobby pins | 1 | Lou's Barbershop in the Calloway, $1 each; the odd one turns up while rummaging | Cars, mailboxes, sheds and Hollows houses. Stackable. Each slip has a 10% chance to snap one. |
| Lockpick set | 20 | Fabrication 20 at Manny's bench, from steel | Parish Row and Larkspur Heights houses, and everything below. Never breaks. |
| Bump key ring | 50 | Fabrication 50, from brass | Sable City targets, later. Loud. |
| Pick gun | 75 | Sable City, later | High-security locks in Sable City, later. |

Four tools cover Larceny from 1 to 99. Only the first two matter for Old Sable Road.

**Ray's lockpick kit** is a storyline item. Ray gives it to you in The Hole in the Fence, and it opens only that storyline's special locks. It isn't a training tool, but you keep it.

##### Buying bobby pins from Lou

Lou adds bobby pins to his shop, with unlimited stock like every Marlowe shop. He never asks outright what they're for, but buying a lot gets a remark. Buying 1 to 9 is a normal sale. Buying 10 or more makes him say one of these, picked at random:

> **Lou:** That's a lot of pins for somebody with your haircut.
>
> **Lou:** You opening a salon I don't know about?
>
> **Lou:** My wife goes through about six a year. You're on pace for a hundred by Tuesday.
>
> **Lou:** I don't ask. When you're around as long as me, you learn not to ask.
>
> **Lou:** Bobby pins again? Either you've got a lot of hair to hold back, or a lot of doors to... never mind. Here.
>
> **Lou:** Funny. Kid came in last week buying fifty of these too. Said they were for a science project.

Talking to Lou after Larceny reaches 20 adds one more:

> **Lou:** You're the one buying all my pins? Out past the fence, I'd bet. Don't tell me. I like sleeping at night.

The tools are built from Marlowe materials, but nothing in Marlowe can be picked. Every Larceny target is past the fence.

#### Unlocks by level

Six unlock levels, each a bigger target than the last: cars and mailboxes first, then the houses of each neighbourhood.

| Level | Target | Where on Old Sable Road | Pick | Search spots | Typical finds |
| --- | --- | --- | --- | --- | --- |
| 1 | Abandoned cars | Between the fence and The Hollows | Door | Door pocket, glovebox | Loose change, road maps, bobby pins |
| 5 | Car trunks | The same cars | Trunk | Trunk | Tools, rope, rags, a spare tire for Salvage |
| 5 | Roadside mailboxes | Mailbox posts along The Hollows | Mailbox | None: opening it is the search | Old letters about the road, stamps, coins |
| 10 | Hollows houses | The Hollows | Front door | 4–5 per house: kitchen drawers, dresser, under the bed, closet | Cash, cheap jewelry, canned food, a cash box |
| 15 | Garden sheds | Back yards in The Hollows and Parish Row | Padlock | Workbench, shelves | Garden tools, rope, canvas, a gas can |
| 20 | Parish Row houses | Parish Row | Front door | 5–6 per house, including a desk and a locked jewelry box | Cash, silver, watches, documents |
| 30 | Larkspur Heights houses | Larkspur Heights | Front door | 6–8 per house, including a wall safe | Jewelry, electronics, rare collectibles |

Level 25 has no new target. The climb from 20 to 30 happens on Parish Row.

#### A house break-in, step by step

A Hollows house at level 10 takes about 45 seconds and gives about 85 XP.

1. **Pick the front door.** Four pins with bobby pins. On success: 25 XP, and the door swings open.
2. **Step inside.** The house is dark. The search spots glint faintly so they're easy to find.
3. **Search each spot.** Kitchen drawers, the dresser, under the bed, the hall closet. Each search takes a few seconds and gives 12 XP and a roll on the loot table.
4. **Find the cash box.** One house in three has a cash box behind something. Opening it is a short pick with a bonus loot roll.
5. **Leave.** The door locks behind you. A few minutes later the house resets and can be robbed again.

The main training loop from level 10 is walking down The Hollows doing this house after house.

#### Level requirements and XP

Larceny uses the same XP curve as every other Marlowe skill, the OSRS curve. Level 30 takes 13,363 XP, about 2 hours at these rates, and the levels toward 99 take far longer.

| Level | Total XP | Main target | XP per target (pick + searches) | Targets to reach the next row |
| --- | --- | --- | --- | --- |
| 1 | 0 | Abandoned car | 16 | about 25 |
| 5 | 388 | Car with trunk, or a mailbox | 20 | about 40 |
| 10 | 1,154 | Hollows house | 85 | about 15 |
| 15 | 2,411 | Hollows house or garden shed | 85 | about 25 |
| 20 | 4,470 | Parish Row house | 170 | about 50 |
| 30 | 13,363 | Larkspur Heights house | 300 |  |

#### Training methods

The simple methods are the core, repeated for hours like fishing or salvaging. XP per hour figures are rough targets for balancing.

| Method | Type | Levels | XP per hour (target) | Attention | Reward besides XP |
| --- | --- | --- | --- | --- | --- |
| Wreck run | Simple | 1–10 | 3,000 → 6,000 | Low | Car loot |
| Hollows yard route | Simple | 5–20 | 5,000 → 8,000 | Low | Old letters, shed tools |
| House loop | Simple | 10+ | 7,000 → 14,000 | Low | The best loot in the game so far |
| Wreck and salvage circuit | Mixed | 5+ | 7,000 → 9,000 combined | Medium | Car loot, then steel from Salvage |
| Story locks (side view) | Complex | The Hole in the Fence | Fixed XP per story lock | High | Opens the way forward |

**Wreck run.** Pick the abandoned cars between the fence and The Hollows, search them, move to the next. Trunks join at level 5. Picked doors and trunks hang open until they shut again about a minute later, so a loop of cars always has a closed one ready.

**Hollows yard route.** Mailboxes out front from level 5 and sheds out back from 15, house by house. The mailboxes slowly tell the road's story through old letters.

**House loop.** The main method from level 10: walk a street, break into each house, search every spot, move on. Parish Row from 20 and Larkspur Heights from 30.

**Wreck and salvage circuit.** Pick and search a car, then Salvage it for steel. One loop trains two skills.

#### Example pictures

Mockups in Marlowe's style, not final art.

**Picking a car.** The everyday pick: click and your character works the lock, with a progress bar, a chat line per slip and an XP drop.

&#91;image: Picking an abandoned car on Old Sable Road\]

**Searching a house.** Inside a Hollows house at night. Search spots glint, and finds show in chat.

&#91;image: Searching a dresser inside a Hollows house\]

**A story lock.** The side-view screen used only in The Hole in the Fence: click each pin into place when the marker is in the green.

&#91;image: The side-view story lock screen\]

**Tools.** Four tools from 1 to 99: bobby pins, the lockpick set, and two Sable City tools for later.

&#91;image: Larceny tools, 1 to 99\]

**Targets by level.** Every unlock from the table above.

&#91;image: Larceny targets by level\]

#### Decisions to make

- [x] Trouble pins: no. Repeatable training stays fully simple.
- [x] Lou's price for bobby pins: $1 each for now. Revisit once Larceny is in the game.
- [x] XP per hour targets: approved as written.
- [x] The Hole in the Fence's practice lock: the old sedan parked behind the Kwik Stop. The car is in the game; the storyline step is not yet.
- [ ] Later in Sable City: which other kinds of Larceny, such as pickpocketing or stealing cars?

---

### Marlowe gear vs OSRS tiers

Dec 10, 2026 · @Cameron

Every Marlowe weapon, armor piece and ammo uses the exact OSRS stats of the item at its level (build 0.131). Level 1 matches bronze, 5 steel, 10 black, 20 mithril and 30 adamant; rune (40) and dragon (60) gear comes later.

#### Tier ladder

OSRS sets each metal tier at a fixed level, and Marlowe already uses the same steps from 1 to 30. Levels 40 (rune) and 60 (dragon) have no Marlowe gear yet.

| Level | OSRS tier | Weapon | Head | Body | Legs | Marksmanship |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bronze, iron | Hand wraps | Bandana, motorcycle helmet | Cardboard plate carrier | Cardboard leg guards | Glass bottle, worn leather vest, cargo pants, neck gaiter |
| 5 | Steel | Aluminum bat | Tin-plated helmet | Tin plate carrier | Tin leg guards | Brick |
| 10 | Black | Steel pipe | Aluminum-plated helmet | Aluminum plate carrier | Aluminum leg guards | Slingshot, tin washers, Marksman's gloves, canvas work jacket, ripstop utility pants |
| 20 | Mithril | Rebar club | Steel-plated helmet | Steel plate carrier | Steel leg guards | Railroad spike, steel nuts, ski mask, leather vest, double-knee work pants |
| 30 | Adamant | Brass knuckles | Brass-plated helmet | Brass plate carrier | Brass leg guards | Wrist-rocket, throwing knife, brass ball bearings, padded jacket, padded pants |
| 40 | Rune |  |  |  |  |  |
| 60 | Dragon |  |  |  |  |  |

OSRS bows climb on their own steps (oak 5, willow 20, maple 30, yew 40, magic 50), and arrows follow the metal levels.

#### Melee weapons

Each melee weapon copies the slash attack and strength bonus of the OSRS scimitar of its tier. Bonuses are used in combat as they stand, with no hidden multiplier.

| Marlowe weapon | Attack level | Attack / strength | OSRS match |
| --- | --- | --- | --- |
| Hand wraps | 1 | 7 / 6 | Bronze scimitar |
| Aluminum bat | 5 | 15 / 14 | Steel scimitar |
| Steel pipe | 10 | 19 / 14 | Black scimitar |
| Rebar club | 20 | 21 / 20 | Mithril scimitar |
| Brass knuckles | 30 | 29 / 28 | Adamant scimitar |

Speeds: hand wraps and brass knuckles every 4 ticks (like a scimitar), the bat and pipe every 5, the rebar club every 6.

#### Armor

Melee armor is made with Fabrication and copies the OSRS full helm, platebody and platelegs of its tier (slash defence). Helmets start as a motorcycle helmet from Manny ($40) that you plate with metal at the workbench.

| Marlowe item | Slot | Defence level | Defence | OSRS match |
| --- | --- | --- | --- | --- |
| Bandana | Head | 1 | 5 | Bronze full helm |
| Motorcycle helmet | Head | 1 | 5 | Bronze full helm |
| Tin-plated helmet | Head | 5 | 10 | Steel full helm |
| Aluminum-plated helmet | Head | 10 | 13 | Black full helm |
| Steel-plated helmet | Head | 20 | 14 | Mithril full helm |
| Brass-plated helmet | Head | 30 | 21 | Adamant full helm |
| Cardboard plate carrier | Body | 1 | 14 | Bronze platebody |
| Tin plate carrier | Body | 5 | 31 | Steel platebody |
| Aluminum plate carrier | Body | 10 | 40 | Black platebody |
| Steel plate carrier | Body | 20 | 44 | Mithril platebody |
| Brass plate carrier | Body | 30 | 63 | Adamant platebody |
| Cardboard leg guards | Legs | 1 | 7 | Bronze platelegs |
| Tin leg guards | Legs | 5 | 16 | Steel platelegs |
| Aluminum leg guards | Legs | 10 | 20 | Black platelegs |
| Steel leg guards | Legs | 20 | 22 | Mithril platelegs |
| Brass leg guards | Legs | 30 | 31 | Adamant platelegs |

Melee has no gloves. Marlowe has no shield slot, so a full outfit totals a little less than an OSRS set of the same tier.

#### Fabrication levels

Fabrication follows OSRS Smithing, scaled down. Each metal has a level; the weapon is made at that level, the helmet 1 level later, leg guards 3 and the plate carrier 4. OSRS spaces bronze the same way, from the scimitar at 5 to the platebody at 18 ([Smithing](https://oldschool.runescape.wiki/w/Smithing)).

| Metal | Weapon | Helmet | Leg guards | Plate carrier |
| --- | --- | --- | --- | --- |
| Cardboard (1) | — | — | 4 | 5 |
| Tin (5) | Aluminum bat 5 | 6 | 8 | 9 |
| Aluminum (10) | Steel pipe 10 | 11 | 13 | 14 |
| Steel (20) | Rebar club 25 | 21 | 23 | 24 |
| Brass (30) | Brass knuckles 30 | 31 | 33 | 34 |

The rebar club is iron, so it sits with the hacksaw at 25. Ray's fence list asks for Fabrication 34 so the player can make the brass plate carrier.

#### Marksmanship

Each thrown item counts as an OSRS bow and its arrow together. Launchers match a shortbow, ammo matches an arrow, and light armor from Crafting matches OSRS ranged armor.

| Marlowe item | Type | Level | Bonus | OSRS match |
| --- | --- | --- | --- | --- |
| Glass bottle | Thrown | Marks 1 | 8 aim / 7 strength | Shortbow + bronze arrows |
| Brick | Thrown | Marks 5 | 14 / 10 | Oak shortbow + iron arrows |
| Railroad spike | Thrown | Marks 20 | 20 / 16 | Willow shortbow + steel arrows |
| Throwing knife | Thrown | Marks 30 | 29 / 22 | Maple shortbow + mithril arrows |
| Slingshot | Launcher | Marks 10 | 17 aim | Between oak (14) and willow (20) shortbows |
| Wrist-rocket | Launcher | Marks 30 | 29 aim | Maple shortbow |
| Tin washers | Ammo | Marks 10 | 10 strength | Iron arrows |
| Steel nuts | Ammo | Marks 20 | 22 strength | Mithril arrows |
| Brass ball bearings | Ammo (wrist-rocket only) | Marks 30 | 31 strength | Adamant arrows |
| Worn leather vest | Body | Marks 1 | +2 aim / 9 defence | Leather body |
| Ski mask | Head | Marks 20 | +2 / 6 | Coif |
| Leather vest | Body | Marks 20, Defence 20 | +8 / 25 | Studded body |
| Padded jacket | Body | Marks 30, Defence 30 | +12 / 28 | Snakeskin body |
| Canvas work jacket | Body | Marks 10, Defence 10 | +8 / 15 | Hardleather body |
| Marksman's gloves | Hands | Marks 10 | +4 / 2 | Leather vambraces |
| Cargo pants | Legs | Marks 1 | +4 / 2 | Leather chaps |
| Double-knee work pants | Legs | Marks 20 | +6 / 16 | Studded chaps |
| Padded pants | Legs | Marks 30, Defence 30 | +6 / 8 | Snakeskin chaps |
| Neck gaiter | Head | Marks 1 | +1 / 3 | Leather cowl |
| Ripstop utility pants | Legs | Marks 10 | +5 / 9 | None in OSRS; halfway between leather and studded chaps |

#### Still to do

Enemy health stays as it is, so fights past level 20 take longer than before (Cam's call, as in OSRS). Players keep gear they already wear even if they no longer meet its new requirements.

- [ ] Plan level 40 (rune) and level 60 (dragon) weapons, armor and ammo.
- [ ] Decide whether Marlowe gets a shield slot.
- [ ] Decide whether Marlowe gets melee gloves (OSRS has no early melee glove ladder).

#### Sources

- [Scimitar](https://oldschool.runescape.wiki/w/Scimitar), OSRS Wiki: slash and strength bonuses by tier
- [Platebody](https://oldschool.runescape.wiki/w/Platebody), OSRS Wiki: slash defence by tier
- [Full helm](https://oldschool.runescape.wiki/w/Full_helm), OSRS Wiki: slash defence by tier
- [Bow](https://oldschool.runescape.wiki/w/Bow), OSRS Wiki: shortbow levels and accuracy
- [Arrows](https://oldschool.runescape.wiki/w/Arrows), OSRS Wiki: arrow levels and ranged strength
- [Melee armour](https://oldschool.runescape.wiki/w/Armour/Melee_armour?oldid=192410), OSRS Wiki: Defence levels by tier
- [Leather vambraces](https://oldschool.runescape.wiki/w/Leather_vambraces), [Hardleather body](https://oldschool.runescape.wiki/w/Hardleather_body), [Leather chaps](https://oldschool.runescape.wiki/w/Leather_chaps), [Studded chaps](https://oldschool.runescape.wiki/w/Studded_chaps), [Snakeskin chaps](https://oldschool.runescape.wiki/w/Snakeskin_chaps), OSRS Wiki: ranged armor stats
- [Leather cowl](https://oldschool.runescape.wiki/w/Leather_cowl), OSRS Wiki: ranged head stats
- Marlowe values from the game file, build 0.131

---

## Part 9. What's in the companion kit zip

`Marlowe 3D handoff kit.zip` holds the work that exists only in this chat's local clone (never pushed). Unzip it into the repo root.

- `blender/`: every Blender script for the player.
  - `kit.py`, `human.py`, `heads.py`, `hair.py`, `facial.py`, `rig.py`
  - `web/mk_test.py`, which builds the 3D test page.
  - Run with `pip install bpy` and then `python3 -I rig.py`. The paths inside the scripts point to `/home/claude/work/blender`; change them to the new workspace.
- `sable/`: the Sable City look test.
  - `look.js`: all Sable drawing and scene code.
  - `mk_look.py`: builds `Sable City look test.html` from index.html.
  - `layout.py`: layout plans A–C.
  - `alley_map.txt`
  - `sketch/`: the sketch board page.
- `models/`
  - `Marlowe player relaxed.glb`: the final player with all 9 hair styles, 3 facial hair styles, and the Relaxed, Walk and Jog animations. Hair and beard meshes are hidden by name in code.
  - `Marlowe player rigged.blend`: the same model as a Blender file.
  - `Marlowe 3D test.html`: the character test page.
  - `Sable City look test.html`: the city preview, which opens in the full `sablecity` build.

Cam also has the other chat's zip (`Marlowe 3D models`): the brass set, the motorcycle helmet and the map glb (see Part 2).

## Thrift pants redesign (13 Dec 2026)

Cam is redesigning the thrift store pants one at a time from scratch at 300-600 triangles each. The Jeans are done and approved (512 tris): `blender/thrift_pants/build_jeans.py` with `LO=1` builds `models/Marlowe player thrift pants.blend`, and `export3d.py` takes `Bottom_jeans` from it. See CLAUDE.md for details. The straight-fit Ripped jeans are approved too (584 tris, `build_ripped.py` -> `models/Marlowe player thrift ripped jeans.blend`, `Bottom_ripped`; the page shows it for legs `ripped` via `LOOKLEG`). The baggy Cargo pants are approved too (560 tris, `build_cargo.py` -> `models/Marlowe player thrift cargo pants.blend`, `Bottom_cargo`, material `cargo_twill`; shown for legs `cargo`), and so are the Track pants (528 tris, `build_track.py` -> `models/Marlowe player thrift track pants.blend`, `Bottom_track`, materials `trackp_poly` + `trackp_stripe`; shown for legs `trackp`). The Chinos are approved too (528 tris, `build_chinos.py` -> `models/Marlowe player thrift chinos.blend`, `Bottom_chinos`, material `chino_twill`; shown for legs `chinos`). The baggy Shorts are approved too (592 tris, `build_shorts.py` -> `models/Marlowe player thrift shorts.blend`, `Bottom_shorts`, materials `shorts_canvas` + `skin`; the object carries the bare lower legs; shown for legs `shorts`). Budget is now 200-600 tris. All six thrift pants are done.
