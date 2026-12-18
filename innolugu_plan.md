# Innolugu, the endgame boss (plan, 18 Dec 2026)

Cam's design: Innocent Lugumamu is renamed **Innolugu** and becomes a copy of OSRS **Scurrius** (solo), with these changes.

## Agreed with Cam
- **Name:** Innolugu everywhere.
- **Shown level:** 100 (endgame boss).
- **Stats (Scurrius solo):** 500 hitpoints, attacks every 4 ticks. Max hits: melee 13, cybernetics 8, ranged 7, falling rocks 22.
- **Nerve protections** (Marlowe's protection prayers), new Nerve perks: Shield Cybernetics 34, Shield Ranged 37, Shield Melee 40 (names designed by Claude, not yet confirmed).
- **Cybernetics** is the planned magic-like skill for Sable City (name not final). Innolugu's tinted glasses hide Sable City eyes; his cybernetics attack comes from them.
- **Minions (Cam picked C):** six flickering copies of himself made by his eyes; die in one hit, max hit 4 (Scurrius's giant rats).
- **No healing.** In place of Scurrius going to eat from the food pile, he moves to a spot in the cave by some equipment, which marks the alternating phase: he alternates cybernetics and ranged.
- **Under 30%:** all three styles, melee by default. Melee has no warning (keep Shield Melee on); ranged and cybernetics have a wind-up long enough to switch. Phase change A: he takes off the glasses, his eyes light up, the torches gutter, he walks to the middle. Falling rocks all through this phase.
- **Falling rocks** (Cam, 18 Dec): from 100% to 80% and again under 30%; none in the alternating phase. One on the player's tile plus more at random; move off.
- **Drops:** pocket square and tie removed; cash and energy drinks kept. New: **Innolugu's wig** (rare cosmetic, hat slot, copies his hair) and a **Scurrius' spine equivalent** that raises your damage against him only (design to be shown).
- **Hair:** an exact copy of Cam's reference photo (tall fan of stiff grey hair, dark roots, light tips).

## Still to settle
- **Equipment: Cam picked A, old server racks** (previews `blender/innolugu/build_rack.py`, viewer `blender/innolugu/viewer`; version to pick). His spot is tile 27,13 in the north-east.
- **Glasses:** reuse the existing sunglasses (Cam); they come off at 30%. Phase points 80% and 30% from the OSRS wiki strategy page.
- **Spine equivalent (Cam):** a computer-related drop (1/33, like Scurrius' spine) combined with a tier-40 weapon (titanium machete, compound bow) to make an improved version that only works better on him. Scurrius' rat bone weapons: +10 max hit against rats and Scurrius, no attack delay on his summoned rats, can't be used on other monsters; made at level 35 (Smithing / Fletching). Here: Fabrication 35.
- His suit (grey suit, cream and gold striped tie, pocket square, tinted glasses).

## Steps
1. Hair preview (viewer `124347c8-6b47-4970-812f-be29d4019048`): **Cam picked C (303 tris)**.
2. Rules: done in p69 (`tests/innolugu_test.py`), local.
3. 3D: cave equipment spot, rocks with ground shadows, copies, glasses-off, effects (previews first).
4. Ray's tour / guide rows / patch notes as needed.
