"""Bandana (item `bandana`, head slot; 16 Dec 2026, designed by Claude from the 2D icon, no reference).
Two designs on the Beanie's head fit (rays from the middle of the skull onto the buzz cut / skin, same band line):
  A  folded headband: a band round the head above the brows, over the ear tops, low on the nape; hair shows above it
  B  head wrap: the same band line with the cloth drawn tight over the whole crown
Both have a knot and two short tails at the back. One baked material `bandana` (tex_bandana.py, double-sided), head bone.
env DESIGN A|B, LEVEL hi|mid|lo, NAME. Usage: python3 -I build_bandana.py <models dir> <texture.png> <out.blend>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, TEX, OUT = sys.argv[-3:]
DES = os.environ.get('DESIGN', 'A'); LEV = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Hat_bandana')
N = {'hi': 16, 'mid': 12, 'lo': 10}[LEV]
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
    dd = D(az, el); h = TB.ray_cast(C + dd * .4, -dd, .5)
    if h[0]: return (h[0] - C).length + .006
    h = TH.ray_cast(C + dd * .4, -dd, .5)
    return (h[0] - C).length + .008 if h[0] else .12
def bandz(az):
    a = math.radians(az); return 1.650 + .040 * math.cos(a) + .015 * math.cos(2 * a)
def el_at(az, z):
    lo, hi = -40.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    return (lo + hi) / 2
AZ = [k * 360 / N for k in range(N)]
SAG = .105 * (1 / math.cos(math.pi / N) - 1) - .002 + {'hi': 0, 'mid': .0015, 'lo': .003}[LEV]   # fewer columns: flat faces must still clear the hair between their corners
def HB(az): return .033 + .007 * math.cos(math.radians(az))      # band height: 40 mm in front, 26 at the knot
def smooth(row, n=3):
    R = [math.hypot(p.x - C.x, p.y - C.y) for p in row]; Z = [p.z for p in row]; R0 = R[:]
    for _ in range(n):
        R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
        Z = [Z[k] * .5 + (Z[k - 1] + Z[(k + 1) % N]) * .25 for k in range(N)]
    R = [max(R[k], R0[k] - .002) for k in range(N)]
    return [Vector((C.x + math.sin(math.radians(AZ[k])) * R[k], C.y - math.cos(math.radians(AZ[k])) * R[k], Z[k])) for k in range(N)]
def pt(az, z, out):
    el = el_at(az, z); return C + D(az, el) * (rfit(az, el) + out)
def clear(row, out):   # push a ring's points out until the straight pieces between them clear the head too (the brow corners are sharper than a circle)
    for _ in range(3):
        for k in range(N):
            k2 = (k + 1) % N; need = 0
            for f in (.25, .5, .75):
                q = row[k].lerp(row[k2], f); az = math.degrees(math.atan2(q.x - C.x, -(q.y - C.y)))
                s_ = pt(az, q.z, out); need = max(need, math.hypot(s_.x - C.x, s_.y - C.y) - math.hypot(q.x - C.x, q.y - C.y))
            if need > 0:
                for j in (k, k2):
                    h = Vector((row[j].x - C.x, row[j].y - C.y, 0)); row[j] = row[j] + h.normalized() * need * .7
    return row
IB = clear(smooth([pt(az, bandz(az), -.004 + (SAG + .002 if LEV != 'hi' else 0)) for az in AZ]), -.005); OB = clear(smooth([pt(az, bandz(az), .003 + SAG) for az in AZ]), -.002)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
def V(row): return [bm.verts.new(p) for p in row]
def face(vs, uvs):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    return f
UR = 4.0
def strip(r0, r1, v0, v1):
    for k in range(N):
        k2 = (k + 1) % N; a, b = UR * k / N, UR * (k + 1) / N
        face([r0[k], r0[k2], r1[k2], r1[k]], [(a, v0), (b, v0), (b, v1), (a, v1)])
vIB, vOB = V(IB), V(OB); strip(vIB, vOB, 0, .02)
if DES == 'A':
    OT = clear(smooth([pt(az, bandz(az) + HB(az), .003 + SAG) for az in AZ]), -.002); IT = smooth([pt(az, bandz(az) + HB(az) + .002, -.004 + (SAG + .002 if LEV != 'hi' else 0)) for az in AZ])
    vOT, vIT = V(OT), V(IT); strip(vOB, vOT, .02, .46); strip(vOT, vIT, .46, .48)
else:
    TBS = {'hi': [.2, .42, .64, .82, .94], 'mid': [.25, .52, .76, .92], 'lo': [.3, .62, .88]}[LEV]
    def body(az, t):
        e0 = el_at(az, bandz(az)); el = e0 + (90 - e0) * t
        return C + D(az, el) * (rfit(az, el) + .002 + SAG)
    rows = [vOB]; vv = [.02]
    for t in TBS:
        B = [body(az, t) for az in AZ]; R = [(p - C).length for p in B]; DR = [(p - C).normalized() for p in B]
        for _ in range(2): R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
        rw = [C + DR[k] * max(R[k], (B[k] - C).length - .002) for k in range(N)]; rows.append(V(clear(rw, -.002) if t < .55 else rw)); vv.append(.02 + .95 * t)
    for i in range(len(rows) - 1): strip(rows[i], rows[i + 1], vv[i], vv[i + 1])
    tc = sum((v.co for v in rows[-1]), Vector()) / N; top = bm.verts.new(tc + Vector((0, 0, .004)))
    for k in range(N):
        k2 = (k + 1) % N; face([rows[-1][k], rows[-1][k2], top], [(UR * k / N, vv[-1]), (UR * (k + 1) / N, vv[-1]), (UR * (k + .5) / N, 1.)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# knot at the back and two tails
K = pt(180, bandz(180) + HB(180) * .5, .012)
kx, ky, kz = .017, .010, .013
kv = [bm.verts.new(K + Vector(o)) for o in ((kx, 0, 0), (-kx, 0, 0), (0, ky, 0), (0, -ky, 0), (0, 0, kz), (0, 0, -kz))]
for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
    face([kv[a], kv[b], kv[c]], [(.4, .3), (.6, .3), (.5, .45)])
SEG = 1 if LEV == 'lo' else 2
for sx in (-1, 1):
    dirv = Vector((sx * .30, .38, -.87)).normalized(); side = Vector((sx * .9, -.1, .3)).normalized() if True else None
    side = dirv.cross(Vector((0, 1, .25))).normalized()
    prev = None
    for i in range(SEG + 1):
        t = i / SEG; c = K + Vector((sx * .006, .004, -.004)) + dirv * (.075 * t) + Vector((0, .006 * math.sin(t * math.pi), 0))
        w = .007 + .006 * t; cur = [bm.verts.new(c - side * w), bm.verts.new(c + side * w)]
        if prev: face([prev[0], prev[1], cur[1], cur[0]], [(.3, .5 - .45 * (t - 1 / SEG)), (.7, .5 - .45 * (t - 1 / SEG)), (.7, .5 - .45 * t), (.3, .5 - .45 * t)])
        prev = cur
me = bpy.data.meshes.new(NAME); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
mat = bpy.data.materials.get('bandana') or bpy.data.materials.new('bandana'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95
mat.use_backface_culling = False; me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', NAME, sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
