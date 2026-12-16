"""Four more job motions and four storyline looks in the 3D game (15 Dec 2026, Cam: "put all in and push all to github").
Run after p25: py -X utf8 tests/patches_p26_3d_jobs_looks.py, then 3d-test/build.py.
Clips CookLoop / SewLoop / LowerLoop / RetortLoop come from blender/anims/work.py (in the animations blend, export3d ACTIONS).
Game k3dWork: cooking -> cook, sewing at Ida's machine (kcsew) -> sew, lowering a body (kglower) -> lower, the retort
(kmburn) -> retort. Page: ACTSEQ and WORKK know them.
Looks (from their 2D looks, approved pieces only): Sal denim jacket, cargo, boots, buzz + goatee (no backwards cap in 3D);
Ellis charcoal collared shirt for his blazer, dark jeans, boots, slicked hair; Lou white tee, dark chinos, boots, fade +
full beard (no chain: the 3D chain only fits Manny); Gus Marsh (augie) grey flannel, jeans, boots, buzz + full beard,
beanie (he is story-only and not placed in the 3D world yet, so this look waits for that).
"""
def patch(P, pairs):
    s = open(P, encoding="utf-8").read()
    for old, new in pairs:
        n = s.count(old); assert n == 1, (P, n, old[:100]); s = s.replace(old, new)
    open(P, "w", encoding="utf-8", newline="").write(s); print("ok", P)

patch("index.html", [
    (" if(t[0]==='k'&&t!=='kitchen')k=K3W_PICK.has(t)?'pickup':K3W_DIG.has(t)?'dig':'work';\n",
     " if(t==='kcsew')k='sew';else if(t==='kglower')k='lower';else if(t==='kmburn')k='retort';else if(t==='cook')k='cook';\n"
     " else if(t[0]==='k'&&t!=='kitchen')k=K3W_PICK.has(t)?'pickup':K3W_DIG.has(t)?'dig':'work';\n"),
    (" else if(t==='make'&&action.sk!=='fab'||t==='cook')k='work';", " else if(t==='make'&&action.sk!=='fab')k='work';"),
])

P = "3d-test/template.html"
patch(P, [
    ("grab:[['PickUp',1]],", "grab:[['PickUp',1]],cook:[['CookLoop',0]],sew:[['SewLoop',0]],lower:[['LowerLoop',0]],retort:[['RetortLoop',0]],"),
    ("const WORKK=new Set(['work','pickup','dig','rummage']);", "const WORKK=new Set(['work','pickup','dig','rummage','cook','sew','lower','retort']);"),
    ("  sal:{top:'#4a5a6e',top2:'#2e3a48',leg:'#4a4236',skin:'#8a5a3c',shoe:'#1e1a16',face:'W'},\n  ellis:{top:'#232327',top2:'#e8e4dc',leg:'#232327',skin:'#e6cdb4',shoe:'#111111',face:'W'},\n",
     "  sal:{top:'#4a5a6e',top2:'#2e3a48',leg:'#4a4236',skin:'#8a5a3c',shoe:'#1e1a16',face:'W',look:{top:'denim',topC:'#4a5a6e',top2:'#2e3a48',legs:'cargo',legC:'#4a4236',hair:'buzz',hairC:'#1a1a1a',beard:'goatee',beardC:'#1a1a1a',hat:'none',hatC:'#c8682a',skin:'#8a5a3c',shoes:'boots',shoeC:'#1e1a16'}},\n"
     "  ellis:{top:'#232327',top2:'#e8e4dc',leg:'#232327',skin:'#e6cdb4',shoe:'#111111',face:'W',look:{top:'collared',topC:'#232327',top2:'#e8e4dc',legs:'jeans',legC:'#232327',hair:'slick',hairC:'#141414',beard:'none',beardC:'#141414',hat:'none',hatC:'#111111',skin:'#e6cdb4',shoes:'boots',shoeC:'#111111'}},\n"
     "  augie:{top:'#7a7a76',top2:'#45454a',leg:'#2e3a4a',skin:'#b8865e',shoe:'#2a1e16',face:'S',look:{top:'flannel',topC:'#7a7a76',top2:'#45454a',legs:'jeans',legC:'#2e3a4a',hair:'buzz',hairC:'#6a645c',beard:'full',beardC:'#5a524a',hat:'beanie',hatC:'#4a3a2a',skin:'#b8865e',shoes:'boots',shoeC:'#2a1e16'}},\n"),
    (",face:'E',hair:'Hair_fade',hairC:'#141210',beard:'Beard_full'};",
     ",face:'E',hair:'Hair_fade',hairC:'#141210',beard:'Beard_full',look:{top:'tee',topC:'#e8e4dc',top2:'#e8e4dc',legs:'chinos',legC:'#1e1e22',hair:'fade',hairC:'#141210',beard:'full',beardC:'#141210',hat:'none',hatC:'#1e1e22',skin:'#5e3a24',shoes:'boots',shoeC:'#2a2420'}};"),
])
