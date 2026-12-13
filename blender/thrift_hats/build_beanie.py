"""Thrift store Beanie, built from scratch (13 Dec 2026, Cam: hats 200-600 tris).
Classic knit watch cap with a turned-up cuff. The body is cast onto the head like the Snapback's crown (rays from the
middle of the skull find the buzz-cut hair or the skin), standing a little off it and rising into a soft gathered top
with a slight slouch to the back. The band sits just above the brows in front, over the tops of the ears at the sides
and low on the nape. The cuff is a real turned-up layer: an outer face, a rolled top lip that tucks back into the
body, a bottom edge and an inside wall. Weighted 100% to the head bone. Materials: beanie_knit (body and cuff, rib
texture the page tints with the hat colour), beanie_in (inside and bottom edge, a darker shade).
Usage: python3 -I build_beanie.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT, TEX = sys.argv[1:4]
NAME = 'Hat_beanie'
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
    if h[0]: return (h[0] - C).length + .006
    h = TH.ray_cast(C + d * .4, -d, .5)
    return (h[0] - C).length + .008 if h[0] else .12
def bandz(az):  # cuff bottom: above the brows in front, over the ear tops at the sides, low on the nape
    a = math.radians(az); return 1.650 + .040 * math.cos(a) + .015 * math.cos(2 * a)
def el_at(az, z):
    lo, hi = -40.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    return (lo + hi) / 2
N = 16; AZ = [k * 360 / N for k in range(N)]
CUFF = .046                                   # cuff height
OFF = lambda t: .007 + .009 * t               # body stands off the head, looser toward the top
def body(az, t):                              # t 0 at the cuff top, 1 at the crown
    e0 = el_at(az, bandz(az) + CUFF + .008)
    el = e0 + (90 - e0) * t
    r = rfit(az, el) + OFF(t)
    p = C + D(az, el) * r
    p.y += .010 * t * t; p.z += .006 * t * t   # soft slouch to the back at the top
    return p
def smooth(row, n=3):  # even out a ring round the head in radius and height (ears make the raw fit jumpy)
    R = [math.hypot(p.x - C.x, p.y - C.y) for p in row]; Z = [p.z for p in row]; R0 = R[:]
    for _ in range(n):
        R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
        Z = [Z[k] * .5 + (Z[k - 1] + Z[(k + 1) % N]) * .25 for k in range(N)]
    R = [max(R[k], R0[k] - .002) for k in range(N)]
    return [Vector((C.x + math.sin(math.radians(AZ[k])) * R[k], C.y - math.cos(math.radians(AZ[k])) * R[k], Z[k])) for k in range(N)]
TB_ = [0, .2, .42, .62, .8, .93]
B = [[body(az, t) for az in AZ] for t in TB_]
B[0] = smooth(B[0])
for i in range(1, len(TB_)):                  # smooth each row round the head, never inside the head
    R = [(p - C).length for p in B[i]]; DR = [(p - C).normalized() for p in B[i]]
    for _ in range(2): R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
    B[i] = [C + DR[k] * max(R[k], (B[i][k] - C).length - .002) for k in range(N)]
def cuffpt(az, z, out):
    el = el_at(az, z); return C + D(az, el) * (rfit(az, el) + out)
CB = smooth([cuffpt(az, bandz(az), .015) for az in AZ])                 # cuff bottom, outer (12 mm thick, Cam: 100% thicker)
CT = smooth([cuffpt(az, bandz(az) + CUFF, .016) for az in AZ])          # cuff top, outer
CL = smooth([cuffpt(az, bandz(az) + CUFF + .005, .0165) for az in AZ])   # rolled lip
CI = smooth([cuffpt(az, bandz(az), .003) for az in AZ])                 # inside bottom edge
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def V(row): return [bm.verts.new(p) for p in row]
vB = [V(r) for r in B]; vCB, vCT, vCL, vCI = V(CB), V(CT), V(CL), V(CI)
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m; return f
def strip(r0, r1, v0, v1, m=0, u0=0., u1=1.):
    for k in range(N):
        k2 = (k + 1) % N; a = u0 + (u1 - u0) * k / N; b = u0 + (u1 - u0) * (k + 1) / N
        face([r0[k], r0[k2], r1[k2], r1[k]], [(a, v0), (b, v0), (b, v1), (a, v1)], m)
# atlas (v up): body v .40-1, cuff outer v .05-.33, lip v .33-.40, inside u 0-1 v 0-.05 (beanie_in)
strip(vCI, vCB, 0, .05, 1)                    # bottom edge
strip(vCB, vCT, .05, .33)                     # cuff face
strip(vCT, vCL, .33, .37)                     # rolled lip
strip(vCL, vB[0], .37, .40)                   # lip tucks into the body
VB = [.40 + .6 * t * .97 for t in TB_]
for i in range(len(TB_) - 1): strip(vB[i], vB[i + 1], VB[i], VB[i + 1])
tc = sum(B[-1], Vector()) / N; top = bm.verts.new(tc + Vector((0, .002, .006)))
for k in range(N):
    k2 = (k + 1) % N; face([vB[-1][k], vB[-1][k2], top], [(k / N, VB[-1]), ((k + 1) / N, VB[-1]), ((k + .5) / N, 1.)])
# inside wall from the bottom edge up behind the cuff (hides the gap when seen from below)
def inward(p, d):
    h = Vector((p.x - C.x, p.y - C.y, 0)); return p - h.normalized() * d
IW = [inward(CI[k] + (CT[k] - CI[k]) * .7, .004) for k in range(N)]  # always inside the cuff
vIW = V(IW); strip(vIW, vCI, 0, .05, 1)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    c = f.calc_center_median(); out = (c - C).dot(f.normal) > 0
    if f[mt] == 0 and not out: f.normal_flip()
    if f[mt] == 1 and out and c.z > min(bandz(0), bandz(180)) + .01: f.normal_flip()
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm, rough in (('beanie_knit', .95), ('beanie_in', .95)):
    mat = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough
    mat.use_backface_culling = False; me.materials.append(mat)
for p, m in zip(me.polygons, fm): p.material_index = m; p.use_smooth = True
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
