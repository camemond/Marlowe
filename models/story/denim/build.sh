cd /mnt/project-files/Marlowe/story
mkdir -p /home/user/den /home/user/denf
NM=denim_base LABEL="Denim jacket" USLV=.165 MIN=.0085 THK=-.003 G0=.042 python3 -I leather_build.py basewear_out/collared_shirt_600/bw_d7_600.blend /home/user/fin/bw_d1_600.blend /home/user/den 2>&1 | grep "LEATHER tris\|Error\|line "
python3 -I denim_post.py /home/user/den/denim_base.blend /home/user/den/denim.blend 2>&1 | grep "DENIM\|Error\|line "
python3 -I fatten.py /home/user/den/denim.blend /home/user/denf/denim.blend glb >/dev/null 2>&1; cp /home/user/den/denim.json /home/user/denf/
