#!/bin/bash
# runfix.sh style level : build, fix passes until clean, hats, then a full check of every frame
L=$(dirname $(readlink -f $0)); f=b/$1_$2.pkl   # run from the work folder (holds all.pkl, poses.npz, b/)
python3 -I $L/long_build.py all.pkl $1 $2 $f 2>&1 | grep "LONG\|rror\|line\|lift" | cut -c1-70
for i in $(seq 1 16); do r=$(QUIET=1 FIX=1 STEP=${STEP:-3} python3 -I $L/clip_long.py $f 2>&1 | tail -1); echo "$r"; case "$r" in *none*) break;; *"moved 0"*) break;; esac; done
for i in 1 2 3 4; do r=$(QUIET=1 FIX=1 STEP=1 python3 -I $L/clip_long.py $f 2>&1 | tail -1); echo "full $r"; case "$r" in *none*) break;; *"moved 0"*) break;; esac; done
STEP=1 python3 -I $L/long_hats.py $f 2>&1 | grep -v "^$"
STEP=1 python3 -I $L/clip_long.py $f > b/$1_$2.clip.txt 2>&1; tail -1 b/$1_$2.clip.txt
