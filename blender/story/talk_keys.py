# Talking face for the dialogue box (17 Dec 2026, Cam picked option B: mouth + blink, the page adds small nods and a tilt).
# Run by export3d.py (exec'd after the Female keys). Two shape keys, no new triangles. Designed by Claude, no reference.
#   Talk:  the flat-line mouth opens. Head's 'lip' strip and the mouth strip laid on facial hair ('beard_mouth')
#          grow 3.4x taller, 18% narrower, drop 2.2 mm and come 1.2 mm forward so the taller strip stays clear of the skin.
#   Blink: the black eyes ('eye_black' on Face) squash to a thin line (12% of their height), each round its own centre.
# Worked in world space (z up, -y is the front of the face) and written back in each object's own space.
import bpy
from mathutils import Vector as _TV

def _tk_verts(o, mat):
    names = [m.name if m else '' for m in o.data.materials]
    if mat not in names: return []
    k = names.index(mat)
    return sorted({v for p in o.data.polygons if p.material_index == k for v in p.vertices})

def _tk_key(o, name):
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    kb = o.shape_key_add(name=name, from_mix=False); kb.value = 0.0   # p68: exported at 0 (it came out at 1: eyes shut in the world)
    return o.data.shape_keys.key_blocks[0], kb

def _tk_mouth(o, mat):
    vs = _tk_verts(o, mat)
    if not vs: return 0
    bs, kb = _tk_key(o, "Talk"); mw = o.matrix_world; mi = mw.inverted()
    W = [mw @ bs.data[v].co for v in vs]; c = sum(W, _TV()) / len(W)
    for v, p in zip(vs, W):
        d = p - c
        kb.data[v].co = mi @ _TV((c.x + d.x * .82, p.y - .0012, c.z - .0022 + d.z * 3.4))
    return len(vs)

def _tk_blink(o):
    vs = _tk_verts(o, "eye_black")
    if not vs: return 0
    bs, kb = _tk_key(o, "Blink"); mw = o.matrix_world; mi = mw.inverted()
    W = {v: mw @ bs.data[v].co for v in vs}
    for side in (-1, 1):
        sv = [v for v in vs if W[v].x * side > 0]
        if not sv: continue
        c = sum((W[v] for v in sv), _TV()) / len(sv)
        for v in sv:
            p = W[v]; kb.data[v].co = mi @ _TV((p.x, p.y, c.z - .0006 + (p.z - c.z) * .12))
    return len(vs)

print("talk keys: Head lip", _tk_mouth(bpy.data.objects["Head"], "lip"), "Face eyes", _tk_blink(bpy.data.objects["Face"]))
for _o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Beard_")]:
    _n = _tk_mouth(_o, "beard_mouth")
    if _n: print("talk keys:", _o.name, "mouth", _n)
