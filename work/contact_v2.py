import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image,ImageDraw,ImageFont
O=comp.OUT; C=400; P=24; LB=34
try: F=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',17); f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',15)
except Exception: F=f2=ImageFont.load_default()
BA=[('downward_dog','Down dog',''),('pigeon','Pigeon','-start'),('pigeon','Pigeon fold',''),('tibialis_raise','Tib raise','')]
ALL=[('split_squat','Split squat'),('tibialis_raise','Tib raise'),('downward_dog','Down dog'),('side_plank','Side plank'),('pigeon','Pigeon')]
W=P+5*(C+P); rows=[]
H=P+ (LB+ (LB+C+P)*2) + (LB+ (C+P)*2 +LB)+P
im=Image.new('RGB',(W,H),'#ECE8E1'); d=ImageDraw.Draw(im)
def tile(p,x,y):
    t=Image.open(p).convert('RGB').resize((C,C),Image.LANCZOS); im.paste(t,(x,y))
y=P; d.text((P,y),'Before (v1, left) and after (v2, right)',font=F,fill='#222'); y+=LB
pairs=[]
for mv,lab,sf in BA: pairs.append((f'{O}/{mv}-mono-warm-light{sf}.png',f'{O}/{mv}-plaster-light-v2{sf}.png',lab))
PW=(W-3*P)//2
for i,(a,b,lab) in enumerate(pairs):
    x=P+(i%2)*(PW+P); yy=y+(i//2)*(LB+C+P)
    d.text((x,yy+6),lab+':  v1',font=f2,fill='#444'); d.text((x+C+P,yy+6),lab+':  v2',font=f2,fill='#444')
    tile(a,x,yy+LB); tile(b,x+C+P,yy+LB)
y+=2*(LB+C+P)
d.text((P,y),'Plaster v2, all five at peak: warm light (top), warm dark (bottom)',font=F,fill='#222'); y+=LB
for r,st in enumerate(('light','dark')):
    for i,(mv,lab) in enumerate(ALL):
        tile(f'{O}/{mv}-plaster-{st}-v2.png',P+i*(C+P),y+r*(C+P))
        if r==1: d.text((P+i*(C+P),y+2*(C+P)-P+4),lab,font=f2,fill='#444')
im.save(f'{O}/plaster-v2-contact.jpg',quality=90); print(im.size)
