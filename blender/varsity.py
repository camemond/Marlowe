"""Marlowe - Varsity jacket (Ida's racks, 11 Dec 2026), after the 2D one: wool body in the main colour, leather sleeves,
collar and waistband in the trim colour, a chenille letter patch on the chest.

Runs the padded jacket's script (padded.py: the base sweatshirt copy, pocket removed, front strip, stand-up collar that
clears the neck in every pose) with varsity changes:
  body       wool (roughness 0.95), 5 mm off the sweatshirt
  sleeves    leather in the trim colour (roughness 0.55), from the shoulder seam (|x| 0.255) down
  rib        knit collar (2 rows, lower than the padded one), cuffs and waistband in the trim colour
  front      a placket in the body colour with 5 cream snap buttons
  letter     an M patch on his left chest (alpha-clipped, tinted with the trim colour)
Materials: varsity / varsity_sleeve / varsity_rib (both top2 in the 3D page) / varsity_snap / varsity_letter.
Usage: python -I varsity.py "Marlowe player rigged.blend" out.blend
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "padded.py")).read()
def R(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:60])
    src = src.replace(a, b)
LETTER = r'''
def letter_png(path):
    from PIL import Image, ImageDraw, ImageFont
    W = 128; img = Image.new("RGBA", (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 118)
    bb = g.textbbox((0, 0), "M", font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    g.text(((W - w) / 2 - bb[0], (W - h) / 2 - bb[1]), "M", font=f, fill=(255, 255, 255, 255))
    img.save(path); return path
'''
R('Q = make_mat("padj", "#2e3a2e", tex=quilt_png(os.path.join(HERE, "padj_quilt.png"), "#2e3a2e"))',
  LETTER + 'Q = make_mat("varsity", "#1e2a4a", 0.95)\nSLV = make_mat("varsity_sleeve", "#e8e4dc", 0.55)\n'
  'SNAP = make_mat("varsity_snap", "#e8e4dc", 0.4)\nLET = make_mat("varsity_letter", "#e8e4dc", 0.95, tex=letter_png(os.path.join(HERE, "varsity_letter.png")))\n'
  'LET.node_tree.links.new(next(n for n in LET.node_tree.nodes if n.type == "TEX_IMAGE").outputs["Alpha"], next(n for n in LET.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"])\n'
  'LET.blend_method = "CLIP" if hasattr(LET, "blend_method") else None')
R('RIB = make_mat("padj_band", "#1e281e"); ZIP = make_mat("padj_zip", "#151a15", 0.6)', 'RIB = make_mat("varsity_rib", "#e8e4dc", 0.95); ZIP = Q')
R('ob.name = ob.data.name = "Top_padded_jacket"', 'ob.name = ob.data.name = "Top_varsity"')
R('me.materials.append(ZIP)', 'me.materials.append(SLV); me.materials.append(SNAP); me.materials.append(LET)')
src = src.replace('MI["padj_band"]', 'MI["varsity_rib"]').replace('MI["padj_zip"]', 'MI["varsity"]').replace('MI["padj"]', 'MI["varsity"]')
R('    v.co += v.normal * (0.012 * (1 - 0.7 * near_neck))', '    v.co += v.normal * (0.005 * (1 - 0.7 * near_neck))')
a = src[src.index("# quilt UVs"):src.index("bm.verts.index_update()")]
src = src.replace(a, '''# leather sleeves from the shoulder seam down (the knit cuffs stay rib)
for f in bm.faces:
    c = f.calc_center_median()
    if abs(c.x) > 0.255 and c.z > 1.27 and f.material_index == MI["varsity"]: f.material_index = MI["varsity_sleeve"]
uvl = bm.loops.layers.uv.verify()
''')
R('G = [[hit_front(x, z) for x in (-0.009, 0.009)] for z in zs]', 'G = [[hit_front(x, z) for x in (-0.012, 0.012)] for z in zs]')
R('out = [[nv(l + n * 0.004) for l, n in row] for row in G]', 'out = [[nv(l + n * 0.003) for l, n in row] for row in G]')
R('for dz in (0.0, 0.025, 0.05):', 'for dz in (0.0, 0.02, 0.04):')
R('f.material_index = MI["varsity"] if r == 0 else MI["varsity_rib"]', 'f.material_index = MI["varsity_rib"]')
EXTRA = r'''
# snaps: 5 small cream squares down the placket
for z in (1.40, 1.30, 1.20, 1.10, 1.00):
    Gs = [[hit_front(x, zz) for x in (-0.0065, 0.0065)] for zz in (z + 0.0065, z - 0.0065)]
    if all(l is not None for row in Gs for l, _ in row):
        V_ = [[nv(l + n * 0.0055) for l, n in row] for row in Gs]
        bm.faces.new((V_[0][0], V_[0][1], V_[1][1], V_[1][0])).material_index = MI["varsity_snap"]
# letter patch on his left chest: a 5x5 grid 2.5 mm off the body, UV 0..1
NX = NZ = 5; X0, X1, Z0, Z1 = 0.045, 0.125, 1.25, 1.33
grid = []
for j in range(NZ + 1):
    row = []
    for i in range(NX + 1):
        x = X0 + (X1 - X0) * i / NX; z = Z1 - (Z1 - Z0) * j / NZ
        loc, n = hit_front(x, z); row.append((nv(loc + n * 0.0045), (1 - i / NX, 1 - j / NZ)))
    grid.append(row)
for j in range(NZ):
    for i in range(NX):
        q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
        f = bm.faces.new([a for a, _ in q]); f.material_index = MI["varsity_letter"]
        for loop, (_, uv) in zip(f.loops, q): loop[uvl].uv = uv
'''
R("bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()",
  EXTRA + "bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])\nbm.to_mesh(me); bm.free()")
R('ob["item"] = "Padded jacket"', 'ob["item"] = "Varsity jacket"')
R('print("Top_padded_jacket",', 'print("Top_varsity",')
exec(compile(src, "padded.py (varsity)", "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "padded.py")})
