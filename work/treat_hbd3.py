import os,sys,json
os.environ['RAWA']='rawhbs3'
import treat_b1 as B1, treat_b2 as B
T=B.T
T.frames=lambda m:[244,744]; B.ns['frames']=T.frames; B.FIXN.pop('happy_baby',None)
c,fs,full,info=T.treat('happy_baby'); ims=[T.down(x,640) for x in full]
ims[0].save('hbd3_244.png'); ims[1].save('hbd3_744.png'); print(info)
