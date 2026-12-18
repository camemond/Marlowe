"""p69b (18 Dec 2026, Cam: "rocks should fall from 100% health to 80% health. none during alternating attacks phase. for last 30%
rocks fall again on top of the alternating attacks, this time including melee"). Falling rocks only in phases 1 and 3."""
P = 'index.html'; h = open(P, encoding='utf-8').read()
a = " if(--INNO.rt<=0){innoRocks();INNO.rt=INNO.ph===1?16:INNO.ph===2?12:8;}"
assert h.count(a) == 1
h = h.replace(a, " if(INNO.ph!==2&&--INNO.rt<=0){innoRocks();INNO.rt=INNO.ph===1?16:8;}   /* p69b: no rocks while he alternates at his rack */")
open(P, 'w', encoding='utf-8').write(h); print('p69b ok')
