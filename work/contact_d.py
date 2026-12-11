import os,json
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); APP=os.path.dirname(HERE)+'/app'
C=400; P=14; f=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',16)
ms=[('happy_baby','b2'),('cat_cow','b1'),('dead_bug','b2')]; ms=[m for m in ms if os.path.exists(f'{HERE}/{m[1]}_{m[0]}_peak.png')]
im=Image.new('RGB',(P+4*(C+P),P+26+2*(C+P)+24),'#15151A'); d=ImageDraw.Draw(im)
d.text((P,P),'Batch 2 fixes: peak (upper) and start (lower); right column, each happy_baby hand on its foot at 4x',font=Fb,fill='#EEE'); y=P+26
for i,(m,pf) in enumerate(ms):
    x=P+i*(C+P); im.paste(Image.open(f'{HERE}/{pf}_{m}_peak.png').resize((C,C),Image.LANCZOS),(x,y)); im.paste(Image.open(f'{HERE}/{pf}_{m}_start.png').resize((C,C),Image.LANCZOS),(x,y+C+P))
    d.text((x,y+2*(C+P)+2),m,font=f,fill='#CCC')
pk=Image.open(f'{HERE}/b2_happy_baby_peak.png'); x=P+3*(C+P)
for j,(x0,y0,lab) in enumerate(((130,80,"near hand on the foot"),(505,185,"far hand on the foot"))):
    im.paste(pk.crop((x0,y0,x0+100,y0+100)).resize((C,C),Image.NEAREST),(x,y+j*(C+P)))
    d.text((x+6,y+j*(C+P)+6),lab+', 4x',font=f,fill='#222')
im.save(f'{APP}/batch2d-contact.jpg',quality=93); print(im.size)
