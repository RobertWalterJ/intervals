# batch 3A contact sheet from the raw9q previews: coloured through the same treatment recipe (no encode), 5 frames in a row
import sys,os
os.environ['RAWA']='raw9q'
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import treat_b2 as B
T=B.T; HERE=T.HERE
def sheet(m,W=1000,big=False):
    c,fs,full,info=T.treat(m); outs=[T.down(x,320 if big else W//5) for x in full]
    n=len(outs); s=outs[0].size[0]; im=Image.new('RGB',(s*n,s+22),'#15151A'); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',13)
    for i,o in enumerate(outs): im.paste(o,(i*s,22)); d.text((i*s+4,3),f'{m} t={fs[i]/100:.2f}',font=f,fill='#EEE')
    return im
if __name__=='__main__':
    for m in sys.argv[1:]:
        sheet(m).save(f'{HERE}/batch3a/{m}_sheet.png'); sheet(m,big=True).save(f'{HERE}/raw9q/{m}_insp.png'); print('sheet',m)
