# New face (face.py) on the five narrower heads: short crop with full beard (cv, cvf) and short crop without a beard (cvn, cvnf). Old face stays in cr/crf.
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/cv /home/user/cvf /home/user/cvn /home/user/cvnf /tmp/hsw
for s in base oval rectangle square round; do
for d in "puf cv cvn" "puff cvf cvnf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/${2}_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
python3 -I face.py /tmp/hsw/${2}_$s.blend /tmp/hsw/${2}_${s}_f.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I facial_hair.py /tmp/hsw/${2}_${s}_f.blend full /tmp/hsw/${2}_${s}_fb.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${2}_${s}_fb.blend crop /home/user/$2/head_$s.blend 2>&1 | grep "Error\|line "
ZS=$ZS python3 -I hair.py /tmp/hsw/${2}_${s}_f.blend crop /home/user/$3/head_$s.blend 2>&1 | grep "Error\|line "
done; done
