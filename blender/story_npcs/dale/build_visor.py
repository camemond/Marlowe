"""Dale's Kwik Stop visor (15 Dec 2026, Cam: "make Dale a visor with the Quikmart logo on it. Based on our hat").
Built from the thrift Snapback's script (blender/thrift_hats/build_snapback.py): the same head fit, band line and flat bill, but no
crown: a stiff headband (tall upright front panel carrying the logo patch, tapering round the sides) closed at the back by a strap.
The buzz cut shows on top, so no hair cut key and no scalp patch are needed; the band sits 7 mm outside the hair.
Colours are baked (Dale's teal, the Kwik Stop patch from tex_visor.py): materials visor, visor_logo, visor_under, visor_band.
LEVEL hi | lo. Usage: python3 -I build_visor.py <models dir> <tex dir> <out.blend>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, TEX, OUT = sys.argv[-3:]; LO = os.environ.get('LEVEL', 'hi') == 'lo'
NAME = 'Hat_visor'
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = ['Head', 'Hair_buzz']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers): o.modifiers.remove(m)
dg = bpy.context.evaluated_depsgraph_get()
TH = BVHTree.FromObject(d.objects[0], dg); TB = BVHTree.FromObject(d.objects[1], dg)
C = Vector((0, 0.0, 1.66))
def D(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def rfit(az, el):
    d = D(az, el); h = TB.ray_cast(C + d * .4, -d, .5)
    if h[0]: return (h[0] - C).length + .007
    h = TH.ray_cast(C + d * .4, -d, .5)
    return (h[0] - C).length + .009 if h[0] else .12
def bandz(y): return 1.676 - .22 * y
def band_el(az):
    lo, hi = -30.0, 80.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > bandz(p.y): hi = m
        else: lo = m
    return (lo + hi) / 2
def at_height(az, z):  # point on the fitted surface at this angle and height
    lo, hi = -30.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    m = (lo + hi) / 2; return C + D(az, m) * rfit(az, m)
def wrap(a): return ((a + 180) % 360) - 180
def height(az):  # band height: tall front panel, tapering round the sides to the strap at the back
    a = abs(wrap(az))
    if a <= 55: return .046
    if a <= 120: t = (a - 55) / 65; return .046 + (.02 - .046) * (t * t * (3 - 2 * t))
    return .02
STEP = 30 if LO else 20
AZ = [wrap(k * STEP) for k in range(360 // STEP)]
ROWS = [0, 1] if LO else [0, .5, 1]
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m; return f
G = []
for az in AZ:
    el = band_el(az); B = C + D(az, el) * (rfit(az, el) + .002); h = height(az)
    col = []
    for t in ROWS:
        S = at_height(az, B.z + h * t)
        front = max(0., math.cos(math.radians(min(90, abs(az))))) ** 1.5
        p = S.copy()
        # upright front: keep the panel at least as far out as its bottom edge (the forehead slopes back)
        hb = Vector((B.x, B.y, 0)); hs = Vector((S.x, S.y, 0))
        if hb.length > hs.length: q = hs.normalized() * (hs.length + (hb.length - hs.length) * front); p.x, p.y = q.x, q.y
        p += Vector((S.x, S.y, 0)).normalized() * .002
        col.append(bm.verts.new(p))
    G.append(col)
LOGO = (40 if not LO else 30)  # the patch spans the front panel faces within +-LOGO degrees
N = len(AZ)
for k in range(N):
    k2 = (k + 1) % N; a0, a1 = AZ[k], AZ[k2] if AZ[k2] > AZ[k] else AZ[k2] + 360
    for r in range(len(ROWS) - 1):
        v0, v1 = ROWS[r], ROWS[r + 1]
        if -LOGO <= a0 and a1 <= LOGO:  # front: logo texture, u across the patch
            u0, u1 = (a0 + LOGO) / (2 * LOGO), (a1 + LOGO) / (2 * LOGO)
            face([G[k][r], G[k2][r], G[k2][r + 1], G[k][r + 1]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 1)
        else:
            m = 3 if abs(wrap((a0 + a1) / 2)) >= 135 else 0   # back strap
            u0, u1 = (a0 % 360) / 360 * 3, (a1 % 360) / 360 * 3
            face([G[k][r], G[k2][r], G[k2][r + 1], G[k][r + 1]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], m)
# bill (as the Snapback's, a touch longer and wider for a visor)
def bandpt(az): el = band_el(az); return C + D(az, el) * (rfit(az, el) + .004)
BS = [-75 + (150 / (6 if LO else 8)) * i for i in range(7 if LO else 9)]
P0 = bandpt(0); fwd = Vector((0, -1, 0)); side = Vector((1, 0, 0))
def outer(s):
    L = .084 * math.sqrt(max(0., 1 - .62 * s * s)); q = Vector((P0.x, P0.y, P0.z)) + side * (s * .102) + fwd * (L + .002)
    q.z = P0.z - .018 - .006 * abs(s); return q
TH2 = .005; IN = [bandpt(c) for c in BS]
topin = [bm.verts.new(p) for p in IN]; topout = [bm.verts.new(outer(c / 75)) for c in BS]
topmid = []
if not LO:
    for i in range(len(BS)): m = (IN[i] + topout[i].co) / 2; m.z -= .0015; topmid.append(bm.verts.new(m))
rows_t = [topin] + ([topmid] if topmid else []) + [topout]
rows_b = [[bm.verts.new(v.co - Vector((0, 0, TH2))) for v in r] for r in rows_t]
nb = len(BS)
for i in range(nb - 1):
    for j in range(len(rows_t) - 1):
        a, b = rows_t[j], rows_t[j + 1]; v0, v1 = j / (len(rows_t) - 1), (j + 1) / (len(rows_t) - 1)
        face([a[i + 1], a[i], b[i], b[i + 1]], [((i + 1) / nb, v0), (i / nb, v0), (i / nb, v1), ((i + 1) / nb, v1)], 0)
        a, b = rows_b[j], rows_b[j + 1]
        face([a[i], a[i + 1], b[i + 1], b[i]], [(i / nb, v0), ((i + 1) / nb, v0), ((i + 1) / nb, v1), (i / nb, v1)], 2)
    face([topout[i + 1], topout[i], rows_b[-1][i], rows_b[-1][i + 1]], [(0, 0), (0, 0), (0, 0), (0, 0)], 2)
for e in (0, -1):
    vs = [r[e] for r in rows_t] + [r[e] for r in reversed(rows_b)]
    f = face(vs if e == 0 else list(reversed(vs)), [(0, 0)] * len(vs), 2)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    if f[mt] in (0, 1, 3) and f.calc_center_median().z > bandz(f.calc_center_median().y) - .005:
        c = f.calc_center_median()
        if Vector((c.x - C.x, c.y - C.y, 0)).dot(f.normal) < 0 and c.y > P0.y + .01: f.normal_flip()
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
def mat(nm, png=None, col=None, rough=.85):
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    if png:
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(png); tx.image.pack(); nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value = col
    bs.inputs['Roughness'].default_value = rough; m.use_backface_culling = False; me.materials.append(m)
def lin(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)) + (1,)
mat('visor', TEX + '/visor.png'); mat('visor_logo', TEX + '/visor_logo.png'); mat('visor_under', col=lin('#1e4a3a')); mat('visor_band', col=lin('#2a2a2a'), rough=.6)
for p, m in zip(me.polygons, fm): p.material_index = m; p.use_smooth = m in (0, 1)
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
