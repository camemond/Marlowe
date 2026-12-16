"""The game opens in 3D with your own character (15 Dec 2026, Cam: "At this point can we just launch the game in 3d? So
theres no more test?"). Run after p27: py -X utf8 tests/patches_p28_play_in_3d.py, then 3d-test/build.py.
Game: open3d no longer swaps in the maxed test character (no 99s, no finished storylines, no free 3D items): it opens the
3D view on the real save. The game opens it by itself after loading unless Settings has the 2D view picked (SETS.v2d).
Settings' old "3D test: Marlowe" button is now "Switch to 2D view" / "Switch to 3D view"; the 3D view's own Leave button is
now "2D view" (it also remembers the choice); Esc no longer leaves the 3D view.
The test-character code (k3dChar, K3D_KIT/K3D_ITEMS, the -3dtest save key) stays in the file but is no longer used.
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8", newline="").read()   # keep the file's own line endings
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

CR = "\r\n"
patch("index.html", [
    (" try{save();}catch(e){}   /* your real character, saved as it is before the switch */" + CR + " k3dChar=true;" + CR +
     " for(const k in xp)xp[k]=XPT[MAXLV];for(const k in LVC)delete LVC[k];" + CR +
     " for(const k in STFIN)if(story[k])story[k].st=STFIN[k];try{applyStoryVis();}catch(e){}   /* story people as the finished stories place them (p27) */" + CR +
     " k3dKit();for(const id of K3D_ITEMS){if(!ITEMS[id]||countItem(id)||bank.some(b=>b.id===id)||Object.values(equip).some(e=>e&&e.id===id))continue;if(freeSlots()<=8||!addItem(id,1))bankAdd(id,1);}" + CR +
     " hp=lvl('health');nv=lvl('nerve');renderInv();renderBars();renderSkillsNow();renderGear();try{save();}catch(e){}" + CR,
     " try{save();}catch(e){}   /* p28: the 3D view plays your own character (no test character) */" + CR),
    ("chat('You step into the 3D test as a test character: every skill 99, every storyline done and every 3D item. Your own character is safe; press Leave to go back to it.');",
     "if(SETS.v2d!==undefined)chat('You are in the 3D view. Settings has the switch back to 2D.');SETS.v2d=0;setSave();"),
    ("if(e.data&&e.data.marlowe3d==='leave'){if(k3dChar){",
     "if(e.data&&e.data.marlowe3d==='leave'){SETS.v2d=1;setSave();if(k3dChar){"),
    ("if(w){w.remove();chat('You step back into Marlowe.');}}});",
     "if(w){w.remove();chat('You are in the 2D view. Settings has the switch back to 3D.');}}});" + CR +
     "/* p28: the game opens in 3D unless you picked the 2D view */" + CR +
     "setTimeout(()=>{if(!SETS.v2d&&!document.getElementById('k3dw'))try{open3d();}catch(e){logErr&&logErr(e);}},400);" + CR +
     "function k3dToggle(){if(document.getElementById('k3dw'))window.postMessage({marlowe3d:'leave'},'*');else open3d();}"),
    ('<button class="btn" id="set3d" style="width:100%;margin-bottom:6px">3D test: Marlowe</button>',
     '<button class="btn" id="set3d" style="width:100%;margin-bottom:6px">Switch view (2D / 3D)</button>'),
    ("sw.querySelector('#set3d').onclick=e=>{e.stopPropagation();sw.style.display='none';open3d();};",
     "sw.querySelector('#set3d').onclick=e=>{e.stopPropagation();sw.style.display='none';k3dToggle();};"),
])

patch("3d-test/template.html", [
    ('<button id="leave" style="display:none">Leave</button>', '<button id="leave" style="display:none">2D view</button>'),
    ("if(INIT.embedded){leaveB.style.display='';leaveB.onclick=leave;addEventListener('keydown',e=>{if(e.key==='Escape')leave();});}",
     "if(INIT.embedded){leaveB.style.display='';leaveB.onclick=leave;}   /* p28: Esc no longer leaves the 3D view (it is the game now) */"),
])
