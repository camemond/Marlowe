"""Marlowe - slimmer hips, straight shirt sides (Cam, 11 Dec 2026: "what's with the big hips on our shirts?").

The jeans were 37 cm across the hips, nearly the chest's width, and the sweatshirt (which every top, jacket and
vest is cut from) went in at the waist and out again at the hem to cover them, so every shirt looked hippy.
  jeans       14% narrower from the hips up (eased in from the top of the thighs, z 0.78-0.88): hips 37 -> 32 cm;
              the waistband under the shirt 8% shallower front to back
  sweatshirt  (Cam drew the sides he wanted on the sketch board) the torso's sides drop straight from under the
              sleeves (37 cm across at z 1.27, was 48 with the bulge below the arms) to the hem (33 cm at z 0.915, was 38), and below the ribs it is 8% shallower front to back; it only ever gets smaller, so
              the plate carriers and vests over it can't clip.
Each band of height is scaled in x only, so the front and back keep their shape.
Run on the rigged base, then rebuild the items cut from it (pants, tops, jackets, vests).
Usage: python -I straighten.py "Marlowe player rigged.blend" out.blend
"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
TOP = bpy.data.objects["Top_hoodie"].data; JEANS = bpy.data.objects["Bottom_jeans"].data
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def torso(co):            # not the arms
    return abs(co.x) < 0.26 and not (co.z > 1.28 and abs(co.x) > 0.19)

# jeans: 7% narrower from the hips up
for v in JEANS.vertices:
    v.co.x *= 1 - 0.14 * sstep(0.78, 0.88, v.co.z)
    v.co.y *= 1 - 0.08 * sstep(0.86, 0.94, v.co.z)            # the waistband under the shirt, front to back
# sweatshirt: the true side outline at each height (where the torso's edges cross that height; the mesh is
# decimated, so its vertices alone miss the outline)
EDGES = [(TOP.vertices[e.vertices[0]].co, TOP.vertices[e.vertices[1]].co) for e in TOP.edges]
def W(z):
    best = 0.0
    for a, b in EDGES:
        if (a.z - z) * (b.z - z) > 0 or a.z == b.z: continue
        t = (z - a.z) / (b.z - a.z); p = a.lerp(b, t)
        if torso(p): best = max(best, abs(p.x))
    return best or None
Z = [0.915 + 0.01 * k for k in range(37)]                      # 0.915 .. 1.275
WM = {}
for z in Z:
    w = W(z)
    if w: WM[round(z, 3)] = w
def Wz(z):
    ks = sorted(WM)
    if z <= ks[0]: return WM[ks[0]]
    for a, b in zip(ks, ks[1:]):
        if z <= b: return WM[a] + (WM[b] - WM[a]) * (z - a) / (b - a)
    return WM[ks[-1]]
TOPW, TOPZ, HEMW, HEMZ = 0.185, 1.27, 0.166, 0.915        # Cam's lines on the sketch board: straight sides from under the sleeves
def target(z):
    line = HEMW + (TOPW - HEMW) * (z - HEMZ) / (TOPZ - HEMZ)
    return min(line, Wz(z))                                   # only ever narrows (the carriers and vests sit over it)
print("profile before:", {round(z, 2): round(Wz(z), 3) for z in (0.92, 0.97, 1.0, 1.03, 1.06, 1.09, 1.12, 1.15, 1.21, 1.27)})
for v in TOP.vertices:
    co = v.co
    if not torso(co) or co.z > 1.32: continue
    zc = min(max(co.z, HEMZ), 1.27); k = target(zc) / Wz(zc)
    k = 1 + (k - 1) * (1 - sstep(1.23, 1.32, co.z))        # eases out into the armpits and shoulders
    co.x *= k
    co.y *= 1 - 0.08 * (1 - sstep(1.12, 1.22, co.z))          # 8% shallower front to back below the ribs
EDGES = [(TOP.vertices[e.vertices[0]].co, TOP.vertices[e.vertices[1]].co) for e in TOP.edges]
print("profile after: ", {round(z, 2): round(W(z) or 0, 3) for z in (0.92, 0.97, 1.0, 1.03, 1.06, 1.09, 1.12, 1.15, 1.21, 1.27)})
# armpits (Cam: "is something causing the armpits to be sucked in?"): the torso's sides, as low as z 1.18, were
# tied a third to the arm and shoulder bones, so lowering the arms dragged them 8 cm in and 5 cm up, a dent under
# each arm. Below the armpit the torso now follows the body only; the arm's pull fades in from z 1.27 to 1.33.
OB = bpy.data.objects["Top_hoodie"]; GI = {g.index: g.name for g in OB.vertex_groups}
ARMB = ("shoulder.", "upper_arm.", "forearm.", "hand.")
for v in TOP.vertices:
    if not torso(v.co) or v.co.z > 1.33: continue
    keep = sstep(1.27, 1.33, v.co.z)
    ws = {g.group: g.weight for g in v.groups}
    arm = {i: w for i, w in ws.items() if GI[i].startswith(ARMB)}
    body = {i: w for i, w in ws.items() if i not in arm}
    if not arm: continue
    if not body: body = {OB.vertex_groups["chest"].index: 1e-3}
    moved = sum(arm.values()) * (1 - keep); tb = sum(body.values())
    for i, w in arm.items(): OB.vertex_groups[i].add([v.index], w * keep, "REPLACE")
    for i, w in body.items(): OB.vertex_groups[i].add([v.index], w + moved * w / tb, "REPLACE")
# check: every jeans point under the shirt (z > 0.93) is still inside it (ray parity, 3 directions)
T = BVHTree.FromPolygons([v.co for v in TOP.vertices], [tuple(p.vertices) for p in TOP.polygons])
def inside(p):
    votes = 0
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0.01)).normalized()):
        n, o = 0, p.copy()
        while True:
            loc, _, _, _ = T.ray_cast(o, d, 2.0)
            if loc is None: break
            n += 1; o = loc + d * 1e-4
        votes += n % 2
    return votes >= 2
out = [v.co for v in JEANS.vertices if v.co.z > 0.93 and not inside(v.co)]
print("jeans points poking through the shirt:", len(out))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
