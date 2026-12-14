import time, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':480,'height':720}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/work/vest/view/index.html')
    for _ in range(80):
        if pg.evaluate('!!window.ready'):break
        time.sleep(.5)
    pg.add_style_tag(content='#bar,#hint{display:none}')
    cells=[(t,v,lv) for t in ('leather','puffer','denim') for lv in ('lo_old','lo') for v in ('back','side')]
    A=Image.new('RGB',(360*4,470*3),'#1e2024');d=ImageDraw.Draw(A)
    for n,(t,v,lv) in enumerate(cells):
        pg.evaluate(f"window.__v.set('{t}','Relaxed','{v}','on','{lv}')"); time.sleep(.5)
        im=Image.open(io.BytesIO(pg.screenshot(clip={'x':60,'y':0,'width':360,'height':470})))
        x,y=(n%4)*360,(n//4)*470;A.paste(im,(x,y));d.text((x+10,y+8),f"{t} {'before' if lv=='lo_old' else 'fixed'} {v}",fill='#e8e4dc',font=f)
    A.save('/home/claude/work/vest/Marlowe vest back fix.png');print('errors',errs);b.close()
