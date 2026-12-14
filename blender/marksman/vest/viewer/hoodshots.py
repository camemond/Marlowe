import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
SH=[]
for m,ts in (('Relaxed',0),('Walk',.25),('Walk',.75),('Jog',.2),('Jog',.5)):
    for nm,p in (('back',[0,1.7,-.8]),('back L',[.5,1.7,-.6]),('back R',[-.5,1.7,-.6]),('side',[.8,1.55,0]),('top',[0,2.0,-.3])):
        SH.append((f'{m} {ts} {nm}',m,ts,p,[0,1.38,0]))
W=H=360; C=5
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H})
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*C,H*((len(SH)+C-1)//C)),'#1e2024');d=ImageDraw.Draw(A)
    for i,(nm,m,ts,p,tg) in enumerate(SH):
        pg.evaluate(f"window.__v.set('hooded','{m}',null,'on','mid')"); pg.evaluate("window.__pause(false)")
        time.sleep(.1); pg.evaluate(f"window.__seek({ts})"); pg.evaluate("window.__pause(true)")
        pg.evaluate(f"window.__cam({p},{tg})"); time.sleep(.3)
        im=Image.open(io.BytesIO(pg.screenshot())); x,y=(i%C)*W,(i//C)*H
        A.paste(im,(x,y));d.text((x+6,y+4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
