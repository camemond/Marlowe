import math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 112, 80          # tiles (Marlowe town is about 80 x 56)
S = 9                   # px per tile
CORE = (86, 40)
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
    FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
except Exception:
    F = FS = FT = ImageFont.load_default()

def coast(y):  # x where water starts
    return 100 + 1.6 * math.sin(y / 13.0) + .5 * math.sin(y / 5.0 + 1)

def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def build(variant):
    rnd = random.Random(7 if variant == 'A' else 11)
    g = [['land'] * W for _ in range(H)]
    zone = [[None] * W for _ in range(H)]
    for y in range(H):
        cx = coast(y)
        for x in range(W):
            if x >= cx:
                g[y][x] = 'water'
    # piers (working docks north) and boardwalk (south)
    for py in (6, 13, 20, 27):
        for y in range(py, py + 2):
            for x in range(int(coast(y)) - 1, int(coast(y)) + 9):
                if 0 <= x < W: g[y][x] = 'pier'
    for y in range(48, 78):
        bx = int(coast(y))
        for x in range(bx - 1, bx + 2):
            g[y][x] = 'board'
    for py in (54, 66):
        for x in range(int(coast(py)), int(coast(py)) + 7):
            g[py][x] = 'board'
    # zones
    for y in range(H):
        for x in range(W):
            if g[y][x] != 'land': continue
            d = math.hypot((x - CORE[0]) * 1.0, (y - CORE[1]) * 1.15)
            if x >= coast(y) - 5 and y < 38: z = 'docks'
            elif x >= coast(y) - 5 and y >= 44: z = 'waterfront'
            elif y < 15 and 34 <= x < 90 and d > 16: z = 'industrial'
            elif d < 17: z = 'core'
            elif d < 40: z = 'mid'
            else: z = 'outer'
            zone[y][x] = z
    roads = []   # (pts, width, kind)
    def R(pts, w, k='street'): roads.append((pts, w, k))
    def arc(cx, cy, r, a0, a1, n=40, sy=1.0):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + sy * r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    plaza = None
    if variant == 'A':
        # radial: avenues fan out from the towers by the water
        R([(0, 41), (30, 40.5), (56, 40)], 4, 'ave'); R([(66, 40), (CORE[0], CORE[1])], 4, 'ave')
        for a, L in ((150, 64), (205, 64), (128, 48), (232, 48), (172, 36), (188, 36)):  # 172/188 stop at the outer ring road
            ex = CORE[0] + L * math.cos(math.radians(a)); ey = CORE[1] + L * math.sin(math.radians(a)) * 0.9
            # Cam: the avenues stop where they meet the suburb streets (205 is replaced by the joined street)
            if a == 205: continue
            if a == 150: ex, ey = 48.6, 60.4
            if a == 128: ex, ey = 61.2, 68.9
            if a == 232: ex, ey = ex + (15 - ey) * (ex - CORE[0]) / (ey - CORE[1]) if ey != CORE[1] else ex, 15  # stops at the industrial road
            sx0 = CORE[0] + 15 * math.cos(math.radians(a)); sy0 = CORE[1] + 15 * math.sin(math.radians(a))
            R([(sx0, sy0), (ex, ey)], 3 if a in (150, 205) else 2, 'ave' if a in (150, 205) else 'street')
        R([CORE, (93, CORE[1])], 3, 'ave'); R([(CORE[0], CORE[1] - 15), (CORE[0], CORE[1] + 15)], 2)
        R(arc(CORE[0], CORE[1], 15, 90, 270, 50, 1.0), 3, 'ave')
        R(arc(CORE[0], CORE[1], 36, 114, 227, 60, .95), 2)   # ends on the industrial road
        R([(72, 6), (coast(6) - 6, 6)], 2)   # industrial street from the yard road to the docks
        R([(CORE[0], 72), (coast(72) - 6, 72)], 2)
        plaza = (61, 40, 6)
    else:
        # broken grid: towers on a grid turned to match the coast, the middle ring on a straight grid, the suburbs loose
        R([(0, 30), (25, 33), (50, 40), (74, 44)], 4, 'ave')
        ang = math.radians(18)
        for i in range(-2, 3):
            ox, oy = CORE[0] + i * 8 * math.cos(ang + math.pi / 2), CORE[1] + i * 6 * math.sin(ang + math.pi / 2)
            R([(ox - 17 * math.cos(ang), oy - 17 * math.sin(ang)), (ox + 17 * math.cos(ang), oy + 17 * math.sin(ang))], 3 if i == 0 else 2, 'ave' if i == 0 else 'street')
            ox2, oy2 = CORE[0] + i * 8 * math.cos(ang), CORE[1] + i * 8 * math.sin(ang)
            R([(ox2 - 17 * math.cos(ang + math.pi / 2), oy2 - 17 * math.sin(ang + math.pi / 2)), (ox2 + 17 * math.cos(ang + math.pi / 2), oy2 + 17 * math.sin(ang + math.pi / 2))], 2)
        for x in range(46, 70, 11): R([(x, 16), (x + (2 if x % 2 else -1), 76)], 2)
        for y in range(18, 78, 10): R([(44, y), (68, y + 1)], 2)
        plaza = (56, 44, 6)
    # suburbs: loose curving streets and dead ends
    def smooth(P, n=8):
        out = []
        for i in range(len(P) - 1):
            p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(len(P) - 1, i + 2)]
            for k in range(n):
                t = k / n; t2 = t * t; t3 = t2 * t
                out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
        out.append(P[-1]); return out
    def sy(i, y0, x): return (12 + 1.4 * math.sin(x / 6.5)) if i == 0 else y0 + 2.5 * math.sin(x / 6.5 + i)   # top street kept clear of the rail line
    def arcx(y): return CORE[0] - math.sqrt(max(0, 36 ** 2 - ((y - CORE[1]) / .95) ** 2))
    for i, y0 in enumerate(range(10, 78, 11)):
        pts = [(x, sy(i, y0, x)) for x in [j * .5 for j in range(0, 81)]]
        if y0 in (32, 43, 54):   # carry on to the outer ring road
            ye = sy(i, y0, 40); xa = arcx(ye + (1.5 if y0 == 32 else 0)); pts = pts[:-1] + smooth([pts[-1], ((40 + xa) / 2, ye + (.6 if y0 == 54 else 0)), (xa + .6, ye + (1.5 if y0 == 32 else 0))])[1:]
        R(pts, 2)
    # Cam's markup 1: join suburb streets to the middle-ring roads (smooth curves through his line)
    def tiles(pts): return [(px / 1268 * 1268 / S, (py * 780 - 60) / S) for px, py in pts]
    def sub_end(i, y0, x=39.5): return (x, y0 + 2.5 * math.sin(x / 6.5 + i))
    a = math.atan2(32.6 - CORE[1], 70 - CORE[0]); ring = (CORE[0] + 15 * math.cos(a), CORE[1] + 15 * math.sin(a))
    R(smooth([sub_end(1, 21), (45, 22.6), (52, 25.4), (58, 28.2), (64, 30.9), ring]), 2)
    R(smooth([sub_end(5, 65), (44, 63.2), (48.6, 60.4)]), 2)
    R(smooth([sub_end(6, 76), (46, 76.3), (52, 75.8), (57, 74.2), (60, 71.8), (61.2, 68.9)]), 2)
    # Cam's markup 2 (on v3): more joins
    R([(CORE[0], CORE[1] - 15), (93.5, CORE[1] - 15)], 3, 'ave')            # top end of the ring road to the harbour road
    R([(CORE[0], CORE[1] + 15), (93.5, CORE[1] + 15)], 3, 'ave')            # bottom end of the ring road to the harbour road
    R(smooth([(68.3, 70.2), (72.7, 71.3), (77.9, 71.8), (84, 72.2), (88.5, 72.0)]), 2)  # back-alley road to the waterfront street
    R(smooth([(40, sy(0, 10, 40)), (42.2, sy(0, 10, 40) - .2), (44.2, sy(0, 10, 40) - .3)]), 2)   # top suburb street to the industrial cross road
    for x0 in (9, 21, 33):
        nx = lambda y: x0 + 2 * math.sin(y / 8 + x0)
        y_top = sy(0, 10, nx(12)) if x0 in (9, 21) else 15.0   # 9 and 21 start on the top street, 33 on the industrial road
        pts = [(nx(y), y) for y in [y_top] + [j * .5 for j in range(int(y_top * 2) + 1, 157)]]
        R(pts, 2)
    for (x, y) in ((15, 57), (37, 68)):
        R([(x, y), (x + 4, y + 3)], 2, 'deadend')
    R(smooth([(37.2, 68.2), (36.5, 67.0), (34.6, 65.4), (33.0, 63.6)]), 2)  # Cam: join the dead end to the street above
    # industrial: rail line and yard roads
    R([(0, 8), (60, 8), (coast(8) - 1, 8)], 1.5, 'rail')
    for x in (44, 58, 72): R([(x, 3), (x, 15)], 2)
    R([(nx(15) if False else 31.0, 15), (92, 15)], 2)
    # harbour road along the docks and waterfront
    R([(92.5 + 1.2 * math.sin(y / 22.0), y) for y in [i * .5 for i in range(0, 161)]], 3, 'ave')
    # back alleys: a tight maze in the middle ring
    alleys = []
    ax0, ay0 = (58, 52) if variant == 'A' else (60, 58)
    for k in range(140):
        x = ax0 + rnd.randint(-2, 16); y = ay0 + rnd.randint(-2, 16)
        if rnd.random() < .5: alleys.append(([(x, y), (x + rnd.randint(3, 6), y)], 1, 'alley'))
        else: alleys.append(([(x, y), (x, y + rnd.randint(3, 6))], 1, 'alley'))
    def near_main(seg):
        (ax, ay), (bx, by) = seg
        for pts, w, k in roads:
            if k == 'alley': continue
            for (p, q) in zip(pts, pts[1:]):
                for t in (0, .25, .5, .75, 1):
                    if seg_d(ax + (bx - ax) * t, ay + (by - ay) * t, p[0], p[1], q[0], q[1]) < w / 2 + .9: return True
        return False
    kept = []
    for a in alleys:
        if near_main(a[0]): continue
        (ax_, ay_), (bx_, by_) = a[0]
        if any(seg_d(ax_, ay_, *b[0][0], *b[0][1]) < 1.6 and seg_d(bx_, by_, *b[0][0], *b[0][1]) < 1.6 for b in kept): continue
        kept.append(a)
        if len(kept) >= 30: break
    roads += kept
    # rasterize roads
    for y in range(H):
        for x in range(W):
            if g[y][x] not in ('land',): continue
            px, py = x + .5, y + .5
            for pts, w, k in roads:
                hit = False
                for (a, b) in zip(pts, pts[1:]):
                    if seg_d(px, py, a[0], a[1], b[0], b[1]) <= w / 2:
                        hit = True; break
                if hit:
                    g[y][x] = {'ave': 'ave', 'street': 'road', 'deadend': 'road', 'alley': 'alley', 'rail': 'rail'}[k]
                    break
            if plaza and math.hypot(px - plaza[0], (py - plaza[1]) * 1.1) < plaza[2] and g[y][x] == 'land':
                g[y][x] = 'plaza'
            if plaza and math.hypot(px - plaza[0], (py - plaza[1]) * 1.1) < plaza[2]:
                g[y][x] = 'plaza'
    return g, zone, plaza, (ax0, ay0), roads

ZC = {'core': (150, 60, 190), 'mid': (70, 90, 170), 'outer': (50, 120, 120), 'industrial': (150, 100, 50), 'docks': (190, 140, 50), 'waterfront': (200, 70, 140)}

def lot_fill(img, g, zone, rnd):
    d = ImageDraw.Draw(img)
    # pack building footprints into each zone's land: bigger in the core, small in the suburbs
    used = [[False] * W for _ in range(H)]
    size = {'core': (5, 9), 'mid': (3, 6), 'outer': (2, 3), 'industrial': (4, 8), 'docks': (3, 6), 'waterfront': (2, 4)}
    enter = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != 'land' or used[y][x] or zone[y][x] is None: continue
            z = zone[y][x]; a, b = size[z]
            def fits(w, h):
                if y + h > H or x + w > W: return False
                for yy in range(y, y + h):
                    for xx in range(x, x + w):
                        if g[yy][xx] != 'land' or used[yy][xx] or zone[yy][xx] != z: return False
                return True
            w = rnd.randint(a, b); h = rnd.randint(a, b)
            while not fits(w, h) and (w > 2 or h > 2):
                if w >= h: w -= 1
                else: h -= 1
            if not fits(w, h) or w * h < 4: continue
            for yy in range(y, min(H, y + h)):
                for xx in range(x, min(W, x + w)): used[yy][xx] = True
            c = ZC[z]
            k = .55 + rnd.random() * .25
            col = tuple(int(v * k) for v in c)
            if w * h >= 4 and rnd.random() < (.07 if z == 'outer' else .1):
                col = (240, 225, 120); enter.append((x, y, w, h))
            d.rectangle([x * S + 1, y * S + 1, (x + w) * S - 2, (y + h) * S - 2], fill=col, outline=(15, 12, 22))
    return enter

def render(variant, out):
    g, zone, plaza, alley, roads = build(variant)
    rnd = random.Random(3)
    LEG = 260
    img = Image.new('RGB', (W * S + LEG, H * S + 60), (10, 9, 16))
    d = ImageDraw.Draw(img)
    TOP = 60
    m = Image.new('RGB', (W * S, H * S), (22, 20, 30))
    md = ImageDraw.Draw(m)
    for y in range(H):
        for x in range(W):
            t = g[y][x]
            c = {'water': (14, 26, 52), 'pier': (110, 90, 70), 'board': (150, 110, 80), 'ave': (28, 26, 36), 'road': (28, 26, 36), 'alley': (28, 26, 36), 'rail': (28, 26, 36), 'plaza': (190, 180, 200), 'land': (28, 26, 36)}[t]
            md.rectangle([x * S, y * S, x * S + S - 1, y * S + S - 1], fill=c)
    enter = lot_fill(m, g, zone, rnd)
    K = 3
    ov = Image.new('RGBA', (W * S * K, H * S * K), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    RC = {'ave': (120, 118, 130), 'street': (88, 86, 98), 'deadend': (88, 86, 98), 'alley': (60, 56, 70), 'rail': (90, 60, 50)}
    for pts, w, k in sorted(roads, key=lambda r: {'alley': 0, 'rail': 1, 'street': 2, 'deadend': 2, 'ave': 3}[r[2]]):
        P = [(p[0] * S * K, p[1] * S * K) for p in pts]
        r = w * S * K / 2
        for (a, b) in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / (r * .3)))
            for i in range(n + 1):
                q = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                od.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=RC[k] + (255,))
        if k == 'rail':
            for (a, b) in zip(P, P[1:]):
                n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / (S * K))
                for i in range(n):
                    q = (a[0] + (b[0] - a[0]) * i / max(1, n), a[1] + (b[1] - a[1]) * i / max(1, n))
                    od.line([q[0], q[1] - 6 * K, q[0], q[1] + 6 * K], fill=(170, 150, 130, 255), width=2 * K)
        if k == 'ave':
            od.line(P, fill=(170, 160, 90, 255), width=K)
    ov = ov.resize((W * S, H * S), Image.LANCZOS)
    m.paste(ov, (0, 0), ov)
    if plaza:
        md2 = ImageDraw.Draw(m); px, py, pr = plaza
        md2.ellipse([(px - pr) * S, (py - pr / 1.1) * S, (px + pr) * S, (py + pr / 1.1) * S], fill=(190, 180, 200))
    # cranes and containers on the docks
    for y in range(2, 36, 4):
        x = int(coast(y)) - 4
        if g[y][x] in ('land',) or True:
            md.rectangle([x * S - 3, y * S, x * S + 3, y * S + 3], fill=(230, 160, 40))
    for (cx, cy) in [(int(coast(y)) + 5, y) for y in (6, 13, 20, 27)]:
        md.line([cx * S, cy * S - 14, cx * S, cy * S + 6], fill=(240, 180, 60), width=2)
        md.line([cx * S - 10, cy * S - 14, cx * S + 16, cy * S - 14], fill=(240, 180, 60), width=2)
    img.paste(m, (0, TOP))
    # Marlowe for scale
    def label(x, y, txt, col=(255, 255, 255)):
        tw = d.textlength(txt, font=F)
        d.rectangle([x * S - tw / 2 - 4, TOP + y * S - 9, x * S + tw / 2 + 4, TOP + y * S + 9], fill=(0, 0, 0))
        d.text((x * S - tw / 2, TOP + y * S - 8), txt, fill=col, font=F)
    label(CORE[0] - 2, CORE[1] - 4, 'TOWERS')
    label(60, 25 if variant == 'A' else 28, 'APARTMENTS + BUSINESS')
    label(18, 46, 'OUTER SUBURBS')
    label(62, 11, 'INDUSTRIAL')
    label(104, 18, 'DOCKS')
    label(104, 62, 'WATERFRONT')
    label(plaza[0], plaza[1], 'PLAZA', (40, 20, 60))
    d.rectangle([plaza[0] * S - 28, TOP + plaza[1] * S - 9, plaza[0] * S + 28, TOP + plaza[1] * S + 9], fill=(230, 220, 240))
    d.text((plaza[0] * S - 22, TOP + plaza[1] * S - 8), 'PLAZA', fill=(40, 20, 60), font=F)
    label(alley[0] + 7, alley[1] + 17, 'BACK ALLEYS')
    # way in from Old Sable Road (west)
    ey = 41 if variant == 'A' else 30
    d.polygon([(2, TOP + ey * S - 10), (22, TOP + ey * S), (2, TOP + ey * S + 10)], fill=(80, 255, 220))
    d.text((26, TOP + ey * S - 24), 'Way in from\nOld Sable Road', fill=(80, 255, 220), font=FS)
    title = 'Layout A - spokes from the towers' if variant == 'A' else 'Layout B - grids that do not line up'
    d.text((10, 14), 'SABLE CITY  ' + title, fill=(255, 255, 255), font=FT)
    # legend
    lx = W * S + 16; ly = TOP + 6
    items = [('Towers (core)', ZC['core']), ('Apartments + big business', ZC['mid']), ('Outer suburbs', ZC['outer']), ('Industrial', ZC['industrial']), ('Working docks', ZC['docks']), ('Run-down waterfront', ZC['waterfront']), ('Enterable buildings / shops', (240, 225, 120)), ('Avenue', (120, 118, 130)), ('Street', (88, 86, 98)), ('Alley', (60, 56, 70)), ('Rail line', (90, 60, 50)), ('Piers / boardwalk', (150, 110, 80)), ('Harbour', (14, 26, 52))]
    for t, c in items:
        d.rectangle([lx, ly, lx + 16, ly + 14], fill=tuple(int(v * .75) if t in ('Towers (core)', 'Apartments + big business', 'Outer suburbs', 'Industrial', 'Working docks', 'Run-down waterfront') else v for v in c), outline=(200, 200, 200))
        d.text((lx + 24, ly), t, fill=(230, 230, 230), font=FS); ly += 22
    ly += 8
    k = 1.6
    d.text((lx, ly), 'Size, same scale:', fill=(230, 230, 230), font=FS); ly += 18
    d.rectangle([lx, ly, lx + W * k, ly + H * k], outline=(200, 120, 240)); d.text((lx + 4, ly + 2), 'Sable City', fill=(200, 120, 240), font=FS)
    d.rectangle([lx, ly + H * k - 56 * k, lx + 80 * k, ly + H * k], outline=(255, 255, 255)); d.text((lx + 4, ly + H * k - 16), 'Marlowe', fill=(255, 255, 255), font=FS)
    ly += H * k + 10
    notes = ['North is up. 1 square = 1 tile.', 'City: %d x %d tiles' % (W, H), 'Coloured blocks are filler', 'buildings. Dark gaps are lots,', 'yards and parking.', 'Yellow spots are placeholders,', 'not final.']
    for t in notes:
        d.text((lx, ly), t, fill=(180, 180, 190), font=FS); ly += 16
    img.save(out)
    land = sum(1 for y in range(H) for x in range(W) if g[y][x] != 'water')
    print(variant, 'land tiles', land, 'vs Marlowe ~', 80 * 56, '=', round(land / (80 * 56), 2), 'x', 'enterable', len(enter))

render('A', sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/Sable layout A - spokes.png')
#render('B', sys.argv[2] if len(sys.argv) > 2 else '/home/claude/out/Sable layout B - broken grid.png')
