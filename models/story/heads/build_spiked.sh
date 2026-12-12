# Spiked on the five heads with the approved face: full beard (sp, spf) and no beard (spn, spnf).
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/sp /home/user/spf /home/user/spn /home/user/spnf
for s in base oval rectangle square round; do
for d in "puf sp spn cv" "puff spf spnf cvf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/z_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_fb.blend spiked /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_f.blend spiked /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
