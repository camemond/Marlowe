"""Innolugu's server racks (18 Dec 2026, Cam picked A: "a rack of old server cabinets with blinking lights, cables running into
the rock"). Designed by Claude, no reference. Salvaged steel cabinets, front painted with rack servers (vents, drive bays, LEDs);
the LEDs are a separate emissive material (rack_led) so the game can make them blink. Heavy cables leave the tops and run back
and down into the rock (+Y is back, toward the cave wall). Origin at the middle of the front, on the floor.
python3 -I build_rack.py <out dir>   writes rack_A.glb (3 cabinets, most detail), rack_B.glb (fewer), rack_C.glb (fewest)"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector as V
from PIL import Image, ImageDraw
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
rnd = random.Random(7)
# --- textures
def front_tex(path, seed):
    r = random.Random(seed); W, H = 128, 512; im = Image.new('RGB', (W, H), (34, 35, 38)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(58, 60, 64), width=5)           # door frame
    d.rectangle([7, 7, 12, H - 8], fill=(46, 47, 50)); d.rectangle([W - 13, 7, W - 8, H - 8], fill=(46, 47, 50))  # rails
    y = 14
    while y < H - 20:
        u = r.choice([1, 1, 2, 2, 3, 4]); hh = u * 11
        if r.random() < .12: d.rectangle([14, y, W - 15, y + hh - 2], fill=(20, 20, 22)); y += hh; continue  # empty slot
        c = r.choice([(70, 72, 76), (58, 60, 64), (84, 84, 86), (48, 50, 54)])
        d.rectangle([14, y, W - 15, y + hh - 2], fill=c); d.line([14, y, W - 15, y], fill=tuple(min(255, k + 22) for k in c))
        for x in range(22, W - 48, 4): d.line([x, y + 3, x, y + hh - 5], fill=tuple(max(0, k - 22) for k in c))  # vents
        if u >= 2:
            for x in range(W - 46, W - 20, 7): d.rectangle([x, y + 3, x + 5, y + hh - 5], fill=tuple(max(0, k - 14) for k in c))  # drive bays
        y += hh
    for _ in range(r.randint(3, 6)):  # rust and scuffs
        x, yy = r.randint(0, W), r.randint(0, H); d.ellipse([x - 6, yy - 3, x + 6, yy + 3], fill=(74, 52, 36))
    im.save(path)
def led_tex(path, seed):
    """where the lights are: drawn on black (emissive map); same layout as front_tex's servers"""
    r = random.Random(seed); W, H = 128, 512; im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im); y = 14
    while y < H - 20:
        u = r.choice([1, 1, 2, 2, 3, 4]); hh = u * 11
        if r.random() < .12: y += hh; continue
        r.choice([0]); r.random()  # keep step with front_tex's colour pick
        for i in range(r.randint(1, 3)):
            col = r.choice([(60, 255, 90), (60, 255, 90), (255, 170, 40), (80, 160, 255)]); x = 18 + i * 5
            d.rectangle([x, y + 3, x + 2, y + 5], fill=col)
        y += hh
    im.save(path)
def mat_img(name, path, emit=None, rough=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.image.pack(); t.interpolation = 'Closest'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emit:
        e = nt.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(emit); e.image.pack(); e.interpolation = 'Closest'
        nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.
    return m
def mat_col(name, c, rough=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[(k / 255) ** 2.2 for k in c], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0
    return m
TMP = os.path.join(OUT, 'tex'); os.makedirs(TMP, exist_ok=True)
FR = []
for s in range(3):
    front_tex(os.path.join(TMP, f'front{s}.png'), s); led_tex(os.path.join(TMP, f'led{s}.png'), s)
# --- geometry helpers
def box(bm, uvl, x0, x1, y0, y1, z0, z1, mfront, mside, fu=(0, 0, 1, 1)):
    v = [bm.verts.new(p) for p in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]]
    faces = [((0, 1, 5, 4), mfront, True), ((1, 2, 6, 5), mside, False), ((2, 3, 7, 6), mside, False), ((3, 0, 4, 7), mside, False), ((4, 5, 6, 7), mside, False)]
    for idx, m, fr in faces:
        f = bm.faces.new([v[i] for i in idx]); f.material_index = m
        uv = [(fu[0], fu[1]), (fu[2], fu[1]), (fu[2], fu[3]), (fu[0], fu[3])] if fr else [(0, 0), (1, 0), (1, 1), (0, 1)]
        for lp, q in zip(f.loops, uv): lp[uvl].uv = q
def tube(bm, uvl, pts, r, sides, m):
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))).normalized(); b = t.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for i in range(len(rings) - 1):
        for k in range(sides):
            f = bm.faces.new([rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]]); f.material_index = m
            for lp in f.loops: lp[uvl].uv = (.5, .5)
def cable_path(x, ztop, yback, drop, n):
    """up out of the cabinet top, over the back edge, down into the floor behind"""
    P0 = V((x, .55, ztop)); P1 = V((x + rnd.uniform(-.08, .08), .95 + yback * .3, ztop + .22)); P2 = V((x + rnd.uniform(-.12, .12), 1.2 + yback, ztop - .2)); P3 = V((x + rnd.uniform(-.15, .15), 1.35 + yback, -.1))
    out = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        out.append(P0 * u ** 3 + P1 * 3 * u * u * t + P2 * 3 * u * t * t + P3 * t ** 3)
    return out
def build(name, ncab, cab_tex, cables, sides, seg, plinth):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [mat_img('rack_front%d' % i, os.path.join(TMP, f'front{i}.png'), os.path.join(TMP, f'led{i}.png')) for i in range(3)]
    mside = mat_col('rack_steel', (52, 54, 58)); mcab = mat_col('rack_cable', (22, 22, 24)); mrust = mat_col('rack_base', (60, 48, 38))
    allm = mats + [mside, mcab, mrust]; MI = {m.name: i for i, m in enumerate(allm)}
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    W, D, H = .6, 1.0, 2.0; x0 = -ncab * W / 2
    for c in range(ncab):
        xa = x0 + c * W + .01; xb = xa + W - .02; h = H - (.06 if c == 1 else 0)
        box(bm, uvl, xa, xb, 0, D, plinth, h, MI['rack_front%d' % (c % 3)], MI['rack_steel'])
        if plinth: box(bm, uvl, xa + .03, xb - .03, .05, D - .05, 0, plinth, MI['rack_base'], MI['rack_base'])
    for k in range(cables):
        x = x0 + (k + .5) * ncab * W / cables + rnd.uniform(-.05, .05); top = H - (.06 if int((x - x0) / W) == 1 else 0)
        tube(bm, uvl, cable_path(x, top, rnd.uniform(0, .25), 0, seg), rnd.uniform(.022, .034), sides, MI['rack_cable'])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in allm: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    tris = sum(len(p.vertices) - 2 for p in me.polygons); print(name, 'tris', tris)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), use_selection=True, export_yup=True)
    return tris
build('rack_A', 3, 3, 7, 6, 7, .06)
build('rack_B', 3, 3, 5, 5, 5, 0)
build('rack_C', 2, 2, 3, 4, 4, 0)
