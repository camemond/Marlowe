"""Thrift store Shorts, built from scratch (13 Dec 2026, 200-600 tris). Cam approved this version (baggier, legs 25% bigger) on 13 Dec 2026.
Baggy knee-length cotton canvas shorts (made baggier on Cam's word, 13 Dec), mid rise, lofted from rings along the player skeleton (half pelvis + left leg,
mirrored at x=0). The hem is a real rolled turn-up (an outward step, then the roll face down to the hem) and folds back
inside as a short lining band, so looking up the leg shows cloth, not a hole. The player has no bare-leg mesh, so the
object also carries the lower legs in the 'skin' material (tubes from inside the shorts down into the shoes).
Material 'shorts_canvas' uses a grey canvas texture tinted by the page; 'skin' is coloured by the page like the face.
Usage: python3 -I build_shorts.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def se(c, n): return math.copysign(abs(c) ** (2.0 / n), c)
K = 8
PEL = [  # mid rise, neat seat: z, W, F, B, n (theta 0 front centre .. 180 back centre)
    (1.052, .135, .083, .085, 2.3),
    (0.970, .148, .088, .090, 2.4),
    (0.915, .166, .093, .106, 2.5),
    (0.855, .176, .095, .110, 2.5),
]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C
PHI = [-30 + 30 * k for k in range(K + 1)] + [240, 270, 300]  # 0 front, 90 outer side, 180 back, 270 inseam
LEG = [  # baggy knee-length: z0, tilt, cx, cy, Wo, Wi, F, B, n
    (.765, 0, .095, -.002, .094, .080, .096, .102, 2.4),
    (.680, 0, .100, -.006, .095, .084, .093, .100, 2.3),
    (.600, 0, .104, -.006, .096, .085, .085, .098, 2.3),
    (.568, 0, .105, -.003, .096, .085, .078, .097, 2.3),   # top of the roll, inside
    (.568, 0, .105, -.002, .100, .090, .080, .103, 2.3),   # roll: steps out
    (.528, 0, .106, -.001, .099, .090, .077, .103, 2.3),   # hem (front kept closer so the knee guards sit over it)
    (.548, 0, .105, -.002, .091, .082, .071, .095, 2.3),   # lining: folds back up inside
]
SKIN = [  # bare lower leg (25% wider on Cam's word, 13 Dec), from inside the shorts down into the shoe: z0, tilt, cx, cy, Wo, Wi, F, B, n
    (.59, 0, .098, -0.006, .0675, .0625, .0675, .0675, 2.2),
    (.48, 0, .101, -0.006, .0587, .0562, .06, .0575, 2.2),
    (.38, 0, .102, .004, .0575, .0537, .055, .065, 2.2),
    (.26, 0, .103, .01, .05, .0475, .0475, .0575, 2.2),
    (.15, .004, .104, .016, .037, .035, .037, .039, 2.2),   # ankle: a little less, so it meets the shoe
    (.085, .01, .105, .02, .032, .030, .032, .034, 2.2),   # inside the shoe: unchanged so it stays hidden
]
def leg(z0, t, cx, cy, Wo, Wi, F, B, n, ph):
    p = math.radians(ph); s, c = math.sin(p), math.cos(p)
    return Vector((cx + (Wo if s > 0 else Wi) * se(s, n), cy - (F if c > 0 else B) * se(c, n), z0 + t * c))
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); tag = bm.faces.layers.int.new('rip')
V = {}
def vert(key, co):
    if key not in V: V[key] = bm.verts.new(co)
    return V[key]
rings_p = []
for i, r in enumerate(PEL):
    key = (lambda k: ('p', i, k)) if i < len(PEL) - 1 else (lambda k: ('j', k))
    rings_p.append([vert(key(k), pel(*r, math.pi * k / K)) for k in range(K + 1)])
j = [V[('j', k)] for k in range(K + 1)] + [vert(('c', i), CR[i]) for i in range(C)]
rings_l = [j] + [[vert(('l', i, k), leg(*r, PHI[k])) for k in range(L)] for i, r in enumerate(LEG)]
def vp(z): return .785 + (z - .855) / (1.065 - .855) * .205
def vl(z): return .02 + (z - .05) * .95
def face(vs, uvs, t=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[tag] = t; return f
for i in range(len(rings_p) - 1):
    up, lo = rings_p[i], rings_p[i + 1]
    for k in range(K):
        a, b, c, d = up[k], up[k + 1], lo[k + 1], lo[k]
        uvs = [(k / K, vp(a.co.z)), ((k + 1) / K, vp(b.co.z)), ((k + 1) / K, vp(c.co.z)), (k / K, vp(d.co.z))]
        face([d, c, b, a], uvs[::-1])
def ul(ph): return ((ph - 270) % 360) / 360.0
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i], rings_l[i + 1]
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1
        if us[0] > us[1] + 0.5: us[0] -= 1
        uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
        t = 0
        face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]], t)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
def axis_at(z, side):
    for a, b in zip(SKIN, SKIN[1:]):
        if b[0] <= z <= a[0]:
            t = (z - b[0]) / (a[0] - b[0]); return Vector(((b[2] + (a[2] - b[2]) * t) * side, b[3] + (a[3] - b[3]) * t, z))
    return Vector((.1 * side, 0, z))
# ---- bare lower legs (8 points a ring, both sides)
SK = 8
for side in (1, -1):
    rs = []
    for r in SKIN:
        ring = []
        for k in range(SK):
            p = leg(*r, 360 * k / SK); p.x *= side; ring.append(bm.verts.new(p))
        rs.append(ring)
    for i in range(len(rs) - 1):
        for k in range(SK):
            k2 = (k + 1) % SK; a, b, c, d = rs[i][k], rs[i][k2], rs[i + 1][k2], rs[i + 1][k]
            f = bm.faces.new([d, c, b, a] if side > 0 else [a, b, c, d]); f[tag] = 5
            for lo in f.loops: lo[uvl].uv = (.02, .02)
bm.normal_update()
for f in bm.faces:
    if f[tag] == 5:
        ctr = f.calc_center_median(); a = axis_at(ctr.z, 1 if ctr.x > 0 else -1)
        if f.normal.dot(ctr - a) < 0: f.normal_flip()
me = bpy.data.meshes.new('Bottom_shorts'); bm.to_mesh(me)
fmat = [f[tag] for f in bm.faces]; bm.free()
ob = bpy.data.objects.new('Bottom_shorts', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('shorts_canvas'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9
me.materials.append(mat)
sk = bpy.data.materials.new('skin'); sk.use_nodes = True
me.materials.append(sk)
for p, t in zip(me.polygons, fmat): p.use_smooth = True; p.material_index = 1 if t == 5 else 0
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
G = {n: ob.vertex_groups.new(name=n) for n in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')}
skinv = {vi for p, t in zip(me.polygons, fmat) if t == 5 for vi in p.vertices}
for v in me.vertices:
    x, y, z = v.co; w = {}
    if z > .84 or abs(x) < .002:
        h = ss(.80, .98, z) if abs(x) > .002 or z > .84 else .5
        lw = min(1, max(0, .5 + x / .06 * .5))
        w['hips'] = h; w['thigh.L'] = (1 - h) * lw; w['thigh.R'] = (1 - h) * (1 - lw)
    else:
        s = 'L' if x > 0 else 'R'
        sh = (1 - ss(.46, .58, z)) if v.index in skinv else 0; hp = ss(.70, .86, z) * .5
        w['hips'] = hp; w['thigh.' + s] = (1 - hp) * (1 - sh); w['shin.' + s] = (1 - hp) * sh
    tot = sum(w.values())
    for n, a in w.items():
        if a > 1e-4: G[n].add([v.index], a / tot, 'REPLACE')
ob.parent = RIG
md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
