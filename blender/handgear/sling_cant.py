# Slingshot / wrist-rocket shot: cant the weapon (14 Dec 2026, Cam: "Rotate slingshot and wrist rocket upright 45 degrees").
# In the Slingshot action the left hand held the slingshot (and the wrist-rocket, same action) lying flat, fork out to the
# side. This turns the left forearm about its own length by DEG degrees while the hand is up in the aim, so the hand and
# what it holds roll toward upright; nothing else moves (the hand stays where it was, the grips and the holds are untouched).
# The turn fades in as the hand rises from the hold (hand height Z0..Z1) and out as it comes back down.
# Usage: python3 -I sling_cant.py <animations.blend> <out blend>   (env DEG, default -80 = fork tips up, nearly upright; Z0 1.05, Z1 1.22)
# Run once on the action as it was before (re-running adds another DEG).
import bpy,sys,math,os
from mathutils import Quaternion
SRC,OUT=sys.argv[-2],sys.argv[-1];DEG=float(os.environ.get('DEG','-80'));Z0=float(os.environ.get('Z0','1.05'));Z1=float(os.environ.get('Z1','1.22'))
bpy.ops.wm.open_mainfile(filepath=SRC)
rig=bpy.data.objects['Marlowe_rig'];act=bpy.data.actions['Slingshot'];sc=bpy.context.scene
fcs=[f for L in act.layers for s in L.strips for cb in s.channelbags for f in cb.fcurves if f.data_path=='pose.bones["forearm.L"].rotation_quaternion']
fcs.sort(key=lambda f:f.array_index);assert len(fcs)==4
rig.animation_data.action=act;f0,f1=int(act.frame_range[0]),int(act.frame_range[1]);new={}
for fr in range(f0,f1+1):
    sc.frame_set(fr);bpy.context.view_layer.update()
    z=(rig.matrix_world@rig.pose.bones['hand.L'].matrix).translation.z
    t=min(1,max(0,(z-Z0)/(Z1-Z0)));w=t*t*(3-2*t)
    q=Quaternion([f.evaluate(fr) for f in fcs])
    new[fr]=q@Quaternion((0,1,0),math.radians(DEG*w))
    if fr%4==1:print('frame',fr,'hand z',round(z,3),'turn',round(DEG*w,1))
for fr,q in new.items():
    for i,f in enumerate(fcs):
        kp=f.keyframe_points.insert(fr,q[i]);kp.interpolation='LINEAR'
for f in fcs:f.update()
rig.animation_data.action=None
bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved',OUT)
