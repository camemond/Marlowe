"""p109: no hitches when Innolugu's fight changes phase (Cam: "look at the cave fight performance").
tests/cave_fight_probe.py found two one-off freezes (75-90 ms on a fast PC, 100-125 ms with the processor slowed like a phone):
the first rack shot (the rack's own material had never been drawn, so its shader compiled then) and the first copies (their
pieces and pictures were sent to the graphics chip the moment they appeared). p98's caveWarm compiled the fight's effects only.
Now caveWarm also compiles the rack (not Innolugu, whose hidden spare outfits would add 17 shaders; not the whole scene: town materials under the cave's lights made 32 needless
shaders and a 0.5 s pause), and once that is done draws one frame with those and its warm-up group (a copy, rocks, shots) not culled, so every piece and picture is already uploaded.
That frame is drawn on the screen's own canvas (a render target would compile other shaders: no tone mapping, linear output);
it looks the same as a normal frame, since the warm-up group sits 50 m under the floor.
python -X utf8 tests/patches_p109_cave_warm.py"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d-test', 'template.html')
s = open(P, encoding='utf8').read()
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r("""  W.position.set(0,-50,0);W.updateMatrixWorld(true);
  renderer.compileAsync(W,camera,scene).then(()=>{CW.ok=1;},e=>console.warn('cave warm',e));}""",
  """  W.position.set(0,-50,0);W.updateMatrixWorld(true);CW.W=W;
  Promise.all([renderer.compileAsync(W,camera,scene),renderer.compileAsync(CV.rack,camera,scene)]).then(()=>{CW.ok=1;CW.up=0;},e=>console.warn('cave warm',e));}
/* p109: once compiled, draw one frame with the rack, Innolugu and the warm-up group not culled, so their pieces and pictures are uploaded */
function caveUpload(){if(!CW.ok||CW.up||!UG.on)return;CW.up=1;const W=CW.W,fc=[];scene.add(W);
  for(const R of [W,CV.rack,CV.inno])if(R&&R!==1)R.traverse(o=>{if(o.isMesh||o.isLine||o.isPoints||o.isSprite){fc.push([o,o.frustumCulled,o.visible]);o.frustumCulled=false;if(R===W)o.visible=true;}});
  const t=performance.now();try{renderer.render(scene,camera);}catch(e){console.warn('cave upload',e);}finally{for(const [o,f,v] of fc){o.frustumCulled=f;o.visible=v;}scene.remove(W);}
  CW.ms=+(performance.now()-t).toFixed(1);}""")
r("function caveFrame(dt,now){copyLoad();caveWarm();", "function caveFrame(dt,now){copyLoad();caveWarm();caveUpload();")
open(P, 'w', encoding='utf8').write(s); print('p109 applied')
