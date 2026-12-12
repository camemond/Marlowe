# Builds every approved haircut on every head shape with the approved 18:42 face, with and without the full beard, default (d) and heavy (h) body.
# Run from anywhere: one.sh <base|oval|rectangle|square|round> <d|h>. Paths point at the project folder copy of blender/story; outputs to /home/claude/hb/out.
#!/bin/bash
# one.sh <shape> <body: d|h>  -> /home/claude/hb/<body>/<shape>/...
s=$1; b=$2; ST=/mnt/project-files/Marlowe/story; P=$ST/basewear_out/thrift/puffer
[ $b = d ] && IN=$P/puffer.blend || IN=$P/puffer_heavy.blend
W=/home/claude/hb/work/$b/$s; O=/home/claude/hb/out/$b; mkdir -p $W $O
cd $ST
ZS=$(python3 -I head_shapes.py $IN $s $W/head.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
python3 -I face.py $W/head.blend $W/f.blend > $W/log_face.txt 2>&1
ZS=$ZS python3 -I facial_hair.py $W/f.blend full $W/fb.blend > $W/log_beard.txt 2>&1
for st in buzz crop fade slick spiked afro sidepart; do
  ZS=$ZS python3 -I hair.py $W/fb.blend $st $O/${st}_${s}_beard.blend > $W/log_${st}_b.txt 2>&1
  B=""; if [ $st = buzz ]; then B=.0012; [ $s = square ] && B=.0015; fi
  env ${B:+BASE=$B} ZS=$ZS python3 -I hair.py $W/f.blend $st $O/${st}_${s}_nobeard.blend > $W/log_${st}_n.txt 2>&1
done
echo "done $s $b ZS=$ZS"
