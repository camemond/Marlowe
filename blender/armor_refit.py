"""Refit the armor to the new base clothes (12 Dec 2026, Cam: "Refit ... same look, just fitted"; test on the puffer and the
collared long sleeve with a full beard).

The pieces are rebuilt by the approved scripts themselves, unchanged in look, on the new base:
  1. refit_base.py makes a copy of the rigged base wearing one new thrift top as "Top_hoodie" and the new jeans (pants v2)
     as "Bottom_jeans" (the base's Head is already the approved new head);
  2. brass_set.py builds the brass set on it (carrier fitted and clip-fixed through Relaxed/Walk/Jog on that top, leg guards
     on the new jeans, helmet on the new head), then carrier_fit.py pulls the carrier sides in under the arms;
  3. this script puts them together in the brass set blend: the plate carrier's basis is the long-sleeve fit, and each
     other top's carrier becomes a shape key Fit_<top> (same mesh, only the points move; the 3D page turns on the key of
     the top you wear). Leg guards and helmet come from the long-sleeve build, Head is swapped for the new head so
     tiers.py builds the tin/aluminium/steel helmets on it. Brass knuckles are left as approved.
Then run tiers.py on the result as before. blender/refit_all.sh runs every step.

Usage: python -I armor_refit.py "Marlowe player brass set.blend" <dir with bs_<top>.blend> "Marlowe player rigged.blend"
       (saves the brass set blend in place)
"""
import bpy, sys, os
TGT, VDIR, BASE = sys.argv[-3:]
TOPS = ["longsleeve", "tee", "plain", "collared", "flannel", "track", "hooded", "bomber", "leather", "varsity", "puffer", "denim"]

from mathutils import Vector
from mathutils.bvhtree import BVHTree
SHIRT = {}
def rest_co(path, name):
    bpy.ops.wm.open_mainfile(filepath=path)
    t = bpy.data.objects["Top_hoodie"].data     # that build's top (refit_base.py names it Top_hoodie)
    SHIRT[path] = BVHTree.FromPolygons([v.co.copy() for v in t.vertices], [tuple(p.vertices) for p in t.polygons])
    return [v.co.copy() for v in bpy.data.objects[name].data.vertices]
fits = {k: rest_co(os.path.join(VDIR, f"bs_{k}.blend"), "Brass_plate_carrier") for k in TOPS}
n0 = len(fits["longsleeve"])
assert all(len(v) == n0 for v in fits.values()), {k: len(v) for k, v in fits.items()}

# Square the carrier's sides under the arms. On the new, slimmer tops the clip-fix pass pushed the side points at the
# armpit (front-to-back middle of rings 1 and 2) out to the sleeve, 11-14 cm past the panel, and they stuck out through
# the arm in the standing pose. Each now sits 12 mm outside the line of its front and back neighbours (a straight side panel).
bpy.ops.wm.open_mainfile(filepath=os.path.join(VDIR, "bs_longsleeve.blend"))
_me = bpy.data.objects["Brass_plate_carrier"].data; _ci = _me.materials.find("carrier")
_cv = sorted(set(v for p in _me.polygons if p.material_index == _ci for v in p.vertices))
_co = {i: _me.vertices[i].co.copy() for i in _cv}
SIDES = []
for i, c in _co.items():
    if abs(c.y) < 0.012 and c.z > 1.2 and abs(c.x) > 0.12:
        nb = [j for j, d in _co.items() if j != i and abs(d.z - c.z) < 0.04 and abs(d.y) > 0.05 and d.x * c.x > 0 and abs(d.x) > 0.12]
        SIDES.append((i, nb))
assert len(SIDES) == 4, SIDES
def square_sides(co):
    for i, nb in SIDES:
        side = 1 if co[i].x > 0 else -1
        co[i].x = side * (max(abs(co[j].x) for j in nb) + 0.012)
    return co
# Snug fit (Cam, 12 Dec: "The straps on the plate carrier are too high on some of the other shirts. The side panels can
# also be brought in right up to the models clothing" / "pull in the front and back plates 5mm closer to the center of
# the model. And cut the plate off when it passes through the green fabric of the plate carrier ... Plate carrier should
# be right up tight to the models clothes all the way around"). Per top:
#  - carrier fabric: every point moves straight in toward the body's axis until it sits GAP off that top (never out);
#    the side points at the armpit (SIDES) are then squared again just outside their front/back neighbours;
#  - shoulder straps: the part over the shoulder (|y| < 0.135) drops onto the top, GAP off; the strap ends and the
#    pouches move with the nearest carrier point, so they stay on the panel;
#  - plates: each plate moves in with its panel and then 5 mm more, then its back face is cut at the carrier's outer surface (it used to sit
#    2-3 cm inside the green fabric).
GAP, PLATE_IN = 0.005, 0.005
_vm = {}
for p in _me.polygons:
    for v in p.vertices: _vm.setdefault(v, set()).add(_me.materials[p.material_index].name.split(".")[0])
CARV = [i for i, m in _vm.items() if "carrier" in m]
STRAPV = [i for i, m in _vm.items() if m == {"strap"}]
POUCHV = [i for i, m in _vm.items() if "pouch" in m and "carrier" not in m]
PLATEV = [i for i, m in _vm.items() if m <= {"brass", "brass_hi", "brass_shadow"}]
CARF = [tuple(p.vertices) for p in _me.polygons if _me.materials[p.material_index].name.split(".")[0] == "carrier"]
JIT = ((0, 0), (0.006, 0), (-0.006, 0), (0, -0.006), (0, 0.006), (0.012, -0.012), (-0.012, -0.012))
def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def _ray_in(B, c, d):
    for dy, dz in JIT:   # the plain ray first; a ray along a seam can slip through, so nudge it
        o = c + Vector((d.y * dy, -d.x * dy, dz))
        h = B.ray_cast(o, d, 0.3)[0]
        if h is not None: return h - Vector((d.y * dy, -d.x * dy, dz))
    return None
def snug(co, B):
    old = [c.copy() for c in co]
    for i in CARV:
        c = co[i]; d = Vector((-c.x, -c.y, 0))
        if d.length < 1e-6: continue
        d.normalize(); h = _ray_in(B, c, d)
        if h is None: continue
        t = h - d * GAP
        if (t - Vector((0, 0, t.z))).length < (c - Vector((0, 0, c.z))).length: co[i] = t
    for i, nb in SIDES:
        sx = 1 if co[i].x > 0 else -1; nx = sx * (max(abs(co[j].x) for j in nb) + 0.003)
        if abs(nx) < abs(co[i].x): co[i] = Vector((nx, co[i].y, co[i].z))
    def follow(i):   # move with the nearest carrier point
        j = min(CARV, key=lambda k: (old[k] - old[i]).length)
        return old[i] + (co[j] - old[j])
    for i in POUCHV: co[i] = follow(i)
    for i in STRAPV:
        c = old[i]; w = 1 - _ss(0.10, 0.135, abs(c.y)); f = follow(i)
        loc, nrm, _, d = B.find_nearest(c)
        on = loc + (c - loc).normalized() * GAP if loc is not None and d > GAP else c
        co[i] = f.lerp(on, w)
    BC = BVHTree.FromPolygons(co, CARF)
    for sy in (1, -1):   # each plate follows its panel in, then 5 mm more
        pv = [i for i in PLATEV if old[i].y * sy > 0]
        z0, z1 = min(old[i].z for i in pv), max(old[i].z for i in pv)
        pan = [j for j in CARV if old[j].y * sy > 0.05 and abs(old[j].x) < 0.12 and z0 - 0.02 <= old[j].z <= z1 + 0.02]
        dy = sum(abs(old[j].y) - abs(co[j].y) for j in pan) / len(pan) + PLATE_IN
        for i in pv: co[i] = Vector((co[i].x, co[i].y - sy * dy, co[i].z))
    # back face: one flat face just outside the outermost carrier fabric (and the top) anywhere behind the plate, so no part
    # of the plate sits inside the green fabric (Cam: "cut the plate off when it passes through the green fabric")
    for sy in (1, -1):
        back = [i for i in PLATEV if co[i].y * sy > 0 and not (abs(old[i].y) > 0.16)]
        if not back: continue
        xs = [co[i].x for i in back]; zs = [co[i].z for i in back]; ys = []
        for gx in range(9):
            for gz in range(9):
                x = min(xs) + (max(xs) - min(xs)) * gx / 8; z = min(zs) + (max(zs) - min(zs)) * gz / 8
                o = Vector((x, sy * 0.45, z)); dn = Vector((0, -sy, 0))
                h = BC.ray_cast(o, dn, 0.6)[0]; hs = B.ray_cast(o, dn, 0.6)[0]
                if h is not None and h.y * sy > 0: ys.append(abs(h.y) + 0.001)
                if hs is not None and hs.y * sy > 0: ys.append(abs(hs.y) + 0.004)
        if not ys: continue
        y = max(ys)
        for i in back: co[i] = Vector((co[i].x, sy * y, co[i].z))
    return co
for k in TOPS: fits[k] = snug(square_sides(fits[k]), SHIRT[os.path.join(VDIR, f"bs_{k}.blend")])

bpy.ops.wm.open_mainfile(filepath=TGT)
RIG = bpy.data.objects["Marlowe_rig"]
def swap(src, names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    with bpy.data.libraries.load(src, link=False) as (s, d):
        d.objects = list(names)
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o)
        o.parent = RIG; o.matrix_parent_inverse.identity()
        for md in o.modifiers:
            if md.type == "ARMATURE": md.object = RIG
        for i, m in enumerate(o.data.materials):   # use the blend's own materials ('brass', not 'brass.001'): tiers.py swaps by name
            base = m.name.split(".")[0] if m else None
            if base and base != m.name and bpy.data.materials.get(base): o.data.materials[i] = bpy.data.materials[base]
    for o in list(bpy.data.objects):
        if o.type == "ARMATURE" and o is not RIG: bpy.data.objects.remove(o)
swap(os.path.join(VDIR, "bs_longsleeve.blend"), ["Brass_plate_carrier", "Brass_leg_guards", "Brass_plated_helmet"])
swap(BASE, ["Head"])
car = bpy.data.objects["Brass_plate_carrier"]
for i, v in enumerate(car.data.vertices): v.co = fits["longsleeve"][i]
car.shape_key_add(name="Basis", from_mix=False)
for k in TOPS[1:]:
    kb = car.shape_key_add(name="Fit_" + k, from_mix=False); kb.value = 0.0
    for i, p in enumerate(fits[k]): kb.data[i].co = p
    print(f"Fit_{k}: moves up to {max((p - q).length for p, q in zip(fits[k], fits['longsleeve'])) * 1000:.0f} mm from the long-sleeve fit")
bpy.ops.wm.save_as_mainfile(filepath=TGT)
