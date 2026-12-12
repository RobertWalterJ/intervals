import sys,os
os.environ['RAWA']='raw9q'
from PIL import Image
import treat_b2 as B
T=B.T
# usage: zoom9.py move frameindex [crop x0 y0 x1 y1 as fractions]
m=sys.argv[1]; i=int(sys.argv[2]); c,fs,full,info=T.treat(m)
im=T.down(full[i],800)
if len(sys.argv)>3:
    x0,y0,x1,y1=[float(v) for v in sys.argv[3:7]]; im=T.down(full[i],1600).crop((int(x0*1600),int(y0*1600),int(x1*1600),int(y1*1600)))
im.save(f'raw9q/{m}_zoom.png'); print(im.size)
