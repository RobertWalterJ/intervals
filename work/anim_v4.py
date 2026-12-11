# Plaster v4: stills and animated WebP loops (warm tone, light and dark) from raw4.
import sys,os,glob,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image
HERE=comp.HERE; OUT=comp.OUT
HOLD={'split_squat':(500,650),'tibialis_raise':(450,700),'downward_dog':(700,1700),'side_plank':(600,1800),'pigeon':(1300,1700)}
STEP={'split_squat':95,'tibialis_raise':75,'downward_dog':120,'side_plank':110,'pigeon':135}
sp=f'{HERE}/sizes_v4.json'; sizes={}
for move in sys.argv[1:]:
    for st in ('light','dark'):
        fs=sorted(int(re.search(r'-f(\d+)\.png$',f).group(1)) for f in glob.glob(f'{HERE}/raw4/{move}-clay{st}-f*.png'))
        ims=[comp.mono(move,st,'f',f,'warm',raw='raw4').convert('RGB') for f in fs]
        stem=f'{move}-plaster-{st}-v4'
        ims[-1].save(f'{OUT}/{stem}.png',optimize=True); ims[0].save(f'{OUT}/{stem}-start.png',optimize=True)
        n=len(ims); order=list(range(n))+list(range(n-2,0,-1))
        dur=[STEP[move]]*len(order); dur[0],dur[n-1]=HOLD[move]
        seq=[ims[i] for i in order]; p=f'{OUT}/{stem}.webp'
        seq[0].save(p,save_all=True,append_images=seq[1:],duration=dur,loop=0,quality=80,method=6)
        sizes[stem]=os.path.getsize(p); print(p,os.path.getsize(p)//1024,'KB',n,'frames')
json.dump(sizes,open(sp,'w'))
# hand close-ups
os.makedirs(f'{OUT}/hands-v4',exist_ok=True)
for f in sorted(glob.glob(f'{HERE}/raw4/*-claylight-h*.png')):
    m=re.search(r'raw4/(\w+)-claylight-h([LR])([ab])(\d+)\.png$',f); mv,sd,vn,fr=m.groups()
    if mv not in sys.argv[1:]: continue
    im=comp.mono(mv,'light',f'h{sd}{vn}',int(fr),'warm',raw='raw4').convert('RGB')
    im.save(f"{OUT}/hands-v4/{mv}-{'left' if sd=='L' else 'right'}-{vn}{'-start' if fr=='000' else ''}.png",optimize=True)
comp.CAT['ref']=comp.CAT['split_squat']
for nm in ('profile','threeq'):
    for tg,vv in ((nm,'v4'),(nm+'1','v3')):
        if os.path.exists(f'{HERE}/raw4/ref-claylight-{tg}100.png'):
            comp.mono('ref','light',tg,100,'warm',strength=0.0,raw='raw4').convert('RGB').save(f'{OUT}/ana-reference-{nm}-{vv}.png',optimize=True)
