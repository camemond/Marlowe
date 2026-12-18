# Marlowe: handoff notes for Claude

Marlowe is Cam's crime-sim RPG inspired by Old School RuneScape. The whole game is one file, `index.html`. The rules still run on the old 2D code, but players only ever see the 3D view (three.js), which is embedded in the same file.

These notes were cleaned up on 17 Dec 2026. The full day-by-day log they replace (every script option, measurement and quote, 333 KB) is in git: `git show 689e232:CLAUDE.md`. Look there for the details of a past build before redoing it. The old `3D_HANDOFF.md` (an 11 Dec snapshot with a dated copy of the design docs) was deleted; it is in git as `git show 818c29e:3D_HANDOFF.md`. Don't read either old file unless a detail is missing here.

## Cam's standing rules
- **Start every reply with "Cam".**
- **Nothing goes to GitHub, the live game or a release file until Cam says so.** Build, test and commit locally, then say when it's ready. When he says push, push everything pending in one go, without re-asking item by item (Cam, 16 Dec: "just push. I'm sick of you asking"). Push to `main`: camemond.github.io/Marlowe serves `main`.
- **Never reset Cam's character or save** unless he asks. The save key stays `marlowe-save-0.22`, and every build must load older saves.
- **Version numbers:** `BUILD` in index.html (now 0.203; next patch 0.204; it goes up by .001 and never becomes 1.0). A numbered release gets a `PATCHES` entry and a file sent to Cam named `Marlowe 0.X.html`. Most changes are "no patch": pushed and put live with BUILD unchanged.
- **Show previews before any new visual** (items, models, animations, layouts) and let Cam pick. For 3D assets give him a 3D viewer artifact, not only pictures. Each new design also gets a couple of lower-triangle versions. Cam usually picks the fewest triangles; when he doesn't name a size, take the lowest and say so.
- **Keep track of what Cam approves.** If unsure whether something was approved, ask and show an image.
- **Say which things Claude designed itself** ("designed by Claude, no reference").
- **New starting-area skills or activities also go into Ray's tour** (the tutorial), with matching lines and cutscenes.
- **Tone is serious, not jokey.** There is no crime in Marlowe itself: all crime happens past the fence (Old Sable Road, Sable City).
- **Never use `ctx.filter`** or anything else Safari ignores. Cam plays on an iPhone a lot.
- **3D art rules:** realistic, not cartoony; smooth, no Lego look; natural proportions; flat matte colours (hair roughness 1, no shine). Triangle budgets: each clothing piece, hat or pants 200-600; body 200-600; level-30 Marksmanship and NPC clothes up to 800 a piece. Once Cam picks something, it's locked in.
- **Animations are final:** Relaxed, Walk, Jog and the 12 Dec actions (Punch, Kick, Throw, Fish, Weld, Pick, Die, Slingshot, Swing, the holds), plus the Swing and Throw remakes. Don't re-key any of them unless Cam asks.
- **Work in small steps**, with a preview and a short question each time, offering a few clear choices.
- **Test new pieces only against the new base clothes** (Cam, 14 Dec). The plate carriers, plated helmets and leg guards were kept as they are (Cam, 18 Dec); the jackets were all redone.
- **The heavy body is for NPCs only** (Manny). Never fit or test player gear on it.
- **The tank top was dropped** (16 Dec). Don't raise it again unless Cam does.

## Where things are
- **Repo:** `camemond/Marlowe` (the old lowercase URL redirects). Main files:
  - `index.html`: the game, about 24.5 MB.
  - `3d-test/`: the 3D page (`template.html`), its build scripts and the embedded models.
  - `blender/`: every model and animation script.
  - `models/`: the game's blends; picks waiting on Cam and old versions are in `models/preview/`.
  - `tests/`: patch scripts and tests.
  - `sable/`: the Sable City look test, plus the sketch board source.
- **Live game:** a Claude artifact, slug `65127fbe-9f01-4527-b118-24c1e55a2ca3` (https://claude.ai/artifact/DUtXSTn6C59qQnqKdaYkav). Last update 17 Dec 2026, version 1797557061-aa8e (0.203 release; index.html changed, 15 parts), BUILD 0.203.
- **GitHub Pages:** https://camemond.github.io/Marlowe/ serves `main`'s index.html as one file.
- **Cloud container setup:**
  - Clone the repo into the working directory.
  - Some scripts default to the old paths `/home/claude/marlowe` and `/home/claude/work`; pass paths or env vars instead.
  - Blender: `pip install bpy --break-system-packages`. Scripts run headless with `python3 -I <script>`; `import bpy` before mathutils.
  - three.js for tests: `mkdir -p /tmp/three && cd /tmp/three && npm pack three@0.170.0 && tar xzf three-0.170.0.tgz`. The CDN is blocked, so tests route jsDelivr to that copy.
  - Browser tests: `pip install playwright` and `CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
  - Viewer builds and model packing need esbuild and three in `/tmp/bld` (or `THREE_DIR`). Packing also needs `npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp` in `PACK_DIR`.
  - The cloud session can't open the live artifact or github.io, so after an update say it wasn't opened in a browser.
- **Cam's Windows desktop:**
  - Blender 5.3 app: `blender -b --factory-startup --python blender/run_bpy.py -- blender/export3d.py 3d-test/player.glb`.
  - Python is `py -X utf8`; three and esbuild are in `C:\tmp\bld`; git is `C:\Program Files\Git\cmd\git.exe`.
  - Harness: `$env:CHROME="C:\Program Files\Google\Chrome\Application\chrome.exe"; py -X utf8 tests\harness.py index.html`.

## Making a change
1. **Write a patch script** `tests/patches_pNN_<what>.py`: string replacements, each asserting its target appears exactly once, on `index.html` and/or `3d-test/template.html`. The latest is p67 (0.203 release); the next is p68.
2. **Rebuild** with `python3 3d-test/build.py` if template.html, map.json, widen.json, sets.js, scenes.json or any embedded model changed. It rewrites `K3D_B64` and `K3W` in index.html and kwik3d.html.
3. **Syntax check:** `python3 tests/check_syntax.py index.html`.
4. **Test:** see Tests below. For a quick browser check, use the harness's `make_qa_copy()` and `Game`, then `g.q("tutActive=false;cine=null;dlgClose();")` before testing.
5. **Commit** with the session's Co-Authored-By and Claude-Session lines, and add a short note here under "Recent changes".
6. **On Cam's go, push to `main`.**
7. **On Cam's go, update the live game:**
   - Run `python3 3d-test/build_live.py index.html <dir>`. It writes index.html (3D page taken out) plus `k3d_1.txt` (page code and map) and one part per model; the enemy models are "late" parts.
   - Call `get_artifact` and `list_files` on the live slug and compare SHA-256s.
   - Run `publish_files` with only the files that changed (usually index.html and k3d_1.txt), `base_version` = the live version.
   - If the build writes fewer parts than the host has, remove the extra `k3d_N.txt` files.
8. **Numbered release:**
   - Draft patch notes in `patch_notes_0.X_draft.md` for Cam to review: spoiler-free, plain words, no "3D test".
   - Once approved, add a `PATCHES` entry at the top (version, date, title, notes) and bump `BUILD` (see `tests/patches_p32_release_0201.py`).
   - Then push, update the live game and send `Marlowe 0.X.html`.
   - Players who haven't opened the newest notes get a chat line pointing them to Settings → Patch notes (`PNREAD` in localStorage).

## Tests
- **`python3 -I tests/harness.py [file]`** (about 4 min, 39 checks): new game, late-game save round trip, old-save conversions, a seeded 5,400-tick soak fingerprint (`tests/baseline.txt`), jobs (`tests/jobs_baseline.txt`) and drawing.
  - It closes the 3D page (`close3d`) and tests the rules directly; it no longer uses the 2D picture (17 Dec), so 2D code can be deleted without breaking it. Fingerprint now `6b54670cd8cd` (checked 17 Dec on the p62 commit and on p63; the old `b6ebc751697d` was from before titanium).
  - In the cloud, 5 checks fail only on blocked web fonts.
  - A cleanup that shouldn't change behaviour must keep the fingerprint.
- **Jobs:**
  - `python3 -I tests/jobs_run.py [file]` runs every job start to finish and hashes the result.
  - `tests/rates.js` measures XP per hour per job. The order Cam wants is kitchen 18.6k, Kwik 21.3k, scrap 18.0k, repair 19.9k, mending 18.6k, morgue 17.1k, graves 6.9k; burying remains is about 3k. Keep that order if job XP changes.
- **Node tests** (node + three, no browser): `tests/k3d_chain/chain_node.py` (every look, NPC and new piece: check new ones here), `k3d_hats/hats_node.py`, `k3d_enemies/enemies_node.py`, `k3d_wvest`, `k3d_gaiter`, `k3d_mcargo`, `k3d_cjacket`, `k3d_mrip`, `k3d_mglove`, `k3d_l20`, `k3d_l30`, `k3d_l40`. Coyote set: `tests/coyote_test.py` (rules), `tests/k3d_coyote_test.py` (3D, pictures). Compound bow: `tests/k3d_bow_test.py` (rules and 3D).
- **Browser 3D tests:** `tests/k3d_talk_test.py` (talking face; set `THREE_PKG`), `tests/k3d_wake_test.py` (blackout wake-up), `tests/k3d_pet_test.py` (pet turtle), `tests/k3d_test.py`, `k3d_anim_test.py`, `k3d_fight_test.py`, `k3d_swing_test.py`, `k3d_ui_test.py`, `k3d_camera_test.py`, `k3d_weld_test.py`, `k3d_skills/`.
  - `k3d_fight_test.py` fails 'enemy models built' and then stops with a SyntaxError on 0.201 too (checked 17 Dec): out of date, not caused by the 2D removal.
  - Known timing flakes: k3d_anim 'death fall' / fishline / sling, k3d_swing 'bat Block keeps the punch', k3d_fight 'walking off stops your fight'. Rerun before believing them.

## 2D game code map (index.html; the rules still run here)
- **Map:** tiles indexed `y*N+XO+x` (`XO=40`, `N=170`, `XL=-40`, `XR=130`). Tile constants: `GRASS, SIDE, ROAD, LOT, WILD, OLDRD`... `MN=44` is the old south edge of the town; Marlowe Park lies south of it.
  - Scenes: `SC.world` plus instances. The live `block`/`tile` arrays are copies made by `setScene`; to change both, write to `SC.world.block` and also `block` when `scene==='world'`.
  - Walk-ins: `WI`, `buildWalkIns()`, `wiClone`; wall edges `WE`/`WE0` via `edgeBlk`; doors `wiDoor`/`wiDoorGo`; room hooks `WROOM`; `wiUpdate`. The Calloway has a second floor (`player.fl`, `BL1`).
  - Old Sable Road: `WDEP` deep woods, `RDIST`.
- **Saves:** simple saved values live in one table, `SAVED` (`saveFields`/`loadFields`); add new ones there. Old-save conversions in `load()` are labelled `/* conversion ... */`. `guard`/`logErr` keep one failing system from freezing the game; errors go to `ERRLOG` (included in bug reports).
- **Settings:** `SETS` in localStorage `marlowe-settings` (`setSave()`): `rd` render distance, `fps`, `ar` auto-retaliate, `nr` Remove roofs, `lt` Lighting (default on). The toggles are `TG` in the `#setw` block; `k3dPost()` sends roofs and lighting to the 3D page.
- **Skills:** 13 on the OSRS curve (`XPT`, `MAXLV` 99, `lvl()` cached in `LVC`): Attack, Strength, Defence, Health, Marksmanship, Nerve, Fishing, Rummaging `scav`, Salvage, Cooking, Fabrication `fab`, Crafting, Larceny `larc`.
  - UI redraws are batched (`skDirty`/`saveSoon` → `flushUI()`, `renderSkillsNow()`).
- **Combat:** OSRS rolls (`hitChance`, `meleeRoll`/`rangedRoll`, `npcDefRoll`, `plyDefRoll`, `cmbLvl`).
  - Styles: `CSTY` (`cstM`/`cstR`), combat tab `#cbt`.
  - Gear follows the OSRS tier ladder (doc below): 1 bronze/iron, 5 steel, 10 black, 20 mithril, 30 adamant, 40 rune, 60 dragon. New gear follows it.
  - Enemies chase with OSRS diagonal steps (`npcTick`).
- **Items:** `ITEMS` plus inventory icons `ICS`. Every item's menu has Use / Drop (Destroy for story items) / Examine. A left click runs the top option. Inventory clicks queue to the next tick (`invQ`); food has a 3-tick delay.
- **Shops:** `SHOPS`: pawn (Manny), kwik (Dale), bait (Gus), lenny, wen (buys only), thrift (Ida), sal, lou.
  - An NPC with `vendor` trades on left click unless it has `talkFirst`.
  - Items players sell to a shop can only be bought back in the amount sold; the shop's own stock is unlimited.
  - Every NPC prop needs an `h` (50 for people) or it can't be clicked.
- **Jobs:**
  - `kTick` → `graveTick` → `morgueTick` → `jobStep`; take/work steps are rows in `JOBT`; hand-ins pay through `payN`.
  - Jobs: kitchen (Lantern), Kwik returns, scrap sort, repair (Manny), mending (Ida), morgue/crematorium (Nerve 20), graves (Nerve 10).
  - Crafting: `openMake`/`startMake`/`makeTick`; fabrication at `benchObj`.
- **Larceny:**
  - `LARC[id]` levels and XP; areas `LAREA`; houses h1-h8 on Old Sable Road are walk-ins (`larcDoor`, `larcGo`).
  - Car, mailbox and shed locks: `lk:1`, `lkActs`/`lkDo`, `lpick`. Picking needs bobby pins (`bpins`, from Lou).
  - Lock screen `lockOpen(o,cfg)`. Done houses `LDONE` reset per area.
- **Story:** the `story` object, keys `crook`, `brass`, `rts`, `thread`, `unm`, `fence`...
  - `STFIN` holds the finished stage per story.
  - `applyStoryVis` shows and hides story props (records them in `K3SV` for 3D).
  - Ray's tour: `pt/marks/lines` steps built with `ray('...')`, run by `runScenes`; `tutActive` while it runs.
  - Cutscenes: `cine`. Dialogue: `dialog([{who,text|opts}],done)`, `dlg`, `dlgClose()`.
- **Patch notes:** `PATCHES` (newest first), `openPatchNotes()`. Entries starting with `!` are pictures.
- **Scenery clicks:** props with nothing but Examine (`isScenery`) don't catch left clicks in 3D (they're not in `objk`); with a Use item picked they can be used on.

## 3D: how it runs
- **Opening:** at load the game always opens the 3D view (`open3d()`): an iframe `#k3dw` built from `K3D_B64` (the live copy fetches the parts instead).
  - It passes `MARLOWE_INIT` {embedded, ui, run, pos, fence, equip, noRoofs, lights, look, fl}.
  - The 2D town drawing was deleted on 17 Dec (p41; Cam's 2D removal plan). Still drawn in 2D on purpose for now: dialogue faces (`drawHead`/`drawAvatar`), the look preview, the minimap, the old 2D blackout wake-up (`povDraw`/`povPlay2d`, now only a fallback when the 3D view isn't ready), item icons, patch-note sheets. The `#c` canvas only shows "Loading Marlowe..." before the 3D view opens.
  - A 100 ms swapper still hides the 3D view for scenes it doesn't have (`k3dChapOK`/`k3dCineOK`); clicking every option on all 122 3D-clickable things (17 Dec) reached none of those, so it's believed unreachable.
  - The game's HTML interface (inventory, tabs, chat, bars, minimap, settings) sits over the iframe.
- **Who does what:** the game owns the rules (ticks, combat, skills, shops, story, saves); the page owns walking, the camera, animation and drawing. They talk by postMessage.
  - **Game → page:** `marlowe3dState` every 200 ms when it changes (`k3dState`): act, spots, lk, doors, lsp, objk, drive, foes/fight/me/gnd/icons/ev, cop, scn. Also `marlowe3dLook`, `marlowe3dEquip`, `marlowe3dNoRoofs`, `marlowe3dLights`, `marlowe3dAct`, `marlowe3dEnemy`, `marlowe3dWalk` (minimap clicks), `marlowe3dKey`, `marlowe3dRun`, `marlowe3dChap` (church/forge/cave sets), `marlowe3dCine`, `marlowe3dStory`, `marlowe3dTryOn`, `marlowe3dOpts`, `marlowe3dLate`, `marlowe3dTalk`, `marlowe3dWake` (1 play, 0 stop).
  - **Page → game:** `marlowe3dDo` {k: fish|lk|door|lsp|bench|fight|take}, `marlowe3dClick`, `marlowe3dMenu`, `marlowe3dStop`, `marlowe3dPos`, `marlowe3dAt`, `marlowe3dNpc`, `marlowe3dRun`, `marlowe3dView` {yaw,x,y} (for the minimap), `marlowe3dWalked` (closes dialogue unless tutorial/cutscene: `k3dWalked`), `marlowe3dCave`, `marlowe3dWantLate`, `marlowe3dFace`, `marlowe3dWakeDone`, `marlowe3d:'leave'`.
  - The page sends with `skPost`. In the page `INIT.ui` means embedded: the page removes its own Run and Lights buttons.
- **Coordinates:** streets are wider in 3D only.
  - `3d-test/widen.json` + `widen.py` copy road rows and columns when build.py embeds map.json. Main Street and the north-south street are 5 tiles wide; the Kwik lane is 2.
  - The game's grid, saves and story coordinates are unchanged. The page translates with `K3T` (tile maps) and `k3wIn` / `k3wOut`.
  - **Any new message carrying a world position must go through k3wIn / k3wOut.** `marlowe3dView` and `marlowe3dWalk` are already in 3D coordinates; the church/forge/cave sets have their own.
  - In 3D the minimap draws `mc3` (with the copied rows) around `K3V`.
  - 1 tile = 1.15 m; height unit `U=.043` m.
- **Objects:** the game lists clickable non-scenery in `objk`. A left click posts `marlowe3dClick`; the game runs its own `clickObj`, menus come from `objOpts`, and while the game walks its player (`k3dDrive`) the page follows `drive`. Salvage, bins, piles, crates, the morgue, graves, cooking, pews, story props and the bank all work this way.
- **Shops and NPCs:** walking up to an NPC posts `marlowe3dNpc`; the game's `k3dNpc` runs what a left click does (shop, talk tree, line). Right click opens the menu only (OSRS style).
- **Skills in 3D:** fishing spots and Larceny targets come from `marlowe3dState`. Work motions come from `k3dWork()`: act types work, pickup, dig, rummage, cook, sew, lower, retort, hammer, plus `tool` (knife, hammer, pliers, crowbar, hacksaw) and `item` (job items by the hands). Welding plays at Sal's bench.
- **Fights:** the game owns them (`k3dFight`: foes, `pa`/`na`/`h` events); the page shows them with enemy models, hit splats, health bars and loot icons. Town enemies, the 13 park animals, camp scrappers and the brute all fight in 3D (`K3D_FOES`, `k3dFoe`).
- **Story in 3D:**
  - Church sit visits, Mr. Wen's forge and the cave are sets built by `3d-test/sets.js` from `scenes.json`, posted with `marlowe3dChap`, using the 2D camera angle (no POV view in the church).
  - Cutscenes use the 2D camera (`marlowe3dCine`).
  - Ray following you and the trap door: `marlowe3dStory`.
  - Thrift try-on and Lou's chair: window A, `#lookw.k3`.
  - The kitchen is a room of the Lantern walk-in.
- **Town life:**
  - Seven pigeons in the square, run by the page (1.5x size).
  - The police cruiser, driven by the game (`cop` in the state).
  - Parked cars are 3.4 x 1.55 m on whole footprints; the Kwik Stop lot is bigger.
- **Look code (template.html):**
  - Lookup tables: `applyLook`, `LOOKTOP`, `HAIR3D`, `BEARD3D`, `HAT3D`, `SHOE3D`, `EQ3D`/`EQ_REPL` (an item hides the body part it replaces), `JFIT` (jackets put the body on another top's key), `HIDE_HAIR`/`HIDE_BEARD` (full helmets and the ski mask hide hair and beard), `LOOKS` (NPC looks; `look` objects use the player's fields plus `under`, `leg2`, `fem`, `heavy`, `chain`), `npcDress`.
  - `ARMSET` {ang:1, width:.01} lays the arm set on every animation.
  - `pitPost` drives the body's `ArmUp_L`/`ArmUp_R` keys.
  - Held items: `HELD_SET`, `heldFrame`, `HELD_WORK`, `JOB_K`; welding hood flip (`HOOD`, `WELDH`).
  - `ACTSEQ`/`doAct`. Test hooks: `window.__k3d` (model, enemies, pigeons, cruiser, onTap, setLook), `__ch`.
  - three.js turns a multi-material mesh into a Group of child meshes, so match on the parent name (e.g. `o.parent.name==='Head'`).
- **Live loading** (`build_live.py`):
  - Parts are kept on the device in IndexedDB (`marlowe-k3d`), so repeat visits download almost nothing.
  - The town opens first; enemy models arrive after (`ENEMY_LATE`).
  - The embedded models are packed copies (WebP + meshopt, `3d-test/packed/`, `manifest.json`). `build.py` repacks a model only when its original changed.

## 3D asset pipeline
- **Export:** `blender/export3d.py` gathers every piece from `models/Marlowe player *.blend` onto one 23-bone rig and writes `3d-test/player.glb` (the original; the viewer and node tests read it). Then run `3d-test/build.py`.
  - During export it also runs:
    - `female_field.py` (key `Female`)
    - Manny's `Heavy` field
    - the hat loop (`blender/thrift_hats/cap_hair.py`: a hair key per hat with `cut_key` + `press_clear`, hair-coloured scalp patches `Scalp_<hat>_<cut>` with `sunk_points`)
    - `handgear/hood_hinge.py` → `hood_fit.py` → `hood_split.py` (welding hood)
    - `story/skin_follow.py` (hair, scalp, beards and hats follow the head's skin weights)
  - The animations come from `models/Marlowe player animations.blend` (export3d `ACTIONS`).
- **Shape keys carry the fit:**
  - Body (`Head`, which includes the v8 body), vests, gaiter, ski mask, carriers, chain, long hair and long beard have a `Fit_<top>` per top (basis = long sleeve); the page turns on the worn top's key.
  - Long hair also has `Vest`, `Carrier` and `Hat_<hat>` keys. Tops have no shape keys.
  - Adding a new top, vest, carrier or hat means rebuilding the long cuts (`blender/longhair/runfix.sh`; regenerate `dump_all.py` from export3d.py first) and the chain.
  - Rebuilding the shorts means rebuilding the slides, which copy the shorts' ankle ring.
  - A rebuilt top needs `blender/story/elbow_fix.py`.
- **Preview → game flow:**
  1. Build the versions into `models/preview/`.
  2. Show them in the Marlowe 3D viewer: add them to `blender/viewer3d/npc_preview.json` (`_hairs`, `_tops`, `_hats`, `_shoes`, `_beards`, `_chains`, `_shades`; preview looks by key), export a preview glb with a copy of export3d plus the new blends, then run `build.py --txt <dir>` (the model is published in pieces under the host's file limit).
  3. Once Cam picks: `blender/story_npcs/pick_obj.py <blend> <obj> <new name> <out>` into a `models/` blend, add it to export3d's SRC (or the hat / long-hair loops), map it in the page, and check it in chain_node.py.
  4. Clear `npc_preview.json` and republish the viewer from the game's model.
- **Enemies:** `blender/npcs/v2/` (`npc2.py`, `reduce_top.py`) for people on the new bases; `npc_animals.py` and `park/npc_park.py` for animals. `npc_human_anim.py` reuses the player's clips. Models go to `3d-test/enemies/npc_<key>.glb`, each with clips Idle, Walk, Attack, Hit, Die. The page uses `EDEF`, `EAREA`, `ESPAWN`.
- **World:**
  - `3d-test/dump.js` (needs a `__qa` copy) → `region.json` → `extract.py` → `map.json`. Re-dump after map edits in index.html.
  - Props are drawn by type in `PROPS`; walk-ins by `walkinBuilding`.
  - Small extra models: `3d-test/cruiser`, `pigeon`, `park/crag.glb`.

## What's in the 3D game (all approved unless noted)
- **Player body:** the v8 body inside `Head` (`Fit_<top>`, `Heavy`, `Female`, `ArmUp_L/R` keys), the approved face, slim joined hands (size 100%, length 93%, width 90%, thickness 45%), smooth neck.
- **Hair:**
  - Short: buzz, crop, fade, slick, spiked, afro, sidepart.
  - Long: shoulder 274 tris, swept 270, pony 252, bun 228, dreads 604.
  - Mr. Wen's cut 186.
  - Nine fringes: shoulder 322, pony 300 and swept 318 tris, each in straight, side-swept and curtain.
  - All can be picked at Lou's (`HAIRS`).
- **Beards:** stubble, mustache, stache, goatee, full, long (rigid, 278).
- **Tops:** the 12 thrift tops (tee, plain, longsleeve, collared, flannel, track, hooded, bomber, leather, varsity, puffer, denim; tank maps to plain), collared shirt in the thrift store, blazer 793, field jacket 866. NPC-only: Hawaiian (Manny).
- **Pants:** jeans 512, ripped 584, cargo 560, track 528, chinos 528, shorts 592 (with bare lower legs).
- **Shoes:** sneakers, work boots 308, high-tops 194, slides 200.
- **Hats:** snapback 274, beanie 336, bucket 500, mail cap 296, Dale's Kwik Stop visor 160, backwards cap 274, cook hat 88, bandana wrap 102 (a hat at Ida's). The worn bandana item is a headband (72).
- **Accessories:** player chain 144 (goes under fold-down collars and the hood, round stand-up collars), sunglasses with ear hooks 114, Manny's rope chain and coin 318 (under his shirt).
- **Marksmanship gear (new bases):**
  - Level 1: rag-wrap gaiter 192, field cargo 456.
  - Level 10: canvas work jacket 902, ripstop pants 512, marksman's gloves 250, worn leather vest 200.
  - Level 20: leather vest 324, double-knee pants 512, ski mask 252.
  - Level 30: padded jacket 583, padded pants 382.
  - Level 40 (coyote set, p65): shooting jacket 509 (after the elbow fix), brush pants 298, laced arm guard 310 (gloves + left bracer, `Fit_<top>`/`Fit_shooting_jacket` keys), trapper cap 160 (leather crown, fur flaps; hides hair).
  - Level 40 launcher (p66): compound bow `Held_cbow` 284 (bow C, steel plate with painted rust and rivets; the page draws the string), goose-feather arrows `Held_garrows` 27. Left-handed: bow in the right hand, string drawn with the left (`Hold_bow`, `BowShot`, stance B).
- **Other gear:** work gloves 250, brass knuckles 168, hand wraps 421. Plate carriers, plated helmets and leg guards are the 12-13 Dec builds, kept as they are (Cam, 18 Dec).
- **Held items:** all the weapons, ammo and tools with approved grips; tools in the hand (shovel, hammer, pliers, crowbar, hacksaw, knife, pan); job items by the hands; fishing rod and bobby pins (bigger); welding torch with a weld grip; hood that flips down on the nod.
- **Animations:** Relaxed, Walk, Jog, Punch, Kick, Throw, Slingshot (fork nearly upright), BowShot + Hold_bow (p66), Swing, `Hold_*`, FishCast/Wait (rod and line), WeldStart/Loop, PickStart/Loop/End, Die, Sit, WorkLoop, PickUp, DigLoop, RummageLoop, CookLoop, SewLoop, LowerLoop, RetortLoop, HammerLoop.
- **NPC looks** (`LOOKS` in template.html): Ray, Manny (heavy), Dale, Gus, Walt, Sal, Ellis, Lou, Gus Marsh (`augie`/`augiew`), Mr. Wen, Lenny (sits on his blue crate, p51), Lin (cook hat), Ida, Ruth, June (Female body on Lin, Ida, Ruth, June), Innocent (stand-in clothes). Townsfolk without a look wear their 2D hats where modelled.
- **Enemies:** rat, sewer rat, raccoon, street punk (smoothed hood 384), scrapper, yard boss, camp scrapper, gas-mask brute (mask 432, crowbar 106, swings it), goose, stray dog, coyote.
- **World:** the town, Old Sable Road, Marlowe Park with the rock outcrop, church, forge and cave sets, wider streets, pigeons, cruiser.

## Waiting on Cam, open questions, known issues
- **Welding:** Cam has fixes in mind (to do on his desktop). The hood vs. the skin-following hair hasn't been re-checked.
- **Not play-tested:** Larceny on the full-size wrecks; the cruiser steering round the player on Main Street; every cutscene camera point with wider streets; Safari, Firefox, phones.
- **Known flaws Cam has seen and left:**
  - Plate carriers (every tier, same shape): the top pokes 5-17 mm through the side panel under the arm, mostly mid-jog (18 Dec check on player.glb, 6 tiers x 12 tops x Relaxed/Walk/Jog; worst hoodie, puffer, flannel). Helmets and leg guards: no clipping. Cam: leave them.
  - The long beard clips the chest in big nods (other actions).
  - Specks above the bandana headband on long hair; small notch at the temple under the beanie on shoulder-length hair.
  - The minimap doesn't show the 3D pigeons (the unseen 2D ones were removed in p42).
- **Later (Cam):** Innocent's own outfit; church-room detail; Innocent Lugumamu's boss mechanics.
- **Open questions:** what the Sable City portal is; a shield slot or melee gloves; rune (40) and dragon (60) tier gear; pickpocketing or car theft in Sable City.

## Story and design reference
- **Storylines** (display name / key):
  - Sanctuary, Crook's Assistant (`crook`; `wenLocked()` until done).
  - Ray's Last Route / `rts`, Behind the Counter / `brass`, Hand-Stitched / `thread`, Six Feet / `unm` (Lenny, Ellis, Ruth, Walt; reward is the grave job only), Square Corners.
  - The Hole in the Fence / `fence`, finished at st 16: Mr. Wen's lockpicks, two padlocks, the yard boss fight, 10 bobby pins for Ray, Ray follows you down Old Sable Road, Pop's note in a glovebox, Ray's knees, the scrappers' camp waves and the brute, a blackout, waking at 18 Juniper Court with Gus Marsh, the wall.
  - Walkthrough: Claude Docs project `6dd3ad87-4e95-4a9c-9657-d2df3e1e5418`.
- **Design docs (Claude Docs):**
  - Larceny skill design: https://claude.ai/artifact/TV9FpEYyX25pPfn8HbJopK (current; the old "Lockpicking" doc is marked Replaced).
  - Road to Sable City (fence storyline background).
  - Marlowe gear vs OSRS tiers: https://claude.ai/artifact/JYji51M4ZXrhmAAtCNEzLQ.
- **Sable City** (designed, not built in the game; look test in `sable/`, scene `sablecity`):
  - Size and mood: 112 x 80 tiles, always night, run-down cyberpunk.
  - Layout and look: layout A (spokes from the towers), look A (blue moonlight), tall buildings fade.
  - Buildings:
    - Core towers: glass, crown and stacked concrete, with landmarks NOVA and Halversen.
    - Middle ring: brick tenements on the poor side; concrete slabs or capsule stacks near the towers.
    - Suburbs: dead and burnt-out detached houses, triple-deckers and favela filler, with almost no neon.
    - Back alleys: a narrow maze with courtyards.
    - North edge: industrial with a rail line. East side: docks with containers and cranes, and the waterfront with piers, houseboats and the fish market.
  - Plaza: a giant screen with benches facing it.
  - St Gall Cathedral: pixel-screen windows that glitch into ads; sitting there restores Nerve like St Columba's.
  - People: Marlowe's body in dark clothes, glowing eyes that flicker and glitch, no other tech. Gangs (Ninth Street, Harbor Rats) have armbands and back marks. Security wears helmets whose visor shows pixel faces (human, company, skull, oni).
  - Build order and every approved detail: `git show 689e232:CLAUDE.md` (Sable sections).

## Artifacts (Claude)
- **Live game:** `65127fbe-9f01-4527-b118-24c1e55a2ca3`.
- **Marlowe 3D viewer** (every piece, NPC picker, skeleton): `74d9d3bb-c143-4daf-9706-3d021760eae4`, https://claude.ai/artifact/FRtyzBh9ABRkzaB71Ndr7u.
- **Sketch board** (Cam's markups; `db_get marks/<id>`): `f179ded6-f7d5-43d8-9d14-1d611b9f8040`, https://claude.ai/artifact/WpUQnvb3BJb3DieKjKp87q.
- **Other preview viewers** (slugs in the old log): church sets, work motions, Manny torso, park animals, NPCs v2, hand tools, job items, pigeon, cruiser, cars preview, held items, hand gear, level-20/30 gear, vests, gaiter, cargo, ripstop, gloves, canvas jacket, chain.

## Recent changes (newest first; keep each to a line or two)
- **18 Dec:** old armour checked on the current body (no game change): helmets and leg guards clean, carriers clip a little under the arm when jogging. Cam: leave them, no redesign.
- **17 Dec:** 0.203 "Level 40" released (p67; Cam: "Approve and release"): covers p58-p66 (3D inventory icons, titanium and the grinder, titanium armor, machete, Chop/Slash/Block, tile highlights and click glow, talking-head fix, coyote set, compound bow and arrows). Notes in `patch_notes_0.203_draft.md`, spoiler-free (no stats, drop chances or locations). Release file `releases/Marlowe 0.203.html`. Harness 40/40, fingerprint 6b54670cd8cd. Pushed and live (1797557061-aa8e).
- **17 Dec:** compound bow and goose-feather arrows in the game, local only (p66; Cam picked bow C fewer tris, stance B, then "Yew shortbow", "Made at the bench", "Rune-arrow strength"). Items `cbow` (weapon, `sling:1,bow:1`, rng 47, speed 4, range 8, Marks 40; Fabrication 42: 3 steel, 1 coil, 1 rubber; fires only arrows) and `garrows` (ammo, rstr 49, `need:'cbow'`, Marks 40; Fabrication 40: 5 goose feathers + 1 steel make 10; geese already drop feathers). Guide rows in Fabrication and Marksmanship. 3D: `bow.py game` saved `BowShot`/`Hold_bow` into the animations blend and put `Held_cbow` (+ `_top/_bot/_rest` empties on hand.R), `Held_lpinch` (hand.L) and `Held_garrows` into the held items blend; export3d ACTIONS. Page: `ACTSEQ.bow`, the game sends shot kind `bow`; `bowFrame` draws the string (pulled to the left hand's pinch frames 11-26) and the nocked arrow; the arrow flies flat from the rest, pointing along its path (`x.bow`); test hook `window.__k3dbow`. Icons `blender/icons3d/icons64/cbow.png` (string painted on) and `garrows.png`. Tests: `k3d_bow_test.py` all pass (twice), harness 40/40, fingerprint 6b54670cd8cd, machete test passes. Picture `models/preview/bow/bow_ingame.png`. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** compound bow hold and shot previews (Cam: "Do the animation", then "put bow in right hand and string in left": a left-handed archer). `blender/anims/bow.py` (the FINAL slingshot's solver, copied unchanged): `Hold_bow_<VAR>` (bow upright at the right side, forearm forward) and `BowShot_<VAR>` (46 frames at 24 fps, release at frame 26 like the slingshot: raise 8, hook the string 11, anchor at the left jaw corner 20, release 26-28, settle, lower). The bow hand keeps one fixed direction so the bow, fixed to `hand.R`, stays upright; empties `BW_top/BW_bot/BW_rest/BW_pinch`; the page draws the string and arrow. **A** side-on and upright (draw .62 m), **B** hunter stance, knees soft, leaning in (draw .585 m). Viewer `70c5c7e5-7c90-45b1-9481-cc0c9c882f24` (`blender/anims/bow_viewer`, `build.py <glb A> <glb B> <out>`), picture `models/preview/bow/bow_anim_sheet.png`. Designed by Claude, no reference. **Cam picked B hunter stance** (`VAR=B`, glb `work/bow_anim/Marlowe bow preview B.glb`). Not in the game yet: still needs stats, where the bow comes from, and arrows as ammo.
- **17 Dec:** compound bow previews (level-40 Marksmanship, Cam: "compound bow"). `blender/bow/build_bow.py` (grip at the origin, bow up +Z, string toward +X; riser, split limbs, cams, string + cables, rest, sight): **A** black hunting (sight, stabilizer) 576/392 tris, **B** tan and brown with a three-arrow side quiver 682/415, **C** workshop-built from grey steel plate with rust, taped grip, olive limbs 516/292; goose-feather arrow (carbon shaft, two grey feathers and a white cock feather, orange nock) 42/27. Viewer `ce66f713-8963-4533-8f68-22ddc734d7b3` (`blender/bow/viewer`, `build.py <glb dir> <out>`), picture `models/preview/bow/bow_sheet.png`. Designed by Claude, no reference. **Cam picked C at fewer triangles (292), with the rust ("copper color") and rivets painted on in 2D** (`painted_plate`: a flat texture across the riser's side, 128x512, Closest filter; `models/preview/bow/tool_bow_c_lo.glb`, picture `c_lo_painted.png`). Not in the game yet; it needs a hold and a draw/shoot animation, item stats and where it comes from.
- **17 Dec:** level-40 coyote Marksmanship set in the game, local only (p65; Cam: "Put the set in", then "Use these" for OSRS green d'hide stats, pelts used directly, Crafting 40-44). Items `coy_jacket` (body, rng 15 def 32, Marks 40 + Defence 40, Crafting 44: 3 pelts + 2 canvas), `coy_pants` (legs, 8/14, Marks + Def 40, Crafting 42: 2 pelts + 2 canvas), `coy_guard` (hands, 8/3, Marks 40, Crafting 41: 1 pelt + 2 leather scraps), `coy_cap` (head, 4/8, Marks 40, Crafting 40: 2 pelts); pelts are the coyotes' existing 30% drop. Guide rows in Defence, Marksmanship and Crafting. Models `models/Marlowe player coyote {jacket,pants,arm guard,cap}.blend` (`Top_coyote_jacket` elbow-fixed 509 tris, body on Fit_track; `Pants_coyote`; `Gloves_coyote`, its bracer on Fit_shooting_jacket under either Marksmanship jacket; `Cap_coyote` hides the hair, not beard/shades/chain). Icons `blender/icons3d/icons64/coy_*.png`. Tests: `k3d_l40` 166 pass, `coyote_test` 16/16, `k3d_coyote_test` all pass; harness 40/40, fingerprint 6b54670cd8cd. Picture `models/preview/coyote/ingame/coyote_ingame.png`. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** coyote fur trapper cap instead of the suede cap (Cam sent a photo of a coyote fur trapper: "can we do a coyote bomber cap like this instead?"). `blender/marksman/coyote/build_trapper.py` (cast on the head like the beanie: fur crown, turned-up front brim, one skirt of ear flaps + back flap with a lining, leather ties; 100% head bone), texture `tex_trapper.py`: **A** all fur, flaps down; **B** tawny leather crown with fur brim and flaps; **C** all fur, flaps tied up over the top. 268/212/160 tris (C +4). Viewer `93e80b5c-26f5-4f2a-9c9f-0a1fe5bba781` (`coyote/viewer_tc`, `export_tc_view.py`, with jacket B, pants B, arm guard C), picture `models/preview/coyote/tc_sheet.png`. Built by Claude from Cam's photo. Not fitted to long hair yet (the hat loop does that when it goes in). **Cam picked B leather crown, fewest tris (160)** (`models/preview/coyote/tc_B_10.blend`, object `Hat_trapper`). Not in the game yet. The coyote set is now fully picked: jacket B 429, brush pants B 298, arm guard C 310, trapper B 160.
- **17 Dec:** coyote arm guard, step 3 (Cam: "Arm guard next"). `blender/marksman/coyote/build_guard.py`: `Gloves_coyote` = the slim Hands (gloves' UVs, glove texture from `tex_mglove.py` in coyote colours) plus leather bracer tubes on the forearm, rigid to the forearm bone, fitted by ray-casting each top's sleeve (shape key `Fit_<top>` for all 12 tops + `Fit_shooting_jacket`; basis long sleeve), texture `tex_guard.py`. **A** strapped bracer on the bow (left) arm, tawny gloves; **B** short cuffs on both arms, dark gloves; **C** laced bracer on the left arm, dark gloves. A/C 350/330/310 tris, B 450/410/370 (the gloves are 250 of it). Viewer `c151059f-27a1-4ec7-82c6-82fa401370b1` (`coyote/viewer_cg`, `export_cg_view.py`, with jacket B and pants B), picture `models/preview/coyote/cg_sheet.png`. Designed by Claude, no reference. **Cam picked C laced, fewest tris (310)** (`models/preview/coyote/cg_C_6.blend`, object `Gloves_coyote`). Not in the game yet.
- **17 Dec:** titanium machete in the game, local only (p64-p64d, Cam: "Put it in"). Item `machete` (OSRS rune scimitar: att 45, str 44, speed 4, Attack 40), Fabrication 42 from 2 titanium scrap, guide rows (Attack 40, Fab 42). Combat tab names its styles Chop/Slash/Block (`CSTY.blade`, names only). 3D: `Held_machete` (70 tris, plate carrier finish) from `blender/machete/machete_game.py` with the pipe's grip rolled 83° so the edge points down; in `HELD_MELEE`/`HELD_HAND`/`HELD_SET`, swings like the bat; standing uses `Hold_pipe` (no new clip). Icon `blender/icons3d/icons64/machete.png` (rot -90,0,180). Test `tests/k3d_machete_test.py` 8/8; harness 40/40. Picture `models/preview/machete_ingame.png`. Designed by Claude, no reference. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** machete edge ground (Cam: "grind down the blade as if it was sharpened and the heat treat was removed from just the sharp part"): `blender/machete/build_machete5.py` gives the edge bevel its own material and UVs (no new tris); A crisp, B heat fade (blue → purple → straw → bare at the grind line). **Cam picked B** (`Tool_groundB_lo`, in the game via machete_game.py; icon re-rendered, p64e). Viewer `29f52e04-…` updated, picture `models/preview/machete_ground_edge.png`. Designed by Claude, no reference. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** coyote brush pants, step 2 (Cam: "Brush pants next"). Built like the padded pants (`blender/marksman/coyote/build_brush.py` from build_padp.py: the base jeans, straight leg REL 1.10) with a waxed-canvas and leather texture (`tex_brush.py`) matching jacket B: **A** dark leather facing over the front of the leg, **B** two-tone (dark below the knee all round, dark front thigh, zip cargo pocket), **C** leather knee pads, seat panel and hem band with vents behind the knee. Each 512/382/298 tris. Viewer `fc6eccfa-d607-40fe-92d5-01a0e8cf0cd9` (`coyote/viewer_bp`, `export_bp_view.py`, with jacket B), picture `models/preview/coyote/bp_sheet.png`. Designed by Claude, no reference. **Cam picked B two-tone, fewest tris (298)** (`models/preview/coyote/bp_B_300.blend`, object `Pants_brush`). Not in the game yet.
- **17 Dec:** coyote-leather shooting jacket, step 1 (level-40 Marksmanship, Cam: "lets start with the coyote shooting jacket"). Built like the padded jacket (`blender/marksman/coyote/build_shoot.py`, generated from build_padj.py: the track jacket shape set back 2 mm, same fit) with a painted leather texture (`tex_shoot.py`): **A** smooth tawny leather with a suede recoil pad on the right shoulder and zip chest pockets, **B** two-tone with dark shoulders and forearms and pads on both shoulders, **C** panelled with perforated suede side vents. Each 798/583/429 tris. Viewer `9ab142c9-d689-43ef-8ce5-639513ae6c06` (`coyote/viewer`, `export_sj_view.py`), picture `models/preview/coyote/sj_sheet.png`. Designed by Claude, no reference. **Cam picked B two-tone, 429 tris** (`models/preview/coyote/sj_B_450.blend`, object `Top_shooting_jacket`). Not in the game yet.
- **17 Dec:** titanium machete previews (Cam: "can we do the machete"): `blender/machete/build_machete.py` (A field 45 cm blade 170/70 tris, B bolo 246/58, C clip point with sawback 178/58; blade heat-tinted like the scrap, bare edge), viewer `29f52e04-d59c-41d6-b27c-22ad8e499f06` (`blender/machete/viewer/`), picture `models/preview/machete_designs.png`. Designed by Claude, no reference. Cam: "fewer triangles, C, but with As grip. i want just the light blue as the color with some heat treat spots" → `machete_pick` (70 tris; then Cam: "too much like paint... make the blue more see through": brushed bare titanium under a ~45% see-through light-blue oxide with soft blue/purple/gold heat spots, bare edge; picture `models/preview/machete_pick.png`), then Cam: "5 attempts at gettign heat treating right" (shape kept): `blender/machete/build_machete3.py` (h1 spine flame, h2 furnace light blue, h3 torch blooms, h4 colour from the grip, h5 swept flame; brushed metal, bevel, polished edge and scratches under a see-through oxide in titanium's real heat order, helpers in `build_machete2.py`, whose five round-2 shapes Cam didn't want), viewer3, picture `models/preview/machete_heat_treats.png`; then Cam: "can you copy the finish from the plate carrier?" → `blender/machete/build_machete4.py` (the carrier's `tiB_base` material appended from `work/titanium/ti.blend`, same box UV), viewer4, picture `models/preview/machete_carrier_finish.png`; then "more cyan colored": the carrier's texture code with a cyan base and ramp and stronger patches (material `tiM_cyan`, armor unchanged), picture `models/preview/machete_cyan.png`; Cam: "nvm thats shit just put it back to plate carrier finish" → back to `tiB_base` (the cyan is dropped). Waiting on Cam's OK to put it in the game. Planned stats: OSRS rune scimitar (att 45, str 44, speed 4, Attack 40).
- **17 Dec:** tile highlights and click glow in 3D (p63, Cam picked **A + glow 2**, then side light 50% more subtle, then thinner and more see-through, then "feather it a bunch": strength .28 fading softly both ways from the edge, gone by about 0.3 m; side light .045). The destination is a thin yellow tile outline (was a ring, still `marker`); a faint white outline marks the ground tile under the mouse (`hovTile`, mouse only, not over things). A click, Use, Attack or prop/building menu option (not Examine) gives a soft gold glow for about 1.4 s (`hlGlow`/`hlFrame`, `HL.G`): a feathered distance-field halo round the pick footprint (a building's whole plot + 0.6 m, since walls stand outside the tiles) plus a faint light fading up the sides. Designed by Claude, no reference. Preview `tests/k3d_hl_preview.py`, pictures `models/preview/hl/`. Harness 40/40, fingerprint 6b54670cd8cd (same as p62). Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** talking heads no longer spin (p62, Cam): since p52 `ptFrame` multiplied the nod into the head bone each frame and relied on `mixer.update(0)` to reset it, but three.js only writes a changed value, so the turns piled up. The Relaxed head rotation is kept (`P.hq`) and copied back each frame. `k3d_talk_test.py` checks 20 s of talking stays under 6 degrees (4.3). Pushed and live.
- **17 Dec:** titanium takes as long as OSRS runite (p60, Cam): the grinder rolls every 3 ticks at 17/256 (Salvage 40) rising to 19/256 (52+), about 27 s a piece, 125 XP each like runite (p61, Cam: "Yes, 125 XP"; about 16,400 XP/h); nodes can carry `odds:[low,high,levels]` and `every`. Measured in `tests/titanium_test.py` (14/14). Pushed and live.
- **17 Dec:** titanium (level 40) in the game, local only (p59 rules, p59b 3D, p59c icons, p59d wreck fit). Two wrecked pickups (`tiwreck`, v 0 upright / 1 on its side, node `titan`, Salvage 40, 80 XP) in a cleared patch west of the scrappers' camp (game x98-104, y78-83); angle grinder `grinder` = tool tier 4 (Fab 38: 2 steel, elec, wire); `mh_ti`/`lg_ti`/`pc_ti` Fab 41/43/44, Defence 40, def 32/49/80 (OSRS rune). Models: `models/Marlowe player titanium set.blend` + `Held_grinder` (`blender/titanium/ti_game.py`), `3d-test/tiwreck/pickup_a|b.glb` (`__TIWRECK_GLBS__`, centred on the footprint). Icons via `blender/icons3d/shot_py.py` (Windows: `--use-angle=swiftshader`). Tests `tests/titanium_test.py` 12/12, `tests/k3d_titanium_test.py` all pass. Pictures `models/preview/titanium_ingame*.png`, `icons3d_titanium.png`. `3d-test/dump_region.py` = Python map dumper. Pushed and live with p60-p61 (no patch, BUILD stays 0.202).
- **17 Dec:** tier 40 planned (Cam): titanium for melee, a compound bow with new arrows (goose-feather fletching), and a modern coyote-leather Marksmanship set (shooting jacket, brush pants, arm guard/glove, suede cap; Cam: "a modern take", nothing tribal). Titanium armor preview `blender/titanium/ti_build.py` (shapes of the brass set; finishes A brushed, B heat-tinted, C anodised blue; helmet with the tinted visor), viewer `a8846b2b-934e-4c2f-966e-c6d2cef15562`. **Cam picked B heat-tinted, helmet with visor + cage (222 tris)**; carrier 266, leg guards 70; then "the original darker blue for lighter" (ramp `#6a90bc`/`#86aed0`). Titanium scrap comes from new wrecks by the scrappers' camp (Salvage 40) cut with a new **angle grinder** (Cam: cordless, more triangles, 328). Previews `blender/grinder/` (`build_grinder.py`: grinder + titanium scrap, the scrap with a gold→purple→blue→light-blue sheen texture, 192 tris, approved "titanium can stay how it looks"; `build_ti_wrecks.py`: **both big pickups, more detail** (A upright 484, B on its side 520; rusted, smashed, hauling titanium tube; Cam: "use both pickups, more detail"); the flatbed and box truck are kept for later). Viewer `95741517-dacd-42e2-a08a-30d252007ca2`. Designed by Claude, no reference. Not in the game yet.
- **17 Dec:** 3D inventory icons in the game (p58; Cam approved all four batches, then "Yes"). All 157 items use their 3D render in style C (`blender/icons3d/icons64/<id>.png`, 64 px shown at 32 css px, cut to 256 colours, embedded as `ICON3D`, about 370 KB; `icon3d(src)` makes the canvas, `.url` is the PNG). Items with no model before were modelled in `blender/icons3d/make_items.py` (batches 1-4: food, scrap, papers, evidence/remains; designed by Claude, no reference). The pet's icon follows its form (`pet_0`..`pet_9`, `petIcon`). `.slot img` is no longer pixelated. Old 2D icon code stays as the fallback. Harness 38 passed, 2 failed (blocked web fonts only), fingerprint b6ebc751697d. Picture `models/preview/icons3d_ingame_inventory.png`. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** 3D inventory icons, step 2 (Cam picked **style C**: thin faint dark edge, no shadow; 64 px drawn for 32 css px). `blender/icons3d/` renders each item's own meshes from player.glb (`render.html` `window.shot`, `shot.js`, `style.py` `C`/`Cd` = C plus long thin items laid corner to corner; `s_all.json` maps 71 items to meshes). Sheet `models/preview/icons3d_C_all_modelled.png`. About 86 items have no 3D model yet (fish kinds, cooked food, scrap materials, notes, letters, bones, keys...). Not in the game yet; nothing pushed.
- **17 Dec:** 0.202 notes revised once more (p57, Cam: "Just include it all in .202"): new sections Pets (the turtle follows you in 3D in its form) and Story ("One of the story's scenes now plays out in 3D", the wake-up, not named). BUILD stays 0.202. Pushed and live.
- **17 Dec:** all ten pet turtle forms in 3D (p56; Cam: "Approve all fewer", after the Treadle and Hoodlum fixes). Models `3d-test/pet/<key>.glb` (the Fewer versions from `make_forms.py`; Canal Snapper stays `canal_snapper.glb`), embedded by build.py as `__PET_GLBS__` (a list in PETF order, about 230 KB). Page: `petUse(f)` loads a form's model the first time `marlowe3dState.pet[0]` asks for it, keeps it in `PETS.m`, swaps it in on Transform. No game-file change. Lanternback's window glows (emissive) but casts no light in the game (the viewer's point light was left out). Test `k3d_pet_test.py` 16 PASS; harness 37 passed, 3 failed (blocked web fonts only), fingerprint b6ebc751697d. Picture `models/preview/turtle/forms_ingame.png`. Pushed and live with p55 (no patch, BUILD stays 0.202).
- **17 Dec:** pet turtle, the other 9 forms previewed (Cam: "Design the other forms"): `blender/turtle3d/make_forms.py` (one standing body like the snapper, form colours and extras: Capshell cap, Puddler fin tail, Hoodlum hood, Glassback sea glass, Treadle tire band, Lanternback lit belly window, Flapjack flat spotted shell and snorkel nose, Gilly pink gills, Hardhat hat and blank sign). Fewer 648-820 tris, fewest 408-542. Models `models/preview/turtle/forms/`, sheets `forms_front/back/fewest.png`; viewer `05f299a5-42df-46fb-9938-5211fbe7fdfd`. All designed by Claude from the 2D drawings, no other reference. Cam's fixes: Treadle's thick tire band now grows back over the shell, not forward through the arms (708/466 tris); Hoodlum wears the street punk's Hood_up from `3d-test/enemies/npc_punk.glb` (Cam: "borrow the hood from the scrap npc"; the scrappers' own hood lies down and on the shell read as a ragged lump, so not offered), cut by `extract_npc_hoods.py` into `npc_hoods.json`, on the Head node (822/509 tris). Picture `forms_fix_treadle_hoodlum.png`. Waiting on Cam's picks.
- **17 Dec:** pet turtle follows you in 3D (p55; Cam: "Approve the snapper"). Model `3d-test/pet/canal_snapper.glb` (B, fewer triangles, 628 tris, embedded by build.py as `PET_GLB`). Game: `marlowe3dState.pet` = [form, name, examine] while out; `marlowe3dDo {k:'pet'}` → `petPickNow()` (the 2D world click for the pet was lost with the 2D picture). Page: `PETS` (`petState`/`petFrame`/`petPlace`, hook `window.__k3dpet`) follows your path 1.1 m behind, waddles, never closer than 0.65 m, jumps to your side past 7 m, hidden in church/forge/cave sets; left click/Pick-up walks there and picks it up. Every form shows as the Canal Snapper until the other 9 are made. Test `tests/k3d_pet_test.py`. Pushed and live (17 Dec).
- **17 Dec:** pet turtle in 3D, step 1: Canal Snapper preview (`blender/turtle3d/make_snapper.py`, viewer `f3855340-6e8f-4aaf-9957-d779c2c89a99`; designed by Claude from the 2D drawing, no other reference). Cam picked **B (stands up), fewer triangles** (`models/preview/turtle/snapper_B_mid.glb`), then asked to close the gap where shell meets belly (now one closed egg, shell back and belly front) and for a lip round the shell like a real turtle (a flat band, slightly lighter `#5e5840`, sticking out about 2 cm; now 628 tris). Parts are separate nodes pivoted at the joints (Body, Head, Arm_L/R, Leg_L/R, Tail) for a walk without a skeleton. Next: Cam confirms the fix, then the pet follows you in 3D, then the other 9 forms.
- **17 Dec:** blackout wake-up in 3D (p54, Part 2 step 4; Cam: "Approve option B"). `povPlay` raises `#k3dw` over the black screen (z 60) and posts `marlowe3dWake:1`; the page (`WK`, `wkMake`/`wkStart`/`wkFrame`/`wkEnd`, hook `window.__k3dwake`, `WK.seek(T)`) builds the room, plays 13 s on the clock on the main renderer (shadows and tone mapping forced on, CSS blur, eyelid canvas), throws the room away and answers `marlowe3dWakeDone {ok}`. The game gives up after 25 s (`marlowe3dWake:0`); not ready or ok:false → `povPlay2d`. Preview source `blender/wake3d` (viewer `89e452ea-0728-4c12-bdd5-4445cc5f1577`), picture `models/preview/wake_3d_B_armpit_fix.png`. Cam's fixes: shadow head held still and 45% shorter (unseen shadow copy), hands on the desk, arms half the work motion, lift .16, turned out .3 (armpits), desk top .603. Room, desk, chair, candle, window designed by Claude, no reference. Pushed and live (no patch, BUILD stays 0.202).
- **17 Dec:** 0.202 notes revised again (p53, Cam: "just cram it into .202 again and revise the change logs"): new sections Conversations (talking face), Map (wide streets) and Around town (people sit); no storyline names. BUILD stays 0.202.
- **17 Dec:** 3D talking face in the dialogue box (p52, Part 2 step 3; Cam picked option B: mouth + blink, plus small nods, a slow tilt and turn). New shape keys `Talk` (Head's lip strip opens) and `Blink` (Face's eyes squash), `blender/story/talk_keys.py` run by export3d (designed by Claude, no reference; the game's beards carry no mouth strip, so bearded mouths barely show). Game `dlgHead`/`k3dTalk` sends `marlowe3dTalk {w,m,b}`; the page (`PT`, `ptFrame`, a second 200 px renderer, test hook `window.__k3dtalk`) posts back `marlowe3dFace {w,bmp}` up to 30 fps; the dialogue canvas is now 200 px. No look (scrapper), narration, or no fresh picture for 0.4 s → the old drawn face. Test `tests/k3d_talk_test.py`; previews `models/preview/talking_face_*`, `ingame_ray.gif`. Pushed and live (in 0.202, p53).
- **17 Dec:** Lenny sits in 3D (p51, Part 2 step 2): SitLoop on an upturned milk crate by his bedroll's pillow end (Cam: "Option A crate", then "Crate C blue": plain block, 12 triangles, 0.40 x 0.385 x 0.36 m, #2f4a6a, designed by Claude). Cam saw him floating 5 cm; lowering him sank his shoes, so the crate was made 5.5 cm taller instead (seat now measured within 3 mm). `LOOKS.lenny.sit`; viewer `b54c7118-442c-4420-8e11-94bcd9147dea`; picture `models/preview/lenny_on_crate.png`. Approved by Cam ("Lenny approved", 17 Dec). Pushed and live.
- **17 Dec:** world map draws the wide 3D streets (p50, Part 2 step 1): `k3wWiden` (shared with the minimap's `buildMc3`) widens the map picture; labels and your dot go through `k3wT` (in 3D the dot is `K3V`). Before/after: `models/preview/world_map_wide_streets.png`. Approved by Cam ("Map approved", 17 Dec). Pushed and live.
- **17 Dec:** getting rid of evidence keeps going until none is left (p48, Cam): first piece at once, then one every 4 ticks (OSRS bones used on an altar, left to carry on); every way in goes through `ditch()` → `action {type:'ditch'}` / `ditchTick`; moving stops it. Added to 0.202 (p49, Cam: "add it to .202, no one has played the game since..."): the 0.202 notes got a Nerve line.
- **17 Dec:** 0.202 "Point and use" released (p47; Cam: "LETS JUST DO .202 now. do not include any information that could potentially be abused in the patch notes"): covers p38-p46. Notes in `patch_notes_0.202_draft.md` keep out technical details. The 2D removal plan's Part 2 (world map, Lenny sits, 3D talking face, wake-up scene, turtle pet) is still to do and goes in a later patch.
- **17 Dec:** Use item → thing in 3D (p46, Cam's Q19): with an item picked by Use, the hover label reads "Use <item> → <thing>", the menu offers it for everything under the cursor (scenery too), a click uses it (`useRes`, shared with the old walk-up; props via `marlowe3dClick` i -2, people and fishing spots via `marlowe3dUseAt`), a ground walk drops the item. Also fixed: since p35 the page sent prop keys (`p,type,x,y`) in 3D positions, so 32 of 54 clickable props east/south of a widened street (morgue, Kwik returns, trash, dumpsters, scrap, fence hole...) did nothing on a 3D click; `iKey` now translates them. Test hook `window.__k3duse`. Not pushed or live yet.
- **17 Dec:** 2D removal step 6 (p45): the leftover 2D screen camera (camX/camY, the zoom transform on the hidden canvas) and unused mouse/pick leftovers removed; `camW`/`ang`/`pitch`/`zoom` stay as the cutscene camera directions sent to 3D (`marlowe3dCine`/`marlowe3dChap`), unchanged. Part 1 done. Next: Q19 "Use item ->" on world things in 3D.
- **17 Dec:** one hover label, top left (p44, Cam): the 3D page's `#hover` shows the left-click option ("Attack Rat", "Trade Manny", "Enter Golden Lantern"); nothing, scenery or examine-only shows "Walk here". The game sends people/building verbs in `marlowe3dState.verbs` (`k3dVerbs`); the old game label is gone. Next agreed: step 6, then Q19 "Use item ->" on world things in 3D (only the 2D click had it; `useOn` kept).
- **17 Dec: 2D removal plan** (agreed with Cam). Keep the square-based rules; remove the old 2D picture. Part 1, hidden cleanup, each a small tested step: (1) tests stop using 2D ✅, (2) remove the 2D fallback, show "tap to retry" if 3D fails ✅ (p40: `marlowe3dReady`/`marlowe3dFail`, `k3dLoadFail`, 2-minute "Still loading" with Keep waiting), (3) delete the 2D town drawing ✅ (p41: 104 functions + 38 tables, 213 KB; found with acorn, `/tmp/bld/deadall.js` in the patch notes), (4) remove the unseen 2D pigeons ✅ (p42; the 3D minimap never drew their dots, so nothing visible changed), (5) remove dead 2D mouse handling ✅ (p43: canvas handlers, leftClick, openMenu, pickAt, screenToWorld...; `useOn` kept: using an item on a world thing only worked from the 2D click, 3D doesn't offer it yet), (6) keep cutscene camera numbers as plain directions (no visible change) ✅ (p45). Part 2, visible: world map with wide streets, Lenny sits (picture first), animated 3D talking face drawn by the same 3D engine ✅ (p52, option B), blackout wake-up scene ✅ (p54, option B), turtle pet in 3D (Canal Snapper, then the 9 forms). Item icons, minimap, patch-note pictures stay; maybe redo inventory icons after. No patch or push until all done and Cam says so; then 0.202.
- **17 Dec:** walking (ground click, Walk here, minimap) closes an open dialogue except in the tutorial and cutscenes (p39). Pushed and live.
- **17 Dec:** the Lights button moved into Settings as the Lighting toggle (p38). Pushed and live.
- **17 Dec:** `main` brought up to 0.201: the 0.201 work had been left on branch `claude/confident-hawking-tc571c`.
- **17 Dec:** 0.201 "A livelier Marlowe" released: pigeons, cruiser, sized cars and lots, wider 3D streets, minimap and compass follow the 3D camera, faster loading (p32-p37).
- **15-17 Dec:** 0.200 "Marlowe in 3D" released; the game always opens in 3D; the 2D town is never drawn (p28-p31).
