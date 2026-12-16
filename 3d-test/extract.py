"""Turn a raw dump of the live game (region.json, made by dump.js) into map.json for the 3D page.

  node 3d-test/dump.js X0 Y0 X1 Y1     -> 3d-test/region.json
  python3 3d-test/extract.py           -> 3d-test/map.json
"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, 'region.json')))
X0, Y0, X1, Y1 = d['X0'], d['Y0'], d['X1'], d['Y1']
objs = d['objs']

def keep(o, keys):
    return {k: o[k] for k in keys if k in o and o[k] is not None}

blds, walkins = [], []
for o in objs:
    if o['kind'] != 'b' or o.get('hidden') is True:
        continue
    b = keep(o, ['name', 'ex', 'x1', 'y1', 'x2', 'y2', 'h', 'floors', 'wall', 'roof', 'brick', 'store', 'shop', 'door',
                 'doorTile', 'sign', 'sign2', 'awning', 'stripe', 'trim', 'ac', 'noWin', 'noAC', 'winSides', 'bars', 'balls',
                 'bank', 'chapel', 'gable', 'tower', 'spire', 'arch', 'ribs', 'topSign', 'fire', 'cnSide', 'boardedUp',
                 'condemned', 'house', 'hip', 'rh', 'ridge', 'siding', 'abandon', 'crem', 'brokenSpire', 'glass',
                 'candle', 'doorTile'])
    if 'wi' in o:
        b['walkin'] = True
    blds.append(b)
for o in objs:
    if o['kind'] == 'arch':
        blds.append({'name': 'Arch', 'x1': o['x1'], 'y1': o['y1'], 'x2': o['x2'], 'y2': o['y2'], 'h': o['h'], 'archway': True})
    if o['kind'] == 'f':
        blds.append({'name': o.get('name', 'Statue'), 'ex': o.get('ex'), 'x1': o['x1'], 'y1': o['y1'], 'x2': o['x2'], 'y2': o['y2'], 'h': o['h'], 'statue': True})

def inside_walkin(x, y):
    for b in blds:
        if b.get('walkin') and b['x1'] <= x <= b['x2'] and b['y1'] <= y <= b['y2']:
            return b
    return None

walls, doors, props, rails = [], [], [], []
SKIP = {'gwall', 'widoor', 'wiwall', 'gslab', 'stair2', 'dgrave', 'lennyg', 'mess'}   # Gus Marsh (augie, augiew) is placed since 15 Dec 2026: the story shows and hides him (K3SV, p22)

def in_park(x, y):          # Marlowe Park is in 3D since 15 Dec 2026 (was left out)
    return False
for o in objs:
    if o['kind'] == 'r':
        rails.append({'seg': o['seg'], 'style': o.get('style', 'canal')})
        continue
    if o['kind'] != 'p':
        continue
    t = o['type']
    if (o.get('flv') or 0) > 0:
        continue
    if t in ('gwall', 'wiwall') and in_park(int(o['x1']), int(o['y1'])):
        continue
    if t in ('gwall', 'wiwall'):
        if (o.get('wh') or o.get('h')) != 60:
            continue
        seg = o.get('seg')
        if not seg:  # wiwall: fractional coords mark the edge
            if abs(o['y1'] - round(o['y1'])) > 1e-6:
                y = round(o['y1']); seg = [o['x1'], y, o['x2'] + 1, y]
            else:
                x = round(o['x1']); seg = [x, o['y1'], x, o['y2'] + 1]
        walls.append({'seg': seg})
        continue
    if t == 'widoor':
        doors.append({'x': o['x1'], 'y': o['y1'], 'side': o.get('side'), 'name': o.get('name')})
        continue
    if t in SKIP or o['x1'] > X1 or o['y1'] > Y1 or in_park(o['x1'], o['y1']):
        continue
    wi = inside_walkin(int(o['x1']), int(o['y1']))
    if o.get('hidden') is True and not wi:
        continue
    if t == 'wen' and not wi:      # the doorstep Wen is a story-only copy
        continue
    p = keep(o, ['x1', 'y1', 'x2', 'y2', 'h', 'name', 'ex', 'face', 'wall', 'rot', 'back', 'segs', 'col', 'ph', 'talk',
                 'sitting', 'head', 'vendor', 'v', 'ax', 'style', 'curve', 'text', 'sh', 'ew', 'kb', 'sub', 'vert', 'side',
                 'hood', 'vine', 'campW', 'campF', 'lk', 'ra', 'locked', 'broken', 'swing', 'dark'])
    p['t'] = t
    props.append(p)

T = d['T']
B = [list(r) for r in d['BL']]
WD = d.get('WD') or [''] * len(T)
for yy in range(len(T)):
    for xx in range(len(T[0])):
        if in_park(xx + X0, yy + Y0) and (xx + X0) < 40:
            T[yy][xx] = 11; B[yy][xx] = '#'   # park: plain grass, not walkable
        elif T[yy][xx] == 11 or (WD[yy] and WD[yy][xx] == 'v'):
            T[yy][xx] = 21; B[yy][xx] = '#'   # deep woods / map edge: forest wall, not walkable
d['BL'] = [''.join(r) for r in B]
m = {'x0': X0, 'y0': Y0, 'w': X1 - X0 + 1, 'h': Y1 - Y0 + 1, 'tiles': T, 'blk': d['BL'],
     'blds': blds, 'walls': walls, 'doors': doors, 'props': props, 'rails': rails}
json.dump(m, open(os.path.join(here, 'map.json'), 'w'), separators=(',', ':'))
print(len(blds), 'buildings', len(walls), 'walls', len(doors), 'doors', len(props), 'props', len(rails), 'rails')
