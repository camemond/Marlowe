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

def rest_co(path, name):
    bpy.ops.wm.open_mainfile(filepath=path)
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
for k in TOPS: fits[k] = square_sides(fits[k])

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
