# head shapes, buzz cut with the hairline curved round the ear, no beard, puffer on, default (hn) and heavy (hnf) bodies
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/hn /home/user/hnf /tmp/hsw
for s in base oval rectangle square round; do
for d in "puf hn" "puff hnf"; do set -- $d
ZS=$(python3 -I head_shapes.py /home/user/$1/puffer.blend $s /tmp/hsw/${2}_$s.blend 2>&1 | grep "^ZS" | cut -d' ' -f2)
B=.0012; [ $s = square ] && B=.0015  # square: hair lifted 0.3 mm more so no scalp shows at the nape edge
BASE=$B ZS=$ZS python3 -I hair.py /tmp/hsw/${2}_$s.blend buzz /home/user/$2/head_$s.blend 2>&1 | grep "HAIR\|Error\|line "
done; done
