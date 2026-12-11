import sys,glob
from PIL import Image
import numpy as np
mvs=sys.argv[2:]; tag=sys.argv[1]; rows=[]
for m in mvs:
    fs=sorted(glob.glob(f'raw8q/{m}-claylight-{tag}*.png'))
    if not fs: continue
    row=Image.new('RGB',(400*len(fs),400),(150,150,160))
    for i,f in enumerate(fs):
        a=Image.open(f).convert('RGBA').resize((400,400)); mk=np.asarray(Image.open(f.replace('claylight','mask')).convert('RGB').resize((400,400)),float)[...,0:1]/255
        b=np.asarray(a,float); b[...,:3]=b[...,:3]*(1-0.6*mk)+np.array([255,40,140])*0.6*mk; a=Image.fromarray(b.astype(np.uint8),'RGBA')
        row.paste(a,(i*400,0),a)
    rows.append(row)
W=max(r.size[0] for r in rows); im=Image.new('RGB',(W,400*len(rows)))
for i,r in enumerate(rows): im.paste(r,(0,i*400))
im.save('view7.jpg',quality=88)
