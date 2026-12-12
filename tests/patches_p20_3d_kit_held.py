"""Every held item on the 3D test character (12 Dec 2026, Cam: "How come I don't have every single items we've built in 3d on the test character").
The test character's kit had the fishing gear, the thrown items, the slingshot and washers, but not the bat, pipe, rebar,
hand wraps, wrist-rocket, nuts or ball bearings. They go in the kit now (pack first, bank once only 8 pack slots are left, the same room for fish the other 3D items keep; the bank
has no size limit). k3dKit runs every time the 3D test opens, so an existing test character gets them too; no reset.
The k3d_test check now matches the game's rule of keeping 8 pack slots free for fish, and also checks the held items.
Run: python3 -I tests/patches_p20_3d_kit_held.py"""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(path,a,b):
    s=open(path,encoding='utf-8').read();assert s.count(a)==1,(path,a[:70],s.count(a));open(path,'w',encoding='utf-8').write(s.replace(a,b))
rep(os.path.join(R,'index.html'),"['slingshot',1],['washers',300]];","['slingshot',1],['washers',300],['bat',1],['pipe',1],['rebar',1],['wraps',1],['rocket',1],['nuts',300],['bearings',300]];")
rep(os.path.join(R,'tests','k3d_test.py'),
 """    check('test character has every 3D item (pack first, then bank)', have == n3 and g.q("inv.filter(Boolean).length") == 28, (have, n3))""",
 """    check('test character has every 3D item (pack first, then bank, 8 pack slots left for fish)', have == n3 and g.q("freeSlots()") == 8, (have, n3, g.q("freeSlots()")))
    kit = g.q("K3D_KIT.filter(([id])=>!(countItem(id)||bank.some(b=>b.id===id))).map(k=>k[0])")
    check('test character has every held item (bat, pipe, rebar, wraps, slingshot, wrist-rocket, thrown items, ammo, rod, line, pins)', not kit and all(i in g.q("K3D_KIT.map(k=>k[0])") for i in ['bat','pipe','rebar','wraps','knuckles' if False else 'rocket','nuts','bearings']), kit)""")
rep(os.path.join(R,'index.html'),'if(!addItem(id,ITEMS[id].stack?n-have:1))bankAdd(id,ITEMS[id].stack?n-have:1);}}','const k=ITEMS[id].stack?n-have:1;if(!((ITEMS[id].stack&&countItem(id))||freeSlots()>8)||!addItem(id,k))bankAdd(id,k);}}')
print('ok')
