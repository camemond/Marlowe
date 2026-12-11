"""3D test character (Cam, 11 Dec 2026): inside the 3D test you play a maxed-out character (every skill 99, every
storyline finished, every 3D item). Your real character is never touched: while the 3D test is open, saves go to
a separate key (SAVE+'-3dtest'), and Leave reloads the page, which loads your real save again."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/marlowe/index.html'
s = open(P).read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
R("function save(){if(loadingBackup)return;try{localStorage.setItem(SAVE,JSON.stringify({",
  "function save(){if(loadingBackup)return;try{localStorage.setItem(k3dChar?SAVE+'-3dtest':SAVE,JSON.stringify({")
R("var gift3d;", "var gift3d,k3dChar=false;   /* k3dChar: the maxed 3D test character is loaded; saves go to a separate key */")
R(""" give3d();try{save();}catch(e){}
""", """ try{save();}catch(e){}   /* your real character, saved as it is before the switch */
 k3dChar=true;
 for(const k in xp)xp[k]=XPT[MAXLV];for(const k in LVC)delete LVC[k];
 for(const k in STFIN)if(story[k])story[k].st=STFIN[k];
 for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(!addItem(id,1))bankAdd(id,1);}
 hp=lvl('health');nv=lvl('nerve');renderInv();renderBars();renderSkillsNow();renderGear();try{save();}catch(e){}
""")
R("chat('You step into the 3D test of Marlowe. Your inventory, skills and settings work as usual; press Leave to go back.');",
  "chat('You step into the 3D test as a test character: every skill 99, every storyline done and every 3D item. Your own character is safe; press Leave to go back to it.');")
R("if(e.data&&e.data.marlowe3d==='leave'){const c2=document.getElementById('c');if(c2)c2.style.visibility='';",
  "if(e.data&&e.data.marlowe3d==='leave'){if(k3dChar){try{save();}catch(_){}loadingBackup=true;location.reload();return;}const c2=document.getElementById('c');if(c2)c2.style.visibility='';")
open(P, 'w').write(s)
print('ok')
