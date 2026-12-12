# Afro on the five heads with the approved face: full beard (af, aff) and no beard (afn, afnf).
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/af /home/user/aff /home/user/afn /home/user/afnf
for s in base oval rectangle square round; do
for d in "puf af afn cv" "puff aff afnf cvf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/z_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_fb.blend afro /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_f.blend afro /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
