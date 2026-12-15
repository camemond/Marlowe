# Ammo holds: slingshot / wrist-rocket fork upright (14 Dec 2026, Cam: "When a player holds ammo + a slingshot or wrist
# rocket while standing it's held almost upside down. Turn the fork upright").
# Hold_slingshot and Hold_rocket hold the weapon fork up, but Hold_washers / Hold_nuts / Hold_bearings (weapon in the left
# hand + one piece of ammo in the right) still had an older left forearm and hand turn, which with today's grips points the
# fork down and back. This copies the left arm (shoulder.L, upper_arm.L, forearm.L, hand.L: rotation and scale) from the
# weapon's own hold into its ammo holds. The right arm and the ammo are untouched.
# Usage: python3 -I ammo_hold_fix.py <animations.blend> <out blend>
import bpy,sys
SRC,OUT=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC)
def fc(a):return {(f.data_path,f.array_index):f for L in a.layers for s in L.strips for cb in s.channelbags for f in cb.fcurves}
BONES=('shoulder.L','upper_arm.L','forearm.L','hand.L')
for src,dsts in(('Hold_slingshot',('Hold_washers','Hold_nuts')),('Hold_rocket',('Hold_bearings',))):
    S=fc(bpy.data.actions[src])
    for dn in dsts:
        D=fc(bpy.data.actions[dn]);n=0
        for (path,i),f in D.items():
            if any(path.startswith('pose.bones["%s"].'%b) for b in BONES) and (path,i) in S:
                v=S[(path,i)].evaluate(1)
                for kp in f.keyframe_points:
                    if abs(kp.co[1]-v)>1e-6:n+=1
                    kp.co[1]=v;kp.handle_left[1]=v;kp.handle_right[1]=v
                f.update()
        print(dn,'<-',src,'values changed',n)
bpy.ops.wm.save_as_mainfile(filepath=OUT);print('saved',OUT)
