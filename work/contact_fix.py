# Before and after sheet for the joint-limit fixes: for each move the start and peak frames, old (left pair) and new (right pair).
import os,json
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); APP=os.path.dirname(HERE)+'/app'
NOTE=json.load(open(f'{HERE}/fix_notes.json'))
MV=[m for m in NOTE if os.path.exists(f'{HERE}/fix_{m}_peak.png')]
C=236; P=10; LH=40; f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',13); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',15)
rows=(len(MV)+1)//2; bw=4*C+3*4+P; W=P+2*(bw+P); H=P+30+rows*(C+LH+P)
im=Image.new('RGB',(W,H),'#15151A'); d=ImageDraw.Draw(im)
d.text((P,P),'Joint limit fixes, 640 px app copies. Each move: before start, before peak | after start, after peak',font=Fb,fill='#EEE')
for i,m in enumerate(MV):
    x=P+(i//rows)*(bw+P); y=P+30+(i%rows)*(C+LH+P)
    tiles=[f'{HERE}/before_fix/{m}_start.png',f'{HERE}/before_fix/{m}.webp',f'{HERE}/fix_{m}_start.png',f'{HERE}/fix_{m}_peak.png']
    for k,t in enumerate(tiles):
        im.paste(Image.open(t).convert('RGB').resize((C,C),Image.LANCZOS),(x+k*(C+4)+(P//2 if k>1 else 0),y))
    d.text((x,y+C+3),m,font=Fb,fill='#EEE'); d.text((x+len(m)*10+14,y+C+4),NOTE[m][0],font=f2,fill='#CCC'); d.text((x,y+C+21),NOTE[m][1],font=f2,fill='#9A9AA6')
im.save(f'{APP}/limits-fix-contact.jpg',quality=92); print(im.size,len(MV))
