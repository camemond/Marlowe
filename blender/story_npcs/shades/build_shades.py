"""Sunglasses (16 Dec 2026, the 2D look option `shades`: two black rectangles over the eyes). Designed by Claude from the 2D drawing:
plain square dark frames with dark lenses, a bridge over the nose and two arms back over the ears; no brand marks.
Each lens is a flat panel turned WRAP degrees back round the face, set CLR in front of the frontmost skin behind it; the arms run
from the lens's outer edge to the top of the ear and are kept GAPS outside the side of the head.
LEVEL hi | mid | lo: outline points per lens 8 / 6 / 4; hi and mid frames have depth and four-sided arms (hi with an ear hook),
lo is a flat front and flat arms. Materials shades_frame, shades_lens (baked, not tinted). Weights: the skin under each point.
Usage: python3 -I build_shades.py <models dir> <out blend>   (env LEVEL, NAME)"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
MD, OUT = sys.argv[-2:]
LEV = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Shades')
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Head', 'Face']
for o in d.objects: bpy.context.scene.collection.objects.link(o)
head, face = d.objects
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
dg = bpy.context.evaluated_depsgraph_get()
T = [BVHTree.FromObject(o, dg) for o in (head, face)]
def front(x, z):
    b = None
    for t in T:
        h = t.ray_cast(V((x, -.5, z)), V((0, 1, 0)), 1)
        if h[0] and (b is None or h[0].y < b): b = h[0].y
    return b
def side(y, z):
    b = 0
    for t in T:
        h = t.ray_cast(V((.5, y, z)), V((-1, 0, 0)), 1)
        if h[0] and h[0].x > b: b = h[0].x
    return b
N = {'hi': 8, 'mid': 6, 'lo': 4}[LEV]
CX, CZ = .0365, 1.6445          # lens centre (the eyes run x .016-.051, z 1.640-1.651)
HW, HH = .0300, .0205           # half width and height of the frame
FW = .0042                      # frame width round the lens
DEP = .003 if LEV != 'lo' else 0
WRAP = math.radians(float(os.environ.get('WRAP', '27'))); CLR = .004; GAPS = .003
def outline(k):                 # outline points (a across, b up); wider at the top, like the 2D rectangles with eased corners
    P = []
    for i in range(N):
        t = 2 * math.pi * (i + .5) / N
        c, s_ = math.cos(t), math.sin(t)
        e = .45 if N > 4 else 1
        a = HW * math.copysign(abs(c) ** e, c) / (math.cos(math.pi / N) ** e if N > 4 else math.cos(math.pi / 4))
        b = HH * math.copysign(abs(s_) ** e, s_) / (math.cos(math.pi / N) ** e if N > 4 else math.sin(math.pi / 4))
        a = max(-HW, min(HW, a)); b = max(-HH, min(HH, b))
        a *= 1 - .10 * (1 - (b / HH + 1) / 2)      # a little narrower at the bottom
        P.append((a * k[0], b * k[1]))
    return P
def frame(s):                   # the lens plane on side s: origin, across (outward and back), up, forward
    u = V((s * math.cos(WRAP), math.sin(WRAP), 0)); n = V((s * math.sin(WRAP), -math.cos(WRAP), 0))
    return u, V((0, 0, 1)), n
# how far forward the lens plane must sit: CLR in front of the frontmost skin behind it (the nose's flank left out)
y0 = 0
u, v, n = frame(1)
need = -9
for i in range(13):
    for j in range(9):
        a = -HW + 2 * HW * i / 12; b = -HH + 2 * HH * j / 8
        p = V((CX, 0, CZ)) + u * a + v * b
        if p.x < .013: continue
        f = front(p.x, p.z)
        if f is not None: need = max(need, p.y - (f - CLR - DEP))
y0 = -need
nose = front(0, CZ + HH * .45)
print('lens plane y at centre %.3f, nose %.3f' % (y0, nose))
bm = bmesh.new(); ml = bm.faces.layers.int.new('m')
def F(vs, m=0):
    f = bm.faces.new(vs); f[ml] = m; return f
HINGE = {}
for s in (1, -1):
    u, v, n = frame(s); O = V((s * CX, y0, CZ))
    out = outline((1, 1)); inn = outline(((HW - FW) / HW, (HH - FW) / HH))
    vo = [bm.verts.new(O + u * a + v * b) for a, b in out]
    vi = [bm.verts.new(O + u * a + v * b - n * (.0008 if DEP else 0)) for a, b in inn]
    flip = s < 0
    def Q(a, b, c, d_, m=0): F((a, b, c, d_) if not flip else (d_, c, b, a), m)
    for i in range(N):
        j = (i + 1) % N; Q(vo[i], vo[j], vi[j], vi[i])
    F(vi if not flip else vi[::-1], 1)
    if DEP:
        vb = [bm.verts.new(O + u * a + v * b - n * DEP) for a, b in out]
        for i in range(N):
            j = (i + 1) % N; Q(vb[i], vb[j], vo[j], vo[i])
    # the outline point furthest out and its neighbour above: the hinge, and the inner top point for the bridge
    oi = max(range(N), key=lambda i: out[i][0] + .2 * out[i][1])
    HINGE[s] = O + u * (HW * .98) + v * (HH * .45) - n * DEP
    HINGE[(s, 'in')] = O - u * (HW * .93) + v * (HH * .42)
# bridge: a bar between the two inner edges, kept in front of the nose
a, b = HINGE[(1, 'in')], HINGE[(-1, 'in')]
by = min(a.y, nose - .003)
h = .0045; dz = V((0, 0, h / 2)); back = V((0, max(DEP, .002), 0))
q = [V((a.x, by, a.z)), V((b.x, by, b.z))]
if LEV == 'lo':
    F((bm.verts.new(q[0] + dz), bm.verts.new(q[1] + dz), bm.verts.new(q[1] - dz), bm.verts.new(q[0] - dz)))
else:
    A = [bm.verts.new(q[0] + dz), bm.verts.new(q[0] - dz), bm.verts.new(q[0] - dz + back), bm.verts.new(q[0] + dz + back)]
    B = [bm.verts.new(q[1] + dz), bm.verts.new(q[1] - dz), bm.verts.new(q[1] - dz + back), bm.verts.new(q[1] + dz + back)]
    F((A[0], B[0], B[1], A[1])); F((A[3], B[3], B[0], A[0])); F((A[1], B[1], B[2], A[2]))
# arms: hinge -> top of the ear (-> hook down behind it), outside the side of the head
EAR = V((0, .008, 1.658)); HOOK = V((0, .030, 1.626))
for s in (1, -1):
    H = HINGE[s].copy()
    path = [H]
    ts = (.33, .66, 1) if LEV == 'hi' else (.45, 1)
    def clear(t):   # how far out the arm must be at t: outside the head there and half way to its neighbours
        return max(side(H.y + (EAR.y - H.y) * tt, H.z + (EAR.z - H.z) * tt) for tt in (t - .12, t, t + .12) if 0 <= tt <= 1.05) + GAPS
    xe = max(clear(tt / 10) for tt in range(6, 11))     # the back half runs straight along the widest part of the head
    for t in ts:
        y = H.y + (EAR.y - H.y) * t; z = H.z + (EAR.z - H.z) * t
        x = max(abs(H.x) + (xe - abs(H.x)) * min(1, t / ts[0]), clear(t))
        path.append(V((s * x, y, z)))
    if LEV != 'lo': path.append(V((s * (side(HOOK.y, HOOK.z) + GAPS), HOOK.y, HOOK.z)))   # hook down behind the ear (mid too: Cam, 16 Dec)
    hs = [.0055] + [.0055 - .002 * min(1, k / 2) for k in range(1, len(path))]
    if LEV == 'lo':
        R = [(bm.verts.new(p + V((0, 0, hh / 2))), bm.verts.new(p - V((0, 0, hh / 2)))) for p, hh in zip(path, hs)]
        for k in range(len(R) - 1):
            vs = (R[k][0], R[k + 1][0], R[k + 1][1], R[k][1]); F(vs if s > 0 else vs[::-1])
    else:
        W = .0022; R = []
        for k, (p, hh) in enumerate(zip(path, hs)):
            up = V((0, 0, hh / 2)) if k < len(path) - 1 else (path[k] - path[k - 1]).normalized().cross(V((s, 0, 0))) * (hh / 2) * s
            ox = V((s * W, 0, 0))
            R.append([bm.verts.new(p + up), bm.verts.new(p + up + ox), bm.verts.new(p - up + ox), bm.verts.new(p - up)])
        for k in range(len(R) - 1):
            for i in range(4):
                j = (i + 1) % 4; vs = (R[k][i], R[k + 1][i], R[k + 1][j], R[k][j]); F(vs if s > 0 else vs[::-1])
        F(R[-1] if s < 0 else R[-1][::-1])
bm.normal_update()
bmesh.ops.triangulate(bm, faces=bm.faces[:])
me = bpy.data.meshes.new(NAME); bm.to_mesh(me)
mf = bpy.data.materials.new('shades_frame'); mlz = bpy.data.materials.new('shades_lens')
for m, col, ro in ((mf, (.012, .012, .014, 1), .5), (mlz, (.006, .007, .010, 1), .12)):
    m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = 0
    m.use_backface_culling = False
me.materials.append(mf); me.materials.append(mlz)
for p, f in zip(me.polygons, bm.faces): p.material_index = f[ml]; p.use_smooth = False
bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
# weights: the skin under each point (the head is not rigid on the head bone)
names = {g.index: g.name for g in head.vertex_groups}
kd = KDTree(len(head.data.vertices))
for vtx in head.data.vertices: kd.insert(vtx.co, vtx.index)
kd.balance()
for vtx in me.vertices:
    acc = {}
    for c, i, dist in kd.find_n(vtx.co, 4):
        k = 1 / (dist + .003)
        for gg in head.data.vertices[i].groups:
            if names[gg.group] in RIG.data.bones and gg.weight > .001: acc[names[gg.group]] = acc.get(names[gg.group], 0) + gg.weight * k
    top4 = sorted(acc.items(), key=lambda a: -a[1])[:4]; sm_ = sum(w for _, w in top4)
    for n_, w in top4:
        (ob.vertex_groups.get(n_) or ob.vertex_groups.new(name=n_)).add([vtx.index], w / sm_, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
bpy.data.objects.remove(head); bpy.data.objects.remove(face)
print(NAME, 'tris', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
