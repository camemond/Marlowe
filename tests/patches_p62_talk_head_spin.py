"""p62 (17 Dec 2026, Cam: "the talking heads in game their necks and heads are twisting around 360 degrees. fix it").
Since p52 the portrait multiplied option B's nod/turn/tilt into the head bone every frame, trusting mixer.update(0) to reset the
head to the Relaxed pose first. three.js's PropertyMixer only writes a value back when it differs from the last one written, and a
paused clip at time 0 never changes, so after the first frame the head was no longer reset and the small rotations piled up until
the head and neck spun round. Now the head's Relaxed rotation is kept once (P.hq) and copied back before each frame's nod."""
P = '3d-test/template.html'; h = open(P, encoding='utf-8').read()
a = "P.mx.update(0);   /* Relaxed, first frame; then option B's nod, turn and tilt on the head bone */\n"
assert h.count(a) == 1
h = h.replace(a, "if(!P.hq){P.mx.update(0);P.hq=P.head.quaternion.clone();}P.head.quaternion.copy(P.hq);   /* Relaxed, first frame, kept (p62: the mixer does not write it again); then option B's nod, turn and tilt on the head bone */\n")
open(P, 'w', encoding='utf-8').write(h); print('p62 ok')
