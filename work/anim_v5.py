# Plaster v5: stills, animated WebP (light 13 frames, dark 7), MP4 (light, loop played twice), frame strips, hand crops, references.
import sys,os,glob,json,re,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp
from PIL import Image,ImageDraw,ImageFont
HERE=comp.HERE; OUT=comp.OUT
HOLD={'split_squat':(0.45,0.7),'tibialis_raise':(0.45,0.8),'downward_dog':(0.6,1.0),'side_plank':(0.6,1.0),'pigeon':(0.7,1.0)}
LOOP={'split_squat':3.2,'tibialis_raise':3.0,'downward_dog':3.8,'side_plank':3.6,'pigeon':4.0}
f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14)
moves=[m for m in sys.argv[1:]]
for move in moves:
    for st in ('light','dark'):
        fs=sorted(int(re.search(r'-f(\d+)\.png$',f).group(1)) for f in glob.glob(f'{HERE}/raw5/{move}-clay{st}-f*.png'))
        if len(fs)<2: continue
        ims=[comp.mono(move,st,'f',f,'warm',raw='raw5').convert('RGB') for f in fs]
        stem=f'{move}-plaster-{st}-v5'
        ims[-1].save(f'{OUT}/{stem}.png',optimize=True); ims[0].save(f'{OUT}/{stem}-start.png',optimize=True)
        n=len(ims); order=list(range(n))+list(range(n-2,0,-1)); h0,h1=HOLD[move]; step=(LOOP[move]-h0-h1)/(len(order)-2)
        dur=[step]*len(order); dur[0]=h0; dur[n-1]=h1
        seq=[ims[i] for i in order]; p=f'{OUT}/{stem}.webp'
        seq[0].save(p,save_all=True,append_images=seq[1:],duration=[int(d*1000) for d in dur],loop=0,quality=80,method=6)
        print(p,os.path.getsize(p)//1024,'KB',n,'frames',round(sum(dur),2),'s')
        if st=='light':
            tmp=f'{HERE}/mp4_{move}'; os.makedirs(tmp,exist_ok=True); lines=[]
            for i,im in enumerate(ims): im.save(f'{tmp}/{i:02d}.png')
            for rep in range(2):
                for i,d in zip(order,dur): lines+= [f"file '{tmp}/{i:02d}.png'",f'duration {d:.4f}']
            lines.append(f"file '{tmp}/{order[0]:02d}.png'")
            open(f'{tmp}/list.txt','w').write('\n'.join(lines)+'\n')
            r=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-vf','fps=30,format=yuv420p','-c:v','libx264','-crf','19','-preset','slow','-movflags','+faststart',f'{OUT}/{stem}.mp4'],capture_output=True,text=True)
            print('mp4',r.returncode,r.stderr[-300:],os.path.getsize(f'{OUT}/{stem}.mp4')//1024 if os.path.exists(f'{OUT}/{stem}.mp4') else None)
            c=260; strip=Image.new('RGB',(n*c,c+22),'#ECE8E1'); d=ImageDraw.Draw(strip)
            for i,(im,f) in enumerate(zip(ims,fs)):
                strip.paste(im.resize((c,c),Image.LANCZOS),(i*c,0)); d.text((i*c+6,c+3),f'frame {i+1} of {n}',font=f2,fill='#444')
            strip.save(f'{OUT}/motion-v5-{move}.jpg',quality=88)
os.makedirs(f'{OUT}/hands-v5',exist_ok=True)
for f in sorted(glob.glob(f'{HERE}/raw5/*-claylight-h*.png')):
    m=re.search(r'raw5/(\w+)-claylight-h([LR])([ab])(\d+)\.png$',f); mv,sd,vn,fr=m.groups()
    im=comp.mono(mv,'light',f'h{sd}{vn}',int(fr),'warm',raw='raw5').convert('RGB')
    im.save(f"{OUT}/hands-v5/{mv}-{'left' if sd=='L' else 'right'}-{vn}{'-start' if fr=='000' else ''}.png",optimize=True)
comp.CAT['ref']=comp.CAT['split_squat']
for nm in ('profile','threeq'):
    for tg,who in ((nm,'ana'),(nm+'k','kai')):
        if os.path.exists(f'{HERE}/raw5/ref-claylight-{tg}100.png'):
            comp.mono('ref','light',tg,100,'warm',strength=0.0,raw='raw5').convert('RGB').save(f'{OUT}/{who}-reference-{nm}-v5.png',optimize=True)
