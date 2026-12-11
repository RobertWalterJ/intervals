import sys,glob,re,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image
move,st=sys.argv[1],sys.argv[2]
fs=sorted(int(re.search(r'-f(\d+)\.png$',f).group(1)) for f in glob.glob(f'{comp.HERE}/raw/{move}-{st}-f*.png'))
ims=[comp.comp(move,st,'f',f).resize((400,400)) for f in fs[::2]]
S=Image.new('RGB',(400*len(ims),400))
for i,im in enumerate(ims): S.paste(im,(i*400,0))
S.save(f'{comp.HERE}/s_{move}_{st}.png')
