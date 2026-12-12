import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image,ImageDraw,ImageFont
O=comp.OUT; C=400; P=24; LB=34
F=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',17); f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14)
W=P+5*(C+P); H=P+3*(LB+LB+C+P)
im=Image.new('RGB',(W,H),'#ECE8E1'); d=ImageDraw.Draw(im)
U=(0.2,0.0,0.8,0.6)
def row(y,title,items):
    d.text((P,y),title,font=F,fill='#222'); y+=LB
    for i,(fn,lab,bx) in enumerate(items):
        x=P+i*(C+P); d.text((x,y+6),lab,font=f2,fill='#444'); t=Image.open(f'{O}/{fn}.png').convert('RGB'); w=t.size[0]
        if bx: t=t.crop(tuple(int(w*q) for q in bx))
        im.paste(t.resize((C,C),Image.LANCZOS),(x,y+LB))
    return y+LB+C+P
y=row(P,'Kai build: v5 against v6',[('kai-reference-profile-v5','Profile: v5',U),('kai-reference-profile-v6','Profile: v6',U),('kai-reference-threeq-v5','Three-quarter: v5',U),('kai-reference-threeq-v6','Three-quarter: v6',U)])
y=row(y,'Down dog peak: v5 against v6, and the step back',[('downward_dog-plaster-light-v5','Peak: v5',None),('downward_dog-plaster-light-v6','Peak: v6',None),('downward_dog-plaster-dark-v6','Peak: v6 dark',None),('downward_dog-plaster-light-v6-start','Start: v6',None)])
y=row(y,'Side plank and tib raise, Kai v6',[('side_plank-plaster-light-v6-start','Side plank start: v6',None),('side_plank-plaster-light-v6','Side plank peak: v6',None),('side_plank-plaster-dark-v6-start','Side plank start: v6 dark',None),('tibialis_raise-plaster-light-v6','Tib raise peak: v6',None),('tibialis_raise-plaster-dark-v6','Tib raise peak: v6 dark',None)])
im.save(f'{O}/plaster-v6-contact.jpg',quality=90); print(im.size)
