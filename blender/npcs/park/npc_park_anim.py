# Run from npc_park.py in 'anim' mode (mesh 'ob', skeleton points D, KEY, OUT, LEVEL exist). Park animals, 15 Dec 2026.
# Dogs (sdog, coyote): the rat/raccoon rig of ../npc_animal_anim.py scaled to a dog (trot, bite). Goose: its own rig
# (two legs, two neck bones): waddle, hissing lunge with the neck low. Clips Idle / Walk / Attack / Hit / Die like the
# other enemies (3d-test/template.html enemies block). Exports npc_<key>_<level>.glb.
from mathutils import Quaternion as Q
sc.render.fps = 24
SP = [V(p[:3]) for p in D['spine']]; h, c = D['hip_i'], D['chest_i']; n = len(SP)
arm = bpy.data.armatures.new('rig'); rig = bpy.data.objects.new(ob.name + '_rig', arm); sc.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); E = arm.edit_bones
GOOSE_ = KEY == 'goose'


def eb(name, a, b, par=None, conn=False):
    e = E.new(name); e.head = a; e.tail = b; e.roll = 0
    if par: e.parent = E[par]; e.use_connect = conn
    return e


eb('hips', SP[h], SP[h + 1]); eb('spine', SP[h + 1], SP[c], 'hips', True)
if GOOSE_:
    hi = D['head_i']; mid = (c + hi) // 2
    eb('neck', SP[c], SP[mid], 'spine', True); eb('neck2', SP[mid], SP[hi], 'neck', True); eb('head', SP[hi], SP[n - 1], 'neck2', True)
else:
    eb('neck', SP[c], SP[c + 1], 'spine', True); eb('head', SP[c + 1], SP[n - 1], 'neck', True)
prev = 'hips'; k = 1; a = SP[h]
for i in range(h - 1, -1, -1):
    nm = 'tail.%d' % k; eb(nm, a, SP[i], prev, prev != 'hips'); prev = nm; a = SP[i]; k += 1
NT = k - 1
for s, sd in ((1, 'L'), (-1, 'R')):
    if GOOSE_:
        lp = [V((x * s, y, z)) for x, y, z, _, _ in D['legs']]
        eb('thigh.' + sd, lp[0], lp[1], 'hips'); eb('shin.' + sd, lp[1], lp[2], 'thigh.' + sd, True); eb('foot.' + sd, lp[2], lp[3], 'shin.' + sd, True)
    else:
        hp = [V((x * s, y, z)) for x, y, z, _, _ in D['hind']]; fp = [V((x * s, y, z)) for x, y, z, _, _ in D['front']]
        eb('thigh.' + sd, hp[0], hp[1], 'hips'); eb('shin.' + sd, hp[1], hp[2], 'thigh.' + sd, True); eb('foot.' + sd, hp[2], hp[3], 'shin.' + sd, True)
        eb('upper.' + sd, fp[0], fp[1], 'spine'); eb('lower.' + sd, fp[1], fp[2], 'upper.' + sd, True)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('GROUPS', len(ob.vertex_groups), 'unweighted', sum(1 for v in ob.data.vertices if not v.groups))
# points the automatic weights missed (the goose's wings are a separate piece): all to the nearest bone
from mathutils.geometry import intersect_point_line
BSEG = {b.name: (b.head_local, b.tail_local) for b in rig.data.bones}
for v in ob.data.vertices:
    if v.groups: continue
    def dist(nm):
        a_, b_ = BSEG[nm]; p_, t_ = intersect_point_line(v.co, a_, b_); t_ = max(0, min(1, t_)); return (v.co - (a_ + (b_ - a_) * t_)).length
    nm = min((nm for nm in BSEG if not nm.startswith('tail')), key=dist)
    g = ob.vertex_groups.get(nm) or ob.vertex_groups.new(name=nm); g.add([v.index], 1.0, 'REPLACE')
print('unweighted after', sum(1 for v in ob.data.vertices if not v.groups))
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
RQ = {b.name: b.bone.matrix_local.to_quaternion() for b in rig.pose.bones}
HM = rig.data.bones['hips'].matrix_local.to_3x3().inverted()


KF = {}   # keyed frames per action (Blender 5 actions are layered: no act.fcurves)


def key(act, fr, R, loc=V()):
    KF.setdefault(act.name, set()).add(fr)
    rig.animation_data.action = act
    for b in rig.pose.bones:
        q = Q()
        for ax, d in R.get(b.name, []): q = (RQ[b.name].inverted() @ Q(ax, math.radians(d)) @ RQ[b.name]) @ q
        b.rotation_quaternion = q; b.location = V()
        if b.name == 'hips': b.location = HM @ loc
        b.keyframe_insert('rotation_quaternion', frame=fr)
        if b.name == 'hips': b.keyframe_insert('location', frame=fr)


rig.animation_data_create()
TAILS = ['tail.%d' % i for i in range(1, NT + 1)]


def tailwave(t, amp, up=0, ph=0):
    return {nm: [(Z, amp * math.sin(t - i * .9 + ph)), (X, up)] for i, nm in enumerate(TAILS)}


def M(*ds):
    o = {}
    for d in ds:
        for k2, v in d.items(): o.setdefault(k2, []).extend(v)
    return o


IDLE = bpy.data.actions.new('Idle'); WALK = bpy.data.actions.new('Walk'); ATK = bpy.data.actions.new('Attack')
HIT = bpy.data.actions.new('Hit'); DIE = bpy.data.actions.new('Die')
H0 = SP[h].z
if not GOOSE_:
    def legs(sw, lf):
        R = {}
        for sd in 'LR':
            R['thigh.' + sd] = [(X, sw['H' + sd])]; R['shin.' + sd] = [(X, -28 * lf['H' + sd])]; R['foot.' + sd] = [(X, 45 * lf['H' + sd])]
            R['upper.' + sd] = [(X, sw['F' + sd])]; R['lower.' + sd] = [(X, 40 * lf['F' + sd])]
        return R
    ZERO = {'HL': 0, 'HR': 0, 'FL': 0, 'FR': 0}
    for f in range(1, 49):   # Idle: breathing, panting head bob, looking about, slow tail sway
        t = (f - 1) / 48 * 2 * math.pi; b = math.sin(t); look = math.sin(t) * 12
        R = M({'spine': [(X, -1.2 * b)], 'neck': [(X, -2 * b), (Z, look * .4)], 'head': [(X, 1.5 * b + .8 * math.sin(t * 8)), (Z, look * .6)]}, tailwave(t, 8, 0), legs(ZERO, ZERO))
        key(IDLE, f, R, V((0, 0, .004 * b)))
    NW = 20; A = 28
    for f in range(1, NW + 2):   # Walk: trot in place, diagonal pairs
        t = (f - 1) / NW * 2 * math.pi
        sw = {}; lf = {}
        for nm, ph in (('FL', 0), ('HR', 0), ('FR', math.pi), ('HL', math.pi)):
            s = math.sin(t + ph); sw[nm] = -A * s * (1.1 if nm[0] == 'F' else 1); lf[nm] = max(0, math.cos(t + ph))
        R = M({'spine': [(Z, 2.5 * math.sin(t))], 'hips': [(Z, -2.5 * math.sin(t)), (Y, 2 * math.sin(t))], 'neck': [(X, 2 * math.sin(2 * t))], 'head': [(X, -2 * math.sin(2 * t))]},
              tailwave(t, 12, -2), legs(sw, lf))
        key(WALK, f, R, V((0, 0, .02 * (abs(math.sin(t)) - .5))))
    for f, g, l, bite in ((1, 0, 0, 0), (5, 1, 0, 0), (9, 0, 1, 0), (10, 0, 1, 1), (13, 0, .7, .3), (18, 0, 0, 0)):   # Attack: crouch, lunge, bite
        R = M({'hips': [(X, 6 * g - 4 * l)], 'spine': [(X, -6 * g + 4 * l)], 'neck': [(X, 12 * g - 16 * l)], 'head': [(X, -12 * g - 8 * l + 20 * bite)]}, tailwave(0, 0, 6 * g - 2 * l),
              legs({'HL': -14 * g + 16 * l, 'HR': -14 * g + 16 * l, 'FL': 10 * g - 34 * l, 'FR': 10 * g - 30 * l}, {'HL': 0, 'HR': 0, 'FL': .5 * l, 'FR': .5 * l}))
        key(ATK, f, R, V((0, .06 * g - .12 * l, -.03 * g + .01 * l)))
    for f, k_ in ((1, 0), (3, 1), (5, .8), (8, .4), (12, 0)):   # Hit: flinch back and away
        R = M({'hips': [(X, -5 * k_)], 'spine': [(X, 4 * k_), (Z, 8 * k_)], 'neck': [(X, -12 * k_), (Z, 10 * k_)], 'head': [(X, -10 * k_), (Y, 8 * k_)]}, tailwave(0, 0, -8 * k_),
              legs({'HL': 6 * k_, 'HR': 6 * k_, 'FL': -12 * k_, 'FR': -16 * k_}, {'HL': 0, 'HR': 0, 'FL': .3 * k_, 'FR': .3 * k_}))
        key(HIT, f, R, V((0, .08 * k_, .006 * k_)))
    LIE = D['spine'][h + 1][3]
    for f, k1, k2, k3 in ((1, 0, 0, 0), (4, 1, 0, 0), (9, 1, 1, 0), (15, 1, 1, 1), (18, 1, 1, 1.06), (22, 1, 1, 1), (30, 1, 1, 1)):   # Die: legs give, rolls onto its side
        R = M({'hips': [(Y, -88 * k3), (X, 4 * k2)], 'spine': [(X, -3 * k2)], 'neck': [(X, 8 * k1 - 26 * k3)], 'head': [(X, 10 * k1 - 16 * k3), (Z, -10 * k3)]}, tailwave(0, 0, 1 * k3),
              legs({'HL': -15 * k3, 'HR': -10 * k3, 'FL': -25 * k3, 'FR': -15 * k3}, {'HL': .4 * k2, 'HR': .4 * k2, 'FL': .6 * k2, 'FR': .6 * k2}))
        key(DIE, f, R, V((0, 0, -(H0 - LIE) * k3 - (H0 * .15) * k2 * (1 - k3) - .02 * k1 * (1 - k2))))
else:
    def legs(sl, sr, ll, lr):
        R = {}
        for sd, s_, l_ in (('L', sl, ll), ('R', sr, lr)):
            R['thigh.' + sd] = [(X, s_)]; R['shin.' + sd] = [(X, -30 * l_)]; R['foot.' + sd] = [(X, 40 * l_)]
        return R
    for f in range(1, 49):   # Idle: neck sways and bobs, looks about, tail flicks now and then
        t = (f - 1) / 48 * 2 * math.pi; b = math.sin(t); look = math.sin(t) * 22
        R = M({'spine': [(X, -1 * b)], 'neck': [(X, 3 * b), (Z, look * .3)], 'neck2': [(X, -4 * b), (Z, look * .4)], 'head': [(X, 2 * b), (Z, look * .3)]},
              tailwave(t * 3, 6 * max(0, math.sin(t)) ** 4, 0), legs(0, 0, 0, 0))
        key(IDLE, f, R, V((0, 0, .003 * b)))
    NW = 16
    for f in range(1, NW + 2):   # Walk: waddle (body rolls side to side), neck bobs forward with each step
        t = (f - 1) / NW * 2 * math.pi; s = math.sin(t)
        R = M({'hips': [(Y, 7 * s), (Z, 4 * s)], 'spine': [(Y, -2 * s)], 'neck': [(X, 6 * abs(s) - 3)], 'neck2': [(X, -5 * abs(s) + 2)], 'head': [(X, -2 * abs(s))]},
              tailwave(t, 8, 0), legs(-26 * s, 26 * s, max(0, math.cos(t)), max(0, -math.cos(t))))
        key(WALK, f, R, V((0, 0, .012 * (abs(s) - .5))))
    for f, g, l, hs in ((1, 0, 0, 0), (5, 1, 0, 0), (9, 0, 1, 0), (11, 0, 1, 1), (14, 0, .7, .4), (18, 0, 0, 0)):   # Attack: neck low and out, lunge and peck, hiss
        R = M({'hips': [(X, -4 * g - 10 * l)], 'spine': [(X, -6 * g - 6 * l)], 'neck': [(X, -30 * g - 45 * l)], 'neck2': [(X, 25 * g + 40 * l)], 'head': [(X, 10 * g + 8 * l - 14 * hs)]},
              tailwave(0, 0, 14 * g + 10 * l), legs(-10 * g + 16 * l, -10 * g + 10 * l, 0, .3 * l))
        key(ATK, f, R, V((0, .04 * g - .10 * l, -.01 * g)))
    for f, k_ in ((1, 0), (3, 1), (5, .8), (8, .4), (12, 0)):   # Hit: neck pulls back and up, body jolts
        R = M({'hips': [(X, 6 * k_), (Y, 6 * k_)], 'neck': [(X, 18 * k_)], 'neck2': [(X, -14 * k_)], 'head': [(X, -10 * k_), (Z, 12 * k_)]}, tailwave(0, 0, -10 * k_), legs(8 * k_, 8 * k_, 0, 0))
        key(HIT, f, R, V((0, .06 * k_, .01 * k_)))
    LIE = D['spine'][h][3]
    for f, k1, k2, k3 in ((1, 0, 0, 0), (4, 1, 0, 0), (9, 1, 1, 0), (15, 1, 1, 1), (18, 1, 1, 1.05), (22, 1, 1, 1), (30, 1, 1, 1)):   # Die: sinks, keels over, neck lies flat
        R = M({'hips': [(Y, -80 * k3), (X, 6 * k2)], 'neck': [(X, -20 * k1 - 40 * k3)], 'neck2': [(X, 30 * k3)], 'head': [(X, 10 * k3), (Z, -8 * k3)]}, tailwave(0, 0, 0),
              legs(-20 * k3, -10 * k3, .5 * k2, .5 * k2))
        key(DIE, f, R, V((0, 0, -(H0 - LIE) * k3 - .04 * k2 * (1 - k3))))
def low():
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me2 = e.to_mesh(); z = min((e.matrix_world @ v.co).z for v in me2.vertices); e.to_mesh_clear(); return z


# ground: every keyed frame is moved up or down so its lowest point is on the ground (no feet through it, no floating;
# lying down after the fall included)
HB = rig.pose.bones['hips']
for act in (IDLE, WALK, ATK, HIT, DIE):
    rig.animation_data.action = act
    frs = sorted(KF[act.name])
    fix = {}
    for fr in frs:
        sc.frame_set(fr); fix[fr] = (HB.location.copy(), low())
    for fr, (loc, z) in fix.items():
        HB.location = loc + HM @ V((0, 0, -z)); HB.keyframe_insert('location', frame=fr)
rig.animation_data.action = None
for b in rig.pose.bones: b.rotation_quaternion = Q(); b.location = V()
ad = rig.animation_data
for act in (IDLE, WALK, ATK, HIT, DIE):
    t = ad.nla_tracks.new(); t.name = act.name; t.strips.new(act.name, 1, act); t.mute = True
for act in (IDLE, WALK, ATK, HIT, DIE):
    ad.action = act; zs = []
    for fr in range(1, int(act.frame_range[1]) + 1, 2):
        sc.frame_set(fr); zs.append(low())
    print('LOW', act.name, round(min(zs), 3), round(max(zs), 3))
ad.action = None
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + '/npc_%s_%s.glb' % (KEY, LEVEL), use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/npc_%s_%s.blend' % (KEY, LEVEL))
print('EXPORTED', KEY, LEVEL, sum(len(p.vertices) - 2 for p in ob.data.polygons))
