import json,sys
sys.path.insert(0,'/tmp/claude-0/s/724506715852/scratchpad/icons3d')
from style import Cd,C
from PIL import Image, ImageDraw
J=json.load(open(sys.argv[1]));src=sys.argv[2];out=sys.argv[3]
names={x[0]:x[1] for x in json.load(open('/tmp/claude-0/s/724506715852/scratchpad/items.json'))}
old=Image.open('/tmp/claude-0/s/724506715852/scratchpad/icons_now.png');idx={x[0]:i for i,x in enumerate(json.load(open('/tmp/claude-0/s/724506715852/scratchpad/items.json')))}
n=10;cw,ch=130,104;rows=(len(J)+n-1)//n
im=Image.new('RGBA',(n*cw+10,rows*ch+10),(62,53,41,255));d=ImageDraw.Draw(im)
for i,it in enumerate(J):
    x=10+(i%n)*cw;y=10+(i//n)*ch
    j=idx[it['id'] if it['id'] in idx else 'turtpet'];o=old.crop(((j%20)*40+4,(j//20)*40+4,(j%20)*40+36,(j//20)*40+36))
    im.alpha_composite(o,(x,y+20))
    d.rounded_rectangle((x+38,y,x+38+72,y+72),8,fill=(50,43,33))
    ic=(C if it.get('flat') else Cd)(Image.open(src+'/'+it['id']+'.png'));ic.save('icons64/'+it['id']+'.png')
    im.alpha_composite(ic,(x+42,y+4))
    t=names.get(it['id'],['Canal Snapper', 'Capshell', 'Puddler', 'Hoodlum', 'Glassback', 'Treadle', 'Lanternback', 'Flapjack', 'Gilly', 'Hardhat'][int(it['id'][4:])] if it['id'].startswith('pet_') else it['id'])[:18];w=d.textlength(t);d.text((x+74-w/2,y+76),t,fill=(225,215,195))
im.save(out)
