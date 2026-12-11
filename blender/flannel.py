"""Marlowe - Flannel shirt (Ida's racks, 11 Dec 2026).

Built by running the canvas work jacket's script (jacket.py: the same sweatshirt base, the collar modelled from
scratch and clip-checked, the flat chest pockets with flaps, the centre placket) with flannel materials, then:
  plaid     a grey plaid texture (wide dark bands, a thin light line, twill) that the 3D page tints with the top
            colour; UVs are box-projected so the checks run straight on the body, the collar and the pockets, and
            round the sleeves
  buttons   six down the placket and one on each pocket flap
Materials: flannel / flannel_band / flannel_collar / flannel_pocket / flannel_button.
Usage: python -I flannel.py "Marlowe player rigged.blend" out.blend
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "jacket.py")).read()
def R(a, b):
    global src
    assert src.count(a) == 1, a[:60]
    src = src.replace(a, b)

PLAID = r'''
def plaid_png():
    """grey plaid: wide dark band, a mid band, a thin light line, a faint twill; tinted by the top colour in 3D"""
    from PIL import Image
    path = os.path.join(os.path.dirname(os.path.abspath(OUT)), "flannel_plaid.png")
    W = 64
    def I(t):
        if t < 18: return 0.42
        if 29 <= t < 32: return 1.0
        if 40 <= t < 50: return 0.68
        return 0.93
    img = Image.new("RGB", (W, W)); px = img.load()
    for y in range(W):
        for x in range(W):
            v = (I(x) * I(y)) ** 0.75 * (0.96 if (x + y) % 4 < 2 else 1.0)
            c = int(255 * min(1.0, v)); px[x, y] = (c, c, c)
    img.save(path); return path
'''
R('CANVAS = make_mat("canvas", "#8a7448"); CANVAS2 = make_mat("canvas_band", "#7a6640")',
  PLAID + 'PL = plaid_png()\nCANVAS = make_mat("flannel", "#ffffff", tex=PL); CANVAS2 = make_mat("flannel_band", "#ffffff", tex=PL)')
R('CORD = make_mat("corduroy", "#6b4a2e", tex=cord_png()); PLACK = make_mat("placket", "#5e4e2e")',
  'CORD = make_mat("flannel_collar", "#ffffff", tex=PL); PLACK = make_mat("flannel_band", "#ffffff", tex=PL)')
R('POCK = make_mat("chest_pocket", "#7a6640"); FLAP = make_mat("pocket_flap", "#5e4e2e")',
  'POCK = make_mat("flannel_pocket", "#ffffff", tex=PL); FLAP = make_mat("flannel_band", "#ffffff", tex=PL); BUT = make_mat("flannel_button", "#d8d0c0", 0.5)')
R('for m in (CORD, PLACK, POCK, FLAP):', 'for m in (CORD, POCK, BUT):')
# the jacket script names materials by role; map the roles onto the flannel's materials
R('MI = {m.name: i for i, m in enumerate(me.materials)}',
  'MI = {m.name: i for i, m in enumerate(me.materials)}\nMI.update({"canvas_band": MI["flannel_band"], "corduroy": MI["flannel_collar"], "placket": MI["flannel_band"], '
  '"chest_pocket": MI["flannel_pocket"], "pocket_flap": MI["flannel_band"]})')
R('ob.name = ob.data.name = "Top_canvas_jacket"', 'ob.name = ob.data.name = "Top_flannel"')
R('ob["item"] = "Canvas work jacket"', 'ob["item"] = "Flannel"')
R('print("Top_canvas_jacket",', 'print("Top_flannel",')
EXTRA = r'''
# buttons: six down the placket, one on each pocket flap
def button(p, n, r=0.0055):
    ring = []
    t1 = n.cross(Vector((0, 0, 1))); t1 = t1.normalized() if t1.length > 1e-4 else Vector((1, 0, 0)); t2 = n.cross(t1)
    c = nv(p + n * 0.006)
    for k in range(8):
        a = k * math.pi / 4; ring.append(nv(p + n * 0.0045 + (t1 * math.cos(a) + t2 * math.sin(a)) * r))
    for k in range(8):
        bm.faces.new((c, ring[k], ring[(k + 1) % 8])).material_index = MI["flannel_button"]
for z in (1.43, 1.35, 1.27, 1.19, 1.11, 1.03):
    loc, n = hit_front(0.0, z)
    if loc is not None: button(loc, n)
for cx in (-0.075, 0.075):
    loc, n = hit_front(cx, 1.312)
    if loc is not None: button(loc + n * 0.006, n, 0.0045)
# plaid UVs: box projection; sleeves wrap round the arm and run along it
uvl = bm.loops.layers.uv.verify()
TEX = {MI[k] for k in ("flannel", "flannel_band", "flannel_collar", "flannel_pocket")}
for f in bm.faces:
    if f.material_index not in TEX: continue
    c = f.calc_center_median(); nrm = f.normal
    sleeve = abs(c.x) > 0.25 and c.z > 1.3
    for l in f.loops:
        co = l.vert.co
        if sleeve: u, v = math.atan2(co.y - 0.01, co.z - 1.41) * 0.06, abs(co.x)
        elif abs(nrm.z) > 0.75: u, v = co.x, co.y
        elif abs(nrm.x) > abs(nrm.y): u, v = co.y, co.z
        else: u, v = co.x, co.z
        l[uvl].uv = (u / 0.09, v / 0.09)
'''
R("bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()",
  EXTRA + "bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()")
exec(compile(src, "jacket.py (flannel)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "jacket.py")})
