import sys
from PIL import Image
ms=sys.argv[1:]; w=Image.new('RGB',(4*320,320*len(ms)))
for r,m in enumerate(ms):
    for k,t in enumerate([f'before_fix/{m}_start.png',f'before_fix/{m}.webp',f'fix_{m}_start.png',f'fix_{m}_peak.png']):
        w.paste(Image.open(t).convert('RGB').resize((320,320),Image.LANCZOS),(k*320,r*320))
w.save('view_fix.png')
