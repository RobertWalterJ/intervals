import glob,sys
from PIL import Image, ImageDraw
U=sys.argv[1]
fs=sorted(glob.glob(U+'/clothes/*/*.thumb')+glob.glob(U+'/hair/*/*.thumb'))
n=len(fs);cols=8;rows=(n+cols-1)//cols
S=Image.new('RGB',(cols*160,rows*180),'white');d=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA').resize((160,160));x=(i%cols)*160;y=(i//cols)*180
    S.paste(im,(x,y),im);d.text((x+4,y+162),f.split('/')[-2],fill='black')
S.save('thumbs.png')
