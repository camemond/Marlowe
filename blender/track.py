"""Marlowe - Track jacket (Ida's racks, 11 Dec 2026), after the 2D one: a white zip line, a trim-coloured collar,
two trim stripes down the outside of each sleeve.

Runs the padded jacket's script (padded.py: the base sweatshirt copy, pocket removed, zip strip, stand-up collar that
clears the neck in every pose) with track changes:
  shell      smooth tricot with a little sheen (roughness 0.5), only 3 mm off the sweatshirt (it's thin)
  collar     a lower stand (2 rows), all trim colour; cuffs and hem band in the trim colour
  zip        a white zip strip
  stripes    two 9 mm stripes 1.6 cm apart, from the collar over the shoulder down the outside of each sleeve
             (the top of the arm in the T-pose) to the cuff, 2.5 mm off the sleeve
Materials: track / track_trim (top2 in the 3D page) / track_zip.
Usage: python -I track.py "Marlowe player rigged.blend" out.blend
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "padded.py")).read()
def R(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:60])
    src = src.replace(a, b)
R('Q = make_mat("padj", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "padj_quilt.png"), "#2e3a2e"))', 'Q = make_mat("track", "#1e2a4a", 0.5)')
R('RIB = make_mat("padj_band", "#1e281e"); ZIP = make_mat("padj_zip", "#151a15", 0.6)',
  'RIB = make_mat("track_trim", "#e8e4dc", 0.5); ZIP = make_mat("track_zip", "#e8e4dc", 0.4)')
R('ob.name = ob.data.name = "Top_padded_jacket"', 'ob.name = ob.data.name = "Top_track"')
src = src.replace('MI["padj_band"]', 'MI["track_trim"]').replace('MI["padj_zip"]', 'MI["track_zip"]').replace('MI["padj"]', 'MI["track"]')
R('    v.co += v.normal * (0.012 * (1 - 0.7 * near_neck))', '    v.co += v.normal * (0.003 * (1 - 0.7 * near_neck))')
a = src[src.index("# quilt UVs"):src.index("bm.verts.index_update()")]
src = src.replace(a, "")
R('G = [[hit_front(x, z) for x in (-0.009, 0.009)] for z in zs]', 'G = [[hit_front(x, z) for x in (-0.004, 0.004)] for z in zs]')
R('for dz in (0.0, 0.025, 0.05):', 'for dz in (0.0, 0.018, 0.036):')
R('f.material_index = MI["track"] if r == 0 else MI["track_trim"]', 'f.material_index = MI["track_trim"]')
EXTRA = r'''
# sleeve stripes: rays straight down onto the shoulder and the top of the arm (T-pose), two strips per side
SL = [v.co for v in bm.verts if v.co.z > 1.3]
XMAX = max(abs(p.x) for p in SL) - 0.07          # stop at the cuff
bm.faces.ensure_lookup_table(); FACES0 = list(bm.faces); STRIPE = []
def hit_top(x, y):
    loc, n, fi, _ = T.ray_cast(Vector((x, y, 2.5)), Vector((0, 0, -1)), 3.0); return (loc, n, fi) if loc is not None else (None, None, None)
def nvf(p, fi):
    """a new point weighted like the surface it sits on (inverse-distance blend of the hit face's corners), so it
    bends with the sleeve at the shoulder instead of snapping to one nearest vertex"""
    v = bm.verts.new(p); STRIPE.append(v); acc = {}; tot = 0.0
    for c in FACES0[fi].verts:
        w0 = 1.0 / max(1e-4, (c.co - p).length); tot += w0
        for g, w in WT.get(c.index, {}).items(): acc[g] = acc.get(g, 0.0) + w * w0
    for g, w in acc.items(): v[dl][g] = w / tot
    return v
SGI = ob.vertex_groups.new(name="stripe_fit").index
for s in (1, -1):
    xs = [s * (0.115 + (XMAX - 0.115) * k / 23) for k in range(24)]
    for y0 in (-0.008, 0.008):
        rows = []
        for x in xs:
            L = [hit_top(x, y0 + dy) for dy in (-0.0045, 0.0045)]
            if any(l is None for l, _, _ in L): continue
            rows.append([nvf(l + n * 0.0025, fi) for l, n, fi in L])
        for r in range(len(rows) - 1):
            q = (rows[r][0], rows[r][1], rows[r + 1][1], rows[r + 1][0]) if s > 0 else (rows[r][1], rows[r][0], rows[r + 1][0], rows[r + 1][1])
            bm.faces.new(q).material_index = MI["track_trim"]
for v in STRIPE: v[dl][SGI] = 1.0
'''
R("bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()",
  EXTRA + "bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()")
R('ob["item"] = "Padded jacket"', 'ob["item"] = "Track jacket"')
# the stripes cross the shoulder, where the decimated sleeve bends differently from points blended inside its big
# faces: fit them to the relaxed pose (invert the skinning for each stripe point, 4 rounds) so they lie 2.5 mm off the
# sleeve as worn (the T-pose rest is then a little off, which nobody sees)
src += r"""
from mathutils import Matrix
from mathutils.bvhtree import BVHTree as _BVH
RIG = ob.parent; G = {g.index: g.name for g in ob.vertex_groups}
SG = [v.index for v in me.vertices if any(G[g.group] == "stripe_fit" for g in v.groups)]
RIG.animation_data_create()
POSES = [("Relaxed", 1)] * 3 + [("Walk", f) for f in (1, 7, 14, 20)] + [("Jog", f) for f in (1, 5, 10, 14)]
def blend_m(vi):
    M = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0))); t = 0.0
    for g in me.vertices[vi].groups:
        pb = RIG.pose.bones.get(G[g.group])
        if pb is None or g.weight == 0: continue
        m = (pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3(); M = M + m * g.weight; t += g.weight
    return M * (1.0 / t)
SS = set(SG)
for rnd in range(6):
    acc = {vi: Vector() for vi in SG}; worst = {}
    for act, fr in POSES:
        RIG.animation_data.action = bpy.data.actions[act]; sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).to_mesh()
        body = [p for p in em.polygons if not (set(p.vertices) & SS)]
        B = _BVH.FromPolygons([v.co.copy() for v in em.vertices], [tuple(p.vertices) for p in body])
        for vi in SG:
            cur = em.vertices[vi].co.copy(); loc, n, _, d = B.find_nearest(cur)
            worst[act] = max(worst.get(act, 0), d)
            acc[vi] += blend_m(vi).inverted() @ (loc + n * 0.006 - cur)
        ob.evaluated_get(dg).to_mesh_clear()
    for vi in SG: me.vertices[vi].co += acc[vi] / len(POSES)
    me.update()
    print("stripe fit round", rnd, {k: round(v, 4) for k, v in worst.items()})
ob.vertex_groups.remove(ob.vertex_groups["stripe_fit"])
RIG.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=OUT)
"""
R('print("Top_padded_jacket",', 'print("Top_track",')
exec(compile(src, "padded.py (track)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "padded.py")})
