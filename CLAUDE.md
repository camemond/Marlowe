# Marlowe: handoff notes for Claude

Marlowe is Cam's isometric crime-sim game inspired by Old School RuneScape. The whole game is one file: `index.html` (canvas, no build step).

## Cam's standing rules
- Start every reply with "Cam".
- Each release is sent as a file named `Marlowe 0.X.html`. The number goes up by one each patch: 0.96, then 0.97, and so on (never 1.0). The latest released build is in `BUILD='0.X'` in index.html.
- Never reset Cam's character or save unless asked. The save key stays `marlowe-save-0.22`.
- When a new starting-area skill or activity is added, also add it to Ray's tour (the tutorial).
- Before adding new visuals (items, animations, layouts), show previews rendered in the game engine and let Cam pick.
- The tone is serious, not jokey. There is no crime in Marlowe itself; all crime skills happen past the fence (Old Sable Road, Sable City).

## Release workflow
1. Edit `index.html`. Small patches work best as Python string replacements with an assert that each target appears exactly once.
2. Syntax check: pull the largest `<script>` out of the file and run `node --check` on it.
3. Test with Playwright on a copy. Put `window.__qa=e=>eval(e);` just before the final `}\n</script>` (the whole game sits in one block, so it has to go inside it). Then call `__qa("...")` to set state and check results. Before testing, hide the tutorial: `tutActive=false; cine=null; dlgClose();`.
4. Bump `BUILD`, commit (end the message with the session's Co-Authored-By and Claude-Session lines) and push to `camemond/Marlowe`.
5. Publish the same file to Cam's artifact. The slug is `65127fbe-9f01-4527-b118-24c1e55a2ca3`; call get_artifact first to get the live `base_version`.
6. Send Cam `Marlowe 0.X.html` and write a short summary.

## Code map (search for these names)
- **Map:** world tiles are indexed `y*N+XO+x`, with `XO=40`, `N=170`, `XL=-40` and `XR=130` (widened west in 0.117; nothing old moved). `MN=44` is the old south edge of the town; Marlowe Park lies south of it. Tile constants: `GRASS, SIDE, ROAD, LOT, WILD, OLDRD`...
- **Scenes:** `SC.world`, plus instances such as `SC.kwik` and `SC.lantern` that are now mostly used as prop sources. The live `block` and `tile` arrays are copies made by `setScene`. To change both, write to `SC.world.block` and also to `block` when `scene==='world'`.
- **Drawing:** `prop()`, `add()`, `iso`, `P3`, `drawBox`, `bld`, plus topological draw ordering (`order`, `cmpW`, `prep`).
- **Walk-in buildings:** `WI` (shack, lantern, pawn, kwik, thrift) and `buildWalkIns()`. `wiClone(src,type,x,y,opt)` copies an instance prop into the world. Walls are blocking edges in `WE` (`WE0` holds floor-0 partitions), and `edgeBlk` applies them in pathfinding. Doors use `wiDoor`/`wiDoorGo`. Room hooks are `WROOM[id].enter/leave`. `wiUpdate` hides the roof and fades the walls when the player is inside. The Calloway has a second floor (`player.fl`, `BL1`, stair tower). Sal's Chop Shop garage walls are hard-coded edges at the top of `wiEdges()`.
- **Shops:** `SHOPS`: pawn (Manny), kwik (Dale), bait (Gus), lenny, wen (buys only). An NPC with `vendor` trades on left-click unless it has `talkFirst`. NPCs no longer speak when you walk into a shop; only quest moments greet you (Ida's `deeGreet(entry)`).
- **Items:** `ITEMS` plus inventory icons in `ICS`.
- **Crafting:** `openMake`/`startMake`/`makeTick`. Fabrication is `sk==='fab'` with `benchObj`. `weldFx` and `welding()` draw the welding hood, torch and arc while you fabricate at a bench.
- **Old Sable Road:** `WDEP` marks deep woods; tiles with values over 10 are left dark and not drawn. `RDIST` is the render distance, saved in localStorage `marlowe-settings` (the window is `#setw`, default Max). Fireflies (`drawNight`) are skipped on dark tiles and fade in only near the fence (player x of about 33 and up).
- **Story:** the `story` object (crook, brass, rts, thread, fence...). Ray's tour is `pt/marks/lines` steps built with `ray('...')`. `wenLocked()` means Crook's Assistant isn't finished.

## Design docs (Claude Docs, readable with the docs tools)
- Larceny skill design: https://claude.ai/artifact/TV9FpEYyX25pPfn8HbJopK. This is the current plan; the older "Lockpicking" doc is marked Replaced.
- The Hole in the Fence walkthrough: project `6dd3ad87-4e95-4a9c-9657-d2df3e1e5418`.
- Road to Sable City design doc (fence storyline background).

## Where things stand (0.124)
- **Done in 0.124:** walking out of any walk-in building no longer needs a door click. `wiUpdate` opens a building's outer doors (not `inR` partition doors like the Lantern kitchen) whenever you're inside it on the ground floor, so a click outside paths straight out, even after loading a save inside or closing the door. Old Sable Road houses still lock behind you when you leave.
- **Done in 0.123:** Larceny houses no longer reset on leave. Leaving a house you got into marks it done (`LDONE`) and its door stays shut ("You've already been through..."). `LAREA` groups houses: Juniper Court (h1-h3), Parish Row (h4, h5, h6 Parsonage), Ashgrove (h7, h8). When every house in the area that your level allows is done, the whole area resets (spots refill) via `larcAreaCheck`. Search results no longer print a line (no "Nothing worth taking").
- **Done in 0.122:** Larceny skill (`larc`, last in SKILLS) for testing only, not part of the quest; the fence stays shut. Old Sable Road houses h1-h8 are walk-ins now (search `0.122: Old Sable Road houses`; `SR(name,id,src,[x1,y1,x2,y2,doorU],floor,walls,layout,f2)` in buildWalkIns), enlarged to 6x5/6x6 (Halloran 7x7, greenhouse 3x4), worn down with per-tile `mess` decals (grime, stains, leaves, papers, plaster, missing floorboards only on TFLOOR along the plank bands, moss and glass at walls). St Columba's stays an instance (cutscene entry). Search spots are props `lcab/ldrawer/lward/lnight/ldesk/lbox` with `face` S/E/W/N, `lsp:1`, `done` when searched. Front door gate `larcDoor`: 5-pin `lockOpen` every run, or instant with the Old Sable Master Key (`mkey`, 1/1000 per search, 1/400 lock boxes, one at a time, Manny pays $2,500 via `SHOPS.pawn.fixed`). `LARC[id]=[level,doorXP,searchXP,lockboxXP]`: Juniper Court 1, Parish Row 10, Parsonage 20, Halloran + greenhouse 30. `larcGo` only paths to tiles inside the house. No loot yet; searches give XP and flavour lines. Settings has "Testing: go to Larceny house" / "back to town" (`larcTp`). Cam considers this F2P-pace XP; faster methods come later.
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
