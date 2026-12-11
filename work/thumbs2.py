import glob,sys
from PIL import Image, ImageDraw
U=sys.argv[1]
fs=[f for f in sorted(glob.glob(U+'/clothes/*/*.thumb')+glob.glob(U+'/hair/*/*.thumb')+glob.glob(U+'/skins/*/*.thumb')) if not any(k in f for k in ('suit0','shoes0','fedora'))]
n=len(fs);cols=10;rows=(n+cols-1)//cols
S=Image.new('RGB',(cols*150,rows*170),'white');d=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA').resize((150,150));x=(i%cols)*150;y=(i//cols)*170
    S.paste(im,(x,y),im);d.text((x+2,y+152),f.split('/')[-2][:24],fill='black')
S.save('thumbs2.png');print(n)
