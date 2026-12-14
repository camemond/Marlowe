import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
LV, OUT, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
TOPS=['longsleeve','plain','collared','tee','flannel','track','hooded','bomber','leather','varsity','puffer','denim']
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':480,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    views=['three','back'] if MODE=='Relaxed' else ['three','back']
    W,H=300,330
    A=Image.new('RGB',(W*len(TOPS),H*len(views)),'#1e2024');d=ImageDraw.Draw(A)
    for c,t in enumerate(TOPS):
        for r,v in enumerate(views):
            pg.evaluate(f"window.__v.set('{t}','{MODE}','close','on','{LV}')")
            if v=='back': pg.evaluate("window.__v.set(null,null,'back')")
            if MODE!='Relaxed': time.sleep(.35)
            else: time.sleep(.3)
            if v=='back':
                pg.evaluate("(()=>{})()")
            im=Image.open(io.BytesIO(pg.screenshot(clip={'x':90,'y':110,'width':W,'height':H})))
            A.paste(im,(c*W,r*H));d.text((c*W+6,r*H+4),f'{t} {v}',fill='#e8e4dc',font=f)
    A.save(OUT);print('errors',errs);b.close()
