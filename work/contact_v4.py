import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image,ImageDraw,ImageFont
O=comp.OUT; C=400; P=24; LB=34; HC=241
F=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',17); f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14)
ALL=[('split_squat','Split squat'),('tibialis_raise','Tib raise'),('downward_dog','Down dog'),('side_plank','Side plank'),('pigeon','Pigeon')]
hands=sorted(glob.glob(f'{O}/hands-v4/*.png')); hr=(len(hands)+7)//8
W=P+5*(C+P); H=P+LB+LB+C+P+LB+2*(C+P)+LB+LB+hr*(HC+LB)+P
im=Image.new('RGB',(W,H),'#ECE8E1'); d=ImageDraw.Draw(im)
def tile(p,x,y,c=C): im.paste(Image.open(p).convert('RGB').resize((c,c),Image.LANCZOS),(x,y))
y=P; d.text((P,y),'Ana standing reference: v3 (left) and v4 (right)',font=F,fill='#222'); y+=LB
for i,(nm,lab) in enumerate((('profile','Profile'),('threeq','Three-quarter'))):
    x=P+i*(2*(C+P)+C//2)
    d.text((x,y+6),lab+':  v3',font=f2,fill='#444'); d.text((x+C+P,y+6),lab+':  v4',font=f2,fill='#444')
    for j,vv in enumerate(('v3','v4')):
        t=Image.open(f'{O}/ana-reference-{nm}-{vv}.png').convert('RGB'); w=t.size[0]; t=t.crop((int(w*0.2),0,int(w*0.8),int(w*0.6))).resize((C,C),Image.LANCZOS); im.paste(t,(x+j*(C+P),y+LB))
y+=LB+C+P
d.text((P,y),'Plaster v4, all five at peak: warm light (top), warm dark (bottom)',font=F,fill='#222'); y+=LB
for r,st in enumerate(('light','dark')):
    for i,(mv,lab) in enumerate(ALL):
        tile(f'{O}/{mv}-plaster-{st}-v4.png',P+i*(C+P),y+r*(C+P))
        if r==1: d.text((P+i*(C+P),y+2*(C+P)-P+4),lab,font=f2,fill='#444')
y+=2*(C+P)+LB
d.text((P,y),'Hands, v4 close-ups (a = main camera side, b = second angle)',font=F,fill='#222'); y+=LB
for i,h in enumerate(hands):
    x=P+(i%8)*(HC+P); yy=y+(i//8)*(HC+LB)
    tile(h,x,yy,HC); d.text((x,yy+HC+3),os.path.basename(h)[:-4].replace('_',' '),font=f2,fill='#444')
im.save(f'{O}/plaster-v4-contact.jpg',quality=90); print(im.size)
