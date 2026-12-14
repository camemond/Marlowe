# picture sheet: gloves front / side / back / close-ups of the back of the hand and the palm, plus the bare hands. python3 sheet.py <out.png>
import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
SH=[('glove','Relaxed',[0,1.0,2.6],[0,.95,0],'Gloves · front'),('glove','Relaxed',[2.6,1.0,0],[0,.95,0],'side'),('glove','Relaxed',[0,1.0,-2.6],[0,.95,0],'back'),
    ('glove','Relaxed',[.95,.95,.0],[.27,.85,0],'close · back of hand, strap'),('glove','Relaxed',[-.1,.9,.55],[.27,.85,0],'close · front'),('bare','Relaxed',[.95,.95,.0],[.27,.85,0],'Bare hand (base) · same view')]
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
