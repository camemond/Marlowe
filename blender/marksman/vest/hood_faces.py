# shared: faces of the hoodie's hood (cloth on the upper back lying over another layer of back cloth)
from mathutils import Vector as _V
from mathutils.bvhtree import BVHTree as _B
def hood_faces(o):
    if o.name != 'Top_hooded': return set()
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    bv = _B.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons]); out = set()
    for p in o.data.polygons:
        c = sum((vs[i] for i in p.vertices), _V()) / len(p.vertices)
        if c.z < 1.26 or c.y < -.06: continue
        org = _V((0, .003, c.z)) if c.z < 1.40 or abs(c.x) < .03 else _V((c.x, .01, 1.33))
        d = c - org; L = d.length; d.normalize()
        h = bv.ray_cast(org, d, L - .008)          # another cloth layer at least 8 mm inside this face
        if h[0] is not None and h[3] < L - .008: out.add(p.index)
    # one more ring of faces round it: the hood's own edge where it meets the shoulder
    hv = {i for p in o.data.polygons if p.index in out for i in p.vertices}
    for p in o.data.polygons:
        c = sum((vs[i] for i in p.vertices), _V()) / len(p.vertices)
        if p.index not in out and c.z > 1.30 and c.y > -.06 and set(p.vertices) & hv: out.add(p.index)
    return out
