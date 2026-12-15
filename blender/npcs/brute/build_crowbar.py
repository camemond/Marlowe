"""The camp brute's crowbar (15 Dec 2026; designed by Claude from the 2D brute: a red crowbar in his right hand). Laid out in the
Relaxed pose through the right fist, then moved back to the rest pose and weighted to hand.R, so it moves with the hand in every clip.
Straight hex shaft, a slightly bent flat chisel end above the fist, a gooseneck with a split claw at the far end; worn bare steel at
both tips. python3 -I build_crowbar.py <models dir> <out blend>   env LEVEL hi|lo"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V, Matrix
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MD, OUT = A[0], A[1]; LV = os.environ.get('LEVEL', 'hi')
TILT = float(os.environ.get("TILT", 50)); K, NARC = (6, 7) if LV == 'hi' else (5, 4)
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene
rig = bpy.data.objects['Marlowe_rig']
rig.animation_data_create(); rig.animation_data.action = bpy.data.actions['Relaxed']; sc.frame_set(1); bpy.context.view_layer.update()
hands = bpy.data.objects['Hands']; dg = bpy.context.evaluated_depsgraph_get(); he = hands.evaluated_get(dg).to_mesh()
pb = rig.pose.bones['hand.R']; Mp = rig.matrix_world @ pb.matrix; Mr = rig.matrix_world @ rig.data.bones['hand.R'].matrix_local
# fist centre: the right hand's posed points, middle of the lower two thirds (the curled fingers)
hp = [rig.matrix_world @ v.co for v in he.vertices if v.co.x < 0]
hd = Mp.to_translation(); ax = (Mp.to_3x3() @ V((0, 1, 0))).normalized()     # bone y = along the hand
proj = [(p - hd).dot(ax) for p in hp]; L = max(proj)
fist = [p for p, s in zip(hp, proj) if .35 * L < s < .9 * L]
FC = sum(fist, V()) / len(fist)
print('fist centre', tuple(round(x, 3) for x in FC), 'hand length', round(L, 3))
GRIP = os.environ.get('GRIP')   # 'bat': lie along the bat's grip (the player's Hold_bat / Swing), built straight in the rest pose
if GRIP:
    from mathutils import Matrix
    import numpy as np
    rig.animation_data.action = None; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    with bpy.data.libraries.load(MD + '/Marlowe held items.blend', link=False) as (a_, b_): b_.objects = ['Held_' + GRIP]
    hb = b_.objects[0]; g = list(hb['grip']); G = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
    l_, r_, _ = (rig.matrix_world @ rig.data.bones['hand.R'].matrix_local).decompose()
    W = Matrix.Translation(l_) @ r_.to_matrix().to_4x4() @ G
    P = np.array([tuple(W @ v.co) for v in hb.data.vertices]); c = P.mean(0); _, _, vt = np.linalg.svd(P - c); a = vt[0]; t = (P - c) @ a
    # the knob end is the thin end: radius near each end
    def rad(q): m = np.abs(t - q) < .03; return np.linalg.norm((P[m] - c) - np.outer(t[m], a), axis=1).max()
    if rad(t.min() + .02) > rad(t.max() - .02): a = -a; t = -t
    hd = rig.data.bones['hand.R']; HM = (rig.matrix_world @ hd.head_local + rig.matrix_world @ hd.tail_local) / 2
    s0 = float((np.array(HM) - c) @ a); FC = V(tuple(c + a * s0)); D = V(tuple(a))
    side = (r_.to_matrix() @ V((0, 0, 1))); side = (side - D * side.dot(D)).normalized()
    UP = side.cross(D).normalized()
    Mp = Mr = Matrix.Identity(4)   # already in the rest pose
    print('GRIP', GRIP, 'fist', tuple(round(x, 3) for x in FC), 'dir', tuple(round(x, 3) for x in D))
# bar direction: through the fist across the hand, forward and tipped down
if not GRIP:
  side = (Mp.to_3x3() @ V((1, 0, 0))).normalized()
  D = V((0, -1, 0)); D = (D - ax * D.dot(ax)).normalized()                       # forward, square to the hand
  D = (D * math.cos(math.radians(TILT)) + ax * math.sin(math.radians(TILT))).normalized()   # tipped down, carried loosely
  UP = -ax  # the hook curls back up toward the wrist side
  UP = (UP - D * UP.dot(D)).normalized()
R0 = .0105
path = []   # (point, radius, material)
path.append((FC - D * .115 + UP * .016, .0075, 'crow_steel'))   # flat chisel tip, bent a little
path.append((FC - D * .095 + UP * .010, .009, 'crow_steel'))
path.append((FC - D * .07, R0, 'crowbar'))
for s in (.10, .25, .40): path.append((FC + D * s, R0, 'crowbar'))
# gooseneck: an arc of radius .045 bending away from UP (down), then the claw coming back
C0 = FC + D * .40; RA = .045; cen = C0 - UP * RA
for q in range(1, NARC + 1):
    th = math.radians(165) * q / NARC
    p = cen + (UP * math.cos(th) + D * math.sin(th)) * RA
    path.append((p, R0 if q < NARC - 1 else R0 * .85, 'crowbar' if q < NARC - 1 else 'crow_steel'))
last = path[-1][0]; prev = path[-2][0]; tdir = (last - prev).normalized()
path.append((last + tdir * .022, .006, 'crow_steel'))
bm = bmesh.new(); rings = []
for q, (p, r, m) in enumerate(path):
    t = (path[min(q + 1, len(path) - 1)][0] - path[max(q - 1, 0)][0]).normalized()
    u = side - t * side.dot(t); u.normalize(); w = t.cross(u)
    sq = (1.0, .45) if m == 'crow_steel' and (q == 0 or q == len(path) - 1) else (1.0, 1.0)   # flattened tips
    rings.append(([bm.verts.new(p + (u * math.cos(2 * math.pi * k / K) * sq[0] + w * math.sin(2 * math.pi * k / K) * sq[1]) * r) for k in range(K)], m))
MN = ['crowbar', 'crow_steel']
for (r1, m1), (r2, m2) in zip(rings, rings[1:]):
    for k in range(K):
        f = bm.faces.new((r1[k], r1[(k + 1) % K], r2[(k + 1) % K], r2[k])); f.material_index = MN.index(m2 if m2 == 'crow_steel' else m1)
for rg, rev in ((rings[0][0], True), (rings[-1][0], False)):
    f = bm.faces.new(list(reversed(rg)) if rev else rg); f.material_index = 1
bm.normal_update()
cen_all = sum((p for p, _, _ in path), V()) / len(path)
for f in bm.faces:
    pass
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
# posed -> rest for hand.R
T = Mr @ Mp.inverted()
for v in bm.verts: v.co = T @ v.co
me = bpy.data.meshes.new('Crowbar'); bm.to_mesh(me); bm.free()
for n, (h, rgh, met) in zip(MN, (('#7a2a22', .55, 0.), ('#8a8c8e', .4, 0.))):
    m = bpy.data.materials.new(n); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; h = h.lstrip('#')
    bs.inputs['Base Color'].default_value = tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,); bs.inputs['Roughness'].default_value = rgh
    me.materials.append(m)
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(50))
ob = bpy.data.objects.new('Crowbar', me); sc.collection.objects.link(ob); ob.parent = rig
ob.vertex_groups.new(name='hand.R').add(list(range(len(me.vertices))), 1, 'REPLACE'); ob.modifiers.new('a', 'ARMATURE').object = rig
for o in list(sc.objects):
    if o.type == 'MESH' and o is not ob: bpy.data.objects.remove(o)
print('CROWBAR', LV, sum(len(p.vertices) - 2 for p in me.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
