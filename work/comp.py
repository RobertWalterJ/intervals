# Composites raw renders onto the two studio settings with the muscle highlight; writes stills and animated WebP.
import sys,os,glob,json
import numpy as np
from PIL import Image,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
CAT={'split_squat':'#FF2D8A','tibialis_raise':'#A6F20D','downward_dog':'#C9A8FF','side_plank':'#FF2D8A','pigeon':'#C9A8FF'}
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def backdrop(setting,n):
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
    if setting=='light':
        g=0.975-0.045*np.clip((y-0.55)/0.45,0,1)**1.5 - 0.02*((x-0.5)**2)
        return np.dstack([g,g,g*1.004]).clip(0,1)
    d=np.sqrt(((x-0.5)/0.62)**2+((y-0.80)/0.26)**2)
    g=0.043+0.085*np.exp(-d*d*1.6)
    return np.dstack([g,g,g*1.06])
def comp(move,setting,tag,frame,strength=1.0):
    im=np.asarray(Image.open(f'{HERE}/raw/{move}-{setting}-{tag}{frame:03d}.png').convert('RGBA'),np.float32)/255
    mk=Image.open(f'{HERE}/{raw}/{move}-mask-{tag}{frame:03d}.png').convert('RGBA')
    n=im.shape[0]
    m=np.asarray(mk.convert('L').filter(ImageFilter.GaussianBlur(n/260)),np.float32)/255
    glow=np.asarray(mk.convert('L').filter(ImageFilter.GaussianBlur(n/45)),np.float32)/255
    c=rgb(CAT[move]); col=im[...,:3]; a=im[...,3:4]
    if setting=='dark': col=np.clip(col*1.22,0,1)
    lum=(col*np.array([0.299,0.587,0.114],np.float32)).sum(-1,keepdims=True)
    shade=np.clip(0.52+0.95*lum,0,1.0)          # keeps form: lit areas brighter
    tinted=c*shade
    k=(m[...,None]*0.88*strength)
    col2=col*(1-k)+tinted*k
    col2=col2+c*(glow[...,None]*0.10*strength)*(a>0.98)
    bg=backdrop(setting,n)
    out=bg*(1-a)+np.clip(col2,0,1)*a
    return Image.fromarray((out.clip(0,1)*255+0.5).astype(np.uint8))
def tone_rgb(move,tone):
    if tone=='warm': return rgb('#F1EBE2')
    c=rgb(CAT[move]); return c*0.30+np.array([1,1,1],np.float32)*0.70
def mono(move,setting,tag,frame,tone,strength=1.0,raw='raw'):
    im=np.asarray(Image.open(f'{HERE}/{raw}/{move}-clay{setting}-{tag}{frame:03d}.png').convert('RGBA'),np.float32)/255
    mk=Image.open(f'{HERE}/{raw}/{move}-mask-{tag}{frame:03d}.png').convert('RGBA')
    n=im.shape[0]
    m=np.asarray(mk.convert('L').filter(ImageFilter.GaussianBlur(n/260)),np.float32)/255
    a=im[...,3:4]; lum=(im[...,:3]*np.array([0.299,0.587,0.114],np.float32)).sum(-1,keepdims=True)
    lo,hi=(0.10,0.85) if setting=='light' else (0.36,0.82)
    v=np.clip((lum-lo)/(hi-lo),0,1.05)**1.1
    t=tone_rgb(move,tone); shadow=t*np.array([0.30,0.30,0.34],np.float32)
    col=shadow+(t-shadow)*v
    c=rgb(CAT[move]); k=m[...,None]*0.86*strength
    col=col*(1-k)+c*np.clip(0.50+0.55*v,0,1)*k
    bg=backdrop(setting,n)
    if setting=='light': bg=bg*0.955
    out=bg*(1-a)+np.clip(col,0,1)*a
    return Image.fromarray((out.clip(0,1)*255+0.5).astype(np.uint8))
if __name__=='__main__':
    move,tag=sys.argv[1],sys.argv[2]; frames=[int(x) for x in sys.argv[3].split(',')]
    for st in ('light','dark'):
        for f in frames:
            if os.path.exists(f'{HERE}/raw/{move}-{st}-{tag}{f:03d}.png'): comp(move,st,tag,f).save(f'{HERE}/c_{move}-{st}-{tag}{f:03d}.png')
            if os.path.exists(f'{HERE}/raw/{move}-clay{st}-{tag}{f:03d}.png'):
                for tn in ('warm','tint'): mono(move,st,tag,f,tn).save(f'{HERE}/m_{move}-{tn}-{st}-{tag}{f:03d}.png')
