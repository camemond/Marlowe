"""p64 (17 Dec 2026, Cam: "Put it in"): the titanium machete, the level-40 melee weapon. Stats copy the OSRS rune scimitar
(Marlowe gear vs OSRS tiers): attack 45, strength 44, speed 4, Attack 40. Made at the bench at Fabrication 42 from 2 titanium scrap
(a rune scimitar is 2 bars). Shape: Cam's pick (C's clip-point blade, A's black rubber grip, 70 tris); finish: the plate
carrier's (Cam: "just put it back to plate carrier finish"). In 3D it is Held_machete, held and swung like the bat, pipe and rebar.
Guide rows (Attack, Fabrication), the 2D fallback icon and look-preview colour."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
a = " knuckles:{name:'Brass knuckles',value:90,ex:'Brass knuckles. Fast and hard.',eq:{slot:'weapon',att:29,str:28,speed:4,req:{attack:30}}},\n"
h = rep(h, a, a + " machete:{name:'Titanium machete',value:220,ex:'A titanium machete with a black rubber grip. Light for its length, and it holds an edge.',eq:{slot:'weapon',att:45,str:44,speed:4,req:{attack:40}}},\n")
h = rep(h, "['mh_ti',41,160,{moto:1,titan:3}],", "['mh_ti',41,160,{moto:1,titan:3}],['machete',42,170,{titan:2}],")
h = rep(h, "[41,'Titanium-plated helmet','','mh_ti',1],", "[41,'Titanium-plated helmet','','mh_ti',1],[42,'Titanium machete','','machete',1],")
h = rep(h, "[30,'Yard boss','Runs the rail yard. Level 30.',null,1]]},\n strength:",
        "[30,'Yard boss','Runs the rail yard. Level 30.',null,1],[40,'Titanium machete','Made with Fabrication.','machete',1]]},\n strength:")
h = rep(h, " pipe:rod('#6f767c',5),rebar:", " pipe:rod('#6f767c',5),machete:(g,L)=>{L(7,25,13,19,'#111',7);L(7,25,13,19,'#1d1e20',5);L(12,20,27,5,'#111',6);L(12,20,27,5,'#7d8894',4);L(13,21,27,6,'#c8ccd0',1);},rebar:")
h = rep(h, "rebar:'#6a5040',knuckles:'#c9a23a',", "rebar:'#6a5040',machete:'#7d8894',knuckles:'#c9a23a',")
h = rep(h, "if(['bat','pipe','rebar'].includes(eq.weapon.id)){g.strokeStyle='#111'", "if(['bat','pipe','rebar','machete'].includes(eq.weapon.id)){g.strokeStyle='#111'")
open(P, 'w', encoding='utf-8').write(h)
T = '3d-test/template.html'; t = open(T, encoding='utf-8').read()
t = rep(t, "const HELD_MELEE=new Set(['bat','pipe','rebar']),", "const HELD_MELEE=new Set(['bat','pipe','rebar','machete']),")
t = rep(t, "const HELD_HAND=new Set(['bat','pipe','rebar','bottle',", "const HELD_HAND=new Set(['bat','pipe','rebar','machete','bottle',")
t = rep(t, "const HELD_SET=['bat','pipe','rebar','bottle',", "const HELD_SET=['bat','pipe','rebar','machete','bottle',")
open(T, 'w', encoding='utf-8').write(t)
print('p64 ok')
