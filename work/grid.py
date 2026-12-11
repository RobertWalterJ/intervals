import sys
from PIL import Image
out,bgc,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGBA') for f in fs]; w,h=ims[0].size; rows=(len(ims)+cols-1)//cols
S=Image.new('RGBA',(w*cols,h*rows),bgc)
for i,im in enumerate(ims): S.alpha_composite(im,((i%cols)*w,(i//cols)*h))
S.convert('RGB').save(out)
