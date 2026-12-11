# Batch 1 app copies. Same recipe and encode as treat_app.py (imported unchanged); only the raw folder, the loop timings,
# the crop (render_v7.py already frames the loop box at 86%, so nothing is cut) and the contact sheet differ.
import sys,os,json
os.environ.setdefault('RAWA','raw7a')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import treat_app as T
T.FILL_RENDER=T.FILL
T.HOLD.update(cat_cow=(0.5,0.5),sl_calf_raise=(0.4,0.6),low_lunge=(0.5,1.0),half_split=(0.5,1.0),bridge_pose=(0.5,0.9),squat_bw=(0.4,0.5),plank=(0.5,1.2),bird_dog=(0.5,0.9),warrior_2=(0.5,1.0),chair_pose=(0.5,0.9))
T.LOOP.update(cat_cow=3.6,sl_calf_raise=3.0,low_lunge=3.8,half_split=3.8,bridge_pose=3.6,squat_bw=3.2,plank=3.8,bird_dog=3.6,warrior_2=3.8,chair_pose=3.6)
ORDER='cat_cow sl_calf_raise low_lunge half_split bridge_pose squat_bw plank bird_dog warrior_2 chair_pose'.split()
HERE=T.HERE; APP=T.APP; N=T.N
def one(move):
    c,fs,full,info=T.treat(move); outs=[T.down(x,N) for x in full]; pk=outs[-1]
    src=np.asarray(pk,np.int32); edge=np.concatenate([src[0],src[-1],src[:,0],src[:,-1]])
    pk.save(f'{APP}/{move}.webp',quality=90,method=6); T.down(full[-1],160).save(f'{APP}/{move}-thumb.webp',quality=88,method=6)
    r=T.encode(move,c,outs,APP)
    # how much of the 640 square the figure takes at the peak and over the loop
    def box(im):
        d=np.abs(np.asarray(im,np.int32)-c).max(-1)>40; ys,xs=np.where(d); return (int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)) if ys.size else (0,0)
    bw=[box(o) for o in outs]
    r.update(cat=T.LIB[move],colour=T.CATC[T.LIB[move]],frames=len(outs),loop_s=T.LOOP[move],webp_kb=round(os.path.getsize(f'{APP}/{move}.webp')/1024),
             thumb_kb=round(os.path.getsize(f'{APP}/{move}-thumb.webp')/1024,1),still_border_max_diff=int(np.abs(edge-c).max()),
             peak_box=bw[-1],start_box=bw[0],loop_w=max(b[0] for b in bw),loop_h=max(b[1] for b in bw),**info)
    pk.save(f'{HERE}/b1_{move}_peak.png'); outs[0].save(f'{HERE}/b1_{move}_start.png'); outs[len(outs)//2].save(f'{HERE}/b1_{move}_mid.png')
    json.dump(r,open(f'{HERE}/b1_{move}.json','w')); print(move,r,flush=True)
def contact():
    C=360; P=14; f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',16)
    ZO=json.load(open(f'{HERE}/zoom_b1.json')) if os.path.exists(f'{HERE}/zoom_b1.json') else []
    mv=[m for m in ORDER if os.path.exists(f'{HERE}/b1_{m}_peak.png')]
    W=P+5*(C+P); blk=2*C+P+24; H=P+26+2*(blk+P)+(26+320+22+P if ZO else 0)
    im=Image.new('RGB',(W,H),'#15151A'); d=ImageDraw.Draw(im); y=P
    d.text((P,y),'Batch 1 app copies, 640 px, full range: peak (upper) and start (lower) for each move',font=Fb,fill='#EEE'); y+=26
    for i,m in enumerate(mv):
        x=P+(i%5)*(C+P); yy=y+(i//5)*(blk+P)
        im.paste(Image.open(f'{HERE}/b1_{m}_peak.png').resize((C,C),Image.LANCZOS),(x,yy)); im.paste(Image.open(f'{HERE}/b1_{m}_start.png').resize((C,C),Image.LANCZOS),(x,yy+C+P))
        d.text((x,yy+2*C+P+4),f'{m} ({T.LIB[m]} {T.CATC[T.LIB[m]]})',font=f2,fill='#CCC')
    y+=2*(blk+P)
    if ZO:
        d.text((P,y),'Edges at 4x (nearest neighbour, from the 640 px finals)',font=Fb,fill='#EEE'); y+=26
        for i,(m,fr,x0,y0,lab) in enumerate(ZO):
            z=Image.open(f'{HERE}/b1_{m}_{fr}.png').crop((x0,y0,x0+80,y0+80)).resize((320,320),Image.NEAREST); im.paste(z,(P+i*(320+P),y)); d.text((P+i*(320+P),y+323),lab,font=f2,fill='#CCC')
    im.save(f'{APP}/batch1-contact.jpg',quality=93); print(im.size)
if __name__=='__main__':
    if sys.argv[1]=='contact': contact()
    else:
        for m in sys.argv[1:]: one(m)
