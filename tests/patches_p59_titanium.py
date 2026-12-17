"""p59 (17 Dec 2026): level-40 titanium, the rules side (Cam: tier 40 is titanium for melee; titanium scrap comes from new wrecks
by the scrappers' camp, cut with a new angle grinder; "use both pickups, more detail").
  - Titanium scrap (Salvage 40, angle grinder) from two wrecked pickups hauling titanium, in a clearing just west of the
    scrappers' camp at the end of Old Sable Road (prop type 'tiwreck', v 0 upright / 1 on its side).
  - Angle grinder: Fabrication 38 at the bench (2 steel, 1 broken electronics, 1 wire); tool tier 4 (cuts everything lower too).
  - Titanium-plated helmet (Fab 41), leg guards (43), plate carrier (44); Defence 40; slash defence of OSRS rune:
    full helm 32, platelegs 49, platebody 80 (Marlowe gear vs OSRS tiers doc).
  - Skill guide rows (Salvage, Fabrication, Defence), 2D fallback icons (the 3D icons come later)."""
P = 'index.html'
h = open(P, encoding='utf-8').read()
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)

# items
a = " lg_brass:{name:'Brass leg guards',value:100,ex:'Brass shin plates and knee pads.',eq:{slot:'legs',def:31,req:{defence:30}}},\n"
h = rep(h, a, a +
    " mh_ti:{name:'Titanium-plated helmet',value:260,ex:'Heat-tinted titanium plates, a tinted visor and bars across it.',eq:{slot:'head',def:32,req:{defence:40}}},\n"
    " pc_ti:{name:'Titanium plate carrier',value:240,ex:'Titanium plates, blued and gold at the edges where they were cut.',eq:{slot:'body',def:80,req:{defence:40}}},\n"
    " lg_ti:{name:'Titanium leg guards',value:150,ex:'Titanium shin plates and knee pads. Light for what they stop.',eq:{slot:'legs',def:49,req:{defence:40}}},\n")
a = " brass:{name:'Brass scrap',some:1,value:20,ex:'Old brass fittings.'},\n"
h = rep(h, a, a + " titan:{name:'Titanium scrap',some:1,value:30,ex:'Cut titanium tube. The heat of the cut left it gold and blue.'},\n")
a = " hacksaw:{name:'Hacksaw',value:45,ex:'Cuts through iron and brass.'},\n"
h = rep(h, a, a + " grinder:{name:'Angle grinder',value:80,ex:'A cordless angle grinder with a cutting disc. Cuts through titanium.'},\n")

# salvage node, tools
h = rep(h, "brass:{skill:'salvage',lvl:30,xp:65,tool:3,verb:'Salvage',loot:[['brass',1]]}};",
        "brass:{skill:'salvage',lvl:30,xp:65,tool:3,verb:'Salvage',loot:[['brass',1]]},\n titan:{skill:'salvage',lvl:40,xp:80,tool:4,verb:'Salvage',loot:[['titan',1]]}};")
h = rep(h, "const TOOLN=['','pliers','a crowbar','a hacksaw'];", "const TOOLN=['','pliers','a crowbar','a hacksaw','an angle grinder'];")
h = rep(h, "const toolTier=()=>countItem('hacksaw')?3:", "const toolTier=()=>countItem('grinder')?4:countItem('hacksaw')?3:")
h = rep(h, "['','pliers','crowbar','hacksaw'][action.d.tool]", "['','pliers','crowbar','hacksaw','grinder'][action.d.tool]")

# recipes and guides
h = rep(h, "['pc_brass',34,150,{brass:5}]],",
        "['pc_brass',34,150,{brass:5}],['grinder',38,110,{steel:2,elec:1,wire:1}],['mh_ti',41,160,{moto:1,titan:3}],['lg_ti',43,150,{titan:3}],['pc_ti',44,200,{titan:5}]],")
h = rep(h, "[34,'Brass plate carrier','','pc_brass',1]]},",
        "[34,'Brass plate carrier','','pc_brass',1],[38,'Angle grinder','','grinder',1],[41,'Titanium-plated helmet','','mh_ti',1],[43,'Titanium leg guards','','lg_ti',1],[44,'Titanium plate carrier','','pc_ti',1]]},")
h = rep(h, "[30,'Brass plate carrier, leg guards and plated helmet','Made with Fabrication.','pc_brass',1],",
        "[30,'Brass plate carrier, leg guards and plated helmet','Made with Fabrication.','pc_brass',1],[40,'Titanium plate carrier, leg guards and plated helmet','Made with Fabrication.','pc_ti',1],")
h = rep(h, "Hacksaws are made with Fabrication.',rows:", "Hacksaws and angle grinders are made with Fabrication.',rows:")
h = rep(h, "[30,\"Brass drainpipes in the alley by Rosie's\",'Cut them for brass. Hacksaw.','src_pipe',1]]},",
        "[30,\"Brass drainpipes in the alley by Rosie's\",'Cut them for brass. Hacksaw.','src_pipe',1],[40,\"Wrecked pickups by the scrappers' camp\",'Cut their load for titanium. Angle grinder.','titan',1]]},")

# 2D fallback icons (light blue for the heat tint)
h = rep(h, "brass:['#c9a23a','#9a7a26','#efd27a']};", "brass:['#c9a23a','#9a7a26','#efd27a'],ti:['#7d8894','#5c6670','#86aed0']};")
h = rep(h, "pc_brass:'brass'},GLEG={", "pc_brass:'brass',pc_ti:'ti'},GLEG={")
h = rep(h, "lg_brass:'brass'},cjDet=", "lg_brass:'brass',lg_ti:'ti'},cjDet=")
h = rep(h, "mh_brass:'brass'};\nconst ICS=", "mh_brass:'brass',mh_ti:'ti'};\nconst ICS=")
h = rep(h, "ICS.pc_brass=IC('brass').car;", "ICS.pc_brass=IC('brass').car;ICS.pc_ti=IC('ti').car;")
h = rep(h, "ICS.lg_brass=IC('brass').leg;", "ICS.lg_brass=IC('brass').leg;ICS.lg_ti=IC('ti').leg;")
h = rep(h, "ICS.mh_brass=IC('brass').hel;}", "ICS.mh_brass=IC('brass').hel;ICS.mh_ti=IC('ti').hel;}")
h = rep(h, "brass:scrap('#c9a23a'),\n", "brass:scrap('#c9a23a'),titan:scrap('#86aed0'),\n")
a = "hacksaw:(g,L)=>{"
h = rep(h, a, "grinder:(g,L)=>{L(6,22,20,12,'#4a4e54',6);L(18,13,24,7,'#2a2a2c',4);g.fillStyle='#5e5650';g.beginPath();g.arc(23,15,7,0,7);g.fill();g.fillStyle='#b8bcc0';g.fillRect(22,14,2,2);},\n " + a)

# the two pickups, in a clearing just west of the camp's barricade (final map coordinates, after Old Sable Road was pushed east)
a = "/* ---------- scenes: the Golden Lantern kitchen ---------- */\n"
h = rep(h, a,
    "/* p59: two wrecked pickups that were hauling titanium, in a clearing west of the scrappers' camp (Salvage 40, angle grinder) */\n"
    "{for(let y=78;y<=85;y++)for(let x=98;x<=105;x++){const i=y*N+XO+x;if(tile[i]!==OLDRD)tile[i]=DIRT;block[i]=0;}\n"
    " for(let k=objs.length-1;k>=0;k--){const o=objs[k];if(o.kind==='p'&&o.x1>=98&&o.x1<=105&&o.y1>=78&&o.y1<=85&&['tree','bare','bush','thorn','debris','sbush'].includes(o.type))objs.splice(k,1);}\n"
    " const TW=(x,y,o)=>{const p=prop('tiwreck',x,y,Object.assign({name:'Wrecked pickup',h:40,node:'titan',dep:0},o));return p;};\n"
    " TW(99,79,{x2:103,y2:80,v:0,ex:'A big pickup, rusted through, sitting on its rims. The load in the bed is titanium tube, gold and blue where it was cut.'});\n"
    " TW(99,82,{x2:104,y2:83,v:1,ex:'A pickup on its side. Its load of titanium slid out across the dirt and nobody here has a way to cut it.'});}\n" + a)
open(P, 'w', encoding='utf-8').write(h); print('p59 ok')
