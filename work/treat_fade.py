# Muscle white that varies over the movement. Compositing only: the same raw layers, recipe and encode as the app copies
# (treat_b2.py's treat, unchanged apart from one opacity factor per frame), written to app_fade/.
# The opacity is keyed from the clip's own motion: the normalised depth of the driving joint (0 = start, 1 = deepest or most
# loaded), read from the per-frame joint data in motion_<move>.json, never from wall-clock time. Smoothstep only.
import os,sys,json,glob
os.environ['RAWA']='raw8a'
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import treat_b1 as B1
import treat_b2 as B
T=B.T; HERE=T.HERE; FADE=os.path.dirname(HERE)+'/app_fade'; os.makedirs(FADE,exist_ok=True)
def ss(a,b,x):
    t=min(max((x-a)/(b-a),0.0),1.0); return t*t*(3-2*t)
CLS={'1':('dynamic stretch / mobility',lambda d:ss(0.6,1.0,d)),'1s':('near-static stretch',lambda d:0.7+0.3*ss(0.0,1.0,d)),
     '2':('dynamic strength',lambda d:0.55+0.45*ss(0.0,1.0,d)),'3':('isometric hold',lambda d:1.0),'0':('rest, no white',lambda d:0.0)}
# move: (class, driving joint as named for the report, motion key, component or None, unit)
M={'cat_cow':('1','spine flexion (head drop as the back rounds)','head',2,'mm'),'ankle_rocker':('1','front knee angle','kneeang.L',None,'deg'),
   'low_lunge':('1','front knee angle','kneeang.L',None,'deg'),'half_split':('1','hip hinge (head height over the front leg)','head',2,'mm'),
   'pigeon':('1','hip hinge (head height in the fold)','head',2,'mm'),'supine_twist':('1','knee drop (foot height as the knees roll over)','toe2-1.L',2,'mm'),
   'happy_baby':('1s','side rock (roll angle from the centre line)','rock',None,'deg'),'downward_dog':('1','knee angle (knees straighten into the dog)','kneeang.L',None,'deg'),
   'squat_bw':('2','knee angle','kneeang.L',None,'deg'),'split_squat':('2','front knee angle','kneeang.L',None,'deg'),'reverse_lunge':('2','front knee angle','kneeang.L',None,'deg'),
   'bridge_pose':('2','hip height','spine05',2,'mm'),'sl_glute_bridge':('2','hip height','spine05',2,'mm'),'sl_calf_raise':('2','heel height (ankle joint)','foot.L',2,'mm'),
   'tibialis_raise':('2','toe height','toe2-1.L_tail',2,'mm'),'incline_pushup':('2','elbow angle','elbow.L',None,'deg'),'dead_bug':('2','hip angle of the reaching leg','hip',None,'deg'),
   'bird_dog':('2','knee angle of the reaching leg','kneeang.L',None,'deg'),'plank':('2','knee angle (knees lift into the plank)','kneeang.L',None,'deg'),
   'side_plank':('2','hip height','spine05',2,'mm'),'warrior_1':('2','front knee angle','kneeang.L',None,'deg'),'warrior_2':('2','front knee angle','kneeang.L',None,'deg'),
   'tempo_squat':('2','knee angle','kneeang.L',None,'deg'),'glute_bridge_march':('3','hips held high (isometric; the legs march)','head',2,'mm'),
   'pushup':('2','elbow angle','elbow.L',None,'deg'),'wall_sit':('3','held position (isometric)','head',2,'mm'),'deep_squat_hold':('1s','settling into the squat (head height)','head',2,'mm'),
   'cobra':('1','chest lift (head height)','head',2,'mm'),'legs_up_wall':('0','none','',None,''),'butterfly':('1s','forward hinge (head height)','head',2,'mm'),
   'clamshell':('2','top knee lift (knee height)','lowerleg01.L',2,'mm'),'superman':('2','leg lift (ankle height)','foot.L',2,'mm'),
   'chair_pose':('2','knee angle','kneeang.L',None,'deg'),'savasana':('0','none','',None,''),'seated_breath':('0','none','',None,'')}
# batch 3B
M.update({'sit_to_stand':('2','knee angle','kneeang.L',None,'deg'),'step_up':('2','knee angle of the stepping leg','kneeang.L',None,'deg'),
   'bulgarian_split':('2','front knee angle','kneeang.L',None,'deg'),'sl_rdl':('2','hip hinge (head height)','head',2,'mm'),
   'good_morning':('2','hip hinge (head height)','head',2,'mm'),'bent_knee_calf':('2','heel height (ankle joint)','foot.L',2,'mm'),
   'fire_hydrant':('2','top knee lift (knee height)','lowerleg01.L',2,'mm'),'chair_dip':('2','elbow angle','elbow.L',None,'deg'),
   'mountain_climber':('3','alternating knee drive (constant white)','head',2,'mm'),'squat_jump':('3','jump (constant white)','head',2,'mm')})
# batches 3C to 3E (cycle moves use the 'phase' key their cycle json carries, constant white)
M.update({'skater_hop':('3','lateral bound (constant white)','head',2,'mm'),'split_jump':('3','jump (constant white)','head',2,'mm'),
   'seated_tibialis':('2','toe lift (toe height)','toe2-1.L',2,'mm'),'heel_walk':('3','walking on the heels (constant white)','phase',None,''),
   'toe_walk':('3','walking on the toes (constant white)','phase',None,''),'backward_walk':('3','walking backward (constant white)','phase',None,''),
   'atg_split_squat':('2','front knee angle','kneeang.L',None,'deg'),'patrick_step':('2','knee angle of the step leg','kneeang.L',None,'deg'),
   'heel_squat':('2','knee angle','kneeang.L',None,'deg'),'nordic_curl':('2','forward lean (head height)','head',2,'mm'),
   'sissy_squat':('2','knee angle','kneeang.L',None,'deg'),'deep_lunge_hold':('1s','hip drop (pelvis height)','upperleg01.L',2,'mm'),
   'cossack_squat':('1','side squat (head height)','head',2,'mm'),'couch_stretch':('1s','torso rise (head height)','head',2,'mm'),
   'open_book':('1','top arm opening (wrist height)','wrist.L',2,'mm'),'worlds_greatest':('1','top arm reach (wrist height)','wrist.L',2,'mm'),
   'hip_9090':('1','knee switch (knee height)','lowerleg01.L',2,'mm'),'ankle_circles':('3','ankle circles (constant white)','phase',None,''),
   'wall_slide':('1','arm slide (wrist height)','wrist.L',2,'mm'),'short_foot':('3','foot shortening (constant white)','head',2,'mm'),
   'malasana':('1s','squat depth (pelvis height)','upperleg01.L',2,'mm'),'kneeling_shin':('1s','lean back (head height)','head',2,'mm'),
   'cross_body_shoulder':('1s','arm across (wrist side shift)','wrist.R',0,'mm'),'soleus_stretch':('1s','knee bend','kneeang.L',None,'deg'),
   'doorway_chest':('1s','chest through the door (head forward)','head',1,'mm'),'lat_wall':('1s','hips back (pelvis height)','upperleg01.L',2,'mm'),
   'supine_hamstring_wall':('1s','leg up the wall (ankle height)','foot.L',2,'mm'),'pnf_hamstring':('1','leg rises up the wall (ankle height)','foot.L',2,'mm'),
   'sun_salute_a':('1','forward fold (head height)','head',2,'mm')})
def rawdir(move):
    for d in ('raw9a','raw9hbL','rawfix','raw8a','raw7a','raw6a','raw10a','raw11a','raw12a','raw13a'):
        if glob.glob(f'{HERE}/{d}/{move}-claylight-a*.png'): return d
def depth(move,fs):
    cls,name,key,comp,unit=M[move]
    if cls=='0': return {f:0.0 for f in fs},(0,0)
    if move=='happy_baby':
        J=json.load(open(f'{HERE}/{B.CYCLE[move]}')); n=J['n']; mx=max(abs(x) for x in J['rock'])
        return {int(round(i/n*1000)):abs(J['rock'][i])/mx for i in range(n)},(0.0,mx)
    if move in B.CYCLE:
        J=json.load(open(f'{HERE}/{B.CYCLE[move]}')); n=J['n']; h0,h1=J['range'][key]
        return {int(round(i/n*1000)):min(max((J['frames'][key][i]-h0)/(h1-h0),0.0),1.0) for i in range(n)},(h0,h1)
    d=json.load(open(f'{HERE}/motion_{move}.json')); ts=sorted(d,key=float); tv=[float(t) for t in ts]
    v=[(d[t][key][comp]*1000 if comp is not None else d[t][key]) for t in ts]
    val=lambda t:float(np.interp(t,tv,v)); v0,v1=val(0.0),val(1.0)
    if abs(v1-v0)<1e-6: v1=v0+1.0       # a held pose that does not move on this joint: depth stays 0 (guard against a zero division)
    if move=='happy_baby':
        return {f:abs(2*(val(f/100)-v0)/(v1-v0)-1) for f in fs},(v0,v1)
    return {f:min(max((val(f/100)-v0)/(v1-v0),0.0),1.0) for f in fs},(v0,v1)
def one(move):
    B.TINT.clear(); B.TINT.update(m for m,v in M.items() if v[0] in ('1','1s'))   # stretches get the cooler tint (treat_b2 TINT)
    raw=rawdir(move); T.RAW=raw; B.ns['RAW']=raw; B.ns['FILL_RENDER']=0.85 if raw=='raw6a' else T.FILL
    cls=M[move][0]; fn=CLS[cls][1]
    if move in B.CYCLE:
        dp,rng=depth(move,None); B.OPF[move]={f:fn(x) for f,x in dp.items()}; B.APP=FADE; B.PFX='fade'; B.one_cycle(move)
        r=json.load(open(f'{HERE}/fade_{move}.json')); J=json.load(open(f'{HERE}/{B.CYCLE[move]}')); n=J['n']
        ops=[B.OPF[move][int(round(i/n*1000))] for i in range(n)]; dd=[dp[int(round(i/n*1000))] for i in range(n)]
    else:
        fs=T.frames(move); dp,rng=depth(move,fs); B.OPF[move]={f:fn(dp[f]) for f in fs}
        c,fs,full,info=T.treat(move); outs=[T.down(x,T.N) for x in full]; pk=outs[-1]
        pk.save(f'{FADE}/{move}.webp',quality=90,method=6); T.down(full[-1],160).save(f'{FADE}/{move}-thumb.webp',quality=88,method=6)
        r=T.encode(move,c,outs,FADE)
        r['loop_border_max_diff']=max(int(np.abs(np.concatenate([q[0],q[-1],q[:,0],q[:,-1]])-c).max()) for q in (np.asarray(o,np.int32) for o in outs))
        ops=[B.OPF[move][f] for f in fs]; dd=[dp[f] for f in fs]
        os.makedirs(f'{HERE}/fade_frames',exist_ok=True)
        for i,o in enumerate(outs): o.save(f'{HERE}/fade_frames/{move}_{i:02d}.png')
    old=f'{T.APP}/{move}.mp4'
    r.update(move=move,cls=cls,cls_name=CLS[cls][0],joint=M[move][1],unit=M[move][4],start=round(rng[0],1),deep=round(rng[1],1),opacity=[round(x,3) for x in ops],depth=[round(x,3) for x in dd],
             op_min=round(min(ops),2),op_max=round(max(ops),2),old_kb=round(os.path.getsize(old)/1024,1),new_kb=round(os.path.getsize(f'{FADE}/{move}.mp4')/1024,1))
    json.dump(r,open(f'{HERE}/fade_{move}.json','w')); print('FADE',move,{k:r[k] for k in ('cls','start','deep','op_min','op_max','old_kb','new_kb','corner_max_diff','loop_border_max_diff')},flush=True)
def strip(moves=('cat_cow','half_split','squat_bw','plank')):
    C=300; Pd=12; f2=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf',14); Fb=ImageFont.truetype(os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans-Bold.ttf',15)
    im=Image.new('RGB',(Pd+6*(C+Pd),Pd+len(moves)*(C+52)),'#15151A'); d=ImageDraw.Draw(im)
    for r_,m in enumerate(moves):
        R=json.load(open(f'{HERE}/fade_{m}.json')); n=len(R['opacity']); idx=[round(k*(n-1)/5) for k in range(6)]; y=Pd+r_*(C+52)
        d.text((Pd,y),f"{m}: {R['cls_name']} (class {R['cls']}), keyed on {R['joint']}",font=Fb,fill='#EEE')
        for k,i in enumerate(idx):
            x=Pd+k*(C+Pd); im.paste(Image.open(f'{HERE}/fade_frames/{m}_{i:02d}.png').resize((C,C),Image.LANCZOS),(x,y+22))
            d.text((x,y+24+C),f"frame {i+1} of {n}: depth {R['depth'][i]:.2f}, white {round(100*R['opacity'][i])} %",font=f2,fill='#CCC')
    im.save(f'{FADE}/fade-contact.jpg',quality=92); print(im.size)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='strip': strip()
    else:
        for m in (list(M) if a[0]=='all' else a):
            if os.path.exists(f'{HERE}/fade_{m}.json') and not os.environ.get('REDO'): continue
            if m=='happy_baby' and not os.path.exists(f'{HERE}/hb3.done'): print('skip',m,'(waiting for its new render)'); continue
            if m=='dead_bug' and not os.path.exists(f'{HERE}/d_bug.done'): print('skip',m,'(waiting for its new render)'); continue
            one(m)
