import time, io, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; TOPS=sys.argv[2].split(','); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
LVS=[('A_hi','A knit 432'),('A_lo','A knit 192'),('B_hi','B rag 432'),('B_lo','B rag 192')]
VW=[('front',[0,1.6,.75],[0,1.56,0]),('3/4',[.55,1.62,.55],[0,1.56,0]),('side',[.75,1.6,0],[0,1.56,0]),('back',[0,1.62,-.75],[0,1.56,0])]
W=H=330
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H}); pg.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'index.html')))
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    rows=[(t,lv,nm) for t in TOPS for lv,nm in LVS]
    A=Image.new('RGB',(W*len(VW),H*len(rows)),'#1e2024');d=ImageDraw.Draw(A)
    for r,(t,lv,nm) in enumerate(rows):
        for c,(vn,p,tg) in enumerate(VW):
            pg.evaluate(f"window.__v.set('{t}','Relaxed',null,'on','{lv}')");pg.evaluate("window.__pause(true)")
            pg.evaluate(f"window.__cam({p},{tg})");time.sleep(.25)
            A.paste(Image.open(io.BytesIO(pg.screenshot())),(c*W,r*H));d.text((c*W+6,r*H+4),f'{nm} {t} {vn}',fill='#fff',font=f)
    A.save(OUT);b.close()
