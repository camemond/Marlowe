"""Thrift store Ripped jeans, built from scratch (13 Dec 2026, 300-600 tris).
Straight-fit, low-rise cut lofted from rings along the player skeleton (half pelvis + left leg, mirrored at x=0). After the
mirror, three real rips are cut: a wide blowout at the left knee, a small one at the right knee and a slash on the
right thigh. Each rip is pushed in toward the leg as a recessed 'skin' face with frayed white walls ('rip_fray') and
a few loose weft threads across it. Denim material 'ripped' uses a grey stonewash texture tinted by the page.
Usage: python3 -I build_ripped.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def se(c, n): return math.copysign(abs(c) ** (2.0 / n), c)
K = 8
PEL = [  # low rise: z, W, F, B, n (theta 0 front centre .. 180 back centre)
    (1.040, .138, .085, .087, 2.3),
    (0.970, .149, .088, .090, 2.4),
    (0.915, .162, .091, .104, 2.5),
    (0.855, .165, .089, .103, 2.5),
]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C
PHI = [-30 + 30 * k for k in range(K + 1)] + [240, 270, 300]  # 0 front, 90 outer side, 180 back, 270 inseam
LEG = [  # straight fit (Cam, 13 Dec: "straight fit, not slim"): roomy thigh, then the same width from the knee to the hem
    (.765, 0, .090, .000, .078, .072, .083, .088, 2.4),
    (.700, 0, .094, -.003, .071, .065, .076, .080, 2.3),
    (.655, 0, .096, -.005, .068, .062, .072, .075, 2.3),
    (.535, 0, .100, -.008, .062, .058, .065, .066, 2.3),
    (.470, 0, .101, -.006, .061, .057, .064, .066, 2.3),
    (.370, 0, .102, .000, .060, .057, .063, .066, 2.3),
    (.240, 0, .103, .008, .060, .057, .063, .067, 2.3),
    (.135, .006, .105, .016, .060, .057, .066, .072, 2.4),
    (.085, .014, .105, .022, .061, .058, .068, .078, 2.4),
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
# rip tags on the left-half faces (picked per side after the mirror): leg band index -> {phi start: tag}
RIPS = {2: {-30: 2, 0: 2}, 4: {-30: 1, 0: 1}}  # band 2 = .700-.655 thigh, band 4 = .535-.470 knee
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i], rings_l[i + 1]
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1
        if us[0] > us[1] + 0.5: us[0] -= 1
        uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
        t = RIPS.get(i, {}).get(PHI[k], 0) if i > 0 else 0
        if t and PHI[k] == 0 and i == 4: t = 3  # knee face phi 0..30 is the one the right knee keeps
        face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]], t)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# ---- cut the rips
def axis_at(z, side):  # leg centre at height z
    for a, b in zip(LEG, LEG[1:]):
        if b[0] <= z <= a[0]:
            t = (z - b[0]) / (a[0] - b[0]); cx = b[2] + (a[2] - b[2]) * t; cy = b[3] + (a[3] - b[3]) * t
            return Vector((cx * side, cy, z))
    return Vector((.1 * side, 0, z))
HOLES = [  # (tags, side)
    ({1, 3}, 1),   # left knee: both front faces, wide blowout
    ({3}, -1),     # right knee: inner-front face only
    ({2}, -1),     # right thigh slash: both front faces
]
SKIN = bpy.data.materials.get('skin')
FRAY = bpy.data.materials.new('rip_fray'); FRAY.use_nodes = True
FRAY.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.82, .80, .76, 1)
FRAY.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
threads = []
for tags, side in HOLES:
    fs = [f for f in bm.faces if f[tag] in tags and (f.calc_center_median().x * side) > 0]
    bnd = [e for e in {e for f in fs for e in f.edges} if sum(1 for lf in e.link_faces if lf in fs) == 1]
    ring = {v for e in bnd for v in e.verts}
    # hole edge points for the threads: the rim's left/right columns
    zs = sorted({round(v.co.z, 4) for v in ring}); zt, zb = max(v.co.z for v in ring), min(v.co.z for v in ring)
    rim = [v.co.copy() for v in ring]
    res = bmesh.ops.extrude_face_region(bm, geom=fs)
    nv = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nv:
        a = axis_at(v.co.z, side); dvec = (v.co - a); dvec.z = 0
        v.co -= dvec.normalized() * .008
    nvs = set(nv)
    for f in [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]:
        f[tag] = 10 if all(v in nvs for v in f.verts) else 11
    for f in fs:
        if f.is_valid: bm.faces.remove(f)
    # loose weft threads across the opening, 2 mm under the surface
    n = 3 if len(fs) > 1 or tags == {2} else 2
    if tags == {2}: n = 2
    for q in range(n):
        h = zb + (zt - zb) * (q + 1) / (n + 1) + (.004 if q % 2 else -.003)
        # points on the rim at this height: sort the rim columns by angle round the leg axis
        a = axis_at(h, side)
        cols = []  # rim columns: cluster the rim points by their angle round the leg (columns are 30 deg apart)
        for v in sorted(ring, key=lambda v: math.atan2(v.co.y - a.y, (v.co.x - a.x) * side)):
            ang = math.atan2(v.co.y - a.y, (v.co.x - a.x) * side)
            if cols and abs(ang - cols[-1][0]) < .2: cols[-1][1].append(v.co.copy())
            else: cols.append([ang, [v.co.copy()]])
        pts = []
        for _, cv in cols:
            c = sorted(cv, key=lambda p: p.z)
            lo_, hi_ = c[0], c[-1]
            t = (h - lo_.z) / max(1e-6, hi_.z - lo_.z); p = lo_.lerp(hi_, min(1, max(0, t)))
            d = p - a; d.z = 0; p = p - d.normalized() * .002
            sag = .006 if 0 < len(pts) < len(cols) - 1 else 0
            pts.append(p - Vector((0, 0, sag)))
        threads.append(pts)
for pts in threads:
    top = [bm.verts.new(p + Vector((0, 0, .0022))) for p in pts]; bot = [bm.verts.new(p - Vector((0, 0, .0022))) for p in pts]
    for k in range(len(pts) - 1):
        f = bm.faces.new([bot[k], bot[k + 1], top[k + 1], top[k]]); f[tag] = 11
bm.normal_update()
me = bpy.data.meshes.new('Bottom_ripped'); bm.to_mesh(me)
fmat = [f[tag] for f in bm.faces]; bm.free()
ob = bpy.data.objects.new('Bottom_ripped', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('ripped'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .92
me.materials.append(mat); me.materials.append(SKIN); me.materials.append(FRAY)
for p, t in zip(me.polygons, fmat):
    p.material_index = 1 if t == 10 else 2 if t == 11 else 0
    p.use_smooth = t not in (10, 11)
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
G = {n: ob.vertex_groups.new(name=n) for n in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')}
for v in me.vertices:
    x, y, z = v.co; w = {}
    if z > .84 or abs(x) < .002:
        h = ss(.80, .98, z) if abs(x) > .002 or z > .84 else .5
        lw = min(1, max(0, .5 + x / .06 * .5))
        w['hips'] = h; w['thigh.L'] = (1 - h) * lw; w['thigh.R'] = (1 - h) * (1 - lw)
    else:
        s = 'L' if x > 0 else 'R'
        sh = 1 - ss(.46, .58, z); hp = ss(.70, .86, z) * .5
        w['hips'] = hp; w['thigh.' + s] = (1 - hp) * (1 - sh); w['shin.' + s] = (1 - hp) * sh
    tot = sum(w.values())
    for n, a in w.items():
        if a > 1e-4: G[n].add([v.index], a / tot, 'REPLACE')
ob.parent = RIG
md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices), 'skin mat', SKIN and SKIN.name)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
