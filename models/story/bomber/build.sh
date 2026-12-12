cd /mnt/project-files/Marlowe/story
VNA=1 VCUT=1 VTIP=1 RIN=${RIN:-.0042} FZT=.012 ZW=.0112 FLAT=1 COLS='{"body":"#8a7458","trim":"#7a6650","zip":"#7a6650","pull":"#7a6650"}' PFX=bomber_ NM=bomber LABEL="Bomber jacket" NC=36 CH=.015 CF=.0125 SO=.0068 THK=.0044 ZBOT=hem ZR=24 ZTOP=.004 NS=0 python3 -I qzip_build.py basewear_out/relaxed_long_sleeve_600.blend /home/user/bmb 2>&1 | grep "Error\|line \|VCUT"
X2=1 X3=1.1 python3 -I sleeve_loosen.py /home/user/bmb/bomber.blend /home/user/bmb/bomber.blend 2>&1 | grep "Error"
python3 -I fatten.py /home/user/bmb/bomber.blend /home/user/bmbf/bomber.blend glb 2>&1 | grep -c fattened >/dev/null; cp /home/user/bmb/bomber.json /home/user/bmbf/
