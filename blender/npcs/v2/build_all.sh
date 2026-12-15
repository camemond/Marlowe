#!/bin/sh
# Yard boss, rail yard scrappers and camp scrappers on the new bases (15 Dec 2026, preview). sh build_all.sh <models dir> <work dir>
# Tops at three budgets (all under 800): reduce_top.py; NPCs: npc2.py; animations + glb: ../npc_human_anim.py; viewer: viewer/build.py
H=$(cd "$(dirname "$0")" && pwd); MD=$(cd "$1" && pwd); W=$2; mkdir -p $W/tex $W/glb
for T in 790 600 450; do
  KEEPF=4 python3 -I $H/reduce_top.py "$MD/Marlowe player canvas jacket.blend" Top_canvas_jacket $T $W/cj_$T.blend | grep '^TRIS'
  KEEPF=4 HOODW=.6 python3 -I $H/reduce_top.py "$MD/Marlowe player story parts.blend" Top_hooded $T $W/hd_$T.blend | grep '^TRIS'
  for K in vet scrap cscrap; do
    TB=$W/hd_$T.blend; [ $K = vet ] && TB=$W/cj_$T.blend
    python3 -I $H/npc2.py -- "$MD" $K $TB $W/npc_${K}_$T.blend $W/tex | grep -E '^(BODY|PIECES)'
    python3 -I $H/../npc_human_anim.py $W/npc_${K}_$T.blend "$MD/Marlowe player animations.blend" $W/glb/npc_${K}_$T.glb | grep '^EXPORTED'
  done
done
