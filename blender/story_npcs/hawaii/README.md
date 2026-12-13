# Manny's Hawaiian shirt (13 Dec 2026, Cam approved: "Put Manny in")

Build (headless bpy, from the repo root; /tmp/hw and /tmp/hw2 are scratch):

    python3 -I blender/story_npcs/hawaii/tex_hawaii.py            # print -> /tmp/hw/hawaii_manny.png (copy kept in models/thrift_hawaii.png)
    python3 -I blender/story_npcs/hawaii/hawaii_shape.py models/story/fitted_crew_600_v3/bw_d1_600.blend /tmp/hw/shape.blend
    cd blender/story && NAME=collar CH=.026 CF=.018 CW=.046 SO=.006 FO=.0040 PT=.040 PX=.075 STR=2 TFO=.005 PR=10 NB=5 TH0=34 \
        python3 -I collar_add.py /tmp/hw/shape.blend /tmp/hw2
    cd ../story_npcs/hawaii && LW=.045 python3 -I hawaii_open.py /tmp/hw2/collar.blend /tmp/hw2/open.blend
    CDK=.72 python3 -I hawaii_finish.py /tmp/hw2/open.blend /tmp/hw/hawaii_manny.png "../../../models/Marlowe player hawaiian.blend"

Checks: `clip_check.py <models dir>` (no pants poke through, regular and heavy body).
Torso under the shirt: `blender/story/torso_add.py <models dir>` (joined into Head in the story parts blend), `torso_clip.py`.
