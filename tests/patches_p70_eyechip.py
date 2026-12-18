"""p70: Innolugu's eye chip (1/33) and the wired machete / wired compound bow.
Copies Scurrius' spine and the rat bone weapons: chip + tier-40 weapon at Fabrication 35;
+10 max hit against Innolugu and his copies, no attack delay after hitting a copy,
can't be used on anything else. Designed by Claude except the OSRS numbers."""
import sys
p=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80])
    s=s.replace(a,b)
# items
rep(" machete:{name:'Titanium machete',",
" eyechip:{name:'Eye chip',value:1,ex:'A cracked circuit board from one of Innolugu\\'s eyes. The lens still flickers. Wired onto a titanium machete or a compound bow, it reads him.'},\n"
" wmachete:{name:'Wired machete',value:220,base:'machete',inno:1,ex:'A titanium machete with Innolugu\\'s eye chip wired to the blade. It only finds him and his copies.',eq:{slot:'weapon',att:45,str:44,speed:4,req:{attack:40}}},\n"
" wcbow:{name:'Wired compound bow',value:240,base:'cbow',inno:1,ex:'A compound bow with Innolugu\\'s eye chip wired to the riser. It only finds him and his copies.',eq:{slot:'weapon',sling:1,bow:1,rng:47,speed:4,range:8,req:{marks:40}}},\n"
" machete:{name:'Titanium machete',")
# drop 1/33
rep("drops:[['cash',[25,60],1],['energy',[1,2],.5]]","drops:[['cash',[25,60],1],['energy',[1,2],.5],['eyechip',1,1/33]]")
# recipes, Fabrication 35
rep("['pc_brass',34,150,{brass:5}],","['pc_brass',34,150,{brass:5}],['wmachete',35,50,{machete:1,eyechip:1}],['wcbow',35,50,{cbow:1,eyechip:1}],")
# arrows fire from the wired bow too
rep("if(am.eq.need&&equip.weapon.id!==am.eq.need){","if(am.eq.need&&equip.weapon.id!==am.eq.need&&ITEMS[equip.weapon.id].base!==am.eq.need){")
# blade style names
# (also fixes p64: ITEMS entries carry no id, so the machete never got its names)
rep("w&&w.id==='machete'?'blade':k","equip.weapon&&(equip.weapon.id==='machete'||equip.weapon.id==='wmachete')?'blade':k")
# fight: only on Innolugu; +10 max hit; no delay after hitting a copy
rep("if(a.cd>0)a.cd--;\n const rng=isRanged()",
"const iw=equip.weapon&&ITEMS[equip.weapon.id].inno,ino=n.type==='innocent'||n.type==='innoclone';if(iw&&!ino){action=null;player.path=[];reqPop('The eye chip only finds Innolugu. Use a plain weapon on anything else.');return;}if(a.cd>0)a.cd--;\n const rng=isRanged()")
rep("RR=rangedRoll(rstr),mx=RR.max;","RR=rangedRoll(rstr),mx=RR.max+(iw&&ino?10:0);")
rep("const MR=meleeRoll(),mx=MR.max;","const MR=meleeRoll(),mx=MR.max+(iw&&ino?10:0);")
rep("atkNext=ticks+a.cd;if(n.oneHit)dmg=n.hp;","atkNext=ticks+a.cd;if(iw&&n.type==='innoclone'){a.cd=0;atkNext=ticks;}if(n.oneHit)dmg=n.hp;")
# 2D gear colours (fallback drawing)
rep("machete:'#7d8894',cbow:'#5d6268',","machete:'#7d8894',wmachete:'#7d8894',cbow:'#5d6268',wcbow:'#5d6268',")
rep("if(['bat','pipe','rebar','machete'].includes(eq.weapon.id))","if(['bat','pipe','rebar','machete','wmachete'].includes(eq.weapon.id))")
# guide rows
rep("[38,'Angle grinder',","[35,'Wired machete, wired compound bow','Innolugu\\'s eye chip wired onto a titanium machete or a compound bow. Only works on him.','wmachete',1],[38,'Angle grinder',")
open(p,'w',encoding='utf-8').write(s)
print('p70 ok')
