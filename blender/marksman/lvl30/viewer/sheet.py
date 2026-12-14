# picture sheet for the level-30 pieces. python3 sheet.py <out.png>
import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
F=[0,1.1,2.9];T=[0,.95,0];Q=[2.05,1.1,2.05];C=[0,1.3,1.5];CT=[0,1.25,0]
SH=[('800','512',F,T,'Jacket 794 + pants 512 · front'),('800','512',Q,T,'¾'),('800','512',[0,1.1,-2.9],T,'back'),('800','512',[2.9,1.1,0],T,'side'),
    ('800','512',C,CT,'Jacket 794 · chest'),('600','512',C,CT,'Jacket 583 · chest'),('450','512',C,CT,'Jacket 428 · chest'),('800','512',[.15,1.48,.6],[0,1.42,0],'Jacket 794 · open zip and collar'),
    ('800','512',[.8,.6,1.4],[0,.5,0],'Pants 512 · close'),('800','384',[.8,.6,1.4],[0,.5,0],'Pants 382 · close'),('800','512',[1.3,.7,-1.0],[0,.6,0],'Pants 512 · back'),('450','384',Q,T,'Lowest: jacket 428 + pants 382')]
W=H=400
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H});pg.goto('file://'+os.path.abspath('index.html'))
    for _ in range(160):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*4,H*3),'#1e2024');d=ImageDraw.Draw(A)
    for i,(j,p,c,tg,nm) in enumerate(SH):
        pg.evaluate(f"window.__v.set('track','Relaxed','{p}','{j}')");pg.evaluate("window.__pause(true)");pg.evaluate(f"window.__cam({c},{tg})");time.sleep(.4)
        A.paste(Image.open(io.BytesIO(pg.screenshot())),((i%4)*W,(i//4)*H));d.text(((i%4)*W+6,(i//4)*H+4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
