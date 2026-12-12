cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/puf /home/user/puff
COLS='{"body":"#3a4a5a","trim":"#6a9ab0","zip":"#6a9ab0","pull":"#6a9ab0"}' PFX=puffer_ NM=puffer_base LABEL="Puffer jacket" NC=24 CH=.060 CF=.050 SO=.010 THK=.0012 ZBOT=hem ZR=24 ZTOP=.004 NS=0 python3 -I qzip_build.py basewear_out/relaxed_long_sleeve_600.blend /home/user/puf 2>&1 | grep "Error\|line "
QZ0=1.033 python3 -I puffer_post.py /home/user/puf/puffer_base.blend /home/user/puf/puffer.blend 2>&1 | grep "PUFFER\|Error\|line "
python3 -I fatten.py /home/user/puf/puffer.blend /home/user/puff/puffer.blend glb 2>&1 | grep -c fattened >/dev/null; cp /home/user/puf/puffer.json /home/user/puff/
