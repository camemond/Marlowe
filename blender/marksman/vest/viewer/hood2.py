import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
SH=[('back','Relaxed',0,'on',[0,1.55,-.55]),('back see','Relaxed',0,'see',[0,1.55,-.55]),('back L','Relaxed',0,'on',[.35,1.6,-.45]),('back R','Relaxed',0,'on',[-.35,1.6,-.45]),
    ('jog back','Jog',.2,'on',[0,1.55,-.55]),('jog L','Jog',.2,'on',[.35,1.6,-.45]),('walk R','Walk',.75,'on',[-.35,1.6,-.45]),('side','Relaxed',0,'on',[.5,1.5,-.1])]
W=H=480; C=4
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H})
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*C,H*((len(SH)+C-1)//C)),'#1e2024');d=ImageDraw.Draw(A)
    for i,(nm,m,ts,vm,p) in enumerate(SH):
        pg.evaluate(f"window.__v.set('hooded','{m}',null,'{vm}','mid')"); pg.evaluate("window.__pause(false)")
        time.sleep(.1); pg.evaluate(f"window.__seek({ts})"); pg.evaluate("window.__pause(true)")
        pg.evaluate(f"window.__cam({p},[0,1.36,0])"); time.sleep(.3)
        im=Image.open(io.BytesIO(pg.screenshot())); x,y=(i%C)*W,(i//C)*H
        A.paste(im,(x,y));d.text((x+6,y+4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
