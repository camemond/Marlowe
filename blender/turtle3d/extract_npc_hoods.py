"""Cut the hoods out of the game's NPC hoodies for the Hoodlum turtle (17 Dec 2026): python3 -I extract_npc_hoods.py (writes npc_hoods.json here)."""
import bpy,json,bmesh
out={}
def grab(f,name,keep,key,ratio=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath='/home/user/marlowe/3d-test/enemies/npc_%s.glb'%f)
    o=bpy.data.objects[name]
    # rest pose: drop armature so we read the bind shape
    for m in list(o.modifiers): o.modifiers.remove(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    kill=[fa for fa in bm.faces if not keep(fa.calc_center_median())]
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
    for r in ([None] if ratio is None else [None]+list(ratio)):
        b2=bm.copy()
        if r:
            me=bpy.data.meshes.new('t'); b2.to_mesh(me); ob=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(ob)
            d=ob.modifiers.new('d','DECIMATE'); d.ratio=r
            dg=bpy.context.evaluated_depsgraph_get(); b2=bmesh.new(); b2.from_mesh(ob.evaluated_get(dg).to_mesh())
        bmesh.ops.triangulate(b2,faces=b2.faces[:])
        b2.verts.index_update()
        out[key+('' if not r else '_low' if r==ratio[0] else '_lowest')]=dict(v=[list(v.co) for v in b2.verts],f=[[v.index for v in fa.verts]+[fa.material_index] for fa in b2.faces],m=[m.name for m in o.data.materials])
        print(key,r,len(b2.faces))
grab('punk','Hood_up',lambda c:True,'up',(.55,.3))
grab('scrap','Top_scrap',lambda c:c.z>1.40 and c.y>.05 and abs(c.x)<.14,'down',(.6,.6))
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'npc_hoods.json'),'w'))
