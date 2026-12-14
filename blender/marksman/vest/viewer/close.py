import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
LV, OUT = sys.argv[1], sys.argv[2]
TOPS = sys.argv[3].split(',')
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
# (name, mode, time s, camera, target)
import os
SH=[('back strap','Relaxed',0,[.35,1.62,-.75],[0.08,1.38,0]),('front strap','Relaxed',0,[.35,1.62,.75],[0.08,1.38,0]),('back','Relaxed',0,[0,1.5,-1.1],[0,1.25,0]),
    ('walk back strap','Walk',.25,[.35,1.62,-.75],[0.08,1.38,0]),('jog front strap','Jog',.2,[.35,1.62,.75],[0.08,1.38,0])] if os.environ.get('STRAPS') else [('front-side','Relaxed',0,[.75,1.45,-.95],[0.05,1.25,0]),('side','Relaxed',0,[1.3,1.4,0],[0,1.25,0]),('back-side','Relaxed',0,[.75,1.45,.95],[0.05,1.25,0]),
    ('jog side','Jog',.2,[1.3,1.4,0],[0,1.2,0]),('jog back','Jog',.2,[.6,1.5,1.2],[0,1.2,0])]
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':420,'height':420}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    W=H=420
    A=Image.new('RGB',(W*len(SH),H*len(TOPS)),'#1e2024');d=ImageDraw.Draw(A)
    for r,t in enumerate(TOPS):
        for c,(nm,m,ts,p,tg) in enumerate(SH):
            pg.evaluate(f"window.__v.set('{t}','{m}',null,'on','{LV}')"); pg.evaluate("window.__pause(false)")
            time.sleep(.15); pg.evaluate(f"window.__seek({ts})"); pg.evaluate("window.__pause(true)")
            pg.evaluate(f"window.__cam({p},{tg})"); time.sleep(.35)
            im=Image.open(io.BytesIO(pg.screenshot()))
            A.paste(im,(c*W,r*H));d.text((c*W+6,r*H+4),f'{t} {nm}',fill='#ffffff',font=f)
    A.save(OUT);print('errors',errs);b.close()
