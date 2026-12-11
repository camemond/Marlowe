"""Marlowe - Puffer jacket (Ida's racks, 11 Dec 2026), after the 2D one: rounded and puffy, horizontal baffles, a
tall stand collar.

Runs the padded jacket's script (padded.py: the base sweatshirt copy, pocket removed, zip strip, stand-up collar that
clears the neck in every pose) with puffer changes:
  baffles    real ones: the torso is cut by level planes every 11 cm (z 0.97 up) and each sleeve by planes across the
             arm every 11 cm (the T-pose arm runs along x); the whole shell puffs out 2.2 cm, then the seam lines are
             pulled back in 1.2 cm, so each baffle bulges between seams. A quilt texture (darker at each seam) is lined
             up with the cuts.
  shell      nylon with a soft sheen (roughness 0.45)
  collar     taller (6 cm) and thicker (2 cm), baffled like the body
Materials: puffer (tinted by the top colour) / puffer_band / puffer_zip.
Usage: python -I puffer.py "Marlowe player rigged.blend" out.blend
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "padded.py")).read()
def R(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:60])
    src = src.replace(a, b)
R('Q = make_mat("padj", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "padj_quilt.png"), "#2e3a2e"))',
  'Q = make_mat("puffer", "#ffffff", 0.45, tex=quilt_png(os.path.join(HERE, "puffer_quilt.png"), "#ffffff"))')
R('RIB = make_mat("padj_band", "#1e281e"); ZIP = make_mat("padj_zip", "#151a15", 0.6)',
  'RIB = make_mat("puffer_band", "#1e1e22", 0.6); ZIP = make_mat("puffer_zip", "#151518", 0.5)')
R('ob.name = ob.data.name = "Top_padded_jacket"', 'ob.name = ob.data.name = "Top_puffer"')
src = src.replace('MI["padj_band"]', 'MI["puffer_band"]').replace('MI["padj_zip"]', 'MI["puffer_zip"]').replace('MI["padj"]', 'MI["puffer"]')
# baffle cuts, then the puff, then the seams pulled back in
R('''# puff: 1.2 cm out''', '''# baffle cuts
P = 0.11; SEAM = set()
def region(f, torso):
    vs = [v.co for v in f.verts]
    return all(abs(c.x) < 0.25 or c.z < 1.22 for c in vs) if torso else all(abs(c.x) > 0.22 and c.z > 1.24 for c in vs)
for k in range(1, 5):                                   # torso: z = 0.97 + k*P up to 1.41
    z = 0.97 + k * P
    geom = [f for f in bm.faces if region(f, True) and f.material_index == MI["puffer"]]
    geom = list({e for f in geom for e in f.edges}) + geom + list({v for f in geom for v in f.verts})
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((0, 0, z)), plane_no=Vector((0, 0, 1)))
    SEAM |= {g for g in res["geom_cut"] if isinstance(g, bmesh.types.BMVert)}
for s in (1, -1):                                       # sleeves: across the arm, |x| = 0.25 + k*P
    for k in range(0, 4):
        x = s * (0.25 + k * P)
        geom = [f for f in bm.faces if region(f, False) and f.material_index == MI["puffer"]]
        geom = list({e for f in geom for e in f.edges}) + geom + list({v for f in geom for v in f.verts})
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((x, 0, 0)), plane_no=Vector((1, 0, 0)))
        SEAM |= {g for g in res["geom_cut"] if isinstance(g, bmesh.types.BMVert)}
bm.normal_update()
# puff: 1.2 cm out''')
R('    v.co += v.normal * (0.012 * (1 - 0.7 * near_neck))',
  '    v.co += v.normal * ((0.022 - (0.012 if v in SEAM else 0.0)) * (1 - 0.7 * near_neck))')
R("        else: u, v = math.atan2(co.x, -co.y) * 0.15, co.z", "        else: u, v = math.atan2(co.x, -co.y) * 0.15, co.z - 0.97")
R("        if sleeve: u, v = math.atan2(co.y, co.z - 1.41) * 0.08, abs(co.x)", "        if sleeve: u, v = math.atan2(co.y, co.z - 1.41) * 0.08, abs(co.x) - 0.25")
R("        l[uvl].uv = (u / 0.06, v / 0.06)", "        l[uvl].uv = (u / P, v / P)")
R('c = f.calc_center_median(); sleeve = abs(c.x) > 0.22 and c.z > 1.25', 'c = f.calc_center_median(); sleeve = abs(c.x) > 0.25 and c.z > 1.24')
R('for dz in (0.0, 0.025, 0.05):', 'for dz in (0.0, 0.03, 0.06):')
R('outer.append(nv(NC + d * (r + 0.012 - 0.003 * (dz / 0.05)) + Vector((0, 0, z))))',
  'outer.append(nv(NC + d * (r + 0.02 - 0.004 * (dz / 0.06)) + Vector((0, 0, z))))')
R('f.material_index = MI["puffer"] if r == 0 else MI["puffer_band"]', 'f.material_index = MI["puffer"]')
R('ob["item"] = "Padded jacket"', 'ob["item"] = "Puffer jacket"')
R('print("Top_padded_jacket",', 'print("Top_puffer",')
exec(compile(src, "padded.py (puffer)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "padded.py")})
