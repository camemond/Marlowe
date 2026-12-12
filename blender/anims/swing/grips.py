# Grip fixes (round 3, Claude's, not yet approved). Each is a matrix in the hand bone's unscaled frame.
def frame(xi,yi,zi):
    # columns: where the item's X, Y, Z axes go in the hand frame
    xi,yi,zi=V(xi).normalized(),V(yi).normalized(),V(zi).normalized()
    return Matrix((xi,yi,zi)).transposed()
def G(pos,R3):return Matrix.Translation(pos)@R3.to_4x4()
GP=V(tuple(float(x) for x in os.environ.get('GPOS','0,.05,-.012').split(',')))   # palm centre of the fist
# melee: handle across the palm, barrel out past the thumb (thumb side = -X), tipped a little toward the fingers
MA=V((-1,float(os.environ.get('MTILT','.35')),0)).normalized()
MP=V(tuple(float(x) for x in os.environ.get('MPOS','-.055,.09,-.03').split(',')))   # melee handle centre
# rod and torch: same palm grip, the hold pose turns the hand so the tip / nozzle points where it should
for k in('bat','pipe','rebar','rod','torch'):
    if k=='rod' and 'rod_tip' in GRIP:GRIP['rod_tip']=G(GP,frame(MA,V((0,0,1)).cross(MA),(0,0,1)))@GRIP['rod'].inverted()@GRIP['rod_tip']
    GRIP[k]=G(MP if k in('bat','pipe','rebar') else GP,frame(MA,V((0,0,1)).cross(MA),(0,0,1)))
# slingshot and wrist-rocket: handle (item Z) across the palm, fork out past the thumb, brace (item +Y) back along the wrist
SR=frame(V((0,-1,0)).cross(V((-1,0,0))),(0,-1,0),(-1,0,0))   # item Z -> -X, item Y -> -Y, item X -> Y x Z
# the wrist-rocket's brace and cuff are built around a forearm 3 cm below the grip (item z=-.03, along +Y): put that line on
# the hand bone's own line so the brace lies along his forearm
RP={'slingshot':GP,'rocket':V(tuple(float(x) for x in os.environ.get('RPOS','-.03,.045,0').split(',')))}
for k in('slingshot','rocket'):
    old=GRIP[k];new=G(RP[k],SR);rel=new@old.inverted()
    for n in(k,k+'_tip1',k+'_tip2',k+'_rest'):
        if n in GRIP:GRIP[n]=rel@GRIP[n]
