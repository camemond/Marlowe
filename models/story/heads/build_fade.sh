# High fade on the five heads with the approved face: full beard (hf, hff) and no beard (hfn, hfnf).
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/hf /home/user/hff /home/user/hfn /home/user/hfnf
for s in base oval rectangle square round; do
for d in "puf hf hfn cv" "puff hff hfnf cvf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/z_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_fb.blend fade /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_f.blend fade /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
