import time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
TOPS=['longsleeve','plain','collared','tee','flannel','track','hooded','bomber','leather','varsity','puffer','denim']
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
def grab(pg,t,m,v,lv):
    pg.evaluate(f"window.__v.set('{t}','{m}','{v}','on','{lv}')"); time.sleep(.5)
    im=Image.open(__import__('io').BytesIO(pg.screenshot(clip={'x':60,'y':0,'width':360,'height':470}))); return im
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':480,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    A=Image.new('RGB',(360*6,470*2),'#1e2024');d=ImageDraw.Draw(A)
    for i,t in enumerate(TOPS):
        im=grab(pg,t,'Relaxed','three','hi');A.paste(im,((i%6)*360,(i//6)*470));d.text(((i%6)*360+10,(i//6)*470+8),t,fill='#e8e4dc',font=f)
    A.save('/home/claude/work/vest/sheet_tops.png')
    B=Image.new('RGB',(360*6,470*2),'#1e2024');d=ImageDraw.Draw(B)
    for r,(t,v) in enumerate([('longsleeve','front'),('puffer','back')]):
        for c,lv in enumerate(['hi','mid','lo']):
            im=grab(pg,t,'Relaxed',v,lv);B.paste(im,(c*360,r*470));d.text((c*360+10,r*470+8),f'{t} {lv}',fill='#e8e4dc',font=f)
            im=grab(pg,t,'Jog','three',lv);B.paste(im,((c+3)*360,r*470));d.text(((c+3)*360+10,r*470+8),f'{t} {lv} jog',fill='#e8e4dc',font=f)
    B.save('/home/claude/work/vest/sheet_levels.png'); print('errors',errs); b.close()
