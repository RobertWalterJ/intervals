import sys
from PIL import Image
out=sys.argv[1]; bgc=sys.argv[2]; fs=sys.argv[3:]
ims=[Image.open(f).convert('RGBA') for f in fs]
w=sum(i.width for i in ims);h=max(i.height for i in ims)
S=Image.new('RGBA',(w,h),bgc);x=0
for i in ims: S.alpha_composite(i,(x,0));x+=i.width
S.convert('RGB').save(out)
