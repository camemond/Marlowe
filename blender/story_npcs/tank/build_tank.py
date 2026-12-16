"""Tank top (16 Dec 2026, the 2D top option `tank`; designed by Claude from the 2D drawing: a sleeveless top, bare shoulders and arms).
The approved story Top_plain (the fitted tee) with its shape unchanged, so the body under it uses Fit_plain. The body has no
shoulder tops (they are cut away under every shirt), so the tee's own cloth outside the tank's outline becomes the bare skin:
  - each armhole: the tee is cut by a plane from the strap's outer end (x XS at z 1.50) down to the armpit (x XA at z ZA); everything
    outside it (shoulder cap, sleeve) turns into skin
  - the neck: the front inside a scoop and the back inside a shallower one turn into skin
  - skin points that touch no cloth sink IN mm, so the tank's edge stands off the skin and the skin stays outside the body's own arm
Materials tank (the page tints it with the top colour) and skin.
Usage: python3 -I build_tank.py <models dir> <out.blend>   env SRC=<blend with a (reduced) Top_plain>, NAME (Top_tank)"""
import bpy, bmesh, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT = sys.argv[-2:]
SRC = os.environ.get('SRC', MD + '/Marlowe player story parts.blend'); NAME = os.environ.get('NAME', 'Top_tank')
XS, XA, ZA, IN = float(os.environ.get('XS', '.118')), float(os.environ.get('XA', '.185')), 1.265, .003
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(SRC, link=False) as (s, d): d.objects = ['Top_plain']
ob = d.objects[0]; bpy.context.scene.collection.objects.link(ob); ob.name = NAME; ob.data.name = NAME
ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
me = ob.data; me.materials.clear()
def mat(name, hexc):
    m = bpy.data.materials.new('_t'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); lin = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    bs.inputs['Base Color'].default_value = (*lin, 1); bs.inputs['Roughness'].default_value = .9; m.name = name; return m
me.materials.append(mat('tank', '#e8e4dc')); me.materials.append(mat('skin', '#c99a76'))
bm = bmesh.new(); bm.from_mesh(me)
def cut(co, no, keep):
    fr = [f for f in bm.faces if keep(f.calc_center_median())]      # only the faces near the cut, or the plane slices the whole shirt
    g = fr + list({e for f in fr for e in f.edges}) + list({v for f in fr for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=g, dist=1e-5, plane_co=co, plane_no=no)
# armholes: the plane through (XS, 1.50) and (XA, ZA), outward normal toward the arm
for s in (1, -1):
    a = Vector((s * XS, 0, 1.50)); b = Vector((s * XA, 0, ZA)); dv = b - a
    n = Vector((-dv.z, 0, dv.x)).normalized()
    if n.x * s < 0: n = -n
    cut(a, n, lambda c: c.x * s > .06 and c.z > ZA - .03)
    cut(Vector((0, 0, ZA)), Vector((0, 0, 1)), lambda c: c.x * s > XA - .04 and abs(c.z - ZA) < .05)       # and level at the armpit, so the side below it stays cloth
    for f in bm.faces:
        c = f.calc_center_median()
        if (c - a).dot(n) > 0 and c.z > ZA and c.x * s > 0: f.material_index = 1
# neck scoops (x, z polygons; front y < AXY, back y > AXY)
def scoop(poly, front):
    cx = 0; cz = sum(p[1] for p in poly) / len(poly); sides = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        n = Vector((q[1] - p[1], 0, -(q[0] - p[0]))).normalized()
        if n.x * (cx - p[0]) + n.z * (cz - p[1]) > 0: n = -n
        sides.append((Vector((p[0], 0, p[1])), n))
    side = lambda f: (f.calc_center_median().y < .009) == front
    for co, n in sides:
        fr = [f for f in bm.faces if side(f) and abs(f.calc_center_median().x) < .14 and f.calc_center_median().z > 1.33]
        g = fr + list({e for f in fr for e in f.edges}) + list({v for f in fr for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=g, dist=1e-5, plane_co=co, plane_no=n)
    for f in bm.faces:
        c = f.calc_center_median()
        if side(f) and abs(c.x) < .14 and all((c.x - co.x) * n.x + (c.z - co.z) * n.z < 0 for co, n in sides): f.material_index = 1
scoop([(-.028, 1.376), (.028, 1.376), (.052, 1.396), (.075, 1.44), (.082, 1.52), (-.082, 1.52), (-.075, 1.44), (-.052, 1.396)], True)
scoop([(0, 1.425), (.05, 1.44), (.08, 1.47), (.082, 1.52), (-.082, 1.52), (-.08, 1.47), (-.05, 1.44)], False)
# the cuts ran right across the faces they met: flat neighbours of one material join again
bmesh.ops.dissolve_limit(bm, angle_limit=.004, use_dissolve_boundaries=False, verts=list(bm.verts), edges=list(bm.edges), delimit={'MATERIAL', 'SHARP', 'SEAM'})
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.normal_update()
# the bare arm: the tee's sleeve is far wider than the arm, so skin points round the arm are drawn in onto the body's own arm
# (Head with Fit_plain; rays from the arm's axis) plus IN; over the shoulder, where the body is cut away, they shrink by the
# same share, easing to nothing toward the neck. The sleeve past XE is dropped: the body's arm shows from there.
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s_, d_): d_.objects = ['Head']
hd = d_.objects[0]; HV = [k.co.copy() for k in hd.data.shape_keys.key_blocks['Fit_plain'].data]
BT = BVHTree.FromPolygons(HV, [list(p.vertices) for p in hd.data.polygons])
bh = RIG.data.bones['upper_arm.L']; AY, AZ = bh.head_local.y, bh.head_local.z; XE = .345
print('arm axis y %.3f z %.3f' % (AY, AZ))
sk = [v for v in bm.verts if v.link_faces and all(f.material_index == 1 for f in v.link_faces)]
def hit(v):
    o = Vector((v.co.x, AY, AZ)); dv = v.co - o; L = dv.length
    if L < 1e-6: return None
    h = BT.ray_cast(o, dv / L, L + .02)
    return (o, dv / L, L, (h[0] - o).length) if h[0] is not None else None
ks = [h[3] / h[2] for h in (hit(v) for v in sk if abs(v.co.x) > .33) if h]
K = sorted(ks)[len(ks) // 2] if ks else .7
print('arm / sleeve radius %.2f over %d points' % (K, len(ks)))
sm = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, t)))
for v in sk:
    ax = abs(v.co.x)
    if ax < .15: v.co -= v.normal * IN; continue
    o = Vector((v.co.x, AY, AZ)); dv = v.co - o; L = dv.length; h = hit(v)
    r = h[3] + IN if h and h[3] < L else L * (1 + (K - 1) * sm((ax - .15) / .13))
    v.co = o + dv / L * min(L, r)
# seamless joins (16 Dec, Cam: "the arms and neck connection need to be seamless"): the tank's own skin stays only where the body
# has none (the cut-away shoulder tops). Everywhere the body's skin lies right under it (the neck and chest in the scoops, the arm
# past the shoulder, the side under the arm) the tank's skin is dropped and the real body shows; the points left on the open edge
# are put ON the body's surface with the body's own weights and normals, so the two skins meet with no step and move as one.
import mathutils
hb = bmesh.new()
for c in HV: hb.verts.new(c)
hb.verts.ensure_lookup_table()
for pl in hd.data.polygons:
    try: hb.faces.new([hb.verts[k] for k in pl.vertices])
    except ValueError: pass
bmesh.ops.triangulate(hb, faces=hb.faces[:]); hb.normal_update(); hb.faces.ensure_lookup_table()
HB = BVHTree.FromBMesh(hb)
NEAR = float(os.environ.get('NEAR', '.008'))
dist = {v: (HB.find_nearest(v.co, .05)[3] or 9) for v in bm.verts}
kill = [f for f in bm.faces if f.material_index == 1 and (abs(f.calc_center_median().x) < .105 or all(dist[v] < NEAR for v in f.verts))]
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# small islands of skin left alone in the middle of the body go too
seen = set()
for f0 in [f for f in bm.faces if f.material_index == 1]:
    if f0 in seen: continue
    st = [f0]; isl = []; seen.add(f0)
    while st:
        g = st.pop(); isl.append(g)
        for e in g.edges:
            for h2 in e.link_faces:
                if h2 not in seen and h2.material_index == 1: seen.add(h2); st.append(h2)
    if len(isl) < 6 and not any(l.material_index == 0 for f in isl for v in f.verts for l in v.link_faces): bmesh.ops.delete(bm, geom=isl, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
names = {g.index: g.name for g in hd.vertex_groups}
JOIN = {}
for v in bm.verts:
    if not v.is_boundary or not all(f.material_index == 1 for f in v.link_faces): continue
    c, n, fi, dd = HB.find_nearest(v.co, .08)
    if c is None: continue
    f = hb.faces[fi]; w3 = mathutils.interpolate.poly_3d_calc([q.co for q in f.verts], c)
    nn = sum((q.normal * w for q, w in zip(f.verts, w3)), Vector()).normalized()
    acc = {}
    for q, w in zip(f.verts, w3):
        for g in hd.data.vertices[q.index].groups:
            if names[g.group] in RIG.data.bones: acc[names[g.group]] = acc.get(names[g.group], 0) + g.weight * w
    v.co = c; JOIN[v] = (nn, sorted(acc.items(), key=lambda a: -a[1])[:4])
print('skin points joined to the body:', len(JOIN))
hb.free()
bm.normal_update(); bm.verts.index_update()
JI = {v.index: d for v, d in JOIN.items()}
bpy.data.objects.remove(hd)
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
for i_, (nn, ws) in JI.items():
    for g in list(me.vertices[i_].groups): ob.vertex_groups[g.group].remove([i_])
    tot = sum(w for _, w in ws)
    for nm, w in ws: (ob.vertex_groups.get(nm) or ob.vertex_groups.new(name=nm)).add([i_], w / tot, 'REPLACE')
me.update()
nrm = [v.normal.copy() for v in me.vertices]
for i_, (nn, ws) in JI.items(): nrm[i_] = nn
me.normals_split_custom_set_from_vertices([tuple(n) for n in nrm])
print('TANK tris', sum(len(p.vertices) - 2 for p in me.polygons), 'cloth', sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == 0), 'skin', sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == 1))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
