"""Marlowe - armor tiers (cardboard, tin, aluminium, steel) made from the brass set.

The shapes are the brass pieces' own (plate carrier, leg guards, plated helmet); each tier
copies them and swaps the brass materials for its own:
  cardboard  tan board, darker cut edges, grey duct tape where brass has its highlights
             (no helmet: the cardboard tier has a body and legs only)
  tin        dull grey tin, a little rusted (Cam, 11 Dec 2026): a small baked texture with
             rust blotches, heavier toward the bottom edges, projected box-style
  aluminium  light grey, flat and matte (Cam)
  steel      darker than aluminium and sleeker: smoother finish (Cam)
Everything stays non-metallic like the rest of the player (flat look, no env map needed).

Usage: python -I tiers.py brass_set.blend out.blend
"""
import bpy, sys, os, math, random
from mathutils import Vector
SRC, OUT = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
HERE = os.path.dirname(os.path.abspath(OUT))

def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def make_mat(name, hexcol, rough, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    rgb = [srgb_to_lin(c / 255) for c in hexrgb(hexcol)]
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    if tex:
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex); im.image.pack()
        im.interpolation = "Linear"; im.image.colorspace_settings.name = "sRGB"
        nt.links.new(im.outputs["Color"], bsdf.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    m.use_backface_culling = False
    return m

# ---- tin texture: grey tin with rust, heavier toward the bottom (v = 0 is low on the piece)
def rust_png(path, base, seed):
    from PIL import Image, ImageFilter
    rnd = random.Random(seed); W = 128
    img = Image.new("RGB", (W, W), tuple(hexrgb(base)))
    px = img.load()
    # soft value noise
    G = 5; grid = [[rnd.random() for _ in range(G)] for _ in range(G)]   # wraps, so the texture tiles without seams
    def noise(x, y):
        gx, gy = x / W * G, y / W * G; ix, iy = int(gx), int(gy); fx, fy = gx - ix, gy - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        ix, iy, jx, jy = ix % G, iy % G, (ix + 1) % G, (iy + 1) % G
        a = grid[iy][ix] * (1 - fx) + grid[iy][jx] * fx
        b = grid[jy][ix] * (1 - fx) + grid[jy][jx] * fx
        return a * (1 - fy) + b * fy
    b = hexrgb(base); rust = (122, 70, 38); rust2 = (90, 52, 30)
    for y in range(W):
        for x in range(W):
            n = noise(x, y) * 0.85 + rnd.random() * 0.15
            low = y / W                                     # image row 0 is the top (v = 1)
            r = max(0.0, min(1.0, (n - 0.76 + 0.10 * low) * 4.0)) * 0.8   # a little rust: ~10% of the surface, more low down
            c = rust if n < 0.86 else rust2
            mott = 0.95 + 0.1 * noise((x * 2) % W, (y * 2) % W)
            px[x, y] = tuple(int((b[i] * mott) * (1 - r) + c[i] * r) for i in range(3))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(path)
    return path

def box_uv(ob, scale=5.0):
    me = ob.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]
            uv.data[li].uv = (u * scale, (v - 1.0) * scale)

TIERS = {
    "Cardboard": {"brass": ("#b08a58", 1.0), "brass_shadow": ("#7e6040", 1.0), "brass_hi": ("#8f9192", 0.6), "helmet": False},
    "Tin":       {"brass": ("#74756f", 0.75), "brass_shadow": ("#5a5b57", 0.8), "brass_hi": ("#8a8b85", 0.7), "helmet": True, "rust": True},
    "Aluminium": {"brass": ("#b3b7bb", 0.95), "brass_shadow": ("#93979b", 0.95), "brass_hi": ("#c6c9cc", 0.95), "helmet": True},
    "Steel":     {"brass": ("#5e646b", 0.32), "brass_shadow": ("#474c52", 0.38), "brass_hi": ("#7b8188", 0.28), "helmet": True},
}
PIECES = [("Brass_plate_carrier", "plate_carrier", "body"), ("Brass_leg_guards", "leg_guards", "legs")]
# helmets are built per tier with that tier's plating (moto_helmet.build_brass_helmet docstring):
# tin = crown band; aluminium = + cheek plates; steel = + brow bar (brass adds the face cage). No visor (Cam).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moto_helmet as mh
HELM_PARTS = {"Tin": ("crown",), "Aluminium": ("crown", "cheeks"), "Steel": ("crown", "cheeks", "brow")}

made = []
for tier, spec in TIERS.items():
    mats = {}
    for k in ("brass", "brass_shadow", "brass_hi"):
        hexc, rough = spec[k]
        tex = None
        if spec.get("rust"):
            tex = rust_png(os.path.join(HERE, f"tin_{k}.png"), hexc, {"brass": 1, "brass_shadow": 2, "brass_hi": 3}[k])
        mats[k] = make_mat(f"{tier.lower()}_{k.replace('brass_', '').replace('brass', 'base')}", hexc, rough, tex)
    for src, suffix, slot in PIECES:
        if slot == "head" and not spec["helmet"]:
            continue
        s = bpy.data.objects[src]
        ob = s.copy(); ob.data = s.data.copy(); ob.name = ob.data.name = f"{tier}_{suffix}"
        bpy.context.scene.collection.objects.link(ob)
        for i, m in enumerate(ob.data.materials):
            if m and m.name in mats:
                ob.data.materials[i] = mats[m.name]
        if spec.get("rust"):
            box_uv(ob)
        ob["item"] = f"{tier} {suffix.replace('_', ' ')}"; ob["slot"] = slot
        ob.hide_render = True
        made.append(ob.name)
        ob.data.calc_loop_triangles()
        print(f"{ob.name:28s} {len(ob.data.loop_triangles):4d} tris")
    if spec["helmet"]:
        ob = mh.build_brass_helmet(f"{tier}_plated_helmet", HELM_PARTS[tier])
        for i, m in enumerate(ob.data.materials):
            if m and m.name in mats:
                ob.data.materials[i] = mats[m.name]
        if spec.get("rust"):
            box_uv(ob)
        ob["item"] = f"{tier} plated helmet"; ob["slot"] = "head"
        ob.hide_render = True
        made.append(ob.name)
        ob.data.calc_loop_triangles()
        print(f"{ob.name:28s} {len(ob.data.loop_triangles):4d} tris")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
