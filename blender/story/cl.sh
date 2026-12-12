b=$1
r=$(python3 -I armclip.py $b Relaxed 2>&1)
w=$(python3 -I armclip.py $b Walk 1 4 7 10 14 17 20 24 2>&1)
ra=$(echo "$r"|grep FRAME|sed 's/.*sleeve \([0-9]*\).*/\1/'|paste -sd+|bc)
rj=$(echo "$r"|grep jv|grep -v None|awk '$NF<-0.002'|wc -l)
wa=$(echo "$w"|grep FRAME|sed 's/.*sleeve \([0-9]*\).*/\1/'|paste -sd+|bc)
wj=$(echo "$w"|grep jv|grep -v None|awk '$NF<-0.002'|wc -l)
echo "$(basename $b) stand arm $ra jeans $rj | walk arm $wa jeans $wj"
