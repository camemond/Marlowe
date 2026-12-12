# facial hair on the current head (narrowed by head_shapes.py base, 12 Dec), puffer on; buzz cut with full beard after
cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/fh /home/user/fhf /home/user/hr /home/user/hrf /tmp/hsw
python3 -I head_shapes.py /home/user/puf/puffer.blend base /tmp/hsw/fh_base.blend >/dev/null 2>&1
python3 -I head_shapes.py /home/user/puff/puffer.blend base /tmp/hsw/fhf_base.blend >/dev/null 2>&1
for s in stubble full goatee mustache mustache_stubble; do
python3 -I facial_hair.py /tmp/hsw/fh_base.blend $s /home/user/fh/beard_$s.blend 2>&1 | grep "BEARD\|Error\|line "
python3 -I facial_hair.py /tmp/hsw/fhf_base.blend $s /home/user/fhf/beard_$s.blend 2>&1 | grep "Error\|line "
done
python3 -I hair.py /home/user/fh/beard_full.blend buzz /home/user/hr/hair_buzz.blend 2>&1 | grep "HAIR\|Error\|line "
python3 -I hair.py /home/user/fhf/beard_full.blend buzz /home/user/hrf/hair_buzz.blend 2>&1 | grep "Error\|line "
