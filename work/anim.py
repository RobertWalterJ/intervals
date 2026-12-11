# Builds stills and animated WebP loops for direction E from the composited frames.
import sys,os,glob,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image
HERE=comp.HERE; OUT=comp.OUT
HOLD={'split_squat':(500,650),'tibialis_raise':(450,700),'downward_dog':(700,1700),'side_plank':(600,1800),'pigeon':(1300,1700)}
STEP={'split_squat':95,'tibialis_raise':75,'downward_dog':120,'side_plank':110,'pigeon':135}
sizes={}
sp=f'{HERE}/sizes.json'
if os.path.exists(sp): sizes=json.load(open(sp))
def build(ims,move,stem,key):
    ims[-1].save(f'{OUT}/{stem}.png',optimize=True)
    ims[0].save(f'{OUT}/{stem}-start.png',optimize=True)
    n=len(ims); order=list(range(n))+list(range(n-2,0,-1))
    h0,h1=HOLD[move]; dur=[STEP[move]]*len(order); dur[0]=h0; dur[n-1]=h1
    seq=[ims[i] for i in order]; p=f'{OUT}/{stem}.webp'
    seq[0].save(p,save_all=True,append_images=seq[1:],duration=dur,loop=0,quality=80,method=6)
    sizes[key]=os.path.getsize(p); print(p,os.path.getsize(p)//1024,'KB',n,'frames')
for move in sys.argv[1:]:
    for st in ('light','dark'):
        fs=sorted(int(re.search(r'-f(\d+)\.png$',f).group(1)) for f in glob.glob(f'{HERE}/raw/{move}-{st}-f*.png'))
        if len(fs)>=2: build([comp.comp(move,st,'f',f).convert('RGB') for f in fs],move,f'{move}-{st}',f'{move} e {st}')
        fs=sorted(int(re.search(r'-f(\d+)\.png$',f).group(1)) for f in glob.glob(f'{HERE}/raw/{move}-clay{st}-f*.png'))
        if len(fs)>=2:
            for tn in ('warm','tint'): build([comp.mono(move,st,'f',f,tn).convert('RGB') for f in fs],move,f'{move}-mono-{tn}-{st}',f'{move} em-{tn} {st}')
json.dump(sizes,open(sp,'w'))
