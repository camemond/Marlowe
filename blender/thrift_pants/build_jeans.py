"""Thrift store Jeans, built from scratch (13 Dec 2026).
Rings lofted along the player skeleton: half pelvis + left leg built in code, mirrored at x=0, skinned by height to
hips / thigh / shin. One material 'jeans' with a grey texture (seams, stitching, pockets, fades) that the page tints
with the player's pants colour.  Usage: python3 -I build_jeans.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
import os
LO = os.environ.get('LO') == '1'
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)

def se(c, n):  # superellipse shaping of a unit cos/sin
    return math.copysign(abs(c) ** (2.0 / n), c)

# ---- pelvis half rings (theta 0 = front centre, 90 = +x side, 180 = back centre): z, W, F, B, n
K = 10
PEL = [  # top of the waistband down to the crotch junction
    (1.065, .136, .084, .086, 2.3),
    (1.035, .140, .086, .088, 2.3),
    (0.970, .149, .088, .090, 2.4),
    (0.915, .162, .091, .104, 2.5),
    (0.855, .165, .089, .103, 2.5),
]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
# ---- crotch points on x=0, back to front
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C  # 14 around each leg
PHI = [-30 + 24 * k for k in range(K + 1)] + [240, 270, 300]
# ---- leg rings: z0, tilt (front higher), cx, cy, Wo, Wi, F, B, n
LEG = [
    (.765, 0, .090, .000, .078, .072, .083, .088, 2.4),
    (.680, 0, .095, -.004, .070, .064, .075, .080, 2.3),
    (.600, 0, .098, -.008, .063, .058, .067, .068, 2.3),
    (.525, 0, .100, -.012, .058, .055, .063, .058, 2.3),
    (.450, 0, .101, -.006, .056, .053, .057, .062, 2.3),
    (.360, 0, .102, .000, .055, .052, .055, .063, 2.3),
    (.270, 0, .103, .006, .054, .051, .055, .062, 2.3),
    (.190, 0, .104, .012, .055, .052, .058, .066, 2.4),
    (.142, .006, .105, .018, .058, .055, .066, .074, 2.4),
    (.078, .017, .105, .024, .059, .056, .071, .077, 2.4),
]
def leg(z0, t, cx, cy, Wo, Wi, F, B, n, ph):
    p = math.radians(ph); s, c = math.sin(p), math.cos(p)
    return Vector((cx + (Wo if s > 0 else Wi) * se(s, n), cy - (F if c > 0 else B) * se(c, n), z0 + t * c))

def lerp_tab(tab, z, key=0):  # interpolate a ring table (sorted by z, high to low) at height z
    for a, b in zip(tab, tab[1:]):
        if b[key] <= z <= a[key]:
            t = (z - b[key]) / (a[key] - b[key]); return tuple(bv + (av - bv) * t for av, bv in zip(a, b))
    raise ValueError(z)
FOLD = True
if LO:  # 300-600 budget (Cam, 13 Dec): 16 round the pelvis, 12 round each leg, fewer rings, no hem fold, waistband on the texture only
    K = 8; PHI = [-30 + 30 * k for k in range(K + 1)] + [240, 270, 300]; L = K + 1 + C
    PEL = [PEL[0], PEL[2], PEL[3], PEL[4]]
    LEG = [LEG[0]] + [lerp_tab(LEG, z) for z in (.655, .575, .505, .430, .300)] + [LEG[-2], LEG[-1]]
    FOLD = False
bm = bmesh.new()
uvl = bm.loops.layers.uv.new('UVMap')
V = {}  # key -> BMVert
def vert(key, co):
    if key not in V: V[key] = bm.verts.new(co)
    return V[key]
UV = {}  # (key, region) -> (u, v)
# pelvis rings, plus an inner lip at the waist so the opening has a thickness
rings_p = []
lip = [(z - .016, W - .009, F - .009, B - .009, n) for (z, W, F, B, n) in PEL[:1]]
for i, r in enumerate(lip + PEL):
    ring = []
    for k in range(K + 1):
        th = math.pi * k / K
        key = ('p', i, k) if i < len(lip) + len(PEL) - 1 else ('j', k)
        ring.append(vert(key, pel(*r, th)))
        UV[(key, 'p')] = (k / K, None)
    rings_p.append((ring, r[0]))
# junction ring = last pelvis ring + crotch points
j = [V[('j', k)] for k in range(K + 1)] + [vert(('c', i), CR[i]) for i in range(C)]
rings_l = [(j, None)]
for i, r in enumerate(LEG):
    rings_l.append(([vert(('l', i, k), leg(*r, PHI[k])) for k in range(L)], r))
# inner fold at the hem
z0, t, cx, cy, Wo, Wi, F, B, n = LEG[-1]
if FOLD: rings_l.append(([vert(('h', k), leg(z0 + .02, t, cx, cy, Wo - .008, Wi - .008, F - .008, B - .008, n, PHI[k])) for k in range(L)], None))
bm.verts.ensure_lookup_table()

def vp(z):  # pelvis v (0.785 at the junction .. 0.99 at the waist top)
    return .785 + (z - .855) / (1.065 - .855) * .205
def vl(z):  # leg v
    return .02 + (z - .05) * .95
def face(vs, uvs):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    return f
# pelvis faces (half): ring i (upper) to ring i+1 (lower); the lip ring sits inside the top ring, folded down
for i in range(len(rings_p) - 1):
    up, lo = rings_p[i][0], rings_p[i + 1][0]
    for k in range(K):
        a, b, c, d = up[k], up[k + 1], lo[k + 1], lo[k]
        if i == 0:  # lip: inner ring above the outer top ring in the face order; flip so normals face out of the fold
            uvs = [(k / K, .999), ((k + 1) / K, .999), ((k + 1) / K, .99), (k / K, .99)]
            face([d, c, b, a], uvs[::-1])
        else:
            uvs = [(k / K, vp(a.co.z)), ((k + 1) / K, vp(b.co.z)), ((k + 1) / K, vp(c.co.z)), (k / K, vp(d.co.z))]
            face([d, c, b, a], uvs[::-1])
# leg faces; u runs from the inseam (phi 270) round the front, outer side, back
def ul(ph): return ((ph - 270) % 360) / 360.0
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i][0], rings_l[i + 1][0]
    hem = FOLD and (i == len(rings_l) - 2)
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1  # wrap at the inseam
        if us[0] > us[1] + 0.5: us[0] -= 1
        if hem:
            uvs = [(us[0], .012), (us[1], .012), (us[1], .002), (us[0], .002)]
            face([up[k], up[k2], lo[k2], lo[k]], uvs)
        else:
            uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
            face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('Bottom_jeans'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Bottom_jeans', me); bpy.context.scene.collection.objects.link(ob)
bm = bmesh.new(); bm.from_mesh(me)
# mirror the left half to the right (merge the x=0 seam)
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(me); bm.free()
# material: grey texture, tinted by the page
for n in ('jeans', 'jeans_seam'):
    if bpy.data.materials.get(n): bpy.data.materials.remove(bpy.data.materials[n])
mat = bpy.data.materials.new('jeans'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = .9
me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
# skinning by height (my own weights)
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
G = {n: ob.vertex_groups.new(name=n) for n in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')}
for v in me.vertices:
    x, y, z = v.co
    w = {}
    if z > .84 or abs(x) < .002:  # pelvis, junction ring, crotch line
        h = ss(.80, .98, z) if abs(x) > .002 or z > .84 else .5
        lw = min(1, max(0, .5 + x / .06 * .5))
        w['hips'] = h; w['thigh.L'] = (1 - h) * lw; w['thigh.R'] = (1 - h) * (1 - lw)
    else:
        s = 'L' if x > 0 else 'R'
        sh = 1 - ss(.46, .58, z)  # knee blend
        hp = ss(.70, .86, z) * .5
        w['hips'] = hp; w['thigh.' + s] = (1 - hp) * (1 - sh); w['shin.' + s] = (1 - hp) * sh
    tot = sum(w.values())
    for n, a in w.items():
        if a > 1e-4: G[n].add([v.index], a / tot, 'REPLACE')
ob.parent = RIG
md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
