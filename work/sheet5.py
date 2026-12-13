# 5-frame sheets. Labels use the DejaVu fonts in FONT_DIR when present.
#   python sheet5.py prev <rawdir> <move> <out.png>   preview layers (claylight) at t = 0, 0.25, 0.5, 0.75, 1
#   python sheet5.py clip <mp4> <out.png>             five frames spread over one pass of the finished clip
import os,sys,glob,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
def font(n):
    try: return ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',n)
    except Exception: return ImageFont.load_default()
def tile(ims,labels,title,out,h=300):
    ims=[i.convert('RGB').resize((int(i.width*h/i.height),h)) for i in ims]; W=sum(i.width for i in ims)+6*(len(ims)+1)
    S=Image.new('RGB',(W,h+44),(24,24,24)); d=ImageDraw.Draw(S); x=6; f=font(14)
    d.text((8,4),title,fill=(235,235,235),font=font(15))
    for i,l in zip(ims,labels): S.paste(i,(x,26)); d.text((x+4,h+28),l,fill=(200,200,200),font=f); x+=i.width+6
    S.save(out); print(out,S.size)
if sys.argv[1]=='prev':
    rd,m,out=sys.argv[2:5]; ims=[]; labels=[]
    import re
    fs=sorted(glob.glob(f'{rd}/{m}-claylight-a*.png'),key=lambda p:int(re.search(r'-a(\d+)\.png$',p).group(1)))
    sc=1000 if any(int(re.search(r'-a(\d+)\.png$',p).group(1))>100 for p in fs) else 100      # cycle moves are numbered in thousandths
    for f in fs[:9]:
        num=int(re.search(r'-a(\d+)\.png$',f).group(1)); ims.append(Image.open(f)); labels.append('t=%.2f'%(num/sc))
    tile(ims,labels,f'{m} preview ({rd})',out)
else:
    mp4,out=sys.argv[2:4]; td=tempfile.mkdtemp()
    n=int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',mp4],capture_output=True,text=True).stdout.strip())
    half=max(n//2,1); idx=[round(k*(half-1)/4) for k in range(5)]
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mp4,'-vf','select='+'+'.join(f'eq(n\\,{i})' for i in idx),'-fps_mode','passthrough',f'{td}/f%d.png'],check=True)
    fs=sorted(glob.glob(f'{td}/f*.png'),key=lambda p:int(os.path.basename(p)[1:-4]))
    tile([Image.open(f) for f in fs],[f'frame {i}' for i in idx],os.path.basename(mp4),out)
