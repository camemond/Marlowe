"""Clip-fix the plate carrier's per-top fits through Relaxed / Walk / Jog (12 Dec 2026, armor refit; Cam: "test the plate
carrier against all the shirts"). armor_refit.py pulls the carrier in tight (5 mm) in the rest pose, but each top bends
with its own weights, so in motion a top can come through the carrier's flat panels. For one top: any point of that top
that ends up past the carrier fabric or a strap (ray from the body's axis at that height) pushes the hit face's points
out, in rest space and away from the body axis, by its depth + MARGIN; repeated until no top point is past. Pouches and
the strap ends move with the nearest carrier point. Then each plate's back face is cut again at the carrier's outer
surface (never inside the top).
Usage:  python -I carrier_clipfix.py check "Marlowe player brass set.blend" "Marlowe player rigged.blend" "story/Marlowe player story parts.blend" outdir top [top ...]
        python -I carrier_clipfix.py merge "Marlowe player brass set.blend" outdir   (writes every outdir/<top>.json into the keys, saves in place)"""
import bpy, sys, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MARGIN = 0.004
TOPS = ["longsleeve", "tee", "plain", "collared", "flannel", "track", "hooded", "bomber", "leather", "varsity", "puffer", "denim"]
if "merge" in sys.argv:
    BS, OD = sys.argv[-2:]
    bpy.ops.wm.open_mainfile(filepath=BS); me = bpy.data.objects["Brass_plate_carrier"].data; kb = me.shape_keys.key_blocks
    for t in TOPS:
        p = os.path.join(OD, t + ".json")
        if not os.path.exists(p): print("no fit for", t); continue
        K = kb.get("Fit_" + t) or kb["Basis"]
        for i, c in enumerate(json.load(open(p))):
            K.data[i].co = Vector(c)
            if K.name == "Basis": me.vertices[i].co = Vector(c)
        print("merged", t)
    bpy.ops.wm.save_mainfile(); sys.exit(0)
a = sys.argv; i = a.index("check"); BS, BASE, STORY, OD = a[i + 1:i + 5]; DO = a[i + 5:]
os.makedirs(OD, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BASE)
RIG = bpy.data.objects["Marlowe_rig"]
def app(path, names):
    with bpy.data.libraries.load(path, link=False) as (s, d): d.objects = [n for n in names if n in s.objects]
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for md in o.modifiers:
            if md.type == "ARMATURE": md.object = RIG
app(STORY, ["Top_" + t for t in DO]); app(BS, ["Brass_plate_carrier"])
sc = bpy.context.scene; C = bpy.data.objects["Brass_plate_carrier"]; me = C.data; kbs = me.shape_keys.key_blocks
mats = [m.name.split(".")[0] for m in me.materials]
CF = [p.index for p in me.polygons if mats[p.material_index] in ("carrier", "strap")]
CFS = set(CF)
vm = {}
for p in me.polygons:
    for v in p.vertices: vm.setdefault(v, set()).add(mats[p.material_index])
CARV = [i for i, m in vm.items() if "carrier" in m]; STRAPV = [i for i, m in vm.items() if m == {"strap"}]
POUCHV = [i for i, m in vm.items() if "pouch" in m and "carrier" not in m]
PLATEV = [i for i, m in vm.items() if m <= {"brass", "brass_hi", "brass_shadow"}]
PF = [p.index for p in me.polygons if mats[p.material_index] in ("brass", "brass_hi", "brass_shadow")]
CARF = [tuple(p.vertices) for p in me.polygons if mats[p.material_index] == "carrier"]
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return vs, fs
def frames():
    out = [("Relaxed", 1)]
    for a in ("Walk", "Jog"):
        act = bpy.data.actions.get(a)
        if act: out += [(a, f) for f in range(1, int(act.frame_range[1]) + 1, 2)]
    return out
FR = frames()
for FIT in DO:
    U = bpy.data.objects["Top_" + FIT]
    for kb in kbs[1:]: kb.value = 1.0 if kb.name == "Fit_" + FIT else 0.0
    KEY = kbs.get("Fit_" + FIT) or kbs["Basis"]
    zs = [d.co.z for d in KEY.data]; z0, z1 = min(zs), max(zs)
    UI = [v.index for v in U.data.vertices if z0 + 0.005 < v.co.z < z1 + 0.03 and abs(v.co.x) < 0.17]
    SB = BVHTree.FromPolygons([v.co.copy() for v in U.data.vertices], [tuple(p.vertices) for p in U.data.polygons])
    def check(FL=CF):
        need = {}; tot = 0; worst = 0
        for name, f in FR:
            act = bpy.data.actions.get(name); RIG.animation_data_create(); RIG.animation_data.action = act
            try: RIG.animation_data.action_slot = act.slots[0]
            except Exception: pass
            sc.frame_set(f); bpy.context.view_layer.update()
            hv, _ = ev(U); cv, cf = ev(C)
            T = BVHTree.FromPolygons(cv, [cf[i] for i in FL]); tv = [hv[i] for i in UI]
            for i in UI:
                p = hv[i]; sl = [q for q in tv if abs(q.z - p.z) < 0.05]
                if len(sl) < 4: continue
                ax = Vector(((min(q.x for q in sl) + max(q.x for q in sl)) / 2, (min(q.y for q in sl) + max(q.y for q in sl)) / 2, p.z))
                d = p - ax; L = d.length
                if L < 1e-4: continue
                h = T.ray_cast(ax, d / L, L + MARGIN)
                if h[0] is None: continue
                pen = L + MARGIN - h[3]
                if pen > 0.08: continue
                if pen > MARGIN: tot += 1; worst = max(worst, pen - MARGIN)
                for v in cf[FL[h[2]]]: need[v] = max(need.get(v, 0), pen)
        return need, tot, worst
    for it in range(int(os.environ.get("ITERS","8"))):
        need, tot, worst = check()
        print(f"{FIT} pass {it}: {tot} shirt point-hits past the carrier, worst {worst*1000:.0f} mm; {len(need)} carrier points to push", flush=True)
        if not need: break
        old = [d.co.copy() for d in KEY.data]
        for v, n in need.items():
            c = KEY.data[v].co; o = Vector((c.x, c.y, 0)); 
            if o.length < 1e-6: continue
            KEY.data[v].co = c + o.normalized() * (n * 1.15 + 0.001)
        new = [d.co.copy() for d in KEY.data]
        for i in POUCHV:   # pouches move with the nearest carrier point
            j = min(CARV, key=lambda k: (old[k] - old[i]).length); KEY.data[i].co = old[i] + (new[j] - old[j])
        for i in STRAPV:
            if i not in need and abs(old[i].y) > 0.12:
                j = min(CARV, key=lambda k: (old[k] - old[i]).length); KEY.data[i].co = old[i] + (new[j] - old[j])
        if KEY.name == "Basis":
            for i, d in enumerate(KEY.data): me.vertices[i].co = d.co
        me.update()
    # re-cut the plates' back faces at the carrier's outer surface (front faces stay)
    co = [d.co.copy() for d in KEY.data]; BC = BVHTree.FromPolygons(co, CARF)
    # back face: one flat face just outside the outermost carrier fabric (and the top) anywhere behind the plate, so no part
    # of the plate sits inside the green fabric (Cam: "cut the plate off when it passes through the green fabric")
    yf = {s: max(abs(co[i].y) for i in PLATEV if co[i].y * s > 0) for s in (1, -1)}
    for sy in (1, -1):
        back = [i for i in PLATEV if co[i].y * sy > 0 and not (abs(co[i].y) > yf[sy] - 0.012)]
        if not back: continue
        xs = [co[i].x for i in back]; zs = [co[i].z for i in back]; ys = []
        for gx in range(9):
            for gz in range(9):
                x = min(xs) + (max(xs) - min(xs)) * gx / 8; z = min(zs) + (max(zs) - min(zs)) * gz / 8
                o = Vector((x, sy * 0.45, z)); dn = Vector((0, -sy, 0))
                h = BC.ray_cast(o, dn, 0.6)[0]; hs = SB.ray_cast(o, dn, 0.6)[0]
                if h is not None and h.y * sy > 0: ys.append(abs(h.y) + 0.001)
                if hs is not None and hs.y * sy > 0: ys.append(abs(hs.y) + 0.004)
        if not ys: continue
        y = max(ys)
        for i in back: KEY.data[i].co = Vector((co[i].x, sy * y, co[i].z))
    if KEY.name == "Basis":
        for i, d in enumerate(KEY.data): me.vertices[i].co = d.co
    me.update()
    # plates are rigid: where the top comes through a plate in motion, move that whole plate straight out (its back face
    # stays flat, so the plate just sits a little further off the fabric there)
    for it in range(4):
        need, tot, worst = check(PF)
        print(f"{FIT} plate pass {it}: {tot} hits, worst {worst*1000:.0f} mm", flush=True)
        if not need: break
        for sy in (1, -1):
            pen = max([n for v, n in need.items() if KEY.data[v].co.y * sy > 0] or [0])
            if pen <= 0: continue
            for i in PLATEV:
                if KEY.data[i].co.y * sy > 0: KEY.data[i].co.y += sy * (pen * 1.15 + 0.001)
        if KEY.name == "Basis":
            for i, d in enumerate(KEY.data): me.vertices[i].co = d.co
        me.update()
    json.dump([list(d.co) for d in KEY.data], open(os.path.join(OD, FIT + ".json"), "w"))
    tp = check(PF)[1]
    need, tot, worst = check(); print(f"RESULT {FIT}: {tot} carrier hits left, worst {worst*1000:.0f} mm; plate hits {tp}", flush=True)
