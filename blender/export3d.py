"""Marlowe - one glb for the in-game 3D test: the final player and every 3D item on one rig (11 Dec 2026).

Body: Hands, Top_hoodie (the plain sweatshirt), Shoes + Relaxed/Walk/Jog from "Marlowe player rigged.blend";
      Head, Face, every Hair_*/Beard_* style and every thrift top (Top_<key> + Skin_<key>) from
      "Marlowe player story parts.blend" (12 Dec 2026, Cam: today's approved story pieces replace the old thrift clothes,
      heads and hairstyles; built by blender/story/game_parts.py). Bottom_jeans (13 Dec 2026, Cam picked the new 512-triangle
      thrift Jeans) comes from "Marlowe player thrift pants.blend" (blender/thrift_pants/build_jeans.py with LO=1), and
      Bottom_ripped (13 Dec 2026, Cam approved the straight-fit Ripped jeans) from "Marlowe player thrift ripped jeans.blend" (build_ripped.py),
      Bottom_cargo (13 Dec 2026, Cam approved the baggy Cargo pants) from "Marlowe player thrift cargo pants.blend" (build_cargo.py),
      Bottom_track (13 Dec 2026, Cam approved the Track pants) from "Marlowe player thrift track pants.blend" (build_track.py),
      Bottom_chinos (13 Dec 2026, Cam approved the Chinos) from "Marlowe player thrift chinos.blend" (build_chinos.py),
      and Bottom_shorts (13 Dec 2026, Cam approved the baggy Shorts; they carry the bare lower legs in 'skin') from
      "Marlowe player thrift shorts.blend" (build_shorts.py). Hat_snap (13 Dec 2026, Cam approved the thrift Snapback) from
      "Marlowe player thrift snapback.blend" (blender/thrift_hats/build_snapback.py), with a Hat_snap shape key on every Hair_*
      and Scalp_snap_<cut> patches (blender/thrift_hats/cap_hair.py). Hat_beanie (13 Dec 2026, Cam approved the cuffed Beanie with
      the 12 mm cuff) from "Marlowe player thrift beanie.blend" (build_beanie.py), the same way (key Hat_beanie, Scalp_beanie_<cut>). Hat_bucket (13 Dec 2026, Cam approved v4) from
      "Marlowe player thrift bucket.blend" (build_bucket.py), the same way (key Hat_bucket, Scalp_bucket_<cut>). Hat_mail (13 Dec 2026, Cam approved the NPC mail carrier cap for Ray)
      from "Marlowe player mail cap.blend" (build_mailcap.py), the same way as the Snapback (key Hat_mail, Scalp_mail_<cut>). The base blend's own Head, Face, jeans, Hair_* and Beard_*
      are left out (the enemy builds in blender/npcs still read them from that blend),
      plus Punch, Throw, fishing, welding, lockpicking, the death fall (Die), Kick, Slingshot, the melee Swing and the Hold_<item>
      idle holds from "Marlowe player animations.blend".
Items (hidden or shown by the page from the player's equipment):
  brass set, motorcycle helmet, cardboard/tin/aluminium/steel tiers, Marksmanship pants, canvas jacket,
  neck gaiter, Marksman's gloves.
Held items (12 Dec 2026, Cam approved all 19): Held_* from "Marlowe held items.blend" (made by held_items.py). Each rigid one is
  parented to its hand or head bone at the grip it has in the approved key pose; the page shows them by equipment and action.
Usage: python -I export3d.py out.glb   (reads the model blends in ../models)
"""
import bpy, sys, os
OUT = sys.argv[1]
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, "Marlowe player rigged.blend"))
RIG = bpy.data.objects["Marlowe_rig"]
# Cam's approved actions (12 Dec 2026, all FINAL): keyed by the scripts punch/throw/fish/weld/pick/death/kick/slingshot final.py on this same rig
# and saved together in "Marlowe player animations.blend". Copied in unchanged and added after Relaxed/Walk/Jog as NLA tracks.
ACTIONS = ["Punch", "Throw", "FishCastRod", "FishWaitRod", "FishCastLine", "FishWaitLine",
           "WeldStart", "WeldLoop", "PickStart", "PickLoop", "PickEnd", "Die", "Kick", "Slingshot", "SitStart", "SitLoop", "SitEnd", "WorkLoop", "PickUp", "DigLoop", "RummageLoop", "CookLoop", "SewLoop", "LowerLoop", "RetortLoop", "HammerLoop",
           # 12 Dec 2026, Cam approved: the one-handed melee swing (bat, pipe, rebar) and an idle hold for every held item
           # (blender/anims/swing/swing.py, saved into the same blend)
           "Swing"] + ["Hold_" + k for k in ("bat", "pipe", "rebar", "wraps", "slingshot", "rocket", "washers", "nuts", "bearings",
                                             "bottle", "brick", "rspike", "tknife", "rod", "handline", "float", "torch", "hood", "bpins")] + [
           # 17 Dec 2026, Cam picked B: the compound bow shot and hold (blender/anims/bow.py, bow in the right hand, string in the left)
           "BowShot", "Hold_bow"]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player animations.blend"), link=False) as (src, dst):
    missing = [n for n in ACTIONS if n not in src.actions]
    assert not missing, missing
    dst.actions = ACTIONS
for act in dst.actions:
    tr = RIG.animation_data.nla_tracks.new(); tr.name = act.name; tr.strips.new(act.name, 1, act)
# today's approved story pieces replace the base's old head, jeans, haircuts and facial hair (12 Dec 2026)
for o in list(bpy.data.objects):
    if o.type == "MESH" and (o.name in ("Head", "Face", "Bottom_jeans") or o.name.startswith(("Hair_", "Beard_"))):
        bpy.data.objects.remove(o)
PARTS = []
with bpy.data.libraries.load(os.path.join(M, "Marlowe player story parts.blend"), link=False) as (src, dst):
    # 13 Dec 2026, Cam picked the new 512-triangle thrift Jeans: Bottom_jeans now comes from the thrift pants blend
    dst.objects = [n for n in src.objects if n not in ("Marlowe_rig", "Bottom_jeans")]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift pants.blend"), link=False) as (src, dst2):
    dst2.objects = ["Bottom_jeans"]
# 13 Dec 2026, Cam approved the straight-fit thrift Ripped jeans (blender/thrift_pants/build_ripped.py): own mesh, shown for legs 'ripped'
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift ripped jeans.blend"), link=False) as (src, dst3):
    dst3.objects = ["Bottom_ripped"]
# 13 Dec 2026, Cam approved the baggy thrift Cargo pants (blender/thrift_pants/build_cargo.py): own mesh, shown for legs 'cargo'
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift cargo pants.blend"), link=False) as (src, dst4):
    dst4.objects = ["Bottom_cargo"]
# 13 Dec 2026, Cam approved the thrift Track pants (blender/thrift_pants/build_track.py): own mesh, shown for legs 'trackp'
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift track pants.blend"), link=False) as (src, dst5):
    dst5.objects = ["Bottom_track"]
# 13 Dec 2026, Cam approved the thrift Chinos (blender/thrift_pants/build_chinos.py): own mesh, shown for legs 'chinos'
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift chinos.blend"), link=False) as (src, dst6):
    dst6.objects = ["Bottom_chinos"]
# 13 Dec 2026, Cam approved the thrift Shorts (blender/thrift_pants/build_shorts.py): own mesh with bare lower legs, shown for legs 'shorts'
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift shorts.blend"), link=False) as (src, dst7):
    dst7.objects = ["Bottom_shorts"]
# 13 Dec 2026, Cam: "Put Manny in" in his Hawaiian shirt (blender/story_npcs/hawaii/: boxy short sleeves, top two buttons undone,
# baked teal print, not tinted). Top_hawaii + Skin_hawaii, shown for top 'hawaii' (NPC-only for now).
with bpy.data.libraries.load(os.path.join(M, "Marlowe player hawaiian.blend"), link=False) as (src, dst8):
    dst8.objects = ["Top_hawaii", "Skin_hawaii"]
for o in list(dst.objects) + list(dst2.objects) + list(dst3.objects) + list(dst4.objects) + list(dst5.objects) + list(dst6.objects) + list(dst7.objects) + list(dst8.objects):
    if o.type != "MESH": bpy.data.objects.remove(o); continue
    bpy.context.scene.collection.objects.link(o)
    o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    # 'skin.001' and the like -> the base's own material, so the page's colour slots (skin, jeans, hoodie...) find them
    for i, m in enumerate(o.data.materials):
        if o.name == "Bottom_jeans" and m and m.name.split(".")[0] == "jeans":  # the new Jeans keep their own textured 'jeans'
            if m.name != "jeans":
                bpy.data.materials["jeans"].name = "jeans_old"; m.name = "jeans"
            continue
        if m and "." in m.name and m.name.split(".")[0] in bpy.data.materials:
            o.data.materials[i] = bpy.data.materials[m.name.split(".")[0]]
    o.hide_render = False; o.hide_viewport = False; o.hide_set(False)
    PARTS.append(o)
# long hair (15 Dec 2026, Cam picked shoulder length 274, swept back 270, ponytail 252, bun 228, dreads 604; blender/longhair/):
# Hair_shoulder/_swept/_pony/_bun/_dreads from "Marlowe player long hair.blend", already carrying Fit_<top>, Vest, Carrier and Hat_<hat> keys
import json as _json
# 16 Dec 2026: Mr. Wen's own haircut Hair_wen (186 tris, blender/story_npcs/wen/build_wenhair.py; gets the hat keys below like the short cuts)
# and the long beard Beard_long (278 tris, rigid, its own Fit_<top> keys; blender/story_npcs/beard/build_longbeard.py), both Cam's picks
_LH = []
# 16 Dec 2026, Cam: fringes (bangs) on the shoulder-length, ponytail and swept-back cuts, three styles each (straight, side-swept, curtain;
# blender/story_npcs/fringe/build_fringe.py, +48 tris on each cut; they carry the cut's own keys and fold away under hats)
for _f, _pre in (("Marlowe player long hair.blend", "Hair_"), ("Marlowe player fringe hair.blend", "Hair_"), ("Marlowe player wen hair.blend", "Hair_"), ("Marlowe player long beard.blend", "Beard_")):
    with bpy.data.libraries.load(os.path.join(M, _f), link=False) as (src, dstL):
        dstL.objects = [n for n in src.objects if n.startswith(_pre)]
    _LH += dstL.objects
for o in _LH:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for md in o.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    for i, m in enumerate(o.data.materials):
        if m and "." in m.name and m.name.split(".")[0] in bpy.data.materials: o.data.materials[i] = bpy.data.materials[m.name.split(".")[0]]
    PARTS.append(o)
def gone_points(o, key):
    """long hair keeps its own list of points pressed under the scalp by each hat (for the hair-coloured scalp patch)"""
    if ("gone_" + key) in o.keys(): return [o.data.vertices[i].co.copy() for i in _json.loads(o["gone_" + key])]
    return removed_points(o, key)
# Heavy body for NPCs (13 Dec 2026, Manny): a shape key 'Heavy' with Manny's belly field (blender/story/fatten.py) on what he wears;
# the page turns it on for an NPC look with heavy:1. Head/hands/shoes stay as they are (the torso under the shirt stays inside it).
import math as _m
from mathutils import Vector as _V
def _g(d2, s): return _m.exp(-d2 / (2 * s * s))
def _cl(x, a=0, b=1): return max(a, min(b, x))
def _sm(x): x = _cl(x); return x * x * (3 - 2 * x)
def _body(co):
    x, y, z = co; k = _g(x * x * .5 + (z - 1.08) ** 2, .14) * (1 - _sm((abs(x) - .26) / .06))
    if y < .03: y -= .1 * k * _cl((.03 - y) / .12)
    x *= 1 + .16 * k; y *= 1 + .06 * k
    return _V((x, y, z))
for o in [o for o in PARTS if o.name in ("Top_hawaii", "Skin_hawaii", "Bottom_jeans")]:
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    kb = o.shape_key_add(name="Heavy", from_mix=False); mw = o.matrix_world; mi = mw.inverted()
    for v, d in zip(o.data.vertices, kb.data): d.co = mi @ _body(mw @ v.co)
    print("heavy key", o.name)
# 13 Dec 2026, Cam approved the thrift Snapback (blender/thrift_hats/build_snapback.py, 274 tris), shown for hat 'snap'.
# Cam: "Only remove hair where the hat touches" -> each Hair_* gets a shape key Hat_snap that pulls in only the hair poking
# through the cap; and "turn the players skin the color of their hair" where hair is removed -> Scalp_snap_<cut>, a thin
# copy of the head's faces there in material 'hair' (blender/thrift_hats/cap_hair.py).
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift snapback.blend"), link=False) as (src, dsth):
    dsth.objects = ["Hat_snap"]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift beanie.blend"), link=False) as (src, dstb):
    dstb.objects = ["Hat_beanie"]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player thrift bucket.blend"), link=False) as (src, dstk):
    dstk.objects = ["Hat_bucket"]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player mail cap.blend"), link=False) as (src, dstm):
    dstm.objects = ["Hat_mail"]
# 16 Dec 2026, Cam picked the 88-tri tall chef's hat, 24 cm: Lin the cook's (blender/story_npcs/cook/build_cookcap.py), cut over her own Hair_shoulder
with bpy.data.libraries.load(os.path.join(M, "Marlowe player cook hat.blend"), link=False) as (src, dstc):
    dstc.objects = ["Hat_cook"]
# 16 Dec 2026, Cam: "Yes backwards cap. Let's allow players to wear it too": the Snapback turned round (build_snapback.py ... back), Sal's hat
with bpy.data.libraries.load(os.path.join(M, "Marlowe player backwards cap.blend"), link=False) as (src, dstbk):
    dstbk.objects = ["Hat_back"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thrift_hats", "cap_hair.py")).read())
from mathutils.bvhtree import BVHTree as _BVH
_hd = [o for o in PARTS if o.name == "Head"][0]
THD = _BVH.FromPolygons([v.co.copy() for v in _hd.data.vertices], [list(p.vertices) for p in _hd.data.polygons])
# 16 Dec 2026: the bandana (item, folded headband, 72 tris) and the bandana head wrap (hat, 102 tris)
dstbn = []
for _f, _n in (("Marlowe player bandana.blend", "Hat_bandana"), ("Marlowe player bandana wrap.blend", "Hat_bandwrap")):
    with bpy.data.libraries.load(os.path.join(M, _f), link=False) as (src, _d):
        _d.objects = [_n]
    dstbn += _d.objects
for h in list(dsth.objects) + list(dstb.objects) + list(dstk.objects) + list(dstm.objects) + list(dstc.objects) + list(dstbk.objects) + dstbn:
    bpy.context.scene.collection.objects.link(h); h.parent = RIG; h.matrix_parent_inverse.identity()
    for md in h.modifiers:
        if md.type == "ARMATURE": md.object = RIG
    PARTS.append(h)
    T = hat_bvh(h, h.name == "Hat_back", h.name in ("Hat_snap", "Hat_mail"))  # the beanie and bucket hat have no bill: all of it counts; the backwards cap's bill lies over the nape hair, so it counts too
    for o in [o for o in PARTS if o.name.startswith("Hair_")]:
        if not (o.data.shape_keys and h.name in o.data.shape_keys.key_blocks):  # long hair has its own hat keys
            cut_key(o, T, THD, h.name)
            press_clear(o, h.name, h, THD)  # 16 Dec: hair faces that still cut the hat between their pulled-in corners (afro through the beanie, nape hair through the backwards cap's bill)
        sp = scalp_patch(_hd, gone_points(o, h.name) + sunk_points(o, h.name, THD), THD, "Scalp_" + h.name[4:] + "_" + o.name[5:], hair=o, that=T)
        if sp:
            sp.parent = RIG; sp.modifiers.new("Armature", "ARMATURE").object = RIG
            if "hair" in bpy.data.materials: sp.data.materials[0] = bpy.data.materials["hair"]
            PARTS.append(sp)
        print("hat", h.name, o.name, "patch", sp.name if sp else None)
SRC = {
    "Marlowe player brass set.blend": ["Brass_plated_helmet", "Brass_plate_carrier", "Brass_leg_guards", "Brass_knuckles"],
    "Marlowe player moto helmet.blend": ["Motorcycle_helmet"],
    # 17 Dec 2026, Cam picked titanium B (heat-tinted, lighter blue) and the visor + cage helmet (blender/titanium/ti_game.py)
    "Marlowe player titanium set.blend": ["Titanium_plated_helmet", "Titanium_plate_carrier", "Titanium_leg_guards"],
    "Marlowe player armor tiers.blend": [f"{t}_{p}" for t in ("Cardboard", "Tin", "Aluminium", "Steel")
                                         for p in ("plate_carrier", "leg_guards", "plated_helmet") if not (t == "Cardboard" and p == "plated_helmet")],
    "Marlowe player padded pants.blend": ["Pants_padded"],  # 14 Dec 2026: the loose straight-leg padded pants (382 tris) on the base jeans
    # 14 Dec 2026, Cam approved the level-20 pieces: double-knee work pants = the base jeans with a tan canvas double-knee texture
    "Marlowe player double-knee pants.blend": ["Pants_dk"],
    # 14 Dec 2026, Cam approved: Ripstop utility pants = the base jeans unchanged with a grey ripstop texture and painted cargo pockets
    "Marlowe player ripstop pants.blend": ["Pants_ripstop"],
    # 14 Dec 2026, Cam picked the field cargo (design A) at the lower triangle count: Marksmanship Cargo pants on the new base
    "Marlowe player marksman cargo.blend": ["Pants_cargo"],
    "Marlowe player canvas jacket.blend": ["Top_canvas_jacket"],
    # 16 Dec 2026, Cam picked the 793-tri blazer: the collared shirt's shape (body on Fit_collared), for Ruth, Ellis and the thrift store
    "Marlowe player blazer.blend": ["Top_blazer"],
    "Marlowe player field jacket.blend": ["Top_field"],   # 16 Dec 2026, Cam picked 866 tris; the collared shirt's shape

    # 14 Dec 2026, Cam approved: Marksman's gloves = the slim hands unchanged in brown stitched leather (replaces the old gloves)
    "Marlowe player marksman gloves.blend": ["Gloves_marksman"],
    # 14 Dec 2026, Cam picked design B (rag wrap) at 192 tris: the neck gaiter on the new head/body, with a Fit_<top> key per thrift top
    "Marlowe player neck gaiter.blend": ["Neck_gaiter"],
    # leather vest = the approved base vest (324 tris) with the stitched leather texture, Fit_<top> keys
    "Marlowe player leather vest.blend": ["Vest_leather"],
    # 14 Dec 2026, Cam picked design B at 200 tris: the worn leather vest on the base vest, with a Fit_<top> key per thrift top
    "Marlowe player worn leather vest.blend": ["Vest_worn"],
    "Marlowe player padded jacket.blend": ["Top_padded_jacket"],
    # 17 Dec 2026, Cam picked the level-40 coyote set (blender/marksman/coyote): shooting jacket B (the padded jacket's track shape,
    # elbow-fixed), brush pants B 298, laced arm guard C 310 (hands + a left-forearm bracer with Fit_<top> and Fit_shooting_jacket keys),
    # trapper cap B 160 (leather crown, fur flaps; rigid on the head bone, hides hair like the ski mask)
    "Marlowe player coyote jacket.blend": ["Top_coyote_jacket"],
    "Marlowe player coyote pants.blend": ["Pants_coyote"],
    "Marlowe player coyote arm guard.blend": ["Gloves_coyote"],
    "Marlowe player coyote cap.blend": ["Cap_coyote"],
    # ski mask = new knit balaclava on the bare head (252 tris), Fit_<top> keys; hair and beards are hidden while worn
    "Marlowe player ski mask knit.blend": ["Ski_mask"],
    # 15 Dec 2026, Cam picked the rope chain + gold coin at 318 tris: Manny's chain, under his Hawaiian shirt on the heavy body (Manny only)
    "Marlowe player manny chain.blend": ["Chain_gold"],
    # 15 Dec 2026, Cam picked the 160-tri version: Dale's Kwik Stop visor (teal, baked logo patch; open top, no hair key)
    "Marlowe player dale visor.blend": ["Hat_visor"],
    # 15 Dec 2026, Cam approved the work boots and picked the 308-tri version (flat top with a curve up the ankle) for looks with shoes:'boots'
    "Marlowe player work boots.blend": ["Boots_work"],
    # 16 Dec 2026, Cam picked the 194-tri high-tops (2D shoes 'hightops')
    "Marlowe player high-tops.blend": ["Boots_hitop"],
    # 16 Dec 2026, Cam picked the 204 slides, rebuilt seamless at the ankle (200 tris; 2D shoes 'slides'; carries the bare foot)
    "Marlowe player slides.blend": ["Boots_slide"],
    "Marlowe player work gloves.blend": ["Gloves_work"],   # 16 Dec 2026, item `gloves`
    "Marlowe player sunglasses.blend": ["Shades"],   # 16 Dec 2026, Cam picked the 98 with ear hooks (114 tris)
    "Marlowe player chain.blend": ["Chain_neck"],   # 16 Dec 2026, Cam picked 144 tris; worn over the top, Fit_<top> keys

}
items = []
for f, names in SRC.items():
    with bpy.data.libraries.load(os.path.join(M, f), link=False) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
        missing = [n for n in names if n not in src.objects]
        assert not missing, (f, missing)
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        o.parent = RIG; o.matrix_parent_inverse.identity()
        for md in o.modifiers:
            if md.type == "ARMATURE": md.object = RIG
        o.hide_render = False; o.hide_viewport = False; o.hide_set(False)
        items.append(o)
print("old jeans material users:", [x.name for x in bpy.data.objects if x.type == "MESH" and any(mm and mm.name.startswith("jeans_old") for mm in x.data.materials)])
# drop the rig copies that came along with the items
for o in list(bpy.data.objects):
    if o.type == "ARMATURE" and o is not RIG:
        bpy.data.objects.remove(o)
# held items: rigid ones go on their bone at the stored grip (in the bone's unscaled rest frame), the wraps are skinned
from mathutils import Matrix
held = []
with bpy.data.libraries.load(os.path.join(M, "Marlowe held items.blend"), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("Held_")]
RIG.data.pose_position = "REST"; bpy.context.view_layer.update()
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    if "bone" in o:
        g = list(o["grip"]); loc = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
        l, r, _ = (RIG.matrix_world @ RIG.data.bones[o["bone"]].matrix_local).decompose()
        o.parent = RIG; o.parent_type = "BONE"; o.parent_bone = o["bone"]; bpy.context.view_layer.update()
        o.matrix_world = Matrix.Translation(l) @ r.to_matrix().to_4x4() @ loc
    else:
        mw = o.matrix_world.copy(); o.parent = RIG; o.matrix_parent_inverse.identity(); o.matrix_world = mw
        for md in o.modifiers:
            if md.type == "ARMATURE": md.object = RIG
    o.hide_render = False; o.hide_viewport = False; o.hide_set(False)
    held.append(o)
    if "grip_weld" in o:
        # 15 Dec 2026 (Cam: "go ahead"): the torch has its own grip while welding, nozzle down on the seam as the weld was keyed;
        # the standing hold keeps the approved grip. An empty the page swaps to during WeldStart/WeldLoop.
        g = list(o["grip_weld"]); loc = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
        e = bpy.data.objects.new(o.name + "_weld", None); bpy.context.scene.collection.objects.link(e)
        e.parent = RIG; e.parent_type = "BONE"; e.parent_bone = o["bone"]; bpy.context.view_layer.update()
        e.matrix_world = Matrix.Translation(l) @ r.to_matrix().to_4x4() @ loc
        held.append(e)
    if "grip_punch" in o:
        # bat/pipe/rebar: an empty at the old grip; the page eases the weapon to it during the Punch (block with a weapon)
        g = list(o["grip_punch"]); loc = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
        e = bpy.data.objects.new(o.name + "_punch", None); bpy.context.scene.collection.objects.link(e)
        e.parent = RIG; e.parent_type = "BONE"; e.parent_bone = o["bone"]; bpy.context.view_layer.update()
        e.matrix_world = Matrix.Translation(l) @ r.to_matrix().to_4x4() @ loc
        held.append(e)
bpy.context.view_layer.update(); RIG.data.pose_position = "POSE"
for o in list(bpy.data.objects):
    if o.type == "ARMATURE" and o is not RIG:
        bpy.data.objects.remove(o)
items += held
# 15 Dec 2026 (Cam): the hood's shell hinges up on top of the head and drops onto the face on the nod. hood_hinge.py adds the
# pivot parts (knobs moved off the head, struts, arms) before the hair is fitted; hood_split.py splits the shell off after it
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handgear", "hood_hinge.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handgear", "hood_fit.py")).read())  # welding hood over the hair (15 Dec 2026)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handgear", "hood_split.py")).read())
items.append(bpy.data.objects["Hood_shell"])
for o in [o for o in PARTS if o.name.startswith("Hair_") and "gone_Hat_visor" in o.keys()]:  # the visor has no crown, but its band presses long hair flat
    sp = scalp_patch(_hd, gone_points(o, "Hat_visor") + sunk_points(o, "Hat_visor", THD), THD, "Scalp_visor_" + o.name[5:], hair=o)
    if sp:
        sp.parent = RIG; sp.modifiers.new("Armature", "ARMATURE").object = RIG
        if "hair" in bpy.data.materials: sp.data.materials[0] = bpy.data.materials["hair"]
        PARTS.append(sp)
# 16 Dec 2026, Cam picked the fuller female body ("B"): shape key Female on the body, hands, gloves and every top and pants
# (blender/story_npcs/female/female_field.py; the page turns it on for looks with fem:1 and makes them a little shorter).
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story_npcs", "female", "female_field.py")).read())
for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name in ("Head", "Hands") or o.name.startswith(("Top_", "Bottom_", "Pants_", "Gloves_"))) and o.name != "Top_hoodie"]:
    if not o.data.shape_keys: o.shape_key_add(name="Basis")
    _bs = o.data.shape_keys.key_blocks[0]; _mw = o.matrix_world; _mi = _mw.inverted()
    _kb = o.shape_key_add(name="Female", from_mix=False)
    for _v, _d in zip(_bs.data, _kb.data): _d.co = _mi @ female(_mw @ _v.co, 1.)
# 18 Dec 2026, Cam: skin showed through the coyote jacket in the bow draw: body key Coy_back (worn on top of Fit_track with that jacket)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marksman", "coyote", "coy_back_key.py")).read())
# 17 Dec 2026, Cam picked talking face B: shape keys Talk (mouth opens; head and facial hair) and Blink (eyes) for the dialogue portrait
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story", "talk_keys.py")).read())
# 17 Dec 2026: haircuts, scalp patches, beards and hats take the weights of the skin under them (they were rigid on the head bone)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story", "skin_follow.py")).read())
BODY = [bpy.data.objects[n] for n in ("Hands", "Top_hoodie", "Shoes")]
# the story parts: head, face, jeans, every haircut, facial hair and thrift top (the page shows the ones in your look)
BODY += PARTS
for o in bpy.data.objects: o.select_set(False)
for o in BODY + items + [RIG]:
    o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = RIG
bpy.context.scene.render.fps = 24
tris = 0
for o in items:
    if o.type != "MESH": continue
    o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
print("items", len(items), "tris", tris, [o.name for o in items])
print("tracks", [t.name for t in RIG.animation_data.nla_tracks] if RIG.animation_data else None)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_animations=True, export_animation_mode="NLA_TRACKS")
print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB")
