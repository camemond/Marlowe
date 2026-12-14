# picture sheet: ripstop pants front / 3/4 / side / back / close, plus the base jeans for comparison. python3 sheet.py <out.png>
import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
SH=[('rip','Relaxed',[0,.8,2.6],[0,.6,0],'Ripstop pants · front'),('rip','Relaxed',[1.8,.85,1.8],[0,.6,0],'¾'),('rip','Relaxed',[2.6,.8,0],[0,.6,0],'side · cargo pocket'),
    ('rip','Relaxed',[0,.8,-2.6],[0,.6,0],'back'),('rip','Relaxed',[.95,.75,.35],[0,.62,0],'close · cargo pocket'),('jeans','Relaxed',[0,.8,2.6],[0,.6,0],'Jeans (base) · front')]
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
