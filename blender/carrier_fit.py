"""Pull a plate carrier's sides in onto the (slimmer, 11 Dec) sweatshirt: any carrier point further than GAP off the
shirt moves toward its nearest shirt point until it sits GAP off it, with a soft blend over the strip under the arms
(z 1.12-1.26, |x| > 0.12, fading out below the armpit, where the shirt still partly follows the arm; the front and back plates are already fitted). The shirt is taken from the rigged base.
Usage: python -I carrier_fit.py target.blend "Marlowe player rigged.blend" Name [Name ...]   (saves target in place)"""
import bpy, sys
from mathutils.bvhtree import BVHTree
TGT, BASE, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]
GAP = 0.008
bpy.ops.wm.open_mainfile(filepath=BASE)
T = bpy.data.objects["Top_hoodie"].data
VS = [v.co.copy() for v in T.vertices]; FS = [tuple(p.vertices) for p in T.polygons]
bpy.ops.wm.open_mainfile(filepath=TGT)
B = BVHTree.FromPolygons(VS, FS)
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
for n in NAMES:
    me = bpy.data.objects[n].data; moved = 0; worst = 0.0
    for v in me.vertices:
        c = v.co
        w = sstep(0.12, 0.16, abs(c.x)) * sstep(1.10, 1.14, c.z) * (1 - sstep(1.24, 1.28, c.z))   # stops below the armpit: the shirt there still partly follows the arm
        if w <= 0: continue
        loc, nrm, _, d = B.find_nearest(c)
        if loc is None or d <= GAP: continue
        target = loc + (c - loc).normalized() * GAP
        v.co = c.lerp(target, w); moved += 1; worst = max(worst, d)
    me.update(); print(f"{n}: {moved} points pulled in (furthest was {worst*1000:.0f} mm off)")
bpy.ops.wm.save_as_mainfile(filepath=TGT)
