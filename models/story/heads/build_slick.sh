# Slicked back on the five heads with the approved face: full beard (sb, sbf) and no beard (sbn, sbnf).
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/sb /home/user/sbf /home/user/sbn /home/user/sbnf
for s in base oval rectangle square round; do
for d in "puf sb sbn cv" "puff sbf sbnf cvf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/z_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_fb.blend slick /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${4}_${s}_f.blend slick /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
