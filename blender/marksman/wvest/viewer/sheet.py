import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; TOP=sys.argv[2] if len(sys.argv)>2 else 'longsleeve'
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
LVS=[('A_mid','A patchwork, 324 tris'),('A_lo','A patchwork, 200 tris'),('B_mid','B one hide, 324 tris'),('B_lo','B one hide, 200 tris')]
VW=[('front',[0,1.3,1.5],[0,1.2,0]),('3/4',[1.05,1.35,1.05],[0,1.2,0]),('back',[0,1.35,-1.5],[0,1.2,0]),('close front',[.25,1.35,.7],[0,1.22,0])]
W=H=400
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H}); pg.goto('file://'+__import__('os').path.abspath('index.html'))
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*len(VW),H*len(LVS)),'#1e2024');d=ImageDraw.Draw(A)
    for r,(lv,nm) in enumerate(LVS):
        for c,(vn,p,t) in enumerate(VW):
            pg.evaluate(f"window.__v.set('{TOP}','Relaxed',null,'on','{lv}')");pg.evaluate("window.__pause(true)")
            pg.evaluate(f"window.__cam({p},{t})");time.sleep(.3)
            A.paste(Image.open(io.BytesIO(pg.screenshot())),(c*W,r*H));d.text((c*W+6,r*H+4),f'{nm} · {vn}',fill='#fff',font=f)
    A.save(OUT);b.close()
