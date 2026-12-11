import os,sys
os.environ['RAWA']=sys.argv[1] if len(sys.argv)>1 else 'raw9hb'
import treat_b1 as B1, treat_b2 as B
T=B.T
T.frames=lambda m:[244]; B.ns['frames']=T.frames; B.FIXN.pop('happy_baby',None)
c,fs,full,info=T.treat('happy_baby'); im=T.down(full[0],640)
im.save(sys.argv[2] if len(sys.argv)>2 else '../app/happy_baby-side-draft2.png'); print(info)
