"""Body key Coy_back (18 Dec 2026, Cam: "when drawing back the compound bow the players skin is showing through the coyote jacket").
Run by export3d.py (exec, after the Female keys): needs M (the models folder) and the Head and Top_coyote_jacket objects.
Under the coyote jacket the body wears Fit_track (the jacket is the track jacket's shape), but in the bow draw the drawing
shoulder pulls back and the body's back came out through the jacket below the shoulder blade (picture
models/preview/bow/coyote_clip/skin_pink_sheet.png).
How far each point must go in is measured in the game page itself (tests/coy_back_measure.py -> coy_back.json: the page's own
pose, with its arm set and ArmUp keys, through the bow draw and hold), keyed by the point's rest position. Here those pushes go
onto the Head's points the jacket covers (below the collar, not the head, hands or wrists; the strip Cam saw was down the front
zip line, where a ray test sees through the seam, so none is used), along the inverted rest normal, as a relative key Coy_back (delta only, worn on top of Fit_track; the page turns it on
with the coyote jacket). Spread half a ring to the neighbours so the push has no hard edge.
Designed by Claude (no reference)."""
import bpy, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

CAP = float(os.environ.get('COY_CAP', '.07')); MUL = float(os.environ.get('COY_MUL', '2')); ZTOP = 1.44; XMAX = .62   # MUL: the page's measure under-reads where the jacket's back panel folds in            # below the collar only (the neck is meant to show above it)
_J0 = os.environ.get('COY_JSON') or os.path.join(os.path.dirname(M), 'blender', 'marksman', 'coyote', 'coy_back.json')   # M = the models folder (export3d)
_H = bpy.data.objects['Head']; _J = bpy.data.objects['Top_coyote_jacket']
_kb = _H.data.shape_keys.key_blocks; _base = _kb[0]; _ft = _kb['Fit_track']
_mw = _H.matrix_world
_dg = bpy.context.evaluated_depsgraph_get()
_je = _J.evaluated_get(_dg); _jm = _je.to_mesh()
_jt = BVHTree.FromPolygons([_je.matrix_world @ v.co for v in _jm.vertices], [list(p.vertices) for p in _jm.polygons]); _je.to_mesh_clear()
_me = _H.data
_co = [Vector(c.co) for c in _ft.data]
_nr = [Vector() for _ in _co]
for p in _me.polygons:
    vs = list(p.vertices); n = (_co[vs[1]] - _co[vs[0]]).cross(_co[vs[2]] - _co[vs[0]])
    for i in vs: _nr[i] += n
_nr = [n.normalized() for n in _nr]
_kd = KDTree(len(_me.vertices))
for i, c in enumerate(_base.data): _kd.insert(c.co, i)
_kd.balance()
_push = {}
_gi = {vg.index: vg.name for vg in _H.vertex_groups}
_data = json.load(open(_J0))['push']
_miss = 0; _unc = 0
for key, d in _data:
    x, y, z = map(float, key.split(','))
    c, i, dist = _kd.find(Vector((x, -z, y)))   # glTF is y-up: (x, y, z) -> Blender (x, -z, y)
    if dist > .002: _miss += 1; continue
    pw = _mw @ _co[i]; nw = (_mw.to_3x3() @ _nr[i]).normalized()
    if pw.z > ZTOP: continue
    if abs(pw.x) > XMAX or any(any(s in _gi[g.group].lower() for s in ('head', 'hand', 'finger', 'thumb')) and g.weight > .3 for g in _me.vertices[i].groups):
        _unc += 1; continue
    _push[i] = max(_push.get(i, 0), min(CAP, d * MUL))
_nb = {}
for e in _me.edges:
    a, b = e.vertices; _nb.setdefault(a, []).append(b); _nb.setdefault(b, []).append(a)
_sp = dict(_push)
for i, d in _push.items():
    for j in _nb.get(i, []):
        if (_mw @ _co[j]).z <= ZTOP and _sp.get(j, 0) < d * .5: _sp[j] = d * .5
_old = _kb.get('Coy_back')
if _old: _H.shape_key_remove(_old)
_k = _H.shape_key_add(name='Coy_back', from_mix=False); _k.value = 0
for i, d in _sp.items():
    _k.data[i].co = _base.data[i].co - _nr[i] * d
print('coy_back: measured', len(_data), 'not found', _miss, 'skipped (head, hands, wrists)', _unc, 'pushed', len(_push), '+ spread', len(_sp) - len(_push),
      'max %.1f mm' % (1000 * max(_push.values() or [0])))
