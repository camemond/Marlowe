"""Marlowe - Bomber jacket (Ida's racks, 11 Dec 2026), after the 2D one: trim-coloured knit collar, cuffs and
waistband, a zip down the middle.

Runs the padded jacket's script (padded.py: the base sweatshirt copy, the kangaroo pocket removed, the zip strip and
the stand-up collar that clears the neck in every pose) with bomber changes:
  shell      plain nylon (no quilt), puffed 6 mm (the padded jacket is 12), a little sheen (roughness 0.6)
  knit       the collar, the cuffs and the waistband are rib knit in the trim colour (bomber_rib, top2 in the 3D page);
             the waistband is gathered 4% in toward the body, like a real bomber
  zip        a dark tape with a light zip line down it
  pocket     the bomber's sleeve pocket on the left upper arm: a flat box with a zip line along the top
Materials: bomber / bomber_rib / bomber_zip / bomber_pull.
Usage: python -I bomber.py "Marlowe player rigged.blend" out.blend
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "padded.py")).read()
def R(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:60])
    src = src.replace(a, b)
R('Q = make_mat("padj", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "padj_quilt.png"), "#2e3a2e"))', 'Q = make_mat("bomber", "#3a4a3a", 0.6)')
R('RIB = make_mat("padj_band", "#1e281e"); ZIP = make_mat("padj_zip", "#151a15", 0.6)',
  'RIB = make_mat("bomber_rib", "#2a2a2a", 0.95); ZIP = make_mat("bomber_zip", "#1a1a1a", 0.6); PULL = make_mat("bomber_pull", "#c9c4b8", 0.4)')
R('ob.name = ob.data.name = "Top_padded_jacket"', 'ob.name = ob.data.name = "Top_bomber"')
R('me.materials.append(ZIP)', 'me.materials.append(ZIP); me.materials.append(PULL)')
src = src.replace('MI["padj_band"]', 'MI["bomber_rib"]').replace('MI["padj_zip"]', 'MI["bomber_zip"]').replace('MI["padj"]', 'MI["bomber"]')
R('me.materials[i] = Q if m.name == "hoodie" else RIB', 'me.materials[i] = Q if m.name == "hoodie" else RIB')
R('    v.co += v.normal * (0.012 * (1 - 0.7 * near_neck))', '    v.co += v.normal * (0.006 * (1 - 0.7 * near_neck))')
# no quilt UVs: drop that block (plain nylon)
a = src[src.index("# quilt UVs"):src.index("bm.verts.index_update()")]
src = src.replace(a, "")
# the collar is all knit
R('f.material_index = MI["bomber"] if r == 0 else MI["bomber_rib"]', 'f.material_index = MI["bomber_rib"]')
EXTRA = r'''
# zip line: a light strip down the middle of the zip tape
zl = [[nv(l + n * 0.0047) for l, n in [hit_front(x, z) for x in (-0.0015, 0.0015)]] for z in zs]
for r in range(len(zs) - 1):
    bm.faces.new((zl[r][0], zl[r][1], zl[r + 1][1], zl[r + 1][0])).material_index = MI["bomber_pull"]
# waistband gathered in 4% toward the body (the knit hem band)
for v in bm.verts:
    if v.co.z < 0.97 and abs(v.co.x) < 0.25:
        v.co.x *= 0.96; v.co.y *= 0.96
# sleeve pocket on the left upper arm (the player's left = +x): a flat box on the arm's outer side, zip along the top
def hit_arm(x, a):
    d = Vector((0, math.sin(a), math.cos(a))); o = Vector((x, 0.0, 1.40))
    loc, n, _, _ = T.ray_cast(o + d * 0.3, -d, 0.4); return loc, n
P = [[hit_arm(x, a) for x in (0.41, 0.47)] for a in (-0.35, 0.35)]       # two angles round the arm (front to top)
if all(l is not None for row in P for l, _ in row):
    n_ = sum((n for row in P for _, n in row), Vector()).normalized()
    F = [[nv(l + n_ * 0.004) for l, _ in row] for row in P]; Bk = [[nv(l - n_ * 0.004) for l, _ in row] for row in P]
    bm.faces.new((F[0][0], F[0][1], F[1][1], F[1][0])).material_index = MI["bomber"]
    ring = [(0, 0), (0, 1), (1, 1), (1, 0)]
    for k in range(4):
        (r0, c0), (r1, c1) = ring[k], ring[(k + 1) % 4]
        bm.faces.new((F[r0][c0], F[r1][c1], Bk[r1][c1], Bk[r0][c0])).material_index = MI["bomber"]
    Z = [nv(F[1][c].co + (F[0][c].co - F[1][c].co) * 0.12 + n_ * 0.001) for c in (0, 1)] + [nv(F[1][c].co + (F[0][c].co - F[1][c].co) * 0.2 + n_ * 0.001) for c in (1, 0)]
    bm.faces.new(Z).material_index = MI["bomber_pull"]
'''
R("bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()",
  EXTRA + "bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()")
R('ob["item"] = "Padded jacket"', 'ob["item"] = "Bomber jacket"')
R('print("Top_padded_jacket",', 'print("Top_bomber",')
exec(compile(src, "padded.py (bomber)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "padded.py")})
