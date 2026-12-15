# Armpit / raised-arm check on the Marlowe 3D viewer page (blender/viewer3d): serve index.html + player.txt (base64 of 3d-test/player.glb) on a local port,
# then: URL=http://localhost:PORT/index.html python3 sweep.py <tops, comma separated; +cjacket / +jacket for the jackets> <out.json>   (NOPIT=1 = old behaviour, WHO=1 lists the body faces seen)
import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL=os.environ.get('URL','http://localhost:8767/index.html'); TOPS=sys.argv[1].split(','); OUT=sys.argv[2]
ACTS=[('punch',''),('kick',''),('swing','bat'),('throw','bottle'),('sling','sling_w'),('sling','rocket_b'),('fish','rod'),('fishline','line'),('weld','torch'),('pick','pins'),('die','')]
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(viewport={'width':200,'height':200});await pg.goto(URL);await pg.wait_for_function('window.ready===true',timeout=180000)
        await pg.add_style_tag(content='#side,#bar,#views{display:none!important}#app{display:block!important}#main{position:fixed!important;inset:0}');await pg.evaluate('dispatchEvent(new Event("resize"))')
        await pg.evaluate('window.__freeze=1;window.__nopit=%s'%os.environ.get('NOPIT','0'));res={}
        for T in TOPS:
            body=T[1:] if T.startswith('+') else '';top='longsleeve' if body else T
            await pg.evaluate('([tp,bd])=>window.__set({top:tp,body:bd,hair:"",beard:"",hat:"",head:"",legq:"",hands:"",act:"stand",item:""},0,null)',[top,body])
            await pg.evaluate('window.__mark(%s)'%('.30' if T in('tee','tank','hawaii') else '.46'))
            tot=0;shots=0;WHO={}
            for act,item in ACTS:
                r=await pg.evaluate('([a,i])=>window.__sweep({act:a,item:i,who:1},2)',[act,item]);shots+=r['shots']
                for k,v in r['who'].items():WHO[k]=WHO.get(k,0)+v
                if r['out']:
                    worst=max(r['out'],key=lambda x:x[3]);n=sum(x[3] for x in r['out']);tot+=n
                    res.setdefault(T,{})[act+' '+item]=r['out'];print(T,act,item,'views with skin',len(r['out']),'of',r['shots'],'worst',worst,flush=True)
            print('==',T,'shots',shots,'total px',tot,flush=True)
            if os.environ.get('WHO'):print('   seen points:',sorted(WHO.items(),key=lambda kv:-kv[1])[:14])
        json.dump(res,open(OUT,'w'));await b.close()
asyncio.run(m())
