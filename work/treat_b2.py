# Batch 2 app copies. Same recipe and encode as treat_app.py (imported unchanged); only the raw folder, the loop timings,
# the crop (render_v7.py already frames the loop box at 86%, so nothing is cut) and the contact sheet differ.
import sys,os,json
os.environ.setdefault('RAWA','raw8a')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import treat_app as T
T.FILL_RENDER=T.FILL
T.HOLD.update(seated_breath=(0.3,0.4),savasana=(0.3,0.4),warrior_1=(0.5,1.0),supine_twist=(0.5,1.0),happy_baby=(0.3,0.3),ankle_rocker=(0.4,0.6),incline_pushup=(0.4,0.4),reverse_lunge=(0.4,0.5),dead_bug=(0.4,0.7),sl_glute_bridge=(0.4,0.8))
T.LOOP.update(seated_breath=4.0,savasana=4.0,warrior_1=3.8,supine_twist=3.8,happy_baby=6.5,ankle_rocker=3.2,incline_pushup=3.2,reverse_lunge=3.6,dead_bug=3.8,sl_glute_bridge=3.4)
# batch 3A (raw9a)
T.HOLD.update(tempo_squat=(0.5,0.9),glute_bridge_march=(0.3,0.3),pushup=(0.4,0.6),wall_sit=(0.5,1.0),deep_squat_hold=(0.4,0.6),cobra=(0.5,1.2),legs_up_wall=(0.5,1.0),butterfly=(0.4,0.8),clamshell=(0.3,0.6),superman=(0.4,0.8))
T.LOOP.update(tempo_squat=6.0,glute_bridge_march=3.6,pushup=3.4,wall_sit=4.0,deep_squat_hold=4.5,cobra=4.0,legs_up_wall=4.5,butterfly=4.5,clamshell=3.4,superman=3.6)
# batch 3B (raw10a)
T.HOLD.update(sit_to_stand=(0.5,0.8),step_up=(0.4,0.8),bulgarian_split=(0.4,0.6),sl_rdl=(0.4,0.8),good_morning=(0.4,0.8),bent_knee_calf=(0.4,0.8),fire_hydrant=(0.3,0.7),chair_dip=(0.4,0.6),mountain_climber=(0.0,0.0),squat_jump=(0.4,0.1))
T.LOOP.update(sit_to_stand=4.0,step_up=3.6,bulgarian_split=3.8,sl_rdl=4.0,good_morning=3.8,bent_knee_calf=3.2,fire_hydrant=3.4,chair_dip=3.4,mountain_climber=1.2,squat_jump=3.0)
# batch 3C (raw11a), 3D (raw12a), 3E (raw13a)
T.HOLD.update(skater_hop=(0.0,0.0),split_jump=(0.0,0.0),seated_tibialis=(0.4,0.6),atg_split_squat=(0.4,0.8),patrick_step=(0.4,0.6),heel_squat=(0.4,0.8),nordic_curl=(0.5,0.6),
  sissy_squat=(0.4,0.6),deep_lunge_hold=(0.5,1.0),cossack_squat=(0.4,0.8),couch_stretch=(0.5,1.0),open_book=(0.4,1.0),worlds_greatest=(0.4,1.0),hip_9090=(0.3,0.3),wall_slide=(0.4,0.6),short_foot=(0.5,0.8),
  malasana=(0.5,1.0),kneeling_shin=(0.5,1.0),cross_body_shoulder=(0.5,1.0),soleus_stretch=(0.5,1.0),doorway_chest=(0.5,1.0),lat_wall=(0.5,1.0),supine_hamstring_wall=(0.5,1.0),pnf_hamstring=(0.5,1.0),sun_salute_a=(0.5,0.8))
T.LOOP.update(skater_hop=2.6,split_jump=2.6,seated_tibialis=3.0,atg_split_squat=4.0,patrick_step=3.2,heel_squat=3.8,nordic_curl=4.4,
  sissy_squat=4.0,deep_lunge_hold=4.5,cossack_squat=4.4,couch_stretch=4.5,open_book=4.4,worlds_greatest=4.8,hip_9090=6.0,wall_slide=4.0,short_foot=3.4,
  malasana=4.5,kneeling_shin=4.5,cross_body_shoulder=4.5,soleus_stretch=4.5,doorway_chest=4.5,lat_wall=4.5,supine_hamstring_wall=4.5,pnf_hamstring=4.5,sun_salute_a=6.0)
ORDER='seated_breath savasana warrior_1 supine_twist happy_baby ankle_rocker incline_pushup reverse_lunge dead_bug sl_glute_bridge'.split()
# incline push up: the box takes the figure's own four tone steps, each one step lighter
import inspect
PROP4={'incline_pushup'}
PROP4.update({'sit_to_stand','step_up','bulgarian_split','chair_dip'})      # batch 3B props take the figure's own tone steps
PROP4.update({'seated_tibialis','heel_squat','patrick_step','nordic_curl','sissy_squat','ankle_circles','doorway_chest'})      # batch 3C to 3E props
src=inspect.getsource(T.treat)
a="wallc=kw[...,None]*wsteps[0]+(1-kw[...,None])*wsteps[1]"; assert src.count(a)==1
src=src.replace(a,a+"\n        if move in PROP4: wallc=sum(w[i][...,None]*psteps[i] for i in range(4))")
a="    whitec=oklch(0.985,0.01,h)"; assert src.count(a)==1
src=src.replace(a,"    psteps=[oklch(top+0.08,C*0.85,h),steps[0],steps[1],steps[2]]\n"+a)
# stretch moves (fade classes 1 and 1s): the "feel it here" region takes a cooler, icy-blue tint instead of the white used for working muscles
TINT=set(); TINTC=(0.92,0.09,255)
a="    whitec=oklch(0.985,0.01,h); shc=oklch(B-0.12,C,h)"; assert src.count(a)==1
src=src.replace(a,a+"\n    if move in TINT: whitec=oklch(*TINTC)")
# rest, breathing and passive moves: no muscle is working, so no white region (figure stays in its four tone steps)
NOWHITE={'seated_breath','savasana','legs_up_wall'}
a="gmn=np.clip(p['gm']/gn,0,1); fig=mix("; assert src.count(a)==1
src=src.replace(a,"gmn=np.clip(p['gm']/gn,0,1)*(0 if move in NOWHITE else 1); fig=mix(")
a="    top=B-0.20 if B>0.7 else B-0.27"; assert src.count(a)==1
src=src.replace(a,"    if FIXN.get(move): lo,hi,gn=FIXN[move]\n"+a)
a="    return c,fs,full,dict(tone=(round(float(lo),3),round(float(hi),3)),glow_norm=round(gn,3)"; assert src.count(a)==1
src=src.replace(a,"    RAWN[move]=(float(lo),float(hi),float(gn))\n"+a)
FIXN={}; RAWN={}
# white that varies over the movement: OPF[move][frame number] scales the white's opacity for that frame (1 when absent)
a="P.append(dict(a=a,"; assert src.count(a)==1
src=src.replace(a,"P.append(dict(f=f,a=a,")
a="fig=mix(fig,whitec,np.clip(gmn*1.35,0,0.97)[...,None])"; assert src.count(a)==1
src=src.replace(a,"fig=mix(fig,whitec,(np.clip(gmn*1.35,0,0.97)*OPF.get(move,{}).get(p['f'],1.0))[...,None])")
OPF={}; PFX='b2'
ns=dict(vars(T)); ns['PROP4']=PROP4; ns['FIXN']=FIXN; ns['RAWN']=RAWN; ns['OPF']=OPF; ns['NOWHITE']=NOWHITE; ns['TINT']=TINT; ns['TINTC']=TINTC; exec(src,ns); T.treat=ns['treat']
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
    def bord(o):
        q=np.asarray(o,np.int32); return int(np.abs(np.concatenate([q[0],q[-1],q[:,0],q[:,-1]])-c).max())
    r['loop_border_max_diff']=max(bord(o) for o in outs)
    r.update(cat=T.LIB[move],colour=T.CATC[T.LIB[move]],frames=len(outs),loop_s=T.LOOP[move],webp_kb=round(os.path.getsize(f'{APP}/{move}.webp')/1024),
             thumb_kb=round(os.path.getsize(f'{APP}/{move}-thumb.webp')/1024,1),still_border_max_diff=int(np.abs(edge-c).max()),
             peak_box=bw[-1],start_box=bw[0],loop_w=max(b[0] for b in bw),loop_h=max(b[1] for b in bw),**info)
    pk.save(f'{HERE}/{PFX}_{move}_peak.png'); outs[0].save(f'{HERE}/{PFX}_{move}_start.png'); outs[len(outs)//2].save(f'{HERE}/{PFX}_{move}_mid.png')
    json.dump(r,open(f'{HERE}/{PFX}_{move}.json','w')); print(move,r,flush=True)
CYCLE={'dead_bug':'spring_dead_bug.json','happy_baby':'spring_happy_baby.json'}
CYCLE.update({m:f'cycle_{m}.json' for m in ('heel_walk','toe_walk','backward_walk','ankle_circles')})      # batch 3C/3D cycle moves (moves11/12 calib writes them)
def encode_cycle(move,c,outs,fps):
    import subprocess,glob
    tmp=f'{HERE}/app_{move}'; os.makedirs(tmp,exist_ok=True)
    for f_ in glob.glob(f'{tmp}/c*.png'): os.replace(f_,f_+'.old')
    for i,im in enumerate(outs): im.save(f'{tmp}/c{i:03d}.png')
    p=f'{APP}/{move}.mp4'
    r=subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i',f'{tmp}/c%03d.png','-an',
        '-vf','scale=in_range=pc:out_range=pc:out_color_matrix=bt709,format=yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','pc',
        '-c:v','libx264','-crf','26','-preset','veryslow','-movflags','+faststart',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=1',p],capture_output=True,text=True)
    dec=f'{tmp}/dec_{os.getpid()}'; os.makedirs(dec,exist_ok=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','select=not(mod(n\\,12)),scale=in_color_matrix=bt709:in_range=pc:out_range=pc','-fps_mode','passthrough',f'{dec}/d%02d.png'],capture_output=True,text=True)
    worst=0; first=None; nd=0; N_=T.N
    for dn in sorted(glob.glob(f'{dec}/d*.png')):
        a=np.asarray(Image.open(dn).convert('RGB'),np.int32); nd+=1
        for y,x in ((0,0),(0,N_-1),(N_-1,0),(N_-1,N_-1),(3,3),(3,N_-4),(N_-4,3),(N_-4,N_-4)):
            worst=max(worst,int(np.abs(a[y,x]-c).max())); first=first or tuple(int(v) for v in a[y,x])
    pr=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt,nb_frames,duration,r_frame_rate','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
    return dict(mp4_kb=round(os.path.getsize(p)/1024),corner_max_diff=worst,corner_decoded=first,frames_checked=nd,probe=pr,err=r.stderr[-200:])
def one_cycle(move):
    J=json.load(open(f'{HERE}/{CYCLE[move]}')); n=J['n']; src=J['src']; fps=J['fps']; num=lambda i:int(round(i/n*1000))
    uniq=sorted(set(src)); allf=T.frames(move); miss=[i for i in uniq if num(i) not in allf]; assert not miss,('frames not rendered',miss[:8])
    keep=T.frames
    try:
        T.frames=lambda m:[num(i) for i in uniq[::6]]; ns['frames']=T.frames; FIXN.pop(move,None); T.treat(move); FIXN[move]=RAWN[move]
        done={}; pk=J['peak'] if 'peak' in J else min(range(n),key=lambda i:J['frames']['hip'][i]); thumb=None
        for k in range(0,len(uniq),10):
            ch=uniq[k:k+10]; T.frames=lambda m:[num(i) for i in ch]; ns['frames']=T.frames
            c,fs,full,info=T.treat(move)
            for i,x in zip(ch,full): done[i]=T.down(x,N)
            if src[pk] in ch: thumb=T.down(full[ch.index(src[pk])],160)
            del full
    finally: T.frames=keep; ns['frames']=keep
    outs=[done[src[i]] for i in range(n)]
    peak=outs[pk]
    peak.save(f'{APP}/{move}.webp',quality=90,method=6); thumb.save(f'{APP}/{move}-thumb.webp',quality=88,method=6)
    r=encode_cycle(move,c,outs,fps)
    def bord(o):
        q=np.asarray(o,np.int32); return int(np.abs(np.concatenate([q[0],q[-1],q[:,0],q[:,-1]])-c).max())
    r.update(loop_border_max_diff=max(bord(o) for o in outs),cat=T.LIB[move],colour=T.CATC[T.LIB[move]],frames=n,unique_frames=len(uniq),fps=fps,loop_s=n/fps,peak_frame=pk,
             webp_kb=round(os.path.getsize(f'{APP}/{move}.webp')/1024),thumb_kb=round(os.path.getsize(f'{APP}/{move}-thumb.webp')/1024,1),**info)
    peak.save(f'{HERE}/{PFX}_{move}_peak.png'); outs[0].save(f'{HERE}/{PFX}_{move}_start.png'); outs[n//4].save(f'{HERE}/{PFX}_{move}_mid.png')
    json.dump(r,open(f'{HERE}/{PFX}_{move}.json','w')); print(move,r,flush=True)
def contact():
    C=360; P=14; f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',16)
    ZO=json.load(open(f'{HERE}/zoom_b2.json')) if os.path.exists(f'{HERE}/zoom_b2.json') else []
    mv=[m for m in ORDER if os.path.exists(f'{HERE}/b2_{m}_peak.png')]
    W=P+5*(C+P); blk=2*C+P+24; H=P+26+2*(blk+P)+(26+320+22+P if ZO else 0)
    im=Image.new('RGB',(W,H),'#15151A'); d=ImageDraw.Draw(im); y=P
    d.text((P,y),'Batch 2 app copies, 640 px, full range: peak (upper) and start (lower) for each move',font=Fb,fill='#EEE'); y+=26
    for i,m in enumerate(mv):
        x=P+(i%5)*(C+P); yy=y+(i//5)*(blk+P)
        im.paste(Image.open(f'{HERE}/b2_{m}_peak.png').resize((C,C),Image.LANCZOS),(x,yy)); im.paste(Image.open(f'{HERE}/b2_{m}_start.png').resize((C,C),Image.LANCZOS),(x,yy+C+P))
        d.text((x,yy+2*C+P+4),f'{m} ({T.LIB[m]} {T.CATC[T.LIB[m]]})',font=f2,fill='#CCC')
    y+=2*(blk+P)
    if ZO:
        d.text((P,y),'Edges at 4x (nearest neighbour, from the 640 px finals)',font=Fb,fill='#EEE'); y+=26
        for i,(m,fr,x0,y0,lab) in enumerate(ZO):
            z=Image.open(f'{HERE}/b2_{m}_{fr}.png').crop((x0,y0,x0+80,y0+80)).resize((320,320),Image.NEAREST); im.paste(z,(P+i*(320+P),y)); d.text((P+i*(320+P),y+323),lab,font=f2,fill='#CCC')
    im.save(f'{APP}/batch2-contact.jpg',quality=93); print(im.size)
if __name__=='__main__':
    if sys.argv[1]=='contact': contact()
    else:
        for m in sys.argv[1:]: (one_cycle if m in CYCLE else one)(m)
