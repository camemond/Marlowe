# picture sheet: jacket front / 3/4 / side / back / close, plus the base shirt front for comparison. python3 sheet.py <out.png>
import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
SH=[('jacket','Relaxed',[0,1.2,2.6],[0,1.1,0],'Canvas jacket · front'),('jacket','Relaxed',[1.8,1.25,1.8],[0,1.1,0],'¾'),('jacket','Relaxed',[2.6,1.2,0],[0,1.1,0],'side'),
    ('jacket','Relaxed',[0,1.2,-2.6],[0,1.1,0],'back'),('jacket','Relaxed',[.5,1.38,.75],[0,1.3,0],'close · zipper and collar'),('shirt','Relaxed',[0,1.2,2.6],[0,1.1,0],'Collared shirt (base) · front')]
W=H=440
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H});pg.goto('file://'+os.path.abspath('index.html'))
    for _ in range(120):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*3,H*2),'#1e2024');d=ImageDraw.Draw(A)
    for i,(s,m,p,t,nm) in enumerate(SH):
        pg.evaluate(f"window.__v.set('{s}','{m}')");pg.evaluate("window.__pause(true)");pg.evaluate(f"window.__cam({p},{t})");time.sleep(.4)
        A.paste(Image.open(io.BytesIO(pg.screenshot())),((i%3)*W,(i//3)*H));d.text(((i%3)*W+6,(i//3)*H+4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
