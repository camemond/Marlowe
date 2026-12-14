# picture sheet for the level-20 pieces: full outfit, head close-ups of both masks (over the full beard + crop hair look, which the
# mask hides), both vests, the double-knee pants. python3 sheet.py <out.png>
import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
F=[0,1.1,2.9];T=[0,.95,0];HF=[0,1.66,.62];HT=[0,1.63,0];H3=[.44,1.68,.44]
SH=[('longsleeve','dk','mid','hi',F,T,'Full outfit · front'),('longsleeve','dk','mid','hi',[2.05,1.1,2.05],T,'¾'),('longsleeve','dk','mid','hi',[0,1.1,-2.9],T,'back'),('longsleeve','dk','mid','hi',[2.9,1.1,0],T,'side'),
    ('longsleeve','dk','off','hi',HF,HT,'Mask 568 · front'),('longsleeve','dk','off','hi',H3,HT,'Mask 568 · ¾'),('longsleeve','dk','off','lo',H3,HT,'Mask 252 · ¾'),('hooded','dk','off','hi',[-.62,1.62,0],HT,'Mask 568 · side, over the hoodie'),
    ('collared','jeans','mid','off',[0,1.25,1.6],[0,1.2,0],'Vest 324 · on the collared'),('collared','jeans','lo','off',[0,1.25,1.6],[0,1.2,0],'Vest 200 · on the collared'),('puffer','jeans','mid','off',[0,1.25,-1.6],[0,1.2,0],'Vest 324 · back, on the puffer'),('longsleeve','dk','off','off',[.8,.6,1.4],[0,.5,0],'Double-knee pants · close')]
W=H=400
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H});pg.goto('file://'+os.path.abspath('index.html'))
    for _ in range(160):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*4,H*3),'#1e2024');d=ImageDraw.Draw(A)
    for i,(t,p,v,k,c,tg,nm) in enumerate(SH):
        pg.evaluate(f"window.__v.set('{t}','Relaxed','{p}','{v}','{k}')");pg.evaluate("window.__pause(true)");pg.evaluate(f"window.__cam({c},{tg})");time.sleep(.4)
        A.paste(Image.open(io.BytesIO(pg.screenshot())),((i%4)*W,(i//4)*H));d.text(((i%4)*W+6,(i//4)*H+4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
