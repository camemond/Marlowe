#!/bin/sh
# Padded jacket previews (14 Dec 2026): python3 -I tex_padj.py, then the three tri counts with the settings that passed the checks
# (body_clip.py with the jacket as Top_track, and a browser pick of the skin body in Walk/Jog: only the bare wrist at the cuffs).
# Usage: sh build_all.sh <models dir> <out folder>
H=$(dirname "$0"); MD=$1; O=$2
python3 -I $H/tex_padj.py $O/padj.png
TRIS=800 python3 -I $H/build_padj.py $MD $O/padj.png $O/pj_800.blend
TRIS=600 KEEPF=4 python3 -I $H/build_padj.py $MD $O/padj.png $O/pj_600.blend
TRIS=450 KEEPF=4 BR=9 BUMP="0.184,-0.043,1.416,22" python3 -I $H/build_padj.py $MD $O/padj.png $O/pj_450.blend
