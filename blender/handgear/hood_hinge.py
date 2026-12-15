"""Welding hood flips down on the nod, part 1 of 2: the hinge parts (15 Dec 2026, Cam: "originally, this animation had the
welding mask on top of the players head and as they do the head flip, which is still in the animation, the mask would go
down onto their face, i want that back").

exec'd by export3d.py BEFORE hood_fit.py, so the hair is fitted under everything added here. Part 2 is hood_split.py
(after hood_fit.py): it splits the shell off onto the hinge and checks it up and down.

Held_hood is one rigid mesh on the head bone: shell, lens, lens frame, head band, two hinge knobs. held_items.py put the
knobs 2 cm off the band (the band only reaches x +-.10, the knobs sat at +-.124), low at the temples. Turned round them
the close-fitting shell drives its top into the crown and the hair (15 Dec: crossings at every angle from 65 to 105 degrees).
Each knob now sits ON the band (Cam, 15 Dec: "you should just attach the ball the headband instead"), higher up where the
band climbs over the head: at the band's outermost point nearest HINGEDY back / HINGEDZ up from the old knobs (it lands at
y -.017, z 1.711). The knob's inside half slides in onto the band and its outside face stays at x +-.13, so it is a short
axle out from the band, and an arm runs straight from each side of the shell to the knob's outside face (turns with the
shell). An arm angled in to the band stood up through the afro with the hood up. hood_split.py check, 15 Dec: up 90 degrees
clears the head, face, beards and every haircut (afro closest, 15 mm).
The point attribute hood_band marks what stays on the head (band, knobs); Held_hood["hinge"], ["hinge_ax"] hold the pivot
and its axis for hood_split.py."""
import bpy, os
from mathutils import Vector, Matrix
import bmesh

hood = bpy.data.objects["Held_hood"]
me = hood.data
mat = [m.name for m in me.materials]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); parts = []
for v in bm.verts:   # loose parts
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            w = e.other_vert(x)
            if w.index not in seen: seen.add(w.index); st.append(w)
    parts.append(comp)


def pmat(c): return {mat[f.material_index] for x in c for f in x.link_faces}
def cen(c): return sum((x.co for x in c), Vector()) / len(c)


band = [c for c in parts if pmat(c) == {"item_hood_band"}]
# the knobs are the two small band parts out at the sides; the ring is the big one; the lens frame is the small one at the front
knobs = sorted([c for c in band if len(c) < 30 and abs(cen(c).x) > .08], key=lambda c: cen(c).x)
assert len(knobs) == 2, [(len(c), tuple(round(a, 3) for a in cen(c))) for c in band]
ring = max(band, key=len)
KEEPV = {x for c in knobs + [ring] for x in c}
ax = (cen(knobs[1]) - cen(knobs[0])).normalized()
OFF = Vector((0, float(os.environ.get("HINGEDY", ".04")), float(os.environ.get("HINGEDZ", ".06"))))
knob0 = [cen(c) for c in knobs]                      # where the knobs sat
want = (knob0[0] + knob0[1]) / 2 + OFF               # the pivot's height and depth (y, z)
# Cam, 15 Dec: "you should just attach the ball the headband instead" (no strut): the pivot turns round X, so each knob
# slides in along X until it sits on the band's outside at the band point nearest that height and depth; the pivot takes
# that point's y and z (the band is a ring, so a few mm from the asked-for pivot)
ring_pts = [x.co.copy() for x in ring]
hit = []
for c, k in zip(knobs, knob0):
    side = 1 if k.x > 0 else -1
    side_pts = sorted(ring_pts, key=lambda p: -p.x * side)[:16]
    b = min(side_pts, key=lambda p: (p.y - want.y) ** 2 + (p.z - want.z) ** 2)
    inner = min(abs(x.co.x) for x in c); outer0 = max(abs(x.co.x) for x in c)   # the knob's inside and outside faces
    mv = Vector((side * (abs(b.x) - .002 - inner), b.y - k.y, b.z - k.z))
    mid = (inner + outer0) / 2
    for x in c:
        # the inside half slides in onto the band; the outside face stays where it was (x +-.13), so the knob becomes a
        # short axle out from the band and the shell's arm stays straight and outside the hair (an arm angled in to the band
        # stood up through the afro when the hood was up, 15 Dec)
        x.co += Vector((mv.x if abs(x.co.x) < mid else 0, mv.y, mv.z))
    hit.append(b)
knob1 = [cen(c) for c in knobs]
hinge = (knob1[0] + knob1[1]) / 2
mi_band = mat.index("item_hood_band"); mi_shell = mat.index("item_hood_shell")


def bar(b, p0, p1, w, t, mi):
    """a flat bar from p0 to p1, w wide and t thick; its flat side faces out to the side (x) as far as the bar allows"""
    d = p1 - p0; L = d.length; u = d / L
    s = Vector((1, 0, 0)); s = (s - u * s.dot(u)).normalized(); n = u.cross(s)
    M = Matrix((s * t, n * w, u * L)).transposed().to_4x4(); M.translation = (p0 + p1) / 2
    g = bmesh.ops.create_cube(b, size=1, matrix=M)
    for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = mi
    return g["verts"]


shell_pts = [v for v in bm.verts if mat[v.link_faces[0].material_index] == "item_hood_shell"]
for c, k, kn in zip(knobs, knob0, knob1):
    side = 1 if k.x > 0 else -1
    outer = max(abs(x.co.x) for x in c)               # the knob's outside face
    # arm: from the shell's side edge at hinge height (its outermost point nearest the old knob) to the knob's outer face
    e = min((v for v in shell_pts if v.co.x * side > .10), key=lambda v: (v.co - k).length)
    bar(bm, e.co + Vector((side * .002, 0, 0)), Vector((side * (outer + .003), kn.y, kn.z)), .018, .006, mi_shell)
bm.verts.index_update()
keep = {v.index for v in KEEPV}
bm.to_mesh(me); bm.free(); me.update()
at = me.attributes.new("hood_band", "INT", "POINT")
for i in keep: at.data[i].value = 1
hood["hinge"] = list(hinge); hood["hinge_ax"] = list(ax)
print("hood hinge parts: knobs on the band at", [tuple(round(a, 3) for a in b) for b in hit], "arms added; hinge",
      tuple(round(a, 4) for a in hinge), "asked", tuple(round(a, 4) for a in want))
