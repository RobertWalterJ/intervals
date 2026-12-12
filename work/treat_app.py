# App copies, final recipe: one dark figure in four soft tone steps of the category colour, the worked muscle as the only white,
# on a flat background of exactly the category colour. Post-process only; inputs were the 1280 px, 32 sample layers in raw6a; from 9 Dec 2026 the standard for all renders is 960 px at 16 samples (tested equal in the 640 px result)
# (render_v6.py, tag a): beauty (key plus fill, AgX, transparent film, shadow-catcher floor), solid-geometry matte with the
# muscle mask, ambient occlusion, figure-only matte where there is a wall. Everything is composited at 2x and reduced with
# Lanczos. No dithering, no outlines, no luminance key.
import sys,os,glob,re,subprocess,json
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); APP=os.path.dirname(HERE)+'/app'; RAW=os.environ.get('RAWA','raw6a')
CATC={'strength':'#FF2D8A','knee':'#A6F20D','yoga':'#C9A8FF','mobility':'#25C7FF','stretch':'#7A3CFF'}
LIB={x['id']:x['category'] for x in json.load(open(os.environ.get('INTERVALS_LIBRARY',HERE+'/../../../../research/training/library.json'),encoding='utf-8'))}
HOLD={'split_squat':(0.45,0.7),'tibialis_raise':(0.45,0.8),'downward_dog':(0.6,1.0),'side_plank':(0.6,1.0),'pigeon':(0.7,1.0)}
LOOP={'split_squat':3.2,'tibialis_raise':3.0,'downward_dog':3.8,'side_plank':3.6,'pigeon':4.0}
N=640; FILL_RENDER=0.85; FILL=0.86; AO_K=0.55
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float64)
def mix(a,b,k): return a*(1-k)+b*k
def s2l(c): c=c/255; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def l2s(c): c=np.clip(c,0,1); return 255*np.where(c<=0.0031308,12.92*c,1.055*c**(1/2.4)-0.055)
def lch(h):
    r,g,b=s2l(hexc(h))
    l=np.cbrt(0.4122214708*r+0.5363325363*g+0.0514459929*b); m=np.cbrt(0.2119034982*r+0.6806995451*g+0.1073969566*b); s=np.cbrt(0.0883024619*r+0.2817188376*g+0.6299787005*b)
    L=0.2104542553*l+0.7936177850*m-0.0040720468*s; a=1.9779984951*l-2.4285922050*m+0.4505937099*s; b_=0.0259040371*l+0.7827717662*m-0.8086757660*s
    return L,np.hypot(a,b_),np.arctan2(b_,a)
def oklch(L,C,h):
    a=C*np.cos(h); b=C*np.sin(h)
    l=(L+0.3963377774*a+0.2158037573*b)**3; m=(L-0.1055613458*a-0.0638541728*b)**3; s=(L-0.0894841775*a-1.2914855480*b)**3
    return l2s(np.array([4.0767416621*l-3.3077115913*m+0.2309699292*s,-1.2684380046*l+2.6097574011*m-0.3413193965*s,-0.0041960863*l-0.7034186147*m+1.7076147010*s]))
from scipy.ndimage import gaussian_filter
def blur(x,r): return gaussian_filter(np.clip(x,0,1).astype(np.float32),r,mode='nearest')
def soft_steps(t,stops,w=0.035):
    k=[1/(1+np.exp(np.clip(-(t-th)/w*4,-60,60))) for th in stops]; return [k[0],k[1]-k[0],k[2]-k[1],1-k[2]]
def down(a,n):
    return Image.fromarray(np.clip(np.dstack([np.asarray(Image.fromarray(a[...,i].astype(np.float32),'F').resize((n,n),Image.LANCZOS)) for i in range(3)])+0.5,0,255).astype(np.uint8))
def frames(move): return sorted(int(re.search(r'-a(\d+)\.png$',f).group(1)) for f in glob.glob(f'{HERE}/{RAW}/{move}-claylight-a*.png'))
def treat(move):
    cat=LIB[move]; ch=CATC[cat]; c=hexc(ch); B,C,h=lch(ch); fs=frames(move)
    ld=lambda kind,f: np.asarray(Image.open(f'{HERE}/{RAW}/{move}-{kind}-a{f:03d}.png').convert('RGBA'),np.float32)/255
    P=[]
    for f in fs:
        a=ld('claylight',f); m=ld('mask',f); S=a.shape[0]; k=S/800.0
        oa=m[...,3]                                         # solid geometry (figure and wall): Cycles alpha, floor hidden
        fa=ld('fig',f)[...,3] if os.path.exists(f'{HERE}/{RAW}/{move}-fig-a{f:03d}.png') else oa; wa=np.clip(oa-fa,0,1)
        ao4=ld('ao',f); ao=np.where(ao4[...,3]>0.5,ao4[...,0],1.0)
        lum=(a[...,:3]*np.array([0.299,0.587,0.114],np.float32)).sum(-1)
        sh_=blur(lum*(1-AO_K*(1-ao)),1.5*k)                # shading: key plus fill, with occlusion, so the steps carry form
        gm=blur(m[...,:3].max(-1)*fa,2.5*k)                 # feathered muscle area
        P.append(dict(a=a,oa=oa,fa=fa,wa=wa,ao=ao,aoa=ao4[...,3],shade=sh_,gm=gm,S=S,k=k))
    # one normalisation for the whole loop, so nothing flickers
    v=np.concatenate([p['shade'][p['fa']>0.95][::7] for p in P]); lo,hi=np.percentile(v,[3,97])
    g=np.concatenate([p['gm'][p['gm']>0.02][::5] for p in P]); gn=max(float(np.percentile(g,97)) if g.size>50 else 1.0,0.05)
    top=B-0.20 if B>0.7 else B-0.27
    steps=[oklch(top,C*0.9,h),oklch(top-0.08,C*0.95,h),oklch(top-0.17,C,h),oklch(top-0.26,C,h)]
    whitec=oklch(0.985,0.01,h); shc=oklch(B-0.12,C,h)
    wsteps=[oklch(B-0.07,C*0.97,h),oklch(B-0.12,C,h)]       # wall: a quiet prop between the background and the figure
    full=[]
    for p in P:
        a,oa,fa,wa,ao,S,k=(p[x] for x in ('a','oa','fa','wa','ao','S','k'))
        t=np.clip((p['shade']-lo)/(hi-lo),0,1); w=soft_steps(t,[0.80,0.55,0.30])
        fig=sum(w[i][...,None]*steps[i] for i in range(4))
        gmn=np.clip(p['gm']/gn,0,1); fig=mix(fig,whitec,np.clip(gmn*1.35,0,0.97)[...,None])
        kw=1/(1+np.exp(np.clip(-(t-0.45)/0.035*4,-60,60))); wallc=kw[...,None]*wsteps[0]+(1-kw[...,None])*wsteps[1]
        # contact shadow: occlusion on the floor right under the contact points, plus the cast shadow close to the figure only
        yy,xx=np.mgrid[0:S,0:S].astype(np.float32); d=np.minimum.reduce([xx,yy,S-1-xx,S-1-yy]); fe=np.clip(d/(S*0.09),0,1); fe=fe*fe*(3-2*fe)
        contact=np.clip((1-ao)*p['aoa']*2.2,0,1); near=np.clip(blur(oa,22*k)*2.4,0,1)
        cast=np.clip(a[...,3]-oa,0,1)*near
        sh=np.clip(blur(np.maximum(contact,cast*0.8),3.5*k),0,1)*fe*(1-oa)
        solid=np.where(oa[...,None]>1e-3,(fig*fa[...,None]+wallc*wa[...,None])/np.maximum(oa,1e-3)[...,None],fig)
        bg=mix(c[None,None,:]*np.ones((S,S,1)),shc,(sh*0.35)[...,None])
        out=mix(bg,solid,oa[...,None])                      # solid over background: the same as premultiplied 'over'
        cut=int(round(S*(1-FILL_RENDER/FILL)/2)); full.append(out[cut:S-cut,cut:S-cut])
    return c,fs,full,dict(tone=(round(float(lo),3),round(float(hi),3)),glow_norm=round(gn,3),top_L=round(float(top),3))
def encode(move,c,outs,OUT):
    n=len(outs); order=list(range(n))+list(range(n-2,0,-1)); h0,h1=HOLD[move]; step=(LOOP[move]-h0-h1)/(len(order)-2)
    dur=[step]*len(order); dur[0]=h0; dur[n-1]=h1
    tmp=f'{HERE}/app_{move}'; os.makedirs(tmp,exist_ok=True); lines=[]
    for i,im in enumerate(outs): im.save(f'{tmp}/t{i:02d}.png')
    for i,d_ in zip(order,dur): lines+=[f"file '{tmp}/t{i:02d}.png'",f'duration {d_:.4f}']
    lines.append(f"file '{tmp}/t{order[-1]:02d}.png'"); open(f'{tmp}/list.txt','w').write('\n'.join(lines)+'\n')
    p=f'{OUT}/{move}.mp4'
    r=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-an',
        '-vf','fps=30,scale=in_range=pc:out_range=pc:out_color_matrix=bt709,format=yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','pc',
        '-c:v','libx264','-crf','26','-preset','veryslow','-movflags','+faststart',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=1',p],capture_output=True,text=True)
    dec=f'{tmp}/dec_{os.getpid()}'; os.makedirs(dec,exist_ok=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','select=not(mod(n\\,15)),scale=in_color_matrix=bt709:in_range=pc:out_range=pc','-fps_mode','passthrough',f'{dec}/d%02d.png'],capture_output=True,text=True)
    worst=0; first=None; nd=0
    for dn in sorted(glob.glob(f'{dec}/d*.png')):
        a=np.asarray(Image.open(dn).convert('RGB'),np.int32); nd+=1
        for y,x in ((0,0),(0,N-1),(N-1,0),(N-1,N-1),(3,3),(3,N-4),(N-4,3),(N-4,N-4)):
            worst=max(worst,int(np.abs(a[y,x]-c).max())); first=first or tuple(int(v) for v in a[y,x])
    pr=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt,nb_frames,duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
    return dict(mp4_kb=round(os.path.getsize(p)/1024),corner_max_diff=worst,corner_decoded=first,frames_checked=nd,probe=pr,err=r.stderr[-200:])
def main(moves):
    rep={}; sheet={}; os.makedirs(APP,exist_ok=True)
    for move in moves:
        c,fs,full,info=treat(move); outs=[down(x,N) for x in full]; pk=outs[-1]
        src=np.asarray(pk,np.int32); edge=np.concatenate([src[0],src[-1],src[:,0],src[:,-1]])
        pk.save(f'{APP}/{move}.webp',quality=90,method=6); down(full[-1],160).save(f'{APP}/{move}-thumb.webp',quality=88,method=6)
        r=encode(move,c,outs,APP)
        r.update(cat=LIB[move],colour=CATC[LIB[move]],frames=len(outs),loop_s=LOOP[move],webp_kb=round(os.path.getsize(f'{APP}/{move}.webp')/1024),
                 thumb_kb=round(os.path.getsize(f'{APP}/{move}-thumb.webp')/1024,1),still_border_max_diff=int(np.abs(edge-c).max()),**info)
        rep[move]=r; sheet[move]=(pk,outs[0]); print(move,r,flush=True)
    json.dump(rep,open(f'{HERE}/app_report.json','w'),indent=1); contact(moves,sheet)
def contact(moves,sheet):
    C=400; P=16; f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',16)
    ZO=json.load(open(f'{HERE}/zoom.json')) if os.path.exists(f'{HERE}/zoom.json') else []
    W=P+5*(C+P); H=P+26+2*(C+P)+22+(26+320+22+P if ZO else 0)
    im=Image.new('RGB',(W,H),'#15151A'); d=ImageDraw.Draw(im); y=P
    d.text((P,y),'App copies, 640 px: peak (top) and start (bottom)',font=Fb,fill='#EEE'); y+=26
    for i,mv in enumerate(moves):
        im.paste(sheet[mv][0].resize((C,C),Image.LANCZOS),(P+i*(C+P),y)); im.paste(sheet[mv][1].resize((C,C),Image.LANCZOS),(P+i*(C+P),y+C+P))
        d.text((P+i*(C+P),y+2*(C+P)-P+3),f'{mv} ({LIB[mv]} {CATC[LIB[mv]]})',font=f2,fill='#CCC')
    y+=2*(C+P)+22
    if ZO:
        d.text((P,y),'Edges at 4x (nearest neighbour, from the 640 px finals)',font=Fb,fill='#EEE'); y+=26
        for i,(mv,fr,x0,y0,lab) in enumerate(ZO):
            z=sheet[mv][fr].crop((x0,y0,x0+80,y0+80)).resize((320,320),Image.NEAREST); im.paste(z,(P+i*(320+P),y)); d.text((P+i*(320+P),y+323),lab,font=f2,fill='#CCC')
    im.save(f'{APP}/treatment-contact.jpg',quality=93); print(im.size)
def test(moves):
    ims=[]
    for mv in moves:
        c,fs,full,info=treat(mv); print(mv,info,fs); ims+=[down(full[0],N),down(full[-1],N)]
    im=Image.new('RGB',(N*len(ims),N))
    for i,x in enumerate(ims): im.paste(x,(i*N,0))
    im.save(f'{HERE}/treat_test.jpg',quality=93)
if __name__=='__main__':
    if sys.argv[1]=='test': test(sys.argv[2:])
    else: main(sys.argv[1:])
