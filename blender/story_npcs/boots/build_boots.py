"""Work boots (15 Dec 2026, Cam: "lets do the work boots"; for the storyline NPCs whose 2D look has boots: Gus, Walt, Sal, Ellis,
Lou, Gus Marsh). Designed by Claude, no reference. Built from scratch on the sneakers' footprint (Shoes in the rigged base):
each boot is a loft of rings from the welt (z .03) to a collar round the ankle (z .165); each point of a ring follows its own curve,
so the toe rises over a rounded toe box and sweeps back along the instep while the heel goes straight up. Under it a 3 cm lug sole
(side band + flat bottom) and, at the top, a padded collar folding in. Object `Boots_work`, materials boot (greyscale leather the page
tints with the shoe colour), boot_sole (dark rubber), both textured from tex_boots.py. Weights: foot bone below the ankle, easing
onto the shin up the shaft. LEVEL hi | lo (ring and side counts).
Usage: python3 -I build_boots.py <models dir> <tex dir> <out blend>"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
MD, TEX, OUT = sys.argv[-3:]; LO = os.environ.get('LEVEL', 'hi') == 'lo'
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
NA = 12 if LO else 16          # points round each ring
# rings: welt, top of the toe cap, middle of the vamp, front of the ankle, middle of the shaft, collar (lo drops the two middles)
RI = [0, 1, 3, 5] if LO else [0, 1, 2, 3, 4, 5]
RINGS = [[0, .16, .38, .58, .78, 1][i] for i in RI]   # texture v for each ring
X0, YT, YH, HW = .105, -.172, .088, .056   # foot centre line x, toe y, heel y, half width at the ball
def foot_outline(t):  # t: angle 0 = toe tip, pi = heel; outline of the welt (egg: wider at the ball, round toe, narrower heel)
    c = (YT + YH) / 2; hl = (YH - YT) / 2
    s, k = math.sin(t), math.cos(t)
    y = c - hl * k
    w = HW * (1.0 if k > 0 else .82) * (abs(s) ** .85)    # ball wider than heel
    if k > .6: w *= .92 + .08 * (1 - k)                   # round the toe
    return V((math.copysign(w, s), y))
ANK = V((0, .012)); SX, SY = .047, .054   # collar ellipse round the ankle (relative to x0)
def collar(t):
    s, k = math.sin(t), math.cos(t)
    return V((SX * s, ANK.y - SY * k))
ZW, ZC = .03, .165
RC = float(os.environ.get('RC', '.035'))
VAMP = .078   # height of the flat top over the foot (Cam, 15 Dec: "The top should stay flat until it hits the front of the ankle")
def ring_pt(t, r):  # point on the upper at angle t, ring r (0 welt .. 5 collar)
    A = foot_outline(t); B = collar(t); k = math.cos(t)
    # side/back wall: straight from the welt outline to the collar
    g = [0, .12, .4, .7, .85, 1][r]; zs = [ZW, .06, .085, .11, .14, ZC][r]
    S = A.lerp(B, g); side = V((S.x, S.y, zs))
    if k <= 0: return side
    # front: up the toe cap, flat back over the foot to the front of the ankle, then straight up the shaft
    inw = (B - A); inw = inw.normalized() * min(.008, inw.length * .3) if inw.length > 1e-6 else V((0, 0))
    # the turn from the top of the foot up the front of the ankle is a curve of radius RC (Cam, 15 Dec: "not so much a 90 degree
    # turn ... put a little curve on it"): ring 2 starts the curve, ring 3 is half way round it, ring 4 ends it
    dv = (B - A); L = dv.length; dv = dv / L if L > 1e-6 else V((0, 0)); rc = min(RC, L * .45)
    F = [(A, ZW), (A + inw, VAMP - .006), (B - dv * rc, VAMP), (B - dv * rc * (1 - .7071), VAMP + rc * (1 - .7071)), (B, VAMP + rc), (B, ZC)][r]
    front = V((F[0].x, F[0].y, F[1])); w = min(1, k * 1.6)
    return front * w + side * (1 - w)
mat_b = bpy.data.materials.new('boot'); mat_s = bpy.data.materials.new('boot_sole')
for m, png, r in ((mat_b, 'boots.png', .7), (mat_s, 'boot_sole.png', .9)):
    m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(TEX + '/' + png); tx.image.pack()
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = r
def build(side):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    T = [2 * math.pi * i / NA for i in range(NA)]
    def P(p, out=0.0, z=None):
        q = V((X0 * side + p.x * side, p.y, p.z if z is None else z)); return q
    rings = [[bm.verts.new(P(ring_pt(t, r))) for t in T] for r in RI]
    faces = []
    def quad(a, b, c, d, uv, m):
        f = bm.faces.new((a, b, c, d)); f.material_index = m
        for l, u in zip(f.loops, uv): l[uvl].uv = u
        faces.append(f); return f
    def uu(i): return i / NA
    for r in range(len(RINGS) - 1):
        for i in range(NA):
            j = (i + 1) % NA; u0, u1 = uu(i), uu(i + 1); v0, v1 = RINGS[r], RINGS[r + 1]
            quad(rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0)
    # padded collar folding in and down a little
    inner = []
    for i, t in enumerate(T):
        p = rings[-1][i].co; c = V((X0 * side, ANK.y, p.z)); d = (p - c); d.z = 0
        inner.append(bm.verts.new(p - d.normalized() * .008 - V((0, 0, .012))))
    for i in range(NA):
        j = (i + 1) % NA
        quad(rings[-1][j], rings[-1][i], inner[i], inner[j], [(uu(i + 1), 1), (uu(i), 1), (uu(i), .96), (uu(i + 1), .96)], 0)
    # sole: welt outset ring at the top of the sole, bottom ring at z 0, flat bottom
    so = [bm.verts.new(P(foot_outline(t) * 1.0 + foot_outline(t).normalized() * .0, z=ZW)) for t in T]
    wt = []
    for i, t in enumerate(T):
        a = foot_outline(t); n = V((a.x, (a.y - (YT + YH) / 2) * .6)).normalized()
        wt.append(bm.verts.new(P(V((a.x + n.x * .006, a.y + n.y * .006, 0)), z=ZW)))
    bt = []
    for i, t in enumerate(T):
        a = foot_outline(t); n = V((a.x, (a.y - (YT + YH) / 2) * .6)).normalized()
        bt.append(bm.verts.new(P(V((a.x + n.x * .005, a.y + n.y * .005, 0)), z=0)))
    for i in range(NA):
        j = (i + 1) % NA
        quad(rings[0][i], wt[i], wt[j], rings[0][j], [(uu(i) * 4, .9), (uu(i) * 4, 1), (uu(i + 1) * 4, 1), (uu(i + 1) * 4, .9)], 1)
        quad(wt[i], bt[i], bt[j], wt[j], [(uu(i) * 4, 1), (uu(i) * 4, 0), (uu(i + 1) * 4, 0), (uu(i + 1) * 4, 1)], 1)
    for v in so: bm.verts.remove(v)
    f = bm.faces.new(list(reversed(bt))); f.material_index = 1
    for l in f.loops: l[uvl].uv = (.5, .2)
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm
me = bpy.data.meshes.new('Boots_work'); bm = bmesh.new()
for side in (1, -1):
    b = build(side); tmp = bpy.data.meshes.new('t'); b.to_mesh(tmp); b.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# outward check: each face should point away from its boot's centre line
for f in bm.faces:
    c = f.calc_center_median(); ax = V((math.copysign(X0, c.x), -.04, c.z))
    if f.calc_area() > 1e-7 and c.z > .002 and (c - ax).dot(f.normal) < 0 and abs(f.normal.z) < .9: f.normal_flip()
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('Boots_work', me); bpy.context.scene.collection.objects.link(ob)
me.materials.append(mat_b); me.materials.append(mat_s)
for p in me.polygons: p.use_smooth = p.material_index == 0
def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
for v in me.vertices:
    s = 'L' if v.co.x > 0 else 'R'; k = sm((v.co.z - .095) / .07) * .75
    for n, w in (('foot.' + s, 1 - k), ('shin.' + s, k)):
        if w > 0: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
