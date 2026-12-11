import sys,glob
from PIL import Image
fs=sorted(glob.glob('raw8q/happy_baby-claylight-q*.png')); n=len(fs)
im=Image.new('RGB',(400*n,400+400),(150,150,160))
for i,f in enumerate(fs):
    a=Image.open(f).convert('RGBA'); bg=Image.new('RGBA',a.size,(150,150,160,255)); a=Image.alpha_composite(bg,a).convert('RGB'); S=a.size[0]; k=S/400
    im.paste(a.resize((400,400)),(i*400,0))
    for j,(x,y) in enumerate(((10,10),(270,40))):
        im.paste(a.crop((int(x*k),int(y*k),int((x+120)*k),int((y+120)*k))).resize((200,400)[0:1]*2 if 0 else (200,200),Image.LANCZOS),(i*400+j*200,400))
im.save('view_baby.jpg',quality=90)
