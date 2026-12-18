"""p65 (17 Dec 2026, Cam: "Put the set in"): the level-40 coyote Marksmanship set.
Cam's picks: shooting jacket B (429), brush pants B (298), laced arm guard C (310), trapper cap B leather crown (160)
(blender/marksman/coyote; all designed by Claude, the cap from Cam's photo). Stats like OSRS green d'hide (Cam: "Use these"):
  coy_jacket  body  rng 15 def 32  Marksmanship 40, Defence 40   Crafting 44: 3 coyote pelts + 2 canvas, 160 XP
  coy_pants   legs  rng 8  def 14  Marksmanship 40, Defence 40   Crafting 42: 2 pelts + 2 canvas, 130 XP
  coy_guard   hands rng 8  def 3   Marksmanship 40               Crafting 41: 1 pelt + 2 leather scraps, 110 XP
  coy_cap     head  rng 4  def 8   Marksmanship 40               Crafting 40: 2 pelts, 100 XP
Pelts are the coyotes' existing drop (30%), used as they are (Cam: "Use pelts directly").
3D: the jacket has the padded jacket's track shape (body on Fit_track); the arm guard replaces the hands and its bracer takes
Fit_shooting_jacket under either Marksmanship jacket, else the worn top's key; the cap hides the hair (not the beard,
sunglasses or chain). Icons: blender/icons3d/icons64/coy_*.png."""
import base64, io, json
from PIL import Image
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)
# ---------------- page
P = '3d-test/template.html'; t = open(P, encoding='utf-8').read()
t = rep(t, "jacket:['Top_padded_jacket'],mask:['Ski_mask']};",
        "jacket:['Top_padded_jacket'],mask:['Ski_mask'],\n  /* level-40 coyote set (17 Dec 2026, p65) */coy_jacket:['Top_coyote_jacket'],coy_pants:['Pants_coyote'],coy_guard:['Gloves_coyote'],coy_cap:['Cap_coyote']};")
t = rep(t, "mlg_pad:['Bottom_jeans'],lgloves:['Hands'],gloves:['Hands']};",
        "mlg_pad:['Bottom_jeans'],lgloves:['Hands'],gloves:['Hands'],coy_jacket:['Top_hoodie'],coy_pants:['Bottom_jeans'],coy_guard:['Hands']};")
t = rep(t, "  const hairN=HIDE_HAIR.has(head)?null:HAIR3D[L.hair]||null,",
        "  const hairN=HIDE_HAIR.has(head)||head==='coy_cap'?null:HAIR3D[L.hair]||null,/* the coyote trapper covers the hair; beard, shades and chain stay */")
t = rep(t, "const JFIT={cjacket:'Fit_collared',jacket:'Fit_track'}", "const JFIT={cjacket:'Fit_collared',jacket:'Fit_track',coy_jacket:'Fit_track'}")
a = "  /* long hair (15 Dec 2026): a haircut that hangs below the head"
t = rep(t, a, """  /* coyote arm guard (p65): the bracer has Fit_<top> keys and Fit_shooting_jacket, which also fits the padded jacket (same shape) */
  {const ids=Object.values(eq||{}),gk=ids.some(id=>id==='coy_jacket'||id==='jacket')?'Fit_shooting_jacket':fk;
    root.traverse(o=>{if(o.morphTargetInfluences&&o.morphTargetDictionary&&(o.name==='Gloves_coyote'||(o.parent&&o.parent.name==='Gloves_coyote'))){o.morphTargetInfluences.fill(0);const i=o.morphTargetDictionary[gk];if(i!==undefined)o.morphTargetInfluences[i]=1;}});}
""" + a)
open(P, 'w', encoding='utf-8').write(t)
# ---------------- game
P = 'index.html'; h = open(P, encoding='utf-8').read()
a = "mlg_pad:{name:'Padded pants',value:85,ex:'Quilted pants to match the padded jacket.',eq:{slot:'legs',rng:6,def:8,req:{marks:30,defence:30}}},"
h = rep(h, a, a + "coy_jacket:{name:'Coyote shooting jacket',value:160,ex:'Coyote leather, dark at the shoulders and forearms, with a recoil pad on each shoulder.',eq:{slot:'body',rng:15,def:32,req:{marks:40,defence:40}}},"
        "coy_pants:{name:'Coyote brush pants',value:130,ex:'Waxed canvas faced with coyote leather below the knee.',eq:{slot:'legs',rng:8,def:14,req:{marks:40,defence:40}}},"
        "coy_guard:{name:'Coyote arm guard',some:1,value:90,ex:'A laced coyote leather bracer for the bow arm, and gloves to match.',eq:{slot:'hands',rng:8,def:3,req:{marks:40}}},"
        "coy_cap:{name:'Coyote trapper cap',value:80,ex:'A leather crown with coyote fur flaps. Warm.',eq:{slot:'head',rng:4,def:8,req:{marks:40}}},")
h = rep(h, "pelt:{name:'Coyote pelt',value:12,ex:'A rough coyote pelt. Manny might take it.'}",
        "pelt:{name:'Coyote pelt',value:12,ex:'A rough coyote pelt. It can be sewn into leather gear, or sold to Manny.'}")
a = "['mlg_pad',30,85,{canvas:2,cloth:2}],"
h = rep(h, a, a + "['coy_cap',40,100,{pelt:2}],['coy_guard',41,110,{pelt:1,lscrap:2}],['coy_pants',42,130,{pelt:2,canvas:2}],['coy_jacket',44,160,{pelt:3,canvas:2}],")
# skill guide rows (Defence, Marksmanship, Crafting)
h = rep(h, "[30,'Padded jacket and padded pants','Marksmanship armor. Need Marksmanship 30 too. Crafting.','jacket',1]]},",
        "[30,'Padded jacket and padded pants','Marksmanship armor. Need Marksmanship 30 too. Crafting.','jacket',1],[40,'Coyote shooting jacket and brush pants','Marksmanship armor. Need Marksmanship 40 too. Crafting, from coyote pelts.','coy_jacket',1]]},")
h = rep(h, "[30,'Padded jacket and padded pants','Light armor. Crafting. The pants need Defence 30 too.','jacket',1]]},",
        "[30,'Padded jacket and padded pants','Light armor. Crafting. The pants need Defence 30 too.','jacket',1],[40,'Coyote shooting jacket, brush pants, arm guard and trapper cap','Light armor from coyote pelts. Crafting. The jacket and pants need Defence 40 too.','coy_jacket',1]]},")
h = rep(h, "[30,'Padded jacket, padded pants, wrist-rocket','','jacket',1]]}};",
        "[30,'Padded jacket, padded pants, wrist-rocket','','jacket',1],[40,'Coyote trapper cap','From coyote pelts. Coyotes in the park drop them.','coy_cap',1],[41,'Coyote arm guard','From a coyote pelt and leather scraps.','coy_guard',1],[42,'Coyote brush pants','From coyote pelts and canvas.','coy_pants',1],[44,'Coyote shooting jacket','From coyote pelts and canvas.','coy_jacket',1]]}};")
M = {}
for k in ('coy_jacket', 'coy_pants', 'coy_guard', 'coy_cap'):
    b = io.BytesIO(); Image.open('blender/icons3d/icons64/%s.png' % k).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(b, 'PNG', optimize=True)
    M[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
a = "\nfunction icon3d(src){"
h = rep(h, a, "\nObject.assign(ICON3D," + json.dumps(M, separators=(',', ':')) + ");   /* p65: coyote set */" + a)
open(P, 'w', encoding='utf-8').write(h); print('p65 ok')
