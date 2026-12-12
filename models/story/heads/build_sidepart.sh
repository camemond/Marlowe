# Side part on the five heads with the approved face: full beard (sp2, sp2f) and no beard (sp2n, sp2nf).
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/sp2 /home/user/sp2f /home/user/sp2n /home/user/sp2nf
for s in base oval rectangle square round; do
for d in "puf sp2 sp2n cv" "puff sp2f sp2nf cvf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/z_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_fb.blend sidepart /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_f.blend sidepart /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
