"""Lin's cook's cap (16 Dec 2026, designed by Claude from the 2D cook's low white cap; no reference).
Cam: "the one that they wear at a hibachi grill ... basically just a vertical cylinder": a folded band round the
bottom, a straight pleated wall TALL high, a flat top. Fitted over the buzz cut like the other hats (the game's hat rule then
presses any haircut under it). Head bone. Materials ccap (baked white cotton, not tinted), ccap_in (inside edge).
Usage: python3 -I build_cookcap.py <models dir> <texture.png> <out.blend>   env LEVEL hi|mid|lo, NAME (object name)"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, TEX, OUT = sys.argv[1:4]
LEVEL = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Hat_cook')
N = dict(hi=16, mid=12, lo=8)[LEVEL]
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
TREES = [TB, TH]
HAIR = os.environ.get('HAIR', 'Hair_shoulder')  # the cap is Lin's alone: it is cut to sit over her own haircut, so the hair under it isn't pressed
if HAIR:
    with bpy.data.libraries.load(MD + '/Marlowe player long hair.blend', link=False) as (s2, d2): d2.objects = [HAIR]
    ho = d2.objects[0]; TREES.append(BVHTree.FromPolygons([v.co.copy() for v in ho.data.vertices], [list(p.vertices) for p in ho.data.polygons]))
    bpy.data.objects.remove(ho)
C = Vector((0, 0.0, 1.66))
def D(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def rfit(az, el):
    dd = D(az, el); r = 0
    for T in TREES:
        h = T.ray_cast(C + dd * .4, -dd, .5)
        if h[0]: r = max(r, (h[0] - C).length)
    return r or .11
def el_at(az, z):
    lo, hi = -40.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    return (lo + hi) / 2
def hr(az, z):                                 # head's horizontal radius at this angle and height
    el = el_at(az, z); p = C + D(az, el) * rfit(az, el); return math.hypot(p.x, p.y)
def headz(x, y):
    z = 0
    for T in TREES:
        h = T.ray_cast(Vector((x, y, 2.1)), Vector((0, 0, -1)), 1.)
        if h[0]: z = max(z, h[0].z)
    return z
BH = .034; GAP = .006                                      # band height
def bandz(az):                                 # high on the forehead, clear of the ears, a little lower at the back
    a = math.radians(az); return 1.682 + .022 * math.cos(a) + .004 * math.cos(2 * a)
AZ = [k * 360 / N for k in range(N)]
R = [max(hr(az, bandz(az) + BH * t) for t in (0, .5, 1)) + GAP for az in AZ]
for _ in range(3): R = [max(R[k], R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25) for k in range(N)]
def ring(dr, dz, f=1.):
    return [Vector((math.sin(math.radians(AZ[k])) * (R[k] + dr) * f, -math.cos(math.radians(AZ[k])) * (R[k] + dr) * f, bandz(AZ[k]) + dz)) for k in range(N)]
TALL = float(os.environ.get('TALL', '.20'))      # band bottom to the flat top
CI = ring(-.004, .001); B0 = ring(.002, 0); B1 = ring(.002, BH)       # the band: a folded cuff round the bottom
W0 = ring(-.001, BH + .002); W1 = ring(-.001, TALL)                   # the wall: straight up
zt = sum(p.z for p in W1) / N
for p in W1: p.z = zt                         # level top
assert min(p.z for p in W1) > max(headz(.0, y) for y in (-.04, 0, .04)) + .02
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def V(row): return [bm.verts.new(p) for p in row]
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m
def strip(r0, r1, v0, v1, m=0):
    for k in range(N):
        k2 = (k + 1) % N; a = k / N; b = (k + 1) / N
        face([r0[k], r0[k2], r1[k2], r1[k]], [(a, v0), (b, v0), (b, v1), (a, v1)], m)
vCI, vB0, vB1, vW0, vW1 = V(CI), V(B0), V(B1), V(W0), V(W1)
IW = [CI[k] + Vector((0, 0, BH * .8)) for k in range(N)]; vIW = V(IW)
strip(vIW, vCI, 0, .04, 1); strip(vCI, vB0, .04, .05, 1)
strip(vB0, vB1, .05, .33); strip(vB1, vW0, .33, .36); strip(vW0, vW1, .36, .90)
last = vW1
if LEVEL == 'hi':                              # a soft inner ring, sunk a little
    T1 = [Vector((p.x * .72, p.y * .72, p.z + .002)) for p in W1]; vT1 = V(T1); strip(vW1, vT1, .91, .96); last = vT1; lr = T1
else: lr = W1
ctr = sum(lr, Vector()) / N; ctr.z += .002; tv = bm.verts.new(ctr)
for k in range(N):
    k2 = (k + 1) % N; face([last[k], last[k2], tv], [(k / N, .96), ((k + 1) / N, .96), ((k + .5) / N, 1.)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    c = f.calc_center_median(); CN = Vector((0, 0, min(c.z, bandz(0) + TALL - .03))); out = (c - CN).dot(f.normal) > 0
    if f[mt] == 0 and not out: f.normal_flip()
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm, tex in (('ccap', True), ('ccap_in', False)):
    mat = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .9
    if tex:
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value = (.50, .48, .42, 1)
    mat.use_backface_culling = False; me.materials.append(mat)
for p, m in zip(me.polygons, fm): p.material_index = m; p.use_smooth = True
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
# closest the cap comes to the head or the buzz cut
gap = min(min((T.find_nearest(v.co)[0] - v.co).length for T in TREES) for v in me.vertices)
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices), 'closest to head mm %.1f' % (gap * 1000))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
