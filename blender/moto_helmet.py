"""Marlowe - Sport motorcycle helmet (plain dark grey), with a separate flip visor.

Builds Motorcycle_helmet on the head bone of Marlowe_rig: full-face shell with a
short chin bar, tinted visor (always down), visor hinge plates and a neck roll.
build_brass_helmet() makes the same helmet as the level-30 Brass-plated helmet.

Usage:  python -I moto_helmet.py Marlowe_player_3D.blend out.blend
        blender -b Marlowe_player_3D.blend -P moto_helmet.py -- out.blend
"""
import bpy, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

if __name__ == "__main__":
    argv = sys.argv
    if "--" in argv:
        SRC, OUT = None, argv[argv.index("--") + 1]
    else:
        SRC, OUT = argv[1], argv[2]
    if SRC:
        bpy.ops.wm.open_mainfile(filepath=SRC)
RIG = bpy.data.objects["Marlowe_rig"]

# ---------------------------------------------------------------- materials
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def make_mat(name, hexcol, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    h = hexcol.lstrip("#")
    rgb = [srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (*rgb, 1)
    m.use_backface_culling = False
    return m

M = {
    "moto_shell":  make_mat("moto_shell",  "#3a3d42", 0.6),    # dark grey, so the smoked visor stands out (Cam)
    "moto_trim":   make_mat("moto_trim",   "#0c0c0d", 0.8),    # eye-port gasket, pivots, neck roll
    "moto_visor":  make_mat("moto_visor",  "#0a0c0f", 0.12),   # dark smoked visor, glossy
    "brass":        make_mat("brass",        "#c9a23a", 0.5),
    "brass_shadow": make_mat("brass_shadow", "#9a7a26", 0.6),
    "brass_hi":     make_mat("brass_hi",     "#efd27a", 0.45),
}

# ---------------------------------------------------------------- mesh builder
class MB:
    def __init__(self, mats):
        self.v, self.f, self.m, self.flat = [], [], [], []
        self.mats = mats
    def vert(self, p):
        self.v.append(Vector(p)); return len(self.v) - 1
    def face(self, idx, mat, out=None, flat=False):
        idx = list(idx)
        if out is not None:
            a, b, c = (self.v[i] for i in idx[:3])
            if (b - a).cross(c - a).dot(out) < 0:
                idx.reverse()
        self.f.append(idx); self.m.append(self.mats.index(mat)); self.flat.append(flat)
    def build(self, name, sharp_deg=50):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(streamline(v)) for v in self.v], [], self.f)
        for k in self.mats:
            me.materials.append(M[k])
        for p, mi, fl in zip(me.polygons, self.m, self.flat):
            p.material_index = mi; p.use_smooth = not fl
        me.set_sharp_from_angle(angle=math.radians(sharp_deg))
        me.validate(); me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = RIG
        mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = RIG
        g = ob.vertex_groups.new(name="head")
        g.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        me.calc_loop_triangles()
        print(f"{name:26s} {len(me.loop_triangles):4d} tris")
        return ob

# ---------------------------------------------------------------- fit to the head
head = bpy.data.objects["Head"].data
HV = [v.co.copy() for v in head.vertices]
HT = BVHTree.FromPolygons(HV, [tuple(p.vertices) for p in head.polygons])
C = Vector((0.0, -0.012, 1.62))                     # shell centre

def dir_of(phi, t):
    """phi: 0 = straight ahead (-Y), +90 = character's left (+X). t: elevation."""
    ph, tt = math.radians(phi), math.radians(t)
    return Vector((math.cos(tt) * math.sin(ph), -math.cos(tt) * math.cos(ph), math.sin(tt)))

def head_dist(d):
    """Distance from C to the outermost head surface along d (0 if none)."""
    best, o, trav = 0.0, C.copy(), 0.0
    for _ in range(6):
        loc, n, i, dist = HT.ray_cast(o, d, 0.4 - trav)
        if loc is None:
            break
        trav += dist + 1e-4; best = trav; o = loc + d * 1e-4
    return best

# base ellipsoid, scaled so the whole skull (ears included) has ~2.2 cm clearance
EA, EB, EC = 0.140, 0.152, 0.178
s = 0.0
for p in HV:
    if p.z < 1.50 or (p.y < -0.05 and abs(p.x) < 0.08 and p.z < 1.72):
        continue
    d = p - C
    s = max(s, math.sqrt((d.x / EA) ** 2 + (d.y / EB) ** 2 + (d.z / EC) ** 2))
s *= 1 + 0.022 / EB
EA, EB, EC = EA * s, EB * s, EC * s

def ell_r(d):
    return 1.0 / math.sqrt((d.x / EA) ** 2 + (d.y / EB) ** 2 + (d.z / EC) ** 2)

def streamline(p):
    """Flatter, narrower sides and a slightly longer tail: a sleeker sport profile.
    Applied to every helmet vertex (shell, visor and brass alike) so all parts stay fitted.
    (Cam, Dec 2026: tried flatter upper sides and a narrower jaw; went back to this.)"""
    d = p - C
    up = max(0.0, min(1.0, (d.z + 0.06) / 0.12))     # full effect from the cheeks up
    sx = 1.0 - 0.075 * up
    sy = 1.0 + (0.05 * up if d.y > 0 else 0.0)
    return C + Vector((d.x * sx, d.y * sy, d.z))

# ---------------------------------------------------------------- shell grid
N = 14
LONG = [360.0 * k / N for k in range(N)]            # vertex at 0 = dead front
LONG = [a if a <= 180 else a - 360 for a in LONG]
LAT = [62, 32, -8, -26]                         # + pole on top, + bottom ring below
PORT_TOP, PORT_BOT = 32, -8                          # eye port band
PORT_HALF = 52                                      # (reference: big modular-helmet eye port)                                      # eye port half-width (deg)

def bottom_t(phi):
    """Bottom edge: drops under the chin at the front (chin bar), sits at the neck at the back."""
    c = math.cos(math.radians(phi) / 2) ** 4
    return -23 - 24 * c                             # chin stays put; back edge well up off the neck

def shell_r(phi, t):
    d = dir_of(phi, t)
    r = ell_r(d)
    front = max(0.0, math.cos(math.radians(phi)))
    if t < 12:                                      # chin bar: clear nose, mouth and chin
        r = max(r, head_dist(d) + 0.03)
        # short, compact chin bar with a soft forward point
        r += 0.016 * front ** 3 * max(0.0, min(1.0, (12 - t) / 30))
    if t <= -30 and abs(phi) > 100:                 # neck roll tucks in slightly at the back
        r *= 0.95
    return r

rows_t = []
for t in LAT:
    rows_t.append([t] * N)
rows_t.append([bottom_t(ph) for ph in LONG])

R = [[shell_r(ph, t) for ph, t in zip(LONG, row)] for row in rows_t]
# smooth around each ring (keeps the silhouette clean) without dipping below the fit
for _ in range(2):
    newR = []
    for ri, row in enumerate(R):
        nr = []
        for k in range(N):
            avg = (row[k - 1] + 2 * row[k] + row[(k + 1) % N]) / 4
            nr.append(max(avg, shell_r(LONG[k], rows_t[ri][k]) * 0.985))
        newR.append(nr)
    R = newR

def shape_dz(phi, t):
    """Profile tweaks: crown a touch lower in the middle, back of the crown a touch higher."""
    back = max(0.0, -math.cos(math.radians(phi)))
    up = {62: 1.0, 32: 0.55}.get(t, 0.0)
    return 0.013 * back * up - (0.006 if t == 62 else 0.0)

def in_port(k, ri):
    """Face between meridian k..k+1 and rows ri..ri+1 is part of the eye port."""
    if rows_t[ri][0] != PORT_TOP:
        return False
    a0, a1 = LONG[k], LONG[(k + 1) % N]
    if a1 < a0:
        a1 += 360
    mid = ((a0 + a1) / 2 + 180) % 360 - 180
    return abs(mid) < PORT_HALF

ri_top = LAT.index(PORT_TOP); ri_bot = LAT.index(PORT_BOT)
port_k = [k for k in range(N) if in_port(k, ri_top)]
PIV_PHI, PIV_T = 76, 8

def shell_at(phi, ri):
    """Radius of the shell row ri at angle phi (interpolated between meridians)."""
    a = (phi % 360) / (360 / N); k = int(a) % N; f = a - int(a)
    return R[ri][k] * (1 - f) + R[ri][(k + 1) % N] * f

def surf(phi, t, off=0.0):
    """Point on the shell surface (any angle), plus its outward normal, before streamlining."""
    d = dir_of(phi, t)
    r = shell_r(phi, t) if t < 12 else ell_r(d)
    dz = 0.0
    if t > 40:                                       # follow the lowered crown
        dz = -0.006 * min(1.0, (t - 32) / 30) - 0.007 * max(0.0, (t - 62) / 28)
    back = max(0.0, -math.cos(math.radians(phi)))
    dz += 0.013 * back * max(0.0, min(1.0, (t - 20) / 42))
    return C + d * (r + off) + Vector((0, 0, dz)), d

def build_shell(hm, gasket=True, neck_roll=True, pivots=True):
    pole = hm.vert(C + Vector((0, 0.006, ell_r(Vector((0, 0, 1))) - 0.013)))
    grid = []
    for ri, row in enumerate(rows_t):
        grid.append([hm.vert(C + dir_of(ph, t) * R[ri][k] + Vector((0, 0, shape_dz(ph, t))))
                     for k, (ph, t) in enumerate(zip(LONG, row))])

    for k in range(N):
        hm.face([pole, grid[0][k], grid[0][(k + 1) % N]], "moto_shell", out=Vector((0, 0, 1)))
    for ri in range(len(grid) - 1):
        for k in range(N):
            if in_port(k, ri):
                continue
            k2 = (k + 1) % N
            out = hm.v[grid[ri][k]] - C
            hm.face([grid[ri][k], grid[ri][k2], grid[ri + 1][k2], grid[ri + 1][k]], "moto_shell", out=out)

    # eye-port gasket: the opening's edge turns inward so the shell reads thick
    if gasket:
        ks = sorted(port_k, key=lambda k: ((LONG[k] + 180) % 360))
        top_pts = [grid[ri_top][k] for k in ks] + [grid[ri_top][(ks[-1] + 1) % N]]
        bot_pts = [grid[ri_bot][k] for k in ks] + [grid[ri_bot][(ks[-1] + 1) % N]]
        loop = top_pts + list(reversed(bot_pts))
        inner = []
        for vi in loop:
            p = hm.v[vi]
            inner.append(hm.vert(p - (p - C).normalized() * 0.018))
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            hm.face([loop[i], loop[j], inner[j], inner[i]], "moto_trim")
    # the gasket faces should face into the opening (towards the face) - fix winding to point at the port centre
        port_c = sum((hm.v[i] for i in loop), Vector()) / len(loop)
        for fi in range(len(hm.f) - len(loop), len(hm.f)):
            idx = hm.f[fi]
            a, b, c = (hm.v[i] for i in idx[:3])
            n = (b - a).cross(c - a)
            if n.dot(port_c - (a + b + c) / 3) < 0:
                hm.f[fi] = list(reversed(idx))

    # neck roll: thick rubber lip around the bottom edge
    if neck_roll:
        bot = grid[-1]
        roll = []
        for k in range(N):
            p = hm.v[bot[k]]
            q = C + (p - C) * 0.9
            q.z = p.z + 0.012
            roll.append(hm.vert(q))
        for k in range(N):
            k2 = (k + 1) % N
            hm.face([bot[k], bot[k2], roll[k2], roll[k]], "moto_trim", out=Vector((0, 0, -1)))

    # visor pivots: small round bosses either side of the eye port
    if pivots:
        for sgn in (1, -1):
            d = dir_of(sgn * PIV_PHI, PIV_T)
            centre = C + d * (ell_r(d) * 1.0 + 0.002)
            n = d
            S = n.cross(Vector((0, 0, 1))).normalized(); U = n.cross(S)
            # big round pivot plate, as on the reference
            ring = [hm.vert(centre - n * 0.003 + (S * math.cos(a) * 0.030 + U * math.sin(a) * 0.036))
                    for a in [2 * math.pi * i / 8 for i in range(8)]]
            top = hm.vert(centre + n * 0.006)
            for i in range(8):
                hm.face([ring[i], ring[(i + 1) % 8], top], "moto_trim", out=n)

    return hm

# ---------------------------------------------------------------- visor
# follows the shell: same meridians as the eye port, plus a column out to each pivot
def add_visor(vm, bubble=True):
    """Tinted visor, always down. Added into the helmet's own mesh.
    bubble=False drops the middle row (12 tris instead of 24)."""
    port_cols = sorted({LONG[k] for k in port_k} | {LONG[(k + 1) % N] for k in port_k})
    V_PHI = [-(PIV_PHI - 4)] + port_cols + [PIV_PHI - 4]
    vg = []
    rows = ((PORT_BOT - 3, ri_bot, 0.005), (12, None, 0.009), (PORT_TOP + 3, ri_top, 0.003))
    if not bubble:
        rows = (rows[0], rows[2])
    for t, ri, lift in rows:
        row = []
        for ph in V_PHI:
            d = dir_of(ph, t)
            if ri is None:
                r = (shell_at(ph, ri_top) + shell_at(ph, ri_bot)) / 2
            else:
                r = shell_at(ph, ri)
            edge = abs(ph) > PORT_HALF + 5                 # ends taper flush into the pivots
            row.append(vm.vert(C + d * (r + (0.0015 if edge else lift))))
        vg.append(row)
    for ri in range(len(vg) - 1):
        for c in range(len(V_PHI) - 1):
            vm.face([vg[ri][c], vg[ri][c + 1], vg[ri + 1][c + 1], vg[ri + 1][c]], "moto_visor",
                    out=vm.v[vg[ri][c]] - C)
    return vm

# ---------------------------------------------------------------- brass-plated version
def build_brass_helmet(name="Brass_plated_helmet", parts=("crown", "cheeks", "brow", "cage"), visor=False):
    """The sport helmet as the level-30 Brass-plated helmet: open eye port (visor=True adds the tinted visor),
    riveted crown band, cheek plates over the visor hinges, brow bar and a cage of bars across the visor.
    (No gasket / neck roll / hinge bosses - hidden or traded for brass to stay in budget.)
    parts picks the plating for each metal tier (Cam, Dec 2026, from the item descriptions):
    tin = crown band; aluminum = crown + cheek plates; steel = + brow bar; brass = + face cage.
    The metal faces always use the brass material names; tiers.py swaps the materials."""
    hm = MB(["moto_shell", "moto_trim", "moto_visor", "brass", "brass_shadow", "brass_hi"])
    # Cam, 11 Dec 2026: no visor on the current tiers (the eye port is open, its rim turned in by the gasket);
    # the visor version is kept for later armor tiers (visor=True)
    build_shell(hm, gasket=not visor, neck_roll=False, pivots=False)
    if visor:
        add_visor(hm, bubble=False)

    def ridge(pts, nrm, w, h, mat="brass"):
        rows = []
        for i, (p, n) in enumerate(zip(pts, nrm)):
            a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
            T = (b - a).normalized(); S = T.cross(n).normalized(); N2 = S.cross(T).normalized()
            rows.append((hm.vert(p - S * w), hm.vert(p + N2 * h), hm.vert(p + S * w), N2))
        for r0, r1 in zip(rows, rows[1:]):
            for k in (0, 1):
                hm.face([r0[k], r0[k + 1], r1[k + 1], r1[k]], mat, out=r0[3])

    def ribbon(pts, nrm, w, mat="brass"):
        rows = []
        for i, (p, n) in enumerate(zip(pts, nrm)):
            a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
            T = (b - a).normalized(); S = T.cross(n).normalized()
            rows.append((hm.vert(p - S * w), hm.vert(p + S * w), n))
        for r0, r1 in zip(rows, rows[1:]):
            hm.face([r0[0], r0[1], r1[1], r1[0]], mat, out=r0[2])

    def rivet(p, n, size=0.0075):
        n = n.normalized()
        S = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized(); U = n.cross(S)
        base = [hm.vert(p - n * 0.002 + (S * math.cos(a) + U * math.sin(a)) * size)
                for a in (math.radians(90), math.radians(210), math.radians(330))]
        top = hm.vert(p + n * size * 0.45)
        for k in range(3):
            hm.face([base[k], base[(k + 1) % 3], top], "brass_hi", out=n)

    # crown band, side to side over the top
    # 13 points and 11 mm off the shell, so no stretch of band dips into the shell between points
    # (Cam, Dec 2026: the 6-point band showed the shell through it near the top)
    if "crown" in parts:
        pts, ns = [], []
        for i in range(13):
            a = math.radians(14 + i * 152 / 12)         # 14..166 deg in the X-Z plane
            phi = 90 if a < math.pi / 2 else -90
            t = math.degrees(a) if a < math.pi / 2 else 180 - math.degrees(a)
            p, n = surf(phi, t, 0.011)
            pts.append(p); ns.append(n)
        ribbon(pts, ns, 0.024)
        for i in (2, 10):
            rivet(pts[i] + ns[i] * 0.004, ns[i])

    # cheek plates over the visor hinges: a 5 x 3 grid that follows the shell's curve with an even gap,
    # so the flat quads never dip into the shell between their corners (Cam, Dec 2026: they clipped before)
    if "cheeks" in parts:
        PH = (70, 80, 90, 100, 110); TT = (-20, 0, 20)
        for sgn in (1, -1):
            g = [[hm.vert(surf(sgn * ph, t, 0.016)[0]) for ph in PH] for t in TT]
            out = surf(sgn * 90, 0)[1]
            for r in range(len(TT) - 1):
                for c in range(len(PH) - 1):
                    hm.face([g[r][c], g[r][c + 1], g[r + 1][c + 1], g[r + 1][c]], "brass", out=out)

    # brow bar along the top of the eye port
    if "brow" in parts:
        pts, ns = [], []
        for ph in (-60, -20, 20, 60):
            p, n = surf(ph, PORT_TOP + 1, 0.007)
            pts.append(p); ns.append(n)
        ridge(pts, ns, 0.017, 0.008)

    # cage: three bars down the eye port and one across, clear of the visor
    if "cage" in parts:
        LIFT = 0.024
        for ph in (-21, 0, 21):
            a, na = surf(ph, PORT_TOP, 0.006)
            b, nb = surf(ph, PORT_BOT - 2, 0.006)
            m, nm = surf(ph, (PORT_TOP + PORT_BOT) / 2, LIFT)
            ribbon([a, m, b], [na, nm, nb], 0.0075)
        pts, ns = [], []
        for ph in (-50, -17, 17, 50):                   # enough bends to stay outside the visor
            p, n = surf(ph, (PORT_TOP + PORT_BOT) / 2, 0.022)
            pts.append(p); ns.append(n)
        ribbon(pts, ns, 0.008)

    ob = hm.build(name)
    ob["item"] = "Brass-plated helmet"; ob["slot"] = "head"; ob["level"] = 30
    return ob

# ---------------------------------------------------------------- run
if __name__ == "__main__":
    # Cam, 11 Dec 2026: the motorcycle helmet has no visor for now: open eye port with the rim turned in
    hm = build_shell(MB(["moto_shell", "moto_trim", "moto_visor"]), gasket=True)
    helmet = hm.build("Motorcycle_helmet")
    helmet["item"] = "Motorcycle helmet"; helmet["slot"] = "head"
    # the visor version, kept (hidden) for later armor tiers
    hm = build_shell(MB(["moto_shell", "moto_trim", "moto_visor"]), gasket=False)   # rim is hidden by the visor
    add_visor(hm)
    hv = hm.build("Motorcycle_helmet_visor")
    hv["note"] = "visor version, for later armor tiers"; hv.hide_render = True; hv.hide_viewport = True
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
