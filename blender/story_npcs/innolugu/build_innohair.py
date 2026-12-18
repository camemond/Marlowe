"""Innolugu's hair (18 Dec 2026), copied from Cam's reference photo: short dark hair on the scalp with a tall fan of stiff grey hair
standing up off the top of the head, flaring out wider than the shoulders' half-width, spikes pointing out and up all round,
a small dip in the middle of the top. Dark at the roots, light grey to white at the tips.
python3 -I build_innohair.py <models dir> <out blend>
Makes Hair_inno (hi), Hair_innoB (mid), Hair_innoC (lo) on the approved Head (head bone, material inno_hair with a gradient texture
running root (v 0) to tip (v 1))."""
import bpy, bmesh, sys, os, math, random, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
M, OUT = sys.argv[-2:]
E = lambda k, d: float(os.environ.get(k, d))
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'Marlowe player story parts.blend'))
hd = bpy.data.objects['Head']; hm = hd.data; RIG = bpy.data.objects['Marlowe_rig']
bvh = BVHTree.FromPolygons([v.co.copy() for v in hm.vertices], [tuple(p.vertices) for p in hm.polygons])
C = V((0, .005, 1.64))
def dirv(a, p):
    t, f = math.radians(a), math.radians(p); return V((math.sin(f) * math.sin(t), -math.sin(f) * math.cos(t), math.cos(f)))
def hit(a, p):
    d = dirv(a, p); h = bvh.ray_cast(C + d * .4, -d, .6); return h[0], h[1], d
def polar_for_z(a, zt, lo=5, hi=165):
    for _ in range(30):
        m = (lo + hi) / 2; l = hit(a, m)[0]
        if l is None or l.z < zt: hi = m
        else: lo = m
    return (lo + hi) / 2
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
fold = lambda a: 360 - a if a > 180 else a
# the approved haircuts' hairline (blender/story/hair.py, REF): straight front, short sideburn, round the ear, tapered nape
REFA = [0, 26, 34, 38, 42, 47, 52, 56, 60, 63, 66, 68, 69.5, 72, 74.4]
REFZ = [1.713, 1.712, 1.709, 1.711, 1.713, 1.711, 1.704, 1.695, 1.683, 1.672, 1.66, 1.651, 1.646, 1.645, 1.646]
EARLINE = lambda a: 1.615 + (1.674 - 1.615) * math.sqrt(max(0., 1 - ((a - 96) / 22.5) ** 2))
NAPEA = [117, 125, 140, 155, 168, 180]; NAPEZ = [EARLINE(117), 1.612, 1.588, 1.572, 1.563, 1.56]
def line_z(a):
    if a <= 74.4: return float(np.interp(a, REFA, REFZ))
    if a <= 117: return (max(EARLINE(a), 1.646) if a <= 96 else EARLINE(a)) + .004
    return float(np.interp(a, NAPEA, NAPEZ))
Z0 = 1.713                                   # front hairline: tower heights are measured from here (photo: 1 px ~ 1 mm)
BASEP = E('BASEP', 50)                       # the fan grows out of the scalp inside this angle from the crown
# fan outline from the photo, half-width x (side to side) at each height above the hairline; front-to-back is DEPTH of that
PROF_H = [None, .04, .09, .14, .178]
PROF_R = [None, .098, .13, .158, .16]
TOP_H = E('TOPH', .165)                      # middle of the top (a small dip below the rim)
DEPTH = E('DEPTH', .78)
YC = .012                                    # fan centred a little behind the face
def texmat():
    mat = bpy.data.materials.new('inno_hair'); mat.use_nodes = True; nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1.
    img = bpy.data.images.new('inno_hair_grad', 4, 64); px = []
    stops = [(0, (.11, .11, .12)), (.15, (.2, .2, .21)), (.4, (.38, .38, .4)), (.65, (.55, .55, .58)), (.85, (.7, .7, .73)), (1, (.86, .86, .88))]
    for j in range(64):
        t = j / 63
        for k in range(len(stops) - 1):
            if stops[k][0] <= t <= stops[k + 1][0]:
                u = (t - stops[k][0]) / (stops[k + 1][0] - stops[k][0]); c = [a + (b - a) * u for a, b in zip(stops[k][1], stops[k + 1][1])]; break
        for i in range(4): px += [c[0], c[1], c[2], 1]
    img.pixels = px; img.pack()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Linear'
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); return mat
MAT = texmat()
def build(name, NA, NR_CAP, NSP, seed):
    rnd = random.Random(seed)
    bm = bmesh.new(); uvs = {}
    def vert(p, v):
        q = bm.verts.new(p); uvs[q] = v; return q
    AZ = [360 * i / NA for i in range(NA)]
    # 1) thin cap on the scalp from the base of the fan down to the hairline (short dark hair at the sides and back)
    l0 = []; cap = []
    for a in AZ:
        f = fold(a); pe = polar_for_z(f, line_z(f)); col = []
        for j in range(NR_CAP + 1):
            p = BASEP + (pe - BASEP) * j / NR_CAP; l, n, d = hit(a, p)
            col.append(vert(l + d / max(d.dot(n), .5) * (.0075 * 20 / NA * (1 - .4 * j / NR_CAP)), .03))
        l, n, d = hit(a, pe + 1.2); col.append(vert(l + d * .0008, .03)); cap.append(col)
    # 2) the fan: rings from the cap's top ring up to the rim, then the top dipping to the middle
    rings = [[c[0] for c in cap]]
    for h, r in zip(PROF_H[1:], PROF_R[1:]):
        ring = []
        for a in AZ:
            t = math.radians(a); x = math.sin(t) * r; y = -math.cos(t) * r * DEPTH + YC
            wob = 1 + .05 * math.sin(3 * t + seed) ; ring.append(vert(V((x * wob, y * wob, Z0 + h + .008 * math.cos(2 * t))), .08 + .5 * h / PROF_H[-1]))
        rings.append(ring)
    top = vert(V((0, YC, Z0 + TOP_H)), .6)
    n = len(AZ); faces = []
    for i in range(n):
        k = (i + 1) % n
        for j in range(NR_CAP + 1): faces.append([cap[i][j], cap[i][j + 1], cap[k][j + 1], cap[k][j]])
        for j in range(len(rings) - 1): faces.append([rings[j][i], rings[j][k], rings[j + 1][k], rings[j + 1][i]])
        faces.append([rings[-1][i], rings[-1][k], top])
    for fv in faces: bm.faces.new(fv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # 3) spikes: thin three-sided points growing out of the fan, pointing out and up (out at the sides, up on the top)
    body = [f for f in bm.faces if not any(v in set(x for c in cap for x in c[1:]) for v in f.verts)]
    tree = BVHTree.FromBMesh(bm)
    ROWS = [(.015, 1.6, .55), (.05, 1.3, .85), (.09, 1.0, 1.05), (.13, .8, 1.2), (.165, 1.1, 1.2), (.172, 5., .85)]   # height, rise, length scale
    per = max(3, NSP // len(ROWS)); made = 0
    for ri, (hgt, rise, ls) in enumerate(ROWS):
        cnt = per if ri < len(ROWS) - 1 else max(3, per // 2)
        for q in range(cnt):
            a = 360 * (q + (.5 if ri % 2 else 0) + rnd.uniform(-.3, .3)) / cnt
            t = math.radians(a); out = V((math.sin(t), -math.cos(t) * DEPTH, 0)).normalized()
            if ri == len(ROWS) - 1: out = out * rnd.uniform(.2, .6)
            o = V((0, YC, Z0 + hgt)); hitp = tree.ray_cast(o + out.normalized() * .5, -out.normalized(), 1.)
            if hitp[0] is None: continue
            base = hitp[0] - out.normalized() * .006; u = hgt / TOP_H
            d = (out.normalized() + V((0, 0, rise * rnd.uniform(.8, 1.25)))).normalized()
            d = (d + V((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0))).normalized()
            L = rnd.uniform(.06, .09) * ls * (1 + .25 * abs(math.sin(t))); w = rnd.uniform(.017, .024); th = .006
            sx = d.cross(V((0, 0, 1)) if abs(d.z) < .95 else V((1, 0, 0))).normalized(); sy = d.cross(sx)
            b = [vert(base + sx * w, .1 + .45 * u), vert(base - sx * w, .1 + .45 * u), vert(base + sy * th, .1 + .45 * u)]
            tip = vert(base + d * L, .97)
            for i in range(3): bm.faces.new([b[i], b[(i + 1) % 3], tip])
            made += 1
    print(name, 'tufts', made)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (.5, uvs.get(lp.vert, 0.))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(MAT)
    g = o.vertex_groups.new(name='head'); g.add(range(len(me.vertices)), 1., 'REPLACE')
    o.parent = RIG; o.modifiers.new('Armature', 'ARMATURE').object = RIG
    print(name, 'tris', sum(len(p.vertices) - 2 for p in me.polygons)); return o
keep = [build('Hair_inno', 20, 3, 100, 3), build('Hair_innoB', 16, 3, 64, 3), build('Hair_innoC', 12, 3, 40, 3)]
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in keep and o.name not in ('Head', 'Face', 'Top_collared', 'Bottom_jeans', 'Skin_collared'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
