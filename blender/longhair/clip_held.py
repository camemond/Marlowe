"""Long hair against what the hands hold: python3 -I clip_held.py <hair.pkl>   each held item over the frames of the actions it is used in."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clip_long as c, lbs
ACT = dict(bat=['Swing', 'Punch', 'Hold_bat'], pipe=['Swing', 'Punch', 'Hold_pipe'], rebar=['Swing', 'Punch', 'Hold_rebar'], wraps=['Punch', 'Kick', 'Hold_wraps', 'Walk', 'Jog'],
           bottle=['Throw', 'Hold_bottle'], brick=['Throw', 'Hold_brick'], rspike=['Throw', 'Hold_rspike'], tknife=['Throw', 'Hold_tknife'],
           slingshot=['Slingshot', 'Hold_slingshot', 'Hold_washers', 'Hold_nuts'], band_slingshot=['Slingshot'], pouch_slingshot=['Slingshot'], washers=['Slingshot', 'Hold_washers'], nuts=['Slingshot', 'Hold_nuts'],
           rocket=['Slingshot', 'Hold_rocket', 'Hold_bearings'], band_rocket=['Slingshot'], pouch_rocket=['Slingshot'], bearings=['Slingshot', 'Hold_bearings'],
           rod=['FishCastRod', 'FishWaitRod', 'Hold_rod'], spool=['FishCastLine', 'FishWaitLine', 'Hold_handline'], float=['FishCastRod', 'FishWaitRod', 'FishCastLine', 'FishWaitLine'],
           torch=['WeldStart', 'WeldLoop', 'Hold_torch'], hood=['WeldStart', 'WeldLoop'], pick=['PickStart', 'PickLoop', 'PickEnd'], tension=['PickStart', 'PickLoop', 'PickEnd'])
bad = []
for it, acts in ACT.items():
    n = 'Held_' + it
    if n not in lbs.OB: continue
    frs = [i for i, l in enumerate(lbs.LAB) if l.split(':')[0] in acts]
    r = c.test([], [(n, [], None)], frs)
    for k, (nf, npair, w, hv) in r.items(): bad.append('%s frames %d of %d worst %s' % (k, nf, len(frs), w[1]))
print('LONG HELD', c.H['name'], c.H.get('level'), 'none' if not bad else '; '.join(bad))
