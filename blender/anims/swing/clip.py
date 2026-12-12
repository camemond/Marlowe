# Clipping check (Claude's): every frame of the Swing and the bat/pipe/rebar holds.
#  1. weapon mesh against every body face except the right hand that holds it
#  2. right arm (upper arm, forearm, hand faces) against torso, head, legs, shoes and the left arm
# Faces are sorted by the bone that moves most of their vertices. Arm faces that touch the torso through shared
# vertices (the shoulder seam) and faces on the shoulder joint itself are left out, since they are joined, not clipping.
from mathutils.bvhtree import BVHTree
ARM={'upper_arm.R','forearm.R','hand.R'};JOINT={'shoulder.R'}
BODYMESH=['Top_hoodie','Bottom_jeans','Hands','Head','Shoes','Hair_buzz']
def dom_bones(o,me):
    names={g.index:g.name for g in o.vertex_groups};out=[]
    for v in me.vertices:
        best=max(((g.weight,names[g.group]) for g in v.groups),default=(0,None));out.append(best[1])
    return out
MESHN=[]
def body_faces():
    MESHN.clear()
    dg=bpy.context.evaluated_depsgraph_get();V_,F_,TAG,KEY=[],[],[],[]
    for n in BODYMESH:
        o=bpy.data.objects.get(n)
        if not o:continue
        oe=o.evaluated_get(dg);me=oe.to_mesh();M=oe.matrix_world;db=dom_bones(o,o.data);b0=len(V_)
        V_+=[M@v.co for v in me.vertices]
        for p in me.polygons:
            vs=list(p.vertices);bs=[db[i] for i in vs];b=max(set(bs),key=bs.count)
            F_.append([b0+i for i in vs]);TAG.append(b);MESHN.append(n);KEY.append(frozenset((n,i) for i in vs))
        oe.to_mesh_clear()
    return V_,F_,TAG,KEY
def weapon_faces(it):
    o=HELDO[it];me=o.data;M=unscaled(rig.matrix_world@rig.pose.bones[o['bone']].matrix)@GRIP[it]
    return [M@v.co for v in me.vertices],[list(p.vertices) for p in me.polygons]
def check(label,it):
    bpy.context.view_layer.update()
    V_,F_,TAG,KEY=body_faces()
    hits={'weapon':set(),'arm':set()}
    # weapon vs body (not the holding hand)
    wv,wf=weapon_faces(it);B=BVHTree.FromPolygons(wv,wf)
    keep=[i for i,t in enumerate(TAG) if t!='hand.R']
    TB=BVHTree.FromPolygons(V_,[F_[i] for i in keep])
    for a,b in B.overlap(TB):hits['weapon'].add(TAG[keep[b]]+(('@'+MESHN[keep[b]]+' x%.3f'%HELDO[it].data.vertices[wf[a][0]].co.x) if os.environ.get('CLIPV') else ''))
    # arm vs body
    ai=[i for i,t in enumerate(TAG) if t in ARM];bi=[i for i,t in enumerate(TAG) if t not in ARM and t not in JOINT]
    TA=BVHTree.FromPolygons(V_,[F_[i] for i in ai]);TB2=BVHTree.FromPolygons(V_,[F_[i] for i in bi])
    for a,b in TA.overlap(TB2):
        fa,fb=ai[a],bi[b]
        if KEY[fa]&KEY[fb]:continue          # joined at a seam
        if {TAG[fa],TAG[fb]}<= {'forearm.R','hand.R'}:continue
        hits['arm'].add(TAG[fa]+'~'+TAG[fb]+(('@'+MESHN[fa]+'/'+MESHN[fb]) if os.environ.get('CLIPV') else ''))
    return hits
def run_clip(items):
    bad=0
    for it in items:
        rig.animation_data.action=ACTS['Swing']
        for f4 in ([] if os.environ.get('HOLDONLY') else range(4,KEYS[-1][0]*4+1)):
            fr=f4/4;sc.frame_set(int(fr),subframe=fr-int(fr));h=check(fr,it)
            if h['weapon'] or h['arm']:bad+=1;print('CLIP',it,'swing frame',fr,'weapon->',sorted(h['weapon']),'arm->',sorted(h['arm']))
        rig.animation_data.action=ACTS['Hold_'+it];sc.frame_set(1);h=check(1,it)
        if h['weapon'] or h['arm']:bad+=1;print('CLIP',it,'hold','weapon->',sorted(h['weapon']),'arm->',sorted(h['arm']))
    print('CLIPTOTAL',bad,'checked',len(items),'weapons x',(KEYS[-1][0]*4-3),'swing samples + hold')
