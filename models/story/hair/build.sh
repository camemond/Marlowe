cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/hr /home/user/hrf
for s in buzz; do
python3 -I hair.py /home/user/fh/beard_full.blend $s /home/user/hr/hair_$s.blend 2>&1 | grep "HAIR\|Error\|line "
python3 -I hair.py /home/user/fhf/beard_full.blend $s /home/user/hrf/hair_$s.blend 2>&1 | grep "Error\|line "
done
