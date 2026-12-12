cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/vrs /home/user/vrsf
VNA=1 VCUT=1 VTIP=1 RIN=.0042 FZT=.012 ZW=.0112 FLAT=1 PFX=bomber_ NM=varsity LABEL="Varsity jacket" NC=36 CH=.015 CF=.0125 SO=.0068 THK=.0044 ZBOT=hem ZR=24 ZTOP=.004 NS=0 python3 -I qzip_build.py basewear_out/relaxed_long_sleeve_600.blend /home/user/vrs 2>&1 | grep "Error\|line "
X2=1 X3=1.1 python3 -I sleeve_loosen.py /home/user/vrs/varsity.blend /home/user/vrs/varsity.blend 2>&1 | grep "Error"
python3 -I varsity_post.py /home/user/vrs/varsity.blend /home/user/vrs/varsity.blend 2>&1 | grep "VARSITY\|Error\|line "
python3 -I fatten.py /home/user/vrs/varsity.blend /home/user/vrsf/varsity.blend glb 2>&1 | grep -c fattened >/dev/null; cp /home/user/vrs/varsity.json /home/user/vrsf/
