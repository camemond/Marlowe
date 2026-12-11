"""Marlowe - Leather jacket (Ida's racks, 11 Dec 2026), after the 2D one: dark leather, an off-centre zip, wide
lapels, a white tee showing at the neck, a darker belt at the waist.

Runs the canvas work jacket's script (jacket.py: the base sweatshirt copy, the collar modelled from scratch and
clip-checked in every pose) with leather materials and these changes:
  zip        no centre placket or chest pockets; a silver zip runs off-centre from the collar (wearer's right) down to
             the hem (wearer's left), the classic biker cut
  pockets    two slanted zip pockets low on the front
  belt       the hem band is a darker leather belt with a silver buckle on the wearer's left
  tee        a white tee shows in the opening at the neck (the 2D jacket's white undershirt)
Materials: leather / leather_band / leather_collar / leather_zip / leather_tee (the 3D page tints leather* with the top
colour; zip and tee keep theirs).
Usage: python -I leather.py "Marlowe player rigged.blend" out.blend
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "jacket.py")).read()
def R(a, b):
    global src
    assert src.count(a) == 1, a[:60]
    src = src.replace(a, b)
R('CANVAS = make_mat("canvas", "#8a7448"); CANVAS2 = make_mat("canvas_band", "#7a6640")',
  'CANVAS = make_mat("leather", "#2a2624", 0.55); CANVAS2 = make_mat("leather_band", "#1c1a18", 0.6)')
R('CORD = make_mat("corduroy", "#6b4a2e", tex=cord_png()); PLACK = make_mat("placket", "#5e4e2e")',
  'CORD = make_mat("leather_collar", "#2a2624", 0.55); PLACK = make_mat("leather_zip", "#9a9aa0", 0.35)')
R('POCK = make_mat("chest_pocket", "#7a6640"); FLAP = make_mat("pocket_flap", "#5e4e2e")',
  'POCK = make_mat("leather_tee", "#e8e4dc", 0.95); FLAP = make_mat("leather_band", "#1c1a18", 0.6)')
R('for m in (CORD, PLACK, POCK, FLAP):', 'for m in (CORD, PLACK, POCK):')
R('MI = {m.name: i for i, m in enumerate(me.materials)}',
  'MI = {m.name: i for i, m in enumerate(me.materials)}\nMI.update({"canvas_band": MI["leather_band"], "corduroy": MI["leather_collar"], "placket": MI["leather_zip"], '
  '"chest_pocket": MI["leather_tee"], "pocket_flap": MI["leather_band"]})')
R('ob.name = ob.data.name = "Top_canvas_jacket"', 'ob.name = ob.data.name = "Top_leather"')
R('ob["item"] = "Canvas work jacket"', 'ob["item"] = "Leather jacket"')
R('print("Top_canvas_jacket",', 'print("Top_leather",')
# no centre placket, no chest pockets: the off-centre zip, slanted pockets, buckle and tee go in instead
a = src[src.index("ZS = [1.455, 1.38, 1.28, 1.18, 1.08, 1.0, 0.95]"):src.index("slab(G, 0.004, [\"placket\"] * (len(ZS) - 1), \"placket\")") + len("slab(G, 0.004, [\"placket\"] * (len(ZS) - 1), \"placket\")")]
src = src.replace(a, r'''
def strip(p0, p1, half, n, off, mat):
    """a thin raised strip cast onto the front along a line from p0=(x,z) to p1"""
    G = []
    for k in range(n + 1):
        t = k / n; x = p0[0] + (p1[0] - p0[0]) * t; z = p0[1] + (p1[1] - p0[1]) * t
        dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L = (dx * dx + dz * dz) ** 0.5; px, pz = -dz / L * half, dx / L * half
        G.append([hit_front(x - px, z - pz), hit_front(x + px, z + pz)])
    if any(l is None for row in G for l, _ in row): return
    slab(G, off, [mat] * n, mat)
strip((-0.055, 1.44), (0.035, 0.93), 0.004, 12, 0.004, "placket")        # the main zip, off-centre
for s in (1, -1):                                                         # slanted zip pockets
    strip((s * 0.06, 1.02), (s * 0.115, 1.15), 0.0025, 3, 0.003, "placket")
''')
R("for cx in (-0.075, 0.075):\n    flat_box(cx - 0.036, cx + 0.036, 1.235, 1.335, 0.25)", r'''
# belt buckle on the wearer's left, and the white tee in the opening at the neck
Gb = [[hit_front(x, z) for x in (0.12, 0.14)] for z in (0.952, 0.928)]
if all(l is not None for row in Gb for l, _ in row): slab(Gb, 0.006, ["placket"], "placket")
''')
EXTRA = r'''
# the tee: a small white patch at the front of the neck, inside the collar opening
NZ = [1.5, 1.47, 1.44, 1.41]; NX = (-0.06, -0.03, 0.0, 0.03, 0.05)
G = [[hit_front(x, z) for x in NX] for z in NZ]
if all(l is not None for row in G for l, _ in row):
    V_ = [[nv(l + n * 0.0015) for l, n in row] for row in G]
    for r in range(len(NZ) - 1):
        for c in range(len(NX) - 1):
            bm.faces.new((V_[r][c], V_[r][c + 1], V_[r + 1][c + 1], V_[r + 1][c])).material_index = MI["leather_tee"]
'''
R("# clipping pass (Cam):", EXTRA + "# clipping pass (Cam):")
exec(compile(src, "jacket.py (leather)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "jacket.py")})
