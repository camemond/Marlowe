# head shapes with the approved full beard + buzz cut rebuilt on each, puffer on, default (hs) and heavy (hsf) bodies
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/hs /home/user/hsf /tmp/hsw
for s in base oval rectangle square round; do
for d in "puf hs" "puff hsf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/${2}_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I facial_hair.py /tmp/hsw/${2}_$s.blend full /tmp/hsw/${2}_${s}_b.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${2}_${s}_b.blend buzz /home/user/$2/head_$s.blend 2>&1 | grep "HAIR\|Error\|line "
done; done
