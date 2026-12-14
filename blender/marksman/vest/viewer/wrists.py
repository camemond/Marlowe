import time, io, sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
# relaxed pose: hands hang at the sides, about x +-0.25? aim near hips
SH=[('left wrist front','Relaxed',0,[.55,1.0,.45],[.22,.95,0]),('left wrist back','Relaxed',0,[.55,1.0,-.45],[.22,.95,0]),
    ('right wrist front','Relaxed',0,[-.55,1.0,.45],[-.22,.95,0]),('right wrist back','Relaxed',0,[-.55,1.0,-.45],[-.22,.95,0])]
W=H=420; C=4
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':W,'height':H})
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(W*C,H),'#1e2024');d=ImageDraw.Draw(A)
    for i,(nm,m,ts,p,tg) in enumerate(SH):
        pg.evaluate(f"window.__v.set('tee','{m}',null,'off','mid')"); pg.evaluate("window.__pause(false)")
        time.sleep(.1); pg.evaluate(f"window.__seek({ts})"); pg.evaluate("window.__pause(true)")
        pg.evaluate(f"window.__cam({p},{tg})"); time.sleep(.3)
        im=Image.open(io.BytesIO(pg.screenshot())); A.paste(im,(i*W,0));d.text((i*W+6,4),nm,fill='#fff',font=f)
    A.save(OUT);b.close()
