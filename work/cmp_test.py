import os,sys,json,numpy as np
os.environ['RAWA']='raw7a'
import treat_b1 as B1, treat_b2 as B
T=B.T; from PIL import Image
T.frames=lambda m:[100]; B.ns['frames']=T.frames
res={}; DS=['raw7a']+sys.argv[1:]
for d in DS:
    T.RAW=d; B.ns['RAW']=d; c,fs,full,info=T.treat('cat_cow'); im=T.down(full[-1],640); im.save(f'cmp_{d}.png'); res[d]=np.asarray(im,np.int32); print(d,info)
a=res['raw7a']
for d in DS[1:]:
    df=np.abs(res[d]-a).max(-1); print(d,'mean',round(float(df.mean()),3),'pixels over 12:',int((df>12).sum()),'over 40:',int((df>40).sum()),'of',df.size)
w=Image.new('RGB',(1920+0,640+400)); 
for i,d in enumerate(DS):
    im=Image.open(f'cmp_{d}.png'); w.paste(im,(i*640,0)); w.paste(im.crop((200,180,360,280)).resize((640,400),Image.NEAREST),(i*640,640))
w.save('cmp_test.png')
