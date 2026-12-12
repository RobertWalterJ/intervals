import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image,ImageDraw,ImageFont
O=comp.OUT; C=400; P=24; LB=34; HC=241
F=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',17); f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14)
ALL=[('split_squat','Split squat'),('tibialis_raise','Tib raise'),('downward_dog','Down dog'),('side_plank','Side plank'),('pigeon','Pigeon')]
hands=sorted(h for h in glob.glob(f'{O}/hands-v5/*.png') if ('pigeon' in h and 'start' in h) or 'side_plank-left' in h); hr=(len(hands)+7)//8
W=P+5*(C+P); H=P+LB+LB+C+P+LB+2*(C+P)+LB+LB+hr*(HC+LB)+P
im=Image.new('RGB',(W,H),'#ECE8E1'); d=ImageDraw.Draw(im)
def tile(p,x,y,c=C): im.paste(Image.open(p).convert('RGB').resize((c,c),Image.LANCZOS),(x,y))
y=P; d.text((P,y),'Standing references',font=F,fill='#222'); y+=LB
U=(0.2,0.0,0.8,0.6)
for i,(fn,lab,bx) in enumerate((('ana-reference-threeq-v4','Ana three-quarter: v4',U),('ana-reference-threeq-v5','Ana three-quarter: v5',U),('ana-reference-profile-v5','Ana profile: v5',U),('kai-reference-profile-v5','Kai profile: v5',U),('kai-reference-threeq-v5','Kai three-quarter: v5',U))):
    x=P+i*(C+P); d.text((x,y+6),lab,font=f2,fill='#444')
    t=Image.open(f'{O}/{fn}.png').convert('RGB'); w=t.size[0]; t=t.crop(tuple(int(w*q) for q in bx)).resize((C,C),Image.LANCZOS); im.paste(t,(x,y+LB))
y+=LB+C+P
d.text((P,y),'Plaster v5, all five at peak: warm light (top), warm dark (bottom)',font=F,fill='#222'); y+=LB
for r,st in enumerate(('light','dark')):
    for i,(mv,lab) in enumerate(ALL):
        tile(f'{O}/{mv}-plaster-{st}-v5.png',P+i*(C+P),y+r*(C+P))
        if r==1: d.text((P+i*(C+P),y+2*(C+P)-P+4),lab,font=f2,fill='#444')
y+=2*(C+P)+LB
d.text((P,y),'Pigeon start hands and side plank hip hand, v5 close-ups (a = main camera side, b = second angle)',font=F,fill='#222'); y+=LB
for i,h in enumerate(hands):
    x=P+(i%8)*(HC+P); yy=y+(i//8)*(HC+LB)
    tile(h,x,yy,HC); d.text((x,yy+HC+3),os.path.basename(h)[:-4].replace('_',' '),font=f2,fill='#444')
im.save(f'{O}/plaster-v5-contact.jpg',quality=90); print(im.size)
